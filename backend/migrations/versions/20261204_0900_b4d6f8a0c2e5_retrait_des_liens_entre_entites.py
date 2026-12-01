"""retrait des entités liées, remplacées par les groupes d'extraction (#777)

Revision ID: b4d6f8a0c2e5
Revises: a3c5e7f9b1d4
Create Date: 2026-12-04 09:00:00.000000

"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

revision: str = "b4d6f8a0c2e5"
down_revision: str | None = "a3c5e7f9b1d4"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.drop_column("entity_definitions", "linked_names")


def downgrade() -> None:
    op.add_column(
        "entity_definitions",
        sa.Column("linked_names", postgresql.JSONB(astext_type=sa.Text()), server_default="[]", nullable=False),
    )
