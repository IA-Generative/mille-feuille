"""le groupe et l'objet des éléments d'analyse, pour les corriger et les garder d'une relance à l'autre (#781)

Revision ID: d6f8b0c2e4a7
Revises: c5e7a9b1d3f6
Create Date: 2026-12-06 09:00:00.000000

"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "d6f8b0c2e4a7"
down_revision: str | None = "c5e7a9b1d3f6"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.add_column("analysis_elements", sa.Column("group_name", sa.String(), nullable=True))
    op.add_column("analysis_element_versions", sa.Column("group_object", sa.Integer(), nullable=True))
    # Les résultats déjà extraits par groupe : leurs éléments reprennent le groupe et l'objet de leur prédiction.
    op.execute(
        "UPDATE analysis_element_versions v SET group_object = p.group_object FROM document_predictions p "
        "WHERE v.prediction_id = p.id AND p.group_object IS NOT NULL"
    )
    op.execute(
        "UPDATE analysis_elements e SET group_name = p.group_name FROM analysis_element_versions v "
        "JOIN document_predictions p ON p.id = v.prediction_id WHERE v.element_id = e.id AND p.group_name IS NOT NULL"
    )
    # Les corrections déjà faites restent dans l'objet de la valeur corrigée.
    op.execute(
        "UPDATE analysis_element_versions v SET group_object = ("
        "SELECT o.group_object FROM analysis_element_versions o WHERE o.element_id = v.element_id "
        "AND o.group_object IS NOT NULL ORDER BY o.version_number DESC LIMIT 1) "
        "FROM analysis_elements e WHERE e.id = v.element_id AND e.group_name IS NOT NULL AND v.group_object IS NULL"
    )


def downgrade() -> None:
    op.drop_column("analysis_element_versions", "group_object")
    op.drop_column("analysis_elements", "group_name")
