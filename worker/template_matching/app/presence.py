"""Présence, version et capacités d'un worker, publiées dans Redis (épique #629).

Ce fichier est **identique dans les huit workers** (`tests/test_presence_sync.py`) ; la référence est
`worker/document_process/app/presence.py`.

- Une fiche à durée de vie courte, réécrite par un thread du processus principal : elle reste publiée pendant un long
  traitement, fait par les processus enfants.
- La fin de chaque tâche note `ok` ou `error`, sans rien dire de l'erreur.
- Publier est accessoire : toute erreur est journalisée et le worker continue de traiter.
- Aucun secret ni donnée de dossier n'est écrit : ni URL, ni clé, ni message d'erreur, ni nom de document.
"""

import json
import logging
import os
import threading
from datetime import UTC, datetime
from importlib.metadata import PackageNotFoundError, version

import redis
from celery import signals
from celery.worker import state as worker_state

logger = logging.getLogger(__name__)

SCHEMA_VERSION = 1
BEAT_SECONDS = 20
PRESENCE_TTL_SECONDS = 60
OUTCOMES_KEPT = 20
OUTCOMES_TTL_SECONDS = 3600


def presence_key(worker: str, instance_id: str) -> str:
    return f"worker:presence:{worker}:{instance_id}"


def outcomes_key(worker: str, instance_id: str) -> str:
    return f"worker:outcomes:{worker}:{instance_id}"


def package_version(package: str) -> str:
    try:
        return version(package)
    except PackageNotFoundError:
        return "dev"


def _now() -> str:
    return datetime.now(UTC).isoformat()


class Presence:
    def __init__(
        self,
        *,
        worker: str,
        package: str,
        description: str,
        capabilities: list[str],
        models: list[str],
        redis_url: str,
    ) -> None:
        self.worker = worker
        self.version = package_version(package)
        self.description = description
        self.capabilities = capabilities
        self.models = [model for model in models if model]
        self.redis_url = redis_url
        self.instance_id = ""
        self.queues: list[str] = []
        self.concurrency = 1
        self.started_at = _now()
        self._stop = threading.Event()
        self._thread: threading.Thread | None = None
        self._client: tuple[int, redis.Redis] | None = None

    def client(self) -> redis.Redis:
        # Un client par processus : une connexion ne se partage pas après un fork.
        if self._client is None or self._client[0] != os.getpid():
            self._client = (
                os.getpid(),
                redis.Redis.from_url(self.redis_url, socket_timeout=2, socket_connect_timeout=2),
            )
        return self._client[1]

    def card(self) -> dict:
        return {
            "schema_version": SCHEMA_VERSION,
            "instance_id": self.instance_id,
            "worker": self.worker,
            "version": self.version,
            "description": self.description,
            "capabilities": self.capabilities,
            "queues": self.queues,
            "models": self.models,
            "concurrency": self.concurrency,
            "active_tasks": len(worker_state.active_requests),
            "started_at": self.started_at,
            "last_beat_at": _now(),
        }

    def beat(self) -> None:
        try:
            self.client().set(
                presence_key(self.worker, self.instance_id), json.dumps(self.card()), ex=PRESENCE_TTL_SECONDS
            )
        except Exception as error:
            logger.warning("Présence non publiée : %s", type(error).__name__)

    def _run(self) -> None:
        while not self._stop.is_set():
            self.beat()
            self._stop.wait(BEAT_SECONDS)

    def start(self, instance_id: str, queues: list[str], concurrency: int) -> None:
        self.instance_id, self.queues, self.concurrency = instance_id, queues, max(1, concurrency)
        self.started_at = _now()
        self._stop.clear()
        self._thread = threading.Thread(target=self._run, name="worker-presence", daemon=True)
        self._thread.start()

    def stop(self) -> None:
        self._stop.set()
        if self._thread is not None:
            self._thread.join(timeout=3)
        try:
            self.client().delete(presence_key(self.worker, self.instance_id))
        except Exception as error:
            logger.warning("Présence non retirée : %s", type(error).__name__)

    def record_outcome(self, instance_id: str, state: str) -> None:
        """`state` : celui de Celery. Une reprise (`RETRY`) n'est ni un succès ni un échec."""
        outcome = {"SUCCESS": "ok", "FAILURE": "error"}.get(state)
        if outcome is None or not instance_id:
            return
        key = outcomes_key(self.worker, instance_id)
        try:
            pipeline = self.client().pipeline()
            pipeline.lpush(key, outcome)
            pipeline.ltrim(key, 0, OUTCOMES_KEPT - 1)
            pipeline.expire(key, OUTCOMES_TTL_SECONDS)
            pipeline.execute()
        except Exception as error:
            logger.warning("Résultat de tâche non noté : %s", type(error).__name__)


def register(app, **manifest) -> Presence:
    """Branche la présence sur les signaux du worker. `manifest` : voir `Presence`."""
    presence = Presence(**manifest)

    def on_ready(sender=None, **_):
        try:
            if sender.app is not app:
                return
            controller = getattr(sender, "controller", None)
            concurrency = getattr(controller, "concurrency", None) or app.conf.worker_concurrency or os.cpu_count()
            presence.start(sender.hostname, sorted(sender.app.amqp.queues.consume_from), concurrency or 1)
        except Exception as error:
            logger.warning("Présence non démarrée : %s", type(error).__name__)

    def on_shutdown(**_):
        presence.stop()

    def on_task_done(task=None, state=None, **_):
        if task is not None and task.app is app:
            presence.record_outcome(task.request.hostname, state)

    # `weak=False` : ces fonctions n'ont pas d'autre référence.
    signals.worker_ready.connect(on_ready, weak=False)
    signals.worker_shutdown.connect(on_shutdown, weak=False)
    signals.task_postrun.connect(on_task_done, weak=False)
    return presence
