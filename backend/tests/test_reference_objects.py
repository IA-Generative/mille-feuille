"""Mesurer les objets des groupes (#783)."""

import pytest
from fastapi.testclient import TestClient

from app.services.document_objects import coerce, rendered, table
from app.services.reference_objects import Value, measure_group
from tests.test_analysis_relaunch import FP_EXT, INTERNAL, _no_celery_dispatch  # noqa: F401
from tests.test_object_corrections import GROUP, Grouped


def values(*objects: dict, document: str = "d") -> list[Value]:
    return [
        Value(document, number, name, value, "000001:p")
        for number, item in enumerate(objects, 1)
        for name, value in item.items()
    ]


def run(expected, found, *, single=False):
    return measure_group(
        expected,
        found,
        fields=["date", "lieu"],
        keys={"date"},
        single=single,
        types={"date": "date", "lieu": "texte"},
    )


TWO = ({"date": "2026-02-02", "lieu": "Villefictive"}, {"date": "2026-03-14", "lieu": "Bourg"})


def test_the_same_objects_in_another_order_and_writing_are_right() -> None:
    result = run(
        values(*TWO), values({"date": "14/03/2026", "lieu": "BOURG"}, {"date": "02/02/2026", "lieu": "villefictive"})
    )

    assert (result.expected, result.found, result.missed, result.extra, result.errors) == (2, 2, 0, 0, [])
    assert result.fields == {"date": [2, 0, 0, 0], "lieu": [2, 0, 0, 0]}


def test_swapped_values_are_misplaced_not_right() -> None:
    result = run(
        values(*TWO), values({"date": "2026-02-02", "lieu": "Bourg"}, {"date": "2026-03-14", "lieu": "Villefictive"})
    )

    assert result.fields["lieu"] == [0, 2, 0, 0]
    assert [(e.type, e.object, e.expected, e.found) for e in result.errors] == [
        ("valeur mal placée", 1, "Villefictive", "dans l'objet 2"),
        ("valeur mal placée", 2, "Bourg", "dans l'objet 1"),
    ]


def test_missed_and_extra_objects_and_wrong_values() -> None:
    result = run(values(*TWO), values({"date": "2026-02-02", "lieu": "Hameau"}, {"date": "2026-05-05"}))

    assert (result.found, result.missed, result.extra) == (1, 1, 1)
    assert result.fields == {"date": [1, 0, 1, 1], "lieu": [0, 0, 1, 2]}
    assert sorted(e.type for e in result.errors) == ["objet en trop", "objet manqué", "valeur fausse"]


def test_documents_are_not_mixed_and_a_single_object_is_always_paired() -> None:
    other = run(values(TWO[0]), values(TWO[0], document="autre"))
    assert (other.found, other.missed, other.extra) == (0, 1, 1)

    single = run(values({"lieu": "A"}), values({"lieu": "B"}), single=True)
    assert (single.found, single.fields["lieu"]) == (1, [0, 0, 1, 1])
    assert [e.type for e in single.errors] == ["valeur fausse"]


TWO_OBJECTS = [{"date": "2026-02-02", "lieu": "Bourg"}, {"date": "2026-03-14", "lieu": "Bourg"}]


def test_a_measure_counts_objects_and_misplaced_values(client: TestClient, monkeypatch) -> None:
    monkeypatch.setattr("app.celery_client.dispatch_measure", lambda measure_id, stage: None)
    dossier = Grouped(client)
    dossier.extract([{"date": "2026-02-02", "lieu": "Bourg"}, {"date": "2026-03-14", "lieu": "Bourg"}], FP_EXT)
    # Les quatre valeurs sont validées, puis la page est vérifiée : le même lieu dans deux objets fait deux attendus.
    for element in dossier.elements():
        dossier.add_version(element, element["retained_version"]["value"])
    base = f"/api/dossiers/{dossier.id}"
    client.put(f"{base}/pages/{dossier.pages[0]['id']}/verification", json={"verified": True}).raise_for_status()
    reference = f"/api/analyses/{dossier.analyse_id}/reference-set"
    client.post(f"{reference}/versions").raise_for_status()
    ids = {
        e["name"]: e["id"] for e in client.get(f"/api/analyses/{dossier.analyse_id}").json()["extraction"]["entities"]
    }

    started = client.post(f"{reference}/versions/1/measures").json()
    internal = f"/api/internal/measures/{started['id']}"
    for number, name, value in ((1, "date", "14/03/2026"), (1, "lieu", "bourg"), (2, "date", "02/02/2026")):
        client.post(
            f"{internal}/predictions",
            json={
                "page_id": dossier.pages[0]["id"],
                "kind": "entity",
                "definition_id": ids[name],
                "value": value,
                "group_name": GROUP,
                "group_object": number,
            },
            headers=INTERNAL,
        ).raise_for_status()
    page_ids = [dossier.pages[0]["id"]]
    client.post(f"{internal}/progress", json={"stage": "extraction", "page_ids": page_ids}, headers=INTERNAL)
    client.post(f"{internal}/stages/extraction/complete", json={"models": ["m"]}, headers=INTERNAL)

    measure = client.get(f"{reference}/versions/1/measures").json()[0]

    assert measure["objects_available"] is True
    [group] = measure["groups"]
    assert (group["name"], group["expected"], group["found"], group["missed"], group["extra"]) == (GROUP, 2, 2, 0, 0)
    assert {f["name"]: (f["right"], f["misplaced"], f["extra"], f["missed"]) for f in group["fields"]} == {
        "date": (2, 0, 0, 0),
        "lieu": (1, 0, 0, 1),
    }
    errors = client.get(f"{reference}/measures/{measure['id']}/object-errors", params={"group": GROUP}).json()
    [error] = errors["items"]
    assert (error["type"], error["field"], error["expected"], error["page"]) == ("valeur manquée", "lieu", "Bourg", 1)
    assert (error["dossier_id"], error["document_id"], errors["hidden"]) == (dossier.id, dossier.document_id, 0)
    wrong_type = client.get(
        f"{reference}/measures/{measure['id']}/object-errors", params={"group": GROUP, "type": "objet manqué"}
    ).json()
    assert wrong_type["total"] == 0


def test_a_verified_page_is_to_review_when_what_makes_an_object_changes(client: TestClient) -> None:
    dossier = Grouped(client)
    client.put(
        f"/api/analyses/{dossier.analyse_id}/extraction/entities",
        json={
            "entities": [
                *client.get(f"/api/analyses/{dossier.analyse_id}").json()["extraction"]["entities"],
                {"name": "avocat", "type": "texte"},
            ]
        },
    ).raise_for_status()
    dossier.extract(TWO_OBJECTS, FP_EXT)
    base = f"/api/dossiers/{dossier.id}"
    client.put(f"{base}/pages/{dossier.pages[0]['id']}/verification", json={"verified": True}).raise_for_status()

    def to_review() -> list[str]:
        [page] = client.get(f"{base}/verified-pages").json()
        return sorted(item["name"] for item in page["to_review"])

    assert to_review() == []
    extraction = client.get(f"/api/analyses/{dossier.analyse_id}").json()["extraction"]

    def save(**group) -> None:
        body = {"entities": extraction["entities"], "groups": [{**extraction["groups"][0], **group}]}
        client.put(f"/api/analyses/{dossier.analyse_id}/extraction/entities", json=body).raise_for_status()

    # La consigne dit ce qui fait un objet : les champs du groupe sont à relire, pas le reste.
    save(instructions="Une par retrait de points.")
    assert to_review() == ["date", "lieu"]
    save(instructions="")
    assert to_review() == []


def test_a_document_field_takes_the_objects_of_a_group() -> None:
    value = table(False, ["date", "items"], [(("d", 2), "date", "2026-03-14"), (("d", 1), "date", "2026-02-02")])

    assert [c["key"] for c in value["columns"]] == ["date", "champ_items"]
    assert value["rows"] == [{"date": "2026-02-02", "champ_items": ""}, {"date": "2026-03-14", "champ_items": ""}]
    assert coerce({**value, "rows": [*value["rows"], {"date": " "}]})["rows"] == value["rows"]
    for broken in ({}, {**value, "rows": [{"autre": "x"}]}, {**value, "single": True}):
        with pytest.raises(ValueError):
            coerce(broken)


def test_a_single_group_is_one_object_and_shows_disagreements() -> None:
    value = table(True, ["nom"], [(("d1", 1), "nom", "MARTIN"), (("d2", 1), "nom", "DURAND")])

    assert value["rows"] == [{"nom": "MARTIN / DURAND"}]
    assert rendered(value, mark=None, format_cell=str) == {"nom": "MARTIN / DURAND"}
    assert rendered({**value, "rows": []}, mark=None, format_cell=str) == {"nom": ""}
    assert rendered({**value, "single": False}, mark="[non renseigné]", format_cell=str) == [{"nom": "[non renseigné]"}]
