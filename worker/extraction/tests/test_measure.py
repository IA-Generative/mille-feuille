"""Une mesure du jeu de référence n'écrit rien sur les pages ni dans les dossiers."""

from unittest.mock import MagicMock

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
