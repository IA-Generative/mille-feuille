"""Modèles d'entrée et de sortie, alignés champ par champ sur backend/app/schemas/.

- Sorties (`*Out`, `Dossier`, `Analyse`…) : tous les champs du backend sont typés, les valeurs
  fermées sont des enums. Un champ inconnu est ignoré ; une valeur hors enum lève une erreur pydantic.
- Entrées (`*Create`, `*In`) : mêmes validations que le backend (champs obligatoires, textes non
  vides) et champs inconnus refusés, pour détecter les fautes de frappe avant l'appel réseau.

`tests/test_contract.py` compare ces modèles à l'OpenAPI du backend (`tests/openapi.json`).
"""

from __future__ import annotations

import uuid
from datetime import date, datetime
from enum import StrEnum
from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator


class _Out(BaseModel):
    """Base des modèles de réponse."""

    model_config = ConfigDict(extra="ignore")


class _In(BaseModel):
    """Base des modèles de requête."""

    model_config = ConfigDict(extra="forbid")


# --- Enums -------------------------------------------------------------------------------------


class DossierStatus(StrEnum):
    EN_ATTENTE = "en_attente"
    EN_COURS = "en_cours"
    TERMINE = "terminé"
    ARRETE = "arrêté"
    ECHEC = "échec"

    @property
    def is_terminal(self) -> bool:
        return self in TERMINAL_STATUSES


TERMINAL_STATUSES = frozenset({DossierStatus.TERMINE, DossierStatus.ARRETE, DossierStatus.ECHEC})


class ExecutionStepKind(StrEnum):
    CLASSIFICATION = "classification"
    EXTRACTION = "extraction"
    AGENT = "agent"


class ExecutionStepStatus(StrEnum):
    EN_COURS = "en_cours"
    TERMINE = "terminé"
    ECHEC = "échec"


class ExecutionLogLevel(StrEnum):
    DEBUG = "debug"
    INFO = "info"
    WARNING = "warning"
    ERROR = "error"


class TextExtractionStatus(StrEnum):
    EN_ATTENTE = "en_attente"
    EN_COURS = "en_cours"
    TERMINE = "terminé"
    ECHEC = "échec"


class SummaryStatus(StrEnum):
    EN_ATTENTE = "en_attente"
    EN_COURS = "en_cours"
    TERMINE = "terminé"
    ECHEC = "échec"


class SuggestionStatus(StrEnum):
    EN_ATTENTE = "en_attente"
    EN_COURS = "en_cours"
    TERMINE = "terminé"
    ECHEC = "échec"


class PredictionKind(StrEnum):
    LABEL = "label"
    ENTITY = "entity"


class PredictionSource(StrEnum):
    """Méthode qui a produit la prédiction. Classification : `textual` (texte de la page : OCR, VLM, LLM) ou `visual`
    (capture comparée aux pages d'exemple des labels qui en ont). Entités : `textual` (LLM) ou `rag` (agent de
    recherche ; `gliner` : ancienne méthode)."""

    TEXTUAL = "textual"
    VISUAL = "visual"
    GLINER = "gliner"
    RAG = "rag"


class PredictionValidationStatus(StrEnum):
    VALIDE = "validé"
    CORRIGE = "corrigé"
    REJETE = "rejeté"


class EntityType(StrEnum):
    TEXTE = "texte"
    DATE = "date"
    NOMBRE = "nombre"
    BOOLEEN = "booléen"
    IDENTIFIANT = "identifiant"


class EntityNature(StrEnum):
    """Quelle extraction traite la définition : `entité` (valeur présente telle quelle, agent RAG) ou `sémantique`
    (valeur à comprendre ou à déduire, LLM)."""

    ENTITE = "entité"
    SEMANTIQUE = "sémantique"


class AgentTool(StrEnum):
    """Les identifiants de l'ancienne liste d'outils, gardés pour la compatibilité. Le champ `tools` d'un agent est
    maintenant une liste d'identifiants quelconques (outils internes, tools de serveurs MCP) : voir `Agent.tools`."""

    LECTURE_DOCUMENT = "lecture_document"
    RECHERCHE_WEB = "recherche_web"
    BASE_CONNAISSANCES = "base_connaissances"
    APPEL_AGENT = "appel_agent"
    CALCULATRICE = "calculatrice"
    VERIFICATION_COHERENCE = "verification_coherence"


# --- Entrées -----------------------------------------------------------------------------------


class EntityZone(BaseModel):
    """Zone de la page où chercher une entité : un rectangle en fractions (0 à 1) de la page, tracé sur une page d'un
    exemple de label (facultatif). Sur une page reconnue comme cette page d'exemple, la zone y est reportée."""

    model_config = ConfigDict(extra="ignore")

    example_id: uuid.UUID | None = None
    # La page de l'exemple sur laquelle la zone a été tracée ; None : la première.
    page_number: int | None = Field(default=None, ge=1)
    x0: float = Field(ge=0, le=1)
    y0: float = Field(ge=0, le=1)
    x1: float = Field(ge=0, le=1)
    y1: float = Field(ge=0, le=1)


class LabelDefinitionIn(_In):
    # Identifiant d'un label existant, pour le garder d'un enregistrement à l'autre ; absent : nouveau label.
    id: uuid.UUID | None = None
    name: str
    definition: str = ""


class ExtractionGroupIn(_In):
    """Un groupe d'extraction : des entités qui décrivent un même objet (le requérant, chaque infraction)."""

    id: uuid.UUID | None = None
    name: str = Field(max_length=100)
    instructions: str = Field(default="", max_length=4000)
    cardinality: Literal["unique", "plusieurs"] = "unique"
    # Où chercher : vaut pour toutes les entités du groupe.
    label_ids: list[uuid.UUID] = []
    zones: list[EntityZone] = Field(default_factory=list, max_length=20)


class EntityDefinitionIn(_In):
    id: uuid.UUID | None = None
    name: str
    definition: str = ""
    type: EntityType
    nature: EntityNature = EntityNature.SEMANTIQUE
    # Où chercher : les pages classées dans l'un de ces labels (aucun : tout le dossier) et, facultatif, ces zones.
    label_ids: list[uuid.UUID] = []
    zones: list[EntityZone] = Field(default_factory=list, max_length=20)
    # Champ d'un groupe d'extraction : le nom du groupe ; s'il identifie l'objet ; s'il y prend plusieurs valeurs.
    group: str | None = Field(default=None, max_length=100)
    identifies: bool = False
    multiple: bool = False


class AgentCreate(_In):
    """Agent : `prompt` obligatoire et non vide (il sert de consigne au modèle)."""

    name: str
    prompt: str = Field(min_length=1)
    # Identifiants d'outils : un tool interne (`calculatrice`, `calcul_dates`) ou un tool d'un serveur MCP. Le serveur
    # valide la liste ; `AgentTool` ne couvre plus que les anciens identifiants.
    tools: list[str] = []
    output: bool = True
    # Identifiant renvoyé par `client.models.list()` ; None = modèle par défaut du hub.
    model: str | None = None

    @field_validator("prompt")
    @classmethod
    def _prompt_not_blank(cls, value: str) -> str:
        if not value.strip():
            raise ValueError("La description (prompt) ne peut pas être vide.")
        return value


class AnalyseCreate(_In):
    name: str
    description: str = Field(min_length=1)
    # Groupes qui ont accès à l'analyse ; None : ceux de la personne qui la crée.
    group_ids: list[str] | None = Field(default=None, max_length=50)

    @field_validator("description")
    @classmethod
    def _description_not_blank(cls, value: str) -> str:
        if not value.strip():
            raise ValueError("La description ne peut pas être vide.")
        return value


class DossierCreate(_In):
    name: str
    analyse_id: uuid.UUID | None = None
    # Accès : absent = « restricted » aux groupes de la personne qui crée ; « analyse » ouvre le dossier à tous ceux
    # qui ont accès à l'analyse. `group_paths` : au moins un groupe, parmi les siens, pour un dossier restreint.
    visibility: Literal["restricted", "analyse", "personal"] | None = None
    group_paths: list[str] | None = None


class AppTokenCreate(_In):
    name: str


# --- Sorties -----------------------------------------------------------------------------------


class Page[T](_Out):
    items: list[T]
    total: int
    page: int
    page_size: int
    pages: int


class Version[T](_Out):
    id: uuid.UUID
    content: T
    created_at: datetime


class LabelExample(_Out):
    """Un document d'exemple d'un label : la classification visuelle compare les pages des dossiers à ses pages."""

    id: uuid.UUID
    name: str
    content_type: str
    size: int
    kind: Literal["image", "pdf"]
    # Nombre de pages (une capture chacune) ; None : PDF pas encore découpé.
    page_count: int | None = None
    created_at: datetime


class LabelDefinition(_Out):
    id: uuid.UUID
    name: str
    definition: str = ""
    examples: list[LabelExample] = []


class EntityDefinition(_Out):
    id: uuid.UUID
    name: str
    definition: str = ""
    type: EntityType
    nature: EntityNature = EntityNature.ENTITE
    label_ids: list[uuid.UUID] = []
    zones: list[EntityZone] = []
    group: str | None = None
    identifies: bool = False
    multiple: bool = False


class ExtractionGroup(_Out):
    id: uuid.UUID
    name: str
    instructions: str = ""
    cardinality: str = "unique"
    label_ids: list[uuid.UUID] = []
    zones: list[EntityZone] = []


class Classification(_Out):
    prompt: str
    prompt_versions: list[Version[str]]
    labels: list[LabelDefinition]
    labels_versions: list[Version[list[LabelDefinition]]]


class Extraction(_Out):
    prompt: str
    prompt_versions: list[Version[str]]
    entities: list[EntityDefinition]
    entities_versions: list[Version[list[EntityDefinition]]]
    groups: list[ExtractionGroup] = []


class Agent(_Out):
    id: uuid.UUID
    name: str
    prompt: str
    prompt_versions: list[Version[str]]
    tools: list[str]
    tools_versions: list[Version[list[str]]]
    output: bool
    output_versions: list[Version[bool]]
    model: str | None
    model_versions: list[Version[str | None]]


class StatusDefinition(_Out):
    """Un statut que peuvent prendre les dossiers d'une analyse (workflow)."""

    id: uuid.UUID
    name: str
    color: str
    position: int
    is_initial: bool
    is_final: bool


class CustomField(_Out):
    """Une colonne personnalisée du suivi d'une analyse."""

    id: str
    name: str
    definition: str = ""
    type: Literal["text", "number", "amount", "date", "boolean", "choice"]
    required: bool = False
    choices: list[str] | None = None
    currency: Literal["EUR", "USD", "GBP"] = "EUR"
    default_value: Any = None


class DueStep(_Out):
    """Un seuil d'échéance : « N jours restants ou moins » prend cette couleur."""

    days: int
    color: str


class DueThresholds(_Out):
    far_color: str = "#18753c"
    steps: list[DueStep] = []
    overdue_color: str = "#8a0000"


class DueSettings(_Out):
    default_due_days: int | None = None
    thresholds: DueThresholds


class Person(_Out):
    id: str
    name: str


class DueInfo(_Out):
    """Situation d'un dossier par rapport à son échéance, calculée par le serveur."""

    level: str
    days_left: int
    color: str | None


class DocumentSource(_Out):
    """D'où vient un fichier (courrier, guichet…). Rattachée à une analyse (catalogue), ou « tampon » : propre à un
    dossier « à ranger »."""

    id: uuid.UUID
    name: str
    description: str
    analyse_id: uuid.UUID | None
    dossier_id: uuid.UUID | None


class AnalyseListItem(_Out):
    id: uuid.UUID
    name: str
    description: str
    created_at: datetime
    created_by: str | None = None
    theme_id: uuid.UUID | None = None
    agent_count: int
    statuses: list[StatusDefinition] = []


class Analyse(_Out):
    id: uuid.UUID
    name: str
    description: str
    created_at: datetime
    created_by: str | None = None
    name_versions: list[Version[str]] = []
    description_versions: list[Version[str]] = []
    theme_id: uuid.UUID | None = None
    theme_versions: list[Version[dict[str, str | None]]] = []
    # Révision de l'analyse (« v3 ») : change à chaque modification d'un de ses éléments.
    version: str
    classification: Classification
    extraction: Extraction
    agents: list[Agent]
    statuses: list[StatusDefinition] = []
    statuses_versions: list[Version[list[StatusDefinition]]] = []
    custom_fields: list[CustomField] = []
    custom_fields_versions: list[Version[list[CustomField]]] = []
    due_settings: DueSettings | None = None
    due_settings_versions: list[Version[DueSettings]] = []


class ExecutionLog(_Out):
    id: uuid.UUID
    level: ExecutionLogLevel
    message: str
    created_at: datetime


class ExecutionStep(_Out):
    id: uuid.UUID
    kind: ExecutionStepKind
    label: str
    status: ExecutionStepStatus
    started_at: datetime
    ended_at: datetime | None
    output: str | None
    logs: list[ExecutionLog]


class BoundingBox(_Out):
    id: uuid.UUID
    document_page_id: uuid.UUID
    x_min: float
    y_min: float
    x_max: float
    y_max: float


class PredictionValidation(_Out):
    id: uuid.UUID
    validator_user_id: str
    status: PredictionValidationStatus
    corrected_value: str | None
    bounding_box: BoundingBox | None
    created_at: datetime


class PredictionPassage(_Out):
    """Le texte brut d'une page sur lequel repose une prédiction, avec son intervalle de caractères."""

    document_page_id: uuid.UUID
    text: str
    char_start: int
    char_end: int


class Prediction(_Out):
    id: uuid.UUID
    kind: PredictionKind
    name: str
    value: str
    confidence: float | None
    label_definition_id: uuid.UUID | None
    entity_definition_id: uuid.UUID | None
    source: PredictionSource
    # Entité à portée limitée : trouvée là où c'était demandé, ou ailleurs.
    in_scope: bool | None = None
    # Champ d'un groupe d'extraction : le groupe et le numéro de l'objet dans le document.
    group_name: str | None = None
    group_object: int | None = None
    # Classification à l'image : la page d'exemple reconnue.
    example_id: uuid.UUID | None = None
    example_page_number: int | None = None
    bounding_boxes: list[BoundingBox]
    validations: list[PredictionValidation]
    passages: list[PredictionPassage] = []


class DocumentPage(_Out):
    id: uuid.UUID
    page_number: int
    width: int | None
    height: int | None
    content: str | None
    has_screenshot: bool
    bounding_boxes: list[BoundingBox]
    predictions: list[Prediction]


class Summary(_Out):
    """Résumé (de document ou de dossier) ; le plus récent fait foi."""

    id: uuid.UUID
    content: str
    model: str | None
    created_at: datetime


class Document(_Out):
    id: uuid.UUID
    dossier_id: uuid.UUID
    # Date de dépôt : permet de repérer les fichiers ajoutés depuis le dernier lancement de l'analyse.
    created_at: datetime
    name: str
    size: int
    s3_key: str
    mimetype: str
    label: str | None
    text_extraction_status: TextExtractionStatus
    text_extraction_error: str | None
    file_hash: str | None
    summary_status: SummaryStatus
    summary_error: str | None
    summary: Summary | None = None
    # D'où vient le fichier ; None s'il n'a pas de source (ou si elle a été supprimée).
    source: DocumentSource | None = None
    pages: list[DocumentPage]


class Dossier(_Out):
    id: uuid.UUID
    name: str
    analyse_id: uuid.UUID | None
    analyse_version: str
    created_at: datetime
    status: DossierStatus
    started_at: datetime | None
    ended_at: datetime | None
    summary_status: SummaryStatus
    summary_error: str | None
    summary: Summary | None = None
    suggested_analyses: list[dict[str, Any]] | None = None
    suggestion_status: SuggestionStatus
    execution_steps: list[ExecutionStep]
    documents: list[Document]
    # Qui voit le dossier : « restricted » (groupes associés), « analyse » (tous ceux qui ont accès à l'analyse) ou
    # « personal » (son créateur).
    visibility: Literal["restricted", "analyse", "personal"] = "analyse"
    # Statut de workflow défini par l'analyse ; None pour un dossier « à ranger ».
    workflow_status: StatusDefinition | None = None
    closed_at: datetime | None = None
    due_at: date | None = None
    due: DueInfo | None = None
    # Clos au plus tard le jour de l'échéance ; None si la question ne se pose pas.
    closed_before_due: bool | None = None
    # Valeurs des colonnes personnalisées : {identifiant du champ: valeur}.
    custom_values: dict[str, Any] = {}
    assignee: Person | None = None
    assigned_at: datetime | None = None
    # Ce que la personne connectée peut faire sur le dossier ; None quand le serveur ne le dit pas.
    can_delete: bool | None = None
    permissions: list[str] | None = None


class AppToken(_Out):
    id: uuid.UUID
    name: str
    created_by: str
    created_at: datetime
    revoked_at: datetime | None
    last_used_at: datetime | None


class CreatedAppToken(AppToken):
    """Renvoyé à la création uniquement : `token` (en clair) n'est jamais réaffiché."""

    token: str


class LlmModel(_Out):
    id: str


class LlmModelsResponse(_Out):
    models: list[LlmModel]


# --- Jeu de référence --------------------------------------------------------------------------


class ReferenceSetVersion(_Out):
    """Une version figée du jeu de référence d'une analyse."""

    number: int
    created_at: datetime
    created_by: str
    created_by_name: str | None
    pages: int
    dossiers: int


class ReferenceSetAside(_Out):
    """Les pages vérifiées qu'une nouvelle version ne prendrait pas."""

    pending: int
    unfinished: int
    outdated: int


class ReferenceSetPreview(_Out):
    pages: int
    dossiers: int
    set_aside: ReferenceSetAside
