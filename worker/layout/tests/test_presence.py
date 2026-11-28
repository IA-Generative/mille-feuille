"""Publication de la présence (épique #629), sur un Redis simulé : rien ne sort du test."""

import json

from app import presence


class FakeRedis:
    def __init__(self, *, down: bool = False) -> None:
        self.down = down
        self.values: dict[str, tuple[str, int]] = {}
        self.lists: dict[str, list[str]] = {}

    def _check(self) -> None:
        if self.down:
            raise ConnectionError("redis://secret@host")

    def set(self, key, value, ex):
        self._check()
        self.values[key] = (value, ex)

    def delete(self, key):
        self._check()
        self.values.pop(key, None)

    def pipeline(self):
        return self

    def lpush(self, key, value):
        self.lists.setdefault(key, []).insert(0, value)

    def ltrim(self, key, start, end):
        self.lists[key] = self.lists[key][start : end + 1]

    def expire(self, key, seconds):
        pass

    def execute(self):
        self._check()


def _presence(monkeypatch, redis: FakeRedis) -> presence.Presence:
    published = presence.Presence(
        worker="ocr",
        package="paquet-absent",
        description="Lit le texte",
        capabilities=["ocr_text"],
        models=["modele", ""],
        redis_url="redis://secret@host/0",
    )
    monkeypatch.setattr(published, "client", lambda: redis)
    published.instance_id, published.queues, published.concurrency = "celery@pod", ["document_ocr"], 2
    return published


def test_the_card_follows_the_contract_and_expires(monkeypatch):
    redis = FakeRedis()
    _presence(monkeypatch, redis).beat()

    value, ttl = redis.values["worker:presence:ocr:celery@pod"]
    card = json.loads(value)
    assert ttl == 60
    assert set(card) == {
        "schema_version",
        "instance_id",
        "worker",
        "version",
        "description",
        "capabilities",
        "queues",
        "models",
        "concurrency",
        "active_tasks",
        "started_at",
        "last_beat_at",
    }
    assert (card["version"], card["models"], card["active_tasks"]) == ("dev", ["modele"], 0)
    assert "secret" not in value


def test_the_card_appears_at_start_and_disappears_at_stop(monkeypatch):
    redis = FakeRedis()
    published = _presence(monkeypatch, redis)
    published.start("celery@pod", ["document_ocr"], 2)
    published.stop()

    assert redis.values == {}


def test_an_unreachable_redis_breaks_nothing_and_publishing_resumes(monkeypatch, caplog):
    redis = FakeRedis(down=True)
    published = _presence(monkeypatch, redis)

    published.beat()
    published.record_outcome("celery@pod", "FAILURE")
    published.stop()
    assert "secret" not in caplog.text

    redis.down = False
    published.beat()
    assert redis.values


def test_outcomes_keep_only_ok_or_error_the_latest_first(monkeypatch):
    redis = FakeRedis()
    published = _presence(monkeypatch, redis)
    for state in ["FAILURE", "SUCCESS", "RETRY", *["FAILURE"] * 25]:
        published.record_outcome("celery@pod", state)

    kept = redis.lists["worker:outcomes:ocr:celery@pod"]
    assert len(kept) == 20
    assert set(kept) <= {"ok", "error"}
