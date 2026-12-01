"""Mesure par objet (#783) : les objets d'un groupe sont-ils retrouvés, et leurs valeurs sont-elles dans le bon ?
Fonctions pures.

Dans chaque document, les objets attendus et trouvés sont rapprochés comme à la relance (`object_carryover`) : des
champs d'identification différents l'interdisent, puis il faut des valeurs communes. Les valeurs se comparent comme
dans le reste de la mesure. Une bonne valeur dans un autre objet est « mal placée » : elle n'est ni juste, ni en trop,
ni manquée, et compte contre la précision et le rappel."""

from collections import defaultdict
from dataclasses import dataclass, field

from app.services import reference_compare
from app.services.object_carryover import match_objects

MISSED_OBJECT, EXTRA_OBJECT = "objet manqué", "objet en trop"
MISPLACED, WRONG, MISSED = "valeur mal placée", "valeur fausse", "valeur manquée"


@dataclass(frozen=True)
class Value:
    """Une valeur d'un champ, dans un objet d'un document."""

    document: str
    object: int
    field: str
    value: str
    page: str


@dataclass
class ObjectError:
    type: str
    object: int
    field: str | None
    expected: str | None
    found: str | None
    page: str


@dataclass
class GroupResult:
    expected: int = 0
    found: int = 0
    missed: int = 0
    extra: int = 0
    # Par champ : justes, mal placées, en trop, manquées.
    fields: dict[str, list[int]] = field(default_factory=dict)
    errors: list[ObjectError] = field(default_factory=list)


def _by_object(values: list[Value], types: dict[str, str]) -> dict[str, dict[int, dict[tuple[str, str], Value]]]:
    """document -> objet -> (champ, valeur comparable) -> valeur. Deux écritures d'une même valeur n'en font qu'une."""
    found: dict = defaultdict(lambda: defaultdict(dict))
    for item in values:
        key = (item.field, reference_compare.key(types.get(item.field, "texte"), item.value))
        known = found[item.document][item.object].get(key)
        if known is None or item.page < known.page:
            found[item.document][item.object][key] = item
    return found


def measure_group(
    expected: list[Value],
    found: list[Value],
    *,
    fields: list[str],
    keys: set[str],
    single: bool,
    types: dict[str, str],
) -> GroupResult:
    result = GroupResult(fields={name: [0, 0, 0, 0] for name in fields})
    wanted, got = _by_object(expected, types), _by_object(found, types)
    for document in sorted(set(wanted) | set(got)):
        before, after = wanted.get(document, {}), got.get(document, {})
        mapping = match_objects(
            {n: set(values) for n, values in before.items()},
            {n: set(values) for n, values in after.items()},
            keys,
            single,
        )
        result.expected += len(before)
        result.found += len(mapping)
        result.missed += len(before) - len(mapping)
        result.extra += len(after) - len(mapping)

        paired = {theirs: ours for ours, theirs in mapping.items()}
        # Ce qui n'est pas juste, des deux côtés : (objet, clé).
        left = {(n, k) for n, values in before.items() for k in values}
        right = {(n, k) for n, values in after.items() for k in values}
        for number, other in mapping.items():
            for key in set(before[number]) & set(after[other]):
                result.fields[key[0]][0] += 1
                left.discard((number, key))
                right.discard((other, key))

        misplaced = []
        for number, key in sorted(left):
            elsewhere = next((other for other, k in sorted(right) if k == key), None)
            if elsewhere is not None:
                right.discard((elsewhere, key))
                left.discard((number, key))
                result.fields[key[0]][1] += 1
                misplaced.append((number, key, elsewhere))
        for _, key in right:
            result.fields[key[0]][2] += 1
        for _, key in left:
            result.fields[key[0]][3] += 1

        for number, key, elsewhere in misplaced:
            item = before[number][key]
            where = paired.get(elsewhere, elsewhere)
            result.errors.append(
                ObjectError(MISPLACED, number, item.field, item.value, f"dans l'objet {where}", item.page)
            )
        for number, values in sorted(before.items()):
            if number not in mapping:
                first = min(values.values(), key=lambda v: v.page)
                summary = ", ".join(f"{v.field} : {v.value}" for v in values.values())
                result.errors.append(ObjectError(MISSED_OBJECT, number, None, summary, None, first.page))
        for number, values in sorted(after.items()):
            if number not in paired:
                first = min(values.values(), key=lambda v: v.page)
                summary = ", ".join(f"{v.field} : {v.value}" for v in values.values())
                result.errors.append(ObjectError(EXTRA_OBJECT, number, None, None, summary, first.page))
        # Dans les objets rapprochés : une valeur attendue et une autre rendue font une valeur fausse.
        for number, other in sorted(mapping.items()):
            for name in fields:
                missing = [before[number][k] for n, k in sorted(left) if n == number and k[0] == name]
                added = [after[other][k] for n, k in sorted(right) if n == other and k[0] == name]
                for index, item in enumerate(missing):
                    instead = added[index].value if index < len(added) else None
                    kind = WRONG if instead is not None else MISSED
                    result.errors.append(ObjectError(kind, number, name, item.value, instead, item.page))
    return result
