"""Métriques d'une analyse (#102) sur des données connues."""

import uuid

from fastapi.testclient import TestClient

from app.db import async_session_factory
from app.models.dossier_analysis import AnalysisElement, AnalysisElementKind, ElementVersionOrigin
from app.repositories.dossier_analysis_repository import DossierAnalysisRepository


def _dossier_with(client: TestClient, analyse_id: str) -> tuple[str, dict]:
    dossier_id = client.post("/api/dossiers", json={"name": "Dossier", "analyse_id": analyse_id}).json()["id"]

    async def build() -> tuple[str, dict]:
        async with async_session_factory() as db:
            repo = DossierAnalysisRepository(db)
            analysis = await repo.create_analysis(uuid.UUID(dossier_id), analyse_version="v2", model="m1")
            made = {}
            for key, kind, name, value in [
                ("classe", AnalysisElementKind.CLASSIFICATION, None, {"label": "Facture"}),
                ("adresse", AnalysisElementKind.ENTITY, "Adresse", {"value": "12 rue"}),
                ("nom", AnalysisElementKind.ENTITY, "Nom", {"value": "Camille"}),
            ]:
                element = await repo.create_element(
                    analysis, kind=kind, value=value, definition_name=name, origin=ElementVersionOrigin.MODEL
                )
                made[key] = str(element.id)
            # Une adresse corrigée, une entité ajoutée à la main.
            adresse = await db.get(AnalysisElement, uuid.UUID(made["adresse"]))
            await repo.add_version(
                adresse,
                value={"value": "12 rue des Lilas"},
                origin=ElementVersionOrigin.INSTRUCTOR,
                author_id="i",
                reason="ville",
            )
            await repo.create_element(
                analysis,
                kind=AnalysisElementKind.ENTITY,
                value={"value": "x"},
                definition_name="Adresse",
                origin=ElementVersionOrigin.INSTRUCTOR,
                author_id="i",
                reason="manquait",
            )
            return str(analysis.id), made

    analysis_id, made = client.portal.call(build)
    return dossier_id, {"analysis": analysis_id, **made}


def test_quality_counts_judged_corrected_and_added(client) -> None:
    analyse_id = client.post("/api/analyses", json={"name": "Qualité", "description": "t"}).json()["id"]
    dossier_id, made = _dossier_with(client, analyse_id)
    base = f"/api/dossiers/{dossier_id}/analyses-dossier/{made['analysis']}/elements"
    client.post(f"{base}/{made['nom']}/verdicts", json={"verdict": "incorrect", "reason": "wrong_value"})
    client.post(f"{base}/{made['nom']}/verdicts", json={"verdict": "correct"})
    client.post(f"{base}/{made['classe']}/verdicts", json={"verdict": "incorrect", "reason": "wrong_class"})

    data = client.get(f"/api/analyses/{analyse_id}/quality").json()

    rows = {(r["kind"], r["name"]): r for r in data["definitions"]}
    assert (data["version"], data["versions"], data["models"]) == ("v2", ["v2"], ["m1"])
    assert rows[("entity", "Adresse")] == {
        "kind": "entity",
        "name": "Adresse",
        "results": 2,
        "judged": 0,
        "correct": 0,
        "corrected": 1,
        "rejected": 0,
        "added": 1,
    }
    assert (rows[("entity", "Nom")]["judged"], rows[("entity", "Nom")]["correct"]) == (1, 1)
    assert (rows[("classification", "Facture")]["judged"], rows[("classification", "Facture")]["correct"]) == (1, 0)
    assert [(e["model_value"], e["retained_value"]) for e in data["examples"]] == [("12 rue", "12 rue des Lilas")]
    assert data["technical"]["dossiers"] == 1
    assert client.get(f"/api/analyses/{analyse_id}/quality", params={"version": "v1"}).json()["definitions"] == []
