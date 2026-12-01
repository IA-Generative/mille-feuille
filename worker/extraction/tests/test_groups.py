import pytest

from app import api_client, groups, llm
from app.tasks import extraction


def value(text: str, page: int = 1, passage: str | None = None) -> llm.FieldValue:
    passages = [llm.Passage(page_number=page, text=passage)] if passage else []
    return llm.FieldValue(value=text, confidence=0.9, page_numbers=[page], passages=passages)


def definition(name: str, group: str | None = "Infraction", **extra) -> dict:
    return {
        "id": name,
        "name": name,
        "type": "texte",
        "definition": "",
        "nature": "sémantique",
        "group": group,
        **extra,
    }


def plain(objects: list[dict]) -> list[dict]:
    return [{name: [v.value for v in values] for name, values in item.items()} for item in objects]


def test_two_offences_at_the_same_place_stay_two_objects() -> None:
    lot = [
        {"date": [value("2026-02-02")], "lieu": [value("Villefictive")]},
        {"date": [value("2026-03-14")], "lieu": [value("Villefictive")]},
    ]

    assert plain(groups.merge([lot], "plusieurs", ["date"])) == plain(lot)


def test_an_object_seen_by_two_lots_is_merged_on_its_identifying_field() -> None:
    first = [{"date": [value("2026-02-02")]}]
    second = [{"date": [value("2026-02-02", 2)], "lieu": [value("Villefictive", 2)]}]

    assert plain(groups.merge([first, second], "plusieurs", ["date"])) == [
        {"date": ["2026-02-02"], "lieu": ["Villefictive"]}
    ]


def test_without_a_shared_identifying_field_only_identical_objects_are_merged() -> None:
    first = [{"lieu": [value("Villefictive")]}]
    second = [{"lieu": [value("Villefictive", 2)]}, {"lieu": [value("Villefictive", 2)], "points": [value("4", 2)]}]

    assert len(groups.merge([first, second], "plusieurs", ["date"])) == 2


def test_a_single_object_group_keeps_both_values_that_disagree() -> None:
    definitions = [definition("nom"), definition("ville", multiple=True)]
    merged = groups.merge(
        [
            [{"nom": [value("MARTIN")], "ville": [value("A")]}],
            [{"nom": [value("DURAND", 2)], "ville": [value("B", 2)]}],
        ],
        "unique",
        [],
    )

    assert plain(merged) == [{"nom": ["MARTIN", "DURAND"], "ville": ["A", "B"]}]
    assert groups.conflicts(merged, definitions) == ["nom"]


def test_the_schema_has_one_field_per_definition_even_with_awkward_names() -> None:
    schema, keys = llm._group_schema(
        [
            definition("Date d'infraction", type="date"),
            definition("date d infraction"),
            definition("json"),
            definition("48SI", multiple=True),
        ]
    )

    assert list(keys) == ["date_d_infraction", "date_d_infraction_2", "champ_json", "champ_48si"]
    parsed = schema.model_validate({"objets": [{"champ_48si": [{"value": "x", "confidence": 1}]}]})
    assert parsed.objets[0].date_d_infraction is None


def test_an_unreadable_answer_is_an_error(monkeypatch) -> None:
    class _Client:
        class beta:
            class chat:
                class completions:
                    @staticmethod
                    def parse(**kwargs):
                        message = type("M", (), {"parsed": None})
                        return type("R", (), {"choices": [type("C", (), {"message": message})]})

    monkeypatch.setattr(llm, "_client", lambda: _Client)

    with pytest.raises(RuntimeError):
        llm.extract_group_batch(
            pages=[{"page_number": 1, "content": "x"}],
            group={"name": "Infraction", "cardinality": "plusieurs"},
            entity_definitions=[definition("date")],
            extraction_prompt="",
        )


def _dossier() -> dict:
    pages = [{"id": "p1", "page_number": 1, "content": "le 02/02 puis le 14/03"}]
    return {"documents": [{"id": "doc-1", "pages": pages}]}


def _run(monkeypatch, objects: list[dict], found: set | None = None) -> list[dict]:
    deposited: list[dict] = []
    monkeypatch.setattr(llm, "extract_group_batch", lambda **kwargs: objects)
    monkeypatch.setattr(api_client, "declare_unit", lambda *args, **kwargs: None)
    monkeypatch.setattr(api_client, "complete_unit", lambda *args: None)
    monkeypatch.setattr(api_client, "journal", lambda *args, **kwargs: None)
    monkeypatch.setattr(api_client, "get_text_boxes", lambda *args: [])
    monkeypatch.setattr(api_client, "add_prediction", lambda client, page_id, **kwargs: deposited.append(kwargs))
    extraction._extract_semantic(
        None,
        "dossier-1",
        _dossier(),
        [],
        {},
        [definition("date"), definition("lieu")],
        "",
        [{"name": "Infraction", "cardinality": "plusieurs"}],
        found,
    )
    return deposited


def test_each_value_is_deposited_with_the_number_of_its_object(monkeypatch) -> None:
    deposited = _run(
        monkeypatch,
        [
            {"date": [value("2026-02-02", passage="02/02")], "lieu": [value("Villefictive", page=9)]},
            {"date": [value("2026-03-14", passage="14/03")], "lieu": [value("Villefictive")]},
        ],
    )

    assert [(p["group_name"], p["group_object"], p["name"], p["value"]) for p in deposited] == [
        ("Infraction", 1, "date", "2026-02-02"),
        ("Infraction", 1, "lieu", "Villefictive"),
        ("Infraction", 2, "date", "2026-03-14"),
        ("Infraction", 2, "lieu", "Villefictive"),
    ]
    assert deposited[0]["passages"][0]["text"] == "02/02"


def test_a_document_where_the_group_was_found_is_not_read_again_for_it(monkeypatch) -> None:
    found: set = set()
    assert _run(monkeypatch, [{"date": [value("2026-02-02")]}], found)
    assert found == {("Infraction", "doc-1")}

    assert _run(monkeypatch, [{"date": [value("2026-02-02")]}], found) == []


def test_objects_the_model_never_saw_together_and_that_nothing_opposes_are_doubtful() -> None:
    definitions = [definition("date", identifies=True), definition("lieu")]
    lots = [
        [{"date": [value("2026-02-02")], "lieu": [value("Villefictive")]}],
        [{"lieu": [value("Villefictive", 2)]}],
    ]
    objects, seen_in = groups.merge_tracked(lots, "plusieurs", ["date"])

    assert len(objects) == 2
    assert groups.doubts(objects, seen_in, definitions) == {1: [2], 2: [1]}


def test_objects_of_one_lot_or_opposed_by_a_field_are_not_doubtful() -> None:
    definitions = [definition("date"), definition("lieu")]
    together = [[{"lieu": [value("A")]}, {"lieu": [value("A")], "date": [value("2026-02-02")]}]]
    opposed = [
        [{"date": [value("2026-02-02")], "lieu": [value("A")]}],
        [{"date": [value("2026-03-14", 2)], "lieu": [value("A", 2)]}],
    ]

    for lots in (together, opposed):
        objects, seen_in = groups.merge_tracked(lots, "plusieurs", ["date"])
        assert groups.doubts(objects, seen_in, definitions) == {}


def test_the_values_of_a_doubtful_object_are_deposited_to_review(monkeypatch) -> None:
    deposited = _run(monkeypatch, [{"date": [value("2026-02-02"), value("2026-03-14")]}, {"lieu": [value("A")]}])

    assert [p["review_reason"] for p in deposited] == [
        "Plusieurs valeurs différentes pour ce champ.",
        "Plusieurs valeurs différentes pour ce champ.",
        None,
    ]
    assert extraction._review_reason("Infraction", False, [2]) == "Peut-être le même objet que Infraction 2."
