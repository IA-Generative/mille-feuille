from app import tasks
from app.celery_app import celery_app


def test_the_tasks_are_registered_on_their_queue():
    names = set(celery_app.tasks)
    for name in (
        "template_matching.ping",
        "template_matching.index_labels",
        "template_matching.remove_example",
        "template_matching.classify_pages",
        "template_matching.locate_zones",
    ):
        assert name in names
    assert celery_app.conf.task_default_queue == "template_matching"


def test_classify_pages_indexes_what_is_missing_then_classifies(monkeypatch):
    calls = []

    class Index:
        def ensure(self, labels):
            calls.append(("ensure", labels))
            return {"pages": 1, "vectors": 4}

    class Classifier:
        def classify(self, labels, pages):
            calls.append(("classify", labels, pages))
            return [{"page": 1, "classifications": []}]

    monkeypatch.setattr(tasks, "get_index", Index)
    monkeypatch.setattr(tasks, "get_classifier", Classifier)
    monkeypatch.setattr(tasks.storage, "get_bytes", lambda key: f"bytes of {key}".encode())

    labels = [{"label_id": "l", "name": "L", "examples": []}]
    assert tasks.classify_pages.run(labels, ["p/1.png"]) == [{"page": 1, "classifications": []}]
    assert calls == [("ensure", labels), ("classify", labels, [b"bytes of p/1.png"])]


def test_locate_zones_reads_both_pages_and_says_where_the_zones_went(monkeypatch):
    class Found:
        confidence, inliers, zones = 0.9, 40, [[{"x": 0.1, "y": 0.1}]]

    read = []
    monkeypatch.setattr(tasks.storage, "get_bytes", lambda key: read.append(key) or key.encode())
    monkeypatch.setattr(tasks, "locate", lambda example, page, zones: [Found()])

    assert tasks.locate_zones.run("ex/1.png", "page.png", [[{"x": 0, "y": 0}]]) == [
        {"confidence": 0.9, "inliers": 40, "zones": [[{"x": 0.1, "y": 0.1}]]}
    ]
    assert read == ["ex/1.png", "page.png"]
