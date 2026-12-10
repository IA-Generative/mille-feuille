"""source de prédiction « rag » (extraction d'entités par un agent qui cherche les passages proches)

Revision ID: b0d2f4a6c8e1
Revises: a9c1e3f5b7d0
Create Date: 2026-12-10 09:00:00.000000

"""

from collections.abc import Sequence

from alembic import op

revision: str = "b0d2f4a6c8e1"
down_revision: str | None = "a9c1e3f5b7d0"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    # Une valeur d'enum ne peut pas être ajoutée dans une transaction avec usage immédiat.
    with op.get_context().autocommit_block():
        op.execute("ALTER TYPE prediction_source ADD VALUE IF NOT EXISTS 'RAG'")


def downgrade() -> None:
    # PostgreSQL ne sait pas retirer une valeur d'un enum : on convertit les données.
    op.execute("UPDATE document_predictions SET source = 'TEXTUAL' WHERE source = 'RAG'")
