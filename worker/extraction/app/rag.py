"""RAG sur les pages d'un document : retrouver les passages où une entité a des chances de se trouver.

Le worker ne lit pas l'index de recherche du dossier : il travaille sur le texte des pages **tel que la portée de
l'entité le voit** (pages des labels demandés, texte masqué hors des zones, voir `app/scope.py`). Les passages sont donc
découpés ici, vectorisés par le modèle d'embeddings du hub (`RAG_EMBEDDING_MODEL`) et comparés à la requête par
similarité cosinus, en mémoire : un document tient largement dans un process.

Sans modèle d'embeddings configuré, ou si le hub échoue, la recherche retombe sur un recouvrement de mots (lexical) :
moins fine, mais l'extraction continue.

La requête d'une entité est sa définition (`nom (type) : définition`), ou son seul nom et son type quand elle n'a pas
de définition.
"""

import logging
import math
import re
import unicodedata
from dataclasses import dataclass, field

from openai import OpenAI

from app import usage
from app.config import settings

logger = logging.getLogger(__name__)

_WORD_RE = re.compile(r"\w+", re.UNICODE)


@dataclass(frozen=True)
class Passage:
    """Un passage d'une page : son texte et son intervalle de caractères dans le texte de la page."""

    page_number: int
    char_start: int
    char_end: int
    text: str


def entity_query(definition: dict) -> str:
    """La requête de recherche d'une entité : `nom (type) : définition`, ou `nom (type)` sans définition."""
    head = f"{definition['name']} ({definition.get('type') or 'texte'})"
    detail = (definition.get("definition") or "").strip()
    return f"{head} : {detail}" if detail else head


def _cut_point(text: str, start: int, limit: int) -> int:
    """Où couper entre `start` et `limit` : de préférence à la fin d'un paragraphe, d'une phrase, d'une ligne ou d'un
    mot, dans la seconde moitié de la fenêtre pour ne pas produire de miettes."""
    if limit >= len(text):
        return len(text)
    floor = start + (limit - start) // 2
    for separator in ("\n\n", ". ", "\n", " "):
        cut = text.rfind(separator, floor, limit)
        if cut != -1:
            return cut + len(separator)
    return limit


def chunk_page(page_number: int, text: str, size: int, overlap: int) -> list[Passage]:
    """Découpe une page en fenêtres d'environ `size` caractères qui se chevauchent de `overlap`. Un passage ne traverse
    jamais une page ; il garde ses positions dans le texte de la page (offsets exacts, pour la localisation)."""
    if not text.strip():
        return []
    size = max(size, 1)
    overlap = min(max(overlap, 0), size // 2)
    passages: list[Passage] = []
    start = 0
    while start < len(text):
        end = _cut_point(text, start, start + size)
        if text[start:end].strip():
            passages.append(Passage(page_number, start, end, text[start:end]))
        if end >= len(text):
            break
        start = max(end - overlap, start + 1)
    return passages


def _words(text: str) -> set[str]:
    stripped = "".join(c for c in unicodedata.normalize("NFD", text.lower()) if unicodedata.category(c) != "Mn")
    return {word for word in _WORD_RE.findall(stripped) if len(word) > 2}


def _cosine(a: list[float], b: list[float]) -> float:
    norm = math.sqrt(sum(x * x for x in a)) * math.sqrt(sum(y * y for y in b))
    return sum(x * y for x, y in zip(a, b, strict=True)) / norm if norm else 0.0


def _embed(texts: list[str]) -> list[list[float]]:
    """Embeddings des textes par le hub, par lots, dans l'ordre (le hub peut répondre dans le désordre)."""
    client = OpenAI(
        api_key=settings.OPENAI_API_KEY, base_url=settings.OPENAI_API_BASE_URL, http_client=usage.http_client()
    )
    vectors: list[list[float]] = []
    size = max(1, settings.RAG_EMBEDDING_BATCH_SIZE)
    for start in range(0, len(texts), size):
        batch = texts[start : start + size]
        response = client.embeddings.create(model=settings.RAG_EMBEDDING_MODEL, input=batch)
        ordered = sorted(response.data, key=lambda item: item.index)
        if len(ordered) != len(batch):
            raise RuntimeError(f"Le modèle d'embeddings a renvoyé {len(ordered)} vecteurs pour {len(batch)} textes.")
        vectors.extend(list(item.embedding) for item in ordered)
    return vectors


@dataclass
class PageIndex:
    """Les passages d'un document, vectorisés une fois ; `search` renvoie les plus proches d'une requête."""

    passages: list[Passage]
    vectors: list[list[float]] | None = None
    _words: list[set[str]] = field(default_factory=list)

    @classmethod
    def build(cls, pages: list[dict]) -> "PageIndex":
        passages = [
            passage
            for page in pages
            for passage in chunk_page(
                page["page_number"], page.get("content") or "", settings.RAG_CHUNK_SIZE, settings.RAG_CHUNK_OVERLAP
            )
        ]
        index = cls(passages)
        index._words = [_words(p.text) for p in passages]
        if passages and settings.RAG_EMBEDDING_MODEL:
            try:
                index.vectors = _embed([p.text for p in passages])
            except Exception:
                logger.warning("Embeddings indisponibles, recherche lexicale à la place", exc_info=True)
        return index

    @property
    def mode(self) -> str:
        """`dense` (embeddings) ou `lexical` (recouvrement de mots)."""
        return "dense" if self.vectors is not None else "lexical"

    def _scores(self, query: str) -> list[float]:
        if self.vectors is not None:
            try:
                (vector,) = _embed([query])
                return [_cosine(vector, other) for other in self.vectors]
            except Exception:
                logger.warning("Embedding de la requête en échec, recherche lexicale", exc_info=True)
        wanted = _words(query)
        if not wanted:
            return [0.0] * len(self.passages)
        return [len(wanted & words) / len(wanted) for words in self._words]

    def search(self, query: str, top_k: int | None = None) -> list[Passage]:
        """Les `top_k` passages les plus proches de la requête, du plus au moins proche, rendus dans l'ordre du
        document pour être lus comme un texte. Un passage sans aucune proximité n'est pas rendu."""
        if not self.passages or not query.strip():
            return []
        limit = top_k or settings.RAG_TOP_K
        scored = sorted(zip(self._scores(query), range(len(self.passages)), strict=True), reverse=True)
        kept = sorted(i for score, i in scored[:limit] if score > 0)
        return [self.passages[i] for i in kept]


def render(passages: list[Passage]) -> str:
    """Les passages en texte pour le LLM : le numéro de page en tête de chacun."""
    return "\n\n".join(f"[Page {p.page_number}]\n{p.text.strip()}" for p in passages)
