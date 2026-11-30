"""mesures du jeu de référence

Revision ID: f2b4d6e8a0c2
Revises: e1a3c5d7f9b1
Create Date: 2026-12-02 15:00:00

"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

revision: str = "f2b4d6e8a0c2"
down_revision: str | None = "e1a3c5d7f9b1"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None

_UUID = postgresql.UUID(as_uuid=True)


def _common() -> list:
    return [
        sa.Column("id", _UUID, primary_key=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
    ]


def _parent(name: str, target: str) -> sa.Column:
    return sa.Column(name, _UUID, sa.ForeignKey(f"{target}.id", ondelete="CASCADE"), nullable=False)


def _on_page(table: str, *columns: sa.Column) -> None:
    op.create_table(
        table,
        *_common(),
        _parent("measure_id", "reference_measures"),
        _parent("document_page_id", "document_pages"),
        sa.Column("kind", sa.String(), nullable=False),
        *columns,
    )
    op.create_index(f"ix_{table}_measure_id", table, ["measure_id"])
    op.create_index(f"ix_{table}_document_page_id", table, ["document_page_id"])


def upgrade() -> None:
    op.create_table(
        "reference_measures",
        *_common(),
        _parent("version_id", "reference_set_versions"),
        sa.Column("analyse_version", sa.String(), nullable=False),
        sa.Column("status", sa.String(), nullable=False),
        sa.Column("stage", sa.String(), nullable=False),
        sa.Column("definitions", postgresql.JSONB(), nullable=False),
        sa.Column("models", postgresql.JSONB(), nullable=False),
        sa.Column("total", sa.Integer(), nullable=False),
        sa.Column("done", sa.Integer(), nullable=False),
        sa.Column("created_by", sa.String(), nullable=False),
        sa.Column("created_by_name", sa.String(), nullable=True),
        sa.Column("finished_at", sa.DateTime(timezone=True), nullable=True),
    )
    op.create_index("ix_reference_measures_version_id", "reference_measures", ["version_id"])
    _on_page(
        "reference_measure_predictions",
        sa.Column("definition_id", _UUID, nullable=False),
        sa.Column("value", sa.Text(), nullable=False),
        sa.Column("source", sa.String(), nullable=False),
        sa.Column("example_id", _UUID, nullable=True),
        sa.Column("example_page_number", sa.Integer(), nullable=True),
    )
    _on_page("reference_measure_failures")
    op.add_column("token_usages", sa.Column("measure_id", _UUID, nullable=True))
    op.create_index("ix_token_usages_measure_id", "token_usages", ["measure_id"])


def downgrade() -> None:
    op.drop_index("ix_token_usages_measure_id", "token_usages")
    op.drop_column("token_usages", "measure_id")
    op.drop_table("reference_measure_failures")
    op.drop_table("reference_measure_predictions")
    op.drop_table("reference_measures")
