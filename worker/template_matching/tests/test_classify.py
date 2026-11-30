import io

import pytest
from PIL import Image
from qdrant_client import QdrantClient

from app.classify import PageClassifier
from app.index import ExampleIndex, point_id

COLLECTION = "test"
COLORS = {"red": (255, 0, 0), "green": (0, 255, 0), "blue": (0, 0, 255), "yellow": (255, 255, 0)}


class ColourEmbedder:
    """La couleur d'une image, et un peu de sa largeur : les images de même couleur sont proches, une page couchée un
    peu moins."""

    name = "colour"
    dimension = 4

    def __init__(self):
        self.calls = 0

    def embed(self, images):
        self.calls += len(images)
        out = []
        for image in images:
            r, g, b = (c / 255 for c in image.resize((1, 1)).getpixel((0, 0)))
            out.append([r, g, b, 0.3 if image.width > image.height else 0.0])
        return out


def png(color: str, size=(200, 300)) -> bytes:
    out = io.BytesIO()
    Image.new("RGB", size, COLORS[color]).save(out, "PNG")
    return out.getvalue()


STORE = {"cni/1": png("red"), "cni/2": png("green"), "rib/1": png("yellow")}

LABELS = [
    {
        "label_id": "cni",
        "name": "Carte d'identité",
        "examples": [
            {
                "example_id": "e-cni",
                "pages": [{"page_number": 1, "key": "cni/1"}, {"page_number": 2, "key": "cni/2"}],
            }
        ],
    },
    {
        "label_id": "rib",
        "name": "RIB",
        "examples": [{"example_id": "e-rib", "pages": [{"page_number": 1, "key": "rib/1"}]}],
    },
]


@pytest.fixture
def client():
    return QdrantClient(":memory:")


@pytest.fixture
def embedder():
    return ColourEmbedder()


@pytest.fixture
def index(client, embedder):
    index = ExampleIndex(client, embedder, STORE.__getitem__, COLLECTION)
    index.ensure(LABELS)
    return index


@pytest.fixture
def classifier(client, embedder, index):
    return PageClassifier(client, embedder, COLLECTION, threshold=0.8, neighbours=100)


def only(result):
    assert len(result) == 1
    return result[0]["classifications"]


def test_each_page_of_each_example_is_indexed_four_ways_with_its_label_and_number(client, index):
    points = client.retrieve(COLLECTION, ids=[point_id("e-cni", 2, 90)], with_payload=True)
    expected = {
        "label_id": "cni",
        "label_name": "Carte d'identité",
        "example_id": "e-cni",
        "page_number": 2,
        "rotation": 90,
    }
    assert {key: points[0].payload[key] for key in expected} == expected
    assert client.count(COLLECTION).count == 3 * 4


def test_ensure_only_embeds_what_is_not_indexed_yet(index, embedder):
    before = embedder.calls
    assert index.ensure(LABELS) == {"pages": 3, "vectors": 0}
    assert embedder.calls == before


def test_a_page_is_the_label_of_the_example_page_it_looks_like_with_that_page(classifier):
    top = only(classifier.classify(LABELS, [png("green")]))[0]
    assert top["label_id"] == "cni"
    assert top["label_name"] == "Carte d'identité"
    assert (top["example_id"], top["page_number"], top["rotation"]) == ("e-cni", 2, 0)
    assert top["confidence"] == pytest.approx(1.0)


def test_a_turned_page_is_found_with_its_rotation(classifier):
    top = only(classifier.classify(LABELS, [png("yellow", size=(300, 200))]))[0]
    # Une page unie couchée ressemble autant à l'exemple tourné d'un quart de tour dans un sens que dans l'autre.
    assert top["label_id"] == "rib"
    assert top["rotation"] in (90, 270)


def test_a_page_like_nothing_enough_is_other(classifier):
    classes = only(classifier.classify(LABELS, [png("blue")]))
    assert classes[0]["label_id"] is None
    assert classes[0]["confidence"] == 0.8


def test_only_the_examples_of_the_labels_given_are_looked_for(classifier):
    rib_only = [LABELS[1]]
    classes = only(classifier.classify(rib_only, [png("green")]))
    assert {c["label_id"] for c in classes} <= {"rib", None}


def test_the_name_is_the_one_the_backend_gives_now(classifier):
    renamed = [{**LABELS[1], "name": "Relevé d'identité bancaire"}]
    top = only(classifier.classify(renamed, [png("yellow")]))[0]
    assert top["label_name"] == "Relevé d'identité bancaire"


def test_without_any_example_every_page_is_surely_other(classifier):
    classes = only(classifier.classify([{"label_id": "x", "name": "X", "examples": []}], [png("red")]))
    assert classes == [
        {
            "label_id": None,
            "label_name": None,
            "example_id": None,
            "page_number": None,
            "confidence": 1.0,
            "rotation": None,
        }
    ]


def test_a_removed_example_is_no_longer_found(index, classifier):
    index.remove_example("e-rib")
    classes = only(classifier.classify(LABELS[1:], [png("yellow")]))
    assert classes[0]["label_id"] is None
