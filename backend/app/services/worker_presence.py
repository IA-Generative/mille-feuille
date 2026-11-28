"""Lire la présence des workers dans Redis et en déduire les états (épique #629). Indicatif seulement : aucune tâche
n'est refusée parce qu'un worker paraît absent."""

import asyncio
import logging

from pydantic import ValidationError

from app.connectors import redis_connector
from app.schemas.worker import Capability, CapabilityOut, InstanceState, WorkerInstanceOut, WorkerPresence, WorkerState

logger = logging.getLogger(__name__)

PRESENCE_PREFIX = "worker:presence:"
# Nombre d'échecs de suite à partir duquel une instance est dite dégradée.
DEGRADED_AFTER = 3
_READ_TIMEOUT_SECONDS = 3


def instance_state(card: WorkerPresence, outcomes: list[str]) -> InstanceState:
    """`outcomes` : le plus récent en tête. « Dégradé » l'emporte sur disponible et occupé."""
    if len(outcomes) >= DEGRADED_AFTER and all(o == "error" for o in outcomes[:DEGRADED_AFTER]):
        return "degraded"
    return "busy" if card.active_tasks >= card.concurrency else "available"


def capability_state(instances: list[WorkerInstanceOut]) -> WorkerState:
    """Disponible dès qu'une instance l'est ; dégradée seulement si toutes le sont."""
    if not instances:
        return "absent"
    states = {instance.state for instance in instances}
    if "available" in states:
        return "available"
    return "busy" if "busy" in states else "degraded"


def _text(value) -> str:
    return value.decode() if isinstance(value, bytes) else value


def _read() -> list[WorkerInstanceOut]:
    """Bloquant : à appeler dans un thread. Toute erreur Redis remonte."""
    client = redis_connector.client
    # `SCAN`, jamais `KEYS` : ne bloque pas Redis.
    keys = [_text(key) for key in client.scan_iter(match=f"{PRESENCE_PREFIX}*", count=200)]
    if not keys:
        return []
    instances = []
    for key, raw in zip(keys, client.mget(keys), strict=True):
        if raw is None:  # expirée entre les deux lectures
            continue
        try:
            card = WorkerPresence.model_validate_json(raw)
        except ValidationError:
            # La clé nomme le worker et le pod ; le contenu n'est pas journalisé.
            logger.warning("Fiche de présence ignorée : %s", key)
            continue
        outcomes = client.lrange(f"worker:outcomes:{card.worker}:{card.instance_id}", 0, DEGRADED_AFTER - 1)
        instances.append(
            WorkerInstanceOut(**card.model_dump(), state=instance_state(card, [_text(o) for o in outcomes]))
        )
    return sorted(instances, key=lambda i: (i.worker, i.instance_id))


async def capabilities() -> list[CapabilityOut]:
    try:
        instances = await asyncio.wait_for(asyncio.to_thread(_read), _READ_TIMEOUT_SECONDS)
    except Exception as error:
        # Redis illisible : on le dit, sans faire échouer la réponse (ni écrire l'adresse de Redis).
        logger.warning("Présence des workers illisible : %s", type(error).__name__)
        return [CapabilityOut(capability=c, state="unknown", instances=[]) for c in Capability]
    result = []
    for capability in Capability:
        having = [i for i in instances if capability.value in i.capabilities]
        result.append(CapabilityOut(capability=capability, state=capability_state(having), instances=having))
    return result
