# syntax=docker/dockerfile:1

FROM python:3.12-slim AS builder
WORKDIR /app
ENV UV_NO_CACHE=1
COPY --from=ghcr.io/astral-sh/uv:latest /uv /usr/local/bin/uv
COPY pyproject.toml uv.lock* ./
RUN uv sync --no-dev --no-install-project
COPY app ./app
RUN uv sync --no-dev

# Le modèle d'images fait partie de l'image, téléchargé ici une fois : un pod ne télécharge rien au démarrage (rien à
# joindre depuis un réseau fermé, et les poids sont ceux qui ont été construits et scannés). Un autre modèle est un
# autre build (`--build-arg EMBEDDING_MODEL=...`), et ses vecteurs une autre collection (voir app/config.py).
FROM builder AS model
ARG EMBEDDING_MODEL=google/siglip2-base-patch16-224
RUN /app/.venv/bin/python -c "\
import os; from fastembed import ImageEmbedding; \
ImageEmbedding(os.environ['EMBEDDING_MODEL'], cache_dir='/models')" \
    && find /models -name '.locks' -prune -exec rm -rf {} +

FROM python:3.12-slim AS runtime
# pip est un outil de build : l'image d'exécution n'installe rien, et le pip livré avec l'image de base porte des CVE
# connues. Retiré plutôt que mis à jour, il n'y a rien à maintenir.
RUN python -m pip uninstall -y pip
# Correctifs de sécurité Debian publiés après l'image de base (Trivy, #249).
RUN apt-get update && apt-get upgrade -y --no-install-recommends && rm -rf /var/lib/apt/lists/*
RUN useradd --create-home --uid 1000 worker
WORKDIR /app
COPY --from=builder --chown=worker:worker /app/.venv /app/.venv
COPY --from=builder --chown=worker:worker /app/app /app/app
COPY --from=model --chown=worker:worker /models /models
ARG EMBEDDING_MODEL=google/siglip2-base-patch16-224
USER worker
ENV PATH="/app/.venv/bin:$PATH" \
    EMBEDDING_MODEL=$EMBEDDING_MODEL \
    EMBEDDING_CACHE_DIR=/models \
    HF_HUB_OFFLINE=1
HEALTHCHECK --interval=30s --timeout=10s --start-period=30s --retries=3 \
  CMD celery -A app.celery_app inspect ping -d celery@$HOSTNAME || exit 1
# `-c` : processus Celery, chacun avec son modèle en mémoire.
CMD ["celery", "-A", "app.celery_app", "worker", "--loglevel=info", "-c", "2"]
