from pydantic_settings import BaseSettings, SettingsConfigDict


class WorkerNoticeSettings(BaseSettings):
    """Messages aux utilisateurs sur les capacités indisponibles (#634)."""

    # Désactivé par défaut : là où l'autoscaling descend à zéro réplica, « absent » est normal et le message
    # tromperait. À activer après vérification de chaque environnement.
    WORKER_NOTICES_ENABLED: bool = False

    model_config = SettingsConfigDict(case_sensitive=True, env_file=(".env", ".env.local"), extra="ignore")
