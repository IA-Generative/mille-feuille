import uuid
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.analyse_guard import require_analyse_visible
from app.core.security.factory import RequestContext, get_current_user
from app.db import get_db
from app.repositories.reference_set_repository import EmptyReferenceSetError, ReferenceSetRepository
from app.schemas.reference_set import ReferenceSetPreviewOut, ReferenceSetVersionOut
from app.services import role_permissions
from app.services.permissions import Permission

router = APIRouter(
    prefix="/analyses", tags=["Analyses"], dependencies=[Depends(get_current_user), Depends(require_analyse_visible)]
)


async def _configurer(
    analyse_id: uuid.UUID,
    db: Annotated[AsyncSession, Depends(get_db)],
    user: Annotated[RequestContext, Depends(get_current_user)],
) -> RequestContext:
    """Le jeu de référence, lectures comprises, est réservé à qui peut configurer l'analyse."""
    if Permission.ANALYSE_CONFIGURE not in await role_permissions.analyse_permissions(db, analyse_id, user):
        raise HTTPException(
            status.HTTP_403_FORBIDDEN,
            {
                "code": "permission_denied",
                "message": "Votre rôle ne permet pas cette action.",
                "permission": "analyse.configure",
            },
        )
    return user


@router.get("/{analyse_id}/reference-set/versions", response_model=list[ReferenceSetVersionOut])
async def list_reference_set_versions(
    analyse_id: uuid.UUID,
    db: Annotated[AsyncSession, Depends(get_db)],
    _: Annotated[RequestContext, Depends(_configurer)],
) -> list[ReferenceSetVersionOut]:
    """Les versions figées du jeu de référence, la plus récente d'abord."""
    return await ReferenceSetRepository(db).versions(analyse_id)


@router.get("/{analyse_id}/reference-set/preview", response_model=ReferenceSetPreviewOut)
async def preview_reference_set(
    analyse_id: uuid.UUID,
    db: Annotated[AsyncSession, Depends(get_db)],
    user: Annotated[RequestContext, Depends(_configurer)],
) -> ReferenceSetPreviewOut:
    """Ce qu'une nouvelle version prendrait aujourd'hui, dans les dossiers visibles de la personne."""
    return await ReferenceSetRepository(db).preview(analyse_id, user)


@router.post(
    "/{analyse_id}/reference-set/versions",
    response_model=ReferenceSetVersionOut,
    status_code=status.HTTP_201_CREATED,
)
async def freeze_reference_set(
    analyse_id: uuid.UUID,
    db: Annotated[AsyncSession, Depends(get_db)],
    user: Annotated[RequestContext, Depends(_configurer)],
) -> ReferenceSetVersionOut:
    """Fige une nouvelle version du jeu de référence."""
    try:
        return await ReferenceSetRepository(db).freeze(analyse_id, user)
    except EmptyReferenceSetError as error:
        raise HTTPException(status.HTTP_422_UNPROCESSABLE_CONTENT, "Aucune page vérifiée à prendre.") from error
