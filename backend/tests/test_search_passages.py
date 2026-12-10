"""L'index de recherche lu par le worker d'extraction : état (`readiness`) et passages proches (`search_passages`)."""

import uuid
from types import SimpleNamespace

import pytest
from qdrant_client import QdrantClient

from app.services.search import embeddings, indexer, passages
from app.services.search import qdrant_store as store

pytestmark = pytest.mark.anyio

DOSSIER = uuid.uuid4()
SETTINGS = {
    "strategy": "classique",
    "chunk_model": None,
    "size": 60,
    "overlap": 10,
    "window": 0,
    "embedding_model": "bge",
}
VOCAB = ["loyer", "charges", "salaire", "adresse"]
PAGES = {
    "p1": "Le loyer est de 800 euros.",
    "p2": "Adresse : 3 rue des Lilas.",
    "p3": "Le salaire est versé en fin de mois.",
}


def fake_dense(texts, model):
    return [[float(text.lower().count(word)) + 0.01 for word in VOCAB] for text in texts]


class _Session:
    async def __aenter__(self):
        return self

    async def __aexit__(self, *_):
        return None


@pytest.fixture
def client(monkeypatch):
    memory = QdrantClient(":memory:")
    monkeypatch.setattr(store, "get_client", lambda: memory)
    monkeypatch.setattr(embeddings, "embed_dense", fake_dense)

    async def embed_query(text, model):
        return fake_dense([text], model)[0]

    monkeypatch.setattr(embeddings, "embed_query", embed_query)
    monkeypatch.setattr(passages, "async_session_factory", _Session)
    return memory


def configure(monkeypatch, *, index_settings=SETTINGS, effective=None, pages=PAGES):
    class Service:
        def __init__(self, db):
            pass

        async def config(self, dossier_id):
            return SimpleNamespace(
                index_settings=index_settings,
                effective=effective,
                index_fingerprint="fp" if index_settings else None,
                fingerprint="fp-new",
            )

    async def load_dossier(db, dossier_id):
        documents = [
            {
                "id": f"doc-{pid}",
                "name": f"{pid}.pdf",
                "source": None,
                "pages": [{"id": pid, "page_number": n, "content": c}],
            }
            for n, (pid, c) in enumerate(pages.items(), 1)
        ]
        return {"id": str(dossier_id), "documents": documents}

    monkeypatch.setattr(passages, "SearchIndexService", Service)
    monkeypatch.setattr(passages, "load_dossier", load_dossier)


def build(client, only: list[str] | None = None) -> None:
    documents = [
        {
            "id": f"doc-{pid}",
            "name": f"{pid}.pdf",
            "source": None,
            "pages": [{"id": pid, "page_number": n, "content": c}],
        }
        for n, (pid, c) in enumerate(PAGES.items(), 1)
        if only is None or pid in only
    ]
    name = store.collection_name(str(DOSSIER), "fp")
    indexer.reconcile(client, name, {"id": str(DOSSIER), "documents": documents}, settings=SETTINGS, fingerprint="fp")
    store.swap_alias(client, str(DOSSIER), name)


async def test_a_dossier_without_search_settings_has_nothing_to_wait_for(client, monkeypatch):
    configure(monkeypatch, index_settings=None, effective=None)
    result = await passages.readiness(DOSSIER)
    assert (result.available, result.ready) == (False, True)


async def test_the_index_is_ready_when_every_page_with_text_is_indexed(client, monkeypatch):
    configure(monkeypatch)
    build(client)
    result = await passages.readiness(DOSSIER)
    assert (result.available, result.ready, result.pending_pages, result.fingerprint) == (True, True, 0, "fp")


async def test_the_index_is_not_ready_while_pages_are_missing_or_out_of_date(client, monkeypatch):
    configure(monkeypatch)
    build(client, only=["p1"])
    result = await passages.readiness(DOSSIER)
    assert (result.ready, result.pending_pages) == (False, 2)
    # Une page dont le texte a changé depuis l'indexation est à refaire.
    build(client)
    assert (await passages.readiness(DOSSIER)).pending_pages == 0
    configure(monkeypatch, pages={**PAGES, "p1": "Le loyer a changé."})
    assert (await passages.readiness(DOSSIER)).pending_pages == 1


async def test_a_page_without_text_is_never_waited_for(client, monkeypatch):
    configure(monkeypatch, pages={**PAGES, "p4": "   "})
    build(client)
    assert (await passages.readiness(DOSSIER)).ready is True


async def test_not_indexed_yet_but_configurable_is_available_and_not_ready(client, monkeypatch):
    configure(monkeypatch, index_settings=None, effective=SETTINGS)
    result = await passages.readiness(DOSSIER)
    assert (result.available, result.ready, result.pending_pages, result.fingerprint) == (True, False, 3, "fp-new")


async def test_passages_are_positions_in_the_pages_closest_to_the_query(client, monkeypatch):
    configure(monkeypatch)
    build(client)
    found = await passages.search_passages(DOSSIER, "loyer", None, 1)
    assert [(p.page_id, p.page_number, p.char_start) for p in found] == [("p1", 1, 0)]
    assert found[0].char_end == len(PAGES["p1"])


async def test_passages_can_be_limited_to_some_pages(client, monkeypatch):
    configure(monkeypatch)
    build(client)
    found = await passages.search_passages(DOSSIER, "loyer", ["p2", "p3"], 5)
    assert {p.page_id for p in found} <= {"p2", "p3"} and found


async def test_blank_query_or_unindexed_dossier_finds_nothing(client, monkeypatch):
    configure(monkeypatch)
    assert await passages.search_passages(DOSSIER, "   ", None, 3) == []
    configure(monkeypatch, index_settings=None)
    assert await passages.search_passages(DOSSIER, "loyer", None, 3) == []
