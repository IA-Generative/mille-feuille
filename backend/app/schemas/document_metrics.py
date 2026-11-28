import uuid
from datetime import datetime
from typing import Any

from pydantic import BaseModel


class FieldMetricsOut(BaseModel):
    """Une ligne d'agrégat. Les taux portent sur les propositions **tranchées** (`decided`)."""

    key: str
    proposals: int
    decided: int
    accepted: int
    modified: int
    rejected: int
    regenerated: int
    acceptance_rate: float | None
    modification_rate: float | None
    rejection_rate: float | None
    regeneration_rate: float | None
    # Ampleur moyenne des corrections, de 0 (identique) à 1 (tout est différent).
    mean_correction: float | None
    mean_review_seconds: float | None
    # Champs sans valeur dans les brouillons concernés (groupement par champ ou par modèle seulement).
    not_filled: int | None = None


class CorrectionExampleOut(BaseModel):
    dossier_id: uuid.UUID
    template_name: str
    field_name: str
    proposed: Any
    final: Any
    distance: float
    prompt_version: str | None
    model: str | None
    decided_at: datetime
