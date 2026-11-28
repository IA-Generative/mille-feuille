import uuid
from datetime import datetime

from pydantic import BaseModel


class TokensByModelOut(BaseModel):
    model: str
    tokens: int


class ChatMetricsOut(BaseModel):
    """Chiffres seuls (#101) : ni contenu, ni nom, ni dossier."""

    days: int
    answers: int
    up: int
    down: int
    reasons: dict[str, int]
    median_seconds: float | None
    slow_seconds: float | None
    error_rate: float | None
    tool_calls_per_answer: float | None
    tokens_by_model: list[TokensByModelOut]


class AuditEntryOut(BaseModel):
    """Une réponse mal notée, sans son contenu : il ne s'ouvre qu'à la demande, et l'ouverture est tracée."""

    message_id: uuid.UUID
    dossier_id: uuid.UUID
    dossier_name: str
    analyse_name: str | None
    rated_at: datetime
    reasons: list[str]
    comment: str


class AuditStepOut(BaseModel):
    tool: str
    duration_ms: int | None


class AuditDetailOut(AuditEntryOut):
    question: str
    answer: str
    sources: list[str]
    steps: list[AuditStepOut]
    model: str | None
