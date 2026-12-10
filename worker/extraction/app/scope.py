"""Où chercher une entité : seulement dans les pages d'un label et, facultatif, seulement dans des zones de la page.

Fonctions pures, sauf `scoped_dossier` qui lit le texte positionné des pages (API interne).

- La portée dit où une valeur est **attendue**, pas le seul endroit où on la cherche : le reste du dossier est lu aussi
  (`elsewhere_dossier`), et ce qu'on y trouve est signalé comme tel.
- Une définition d'entité porte `label_ids` (aucun : tout le dossier ; plusieurs : les pages classées dans l'un d'eux)
  et `zones` (rectangles en fractions de la page : x0, y0, x1, y1 ; absentes : la page entière). Les définitions de
  **même portée** sont extraites ensemble.
- Une zone tracée sur une page d'exemple est **reportée** sur une page du dossier où la classification visuelle a
  reconnu cette page d'exemple (voir `zone_location`) ; sinon elle s'applique telle quelle.
- Une zone se traduit en **masque** : le texte hors des zones devient des espaces, **sans changer sa longueur**.
  Les intervalles de caractères (passages, bbox) restent donc ceux du texte de la page, et le LLM comme l'agent RAG ne
  voient que le texte de la zone.
"""

import json
import logging

from app import api_client
from app.zone_location import Locate, carried_zones

logger = logging.getLogger(__name__)

Scope = tuple[tuple[str, ...], str]  # (labels triés, zones sérialisées en JSON canonique)
UNSCOPED: Scope = ((), "[]")


def _canonical_zones(zones: list[dict] | None) -> str:
    # La page d'exemple sur laquelle une zone est tracée en fait partie : c'est elle qui dit où la reporter.
    rects = sorted(
        (
            {
                "x0": z["x0"],
                "y0": z["y0"],
                "x1": z["x1"],
                "y1": z["y1"],
                "example_id": str(z["example_id"]) if z.get("example_id") else None,
                "page_number": z.get("page_number") or (1 if z.get("example_id") else None),
            }
            for z in zones or []
        ),
        key=lambda r: (r["y0"], r["x0"], r["y1"], r["x1"], r["example_id"] or "", r["page_number"] or 0),
    )
    return json.dumps(rects, separators=(",", ":"))


def scope_of(definition: dict) -> Scope:
    """Portée d'une définition : les labels et les zones où la chercher."""
    return (tuple(sorted(set(definition.get("label_ids") or []))), _canonical_zones(definition.get("zones")))


def has_label_scope(definitions: list[dict]) -> bool:
    return any(definition.get("label_ids") for definition in definitions)


def has_zone_scope(definitions: list[dict]) -> bool:
    return any(definition.get("zones") for definition in definitions)


def needs_classification(definitions: list[dict]) -> bool:
    """Une définition limitée à des labels, ou dont une zone est tracée sur un exemple (elle est reportée là où la
    classification visuelle a reconnu l'exemple), attend la fin de la classification."""
    return has_label_scope(definitions) or any(
        zone.get("example_id") for definition in definitions for zone in definition.get("zones") or []
    )


def partition(definitions: list[dict]) -> list[tuple[Scope, list[dict]]]:
    """Les définitions groupées par portée, dans l'ordre de leur première apparition ; l'ordre de l'analyse est
    conservé à l'intérieur de chaque groupe."""
    groups: dict[Scope, list[dict]] = {}
    for definition in definitions:
        groups.setdefault(scope_of(definition), []).append(definition)
    return list(groups.items())


def _inside(rects: list[dict], box: dict) -> bool:
    """Le centre du fragment tombe-t-il dans l'une des zones ?"""
    cx = (box["x_min"] + box["x_max"]) / 2
    cy = (box["y_min"] + box["y_max"]) / 2
    return any(r["x0"] <= cx <= r["x1"] and r["y0"] <= cy <= r["y1"] for r in rects)


def kept_ranges(text_boxes: list[dict], rects: list[dict]) -> list[tuple[int, int]] | None:
    """Intervalles de caractères de la page qui tombent dans les zones : les mots dont le centre est dans une zone, ou
    la ligne entière quand elle n'a pas de mots détaillés. ``None`` quand la page n'a aucun fragment positionné dans
    son texte (OCR) : on ne sait pas où est quoi, la zone ne peut pas s'appliquer."""
    positioned = [b for b in text_boxes if b.get("char_start") is not None and b.get("char_end") is not None]
    if not positioned:
        return None
    ranges: list[tuple[int, int]] = []
    for box in positioned:
        words = [w for w in box.get("words") or [] if w.get("char_start") is not None and w.get("char_end") is not None]
        for fragment in words or [box]:
            if _inside(rects, fragment):
                ranges.append((fragment["char_start"], fragment["char_end"]))
    return ranges


def mask(content: str, ranges: list[tuple[int, int]]) -> str:
    """Le texte de la page où tout ce qui est hors de `ranges` devient une espace (les sauts de ligne restent) : même
    longueur, mêmes positions."""
    keep = bytearray(len(content))
    for start, end in ranges:
        for i in range(max(0, start), min(len(content), end)):
            keep[i] = 1
    return "".join(ch if keep[i] or ch == "\n" else " " for i, ch in enumerate(content))


def mask_out(content: str, ranges: list[tuple[int, int]]) -> str:
    """Le texte de la page où ce qui est **dans** `ranges` devient une espace : le complément de `mask`."""
    drop = bytearray(len(content))
    for start, end in ranges:
        for i in range(max(0, start), min(len(content), end)):
            drop[i] = 1
    return "".join(" " if drop[i] and ch != "\n" else ch for i, ch in enumerate(content))


def elsewhere_dossier(
    client,
    dossier: dict,
    scope: Scope,
    page_labels: dict[str, list[str]],
    matches: dict[str, dict] | None = None,
    locate: Locate | None = None,
) -> tuple[dict, int]:
    """Tout ce que `scoped_dossier` n'a pas lu : les pages hors des labels, et sur celles des labels le texte hors des
    zones. Une page dont la zone ne peut pas s'appliquer (texte non positionné) est lue entière. Les deux vues ne se
    recouvrent pas. Renvoie (dossier, pages à lire)."""
    label_ids, zones_json = scope
    rects = json.loads(zones_json)
    kept = 0
    documents = []
    for document in dossier["documents"]:
        pages = []
        for page in document.get("pages", []):
            wanted = not label_ids or bool(set(label_ids) & set(page_labels.get(page["id"], [])))
            if wanted:
                if not rects:
                    continue
                here = carried_zones(page, rects, (matches or {}).get(page["id"]), locate) or rects
                ranges = kept_ranges(api_client.get_text_boxes(client, page["id"]), here)
                if ranges is not None:
                    page = {**page, "content": mask_out(page.get("content") or "", ranges)}
            if not (page.get("content") or "").strip():
                continue
            pages.append(page)
            kept += 1
        documents.append({**document, "pages": pages})
    return {**dossier, "documents": documents}, kept


def asked_zones(
    dossier: dict,
    scope: Scope,
    page_labels: dict[str, list[str]],
    matches: dict[str, dict] | None = None,
    locate: Locate | None = None,
) -> list[dict]:
    """Où les zones d'une portée ont été demandées, page par page : `{page_id, carried, rects}`, avec les mêmes
    rectangles que ceux appliqués à la lecture (recalés sur la page quand elle a été reconnue, sinon tels que
    tracés)."""
    label_ids, zones_json = scope
    rects = json.loads(zones_json)
    if not rects:
        return []
    found = []
    for document in dossier["documents"]:
        for page in document.get("pages", []):
            if label_ids and not set(label_ids) & set(page_labels.get(page["id"], [])):
                continue
            carried = carried_zones(page, rects, (matches or {}).get(page["id"]), locate)
            shown = [{k: zone[k] for k in ("x0", "y0", "x1", "y1")} for zone in carried or rects]
            found.append({"page_id": page["id"], "carried": carried is not None, "rects": shown})
    return found


def scoped_dossier(
    client,
    dossier: dict,
    scope: Scope,
    page_labels: dict[str, list[str]],
    matches: dict[str, dict] | None = None,
    locate: Locate | None = None,
) -> tuple[dict, int, int]:
    """Le dossier tel que le voit une définition de cette portée : seulement les pages classées dans l'un des labels
    et, avec des zones, leur texte masqué hors des zones (reportées sur la page quand elle a été reconnue
    visuellement, voir `matches`). Renvoie (dossier, pages lues, pages écartées faute de pouvoir appliquer la
    zone)."""
    label_ids, zones_json = scope
    rects = json.loads(zones_json)
    kept = unreadable = 0
    documents = []
    for document in dossier["documents"]:
        pages = []
        for page in document.get("pages", []):
            if label_ids and not set(label_ids) & set(page_labels.get(page["id"], [])):
                continue
            if rects:
                here = carried_zones(page, rects, (matches or {}).get(page["id"]), locate) or rects
                ranges = kept_ranges(api_client.get_text_boxes(client, page["id"]), here)
                if ranges is None:
                    unreadable += 1
                    logger.warning("Page %s : texte non positionné, la zone ne peut pas s'appliquer", page["id"])
                    continue
                page = {**page, "content": mask(page.get("content") or "", ranges)}
            pages.append(page)
            kept += 1
        documents.append({**document, "pages": pages})
    return {**dossier, "documents": documents}, kept, unreadable
