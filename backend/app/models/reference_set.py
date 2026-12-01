"""Jeu de référence d'une analyse (#743) : des versions figées de pages vérifiées en entier, avec ce qu'il fallait y
trouver. Les résultats attendus sont **copiés** : continuer d'annoter ne change pas une version. Les pages, elles, sont
désignées : supprimer un dossier les retire de toutes les versions (suppression en cascade)."""

import uuid
from datetime import datetime

from sqlalchemy import Boolean, DateTime, ForeignKey, Integer, String, Text, UniqueConstraint
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.dialects.postgresql import UUID as PG_UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base, TimestampMixin, UUIDMixin
from app.models.encrypted import EncryptedString


class ReferenceSetVersion(UUIDMixin, TimestampMixin, Base):
    __tablename__ = "reference_set_versions"
    __table_args__ = (UniqueConstraint("analyse_id", "number", name="uq_reference_set_versions_analyse_id_number"),)

    analyse_id: Mapped[uuid.UUID] = mapped_column(
        PG_UUID(as_uuid=True), ForeignKey("analyses.id", ondelete="CASCADE"), nullable=False, index=True
    )
    number: Mapped[int] = mapped_column(Integer, nullable=False)
    created_by: Mapped[str] = mapped_column(String, nullable=False)
    created_by_name: Mapped[str | None] = mapped_column(EncryptedString, nullable=True)
    # Les résultats attendus des champs de groupe disent leur objet (versions figées depuis #783).
    has_objects: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False, server_default="false")

    pages: Mapped[list["ReferenceSetPage"]] = relationship(cascade="all, delete-orphan", passive_deletes=True)


class ReferenceSetPage(UUIDMixin, TimestampMixin, Base):
    __tablename__ = "reference_set_pages"
    __table_args__ = (UniqueConstraint("version_id", "document_page_id", name="uq_reference_set_pages_page"),)

    version_id: Mapped[uuid.UUID] = mapped_column(
        PG_UUID(as_uuid=True), ForeignKey("reference_set_versions.id", ondelete="CASCADE"), nullable=False, index=True
    )
    document_page_id: Mapped[uuid.UUID] = mapped_column(
        PG_UUID(as_uuid=True), ForeignKey("document_pages.id", ondelete="CASCADE"), nullable=False, index=True
    )
    # Les classes et entités pour lesquelles la page est complète : {"labels": {id: empreinte}, "entities": {...}}.
    coverage: Mapped[dict] = mapped_column(JSONB, nullable=False)

    results: Mapped[list["ReferenceSetResult"]] = relationship(cascade="all, delete-orphan", passive_deletes=True)


class ReferenceSetResult(UUIDMixin, TimestampMixin, Base):
    """Un résultat attendu sur une page : une classe, ou la valeur d'une entité."""

    __tablename__ = "reference_set_results"

    page_id: Mapped[uuid.UUID] = mapped_column(
        PG_UUID(as_uuid=True), ForeignKey("reference_set_pages.id", ondelete="CASCADE"), nullable=False, index=True
    )
    # « label » ou « entity ».
    kind: Mapped[str] = mapped_column(String, nullable=False)
    definition_id: Mapped[uuid.UUID] = mapped_column(PG_UUID(as_uuid=True), nullable=False)
    definition_name: Mapped[str] = mapped_column(String, nullable=False)
    value: Mapped[str] = mapped_column(Text, nullable=False)
    # Champ d'un groupe : le groupe et le numéro de l'objet dans le document.
    group_name: Mapped[str | None] = mapped_column(String, nullable=True)
    group_object: Mapped[int | None] = mapped_column(Integer, nullable=True)


class ReferenceMeasure(UUIDMixin, TimestampMixin, Base):
    """Une relance des modèles sur les pages d'une version du jeu (#762, #763). Elle n'écrit ni sur les pages ni dans
    l'analyse des dossiers. Les scores se calculent à la lecture : un dossier supprimé en sort de lui-même."""

    __tablename__ = "reference_measures"

    version_id: Mapped[uuid.UUID] = mapped_column(
        PG_UUID(as_uuid=True), ForeignKey("reference_set_versions.id", ondelete="CASCADE"), nullable=False, index=True
    )
    analyse_version: Mapped[str] = mapped_column(String, nullable=False)
    # « en_cours », « terminée », « incomplète » (des pages en échec), « arrêtée » ou « échec ».
    status: Mapped[str] = mapped_column(String, nullable=False)
    # « classification » puis « extraction ».
    stage: Mapped[str] = mapped_column(String, nullable=False)
    # Les définitions et les prompts au lancement : ceux que les workers lisent, quoi qu'on modifie pendant ce temps.
    definitions: Mapped[dict] = mapped_column(JSONB, nullable=False)
    models: Mapped[list] = mapped_column(JSONB, nullable=False, default=list)
    # Pages à traiter et traitées, toutes étapes confondues.
    total: Mapped[int] = mapped_column(Integer, nullable=False)
    done: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    created_by: Mapped[str] = mapped_column(String, nullable=False)
    created_by_name: Mapped[str | None] = mapped_column(EncryptedString, nullable=True)
    finished_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)


class _OnPage(UUIDMixin, TimestampMixin):
    measure_id: Mapped[uuid.UUID] = mapped_column(
        PG_UUID(as_uuid=True), ForeignKey("reference_measures.id", ondelete="CASCADE"), nullable=False, index=True
    )
    document_page_id: Mapped[uuid.UUID] = mapped_column(
        PG_UUID(as_uuid=True), ForeignKey("document_pages.id", ondelete="CASCADE"), nullable=False, index=True
    )
    # « label » ou « entity ».
    kind: Mapped[str] = mapped_column(String, nullable=False)


class ReferenceMeasurePrediction(_OnPage, Base):
    """Ce que le modèle a trouvé sur une page du jeu pendant une mesure."""

    __tablename__ = "reference_measure_predictions"

    definition_id: Mapped[uuid.UUID] = mapped_column(PG_UUID(as_uuid=True), nullable=False)
    value: Mapped[str] = mapped_column(Text, nullable=False)
    source: Mapped[str] = mapped_column(String, nullable=False)
    group_name: Mapped[str | None] = mapped_column(String, nullable=True)
    group_object: Mapped[int | None] = mapped_column(Integer, nullable=True)
    # Classification à l'image : la page d'exemple reconnue, où l'extraction lit les zones à reporter.
    example_id: Mapped[uuid.UUID | None] = mapped_column(PG_UUID(as_uuid=True), nullable=True)
    example_page_number: Mapped[int | None] = mapped_column(Integer, nullable=True)


class ReferenceMeasureFailure(_OnPage, Base):
    """Une page qu'un modèle n'a pas pu traiter : elle ne compte pas, plutôt que de passer pour « rien trouvé »."""

    __tablename__ = "reference_measure_failures"
