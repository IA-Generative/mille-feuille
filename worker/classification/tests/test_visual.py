"""Tests de la classification visuelle : la tâche (le worker `template_matching` est simulé), le choix des labels
retenus et l'empreinte."""

import httpx
import pytest
from test_tasks import _stub_classification, _UnitBackend

from app import fingerprint, visual
from app.config import settings
from app.llm import LabelPrediction, MultiLabelClassificationResult
from app.tasks import classification as classification_mod
from app.tasks.classification import classify_dossier

CNI_EXAMPLE = {
    "example_id": "ex-cni",
    "name": "cni.pdf",
    "pages": [
        {"page_number": 1, "key": "analyses/a/label-examples/ex-cni-cni.pdf.pages/1.png"},
        {"page_number": 2, "key": "analyses/a/label-examples/ex-cni-cni.pdf.pages/2.png"},
    ],
}


class _WithExamples(_UnitBackend):
    """Le CNI de l'analyse de test a un exemple de deux pages ; le passeport n'en a pas."""

    multi_label = False

    def handler(self, request):
        response = super().handler(request)
        if request.url.path.endswith("/analyses/analyse-1"):
            body = response.json()
            body["classification"]["labels"][0]["examples"] = [CNI_EXAMPLE]
            body["classification"]["multi_label"] = self.multi_label
            return httpx.Response(200, json=body)
        return response


@pytest.fixture
def matching(monkeypatch: pytest.MonkeyPatch) -> list[dict]:
    """Active la classification visuelle ; le worker `template_matching` répond « page 2 de l'exemple du CNI »."""
    monkeypatch.setattr(settings, "VISUAL_CLASSIFICATION_ENABLED", True)
    calls: list[dict] = []

    def classify_page(screenshot_key, labels, multi_label):
        calls.append({"screenshot_key": screenshot_key, "labels": labels, "multi_label": multi_label})
        return [visual.VisualPrediction("CNI", "label-cni", 0.93, "ex-cni", 2)]

    monkeypatch.setattr(classification_mod.visual, "classify_page", classify_page)
    return calls


def test_the_visual_prediction_says_which_example_page_it_recognised(monkeypatch, matching) -> None:
    backend = _WithExamples()
    backend.install(monkeypatch)
    _stub_classification(monkeypatch)

    classify_dossier.run("dossier-1")

    # Page 1 (avec capture) : unité textuelle + unité visuelle. Page 2 (sans capture) : textuelle seulement.
    assert [u["description"].get("source") for u in backend.declared] == [None, "visual", None]
    visual_prediction = backend.predictions[1]
    assert visual_prediction["source"] == "visual" and visual_prediction["unit_id"] == "unit-2"
    assert (visual_prediction["name"], visual_prediction["label_definition_id"], visual_prediction["confidence"]) == (
        "CNI",
        "label-cni",
        0.93,
    )
    assert (visual_prediction["example_id"], visual_prediction["example_page_number"]) == ("ex-cni", 2)


def test_only_the_labels_with_examples_are_compared_visually(monkeypatch, matching) -> None:
    backend = _WithExamples()
    backend.install(monkeypatch)
    _stub_classification(monkeypatch)

    classify_dossier.run("dossier-1")

    assert matching == [
        {
            "screenshot_key": "screenshots/doc-1/page-1.png",
            "labels": [
                {
                    "label_id": "label-cni",
                    "name": "CNI",
                    "examples": [{"example_id": "ex-cni", "pages": CNI_EXAMPLE["pages"]}],
                }
            ],
            "multi_label": False,
        }
    ]


def test_without_any_example_there_is_no_visual_classification(monkeypatch, matching) -> None:
    backend = _UnitBackend()
    backend.install(monkeypatch)
    _stub_classification(monkeypatch)

    classify_dossier.run("dossier-1")

    assert matching == []
    assert all(u["description"].get("source") is None for u in backend.declared)


def test_nothing_visual_happens_when_it_is_disabled(monkeypatch) -> None:
    backend = _WithExamples()
    backend.install(monkeypatch)
    _stub_classification(monkeypatch)

    classify_dossier.run("dossier-1")

    assert {p["source"] for p in backend.predictions} == {"textual"}


def test_a_failing_visual_classification_never_fails_the_textual_one(monkeypatch, matching) -> None:
    backend = _WithExamples()
    backend.install(monkeypatch)
    _stub_classification(monkeypatch)

    def unreachable(*args, **kwargs):
        raise TimeoutError("template_matching ne répond pas")

    monkeypatch.setattr(classification_mod.visual, "classify_page", unreachable)

    classify_dossier.run("dossier-1")  # ne lève pas

    assert [p["source"] for p in backend.predictions] == ["textual", "textual"]
    assert ("unit-2", "échec") in backend.completed
    assert ("unit-1", "terminé") in backend.completed


def test_a_page_like_no_example_has_no_visual_label(monkeypatch, matching) -> None:
    backend = _WithExamples()
    backend.install(monkeypatch)
    _stub_classification(monkeypatch)
    monkeypatch.setattr(classification_mod.visual, "classify_page", lambda *args: [])

    classify_dossier.run("dossier-1")

    assert [p["source"] for p in backend.predictions] == ["textual", "textual"]
    assert ("unit-2", "terminé") in backend.completed


def test_a_reused_visual_unit_asks_nothing(monkeypatch, matching) -> None:
    first = _WithExamples()
    first.install(monkeypatch)
    _stub_classification(monkeypatch)
    classify_dossier.run("dossier-1")
    fingerprints = [u["input_fingerprint"] for u in first.declared]
    matching.clear()

    again = _WithExamples()
    again.reuse = {fp: [] for fp in fingerprints}
    again.install(monkeypatch)
    classify_dossier.run("dossier-1")

    assert matching == []
    assert again.predictions == []


def test_multi_label_is_passed_on(monkeypatch, matching) -> None:
    backend = _WithExamples()
    backend.multi_label = True
    backend.install(monkeypatch)
    _stub_classification(monkeypatch)
    monkeypatch.setattr(
        classification_mod.llm,
        "classify_page",
        lambda **kwargs: MultiLabelClassificationResult(
            predictions=[LabelPrediction(label_name="CNI", confidence=0.9)]
        ),
    )

    classify_dossier.run("dossier-1")

    assert matching[0]["multi_label"] is True


# --- Labels retenus parmi les réponses du worker template_matching ---


def _answer(label_id, confidence, page=1):
    if label_id is None:
        return {"label_id": None, "label_name": None, "example_id": None, "page_number": None, "confidence": confidence}
    return {
        "label_id": label_id,
        "label_name": label_id.upper(),
        "example_id": f"ex-{label_id}",
        "page_number": page,
        "confidence": confidence,
    }


ANSWERS = [_answer("cni", 0.95, 2), _answer("rib", 0.85), _answer(None, 0.8), _answer("kbis", 0.5)]


def test_single_label_keeps_the_best_label_with_its_example_page() -> None:
    kept = visual.retained(ANSWERS, multi_label=False)
    assert [(p.label_id, p.example_id, p.example_page_number, p.confidence) for p in kept] == [
        ("cni", "ex-cni", 2, 0.95)
    ]


def test_multi_label_keeps_every_label_above_the_threshold() -> None:
    assert [p.label_id for p in visual.retained(ANSWERS, multi_label=True)] == ["cni", "rib"]


def test_other_first_means_no_label() -> None:
    assert visual.retained([_answer(None, 0.8), _answer("cni", 0.7)], multi_label=True) == []


def test_only_labels_with_example_pages_are_sent() -> None:
    labels = [
        {"id": "l1", "name": "CNI", "examples": [CNI_EXAMPLE]},
        {"id": "l2", "name": "RIB", "examples": []},
        {"id": "l3", "name": "Kbis", "examples": [{"example_id": "vide", "pages": []}]},
        {"id": "l4", "name": "Avis"},
    ]
    assert visual.visual_labels(labels) == [
        {"label_id": "l1", "name": "CNI", "examples": [{"example_id": "ex-cni", "pages": CNI_EXAMPLE["pages"]}]}
    ]


def test_classify_page_waits_for_the_answer_of_the_template_matching_queue(monkeypatch) -> None:
    sent = {}

    class Result:
        def get(self, timeout, disable_sync_subtasks):
            sent["wait"] = (timeout, disable_sync_subtasks)
            return [{"page": 1, "classifications": ANSWERS}]

    def send_task(name, args, queue):
        sent["task"] = (name, args, queue)
        return Result()

    monkeypatch.setattr(visual.celery_app, "send_task", send_task)
    labels = [{"label_id": "cni", "name": "CNI", "examples": []}]

    kept = visual.classify_page("screens/p1.png", labels, multi_label=False)

    assert sent["task"] == ("template_matching.classify_pages", [labels, ["screens/p1.png"]], "template_matching")
    assert sent["wait"] == (settings.VISUAL_TIMEOUT_SECONDS, False)
    assert [p.label_id for p in kept] == ["cni"]


# --- Empreinte ---


PAGE = {"content": "texte", "screenshot_key": "screens/p1.png"}
VISUAL_LABELS = visual.visual_labels([{"id": "l1", "name": "CNI", "examples": [CNI_EXAMPLE]}])


def test_visual_fingerprint_ignores_the_text_but_not_the_screenshot_labels_or_examples() -> None:
    base = fingerprint.visual_classification_fingerprint(PAGE, VISUAL_LABELS)
    assert base == fingerprint.visual_classification_fingerprint({**PAGE, "content": "autre texte"}, VISUAL_LABELS)
    one_page_less = [{**VISUAL_LABELS[0], "examples": [{"example_id": "ex-cni", "pages": CNI_EXAMPLE["pages"][:1]}]}]
    variants = {
        fingerprint.visual_classification_fingerprint({**PAGE, "screenshot_key": "screens/p2.png"}, VISUAL_LABELS),
        fingerprint.visual_classification_fingerprint(PAGE, []),
        fingerprint.visual_classification_fingerprint(PAGE, one_page_less),
        fingerprint.visual_classification_fingerprint(PAGE, VISUAL_LABELS, multi_label=True),
    }
    assert base not in variants and len(variants) == 4


def test_visual_and_textual_fingerprints_never_collide() -> None:
    labels = [{"id": "l1", "name": "CNI", "definition": ""}]
    assert fingerprint.visual_classification_fingerprint(PAGE, VISUAL_LABELS) != fingerprint.classification_fingerprint(
        PAGE, labels, "p"
    )
