"""Outils disponibles pour l'agent LangGraph.

Chaque outil est une fonction qui prend des paramètres simples et renvoie
une chaîne de texte (ou un dict sérialisable) que le LLM peut interpréter.
Les outils accèdent aux données du dossier via l'index de recherche et les
prédictions déjà déposées (classification + extraction).

Outils :
- search_documents : recherche hybride (sémantique et lexicale) dans les passages des pages
- read_page : contenu complet d'une page spécifique
- view_classifications : toutes les classifications de pages (labels)
- view_entities : toutes les entités extraites

Suivi des sources : chaque appel d'outil qui consulte un document ou une
page enregistre une "source consultée" (page_id, document_id, excerpt).
Le graphe de chat récupère ces sources pour les déposer sur le message
assistant final via MessageSource.
"""

import logging
from dataclasses import dataclass, field
from typing import TYPE_CHECKING, Any, Protocol

from app.agent.ask_user import ASK_USER, normalize_questions
from app.agent.ask_user import DEFINITION as ASK_USER_DEFINITION
from app.agent.ask_user import INVALID as ASK_USER_INVALID
from app.agent.documents import document_label
from app.agent.source_numbering import SourceNumbering

if TYPE_CHECKING:
    from app.agent.agent_tool_set import ExtraTools
    from app.agent.analysis_reader import AnalysisReader
    from app.agent.analysis_tools import AnalysisProposer
    from app.agent.note_tools import NoteWriter

logger = logging.getLogger(__name__)


@dataclass
class ConsultedSource:
    """Source consultée par l'agent pendant l'exécution. Mappée vers
    MessageSource lors du dépôt du message assistant final."""

    dossier_document_id: str | None = None
    page_ids: list[str] = field(default_factory=list)
    excerpt: str | None = None
    # Le numéro que le modèle a vu pour cette source (suite commune avec la base de connaissances externe).
    number: int | None = None
    # Les intervalles `[début, fin)` de caractères, dans le contenu de la page, des passages trouvés : de quoi retrouver
    # les lignes de la page à entourer (voir services/source_boxes.py).
    char_ranges: list[tuple[int, int]] = field(default_factory=list)


class NotIndexedError(Exception):
    """Le dossier n'a pas (encore) d'index de recherche."""


@dataclass
class SearchHit:
    page_id: str
    page_number: int
    document_id: str
    document_name: str
    score: float
    # Le passage trouvé, entouré de ses voisins.
    excerpt: str
    # Où est le passage lui-même (sans ses voisins) dans le contenu de la page ; None si l'index ne le dit pas.
    char_start: int | None = None
    char_end: int | None = None


class Searcher(Protocol):
    """La recherche dans les passages d'un dossier (index de recherche) : des résultats avec `page_id`, `page_number`,
    `document_name`, `score` et `excerpt`, du meilleur au moins bon."""

    async def search(self, query: str) -> list[SearchHit]: ...


# Lister les éléments de l'analyse sans pouvoir la modifier (les agents ; le chat a la sienne, qui sert à proposer).
READ_ELEMENTS_DEFINITION = {
    "type": "function",
    "function": {
        "name": "view_analysis",
        "description": (
            "Liste les éléments de l'analyse du dossier (classifications, entités, synthèses...) avec leur valeur "
            "retenue."
        ),
        "parameters": {"type": "object", "properties": {}},
    },
}


_TEXT_STATES = {
    "en_attente": "texte pas encore extrait",
    "en_cours": "extraction du texte en cours",
    "terminé": "texte disponible",
    "échec": "extraction du texte en échec",
}
_REJECTED = "rejeté"


def _unique_names(documents: list[dict]) -> dict[str, str]:
    """Le nom affiché de chaque fichier, par identifiant ; les homonymes prennent leur rang (« cni.pdf (2) »)."""
    names: dict[str, str] = {}
    seen: dict[str, int] = {}
    for document in documents:
        label = document_label(document)
        seen[label] = seen.get(label, 0) + 1
        names[document["id"]] = label if seen[label] == 1 else f"{label} ({seen[label]})"
    return names


def _retained(prediction: dict) -> str | None:
    """La valeur à retenir d'une prédiction : la dernière correction d'un instructeur, sinon celle du modèle ; None si
    elle a été rejetée."""
    validations = sorted(prediction.get("validations") or [], key=lambda v: v.get("created_at") or "")
    if not validations:
        return str(prediction.get("value") or "")
    last = validations[-1]
    if last.get("status") == _REJECTED:
        return None
    return str(last.get("corrected_value") or prediction.get("value") or "")


class AgentTools:
    """Conteneur d'outils pour l'agent LangGraph. Construit à partir du
    dossier complet (avec pages et prédictions), tel que le rend `documents.load_dossier`.

    Le suivi des sources (_consulted_sources) accumule les pages/documents
    consultés pendant l'exécution. Le graphe de chat les récupère via
    consulted_sources() pour les déposer sur le message assistant final."""

    def __init__(
        self,
        dossier: dict,
        analysis: "AnalysisProposer | None" = None,
        notes: "NoteWriter | None" = None,
        extra: "ExtraTools | None" = None,
        ask_user: bool = False,
        searcher: Searcher | None = None,
        reader: "AnalysisReader | None" = None,
    ) -> None:
        self._dossier = dossier
        # L'analyse en lecture seule (définition, éléments, synthèses des autres agents) : tous les agents l'ont.
        self._reader = reader
        # Les outils choisis pour l'agent (calculatrice, dates, serveurs MCP) : ils s'ajoutent au socle ci-dessous.
        self._extra = extra
        # Une seule suite de numéros pour les pages du dossier et les sources de la base de connaissances.
        self.numbering = extra.numbering if extra else SourceNumbering()
        # Poser une question à choix à la personne (chat du dossier seulement : un agent tourne sans personne).
        self._ask_user = ask_user
        # Propositions de modification de l'analyse (chat du dossier seulement).
        self._analysis = analysis
        # Ajout de notes internes (chat du dossier seulement).
        self._notes = notes
        # La recherche dans le dossier ; sans index, l'agent lit les pages avec read_page.
        self._searcher = searcher
        self._pages_by_id: dict[str, dict] = {}
        # Un numéro de page n'a de sens que dans son fichier : pages rangées par numéro, une par fichier qui l'a.
        self._pages_by_number: dict[int, list[dict]] = {}
        self._documents_by_id: dict[str, dict] = {}
        self._document_names = _unique_names(dossier.get("documents", []))
        for document in dossier.get("documents", []):
            self._documents_by_id[document["id"]] = document
            for page in document.get("pages", []):
                page["_document_name"] = self._document_names[document["id"]]
                page["_document_source"] = document.get("source")
                page["_document_id"] = document.get("id")
                self._pages_by_id[page["id"]] = page
                self._pages_by_number.setdefault(page["page_number"], []).append(page)
        self._consulted_sources: list[ConsultedSource] = []
        self._assistant_question: str | None = None
        # Les appels du tour qui attend la personne (voir chat_graph) ; vide si le chat a répondu.
        self.confirmation_batch: list[dict] = []

    # --- Analyse de dossier : propositions (#115) ---

    @property
    def extra_notice(self) -> str:
        """Ce que le modèle doit savoir de ses outils choisis (sorties externes non fiables, outils absents)."""
        return self._extra.notice if self._extra else ""

    @property
    def can_ask_user(self) -> bool:
        return self._ask_user

    def question_to_ask(self, name: str, arguments: dict[str, Any]) -> list[dict[str, Any]]:
        """Les questions valables de cet appel, si c'est un appel à `ask_user` ; vide sinon."""
        return normalize_questions(arguments) if self._ask_user and name == ASK_USER else []

    def requires_confirmation(self, name: str) -> bool:
        return bool(self._extra and self._extra.requires_confirmation(name))

    def confirmation_info(self, name: str) -> dict[str, str]:
        return self._extra.confirmation_info(name) if self._extra else {}

    def external_sources(self) -> list[dict]:
        """Les sources de la base de connaissances que les recherches de cette exécution ont trouvées."""
        return self._extra.external_sources if self._extra else []

    def has_extra(self, name: str) -> bool:
        return bool(self._extra and self._extra.owns(name))

    @property
    def has_analysis(self) -> bool:
        """Le chat peut-il proposer de modifier l'analyse de ce dossier ?"""
        return self._analysis is not None and self._analysis.available

    # --- Notes internes ---

    @property
    def can_add_notes(self) -> bool:
        return self._notes is not None

    async def add_note(self, content: str) -> str:
        return await self._notes.add(content) if self._notes else "Les notes sont indisponibles."

    def view_analysis(self) -> str:
        if self._analysis:
            return self._analysis.list_elements()
        return self._reader.view_elements() if self._reader else "Analyse indisponible."

    async def propose_update(
        self,
        value: str,
        reason: str,
        element_id: str | None = None,
        kind: str | None = None,
        name: str | None = None,
    ) -> str:
        if self._analysis is None:
            return "Analyse indisponible."
        return await self._analysis.propose(value=value, reason=reason, element_id=element_id, kind=kind, name=name)

    def analysis_proposals(self) -> tuple[str, list[str]] | None:
        """(identifiant de l'analyse, identifiants des propositions déposées
        pendant cette réponse), ou None s'il n'y en a pas."""
        if self._analysis is None or not self._analysis.proposal_ids or not self._analysis.analysis_id:
            return None
        return self._analysis.analysis_id, list(self._analysis.proposal_ids)

    # --- Passage de relais vers l'assistant de l'application ---

    def suggest_assistant(self, question: str) -> str:
        """Mémorise qu'on propose à l'utilisateur d'ouvrir l'assistant de
        l'application avec cette question. Sans effet de bord : seul le
        frontend ouvre l'assistant, après clic de l'utilisateur."""
        self._assistant_question = question.strip() or None
        return (
            "Une proposition d'ouvrir l'assistant de l'application sera affichée "
            "sous ta réponse. Explique brièvement que cette demande relève de "
            "l'assistant, sans tenter d'y répondre toi-même."
        )

    def assistant_question(self) -> str | None:
        """Question à pré-remplir dans l'assistant, si le LLM l'a proposé."""
        return self._assistant_question

    # --- Suivi des sources ---

    def consulted_sources(self) -> list[ConsultedSource]:
        """Renvoie la liste des sources consultées pendant l'exécution.
        Dédupliquée par (document_id, page_ids) pour éviter les doublons."""
        seen: dict[str, ConsultedSource] = {}
        for src in self._consulted_sources:
            key = f"{src.dossier_document_id}:{'|'.join(sorted(src.page_ids))}"
            kept = seen.setdefault(key, src)
            if kept is not src:  # la même page trouvée par une autre recherche : ses passages s'ajoutent
                kept.char_ranges.extend(r for r in src.char_ranges if r not in kept.char_ranges)
        return list(seen.values())

    def _record_source(
        self,
        *,
        page_id: str | None = None,
        excerpt: str | None = None,
        char_ranges: list[tuple[int, int]] | None = None,
    ) -> int | None:
        """Enregistre une source consultée (page d'un document) et renvoie son numéro, celui que le modèle citera."""
        if page_id is None:
            return None
        page = self._pages_by_id.get(page_id)
        if page is None:
            return None
        number = self.numbering.number(f"page:{page_id}")
        self._consulted_sources.append(
            ConsultedSource(
                dossier_document_id=page.get("_document_id"),
                page_ids=[page_id],
                excerpt=excerpt,
                number=number,
                char_ranges=list(char_ranges or []),
            )
        )
        return number

    # --- Outils exposés au LLM ---

    async def search_hits(self, query: str) -> list[SearchHit]:
        """Les passages du dossier qui répondent à `query` (levée `NotIndexedError` sans index)."""
        if self._searcher is None:
            raise NotIndexedError("Le dossier n'est pas encore indexé")
        return await self._searcher.search(query)

    def format_hits(self, hits: list[SearchHit]) -> str:
        """Les passages trouvés, un résultat par page, chacun avec son numéro de source (celui que le modèle citera)."""
        if not hits:
            return "Aucun résultat trouvé pour cette recherche."
        # Un résultat par page : plusieurs passages d'une même page se regroupent sous un seul numéro de source.
        pages: dict[str, list] = {}
        for hit in hits:
            pages.setdefault(hit.page_id, []).append(hit)
        lines = [f"{len(pages)} résultat(s) trouvé(s) :\n"]
        for page_id, page_hits in pages.items():
            best = page_hits[0]
            excerpt = " […] ".join(dict.fromkeys(hit.excerpt for hit in page_hits))
            # Enregistre chaque page trouvée comme source consultée ; son numéro est celui à citer.
            ranges = [
                (hit.char_start, hit.char_end) for hit in page_hits if hit.char_start is not None and hit.char_end
            ]
            number = self._record_source(page_id=page_id, excerpt=excerpt, char_ranges=ranges)
            label = f"[{number}] " if number else ""
            name = self._pages_by_id.get(page_id, {}).get("_document_name") or best.document_name
            lines.append(f"{label}📄 Page {best.page_number} ({name}) [score: {best.score:.2f}]\n   {excerpt}\n")
        return "\n".join(lines)

    async def search_documents(self, query: str) -> str:
        """Recherche dans les passages du dossier (sémantique et lexicale). Renvoie les pages les plus pertinentes,
        avec le passage trouvé et son contexte."""
        try:
            hits = await self.search_hits(query)
        except NotIndexedError:
            return "La recherche n'est pas disponible : le dossier n'est pas encore indexé. Utilise read_page."
        except Exception:
            logger.exception("Recherche dans le dossier impossible")
            return "La recherche est momentanément indisponible. Utilise read_page pour lire les pages."
        return self.format_hits(hits)

    def documents_with_page(self, page_number: int) -> list[str]:
        """Les fichiers qui ont une page de ce numéro, sous le nom que `read_page` attend."""
        return [page["_document_name"] for page in self._pages_by_number.get(page_number, [])]

    def _is_called(self, document_id: str, wanted: str) -> bool:
        """`wanted` désigne-t-il ce fichier ? Son nom affiché, ou son nom seul (sans la source ni le rang)."""
        names = {self._document_names[document_id], str(self._documents_by_id[document_id].get("name", ""))}
        return wanted.strip().casefold() in {name.casefold() for name in names}

    def read_page(self, page_number: int, document: str | None = None) -> str:
        """Lit le contenu complet d'une page d'un fichier. Sans `document`, seulement si un seul fichier a ce numéro :
        on n'en choisit jamais un au hasard."""
        candidates = self._pages_by_number.get(page_number, [])
        if document and document.strip():
            files = [i for i in self._documents_by_id if self._is_called(i, document)]
            if not files:
                known = ", ".join(self._document_names.values())
                return f"Fichier « {document} » introuvable. Fichiers du dossier : {known}."
            candidates = [page for page in candidates if page["_document_id"] in files]
        if not candidates:
            return f"Page {page_number} introuvable."
        if len(candidates) > 1:
            names = ", ".join(f"« {page['_document_name']} »" for page in candidates)
            return f"Plusieurs fichiers ont une page {page_number} : {names}. Rappelle read_page avec `document`."
        page = candidates[0]
        doc_name = page.get("_document_name", "")
        content = page.get("content") or "(page vide)"
        # Enregistre la page lue comme source consultée, avec un extrait
        # (les 200 premiers caractères) pour le contexte.
        excerpt = (content[:200] + "...") if len(content) > 200 else content
        number = self._record_source(page_id=page["id"], excerpt=excerpt)
        header = f"{f'[{number}] ' if number else ''}📄 Page {page_number} ({doc_name})"
        source = page.get("_document_source") or {}
        if not source.get("name"):
            return f"{header}\n\n{content}"
        # La description de la source aide à interpréter la pièce (d'où elle vient, comment elle est arrivée).
        description = (source.get("description") or "").strip()
        source_note = f"Source du document : {source['name']}" + (f" — {description}" if description else "")
        return f"{header}\n{source_note}\n\n{content}"

    def _manual(self, kind: str, *, without_groups: bool = False) -> list[tuple[str, str, str]]:
        """(définition, valeur, « fichier p.N ») des éléments ajoutés à la main."""
        source = self._analysis or (self._reader.elements if self._reader else None)
        if source is None:
            return []
        found = []
        for element in source.manual_elements(kind):
            if without_groups and element.get("group_name"):
                continue
            value = element["retained_version"].get("value") or {}
            name = self._document_names.get(str(element["document_id"]), "")
            where = f"{name} p.{element.get('first_page_number')}"
            found.append((element.get("definition_name") or "", str(value.get("value", value.get("label", ""))), where))
        return found

    def view_classifications(self) -> str:
        """Liste toutes les classifications de pages (labels retenus : la correction d'un instructeur prime)."""
        entries: list[str] = []
        for page in self._pages_by_id.values():
            for pred in page.get("predictions", []):
                value = _retained(pred)
                if pred.get("kind") != "label" or value is None:
                    continue
                label = value if value != pred.get("value") else pred["name"]
                entries.append(
                    f"  Page {page['page_number']} ({page.get('_document_name', '')}): {label} "
                    f"(confiance: {pred.get('confidence', '?')})"
                )
        for _, label, where in self._manual("classification"):
            entries.append(f"  {where}: {label} (ajouté à la main)")
        if not entries:
            return "Aucune classification disponible."
        return "Classifications des pages :\n" + "\n".join(entries)

    def view_entities(self) -> str:
        """Liste toutes les valeurs extraites : chaque valeur distincte d'une entité, avec les pages où elle est. La
        valeur d'un instructeur prime sur celle du modèle, une valeur rejetée ne compte pas."""
        seen: dict[tuple[str, str], dict] = {}
        # Les valeurs des groupes sont rendues par objet, plus bas : les fusionner ici perdrait qui va avec quoi.
        by_object = self._dossier.get("objects") is not None
        for page in self._pages_by_id.values():
            where = f"{page.get('_document_name', '')} p.{page['page_number']}"
            for pred in page.get("predictions", []):
                value = _retained(pred)
                if pred.get("kind") != "entity" or value is None or (by_object and pred.get("group_name")):
                    continue
                entity = seen.setdefault(
                    (pred["name"], " ".join(value.split()).casefold()),
                    {
                        "name": pred["name"],
                        "value": value,
                        "confidence": pred.get("confidence"),
                        "pages": [],
                        "out": [],
                    },
                )
                if where not in entity["pages"]:
                    entity["pages"].append(where)
                entity["out"].append(pred.get("in_scope") is False)
        manual = [
            f"  {name}: {value} ({where}, ajoutée à la main)"
            for name, value, where in self._manual("entity", without_groups=by_object)
        ]
        objects = self._objects_lines()
        if not seen and not manual:
            return "\n".join(objects) if objects else "Aucune entité extraite."
        lines = ["Entités extraites :"]
        for entity in sorted(seen.values(), key=lambda e: e["name"].casefold()):
            outside = ", trouvée hors de l'endroit demandé" if all(entity["out"]) else ""
            lines.append(
                f"  {entity['name']}: {entity['value']} "
                f"(confiance: {entity.get('confidence', '?')}, {'; '.join(entity['pages'])}{outside})"
            )
        return "\n".join(lines + manual + ([""] + objects if objects else []))

    def _objects_lines(self) -> list[str]:
        """Les objets des groupes, fichier par fichier : les valeurs d'un même objet vont ensemble."""
        found = self._dossier.get("objects") or []
        if not found:
            return []
        lines = [
            "Objets extraits (les valeurs d'un même objet vont ensemble ; ne les mélange pas entre objets, et un champ "
            "absent d'un objet n'est pas connu pour lui) :"
        ]
        current = None
        for item in found:
            if item["document_id"] != current:
                current = item["document_id"]
                lines.append(f" {self._document_names.get(current, '')} :")
            lines.append(f"  {item['group']} {item['number']} :")
            for value in item["values"]:
                where = f"p.{value['page']}" if value.get("page") else "sans page"
                review = ", à revoir" if value.get("review") else ""
                lines.append(f"    {value['field']}: {value['value']} ({where}{review})")
            if item["missing"]:
                lines.append(f"    absents : {', '.join(item['missing'])}")
        return lines

    def documents_overview(self) -> str:
        """Les fichiers du dossier et l'état de leur texte, à connaître avant de dire qu'il n'y a rien."""
        lines = []
        for document_id, document in self._documents_by_id.items():
            state = _TEXT_STATES.get(document.get("text_extraction_status"), "")
            pages = len(document.get("pages", []))
            lines.append(f"- {self._document_names[document_id]} : {pages} page(s){f', {state}' if state else ''}")
        return "\n".join(lines) or "(aucun fichier dans ce dossier)"

    def analysis_definition(self) -> str:
        """Ce que l'analyse définit (labels, entités, consignes) ; vide sans analyse lisible."""
        if self._reader is None or not self._reader.available:
            return ""
        return self._reader.read_analysis()

    # --- Métadonnées pour le LLM ---

    def tool_definitions(self) -> list[dict[str, Any]]:
        """Renvoie les définitions d'outils au format attendu par l'API
        OpenAI (function calling)."""
        asking = [ASK_USER_DEFINITION] if self._ask_user else []
        return (
            self._core_definitions()
            + asking
            + self._reader_definitions()
            + (self._extra.definitions() if self._extra else [])
        )

    def _reader_definitions(self) -> list[dict[str, Any]]:
        """La lecture de l'analyse ; la liste de ses éléments, quand le chat ne l'a pas déjà (avec ses propositions)."""
        if self._reader is None:
            return []
        definitions = self._reader.definitions()
        if not self.has_analysis and self._reader.elements_available:
            definitions.append(READ_ELEMENTS_DEFINITION)
        return definitions

    def _core_definitions(self) -> list[dict[str, Any]]:
        """Le socle : les outils de lecture du dossier, toujours donnés (et ceux du chat quand il y a lieu)."""
        return [
            {
                "type": "function",
                "function": {
                    "name": "search_documents",
                    "description": (
                        "Recherche dans le contenu des pages du dossier. "
                        "Utilise cette recherche pour trouver des informations "
                        "pertinentes (noms, dates, adresses, montants...)."
                    ),
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "query": {
                                "type": "string",
                                "description": "Requête de recherche",
                            }
                        },
                        "required": ["query"],
                    },
                },
            },
            {
                "type": "function",
                "function": {
                    "name": "read_page",
                    "description": (
                        "Lit le contenu complet d'une page. Les numéros de page sont propres à chaque "
                        "fichier : précise `document` dès que le dossier en a plusieurs. "
                        "Utilise cet outil après une recherche pour lire le "
                        "détail d'une page pertinente."
                    ),
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "page_number": {
                                "type": "integer",
                                "description": "Numéro de la page à lire, dans son fichier",
                            },
                            "document": {
                                "type": "string",
                                "description": "Nom du fichier, tel qu'écrit dans la liste et la recherche",
                            },
                        },
                        "required": ["page_number"],
                    },
                },
            },
            {
                "type": "function",
                "function": {
                    "name": "view_classifications",
                    "description": (
                        "Liste toutes les classifications de pages (types de "
                        "documents identifiés). Utilise cet outil pour voir "
                        "quels documents sont dans le dossier."
                    ),
                    "parameters": {"type": "object", "properties": {}},
                },
            },
            {
                "type": "function",
                "function": {
                    "name": "view_entities",
                    "description": (
                        "Liste toutes les entités extraites (noms, dates, "
                        "adresses, montants...). Utilise cet outil pour voir "
                        "les informations déjà extraites du dossier."
                    ),
                    "parameters": {"type": "object", "properties": {}},
                },
            },
            {
                "type": "function",
                "function": {
                    "name": "suggest_assistant",
                    "description": (
                        "À utiliser quand la demande de l'utilisateur concerne l'application "
                        "elle-même et non le contenu du dossier : créer ou configurer une "
                        "analyse, créer ou lancer un dossier, retrouver des analyses, "
                        "comprendre le fonctionnement de la plateforme. Propose à "
                        "l'utilisateur d'ouvrir l'assistant de l'application."
                    ),
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "question": {
                                "type": "string",
                                "description": (
                                    "La demande de l'utilisateur, reformulée pour l'assistant "
                                    "(elle sera pré-remplie dans sa zone de saisie)"
                                ),
                            }
                        },
                        "required": ["question"],
                    },
                },
            },
        ] + [*self._note_tool_definitions(), *self._analysis_tool_definitions()]

    def _note_tool_definitions(self) -> list[dict[str, Any]]:
        """Outil d'ajout de note interne : seulement quand le chat est branché sur les notes du dossier."""
        if not self.can_add_notes:
            return []
        return [
            {
                "type": "function",
                "function": {
                    "name": "add_note",
                    "description": (
                        "Ajoute une note interne au dossier, à la demande EXPLICITE de l'utilisateur (« ajoute une "
                        "note », « note que… », « garde en note… »). La note est enregistrée tout de suite, jamais "
                        "visible de l'usager. N'appelle pas cet outil de ta propre initiative, ni pour une simple "
                        "question. Une seule note par demande."
                    ),
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "content": {
                                "type": "string",
                                "description": "Le texte de la note, fidèle à ce que l'utilisateur a demandé de noter",
                            }
                        },
                        "required": ["content"],
                    },
                },
            }
        ]

    def _analysis_tool_definitions(self) -> list[dict[str, Any]]:
        """Outils de proposition de modification de l'analyse : seulement quand
        le chat est branché sur l'analyse du dossier et que celle-ci existe."""
        if not self.has_analysis:
            return []
        return [
            {
                "type": "function",
                "function": {
                    "name": "view_analysis",
                    "description": (
                        "Liste les éléments de l'analyse du dossier (classifications, entités, synthèses...) "
                        "avec leur identifiant et leur valeur retenue. À appeler avant propose_update pour "
                        "connaître les identifiants."
                    ),
                    "parameters": {"type": "object", "properties": {}},
                },
            },
            {
                "type": "function",
                "function": {
                    "name": "propose_update",
                    "description": (
                        "Propose de modifier l'analyse du dossier quand l'utilisateur apporte une information "
                        "claire (une correction, une vérification, une valeur manquante). N'APPLIQUE RIEN : "
                        "l'utilisateur accepte, modifie ou rejette la proposition. Une seule proposition par "
                        "information exprimée ; n'en fais pas pour une simple question. Pour modifier un "
                        "élément existant, donne element_id ; pour en ajouter un, donne kind (classification, "
                        "entity, synthesis ou field) et name."
                    ),
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "value": {"type": "string", "description": "La nouvelle valeur proposée"},
                            "reason": {
                                "type": "string",
                                "description": "Pourquoi : l'information donnée par l'utilisateur, en une phrase",
                            },
                            "element_id": {
                                "type": "string",
                                "description": "Identifiant de l'élément à modifier (voir view_analysis)",
                            },
                            "kind": {
                                "type": "string",
                                "enum": ["classification", "entity", "synthesis", "field"],
                                "description": "Type de l'élément à ajouter (sans element_id)",
                            },
                            "name": {"type": "string", "description": "Nom de l'élément à ajouter (ex : adresse)"},
                        },
                        "required": ["value", "reason"],
                    },
                },
            },
        ]

    async def dispatch_tool(self, name: str, arguments: dict[str, Any]) -> str:
        """Exécute un outil par son nom et renvoie le résultat."""
        if self._extra and self._extra.owns(name):
            return await self._extra.dispatch(name, arguments)
        if self._reader and self._reader.owns(name):
            return self._reader.dispatch(name, arguments)
        if name == ASK_USER and self._ask_user:
            return ASK_USER_INVALID  # un appel valable ne passe pas ici : le graphe l'enregistre et s'arrête
        if name == "search_documents":
            return await self.search_documents(arguments.get("query", ""))
        if name == "read_page":
            return self.read_page(arguments.get("page_number", 0), arguments.get("document"))
        if name == "view_classifications":
            return self.view_classifications()
        if name == "view_entities":
            return self.view_entities()
        if name == "suggest_assistant":
            return self.suggest_assistant(arguments.get("question", ""))
        if name == "add_note":
            return await self.add_note(arguments.get("content", ""))
        if name == "view_analysis" and (self.has_analysis or (self._reader and self._reader.elements_available)):
            return self.view_analysis()
        if name == "propose_update":
            return await self.propose_update(
                arguments.get("value", ""),
                arguments.get("reason", ""),
                element_id=arguments.get("element_id"),
                kind=arguments.get("kind"),
                name=arguments.get("name"),
            )
        return f"Outil '{name}' inconnu."
