"""Jeu de référence d'une analyse (#743) : des versions figées de pages vérifiées en entier, avec ce qu'il fallait y
trouver. Les résultats attendus sont **copiés** : continuer d'annoter ne change pas une version. Les pages, elles, sont
désignées : supprimer un dossier les retire de toutes les versions (suppression en cascade)."""

import uuid

from sqlalchemy import ForeignKey, Integer, String, Text, UniqueConstraint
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
