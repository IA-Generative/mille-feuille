"""Empreinte d'entrées d'une unité de calcul (issue #126, parent #113).

Un hash de **tout ce qui détermine le résultat** d'une unité : texte lu, définitions, prompt et modèles. Deux
unités aux entrées identiques ont la même empreinte, ce qui permet à la relance incrémentale (#119) de ne pas
recalculer ce qui n'a pas changé. Elle ne dépend ni de la valeur du résultat, ni des identifiants d'exécution.
"""

import hashlib
import json
from typing import Any

from app import asked
from app.config import settings

# À incrémenter quand la logique d'une étape change de façon à modifier ses résultats : toutes les empreintes
# changent, rien n'est repris à tort d'une exécution précédente.
PIPELINE_VERSION = "pipeline-5"


def text_hash(text: str | None) -> str:
    return hashlib.sha256((text or "").encode("utf-8")).hexdigest()


def _digest(payload: dict[str, Any]) -> str:
    # Le même texte, attendu ou non à cet endroit, ne donne pas le même résultat : l'un ne reprend pas l'autre.
    if asked.in_scope() is not None:
        payload = {**payload, "in_scope": asked.in_scope()}
    # Forme canonique : clés triées, pas d'espaces, caractères non échappés.
    canonical = json.dumps(payload, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
    return hashlib.sha256(canonical.encode("utf-8")).hexdigest()


def _definitions(definitions: list[dict]) -> list[dict]:
    # L'ordre est conservé : il est celui de l'analyse (et des groupes).
    return [
        {
            "id": d.get("id"),
            "name": d.get("name"),
            "type": d.get("type"),
            "nature": d.get("nature"),
            "definition": d.get("definition"),
        }
        for d in definitions
    ]


def rag_extraction_fingerprint(
    pages: list[dict],
    entity_definitions: list[dict],
    prompt: str,
    source: dict | None = None,
    index_fingerprint: str | None = None,
) -> str:
    """Un document passé dans l'agent RAG : le texte de chaque page (dans l'ordre), les définitions, le prompt, la
    source du document, le modèle, les réglages de la recherche et ceux de l'index du dossier (modèle d'embeddings,
    découpage : ils décident des passages vus par l'agent)."""
    payload = {
        "unit": "extraction_rag",
        "pipeline": PIPELINE_VERSION,
        "pages": [{"number": p["page_number"], "text": text_hash(p.get("content"))} for p in pages],
        "entities": _definitions(entity_definitions),
        "prompt": prompt,
        "llm": settings.LLM_MODEL,
        "rag": {
            "index": index_fingerprint,
            "top_k": settings.RAG_TOP_K,
            "context": settings.RAG_MAX_CONTEXT_CHARS,
            "steps": settings.RAG_AGENT_MAX_STEPS,
        },
    }
    if source:
        payload["source"] = {"name": source.get("name"), "description": source.get("description")}
    return _digest(payload)


def extraction_fingerprint(
    pages: list[dict], entity_definitions: list[dict], prompt: str, source: dict | None = None
) -> str:
    """Un lot de pages × un groupe de définitions : le texte de chaque page (dans l'ordre), les définitions du
    groupe, le prompt, la source du document (si elle en a une : le LLM la reçoit en contexte) et le modèle."""
    payload = {
        "unit": "extraction",
        "pipeline": PIPELINE_VERSION,
        "pages": [{"number": p["page_number"], "text": text_hash(p.get("content"))} for p in pages],
        "entities": _definitions(entity_definitions),
        "prompt": prompt,
        "llm": settings.LLM_MODEL,
    }
    if source:
        # Seulement si le document a une source : l'empreinte des documents sans source ne change pas.
        payload["source"] = {"name": source.get("name"), "description": source.get("description")}
    return _digest(payload)


def group_extraction_fingerprint(
    pages: list[dict], group: dict, entity_definitions: list[dict], prompt: str, source: dict | None = None
) -> str:
    """Un document × un groupe d'extraction : ce que couvre `extraction_fingerprint`, plus le groupe et le rôle de ses
    champs."""
    payload = {
        "unit": "extraction_group",
        "pipeline": PIPELINE_VERSION,
        "pages": [{"number": p["page_number"], "text": text_hash(p.get("content"))} for p in pages],
        "entities": _definitions(entity_definitions),
        "roles": [[bool(d.get("identifies")), bool(d.get("multiple"))] for d in entity_definitions],
        "group": {key: group.get(key) for key in ("name", "instructions", "cardinality")},
        "prompt": prompt,
        "llm": settings.LLM_MODEL,
    }
    if source:
        payload["source"] = {"name": source.get("name"), "description": source.get("description")}
    return _digest(payload)
