import uuid
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.analyse_guard import require_analyse_visible
from app.core.security.factory import RequestContext, get_current_user
from app.db import get_db
from app.repositories.analysis_quality_repository import AnalysisQualityRepository
from app.schemas.analysis_quality import AnalysisQualityOut
from app.services import role_permissions
from app.services.permissions import Permission

router = APIRouter(
    prefix="/analyses", tags=["Analyses"], dependencies=[Depends(get_current_user), Depends(require_analyse_visible)]
)


@router.get("/{analyse_id}/quality", response_model=AnalysisQualityOut)
async def analysis_quality(
    analyse_id: uuid.UUID,
    db: Annotated[AsyncSession, Depends(get_db)],
    user: Annotated[RequestContext, Depends(get_current_user)],
    version: str | None = None,
    model: str | None = None,
) -> AnalysisQualityOut:
    """Métriques de l'analyse (#102), pour qui peut la configurer. Sans `version` : la plus récente."""
    if Permission.ANALYSE_CONFIGURE not in await role_permissions.analyse_permissions(db, analyse_id, user):
        raise HTTPException(
            status.HTTP_403_FORBIDDEN,
            {
                "code": "permission_denied",
                "message": "Votre rôle ne permet pas cette action.",
                "permission": "analyse.configure",
            },
        )
    return await AnalysisQualityRepository(db).compute(analyse_id, user, version=version, model=model)
