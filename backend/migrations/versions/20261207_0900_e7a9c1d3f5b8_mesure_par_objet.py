"""mesure par objet : le jeu de référence et les mesures retiennent le groupe et l'objet de chaque valeur (#783)

Revision ID: e7a9c1d3f5b8
Revises: d6f8b0c2e4a7
Create Date: 2026-12-07 09:00:00.000000

"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "e7a9c1d3f5b8"
down_revision: str | None = "d6f8b0c2e4a7"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None

_TABLES = ("reference_set_results", "reference_measure_predictions")


def upgrade() -> None:
    for table in _TABLES:
        op.add_column(table, sa.Column("group_name", sa.String(), nullable=True))
        op.add_column(table, sa.Column("group_object", sa.Integer(), nullable=True))
    # Les versions déjà figées n'ont pas retenu les objets : elles ne se mesurent pas par objet.
    op.add_column(
        "reference_set_versions", sa.Column("has_objects", sa.Boolean(), server_default="false", nullable=False)
    )


def downgrade() -> None:
    op.drop_column("reference_set_versions", "has_objects")
    for table in _TABLES:
        op.drop_column(table, "group_object")
        op.drop_column(table, "group_name")
