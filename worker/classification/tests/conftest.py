import pytest

from app.config import settings


@pytest.fixture(autouse=True)
def _visual_classification_off_by_default(monkeypatch: pytest.MonkeyPatch) -> None:
    """Aucun test ne demande rien au worker `template_matching` : ceux de la classification visuelle l'activent
    explicitement et remplacent `visual.classify_page`."""
    monkeypatch.setattr(settings, "VISUAL_CLASSIFICATION_ENABLED", False)
