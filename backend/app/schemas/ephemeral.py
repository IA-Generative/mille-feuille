import uuid
from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field, field_validator

from app.models.document_page import PredictionSource
from app.models.dossier import DossierStatus
from app.schemas.analyse import AgentCreate, AnalyseOut, EntityDefinitionIn, LabelDefinitionIn
from app.schemas.dossier import DossierOut


class EphemeralAnalyseCreate(BaseModel):
    name: str = Field(examples=["Analyse CNI + justificatif"])
    description: str = ""
    # False par défaut : purgée au TTL comme le reste de la ressource
    # éphémère. True = conservée indéfiniment, comme une Analyse classique.
    persist: bool = Field(
        default=False,
        description="False (défaut) : purgée automatiquement une fois son TTL écoulé, comme tout le reste de "
        "l'API éphémère. True : conservée indéfiniment, comme une Analyse classique de la plateforme.",
    )
    classification_prompt: str = ""
    multi_label: bool = Field(default=False, description="True : plusieurs labels possibles par page (sinon un seul).")
    labels: list[LabelDefinitionIn] = []
    extraction_prompt: str = ""
    entities: list[EntityDefinitionIn] = []
    agents: list[AgentCreate] = Field(
        default=[],
        description="Chaque agent est créé en une seule fois avec l'analyse - pas d'étape séparée "
        "contrairement au flux de création standard de la plateforme (POST /api/analyses puis PUT/POST par champ).",
    )

    @field_validator("name")
    @classmethod
    def _name_must_not_be_blank(cls, value: str) -> str:
        if not value.strip():
            raise ValueError("Le nom ne peut pas être vide.")
        return value


class EphemeralAnalyseCreated(BaseModel):
    analyse_id: uuid.UUID = Field(description="À réutiliser tel quel dans le flux A (.../analyses/{id}/runs).")


class EphemeralAnalyseOut(AnalyseOut):
    """AnalyseOut + les métadonnées propres à l'analyse éphémère
    (analyse_ephemere) - expires_at suit le TTL du dernier run l'ayant
    utilisée (voir docs/ephemeral-api.md, section "Principe du TTL")."""

    persist: bool
    expires_at: datetime | None = Field(
        description="NULL tant qu'aucun run n'a référencé cette analyse et n'est arrivé à son terme, ou si "
        "persist=True. Sinon : date/heure de fin du dernier run terminé qui l'a utilisée, plus son ttl_hours."
    )


class EphemeralRunCreated(BaseModel):
    run_id: uuid.UUID = Field(description="À utiliser avec GET/POST .../stop/DELETE /api/ephemeral/runs/{id}.")


class EphemeralRunOut(DossierOut):
    """DossierOut + les métadonnées propres au run éphémère (dossier_ephemere)
    - expires_at reste `None` tant que le run n'a pas atteint un état
    terminal (voir docs/ephemeral-api.md, section "Principe du TTL")."""

    persist: bool
    ttl_hours: int | None = Field(description="Valeur effective utilisée pour ce run (défaut 24h, max 17520h).")
    expires_at: datetime | None = Field(
        description="NULL tant que le run est en_attente/en_cours (le TTL démarre à la fin de l'analyse, pas à "
        "la création), ou si persist=True. Sinon : ended_at + ttl_hours, figé une fois calculé."
    )


class EphemeralLabelResult(BaseModel):
    prediction_id: uuid.UUID = Field(description="À réutiliser dans POST /ephemeral/runs/{run_id}/feedback.")
    name: str
    confidence: float | None
    source: PredictionSource = Field(
        description="`textual` : texte de la page (OCR, VLM, LLM). `visual` : apparence de la page (CLIP). Chaque "
        "page reçoit les deux : une page peut avoir un label de chaque source."
    )


class EphemeralClassifiedPage(BaseModel):
    page_number: int
    page_id: uuid.UUID = Field(
        description="À utiliser dans GET /api/ephemeral/runs/{run_id}/pages/{page_id}/screenshot pour lire l'image de "
        "la page."
    )
    has_screenshot: bool
    labels: list[EphemeralLabelResult] = Field(
        description="Un seul label en mono-label ; un ou plusieurs en multi-label ; vide si la page n'a pas (encore) "
        "été classée."
    )


class EphemeralClassifiedDocument(BaseModel):
    name: str
    pages: list[EphemeralClassifiedPage]


class EphemeralClassificationOut(BaseModel):
    run_id: uuid.UUID
    status: DossierStatus
    error: str | None = Field(description="Message de l'étape en échec, si le run a échoué.")
    expires_at: datetime | None
    documents: list[EphemeralClassifiedDocument]


class EphemeralBox(BaseModel):
    """Rectangle sur la page, coordonnées normalisées (0 à 1, origine en haut à gauche) : à multiplier par la largeur
    et la hauteur de l'image de la page."""

    x_min: float
    y_min: float
    x_max: float
    y_max: float


class EphemeralPassage(BaseModel):
    """Le texte brut de la page sur lequel repose une valeur, et son intervalle de caractères dans le contenu de la
    page : `text == content[char_start:char_end]`."""

    text: str
    char_start: int
    char_end: int


class EphemeralEntityResult(BaseModel):
    prediction_id: uuid.UUID = Field(description="À réutiliser dans POST /ephemeral/runs/{run_id}/feedback.")
    name: str
    value: str
    confidence: float | None
    source: PredictionSource = Field(
        description="`textual` : extraite par le LLM. `rag` : extraite par un agent qui cherche les passages proches "
        "de la définition. `gliner` : ancienne méthode (GLiNER2.5), présente dans les anciens résultats. Chaque page "
        "reçoit les deux : une même entité peut apparaître avec chaque source."
    )
    in_scope: bool | None = Field(
        default=None,
        description="Entité limitée à des labels ou des zones : trouvée là où demandé (true) ou ailleurs (false).",
    )
    group_name: str | None = Field(default=None, description="Groupe d'extraction de l'entité, si elle en a un.")
    group_object: int | None = Field(
        default=None, description="Numéro de l'objet dans le document : les valeurs de même numéro vont ensemble."
    )
    pages: list[int] = Field(description="Toutes les pages sur lesquelles l'entité a été trouvée.")
    boxes: list[EphemeralBox] = Field(
        default=[],
        description="Où la valeur se trouve **sur cette page** : un rectangle par ligne qu'elle couvre, serré autour "
        "de ses mots. Vide si la valeur n'a pas pu être localisée (page sans texte positionné, valeur reformatée "
        "par le LLM).",
    )
    passages: list[EphemeralPassage] = Field(
        default=[],
        description="Le texte brut de **cette page** sur lequel repose la valeur, avec son intervalle de caractères "
        "(span). Utile pour une valeur sémantique, reformulée par le LLM : la valeur n'est alors pas dans le texte, "
        "mais son passage l'est.",
    )


class EphemeralExtractedPage(BaseModel):
    page_number: int
    page_id: uuid.UUID = Field(
        description="À utiliser dans GET /api/ephemeral/runs/{run_id}/pages/{page_id}/screenshot pour lire l'image de "
        "la page, sur laquelle les `boxes` des entités se dessinent."
    )
    has_screenshot: bool
    entities: list[EphemeralEntityResult]


class EphemeralExtractedDocument(BaseModel):
    name: str
    pages: list[EphemeralExtractedPage]


class DossierExtractionGroupOut(BaseModel):
    """Un groupe d'extraction de l'analyse du dossier et ses champs, dans l'ordre : de quoi ranger les valeurs par objet
    et montrer les champs restés vides."""

    name: str
    cardinality: str
    fields: list[str]


class DossierExtractedDocument(BaseModel):
    """Entités d'un document de dossier, page par page, avec leurs zones (GET /api/dossiers/{id}/extractions). Même
    découpage que le résultat d'un run éphémère, plus l'id du document : l'image d'une page se lit avec
    GET /api/dossiers/{id}/documents/{document_id}/pages/{page_id}/screenshot."""

    id: uuid.UUID
    name: str
    pages: list[EphemeralExtractedPage]


class EphemeralExtractionOut(BaseModel):
    run_id: uuid.UUID
    status: DossierStatus
    error: str | None = Field(description="Message de l'étape en échec, si le run a échoué.")
    expires_at: datetime | None
    documents: list[EphemeralExtractedDocument]


class EphemeralRunSummary(BaseModel):
    """Une ligne de la liste des runs de l'appelant : de quoi les retrouver, pas leur contenu."""

    id: uuid.UUID
    kind: Literal["classification", "extraction", "both", "analyse"] = Field(
        description="`classification` / `extraction` : run à une seule étape (flux C) ; `both` : classification et "
        "extraction en un seul run ; `analyse` : pipeline complet."
    )
    status: DossierStatus
    documents: list[str] = Field(description="Noms des documents du run.")
    persist: bool
    created_at: datetime
    ended_at: datetime | None
    expires_at: datetime | None = Field(description="NULL si persist=True ou tant que le run n'est pas terminé.")
