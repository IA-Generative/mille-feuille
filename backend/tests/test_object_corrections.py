"""Corriger les objets d'un groupe d'extraction, et garder ces corrections d'une relance à l'autre (#781)."""

from typing import Any

from fastapi.testclient import TestClient

from app.agent.documents import load_dossier
from app.db import async_session_factory
from app.services.object_carryover import match_objects
from app.services.permissions import Permission
from app.services.required_permission import for_dossier
from tests.test_analysis_relaunch import FP_EXT, FP_EXT_CHANGED, INTERNAL, Dossier, _no_celery_dispatch  # noqa: F401

GROUP = "Infraction"


class Grouped(Dossier):
    """Un dossier dont l'analyse a un groupe « Infraction » (date identifiante, lieu)."""

    def __init__(self, client: TestClient) -> None:
        super().__init__(client)
        response = client.put(
            f"/api/analyses/{self.analyse_id}/extraction/entities",
            json={
                "entities": [
                    {"name": "date", "type": "date", "group": GROUP, "identifies": True},
                    {"name": "lieu", "type": "texte", "group": GROUP},
                ],
                "groups": [{"name": GROUP, "cardinality": "plusieurs"}],
            },
        )
        assert response.status_code == 200

    def extract(self, objects: list[dict[str, str]], fingerprint: str) -> None:
        """Une exécution : l'unité du groupe et une prédiction par valeur (sauf si elle est reprise)."""
        self.launch()
        unit = self.unit("extraction", fingerprint, document_id=self.document_id, group_name=GROUP)
        if not unit.get("reused"):
            for number, item in enumerate(objects, 1):
                for name, value in item.items():
                    self.predict(
                        self.pages[0], unit["id"], name=name, value=value, group_name=GROUP, group_object=number
                    )
            self.client.post(
                f"/api/internal/analysis-units/{unit['id']}/complete", json={"status": "terminé"}, headers=INTERNAL
            )
        self.complete("classification")
        self.complete("extraction")

    def table(self) -> list[tuple[int, str, str]]:
        """(objet, champ, valeur) de ce qui est retenu et non rejeté."""
        return sorted(
            (e["retained_version"]["group_object"], e["definition_name"], e["retained_version"]["value"]["value"])
            for e in self.elements()
            if e["retained_version"]["validation_status"] != "rejeté"
        )

    def element(self, number: int, name: str) -> dict[str, Any]:
        return next(
            e
            for e in self.elements()
            if e["definition_name"] == name and e["retained_version"]["group_object"] == number
        )

    def change(self, changes: list[dict], expected: int = 201):
        response = self.client.post(
            f"/api/dossiers/{self.id}/analyses-dossier/{self.current()['id']}/objects",
            json={"document_id": self.document_id, "group_name": GROUP, "changes": changes},
        )
        assert response.status_code == expected, response.text
        return response.json()


def _of(element: dict, number: int, **extra) -> dict:
    return {
        "element_id": element["id"],
        "base_version_id": element["retained_version"]["id"],
        "object": number,
        **extra,
    }


TWO = [{"date": "2026-02-02", "lieu": "Villefictive"}, {"date": "2026-03-14", "lieu": "Bourg"}]


def test_values_are_moved_changed_removed_and_added_with_their_history(client: TestClient) -> None:
    dossier = Grouped(client)
    dossier.extract(TWO, FP_EXT)

    dossier.change([_of(dossier.element(2, "lieu"), 1)])
    dossier.change([_of(dossier.element(2, "date"), 2, value="2026-03-15")])
    added = dossier.change([{"definition_name": "lieu", "value": "Ailleurs", "object": 2}])

    assert dossier.table() == [
        (1, "date", "2026-02-02"),
        (1, "lieu", "Bourg"),
        (1, "lieu", "Villefictive"),
        (2, "date", "2026-03-15"),
        (2, "lieu", "Ailleurs"),
    ]
    moved = next(e for e in dossier.elements() if e["retained_version"]["value"]["value"] == "Bourg")
    assert [v["group_object"] for v in dossier.versions(moved)] == [2, 1]
    # Un déplacement ne juge pas la valeur ; une valeur réécrite est « corrigée ».
    assert moved["retained_version"]["validation_status"] is None
    assert dossier.element(2, "date")["retained_version"]["validation_status"] == "corrigé"

    dossier.change([_of(added[0], 2, base_version_id=added[0]["retained_version"]["id"], rejected=True)])
    assert (2, "lieu", "Ailleurs") not in dossier.table()

    # Revenir à la valeur du modèle n'est plus une correction.
    dossier.change([_of(dossier.element(2, "date"), 2, value="2026-03-14")])
    assert dossier.element(2, "date")["retained_version"]["validation_status"] is None


def test_a_change_is_saved_as_a_whole_or_not_at_all(client: TestClient) -> None:
    dossier = Grouped(client)
    dossier.extract(TWO, FP_EXT)
    lieu = dossier.element(2, "lieu")
    before = dossier.table()

    dossier.change([_of(lieu, 1), {"definition_name": "inconnu", "value": "x", "object": 1}], expected=422)
    stale = {**_of(dossier.element(1, "lieu"), 2), "base_version_id": lieu["retained_version"]["id"]}
    dossier.change([_of(lieu, 1), stale], expected=409)

    assert dossier.table() == before


def test_corrections_follow_their_object_when_the_group_is_extracted_again(client: TestClient) -> None:
    dossier = Grouped(client)
    dossier.extract(TWO, FP_EXT)
    # Le lieu de la 1re est réécrit, un lieu est ajouté à la 2e, puis le lieu du modèle de la 2e est retiré.
    dossier.change([_of(dossier.element(1, "lieu"), 1, value="Villefictive (centre)")])
    dossier.change([{"definition_name": "lieu", "value": "Rocade", "object": 2}])
    bourg = next(e for e in dossier.elements() if e["retained_version"]["value"]["value"] == "Bourg")
    dossier.change([_of(bourg, 2, rejected=True)])

    # Le modèle rend les deux objets dans l'autre ordre.
    dossier.extract(list(reversed(TWO)), FP_EXT_CHANGED)

    assert dossier.table() == [
        (1, "date", "2026-03-14"),
        (1, "lieu", "Rocade"),
        (2, "date", "2026-02-02"),
        (2, "lieu", "Villefictive (centre)"),
    ]
    flagged = {e["retained_version"]["value"]["value"] for e in dossier.elements() if e["needs_review"]}
    assert flagged == {"Rocade", "Bourg", "Villefictive (centre)"}


def test_a_removed_object_stays_removed(client: TestClient) -> None:
    dossier = Grouped(client)
    dossier.extract(TWO, FP_EXT)
    dossier.change([_of(dossier.element(2, name), 2, rejected=True) for name in ("date", "lieu")])

    # Le modèle le retrouve, avec un lieu différent.
    dossier.extract([TWO[0], {"date": "2026-03-14", "lieu": "Autre bourg"}], FP_EXT_CHANGED)

    assert dossier.table() == [(1, "date", "2026-02-02"), (1, "lieu", "Villefictive")]
    returned = [e for e in dossier.elements() if e["retained_version"]["value"]["value"] == "Autre bourg"]
    assert returned[0]["needs_review"] is True


def test_an_unchanged_group_keeps_its_corrections_as_they_are(client: TestClient) -> None:
    dossier = Grouped(client)
    dossier.extract(TWO, FP_EXT)
    dossier.change([_of(dossier.element(2, "lieu"), 1)])
    dossier.change([{"definition_name": "lieu", "value": "Rocade", "object": 2}])
    before = dossier.table()

    dossier.extract(TWO, FP_EXT)

    assert dossier.table() == before
    assert not any(e["needs_review"] for e in dossier.elements())


def test_objects_are_matched_on_what_identifies_them() -> None:
    old = {1: {("date", "a"), ("lieu", "x")}, 2: {("date", "b"), ("lieu", "x")}, 3: {("date", "c")}}
    new = {1: {("date", "b"), ("lieu", "x")}, 2: {("date", "a")}, 3: {("date", "d"), ("lieu", "x")}}

    # Même lieu mais date différente : ce n'est pas le même objet. Sans correspondance, rien n'est rattaché.
    assert match_objects(old, new, {"date"}, single=False) == {1: 2, 2: 1}
    assert match_objects({4: {("nom", "x")}}, {1: {("nom", "y")}}, set(), single=True) == {4: 1}


def test_correcting_objects_needs_the_right_to_validate() -> None:
    assert for_dossier("POST", "/analyses-dossier/abc/objects") == Permission.DOSSIER_VALIDATE


def test_an_undone_gesture_is_not_carried_over(client: TestClient) -> None:
    dossier = Grouped(client)
    dossier.extract(TWO, FP_EXT)
    dossier.change([_of(dossier.element(2, "lieu"), 1)])
    moved = next(e for e in dossier.elements() if e["retained_version"]["value"]["value"] == "Bourg")
    dossier.change([_of(moved, 2)])

    dossier.extract(TWO, FP_EXT_CHANGED)

    assert len(dossier.table()) == 4
    assert not any(e["needs_review"] for e in dossier.elements())


def test_an_added_value_is_on_a_page(client: TestClient) -> None:
    dossier = Grouped(client)
    dossier.extract(TWO, FP_EXT)

    [of_object] = dossier.change([{"definition_name": "lieu", "value": "Rocade", "object": 2}])
    [chosen] = dossier.change([{"definition_name": "lieu", "value": "Gare", "object": 3, "page_number": 2}])
    [first] = dossier.change([{"definition_name": "lieu", "value": "Port", "object": 4}])

    assert [of_object["first_page_number"], chosen["first_page_number"], first["first_page_number"]] == [1, 2, 1]
    dossier.change([{"definition_name": "lieu", "value": "x", "object": 1, "page_number": 9}], expected=422)


def test_a_value_annotated_on_a_page_joins_its_object(client: TestClient) -> None:
    dossier = Grouped(client)
    dossier.extract(TWO, FP_EXT)
    ids = {
        e["name"]: e["id"] for e in client.get(f"/api/analyses/{dossier.analyse_id}").json()["extraction"]["entities"]
    }
    elements = f"/api/dossiers/{dossier.id}/analyses-dossier/{dossier.current()['id']}/elements"

    def annotate(**extra):
        body = {"kind": "entity", "value": {"value": "Rocade"}, "definition_id": ids["lieu"]}
        return client.post(elements, json={**body, "page_id": dossier.pages[1]["id"], **extra})

    added = annotate(group_object=2).json()

    assert (added["group_name"], added["retained_version"]["group_object"], added["first_page_number"]) == (GROUP, 2, 2)
    assert (2, "lieu", "Rocade") in dossier.table()
    # Sans numéro, comme avant : la valeur n'appartient à aucun objet.
    assert annotate().json()["group_name"] is None


def test_an_annotation_cannot_give_an_object_to_what_has_none(client: TestClient) -> None:
    dossier = Grouped(client)
    entities = client.get(f"/api/analyses/{dossier.analyse_id}").json()["extraction"]["entities"]
    client.put(
        f"/api/analyses/{dossier.analyse_id}/extraction/entities",
        json={
            "entities": [
                *entities,
                {"name": "avocat", "type": "texte"},
                {"name": "nom", "type": "texte", "group": "Requérant"},
            ],
            "groups": [{"name": GROUP, "cardinality": "plusieurs"}, {"name": "Requérant", "cardinality": "unique"}],
        },
    ).raise_for_status()
    ids = {
        e["name"]: e["id"] for e in client.get(f"/api/analyses/{dossier.analyse_id}").json()["extraction"]["entities"]
    }
    dossier.extract(TWO, FP_EXT)
    elements = f"/api/dossiers/{dossier.id}/analyses-dossier/{dossier.current()['id']}/elements"

    def annotate(name: str, **extra):
        body = {"kind": "entity", "value": {"value": "x"}, "definition_id": ids[name]}
        return client.post(elements, json={**body, "page_id": dossier.pages[0]["id"], **extra})

    assert annotate("avocat", group_object=1).status_code == 422
    assert annotate("nom", group_object=2).status_code == 422
    assert annotate("nom").json()["retained_version"]["group_object"] == 1


def test_agents_read_the_objects_as_they_stand(client: TestClient) -> None:
    dossier = Grouped(client)
    dossier.extract(TWO, FP_EXT)
    dossier.change([_of(dossier.element(2, "lieu"), 1)])
    dossier.change([{"definition_name": "lieu", "value": "Rocade", "object": 2}])

    async def read():
        async with async_session_factory() as db:
            return await load_dossier(db, dossier.id)

    objects = client.portal.call(read)["objects"]

    assert [(o["number"], [v["value"] for v in o["values"]], o["missing"]) for o in objects] == [
        (1, ["2026-02-02", "Villefictive", "Bourg"], []),
        (2, ["2026-03-14", "Rocade"], []),
    ]
