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

    # Hub LLM (compatible API OpenAI) - mêmes variables que côté backend (voir app.config.llm.LlmSettings).
    OPENAI_API_KEY: str = ""
    OPENAI_API_BASE_URL: str = ""
    # Modèle texte pour l'extraction d'entités.
    LLM_MODEL: str = "llama-3.3-70b-instruct"

    # Report des zones d'une entité sur une page reconnue visuellement (worker `template_matching`, voir
    # app/zone_location.py) : sa file, et combien de temps on attend sa réponse pour une page.
    ZONE_LOCATION_ENABLED: bool = True
    TEMPLATE_MATCHING_QUEUE: str = "template_matching"
    ZONE_LOCATE_TIMEOUT_SECONDS: float = 60

    # Agent d'extraction par RAG (app/entity_agent.py) : pour les entités de nature « entité », il ne lit que les
    # passages les plus proches de chaque définition (requête = définition, ou nom + type), et peut relancer des
    # recherches. `RAG_EMBEDDING_MODEL` : modèle d'embeddings du hub (`/embeddings`) ; vide, la recherche est lexicale.
    RAG_ENABLED: bool = True
    RAG_EMBEDDING_MODEL: str = ""
    RAG_EMBEDDING_BATCH_SIZE: int = 32
    # Passages : taille et chevauchement (en caractères), nombre rendu par requête, budget du contexte initial, et
    # nombre de tours de recherche que l'agent peut ajouter.
    RAG_CHUNK_SIZE: int = 800
    RAG_CHUNK_OVERLAP: int = 120
    RAG_TOP_K: int = 4
    RAG_MAX_CONTEXT_CHARS: int = 12000
    RAG_AGENT_MAX_STEPS: int = 3

    # Taille de batch pour l'extraction d'entités : nombre de pages
    # envoyées en un seul appel LLM (compromis contexte/coût).
    # (Mode « legacy » uniquement, voir EXTRACTION_MODE.)
    EXTRACTION_BATCH_SIZE: int = 5

    # Extraction d'entités (issue #126) :
    # - "by_document" : un appel par (lot de pages d'un même document × groupe
    #   de définitions) ; les lots sont définis par un budget de jetons.
    # - "legacy" : l'ancien comportement (lots de EXTRACTION_BATCH_SIZE pages
    #   sur tout le dossier, toutes les définitions dans un seul appel), à
    #   garder le temps de valider le nouveau découpage sur de vrais dossiers.
    EXTRACTION_MODE: str = "by_document"
    # Budget total d'un appel (texte des pages + définitions + prompt + réponse),
    # en jetons estimés (un jeton ~ 4 caractères).
    EXTRACTION_MAX_TOKENS: int = 8000
    # Part du budget réservée à la réponse du LLM.
    EXTRACTION_RESERVED_OUTPUT_TOKENS: int = 1500
    # Pages communes entre deux lots consécutifs d'un document (pour ne pas
    # couper une entité qui s'étend sur deux lots).
    EXTRACTION_OVERLAP_PAGES: int = 1
    # Taille des groupes de définitions d'entités (0 : un seul groupe).
    EXTRACTION_DEFINITIONS_PER_GROUP: int = 8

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
