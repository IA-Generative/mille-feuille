"""Corrections des objets d'un groupe d'extraction (#781) : changer, retirer, ajouter ou déplacer des valeurs. Un geste
(déplacer, fusionner, supprimer un objet) touche plusieurs valeurs : il est enregistré en entier ou pas du tout. Chaque
changement ajoute une version à son élément, rien n'est effacé."""

from sqlalchemy import func, select

from app.models.analyse import Analyse
from app.models.document_page import DocumentPage
from app.models.dossier import Dossier, DossierDocument
from app.models.dossier_analysis import (
    AnalysisElement,
    AnalysisElementKind,
    AnalysisElementVersion,
    DossierAnalysis,
    ElementVersionOrigin,
)
from app.repositories.analysis_collaboration_repository import ensure_not_locked_by_other
from app.repositories.dossier_analysis_repository import DossierAnalysisRepository
from app.schemas.dossier_analysis import ObjectChangesIn

REJECTED, CORRECTED = "rejeté", "corrigé"


class ObjectChangeError(Exception):
    """Le changement ne tient pas : document, groupe, champ ou élément qui n'est pas celui du dossier."""


class ObjectConflictError(Exception):
    """Une valeur a changé depuis que la personne l'a vue."""


async def _page(
    repository: DossierAnalysisRepository,
    analysis: DossierAnalysis,
    body: ObjectChangesIn,
    number: int,
    wanted: int | None,
) -> int | None:
    """La page d'une valeur ajoutée : sans page, elle n'entrerait pas dans le jeu de référence."""
    db = repository.db
    pages = set(
        await db.scalars(select(DocumentPage.page_number).where(DocumentPage.dossier_document_id == body.document_id))
    )
    if wanted is not None:
        if wanted not in pages:
            raise ObjectChangeError(f"Ce document n'a pas de page {wanted}.")
        return wanted
    of_object = await db.scalar(
        select(func.min(AnalysisElement.first_page_number))
        .join(AnalysisElementVersion, AnalysisElementVersion.id == AnalysisElement.retained_version_id)
        .where(
            AnalysisElement.analysis_id == analysis.id,
            AnalysisElement.document_id == body.document_id,
            AnalysisElement.group_name == body.group_name,
            AnalysisElementVersion.group_object == number,
        )
    )
    return of_object or min(pages, default=None)


async def apply(
    repository: DossierAnalysisRepository, analysis: DossierAnalysis, body: ObjectChangesIn, user_id: str
) -> list[AnalysisElement]:
    """Applique les changements et rend les éléments touchés ou créés, dans l'ordre demandé. Sans valider la
    transaction en cas d'erreur : l'appelant l'annule."""
    db = repository.db
    document = await db.get(DossierDocument, body.document_id)
    if document is None or document.dossier_id != analysis.dossier_id:
        raise ObjectChangeError("Ce document n'est pas dans le dossier.")
    analyse_id = await db.scalar(select(Dossier.analyse_id).where(Dossier.id == analysis.dossier_id))
    analyse = await db.get(Analyse, analyse_id) if analyse_id else None
    if analyse is not None:
        await db.refresh(analyse, ["entities"])
    fields = {e.name: e for e in analyse.entities if e.group_name == body.group_name} if analyse else {}

    touched: list[AnalysisElement] = []
    for change in body.changes:
        if change.element_id is None:
            definition = fields.get(change.definition_name or "")
            if definition is None or change.value is None or change.rejected:
                raise ObjectChangeError("Une valeur ajoutée demande un champ du groupe et un texte.")
            page = await _page(repository, analysis, body, change.object, change.page_number)
            element = await repository.create_element(
                analysis,
                kind=AnalysisElementKind.ENTITY,
                value={"value": change.value},
                origin=ElementVersionOrigin.INSTRUCTOR,
                definition_id=definition.id,
                definition_name=definition.name,
                document_id=document.id,
                first_page_number=page,
                group_name=body.group_name,
                group_object=change.object,
                author_id=user_id,
                reason=body.reason,
                commit=False,
            )
        else:
            element = await repository.get_element_for_update(analysis.id, change.element_id)
            if element is None or element.document_id != document.id or element.group_name != body.group_name:
                raise ObjectChangeError("Cette valeur n'est pas de ce groupe dans ce document.")
            ensure_not_locked_by_other(element, user_id)
            retained = await db.get(AnalysisElementVersion, element.retained_version_id)
            if change.base_version_id is not None and change.base_version_id != retained.id:
                raise ObjectConflictError("Ces valeurs ont été modifiées entre-temps : rechargez le dossier.")
            value = retained.value["value"] if change.value is None else change.value
            model = (
                await db.get(AnalysisElementVersion, element.latest_model_version_id)
                if element.latest_model_version_id
                else None
            )
            if change.rejected:
                status = REJECTED
            elif value != retained.value["value"]:
                # Revenir à ce que le modèle avait dit (annulation) n'est plus une correction.
                status = None if model is not None and model.value["value"] == value else CORRECTED
            else:
                # Un déplacement ne juge pas la valeur ; annuler un retrait la remet comme non jugée.
                status = None if retained.validation_status == REJECTED else retained.validation_status
            await repository.add_version(
                element,
                value={"value": value},
                origin=ElementVersionOrigin.INSTRUCTOR,
                author_id=user_id,
                reason=body.reason,
                validation_status=status,
                bounding_box_id=retained.bounding_box_id,
                group_object=change.object,
                commit=False,
                notify=False,
            )
        touched.append(element)
    await db.commit()
    # Les réponses prêtes lisent ces valeurs : rafraîchies une fois, après l'enregistrement.
    await repository._refresh_question_answers(touched[0])
    return touched
