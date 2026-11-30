"""Validation humaine d'une prédiction, écrite dans l'analyse de dossier (issue #120).

Remplace l'écriture dans ``prediction_validations`` : la décision de
l'instructeur (validé, corrigé, rejeté) devient une **version d'instructeur**
de l'élément d'analyse qui porte la prédiction, avec la zone corrigée éventuelle.
Le contrat de la route ``.../predictions/{id}/validations`` ne change pas.
"""

import uuid
from typing import Any

from sqlalchemy import or_, select

from app.models.document_page import (
    BoundingBox,
    DocumentPage,
    DocumentPrediction,
    PredictionValidationStatus,
    carrying_element,
)
from app.models.dossier import DossierDocument
from app.models.dossier_analysis import (
    AnalysisElement,
    AnalysisElementKind,
    AnalysisElementVersion,
    DossierAnalysis,
    DossierAnalysisStatus,
    ElementVersionOrigin,
)
from app.repositories.analysis_collaboration_repository import ensure_not_locked_by_other, release_if_holder
from app.repositories.dossier_analysis_repository import DossierAnalysisRepository
from app.services.analysis_builder import prediction_element_args

_REASON = {
    PredictionValidationStatus.VALIDATED: "Validée par l'instructeur",
    PredictionValidationStatus.CORRECTED: "Corrigée par l'instructeur",
    PredictionValidationStatus.REJECTED: "Rejetée par l'instructeur",
}


class StaleResultError(Exception):
    """Le résultat a changé depuis que la personne l'a lu."""


class AnalysisFrozenError(Exception):
    """L'analyse qui porte l'élément est figée : plus aucune modification."""


async def ensure_element(
    repository: DossierAnalysisRepository, prediction: DocumentPrediction, page: DocumentPage
) -> AnalysisElement:
    """Élément d'analyse de la prédiction (le dernier à la porter, relances
    comprises), créé si besoin (prédiction déposée sans unité, ou dossier sans
    analyse) dans l'analyse courante du dossier, elle-même créée si le dossier
    n'en a pas."""
    carriers = (
        await repository.db.execute(
            select(AnalysisElement).where(
                or_(
                    AnalysisElement.source_prediction_id == prediction.id,
                    AnalysisElement.id.in_(
                        select(AnalysisElementVersion.element_id).where(
                            AnalysisElementVersion.prediction_id == prediction.id
                        )
                    ),
                )
            )
        )
    ).scalars()
    existing = carrying_element(list(carriers))
    if existing is not None:
        return existing
    dossier_id = (
        await repository.db.execute(
            select(DossierDocument.dossier_id).where(DossierDocument.id == page.dossier_document_id)
        )
    ).scalar_one()
    analysis = await repository.get_current(dossier_id) or await repository.create_analysis(dossier_id)
    return await repository.create_element(
        analysis, origin=ElementVersionOrigin.MODEL, **prediction_element_args(prediction, page)
    )


async def record_validation(
    repository: DossierAnalysisRepository,
    *,
    prediction: DocumentPrediction,
    page: DocumentPage,
    user_id: str,
    status: PredictionValidationStatus,
    corrected_value: str | None,
    bounding_box: dict[str, Any] | None,
    base_version_id: uuid.UUID | None = None,
) -> AnalysisElementVersion:
    """Ajoute la version d'instructeur correspondant à la décision.

    - validé : la valeur retenue est confirmée ;
    - corrigé : la valeur corrigée devient la version retenue ;
    - rejeté : la valeur est conservée et l'élément est signalé « à revoir »
      (le modèle d'analyse n'a pas d'état « rejeté »).

    Une zone corrigée crée toujours une nouvelle BoundingBox (jamais de mutation
    de celle de la prédiction), rattachée à la page sur laquelle on décide. Sans
    nouvelle zone, celle déjà corrigée reste."""
    element = await ensure_element(repository, prediction, page)
    # Un autre instructeur est en train de modifier cet élément (#118) : ElementLockedError.
    ensure_not_locked_by_other(element, user_id)
    if base_version_id is not None and base_version_id != element.retained_version_id:
        raise StaleResultError()
    analysis = await repository.db.get(DossierAnalysis, element.analysis_id)
    if analysis is not None and analysis.status == DossierAnalysisStatus.FIGEE:
        raise AnalysisFrozenError()

    retained = await repository.db.get(AnalysisElementVersion, element.retained_version_id)
    value = dict(retained.value) if retained is not None else {}
    if status == PredictionValidationStatus.CORRECTED and corrected_value is not None:
        value = {"label" if element.kind == AnalysisElementKind.CLASSIFICATION else "value": corrected_value}

    box_id = retained.bounding_box_id if retained is not None else None
    if bounding_box:
        bbox = BoundingBox(document_page_id=page.id, **bounding_box)
        repository.db.add(bbox)
        await repository.db.flush()
        box_id = bbox.id

    version = await repository.add_version(
        element,
        value=value,
        origin=ElementVersionOrigin.INSTRUCTOR,
        author_id=user_id,
        reason=_REASON[status],
        validation_status=status.value,
        bounding_box_id=box_id,
        commit=False,
    )
    if status == PredictionValidationStatus.REJECTED:
        element.needs_review = True
        element.review_reason = "Prédiction rejetée par un instructeur"
    await release_if_holder(repository.db, element, user_id)
    await repository.db.commit()
    return version
