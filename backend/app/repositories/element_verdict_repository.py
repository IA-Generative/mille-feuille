"""Jugements sur les résultats d'une analyse (#100) et cartes de relecture de la conversation."""

import uuid

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.security.factory import RequestContext
from app.models.dossier import DossierDocument, ExecutionStep, ExecutionStepKind, ExecutionStepStatus
from app.models.dossier_analysis import AnalysisElement, AnalysisElementKind, AnalysisElementVersion, DossierAnalysis
from app.models.element_verdict import ElementVerdict
from app.schemas.element_verdict import ReviewCardOut, ReviewItemOut, VerdictIn, VerdictOut

# L'étape d'exécution et le type de résultat qu'elle produit.
REVIEWED_STEPS = {
    ExecutionStepKind.CLASSIFICATION: AnalysisElementKind.CLASSIFICATION,
    ExecutionStepKind.EXTRACTION: AnalysisElementKind.ENTITY,
}


def _out(verdict: ElementVerdict, user: RequestContext) -> VerdictOut:
    return VerdictOut(
        id=verdict.id,
        element_id=verdict.element_id,
        version_id=verdict.version_id,
        verdict=verdict.verdict,
        reason=verdict.reason,
        comment=verdict.comment or "",
        author_id=verdict.author_id,
        author_name=verdict.author_name,
        mine=verdict.author_id == user.user_id,
        created_at=verdict.created_at,
    )


def _text(value: dict) -> str:
    return str(value.get("label", value.get("value", value.get("text", ""))))


class ElementVerdictRepository:
    def __init__(self, db: AsyncSession) -> None:
        self.db = db

    async def list_for_analysis(self, analysis_id: uuid.UUID, user: RequestContext) -> list[VerdictOut]:
        """Tous les jugements des éléments de l'analyse, le plus récent d'abord."""
        rows = await self.db.scalars(
            select(ElementVerdict)
            .join(AnalysisElement, AnalysisElement.id == ElementVerdict.element_id)
            .where(AnalysisElement.analysis_id == analysis_id)
            .order_by(ElementVerdict.created_at.desc(), ElementVerdict.id)
        )
        return [_out(row, user) for row in rows]

    async def add(self, element: AnalysisElement, body: VerdictIn, user: RequestContext) -> VerdictOut:
        """Ajoute un jugement sur la version retenue de l'élément. Rien n'est remplacé."""
        name = f"{user.first_name} {user.last_name}".strip() or user.email or user.user_id
        verdict = ElementVerdict(
            element_id=element.id,
            version_id=element.retained_version_id,
            verdict=body.verdict,
            reason=body.reason,
            comment=body.comment.strip() or None,
            author_id=user.user_id,
            author_name=name,
        )
        self.db.add(verdict)
        await self.db.commit()
        await self.db.refresh(verdict)
        return _out(verdict, user)

    async def review_cards(self, analysis: DossierAnalysis) -> list[ReviewCardOut]:
        """Une carte par étape terminée du dossier, avec les résultats de l'analyse courante."""
        steps = await self.db.scalars(
            select(ExecutionStep)
            .where(
                ExecutionStep.dossier_id == analysis.dossier_id,
                ExecutionStep.kind.in_(list(REVIEWED_STEPS)),
                ExecutionStep.status == ExecutionStepStatus.TERMINE,
            )
            .order_by(ExecutionStep.ended_at.desc())
        )
        latest: dict[ExecutionStepKind, ExecutionStep] = {}
        for step in steps:
            latest.setdefault(step.kind, step)
        if not latest:
            return []

        rows = await self.db.execute(
            select(AnalysisElement, AnalysisElementVersion, DossierDocument.name)
            .join(AnalysisElementVersion, AnalysisElementVersion.id == AnalysisElement.retained_version_id)
            .outerjoin(DossierDocument, DossierDocument.id == AnalysisElement.document_id)
            .where(
                AnalysisElement.analysis_id == analysis.id,
                AnalysisElement.kind.in_([REVIEWED_STEPS[kind] for kind in latest]),
            )
        )
        items: dict[AnalysisElementKind, list[ReviewItemOut]] = {kind: [] for kind in REVIEWED_STEPS.values()}
        for element, version, document_name in rows:
            items[element.kind].append(
                ReviewItemOut(
                    element_id=element.id,
                    version_id=version.id,
                    name=element.definition_name or "Classification",
                    value=_text(version.value),
                    document_name=document_name,
                    page=element.first_page_number,
                    confidence=version.confidence,
                )
            )
        cards = []
        for kind, step in sorted(latest.items(), key=lambda entry: entry[1].ended_at or entry[1].started_at):
            found = items[REVIEWED_STEPS[kind]]
            if not found:
                continue
            # Les moins sûrs d'abord ; une valeur apportée à la main (sans confiance) en dernier.
            found.sort(key=lambda item: (item.confidence is None, item.confidence or 0, item.name))
            cards.append(
                ReviewCardOut(
                    id=f"{analysis.id}:{kind.value}",
                    step=kind.value,
                    analysis_id=analysis.id,
                    finished_at=step.ended_at,
                    items=found,
                )
            )
        return cards
