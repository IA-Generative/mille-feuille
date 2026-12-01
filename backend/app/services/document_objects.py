"""Les objets d'un groupe d'extraction dans un document généré (#784). Fonctions pures.

La valeur d'un champ « objects » se décrit elle-même :
``{"single": bool, "columns": [{"key", "label"}], "rows": [{clé: texte}]}``. Le modèle ODT reçoit la liste des lignes
(``{%tr for objet in infraction %}{{ objet.date }}``), ou la seule ligne d'un groupe unique (``{{ requerant.nom }}``).
Chaque ligne a toutes les clés : un champ absent est vide, jamais une erreur de rendu."""

import re
import unicodedata
from typing import Any

# Un modèle écrit `objet.clé` : ces noms désigneraient les méthodes du dictionnaire.
_TAKEN = set(dir(dict))
_KEY = re.compile(r"^[a-z_][a-z0-9_]*$")
MAX_ROWS = 500


def placeholder_key(name: str) -> str:
    """Même règle que l'écran (`placeholderKey`) : sans accent, espace ni ponctuation."""
    plain = "".join(c for c in unicodedata.normalize("NFD", name) if not unicodedata.combining(c)).lower()
    key = re.sub(r"[^a-z0-9]+", "_", plain).strip("_")
    return f"champ_{key}".rstrip("_") if not key or key[0].isdigit() or key in _TAKEN else key


def field_keys(names: list[str]) -> list[str]:
    used: set[str] = set()
    keys = []
    for name in names:
        base = placeholder_key(name)
        key, index = base, 2
        while key in used:
            key, index = f"{base}_{index}", index + 1
        used.add(key)
        keys.append(key)
    return keys


def table(single: bool, fields: list[str], found: list[tuple[tuple, str, str]]) -> dict[str, Any]:
    """``found`` : (objet, champ, texte), l'objet étant une clé qui l'ordonne. Pour un groupe unique, les documents se
    complètent ; deux valeurs différentes d'un champ sont toutes deux montrées, à départager à la relecture."""
    keys = dict(zip(fields, field_keys(fields), strict=True))
    rows: dict[tuple, dict[str, list[str]]] = {}
    for item, field, text in found:
        if field not in keys or not text.strip():
            continue
        values = rows.setdefault(() if single else item, {}).setdefault(keys[field], [])
        if text not in values:
            values.append(text)
    return {
        "single": single,
        "columns": [{"key": key, "label": field} for field, key in keys.items()],
        "rows": [
            {key: (" / " if single else ", ").join(rows[item].get(key, [])) for key in keys.values()}
            for item in sorted(rows)
        ],
    }


def coerce(raw: Any) -> dict[str, Any]:
    """Valide une valeur saisie. Les lignes entièrement vides sont retirées ; aucune ligne est une réponse (« aucun »).
    Lève ValueError."""
    try:
        single = bool(raw["single"])
        columns = [{"key": str(c["key"]), "label": str(c["label"])} for c in raw["columns"]]
        keys = [c["key"] for c in columns]
        if not keys or len(set(keys)) != len(keys) or not all(_KEY.match(k) and k not in _TAKEN for k in keys):
            raise ValueError
        rows = []
        for row in raw["rows"]:
            if set(row) - set(keys) or not all(isinstance(v, str) for v in row.values()):
                raise ValueError
            clean = {key: row.get(key, "").strip() for key in keys}
            if any(clean.values()):
                rows.append(clean)
    except (KeyError, TypeError, AttributeError):
        raise ValueError from None
    if len(rows) > (1 if single else MAX_ROWS):
        raise ValueError
    return {"single": single, "columns": columns, "rows": rows}


def rendered(value: dict[str, Any] | None, *, mark: str | None, format_cell) -> Any:
    """Ce que reçoit le moteur de gabarit. ``mark`` : à écrire quand rien n'est validé."""
    if value is None:
        return []
    keys = [c["key"] for c in value["columns"]]
    rows = [{key: format_cell(row.get(key, "")) for key in keys} for row in value["rows"]]
    if mark is not None:
        rows = [{key: mark for key in keys}]
    if value["single"]:
        return rows[0] if rows else {key: "" for key in keys}
    return rows
