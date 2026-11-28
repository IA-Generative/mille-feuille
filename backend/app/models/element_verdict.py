"""Jugements sur les résultats d'une analyse de dossier (issue #100).

**En ajout seul** : un jugement n'est jamais modifié ni supprimé (hors suppression du dossier). La prédiction du modèle
reste telle quelle ; l'avis d'une personne est son dernier jugement, et les avis de chacun coexistent."""

import enum
import uuid

from sqlalchemy import ForeignKey, String, Text
from sqlalchemy.dialects.postgresql import UUID as PG_UUID
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import Base, TimestampMixin, UUIDMixin
from app.models.encrypted import EncryptedString


class VerdictValue(enum.StrEnum):
    CORRECT = "correct"
    INCORRECT = "incorrect"


class VerdictReason(enum.StrEnum):
    WRONG_CLASS = "wrong_class"
    WRONG_VALUE = "wrong_value"
    EXTRA = "extra"
    MISSING = "missing"
    WRONG_SOURCE = "wrong_source"
    OTHER = "other"


class ElementVerdict(UUIDMixin, TimestampMixin, Base):
    __tablename__ = "analysis_element_verdicts"

    element_id: Mapped[uuid.UUID] = mapped_column(
        PG_UUID(as_uuid=True), ForeignKey("analysis_elements.id", ondelete="CASCADE"), nullable=False, index=True
    )
    # La version jugée : un jugement porte sur une valeur précise, même si l'élément change ensuite.
    version_id: Mapped[uuid.UUID] = mapped_column(
        PG_UUID(as_uuid=True), ForeignKey("analysis_element_versions.id", ondelete="CASCADE"), nullable=False
    )
    verdict: Mapped[VerdictValue] = mapped_column(String, nullable=False)
    reason: Mapped[VerdictReason | None] = mapped_column(String, nullable=True)
    comment: Mapped[str | None] = mapped_column(Text, nullable=True)
    author_id: Mapped[str] = mapped_column(String, nullable=False)
    author_name: Mapped[str | None] = mapped_column(EncryptedString, nullable=True)
