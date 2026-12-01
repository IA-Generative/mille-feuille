"""entités liées : celles qu'on peut confondre avec une définition

Revision ID: a3c5e7f9b1d4
Revises: f2b4d6e8a0c2
Create Date: 2026-12-03 09:00:00.000000

"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

revision: str = "a3c5e7f9b1d4"
down_revision: str | None = "f2b4d6e8a0c2"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.add_column(
        "entity_definitions",
        sa.Column("linked_names", postgresql.JSONB(astext_type=sa.Text()), server_default="[]", nullable=False),
    )


def downgrade() -> None:
    op.drop_column("entity_definitions", "linked_names")
