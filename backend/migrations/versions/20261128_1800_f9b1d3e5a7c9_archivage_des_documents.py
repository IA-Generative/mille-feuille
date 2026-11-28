"""documents générés : archivage

Revision ID: f9b1d3e5a7c9
Revises: e8a0c2d4f6b8
Create Date: 2026-11-28 18:00:00

"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "f9b1d3e5a7c9"
down_revision: str | None = "e8a0c2d4f6b8"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.add_column("generated_documents", sa.Column("archived_at", sa.DateTime(timezone=True), nullable=True))
    op.add_column("generated_documents", sa.Column("archived_by", sa.String(), nullable=True))


def downgrade() -> None:
    op.drop_column("generated_documents", "archived_by")
    op.drop_column("generated_documents", "archived_at")
