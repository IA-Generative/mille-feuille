"""Métriques de génération (#145) sur un journal connu."""

import uuid
from typing import Any

from document_helpers import create_draft, field, make_dossier, make_template, meta, run
from fastapi.testclient import TestClient

from app.models.document_draft import (
    DocumentFieldEvent,
    DocumentFieldVersion,
    FieldEventKind,
    FieldOrigin,
    FieldStatus,
)
from app.repositories.document_metrics_repository import distance
from tests.access_support import As


def _journal(client: TestClient, draft_id: str, name: str, steps: list[tuple]) -> None:
    """Écrit un journal : (genre d'événement, valeur, origine, version de prompt, modèle, durée)."""

    async def write(db: Any) -> None:
        for number, (kind, value, origin, prompt, model, duration) in enumerate(steps, start=100):
            version = DocumentFieldVersion(
                draft_id=uuid.UUID(draft_id),
                field_name=name,
                version_number=number,
                value=value,
                status=FieldStatus.PROPOSE if value is not None else FieldStatus.NON_RENSEIGNE,
                origin=origin,
                sources=[],
                prompt_version=prompt,
                model=model,
            )
            db.add(version)
            await db.flush()
            db.add(
                DocumentFieldEvent(
                    draft_id=uuid.UUID(draft_id),
                    field_name=name,
                    kind=kind,
                    version_id=version.id,
                    duration_seconds=duration,
                    prompt_version=prompt,
                    model=model,
                    sources=[],
                )
            )
            await db.flush()
        await db.commit()

    run(client, write)


def _setup(client: TestClient) -> tuple[str, str]:
    dossier_id, _ = make_dossier(client)
    fields = [field("decision"), field("motif"), field("date", meta("generated_at"), type="date")]
    template_id = make_template(client, fields, dossier_id=dossier_id)
    draft = create_draft(client, dossier_id, template_id)
    return template_id, draft["id"]


def agent(value: str, prompt: str = "p1", model: str = "m1", kind: FieldEventKind = FieldEventKind.PROPOSED) -> tuple:
    return (kind, value, FieldOrigin.AGENT, prompt, model, None)


def human(kind: FieldEventKind, value: Any, duration: float = 10.0) -> tuple:
    return (kind, value, FieldOrigin.INSTRUCTOR, None, None, duration)


def _metrics(client: TestClient, template_id: str, **params) -> dict[str, dict]:
    response = client.get("/api/admin/document-metrics", params={"template_id": template_id, **params})
    assert response.status_code == 200, response.text
    return {row["key"].split(" › ")[-1]: row for row in response.json()}


def test_each_proposal_has_one_outcome_attributed_to_its_prompt_and_model(client) -> None:
    template_id, draft_id = _setup(client)
    _journal(
        client,
        draft_id,
        "decision",
        [
            agent("Accordée"),
            human(FieldEventKind.ACCEPTED, "Accordée", 20),
            agent("Refusée", prompt="p2", model="m2"),
            human(FieldEventKind.MODIFIED, "Accordée partiellement", 40),
            agent("Un essai", prompt="p2", model="m2"),
            # Remplacée sans décision : régénérée.
            agent("Un autre", prompt="p2", model="m2", kind=FieldEventKind.REGENERATED),
            human(FieldEventKind.REJECTED, None, 6),
            agent("En attente", prompt="p2", model="m2"),
        ],
    )

    row = _metrics(client, template_id)["decision"]

    assert (row["proposals"], row["decided"]) == (5, 4)
    assert (row["accepted"], row["modified"], row["regenerated"], row["rejected"]) == (1, 1, 1, 1)
    assert row["acceptance_rate"] == 0.25
    assert row["mean_review_seconds"] == 22.0
    assert row["mean_correction"] == distance("Refusée", "Accordée partiellement")
    by_prompt = _metrics(client, template_id, group_by="prompt_version")
    assert (by_prompt["p1"]["acceptance_rate"], by_prompt["p2"]["acceptance_rate"]) == (1.0, 0.0)
    assert _metrics(client, template_id, group_by="model", prompt_version="p2").keys() == {"m2"}
    # « motif » n'a jamais eu de valeur.
    assert _metrics(client, template_id)["motif"]["not_filled"] == 1
    # Un champ posé à la génération n'est pas « non renseigné ».
    assert "date" not in _metrics(client, template_id)


def test_proposals_from_the_analysis_are_counted_apart(client) -> None:
    template_id, draft_id = _setup(client)
    _journal(
        client,
        draft_id,
        "decision",
        [
            (FieldEventKind.PROPOSED, "De l'analyse", FieldOrigin.ANALYSIS, None, None, None),
            human(FieldEventKind.ACCEPTED, "De l'analyse"),
        ],
    )

    assert _metrics(client, template_id).get("decision", {}).get("proposals", 0) == 0
    assert _metrics(client, template_id, origin="analysis")["decision"]["accepted"] == 1


def test_examples_give_the_biggest_corrections_first(client) -> None:
    template_id, draft_id = _setup(client)
    _journal(
        client,
        draft_id,
        "decision",
        [
            agent("Accordee"),
            human(FieldEventKind.MODIFIED, "Accordée"),
            agent("Refusée"),
            human(FieldEventKind.MODIFIED, "Sans suite"),
        ],
    )

    found = client.get("/api/admin/document-metrics/examples", params={"template_id": template_id}).json()

    assert [(e["proposed"], e["final"]) for e in found] == [("Refusée", "Sans suite"), ("Accordee", "Accordée")]


def test_metrics_are_for_administrators_only(client, world) -> None:
    with As(world["alice"]):
        assert client.get("/api/admin/document-metrics").status_code == 403
        assert client.get("/api/admin/document-metrics/examples").status_code == 403
