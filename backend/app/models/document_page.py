import enum
import uuid
from dataclasses import dataclass
from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import Boolean, Column, Computed, Enum, Float, ForeignKey, Integer, String, Table, Text
from sqlalchemy.dialects.postgresql import JSONB, TSVECTOR
from sqlalchemy.dialects.postgresql import UUID as PG_UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base, TimestampMixin, UUIDMixin

if TYPE_CHECKING:
    from app.models.analyse import EntityDefinition, LabelDefinition
    from app.models.dossier import DossierDocument
    from app.models.dossier_analysis import AnalysisElement


class PredictionKind(enum.StrEnum):
    LABEL = "label"
    ENTITY = "entity"


class PredictionSource(enum.StrEnum):
    """Quelle méthode a produit la prédiction. Classification : `textual` (texte de la page : OCR + description VLM +
    LLM) ou `visual` (apparence de la capture, CLIP). Entités : `textual` (LLM) ou `rag` (agent qui cherche, par
    RAG, les passages proches de la définition). `gliner` : ancienne méthode (GLiNER2.5), conservée pour les résultats
    déjà produits. Les méthodes tournent toutes sur chaque page."""

    TEXTUAL = "textual"
    VISUAL = "visual"
    GLINER = "gliner"
    RAG = "rag"


class PredictionValidationStatus(enum.StrEnum):
    VALIDATED = "validé"
    CORRECTED = "corrigé"
    REJECTED = "rejeté"


# Une prédiction peut couvrir plusieurs pages/zones : une classification
# n'en a qu'une (le "simplement liée à une page" reste vrai en pratique),
# mais une entité extraite peut s'étendre sur plusieurs pages, ou n'être
# précisément localisée que par un ensemble de bbox. Tables d'association
# pures (pas de classe mappée dédiée) : la relation n'a pas d'attribut
# propre, juste les deux FK.
prediction_pages = Table(
    "prediction_pages",
    Base.metadata,
    Column(
        "prediction_id",
        PG_UUID(as_uuid=True),
        ForeignKey("document_predictions.id", ondelete="CASCADE"),
        primary_key=True,
    ),
    Column(
        "document_page_id", PG_UUID(as_uuid=True), ForeignKey("document_pages.id", ondelete="CASCADE"), primary_key=True
    ),
)

prediction_bounding_boxes = Table(
    "prediction_bounding_boxes",
    Base.metadata,
    Column(
        "prediction_id",
        PG_UUID(as_uuid=True),
        ForeignKey("document_predictions.id", ondelete="CASCADE"),
        primary_key=True,
    ),
    Column(
        "bounding_box_id", PG_UUID(as_uuid=True), ForeignKey("bounding_boxes.id", ondelete="CASCADE"), primary_key=True
    ),
)


class DocumentPage(UUIDMixin, TimestampMixin, Base):
    __tablename__ = "document_pages"

    dossier_document_id: Mapped[uuid.UUID] = mapped_column(
        PG_UUID(as_uuid=True), ForeignKey("dossier_documents.id", ondelete="CASCADE"), nullable=False, index=True
    )
    page_number: Mapped[int] = mapped_column(Integer, nullable=False)
    width: Mapped[int | None] = mapped_column(Integer, nullable=True)
    height: Mapped[int | None] = mapped_column(Integer, nullable=True)
    # Contenu textuel de la page (OCR / extraction de texte).
    content: Mapped[str | None] = mapped_column(Text, nullable=True)
    # Calculé par la base pour la recherche à travers les dossiers (#642) ; jamais chargé avec la page.
    search_vector: Mapped[str | None] = mapped_column(
        TSVECTOR,
        Computed(
            "tsvector_concat(to_tsvector('french_unaccent'::regconfig, left(content, 100000)), "
            "to_tsvector('simple_unaccent'::regconfig, left(content, 100000)))",
            persisted=True,
        ),
        nullable=True,
        deferred=True,
    )
    # Clé S3 d'une capture de la page (rendue par le worker) - jamais une
    # URL S3 signée exposée telle quelle : le frontend passe toujours par
    # GET /api/dossiers/.../pages/{id}/screenshot, qui la relaie.
    screenshot_key: Mapped[str | None] = mapped_column(String, nullable=True)

    @property
    def has_screenshot(self) -> bool:
        return self.screenshot_key is not None

    document: Mapped["DossierDocument"] = relationship(back_populates="pages")
    # Toutes les prédictions qui couvrent cette page (voir prediction_pages
    # ci-dessus) : pas de cascade delete-orphan ici, une prédiction peut
    # appartenir à plusieurs pages donc "orpheline" n'a pas de sens univoque.
    predictions: Mapped[list["DocumentPrediction"]] = relationship(
        secondary=prediction_pages, back_populates="pages", order_by="DocumentPrediction.created_at"
    )
    # Une page peut porter plusieurs zones (une par prédiction, potentiellement
    # d'autres plus tard) : la bbox est donc sa propre table rattachée à la
    # page plutôt que des colonnes plates dupliquées sur chaque table qui en
    # a besoin (prédiction, validation...).
    bounding_boxes: Mapped[list["BoundingBox"]] = relationship(
        back_populates="page", cascade="all, delete-orphan", order_by="BoundingBox.created_at"
    )
    # Texte de la page avec sa position (voir PageTextBox) : jamais chargé avec la page, lu via sa propre route.
    text_boxes: Mapped[list["PageTextBox"]] = relationship(
        back_populates="page", cascade="all, delete-orphan", passive_deletes=True, order_by="PageTextBox.position"
    )


class BoundingBox(UUIDMixin, TimestampMixin, Base):
    """Zone normalisée (0-1, origine en haut à gauche) sur une page. Toujours
    rattachée à une DocumentPage ; une prédiction ou une validation qui en a
    une la référence par un ensemble (prediction_bounding_boxes) plutôt que
    d'en porter les coordonnées elle-même."""

    __tablename__ = "bounding_boxes"

    document_page_id: Mapped[uuid.UUID] = mapped_column(
        PG_UUID(as_uuid=True), ForeignKey("document_pages.id", ondelete="CASCADE"), nullable=False, index=True
    )
    x_min: Mapped[float] = mapped_column(Float, nullable=False)
    y_min: Mapped[float] = mapped_column(Float, nullable=False)
    x_max: Mapped[float] = mapped_column(Float, nullable=False)
    y_max: Mapped[float] = mapped_column(Float, nullable=False)

    page: Mapped["DocumentPage"] = relationship(back_populates="bounding_boxes")


class PageTextBox(UUIDMixin, TimestampMixin, Base):
    """Un fragment de texte (une ligne, ou un mot isolé en OCR) de la page, avec sa position : coordonnées
    normalisées comme BoundingBox, et intervalle `[char_start, char_end)` dans `DocumentPage.content` (NULL quand le
    fragment n'a pas pu être retrouvé dans le contenu, typiquement en OCR). `words` détaille les mots du fragment avec
    les mêmes champs : une valeur extraite (span de caractères) se localise donc au mot près. Table séparée de
    `bounding_boxes` : il y en a des centaines par page et elles ne doivent pas se retrouver dans les réponses qui
    listent les zones de la page."""

    __tablename__ = "page_text_boxes"

    document_page_id: Mapped[uuid.UUID] = mapped_column(
        PG_UUID(as_uuid=True), ForeignKey("document_pages.id", ondelete="CASCADE"), nullable=False, index=True
    )
    # Ordre de lecture dans la page.
    position: Mapped[int] = mapped_column(Integer, nullable=False)
    text: Mapped[str] = mapped_column(Text, nullable=False)
    x_min: Mapped[float] = mapped_column(Float, nullable=False)
    y_min: Mapped[float] = mapped_column(Float, nullable=False)
    x_max: Mapped[float] = mapped_column(Float, nullable=False)
    y_max: Mapped[float] = mapped_column(Float, nullable=False)
    char_start: Mapped[int | None] = mapped_column(Integer, nullable=True)
    char_end: Mapped[int | None] = mapped_column(Integer, nullable=True)
    # [{"text", "x_min", "y_min", "x_max", "y_max", "char_start", "char_end"}, ...]
    words: Mapped[list[dict]] = mapped_column(JSONB, nullable=False, default=list)

    page: Mapped["DocumentPage"] = relationship(back_populates="text_boxes")


class PageVerification(UUIDMixin, TimestampMixin, Base):
    """Une personne dit qu'une page est **vérifiée en entier** (tout ce qu'il fallait y trouver y est), ou retire cette
    mention. En ajout seul : la dernière ligne d'une page fait foi, les précédentes sont son historique. C'est ce qui
    permet de mesurer ce que le modèle a manqué (jeu de référence)."""

    __tablename__ = "page_verifications"

    document_page_id: Mapped[uuid.UUID] = mapped_column(
        PG_UUID(as_uuid=True), ForeignKey("document_pages.id", ondelete="CASCADE"), nullable=False, index=True
    )
    verified: Mapped[bool] = mapped_column(Boolean, nullable=False)
    user_id: Mapped[str] = mapped_column(String, nullable=False)
    # Version de l'analyse du dernier lancement du dossier au moment de la décision.
    analyse_version: Mapped[str | None] = mapped_column(String, nullable=True)
    # Ce que la vérification couvre (voir services/verification_coverage.py) :
    # {"labels": {id: empreinte}, "entities": {id: empreinte}}. NULL : retrait, ou vérification d'avant ce relevé.
    coverage: Mapped[dict | None] = mapped_column(JSONB(none_as_null=True), nullable=True)


class AskedZone(UUIDMixin, TimestampMixin, Base):
    """Où une entité a été **demandée** sur une page lors de la dernière extraction : les zones de sa définition,
    recalées sur la page quand elle a été reconnue (`carried`), sinon telles que tracées. Remplacées à chaque
    extraction du dossier."""

    __tablename__ = "asked_zones"

    document_page_id: Mapped[uuid.UUID] = mapped_column(
        PG_UUID(as_uuid=True), ForeignKey("document_pages.id", ondelete="CASCADE"), nullable=False, index=True
    )
    definition_id: Mapped[uuid.UUID | None] = mapped_column(PG_UUID(as_uuid=True), nullable=True)
    definition_name: Mapped[str] = mapped_column(String, nullable=False)
    carried: Mapped[bool] = mapped_column(Boolean, nullable=False)
    # Rectangles {x0, y0, x1, y1} en fractions de la page.
    rects: Mapped[list[dict]] = mapped_column(JSONB, nullable=False)


def carrying_element(elements: list["AnalysisElement"]) -> "AnalysisElement | None":
    """Parmi les éléments qui portent une prédiction (l'original et ses copies de relance), celui qui fait foi : le
    dernier de la chaîne, qu'aucun autre n'a repris. Ses versions contiennent tout l'historique."""
    by_id = {element.id: element for element in elements}
    superseded = {element.origin_element_id for element in by_id.values()}
    tips = [element for element in by_id.values() if element.id not in superseded]
    return max(tips, key=lambda element: element.created_at, default=None)


class DocumentPrediction(UUIDMixin, TimestampMixin, Base):
    __tablename__ = "document_predictions"

    kind: Mapped[PredictionKind] = mapped_column(Enum(PredictionKind, name="prediction_kind"), nullable=False)
    # Nom du label/de l'entité prédite (ex: "CNI", "nom") - texte libre
    # plutôt qu'uniquement une FK vers LabelDefinition/EntityDefinition : la
    # prédiction doit survivre même si la définition est ensuite modifiée ou
    # supprimée (SET NULL). Quand la définition existe encore, le lien ci-
    # dessous permet de remonter à sa description/son type.
    name: Mapped[str] = mapped_column(String, nullable=False)
    value: Mapped[str] = mapped_column(Text, nullable=False)
    confidence: Mapped[float | None] = mapped_column(Float, nullable=True)
    source: Mapped[PredictionSource] = mapped_column(
        Enum(PredictionSource, name="prediction_source"),
        nullable=False,
        default=PredictionSource.TEXTUAL,
        server_default=PredictionSource.TEXTUAL.name,
    )
    # kind == LABEL :
    label_definition_id: Mapped[uuid.UUID | None] = mapped_column(
        PG_UUID(as_uuid=True), ForeignKey("label_definitions.id", ondelete="SET NULL"), nullable=True
    )
    # kind == ENTITY :
    entity_definition_id: Mapped[uuid.UUID | None] = mapped_column(
        PG_UUID(as_uuid=True), ForeignKey("entity_definitions.id", ondelete="SET NULL"), nullable=True
    )
    # kind == LABEL, source == VISUAL : la page d'exemple du label à laquelle la page ressemble le plus. L'extraction
    # y lit les zones tracées sur cette page d'exemple et les reporte sur la page du dossier.
    example_id: Mapped[uuid.UUID | None] = mapped_column(
        PG_UUID(as_uuid=True), ForeignKey("label_examples.id", ondelete="SET NULL"), nullable=True
    )
    example_page_number: Mapped[int | None] = mapped_column(Integer, nullable=True)
    # kind == ENTITY, définition limitée à des labels ou des zones : trouvée là où c'était demandé (True) ou ailleurs
    # dans le dossier (False). NULL : la définition ne demandait rien de particulier.
    in_scope: Mapped[bool | None] = mapped_column(Boolean, nullable=True)
    # Champ d'un groupe d'extraction : le groupe, et le numéro de l'objet dans le document (« Infraction 2 »).
    group_name: Mapped[str | None] = mapped_column(String, nullable=True)
    group_object: Mapped[int | None] = mapped_column(Integer, nullable=True)

    label_definition: Mapped["LabelDefinition | None"] = relationship()
    entity_definition: Mapped["EntityDefinition | None"] = relationship()
    # Une classification n'aura jamais qu'une page/bbox (l'ensemble fait
    # simplement un seul élément) ; une entité peut s'étendre sur plusieurs
    # pages ou n'être localisée que par plusieurs zones.
    pages: Mapped[list["DocumentPage"]] = relationship(
        secondary=prediction_pages, back_populates="predictions", order_by="DocumentPage.page_number"
    )
    bounding_boxes: Mapped[list["BoundingBox"]] = relationship(
        secondary=prediction_bounding_boxes, order_by="BoundingBox.created_at"
    )
    # Les passages de texte sur lesquels repose la prédiction (extraction sémantique : texte brut et span).
    passages: Mapped[list["PredictionPassage"]] = relationship(
        lazy="selectin", order_by="PredictionPassage.created_at", cascade="all, delete-orphan", passive_deletes=True
    )
    # Éléments de l'analyse de dossier produits par cette prédiction (#112) :
    # leurs versions portent l'historique de validation humaine (#120).
    analysis_elements: Mapped[list["AnalysisElement"]] = relationship("AnalysisElement", viewonly=True)
    # Ceux dont une version vient d'elle : la copie faite par une relance ne garde pas `source_prediction_id`, mais
    # ses versions gardent leur prédiction.
    version_elements: Mapped[list["AnalysisElement"]] = relationship(
        "AnalysisElement",
        secondary="analysis_element_versions",
        primaryjoin="DocumentPrediction.id == AnalysisElementVersion.prediction_id",
        secondaryjoin="AnalysisElementVersion.element_id == AnalysisElement.id",
        viewonly=True,
    )

    @property
    def validations(self) -> list["PredictionValidationView"]:
        """Historique de validation humaine de la prédiction, au format de
        l'ancienne table ``prediction_validations`` (issue #120) : calculé à
        partir des versions d'instructeur des éléments d'analyse. Les
        chargements (selectinload) doivent inclure analysis_elements ->
        versions -> bounding_box."""
        element = carrying_element([*self.analysis_elements, *self.version_elements])
        views = [
            PredictionValidationView.from_version(self.id, element, version)
            for version in (element.versions if element is not None else [])
            if version.validation_status
        ]
        return sorted(views, key=lambda view: (view.created_at, view.version_number))


class PredictionPassage(UUIDMixin, TimestampMixin, Base):
    """Un passage du texte d'une page sur lequel repose une prédiction : le texte brut, tel qu'il est dans la page, et
    son intervalle de caractères [char_start, char_end[ dans `document_pages.content`. Une prédiction a un passage par
    endroit où elle est établie (une entité sémantique peut en avoir sur plusieurs pages) ; ses bbox sont celles
    des lignes qu'ils couvrent."""

    __tablename__ = "prediction_passages"

    prediction_id: Mapped[uuid.UUID] = mapped_column(
        PG_UUID(as_uuid=True), ForeignKey("document_predictions.id", ondelete="CASCADE"), nullable=False, index=True
    )
    document_page_id: Mapped[uuid.UUID] = mapped_column(
        PG_UUID(as_uuid=True), ForeignKey("document_pages.id", ondelete="CASCADE"), nullable=False, index=True
    )
    text: Mapped[str] = mapped_column(Text, nullable=False)
    char_start: Mapped[int] = mapped_column(Integer, nullable=False)
    char_end: Mapped[int] = mapped_column(Integer, nullable=False)


class PredictionValidation(UUIDMixin, TimestampMixin, Base):
    """Historique de validation humaine d'une prédiction : chaque ligne est un
    événement (validation, correction ou rejet), jamais modifiée après coup -
    la dernière ligne fait foi, comme le versioning de FieldVersion. Une
    correction de zone crée sa propre BoundingBox (jamais de mutation de
    celle de la prédiction d'origine) pour garder l'historique intact."""

    __tablename__ = "prediction_validations"

    prediction_id: Mapped[uuid.UUID] = mapped_column(
        PG_UUID(as_uuid=True), ForeignKey("document_predictions.id", ondelete="CASCADE"), nullable=False, index=True
    )
    bounding_box_id: Mapped[uuid.UUID | None] = mapped_column(
        PG_UUID(as_uuid=True), ForeignKey("bounding_boxes.id", ondelete="SET NULL"), nullable=True
    )
    validator_user_id: Mapped[str] = mapped_column(String, nullable=False)
    status: Mapped[PredictionValidationStatus] = mapped_column(
        Enum(PredictionValidationStatus, name="prediction_validation_status"), nullable=False
    )
    corrected_value: Mapped[str | None] = mapped_column(Text, nullable=True)

    bounding_box: Mapped["BoundingBox | None"] = relationship(foreign_keys=[bounding_box_id])


@dataclass
class PredictionValidationView:
    """Une validation de prédiction vue à travers une version d'élément
    d'analyse : mêmes champs que PredictionValidation (le contrat de l'API ne
    change pas)."""

    id: uuid.UUID
    prediction_id: uuid.UUID
    validator_user_id: str
    status: PredictionValidationStatus
    corrected_value: str | None
    bounding_box: "BoundingBox | None"
    created_at: datetime
    version_number: int

    @classmethod
    def from_version(cls, prediction_id: uuid.UUID, element: "AnalysisElement", version) -> "PredictionValidationView":
        status = PredictionValidationStatus(version.validation_status)
        corrected = None
        if status == PredictionValidationStatus.CORRECTED:
            # Valeur texte : « label » d'une classification, « value » d'une entité.
            corrected = str(version.value.get("label", version.value.get("value", "")))
        return cls(
            id=version.id,
            prediction_id=prediction_id,
            validator_user_id=version.author_id or "",
            status=status,
            corrected_value=corrected,
            bounding_box=version.bounding_box,
            created_at=version.created_at,
            version_number=version.version_number,
        )
