"""Tests de l'extraction par agent RAG : recherche de passages, agent, tâche et empreinte."""

import pytest
from test_tasks import _stub_extraction, _UnitBackend

from app import entity_agent, fingerprint, nature, rag
from app.config import settings
from app.llm import EntityValue, ExtractionResult, Passage
from app.tasks import extraction as extraction_mod
from app.tasks.extraction import extract_dossier_entities

DEFS = [
    {"id": "entity-nom", "name": "nom", "definition": "Nom de famille", "type": "texte"},
    {"id": "entity-ok", "name": "complet", "definition": "Dossier complet ?", "type": "booléen"},
    {"id": "entity-vide", "name": "ville", "definition": "  ", "type": "texte"},
]
PAGES = [{"page_number": 1, "content": "Nom: Dupont"}, {"page_number": 2, "content": "Adresse"}]


# --- Requête, découpage, recherche ---


def test_the_query_is_the_definition_or_else_the_name_and_type() -> None:
    assert rag.entity_query(DEFS[0]) == "nom (texte) : Nom de famille"
    assert rag.entity_query(DEFS[2]) == "ville (texte)"
    assert rag.entity_query({"name": "x"}) == "x (texte)"


def test_chunks_keep_their_exact_offsets_in_the_page() -> None:
    text = "Premier paragraphe sur Dupont.\n\nSecond paragraphe sur Paris. " * 5
    chunks = rag.chunk_page(3, text, size=80, overlap=20)
    assert len(chunks) > 1
    assert all(c.page_number == 3 and text[c.char_start : c.char_end] == c.text for c in chunks)
    assert chunks[0].char_start == 0 and chunks[-1].char_end == len(text)
    assert rag.chunk_page(1, "   ", 80, 10) == []


def test_lexical_search_returns_the_closest_passages_in_document_order(monkeypatch) -> None:
    monkeypatch.setattr(settings, "RAG_CHUNK_SIZE", 40)
    monkeypatch.setattr(settings, "RAG_CHUNK_OVERLAP", 0)
    pages = [
        {"page_number": 1, "content": "Introduction générale du dossier."},
        {"page_number": 2, "content": "Le requérant habite à Marseille."},
        {"page_number": 3, "content": "Date de naissance du requérant : 1990."},
    ]
    index = rag.PageIndex.build(pages)
    hits = index.search("naissance du requérant", top_k=1)
    assert [h.page_number for h in hits] == [3]
    assert index.search("zzz") == []
    assert index.search("   ") == []


def test_dense_search_uses_the_embeddings_and_falls_back_to_words_when_they_fail(monkeypatch) -> None:
    monkeypatch.setattr(settings, "RAG_EMBEDDING_MODEL", "embed")
    vectors = {"Nom: Dupont": [1.0, 0.0], "Adresse": [0.0, 1.0], "adresse postale": [0.0, 1.0]}
    monkeypatch.setattr(rag, "_embed", lambda texts: [vectors[t] for t in texts])
    index = rag.PageIndex.build(PAGES)
    assert [h.page_number for h in index.search("adresse postale", top_k=1)] == [2]

    def broken(texts):
        raise RuntimeError("hub indisponible")

    monkeypatch.setattr(rag, "_embed", broken)
    assert [h.page_number for h in rag.PageIndex.build(PAGES).search("Adresse", top_k=1)] == [2]


# --- Agent ---


class _Message:
    def __init__(self, tool_calls=None) -> None:
        self.tool_calls = tool_calls

    def model_dump(self, **kwargs) -> dict:
        return {"role": "assistant", "tool_calls": [c.dump() for c in self.tool_calls or []]}


class _Call:
    id = "call-1"

    def __init__(self, query: str) -> None:
        self.function = type("F", (), {"arguments": f'{{"requete": "{query}"}}'})()

    def dump(self) -> dict:
        return {"id": self.id, "type": "function", "function": {"name": "rechercher_passages"}}


class _FakeOpenAI:
    """Premier tour : l'agent demande une recherche ; second tour : il s'arrête ; puis réponse structurée."""

    def __init__(self, result: ExtractionResult) -> None:
        self.turns = [_Message([_Call("adresse")]), _Message()]
        self.sent: list[list[dict]] = []
        self.result = result
        self.chat = type("C", (), {"completions": self})()
        self.beta = type("B", (), {"chat": type("BC", (), {"completions": self})()})()

    def create(self, **kwargs):
        self.sent.append(list(kwargs["messages"]))
        return type("R", (), {"choices": [type("Ch", (), {"message": self.turns.pop(0)})()]})()

    def parse(self, **kwargs):
        self.sent.append(list(kwargs["messages"]))
        message = type("M", (), {"parsed": self.result})()
        return type("R", (), {"choices": [type("Ch", (), {"message": message})()]})()


def test_the_agent_starts_from_the_passages_close_to_the_definitions_and_can_search_again(monkeypatch) -> None:
    result = ExtractionResult(entities=[EntityValue(entity_name="nom", value="Dupont", confidence=0.9)])
    fake = _FakeOpenAI(result)
    monkeypatch.setattr(entity_agent.llm, "_client", lambda: fake)
    index = rag.PageIndex.build(PAGES)

    assert entity_agent.extract(index, [DEFS[0]], "prompt") is result

    first_user = fake.sent[0][1]["content"]
    assert "[Page 1]" in first_user and "Dupont" in first_user and "Adresse" not in first_user
    # La recherche demandée par l'agent est exécutée et sa réponse lui est renvoyée.
    tool_reply = next(m for m in fake.sent[-1] if m.get("role") == "tool")
    assert "[Page 2]" in tool_reply["content"]


def test_a_document_without_any_close_passage_costs_no_llm_call(monkeypatch) -> None:
    def boom():
        raise AssertionError("aucun appel LLM attendu")

    monkeypatch.setattr(entity_agent.llm, "_client", boom)
    index = rag.PageIndex.build([{"page_number": 1, "content": "   "}])
    assert entity_agent.extract(index, [DEFS[0]], "p").entities == []


# --- Tâche ---


@pytest.fixture
def agent_calls(monkeypatch: pytest.MonkeyPatch) -> list[dict]:
    """Active le RAG avec un agent simulé ; renvoie ses appels (noms des définitions, passages de départ)."""
    monkeypatch.setattr(settings, "RAG_ENABLED", True)
    calls: list[dict] = []

    def extract(index, entity_definitions, prompt, source=None, log=None):
        calls.append({"names": [e["name"] for e in entity_definitions], "pages": len(index.passages)})
        return ExtractionResult(
            entities=[
                EntityValue(
                    entity_name="nom",
                    value="Dupont",
                    confidence=0.95,
                    page_numbers=[1],
                    passages=[Passage(page_number=1, text="Nom: Dupont")],
                ),
                EntityValue(entity_name="inconnue", value="x", confidence=0.9, page_numbers=[1]),
            ]
        )

    monkeypatch.setattr(extraction_mod.entity_agent, "extract", extract)
    monkeypatch.setattr(
        extraction_mod.api_client,
        "get_analyse_definitions",
        lambda client, analyse_id: {
            "extraction": {
                "prompt": "p",
                "entities": [
                    {"id": "entity-nom", "name": "nom", "definition": "Nom", "type": "texte", "nature": "entité"},
                    {
                        "id": "entity-resume",
                        "name": "resume",
                        "definition": "Résumé",
                        "type": "texte",
                        "nature": "sémantique",
                    },
                ],
            }
        },
    )
    return calls


def test_rag_entities_are_deposited_with_the_rag_source_and_their_passage(monkeypatch, agent_calls) -> None:
    backend = _UnitBackend()
    backend.install(monkeypatch)
    _stub_extraction(monkeypatch, name="resume")

    extract_dossier_entities.run("dossier-1")

    rag_predictions = [p for p in backend.predictions if p["source"] == "rag"]
    assert len(rag_predictions) == 1  # « inconnue » n'est pas une définition
    prediction = rag_predictions[0]
    assert (prediction["kind"], prediction["name"], prediction["value"]) == ("entity", "nom", "Dupont")
    assert prediction["entity_definition_id"] == "entity-nom"
    assert prediction["page_ids"] == ["page-1"]
    assert prediction["passages"] == [
        {"document_page_id": "page-1", "text": "Nom: Dupont", "char_start": 27, "char_end": 38}
    ]
    assert {p["source"] for p in backend.predictions if p["source"] != "rag"} == {"textual"}


def test_the_rag_runs_in_its_own_unit_per_document_and_only_gets_named_entities(monkeypatch, agent_calls) -> None:
    backend = _UnitBackend()
    backend.install(monkeypatch)
    _stub_extraction(monkeypatch, name="resume")

    extract_dossier_entities.run("dossier-1")

    units = [u for u in backend.declared if u["description"].get("source") == "rag"]
    assert [u["description"]["document_id"] for u in units] == ["doc-1"]
    assert agent_calls == [{"names": ["nom"], "pages": 2}]


def test_a_failing_agent_never_fails_the_llm_extraction(monkeypatch, agent_calls) -> None:
    backend = _UnitBackend()
    backend.install(monkeypatch)
    _stub_extraction(monkeypatch, name="resume")

    def broken(*args, **kwargs):
        raise RuntimeError("agent indisponible")

    monkeypatch.setattr(extraction_mod.entity_agent, "extract", broken)

    extract_dossier_entities.run("dossier-1")  # ne lève pas

    assert {p["source"] for p in backend.predictions} == {"textual"}
    assert ("unit-2", "échec") in backend.completed


def test_nothing_rag_happens_when_disabled(monkeypatch) -> None:
    backend = _UnitBackend()
    backend.install(monkeypatch)
    _stub_extraction(monkeypatch)

    extract_dossier_entities.run("dossier-1")

    assert all(u["description"].get("source") != "rag" for u in backend.declared)
    assert {p["source"] for p in backend.predictions} == {"textual"}


def test_a_reused_rag_unit_is_not_computed(monkeypatch, agent_calls) -> None:
    first = _UnitBackend()
    first.install(monkeypatch)
    _stub_extraction(monkeypatch)
    extract_dossier_entities.run("dossier-1")
    fingerprints = [u["input_fingerprint"] for u in first.declared]
    agent_calls.clear()

    again = _UnitBackend()
    again.reuse = {fp: [] for fp in fingerprints}
    again.install(monkeypatch)
    extract_dossier_entities.run("dossier-1")

    assert agent_calls == []
    assert again.predictions == []


def test_the_llm_takes_over_entities_when_rag_is_disabled_or_cannot_extract_them() -> None:
    entity = {"name": "nom", "type": "texte", "nature": "entité"}
    boolean = {"name": "ok", "type": "booléen", "nature": "entité"}
    semantic = {"name": "resume", "type": "texte", "nature": "sémantique"}
    assert nature.semantic([entity, boolean, semantic], rag_enabled=True) == [boolean, semantic]
    assert nature.semantic([entity, boolean, semantic], rag_enabled=False) == [entity, boolean, semantic]
    assert nature.supported([entity, boolean, semantic]) == [entity]


# --- Empreinte ---


def test_rag_fingerprint_depends_on_text_definitions_prompt_model_and_search_settings(monkeypatch) -> None:
    base = fingerprint.rag_extraction_fingerprint(PAGES, DEFS, "p")
    assert base == fingerprint.rag_extraction_fingerprint([dict(p) for p in PAGES], [dict(d) for d in DEFS], "p")
    variants = {
        fingerprint.rag_extraction_fingerprint([{**PAGES[0], "content": "Nom: Durand"}, PAGES[1]], DEFS, "p"),
        fingerprint.rag_extraction_fingerprint(PAGES, DEFS[:1], "p"),
        fingerprint.rag_extraction_fingerprint(PAGES, DEFS, "autre"),
    }
    assert base not in variants and len(variants) == 3
    for key, value in [("RAG_EMBEDDING_MODEL", "autre"), ("RAG_TOP_K", 9), ("LLM_MODEL", "autre")]:
        with monkeypatch.context() as patch:
            patch.setattr(fingerprint.settings, key, value)
            assert fingerprint.rag_extraction_fingerprint(PAGES, DEFS, "p") != base


def test_rag_and_llm_fingerprints_never_collide() -> None:
    assert fingerprint.rag_extraction_fingerprint(PAGES, DEFS, "p") != fingerprint.extraction_fingerprint(
        PAGES, DEFS, "p"
    )


def test_the_agent_logs_what_it_searches_at_info_and_debug(monkeypatch) -> None:
    result = ExtractionResult(entities=[EntityValue(entity_name="nom", value="Dupont", confidence=0.9)])
    fake = _FakeOpenAI(result)
    monkeypatch.setattr(entity_agent.llm, "_client", lambda: fake)
    lines: list[tuple[str, str]] = []

    entity_agent.extract(
        rag.PageIndex.build(PAGES), [DEFS[0]], "p", log=lambda level, message: lines.append((level, message))
    )

    info = [m for level, m in lines if level == "info"]
    debug = [m for level, m in lines if level == "debug"]
    assert any(m.startswith("Recherche initiale (lexical)") for m in info)
    assert any("Tour 1 : l'agent lance 1 recherche(s)" in m for m in info)
    assert any("Réponse de l'agent : 1 entité(s)" in m for m in info)
    assert any("recherche « adresse »" in m for m in debug)  # la requête de l'agent n'est qu'en debug
    assert not any("adresse" in m for m in info)


def test_the_task_sends_the_agent_logs_to_the_backend_journal(monkeypatch, agent_calls) -> None:
    backend = _UnitBackend()
    backend.install(monkeypatch)
    _stub_extraction(monkeypatch, name="resume")
    journal: list[tuple[str, str]] = []
    monkeypatch.setattr(
        extraction_mod.api_client,
        "journal",
        lambda client, step_id, message, level="info": journal.append((level, message)),
    )
    monkeypatch.setattr(
        extraction_mod.entity_agent,
        "extract",
        lambda index, defs, prompt, source=None, log=None: (log("debug", "d"), ExtractionResult())[1],
    )

    extract_dossier_entities.run("dossier-1")

    assert ("debug", "Document doc-1 (recherche) : d") in journal
    assert any(level == "info" and "passage(s) sur 2 page(s), recherche lexical" in m for level, m in journal)
    assert any("0 entité(s) déposée(s)" in m for _, m in journal)


def test_the_journal_tells_the_progression_group_by_group_and_document_by_document(monkeypatch, agent_calls) -> None:
    backend = _UnitBackend()
    backend.install(monkeypatch)
    _stub_extraction(monkeypatch, name="resume")
    journal: list[str] = []
    monkeypatch.setattr(
        extraction_mod.api_client, "journal", lambda client, step_id, message, level="info": journal.append(message)
    )

    extract_dossier_entities.run("dossier-1")

    progress = [m for m in journal if m.startswith("Progression")]
    assert progress[0] == "Progression : groupe de définitions 1/1 (nom, resume)"
    assert progress[1].startswith("Progression : recherche dans le document 1/1 (doc-1, 2 page(s))")
