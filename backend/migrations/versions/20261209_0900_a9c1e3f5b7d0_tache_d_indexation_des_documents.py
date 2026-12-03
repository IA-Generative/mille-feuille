"""type de tâche utilisateur pour l'indexation (embeddings) d'un document

Revision ID: a9c1e3f5b7d0
Revises: f8b0d2e4a6c9
Create Date: 2026-12-09 09:00:00.000000

"""

from collections.abc import Sequence

from alembic import op

revision: str = "a9c1e3f5b7d0"
down_revision: str | None = "f8b0d2e4a6c9"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    # Une valeur d'enum ne peut pas être ajoutée dans une transaction avec usage immédiat.
    with op.get_context().autocommit_block():
        op.execute("ALTER TYPE user_task_kind ADD VALUE IF NOT EXISTS 'DOCUMENT_INDEXING'")


def downgrade() -> None:
    # Postgres ne sait pas retirer une valeur d'enum ; elle reste inutilisée.
    pass
