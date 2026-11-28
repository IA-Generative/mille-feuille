"""Métriques de qualité de la génération de documents (#145). Réservées aux administrateurs : les exemples reprennent
des valeurs de dossiers."""

import uuid
from dataclasses import replace
from datetime import datetime
from typing import Annotated

from fastapi import APIRouter, Depends, Query
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.security.admin import require_admin
from app.core.security.factory import RequestContext
from app.db import get_db
from app.models.dossier import Dossier
from app.repositories.document_metrics_repository import DocumentMetricsRepository, Filters, GroupBy, Origin
from app.repositories.dossier_event_repository import DossierEventRepository
from app.schemas.document_metrics import CorrectionExampleOut, FieldMetricsOut
from app.services.dossier_access import visible_clause

router = APIRouter(prefix="/admin/document-metrics", tags=["Admin"], dependencies=[Depends(require_admin)])

Db = Annotated[AsyncSession, Depends(get_db)]


def _filters(
    since: datetime | None = None,
    until: datetime | None = None,
    template_id: uuid.UUID | None = None,
    prompt_version: str | None = None,
    model: str | None = None,
    origin: Annotated[Origin, Query(description="Qui a proposé : l'agent de génération, ou l'analyse")] = "agent",
) -> Filters:
    return Filters(since, until, template_id, prompt_version, model, origin)


@router.get("", response_model=list[FieldMetricsOut])
async def document_metrics(
    db: Db, filters: Annotated[Filters, Depends(_filters)], group_by: GroupBy = "field"
) -> list[FieldMetricsOut]:
    """Taux d'acceptation, de modification, de rejet et de régénération. Pour comparer deux versions de prompt ou deux
    modèles, grouper par `prompt_version` ou `model`."""
    return await DocumentMetricsRepository(db).aggregate(filters, group_by)


@router.get("/examples", response_model=list[CorrectionExampleOut])
async def correction_examples(
    db: Db,
    user: Annotated[RequestContext, Depends(require_admin)],
    filters: Annotated[Filters, Depends(_filters)],
    field_name: str | None = None,
    limit: Annotated[int, Query(ge=1, le=50)] = 10,
) -> list[CorrectionExampleOut]:
    examples = await DocumentMetricsRepository(db).examples(filters, field_name, limit)
    # Lire des valeurs d'un dossier hors de ses groupes se trace, comme partout (#182).
    shown = {e.dossier_id for e in examples}
    if shown:
        own = set(
            await db.scalars(
                select(Dossier.id).where(Dossier.id.in_(shown), visible_clause(replace(user, is_admin=False)))
            )
        )
        events = DossierEventRepository(db)
        for dossier_id in shown - own:
            await events.record_admin_access(dossier_id, user, "GET", write=False)
    return examples
