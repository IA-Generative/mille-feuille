"""versions figées du jeu de référence d'une analyse

Revision ID: e1a3c5d7f9b1
Revises: d0f2b4c6e8a0
Create Date: 2026-12-02 10:00:00

"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

revision: str = "e1a3c5d7f9b1"
down_revision: str | None = "d0f2b4c6e8a0"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def _common() -> list:
    return [
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
    ]


def _parent(name: str, target: str) -> sa.Column:
    return sa.Column(
        name, postgresql.UUID(as_uuid=True), sa.ForeignKey(f"{target}.id", ondelete="CASCADE"), nullable=False
    )


def upgrade() -> None:
    op.create_table(
        "reference_set_versions",
        *_common(),
        _parent("analyse_id", "analyses"),
        sa.Column("number", sa.Integer(), nullable=False),
        sa.Column("created_by", sa.String(), nullable=False),
        sa.Column("created_by_name", sa.String(), nullable=True),
        sa.UniqueConstraint("analyse_id", "number", name="uq_reference_set_versions_analyse_id_number"),
    )
    op.create_index("ix_reference_set_versions_analyse_id", "reference_set_versions", ["analyse_id"])
    op.create_table(
        "reference_set_pages",
        *_common(),
        _parent("version_id", "reference_set_versions"),
        _parent("document_page_id", "document_pages"),
        sa.Column("coverage", postgresql.JSONB(), nullable=False),
        sa.UniqueConstraint("version_id", "document_page_id", name="uq_reference_set_pages_page"),
    )
    op.create_index("ix_reference_set_pages_version_id", "reference_set_pages", ["version_id"])
    op.create_index("ix_reference_set_pages_document_page_id", "reference_set_pages", ["document_page_id"])
    op.create_table(
        "reference_set_results",
        *_common(),
        _parent("page_id", "reference_set_pages"),
        sa.Column("kind", sa.String(), nullable=False),
        sa.Column("definition_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("definition_name", sa.String(), nullable=False),
        sa.Column("value", sa.Text(), nullable=False),
    )
    op.create_index("ix_reference_set_results_page_id", "reference_set_results", ["page_id"])


def downgrade() -> None:
    op.drop_table("reference_set_results")
    op.drop_table("reference_set_pages")
    op.drop_table("reference_set_versions")
