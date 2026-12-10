"""Tests de l'extraction par agent RAG : recherche de passages, agent, tâche et empreinte."""

import pytest
from test_tasks import _stub_extraction, _UnitBackend

from app import api_client, entity_agent, fingerprint, nature, rag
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
AGENT_PAGES = [
    {"id": "p1", "page_number": 1, "content": "Nom: Dupont"},
    {"id": "p2", "page_number": 2, "content": "Adresse"},
]


# --- Requête et index du dossier ---


def test_the_query_is_the_definition_or_else_the_name_and_type() -> None:
    assert rag.entity_query(DEFS[0]) == "nom (texte) : Nom de famille"
    assert rag.entity_query(DEFS[2]) == "ville (texte)"
    assert rag.entity_query({"name": "x"}) == "x (texte)"


def fake_index(monkeypatch, hits: list[dict], seen: list[dict] | None = None) -> None:
    """L'index de recherche du dossier, simulé : renvoie `hits` (positions) et note les requêtes reçues."""

    def search(client, dossier_id, query, page_ids, top_k):
        if seen is not None:
            seen.append({"dossier_id": dossier_id, "query": query, "page_ids": page_ids, "top_k": top_k})
        return hits

    monkeypatch.setattr(api_client, "search_passages", search)


VIEW = [
    {"id": "page-1", "page_number": 1, "content": "Nom: Dupont\nPrénom: Jean"},
    {"id": "page-2", "page_number": 2, "content": "Adresse: 123 rue de Paris"},
]


def test_the_index_returns_positions_and_the_text_is_read_in_the_view(monkeypatch) -> None:
    seen: list[dict] = []
    fake_index(
        monkeypatch,
        [
            {"page_id": "page-2", "char_start": 0, "char_end": 7, "score": 0.5},
            {"page_id": "page-1", "char_start": 0, "char_end": 11, "score": 0.9},
            {"page_id": "autre-page", "char_start": 0, "char_end": 5, "score": 0.1},
        ],
        seen,
    )
    index = rag.DossierIndex(None, "dossier-1", VIEW)

    found = index.search("nom (texte)", top_k=2)

    # Dans l'ordre du document, texte lu dans la vue ; une page hors de la vue est écartée.
    assert [(p.page_number, p.char_start, p.char_end, p.text) for p in found] == [
        (1, 0, 11, "Nom: Dupont"),
        (2, 0, 7, "Adresse"),
    ]
    # La recherche est limitée aux pages de la vue (la portée de l'entité).
    assert seen == [{"dossier_id": "dossier-1", "query": "nom (texte)", "page_ids": ["page-1", "page-2"], "top_k": 2}]
    assert index.page_count == 2


def test_a_passage_masked_by_the_zones_is_dropped(monkeypatch) -> None:
    # Hors des zones, le texte de la vue est remplacé par des espaces (même longueur).
    masked = [{"id": "page-1", "page_number": 1, "content": "           \nPrénom: Jean"}]
    fake_index(
        monkeypatch,
        [
            {"page_id": "page-1", "char_start": 0, "char_end": 11, "score": 0.9},
            {"page_id": "page-1", "char_start": 12, "char_end": 24, "score": 0.8},
        ],
    )
    found = rag.DossierIndex(None, "d", masked).search("prénom")
    assert [p.text for p in found] == ["Prénom: Jean"]


def test_blank_query_or_empty_view_never_calls_the_index(monkeypatch) -> None:
    def boom(*args):
        raise AssertionError("aucun appel attendu")

    monkeypatch.setattr(api_client, "search_passages", boom)
    assert rag.DossierIndex(None, "d", VIEW).search("   ") == []
    assert rag.DossierIndex(None, "d", []).search("nom") == []


def lexical_index(monkeypatch, pages: list[dict]) -> rag.DossierIndex:
    """Un index où chaque page est un passage, classé par mots communs avec la requête (les tests de l'agent)."""

    def search(client, dossier_id, query, page_ids, top_k):
        wanted = set(query.lower().split())
        scored = [(len(wanted & set(p["content"].lower().replace(":", " ").split())), p) for p in pages]
        return [
            {"page_id": p["id"], "char_start": 0, "char_end": len(p["content"]), "score": float(score)}
            for score, p in sorted(scored, key=lambda item: -item[0])[:top_k]
            if score > 0
        ]

    monkeypatch.setattr(api_client, "search_passages", search)
    return rag.DossierIndex(None, "d", pages)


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
    index = lexical_index(monkeypatch, AGENT_PAGES)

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
    index = lexical_index(monkeypatch, [{"id": "p1", "page_number": 1, "content": "   "}])
    assert entity_agent.extract(index, [DEFS[0]], "p").entities == []


# --- Tâche ---


def index_state(monkeypatch, **state) -> None:
    """L'état de l'index de recherche du dossier, tel que le backend le rend (prêt par défaut)."""
    body = {"available": True, "ready": True, "pending_pages": 0, "fingerprint": "idx"} | state
    monkeypatch.setattr(extraction_mod.api_client, "get_search_readiness", lambda client, dossier_id: body)


@pytest.fixture
def agent_calls(monkeypatch: pytest.MonkeyPatch) -> list[dict]:
    """Active le RAG avec un agent simulé ; renvoie ses appels (noms des définitions, passages de départ)."""
    monkeypatch.setattr(settings, "RAG_ENABLED", True)
    calls: list[dict] = []

    def extract(index, entity_definitions, prompt, source=None, log=None):
        calls.append({"names": [e["name"] for e in entity_definitions], "pages": index.page_count})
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
    index_state(monkeypatch)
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
    assert fingerprint.rag_extraction_fingerprint(PAGES, DEFS, "p", index_fingerprint="autre-index") != base
    for key, value in [("RAG_TOP_K", 9), ("LLM_MODEL", "autre")]:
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
        lexical_index(monkeypatch, AGENT_PAGES),
        [DEFS[0]],
        "p",
        log=lambda level, message: lines.append((level, message)),
    )

    info = [m for level, m in lines if level == "info"]
    debug = [m for level, m in lines if level == "debug"]
    assert any(m.startswith("Recherche initiale (hybride, 2 page(s) dans la portée)") for m in info)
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
    assert any(
        level == "info" and "Recherche hybride dans l'index du dossier, 2 page(s) dans la portée" in m
        for level, m in journal
    )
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


def test_the_index_fingerprint_reaches_the_unit_fingerprint(monkeypatch, agent_calls) -> None:
    backend = _UnitBackend()
    backend.install(monkeypatch)
    _stub_extraction(monkeypatch, name="resume")
    extract_dossier_entities.run("dossier-1")
    unit = next(u for u in backend.declared if u["description"].get("source") == "rag")
    pages = [
        {"page_number": 1, "content": "Carte Nationale d'Identité\nNom: Dupont\nPrénom: Jean"},
        {"page_number": 2, "content": "Adresse: 123 rue de Paris"},
    ]
    defs = [{"id": "entity-nom", "name": "nom", "definition": "Nom", "type": "texte", "nature": "entité"}]
    assert unit["input_fingerprint"] == fingerprint.rag_extraction_fingerprint(pages, defs, "p", None, "idx")


def test_without_an_index_the_llm_takes_over_the_named_entities(monkeypatch, agent_calls) -> None:
    index_state(monkeypatch, available=False, ready=True)
    backend = _UnitBackend()
    backend.install(monkeypatch)
    journal: list[tuple[str, str]] = []
    monkeypatch.setattr(
        extraction_mod.api_client,
        "journal",
        lambda client, step_id, message, level="info": journal.append((level, message)),
    )
    sent: list[list[str]] = []

    def extract(**kwargs):
        sent.append([e["name"] for e in kwargs["entity_definitions"]])
        return ExtractionResult(entities=[])

    monkeypatch.setattr(extraction_mod.llm, "extract_entities_batch", extract)

    extract_dossier_entities.run("dossier-1")

    assert agent_calls == []  # l'agent ne tourne pas
    assert sent == [["nom", "resume"]]  # le LLM extrait aussi l'entité nommée
    assert any(level == "warning" and "Pas d'index de recherche" in m for level, m in journal)


def test_an_unreachable_index_state_falls_back_to_the_llm(monkeypatch, agent_calls) -> None:
    def broken(client, dossier_id):
        raise RuntimeError("backend injoignable")

    monkeypatch.setattr(extraction_mod.api_client, "get_search_readiness", broken)
    backend = _UnitBackend()
    backend.install(monkeypatch)
    _stub_extraction(monkeypatch, name="resume")

    extract_dossier_entities.run("dossier-1")  # ne lève pas

    assert agent_calls == []
    assert {p["source"] for p in backend.predictions} == {"textual"}


def test_the_task_waits_for_the_index_then_gives_up_after_the_limit(monkeypatch, agent_calls) -> None:
    index_state(monkeypatch, ready=False, pending_pages=2)
    backend = _UnitBackend()
    backend.install(monkeypatch)
    _stub_extraction(monkeypatch, name="resume")
    retries = []

    class Retry(Exception):
        pass

    def retry(**kwargs):
        retries.append(kwargs)
        return Retry()

    monkeypatch.setattr(extract_dossier_entities, "retry", retry)
    with pytest.raises(Retry):
        extract_dossier_entities.run("dossier-1")
    assert retries == [{"countdown": 5, "max_retries": None}]
    assert backend.declared == []  # rien n'est calculé en attendant

    # Au bout des relances autorisées, on extrait sans l'index : l'IA prend les entités nommées.
    monkeypatch.setattr(extraction_mod.settings, "RAG_INDEX_MAX_WAIT_RETRIES", 0)
    extract_dossier_entities.run("dossier-1")
    assert agent_calls == []
    assert {p["source"] for p in backend.predictions} == {"textual"}


def test_nothing_waits_for_the_index_without_named_entities(monkeypatch, agent_calls) -> None:
    def boom(client, dossier_id):
        raise AssertionError("l'index n'est pas consulté")

    monkeypatch.setattr(extraction_mod.api_client, "get_search_readiness", boom)
    monkeypatch.setattr(
        extraction_mod.api_client,
        "get_analyse_definitions",
        lambda client, analyse_id: {
            "extraction": {
                "prompt": "p",
                "entities": [
                    {"id": "e", "name": "resume", "definition": "R", "type": "texte", "nature": "sémantique"},
                    {"id": "b", "name": "ok", "definition": "B", "type": "booléen", "nature": "entité"},
                ],
            }
        },
    )
    backend = _UnitBackend()
    backend.install(monkeypatch)
    _stub_extraction(monkeypatch, name="resume")
    extract_dossier_entities.run("dossier-1")
    assert agent_calls == []
