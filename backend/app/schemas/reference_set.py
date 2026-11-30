import uuid
from datetime import datetime
from typing import Literal

from pydantic import BaseModel


class ReferenceSetVersionOut(BaseModel):
    number: int
    created_at: datetime
    created_by: str
    created_by_name: str | None
    # Ce qu'il en reste : les pages d'un dossier supprimé depuis n'y sont plus.
    pages: int
    dossiers: int


class ReferenceSetAsideOut(BaseModel):
    """Les pages vérifiées qu'une nouvelle version ne prendrait pas, et pourquoi."""

    # Un résultat y attend une décision.
    pending: int
    # L'analyse du dossier n'a pas fini sa classification ou son extraction.
    unfinished: int
    # La vérification ne couvre aucune des classes et entités en cours.
    outdated: int


class ReferenceSetPreviewOut(BaseModel):
    pages: int
    dossiers: int
    set_aside: ReferenceSetAsideOut


MeasureStatus = Literal["en_cours", "terminée", "incomplète", "arrêtée", "échec"]
ErrorType = Literal["missed", "extra", "wrong"]


class ReferenceScoreOut(BaseModel):
    """Les comptes d'une classe ou d'une entité sur les pages qui la couvrent."""

    id: uuid.UUID
    kind: Literal["classification", "entity"]
    name: str
    # Change quand sa définition ou son type est modifié.
    revision: str
    # Faux : aucune page de la mesure ne la couvre, il n'y a rien à mesurer.
    covered: bool
    right: int
    extra: int
    missed: int


class ReferenceMeasureOut(BaseModel):
    id: uuid.UUID
    analyse_version: str
    status: MeasureStatus
    models: list[str]
    created_at: datetime
    created_by_name: str | None
    finished_at: datetime | None
    # Pages à traiter et traitées, toutes étapes confondues.
    total: int
    done: int
    # Pages qu'un modèle n'a pas pu traiter : elles ne comptent pas.
    failed_pages: int
    input_tokens: int
    output_tokens: int
    # Vide tant que la mesure n'est pas allée au bout.
    scores: list[ReferenceScoreOut]


class ReferenceErrorOut(BaseModel):
    id: str
    type: ErrorType
    name: str
    expected: str | None
    found: str | None
    # Pour ouvrir la page dans la liseuse.
    dossier_id: uuid.UUID
    document_id: uuid.UUID
    document_name: str
    page: int
    # Face à une autre mesure : « new », « solved » ou « still ».
    status: Literal["new", "solved", "still"] | None = None


class ReferenceErrorCountsOut(BaseModel):
    new: int = 0
    solved: int = 0
    still: int = 0


class ReferenceErrorsOut(BaseModel):
    items: list[ReferenceErrorOut]
    total: int
    # Erreurs sur des pages de dossiers que la personne ne voit pas : comptées, jamais montrées.
    hidden: int
    counts: ReferenceErrorCountsOut | None = None


class InternalMeasureInputOut(BaseModel):
    """Ce qu'un worker lit pour une étape de mesure : les définitions au lancement et les pages, par dossier, à la
    forme d'un dossier."""

    definitions: dict
    dossiers: list[dict]
    stopped: bool


class InternalMeasurePredictionIn(BaseModel):
    page_id: uuid.UUID
    kind: Literal["label", "entity"]
    definition_id: uuid.UUID | None = None
    value: str
    source: str = "textual"
    page_ids: list[uuid.UUID] = []
    example_id: uuid.UUID | None = None
    example_page_number: int | None = None


class InternalMeasureProgressIn(BaseModel):
    stage: Literal["classification", "extraction"]
    page_ids: list[uuid.UUID] = []
    failed: bool = False


class InternalMeasureStopOut(BaseModel):
    stop: bool


class InternalMeasureStageIn(BaseModel):
    models: list[str] = []
    # Faux : l'étape s'est arrêtée sur une erreur, la mesure échoue.
    succeeded: bool = True
