"""Les tâches du worker. Aucun accès à la base : tout arrive dans le message (labels, exemples, clés S3 des captures)
et le résultat est la valeur de retour, lue par le worker qui a demandé (classification, extraction)."""

import logging

from qdrant_client import QdrantClient

from app import embeddings, storage
from app.celery_app import celery_app
from app.classify import PageClassifier
from app.config import settings
from app.index import ExampleIndex
from app.project import locate

logger = logging.getLogger(__name__)

_client: QdrantClient | None = None
_index: ExampleIndex | None = None
_classifier: PageClassifier | None = None


def get_client() -> QdrantClient:
    global _client
    if _client is None:
        _client = QdrantClient(url=settings.QDRANT_URL, api_key=settings.QDRANT_API_KEY or None)
    return _client


def get_index() -> ExampleIndex:
    """L'index des exemples, fait au premier usage : un worker qui n'indexe jamais ne charge aucun modèle."""
    global _index
    if _index is None:
        _index = ExampleIndex(get_client(), embeddings.get_embedder(), storage.get_bytes, settings.collection_name())
    return _index


def get_classifier() -> PageClassifier:
    global _classifier
    if _classifier is None:
        _classifier = PageClassifier(get_client(), embeddings.get_embedder(), settings.collection_name())
    return _classifier


# La base de vecteurs ou le bucket peuvent ne pas être prêts au premier message : nouvel essai, en espaçant.
_RETRY = {"autoretry_for": (Exception,), "retry_backoff": True, "retry_kwargs": {"max_retries": 4}}


@celery_app.task(name="template_matching.ping")
def ping() -> str:
    return "pong"


@celery_app.task(name="template_matching.index_labels", **_RETRY)
def index_labels(labels: list[dict]) -> dict[str, int]:
    """Indexe (de nouveau) les pages d'exemple des labels : `[{label_id, name, examples: [{example_id, pages:
    [{page_number, key}]}]}]`."""
    return get_index().index(labels)


@celery_app.task(name="template_matching.remove_example", **_RETRY)
def remove_example(example_id: str) -> None:
    get_index().remove_example(example_id)


@celery_app.task(name="template_matching.classify_pages")
def classify_pages(labels: list[dict], page_keys: list[str]) -> list[dict]:
    """Ce qu'est chaque page (ses captures, par clé S3, dans l'ordre) parmi les labels donnés avec leurs exemples. Les
    pages d'exemple pas encore indexées le sont d'abord. Voir `PageClassifier.classify`."""
    done = get_index().ensure(labels)
    if done["vectors"]:
        logger.info("%d vecteur(s) d'exemple indexé(s) avant de classer", done["vectors"])
    return get_classifier().classify(labels, [storage.get_bytes(key) for key in page_keys])


@celery_app.task(name="template_matching.locate_zones")
def locate_zones(example_page_key: str, page_key: str, zones: list[list[dict]]) -> list[dict]:
    """Où les zones tracées sur une page d'exemple (polygones `[{x, y}]` en fractions de la page) se trouvent sur la
    page d'un document : chaque endroit où la page d'exemple s'y trouve, le plus sûr d'abord,
    `[{confidence, inliers, zones}]` (les zones dans l'ordre donné). Rien quand la page n'est pas celle de l'exemple."""
    found = locate(storage.get_bytes(example_page_key), storage.get_bytes(page_key), zones)
    return [{"confidence": f.confidence, "inliers": f.inliers, "zones": f.zones} for f in found]
