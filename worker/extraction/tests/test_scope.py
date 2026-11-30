"""Où chercher une entité : les pages d'un label et, facultatif, des zones de la page."""

import json

import httpx
import pytest
from celery.exceptions import Retry
from test_tasks import _make_analyse_response, _make_dossier_response, _UnitBackend

from app import scope
from app.llm import EntityValue, ExtractionResult
from app.tasks import extraction as extraction_mod
from app.tasks.extraction import extract_dossier_entities

ZONE_TOP = {"x0": 0.0, "y0": 0.0, "x1": 1.0, "y1": 0.2}


def _line(text: str, start: int, y: float, *, words: bool = True) -> dict:
    detail = []
    cursor = start
    for word in text.split(" "):
        detail.append(
            {
                "text": word,
                "x_min": 0.1,
                "x_max": 0.3,
                "y_min": y,
                "y_max": y + 0.02,
                "char_start": cursor,
                "char_end": cursor + len(word),
            }
        )
        cursor += len(word) + 1
    return {
        "text": text,
        "x_min": 0.1,
        "x_max": 0.9,
        "y_min": y,
        "y_max": y + 0.02,
        "char_start": start,
        "char_end": start + len(text),
        "words": detail if words else [],
    }


# --- Fonctions pures ---


def test_definitions_with_the_same_scope_are_extracted_together() -> None:
    definitions = [
        {"name": "a"},
        {"name": "b", "label_ids": ["cni"]},
        {"name": "c"},
        {"name": "d", "label_ids": ["cni"], "zones": [ZONE_TOP]},
        {"name": "e", "label_ids": ["cni"]},
    ]

    groups = scope.partition(definitions)

    assert [[d["name"] for d in defs] for _, defs in groups] == [["a", "c"], ["b", "e"], ["d"]]
    assert groups[0][0] == scope.UNSCOPED


def test_several_labels_make_one_scope_whatever_their_order() -> None:
    assert scope.scope_of({"label_ids": ["b", "a"]}) == scope.scope_of({"label_ids": ["a", "b", "a"]})


def test_a_page_of_any_of_the_labels_is_read() -> None:
    dossier = {
        "documents": [
            {
                "pages": [
                    {"id": "p1", "content": "un"},
                    {"id": "p2", "content": "deux"},
                    {"id": "p3", "content": "trois"},
                ]
            }
        ]
    }
    page_labels = {"p1": ["cni"], "p2": ["permis"], "p3": ["facture"]}

    view, kept, unreadable = scope.scoped_dossier(None, dossier, (("cni", "permis"), "[]"), page_labels)

    assert ([p["id"] for p in view["documents"][0]["pages"]], kept, unreadable) == (["p1", "p2"], 2, 0)


def test_the_order_of_zones_does_not_change_the_scope() -> None:
    other = {"x0": 0.0, "y0": 0.5, "x1": 1.0, "y1": 0.7}

    assert scope.scope_of({"zones": [ZONE_TOP, other]}) == scope.scope_of({"zones": [other, ZONE_TOP]})


def test_the_mask_keeps_the_length_and_the_line_breaks() -> None:
    masked = scope.mask("Nom: Dupont\nAdresse: Paris", [(0, 11)])

    assert masked == "Nom: Dupont\n" + " " * 14
    assert len(masked) == len("Nom: Dupont\nAdresse: Paris")


def test_only_the_words_inside_a_zone_are_kept() -> None:
    boxes = [_line("Nom: Dupont", 0, 0.1), _line("Adresse: Paris", 12, 0.6)]

    ranges = scope.kept_ranges(boxes, [ZONE_TOP])

    assert ranges == [(0, 4), (5, 11)]


def test_a_page_without_positioned_text_cannot_be_zoned() -> None:
    ocr = [{"text": "Nom", "x_min": 0.1, "x_max": 0.3, "y_min": 0.1, "y_max": 0.12, "words": []}]

    assert scope.kept_ranges(ocr, [ZONE_TOP]) is None


# --- La tâche ---


class _ScopedBackend(_UnitBackend):
    """Un backend qui sert aussi les labels de chaque page, et dont l'analyse limite « nom » à un label."""

    def __init__(self, page_labels: dict[str, list[str]], *, zones=None, classification="terminé") -> None:
        dossier = _make_dossier_response()
        for step in dossier["execution_steps"]:
            if step["kind"] == "classification":
                step["status"] = classification
        super().__init__(dossier=dossier)
        self.page_labels = page_labels
        self.zones = zones or []

    def handler(self, request: httpx.Request) -> httpx.Response:
        if request.url.path.endswith("/page-labels"):
            return httpx.Response(200, json={"pages": self.page_labels})
        if request.url.path.endswith("/analyses/analyse-1"):
            analyse = _make_analyse_response()
            analyse["extraction"]["entities"] = [
                {**analyse["extraction"]["entities"][0], "label_ids": ["label-cni"], "zones": self.zones}
            ]
            return httpx.Response(200, json=analyse)
        return super().handler(request)


def _record_pages(monkeypatch) -> list[list[dict]]:
    seen: list[list[dict]] = []

    def extract(**kwargs):
        seen.append(kwargs["pages"])
        return ExtractionResult(
            entities=[EntityValue(entity_name="nom", value="Dupont", confidence=0.9, page_numbers=[1])]
        )

    monkeypatch.setattr(extraction_mod.llm, "extract_entities_batch", extract)
    return seen


def test_an_entity_is_searched_in_its_label_then_in_the_rest_of_the_dossier(monkeypatch) -> None:
    backend = _ScopedBackend({"page-1": ["label-cni"], "page-2": ["label-passport"]})
    backend.install(monkeypatch)
    seen = _record_pages(monkeypatch)

    extract_dossier_entities.run("dossier-1")

    # La page du label d'abord, le reste ensuite : chaque page une seule fois, et on sait où la valeur a été trouvée.
    assert [[p["page_number"] for p in pages] for pages in seen] == [[1], [2]]
    assert backend.predictions[0]["in_scope"] is True
    assert backend.predictions[0]["page_ids"] == ["page-1"]


def test_when_no_page_is_in_the_label_the_whole_dossier_is_searched(monkeypatch) -> None:
    backend = _ScopedBackend({"page-2": ["label-passport"]})
    backend.install(monkeypatch)
    seen = _record_pages(monkeypatch)

    extract_dossier_entities.run("dossier-1")

    assert [[p["page_number"] for p in pages] for pages in seen] == [[1, 2]]
    assert {p["in_scope"] for p in backend.predictions} == {False}


def test_a_zone_hides_the_rest_of_the_page_from_the_model(monkeypatch) -> None:
    backend = _ScopedBackend({"page-1": ["label-cni"]}, zones=[ZONE_TOP])
    # Le contenu de la page 1 commence par « Carte Nationale d'Identité\nNom: Dupont\nPrénom: Jean ».
    backend.text_boxes["page-1"] = [_line("Carte Nationale d'Identité", 0, 0.1)]
    backend.install(monkeypatch)
    seen = _record_pages(monkeypatch)

    extract_dossier_entities.run("dossier-1")

    content = seen[0][0]["content"]
    assert content.startswith("Carte Nationale d'Identité") and "Dupont" not in content
    assert len(content) == len(_make_dossier_response()["documents"][0]["pages"][0]["content"])


def test_an_entity_with_a_label_waits_for_the_classification(monkeypatch) -> None:
    _ScopedBackend({}, classification="en_cours").install(monkeypatch)
    seen = _record_pages(monkeypatch)

    with pytest.raises(Retry):
        extract_dossier_entities.run("dossier-1")

    assert seen == []


def test_a_failed_classification_is_not_waited_for(monkeypatch) -> None:
    backend = _ScopedBackend({}, classification="échec")
    backend.install(monkeypatch)
    seen = _record_pages(monkeypatch)

    extract_dossier_entities.run("dossier-1")

    # Aucune page classée : tout le dossier est lu, comme « ailleurs », et l'étape se termine.
    assert [[p["page_number"] for p in pages] for pages in seen] == [[1, 2]]


def test_entities_without_a_label_never_wait_for_the_classification(monkeypatch) -> None:
    dossier = _make_dossier_response()  # classification « en_cours », analyse sans label_ids
    backend = _UnitBackend(dossier=dossier)
    backend.install(monkeypatch)
    seen = _record_pages(monkeypatch)

    extract_dossier_entities.run("dossier-1")

    assert [[p["page_number"] for p in pages] for pages in seen] == [[1, 2]]
    assert json.dumps(backend.predictions[0]["page_ids"]) == '["page-1"]'


def test_changing_a_zone_recomputes_only_its_group(monkeypatch) -> None:
    from app.fingerprint import extraction_fingerprint

    boxes = [_line("Nom : Dupont", 0, 0.05), _line("Adresse : 12 rue", 13, 0.6)]
    monkeypatch.setattr(scope.api_client, "get_text_boxes", lambda client, page_id: boxes)
    dossier = {"documents": [{"pages": [{"id": "p1", "page_number": 1, "content": "Nom : Dupont\nAdresse : 12 rue"}]}]}

    def fingerprint(zones: list[dict], definitions: list[dict]) -> str:
        view, _, _ = scope.scoped_dossier(None, dossier, ((), scope._canonical_zones(zones)), {})
        return extraction_fingerprint(view["documents"][0]["pages"], definitions, "prompt")

    zoned = [{"name": "nom"}]
    unscoped = [{"name": "date"}]
    assert fingerprint([ZONE_TOP], zoned) != fingerprint([{"x0": 0.0, "y0": 0.5, "x1": 1.0, "y1": 0.7}], zoned)
    assert fingerprint([], unscoped) == fingerprint([], unscoped)


# --- Zones reportées sur une page reconnue visuellement ---

from app import zone_location  # noqa: E402

MATCH = {"example_id": "ex-cni", "page_number": 2, "key": "examples/cni.pdf.pages/2.png"}
ON_PAGE_2 = {"example_id": "ex-cni", "page_number": 2, "x0": 0.0, "y0": 0.0, "x1": 1.0, "y1": 0.2}


def _moved_down(example_key, page_key, polygons):
    """Un faux `template_matching` : la page d'exemple est sur la page du dossier, décalée de 0,5 vers le bas."""
    return [
        {"confidence": 0.9, "inliers": 50, "zones": [[{**p, "y": p["y"] + 0.5} for p in poly] for poly in polygons]}
    ]


def test_zones_drawn_on_the_recognised_example_page_are_carried_onto_the_page() -> None:
    page = {"id": "p1", "screenshot_key": "screens/p1.png"}
    calls = []

    def locate(example_key, page_key, polygons):
        calls.append((example_key, page_key, polygons))
        return _moved_down(example_key, page_key, polygons)

    carried = zone_location.carried_zones(page, [ON_PAGE_2], MATCH, locate)

    assert carried == [{"x0": 0.0, "y0": 0.5, "x1": 1.0, "y1": 0.7}]
    assert calls[0][:2] == ("examples/cni.pdf.pages/2.png", "screens/p1.png")


def test_zones_of_another_example_page_are_not_carried() -> None:
    page = {"id": "p1", "screenshot_key": "screens/p1.png"}
    on_page_1 = {**ON_PAGE_2, "page_number": 1}

    assert zone_location.carried_zones(page, [on_page_1], MATCH, _moved_down) is None
    assert zone_location.carried_zones(page, [ON_PAGE_2], None, _moved_down) is None
    assert zone_location.carried_zones({"id": "p1"}, [ON_PAGE_2], MATCH, _moved_down) is None


def test_a_page_where_the_example_is_not_found_keeps_the_zones_as_drawn() -> None:
    page = {"id": "p1", "screenshot_key": "screens/p1.png"}

    def broken(*args):
        raise TimeoutError("template_matching ne répond pas")

    assert zone_location.carried_zones(page, [ON_PAGE_2], MATCH, lambda *args: []) is None
    assert zone_location.carried_zones(page, [ON_PAGE_2], MATCH, broken) is None


def test_the_carried_zone_decides_what_the_model_reads(monkeypatch) -> None:
    content = "Nom : Dupont\nAdresse : 12 rue"
    boxes = [_line("Nom : Dupont", 0, 0.05), _line("Adresse : 12 rue", 13, 0.6)]
    monkeypatch.setattr(scope.api_client, "get_text_boxes", lambda client, page_id: boxes)
    dossier = {"documents": [{"pages": [{"id": "p1", "page_number": 1, "content": content, "screenshot_key": "s"}]}]}
    key = ((), scope._canonical_zones([ON_PAGE_2]))

    as_drawn, _, _ = scope.scoped_dossier(None, dossier, key, {})
    carried, _, _ = scope.scoped_dossier(None, dossier, key, {}, {"p1": MATCH}, _moved_down)

    assert "Dupont" in as_drawn["documents"][0]["pages"][0]["content"]
    assert "Adresse" not in as_drawn["documents"][0]["pages"][0]["content"]
    assert "Adresse : 12 rue" in carried["documents"][0]["pages"][0]["content"]
    assert "Dupont" not in carried["documents"][0]["pages"][0]["content"]


def test_a_zone_drawn_on_an_example_waits_for_the_classification() -> None:
    assert scope.needs_classification([{"zones": [ON_PAGE_2]}])
    assert not scope.needs_classification([{"zones": [ZONE_TOP]}])


def test_the_example_page_of_a_zone_is_part_of_its_scope() -> None:
    assert scope.scope_of({"zones": [ON_PAGE_2]}) != scope.scope_of({"zones": [{**ON_PAGE_2, "page_number": 1}]})
    legacy = {**ON_PAGE_2}
    legacy.pop("page_number")
    assert scope.scope_of({"zones": [legacy]}) == scope.scope_of({"zones": [{**ON_PAGE_2, "page_number": 1}]})


def test_the_two_passes_of_a_zone_never_overlap(monkeypatch) -> None:
    content = "Nom : Dupont\nAdresse : 12 rue"
    boxes = [_line("Nom : Dupont", 0, 0.05), _line("Adresse : 12 rue", 13, 0.6)]
    monkeypatch.setattr(scope.api_client, "get_text_boxes", lambda client, page_id: boxes)
    dossier = {"documents": [{"pages": [{"id": "p1", "page_number": 1, "content": content}]}]}
    key = ((), scope._canonical_zones([ZONE_TOP]))

    asked_view, _, _ = scope.scoped_dossier(None, dossier, key, {})
    other_view, kept = scope.elsewhere_dossier(None, dossier, key, {})

    inside = asked_view["documents"][0]["pages"][0]["content"]
    outside = other_view["documents"][0]["pages"][0]["content"]
    assert kept == 1 and len(inside) == len(outside) == len(content)
    assert "Dupont" in inside and "Dupont" not in outside
    assert "Adresse" in outside and "Adresse" not in inside


def test_a_scope_covering_every_page_leaves_nothing_elsewhere() -> None:
    dossier = {"documents": [{"pages": [{"id": "p1", "page_number": 1, "content": "texte"}]}]}
    _, kept = scope.elsewhere_dossier(None, dossier, (("label-cni",), "[]"), {"p1": ["label-cni"]})
    assert kept == 0


# --- Zones demandées, enregistrées pour la liseuse ---


def test_the_asked_zones_are_listed_page_by_page_carried_or_as_drawn() -> None:
    pages = [{"id": "p1", "screenshot_key": "s1"}, {"id": "p2", "screenshot_key": "s2"}]
    dossier = {"documents": [{"pages": pages}]}
    key = ((), scope._canonical_zones([ON_PAGE_2]))
    calls = []

    def locate(*args):
        calls.append(args)
        return _moved_down(*args)

    asked = zone_location.memoized(locate)
    rows = scope.asked_zones(dossier, key, {}, {"p1": MATCH}, asked)
    scope.asked_zones(dossier, key, {}, {"p1": MATCH}, asked)

    drawn = {"x0": 0.0, "y0": 0.0, "x1": 1.0, "y1": 0.2}
    assert rows == [
        {"page_id": "p1", "carried": True, "rects": [{"x0": 0.0, "y0": 0.5, "x1": 1.0, "y1": 0.7}]},
        {"page_id": "p2", "carried": False, "rects": [drawn]},
    ]
    assert len(calls) == 1  # la même question n'est posée qu'une fois
    assert scope.asked_zones(dossier, ((), "[]"), {}) == []
