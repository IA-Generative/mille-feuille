"""Métriques d'une analyse (#102) : où elle se trompe, d'après les jugements (#100) et les corrections.

Un résultat non jugé **n'est pas compté juste**. Les chiffres portent sur l'analyse courante de chaque dossier de
l'analyse ; les exemples, qui reprennent des valeurs, sur les seuls dossiers visibles de la personne."""

import statistics
import uuid
from collections import defaultdict
from datetime import UTC, datetime

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import aliased

from app.core.security.factory import RequestContext
from app.models.document_page import PredictionValidationStatus
from app.models.dossier import (
    Dossier,
    DossierDocument,
    ExecutionStep,
    ExecutionStepKind,
    ExecutionStepStatus,
    TextExtractionStatus,
)
from app.models.dossier_analysis import (
    AnalysisElement,
    AnalysisElementKind,
    AnalysisElementVersion,
    DossierAnalysis,
    ElementVersionOrigin,
)
from app.models.element_verdict import ElementVerdict, VerdictValue
from app.models.token_usage import TokenUsage
from app.schemas.analysis_quality import (
    AnalysisQualityOut,
    DefinitionQualityOut,
    ErrorExampleOut,
    TechnicalQualityOut,
)
from app.services.dossier_access import visible_clause

MAX_EXAMPLES = 10
_KINDS = (AnalysisElementKind.CLASSIFICATION, AnalysisElementKind.ENTITY)


def _text(value: dict | None) -> str:
    value = value or {}
    return str(value.get("label", value.get("value", "")))


class AnalysisQualityRepository:
    def __init__(self, db: AsyncSession) -> None:
        self.db = db

    async def _current_analyses(self, analyse_id: uuid.UUID) -> list[DossierAnalysis]:
        latest = aliased(DossierAnalysis)
        rows = await self.db.scalars(
            select(DossierAnalysis)
            .join(Dossier, Dossier.id == DossierAnalysis.dossier_id)
            .where(
                Dossier.analyse_id == analyse_id,
                DossierAnalysis.sequence
                == select(func.max(latest.sequence)).where(latest.dossier_id == Dossier.id).scalar_subquery(),
            )
        )
        return list(rows)

    async def compute(
        self, analyse_id: uuid.UUID, user: RequestContext, *, version: str | None, model: str | None
    ) -> AnalysisQualityOut:
        analyses = await self._current_analyses(analyse_id)
        versions = sorted({a.analyse_version for a in analyses if a.analyse_version}, reverse=True)
        models = sorted({a.model for a in analyses if a.model})
        version = version or (versions[0] if versions else None)
        chosen = [
            a
            for a in analyses
            if (version is None or a.analyse_version == version) and (model is None or a.model == model)
        ]
        ids = [a.id for a in chosen]
        dossier_ids = [a.dossier_id for a in chosen]
        return AnalysisQualityOut(
            version=version,
            model=model,
            versions=versions,
            models=models,
            definitions=await self._definitions(ids),
            examples=await self._examples(ids, user),
            technical=await self._technical(dossier_ids, chosen),
            computed_at=datetime.now(UTC),
        )

    async def _definitions(self, analysis_ids: list[uuid.UUID]) -> list[DefinitionQualityOut]:
        if not analysis_ids:
            return []
        retained = aliased(AnalysisElementVersion)
        model_version = aliased(AnalysisElementVersion)
        rows = (
            await self.db.execute(
                select(AnalysisElement, retained, model_version)
                .outerjoin(retained, retained.id == AnalysisElement.retained_version_id)
                .outerjoin(model_version, model_version.id == AnalysisElement.latest_model_version_id)
                .where(AnalysisElement.analysis_id.in_(analysis_ids), AnalysisElement.kind.in_(_KINDS))
            )
        ).all()
        last_verdict = await self._last_verdicts([element.id for element, _, _ in rows])

        groups: dict[tuple[str, str], dict[str, int]] = defaultdict(lambda: defaultdict(int))
        for element, kept, predicted in rows:
            # Une classe se lit dans la valeur du modèle ; un élément ajouté à la main, dans sa propre valeur.
            if element.kind == AnalysisElementKind.CLASSIFICATION:
                name = _text((predicted or kept).value if (predicted or kept) else None) or "Sans classe"
            else:
                name = element.definition_name or "Sans nom"
            counts = groups[(element.kind.value, name)]
            counts["results"] += 1
            if predicted is None:
                counts["added"] += 1
            elif kept is not None and kept.origin == ElementVersionOrigin.INSTRUCTOR and kept.value != predicted.value:
                counts["corrected"] += 1
            if kept is not None and kept.validation_status == PredictionValidationStatus.REJECTED.value:
                counts["rejected"] += 1
            verdict = last_verdict.get(element.id)
            if verdict is not None:
                counts["judged"] += 1
                counts["correct"] += verdict == VerdictValue.CORRECT
        return sorted(
            (
                DefinitionQualityOut(
                    kind=kind,
                    name=name,
                    **{k: c.get(k, 0) for k in ("results", "judged", "correct", "corrected", "rejected", "added")},
                )
                for (kind, name), c in groups.items()
            ),
            key=lambda row: (-(row.corrected + row.rejected + row.added), row.kind, row.name),
        )

    async def _last_verdicts(self, element_ids: list[uuid.UUID]) -> dict[uuid.UUID, str]:
        """Le jugement le plus récent de chaque élément, toutes personnes confondues."""
        if not element_ids:
            return {}
        rows = await self.db.execute(
            select(ElementVerdict.element_id, ElementVerdict.verdict)
            .where(ElementVerdict.element_id.in_(element_ids))
            .distinct(ElementVerdict.element_id)
            .order_by(ElementVerdict.element_id, ElementVerdict.created_at.desc())
        )
        return dict(rows.all())

    async def _examples(self, analysis_ids: list[uuid.UUID], user: RequestContext) -> list[ErrorExampleOut]:
        if not analysis_ids:
            return []
        retained = aliased(AnalysisElementVersion)
        model_version = aliased(AnalysisElementVersion)
        rows = await self.db.execute(
            select(
                AnalysisElement, retained.value, model_version.value, DossierDocument.name, DossierAnalysis.dossier_id
            )
            .join(retained, retained.id == AnalysisElement.retained_version_id)
            .join(model_version, model_version.id == AnalysisElement.latest_model_version_id)
            .join(DossierAnalysis, DossierAnalysis.id == AnalysisElement.analysis_id)
            .join(Dossier, Dossier.id == DossierAnalysis.dossier_id)
            .outerjoin(DossierDocument, DossierDocument.id == AnalysisElement.document_id)
            .where(
                AnalysisElement.analysis_id.in_(analysis_ids),
                AnalysisElement.kind.in_(_KINDS),
                retained.origin == ElementVersionOrigin.INSTRUCTOR,
                retained.value != model_version.value,
                visible_clause(user),
            )
            .order_by(retained.created_at.desc())
            .limit(MAX_EXAMPLES)
        )
        return [
            ErrorExampleOut(
                name=element.definition_name or "Classification",
                model_value=_text(predicted),
                retained_value=_text(kept),
                document_name=document_name,
                page=element.first_page_number,
                dossier_id=dossier_id,
            )
            for element, kept, predicted, document_name, dossier_id in rows
        ]

    async def _technical(self, dossier_ids: list[uuid.UUID], analyses: list[DossierAnalysis]) -> TechnicalQualityOut:
        if not dossier_ids:
            return TechnicalQualityOut(
                dossiers=0, failed_steps=0, documents_without_text=0, median_seconds=None, tokens_per_dossier=None
            )
        failed = await self.db.scalar(
            select(func.count())
            .select_from(ExecutionStep)
            .where(
                ExecutionStep.dossier_id.in_(dossier_ids),
                ExecutionStep.kind.in_([ExecutionStepKind.CLASSIFICATION, ExecutionStepKind.EXTRACTION]),
                ExecutionStep.status == ExecutionStepStatus.ECHEC,
            )
        )
        without_text = await self.db.scalar(
            select(func.count())
            .select_from(DossierDocument)
            .where(
                DossierDocument.dossier_id.in_(dossier_ids),
                DossierDocument.text_extraction_status == TextExtractionStatus.ECHEC,
            )
        )
        durations = [(a.ended_at - a.started_at).total_seconds() for a in analyses if a.started_at and a.ended_at]
        tokens = await self.db.scalar(
            select(func.sum(TokenUsage.total_tokens)).where(TokenUsage.dossier_id.in_(dossier_ids))
        )
        return TechnicalQualityOut(
            dossiers=len(dossier_ids),
            failed_steps=failed or 0,
            documents_without_text=without_text or 0,
            median_seconds=round(statistics.median(durations), 1) if durations else None,
            tokens_per_dossier=round(tokens / len(dossier_ids)) if tokens else None,
        )
