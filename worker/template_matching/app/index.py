"""Les exemples des labels tels que la classification visuelle les voit : un vecteur par page d'exemple, tournée des
quatre façons, dans Qdrant.

Un label arrive comme le backend le décrit : `{label_id, name, examples: [{example_id, pages: [{page_number, key}]}]}`
(un PDF d'exemple a une capture par page, une image en a une). Chaque point porte le label (identifiant et nom), son
exemple et le numéro de la page.

Un point a un identifiant fixe tiré de ce qu'il est (exemple, page, rotation) : indexer de nouveau un exemple remplace
ses points. `ensure` n'indexe que ce qui manque : la classification s'en sert avant de chercher, l'index se remet
donc à jour tout seul (exemple copié avec une analyse, base de vecteurs vidée)."""

import io
import uuid
from collections.abc import Callable
from typing import Any

from PIL import Image
from qdrant_client import QdrantClient, models

# Un document arrive dans tous les sens (scan de travers, page à l'envers) : chaque page d'exemple est indexée tournée
# de ces angles (sens horaire), et le point dit lequel.
ROTATIONS = (0, 90, 180, 270)
BATCH = 32

_NAMESPACE = uuid.UUID("2f8a6c1e-7b4d-4e0a-9c35-5d1e8f3b2a70")


def point_id(example_id: str, page_number: int, rotation: int = 0) -> str:
    """La même page du même exemple, tournée de la même façon, a toujours le même identifiant."""
    return str(uuid.uuid5(_NAMESPACE, f"page:{example_id}:{page_number}:{rotation}"))


def turned(image: Image.Image, rotation: int) -> Image.Image:
    """L'image tournée dans le sens horaire d'un multiple de quart de tour (90 et 270 échangent ses côtés)."""
    return image if rotation == 0 else image.rotate(-rotation, expand=True)


def _batches(items: list, size: int):
    for start in range(0, len(items), size):
        yield items[start : start + size]


def example_pages(labels: list[dict]):
    """(label, exemple, page) de chaque page d'exemple des labels."""
    for label in labels:
        for example in label.get("examples") or []:
            for page in example.get("pages") or []:
                yield label, example, page


class ExampleIndex:
    def __init__(self, client: QdrantClient, embedder: Any, read: Callable[[str], bytes], collection: str) -> None:
        self._client = client
        self._embedder = embedder
        self._read = read
        self._collection = collection
        self._ready = False

    def ensure_collection(self) -> None:
        if self._ready:
            return
        if not self._client.collection_exists(self._collection):
            self._client.create_collection(
                self._collection,
                vectors_config=models.VectorParams(size=self._embedder.dimension, distance=models.Distance.COSINE),
            )
        # Ce sur quoi une recherche est restreinte, et ce qui part avec un exemple.
        for field in ("example_id", "label_id"):
            self._client.create_payload_index(self._collection, field, models.PayloadSchemaType.KEYWORD)
        self._ready = True

    def ensure(self, labels: list[dict]) -> dict[str, int]:
        """Indexe les pages d'exemple des labels qui ne le sont pas encore. Renvoie combien de pages il y a et combien
        de vecteurs ont été faits."""
        self.ensure_collection()
        wanted = [
            (label, example, page, rotation) for label, example, page in example_pages(labels) for rotation in ROTATIONS
        ]
        if not wanted:
            return {"pages": 0, "vectors": 0}
        ids = [point_id(example["example_id"], page["page_number"], rotation) for _, example, page, rotation in wanted]
        known = {str(point.id) for point in self._client.retrieve(self._collection, ids=ids, with_payload=False)}
        missing = [item for item, identifier in zip(wanted, ids, strict=True) if identifier not in known]
        self._upsert(missing)
        return {"pages": len(wanted) // len(ROTATIONS), "vectors": len(missing)}

    def index(self, labels: list[dict]) -> dict[str, int]:
        """Indexe (de nouveau) toutes les pages d'exemple des labels."""
        self.ensure_collection()
        wanted = [
            (label, example, page, rotation) for label, example, page in example_pages(labels) for rotation in ROTATIONS
        ]
        self._upsert(wanted)
        return {"pages": len(wanted) // len(ROTATIONS), "vectors": len(wanted)}

    def _upsert(self, items: list[tuple[dict, dict, dict, int]]) -> None:
        images: dict[str, Image.Image] = {}
        for batch in _batches(items, BATCH):
            seen = []
            for _, _, page, rotation in batch:
                key = page["key"]
                if key not in images:
                    images[key] = Image.open(io.BytesIO(self._read(key))).convert("RGB")
                seen.append(turned(images[key], rotation))
            vectors = self._embedder.embed(seen)
            self._client.upsert(
                self._collection,
                points=[
                    models.PointStruct(
                        id=point_id(example["example_id"], page["page_number"], rotation),
                        vector=vector,
                        payload={
                            "label_id": label["label_id"],
                            "label_name": label.get("name") or "",
                            "example_id": example["example_id"],
                            "page_number": page["page_number"],
                            "key": page["key"],
                            "rotation": rotation,
                            "model": self._embedder.name,
                        },
                    )
                    for (label, example, page, rotation), vector in zip(batch, vectors, strict=True)
                ],
            )

    def remove_example(self, example_id: str) -> None:
        """Retire un exemple de l'index : toutes ses pages."""
        self.ensure_collection()
        self._client.delete(
            self._collection,
            points_selector=models.FilterSelector(
                filter=models.Filter(
                    must=[models.FieldCondition(key="example_id", match=models.MatchValue(value=example_id))]
                )
            ),
        )
