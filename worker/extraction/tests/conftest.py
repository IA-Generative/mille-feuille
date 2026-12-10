import pytest

from app.config import settings


@pytest.fixture(autouse=True)
def _rag_off_by_default(monkeypatch: pytest.MonkeyPatch) -> None:
    """Les tests n'interrogent jamais l'index de recherche ni l'agent : ceux de l'extraction par RAG l'activent
    explicitement et remplacent `entity_agent.extract` et les appels à l'index."""
    monkeypatch.setattr(settings, "RAG_ENABLED", False)
