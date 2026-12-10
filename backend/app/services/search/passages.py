"""L'index de recherche d'un dossier lu par le worker d'extraction (RAG des entités).

Deux questions : l'index est-il prêt (`readiness`), et quels passages sont les plus proches d'une requête, dans quelles
pages (`search_passages`). Le worker ne reçoit que des positions (page, intervalle de caractères) : le texte, il le lit
dans sa propre vue du dossier, qui peut être filtrée ou masquée hors des zones d'une entité."""

import asyncio
import uuid

from qdrant_client import models as m

from app.agent.documents import load_dossier
from app.db import async_session_factory
from app.schemas.search_index import SearchPassageOut, SearchReadinessOut
from app.services.search import embeddings, qdrant_store
from app.services.search.index_service import SearchIndexService
from app.services.search.indexer import page_hash


def _indexed_pages(dossier_id: str) -> dict[str, str]:
    """`page_id -> empreinte du texte indexé` de l'index actif du dossier ; vide sans index."""
    client = qdrant_store.get_client()
    collection = qdrant_store.active_collection(client, dossier_id)
    if collection is None:
        return {}
    return {point.page_id: point.text_hash for point in qdrant_store.scroll(client, collection)}


async def readiness(dossier_id: uuid.UUID) -> SearchReadinessOut:
    async with async_session_factory() as db:
        config = await SearchIndexService(db).config(dossier_id)
        dossier = await load_dossier(db, dossier_id)
    settings = config.index_settings or config.effective
    if settings is None:
        return SearchReadinessOut(available=False, ready=True)
    fingerprint = config.index_fingerprint or config.fingerprint
    indexed = await asyncio.to_thread(_indexed_pages, str(dossier_id))
    pending = sum(
        1
        for document in dossier.get("documents", [])
        for page in document.get("pages", [])
        if (page.get("content") or "").strip() and indexed.get(page["id"]) != page_hash(page.get("content"))
    )
    return SearchReadinessOut(available=True, ready=pending == 0, pending_pages=pending, fingerprint=fingerprint)


async def search_passages(
    dossier_id: uuid.UUID, query: str, page_ids: list[str] | None, top_k: int | None
) -> list[SearchPassageOut]:
    """Les passages les plus proches de `query` (recherche hybride, dense et lexicale), éventuellement limités à
    `page_ids`. Sans index, aucun passage."""
    if not query.strip():
        return []
    async with async_session_factory() as db:
        config = await SearchIndexService(db).config(dossier_id)
    if not config.index_settings:
        return []
    dense = await embeddings.embed_query(query, config.index_settings["embedding_model"])
    query_filter = (
        m.Filter(must=[m.FieldCondition(key="page_id", match=m.MatchAny(any=page_ids))]) if page_ids else None
    )
    points = await asyncio.to_thread(
        qdrant_store.hybrid_query,
        qdrant_store.get_client(),
        qdrant_store.alias_name(str(dossier_id)),
        dense=dense,
        sparse=embeddings.encode_sparse_query(query),
        limit=top_k,
        query_filter=query_filter,
    )
    return [
        SearchPassageOut(
            page_id=point.payload["page_id"],
            page_number=point.payload["page_number"],
            document_id=point.payload["document_id"],
            char_start=point.payload["char_start"],
            char_end=point.payload["char_end"],
            score=float(point.score),
        )
        for point in points
    ]
