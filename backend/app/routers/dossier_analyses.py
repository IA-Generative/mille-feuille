"""Routes de l'analyse de dossier (issue #112, parent #106).

Lecture, restauration d'une version et révisions. Interne : réservé aux
utilisateurs authentifiés, jamais exposé côté usager (#96). La création des
analyses et de leurs éléments est faite par la génération (#113) et les
propositions (#114), pas par ces routes."""

import uuid
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.dossier_guard import require_dossier_visible
from app.core.security.factory import RequestContext, get_current_user
from app.db import get_db
from app.models.dossier_analysis import DossierAnalysis, DossierAnalysisStatus, ElementVersionOrigin
from app.repositories.analysis_collaboration_repository import (
    ElementLockedError,
    ensure_not_locked_by_other,
    release_if_holder,
)
from app.repositories.dossier_analysis_repository import DossierAnalysisRepository
from app.repositories.dossier_repository import DossierRepository
from app.repositories.element_verdict_repository import ElementVerdictRepository
from app.schemas.dossier_analysis import (
    AnalysisElementOut,
    AnalysisRevisionOut,
    AnalysisRevisionSummaryOut,
    AnalysisUnitOut,
    DossierAnalysisOut,
    DossierAnalysisSummaryOut,
    ElementCreateIn,
    ElementVersionCreateIn,
    ElementVersionOut,
    InvalidElementValueError,
    ObjectChangesIn,
    RestoreVersionIn,
    RevisionIn,
    RevisionItemOut,
)
from app.schemas.element_verdict import ReviewCardOut, VerdictIn, VerdictOut
from app.services import object_corrections
from app.services.manual_annotation import InvalidAnchorError, anchor

router = APIRouter(
    prefix="/dossiers",
    tags=["Analyse de dossier"],
    dependencies=[Depends(get_current_user), Depends(require_dossier_visible)],
)


async def _dossier_or_404(db: AsyncSession, dossier_id: uuid.UUID) -> None:
    if await DossierRepository(db).get(dossier_id) is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Dossier introuvable")


async def _analysis_or_404(
    repository: DossierAnalysisRepository, dossier_id: uuid.UUID, analysis_id: uuid.UUID
) -> DossierAnalysis:
    analysis = await repository.get(dossier_id, analysis_id)
    if analysis is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Analyse de dossier introuvable")
    return analysis


def _ensure_not_locked(element, user_id: str) -> None:
    """Refuse l'écriture si un autre instructeur détient un verrou valide (#118)."""
    try:
        ensure_not_locked_by_other(element, user_id)
    except ElementLockedError as error:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=error.message) from error


async def _release_lock(db: AsyncSession, element, user_id: str) -> None:
    """L'écriture est faite : le détenteur du verrou le libère."""
    if element.locked_by == user_id:
        await release_if_holder(db, element, user_id)
        await db.commit()


def _ensure_editable(analysis: DossierAnalysis) -> None:
    """Une analyse figée ne reçoit plus aucune modification."""
    if analysis.status == DossierAnalysisStatus.FIGEE:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Cette analyse est figée")


@router.get("/{dossier_id}/analyses-dossier", response_model=list[DossierAnalysisSummaryOut])
async def list_dossier_analyses(dossier_id: uuid.UUID, db: Annotated[AsyncSession, Depends(get_db)]):
    """Les analyses du dossier (une par exécution), la plus récente d'abord."""
    await _dossier_or_404(db, dossier_id)
    return await DossierAnalysisRepository(db).list_analyses(dossier_id)


@router.get("/{dossier_id}/analyse-dossier", response_model=DossierAnalysisOut)
async def get_current_dossier_analysis(dossier_id: uuid.UUID, db: Annotated[AsyncSession, Depends(get_db)]):
    """L'analyse courante du dossier (la plus récente) avec ses éléments."""
    await _dossier_or_404(db, dossier_id)
    repository = DossierAnalysisRepository(db)
    analysis = await repository.get_current(dossier_id)
    if analysis is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Aucune analyse pour ce dossier")
    return await repository.build_out(analysis)


@router.get("/{dossier_id}/analyses-dossier/{analysis_id}", response_model=DossierAnalysisOut)
async def get_dossier_analysis(
    dossier_id: uuid.UUID, analysis_id: uuid.UUID, db: Annotated[AsyncSession, Depends(get_db)]
):
    repository = DossierAnalysisRepository(db)
    return await repository.build_out(await _analysis_or_404(repository, dossier_id, analysis_id))


@router.get("/{dossier_id}/analyses-dossier/{analysis_id}/units", response_model=list[AnalysisUnitOut])
async def list_analysis_units(
    dossier_id: uuid.UUID, analysis_id: uuid.UUID, db: Annotated[AsyncSession, Depends(get_db)]
):
    repository = DossierAnalysisRepository(db)
    await _analysis_or_404(repository, dossier_id, analysis_id)
    return await repository.list_units(analysis_id)


@router.get(
    "/{dossier_id}/analyses-dossier/{analysis_id}/elements/{element_id}/versions",
    response_model=list[ElementVersionOut],
)
async def list_element_versions(
    dossier_id: uuid.UUID, analysis_id: uuid.UUID, element_id: uuid.UUID, db: Annotated[AsyncSession, Depends(get_db)]
):
    """Historique complet d'un élément, de la plus ancienne à la plus récente."""
    repository = DossierAnalysisRepository(db)
    await _analysis_or_404(repository, dossier_id, analysis_id)
    if await repository.get_element(analysis_id, element_id) is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Élément introuvable")
    return await repository.list_versions(element_id)


@router.post(
    "/{dossier_id}/analyses-dossier/{analysis_id}/elements/{element_id}/restore",
    response_model=ElementVersionOut,
    status_code=status.HTTP_201_CREATED,
)
async def restore_element_version(
    dossier_id: uuid.UUID,
    analysis_id: uuid.UUID,
    element_id: uuid.UUID,
    body: RestoreVersionIn,
    db: Annotated[AsyncSession, Depends(get_db)],
    user: Annotated[RequestContext, Depends(get_current_user)],
):
    """Restaure une version antérieure : ajoute une nouvelle version qui en
    reprend la valeur et devient la version retenue. Rien n'est supprimé."""
    repository = DossierAnalysisRepository(db)
    _ensure_editable(await _analysis_or_404(repository, dossier_id, analysis_id))
    element = await repository.get_element_for_update(analysis_id, element_id)
    if element is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Élément introuvable")
    _ensure_not_locked(element, user.user_id)
    versions = await repository.list_versions(element_id)
    version = next((v for v in versions if v.id == body.version_id), None)
    if version is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Version introuvable pour cet élément")
    try:
        restored = await repository.restore_version(element, version, author_id=user.user_id, reason=body.reason)
    except InvalidElementValueError as error:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_CONTENT, detail=str(error)) from error
    await _release_lock(db, element, user.user_id)
    return restored


@router.post(
    "/{dossier_id}/analyses-dossier/{analysis_id}/elements",
    response_model=AnalysisElementOut,
    status_code=status.HTTP_201_CREATED,
)
async def create_element(
    dossier_id: uuid.UUID,
    analysis_id: uuid.UUID,
    body: ElementCreateIn,
    db: Annotated[AsyncSession, Depends(get_db)],
    user: Annotated[RequestContext, Depends(get_current_user)],
):
    """Ajoute à la main un élément (entité, classification, relation,
    synthèse ou champ) : sa première version est celle de l'instructeur."""
    repository = DossierAnalysisRepository(db)
    analysis = await _analysis_or_404(repository, dossier_id, analysis_id)
    _ensure_editable(analysis)
    try:
        element = await repository.create_element(
            analysis,
            kind=body.kind,
            value=body.value,
            origin=ElementVersionOrigin.INSTRUCTOR,
            **{"definition_name": body.definition_name, **await anchor(db, dossier_id, body)},
            author_id=user.user_id,
            reason=body.reason,
            source_type=body.source_type,
            source_id=body.source_id,
        )
    except (InvalidElementValueError, InvalidAnchorError) as error:
        await db.rollback()
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_CONTENT, detail=str(error)) from error
    return await repository.element_out(element)


@router.post(
    "/{dossier_id}/analyses-dossier/{analysis_id}/objects",
    response_model=list[AnalysisElementOut],
    status_code=status.HTTP_201_CREATED,
)
async def change_objects(
    dossier_id: uuid.UUID,
    analysis_id: uuid.UUID,
    body: ObjectChangesIn,
    db: Annotated[AsyncSession, Depends(get_db)],
    user: Annotated[RequestContext, Depends(get_current_user)],
):
    """Corrige les objets d'un groupe dans un document (droit « valider ») : changer, retirer, ajouter, déplacer des
    valeurs. Tout est enregistré, ou rien."""
    repository = DossierAnalysisRepository(db)
    analysis = await _analysis_or_404(repository, dossier_id, analysis_id)
    _ensure_editable(analysis)
    try:
        touched = await object_corrections.apply(repository, analysis, body, user.user_id)
    except object_corrections.ObjectChangeError as error:
        await db.rollback()
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_CONTENT, detail=str(error)) from error
    except object_corrections.ObjectConflictError as error:
        await db.rollback()
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=str(error)) from error
    except ElementLockedError as error:
        await db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Une de ces valeurs est en cours de modification par une autre personne.",
        ) from error
    return [await repository.element_out(await repository.get_element(analysis_id, e.id)) for e in touched]


@router.post(
    "/{dossier_id}/analyses-dossier/{analysis_id}/elements/{element_id}/versions",
    response_model=ElementVersionOut,
    status_code=status.HTTP_201_CREATED,
)
async def add_element_version(
    dossier_id: uuid.UUID,
    analysis_id: uuid.UUID,
    element_id: uuid.UUID,
    body: ElementVersionCreateIn,
    db: Annotated[AsyncSession, Depends(get_db)],
    user: Annotated[RequestContext, Depends(get_current_user)],
):
    """Apporte une nouvelle valeur à un élément, avec auteur et motif. Elle
    devient la version retenue ; la prédiction du modèle reste conservée."""
    repository = DossierAnalysisRepository(db)
    _ensure_editable(await _analysis_or_404(repository, dossier_id, analysis_id))
    element = await repository.get_element_for_update(analysis_id, element_id)
    if element is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Élément introuvable")
    _ensure_not_locked(element, user.user_id)
    if body.base_version_id is not None and body.base_version_id != element.retained_version_id:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Cet élément a été modifié depuis que vous l'avez ouvert : rechargez-le avant d'enregistrer.",
        )
    try:
        version = await repository.add_version(
            element,
            value=body.value,
            origin=ElementVersionOrigin.INSTRUCTOR,
            author_id=user.user_id,
            reason=body.reason,
            source_type=body.source_type,
            source_id=body.source_id,
            # Changer la valeur ne défait pas une zone corrigée.
            bounding_box_id=await repository.retained_bounding_box_id(element),
            validation_status=body.validation_status,
        )
    except InvalidElementValueError as error:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_CONTENT, detail=str(error)) from error
    await _release_lock(db, element, user.user_id)
    return version


@router.get("/{dossier_id}/analyses-dossier/{analysis_id}/revisions", response_model=list[AnalysisRevisionSummaryOut])
async def list_revisions(dossier_id: uuid.UUID, analysis_id: uuid.UUID, db: Annotated[AsyncSession, Depends(get_db)]):
    repository = DossierAnalysisRepository(db)
    await _analysis_or_404(repository, dossier_id, analysis_id)
    return await repository.list_revisions(analysis_id)


@router.post(
    "/{dossier_id}/analyses-dossier/{analysis_id}/revisions",
    response_model=AnalysisRevisionOut,
    status_code=status.HTTP_201_CREATED,
)
async def create_revision(
    dossier_id: uuid.UUID,
    analysis_id: uuid.UUID,
    body: RevisionIn,
    db: Annotated[AsyncSession, Depends(get_db)],
    user: Annotated[RequestContext, Depends(get_current_user)],
):
    """Instantané de l'analyse : la version retenue de chaque élément."""
    repository = DossierAnalysisRepository(db)
    analysis = await _analysis_or_404(repository, dossier_id, analysis_id)
    revision, items = await repository.create_revision(analysis, author_id=user.user_id, label=body.label)
    return AnalysisRevisionOut(
        **AnalysisRevisionSummaryOut.model_validate(revision).model_dump(),
        items=[RevisionItemOut(element_id=i.element_id, version_id=i.version_id) for i in items],
    )


@router.get("/{dossier_id}/analyses-dossier/{analysis_id}/revisions/{revision_id}", response_model=AnalysisRevisionOut)
async def get_revision(
    dossier_id: uuid.UUID,
    analysis_id: uuid.UUID,
    revision_id: uuid.UUID,
    db: Annotated[AsyncSession, Depends(get_db)],
):
    repository = DossierAnalysisRepository(db)
    await _analysis_or_404(repository, dossier_id, analysis_id)
    revision = await repository.get_revision(analysis_id, revision_id)
    if revision is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Révision introuvable")
    items = await repository.list_revision_items(revision_id)
    return AnalysisRevisionOut(
        **AnalysisRevisionSummaryOut.model_validate(revision).model_dump(),
        items=[RevisionItemOut(element_id=i.element_id, version_id=i.version_id) for i in items],
    )


# --- Jugements sur les résultats (#100) ---


@router.get("/{dossier_id}/analyses-dossier/{analysis_id}/verdicts", response_model=list[VerdictOut])
async def list_verdicts(
    dossier_id: uuid.UUID,
    analysis_id: uuid.UUID,
    db: Annotated[AsyncSession, Depends(get_db)],
    user: Annotated[RequestContext, Depends(get_current_user)],
):
    """Tous les jugements, de chacun, le plus récent d'abord : rien n'est effacé."""
    repository = DossierAnalysisRepository(db)
    await _analysis_or_404(repository, dossier_id, analysis_id)
    return await ElementVerdictRepository(db).list_for_analysis(analysis_id, user)


@router.post(
    "/{dossier_id}/analyses-dossier/{analysis_id}/elements/{element_id}/verdicts",
    response_model=VerdictOut,
    status_code=status.HTTP_201_CREATED,
)
async def add_verdict(
    dossier_id: uuid.UUID,
    analysis_id: uuid.UUID,
    element_id: uuid.UUID,
    body: VerdictIn,
    db: Annotated[AsyncSession, Depends(get_db)],
    user: Annotated[RequestContext, Depends(get_current_user)],
):
    """Juge la valeur retenue d'un élément. Ouvert à toute personne qui voit le dossier ; le jugement s'ajoute aux
    précédents. Seule l'analyse courante, non figée, se juge."""
    repository = DossierAnalysisRepository(db)
    analysis = await _analysis_or_404(repository, dossier_id, analysis_id)
    _ensure_editable(analysis)
    current = await repository.get_current(dossier_id)
    if current is None or current.id != analysis.id:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Seule l'analyse la plus récente se juge")
    element = await repository.get_element(analysis_id, element_id)
    if element is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Élément introuvable")
    if element.retained_version_id is None:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Cet élément n'a pas de valeur à juger")
    return await ElementVerdictRepository(db).add(element, body, user)


@router.get("/{dossier_id}/analyse-dossier/review", response_model=list[ReviewCardOut])
async def list_review_cards(dossier_id: uuid.UUID, db: Annotated[AsyncSession, Depends(get_db)]):
    """Les cartes de relecture de la conversation : une par étape terminée, sur l'analyse courante."""
    await _dossier_or_404(db, dossier_id)
    analysis = await DossierAnalysisRepository(db).get_current(dossier_id)
    if analysis is None:
        return []
    return await ElementVerdictRepository(db).review_cards(analysis)
