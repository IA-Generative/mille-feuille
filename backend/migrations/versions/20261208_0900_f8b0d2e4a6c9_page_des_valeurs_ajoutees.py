"""donner une page aux valeurs de groupes ajoutées sans page, pour qu'elles entrent dans le jeu de référence (#792)

Revision ID: f8b0d2e4a6c9
Revises: e7a9c1d3f5b8
Create Date: 2026-12-08 09:00:00.000000

"""

from collections.abc import Sequence

from alembic import op

revision: str = "f8b0d2e4a6c9"
down_revision: str | None = "e7a9c1d3f5b8"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None

# La première page des autres valeurs du même objet ; à défaut, la première page du document.
_OF_THE_OBJECT = """
UPDATE analysis_elements e SET first_page_number = (
    SELECT min(o.first_page_number) FROM analysis_elements o
    JOIN analysis_element_versions ov ON ov.id = o.retained_version_id
    JOIN analysis_element_versions ev ON ev.id = e.retained_version_id
    WHERE o.analysis_id = e.analysis_id AND o.document_id = e.document_id AND o.group_name = e.group_name
      AND ov.group_object = ev.group_object AND o.first_page_number IS NOT NULL
)
WHERE e.group_name IS NOT NULL AND e.document_id IS NOT NULL AND e.first_page_number IS NULL
"""
_OF_THE_DOCUMENT = """
UPDATE analysis_elements e SET first_page_number = (
    SELECT min(p.page_number) FROM document_pages p WHERE p.dossier_document_id = e.document_id
)
WHERE e.group_name IS NOT NULL AND e.document_id IS NOT NULL AND e.first_page_number IS NULL
"""


def upgrade() -> None:
    op.execute(_OF_THE_OBJECT)
    op.execute(_OF_THE_DOCUMENT)


def downgrade() -> None:
    # Rien à défaire : on ne sait plus quelles valeurs n'avaient pas de page, et elles restent justes avec.
    pass
