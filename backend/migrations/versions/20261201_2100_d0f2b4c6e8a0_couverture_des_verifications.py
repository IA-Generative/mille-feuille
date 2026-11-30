"""ce que couvre une page vérifiée en entier

Les vérifications déjà enregistrées n'ont pas cette liste : elle n'est pas devinée.

Revision ID: d0f2b4c6e8a0
Revises: c9e1a3b5d7f9
Create Date: 2026-12-01 21:00:00

"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

revision: str = "d0f2b4c6e8a0"
down_revision: str | None = "c9e1a3b5d7f9"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.add_column("page_verifications", sa.Column("coverage", postgresql.JSONB(), nullable=True))


def downgrade() -> None:
    op.drop_column("page_verifications", "coverage")
