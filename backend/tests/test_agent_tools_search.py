"""Tests des outils de l'agent : recherche dans le dossier, lecture de page, classifications et entités."""

import pytest

from app.agent.analysis_tools import AnalysisProposer
from app.agent.chat.research import research
from app.agent.tools import AgentTools, NotIndexedError, SearchHit

pytestmark = pytest.mark.anyio


class FakeSearcher:
    """La recherche du dossier vue par les outils : des résultats donnés, ou une erreur."""

    def __init__(self, hits: list[SearchHit] | Exception | None = None) -> None:
        self.hits = hits if hits is not None else []
        self.queries: list[str] = []

    async def search(self, query: str) -> list[SearchHit]:
        self.queries.append(query)
        if isinstance(self.hits, Exception):
            raise self.hits
        return self.hits


def hit(page_id: str = "page-1", number: int = 1, name: str = "CNI.pdf", excerpt: str = "Nom: Dupont", score=0.5):
    return SearchHit(page_id, number, "doc-1", name, score, excerpt)


def _make_dossier() -> dict:
    return {
        "id": "dossier-1",
        "documents": [
            {
                "id": "doc-1",
                "name": "CNI.pdf",
                "pages": [
                    {
                        "id": "page-1",
                        "page_number": 1,
                        "content": "Carte nationale d'identité. Nom: Dupont. Prénom: Jean.",
                        "screenshot_key": "screens/page-1.png",
                        "predictions": [
                            {
                                "kind": "label",
                                "name": "CNI",
                                "value": "CNI",
                                "confidence": 0.95,
                            },
                            {
                                "kind": "entity",
                                "name": "nom",
                                "value": "Dupont",
                                "confidence": 0.92,
                            },
                        ],
                    },
                ],
            },
            {
                "id": "doc-2",
                "name": "Justificatif.pdf",
                "pages": [
                    {
                        "id": "page-2",
                        "page_number": 2,
                        "content": "Facture d'électricité. Adresse: 123 rue de Paris.",
                        "screenshot_key": "screens/page-2.png",
                        "predictions": [
                            {
                                "kind": "label",
                                "name": "Facture",
                                "value": "Facture",
                                "confidence": 0.88,
                            },
                            {
                                "kind": "entity",
                                "name": "adresse",
                                "value": "123 rue de Paris",
                                "confidence": 0.85,
                            },
                        ],
                    },
                ],
            },
        ],
    }


# --- AgentTools tests ---


async def test_tools_search_documents() -> None:
    searcher = FakeSearcher([hit(excerpt="Nom: Dupont. Prénom: Jean.")])
    result = await AgentTools(_make_dossier(), searcher=searcher).search_documents("Dupont")

    assert searcher.queries == ["Dupont"]
    assert "page-1" not in result  # Should show page number, not ID
    assert "Page 1 (CNI.pdf)" in result
    assert "Dupont" in result and "[score: 0.50]" in result


async def test_search_documents_numbers_the_page_found_and_records_it_as_a_source() -> None:
    tools = AgentTools(_make_dossier(), searcher=FakeSearcher([hit()]))
    result = await tools.search_documents("Dupont")

    assert "[1] 📄 Page 1" in result
    source = tools.consulted_sources()[0]
    assert source.page_ids == ["page-1"] and source.number == 1 and "Dupont" in source.excerpt


async def test_several_passages_of_one_page_share_one_number_and_one_result() -> None:
    hits = [hit(excerpt="Premier passage", score=0.9), hit(excerpt="Second passage", score=0.4), hit("page-2", 2)]
    tools = AgentTools(_make_dossier(), searcher=FakeSearcher(hits))

    result = await tools.search_documents("x")

    assert result.startswith("2 résultat(s) trouvé(s)")
    assert "Premier passage […] Second passage" in result
    assert [s.page_ids for s in tools.consulted_sources()] == [["page-1"], ["page-2"]]


async def test_search_documents_without_result() -> None:
    assert "Aucun résultat" in await AgentTools(_make_dossier(), searcher=FakeSearcher([])).search_documents("zzz")


async def test_search_documents_tells_the_model_when_the_dossier_is_not_indexed() -> None:
    tools = AgentTools(_make_dossier(), searcher=FakeSearcher(NotIndexedError("non indexé")))
    result = await tools.search_documents("Dupont")
    assert "pas encore indexé" in result and "read_page" in result
    assert tools.consulted_sources() == []


async def test_search_documents_survives_an_unavailable_index() -> None:
    tools = AgentTools(_make_dossier(), searcher=FakeSearcher(RuntimeError("qdrant injoignable")))
    result = await tools.search_documents("Dupont")
    assert "indisponible" in result and "qdrant" not in result  # le détail technique reste dans les journaux


async def test_search_documents_is_a_tool_the_model_can_call() -> None:
    tools = AgentTools(_make_dossier(), searcher=FakeSearcher([hit()]))
    assert "Dupont" in await tools.dispatch_tool("search_documents", {"query": "Dupont"})


def test_tools_read_page() -> None:
    tools = AgentTools(_make_dossier())
    result = tools.read_page(1)
    assert "Page 1" in result
    assert "Carte nationale" in result


async def test_tools_give_the_source_of_a_document_in_context() -> None:
    dossier = _make_dossier()
    dossier["documents"][0]["source"] = {"name": "Guichet", "description": "Remis en main propre"}
    tools = AgentTools(dossier, searcher=FakeSearcher([hit(name="CNI.pdf — source : Guichet")]))

    page = tools.read_page(1)
    assert "source : Guichet" in page
    assert "Source du document : Guichet — Remis en main propre" in page
    assert "source : Guichet" in await tools.search_documents("Dupont")


def test_tools_without_source_keep_the_same_output() -> None:
    page = AgentTools(_make_dossier()).read_page(1)
    assert "Source du document" not in page
    assert "source :" not in page


def test_tools_read_page_not_found() -> None:
    tools = AgentTools(_make_dossier())
    result = tools.read_page(999)
    assert "introuvable" in result


def test_tools_view_classifications() -> None:
    tools = AgentTools(_make_dossier())
    result = tools.view_classifications()
    assert "CNI" in result
    assert "Facture" in result
    assert "Page 1" in result
    assert "Page 2" in result


def test_tools_view_entities() -> None:
    tools = AgentTools(_make_dossier())
    result = tools.view_entities()
    assert "nom" in result
    assert "Dupont" in result
    assert "adresse" in result
    assert "123 rue de Paris" in result


def test_tools_view_classifications_empty() -> None:
    dossier = _make_dossier()
    for doc in dossier["documents"]:
        for page in doc["pages"]:
            page["predictions"] = []
    tools = AgentTools(dossier)
    result = tools.view_classifications()
    assert "Aucune" in result


async def test_tools_dispatch() -> None:
    tools = AgentTools(_make_dossier())
    result = await tools.dispatch_tool("view_entities", {})
    assert "nom" in result


async def test_tools_dispatch_unknown() -> None:
    tools = AgentTools(_make_dossier())
    result = await tools.dispatch_tool("unknown_tool", {})
    assert "inconnu" in result


def test_tools_tool_definitions() -> None:
    tools = AgentTools(_make_dossier())
    defs = tools.tool_definitions()
    names = [d["function"]["name"] for d in defs]
    assert "search_documents" in names
    assert "read_page" in names
    assert "view_classifications" in names
    assert "view_entities" in names


# --- Passage de relais vers l'assistant ---


async def test_tools_suggest_assistant_memorizes_question() -> None:
    tools = AgentTools(_make_dossier())
    assert tools.assistant_question() is None
    result = await tools.dispatch_tool("suggest_assistant", {"question": " Crée une analyse CNI "})
    assert "assistant" in result
    assert tools.assistant_question() == "Crée une analyse CNI"


async def test_the_passages_found_keep_where_they_are_in_the_page() -> None:
    first = SearchHit("page-1", 1, "doc-1", "CNI.pdf", 0.5, "Nom: Dupont", 28, 39)
    second = SearchHit("page-1", 1, "doc-1", "CNI.pdf", 0.4, "Prénom: Jean", 41, 53)
    tools = AgentTools(_make_dossier(), searcher=FakeSearcher([first, second]))

    await tools.search_documents("identité")
    await tools.search_documents("identité")  # la même page trouvée deux fois : une source, sans doublon

    (source,) = tools.consulted_sources()
    assert source.char_ranges == [(28, 39), (41, 53)]


# --- Ce que le modèle sait du dossier ---


def _entity(value: str, **extra) -> dict:
    return {"kind": "entity", "name": "nom", "value": value, "confidence": 0.9, **extra}


def test_view_entities_keeps_every_value_with_its_own_pages() -> None:
    dossier = _make_dossier()
    dossier["documents"][0]["pages"][0]["predictions"] = [_entity("Dupont")]
    dossier["documents"][1]["pages"][0]["predictions"] = [_entity("Durand", in_scope=False)]

    result = AgentTools(dossier).view_entities()

    dupont = next(line for line in result.splitlines() if "Dupont" in line)
    durand = next(line for line in result.splitlines() if "Durand" in line)
    assert "CNI.pdf p.1" in dupont and "p.2" not in dupont and "hors de" not in dupont
    assert "Justificatif.pdf p.2" in durand and "hors de l'endroit demandé" in durand


def test_view_entities_follows_the_instructor() -> None:
    corrected = [{"status": "corrigé", "corrected_value": "Dupond", "created_at": "2"}]
    rejected = [{"status": "rejeté", "corrected_value": None, "created_at": "1"}]
    dossier = _make_dossier()
    dossier["documents"][0]["pages"][0]["predictions"] = [_entity("Dupont", validations=corrected)]
    dossier["documents"][1]["pages"][0]["predictions"] = [_entity("Durand", validations=rejected)]

    result = AgentTools(dossier).view_entities()

    assert "Dupond" in result and "Dupont" not in result and "Durand" not in result


def test_the_documents_overview_says_which_text_is_missing() -> None:
    dossier = _make_dossier()
    dossier["documents"][0]["text_extraction_status"] = "terminé"
    dossier["documents"][1].update(text_extraction_status="en_cours", pages=[])

    assert AgentTools(dossier).documents_overview().splitlines() == [
        "- CNI.pdf : 1 page(s), texte disponible",
        "- Justificatif.pdf : 0 page(s), extraction du texte en cours",
    ]


# --- Un numéro de page n'a de sens que dans son fichier (#727) ---


def _two_files(second_name: str = "cni.pdf", first_name: str = "contrat.pdf") -> dict:
    def document(document_id: str, name: str, count: int) -> dict:
        pages = [
            {"id": f"{document_id}-{n}", "page_number": n, "content": f"texte {document_id} {n}", "predictions": []}
            for n in range(1, count + 1)
        ]
        return {"id": document_id, "name": name, "pages": pages}

    return {"id": "d", "documents": [document("a", first_name, 3), document("b", second_name, 2)]}


def test_every_page_of_every_file_can_be_read() -> None:
    tools = AgentTools(_two_files())
    assert "texte a 1" in tools.read_page(1, "contrat.pdf")
    assert "texte b 1" in tools.read_page(1, "CNI.pdf")
    assert "texte a 3" in tools.read_page(3)  # un seul fichier a une page 3


def test_a_shared_page_number_is_never_picked_at_random() -> None:
    tools = AgentTools(_two_files())
    answer = tools.read_page(1)
    assert "« contrat.pdf »" in answer and "« cni.pdf »" in answer and "texte" not in answer
    assert tools.consulted_sources() == []


def test_an_unknown_file_lists_the_known_ones() -> None:
    answer = AgentTools(_two_files()).read_page(1, "bail.pdf")
    assert "introuvable" in answer and "contrat.pdf, cni.pdf" in answer


def test_two_files_of_the_same_name_stay_apart() -> None:
    tools = AgentTools(_two_files(second_name="scan.pdf", first_name="scan.pdf"))
    assert tools.documents_with_page(1) == ["scan.pdf", "scan.pdf (2)"]
    assert "texte b 1" in tools.read_page(1, "scan.pdf (2)")
    # Le nom seul désigne les deux : on ne choisit pas.
    assert "texte" not in tools.read_page(1, "scan.pdf")
    assert "scan.pdf (2)" in tools.documents_overview()


async def test_the_dispatched_tool_takes_the_file() -> None:
    assert "texte a 2" in await AgentTools(_two_files()).dispatch_tool(
        "read_page", {"page_number": 2, "document": "contrat.pdf"}
    )


async def test_a_page_named_without_its_file_is_read_in_each_file_that_has_it() -> None:
    evidence = await research(AgentTools(_two_files(), searcher=FakeSearcher([])), ["x"], [1, 2])

    assert evidence.pages_read == 3
    assert "texte a 1" in evidence.text and "texte b 1" in evidence.text and "texte a 2" in evidence.text
    assert "Non lues faute de place : page 2 de « cni.pdf »" in evidence.text


def test_values_and_labels_added_by_hand_are_listed_unless_withdrawn() -> None:
    def element(kind: str, value: dict, name: str, status: str | None = None) -> dict:
        retained = {"value": value, "validation_status": status, "prediction_id": None}
        return {
            "kind": kind,
            "definition_name": name,
            "document_id": "doc-1",
            "first_page_number": 1,
            "latest_model_version": None,
            "retained_version": retained,
        }

    proposer = AnalysisProposer(dossier_id="d", user_id="u", model=None, source_message_id=None)
    proposer._analysis = {
        "elements": [
            element("entity", {"value": "800"}, "loyer"),
            element("entity", {"value": "900"}, "caution", "rejeté"),
            element("classification", {"label": "Avenant"}, "Avenant"),
        ]
    }
    tools = AgentTools(_make_dossier(), analysis=proposer)

    entities = tools.view_entities()
    assert "loyer: 800 (CNI.pdf p.1, ajoutée à la main)" in entities and "900" not in entities
    assert "CNI.pdf p.1: Avenant (ajouté à la main)" in tools.view_classifications()


def test_view_entities_gives_each_object_with_its_own_values() -> None:
    def predicted(name: str, value: str, number: int) -> dict:
        return {"kind": "entity", "name": name, "value": value, "group_name": "Infraction", "group_object": number}

    def item(number: int, date: str, missing: list[str]) -> dict:
        values = [
            {"field": "date", "value": date, "page": 1, "review": False},
            {"field": "lieu", "value": "Villefictive", "page": 1, "review": number == 2},
        ]
        return {"document_id": "d1", "group": "Infraction", "number": number, "values": values, "missing": missing}

    page = {
        "id": "p1",
        "page_number": 1,
        "content": "",
        "predictions": [
            predicted("lieu", "Villefictive", 1),
            predicted("lieu", "Villefictive", 2),
            {"kind": "entity", "name": "avocat", "value": "Me Exemple"},
        ],
    }
    dossier = {
        "documents": [{"id": "d1", "name": "requete.pdf", "pages": [page]}],
        "objects": [item(1, "02/02", ["points"]), item(2, "14/03", [])],
    }

    result = AgentTools(dossier).view_entities()

    # Le même lieu apparaît dans chaque objet, et pas une troisième fois dans la liste à plat.
    assert result.count("lieu: Villefictive") == 2
    assert "avocat: Me Exemple" in result
    assert "Infraction 1 :\n    date: 02/02 (p.1)" in result
    assert "Infraction 2 :\n    date: 14/03 (p.1)\n    lieu: Villefictive (p.1, à revoir)" in result
    assert "absents : points" in result
