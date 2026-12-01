"""Mesure du jeu de référence (#763) : les mêmes traitements que sur un dossier, dont **rien** ne s'écrit sur les
pages ni dans les dossiers. Tant qu'une mesure est en cours (`running`), `api_client` redirige ses écritures vers elle.

Un modèle en échec doit y faire échouer la page : sinon elle passerait pour « rien trouvé »."""

from collections.abc import Iterator
from contextlib import contextmanager
from contextvars import ContextVar

import httpx

_current: ContextVar[str | None] = ContextVar("measure", default=None)


def current() -> str | None:
    return _current.get()


@contextmanager
def running(measure_id: str) -> Iterator[None]:
    token = _current.set(measure_id)
    try:
        yield
    finally:
        _current.reset(token)


def read_input(client: httpx.Client) -> dict:
    """Les définitions au lancement et les pages à traiter, rangées par dossier."""
    response = client.get(f"/measures/{current()}/input")
    response.raise_for_status()
    return response.json()


def progress(client: httpx.Client, stage: str, page_ids: list[str], *, failed: bool = False) -> bool:
    """Compte des pages traitées. Rend vrai quand la mesure a été arrêtée."""
    response = client.post(
        f"/measures/{current()}/progress", json={"stage": stage, "page_ids": page_ids, "failed": failed}
    )
    response.raise_for_status()
    return response.json()["stop"]


def complete(client: httpx.Client, stage: str, models: list[str], *, succeeded: bool = True) -> None:
    client.post(
        f"/measures/{current()}/stages/{stage}/complete", json={"models": models, "succeeded": succeeded}
    ).raise_for_status()


def add_prediction(client: httpx.Client, page_id: str, body: dict) -> dict:
    response = client.post(
        f"/measures/{current()}/predictions",
        json={
            "page_id": page_id,
            "kind": body["kind"],
            "definition_id": body.get("label_definition_id") or body.get("entity_definition_id"),
            "value": body["value"],
            "source": body["source"],
            "group_name": body.get("group_name"),
            "group_object": body.get("group_object"),
            "page_ids": body.get("page_ids") or [],
            "example_id": body.get("example_id"),
            "example_page_number": body.get("example_page_number"),
        },
    )
    response.raise_for_status()
    return {}
