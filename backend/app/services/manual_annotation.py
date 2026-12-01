"""Où accrocher un élément ajouté à la main sur un document : sa page, la zone et le passage d'où vient la valeur, et la
définition de l'analyse qu'il renseigne. Tout est vérifié contre le dossier : on n'accroche rien ailleurs."""

import uuid
from typing import Any

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.analyse import Analyse, EntityDefinition, LabelDefinition
from app.models.document_page import BoundingBox, DocumentPage
from app.models.dossier import Dossier, DossierDocument
from app.models.dossier_analysis import AnalysisElementKind
from app.schemas.dossier_analysis import ElementCreateIn

_DEFINITIONS = {AnalysisElementKind.ENTITY: EntityDefinition, AnalysisElementKind.CLASSIFICATION: LabelDefinition}


class InvalidAnchorError(Exception):
    """L'ancrage demandé ne tient pas : page d'un autre dossier, passage hors du texte, définition d'une autre
    analyse."""


async def _definition(db: AsyncSession, dossier_id: uuid.UUID, body: ElementCreateIn):
    model = _DEFINITIONS.get(body.kind)
    analyse_id = await db.scalar(select(Dossier.analyse_id).where(Dossier.id == dossier_id))
    definition = await db.get(model, body.definition_id) if model is not None else None
    if definition is None or definition.analyse_id != analyse_id:
        raise InvalidAnchorError("Cette définition n'est pas celle de l'analyse du dossier.")
    return definition


async def _place_in_group(db: AsyncSession, definition, body: ElementCreateIn) -> dict[str, Any]:
    """Le groupe et l'objet d'une valeur annotée. Sans numéro, un groupe répété laisse la valeur hors des objets."""
    group_name = getattr(definition, "group_name", None)
    if group_name is None:
        return {}
    analyse = await db.get(Analyse, definition.analyse_id)
    group = next((g for g in analyse.extraction_groups or [] if g["name"] == group_name), None)
    number = body.group_object
    if group is not None and group["cardinality"] == "unique":
        if number not in (None, 1):
            raise InvalidAnchorError(f"Le groupe « {group_name} » n'a qu'un objet.")
        number = 1
    return {} if number is None else {"group_name": group_name, "group_object": number}


async def anchor(db: AsyncSession, dossier_id: uuid.UUID, body: ElementCreateIn) -> dict[str, Any]:
    """Les champs d'ancrage à donner à la création de l'élément, **sans valider** (la zone est créée dans la même
    transaction)."""
    fields: dict[str, Any] = {}
    if body.definition_id is not None:
        definition = await _definition(db, dossier_id, body)
        fields |= {"definition_id": definition.id, "definition_name": definition.name}
        fields |= await _place_in_group(db, definition, body)
    if body.group_object is not None and "group_object" not in fields:
        raise InvalidAnchorError("Un numéro d'objet demande un champ d'un groupe.")
    if body.page_id is None:
        if body.bounding_box is not None or body.passage is not None:
            raise InvalidAnchorError("Une zone ou un passage demande une page.")
        return fields
    page = await db.scalar(
        select(DocumentPage)
        .join(DossierDocument, DossierDocument.id == DocumentPage.dossier_document_id)
        .where(DocumentPage.id == body.page_id, DossierDocument.dossier_id == dossier_id)
    )
    if page is None:
        raise InvalidAnchorError("Page introuvable dans ce dossier.")
    fields |= {"document_id": page.dossier_document_id, "first_page_number": page.page_number}
    if body.passage is not None:
        if body.passage.char_end > len(page.content or ""):
            raise InvalidAnchorError("Le passage dépasse le texte de la page.")
        fields["passage"] = body.passage.model_dump()
    if body.bounding_box is not None:
        box = BoundingBox(document_page_id=page.id, **body.bounding_box.model_dump())
        db.add(box)
        await db.flush()
        fields["bounding_box_id"] = box.id
    return fields
