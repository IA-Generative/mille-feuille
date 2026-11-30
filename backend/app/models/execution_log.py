import enum
import uuid
from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import DateTime, Enum, ForeignKey, Integer, Text
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.dialects.postgresql import UUID as PG_UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base, TimestampMixin, UUIDMixin

if TYPE_CHECKING:
    from app.models.dossier import ExecutionStep


class ExecutionLogLevel(enum.StrEnum):
    DEBUG = "debug"
    INFO = "info"
    WARNING = "warning"
    ERROR = "error"


class ExecutionLog(UUIDMixin, TimestampMixin, Base):
    __tablename__ = "execution_logs"

    execution_step_id: Mapped[uuid.UUID] = mapped_column(
        PG_UUID(as_uuid=True), ForeignKey("execution_steps.id", ondelete="CASCADE"), nullable=False, index=True
    )
    level: Mapped[ExecutionLogLevel] = mapped_column(
        Enum(ExecutionLogLevel, name="execution_log_level"), nullable=False, default=ExecutionLogLevel.INFO
    )
    message: Mapped[str] = mapped_column(Text, nullable=False)

    execution_step: Mapped["ExecutionStep"] = relationship(back_populates="logs")


class DossierLogRun(UUIDMixin, TimestampMixin, Base):
    """Le journal d'une exécution passée d'un dossier, figé à la relance (les étapes, elles, sont supprimées). On
    garde les dernières seulement (voir `ExecutionLogRepository`)."""

    __tablename__ = "dossier_log_runs"

    dossier_id: Mapped[uuid.UUID] = mapped_column(
        PG_UUID(as_uuid=True), ForeignKey("dossiers.id", ondelete="CASCADE"), nullable=False, index=True
    )
    started_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    # Les étapes telles que l'API les rendait, avec leurs journaux (forme d'`ExecutionStepOut`).
    steps: Mapped[list[dict]] = mapped_column(JSONB, nullable=False)


class DocumentLog(UUIDMixin, TimestampMixin, Base):
    """Une ligne du journal de l'extraction de texte d'un document. `attempt` compte les extractions du document."""

    __tablename__ = "document_logs"

    document_id: Mapped[uuid.UUID] = mapped_column(
        PG_UUID(as_uuid=True), ForeignKey("dossier_documents.id", ondelete="CASCADE"), nullable=False, index=True
    )
    attempt: Mapped[int] = mapped_column(Integer, nullable=False, default=1)
    level: Mapped[ExecutionLogLevel] = mapped_column(
        Enum(ExecutionLogLevel, name="execution_log_level"), nullable=False, default=ExecutionLogLevel.INFO
    )
    message: Mapped[str] = mapped_column(Text, nullable=False)
