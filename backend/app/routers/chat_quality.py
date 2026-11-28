"""Qualité du chat (#101). Réservé aux super admins (rôle administrateur de Keycloak) : l'audit montre le contenu de
conversations qui ne sont pas les leurs, et chaque ouverture est inscrite dans le journal du dossier."""

import uuid
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.security.admin import require_admin
from app.core.security.factory import RequestContext
from app.db import get_db
from app.models.dossier_event import DossierEventType
from app.repositories.chat_quality_repository import ChatQualityRepository
from app.repositories.dossier_event_repository import DossierEventRepository
from app.schemas.chat_quality import AuditDetailOut, AuditEntryOut, ChatMetricsOut
from app.schemas.pagination import Page

router = APIRouter(prefix="/admin/chat-quality", tags=["Admin"], dependencies=[Depends(require_admin)])

Db = Annotated[AsyncSession, Depends(get_db)]


@router.get("", response_model=ChatMetricsOut)
async def chat_metrics(db: Db, days: Annotated[int, Query(ge=1, le=365)] = 30) -> ChatMetricsOut:
    return await ChatQualityRepository(db).metrics(days)


@router.get("/audit", response_model=Page[AuditEntryOut])
async def audit_list(
    db: Db, page: Annotated[int, Query(ge=1)] = 1, page_size: Annotated[int, Query(ge=1, le=50)] = 20
) -> Page[AuditEntryOut]:
    """Les réponses mal notées, la plus récente d'abord, sans leur contenu."""
    items, total = await ChatQualityRepository(db).audit_list(page, page_size)
    return Page.of(items, total=total, page=page, page_size=page_size)


@router.get("/audit/{message_id}", response_model=AuditDetailOut)
async def audit_detail(
    message_id: uuid.UUID, db: Db, user: Annotated[RequestContext, Depends(require_admin)]
) -> AuditDetailOut:
    """La question, la réponse et ce que l'assistant a consulté. L'ouverture est inscrite au journal du dossier."""
    detail = await ChatQualityRepository(db).audit_detail(message_id)
    if detail is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Réponse mal notée introuvable")
    DossierEventRepository(db).add(
        detail.dossier_id, DossierEventType.CONVERSATION_AUDITED, user, {"message_id": str(message_id)}
    )
    await db.commit()
    return detail
