"""Tâche d'entrée du pipeline document_process : extraction de texte.

Télécharge le document depuis S3, en extrait le texte, les bbox des blocs
de mise en page et une capture par page (liteparse), puis écrit chaque page
côté backend. Pas de NER/relations ici (issue #4, prochaine étape) - juste
le texte et sa localisation, comme convenu. Le statut d'extraction du
document (en_attente -> en_cours -> terminé/échec) est reporté au backend à
chaque étape, pour que le frontend puisse le suivre. Une fois les pages écrites,
le backend, qui reçoit le statut « terminé », lance le résumé du document et son
indexation dans la recherche du dossier.
"""

import hashlib
import logging
import time

from botocore.exceptions import BotoCoreError, ClientError
from liteparse.types import AnnotationRect, ParsedPage, TextItem, WordBox

from app import api_client
from app.celery_app import celery_app
from app.config import settings
from app.ocr.scanned import read_scanned_pages
from app.parsing import parse_file
from app.storage import storage

logger = logging.getLogger(__name__)


def _normalize(
    bbox: AnnotationRect | TextItem | WordBox, page_width: float, page_height: float
) -> tuple[float, float, float, float] | None:
    """Pixels -> 0-1 (origine en haut à gauche), et bornée à la page : liteparse
    peut renvoyer une bbox qui déborde légèrement (ex: interligne)."""
    if not page_width or not page_height:
        return None
    x_min = max(0.0, min(1.0, bbox.x / page_width))
    y_min = max(0.0, min(1.0, bbox.y / page_height))
    x_max = max(0.0, min(1.0, (bbox.x + bbox.width) / page_width))
    y_max = max(0.0, min(1.0, (bbox.y + bbox.height) / page_height))
    return x_min, y_min, x_max, y_max


def _box(item, page: ParsedPage) -> dict | None:
    """Coordonnées normalisées (0-1) d'une ligne ou d'un mot, au format de l'API ; None si la page n'a pas de taille."""
    normalized = _normalize(item, page.width, page.height)
    if normalized is None:
        return None
    x_min, y_min, x_max, y_max = normalized
    return {"x_min": x_min, "y_min": y_min, "x_max": x_max, "y_max": y_max}


def _locate(text: str, haystack: str, cursor: int) -> tuple[int | None, int]:
    """Position de `text` dans `haystack` à partir de `cursor` : (début ou None, nouveau curseur). Le curseur ne recule
    jamais, pour que deux occurrences identiques (« 12 » deux fois) soient chacune attribuée à la bonne."""
    start = haystack.find(text, cursor)
    if start == -1:
        return None, cursor
    return start, start + len(text)


def build_text_boxes(page: ParsedPage) -> list[dict]:
    """Texte positionné de la page : une entrée par ligne (`text_items`), avec ses mots. Les intervalles de caractères
    sont relatifs à `page.text` ; ils valent None quand le fragment n'y est pas retrouvé (OCR)."""
    boxes = []
    cursor = 0
    for item in page.text_items:
        box = _box(item, page)
        if not item.text or box is None:
            continue
        start, cursor = _locate(item.text, page.text, cursor)
        words = []
        word_cursor = 0
        for word in item.words:
            word_box = _box(word, page)
            if not word.text or word_box is None:
                continue
            word_start, word_cursor = _locate(word.text, item.text, word_cursor)
            absolute = start + word_start if start is not None and word_start is not None else None
            words.append(
                {
                    "text": word.text,
                    **word_box,
                    "char_start": absolute,
                    "char_end": absolute + len(word.text) if absolute is not None else None,
                }
            )
        boxes.append(
            {
                "text": item.text,
                **box,
                "char_start": start,
                "char_end": start + len(item.text) if start is not None else None,
                "words": words,
            }
        )
    return boxes


def _caption_model(client, dossier_id: str | None) -> str | None:
    """Le modèle du hub que l'analyse du dossier a choisi pour décrire les images ; None (le défaut du déploiement) si
    elle n'en a pas ou si le backend ne répond pas : la lecture du document ne doit pas en dépendre."""
    if not dossier_id or not settings.VISION_POD_ENABLED:
        return None
    try:
        return api_client.get_ocr_settings(client, str(dossier_id)).get("caption_model")
    except Exception:
        logger.warning("Réglages OCR du dossier %s illisibles, modèle par défaut", dossier_id, exc_info=True)
        return None


@celery_app.task(name="app.tasks.extract_document_text", bind=True)
def extract_document_text(self, document_id: str) -> None:
    with api_client.get_client() as client:
        api_client.set_extraction_status(client, document_id, status="en_cours")
        try:
            document = api_client.get_document(client, document_id)
            logger.info("Extracting text for document %s (%s)", document_id, document["name"])

            try:
                data = storage.get_object(document["s3_key"])
            except (ClientError, BotoCoreError) as error:
                # Le fichier n'est pas lisible dans le stockage (absent, accès refusé…) : il n'y a rien à extraire, on
                # termine tout de suite avec un avertissement plutôt qu'un échec qui relance la tâche.
                logger.warning("Document %s illisible dans le stockage : %s", document_id, error)
                api_client.journal(
                    client,
                    document_id,
                    f"Fichier indisponible dans le stockage, aucun texte extrait : {error}",
                    "warning",
                )
                api_client.set_extraction_status(client, document_id, status="terminé")
                return

            # Hash SHA-256 du contenu du fichier (issue #52) : les bytes
            # sont déjà en mémoire, c'est le moment idéal pour le calculer.
            file_hash = hashlib.sha256(data).hexdigest()
            api_client.set_file_hash(client, document_id, file_hash=file_hash)

            started = time.monotonic()
            result = parse_file(data)
            api_client.journal(
                client,
                document_id,
                f"Fichier lu : {len(data) // 1024} Ko, {len(result.pages)} page(s) "
                f"en {time.monotonic() - started:.1f} s. Moteur d'OCR : {settings.OCR_ENGINE}",
            )
            started = time.monotonic()
            # Les pages scannées sont lues par les pods d'OCR si OCR_ENGINE=layout ; sinon c'est le résultat inchangé.
            result = read_scanned_pages(
                document_id, data, result, caption_model=_caption_model(client, document.get("dossier_id"))
            )
            api_client.journal(client, document_id, f"Pages scannées traitées en {time.monotonic() - started:.1f} s")
            screenshots_by_page = {screenshot.page_num: screenshot for screenshot in result.screenshots}

            for page in result.pages:
                screenshot_key: str | None = None
                screenshot = screenshots_by_page.get(page.page_num)
                if screenshot is not None:
                    screenshot_key = f"screenshots/{document_id}/page-{page.page_num}.png"
                    storage.put_object(screenshot_key, screenshot.image_bytes, content_type="image/png")

                created_page = api_client.add_page(
                    client, document_id, page_number=page.page_num, content=page.text, screenshot_key=screenshot_key
                )

                bbox_count = 0
                for block in page.blocks or []:
                    if not block.text or block.bbox is None:
                        continue
                    normalized = _normalize(block.bbox, page.width, page.height)
                    if normalized is None:
                        continue
                    x_min, y_min, x_max, y_max = normalized
                    api_client.add_bounding_box(
                        client, created_page["id"], x_min=x_min, y_min=y_min, x_max=x_max, y_max=y_max
                    )
                    bbox_count += 1

                text_boxes = build_text_boxes(page)
                if text_boxes:
                    api_client.replace_text_boxes(client, created_page["id"], text_boxes)

                logger.info("Page %d: %d bbox(es), %d ligne(s) de texte", page.page_num, bbox_count, len(text_boxes))
                api_client.journal(
                    client,
                    document_id,
                    f"Page {page.page_num} : {len(page.text)} caractère(s), {len(text_boxes)} ligne(s)"
                    + ("" if screenshot_key else ", sans capture"),
                    "info" if page.text.strip() else "warning",
                )

            if not any(page.text.strip() for page in result.pages):
                api_client.journal(client, document_id, "Aucun texte extrait de ce document", "warning")

            logger.info("Extracted %d page(s) for document %s", len(result.pages), document_id)
        except Exception as error:
            logger.exception("Text extraction failed for document %s", document_id)
            api_client.set_extraction_status(client, document_id, status="échec", error=str(error))
            raise
        else:
            api_client.set_extraction_status(client, document_id, status="terminé")
            # Le résumé du document (issue #52) et son indexation dans la recherche du dossier sont lancés par le
            # backend à la réception de ce statut : les pages sont écrites, le texte est disponible.
