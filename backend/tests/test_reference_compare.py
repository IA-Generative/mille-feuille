import pytest

from app.services.reference_compare import compare, key


@pytest.mark.parametrize(
    ("value_type", "one", "other"),
    [
        ("texte", "Rue  des Éxemples", "rue des exemples"),
        ("date", "2026-05-03", "3 mai 2026"),
        ("date", "01/03/2026", "1er mars 2026"),
        ("nombre", "800", "800,00 €"),
        ("nombre", "1 234,50", "1,234.5 EUR"),
        ("booléen", "Oui", "true"),
        ("identifiant", "FR 76 12-34", "fr761234"),
    ],
)
def test_same_value_written_differently(value_type: str, one: str, other: str) -> None:
    assert key(value_type, one) == key(value_type, other)


def test_different_values_stay_different() -> None:
    assert key("nombre", "800") != key("nombre", "850")
    assert key("nombre", "de 800 à 900") != key("nombre", "800")
    assert key("date", "31/02/2026") != key("date", "03/03/2026")


def test_counts_on_known_cases() -> None:
    outcome = compare("p|e", "nombre", ["800", "12"], ["800 €", "850", "850,0"], pair=True)
    assert (outcome.right, outcome.extra, outcome.missed) == (1, 1, 1)
    assert [(e.type, e.expected, e.found) for e in outcome.errors] == [("wrong", "12", "850,0")]

    outcome = compare("p|l", None, ["bail"], [], pair=False)
    assert (outcome.right, outcome.extra, outcome.missed, outcome.errors[0].type) == (0, 0, 1, "missed")


def test_an_error_keeps_its_identity_from_one_measure_to_the_next() -> None:
    first = compare("p|e", "texte", ["Paris"], [], pair=True).errors[0]
    again = compare("p|e", "texte", ["PARIS "], [], pair=True).errors[0]
    assert first.id == again.id != compare("p2|e", "texte", ["Paris"], [], pair=True).errors[0].id
