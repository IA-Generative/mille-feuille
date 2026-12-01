"""Vues du dossier pour l'agent : le dossier tel que le worker le lisait (`InternalDossierOut`), en dict."""

import uuid

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.analyse import Analyse
from app.models.dossier_analysis import AnalysisElement, AnalysisElementVersion
from app.repositories.dossier_analysis_repository import DossierAnalysisRepository
from app.repositories.dossier_repository import DossierRepository
from app.schemas.dossier import InternalDossierOut


class DossierNotFoundError(Exception):
    pass


async def load_dossier(db: AsyncSession, dossier_id: uuid.UUID | str) -> dict:
    """Le dossier avec ses documents, pages, résumés et étapes d'exécution, à jour de la base."""
    dossier = await DossierRepository(db).get(uuid.UUID(str(dossier_id)))
    if dossier is None:
        raise DossierNotFoundError(f"Dossier {dossier_id} introuvable")
    found = InternalDossierOut.model_validate(dossier).model_dump(mode="json")
    objects = await _objects(db, dossier.id, dossier.analyse_id)
    if objects is not None:
        found["objects"] = objects
    return found


async def _objects(db: AsyncSession, dossier_id: uuid.UUID, analyse_id: uuid.UUID | None) -> list[dict] | None:
    """Les objets des groupes d'extraction d'après l'analyse courante, qui fait foi : une valeur déplacée est dans son
    nouvel objet, une valeur retirée n'y est plus. None si le dossier n'a aucune valeur de groupe."""
    analysis = await DossierAnalysisRepository(db).get_current(dossier_id)
    if analysis is None:
        return None
    rows = (
        await db.execute(
            select(AnalysisElement, AnalysisElementVersion)
            .join(AnalysisElementVersion, AnalysisElementVersion.id == AnalysisElement.retained_version_id)
            .where(AnalysisElement.analysis_id == analysis.id, AnalysisElement.group_name.is_not(None))
            .order_by(AnalysisElement.created_at, AnalysisElement.id)
        )
    ).all()
    if not rows:
        return None
    analyse = await db.get(Analyse, analyse_id) if analyse_id else None
    fields: dict[str, list[str]] = {}
    if analyse is not None:
        await db.refresh(analyse, ["entities"])
        for entity in analyse.entities:
            if entity.group_name:
                fields.setdefault(entity.group_name, []).append(entity.name)

    objects: dict[tuple, dict] = {}
    for element, version in rows:
        if version.validation_status == "rejeté" or not version.group_object:
            continue
        key = (str(element.document_id), element.group_name, version.group_object)
        item = objects.setdefault(
            key, {"document_id": key[0], "group": key[1], "number": key[2], "values": [], "missing": []}
        )
        item["values"].append(
            {
                "field": element.definition_name or "",
                "value": str(version.value.get("value", "")),
                "page": element.first_page_number,
                "review": element.needs_review,
            }
        )
    for item in objects.values():
        order = fields.get(item["group"], [])
        item["values"].sort(key=lambda v: order.index(v["field"]) if v["field"] in order else len(order))
        item["missing"] = [name for name in order if name not in {v["field"] for v in item["values"]}]
    return sorted(objects.values(), key=lambda o: (o["document_id"], o["group"], o["number"]))


def document_label(document: dict) -> str:
    """Nom du document, suivi de sa source s'il en a une (« passeport.pdf — source : Guichet »)."""
    name = document.get("name", "")
    source = (document.get("source") or {}).get("name")
    return f"{name} — source : {source}" if source else name
