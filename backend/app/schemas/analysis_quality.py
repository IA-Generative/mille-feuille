import uuid
from datetime import datetime

from pydantic import BaseModel


class DefinitionQualityOut(BaseModel):
    """Une classe (valeur proposée par le modèle) ou une entité (nom de la définition)."""

    kind: str
    name: str
    results: int
    # Résultats ayant au moins un avis ; « justes » : le dernier avis est « juste ».
    judged: int
    correct: int
    corrected: int
    rejected: int
    added: int


class ErrorExampleOut(BaseModel):
    name: str
    model_value: str
    retained_value: str
    document_name: str | None
    page: int | None
    dossier_id: uuid.UUID


class TechnicalQualityOut(BaseModel):
    dossiers: int
    failed_steps: int
    documents_without_text: int
    median_seconds: float | None
    tokens_per_dossier: int | None


class AnalysisQualityOut(BaseModel):
    version: str | None
    model: str | None
    # Ce qu'on peut choisir : versions de l'analyse et modèles rencontrés sur ses dossiers.
    versions: list[str]
    models: list[str]
    definitions: list[DefinitionQualityOut]
    examples: list[ErrorExampleOut]
    technical: TechnicalQualityOut
    computed_at: datetime
