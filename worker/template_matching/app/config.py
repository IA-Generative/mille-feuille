import re

from pydantic_settings import BaseSettings, SettingsConfigDict

DEFAULT_REDIS_URL = "redis://localhost:6379/0"


class WorkerSettings(BaseSettings):
    # Broker et résultats Celery. En Kubernetes, le secret `millefeuille-redis` fournit `REDIS_URL` (avec le mot de
    # passe) : à défaut de `CELERY_BROKER_URL` / `CELERY_RESULT_BACKEND` (docker-compose), c'est lui qui sert.
    REDIS_URL: str = ""
    CELERY_BROKER_URL: str = ""
    CELERY_RESULT_BACKEND: str = ""
    CELERY_QUEUE_NAME: str = "template_matching"

    # Les captures des pages et des exemples sont lues dans le même bucket que les autres workers.
    AWS_ENDPOINT_URL: str = "http://localhost:9000"
    AWS_ACCESS_KEY_ID: str = "rustfsadmin"
    AWS_SECRET_ACCESS_KEY: str = "rustfsadmin"
    AWS_S3_BUCKET_NAME: str = "mille-feuille"

    # La base de vecteurs : une page d'exemple de chaque label, tournée des quatre façons. Changer de modèle change la
    # taille des vecteurs : chaque modèle a sa collection (`collection_name`).
    QDRANT_URL: str = "http://localhost:6333"
    QDRANT_API_KEY: str = ""
    QDRANT_COLLECTION: str = "millefeuille-label-examples"

    # Le modèle qui fait les vecteurs (fastembed, ONNX, sans torch), embarqué dans l'image au build (voir Dockerfile).
    EMBEDDING_MODEL: str = "google/siglip2-base-patch16-224"
    EMBEDDING_CACHE_DIR: str = ""

    # Une page est la page d'exemple d'un label à laquelle elle ressemble le plus (similarité cosinus, 0 à 1) si elle
    # atteint ce seuil ; en dessous, rien ne lui ressemble assez : elle est « autre ».
    CLASSIFY_THRESHOLD: float = 0.80
    # Combien de points une page demande : toutes les rotations de toutes les pages d'exemple d'une analyse.
    CLASSIFY_NEIGHBOURS: int = 256

    SSL_VERIFY: bool = True
    SSL_CA_BUNDLE: str = ""

    model_config = SettingsConfigDict(case_sensitive=True, env_file=(".env", ".env.local"), extra="ignore")

    @property
    def ssl_verify(self) -> bool | str:
        if not self.SSL_VERIFY:
            return False
        return self.SSL_CA_BUNDLE or True

    @property
    def celery_broker_url(self) -> str:
        return self.CELERY_BROKER_URL or self.REDIS_URL or DEFAULT_REDIS_URL

    @property
    def celery_result_backend(self) -> str:
        return self.CELERY_RESULT_BACKEND or self.REDIS_URL or DEFAULT_REDIS_URL

    def collection_name(self) -> str:
        """La collection du modèle courant : « millefeuille-label-examples--google-siglip2-base-patch16-224 »."""
        return f"{self.QDRANT_COLLECTION}--{re.sub(r'[^a-z0-9]+', '-', self.EMBEDDING_MODEL.lower()).strip('-')}"


settings = WorkerSettings()
