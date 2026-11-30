"""journaux des exécutions passées et de l'extraction de texte

Revision ID: d4f6b8c0a2e4
Revises: c3e5a7b9d1f3
Create Date: 2026-11-30 20:00:00

"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

revision: str = "d4f6b8c0a2e4"
down_revision: str | None = "c3e5a7b9d1f3"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def _common() -> list[sa.Column]:
    return [
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
    ]


def upgrade() -> None:
    op.create_table(
        "dossier_log_runs",
        *_common(),
        sa.Column(
            "dossier_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("dossiers.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("started_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("steps", postgresql.JSONB(), nullable=False),
    )
    op.create_index("ix_dossier_log_runs_dossier_id", "dossier_log_runs", ["dossier_id"])
    # Le type énuméré existe déjà (execution_logs).
    level = postgresql.ENUM(name="execution_log_level", create_type=False)
    op.create_table(
        "document_logs",
        *_common(),
        sa.Column(
            "document_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("dossier_documents.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("attempt", sa.Integer(), nullable=False),
        sa.Column("level", level, nullable=False),
        sa.Column("message", sa.Text(), nullable=False),
    )
    op.create_index("ix_document_logs_document_id", "document_logs", ["document_id"])


def downgrade() -> None:
    op.drop_table("document_logs")
    op.drop_table("dossier_log_runs")
