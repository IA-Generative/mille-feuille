"""Ce qu'une version du jeu de référence prend, et sa création (#761).

Seules les pages vérifiées en entier des dossiers **visibles de la personne** sont prises. Les résultats attendus d'une
page sont ceux que la liseuse y montre comme décidés : validés, corrigés ou ajoutés à la main, sans les rejetés. Une
page où un résultat attend une décision est écartée."""

import uuid
from dataclasses import dataclass, field

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.core.security.factory import RequestContext
from app.models.analyse import Analyse, EntityDefinition, LabelDefinition
from app.models.document_page import DocumentPage, DocumentPrediction, PageVerification, PredictionKind
from app.models.dossier import Dossier, DossierDocument, ExecutionStep, ExecutionStepKind, ExecutionStepStatus
from app.models.dossier_analysis import (
    AnalysisElement,
    AnalysisElementKind,
    AnalysisElementVersion,
    DossierAnalysis,
    ElementVersionOrigin,
)
from app.models.reference_set import ReferenceSetPage, ReferenceSetResult, ReferenceSetVersion
from app.schemas.reference_set import ReferenceSetAsideOut, ReferenceSetPreviewOut, ReferenceSetVersionOut
from app.services import verification_coverage
from app.services.current_predictions import current_prediction_clause
from app.services.dossier_access import visible_clause

_REJECTED, _VALIDATED = "rejeté", "validé"


class EmptyReferenceSetError(Exception):
    """Aucune page à prendre."""


@dataclass
class Expected:
    kind: str
    definition_id: uuid.UUID
    definition_name: str
    value: str
    group_name: str | None = None
    group_object: int | None = None


@dataclass
class Selected:
    page_id: uuid.UUID
    dossier_id: uuid.UUID
    coverage: dict
    results: list[Expected] = field(default_factory=list)


@dataclass
class Selection:
    pages: list[Selected]
    set_aside: ReferenceSetAsideOut


def _by_hand(element: AnalysisElement, retained: AnalysisElementVersion) -> bool:
    return element.latest_model_version_id is None and retained.prediction_id is None


def _decided(element: AnalysisElement, retained: AnalysisElementVersion) -> bool:
    """Quelqu'un a décidé de ce résultat : ajouté à la main, validé, corrigé ou rejeté."""
    return (
        _by_hand(element, retained)
        or retained.validation_status in (_VALIDATED, _REJECTED)
        or retained.origin == ElementVersionOrigin.INSTRUCTOR
    )


class _Definitions:
    """Les classes et entités en cours d'une analyse, pour rattacher un résultat à l'une d'elles."""

    def __init__(
        self, labels: list[LabelDefinition], entities: list[EntityDefinition], groups: list[dict] | None = None
    ) -> None:
        self.current = verification_coverage.current_definitions(labels, entities, groups)
        self.labels = {label.name: label for label in labels}
        self.entities = {entity.id: entity for entity in entities}
        self.entity_names = {entity.name: entity for entity in entities}

    def covered(self, coverage: dict) -> dict:
        """Ce pour quoi la page est complète aujourd'hui : vérifié, et inchangé depuis."""
        return {
            group: {
                key: fingerprint
                for key, fingerprint in coverage.get(group, {}).items()
                if self.current[group].get(key, (None, None))[1] == fingerprint
            }
            for group in verification_coverage.KINDS
        }

    def expected(self, element: AnalysisElement, retained: AnalysisElementVersion) -> Expected | None:
        """None pour un résultat qui ne se rattache à aucune classe ou entité en cours."""
        if element.kind == AnalysisElementKind.CLASSIFICATION:
            # Une classe corrigée garde l'identifiant de celle du modèle : c'est la valeur retenue qui dit laquelle.
            label = self.labels.get(str(retained.value.get("label", "")))
            return None if label is None else Expected("label", label.id, label.name, label.name)
        entity = self.entities.get(element.definition_id) or self.entity_names.get(element.definition_name)
        if entity is None:
            return None
        grouped = bool(element.group_name and retained.group_object)
        return Expected(
            "entity",
            entity.id,
            entity.name,
            str(retained.value.get("value", "")),
            element.group_name if grouped else None,
            retained.group_object if grouped else None,
        )


class ReferenceSetRepository:
    def __init__(self, db: AsyncSession) -> None:
        self.db = db

    async def _definitions(self, analyse_id: uuid.UUID) -> _Definitions:
        found = []
        for model in (LabelDefinition, EntityDefinition):
            query = select(model).where(model.analyse_id == analyse_id).order_by(model.position)
            found.append(list(await self.db.scalars(query)))
        groups = await self.db.scalar(select(Analyse.extraction_groups).where(Analyse.id == analyse_id))
        return _Definitions(*found, groups)

    async def _verified(self, analyse_id: uuid.UUID, user: RequestContext) -> list:
        """(vérification, page, dossier) des pages actuellement vérifiées des dossiers visibles."""
        rows = await self.db.execute(
            select(PageVerification, DocumentPage, DossierDocument.dossier_id)
            .join(DocumentPage, DocumentPage.id == PageVerification.document_page_id)
            .join(DossierDocument, DossierDocument.id == DocumentPage.dossier_document_id)
            .join(Dossier, Dossier.id == DossierDocument.dossier_id)
            .where(Dossier.analyse_id == analyse_id, visible_clause(user))
            .order_by(PageVerification.created_at, PageVerification.id)
        )
        latest = {page.id: (verification, page, dossier_id) for verification, page, dossier_id in rows}
        return [row for row in latest.values() if row[0].verified]

    async def _current_elements(self, dossier_ids: set[uuid.UUID]) -> tuple[set, list]:
        """Les dossiers qui ont une analyse, et les (dossier, élément, version retenue) de leur analyse courante."""
        last = (
            select(DossierAnalysis.dossier_id, func.max(DossierAnalysis.sequence).label("sequence"))
            .where(DossierAnalysis.dossier_id.in_(dossier_ids))
            .group_by(DossierAnalysis.dossier_id)
            .subquery()
        )
        newest = (
            select(DossierAnalysis.id, DossierAnalysis.dossier_id)
            .join(
                last,
                (last.c.dossier_id == DossierAnalysis.dossier_id) & (last.c.sequence == DossierAnalysis.sequence),
            )
            .subquery()
        )
        analysed = set(await self.db.scalars(select(newest.c.dossier_id)))
        rows = await self.db.execute(
            select(newest.c.dossier_id, AnalysisElement, AnalysisElementVersion)
            .join(AnalysisElement, AnalysisElement.analysis_id == newest.c.id)
            .join(AnalysisElementVersion, AnalysisElementVersion.id == AnalysisElement.retained_version_id)
            .where(AnalysisElement.kind.in_([AnalysisElementKind.CLASSIFICATION, AnalysisElementKind.ENTITY]))
        )
        return analysed, list(rows.all())

    async def _unfinished(self, dossier_ids: set[uuid.UUID]) -> set[uuid.UUID]:
        """Les dossiers dont la classification ou l'extraction tourne ou a échoué : leurs résultats sont partiels."""
        return set(
            await self.db.scalars(
                select(ExecutionStep.dossier_id).where(
                    ExecutionStep.dossier_id.in_(dossier_ids),
                    ExecutionStep.kind.in_([ExecutionStepKind.CLASSIFICATION, ExecutionStepKind.EXTRACTION]),
                    ExecutionStep.status != ExecutionStepStatus.TERMINE,
                )
            )
        )

    async def _by_prediction(self, from_model: list[tuple]) -> dict[uuid.UUID, tuple]:
        """L'élément de chaque prédiction, comme la liseuse le retrouve : par la dernière version du modèle, sinon par
        la version retenue."""
        latest = [element.latest_model_version_id for element, _ in from_model if element.latest_model_version_id]
        rows = await self.db.execute(
            select(AnalysisElementVersion.id, AnalysisElementVersion.prediction_id).where(
                AnalysisElementVersion.id.in_(latest)
            )
        )
        predictions = dict(rows.all())
        found = {}
        for element, retained in from_model:
            prediction_id = predictions.get(element.latest_model_version_id) or retained.prediction_id
            if prediction_id is not None:
                found[prediction_id] = (element, retained)
        return found

    async def select_pages(self, analyse_id: uuid.UUID, user: RequestContext) -> Selection:
        definitions = await self._definitions(analyse_id)
        verified = await self._verified(analyse_id, user)
        dossier_ids = {dossier_id for _, _, dossier_id in verified}
        analysed, rows = await self._current_elements(dossier_ids)
        unfinished = await self._unfinished(dossier_ids) & analysed

        # Les valeurs du modèle présentes sur chaque page (une valeur peut en couvrir plusieurs).
        predicted: dict[uuid.UUID, list[uuid.UUID]] = {}
        page_ids = [page.id for _, page, _ in verified]
        predictions = await self.db.scalars(
            select(DocumentPrediction)
            .options(selectinload(DocumentPrediction.pages))
            .where(
                DocumentPrediction.kind == PredictionKind.ENTITY,
                DocumentPrediction.pages.any(DocumentPage.id.in_(page_ids)),
                current_prediction_clause(),
            )
        )
        for prediction in predictions:
            for page in prediction.pages:
                predicted.setdefault(page.id, []).append(prediction.id)

        classes: dict[tuple, list[tuple]] = {}
        by_hand: dict[tuple, list[tuple]] = {}
        from_model: list[tuple] = []
        for _, element, retained in rows:
            place = (element.document_id, element.first_page_number)
            if element.kind == AnalysisElementKind.CLASSIFICATION:
                classes.setdefault(place, []).append((element, retained))
            elif _by_hand(element, retained):
                by_hand.setdefault(place, []).append((element, retained))
            else:
                from_model.append((element, retained))
        by_prediction = await self._by_prediction(from_model)

        pages: list[Selected] = []
        aside = {"pending": 0, "unfinished": 0, "outdated": 0}
        for verification, page, dossier_id in verified:
            coverage = definitions.covered(verification.coverage or {})
            if not any(coverage.values()):
                aside["outdated"] += 1
                continue
            if dossier_id in unfinished:
                aside["unfinished"] += 1
                continue
            place = (page.dossier_document_id, page.page_number)
            values = [by_prediction.get(prediction_id) for prediction_id in predicted.get(page.id, [])]
            found = [*classes.get(place, []), *values, *by_hand.get(place, [])]
            # Une valeur du modèle sans élément n'a été vue par personne.
            if any(item is None or not _decided(*item) for item in found):
                aside["pending"] += 1
                continue
            selected = Selected(page_id=page.id, dossier_id=dossier_id, coverage=coverage)
            seen = set()
            for element, retained in found:
                if retained.validation_status == _REJECTED:
                    continue
                result = definitions.expected(element, retained)
                if result is None:
                    continue
                group = "labels" if result.kind == "label" else "entities"
                # La même valeur dans deux objets fait deux résultats : la mesure par objet en a besoin.
                key = (result.definition_id, result.value, result.group_object)
                # Pas de résultat attendu pour ce que la page n'a pas été vérifiée ; deux méthodes d'accord n'en font
                # qu'un.
                if str(result.definition_id) in coverage[group] and key not in seen:
                    seen.add(key)
                    selected.results.append(result)
            pages.append(selected)
        return Selection(pages=pages, set_aside=ReferenceSetAsideOut(**aside))

    async def preview(self, analyse_id: uuid.UUID, user: RequestContext) -> ReferenceSetPreviewOut:
        selection = await self.select_pages(analyse_id, user)
        return ReferenceSetPreviewOut(
            pages=len(selection.pages),
            dossiers=len({page.dossier_id for page in selection.pages}),
            set_aside=selection.set_aside,
        )

    async def versions(self, analyse_id: uuid.UUID) -> list[ReferenceSetVersionOut]:
        """De la plus récente à la plus ancienne."""
        rows = await self.db.execute(
            select(
                ReferenceSetVersion,
                func.count(ReferenceSetPage.id),
                func.count(DossierDocument.dossier_id.distinct()),
            )
            .outerjoin(ReferenceSetPage, ReferenceSetPage.version_id == ReferenceSetVersion.id)
            .outerjoin(DocumentPage, DocumentPage.id == ReferenceSetPage.document_page_id)
            .outerjoin(DossierDocument, DossierDocument.id == DocumentPage.dossier_document_id)
            .where(ReferenceSetVersion.analyse_id == analyse_id)
            .group_by(ReferenceSetVersion.id)
            .order_by(ReferenceSetVersion.number.desc())
        )
        return [
            ReferenceSetVersionOut(
                number=version.number,
                created_at=version.created_at,
                created_by=version.created_by,
                created_by_name=version.created_by_name,
                pages=pages,
                dossiers=dossiers,
            )
            for version, pages, dossiers in rows
        ]

    async def freeze(self, analyse_id: uuid.UUID, user: RequestContext) -> ReferenceSetVersionOut:
        # Deux créations en même temps se suivent : le numéro est pris sous le verrou de l'analyse.
        await self.db.execute(select(Analyse.id).where(Analyse.id == analyse_id).with_for_update())
        selection = await self.select_pages(analyse_id, user)
        if not selection.pages:
            raise EmptyReferenceSetError
        last = await self.db.scalar(
            select(func.max(ReferenceSetVersion.number)).where(ReferenceSetVersion.analyse_id == analyse_id)
        )
        version = ReferenceSetVersion(
            analyse_id=analyse_id,
            number=(last or 0) + 1,
            has_objects=True,
            created_by=user.user_id,
            created_by_name=f"{user.first_name} {user.last_name}".strip() or None,
            pages=[
                ReferenceSetPage(
                    document_page_id=page.page_id,
                    coverage=page.coverage,
                    results=[ReferenceSetResult(**vars(result)) for result in page.results],
                )
                for page in selection.pages
            ],
        )
        self.db.add(version)
        await self.db.commit()
        return next(v for v in await self.versions(analyse_id) if v.number == (last or 0) + 1)
