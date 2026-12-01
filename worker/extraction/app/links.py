"""Entités liées : celles que l'analyse dit pouvoir confondre (nom du requérant et avocat).

Elles forment un bloc, de proche en proche (A liée à B, B liée à C : les trois), qui est demandé dans le même appel au
LLM et lu aux mêmes endroits : la réunion de ceux de ses membres. Le lien ne vaut que pour l'extraction sémantique.
"""


def components(definitions: list[dict]) -> list[list[dict]]:
    """Les définitions en blocs liés, chacun à la place de son premier membre, dans l'ordre de la liste. Une définition
    sans lien forme son propre bloc ; un lien vers une définition absente de la liste est ignoré."""
    by_name: dict[str, list[int]] = {}
    for index, definition in enumerate(definitions):
        by_name.setdefault(definition.get("name"), []).append(index)
    root = list(range(len(definitions)))

    def find(index: int) -> int:
        while root[index] != index:
            index = root[index] = root[root[index]]
        return index

    for index, definition in enumerate(definitions):
        for name in definition.get("linked_names") or []:
            for other in by_name.get(name, []):
                first, second = sorted((find(index), find(other)))
                root[second] = first
    blocks: dict[int, list[dict]] = {}
    for index, definition in enumerate(definitions):
        blocks.setdefault(find(index), []).append(definition)
    return list(blocks.values())


def widen(definitions: list[dict], semantic: list[dict]) -> list[dict]:
    """Les définitions, celles d'un bloc lié ayant toutes la même portée : la réunion des labels et des zones de ses
    membres. Un membre sans label (tout le dossier) ou sans zone (page entière) l'emporte. ``semantic`` : celles que
    traite le LLM ; les autres ne sont ni élargies ni prises en compte."""
    widened: dict[int, dict] = {}
    for block in components(semantic):
        if len(block) < 2:
            continue
        labels = [d.get("label_ids") or [] for d in block]
        zones = [d.get("zones") or [] for d in block]
        label_ids = [] if not all(labels) else sorted({label for ids in labels for label in ids})
        union: list[dict] = []
        if all(zones):
            for zone in (zone for drawn in zones for zone in drawn):
                if zone not in union:
                    union.append(zone)
        for definition in block:
            widened[id(definition)] = {**definition, "label_ids": label_ids, "zones": union}
    return [widened.get(id(definition), definition) for definition in definitions]


def confusable(definitions: list[dict]) -> list[list[str]]:
    """Les noms de chaque bloc d'au moins deux définitions : ceux à signaler au modèle."""
    return [[d["name"] for d in block] for block in components(definitions) if len(block) > 1]
