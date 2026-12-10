"""Agent d'extraction d'entités par RAG.

Pour un document et un groupe de définitions, l'agent ne lit pas toutes les pages : il part des passages les plus
proches
de chaque définition (requête = définition, ou nom + type, voir `rag.entity_query`), puis peut relancer lui-même des
recherches (`rechercher_passages`) quand une valeur manque ou reste ambiguë, dans la limite de `RAG_AGENT_MAX_STEPS`
tours. Il rend ensuite le même résultat structuré que l'extraction par LLM (`llm.ExtractionResult`) : valeur, confiance
et passages recopiés mot pour mot, que la tâche retrouve dans la page pour en tirer les offsets et les zones.
"""

import json
import logging
from collections.abc import Callable

from app import llm, rag
from app.config import settings

logger = logging.getLogger(__name__)

# Où va une ligne de journal : (niveau, message). Le journal de l'étape, lu par les administrateurs, ne contient que des
# identifiants, des noms de définitions, des numéros de page et des compteurs ; les requêtes écrites par l'agent
# (qui peuvent reprendre des mots du document) ne sont émises qu'en `debug`.
Log = Callable[[str, str], None]


def _no_log(level: str, message: str) -> None:
    return None


def _pages(passages: list[rag.Passage]) -> str:
    return ", ".join(str(n) for n in sorted({p.page_number for p in passages})) or "aucune"


_SEARCH_TOOL = {
    "type": "function",
    "function": {
        "name": "rechercher_passages",
        "description": (
            "Cherche dans le document les passages les plus proches d'une requête (une définition, un nom d'entité, "
            "une formulation). À utiliser quand une valeur n'apparaît pas dans les passages déjà fournis."
        ),
        "parameters": {
            "type": "object",
            "properties": {"requete": {"type": "string", "description": "Ce que l'on cherche, en langage naturel"}},
            "required": ["requete"],
        },
    },
}


def _definitions_text(entity_definitions: list[dict]) -> str:
    return "\n".join(
        f"- {e['name']} (type: {e.get('type')}): {(e.get('definition') or '').strip() or e['name']}"
        for e in entity_definitions
    )


def initial_passages(index: rag.DossierIndex, entity_definitions: list[dict], log: Log = _no_log) -> list[rag.Passage]:
    """Les passages les plus proches de chaque définition, sans doublon, dans l'ordre du document, dans la limite du
    budget de contexte (`RAG_MAX_CONTEXT_CHARS`)."""
    found: dict[tuple[int, int], rag.Passage] = {}
    for definition in entity_definitions:
        hits = index.search(rag.entity_query(definition))
        log("debug", f"« {definition['name']} » : {len(hits)} passage(s) proche(s), pages {_pages(hits)}")
        for passage in hits:
            found.setdefault((passage.page_number, passage.char_start), passage)
    kept, used = [], 0
    for passage in sorted(found.values(), key=lambda p: (p.page_number, p.char_start)):
        if used + len(passage.text) > settings.RAG_MAX_CONTEXT_CHARS and kept:
            break
        kept.append(passage)
        used += len(passage.text)
    if len(kept) < len(found):
        log("info", f"Contexte limité à {len(kept)} passage(s) sur {len(found)} (RAG_MAX_CONTEXT_CHARS)")
    return kept


def _system(entity_definitions: list[dict], extraction_prompt: str) -> str:
    return (
        f"{extraction_prompt}\n\n"
        "Tu es un agent d'extraction d'entités. Tu ne vois pas le document en entier : seulement des passages "
        "retrouvés par recherche, chacun précédé de son numéro de page. Extrais les valeurs des entités suivantes :\n"
        f"{_definitions_text(entity_definitions)}\n\n"
        "Si une valeur manque dans les passages fournis, appelle `rechercher_passages` avec une requête précise (par "
        "exemple la définition reformulée, ou le nom de l'entité). N'invente jamais une valeur : une entité absente "
        "des passages n'est pas incluse. Pour chaque valeur, indique les pages où elle apparaît et, dans `passages`, "
        "le texte recopié MOT POUR MOT depuis la page (jamais reformulé), le plus court possible mais suffisant pour "
        "justifier la valeur, avec le numéro de sa page. Réponds uniquement avec le JSON demandé."
    )


def extract(
    index: rag.DossierIndex,
    entity_definitions: list[dict],
    extraction_prompt: str,
    source: dict | None = None,
    log: Log = _no_log,
) -> llm.ExtractionResult:
    """Extrait les entités d'un document : recherche initiale par définition, recherches de l'agent, puis réponse
    structurée. Un document sans passage ne coûte aucun appel au LLM."""
    names = ", ".join(e["name"] for e in entity_definitions)
    first = initial_passages(index, entity_definitions, log)
    log(
        "info",
        f"Recherche initiale ({index.mode}, {index.page_count} page(s) dans la portée) : {len(first)} passage(s) "
        f"retenu(s), pages {_pages(first)}, pour {len(entity_definitions)} définition(s) : {names}",
    )
    if not first:
        log("info", "Aucun passage proche : aucun appel au modèle")
        return llm.ExtractionResult()
    client = llm._client()
    messages: list[dict] = [
        {"role": "system", "content": _system(entity_definitions, extraction_prompt)},
        {"role": "user", "content": f"{llm.source_section(source)}Passages trouvés :\n\n{rag.render(first)}"},
    ]
    for step in range(1, settings.RAG_AGENT_MAX_STEPS + 1):
        reply = (
            client.chat.completions.create(
                model=settings.LLM_MODEL, messages=messages, tools=[_SEARCH_TOOL], temperature=0.1
            )
            .choices[0]
            .message
        )
        if not reply.tool_calls:
            log("info", f"Tour {step} : l'agent a ce qu'il lui faut, pas de nouvelle recherche")
            break
        log("info", f"Tour {step} : l'agent lance {len(reply.tool_calls)} recherche(s)")
        messages.append(reply.model_dump(exclude_none=True))
        for call in reply.tool_calls:
            try:
                query = str(json.loads(call.function.arguments or "{}").get("requete") or "")
            except ValueError:
                query = ""
            hits = index.search(query)
            log("debug", f"Tour {step}, recherche « {query[:200]} » : {len(hits)} passage(s), pages {_pages(hits)}")
            messages.append(
                {
                    "role": "tool",
                    "tool_call_id": call.id,
                    "content": rag.render(hits) or "Aucun passage trouvé pour cette requête.",
                }
            )
    messages.append({"role": "user", "content": "Rends maintenant le résultat final."})
    response = client.beta.chat.completions.parse(
        model=settings.LLM_MODEL, messages=messages, response_format=llm.ExtractionResult, temperature=0.1
    )
    parsed = response.choices[0].message.parsed
    if parsed is None:
        raise RuntimeError("Réponse illisible du modèle pour l'extraction par RAG")
    log("info", f"Réponse de l'agent : {len(parsed.entities)} entité(s)")
    for entity in parsed.entities:
        log(
            "debug",
            f"« {entity.entity_name} » : confiance {entity.confidence:.2f}, pages {entity.page_numbers}, "
            f"{len(entity.passages)} passage(s) cité(s)",
        )
    return parsed
