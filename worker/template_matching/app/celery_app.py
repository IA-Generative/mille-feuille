from celery import Celery

from app import presence
from app.config import settings

# `include` : sans lui le worker démarre avec un registre de tâches vide.
celery_app = Celery(
    "template_matching",
    broker=settings.celery_broker_url,
    backend=settings.celery_result_backend,
    include=["app.tasks"],
)
# File dédiée : les workers de classification et d'extraction y déposent leurs demandes.
celery_app.conf.task_default_queue = settings.CELERY_QUEUE_NAME

# Présence, version et capacités publiées dans Redis (épique #629).
presence.register(
    celery_app,
    worker="template_matching",
    package="mille-feuille-worker-template-matching",
    description="Reconnaît une page d'après les exemples de ses labels et y reporte les zones",
    capabilities=["visual_classification", "zone_location"],
    models=[settings.EMBEDDING_MODEL],
    redis_url=settings.REDIS_URL or settings.celery_broker_url,
)
