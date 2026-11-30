"""propriétaire d'un dossier, pour la visibilité « personnel »

Revision ID: c3e5a7b9d1f3
Revises: b2d4f6a8c0e2
Create Date: 2026-11-30 18:00:00

"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "c3e5a7b9d1f3"
down_revision: str | None = "b2d4f6a8c0e2"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.add_column("dossiers", sa.Column("owner_id", sa.String(), nullable=True))
    op.create_index("ix_dossiers_owner_id", "dossiers", ["owner_id"])


def downgrade() -> None:
    # Les dossiers personnels n'ont plus de sens sans propriétaire : restreints sans groupe, seuls les
    # administrateurs les voient.
    op.execute("UPDATE dossiers SET visibility = 'restricted' WHERE visibility = 'personal'")
    op.drop_index("ix_dossiers_owner_id", table_name="dossiers")
    op.drop_column("dossiers", "owner_id")
