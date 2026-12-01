"""Relance et groupes d'extraction (#781) : reporter les corrections d'une personne sur les objets recalculés.

Un objet n'a pas d'identité propre d'une exécution à l'autre : il est reconnu par ce que le modèle y avait trouvé, les
champs d'identification d'abord. Pour un objet reconnu, la correction est rejouée sur la valeur que le modèle redonne
(« à revoir ») ; sinon la valeur de la personne est conservée à côté. Un objet qu'elle avait entièrement retiré le
reste. Sans correspondance, elle garde un objet à part : rien n'est rattaché au hasard."""

import uuid
from collections import defaultdict
from collections.abc import Callable

from sqlalchemy import select
from sqlalchemy.orm import selectinload

from app.models.analyse import Analyse
from app.models.dossier import Dossier
from app.models.dossier_analysis import (
    AnalysisElement,
    AnalysisElementVersion,
    AnalysisUnit,
    DossierAnalysis,
    ElementVersionOrigin,
)
from app.repositories.dossier_analysis_repository import DossierAnalysisRepository

REVIEW_REASON = "Les objets ont été recalculés : votre correction est conservée, à revoir."
_REJECTED = "rejeté"


def _normalized(value: dict) -> str:
    return " ".join(str(value.get("value", "")).casefold().split())


def _retained(element: AnalysisElement) -> AnalysisElementVersion | None:
    return next((v for v in element.versions if v.id == element.retained_version_id), None)


def _model(element: AnalysisElement) -> AnalysisElementVersion | None:
    return next((v for v in element.versions if v.id == element.latest_model_version_id), None)


def _by_human(element: AnalysisElement) -> bool:
    retained = _retained(element)
    return retained is not None and retained.origin == ElementVersionOrigin.INSTRUCTOR


def _undone(element: AnalysisElement) -> bool:
    """La personne est revenue à ce que le modèle avait dit (geste annulé) : il n'y a rien à reporter."""
    retained, model = _retained(element), _model(element)
    return (
        model is not None
        and retained.validation_status is None
        and retained.group_object == model.group_object
        and _normalized(retained.value) == _normalized(model.value)
    )


def _signatures(elements: list[AnalysisElement]) -> dict[int, set[tuple[str, str]]]:
    """Ce que le modèle avait mis dans chaque objet : (champ, valeur)."""
    found: dict[int, set[tuple[str, str]]] = defaultdict(set)
    for element in elements:
        model = _model(element)
        if model is not None and model.group_object:
            found[model.group_object].add((element.definition_name or "", _normalized(model.value)))
    return found


def match_objects(
    old: dict[int, set[tuple[str, str]]], new: dict[int, set[tuple[str, str]]], keys: set[str], single: bool
) -> dict[int, int]:
    """Ancien objet -> nouvel objet. Des champs d'identification différents interdisent le rapprochement ; sinon il faut
    au moins une valeur commune, et les identifiants communs pèsent le plus. Un nouvel objet n'est pris qu'une fois."""
    if single:
        return {number: min(new) for number in old} if new else {}
    scores = []
    for before, left in old.items():
        for after, right in new.items():
            left_keys, right_keys = {p for p in left if p[0] in keys}, {p for p in right if p[0] in keys}
            if left_keys and right_keys and not left_keys & right_keys:
                continue
            common = left & right
            if common:
                scores.append((sum(10 if field in keys else 1 for field, _ in common), -before, -after))
    mapping: dict[int, int] = {}
    for _, before, after in sorted(scores, reverse=True):
        if -before not in mapping and -after not in mapping.values():
            mapping[-before] = -after
    return mapping


async def _definitions(repository: DossierAnalysisRepository, dossier_id: uuid.UUID) -> tuple[dict, dict]:
    """Champs d'identification et cardinalité de chaque groupe de l'analyse du dossier."""
    analyse_id = await repository.db.scalar(select(Dossier.analyse_id).where(Dossier.id == dossier_id))
    analyse = await repository.db.get(Analyse, analyse_id) if analyse_id else None
    if analyse is None:
        return {}, {}
    await repository.db.refresh(analyse, ["entities"])
    keys: dict[str, set[str]] = defaultdict(set)
    for entity in analyse.entities:
        if entity.group_name and entity.identifies:
            keys[entity.group_name].add(entity.name)
    return keys, {group["name"]: group["cardinality"] for group in analyse.extraction_groups or []}


def _numbering(mapping: dict[int, int], taken: list[int]) -> Callable[[int], int]:
    """Le nouveau numéro d'un ancien objet : celui qu'on lui a reconnu, sinon un numéro à lui, le même à chaque fois."""
    allocated: dict[int, int] = {}

    def target(number: int) -> int:
        if number in mapping:
            return mapping[number]
        if number not in allocated:
            allocated[number] = max([0, *taken, *mapping.values(), *allocated.values()]) + 1
        return allocated[number]

    return target


async def _replay(
    repository: DossierAnalysisRepository,
    element: AnalysisElement,
    value: dict,
    number: int,
    decision: AnalysisElementVersion,
) -> None:
    """Refait sur un élément recalculé la décision d'une personne, qui reste signée d'elle, « à revoir »."""
    await repository.add_version(
        element,
        value=value,
        origin=ElementVersionOrigin.INSTRUCTOR,
        author_id=decision.author_id,
        reason=decision.reason,
        validation_status=decision.validation_status,
        origin_version_id=decision.id,
        group_object=number,
        commit=False,
        notify=False,
    )
    element.needs_review, element.review_reason = True, REVIEW_REASON


async def carry_over_objects(repository: DossierAnalysisRepository, analysis: DossierAnalysis) -> int:
    """À la fin de l'extraction. Les unités reprises ont déjà copié leurs objets tels quels ; seules les corrections des
    (groupe, document) recalculés sont rejouées. Idempotent. Renvoie le nombre de corrections reportées."""
    from app.services.analysis_carryover import copy_element  # import tardif : ce module est appelé par lui

    if analysis.previous_analysis_id is None:
        return 0
    db = repository.db

    async def grouped(analysis_id: uuid.UUID) -> dict[tuple[str, uuid.UUID], list[AnalysisElement]]:
        result = await db.execute(
            select(AnalysisElement)
            .options(selectinload(AnalysisElement.versions))
            .where(
                AnalysisElement.analysis_id == analysis_id,
                AnalysisElement.group_name.is_not(None),
                AnalysisElement.document_id.is_not(None),
            )
            .order_by(AnalysisElement.created_at, AnalysisElement.id)
            .execution_options(populate_existing=True)
        )
        found: dict[tuple[str, uuid.UUID], list[AnalysisElement]] = defaultdict(list)
        for element in result.scalars().all():
            found[(element.group_name, element.document_id)].append(element)
        return found

    previous = await grouped(analysis.previous_analysis_id)
    current = await grouped(analysis.id)
    units = (await db.execute(select(AnalysisUnit).where(AnalysisUnit.analysis_id == analysis.id))).scalars().all()
    reused = {
        ((u.description or {}).get("group_name"), (u.description or {}).get("document_id"))
        for u in units
        if u.source_unit_id is not None
    }
    keys, cardinality = await _definitions(repository, analysis.dossier_id)

    count = 0
    for (group, document_id), before in previous.items():
        after = current.get((group, document_id), [])
        copied = {e.origin_element_id for e in after if e.origin_element_id}
        if (group, str(document_id)) in reused:
            # Les valeurs ajoutées à la main n'appartiennent à aucune unité : elles gardent leur objet.
            for source in before:
                if source.unit_id is None and source.id not in copied:
                    await copy_element(repository, source, analysis.id, unit_id=None)
                    count += 1
            continue
        humans = [e for e in before if _by_human(e) and not _undone(e)]
        if not humans:
            continue
        fresh = [e for e in after if e.origin_element_id is None and _model(e) is not None]
        mapping = match_objects(
            _signatures(before), _signatures(fresh), keys.get(group, set()), cardinality.get(group) == "unique"
        )
        taken = [_retained(e).group_object or 0 for e in after if _retained(e)]
        target = _numbering(mapping, taken)

        used: set[uuid.UUID] = {e.id for e in after if e.origin_element_id}
        # Les objets entièrement retirés le restent, avec tout ce que le modèle y remet.
        removed: dict[int, AnalysisElementVersion] = {}
        by_object: dict[int, list[AnalysisElement]] = defaultdict(list)
        for element in before:
            if _retained(element) is not None:
                by_object[_retained(element).group_object or 0].append(element)
        for number, elements in by_object.items():
            if all(_by_human(e) and _retained(e).validation_status == _REJECTED for e in elements):
                removed[number] = _retained(elements[0])

        for source in humans:
            if source.id in copied:
                continue
            retained, model = _retained(source), _model(source)
            number = retained.group_object or 0
            twin = None
            if model is not None and model.group_object in mapping:
                twin = next(
                    (
                        e
                        for e in fresh
                        if e.id not in used
                        and e.definition_name == source.definition_name
                        and _model(e).group_object == mapping[model.group_object]
                        and _normalized(_model(e).value) == _normalized(model.value)
                    ),
                    None,
                )
            if twin is not None:
                used.add(twin.id)
                await _replay(repository, twin, retained.value, target(number), retained)
                twin.origin_element_id = source.id
            elif retained.validation_status != _REJECTED:
                copy = await copy_element(
                    repository, source, analysis.id, unit_id=None, needs_review=True, review_reason=REVIEW_REASON
                )
                kept = await db.get(AnalysisElementVersion, copy.retained_version_id)
                kept.group_object = target(number)
            else:
                continue
            count += 1

        for number, version in removed.items():
            if number not in mapping:
                continue
            for element in fresh:
                if element.id not in used and _model(element).group_object == mapping[number]:
                    used.add(element.id)
                    await _replay(repository, element, _model(element).value, mapping[number], version)
    await db.commit()
    return count
