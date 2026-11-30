"""Comparer ce qu'on attendait sur une page à ce que le modèle y a trouvé (#762). Fonctions pures.

- Texte : casse, accents et espaces ignorés. Dates, nombres et booléens : par leur valeur. Identifiants : sans
  ponctuation. Ce qui ne se lit pas comme une date ou un nombre se compare comme du texte.
- Valeurs multiples : une par cas, sans ordre ; deux méthodes qui trouvent la même chose n'en font qu'une.
- Une valeur fausse compte « en trop » **et** « manquée » ; la bonne valeur sur une autre page aussi.
- Les passages et les zones ne sont pas comparés."""

import hashlib
import re
import unicodedata
from dataclasses import dataclass
from datetime import date
from decimal import Decimal, InvalidOperation

_MONTHS = "janvier fevrier mars avril mai juin juillet aout septembre octobre novembre decembre".split()
_TRUE, _FALSE = {"oui", "vrai", "true", "1"}, {"non", "faux", "false", "0"}


def _plain(value: str) -> str:
    decomposed = unicodedata.normalize("NFKD", value.casefold())
    return "".join(c for c in decomposed if not unicodedata.combining(c))


def _text(value: str) -> str:
    return "".join(_plain(value).split())


def _date(value: str) -> str | None:
    plain = " ".join(_plain(value).split())
    if match := re.fullmatch(r"(\d{4})-(\d{1,2})-(\d{1,2})", plain):
        year, month, day = (int(part) for part in match.groups())
    elif match := re.fullmatch(r"(\d{1,2})[/.\- ](\d{1,2})[/.\- ](\d{4})", plain):
        day, month, year = (int(part) for part in match.groups())
    elif (match := re.fullmatch(r"(\d{1,2})(?:er)? ([a-z]+) (\d{4})", plain)) and match[2] in _MONTHS:
        day, month, year = int(match[1]), _MONTHS.index(match[2]) + 1, int(match[3])
    else:
        return None
    try:
        return date(year, month, day).isoformat()
    except ValueError:
        return None


def _number(value: str) -> str | None:
    # Une unité ou une devise autour du nombre ne change pas sa valeur ; un second nombre, si.
    found = re.findall(r"-?\d(?:[\d\s.,']*\d)?", value)
    if len(found) != 1:
        return None
    digits = re.sub(r"[\s']", "", found[0])
    if "," in digits and "." in digits:
        thousands = "." if digits.rfind(",") > digits.rfind(".") else ","
        digits = digits.replace(thousands, "")
    elif digits.count(",") > 1 or digits.count(".") > 1:
        digits = digits.replace(",", "").replace(".", "")
    try:
        return format(Decimal(digits.replace(",", ".")).normalize(), "f")
    except InvalidOperation:
        return None


def key(value_type: str | None, value: str) -> str:
    """La forme sous laquelle deux valeurs d'un même type se comparent."""
    if value_type == "date":
        return _date(value) or _text(value)
    if value_type == "nombre":
        return _number(value) or _text(value)
    if value_type == "booléen":
        plain = _text(value)
        return "oui" if plain in _TRUE else "non" if plain in _FALSE else plain
    if value_type == "identifiant":
        return "".join(c for c in _plain(value) if c.isalnum())
    return _text(value)


@dataclass(frozen=True)
class Error:
    id: str
    # « missed », « extra » ou « wrong » (une manquée et une en trop au même endroit).
    type: str
    expected: str | None
    found: str | None


@dataclass
class Outcome:
    right: int
    extra: int
    missed: int
    errors: list[Error]


def compare(place: str, value_type: str | None, expected: list[str], found: list[str], *, pair: bool) -> Outcome:
    """Une classe ou une entité sur une page. `place` identifie la page et la définition : la même erreur garde le même
    identifiant d'une mesure à l'autre. `pair` : une manquée et une en trop se lisent comme une valeur fausse."""
    wanted = {key(value_type, value): value for value in expected}
    got = {key(value_type, value): value for value in found}
    missed = sorted(set(wanted) - set(got))
    extra = sorted(set(got) - set(wanted))

    def error(kind: str, wanted_key: str | None, got_key: str | None) -> Error:
        identity = "\x1f".join((place, kind, wanted_key or "", got_key or ""))
        return Error(
            id=hashlib.sha256(identity.encode()).hexdigest()[:20],
            type=kind,
            expected=None if wanted_key is None else wanted[wanted_key],
            found=None if got_key is None else got[got_key],
        )

    paired = min(len(missed), len(extra)) if pair else 0
    errors = [error("wrong", missed[i], extra[i]) for i in range(paired)]
    errors += [error("missed", k, None) for k in missed[paired:]]
    errors += [error("extra", None, k) for k in extra[paired:]]
    return Outcome(right=len(set(wanted) & set(got)), extra=len(extra), missed=len(missed), errors=errors)
