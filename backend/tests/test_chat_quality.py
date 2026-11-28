"""Qualité du chat (#101) : chiffres sans contenu, audit réservé aux super admins et tracé."""

import uuid

from fastapi.testclient import TestClient

from app.db import async_session_factory
from app.models.conversation import Message, MessageRole
from app.models.feedback import Feedback, FeedbackReason, FeedbackReasonCode, FeedbackValue
from tests.access_support import As


def _rated_answer(client: TestClient, analyse: dict, secret: str) -> tuple[str, str]:
    dossier_id = client.post("/api/dossiers", json={"name": "Dossier audité", "analyse_id": analyse["id"]}).json()["id"]
    conversation_id = client.post(f"/api/dossiers/{dossier_id}/conversations").json()["id"]

    async def build() -> str:
        async with async_session_factory() as db:
            db.add(
                Message(conversation_id=uuid.UUID(conversation_id), role=MessageRole.USER, content=f"Question {secret}")
            )
            await db.flush()
            answer = Message(
                conversation_id=uuid.UUID(conversation_id),
                role=MessageRole.ASSISTANT,
                content=f"Réponse {secret}",
                execution={
                    "model": "m1",
                    "duration_ms": 4000,
                    "steps": [{"tool_name": "recherche_dossier", "duration_ms": 300}],
                },
            )
            db.add(answer)
            await db.flush()
            feedback = Feedback(message_id=answer.id, user_id="auteur", value=FeedbackValue.DOWN, comment="faux")
            feedback.reason_rows = [FeedbackReason(reason=FeedbackReasonCode.INCORRECT_ANSWER)]
            db.add(feedback)
            await db.commit()
            return str(answer.id)

    return dossier_id, client.portal.call(build)


def test_metrics_count_without_any_content(client, analyse) -> None:
    secret = uuid.uuid4().hex
    _rated_answer(client, analyse, secret)

    response = client.get("/api/admin/chat-quality", params={"days": 7})

    data = response.json()
    assert data["down"] >= 1 and data["reasons"]["incorrect_answer"] >= 1
    assert data["median_seconds"] is not None
    assert secret not in response.text and "Dossier audité" not in response.text


def test_the_audit_shows_the_answer_and_is_written_in_the_journal(client, analyse) -> None:
    secret = uuid.uuid4().hex
    dossier_id, message_id = _rated_answer(client, analyse, secret)

    listed = client.get("/api/admin/chat-quality/audit", params={"page_size": 50}).json()["items"]
    entry = next(e for e in listed if e["message_id"] == message_id)
    assert secret not in str(entry)
    detail = client.get(f"/api/admin/chat-quality/audit/{message_id}").json()

    assert (detail["question"], detail["answer"]) == (f"Question {secret}", f"Réponse {secret}")
    assert detail["steps"] == [{"tool": "recherche_dossier", "duration_ms": 300}]
    events = client.get(f"/api/dossiers/{dossier_id}/events", params={"page_size": 100}).json()["items"]
    assert "conversation_audited" in [e["type"] for e in events]


def test_only_super_admins_reach_chat_quality(client, world) -> None:
    with As(world["alice"]):
        for path in (
            "/api/admin/chat-quality",
            "/api/admin/chat-quality/audit",
            f"/api/admin/chat-quality/audit/{uuid.uuid4()}",
        ):
            assert client.get(path).status_code == 403, path
