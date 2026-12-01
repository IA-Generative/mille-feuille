from app import fingerprint, links, llm
from app.extraction_planner import group_definitions


def entity(name: str, *linked: str, labels=(), zones=()) -> dict:
    return {
        "id": name,
        "name": name,
        "type": "texte",
        "definition": "",
        "nature": "sémantique",
        "linked_names": list(linked),
        "label_ids": list(labels),
        "zones": list(zones),
    }


def names(groups: list[list[dict]]) -> list[list[str]]:
    return [[d["name"] for d in group] for group in groups]


def test_linked_definitions_form_one_block_step_by_step() -> None:
    definitions = [entity("nom", "avocat"), entity("date"), entity("avocat", "nom", "greffier"), entity("greffier")]

    assert names(links.components(definitions)) == [["nom", "avocat", "greffier"], ["date"]]
    assert links.confusable(definitions) == [["nom", "avocat", "greffier"]]


def test_without_links_the_groups_are_unchanged() -> None:
    definitions = [entity(str(i)) for i in range(5)]

    assert group_definitions(definitions, 2) == [definitions[:2], definitions[2:4], definitions[4:]]


def test_a_block_is_never_split_between_two_groups() -> None:
    definitions = [entity("a"), entity("nom", "avocat"), entity("b"), entity("avocat", "nom")]

    assert names(group_definitions(definitions, 2)) == [["a"], ["nom", "avocat"], ["b"]]
    assert names(group_definitions(definitions, 1)) == [["a"], ["nom", "avocat"], ["b"]]


def test_linked_definitions_are_read_in_the_places_of_all_of_them() -> None:
    zone = {"x0": 0, "y0": 0, "x1": 1, "y1": 0.5}
    nom = entity("nom", "avocat", labels=["requete"], zones=[zone])
    avocat = entity("avocat", "nom", labels=["recours", "requete"], zones=[zone])
    other = entity("date", labels=["rii"])

    widened = links.widen([nom, avocat, other], [nom, avocat, other])

    assert [d["label_ids"] for d in widened] == [["recours", "requete"], ["recours", "requete"], ["rii"]]
    assert [d["zones"] for d in widened[:2]] == [[zone], [zone]]


def test_a_member_without_label_or_zone_wins() -> None:
    zone = {"x0": 0, "y0": 0, "x1": 1, "y1": 0.5}
    nom = entity("nom", "avocat", labels=["requete"], zones=[zone])
    avocat = entity("avocat", "nom")

    widened = links.widen([nom, avocat], [nom, avocat])

    assert [(d["label_ids"], d["zones"]) for d in widened] == [([], []), ([], [])]


def test_a_simple_entity_is_neither_widened_nor_counted() -> None:
    nom = entity("nom", "avocat", labels=["requete"])
    avocat = entity("avocat", "nom")

    assert links.widen([nom, avocat], [nom]) == [nom, avocat]


def test_the_fingerprint_changes_only_when_there_are_links() -> None:
    pages = [{"page_number": 1, "content": "texte"}]
    plain = [entity("nom"), entity("avocat")]
    without_field = [{k: v for k, v in d.items() if k != "linked_names"} for d in plain]
    linked = [entity("nom", "avocat"), entity("avocat", "nom")]

    reference = fingerprint.extraction_fingerprint(pages, without_field, "prompt")

    assert fingerprint.extraction_fingerprint(pages, plain, "prompt") == reference
    assert fingerprint.extraction_fingerprint(pages, linked, "prompt") != reference


def test_the_model_is_told_which_entities_look_alike(monkeypatch) -> None:
    sent = []

    class _Client:
        class beta:
            class chat:
                class completions:
                    @staticmethod
                    def parse(**kwargs):
                        sent.append(kwargs["messages"][0]["content"])
                        message = type("M", (), {"parsed": llm.ExtractionResult()})
                        return type("R", (), {"choices": [type("C", (), {"message": message})]})

    monkeypatch.setattr(llm, "_client", lambda: _Client)
    pages = [{"page_number": 1, "content": "texte"}]

    llm.extract_entities_batch(
        pages=pages, entity_definitions=[entity("nom", "avocat"), entity("avocat")], extraction_prompt=""
    )
    llm.extract_entities_batch(pages=pages, entity_definitions=[entity("nom")], extraction_prompt="")

    assert "peuvent être confondues : « nom », « avocat »" in sent[0]
    assert "confondues" not in sent[1]
