"""Client OpenAI pour l'extraction d'entités : LLM en structured output (JSON schema via response_format)."""

import logging
import re
import unicodedata

from openai import OpenAI
from pydantic import BaseModel, Field, create_model

from app import usage
from app.config import settings

logger = logging.getLogger(__name__)


def _client() -> OpenAI:
    if not settings.is_configured:
        raise RuntimeError(
            "OPENAI_API_KEY et OPENAI_API_BASE_URL doivent être configurés pour utiliser le worker extraction."
        )
    return OpenAI(
        api_key=settings.OPENAI_API_KEY, base_url=settings.OPENAI_API_BASE_URL, http_client=usage.http_client()
    )


class Passage(BaseModel):
    """Un passage de texte brut d'une page sur lequel repose une valeur."""

    page_number: int = Field(description="Numéro de la page (1-indexed) qui contient le passage")
    text: str = Field(description="Le passage recopié MOT POUR MOT depuis la page, sans reformuler ni corriger")


class EntityValue(BaseModel):
    """Une entité extraite d'une ou plusieurs pages."""

    entity_name: str = Field(description="Nom exact de l'entité parmi les définitions fournies")
    value: str = Field(description="Valeur extraite pour cette entité")
    confidence: float = Field(description="Score de confiance entre 0 et 1", ge=0.0, le=1.0)
    page_numbers: list[int] = Field(
        default_factory=list,
        description="Numéros des pages (1-indexed) où cette entité apparaît",
    )
    passages: list[Passage] = Field(
        default_factory=list,
        description="Le ou les passages du texte, recopiés tels quels, sur lesquels repose la valeur (un par page)",
    )
    reasoning: str = Field(default="", description="Brève justification (optionnel)")


class ExtractionResult(BaseModel):
    """Résultat d'extraction d'entités pour un batch de pages."""

    entities: list[EntityValue] = Field(default_factory=list, description="Entités extraites du batch")


def source_section(source: dict | None) -> str:
    """D'où vient le document (nom + description de sa source), en contexte pour le LLM ; vide sans source."""
    if not source or not source.get("name"):
        return ""
    description = (source.get("description") or "").strip()
    detail = f" : {description}" if description else ""
    return f"--- Source du document ---\n{source['name']}{detail}\n\n"


def extract_entities_batch(
    *,
    pages: list[dict],
    entity_definitions: list[dict],
    extraction_prompt: str,
    source: dict | None = None,
) -> ExtractionResult:
    """Extrait les entités d'un batch de pages. Chaque page est un dict avec
    `page_number` et `content`. `source` : d'où vient le document, donnée en contexte. Renvoie un résultat structuré
    (ExtractionResult) garantissant que chaque entité extraite correspond à
    une définition fournie."""
    entities_desc = "\n".join(
        f"- {entity['name']} (type: {entity['type']}): {entity['definition']}" for entity in entity_definitions
    )
    system = (
        f"{extraction_prompt}\n\n"
        f"Tu es un assistant d'extraction d'entités. "
        f"Extrais les valeurs pour les entités suivantes :\n{entities_desc}\n\n"
        f"Pour chaque entité trouvée, indique sur quelles pages (par numéro) "
        f"elle apparaît. Si une entité n'est pas présente, ne l'inclus pas. "
        f"Pour chaque valeur, donne aussi dans `passages` le texte brut sur lequel elle repose : recopie le passage "
        f"MOT POUR MOT depuis la page (jamais reformulé, corrigé ni résumé), le plus court possible mais suffisant "
        f"pour justifier la valeur, avec le numéro de sa page. "
        f"Réponds uniquement avec le JSON demandé."
    )
    pages_text = "\n\n".join(f"--- Page {page['page_number']} ---\n{page['content'] or '(vide)'}" for page in pages)
    response = _client().beta.chat.completions.parse(
        model=settings.LLM_MODEL,
        messages=[
            {"role": "system", "content": system},
            {"role": "user", "content": f"{source_section(source)}{pages_text}"},
        ],
        response_format=ExtractionResult,
        temperature=0.1,
    )
    return response.choices[0].message.parsed


class FieldValue(BaseModel):
    """La valeur d'un champ d'un objet."""

    value: str = Field(description="Valeur extraite")
    confidence: float = Field(description="Score de confiance entre 0 et 1", ge=0.0, le=1.0)
    page_numbers: list[int] = Field(default_factory=list, description="Pages (1-indexed) où la valeur apparaît")
    passages: list[Passage] = Field(default_factory=list, description="Texte recopié MOT POUR MOT qui la justifie")


_FORMATS = {
    "date": "au format AAAA-MM-JJ",
    "nombre": "en chiffres, sans unité",
    "booléen": "« oui » ou « non »",
}


def _field_keys(definitions: list[dict]) -> dict[str, str]:
    """Une clé de schéma lisible et unique par définition : `clé -> nom de la définition`."""
    keys: dict[str, str] = {}
    for definition in definitions:
        plain = unicodedata.normalize("NFKD", definition["name"]).encode("ascii", "ignore").decode()
        base = re.sub(r"[^a-zA-Z0-9]+", "_", plain).strip("_").lower()
        if not base or base[0].isdigit() or hasattr(BaseModel, base):
            base = f"champ_{base}".rstrip("_")
        key, index = base, 2
        while key in keys:
            key, index = f"{base}_{index}", index + 1
        keys[key] = definition["name"]
    return keys


def _group_schema(definitions: list[dict]) -> tuple[type[BaseModel], dict[str, str]]:
    """Le schéma de la réponse d'un groupe : une liste d'objets, un champ par définition."""
    keys = _field_keys(definitions)
    fields = {}
    for key, definition in zip(keys, definitions, strict=True):
        form = _FORMATS.get(definition.get("type"))
        description = f"{definition['name']} ({definition.get('type')}"
        description += f", {form}" if form else ""
        description += f") : {definition.get('definition') or definition['name']}"
        if definition.get("multiple"):
            fields[key] = (list[FieldValue], Field(default_factory=list, description=description))
        else:
            fields[key] = (FieldValue | None, Field(default=None, description=description))
    item = create_model("Objet", **fields)
    return create_model("Objets", objets=(list[item], Field(default_factory=list))), keys


def extract_group_batch(
    *,
    pages: list[dict],
    group: dict,
    entity_definitions: list[dict],
    extraction_prompt: str,
    source: dict | None = None,
) -> list[dict[str, list[FieldValue]]]:
    """Les objets d'un groupe trouvés dans un lot de pages : pour chacun, `nom de définition -> valeurs` (les champs
    absents n'y sont pas). Une réponse illisible lève une erreur : « rien trouvé » ne doit pas la masquer."""
    schema, keys = _group_schema(entity_definitions)
    many = group.get("cardinality") == "plusieurs"
    count = (
        "Rends un objet par élément distinct présent dans le texte, aucun s'il n'y en a pas."
        if many
        else "Il n'y a qu'un objet : rends-en un seul, aucun si le texte n'en parle pas."
    )
    fields = "\n".join(
        f"- {d['name']} (type: {d['type']}{', plusieurs valeurs possibles' if d.get('multiple') else ''}): "
        f"{d['definition']}"
        for d in entity_definitions
    )
    instructions = (group.get("instructions") or "").strip()
    system = (
        f"{extraction_prompt}\n\n"
        f"Tu es un assistant d'extraction d'informations. Extrais les objets « {group['name']} ». "
        + (f"{instructions} " if instructions else "")
        + f"{count} Chaque objet a les champs suivants :\n{fields}\n\n"
        "Ne mets dans un objet que les informations qui le concernent. Un champ absent du texte reste vide : ne devine "
        "rien et ne reprends pas la valeur d'un autre objet. Pour chaque valeur, donne ses pages et, dans `passages`, "
        "le texte recopié MOT POUR MOT qui la justifie. Réponds uniquement avec le JSON demandé."
    )
    pages_text = "\n\n".join(f"--- Page {page['page_number']} ---\n{page['content'] or '(vide)'}" for page in pages)
    response = _client().beta.chat.completions.parse(
        model=settings.LLM_MODEL,
        messages=[
            {"role": "system", "content": system},
            {"role": "user", "content": f"{source_section(source)}{pages_text}"},
        ],
        response_format=schema,
        temperature=0.1,
    )
    parsed = response.choices[0].message.parsed
    if parsed is None:
        raise RuntimeError(f"Réponse illisible du modèle pour le groupe « {group['name']} »")
    found = []
    for item in parsed.objets:
        values = {}
        for key, name in keys.items():
            raw = getattr(item, key)
            kept = [v for v in (raw if isinstance(raw, list) else [raw]) if v is not None and v.value.strip()]
            if kept:
                values[name] = kept
        if values:
            found.append(values)
    return found
