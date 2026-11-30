"""pages des exemples de label et page d'exemple reconnue par une classification visuelle

Revision ID: b2d4f6a8c0e2
Revises: a1c3e5f7b9d1
Create Date: 2026-11-30 10:00:00

"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

revision: str = "b2d4f6a8c0e2"
down_revision: str | None = "a1c3e5f7b9d1"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    # Nombre de pages d'un exemple : un PDF est découpé en captures, une par page. NULL : pas encore découpé (exemple
    # déposé avant), il l'est à la première lecture.
    op.add_column("label_examples", sa.Column("page_count", sa.Integer(), nullable=True))
    op.execute("UPDATE label_examples SET page_count = 1 WHERE content_type <> 'application/pdf'")
    # La page d'exemple à laquelle une page ressemble le plus (classification visuelle) : de quoi y reporter les zones.
    op.add_column(
        "document_predictions",
        sa.Column(
            "example_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("label_examples.id", ondelete="SET NULL"),
            nullable=True,
        ),
    )
    op.add_column("document_predictions", sa.Column("example_page_number", sa.Integer(), nullable=True))


def downgrade() -> None:
    op.drop_column("document_predictions", "example_page_number")
    op.drop_column("document_predictions", "example_id")
    op.drop_column("label_examples", "page_count")
