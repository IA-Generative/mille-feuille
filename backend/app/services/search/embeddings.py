"""Vecteurs d'un passage : dense (embedding du modèle choisi dans l'analyse) et creux (lexical, BM25).

Le vecteur dense vient d'un modèle servi par le hub compatible OpenAI (`/embeddings`). Le vecteur creux est calculé
ici : tokenisation, minuscules, retrait des accents, mots vides et racinisation française. Chaque terme devient un
indice stable (empreinte sur 32 bits) ; le poids est la partie « fréquence » de BM25 (saturation et normalisation par
la longueur). L'IDF, lui, est calculé par Qdrant à partir des statistiques de la collection.

Le même calcul sert à l'indexation et à la requête."""

import hashlib
import logging
import re
import time
import unicodedata
from collections import Counter

from py_rust_stemmers import SnowballStemmer

from app.config import SearchSettings

settings = SearchSettings()
logger = logging.getLogger(__name__)

_WORD_RE = re.compile(r"\w+", re.UNICODE)
_STEMMER = SnowballStemmer("french")

# Mots vides du français : sans accents, comme les termes qu'ils filtrent.
_STOP_WORDS = frozenset(
    "a au aux avec ce ces cet cette dans de des du elle en et il ils je la le les leur lui ma mais me meme mes moi "
    "mon ne nos notre nous on ou par pas pour qu que qui sa se ses son sur ta te tes toi ton tu un une vos votre "
    "vous c d j l m n s t y est sont etre ete avoir ont a ai as avons avez comme si plus tout tous".split()
)


def _strip_accents(text: str) -> str:
    return "".join(c for c in unicodedata.normalize("NFD", text) if unicodedata.category(c) != "Mn")


def tokenize(text: str) -> list[str]:
    """Les termes d'un texte : sans accents, en minuscules, sans mots vides, ramenés à leur racine."""
    words = [_strip_accents(word.lower()) for word in _WORD_RE.findall(text or "")]
    return _STEMMER.stem_words([word for word in words if word not in _STOP_WORDS])


def term_index(term: str) -> int:
    """Indice stable d'un terme (32 bits) : le même d'un process à l'autre et d'une exécution à l'autre."""
    return int.from_bytes(hashlib.blake2b(term.encode(), digest_size=4).digest(), "big")


def encode_sparse(text: str) -> dict:
    """Vecteur creux d'un passage à indexer : poids BM25 (sans IDF) de chacun de ses termes."""
    tokens = tokenize(text)
    if not tokens:
        return {"indices": [], "values": []}
    k1, b = settings.SPARSE_BM25_K1, settings.SPARSE_BM25_B
    length_norm = 1 - b + b * len(tokens) / settings.SPARSE_AVG_LENGTH
    weights: dict[int, float] = {}
    for term, frequency in Counter(tokens).items():
        # Deux termes qui tombent sur le même indice (collision, très rare) se cumulent.
        index = term_index(term)
        weights[index] = weights.get(index, 0.0) + frequency * (k1 + 1) / (frequency + k1 * length_norm)
    return {"indices": list(weights), "values": list(weights.values())}


def encode_sparse_query(text: str) -> dict:
    """Vecteur creux d'une requête : chaque terme distinct compte une fois, l'IDF fait le reste côté serveur."""
    indices = list(dict.fromkeys(term_index(term) for term in tokenize(text)))
    return {"indices": indices, "values": [1.0] * len(indices)}


async def embed_query(text: str, model: str) -> list[float]:
    """Le vecteur dense d'une requête : un seul appel au hub, sans attendre un lot."""
    from app.agent import llm

    started = time.monotonic()
    try:
        response = await llm.embed(model=model, input=[text])
    except Exception:
        logger.error("Embedding de la requête impossible (modèle %s)", model, exc_info=True)
        raise
    vector = list(response.data[0].embedding)
    logger.debug(
        "Embedding de la requête (%d caractères) : modèle %s, dimension %d, %.2f s",
        len(text),
        model,
        len(vector),
        time.monotonic() - started,
    )
    return vector


def embed_dense(texts: list[str], model: str) -> list[list[float]]:
    """Embeddings des textes avec le modèle donné, par lots, dans l'ordre (indexation, dans un thread). Le hub peut
    renvoyer les lots dans le désordre : on retrie sur l'index de chaque réponse."""
    from app.agent import llm

    vectors: list[list[float]] = []
    client = llm.sync_client()
    size = max(1, settings.EMBEDDING_BATCH_SIZE)
    batches = -(-len(texts) // size)
    started = time.monotonic()
    logger.info("Embeddings : %d texte(s) en %d lot(s) de %d au plus, modèle %s", len(texts), batches, size, model)
    for number, start in enumerate(range(0, len(texts), size), start=1):
        batch = texts[start : start + size]
        batch_started = time.monotonic()
        try:
            response = client.embeddings.create(model=model, input=batch)
        except Exception:
            logger.error(
                "Embeddings impossibles : lot %d/%d (%d texte(s)), modèle %s. Ce modèle sait-il faire des embeddings ?",
                number,
                batches,
                len(batch),
                model,
                exc_info=True,
            )
            raise
        ordered = sorted(response.data, key=lambda item: item.index)
        if len(ordered) != len(batch):
            logger.error(
                "Embeddings : %d vecteur(s) reçu(s) pour %d texte(s) (lot %d/%d, modèle %s)",
                len(ordered),
                len(batch),
                number,
                batches,
                model,
            )
            raise RuntimeError(f"Le modèle d'embeddings a renvoyé {len(ordered)} vecteurs pour {len(batch)} textes.")
        vectors.extend(list(item.embedding) for item in ordered)
        logger.debug("Embeddings : lot %d/%d en %.2f s", number, batches, time.monotonic() - batch_started)
    logger.info(
        "Embeddings : %d vecteur(s) de dimension %d en %.2f s (modèle %s)",
        len(vectors),
        len(vectors[0]) if vectors else 0,
        time.monotonic() - started,
        model,
    )
    return vectors
