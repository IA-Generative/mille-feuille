"""Présence des workers (épique #629) : le contrat des fiches publiées dans Redis, et ce que l'API en montre."""

from datetime import datetime
from enum import StrEnum
from typing import Literal

from pydantic import BaseModel, Field


class Capability(StrEnum):
    """Les capacités **attendues** : une capacité sans instance est dite absente au lieu de disparaître."""

    TEXT_EXTRACTION = "text_extraction"
    CLASSIFICATION = "classification"
    ENTITY_EXTRACTION = "entity_extraction"
    DOCUMENT_RENDER = "document_render"
    TEMPLATE_INSPECTION = "template_inspection"
    OCR_LAYOUT = "ocr_layout"
    OCR_TEXT = "ocr_text"
    OCR_TABLE = "ocr_table"
    IMAGE_DESCRIPTION = "image_description"


WorkerState = Literal["available", "busy", "degraded", "absent", "unknown"]
InstanceState = Literal["available", "busy", "degraded"]


class WorkerPresence(BaseModel):
    """La fiche d'une instance. Une version de format inconnue est ignorée (déploiement progressif)."""

    schema_version: Literal[1]
    instance_id: str = Field(max_length=255)
    worker: str = Field(max_length=64)
    version: str = Field(max_length=64)
    description: str = Field(max_length=300)
    # Un code inconnu du backend est laissé de côté sans rejeter la fiche.
    capabilities: list[str] = Field(max_length=20)
    queues: list[str] = Field(max_length=50)
    models: list[str] = Field(max_length=20)
    concurrency: int = Field(ge=1)
    active_tasks: int = Field(ge=0)
    started_at: datetime
    last_beat_at: datetime


class WorkerInstanceOut(WorkerPresence):
    state: InstanceState


class CapabilityOut(BaseModel):
    capability: Capability
    state: WorkerState
    instances: list[WorkerInstanceOut]


class CapabilityStateOut(BaseModel):
    """Pour les utilisateurs : ni instance, ni version, ni modèle."""

    capability: Capability
    state: WorkerState
