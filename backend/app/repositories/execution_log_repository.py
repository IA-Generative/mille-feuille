"""Les journaux qu'on garde au-delà de l'exécution en cours : les exécutions passées d'un dossier et l'extraction de
texte de ses documents. Dans les deux cas, les `KEPT_RUNS` dernières seulement."""

import uuid
from collections.abc import Sequence

from sqlalchemy import delete, func, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models.dossier import DossierDocument, ExecutionStep
from app.models.execution_log import DocumentLog, DossierLogRun, ExecutionLogLevel
from app.schemas.dossier import ExecutionStepOut

KEPT_RUNS = 3


class ExecutionLogRepository:
    def __init__(self, db: AsyncSession) -> None:
        self.db = db

    async def archive_run(self, dossier_id: uuid.UUID) -> None:
        """Fige le journal de l'exécution en place avant qu'une relance la supprime, **sans valider**. L'exécution à
        venir comptant parmi les `KEPT_RUNS`, on en garde une de moins."""
        steps = (
            (
                await self.db.execute(
                    select(ExecutionStep)
                    .options(selectinload(ExecutionStep.logs))
                    .where(ExecutionStep.dossier_id == dossier_id)
                    .order_by(ExecutionStep.started_at, ExecutionStep.label)
                    .execution_options(populate_existing=True)
                )
            )
            .scalars()
            .all()
        )
        if not steps:
            return
        for step in steps:
            step.logs.sort(key=lambda log: log.created_at)
        self.db.add(
            DossierLogRun(
                dossier_id=dossier_id,
                started_at=min(step.started_at for step in steps),
                steps=[ExecutionStepOut.model_validate(step).model_dump(mode="json") for step in steps],
            )
        )
        await self.db.flush()
        kept = (
            select(DossierLogRun.id)
            .where(DossierLogRun.dossier_id == dossier_id)
            .order_by(DossierLogRun.started_at.desc())
            .limit(KEPT_RUNS - 1)
        )
        await self.db.execute(
            delete(DossierLogRun).where(DossierLogRun.dossier_id == dossier_id, DossierLogRun.id.not_in(kept))
        )

    async def past_runs(self, dossier_id: uuid.UUID) -> Sequence[DossierLogRun]:
        result = await self.db.execute(
            select(DossierLogRun)
            .where(DossierLogRun.dossier_id == dossier_id)
            .order_by(DossierLogRun.started_at.desc())
        )
        return result.scalars().all()

    async def _last_attempt(self, document_id: uuid.UUID) -> int:
        query = select(func.max(DocumentLog.attempt)).where(DocumentLog.document_id == document_id)
        return await self.db.scalar(query) or 0

    async def start_attempt(self, document_id: uuid.UUID, message: str) -> None:
        """Ouvre une nouvelle extraction dans le journal du document et oublie les plus anciennes, **sans valider**."""
        attempt = await self._last_attempt(document_id) + 1
        self.db.add(DocumentLog(document_id=document_id, attempt=attempt, message=message))
        await self.db.execute(
            delete(DocumentLog).where(
                DocumentLog.document_id == document_id, DocumentLog.attempt <= attempt - KEPT_RUNS
            )
        )

    async def add_document_log(
        self, document_id: uuid.UUID, message: str, level: ExecutionLogLevel = ExecutionLogLevel.INFO
    ) -> None:
        """Ajoute une ligne à l'extraction en cours du document, **sans valider**."""
        attempt = await self._last_attempt(document_id) or 1
        self.db.add(DocumentLog(document_id=document_id, attempt=attempt, level=level, message=message[:1000]))

    async def document_logs(self, dossier_id: uuid.UUID) -> list[tuple[DossierDocument, list[DocumentLog]]]:
        """Les documents du dossier, chacun avec son journal d'extraction (dans l'ordre d'écriture)."""
        documents = (
            (
                await self.db.execute(
                    select(DossierDocument)
                    .where(DossierDocument.dossier_id == dossier_id)
                    .order_by(DossierDocument.created_at)
                )
            )
            .scalars()
            .all()
        )
        lines = (
            await self.db.execute(
                select(DocumentLog)
                .where(DocumentLog.document_id.in_([d.id for d in documents]))
                .order_by(DocumentLog.attempt, DocumentLog.created_at)
            )
        ).scalars()
        by_document: dict[uuid.UUID, list[DocumentLog]] = {}
        for line in lines:
            by_document.setdefault(line.document_id, []).append(line)
        return [(document, by_document.get(document.id, [])) for document in documents]
