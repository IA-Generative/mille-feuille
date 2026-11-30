"""une entité extraite dit si elle a été trouvée là où c'était demandé

Revision ID: e5a7c9d1f3b5
Revises: d4f6b8c0a2e4
Create Date: 2026-11-30 22:00:00

"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "e5a7c9d1f3b5"
down_revision: str | None = "d4f6b8c0a2e4"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.add_column("document_predictions", sa.Column("in_scope", sa.Boolean(), nullable=True))


def downgrade() -> None:
    op.drop_column("document_predictions", "in_scope")
