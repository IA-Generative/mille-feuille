import uuid
from datetime import datetime

from pydantic import BaseModel, Field, model_validator

from app.models.element_verdict import VerdictReason, VerdictValue


class VerdictIn(BaseModel):
    verdict: VerdictValue
    # Obligatoire pour « faux », absente pour « juste ».
    reason: VerdictReason | None = None
    comment: str = Field(default="", max_length=500)

    @model_validator(mode="after")
    def _reason_goes_with_incorrect(self) -> "VerdictIn":
        if self.verdict == VerdictValue.INCORRECT and self.reason is None:
            raise ValueError("Dites pourquoi le résultat est faux.")
        if self.verdict == VerdictValue.CORRECT:
            self.reason = None
        return self


class VerdictOut(BaseModel):
    id: uuid.UUID
    element_id: uuid.UUID
    version_id: uuid.UUID
    verdict: VerdictValue
    reason: VerdictReason | None
    comment: str
    author_id: str
    author_name: str | None
    mine: bool
    created_at: datetime


class ReviewItemOut(BaseModel):
    element_id: uuid.UUID
    version_id: uuid.UUID
    name: str
    value: str
    document_name: str | None
    page: int | None
    confidence: float | None


class ReviewCardOut(BaseModel):
    """Une étape terminée (classification, extraction) et ses résultats à relire, les moins sûrs d'abord."""

    id: str
    step: str
    analysis_id: uuid.UUID
    finished_at: datetime | None
    items: list[ReviewItemOut]
