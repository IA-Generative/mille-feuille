"""Ce qu'est chaque page d'un document : la page d'exemple d'un label à laquelle elle ressemble le plus, avec combien
elle lui ressemble, « autre » étant l'une des réponses.

La page est mise en vecteur et ses plus proches voisins sont cherchés parmi les pages d'exemple des labels demandés.
Une page d'exemple est indexée tournée des quatre façons : un voisin est un (label, exemple, page, rotation), on garde
le meilleur score de chaque label et l'on dit l'exemple, la page et la rotation qui l'ont donné.

Le score d'une page est sa similarité telle quelle (le cosinus, de 0 à 1), pas une part partagée entre les réponses :
la page est le label dont un exemple lui ressemble le plus, s'il atteint le seuil, et « autre » sinon."""

import io
from typing import Any

from PIL import Image
from qdrant_client import QdrantClient, models

from app.config import settings


class PageClassifier:
    def __init__(
        self,
        client: QdrantClient,
        embedder: Any,
        collection: str,
        threshold: float = settings.CLASSIFY_THRESHOLD,
        neighbours: int = settings.CLASSIFY_NEIGHBOURS,
    ) -> None:
        self._client = client
        self._embedder = embedder
        self._collection = collection
        self._threshold = threshold
        self._neighbours = neighbours

    @property
    def threshold(self) -> float:
        return self._threshold

    def classify(self, labels: list[dict], pages: list[bytes]) -> list[dict]:
        """Pour chaque page du document (à partir de 1), ce qu'elle peut être, la plus probable d'abord :
        `{page, classifications: [{label_id, label_name, example_id, page_number, confidence, rotation}]}`.
        « autre » n'a ni label, ni exemple, ni page, ni rotation, et le seuil pour score : il passe en tête quand
        aucun exemple n'atteint le seuil. Seuls les exemples des labels donnés sont cherchés (un exemple supprimé
        resté dans l'index n'est donc jamais rendu) ; sans exemple, chaque page est « autre »."""
        names = {label["label_id"]: label.get("name") or "" for label in labels}
        example_ids = [
            example["example_id"] for label in labels for example in label.get("examples") or [] if example.get("pages")
        ]
        images = [Image.open(io.BytesIO(data)).convert("RGB") for data in pages]
        vectors = self._embedder.embed(images) if images and example_ids else [[] for _ in images]
        return [
            {"page": number, "classifications": self._classes(example_ids, names, vector)}
            for number, vector in enumerate(vectors, start=1)
        ]

    def _classes(self, example_ids: list[str], names: dict[str, str], vector: list[float]) -> list[dict]:
        best: dict[str, Any] = {}
        if example_ids:
            found = self._client.query_points(
                self._collection,
                query=vector,
                query_filter=models.Filter(
                    must=[models.FieldCondition(key="example_id", match=models.MatchAny(any=example_ids))]
                ),
                limit=self._neighbours,
                with_payload=True,
            ).points
            for point in found:
                label_id = point.payload["label_id"]
                if label_id in names and (label_id not in best or point.score > best[label_id].score):
                    best[label_id] = point
        classes = [
            {
                "label_id": label_id,
                # Le nom que le backend donne au label, pas celui de l'indexation (le label a pu être renommé).
                "label_name": names[label_id],
                "example_id": point.payload["example_id"],
                "page_number": point.payload["page_number"],
                "confidence": min(1.0, max(0.0, point.score)),
                "rotation": point.payload["rotation"],
            }
            for label_id, point in best.items()
        ]
        classes.append(
            {
                "label_id": None,
                "label_name": None,
                "example_id": None,
                "page_number": None,
                # Rien à quoi comparer : « autre » est la seule réponse, et une réponse sûre.
                "confidence": self._threshold if example_ids else 1.0,
                "rotation": None,
            }
        )
        # Une page pile au seuil est ce label : le tri est stable et « autre » vient en dernier.
        return sorted(classes, key=lambda c: -c["confidence"])
