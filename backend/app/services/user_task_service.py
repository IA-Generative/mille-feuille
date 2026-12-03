"""Service de gestion des UserTask (issue #62).

Centralise la création et la mise à jour des lignes ``user_tasks`` pour
permettre le suivi des tâches asynchrones lancées par un utilisateur.

Les étapes d'un lancement de dossier ont chacune leur tâche, **de même identifiant que l'étape**, suivie par le
backend lui-même (fonctions ``*_step_task*``, dans la transaction de l'appelant).

Deux autres points d'entrée :
- ``create_task`` : appelée par les routers backend juste après le dispatch
  Celery, pour persister la tâche avec son ``celery_task_id``.
- ``update_task`` : appelée par le router interne (callback worker) pour
  faire évoluer le statut (PENDING → RUNNING → SUCCESS/FAILURE).
"""

import uuid
from collections.abc import Collection
from datetime import UTC, datetime
from uuid import UUID

from sqlalchemy import func, select, update
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.dossier import (
    Dossier,
    DossierDocument,
    ExecutionStep,
    ExecutionStepKind,
    ExecutionStepStatus,
    TextExtractionStatus,
)
from app.models.user_task import UserTask, UserTaskKind, UserTaskStatus
from app.schemas.user_task import UserTaskUpdateIn

# Libellés par défaut associés à chaque type de tâche.
_DEFAULT_LABELS: dict[UserTaskKind, str] = {
    UserTaskKind.TEXT_EXTRACTION: "Extraction de texte",
    UserTaskKind.CLASSIFICATION: "Classification documentaire",
    UserTaskKind.ENTITY_EXTRACTION: "Extraction d'entités",
    UserTaskKind.AGENT_EXECUTION: "Exécution des agents",
    UserTaskKind.CHAT_RESPONSE: "Réponse de l'assistant",
    UserTaskKind.HELPER_CHAT: "Réponse de l'agent helper",
    UserTaskKind.DOCUMENT_SUMMARY: "Résumé de document",
    UserTaskKind.DOSSIER_SUMMARY: "Résumé du dossier",
    UserTaskKind.ANALYSE_SUGGESTION: "Suggestions d'analyse",
    UserTaskKind.DOCUMENT_INDEXING: "Embedding du document",
}


_STEP_KINDS: dict[ExecutionStepKind, UserTaskKind] = {
    ExecutionStepKind.CLASSIFICATION: UserTaskKind.CLASSIFICATION,
    ExecutionStepKind.EXTRACTION: UserTaskKind.ENTITY_EXTRACTION,
    ExecutionStepKind.AGENT: UserTaskKind.AGENT_EXECUTION,
}
_ACTIVE = (UserTaskStatus.PENDING, UserTaskStatus.RUNNING)


def add_step_tasks(db: AsyncSession, user_id: str, dossier: Dossier, steps: Collection[ExecutionStep]) -> None:
    """Une tâche en cours par étape lancée, **sans valider**. Les étapes doivent déjà avoir leur identifiant."""
    for step in steps:
        db.add(
            UserTask(
                id=step.id,
                user_id=user_id,
                kind=_STEP_KINDS[step.kind],
                status=UserTaskStatus.RUNNING,
                label=f"{step.label} — {dossier.name}",
                target_id=dossier.id,
                target_type="dossier",
                started_at=step.started_at,
            )
        )


async def finish_step_task(db: AsyncSession, step: ExecutionStep) -> None:
    """Reporte la fin d'une étape sur sa tâche, **sans valider**. Sans effet pour une étape sans tâche (lancement sans
    personne) ou une tâche déjà close (dossier arrêté)."""
    failed = step.status == ExecutionStepStatus.ECHEC
    await db.execute(
        update(UserTask)
        .where(UserTask.id == step.id, UserTask.status.in_(_ACTIVE))
        .values(
            status=UserTaskStatus.FAILURE if failed else UserTaskStatus.SUCCESS,
            error=step.output if failed else None,
            ended_at=step.ended_at,
        )
    )


def indexing_task_id(document_id: UUID) -> UUID:
    """Identifiant de la tâche d'embedding d'un document, dérivé de celui du document (comme les étapes)."""
    return uuid.uuid5(document_id, "indexation")


async def start_document_task(
    db: AsyncSession,
    *,
    user_id: str,
    kind: UserTaskKind,
    document,
    dossier_id: UUID | None,  # noqa: ANN001
) -> None:
    """Tâche en cours pour un document (extraction de texte ou embedding), **sans valider**. L'identifiant est celui du
    document (extraction) ou en dérive (embedding) : le worker n'a rien à mémoriser."""
    task_id = document.id if kind == UserTaskKind.TEXT_EXTRACTION else indexing_task_id(document.id)
    verb = "Extraction du texte" if kind == UserTaskKind.TEXT_EXTRACTION else "Embedding"
    await db.merge(
        UserTask(
            id=task_id,
            user_id=user_id,
            kind=kind,
            status=UserTaskStatus.RUNNING,
            label=f"{verb} — {document.name}",
            target_id=dossier_id,
            target_type="dossier",
            started_at=datetime.now(UTC),
        )
    )


async def finish_document_task(db: AsyncSession, task_id: UUID, *, error: str | None = None) -> None:
    """Clôt la tâche d'un document, **sans valider**. Sans effet si elle n'existe pas ou est déjà close."""
    await db.execute(
        update(UserTask)
        .where(UserTask.id == task_id, UserTask.status.in_(_ACTIVE))
        .values(
            status=UserTaskStatus.FAILURE if error else UserTaskStatus.SUCCESS,
            error=error,
            ended_at=datetime.now(UTC),
        )
    )


async def stop_step_tasks(db: AsyncSession, dossier_id: UUID) -> None:
    """Clôt les tâches encore en cours d'un dossier qu'on arrête, **sans valider**."""
    await db.execute(
        update(UserTask)
        .where(UserTask.target_id == dossier_id, UserTask.target_type == "dossier", UserTask.status.in_(_ACTIVE))
        .values(status=UserTaskStatus.FAILURE, error="Traitement arrêté.", ended_at=datetime.now(UTC))
    )


async def create_task(
    db: AsyncSession,
    *,
    user_id: str,
    kind: UserTaskKind,
    celery_task_id: str | None = None,
    label: str | None = None,
    target_id: UUID | None = None,
    target_type: str | None = None,
) -> UserTask:
    """Crée et persiste une ligne ``user_tasks``.

    Appelée par les routers juste après ``dispatch_*`` pour mémoriser la
    tâche. Le ``celery_task_id`` permet ensuite au worker de mettre à jour
    la ligne via le callback interne.
    """
    task = UserTask(
        user_id=user_id,
        kind=kind,
        status=UserTaskStatus.PENDING,
        celery_task_id=celery_task_id,
        label=label or _DEFAULT_LABELS.get(kind, kind.value),
        target_id=target_id,
        target_type=target_type,
    )
    db.add(task)
    await db.commit()
    await db.refresh(task)
    return task


async def update_task(
    db: AsyncSession,
    task_id: UUID,
    payload: UserTaskUpdateIn,
) -> UserTask | None:
    """Met à jour une tâche (statut, erreur, horodatages).

    Retourne la tâche mise à jour, ou ``None`` si elle n'existe pas.
    """
    values: dict = {"status": payload.status}
    if payload.error is not None:
        values["error"] = payload.error
    if payload.started_at is not None:
        values["started_at"] = payload.started_at
    if payload.ended_at is not None:
        values["ended_at"] = payload.ended_at

    stmt = update(UserTask).where(UserTask.id == task_id).values(**values).returning(UserTask)
    result = await db.execute(stmt)
    row = result.scalar_one_or_none()
    await db.commit()
    return row


async def get_user_tasks(
    db: AsyncSession,
    user_id: str,
    *,
    status: UserTaskStatus | None = None,
    limit: int = 50,
) -> list[UserTask]:
    """Liste les tâches d'un utilisateur, triées par date de création
    décroissante (plus récentes d'abord). Optionnellement filtrées par
    statut."""
    stmt = select(UserTask).where(UserTask.user_id == user_id)
    if status is not None:
        stmt = stmt.where(UserTask.status == status)
    stmt = stmt.order_by(UserTask.created_at.desc()).limit(limit)
    result = await db.execute(stmt)
    return list(result.scalars().all())


async def get_task(db: AsyncSession, task_id: UUID, user_id: str) -> UserTask | None:
    """Récupère une tâche par son ID, en vérifiant qu'elle appartient bien
    à l'utilisateur."""
    stmt = select(UserTask).where(UserTask.id == task_id, UserTask.user_id == user_id)
    result = await db.execute(stmt)
    return result.scalar_one_or_none()


async def chat_readiness(db: AsyncSession, dossier_id: UUID) -> tuple[int, int]:
    """(documents dont le texte n'est pas encore extrait, documents en cours d'embedding) : le chat répond quand les
    deux sont à zéro, car il ne cherche que dans les pages indexées."""
    extracting = await db.scalar(
        select(func.count())
        .select_from(DossierDocument)
        .where(
            DossierDocument.dossier_id == dossier_id,
            DossierDocument.text_extraction_status.in_(
                (TextExtractionStatus.EN_ATTENTE, TextExtractionStatus.EN_COURS)
            ),
        )
    )
    indexing = await db.scalar(
        select(func.count())
        .select_from(UserTask)
        .where(
            UserTask.target_id == dossier_id,
            UserTask.kind == UserTaskKind.DOCUMENT_INDEXING,
            UserTask.status.in_(_ACTIVE),
        )
    )
    return extracting or 0, indexing or 0
