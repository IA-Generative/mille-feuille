from celery import Celery
from kombu import Exchange, Queue

from app import presence
from app.config import settings

celery_app = Celery(
    "mille_feuille_ocr_layout", broker=settings.celery_broker_url, backend=settings.celery_result_backend
)

celery_app.conf.update(
    task_default_queue=settings.LAYOUT_QUEUE_NAME,
    # With its own exchange and routing key, as the extraction worker declares and sends to it.
    task_queues=(
        Queue(settings.LAYOUT_QUEUE_NAME, Exchange(settings.LAYOUT_QUEUE_NAME), routing_key=settings.LAYOUT_QUEUE_NAME),
    ),
    task_soft_time_limit=settings.LAYOUT_TASK_SOFT_TIME_LIMIT_SECONDS,
    task_acks_late=True,
    broker_transport_options={"visibility_timeout": settings.BROKER_VISIBILITY_TIMEOUT_SECONDS},
    worker_prefetch_multiplier=1,
    # Must match the extraction worker's, for one lifetime of a task's history.
    result_expires=60 * 60 * 24 * 7,
    task_track_started=True,
)

# Présence, version et capacités publiées dans Redis (épique #629).
presence.register(
    celery_app,
    worker="ocr_layout",
    package="mille-feuille-worker-ocr-layout",
    description="Repère la mise en page d'une page scannée",
    capabilities=["ocr_layout"],
    models=[settings.LAYOUT_MODEL_NAME],
    redis_url=settings.REDIS_URL or settings.celery_broker_url,
)

from app import tasks  # noqa: E402,F401
