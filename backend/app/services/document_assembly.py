"""Valeurs écrites dans un document généré (issue #143) : fonctions pures, jamais de LLM.

Seules les valeurs **validées** du brouillon sont utilisées : une valeur seulement proposée n'entre pas dans le
document. Un champ obligatoire non validé n'est écrit qu'après confirmation explicite, avec la mention
« non renseigné », pour que le trou se voie dans le document."""

import re
from datetime import datetime
from decimal import Decimal, InvalidOperation
from typing import Any

from app.models.document_draft import DocumentFieldVersion, FieldStatus
from app.schemas.document_template import FieldDefinition, MetadataSource
from app.services import document_objects

NOT_FILLED = "[non renseigné]"
_ISO_DAY = re.compile(r"^(\d{4})-(\d{2})-(\d{2})$")


def format_date(value: str) -> str:
    """Une date ISO (AAAA-MM-JJ) s'écrit JJ/MM/AAAA ; tout autre texte est laissé tel quel."""
    match = _ISO_DAY.match(value.strip())
    return f"{match.group(3)}/{match.group(2)}/{match.group(1)}" if match else value


def format_number(value: Any, *, group_thousands: bool) -> str:
    """Virgule décimale ; avec `group_thousands`, une espace insécable tous les trois chiffres de la partie entière.
    Une valeur restée en texte (proposée par l'analyse, non reconnue comme nombre) n'est pas découpée."""
    if not group_thousands or isinstance(value, str):
        return str(value).replace(".", ",")
    try:
        number = Decimal(str(value))
        text = format(number, ",f")
    except InvalidOperation:
        return str(value).replace(".", ",")
    return text.replace(",", "\u00a0").replace(".", ",")


def format_value(definition: FieldDefinition, value: Any) -> Any:
    """Valeur d'un champ validé, mise en forme pour le document : texte, ou liste de textes."""
    match definition.type:
        case "list":
            return [str(item) for item in value]
        case "boolean":
            return "oui" if value else "non"
        case "number":
            return format_number(value, group_thousands=definition.group_thousands)
        case "date":
            return format_date(str(value))
        case _:
            return str(value)


def _empty(definition: FieldDefinition, *, mark: bool) -> Any:
    if definition.type == "list":
        return [NOT_FILLED] if mark else []
    return NOT_FILLED if mark else ""


def _objects(definition: FieldDefinition, version: DocumentFieldVersion, include_proposed: bool) -> tuple[Any, bool]:
    """Les lignes validées d'un champ « objects » ; sinon rien, avec la mention dans une ligne s'il est obligatoire.
    La valeur dit elle-même ses colonnes, même quand rien n'est validé."""
    validated = version.status == FieldStatus.VALIDE or (include_proposed and version.status == FieldStatus.PROPOSE)
    value = version.value

    def cell(text: str) -> str:
        return format_date(text)

    if value is not None and validated:
        return document_objects.rendered(value, mark=None, format_cell=cell), False
    empty = None if value is None else {**value, "rows": []}
    mark = NOT_FILLED if definition.required else None
    return document_objects.rendered(empty, mark=mark, format_cell=cell), definition.required


def build_values(
    definitions: list[FieldDefinition],
    current: dict[str, DocumentFieldVersion],
    *,
    generated_at: datetime,
    document_version: int,
    include_proposed: bool = False,
) -> tuple[dict[str, Any], list[str]]:
    """(valeurs par nom de champ, champs obligatoires non validés). Un champ facultatif non validé est vide.

    ``include_proposed`` : pour l'**aperçu** (#142), les valeurs seulement proposées entrent aussi, pour voir le
    document tel qu'il serait avec les valeurs courantes ; le document généré, lui, n'utilise que les validées."""
    values: dict[str, Any] = {}
    incomplete: list[str] = []
    for definition in definitions:
        source = definition.source
        if isinstance(source, MetadataSource) and source.key == "generated_at":
            values[definition.name] = format_value(definition, generated_at.date().isoformat())
        elif isinstance(source, MetadataSource) and source.key == "document_version":
            values[definition.name] = str(document_version)
        elif definition.type == "objects":
            values[definition.name], missing = _objects(definition, current[definition.name], include_proposed)
            if missing:
                incomplete.append(definition.name)
        elif current[definition.name].value is not None and (
            current[definition.name].status == FieldStatus.VALIDE
            or (include_proposed and current[definition.name].status == FieldStatus.PROPOSE)
        ):
            values[definition.name] = format_value(definition, current[definition.name].value)
        elif definition.required:
            incomplete.append(definition.name)
            values[definition.name] = _empty(definition, mark=True)
        else:
            values[definition.name] = _empty(definition, mark=False)
    return values, incomplete
