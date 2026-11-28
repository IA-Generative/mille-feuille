"""Qualité du chat (#101) : des chiffres sans contenu, et l'audit des réponses mal notées par les super admins."""

import statistics
import uuid
from collections import Counter
from datetime import UTC, datetime, timedelta

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models.analyse import Analyse
from app.models.chat_event import ChatEvent, ChatEventKind
from app.models.conversation import Conversation, Message, MessageRole, MessageSource
from app.models.dossier import Dossier
from app.models.feedback import Feedback, FeedbackReasonCode, FeedbackValue
from app.models.message_external_source import MessageExternalSource
from app.models.token_usage import TokenUsage
from app.schemas.chat_quality import (
    AuditDetailOut,
    AuditEntryOut,
    AuditStepOut,
    ChatMetricsOut,
    TokensByModelOut,
)

CHAT_STEP = "run_chat"


class ChatQualityRepository:
    def __init__(self, db: AsyncSession) -> None:
        self.db = db

    async def metrics(self, days: int) -> ChatMetricsOut:
        since = datetime.now(UTC) - timedelta(days=days)
        answers = list(
            await self.db.execute(
                select(Message.execution).where(Message.role == MessageRole.ASSISTANT, Message.created_at >= since)
            )
        )
        executions = [row[0] for row in answers if row[0]]
        durations = sorted(e["duration_ms"] / 1000 for e in executions if e.get("duration_ms"))
        tools = [len(e.get("steps") or []) + (e.get("omitted_steps") or 0) for e in executions]

        votes = Counter(
            (
                await self.db.execute(
                    select(Feedback.value)
                    .join(Message, Message.id == Feedback.message_id)
                    .where(Message.created_at >= since)
                )
            ).scalars()
        )
        down_feedbacks = (
            await self.db.scalars(
                select(Feedback)
                .options(selectinload(Feedback.reason_rows))
                .join(Message, Message.id == Feedback.message_id)
                .where(Message.created_at >= since, Feedback.value == FeedbackValue.DOWN)
            )
        ).all()
        reasons = Counter(reason.value for feedback in down_feedbacks for reason in feedback.reasons)
        errors = await self.db.scalar(
            select(func.count())
            .select_from(ChatEvent)
            .where(ChatEvent.kind == ChatEventKind.ERROR, ChatEvent.created_at >= since)
        )
        tokens = await self.db.execute(
            select(TokenUsage.model, func.sum(TokenUsage.total_tokens))
            .where(TokenUsage.step == CHAT_STEP, TokenUsage.created_at >= since)
            .group_by(TokenUsage.model)
            .order_by(func.sum(TokenUsage.total_tokens).desc())
        )
        count = len(answers)
        return ChatMetricsOut(
            days=days,
            answers=count,
            up=votes.get(FeedbackValue.UP, 0),
            down=votes.get(FeedbackValue.DOWN, 0),
            reasons={code.value: reasons.get(code.value, 0) for code in FeedbackReasonCode},
            median_seconds=round(statistics.median(durations), 1) if durations else None,
            slow_seconds=round(durations[max(0, int(len(durations) * 0.9) - 1)], 1) if durations else None,
            error_rate=round((errors or 0) / count, 4) if count else None,
            tool_calls_per_answer=round(sum(tools) / len(tools), 1) if tools else None,
            tokens_by_model=[TokensByModelOut(model=m, tokens=t or 0) for m, t in tokens],
        )

    def _down_rated(self):
        return (
            select(Feedback, Message, Dossier.id, Dossier.name, Analyse.name)
            .options(selectinload(Feedback.reason_rows))
            .join(Message, Message.id == Feedback.message_id)
            .join(Conversation, Conversation.id == Message.conversation_id)
            .join(Dossier, Dossier.id == Conversation.dossier_id)
            .outerjoin(Analyse, Analyse.id == Dossier.analyse_id)
            .where(Feedback.value == FeedbackValue.DOWN)
        )

    @staticmethod
    def _entry(feedback, dossier_id, dossier_name, analyse_name) -> dict:
        return {
            "message_id": feedback.message_id,
            "dossier_id": dossier_id,
            "dossier_name": dossier_name,
            "analyse_name": analyse_name,
            "rated_at": feedback.created_at,
            "reasons": [r.value for r in feedback.reasons],
            "comment": feedback.comment or "",
        }

    async def audit_list(self, page: int, page_size: int) -> tuple[list[AuditEntryOut], int]:
        total = await self.db.scalar(select(func.count()).select_from(self._down_rated().subquery()))
        rows = await self.db.execute(
            self._down_rated()
            .order_by(Feedback.created_at.desc(), Feedback.id)
            .limit(page_size)
            .offset((page - 1) * page_size)
        )
        return [
            AuditEntryOut(**self._entry(f, d_id, d_name, a_name)) for f, _m, d_id, d_name, a_name in rows
        ], total or 0

    async def audit_detail(self, message_id: uuid.UUID) -> AuditDetailOut | None:
        row = (await self.db.execute(self._down_rated().where(Message.id == message_id).limit(1))).first()
        if row is None:
            return None
        feedback, message, dossier_id, dossier_name, analyse_name = row
        question = await self.db.scalar(
            select(Message.content)
            .where(
                Message.conversation_id == message.conversation_id,
                Message.role == MessageRole.USER,
                Message.created_at <= message.created_at,
            )
            .order_by(Message.created_at.desc())
            .limit(1)
        )
        documents = (
            await self.db.scalars(
                select(MessageSource)
                .options(selectinload(MessageSource.document))
                .where(MessageSource.message_id == message.id)
            )
        ).all()
        external = await self.db.scalars(
            select(MessageExternalSource.title).where(MessageExternalSource.message_id == message.id)
        )
        sources = [s.document.name if s.document else "Document supprimé" for s in documents] + list(external)
        execution = message.execution or {}
        return AuditDetailOut(
            **self._entry(feedback, dossier_id, dossier_name, analyse_name),
            question=question or "",
            answer=message.content,
            sources=sources,
            steps=[
                AuditStepOut(tool=s.get("tool_name", "?"), duration_ms=s.get("duration_ms"))
                for s in execution.get("steps") or []
            ],
            model=execution.get("model"),
        )
