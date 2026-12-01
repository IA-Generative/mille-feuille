import uuid

from fastapi.testclient import TestClient
from sqlalchemy import select

from app.db import async_session_factory
from app.models.dossier import SuggestionStatus
from app.models.reference_set import ReferenceSetPage, ReferenceSetResult, ReferenceSetVersion
from app.repositories.dossier_repository import DossierRepository
from tests.agent_support import deposit_message


def _create_analyse(client: TestClient, name: str = "Analyse dossier test") -> str:
    return client.post("/api/analyses", json={"name": name, "description": "Test"}).json()["id"]


def test_dossier_requires_an_existing_analyse(client: TestClient) -> None:
    response = client.post(
        "/api/dossiers",
        json={"name": "Dossier orphelin", "analyse_id": str(uuid.uuid4())},
    )
    assert response.status_code == 400


def test_list_dossiers_is_paginated(client: TestClient) -> None:
    analyse_id = _create_analyse(client, "Analyse pagination dossiers")
    for i in range(5):
        client.post(
            "/api/dossiers",
            json={"name": f"Dossier pagination {i}", "analyse_id": analyse_id},
        )

    first_page = client.get("/api/dossiers", params={"page": 1, "page_size": 2}).json()
    assert len(first_page["items"]) == 2
    assert first_page["page"] == 1
    assert first_page["page_size"] == 2
    assert first_page["total"] >= 5

    second_page = client.get("/api/dossiers", params={"page": 2, "page_size": 2}).json()
    first_ids = {d["id"] for d in first_page["items"]}
    second_ids = {d["id"] for d in second_page["items"]}
    assert first_ids.isdisjoint(second_ids)


def test_create_dossier_and_launch_lifecycle(client: TestClient) -> None:
    analyse_id = _create_analyse(client)

    dossier = client.post("/api/dossiers", json={"name": "Dossier 2026-0001", "analyse_id": analyse_id}).json()
    assert dossier["status"] == "en_attente"
    assert dossier["analyse_version"] == "v1"

    dossier = client.post(f"/api/dossiers/{dossier['id']}/launch").json()
    assert dossier["status"] == "en_cours"
    assert dossier["started_at"] is not None
    kinds = {step["kind"] for step in dossier["execution_steps"]}
    assert kinds == {"classification", "extraction"}

    dossier = client.post(f"/api/dossiers/{dossier['id']}/stop").json()
    assert dossier["status"] == "arrêté"
    assert dossier["ended_at"] is not None


def test_launch_adds_one_step_per_agent(client: TestClient) -> None:
    analyse_id = _create_analyse(client, "Analyse avec agent")
    client.post(
        f"/api/analyses/{analyse_id}/agents",
        json={
            "name": "Cohérence",
            "prompt": "Vérifie la cohérence.",
            "tools": [],
            "output": True,
        },
    )

    dossier = client.post("/api/dossiers", json={"name": "Dossier avec agent", "analyse_id": analyse_id}).json()
    dossier = client.post(f"/api/dossiers/{dossier['id']}/launch").json()

    agent_steps = [step for step in dossier["execution_steps"] if step["kind"] == "agent"]
    assert len(agent_steps) == 1
    assert agent_steps[0]["label"] == "Cohérence"


def test_document_upload_and_label(client: TestClient) -> None:
    analyse_id = _create_analyse(client, "Analyse documents")
    dossier = client.post("/api/dossiers", json={"name": "Dossier documents", "analyse_id": analyse_id}).json()

    dossier = client.post(
        f"/api/dossiers/{dossier['id']}/documents",
        files=[("files", ("cni_recto.jpg", b"fake-bytes", "image/jpeg"))],
    ).json()
    document = dossier["documents"][0]
    assert document["name"] == "cni_recto.jpg"
    assert document["mimetype"] == "image/jpeg"
    assert document["s3_key"].startswith(f"dossiers/{dossier['id']}/")
    assert document["label"] is None

    updated = client.put(
        f"/api/dossiers/{dossier['id']}/documents/{document['id']}/label",
        json={"label": "CNI"},
    ).json()
    assert updated["label"] == "CNI"


def test_document_upload_dispatches_text_extraction(client: TestClient, monkeypatch) -> None:
    dispatched: list[str] = []
    monkeypatch.setattr("app.routers.dossiers.dispatch_text_extraction", dispatched.append)

    analyse_id = _create_analyse(client, "Analyse dispatch")
    dossier = client.post("/api/dossiers", json={"name": "Dossier dispatch", "analyse_id": analyse_id}).json()
    dossier = client.post(
        f"/api/dossiers/{dossier['id']}/documents",
        files=[("files", ("cni.pdf", b"fake-bytes", "application/pdf"))],
    ).json()
    document = dossier["documents"][0]

    assert document["text_extraction_status"] == "en_attente"
    assert document["text_extraction_error"] is None
    assert dispatched == [document["id"]]


def test_internal_set_extraction_status(client: TestClient) -> None:
    analyse_id = _create_analyse(client, "Analyse statut extraction")
    dossier = client.post("/api/dossiers", json={"name": "Dossier statut", "analyse_id": analyse_id}).json()
    dossier = client.post(
        f"/api/dossiers/{dossier['id']}/documents",
        files=[("files", ("cni.pdf", b"fake-bytes", "application/pdf"))],
    ).json()
    document_id = dossier["documents"][0]["id"]
    headers = {"X-App-Token": "dev-only-worker-token-not-for-prod"}

    started = client.put(
        f"/api/internal/documents/{document_id}/extraction-status",
        json={"status": "en_cours"},
        headers=headers,
    ).json()
    assert started["text_extraction_status"] == "en_cours"

    failed = client.put(
        f"/api/internal/documents/{document_id}/extraction-status",
        json={"status": "échec", "error": "PDF corrompu"},
        headers=headers,
    ).json()
    assert failed["text_extraction_status"] == "échec"
    assert failed["text_extraction_error"] == "PDF corrompu"


def test_internal_get_document_returns_s3_key_for_worker(client: TestClient) -> None:
    analyse_id = _create_analyse(client, "Analyse document interne")
    dossier = client.post("/api/dossiers", json={"name": "Dossier interne", "analyse_id": analyse_id}).json()
    dossier = client.post(
        f"/api/dossiers/{dossier['id']}/documents",
        files=[("files", ("cni.pdf", b"fake-bytes", "application/pdf"))],
    ).json()
    document = dossier["documents"][0]

    response = client.get(
        f"/api/internal/documents/{document['id']}",
        headers={"X-App-Token": "dev-only-worker-token-not-for-prod"},
    )
    assert response.status_code == 200
    body = response.json()
    assert body["id"] == document["id"]
    assert body["s3_key"] == document["s3_key"]
    assert body["mimetype"] == "application/pdf"
    assert body["pages"] == []


def test_conversation_and_message_lifecycle(client: TestClient) -> None:
    analyse_id = _create_analyse(client, "Analyse conversation")
    dossier = client.post("/api/dossiers", json={"name": "Dossier chat", "analyse_id": analyse_id}).json()
    dossier_id = dossier["id"]

    conversation = client.post(f"/api/dossiers/{dossier_id}/conversations").json()
    assert conversation["dossier_id"] == dossier_id
    assert conversation["user_id"] == "dev-user"
    assert "messages" not in conversation
    messages_url = f"/api/dossiers/{dossier_id}/conversations/{conversation['id']}/messages"
    assert client.get(messages_url).json() == {"items": [], "has_more": False}

    message = client.post(messages_url, json={"content": "Quel est le statut du dossier ?"}).json()
    assert message["role"] == "user"
    assert message["content"] == "Quel est le statut du dossier ?"
    assert [m["id"] for m in client.get(messages_url).json()["items"]] == [message["id"]]

    listed = client.get(f"/api/dossiers/{dossier_id}/conversations").json()["items"]
    assert len(listed) == 1
    assert listed[0]["id"] == conversation["id"]


def test_create_conversation_is_idempotent_per_user(client: TestClient) -> None:
    # "Aller sur un dossier" crée une conversation une seule fois par
    # utilisateur : cliquer/recharger plusieurs fois ne doit pas en
    # dupliquer une nouvelle à chaque fois.
    analyse_id = _create_analyse(client, "Analyse conversation idempotente")
    dossier_id = client.post("/api/dossiers", json={"name": "Dossier idempotent", "analyse_id": analyse_id}).json()[
        "id"
    ]

    first = client.post(f"/api/dossiers/{dossier_id}/conversations").json()
    second = client.post(f"/api/dossiers/{dossier_id}/conversations").json()
    assert first["id"] == second["id"]

    listed = client.get(f"/api/dossiers/{dossier_id}/conversations").json()["items"]
    assert len(listed) == 1


def test_conversation_is_private_to_its_user(client: TestClient) -> None:
    """Une conversation appartient à un (dossier, utilisateur) : un autre
    utilisateur ne doit ni la voir dans sa liste, ni pouvoir y écrire, même
    en connaissant son id."""
    from app.core.security.factory import RequestContext, get_current_user
    from app.main import app

    analyse_id = _create_analyse(client, "Analyse conversation privée")
    dossier_id = client.post("/api/dossiers", json={"name": "Dossier privé", "analyse_id": analyse_id}).json()["id"]

    owner_conversation = client.post(f"/api/dossiers/{dossier_id}/conversations").json()
    client.post(
        f"/api/dossiers/{dossier_id}/conversations/{owner_conversation['id']}/messages",
        json={"content": "Message du propriétaire"},
    )

    def as_other_user() -> RequestContext:
        return RequestContext(
            user_id="other-user", email="other@example.com", roles=[], is_admin=False, groups=["/dev-tests"]
        )

    app.dependency_overrides[get_current_user] = as_other_user
    try:
        # Pas dans la liste de l'autre utilisateur...
        other_listed = client.get(f"/api/dossiers/{dossier_id}/conversations").json()["items"]
        assert other_listed == []

        # ...et une nouvelle conversation pour cet utilisateur, pas la même.
        other_conversation = client.post(f"/api/dossiers/{dossier_id}/conversations").json()
        assert other_conversation["id"] != owner_conversation["id"]
        assert other_conversation["user_id"] == "other-user"

        # Impossible d'écrire dans celle du propriétaire en devinant son id.
        response = client.post(
            f"/api/dossiers/{dossier_id}/conversations/{owner_conversation['id']}/messages",
            json={"content": "Tentative d'intrusion"},
        )
        assert response.status_code == 404
    finally:
        del app.dependency_overrides[get_current_user]

    # Le message de l'autre utilisateur n'a pas fuité dans la conversation du propriétaire.
    owner_view = client.get(f"/api/dossiers/{dossier_id}/conversations").json()["items"]
    assert len(owner_view) == 1
    owner_messages = client.get(f"/api/dossiers/{dossier_id}/conversations/{owner_view[0]['id']}/messages").json()[
        "items"
    ]
    assert [m["content"] for m in owner_messages] == ["Message du propriétaire"]


def test_conversation_model_can_be_chosen(client: TestClient) -> None:
    analyse_id = _create_analyse(client, "Analyse modèle conversation")
    dossier_id = client.post("/api/dossiers", json={"name": "Dossier modèle", "analyse_id": analyse_id}).json()["id"]

    conversation = client.post(f"/api/dossiers/{dossier_id}/conversations").json()
    assert conversation["model"] is None

    updated = client.put(
        f"/api/dossiers/{dossier_id}/conversations/{conversation['id']}/model",
        json={"model": "gpt-4o"},
    ).json()
    assert updated["model"] == "gpt-4o"

    listed = client.get(f"/api/dossiers/{dossier_id}/conversations").json()["items"]
    assert listed[0]["model"] == "gpt-4o"


def test_delete_conversation_only_removes_the_conversation(client: TestClient) -> None:
    """Supprimer une conversation ne doit toucher qu'elle (et ses messages) :
    le dossier et ses documents restent intacts."""
    analyse_id = _create_analyse(client, "Analyse suppression conversation")
    dossier_id = client.post("/api/dossiers", json={"name": "Dossier à garder", "analyse_id": analyse_id}).json()["id"]
    client.post(
        f"/api/dossiers/{dossier_id}/documents",
        files={"files": ("note.txt", b"contenu", "text/plain")},
    )

    conversation = client.post(f"/api/dossiers/{dossier_id}/conversations").json()
    client.post(
        f"/api/dossiers/{dossier_id}/conversations/{conversation['id']}/messages",
        json={"content": "Un message"},
    )

    response = client.delete(f"/api/dossiers/{dossier_id}/conversations/{conversation['id']}")
    assert response.status_code == 204

    assert client.get(f"/api/dossiers/{dossier_id}/conversations").json()["items"] == []

    dossier = client.get(f"/api/dossiers/{dossier_id}").json()
    assert dossier["id"] == dossier_id
    assert len(dossier["documents"]) == 1


def test_delete_conversation_is_private_to_its_user(client: TestClient) -> None:
    """Un autre utilisateur ne doit pas pouvoir supprimer la conversation
    d'un autre, même en devinant son id."""
    from app.core.security.factory import RequestContext, get_current_user
    from app.main import app

    analyse_id = _create_analyse(client, "Analyse suppression privée")
    dossier_id = client.post("/api/dossiers", json={"name": "Dossier privé 2", "analyse_id": analyse_id}).json()["id"]
    owner_conversation = client.post(f"/api/dossiers/{dossier_id}/conversations").json()

    def as_other_user() -> RequestContext:
        return RequestContext(
            user_id="other-user", email="other@example.com", roles=[], is_admin=False, groups=["/dev-tests"]
        )

    app.dependency_overrides[get_current_user] = as_other_user
    try:
        response = client.delete(f"/api/dossiers/{dossier_id}/conversations/{owner_conversation['id']}")
        assert response.status_code == 404
    finally:
        del app.dependency_overrides[get_current_user]

    owner_view = client.get(f"/api/dossiers/{dossier_id}/conversations").json()["items"]
    assert len(owner_view) == 1
    assert owner_view[0]["id"] == owner_conversation["id"]


INTERNAL_HEADERS = {"X-App-Token": "dev-only-worker-token-not-for-prod"}


def test_internal_routes_require_app_token(client: TestClient) -> None:
    response = client.post(f"/api/internal/execution-steps/{uuid.uuid4()}/logs", json={"message": "hello"})
    assert response.status_code in (401, 422)  # 422 si le header est simplement absent

    response = client.post(
        f"/api/internal/execution-steps/{uuid.uuid4()}/logs",
        json={"message": "hello"},
        headers={"X-App-Token": "not-a-valid-token"},
    )
    assert response.status_code == 401


def test_execution_step_logs_and_completion(client: TestClient) -> None:
    analyse_id = _create_analyse(client, "Analyse logs")
    dossier = client.post("/api/dossiers", json={"name": "Dossier logs", "analyse_id": analyse_id}).json()
    dossier = client.post(f"/api/dossiers/{dossier['id']}/launch").json()
    step_id = dossier["execution_steps"][0]["id"]

    step = client.post(
        f"/api/internal/execution-steps/{step_id}/logs",
        json={"level": "info", "message": "Lecture du document..."},
        headers=INTERNAL_HEADERS,
    ).json()
    assert len(step["logs"]) == 1
    assert step["logs"][0]["message"] == "Lecture du document..."

    step = client.post(
        f"/api/internal/execution-steps/{step_id}/complete",
        json={"status": "terminé", "output": "CNI (confiance : 96%)"},
        headers=INTERNAL_HEADERS,
    ).json()
    assert step["status"] == "terminé"
    assert step["output"] == "CNI (confiance : 96%)"
    assert step["ended_at"] is not None


def _create_page(client: TestClient, document_id: str, page_number: int, content: str) -> dict:
    return client.post(
        f"/api/internal/documents/{document_id}/pages",
        json={
            "page_number": page_number,
            "width": 1000,
            "height": 1400,
            "content": content,
        },
        headers=INTERNAL_HEADERS,
    ).json()


def _create_bbox(client: TestClient, page_id: str, **coords) -> dict:
    return client.post(
        f"/api/internal/pages/{page_id}/bounding-boxes",
        json=coords,
        headers=INTERNAL_HEADERS,
    ).json()


def test_page_screenshot_is_relayed_through_the_backend(client: TestClient) -> None:
    from app.connectors import s3_connector

    analyse_id = _create_analyse(client, "Analyse capture")
    dossier = client.post("/api/dossiers", json={"name": "Dossier capture", "analyse_id": analyse_id}).json()
    dossier = client.post(
        f"/api/dossiers/{dossier['id']}/documents",
        files=[("files", ("cni.pdf", b"fake-bytes", "application/pdf"))],
    ).json()
    document_id = dossier["documents"][0]["id"]

    page_without_screenshot = client.post(
        f"/api/internal/documents/{document_id}/pages",
        json={"page_number": 1},
        headers=INTERNAL_HEADERS,
    ).json()
    assert page_without_screenshot["has_screenshot"] is False
    response = client.get(
        f"/api/dossiers/{dossier['id']}/documents/{document_id}/pages/{page_without_screenshot['id']}/screenshot"
    )
    assert response.status_code == 404

    screenshot_key = f"screenshots/{document_id}/page-1.png"
    s3_connector.upload(screenshot_key, b"fake-png-bytes", "image/png")
    page = client.post(
        f"/api/internal/documents/{document_id}/pages",
        json={"page_number": 2, "screenshot_key": screenshot_key},
        headers=INTERNAL_HEADERS,
    ).json()
    assert page["has_screenshot"] is True
    # Ni la clé S3 ni une URL signée ne sont exposées : juste un booléen.
    assert "screenshot_key" not in page

    response = client.get(f"/api/dossiers/{dossier['id']}/documents/{document_id}/pages/{page['id']}/screenshot")
    assert response.status_code == 200
    assert response.content == b"fake-png-bytes"
    assert response.headers["content-type"] == "image/png"


def test_document_page_view_exposes_text_and_boxes(client: TestClient) -> None:
    analyse_id = _create_analyse(client, "Analyse lecture page")
    dossier = client.post("/api/dossiers", json={"name": "Dossier lecture page", "analyse_id": analyse_id}).json()
    dossier = client.post(
        f"/api/dossiers/{dossier['id']}/documents",
        files=[("files", ("cni.pdf", b"fake-bytes", "application/pdf"))],
    ).json()
    document_id = dossier["documents"][0]["id"]
    page = _create_page(client, document_id, 3, "REPUBLIQUE FRANCAISE Carte nationale d'identité")
    bbox = _create_bbox(client, page["id"], x_min=0.1, y_min=0.2, x_max=0.6, y_max=0.3)

    view = client.get(f"/api/dossiers/{dossier['id']}/documents/{document_id}/pages/{page['id']}").json()
    assert view["page_number"] == 3
    assert view["content"] == "REPUBLIQUE FRANCAISE Carte nationale d'identité"
    assert view["document_name"] == "cni.pdf"
    assert view["has_screenshot"] is False
    assert [(b["id"], b["document_page_id"]) for b in view["bounding_boxes"]] == [(bbox["id"], page["id"])]

    missing = client.get(
        f"/api/dossiers/{dossier['id']}/documents/{document_id}/pages/00000000-0000-0000-0000-000000000000"
    )
    assert missing.status_code == 404


def test_classification_prediction_linked_to_one_page_and_label(
    client: TestClient,
) -> None:
    analyse_id = _create_analyse(client, "Analyse classification")
    analyse = client.get(f"/api/analyses/{analyse_id}").json()
    label = client.put(
        f"/api/analyses/{analyse_id}/classification/labels",
        json={"labels": [{"name": "CNI", "definition": "Carte nationale d'identité."}]},
    ).json()["classification"]["labels"][0]

    dossier = client.post(
        "/api/dossiers",
        json={"name": "Dossier classification", "analyse_id": analyse_id},
    ).json()
    dossier = client.post(
        f"/api/dossiers/{dossier['id']}/documents",
        files=[("files", ("cni.pdf", b"fake-bytes", "application/pdf"))],
    ).json()
    document_id = dossier["documents"][0]["id"]

    page = _create_page(client, document_id, 1, "REPUBLIQUE FRANCAISE ...")
    assert page["predictions"] == []
    bbox = _create_bbox(client, page["id"], x_min=0.1, y_min=0.1, x_max=0.9, y_max=0.5)

    prediction = client.post(
        f"/api/internal/pages/{page['id']}/predictions",
        json={
            "kind": "label",
            "name": "CNI",
            "value": "CNI",
            "confidence": 0.96,
            "label_definition_id": label["id"],
            "bounding_box_ids": [bbox["id"]],
        },
        headers=INTERNAL_HEADERS,
    ).json()
    # Une classification reste "simplement liée à une page" : l'ensemble n'a
    # qu'un seul élément.
    assert [p["id"] for p in prediction["pages"]] == [page["id"]]
    assert [b["id"] for b in prediction["bounding_boxes"]] == [bbox["id"]]
    assert prediction["label_definition_id"] == label["id"]
    assert prediction["entity_definition_id"] is None
    assert prediction["validations"] == []
    assert analyse["id"] == analyse_id  # sanity: le label créé plus haut appartient bien à cette analyse

    dossier = client.get(f"/api/dossiers/{dossier['id']}").json()
    fetched_page = dossier["documents"][0]["pages"][0]
    assert fetched_page["predictions"][0]["name"] == "CNI"
    # La bbox de la prédiction est aussi rattachée à la page (nouvelle table
    # dédiée) : même bbox visible aux deux endroits.
    assert [b["id"] for b in fetched_page["bounding_boxes"]] == [bbox["id"]]

    validated = client.put(
        f"/api/dossiers/{dossier['id']}/documents/{document_id}/pages/{page['id']}"
        f"/predictions/{prediction['id']}/validations",
        json={
            "status": "corrigé",
            "corrected_value": "Carte Nationale d'Identité",
            "bounding_box": {"x_min": 0.12, "y_min": 0.1, "x_max": 0.9, "y_max": 0.5},
        },
    ).json()
    assert validated["status"] == "corrigé"
    assert validated["corrected_value"] == "Carte Nationale d'Identité"
    assert validated["validator_user_id"] == "dev-user"
    # La correction crée sa propre bbox, distincte de celle de la prédiction
    # d'origine (l'historique reste intact).
    assert validated["bounding_box"]["id"] != bbox["id"]
    assert validated["bounding_box"]["x_min"] == 0.12


def test_entity_prediction_can_span_several_pages_and_bboxes(
    client: TestClient,
) -> None:
    analyse_id = _create_analyse(client, "Analyse extraction")
    entity = client.put(
        f"/api/analyses/{analyse_id}/extraction/entities",
        json={"entities": [{"name": "adresse", "definition": "Adresse postale.", "type": "texte"}]},
    ).json()["extraction"]["entities"][0]

    dossier = client.post("/api/dossiers", json={"name": "Dossier extraction", "analyse_id": analyse_id}).json()
    dossier = client.post(
        f"/api/dossiers/{dossier['id']}/documents",
        files=[("files", ("avis.pdf", b"fake-bytes", "application/pdf"))],
    ).json()
    document_id = dossier["documents"][0]["id"]

    page1 = _create_page(client, document_id, 1, "... suite page suivante")
    page2 = _create_page(client, document_id, 2, "12 rue de la République, 75011 Paris")
    bbox1 = _create_bbox(client, page1["id"], x_min=0.1, y_min=0.8, x_max=0.9, y_max=0.95)
    bbox2 = _create_bbox(client, page2["id"], x_min=0.1, y_min=0.05, x_max=0.9, y_max=0.2)

    prediction = client.post(
        f"/api/internal/pages/{page1['id']}/predictions",
        json={
            "kind": "entity",
            "name": "adresse",
            "value": "12 rue de la République, 75011 Paris",
            "entity_definition_id": entity["id"],
            "page_ids": [page2["id"]],
            "bounding_box_ids": [bbox1["id"], bbox2["id"]],
        },
        headers=INTERNAL_HEADERS,
    ).json()
    assert {p["id"] for p in prediction["pages"]} == {page1["id"], page2["id"]}
    assert {b["id"] for b in prediction["bounding_boxes"]} == {bbox1["id"], bbox2["id"]}
    assert prediction["entity_definition_id"] == entity["id"]
    assert prediction["label_definition_id"] is None

    # La prédiction apparaît sur ses deux pages, pas seulement la première.
    dossier = client.get(f"/api/dossiers/{dossier['id']}").json()
    pages = dossier["documents"][0]["pages"]
    assert all(prediction["id"] in [p["id"] for p in page["predictions"]] for page in pages)


def test_dossier_results_paginated_with_breakdown_per_file(client: TestClient) -> None:
    analyse_id = _create_analyse(client, "Analyse résultats")
    dossier = client.post("/api/dossiers", json={"name": "Dossier résultats", "analyse_id": analyse_id}).json()
    dossier = client.post(
        f"/api/dossiers/{dossier['id']}/documents",
        files=[
            ("files", ("a.pdf", b"fake-bytes", "application/pdf")),
            ("files", ("b.pdf", b"fake-bytes", "application/pdf")),
        ],
    ).json()
    dossier_id = dossier["id"]
    doc_a, doc_b = (d["id"] for d in sorted(dossier["documents"], key=lambda d: d["name"]))
    a1, a2 = _create_page(client, doc_a, 1, "a1"), _create_page(client, doc_a, 2, "a2")
    b1 = _create_page(client, doc_b, 1, "b1")

    def predict(page: dict, kind: str, name: str, value: str, **extra) -> None:
        response = client.post(
            f"/api/internal/pages/{page['id']}/predictions",
            json={"kind": kind, "name": name, "value": value, "confidence": 0.9, **extra},
            headers=INTERNAL_HEADERS,
        )
        assert response.status_code == 201, response.text

    predict(a1, "label", "CNI", "CNI")
    predict(a2, "label", "RIB", "RIB")
    predict(b1, "label", "CNI", "CNI")
    bbox = _create_bbox(client, a1["id"], x_min=0.1, y_min=0.2, x_max=0.6, y_max=0.3)
    predict(a1, "entity", "adresse", "12 rue X", page_ids=[a2["id"]], bounding_box_ids=[bbox["id"]])
    predict(b1, "entity", "nom", "Dupont")

    breakdown = client.get(f"/api/dossiers/{dossier_id}/results/breakdown").json()
    assert [
        (r["document_name"], r["page_count"], r["classified_page_count"], r["entity_count"]) for r in breakdown
    ] == [
        ("a.pdf", 2, 2, 1),
        ("b.pdf", 1, 1, 1),
    ]

    first = client.get(f"/api/dossiers/{dossier_id}/results", params={"kind": "label", "page_size": 2}).json()
    assert (first["total"], first["pages"], len(first["items"])) == (3, 2, 2)
    second = client.get(
        f"/api/dossiers/{dossier_id}/results", params={"kind": "label", "page_size": 2, "page": 2}
    ).json()
    assert len(second["items"]) == 1
    labels = first["items"] + second["items"]
    assert sorted((r["document_name"], r["name"]) for r in labels) == [
        ("a.pdf", "CNI"),
        ("a.pdf", "RIB"),
        ("b.pdf", "CNI"),
    ]

    entities = client.get(f"/api/dossiers/{dossier_id}/results", params={"kind": "entity"}).json()
    address = next(r for r in entities["items"] if r["name"] == "adresse")
    assert (address["document_name"], [p["page_number"] for p in address["pages"]], address["value"]) == (
        "a.pdf",
        [1, 2],
        "12 rue X",
    )
    assert [(b["id"], b["document_page_id"]) for b in address["bounding_boxes"]] == [(bbox["id"], a1["id"])]
    assert entities["total"] == 2


def test_assistant_message_with_sources(client: TestClient) -> None:
    analyse_id = _create_analyse(client, "Analyse sources")
    dossier = client.post("/api/dossiers", json={"name": "Dossier sources", "analyse_id": analyse_id}).json()
    dossier_id = dossier["id"]
    dossier = client.post(
        f"/api/dossiers/{dossier_id}/documents",
        files=[("files", ("cni.pdf", b"fake-bytes", "application/pdf"))],
    ).json()
    document_id = dossier["documents"][0]["id"]
    page = _create_page(client, document_id, 1, "REPUBLIQUE FRANCAISE ...")
    bbox = _create_bbox(client, page["id"], x_min=0.1, y_min=0.1, x_max=0.9, y_max=0.5)
    conversation = client.post(f"/api/dossiers/{dossier_id}/conversations").json()

    message = deposit_message(
        client,
        conversation["id"],
        {
            "content": "Le document est une CNI.",
            "sources": [
                # À minima : le document entier.
                {"dossier_document_id": document_id, "excerpt": "REPUBLIQUE FRANCAISE"},
                # Plus précis : un ensemble de pages, ou de bbox.
                {"dossier_document_id": document_id, "page_ids": [page["id"]]},
                {"dossier_document_id": document_id, "bounding_box_ids": [bbox["id"]]},
            ],
        },
    ).json()
    assert message["role"] == "assistant"
    assert len(message["sources"]) == 3
    assert message["sources"][0]["dossier_document_id"] == document_id
    assert message["sources"][0]["pages"] == []
    assert [p["id"] for p in message["sources"][1]["pages"]] == [page["id"]]
    assert [b["id"] for b in message["sources"][2]["bounding_boxes"]] == [bbox["id"]]


def test_execution_stream_sends_terminal_state(client: TestClient) -> None:
    analyse_id = _create_analyse(client, "Analyse SSE")
    dossier = client.post("/api/dossiers", json={"name": "Dossier SSE", "analyse_id": analyse_id}).json()
    dossier = client.post(f"/api/dossiers/{dossier['id']}/launch").json()
    for step in dossier["execution_steps"]:
        client.post(
            f"/api/internal/execution-steps/{step['id']}/complete",
            json={"status": "terminé", "output": "ok"},
            headers=INTERNAL_HEADERS,
        )
    # Compléter la dernière étape fait passer le Dossier lui-même à
    # "terminé" (toutes les étapes sont dans un état terminal).
    dossier = client.get(f"/api/dossiers/{dossier['id']}").json()
    assert dossier["status"] == "terminé"

    with client.stream("GET", f"/api/dossiers/{dossier['id']}/stream") as response:
        assert response.status_code == 200
        body = "".join(response.iter_text())
    assert "execution-update" in body
    assert "termin" in body  # "terminé", échappé ou non selon l'encodage JSON


def _create_conversation_with_message(client: TestClient, dossier_name: str) -> tuple[str, str, str]:
    analyse_id = _create_analyse(client, f"Analyse {dossier_name}")
    dossier_id = client.post("/api/dossiers", json={"name": dossier_name, "analyse_id": analyse_id}).json()["id"]
    conversation = client.post(f"/api/dossiers/{dossier_id}/conversations").json()
    message = client.post(
        f"/api/dossiers/{dossier_id}/conversations/{conversation['id']}/messages",
        json={"content": "Un message"},
    ).json()
    return dossier_id, conversation["id"], message["id"]


def test_message_feedback_lifecycle(client: TestClient) -> None:
    dossier_id, conversation_id, message_id = _create_conversation_with_message(client, "Dossier retour")

    messages_url = f"/api/dossiers/{dossier_id}/conversations/{conversation_id}/messages"
    assert client.get(messages_url).json()["items"][0]["feedback"] is None

    message = client.put(
        f"/api/dossiers/{dossier_id}/conversations/{conversation_id}/messages/{message_id}/feedback",
        json={
            "value": "down",
            "reasons": ["incorrect_answer", "not_useful"],
            "comment": "Pas la bonne réponse",
        },
    ).json()
    feedback = message["feedback"]
    assert feedback["value"] == "down"
    assert sorted(feedback["reasons"]) == ["incorrect_answer", "not_useful"]
    assert feedback["comment"] == "Pas la bonne réponse"

    # Re-soumission : mise à jour du même retour, pas de doublon.
    message = client.put(
        f"/api/dossiers/{dossier_id}/conversations/{conversation_id}/messages/{message_id}/feedback",
        json={"value": "up"},
    ).json()
    feedback = message["feedback"]
    assert feedback["value"] == "up"
    assert feedback["reasons"] == []
    assert feedback["comment"] is None

    message = client.delete(
        f"/api/dossiers/{dossier_id}/conversations/{conversation_id}/messages/{message_id}/feedback"
    ).json()
    assert message["feedback"] is None
    assert client.get(messages_url).json()["items"][0]["feedback"] is None


def test_messages_are_paginated_by_cursor(client: TestClient) -> None:
    analyse_id = _create_analyse(client, "Analyse pagination messages")
    dossier_id = client.post("/api/dossiers", json={"name": "Dossier pagination", "analyse_id": analyse_id}).json()[
        "id"
    ]
    conversation = client.post(f"/api/dossiers/{dossier_id}/conversations").json()
    url = f"/api/dossiers/{dossier_id}/conversations/{conversation['id']}/messages"
    for index in range(5):
        client.post(url, json={"content": f"Message {index}"})

    # Sans curseur : les plus récents, en ordre chronologique.
    latest = client.get(url, params={"limit": 2}).json()
    assert [m["content"] for m in latest["items"]] == ["Message 3", "Message 4"]
    assert latest["has_more"] is True

    # Curseur : les messages qui précèdent le plus ancien déjà chargé.
    older = client.get(url, params={"limit": 2, "before": latest["items"][0]["id"]}).json()
    assert [m["content"] for m in older["items"]] == ["Message 1", "Message 2"]
    assert older["has_more"] is True

    oldest = client.get(url, params={"limit": 2, "before": older["items"][0]["id"]}).json()
    assert [m["content"] for m in oldest["items"]] == ["Message 0"]
    assert oldest["has_more"] is False


def test_feedback_is_private_to_its_user(client: TestClient) -> None:
    from app.core.security.factory import RequestContext, get_current_user
    from app.main import app

    dossier_id, conversation_id, message_id = _create_conversation_with_message(client, "Dossier retour privé")

    def as_other_user() -> RequestContext:
        return RequestContext(
            user_id="other-user", email="other@example.com", roles=[], is_admin=False, groups=["/dev-tests"]
        )

    app.dependency_overrides[get_current_user] = as_other_user
    try:
        response = client.put(
            f"/api/dossiers/{dossier_id}/conversations/{conversation_id}/messages/{message_id}/feedback",
            json={"value": "up"},
        )
        assert response.status_code == 404
    finally:
        del app.dependency_overrides[get_current_user]


# ---------------------------------------------------------------------------
# Issue #54 : « Dossier à ranger » — suggestion automatique d'analyse
# ---------------------------------------------------------------------------


def test_create_dossier_without_analyse(client: TestClient) -> None:
    """Un dossier peut être créé sans analyse (« à ranger »).
    Le statut de suggestion démarre à en_attente."""
    dossier = client.post("/api/dossiers", json={"name": "Dossier à ranger"}).json()
    assert dossier["analyse_id"] is None
    assert dossier["suggestion_status"] == "en_attente"
    assert dossier["suggested_analyses"] is None


def test_suggest_analysis_dispatches_celery_task(client: TestClient, monkeypatch) -> None:
    """POST /dossiers/{id}/suggest-analysis dispatche la tâche Celery."""
    dossier = client.post("/api/dossiers", json={"name": "Dossier suggestion"}).json()

    dispatched: list[str] = []
    monkeypatch.setattr("app.routers.dossiers.dispatch_analyse_suggestion", lambda d: dispatched.append(d))

    response = client.post(f"/api/dossiers/{dossier['id']}/suggest-analysis")
    assert response.status_code == 200
    assert dispatched == [dossier["id"]]


def test_assign_analyse_to_dossier(client: TestClient) -> None:
    """POST /dossiers/{id}/assign rattache une analyse valide à un dossier
    « à ranger » et récupère la version courante de l'analyse."""
    analyse_id = _create_analyse(client, "Analyse à rattacher")
    dossier = client.post("/api/dossiers", json={"name": "Dossier à assigner"}).json()
    assert dossier["analyse_id"] is None

    response = client.post(f"/api/dossiers/{dossier['id']}/assign", json={"analyse_id": analyse_id})
    assert response.status_code == 200
    body = response.json()
    assert body["analyse_id"] == analyse_id
    assert body["analyse_version"] == "v1"


def test_assign_analyse_404_for_unknown_dossier(client: TestClient) -> None:
    analyse_id = _create_analyse(client, "Analyse 404 assign")
    response = client.post(f"/api/dossiers/{uuid.uuid4()}/assign", json={"analyse_id": analyse_id})
    assert response.status_code == 404


def test_assign_analyse_400_for_unknown_analyse(client: TestClient) -> None:
    dossier = client.post("/api/dossiers", json={"name": "Dossier assign 400"}).json()
    response = client.post(f"/api/dossiers/{dossier['id']}/assign", json={"analyse_id": str(uuid.uuid4())})
    assert response.status_code == 400


def test_the_suggestion_status_carries_its_error(client: TestClient) -> None:
    dossier = client.post("/api/dossiers", json={"name": "Dossier statut suggestion"}).json()

    async def work(repository: DossierRepository) -> str:
        row = await repository.get(uuid.UUID(dossier["id"]))
        await repository.set_suggestion_status(row, SuggestionStatus.EN_COURS)
        started = (await repository.get(row.id)).suggestion_status
        await repository.set_suggestion_status(row, SuggestionStatus.ECHEC, "LLM indisponible")
        return started

    assert client.portal.call(_with_repository, work) == "en_cours"

    public = client.get(f"/api/dossiers/{dossier['id']}").json()
    assert public["suggestion_status"] == "échec"
    # L'erreur est stockée dans summary_error (canal d'erreur partagé) : l'endpoint public l'expose.
    assert public["summary_error"] == "LLM indisponible"


def test_deposited_suggestions_end_the_generation(client: TestClient) -> None:
    analyse_id = _create_analyse(client, "Analyse suggérée")
    dossier = client.post("/api/dossiers", json={"name": "Dossier dépôt suggestions"}).json()
    suggestions = [
        {"analyse_id": analyse_id, "name": "Analyse suggérée", "score": 0.92, "rationale": "Correspondance forte."},
        {"analyse_id": str(uuid.uuid4()), "name": "Autre analyse", "score": 0.45, "rationale": "Moins pertinent."},
    ]

    async def work(repository: DossierRepository) -> None:
        await repository.set_suggested_analyses(await repository.get(uuid.UUID(dossier["id"])), suggestions)

    client.portal.call(_with_repository, work)

    body = client.get(f"/api/dossiers/{dossier['id']}").json()
    assert body["suggestion_status"] == "terminé"
    assert len(body["suggested_analyses"]) == 2
    assert body["suggested_analyses"][0]["analyse_id"] == analyse_id
    assert body["suggested_analyses"][0]["score"] == 0.92


async def _with_repository(work):  # noqa: ANN001, ANN202
    """Exécute `work(repository)` sur la boucle de l'application, comme le font les travaux de l'agent."""
    async with async_session_factory() as db:
        return await work(DossierRepository(db))


def test_page_text_boxes_are_replaced_and_listed_in_reading_order(client: TestClient) -> None:
    analyse_id = _create_analyse(client, "Analyse texte positionné")
    dossier = client.post("/api/dossiers", json={"name": "Dossier texte", "analyse_id": analyse_id}).json()
    dossier = client.post(
        f"/api/dossiers/{dossier['id']}/documents",
        files=[("files", ("cni.pdf", b"fake-bytes", "application/pdf"))],
    ).json()
    page = _create_page(client, dossier["documents"][0]["id"], 1, "Nom : Dupont")
    url = f"/api/internal/pages/{page['id']}/text-boxes"
    word = {"text": "Dupont", "x_min": 0.3, "y_min": 0.1, "x_max": 0.5, "y_max": 0.12, "char_start": 6, "char_end": 12}
    line = {
        "text": "Nom : Dupont",
        "x_min": 0.1,
        "y_min": 0.1,
        "x_max": 0.5,
        "y_max": 0.12,
        "char_start": 0,
        "char_end": 12,
    }

    first = client.put(
        url, json=[{**line, "words": [word]}, {**line, "text": "autre", "char_start": None}], headers=INTERNAL_HEADERS
    )
    assert first.status_code == 200

    # Remplacement : une relance de l'extraction de texte ne duplique pas.
    client.put(url, json=[{**line, "words": [word]}], headers=INTERNAL_HEADERS)
    boxes = client.get(url, headers=INTERNAL_HEADERS).json()
    assert [box["text"] for box in boxes] == ["Nom : Dupont"]
    assert boxes[0]["position"] == 0
    assert (boxes[0]["char_start"], boxes[0]["char_end"]) == (0, 12)
    assert boxes[0]["words"] == [word]


def test_page_text_boxes_unknown_page_is_404(client: TestClient) -> None:
    unknown = "00000000-0000-0000-0000-000000000000"
    for call in (
        lambda: client.put(f"/api/internal/pages/{unknown}/text-boxes", json=[], headers=INTERNAL_HEADERS),
        lambda: client.get(f"/api/internal/pages/{unknown}/text-boxes", headers=INTERNAL_HEADERS),
    ):
        assert call().status_code == 404


def test_dossier_extractions_are_listed_page_by_page_with_their_own_boxes(client: TestClient) -> None:
    analyse_id = _create_analyse(client, "Analyse extractions par page")
    dossier = client.post("/api/dossiers", json={"name": "Dossier extractions", "analyse_id": analyse_id}).json()
    dossier = client.post(
        f"/api/dossiers/{dossier['id']}/documents",
        files=[("files", ("cni.pdf", b"fake-bytes", "application/pdf"))],
    ).json()
    document_id = dossier["documents"][0]["id"]
    page1 = _create_page(client, document_id, 1, "Nom : Dupont")
    page2 = _create_page(client, document_id, 2, "Dupont encore")
    bbox1 = _create_bbox(client, page1["id"], x_min=0.1, y_min=0.1, x_max=0.3, y_max=0.12)
    bbox2 = _create_bbox(client, page2["id"], x_min=0.5, y_min=0.2, x_max=0.7, y_max=0.22)
    client.post(
        f"/api/internal/pages/{page1['id']}/predictions",
        json={
            "kind": "entity",
            "name": "nom",
            "value": "Dupont",
            "page_ids": [page2["id"]],
            "bounding_box_ids": [bbox1["id"], bbox2["id"]],
        },
        headers=INTERNAL_HEADERS,
    )

    documents = client.get(f"/api/dossiers/{dossier['id']}/extractions").json()

    assert [d["id"] for d in documents] == [document_id]
    pages = documents[0]["pages"]
    assert [p["page_number"] for p in pages] == [1, 2]
    assert [p["page_id"] for p in pages] == [page1["id"], page2["id"]]
    # L'entité couvre les deux pages et chacune ne porte que sa propre zone.
    assert [e["pages"] for p in pages for e in p["entities"]] == [[1, 2], [1, 2]]
    assert [[(b["x_min"], b["x_max"]) for b in p["entities"][0]["boxes"]] for p in pages] == [
        [(0.1, 0.3)],
        [(0.5, 0.7)],
    ]


def test_dossier_extractions_of_an_unknown_dossier_is_404(client: TestClient) -> None:
    assert client.get(f"/api/dossiers/{uuid.uuid4()}/extractions").status_code == 404


def test_step_logs_are_for_administrators_only(client: TestClient) -> None:
    analyse_id = _create_analyse(client, "Analyse journal")
    dossier = client.post("/api/dossiers", json={"name": "Dossier journal", "analyse_id": analyse_id}).json()
    step_id = client.post(f"/api/dossiers/{dossier['id']}/launch").json()["execution_steps"][0]["id"]
    client.post(
        f"/api/internal/execution-steps/{step_id}/logs",
        json={"level": "warning", "message": "Page 2 : sans texte"},
        headers=INTERNAL_HEADERS,
    )

    # Le dossier ne porte plus le journal, même pour un administrateur : il a sa propre route.
    assert all(s["logs"] == [] for s in client.get(f"/api/dossiers/{dossier['id']}").json()["execution_steps"])
    steps = {s["id"]: s for s in client.get(f"/api/dossiers/{dossier['id']}/logs").json()}
    assert [(log["level"], log["message"]) for log in steps[step_id]["logs"]] == [("warning", "Page 2 : sans texte")]

    from app.core.security.factory import RequestContext, get_current_user
    from app.main import app

    person = RequestContext(user_id="lecteur", email="", roles=[], is_admin=False, groups=["/dev-tests"])
    app.dependency_overrides[get_current_user] = lambda: person
    try:
        assert client.get(f"/api/dossiers/{dossier['id']}/logs").status_code == 403
    finally:
        app.dependency_overrides.pop(get_current_user, None)


def test_the_logs_of_the_last_three_executions_are_kept(client: TestClient) -> None:
    analyse_id = _create_analyse(client, "Analyse historique")
    dossier = client.post("/api/dossiers", json={"name": "Dossier historique", "analyse_id": analyse_id}).json()
    for run in range(1, 5):
        steps = client.post(f"/api/dossiers/{dossier['id']}/launch").json()["execution_steps"]
        client.post(
            f"/api/internal/execution-steps/{steps[0]['id']}/logs",
            json={"message": f"exécution {run}"},
            headers=INTERNAL_HEADERS,
        )
        client.post(f"/api/dossiers/{dossier['id']}/stop")

    history = client.get(f"/api/dossiers/{dossier['id']}/logs/history").json()
    # La quatrième est en place ; avec elle, les deux précédentes : trois en tout.
    messages = [[log["message"] for step in run["steps"] for log in step["logs"]] for run in history]
    assert messages == [["exécution 3"], ["exécution 2"]]


def test_the_text_extraction_of_a_document_is_journalled(client: TestClient) -> None:
    analyse_id = _create_analyse(client, "Analyse journal OCR")
    dossier = client.post("/api/dossiers", json={"name": "Dossier OCR", "analyse_id": analyse_id}).json()
    uploaded = client.post(
        f"/api/dossiers/{dossier['id']}/documents", files=[("files", ("scan.pdf", b"%PDF-1.4", "application/pdf"))]
    ).json()
    document_id = uploaded["documents"][0]["id"]
    status_url = f"/api/internal/documents/{document_id}/extraction-status"

    for attempt in range(1, 5):
        client.put(status_url, json={"status": "en_cours"}, headers=INTERNAL_HEADERS)
        client.post(
            f"/api/internal/documents/{document_id}/logs",
            json={"level": "warning", "message": f"essai {attempt}"},
            headers=INTERNAL_HEADERS,
        )
        client.put(status_url, json={"status": "échec", "error": "illisible"}, headers=INTERNAL_HEADERS)

    [logged] = client.get(f"/api/dossiers/{dossier['id']}/logs/documents").json()
    messages = [log["message"] for log in logged["logs"]]
    assert (logged["label"], logged["status"]) == ("scan.pdf", "échec")
    assert [m for m in messages if m.startswith("essai")] == ["essai 2", "essai 3", "essai 4"]
    assert messages[-1] == "illisible"


def test_an_entity_found_elsewhere_than_asked_is_flagged(client: TestClient) -> None:
    analyse_id = _create_analyse(client, "Analyse portée")
    dossier = client.post("/api/dossiers", json={"name": "Dossier portée", "analyse_id": analyse_id}).json()
    uploaded = client.post(
        f"/api/dossiers/{dossier['id']}/documents", files=[("files", ("cni.pdf", b"x", "application/pdf"))]
    ).json()
    document_id = uploaded["documents"][0]["id"]
    page = client.post(
        f"/api/internal/documents/{document_id}/pages",
        json={"page_number": 1, "content": "Dupont"},
        headers=INTERNAL_HEADERS,
    ).json()
    for value, in_scope in (("Dupont", True), ("Durand", False)):
        client.post(
            f"/api/internal/pages/{page['id']}/predictions",
            json={"kind": "entity", "name": "nom", "value": value, "in_scope": in_scope},
            headers=INTERNAL_HEADERS,
        )

    [document] = client.get(f"/api/dossiers/{dossier['id']}/extractions").json()
    assert {e["value"]: e["in_scope"] for e in document["pages"][0]["entities"]} == {"Dupont": True, "Durand": False}


def test_a_relaunch_hides_the_results_it_did_not_keep(client: TestClient) -> None:
    analyse_id = _create_analyse(client, "Analyse relance")
    dossier = client.post("/api/dossiers", json={"name": "Dossier relance", "analyse_id": analyse_id}).json()
    uploaded = client.post(
        f"/api/dossiers/{dossier['id']}/documents", files=[("files", ("cni.pdf", b"x", "application/pdf"))]
    ).json()
    document_id = uploaded["documents"][0]["id"]
    page = client.post(
        f"/api/internal/documents/{document_id}/pages",
        json={"page_number": 1, "content": "Dupont Durand"},
        headers=INTERNAL_HEADERS,
    ).json()

    def run(fingerprint: str, value: str | None) -> dict:
        client.post(f"/api/dossiers/{dossier['id']}/launch")
        unit = client.post(
            f"/api/internal/dossiers/{dossier['id']}/analysis-units",
            json={"kind": "extraction", "description": {}, "input_fingerprint": fingerprint},
            headers=INTERNAL_HEADERS,
        ).json()
        if value is not None:
            client.post(
                f"/api/internal/pages/{page['id']}/predictions",
                json={"kind": "entity", "name": "nom", "value": value, "unit_id": unit["id"]},
                headers=INTERNAL_HEADERS,
            )
        client.post(
            f"/api/internal/analysis-units/{unit['id']}/complete", json={"status": "terminé"}, headers=INTERNAL_HEADERS
        )
        client.post(f"/api/dossiers/{dossier['id']}/stop")
        return unit

    def shown() -> list[str]:
        [document] = client.get(f"/api/dossiers/{dossier['id']}/extractions").json()
        rows = client.get(f"/api/dossiers/{dossier['id']}/results", params={"kind": "entity"}).json()["items"]
        values = sorted(e["value"] for e in document["pages"][0]["entities"])
        assert sorted(r["value"] for r in rows) == values
        return values

    run("a" * 64, "Dupont")
    assert shown() == ["Dupont"]
    run("b" * 64, "Durand")  # entrées changées : l'ancienne valeur ne compte plus
    assert shown() == ["Durand"]
    assert run("b" * 64, None)["reused"] is True  # reprise : la valeur reste
    assert shown() == ["Durand"]


def test_validating_a_reused_result_changes_the_current_analysis(client: TestClient) -> None:
    analyse_id = _create_analyse(client, "Analyse validation reprise")
    dossier = client.post("/api/dossiers", json={"name": "Dossier validation", "analyse_id": analyse_id}).json()
    uploaded = client.post(
        f"/api/dossiers/{dossier['id']}/documents", files=[("files", ("cni.pdf", b"x", "application/pdf"))]
    ).json()
    document_id = uploaded["documents"][0]["id"]
    page = client.post(
        f"/api/internal/documents/{document_id}/pages",
        json={"page_number": 1, "content": "Dupont"},
        headers=INTERNAL_HEADERS,
    ).json()
    base = f"/api/dossiers/{dossier['id']}"

    def run() -> dict:
        client.post(f"{base}/launch")
        unit = client.post(
            f"/api/internal/dossiers/{dossier['id']}/analysis-units",
            json={"kind": "extraction", "description": {}, "input_fingerprint": "c" * 64},
            headers=INTERNAL_HEADERS,
        ).json()
        if not unit["reused"]:
            client.post(
                f"/api/internal/pages/{page['id']}/predictions",
                json={"kind": "entity", "name": "nom", "value": "Dupont", "unit_id": unit["id"]},
                headers=INTERNAL_HEADERS,
            )
        client.post(
            f"/api/internal/analysis-units/{unit['id']}/complete", json={"status": "terminé"}, headers=INTERNAL_HEADERS
        )
        client.post(f"{base}/stop")
        return unit

    def values(analysis_id: str) -> list[str]:
        analysis = client.get(f"{base}/analyses-dossier/{analysis_id}").json()
        return [e["retained_version"]["value"]["value"] for e in analysis["elements"]]

    def shown_prediction() -> dict:
        [document] = client.get(base).json()["documents"]
        [prediction] = document["pages"][0]["predictions"]
        return prediction

    run()
    assert run()["reused"] is True
    latest, first = [a["id"] for a in client.get(f"{base}/analyses-dossier").json()]
    prediction = shown_prediction()

    validation = client.put(
        f"{base}/documents/{document_id}/pages/{page['id']}/predictions/{prediction['id']}/validations",
        json={"status": "corrigé", "corrected_value": "Dupond"},
    )

    assert validation.status_code == 200 and validation.json()["corrected_value"] == "Dupond"
    # Décider sur une version dépassée est refusé : rien n'est écrasé.
    stale = client.put(
        f"{base}/documents/{document_id}/pages/{page['id']}/predictions/{prediction['id']}/validations",
        json={"status": "rejeté", "base_version_id": str(uuid.uuid4())},
    )
    assert stale.status_code == 409
    assert values(latest) == ["Dupond"]
    assert values(first) == ["Dupont"]  # l'analyse précédente n'est pas réécrite
    assert [v["corrected_value"] for v in shown_prediction()["validations"]] == ["Dupond"]


def test_the_asked_zones_are_kept_per_page_until_the_next_run(client: TestClient) -> None:
    analyse_id = _create_analyse(client, "Analyse zones demandées")
    dossier = client.post("/api/dossiers", json={"name": "Dossier zones", "analyse_id": analyse_id}).json()
    uploaded = client.post(
        f"/api/dossiers/{dossier['id']}/documents", files=[("files", ("cni.pdf", b"x", "application/pdf"))]
    ).json()
    page = client.post(
        f"/api/internal/documents/{uploaded['documents'][0]['id']}/pages",
        json={"page_number": 1, "content": "x"},
        headers=INTERNAL_HEADERS,
    ).json()
    rect = {"x0": 0.1, "y0": 0.2, "x1": 0.4, "y1": 0.3}
    zone = {"page_id": page["id"], "definition_name": "loyer", "carried": True, "rects": [rect]}
    url = f"/api/internal/dossiers/{dossier['id']}/asked-zones"

    # Une page qui n'est pas de ce dossier est ignorée.
    other = {**zone, "page_id": str(uuid.uuid4())}
    assert client.put(url, json=[zone, other], headers=INTERNAL_HEADERS).status_code == 204
    assert client.get(f"/api/dossiers/{dossier['id']}/asked-zones").json() == [
        {"page_id": page["id"], "definition_name": "loyer", "carried": True, "rects": [rect]}
    ]
    client.put(url, json=[{**zone, "carried": False}], headers=INTERNAL_HEADERS)
    assert [z["carried"] for z in client.get(f"/api/dossiers/{dossier['id']}/asked-zones").json()] == [False]

    client.post(f"/api/dossiers/{dossier['id']}/launch")
    assert client.get(f"/api/dossiers/{dossier['id']}/asked-zones").json() == []


def test_a_corrected_zone_stays_on_its_page_through_later_decisions(client: TestClient) -> None:
    analyse_id = _create_analyse(client, "Analyse zone corrigée")
    dossier = client.post("/api/dossiers", json={"name": "Dossier zone", "analyse_id": analyse_id}).json()
    base = f"/api/dossiers/{dossier['id']}"
    uploaded = client.post(f"{base}/documents", files=[("files", ("cni.pdf", b"x", "application/pdf"))]).json()
    document_id = uploaded["documents"][0]["id"]
    first, second = [
        client.post(
            f"/api/internal/documents/{document_id}/pages",
            json={"page_number": n, "content": "Dupont"},
            headers=INTERNAL_HEADERS,
        ).json()
        for n in (1, 2)
    ]
    prediction = client.post(
        f"/api/internal/pages/{first['id']}/predictions",
        json={"kind": "entity", "name": "nom", "value": "Dupont", "page_ids": [second["id"]]},
        headers=INTERNAL_HEADERS,
    ).json()
    url = f"{base}/documents/{document_id}/pages/{second['id']}/predictions/{prediction['id']}/validations"
    box = {"x_min": 0.1, "y_min": 0.2, "x_max": 0.4, "y_max": 0.3}

    assert client.put(url, json={"status": "corrigé", "bounding_box": {**box, "x_max": 1.4}}).status_code == 422
    drawn = client.put(url, json={"status": "corrigé", "bounding_box": box}).json()["bounding_box"]
    # Rattachée à la page sur laquelle on l'a dessinée, pas à la première de la valeur.
    assert (drawn["document_page_id"], drawn["x_min"]) == (second["id"], 0.1)
    assert client.put(url, json={"status": "validé"}).json()["bounding_box"]["id"] == drawn["id"]

    [analysis] = client.get(f"{base}/analyses-dossier").json()
    element = client.get(f"{base}/analyses-dossier/{analysis['id']}").json()["elements"][0]
    element_url = f"{base}/analyses-dossier/{analysis['id']}/elements/{element['id']}"
    changed = client.post(f"{element_url}/versions", json={"value": {"value": "Dupond"}, "reason": "faute"}).json()
    assert changed["bounding_box_id"] == drawn["id"]
    # Restaurer la version du modèle revient à sa zone (aucune zone corrigée).
    original = client.get(f"{element_url}/versions").json()[0]
    restored = client.post(f"{element_url}/restore", json={"version_id": original["id"]}).json()
    assert restored["bounding_box_id"] is None


def test_a_value_annotated_on_a_page_keeps_its_place_and_can_be_withdrawn(client: TestClient) -> None:
    analyse_id = _create_analyse(client, "Analyse annotation")
    client.put(
        f"/api/analyses/{analyse_id}/extraction/entities",
        json={"entities": [{"name": "loyer", "definition": "montant", "type": "nombre"}]},
    )
    entity_id = client.get(f"/api/analyses/{analyse_id}").json()["extraction"]["entities"][0]["id"]
    dossier = client.post("/api/dossiers", json={"name": "Dossier annoté", "analyse_id": analyse_id}).json()
    base = f"/api/dossiers/{dossier['id']}"
    uploaded = client.post(f"{base}/documents", files=[("files", ("bail.pdf", b"x", "application/pdf"))]).json()
    document_id = uploaded["documents"][0]["id"]
    page = client.post(
        f"/api/internal/documents/{document_id}/pages",
        json={"page_number": 3, "content": "Loyer : 800 euros"},
        headers=INTERNAL_HEADERS,
    ).json()
    client.post(f"{base}/launch")
    client.post(f"{base}/stop")
    [analysis] = client.get(f"{base}/analyses-dossier").json()
    elements = f"{base}/analyses-dossier/{analysis['id']}/elements"
    body = {
        "kind": "entity",
        "value": {"value": "800"},
        "definition_id": entity_id,
        "page_id": page["id"],
        "passage": {"char_start": 8, "char_end": 11},
        "bounding_box": {"x_min": 0.1, "y_min": 0.1, "x_max": 0.3, "y_max": 0.2},
    }

    for wrong in (
        {"page_id": str(uuid.uuid4())},
        {"definition_id": str(uuid.uuid4())},
        {"passage": {"char_start": 8, "char_end": 99}},
        {"page_id": None},
    ):
        assert client.post(elements, json={**body, **wrong}).status_code == 422

    created = client.post(elements, json=body)
    assert created.status_code == 201, created.text
    element = created.json()
    assert (element["definition_name"], element["document_id"], element["first_page_number"]) == (
        "loyer",
        document_id,
        3,
    )
    assert element["passage"] == body["passage"] and element["retained_version"]["bounding_box_id"]
    shown = client.get(base).json()["documents"][0]["pages"][0]
    assert element["retained_version"]["bounding_box_id"] in [b["id"] for b in shown["bounding_boxes"]]

    versions = f"{elements}/{element['id']}/versions"
    withdrawn = client.post(
        versions, json={"value": {"value": "800"}, "reason": "erreur", "validation_status": "rejeté"}
    ).json()
    assert withdrawn["validation_status"] == "rejeté"
    assert withdrawn["bounding_box_id"] == element["retained_version"]["bounding_box_id"]

    # Une relance reprend l'annotation, à sa place.
    client.post(f"{base}/launch")
    for step in client.get(base).json()["execution_steps"]:
        client.post(
            f"/api/internal/execution-steps/{step['id']}/complete", json={"status": "terminé"}, headers=INTERNAL_HEADERS
        )
    latest = client.get(f"{base}/analyses-dossier").json()[0]["id"]
    [copy] = client.get(f"{base}/analyses-dossier/{latest}").json()["elements"]
    assert (copy["passage"], copy["first_page_number"], copy["definition_name"]) == (body["passage"], 3, "loyer")
    assert copy["retained_version"]["validation_status"] == "rejeté"


def test_a_page_is_marked_fully_verified_with_its_history(client: TestClient) -> None:
    analyse_id = _create_analyse(client, "Analyse vérification")
    dossier = client.post("/api/dossiers", json={"name": "Dossier vérifié", "analyse_id": analyse_id}).json()
    base = f"/api/dossiers/{dossier['id']}"
    uploaded = client.post(f"{base}/documents", files=[("files", ("cni.pdf", b"x", "application/pdf"))]).json()
    page = client.post(
        f"/api/internal/documents/{uploaded['documents'][0]['id']}/pages",
        json={"page_number": 1, "content": "x"},
        headers=INTERNAL_HEADERS,
    ).json()
    url = f"{base}/pages/{page['id']}/verification"

    assert client.put(f"{base}/pages/{uuid.uuid4()}/verification", json={"verified": True}).status_code == 404
    for verified in (True, True, False, True):
        assert client.put(url, json={"verified": verified}).json()["verified"] is verified
    # Redire la même chose n'ajoute rien.
    assert [h["verified"] for h in client.get(url).json()] == [True, False, True]
    [current] = client.get(f"{base}/verified-pages").json()
    assert (current["page_id"], current["user_id"]) == (page["id"], "dev-user")


def test_a_verification_keeps_what_it_covers(client: TestClient) -> None:
    analyse_id = _create_analyse(client, "Analyse couverture")
    entities_url = f"/api/analyses/{analyse_id}/extraction/entities"
    loyer = {"name": "loyer", "definition": "le loyer", "type": "nombre"}
    [first] = client.put(entities_url, json={"entities": [loyer]}).json()["extraction"]["entities"]
    dossier = client.post("/api/dossiers", json={"name": "Dossier couvert", "analyse_id": analyse_id}).json()
    base = f"/api/dossiers/{dossier['id']}"
    uploaded = client.post(f"{base}/documents", files=[("files", ("bail.pdf", b"x", "application/pdf"))]).json()
    page = client.post(
        f"/api/internal/documents/{uploaded['documents'][0]['id']}/pages",
        json={"page_number": 1, "content": "x"},
        headers=INTERNAL_HEADERS,
    ).json()
    url = f"{base}/pages/{page['id']}/verification"

    done = client.put(url, json={"verified": True}).json()
    assert done["complete"] and done["covered"]["entities"] == [first["id"]] and done["to_review"] == []

    # Une entité ajoutée : la page n'a pas été vérifiée pour elle.
    kept = {**loyer, "id": first["id"]}
    entities = client.put(entities_url, json={"entities": [kept, {"name": "charges", "type": "nombre"}]}).json()
    added = entities["extraction"]["entities"][1]["id"]
    [current] = client.get(f"{base}/verified-pages").json()
    assert not current["complete"]
    assert [(r["id"], r["reason"]) for r in current["to_review"]] == [(added, "added")]

    # La revérifier ajoute une ligne, et l'historique garde ce que couvrait chacune.
    assert client.put(url, json={"verified": True}).json()["complete"]
    assert [len(h["covered"]["entities"]) for h in client.get(url).json()] == [1, 2]

    # Une définition modifiée est à revoir ; une définition retirée ne l'est pas.
    client.put(entities_url, json={"entities": [{**kept, "definition": "le loyer hors charges"}]})
    [current] = client.get(f"{base}/verified-pages").json()
    assert [(r["name"], r["reason"]) for r in current["to_review"]] == [("loyer", "changed")]

    withdrawn = client.put(url, json={"verified": False}).json()
    assert (withdrawn["covered"], withdrawn["complete"]) == (None, False)


def _reference_values(client: TestClient, analyse_id: str) -> list[tuple[int, str, str]]:
    """Les résultats attendus enregistrés, version par version."""

    async def read():
        async with async_session_factory() as db:
            rows = await db.execute(
                select(ReferenceSetVersion.number, ReferenceSetResult.definition_name, ReferenceSetResult.value)
                .join(ReferenceSetPage, ReferenceSetPage.version_id == ReferenceSetVersion.id)
                .join(ReferenceSetResult, ReferenceSetResult.page_id == ReferenceSetPage.id)
                .where(ReferenceSetVersion.analyse_id == uuid.UUID(analyse_id))
                .order_by(ReferenceSetVersion.number)
            )
            return [tuple(row) for row in rows]

    return client.portal.call(read)


def test_a_frozen_reference_set_does_not_move(client: TestClient) -> None:
    analyse_id = _create_analyse(client, "Analyse référence")
    client.put(
        f"/api/analyses/{analyse_id}/extraction/entities",
        json={"entities": [{"name": "loyer", "definition": "montant", "type": "nombre"}]},
    )
    entity_id = client.get(f"/api/analyses/{analyse_id}").json()["extraction"]["entities"][0]["id"]
    dossier = client.post("/api/dossiers", json={"name": "Dossier référence", "analyse_id": analyse_id}).json()
    base = f"/api/dossiers/{dossier['id']}"
    uploaded = client.post(f"{base}/documents", files=[("files", ("bail.pdf", b"x", "application/pdf"))]).json()
    page = client.post(
        f"/api/internal/documents/{uploaded['documents'][0]['id']}/pages",
        json={"page_number": 1, "content": "Loyer 800 euros"},
        headers=INTERNAL_HEADERS,
    ).json()
    reference = f"/api/analyses/{analyse_id}/reference-set"

    # Rien de vérifié : rien à figer.
    assert client.post(f"{reference}/versions").status_code == 422

    client.post(f"{base}/launch")
    for step in client.get(base).json()["execution_steps"]:
        client.post(
            f"/api/internal/execution-steps/{step['id']}/complete", json={"status": "terminé"}, headers=INTERNAL_HEADERS
        )
    run = client.get(f"{base}/analyses-dossier").json()[0]["id"]
    elements = f"{base}/analyses-dossier/{run}/elements"
    kept = client.post(
        elements,
        json={"kind": "entity", "value": {"value": "800"}, "definition_id": entity_id, "page_id": page["id"]},
    ).json()
    client.put(f"{base}/pages/{page['id']}/verification", json={"verified": True})

    preview = client.get(f"{reference}/preview").json()
    assert (preview["pages"], preview["dossiers"], preview["set_aside"]["pending"]) == (1, 1, 0)
    first = client.post(f"{reference}/versions")
    assert first.status_code == 201, first.text
    assert (first.json()["number"], first.json()["pages"]) == (1, 1)
    assert _reference_values(client, analyse_id) == [(1, "loyer", "800")]

    # Annoter ensuite ne change pas la version figée ; la suivante prend la nouvelle valeur, sans les rejetées.
    client.post(f"{elements}/{kept['id']}/versions", json={"value": {"value": "850"}, "reason": "erreur"})
    extra = client.post(
        elements,
        json={"kind": "entity", "value": {"value": "12"}, "definition_id": entity_id, "page_id": page["id"]},
    ).json()
    client.post(
        f"{elements}/{extra['id']}/versions",
        json={"value": {"value": "12"}, "reason": "erreur", "validation_status": "rejeté"},
    )
    assert client.post(f"{reference}/versions").json()["number"] == 2
    assert _reference_values(client, analyse_id) == [(1, "loyer", "800"), (2, "loyer", "850")]

    # Un dossier supprimé quitte toutes les versions.
    assert client.delete(base).status_code == 204
    assert [(v["number"], v["pages"], v["dossiers"]) for v in client.get(f"{reference}/versions").json()] == [
        (2, 0, 0),
        (1, 0, 0),
    ]
    assert _reference_values(client, analyse_id) == []


def test_a_reference_set_leaves_out_pages_with_undecided_results(client: TestClient) -> None:
    analyse_id = _create_analyse(client, "Analyse en attente")
    client.put(
        f"/api/analyses/{analyse_id}/extraction/entities",
        json={"entities": [{"name": "loyer", "definition": "montant", "type": "nombre"}]},
    )
    dossier = client.post("/api/dossiers", json={"name": "Dossier en attente", "analyse_id": analyse_id}).json()
    base = f"/api/dossiers/{dossier['id']}"
    uploaded = client.post(f"{base}/documents", files=[("files", ("bail.pdf", b"x", "application/pdf"))]).json()
    page = client.post(
        f"/api/internal/documents/{uploaded['documents'][0]['id']}/pages",
        json={"page_number": 1, "content": "Loyer 800 euros"},
        headers=INTERNAL_HEADERS,
    ).json()
    client.put(f"{base}/pages/{page['id']}/verification", json={"verified": True})
    # Une valeur du modèle que personne n'a vue.
    client.post(
        f"/api/internal/pages/{page['id']}/predictions",
        json={"kind": "entity", "name": "loyer", "value": "800"},
        headers=INTERNAL_HEADERS,
    ).raise_for_status()

    preview = client.get(f"/api/analyses/{analyse_id}/reference-set/preview").json()
    assert (preview["pages"], preview["set_aside"]["pending"]) == (0, 1)


def test_a_measure_scores_the_model_without_touching_dossiers(client: TestClient, monkeypatch) -> None:
    sent: list[str] = []
    monkeypatch.setattr("app.celery_client.dispatch_measure", lambda measure_id, stage: sent.append(stage))
    analyse_id = _create_analyse(client, "Analyse mesure")
    analyse = f"/api/analyses/{analyse_id}"
    client.put(f"{analyse}/classification/labels", json={"labels": [{"name": "bail"}]})
    client.put(
        f"{analyse}/extraction/entities",
        json={"entities": [{"name": "loyer", "definition": "montant", "type": "nombre"}]},
    )
    definitions = client.get(analyse).json()
    label_id = definitions["classification"]["labels"][0]["id"]
    entity_id = definitions["extraction"]["entities"][0]["id"]
    dossier = client.post("/api/dossiers", json={"name": "Dossier mesuré", "analyse_id": analyse_id}).json()
    base = f"/api/dossiers/{dossier['id']}"
    uploaded = client.post(f"{base}/documents", files=[("files", ("bail.pdf", b"x", "application/pdf"))]).json()
    document_id = uploaded["documents"][0]["id"]
    page, other = (_create_page(client, document_id, number, "Loyer 800 euros") for number in (1, 2))
    client.post(f"{base}/launch")
    for step in client.get(base).json()["execution_steps"]:
        client.post(
            f"/api/internal/execution-steps/{step['id']}/complete", json={"status": "terminé"}, headers=INTERNAL_HEADERS
        )
    run = client.get(f"{base}/analyses-dossier").json()[0]["id"]
    elements = f"{base}/analyses-dossier/{run}/elements"
    for body in (
        {"kind": "entity", "value": {"value": "800"}, "definition_id": entity_id},
        {"kind": "classification", "value": {"label": "bail"}, "definition_id": label_id},
    ):
        assert client.post(elements, json={**body, "page_id": page["id"]}).status_code == 201
    client.put(f"{base}/pages/{page['id']}/verification", json={"verified": True})
    reference = f"{analyse}/reference-set"
    client.post(f"{reference}/versions").raise_for_status()
    before = (client.get(base).json(), client.get(f"{base}/analyses-dossier/{run}").json())

    def measure(found: list[str], *, fail_entities: bool = False) -> dict:
        started = client.post(f"{reference}/versions/1/measures")
        assert started.status_code == 201, started.text
        assert client.post(f"{reference}/versions/1/measures").status_code == 409
        internal = f"/api/internal/measures/{started.json()['id']}"

        def post(path: str, body: dict):
            return client.post(f"{internal}{path}", json=body, headers=INTERNAL_HEADERS)

        given = client.get(f"{internal}/input", headers=INTERNAL_HEADERS).json()
        # Seules les pages du jeu sont données à lire.
        assert [p["id"] for p in given["dossiers"][0]["documents"][0]["pages"]] == [page["id"]]
        post("/predictions", {"page_id": page["id"], "kind": "label", "definition_id": label_id, "value": "bail"})
        post("/progress", {"stage": "classification", "page_ids": [page["id"]]})
        post("/stages/classification/complete", {"models": ["m1"]})
        for value in found:
            body = {"page_id": page["id"], "kind": "entity", "definition_id": entity_id, "value": value}
            post("/predictions", {**body, "page_ids": [other["id"]]})
        post("/progress", {"stage": "extraction", "page_ids": [page["id"]], "failed": fail_entities})
        post("/stages/extraction/complete", {"models": ["m2"]})
        return client.get(f"{reference}/versions/1/measures").json()[0]

    first = measure(["850"])
    assert (first["status"], first["done"], first["total"], first["models"]) == ("terminée", 2, 2, ["m1", "m2"])
    assert sent == ["classification", "extraction"]
    counts = {s["name"]: (s["right"], s["extra"], s["missed"]) for s in first["scores"]}
    assert counts == {"bail": (1, 0, 0), "loyer": (0, 1, 1)}
    errors = client.get(f"{reference}/measures/{first['id']}/errors").json()
    [error] = errors["items"]
    assert (error["type"], error["expected"], error["found"], error["page"]) == ("wrong", "800", "850", 1)
    assert (error["dossier_id"], error["document_id"]) == (dossier["id"], document_id)

    second = measure(["800,00 €", "800"])
    assert {s["name"]: (s["right"], s["extra"], s["missed"]) for s in second["scores"]}["loyer"] == (1, 0, 0)
    compared = client.get(f"{reference}/measures/{second['id']}/errors?against={first['id']}").json()
    assert compared["counts"] == {"new": 0, "solved": 1, "still": 0}

    # Une page en échec ne compte pas : pas de faux « manqué ».
    third = measure([], fail_entities=True)
    loyer = next(s for s in third["scores"] if s["name"] == "loyer")
    assert (third["status"], third["failed_pages"], loyer["covered"], loyer["missed"]) == ("incomplète", 1, False, 0)
    against_third = client.get(f"{reference}/measures/{third['id']}/errors?against={first['id']}").json()
    assert against_third["counts"] == {"new": 0, "solved": 0, "still": 0}

    # Ni le dossier ni son analyse n'ont changé.
    assert (client.get(base).json(), client.get(f"{base}/analyses-dossier/{run}").json()) == before

    stopped = client.post(f"{reference}/versions/1/measures").json()
    assert client.post(f"{reference}/measures/{stopped['id']}/stop").json()["status"] == "arrêtée"
    progress = client.post(
        f"/api/internal/measures/{stopped['id']}/progress",
        json={"stage": "classification", "page_ids": [page["id"]]},
        headers=INTERNAL_HEADERS,
    )
    assert progress.json() == {"stop": True}


def test_a_grouped_value_keeps_its_object_number(client: TestClient) -> None:
    analyse_id = _create_analyse(client, f"Analyse groupes {uuid.uuid4().hex[:6]}")
    entity = client.put(
        f"/api/analyses/{analyse_id}/extraction/entities",
        json={
            "entities": [{"name": "date_infraction", "type": "date", "group": "Infraction"}],
            "groups": [{"name": "Infraction", "cardinality": "plusieurs"}],
        },
    ).json()["extraction"]["entities"][0]
    dossier = client.post("/api/dossiers", json={"name": "Dossier groupes", "analyse_id": analyse_id}).json()
    dossier = client.post(
        f"/api/dossiers/{dossier['id']}/documents",
        files=[("files", ("avis.pdf", b"fake-bytes", "application/pdf"))],
    ).json()
    page = _create_page(client, dossier["documents"][0]["id"], 1, "le 02/02 puis le 14/03")

    for number, value in ((1, "2026-02-02"), (2, "2026-03-14")):
        client.post(
            f"/api/internal/pages/{page['id']}/predictions",
            json={
                "kind": "entity",
                "name": "date_infraction",
                "value": value,
                "entity_definition_id": entity["id"],
                "group_name": "Infraction",
                "group_object": number,
            },
            headers=INTERNAL_HEADERS,
        )

    seen = client.get(f"/api/dossiers/{dossier['id']}").json()["documents"][0]["pages"][0]["predictions"]
    assert sorted((p["value"], p["group_name"], p["group_object"]) for p in seen) == [
        ("2026-02-02", "Infraction", 1),
        ("2026-03-14", "Infraction", 2),
    ]
    extractions = client.get(f"/api/dossiers/{dossier['id']}/extractions").json()
    listed = extractions[0]["pages"][0]["entities"]
    assert sorted(e["group_object"] for e in listed) == [1, 2]


def test_a_dossier_lists_the_groups_of_its_analysis(client: TestClient) -> None:
    analyse_id = _create_analyse(client, f"Analyse tableau {uuid.uuid4().hex[:6]}")
    client.put(
        f"/api/analyses/{analyse_id}/extraction/entities",
        json={
            "entities": [
                {"name": "date_infraction", "type": "date", "group": "Infraction"},
                {"name": "lieu_infraction", "type": "texte", "group": "Infraction"},
                {"name": "avocat", "type": "texte"},
            ],
            "groups": [{"name": "Infraction", "cardinality": "plusieurs"}],
        },
    )
    dossier = client.post("/api/dossiers", json={"name": "Dossier tableau", "analyse_id": analyse_id}).json()

    response = client.get(f"/api/dossiers/{dossier['id']}/extraction-groups")

    assert response.json() == [
        {"name": "Infraction", "cardinality": "plusieurs", "fields": ["date_infraction", "lieu_infraction"]}
    ]
    assert client.get(f"/api/dossiers/{uuid.uuid4()}/extraction-groups").status_code == 404
