"""Jugements sur les résultats d'une analyse (#100) : en ajout seul, ouverts à qui voit le dossier."""

import uuid
from datetime import UTC, datetime

from fastapi.testclient import TestClient

from app.db import async_session_factory
from app.models.dossier import ExecutionStep, ExecutionStepKind, ExecutionStepStatus
from app.models.dossier_analysis import AnalysisElementKind, ElementVersionOrigin
from app.repositories.dossier_analysis_repository import DossierAnalysisRepository


def _setup(client: TestClient):
    analyse_id = client.post("/api/analyses", json={"name": "Jugements", "description": "t"}).json()["id"]
    dossier_id = client.post("/api/dossiers", json={"name": "Dossier", "analyse_id": analyse_id}).json()["id"]

    async def build():
        async with async_session_factory() as db:
            repository = DossierAnalysisRepository(db)
            analysis = await repository.create_analysis(uuid.UUID(dossier_id))
            made = {}
            for kind, name, value, confidence in [
                (AnalysisElementKind.CLASSIFICATION, None, {"label": "Facture"}, 0.9),
                (AnalysisElementKind.ENTITY, "Adresse", {"value": "12 rue des Lilas"}, 0.4),
                (AnalysisElementKind.ENTITY, "Nom", {"value": "Camille Exemple"}, 0.95),
            ]:
                element = await repository.create_element(
                    analysis,
                    kind=kind,
                    value=value,
                    definition_name=name,
                    origin=ElementVersionOrigin.MODEL,
                    confidence=confidence,
                )
                made[name or "classe"] = str(element.id)
            for kind in (ExecutionStepKind.CLASSIFICATION, ExecutionStepKind.EXTRACTION):
                db.add(
                    ExecutionStep(
                        dossier_id=uuid.UUID(dossier_id),
                        kind=kind,
                        label=kind.value,
                        status=ExecutionStepStatus.TERMINE,
                        started_at=datetime.now(UTC),
                        ended_at=datetime.now(UTC),
                    )
                )
            await db.commit()
            return str(analysis.id), made

    analysis_id, elements = client.portal.call(build)
    base = f"/api/dossiers/{dossier_id}/analyses-dossier/{analysis_id}"
    return dossier_id, base, elements


def test_verdicts_are_added_never_replaced_and_predictions_stay(client) -> None:
    dossier_id, base, elements = _setup(client)
    adresse = elements["Adresse"]

    first = client.post(f"{base}/elements/{adresse}/verdicts", json={"verdict": "correct"})
    second = client.post(
        f"{base}/elements/{adresse}/verdicts",
        json={"verdict": "incorrect", "reason": "wrong_value", "comment": "Il manque la ville"},
    )

    assert (first.status_code, second.status_code) == (201, 201)
    listed = client.get(f"{base}/verdicts").json()
    assert [v["verdict"] for v in listed] == ["incorrect", "correct"]
    assert listed[0]["mine"] and listed[0]["comment"] == "Il manque la ville"
    element = next(e for e in client.get(base).json()["elements"] if e["id"] == adresse)
    assert element["retained_version"]["value"] == {"value": "12 rue des Lilas"}


def test_a_reason_is_needed_for_incorrect(client) -> None:
    _, base, elements = _setup(client)

    response = client.post(f"{base}/elements/{elements['Nom']}/verdicts", json={"verdict": "incorrect"})

    assert response.status_code == 422


def test_review_cards_put_the_least_sure_first(client) -> None:
    dossier_id, _, elements = _setup(client)

    cards = client.get(f"/api/dossiers/{dossier_id}/analyse-dossier/review").json()

    assert [card["step"] for card in cards] == ["classification", "extraction"]
    assert [item["name"] for item in cards[1]["items"]] == ["Adresse", "Nom"]
    assert cards[0]["items"][0]["value"] == "Facture"


def test_only_the_latest_analysis_is_judged(client) -> None:
    dossier_id, base, elements = _setup(client)

    async def newer():
        async with async_session_factory() as db:
            await DossierAnalysisRepository(db).create_analysis(uuid.UUID(dossier_id))

    client.portal.call(newer)

    assert client.post(f"{base}/elements/{elements['Nom']}/verdicts", json={"verdict": "correct"}).status_code == 409
