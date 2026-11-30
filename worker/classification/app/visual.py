"""Classification visuelle d'une page : à quelle page d'exemple d'un label elle ressemble le plus.

Le calcul est celui du worker `template_matching` (SigLIP2 en ONNX, vecteurs dans Qdrant) : ce worker-ci lui envoie
la capture de la page (clé S3) et les labels **qui ont des exemples**, avec les clés de leurs pages, et attend la
réponse. Un label sans exemple n'est classé que par la classification textuelle ; une analyse dont aucun label n'a
d'exemple n'a pas de classification visuelle.

La réponse donne, pour la page, chaque label avec la page d'exemple qui lui ressemble le plus et sa similarité, et
« autre » (sans label) au seuil : ce qui passe avant « autre » atteint le seuil. Mono-label : le premier, s'il n'est
pas « autre » ; multi-label : tous ceux qui passent avant « autre »."""

from dataclasses import dataclass

from app.celery_app import celery_app
from app.config import settings

CLASSIFY_PAGES_TASK = "template_matching.classify_pages"


@dataclass
class VisualPrediction:
    label_name: str
    label_id: str
    confidence: float
    example_id: str
    example_page_number: int


def visual_labels(label_definitions: list[dict]) -> list[dict]:
    """Les labels comme le worker `template_matching` les lit, seulement ceux qui ont au moins une page d'exemple."""
    labels = []
    for label in label_definitions:
        examples = [
            {"example_id": example["example_id"], "pages": example["pages"]}
            for example in label.get("examples") or []
            if example.get("pages")
        ]
        if examples:
            labels.append({"label_id": label["id"], "name": label["name"], "examples": examples})
    return labels


def retained(classifications: list[dict], multi_label: bool) -> list[VisualPrediction]:
    """Les labels retenus parmi les réponses triées (« autre » compris, au seuil)."""
    kept = []
    for answer in classifications:
        if answer.get("label_id") is None:
            break
        kept.append(
            VisualPrediction(
                label_name=answer["label_name"],
                label_id=answer["label_id"],
                confidence=min(1.0, max(0.0, float(answer["confidence"]))),
                example_id=answer["example_id"],
                example_page_number=int(answer["page_number"]),
            )
        )
        if not multi_label:
            break
    return kept


def classify_page(screenshot_key: str, labels: list[dict], multi_label: bool) -> list[VisualPrediction]:
    """Demande au worker `template_matching` ce qu'est la page, et attend sa réponse. Lève si elle ne vient pas à
    temps : la classification visuelle de la page est alors en échec, la textuelle n'en dépend pas."""
    result = celery_app.send_task(
        CLASSIFY_PAGES_TASK, args=[labels, [screenshot_key]], queue=settings.TEMPLATE_MATCHING_QUEUE
    )
    # Attendre le résultat d'une autre file depuis une tâche : le worker `template_matching` est un autre processus,
    # il n'y a pas d'interblocage à craindre.
    pages = result.get(timeout=settings.VISUAL_TIMEOUT_SECONDS, disable_sync_subtasks=False)
    return retained(pages[0]["classifications"], multi_label) if pages else []
