"""groupes d'extraction : des entités qui décrivent un même objet (#777)

Revision ID: c5e7a9b1d3f6
Revises: b4d6f8a0c2e5
Create Date: 2026-12-05 09:00:00.000000

"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

revision: str = "c5e7a9b1d3f6"
down_revision: str | None = "b4d6f8a0c2e5"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.add_column(
        "analyses",
        sa.Column("extraction_groups", postgresql.JSONB(astext_type=sa.Text()), server_default="[]", nullable=False),
    )
    op.add_column("entity_definitions", sa.Column("group_name", sa.String(), nullable=True))
    op.add_column("entity_definitions", sa.Column("identifies", sa.Boolean(), server_default="false", nullable=False))
    op.add_column("entity_definitions", sa.Column("multiple", sa.Boolean(), server_default="false", nullable=False))
    op.add_column("document_predictions", sa.Column("group_name", sa.String(), nullable=True))
    op.add_column("document_predictions", sa.Column("group_object", sa.Integer(), nullable=True))


def downgrade() -> None:
    op.drop_column("document_predictions", "group_object")
    op.drop_column("document_predictions", "group_name")
    op.drop_column("entity_definitions", "multiple")
    op.drop_column("entity_definitions", "identifies")
    op.drop_column("entity_definitions", "group_name")
    op.drop_column("analyses", "extraction_groups")
