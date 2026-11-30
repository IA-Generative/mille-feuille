"""Ce que couvre une page « vérifiée en entier » : les classes et entités qu'il y avait à chercher à ce moment-là.

Chacune est gardée avec l'empreinte de ce qui dit quoi chercher (nom, définition, et pour une entité son type et sa
nature). Les endroits où le modèle cherche (labels, zones) n'en font pas partie : ils ne changent pas ce qu'une personne
doit trouver sur la page."""

import hashlib
import json

from app.models.analyse import EntityDefinition, LabelDefinition

KINDS = {"labels": "label", "entities": "entity"}


def _print(*parts: str) -> str:
    return hashlib.sha256(json.dumps(parts, ensure_ascii=False).encode()).hexdigest()[:16]


def current_definitions(labels: list[LabelDefinition], entities: list[EntityDefinition]) -> dict:
    """{"labels": {id: (nom, empreinte)}, "entities": {...}} des définitions en cours."""
    return {
        "labels": {str(label.id): (label.name, _print(label.name, label.definition)) for label in labels},
        "entities": {
            str(entity.id): (entity.name, _print(entity.name, entity.definition, entity.type, entity.nature))
            for entity in entities
        },
    }


def coverage_of(current: dict) -> dict:
    """Ce qu'on enregistre avec une vérification faite maintenant."""
    return {group: {key: value[1] for key, value in current[group].items()} for group in KINDS}


def to_review(coverage: dict, current: dict) -> list[dict]:
    """Les définitions en cours que cette couverture n'a pas : ajoutées depuis, ou modifiées. Une définition retirée
    n'est plus à chercher."""
    found = []
    for group, kind in KINDS.items():
        known = coverage.get(group, {})
        for key, (name, fingerprint) in current[group].items():
            if known.get(key) != fingerprint:
                reason = "changed" if key in known else "added"
                found.append({"id": key, "kind": kind, "name": name, "reason": reason})
    return found
