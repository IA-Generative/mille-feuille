from celery import Celery

from app import presence
from app.config import settings

# `include` : le module qui définit la @celery_app.task n'est importé nulle part ailleurs, sans lui le worker
# démarre avec un registre de tâches vide et rejette tout message reçu comme « unregistered task ».
celery_app = Celery(
    "classification",
    broker=settings.celery_broker_url,
    backend=settings.celery_result_backend,
    include=["app.tasks.classification"],
)
# File dédiée : le backend y dépose la tâche (voir backend/app/celery_client.py).
celery_app.conf.task_default_queue = "classification"

# Présence, version et capacités publiées dans Redis (épique #629).
presence.register(
    celery_app,
    worker="classification",
    package="mille-feuille-worker-classification",
    description="Reconnaît le type de chaque page",
    capabilities=["classification"],
    models=[settings.LLM_MODEL, settings.VLM_MODEL, settings.CLIP_MODEL],
    redis_url=settings.REDIS_URL or settings.celery_broker_url,
)
