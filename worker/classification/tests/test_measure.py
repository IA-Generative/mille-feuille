"""Une mesure du jeu de référence lit les pages données et n'écrit que dans la mesure."""

from unittest.mock import MagicMock

import pytest

from app import measure
from app.tasks import classification as task

PAGE = {"id": "p1", "page_number": 1, "content": "bail", "screenshot_key": None}
INPUT = {
    "stopped": False,
    "definitions": {"classification": {"prompt": "", "labels": [{"id": "l1", "name": "bail"}]}},
    "dossiers": [{"id": "d1", "documents": [{"id": "doc", "pages": [PAGE, {**PAGE, "id": "p2"}]}]}],
}


@pytest.fixture
def client(monkeypatch):
    http = MagicMock()
    http.__enter__.return_value = http
    http.get.return_value.json.return_value = INPUT
    http.post.return_value.json.return_value = {"stop": False}
    monkeypatch.setattr(task.api_client, "get_client", lambda: http)
    return http


def _paths(http) -> list[str]:
    return [call.args[0] for call in http.post.call_args_list]


def test_a_failed_page_is_reported_and_nothing_is_written_to_the_dossier(client, monkeypatch) -> None:
    found = MagicMock(label_name="bail", confidence=0.9)
    answers = [MagicMock(prediction=found), RuntimeError("modèle indisponible")]
    monkeypatch.setattr(task.llm, "classify_page", MagicMock(side_effect=answers))

    task.measure_classification("m1")

    assert all(path.startswith("/measures/m1/") for path in _paths(client))
    reports = [c.kwargs["json"] for c in client.post.call_args_list if c.args[0].endswith("/progress")]
    assert [(r["page_ids"], r["failed"]) for r in reports] == [(["p1"], False), (["p2"], True)]
    assert _paths(client)[-1] == "/measures/m1/stages/classification/complete"
    assert measure.current() is None


def test_a_stopped_measure_ends_without_completing_its_stage(client, monkeypatch) -> None:
    classify = MagicMock(return_value=MagicMock(prediction=MagicMock(label_name="bail", confidence=1.0)))
    monkeypatch.setattr(task.llm, "classify_page", classify)
    client.post.return_value.json.return_value = {"stop": True}

    task.measure_classification("m1")

    assert classify.call_count == 1
    assert not any(path.endswith("/complete") for path in _paths(client))
