"""Les zones d'une entité reportées sur la page d'un dossier.

Une zone est tracée sur une page d'un exemple de label. Quand la classification visuelle a reconnu cette page
d'exemple dans une page du dossier (`matches` de `GET /internal/dossiers/{id}/page-labels`), le worker
`template_matching` retrouve où la page d'exemple se trouve sur la page du dossier (points clés SIFT, homographie) et y
reporte les zones : un scan décalé, tourné ou à une autre échelle garde ses zones au bon endroit. Le rectangle qui
englobe chaque zone reportée remplace alors la zone d'origine.

Sans reconnaissance visuelle, sans zone tracée sur la page reconnue, ou quand le report échoue, les zones d'origine
s'appliquent telles quelles (en fractions de la page), comme avant."""

import json
import logging
from collections.abc import Callable

from app.celery_app import celery_app
from app.config import settings

logger = logging.getLogger(__name__)

LOCATE_ZONES_TASK = "template_matching.locate_zones"

Locate = Callable[[str, str, list[list[dict]]], list[dict]]


def locate_zones(example_page_key: str, page_key: str, polygons: list[list[dict]]) -> list[dict]:
    """Demande au worker `template_matching` où vont les zones, et attend sa réponse."""
    result = celery_app.send_task(
        LOCATE_ZONES_TASK, args=[example_page_key, page_key, polygons], queue=settings.TEMPLATE_MATCHING_QUEUE
    )
    # Un autre worker, sur une autre file : pas d'interblocage à craindre.
    return result.get(timeout=settings.ZONE_LOCATE_TIMEOUT_SECONDS, disable_sync_subtasks=False)


def memoized(locate: Locate) -> Locate:
    """La même question n'est posée qu'une fois : les deux passes d'une portée recalent les mêmes zones."""
    answers: dict[str, list[dict]] = {}

    def ask(example_page_key: str, page_key: str, polygons: list[list[dict]]) -> list[dict]:
        key = json.dumps([example_page_key, page_key, polygons], sort_keys=True)
        if key not in answers:
            answers[key] = locate(example_page_key, page_key, polygons)
        return answers[key]

    return ask


def _polygon(zone: dict) -> list[dict]:
    return [
        {"x": zone["x0"], "y": zone["y0"]},
        {"x": zone["x1"], "y": zone["y0"]},
        {"x": zone["x1"], "y": zone["y1"]},
        {"x": zone["x0"], "y": zone["y1"]},
    ]


def _rect(points: list[dict]) -> dict | None:
    xs, ys = [p["x"] for p in points], [p["y"] for p in points]
    rect = {"x0": min(xs), "y0": min(ys), "x1": max(xs), "y1": max(ys)}
    return rect if rect["x1"] > rect["x0"] and rect["y1"] > rect["y0"] else None


def drawn_on(zones: list[dict], match: dict) -> list[dict]:
    """Les zones tracées sur la page d'exemple reconnue (une zone sans numéro de page est sur la première)."""
    return [
        zone
        for zone in zones
        if zone.get("example_id") == match["example_id"] and (zone.get("page_number") or 1) == match["page_number"]
    ]


def carried_zones(page: dict, zones: list[dict], match: dict | None, locate: Locate | None = None) -> list[dict] | None:
    """Les zones reportées sur la page (rectangles en fractions de la page), ou None quand elles ne peuvent pas
    l'être : les zones d'origine s'appliquent alors. Une page qui porte plusieurs fois l'exemple (deux formulaires
    sur un scan) garde les zones de chacun."""
    if not settings.ZONE_LOCATION_ENABLED or match is None or not page.get("screenshot_key"):
        return None
    on_match = drawn_on(zones, match)
    if not on_match:
        return None
    try:
        found = (locate or locate_zones)(match["key"], page["screenshot_key"], [_polygon(z) for z in on_match])
    except Exception:
        logger.warning("Page %s : zones non reportées, les zones d'origine s'appliquent", page.get("id"), exc_info=True)
        return None
    rects = [rect for instance in found for points in instance["zones"] if (rect := _rect(points)) is not None]
    return rects or None
