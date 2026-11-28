"""Qualité des propositions de valeurs, tirée du journal des champs (#145).

Chaque **proposition** (de l'agent, ou de l'analyse) a une issue : acceptée, modifiée, rejetée, régénérée (une autre
proposition l'a remplacée sans décision), ou encore en attente. Une décision est rattachée à la proposition qu'elle
tranche : c'est elle qui porte la version du prompt et le modèle."""

import difflib
import json
import uuid
from collections import defaultdict
from dataclasses import dataclass
from datetime import datetime
from typing import Any, Literal

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.document_draft import (
    DocumentDraft,
    DocumentFieldEvent,
    DocumentFieldVersion,
    FieldEventKind,
    FieldOrigin,
    FieldStatus,
)
from app.models.document_template import DocumentTemplateVersion
from app.repositories.document_draft_repository import is_assembly_time, template_definitions
from app.schemas.document_metrics import CorrectionExampleOut, FieldMetricsOut

GroupBy = Literal["field", "template", "prompt_version", "model"]
Origin = Literal["agent", "analysis"]

_PROPOSALS = (FieldEventKind.PROPOSED, FieldEventKind.REGENERATED)
_DECISIONS = {
    FieldEventKind.ACCEPTED: "accepted",
    FieldEventKind.MODIFIED: "modified",
    FieldEventKind.REJECTED: "rejected",
}


@dataclass
class Filters:
    since: datetime | None = None
    until: datetime | None = None
    template_id: uuid.UUID | None = None
    prompt_version: str | None = None
    model: str | None = None
    origin: Origin = "agent"


@dataclass
class _Proposal:
    draft_id: uuid.UUID
    dossier_id: uuid.UUID
    template_name: str
    field_name: str
    prompt_version: str | None
    model: str | None
    value: Any
    outcome: str | None = None
    final: Any = None
    review_seconds: float | None = None
    decided_at: datetime | None = None


def distance(proposed: Any, final: Any) -> float:
    """Ampleur d'une correction, de 0 (identique) à 1."""
    first, second = (v if isinstance(v, str) else json.dumps(v, ensure_ascii=False) for v in (proposed, final))
    return round(1 - difflib.SequenceMatcher(None, first, second).ratio(), 3)


def _mean(values: list[float]) -> float | None:
    return round(sum(values) / len(values), 3) if values else None


class DocumentMetricsRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def _proposals(self, filters: Filters) -> list[_Proposal]:
        statement = (
            select(
                DocumentFieldEvent,
                DocumentFieldVersion.value,
                DocumentFieldVersion.origin,
                DocumentDraft.dossier_id,
                DocumentDraft.template_id,
                DocumentTemplateVersion.name,
            )
            .join(DocumentDraft, DocumentDraft.id == DocumentFieldEvent.draft_id)
            .join(DocumentTemplateVersion, DocumentTemplateVersion.id == DocumentDraft.template_version_id)
            .outerjoin(DocumentFieldVersion, DocumentFieldVersion.id == DocumentFieldEvent.version_id)
            .order_by(DocumentFieldEvent.seq)
        )
        if filters.template_id:
            statement = statement.where(DocumentDraft.template_id == filters.template_id)

        # La proposition en attente de chaque champ de chaque brouillon.
        pending: dict[tuple[uuid.UUID, str], _Proposal] = {}
        found: list[tuple[_Proposal, datetime]] = []
        for event, value, origin, dossier_id, _template_id, template_name in await self.db.execute(statement):
            key = (event.draft_id, event.field_name)
            kind = FieldEventKind(event.kind)
            if kind in _PROPOSALS:
                if key in pending:
                    pending[key].outcome = "regenerated"
                    del pending[key]
                wanted = FieldOrigin.AGENT if filters.origin == "agent" else FieldOrigin.ANALYSIS
                if origin == wanted:
                    pending[key] = _Proposal(
                        event.draft_id,
                        dossier_id,
                        template_name,
                        event.field_name,
                        event.prompt_version,
                        event.model,
                        value,
                    )
                    found.append((pending[key], event.created_at))
            elif kind in _DECISIONS and key in pending:
                proposal = pending.pop(key)
                proposal.outcome = _DECISIONS[kind]
                proposal.final = value
                proposal.review_seconds = event.duration_seconds
                proposal.decided_at = event.created_at

        return [
            proposal
            for proposal, proposed_at in found
            if (filters.since is None or proposed_at >= filters.since)
            and (filters.until is None or proposed_at < filters.until)
            and (filters.prompt_version is None or proposal.prompt_version == filters.prompt_version)
            and (filters.model is None or proposal.model == filters.model)
        ]

    async def aggregate(self, filters: Filters, group_by: GroupBy) -> list[FieldMetricsOut]:
        proposals = await self._proposals(filters)
        key_of = {
            "field": lambda p: f"{p.template_name} › {p.field_name}",
            "template": lambda p: p.template_name,
            "prompt_version": lambda p: p.prompt_version or "inconnue",
            "model": lambda p: p.model or "inconnu",
        }[group_by]
        groups: dict[str, list[_Proposal]] = defaultdict(list)
        for proposal in proposals:
            groups[key_of(proposal)].append(proposal)
        not_filled = await self._not_filled(filters, group_by) if group_by in ("field", "template") else {}

        rows = []
        for key in {*groups, *not_filled}:
            items = groups.get(key, [])
            outcomes = {name: sum(p.outcome == name for p in items) for name in (*_DECISIONS.values(), "regenerated")}
            decided = sum(outcomes.values())
            rate = lambda name: round(outcomes[name] / decided, 3) if decided else None  # noqa: B023, E731
            rows.append(
                FieldMetricsOut(
                    key=key,
                    proposals=len(items),
                    decided=decided,
                    **outcomes,
                    acceptance_rate=rate("accepted"),
                    modification_rate=rate("modified"),
                    rejection_rate=rate("rejected"),
                    regeneration_rate=rate("regenerated"),
                    mean_correction=_mean([distance(p.value, p.final) for p in items if p.outcome == "modified"]),
                    mean_review_seconds=_mean([p.review_seconds for p in items if p.review_seconds is not None]),
                    not_filled=not_filled.get(key, 0) if group_by in ("field", "template") else None,
                )
            )
        # Les plus corrigés d'abord : là où la génération se trompe.
        return sorted(rows, key=lambda r: (-(r.modified + r.rejected + r.regenerated), r.key))

    async def _not_filled(self, filters: Filters, group_by: GroupBy) -> dict[str, int]:
        """Champs dont la dernière version n'a pas de valeur."""
        statement = (
            select(
                DocumentFieldVersion.draft_id,
                DocumentFieldVersion.field_name,
                DocumentFieldVersion.status,
                DocumentTemplateVersion,
            )
            .join(DocumentDraft, DocumentDraft.id == DocumentFieldVersion.draft_id)
            .join(DocumentTemplateVersion, DocumentTemplateVersion.id == DocumentDraft.template_version_id)
            .distinct(DocumentFieldVersion.draft_id, DocumentFieldVersion.field_name)
            .order_by(
                DocumentFieldVersion.draft_id,
                DocumentFieldVersion.field_name,
                DocumentFieldVersion.version_number.desc(),
            )
        )
        if filters.template_id:
            statement = statement.where(DocumentDraft.template_id == filters.template_id)
        if filters.since:
            statement = statement.where(DocumentDraft.created_at >= filters.since)
        if filters.until:
            statement = statement.where(DocumentDraft.created_at < filters.until)
        counts: dict[str, int] = defaultdict(int)
        # Les champs posés à la génération (date, version) n'ont jamais de valeur dans un brouillon : non comptés.
        automatic: dict[uuid.UUID, set[str]] = {}
        for _draft_id, field_name, status, version in await self.db.execute(statement):
            if version.id not in automatic:
                automatic[version.id] = {d.name for d in template_definitions(version) if is_assembly_time(d)}
            if status == FieldStatus.NON_RENSEIGNE and field_name not in automatic[version.id]:
                counts[f"{version.name} › {field_name}" if group_by == "field" else version.name] += 1
        return counts

    async def examples(self, filters: Filters, field_name: str | None, limit: int) -> list[CorrectionExampleOut]:
        """Les corrections les plus fortes : valeur proposée et valeur retenue."""
        corrected = [
            p
            for p in await self._proposals(filters)
            if p.outcome == "modified" and (field_name is None or p.field_name == field_name)
        ]
        corrected.sort(key=lambda p: (-distance(p.value, p.final), p.decided_at))
        return [
            CorrectionExampleOut(
                dossier_id=p.dossier_id,
                template_name=p.template_name,
                field_name=p.field_name,
                proposed=p.value,
                final=p.final,
                distance=distance(p.value, p.final),
                prompt_version=p.prompt_version,
                model=p.model,
                decided_at=p.decided_at,
            )
            for p in corrected[:limit]
        ]
