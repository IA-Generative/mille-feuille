"""Les pages d'un exemple de label : un PDF est découpé en captures, une par page, à l'envoi.

La classification visuelle compare les pages d'un dossier à ces captures, et c'est sur elles qu'on trace les zones
d'une entité (une zone dit sur quelle page de quel exemple elle a été tracée). Une image est sa propre et seule page.

Un exemple déposé avant le découpage (`page_count` NULL) est découpé à sa première lecture (`ensure_pages`)."""

import io
import logging

from sqlalchemy.ext.asyncio import AsyncSession
from starlette.concurrency import run_in_threadpool

from app.connectors import s3_connector
from app.models.analyse import Analyse, LabelExample

logger = logging.getLogger(__name__)

# Le plus grand côté d'une capture, en pixels : assez pour lire un formulaire, pas plus (le modèle d'images réduit
# lui-même ; les zones sont en fractions de la page).
MAX_SIDE = 1600
# Au plus ce nombre de pages par PDF d'exemple : un exemple montre à quoi ressemble un document, pas un dossier entier.
MAX_PAGES = 30


class UnreadablePdfError(ValueError):
    """Le PDF ne s'ouvre pas : on le dit à l'envoi."""


def render_pdf(data: bytes) -> list[bytes]:
    """Une capture PNG de chaque page du PDF (au plus `MAX_PAGES`), son plus grand côté à `MAX_SIDE` pixels."""
    import pypdfium2

    try:
        document = pypdfium2.PdfDocument(data)
    except pypdfium2.PdfiumError as error:
        raise UnreadablePdfError(str(error)) from error
    try:
        pages = []
        for index in range(min(len(document), MAX_PAGES)):
            page = document[index]
            width, height = page.get_size()
            image = page.render(scale=MAX_SIDE / max(width, height, 1)).to_pil().convert("RGB")
            out = io.BytesIO()
            image.save(out, "PNG", optimize=True)
            pages.append(out.getvalue())
        return pages
    finally:
        document.close()


def store_pages(example: LabelExample, data: bytes) -> int:
    """Découpe l'exemple et dépose ses captures dans S3 ; renvoie son nombre de pages. Bloquant."""
    if example.kind == "image":
        return 1
    pages = render_pdf(data)
    for number, png in enumerate(pages, start=1):
        s3_connector.upload(example.page_key(number), png, "image/png")
    return len(pages)


def delete_pages(example: LabelExample) -> None:
    """Supprime les captures d'un PDF découpé (une image n'en a pas d'autre que son fichier). Bloquant."""
    if example.kind == "pdf":
        s3_connector.delete_prefix(f"{example.s3_key}.pages/")


async def ensure_pages(db: AsyncSession, analyse: Analyse) -> None:
    """Découpe les exemples de l'analyse qui ne le sont pas encore. Un PDF illisible garde 0 page : il n'est pas
    repris à chaque lecture."""
    pending = [example for label in analyse.labels for example in label.examples if example.page_count is None]
    for example in pending:
        try:
            data, _ = await run_in_threadpool(s3_connector.download, example.s3_key)
            example.page_count = await run_in_threadpool(store_pages, example, data)
        except Exception:
            logger.warning("Exemple %s : découpage en pages impossible", example.id, exc_info=True)
            example.page_count = 0
    if pending:
        await db.commit()


def internal_examples(examples: list[LabelExample]) -> list[dict]:
    """Les exemples d'un label tels que le worker de classification visuelle les lit : les clés S3 de leurs pages."""
    return [
        {
            "example_id": str(example.id),
            "name": example.name,
            "pages": [{"page_number": number, "key": key} for number, key in example.page_keys],
        }
        for example in examples
        if example.page_count
    ]
