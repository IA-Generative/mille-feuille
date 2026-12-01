"""Une mesure du jeu de référence n'écrit rien sur les pages ni dans les dossiers."""

import json
from unittest.mock import MagicMock

import httpx

from app import api_client, measure


def test_writes_go_to_the_measure_and_nowhere_else() -> None:
    client = MagicMock()
    with measure.running("m1"):
        assert api_client.declare_unit(client, "d1", "extraction", {}) is None
        api_client.replace_asked_zones(client, "d1", [])
        api_client.add_prediction(
            client, "p1", kind="entity", name="loyer", value="800", entity_definition_id="e1", page_ids=["p1"]
        )
        api_client.get_page_classification(client, "d1")

    [call] = client.post.call_args_list
    assert call.args[0] == "/measures/m1/predictions"
    assert call.kwargs["json"]["definition_id"] == "e1"
    client.put.assert_not_called()
    assert client.get.call_args.args[0] == "/measures/m1/page-labels"


def test_a_measured_value_keeps_its_group_and_object() -> None:
    sent: list[dict] = []

    def handler(request: httpx.Request) -> httpx.Response:
        sent.append(json.loads(request.content))
        return httpx.Response(204)

    client = httpx.Client(base_url="http://backend/api/internal", transport=httpx.MockTransport(handler))
    with measure.running("m1"):
        api_client.add_prediction(
            client, "p1", kind="entity", name="date", value="2026-02-02", group_name="Infraction", group_object=2
        )

    assert (sent[0]["group_name"], sent[0]["group_object"]) == ("Infraction", 2)
