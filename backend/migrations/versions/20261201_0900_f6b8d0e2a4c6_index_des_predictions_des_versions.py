"""index sur la prédiction d'origine des versions d'éléments

Revision ID: f6b8d0e2a4c6
Revises: e5a7c9d1f3b5
Create Date: 2026-12-01 09:00:00

"""

from collections.abc import Sequence

from alembic import op

revision: str = "f6b8d0e2a4c6"
down_revision: str | None = "e5a7c9d1f3b5"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.create_index("ix_analysis_element_versions_prediction_id", "analysis_element_versions", ["prediction_id"])


def downgrade() -> None:
    op.drop_index("ix_analysis_element_versions_prediction_id", table_name="analysis_element_versions")
