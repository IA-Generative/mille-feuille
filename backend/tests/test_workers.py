"""Présence des workers (épique #629) : règles d'état et lecture, sur un Redis simulé."""

import json
from fnmatch import fnmatch

import pytest

from app.connectors import redis_connector
from app.schemas.worker import Capability
from tests.access_support import As


class FakeRedis:
    def __init__(self) -> None:
        self.values: dict[str, bytes] = {}
        self.lists: dict[str, list[bytes]] = {}
        self.down = False

    def scan_iter(self, match, count):
        if self.down:
            raise ConnectionError("redis://secret@host")
        return [k.encode() for k in self.values if fnmatch(k, match)]

    def mget(self, keys):
        return [self.values.get(k) for k in keys]

    def lrange(self, key, start, end):
        return self.lists.get(key, [])[start : end + 1]


@pytest.fixture
def redis(monkeypatch: pytest.MonkeyPatch) -> FakeRedis:
    fake = FakeRedis()
    monkeypatch.setattr(redis_connector, "client", fake)
    return fake


def publish(redis: FakeRedis, pod: str, capabilities: list[str], *, active: int = 0, outcomes=(), **extra) -> None:
    card = {
        "schema_version": 1,
        "instance_id": f"celery@{pod}",
        "worker": "w",
        "version": "1.0.0",
        "description": "d",
        "capabilities": capabilities,
        "queues": ["q"],
        "models": [],
        "concurrency": 2,
        "active_tasks": active,
        "started_at": "2026-11-27T08:00:00Z",
        "last_beat_at": "2026-11-27T09:00:00Z",
        **extra,
    }
    redis.values[f"worker:presence:w:celery@{pod}"] = json.dumps(card).encode()
    redis.lists[f"worker:outcomes:w:celery@{pod}"] = [o.encode() for o in outcomes]


def states(client) -> dict[str, str]:
    response = client.get("/api/admin/workers")
    assert response.status_code == 200, response.text
    return {c["capability"]: c["state"] for c in response.json()}


def test_each_capability_has_a_state_and_none_disappears(client, redis) -> None:
    publish(redis, "a", ["text_extraction"])
    publish(redis, "b", ["classification"], active=2)
    publish(redis, "c", ["entity_extraction"], outcomes=["error"] * 3)

    found = states(client)

    assert set(found) == {c.value for c in Capability}
    assert (found["text_extraction"], found["classification"], found["entity_extraction"], found["ocr_table"]) == (
        "available",
        "busy",
        "degraded",
        "absent",
    )


def test_degraded_needs_three_failures_in_a_row_and_one_success_ends_it(client, redis) -> None:
    publish(redis, "a", ["ocr_text"], outcomes=["error", "error"])
    publish(redis, "b", ["ocr_table"], outcomes=["ok", "error", "error", "error"])
    publish(redis, "c", ["ocr_layout"], active=2, outcomes=["error", "error", "error"])

    found = states(client)

    assert (found["ocr_text"], found["ocr_table"], found["ocr_layout"]) == ("available", "available", "degraded")


def test_a_capability_is_degraded_only_if_all_its_instances_are(client, redis) -> None:
    publish(redis, "a", ["ocr_text"], outcomes=["error"] * 3)
    publish(redis, "b", ["ocr_text"], active=2)

    assert states(client)["ocr_text"] == "busy"


def test_a_corrupt_or_unknown_card_is_ignored(client, redis, caplog) -> None:
    publish(redis, "a", ["ocr_text", "capacite_future"])
    publish(redis, "b", ["classification"], schema_version=2)
    redis.values["worker:presence:w:celery@c"] = b"{pas du json secret"

    found = states(client)

    assert (found["ocr_text"], found["classification"]) == ("available", "absent")
    assert "secret" not in caplog.text


def test_an_unreadable_redis_answers_unknown(client, redis, caplog) -> None:
    redis.down = True

    assert set(states(client).values()) == {"unknown"}
    assert "secret" not in caplog.text


def test_the_details_are_for_administrators_only(client, world, redis) -> None:
    with As(world["alice"]):
        assert client.get("/api/admin/workers").status_code == 403


def test_users_only_hear_about_problems_and_only_when_enabled(client, world, redis, monkeypatch) -> None:
    publish(redis, "a", ["text_extraction"], models=["modele-interne"])
    publish(redis, "b", ["document_render"], outcomes=["error"] * 3)
    with As(world["alice"]):
        assert client.get("/api/workers/capabilities").json() == []

        monkeypatch.setenv("WORKER_NOTICES_ENABLED", "true")
        response = client.get("/api/workers/capabilities")

    found = {c["capability"]: c["state"] for c in response.json()}
    assert found["document_render"] == "degraded"
    assert found["ocr_text"] == "absent"
    assert "text_extraction" not in found
    assert "modele-interne" not in response.text and "celery@" not in response.text
    assert all(set(c) == {"capability", "state"} for c in response.json())

    redis.down = True
    with As(world["alice"]):
        assert client.get("/api/workers/capabilities").json() == []
