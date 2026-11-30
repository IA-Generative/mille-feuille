"""La passe en cours cherche-t-elle là où la définition le demande ? Posé autour d'une passe, lu au moment de déposer
une prédiction et de calculer l'empreinte d'une unité, sans le faire traverser toute la chaîne d'extraction."""

from collections.abc import Iterator
from contextlib import contextmanager
from contextvars import ContextVar

# True : là où c'est demandé. False : ailleurs dans le dossier. None : la définition ne demande rien de particulier.
_IN_SCOPE: ContextVar[bool | None] = ContextVar("in_scope", default=None)


def in_scope() -> bool | None:
    return _IN_SCOPE.get()


@contextmanager
def searching(value: bool | None) -> Iterator[None]:
    token = _IN_SCOPE.set(value)
    try:
        yield
    finally:
        _IN_SCOPE.reset(token)
