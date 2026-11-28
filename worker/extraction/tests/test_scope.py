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


def test_an_entity_is_only_searched_in_the_pages_of_its_label(monkeypatch) -> None:
    backend = _ScopedBackend({"page-1": ["label-cni"], "page-2": ["label-passport"]})
    backend.install(monkeypatch)
    seen = _record_pages(monkeypatch)

    extract_dossier_entities.run("dossier-1")

    assert [[p["page_number"] for p in pages] for pages in seen] == [[1]]
    assert [p["page_ids"] for p in backend.predictions] == [["page-1"]]


def test_nothing_is_extracted_when_no_page_is_in_the_label(monkeypatch) -> None:
    backend = _ScopedBackend({"page-2": ["label-passport"]})
    backend.install(monkeypatch)
    seen = _record_pages(monkeypatch)

    extract_dossier_entities.run("dossier-1")

    assert seen == [] and backend.predictions == []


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

    assert seen == []  # aucune page classée : rien à lire, mais l'étape se termine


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
