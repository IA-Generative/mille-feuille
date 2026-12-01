"""Groupes d'extraction : des définitions qui décrivent un même objet (le requérant, chaque infraction).

Fonctions pures. Un document long est lu en plusieurs lots : leurs objets sont fusionnés ici, avec prudence. En cas de
doute, deux objets restent deux objets : mieux vaut un doublon visible qu'une date rattachée à la mauvaise infraction.

Un objet est un dictionnaire `nom du champ -> valeurs` (les valeurs portent au moins `value` et `page_numbers`).
"""

from app.extraction_planner import normalize_value

UNIQUE = "unique"


def split(definitions: list[dict], groups: list[dict]) -> tuple[list[dict], list[tuple[dict, list[dict]]]]:
    """Les définitions hors groupe, et chaque groupe déclaré avec ses définitions, dans l'ordre de l'analyse. Une
    définition dont le groupe n'est pas déclaré est traitée comme hors groupe."""
    declared = {group["name"] for group in groups}
    alone = [d for d in definitions if d.get("group") not in declared]
    grouped = [(group, [d for d in definitions if d.get("group") == group["name"]]) for group in groups]
    return alone, [(group, members) for group, members in grouped if members]


def _values(values: list) -> frozenset[str]:
    return frozenset(normalize_value(v.value) for v in values)


def _same_object(first: dict, second: dict, keys: list[str]) -> bool:
    """Avec des champs d'identification présents des deux côtés : les mêmes valeurs pour tous. Sinon : exactement les
    mêmes champs avec les mêmes valeurs."""
    if keys and all(first.get(key) and second.get(key) for key in keys):
        return all(_values(first[key]) == _values(second[key]) for key in keys)
    return first.keys() == second.keys() and all(_values(first[name]) == _values(second[name]) for name in first)


def _absorb(target: dict, other: dict) -> None:
    """Ajoute à `target` ce que `other` apporte. Deux valeurs différentes d'un champ sont toutes deux gardées : on n'en
    choisit pas une en silence."""
    for name, values in other.items():
        known = target.setdefault(name, [])
        for value in values:
            if normalize_value(value.value) not in _values(known):
                known.append(value)


def _first_page(item: dict) -> int:
    return min((page for values in item.values() for v in values for page in v.page_numbers), default=0)


def merge(lots: list[list[dict]], cardinality: str, keys: list[str]) -> list[dict]:
    """Les objets d'un document à partir de ceux de chaque lot, dans l'ordre de leur première page. Un groupe unique
    n'en a qu'un. Deux objets rendus par un même lot restent distincts : le modèle les a vus ensemble."""
    return merge_tracked(lots, cardinality, keys)[0]


def merge_tracked(lots: list[list[dict]], cardinality: str, keys: list[str]) -> tuple[list[dict], list[set[int]]]:
    """Comme `merge`, avec pour chaque objet les lots où il a été vu."""
    merged: list[dict] = []
    seen_in: list[set[int]] = []
    for index, lot in enumerate(lots):
        earlier = list(merged)
        for item in (item for item in lot if item):
            if cardinality == UNIQUE:
                if not merged:
                    merged.append({})
                    seen_in.append(set())
                _absorb(merged[0], item)
                seen_in[0].add(index)
                continue
            match = next((known for known in earlier if _same_object(known, item, keys)), None)
            if match is None:
                merged.append({name: list(values) for name, values in item.items()})
                seen_in.append({index})
            else:
                earlier.remove(match)
                _absorb(match, item)
                seen_in[next(i for i, known in enumerate(merged) if known is match)].add(index)
    order = sorted(range(len(merged)), key=lambda i: _first_page(merged[i]))
    return [merged[i] for i in order], [seen_in[i] for i in order]


def _may_be_the_same(first: dict, second: dict, single: set[str]) -> bool:
    """Au moins une valeur en commun, et aucun champ à une seule valeur qui les oppose."""
    shared = [name for name in first.keys() & second.keys() if _values(first[name]) & _values(second[name])]
    return bool(shared) and not any(name in single and name not in shared for name in first.keys() & second.keys())


def doubts(objects: list[dict], seen_in: list[set[int]], definitions: list[dict]) -> dict[int, list[int]]:
    """Les objets gardés distincts par prudence : vus dans des lots différents (le modèle ne les a jamais vus côte à
    côte) et que rien n'oppose. Numéro d'objet (à partir de 1) -> numéros de ceux qui pourraient être le même."""
    single = {d["name"] for d in definitions if not d.get("multiple")}
    found: dict[int, list[int]] = {}
    for i, first in enumerate(objects):
        for j in range(i + 1, len(objects)):
            if seen_in[i] & seen_in[j] or not _may_be_the_same(first, objects[j], single):
                continue
            found.setdefault(i + 1, []).append(j + 1)
            found.setdefault(j + 1, []).append(i + 1)
    return found


def conflicts(objects: list[dict], definitions: list[dict]) -> list[str]:
    """Les champs à une seule valeur qui en ont reçu plusieurs différentes dans un même objet."""
    single = [d["name"] for d in definitions if not d.get("multiple")]
    return [name for name in single if any(len(item.get(name, [])) > 1 for item in objects)]
