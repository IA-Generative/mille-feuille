from pydantic_settings import BaseSettings, SettingsConfigDict

DEFAULT_REDIS_URL = "redis://localhost:6379/0"


class WorkerSettings(BaseSettings):
    # Broker et résultats Celery. En Kubernetes, le secret `millefeuille-redis` fournit `REDIS_URL` (avec le mot de
    # passe) : à défaut de `CELERY_BROKER_URL` / `CELERY_RESULT_BACKEND` (docker-compose), c'est lui qui sert.
    REDIS_URL: str = ""
    CELERY_BROKER_URL: str = ""
    CELERY_RESULT_BACKEND: str = ""

    BACKEND_INTERNAL_URL: str = "http://localhost:8000"
    INTERNAL_WORKER_TOKEN: str = ""

    # RustFS en local/dev, un bucket S3 réel en prod (mêmes noms de variables que le backend, voir StorageSettings) :
    # les captures de pages y sont lues.
    AWS_ENDPOINT_URL: str = "http://localhost:9000"
    AWS_ACCESS_KEY_ID: str = "rustfsadmin"
    AWS_SECRET_ACCESS_KEY: str = "rustfsadmin"
    AWS_S3_BUCKET_NAME: str = "mille-feuille"

    # Hub LLM (compatible API OpenAI) - mêmes variables que côté backend (voir app.config.llm.LlmSettings).
    OPENAI_API_KEY: str = ""
    OPENAI_API_BASE_URL: str = ""
    # Modèle vision pour décrire la capture de chaque page (VLM).
    VLM_MODEL: str = "pixtral-12b-2409"
    # Modèle texte pour la classification.
    LLM_MODEL: str = "llama-3.3-70b-instruct"

    # Classification visuelle : en plus de la classification textuelle, une page est comparée aux pages d'exemple des
    # labels qui en ont, par le worker `template_matching` (sa file, et combien de temps on attend sa réponse). Le
    # modèle, le seuil et la base de vecteurs sont les réglages de ce worker-là.
    VISUAL_CLASSIFICATION_ENABLED: bool = True
    TEMPLATE_MATCHING_QUEUE: str = "template_matching"
    VISUAL_TIMEOUT_SECONDS: float = 120

    # Vérification des certificats TLS des appels sortants (backend, LLM, S3). Activée par défaut ;
    # `SSL_CA_BUNDLE` (fichier PEM) ajoute une autorité interne ; `SSL_VERIFY=false` la désactive :
    # dépannage uniquement, jamais en production.
    SSL_VERIFY: bool = True
    SSL_CA_BUNDLE: str = ""

    model_config = SettingsConfigDict(case_sensitive=True, env_file=(".env", ".env.local"), extra="ignore")

    @property
    def ssl_verify(self) -> bool | str:
        """Paramètre `verify` de httpx et boto3 : `False`, le chemin d'une CA, ou `True`."""
        if not self.SSL_VERIFY:
            return False
        return self.SSL_CA_BUNDLE or True

    @property
    def celery_broker_url(self) -> str:
        return self.CELERY_BROKER_URL or self.REDIS_URL or DEFAULT_REDIS_URL

    @property
    def celery_result_backend(self) -> str:
        return self.CELERY_RESULT_BACKEND or self.REDIS_URL or DEFAULT_REDIS_URL

    @property
    def is_configured(self) -> bool:
        return bool(self.OPENAI_API_KEY and self.OPENAI_API_BASE_URL)


settings = WorkerSettings()
