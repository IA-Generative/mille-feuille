"""Tâche de classification documentaire.

Pour chaque page de chaque document du dossier :
1. Télécharger la capture de la page depuis S3 (screenshot_key).
2. Demander au VLM de décrire l'image (description textuelle).
3. Combiner la description VLM + le texte OCR de la page.
4. Demander au LLM de classifier la page (structured output) parmi les
   labels définis dans l'analyse.
5. Déposer la prédiction (kind=LABEL, source=textual) via l'API interne.

En plus, si VISUAL_CLASSIFICATION_ENABLED et qu'au moins un label a des exemples : classification visuelle de la même
page, sa capture comparée aux pages d'exemple de ces labels par le worker `template_matching` (voir app.visual),
déposée avec source=visual et la page d'exemple reconnue, dans sa propre unité de calcul. Un label sans exemple n'est
classé que par la classification textuelle. Une page a donc au plus un jeu de labels de chaque source. Un échec de la
classification visuelle n'interrompt pas la classification textuelle.

Par défaut la classification est mono-label : une seule prédiction LABEL par
page. Si l'analyse est multi-label, une prédiction LABEL par label retenu.
Chacune pointe vers le label_definition_id correspondant.
"""

import logging
import time

from app import api_client, llm, measure, usage, visual
from app.celery_app import celery_app
from app.config import settings
from app.fingerprint import classification_fingerprint, visual_classification_fingerprint
from app.storage import storage

logger = logging.getLogger(__name__)

_STATUS_TERMINE = "terminé"
_STATUS_ECHEC = "échec"


def _find_step_id(dossier: dict, kind: str) -> str | None:
    for step in dossier.get("execution_steps", []):
        if step["kind"] == kind:
            return step["id"]
    return None


def _describe_page_image(page: dict) -> str:
    """Télécharge la capture de la page depuis S3 et demande au VLM de la
    décrire. Renvoie une chaîne vide si la capture est indisponible ou si
    la description échoue."""
    screenshot_key = page.get("screenshot_key")
    if not screenshot_key:
        return ""
    try:
        image_bytes = storage.get_object(screenshot_key)
        return llm.describe_page_image(image_bytes)
    except Exception:
        if measure.current():
            raise
        logger.warning(
            "Failed to describe image for page %s, falling back to text only",
            page["id"],
            exc_info=True,
        )
        return ""


def _classify_page(
    client,
    page: dict,
    label_defs: list[dict],
    label_by_name: dict,
    classification_prompt: str,
    unit_id: str | None = None,
    multi_label: bool = False,
    source: dict | None = None,
) -> bool:
    """Classifie une page et dépose la prédiction. `source` : d'où vient le document, donnée en contexte au LLM.
    Renvoie True si la classification a réussi."""
    page_text = page.get("content") or ""
    image_description = _describe_page_image(page)

    result = llm.classify_page(
        page_text=page_text,
        image_description=image_description,
        label_definitions=label_defs,
        classification_prompt=classification_prompt,
        multi_label=multi_label,
        source=source,
    )

    predictions = result.predictions if multi_label else [result.prediction]
    seen: set[str] = set()
    for prediction in predictions:
        if prediction.label_name in seen:
            continue
        seen.add(prediction.label_name)
        label_def = label_by_name.get(prediction.label_name)
        label_definition_id = label_def["id"] if label_def else None

        api_client.add_prediction(
            client,
            page["id"],
            kind="label",
            name=prediction.label_name,
            value=prediction.label_name,
            confidence=prediction.confidence,
            label_definition_id=label_definition_id,
            unit_id=unit_id,
        )
        logger.info(
            "Page %s classified as '%s' (confidence=%.2f)",
            page["id"],
            prediction.label_name,
            prediction.confidence,
        )
    return True


def _classify_page_visually(
    client,
    page: dict,
    visual_labels: list[dict],
    unit_id: str | None,
    multi_label: bool,
) -> int:
    """Compare la capture de la page aux pages d'exemple des labels et dépose les prédictions (source=visual), avec
    la page d'exemple reconnue. Une page qui ne ressemble assez à aucun exemple (« autre ») n'a pas de prédiction."""
    predictions = visual.classify_page(page["screenshot_key"], visual_labels, multi_label)
    for prediction in predictions:
        api_client.add_prediction(
            client,
            page["id"],
            kind="label",
            name=prediction.label_name,
            value=prediction.label_name,
            confidence=prediction.confidence,
            source="visual",
            label_definition_id=prediction.label_id,
            unit_id=unit_id,
            example_id=prediction.example_id,
            example_page_number=prediction.example_page_number,
        )
        logger.info(
            "Page %s visually classified as '%s' (example %s, page %d, similarity=%.2f)",
            page["id"],
            prediction.label_name,
            prediction.example_id,
            prediction.example_page_number,
            prediction.confidence,
        )
    if not predictions:
        logger.info("Page %s looks like no example enough: no visual label", page["id"])
    return len(predictions)


# Le flux éphémère dépose l'extraction de texte et cette tâche en même temps : les pages n'existent qu'une fois
# l'extraction terminée. On se replanifie tant qu'un document est en attente/en cours, sinon on conclurait sur 0 page.
_EXTRACTION_PENDING = {"en_attente", "en_cours"}
_PAGES_RETRY_DELAY_SECONDS = 5
_PAGES_MAX_RETRIES = 120


def _text_extraction_pending(dossier: dict) -> bool:
    return any(document.get("text_extraction_status") in _EXTRACTION_PENDING for document in dossier["documents"])


@celery_app.task(name="app.tasks.classify_dossier", bind=True)
def classify_dossier(self, dossier_id: str) -> None:
    usage.bind("classify_dossier", dossier_id=dossier_id)
    with api_client.get_client() as client:
        dossier = api_client.get_dossier(client, dossier_id)
        if _text_extraction_pending(dossier):
            raise self.retry(countdown=_PAGES_RETRY_DELAY_SECONDS, max_retries=_PAGES_MAX_RETRIES)
        analyse_id = dossier["analyse_id"]

        step_id = _find_step_id(dossier, "classification")
        if step_id:
            api_client.add_execution_log(client, step_id, message="Classification démarrée")

        try:
            definitions = api_client.get_analyse_definitions(client, analyse_id)
            label_defs = definitions["classification"]["labels"]
            classification_prompt = definitions["classification"]["prompt"]
            multi_label = definitions["classification"].get("multi_label", False)

            if not label_defs:
                logger.warning(
                    "No label definitions for analyse %s, skipping classification",
                    analyse_id,
                )
                if step_id:
                    api_client.complete_execution_step(
                        client,
                        step_id,
                        status=_STATUS_TERMINE,
                        output="Aucun label défini",
                    )
                return

            label_by_name = {label["name"]: label for label in label_defs}
            # Seuls les labels qui ont des exemples sont classés visuellement ; sans aucun, pas de visuel.
            visual_labels = visual.visual_labels(label_defs) if settings.VISUAL_CLASSIFICATION_ENABLED else []
            total_pages = 0
            classified_pages = 0
            reused_pages = 0
            visual_pages = 0
            visual_failed = 0

            api_client.journal(
                client,
                step_id,
                f"{len(label_defs)} label(s), dont {len(visual_labels)} avec exemples. "
                f"Modèles : {settings.VLM_MODEL} (image), {settings.LLM_MODEL} (texte)",
            )

            for document in dossier["documents"]:
                for page in document["pages"]:
                    total_pages += 1
                    where = f"Document {str(document['id'])[:8]}, page {page['page_number']}"
                    # Une unité de calcul par page dans l'analyse de dossier.
                    unit = api_client.declare_unit(
                        client,
                        dossier_id,
                        "classification",
                        {"document_id": document["id"], "page_id": page["id"], "page_number": page["page_number"]},
                        fingerprint=classification_fingerprint(
                            page, label_defs, classification_prompt, multi_label, document.get("source")
                        ),
                    )
                    if unit is not None and unit.reused:
                        # Relance incrémentale (#119) : entrées inchangées, résultat
                        # déjà repris de l'analyse précédente, ni VLM ni LLM.
                        classified_pages += 1
                        reused_pages += 1
                        api_client.journal(client, step_id, f"{where} : reprise de l'exécution précédente")
                        continue
                    unit_id = unit.id if unit else None
                    started = time.monotonic()
                    try:
                        if _classify_page(
                            client,
                            page,
                            label_defs,
                            label_by_name,
                            classification_prompt,
                            unit_id,
                            multi_label,
                            document.get("source"),
                        ):
                            classified_pages += 1
                            outcome, level = "classée", "info"
                        else:
                            outcome, level = "aucun label retenu", "warning"
                        api_client.journal(
                            client, step_id, f"{where} : {outcome} en {time.monotonic() - started:.1f} s", level
                        )
                    except Exception as error:
                        api_client.journal(client, step_id, f"{where} : {type(error).__name__} : {error}", "error")
                        api_client.complete_unit(client, unit_id, _STATUS_ECHEC)
                        raise
                    api_client.complete_unit(client, unit_id, _STATUS_TERMINE)

                    if not (visual_labels and page.get("screenshot_key")):
                        continue
                    visual_unit = api_client.declare_unit(
                        client,
                        dossier_id,
                        "classification",
                        {
                            "document_id": document["id"],
                            "page_id": page["id"],
                            "page_number": page["page_number"],
                            "source": "visual",
                        },
                        fingerprint=visual_classification_fingerprint(page, visual_labels, multi_label),
                    )
                    if visual_unit is not None and visual_unit.reused:
                        visual_pages += 1
                        continue
                    visual_unit_id = visual_unit.id if visual_unit else None
                    try:
                        found = _classify_page_visually(client, page, visual_labels, visual_unit_id, multi_label)
                        api_client.journal(client, step_id, f"{where} : {found or 0} label(s) reconnu(s) à l'image")
                    except Exception as error:
                        api_client.journal(
                            client, step_id, f"{where} : échec visuel, {type(error).__name__} : {error}", "warning"
                        )
                        # La classification visuelle est un complément : la textuelle de la page est déjà déposée.
                        logger.warning("Visual classification failed for page %s", page["id"], exc_info=True)
                        api_client.complete_unit(client, visual_unit_id, _STATUS_ECHEC)
                        visual_failed += 1
                        continue
                    api_client.complete_unit(client, visual_unit_id, _STATUS_TERMINE)
                    visual_pages += 1

            output = f"{classified_pages}/{total_pages} page(s) classifiée(s)"
            if reused_pages:
                output += f" (dont {reused_pages} reprise(s) de l'exécution précédente)"
            if visual_labels:
                output += f", {visual_pages} classée(s) visuellement"
                if visual_failed:
                    output += f" ({visual_failed} échec(s) visuel(s))"
            if step_id:
                api_client.complete_execution_step(client, step_id, status=_STATUS_TERMINE, output=output)
            logger.info("Classification complete for dossier %s: %s", dossier_id, output)

        except Exception as error:
            logger.exception("Classification failed for dossier %s", dossier_id)
            if step_id:
                api_client.add_execution_log(client, step_id, level="error", message=str(error))
                api_client.complete_execution_step(client, step_id, status=_STATUS_ECHEC, output=str(error))
            raise


@celery_app.task(name="app.tasks.measure_classification")
def measure_classification(measure_id: str) -> None:
    """Classe les pages d'une version du jeu de référence (#763), textuellement et visuellement. Une page en échec est
    signalée et les suivantes continuent."""
    with api_client.get_client() as client, measure.running(measure_id):
        given = measure.read_input(client)
        if given["stopped"]:
            return
        try:
            classification = given["definitions"]["classification"]
            label_defs = classification["labels"]
            label_by_name = {label["name"]: label for label in label_defs}
            multi_label = classification.get("multi_label", False)
            visual_labels = visual.visual_labels(label_defs) if settings.VISUAL_CLASSIFICATION_ENABLED else []
            for dossier in given["dossiers"]:
                usage.bind("measure_classification", dossier_id=dossier["id"], measure_id=measure_id)
                for document in dossier["documents"]:
                    for page in document["pages"]:
                        failed = False
                        try:
                            _classify_page(
                                client,
                                page,
                                label_defs,
                                label_by_name,
                                classification["prompt"],
                                None,
                                multi_label,
                                document.get("source"),
                            )
                            if visual_labels and page.get("screenshot_key"):
                                _classify_page_visually(client, page, visual_labels, None, multi_label)
                        except Exception:
                            logger.warning("Mesure %s : page %s en échec", measure_id, page["id"], exc_info=True)
                            failed = True
                        if measure.progress(client, "classification", [page["id"]], failed=failed):
                            return
        except Exception:
            measure.complete(client, "classification", [], succeeded=False)
            raise
        measure.complete(client, "classification", [settings.VLM_MODEL, settings.LLM_MODEL])
