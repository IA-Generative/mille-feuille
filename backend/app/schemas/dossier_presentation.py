import uuid
from typing import Literal

from pydantic import BaseModel

from app.schemas.question_answer import QuestionAnswerSourceOut


class PresentationClassificationOut(BaseModel):
    label: str
    # 0-100 ; absente quand la classification n'en donne pas.
    confidence: int | None = None


class PresentationEntityOut(BaseModel):
    name: str
    value: str
    # La page d'où vient la valeur.
    page: int | None = None


class PresentationValueOut(BaseModel):
    name: str
    value: str
    page: int | None = None
    # La valeur est « à revoir ».
    review: bool = False


class PresentationObjectOut(BaseModel):
    """Un objet d'un groupe d'extraction (une infraction, le requérant) : les valeurs qui vont ensemble."""

    # Numéro de l'objet dans son document, comme dans les résultats.
    number: int
    # Le document, quand le groupe en couvre plusieurs.
    document: str | None = None
    values: list[PresentationValueOut]


class PresentationGroupOut(BaseModel):
    name: str
    # Un seul objet attendu : il se présente sans numéro.
    single: bool
    objects: list[PresentationObjectOut]


class PresentationAgentOut(BaseModel):
    name: str
    output: str


class PresentationDocumentOut(BaseModel):
    id: uuid.UUID
    name: str
    label: str | None = None
    page_count: int


class SuggestedQuestionOut(BaseModel):
    """Une question dont la réponse est déjà prête : elle s'affiche sans attendre le modèle, avec ses sources."""

    id: uuid.UUID
    question: str
    answer: str
    sources: list[QuestionAnswerSourceOut] = []


class DossierPresentationOut(BaseModel):
    """Ce que la conversation montre en tête : l'essentiel du dossier, le détail à un clic.

    `status` : `pending` (l'analyse tourne), `ready`, `failed`, ou `idle` (pas encore lancée ou arrêtée : rien à
    montrer)."""

    status: Literal["idle", "pending", "ready", "failed"]
    # Le résumé ou les réponses prêtes se calculent encore : la page recharge la présentation jusqu'à ce que tout
    # y soit.
    refreshing: bool = False
    error: str | None = None
    dossier_name: str
    summary: str | None = None
    # Le résumé n'a pas pu être généré : la raison, pour proposer de réessayer.
    summary_error: str | None = None
    classification: PresentationClassificationOut | None = None
    # Les valeurs hors groupe ; celles d'un groupe sont dans `groups`, par objet.
    entities: list[PresentationEntityOut] = []
    groups: list[PresentationGroupOut] = []
    agents: list[PresentationAgentOut] = []
    documents: list[PresentationDocumentOut] = []
    suggestions: list[SuggestedQuestionOut] = []
