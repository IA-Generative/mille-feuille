import pytest

from app.config import settings


@pytest.fixture(autouse=True)
def _rag_off_by_default(monkeypatch: pytest.MonkeyPatch) -> None:
    """Les tests n'appellent jamais le hub d'embeddings ni l'agent : ceux de l'extraction par RAG l'activent
    explicitement et remplacent `entity_agent.extract`."""
    monkeypatch.setattr(settings, "RAG_ENABLED", False)
    monkeypatch.setattr(settings, "RAG_EMBEDDING_MODEL", "")
