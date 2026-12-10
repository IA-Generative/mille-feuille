"""RAG sur les pages d'un document : retrouver les passages où une entité a des chances de se trouver.

Le worker ne vectorise rien : il interroge l'**index de recherche du dossier** (embeddings du modèle de l'analyse,
recherche hybride dense et lexicale, déjà construit à l'ajout des documents) par l'API interne du backend. L'index ne
rend que des **positions** (page, intervalle de caractères) ; le texte du passage est lu ici, dans la vue du dossier que
la portée de l'entité fixe (pages des labels demandés, texte masqué hors des zones, voir `app/scope.py`). Un passage
entièrement masqué par les zones disparaît donc, et ceux qui restent gardent des offsets exacts.

La requête d'une entité est sa définition (`nom (type) : définition`), ou son seul nom et son type quand elle n'a pas
de définition.
"""

import logging
from dataclasses import dataclass

import httpx

from app import api_client
from app.config import settings

logger = logging.getLogger(__name__)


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


class DossierIndex:
    """L'index de recherche d'un dossier, restreint aux pages d'une vue (`pages` : `page_number`, `content`, `id`)."""

    mode = "hybride"

    def __init__(self, client: httpx.Client, dossier_id: str, pages: list[dict]) -> None:
        self._client = client
        self._dossier_id = dossier_id
        self._by_id = {page["id"]: page for page in pages}
        self.page_count = len(pages)

    def search(self, query: str, top_k: int | None = None) -> list[Passage]:
        """Les `top_k` passages les plus proches de la requête, rendus dans l'ordre du document pour se lire comme un
        texte. Un passage sans texte dans la vue (masqué par les zones) n'est pas rendu."""
        if not query.strip() or not self._by_id:
            return []
        found = api_client.search_passages(
            self._client, self._dossier_id, query, list(self._by_id), top_k or settings.RAG_TOP_K
        )
        passages: dict[tuple[str, int], Passage] = {}
        for hit in found:
            page = self._by_id.get(hit["page_id"])
            if page is None:
                continue
            start, end = hit["char_start"], hit["char_end"]
            text = (page["content"] or "")[start:end]
            if text.strip():
                passages[(hit["page_id"], start)] = Passage(page["page_number"], start, end, text)
        return sorted(passages.values(), key=lambda p: (p.page_number, p.char_start))


def render(passages: list[Passage]) -> str:
    """Les passages en texte pour le LLM : le numéro de page en tête de chacun."""
    return "\n\n".join(f"[Page {p.page_number}]\n{p.text.strip()}" for p in passages)
