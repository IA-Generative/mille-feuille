import logging
from dataclasses import dataclass, field

import httpx

from app import asked, measure
from app.config import settings

logger = logging.getLogger(__name__)


def get_client() -> httpx.Client:
    """Client HTTP authentifié vers le BFF, pour tous les appels à
    /api/internal/* (logs d'exécution, prédictions déposées, définitions
    de l'analyse...). Le jeton (voir app.core.security.internal.verify_app_token
    côté backend) est soit le secret de bootstrap fixe (dev local, docker-
    compose), soit le jeton en clair d'un AppToken créé via
    POST /api/app-tokens (prod, révocable indépendamment) - les deux
    marchent avec la même variable d'environnement, sans changement de
    code ici."""
    return httpx.Client(
        base_url=f"{settings.BACKEND_INTERNAL_URL}/api/internal",
        headers={"X-App-Token": settings.INTERNAL_WORKER_TOKEN},
        timeout=60.0,
        verify=settings.ssl_verify,
    )


def add_execution_log(client: httpx.Client, step_id: str, *, level: str = "info", message: str) -> dict:
    response = client.post(f"/execution-steps/{step_id}/logs", json={"level": level, "message": message})
    response.raise_for_status()
    return response.json()


def journal(client: httpx.Client, step_id: str | None, message: str, level: str = "info") -> None:
    """Une ligne du journal de la tâche, lu par les administrateurs : des identifiants, des numéros de page et des
    durées, jamais le contenu d'un document. Un journal qui ne passe pas ne fait pas échouer le traitement."""
    if not step_id:
        return
    try:
        add_execution_log(client, step_id, level=level, message=message[:1000])
    except Exception:
        logger.warning("Journal de l'étape %s indisponible", step_id, exc_info=True)


def complete_execution_step(client: httpx.Client, step_id: str, *, status: str, output: str | None = None) -> dict:
    response = client.post(
        f"/execution-steps/{step_id}/complete",
        json={"status": status, "output": output},
    )
    response.raise_for_status()
    return response.json()


def get_dossier(client: httpx.Client, dossier_id: str) -> dict:
    """Récupère le dossier avec ses documents, pages, et étapes d'exécution.
    Nécessite GET /internal/dossiers/{dossier_id} côté backend."""
    response = client.get(f"/dossiers/{dossier_id}")
    response.raise_for_status()
    return response.json()


def get_analyse_definitions(client: httpx.Client, analyse_id: str) -> dict:
    """Récupère les définitions de labels et d'entités de l'analyse, ainsi
    que les prompts de classification et d'extraction. Nécessite
    GET /internal/analyses/{analyse_id} côté backend."""
    response = client.get(f"/analyses/{analyse_id}")
    response.raise_for_status()
    return response.json()


def get_page_labels(client: httpx.Client, dossier_id: str) -> dict[str, list[str]]:
    """Labels dans lesquels chaque page du dossier est classée (valeur retenue : la correction d'un instructeur
    prime). Une page non classée n'y figure pas. Nécessite GET /internal/dossiers/{id}/page-labels."""
    return get_page_classification(client, dossier_id)[0]


def get_page_classification(client: httpx.Client, dossier_id: str) -> tuple[dict[str, list[str]], dict[str, dict]]:
    """(labels de chaque page, page d'exemple reconnue visuellement dans chaque page : `{example_id, page_number,
    key}`). Nécessite GET /internal/dossiers/{id}/page-labels."""
    if measure.current():
        # Les labels trouvés par la mesure elle-même, pas la classification du dossier.
        response = client.get(f"/measures/{measure.current()}/page-labels")
    else:
        response = client.get(f"/dossiers/{dossier_id}/page-labels")
    response.raise_for_status()
    body = response.json()
    return body["pages"], body.get("matches") or {}


def get_search_readiness(client: httpx.Client, dossier_id: str) -> dict:
    """État de l'index de recherche du dossier : `available` (un index existe ou peut être construit), `ready` (toutes
    les pages qui ont du texte y sont), `pending_pages`, `fingerprint` (réglages de l'index)."""
    response = client.get(f"/dossiers/{dossier_id}/search-readiness")
    response.raise_for_status()
    return response.json()


def search_passages(
    client: httpx.Client, dossier_id: str, query: str, page_ids: list[str] | None, top_k: int | None
) -> list[dict]:
    """Les passages du dossier les plus proches de `query`, dans `page_ids` : `page_id`, `page_number`, `document_id`,
    `char_start`, `char_end`, `score` (positions seulement)."""
    response = client.post(
        f"/dossiers/{dossier_id}/search-passages", json={"query": query, "page_ids": page_ids, "top_k": top_k}
    )
    response.raise_for_status()
    return response.json()["passages"]


def replace_asked_zones(client: httpx.Client, dossier_id: str, zones: list[dict]) -> None:
    """Enregistre où les zones ont été demandées, page par page : la liseuse les montre à leur place réelle. Un
    complément : s'il ne passe pas, l'extraction continue."""
    if measure.current():
        return
    try:
        client.put(f"/dossiers/{dossier_id}/asked-zones", json=zones).raise_for_status()
    except Exception:
        logger.warning("Zones demandées du dossier %s non enregistrées", dossier_id, exc_info=True)


def add_prediction(
    client: httpx.Client,
    page_id: str,
    *,
    kind: str,
    name: str,
    value: str,
    confidence: float | None = None,
    source: str = "textual",
    label_definition_id: str | None = None,
    entity_definition_id: str | None = None,
    page_ids: list[str] | None = None,
    bounding_box_ids: list[str] | None = None,
    unit_id: str | None = None,
    passages: list[dict] | None = None,
    group_name: str | None = None,
    group_object: int | None = None,
    review_reason: str | None = None,
) -> dict:
    in_scope = asked.in_scope()
    body = {
        "kind": kind,
        "name": name,
        "value": value,
        "confidence": confidence,
        "source": source,
        "label_definition_id": label_definition_id,
        "entity_definition_id": entity_definition_id,
        "page_ids": page_ids or [],
        "bounding_box_ids": bounding_box_ids or [],
        "passages": passages or [],
    }
    # Unité de calcul de l'analyse de dossier (voir declare_unit) : le
    # backend en déduit l'élément d'analyse correspondant à la prédiction.
    if unit_id is not None:
        body["unit_id"] = unit_id
    if in_scope is not None:
        body["in_scope"] = in_scope
    if group_name is not None:
        body["group_name"], body["group_object"] = group_name, group_object
    if review_reason is not None:
        body["review_reason"] = review_reason
    if measure.current():
        return measure.add_prediction(client, page_id, body)
    response = client.post(f"/pages/{page_id}/predictions", json=body)
    response.raise_for_status()
    return response.json()


@dataclass
class DeclaredUnit:
    """Unité déclarée au backend. ``reused`` : elle a été reprise de l'analyse
    précédente (même empreinte, relance incrémentale #119) : ses éléments sont déjà
    copiés, il ne faut **pas** la calculer. ``entities`` : entités reprises (nom de la
    définition, valeur du modèle), pour amorcer la fusion des doublons entre lots."""

    id: str
    reused: bool = False
    entities: list[tuple[str, str]] = field(default_factory=list)


def declare_unit(
    client: httpx.Client, dossier_id: str, kind: str, description: dict, fingerprint: str | None = None
) -> DeclaredUnit | None:
    """Déclare une unité de calcul (page, lot de pages...) avec l'empreinte de ses
    entrées (voir app.fingerprint). Renvoie l'unité (éventuellement reprise de
    l'analyse précédente), ou None si elle n'a pas pu être déclarée."""
    # Une mesure ne reprend rien d'une exécution et n'en construit pas.
    if measure.current():
        return None
    try:
        body = {"kind": kind, "description": description}
        if fingerprint is not None:
            body["input_fingerprint"] = fingerprint
        response = client.post(f"/dossiers/{dossier_id}/analysis-units", json=body)
        if response.status_code == 404:
            return None
        response.raise_for_status()
        data = response.json()
        return DeclaredUnit(
            id=data["id"],
            reused=bool(data.get("reused", False)),
            entities=[(e["name"], e["value"]) for e in data.get("reused_entities", [])],
        )
    except Exception:
        logger.warning("Could not declare %s unit for dossier %s", kind, dossier_id, exc_info=True)
        return None


def complete_unit(client: httpx.Client, unit_id: str | None, status: str) -> None:
    """Marque une unité terminée ou en échec (sans effet si elle n'existe pas)."""
    if unit_id is None:
        return
    try:
        client.post(f"/analysis-units/{unit_id}/complete", json={"status": status}).raise_for_status()
    except Exception:
        logger.warning("Could not complete unit %s", unit_id, exc_info=True)


def get_text_boxes(client: httpx.Client, page_id: str) -> list[dict]:
    """Texte positionné de la page (lignes et mots avec bbox et intervalle de caractères)."""
    response = client.get(f"/pages/{page_id}/text-boxes")
    response.raise_for_status()
    return response.json()


def add_bounding_box(
    client: httpx.Client, page_id: str, *, x_min: float, y_min: float, x_max: float, y_max: float
) -> dict:
    response = client.post(
        f"/pages/{page_id}/bounding-boxes", json={"x_min": x_min, "y_min": y_min, "x_max": x_max, "y_max": y_max}
    )
    response.raise_for_status()
    return response.json()
