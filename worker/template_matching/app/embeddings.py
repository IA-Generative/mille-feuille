"""Des images aux vecteurs : proches quand les images se ressemblent. Un modèle d'images de fastembed (SigLIP, CLIP…),
en ONNX : ni torch ni GPU."""

from typing import Protocol

from PIL import Image

from app.config import settings


class Embedder(Protocol):
    name: str
    dimension: int

    def embed(self, images: list[Image.Image]) -> list[list[float]]: ...


class FastEmbedder:
    """Les poids sont lus dans le dossier de cache (embarqués dans l'image) ; le modèle est chargé à la première
    image."""

    def __init__(self, name: str, cache_dir: str | None = None) -> None:
        from fastembed import ImageEmbedding

        self.name = name
        self._cache_dir = cache_dir
        self._model = None
        supported = {m["model"]: m for m in ImageEmbedding.list_supported_models()}
        if name not in supported:
            raise ValueError(f"Modèle d'images inconnu {name!r} ; connus : {', '.join(sorted(supported))}")
        self.dimension = int(supported[name]["dim"])

    def embed(self, images: list[Image.Image]) -> list[list[float]]:
        if self._model is None:
            from fastembed import ImageEmbedding

            self._model = ImageEmbedding(self.name, cache_dir=self._cache_dir)
        return [vector.tolist() for vector in self._model.embed(images)]


_embedder: Embedder | None = None


def get_embedder() -> Embedder:
    global _embedder
    if _embedder is None:
        _embedder = FastEmbedder(settings.EMBEDDING_MODEL, settings.EMBEDDING_CACHE_DIR or None)
    return _embedder
