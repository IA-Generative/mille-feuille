"""Nature des définitions d'entités : laquelle des deux extractions les traite.

- `entité` : valeur littéralement présente dans le texte (nom, date, numéro). Extraite par l'agent RAG
  (`app/entity_agent.py`, `source=rag`), qui ne lit que les passages proches de la définition.
- `sémantique` : valeur à comprendre ou à déduire. Extraite par le LLM sur les pages entières (`source=textual`).

Une entité de type booléen (« oui/non ») n'est pas un empan de texte : elle reste à l'extraction sémantique,
comme toutes les entités quand `RAG_ENABLED=false`.
"""

# Une entité de type booléen n'est pas un empan de texte : le RAG ne la cherche pas.
UNSUPPORTED_TYPES = frozenset({"booléen"})

ENTITE = "entité"
SEMANTIQUE = "sémantique"


def nature_of(entity_definition: dict) -> str:
    """Nature d'une définition (entité nommée ou sémantique) ; « entité » si le backend ne la donne pas."""
    return entity_definition.get("nature") or ENTITE


def supported(entity_definitions: list[dict]) -> list[dict]:
    """Les définitions que l'agent RAG traite : les entités nommées, d'un type qui est un empan de texte."""
    return [e for e in entity_definitions if nature_of(e) == ENTITE and e.get("type") not in UNSUPPORTED_TYPES]


def semantic(entity_definitions: list[dict], rag_enabled: bool) -> list[dict]:
    """Les définitions que traite l'extraction sémantique (LLM) : les définitions sémantiques et les entités que
    l'agent RAG ne peut pas extraire (booléens, ou RAG désactivé) : sinon, personne ne les extrairait."""
    taken_by_rag = {e["name"] for e in supported(entity_definitions)} if rag_enabled else set()
    return [e for e in entity_definitions if e["name"] not in taken_by_rag]
