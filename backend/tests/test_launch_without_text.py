"""Un dossier dont les documents n'ont aucun texte n'a rien à analyser : le lancement se termine tout de suite, avec un
avertissement, sans classification, extraction ni agent qui tourneraient dans le vide."""

import pytest
from fastapi.testclient import TestClient

WORKER = {"X-App-Token": "dev-only-worker-token-not-for-prod"}


@pytest.fixture(autouse=True)
def _record_dispatches(monkeypatch: pytest.MonkeyPatch) -> list[str]:
    dispatched: list[str] = []
    for name in ("dispatch_classification", "dispatch_entity_extraction", "dispatch_agent_execution"):
        monkeypatch.setattr(f"app.routers.dossiers.{name}", lambda *args, _n=name: dispatched.append(_n))
    monkeypatch.setattr("app.routers.internal.dispatch_document_summary", lambda *args: None)
    monkeypatch.setattr("app.routers.internal.dispatch_index_document", lambda *args: None)
    return dispatched


def _dossier_with_a_document(client: TestClient) -> tuple[str, str]:
    analyse = client.post("/api/analyses", json={"name": "Sans texte", "description": "t"}).json()
    dossier_id = client.post("/api/dossiers", json={"name": "Sans texte", "analyse_id": analyse["id"]}).json()["id"]
    client.post(f"/api/dossiers/{dossier_id}/documents", files=[("files", ("vide.pdf", b"x", "application/pdf"))])
    document_id = client.get(f"/api/dossiers/{dossier_id}").json()["documents"][0]["id"]
    return dossier_id, document_id


def test_a_dossier_whose_documents_have_no_text_ends_at_once_with_a_warning(
    client: TestClient, _record_dispatches: list[str]
) -> None:
    dossier_id, document_id = _dossier_with_a_document(client)
    client.put(f"/api/internal/documents/{document_id}/extraction-status", json={"status": "terminé"}, headers=WORKER)

    launched = client.post(f"/api/dossiers/{dossier_id}/launch").json()

    assert launched["status"] == "terminé"
    assert launched["execution_steps"] and all(step["status"] == "terminé" for step in launched["execution_steps"])
    assert _record_dispatches == []


def test_a_dossier_whose_extraction_is_still_running_launches_normally(
    client: TestClient, _record_dispatches: list[str]
) -> None:
    dossier_id, _ = _dossier_with_a_document(client)

    launched = client.post(f"/api/dossiers/{dossier_id}/launch").json()

    assert launched["status"] == "en_cours"
    assert "dispatch_classification" in _record_dispatches


def test_a_document_with_text_launches_normally(client: TestClient, _record_dispatches: list[str]) -> None:
    dossier_id, document_id = _dossier_with_a_document(client)
    client.post(
        f"/api/internal/documents/{document_id}/pages", json={"page_number": 1, "content": "Du texte."}, headers=WORKER
    )
    client.put(f"/api/internal/documents/{document_id}/extraction-status", json={"status": "terminé"}, headers=WORKER)

    launched = client.post(f"/api/dossiers/{dossier_id}/launch").json()

    assert launched["status"] == "en_cours"
    assert "dispatch_agent_execution" in _record_dispatches
