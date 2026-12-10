from celery import Celery

from app import presence
from app.config import settings

# `include` : le module qui définit la @celery_app.task n'est importé nulle part ailleurs, sans lui le worker
# démarre avec un registre de tâches vide et rejette tout message reçu comme « unregistered task ».
celery_app = Celery(
    "extraction",
    broker=settings.celery_broker_url,
    backend=settings.celery_result_backend,
    include=["app.tasks.extraction"],
)
# File dédiée : le backend y dépose la tâche (voir backend/app/celery_client.py).
celery_app.conf.task_default_queue = "entity_extraction"

# Présence, version et capacités publiées dans Redis (épique #629).
presence.register(
    celery_app,
    worker="extraction",
    package="mille-feuille-worker-extraction",
    description="Relève les entités dans les documents",
    capabilities=["entity_extraction"],
    models=[settings.LLM_MODEL, settings.RAG_EMBEDDING_MODEL if settings.RAG_ENABLED else ""],
    redis_url=settings.REDIS_URL or settings.celery_broker_url,
)
