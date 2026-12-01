import uuid
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.analyse_guard import require_analyse_visible
from app.core.security.factory import RequestContext, get_current_user
from app.db import get_db
from app.repositories.reference_measure_repository import (
    DispatchError,
    MeasureError,
    MeasureRunningError,
    ReferenceMeasureRepository,
)
from app.repositories.reference_set_repository import EmptyReferenceSetError, ReferenceSetRepository
from app.schemas.reference_set import (
    ErrorType,
    ObjectErrorType,
    ReferenceErrorsOut,
    ReferenceMeasureOut,
    ReferenceObjectErrorsOut,
    ReferenceSetPreviewOut,
    ReferenceSetVersionOut,
)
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


async def _version_or_404(repository: ReferenceMeasureRepository, analyse_id: uuid.UUID, number: int):
    version = await repository.version(analyse_id, number)
    if version is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Version du jeu introuvable")
    return version


async def _measure_or_404(repository: ReferenceMeasureRepository, analyse_id: uuid.UUID, measure_id: uuid.UUID):
    measure = await repository.of_analyse(analyse_id, measure_id)
    if measure is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Mesure introuvable")
    return measure


@router.get("/{analyse_id}/reference-set/versions/{number}/measures", response_model=list[ReferenceMeasureOut])
async def list_reference_measures(
    analyse_id: uuid.UUID,
    number: int,
    db: Annotated[AsyncSession, Depends(get_db)],
    _: Annotated[RequestContext, Depends(_configurer)],
) -> list[ReferenceMeasureOut]:
    """Les mesures d'une version du jeu, la plus récente d'abord, avec leurs comptes."""
    repository = ReferenceMeasureRepository(db)
    return await repository.of_version(await _version_or_404(repository, analyse_id, number))


@router.post(
    "/{analyse_id}/reference-set/versions/{number}/measures",
    response_model=ReferenceMeasureOut,
    status_code=status.HTTP_201_CREATED,
)
async def start_reference_measure(
    analyse_id: uuid.UUID,
    number: int,
    db: Annotated[AsyncSession, Depends(get_db)],
    user: Annotated[RequestContext, Depends(_configurer)],
) -> ReferenceMeasureOut:
    """Relance les modèles, dans la version en cours de l'analyse, sur les pages de cette version du jeu."""
    repository = ReferenceMeasureRepository(db)
    version = await _version_or_404(repository, analyse_id, number)
    try:
        measure = await repository.start(analyse_id, version, user)
    except MeasureRunningError as error:
        raise HTTPException(status.HTTP_409_CONFLICT, str(error)) from error
    except DispatchError as error:
        raise HTTPException(status.HTTP_503_SERVICE_UNAVAILABLE, str(error)) from error
    except MeasureError as error:
        raise HTTPException(status.HTTP_422_UNPROCESSABLE_CONTENT, str(error)) from error
    return await repository.out(measure)


@router.post("/{analyse_id}/reference-set/measures/{measure_id}/stop", response_model=ReferenceMeasureOut)
async def stop_reference_measure(
    analyse_id: uuid.UUID,
    measure_id: uuid.UUID,
    db: Annotated[AsyncSession, Depends(get_db)],
    _: Annotated[RequestContext, Depends(_configurer)],
) -> ReferenceMeasureOut:
    repository = ReferenceMeasureRepository(db)
    measure = await _measure_or_404(repository, analyse_id, measure_id)
    await repository.stop(measure)
    return await repository.out(measure)


@router.get("/{analyse_id}/reference-set/measures/{measure_id}/errors", response_model=ReferenceErrorsOut)
async def list_reference_errors(
    analyse_id: uuid.UUID,
    measure_id: uuid.UUID,
    db: Annotated[AsyncSession, Depends(get_db)],
    user: Annotated[RequestContext, Depends(_configurer)],
    against: uuid.UUID | None = None,
    type: ErrorType | None = None,  # noqa: A002
    page: Annotated[int, Query(ge=1)] = 1,
    page_size: Annotated[int, Query(ge=1, le=100)] = 10,
) -> ReferenceErrorsOut:
    """Les erreurs d'une mesure ; avec `against`, ce qui est nouveau, résolu ou toujours là par rapport à elle."""
    repository = ReferenceMeasureRepository(db)
    measure = await _measure_or_404(repository, analyse_id, measure_id)
    earlier = None if against is None else await _measure_or_404(repository, analyse_id, against)
    if earlier is not None and earlier.version_id != measure.version_id:
        raise HTTPException(
            status.HTTP_422_UNPROCESSABLE_CONTENT, "Les deux mesures ne portent pas sur les mêmes pages"
        )
    return await repository.errors(measure, user, against=earlier, error_type=type, page=page, page_size=page_size)


@router.get("/{analyse_id}/reference-set/measures/{measure_id}/object-errors", response_model=ReferenceObjectErrorsOut)
async def list_reference_object_errors(
    analyse_id: uuid.UUID,
    measure_id: uuid.UUID,
    db: Annotated[AsyncSession, Depends(get_db)],
    user: Annotated[RequestContext, Depends(_configurer)],
    group: str,
    type: ObjectErrorType | None = None,  # noqa: A002
    page: Annotated[int, Query(ge=1)] = 1,
    page_size: Annotated[int, Query(ge=1, le=100)] = 10,
) -> ReferenceObjectErrorsOut:
    """Les erreurs par objet d'un groupe, pour une mesure."""
    repository = ReferenceMeasureRepository(db)
    measure = await _measure_or_404(repository, analyse_id, measure_id)
    return await repository.object_errors(measure, user, group=group, error_type=type, page=page, page_size=page_size)
