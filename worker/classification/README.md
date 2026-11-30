# worker/classification

Worker Celery **dédié à la classification** des pages d'un dossier. Code, image et file Celery séparés de
`worker/extraction`.

- File : `classification` (le backend y dépose `app.tasks.classify_dossier`, voir `backend/app/celery_client.py`).
- Deux classifications par page, déposées avec un champ `source` et chacune dans sa propre unité de calcul :
  - **textuelle** (`source=textual`) : capture lue sur S3, description par un VLM, puis classification par un LLM en
    structured output parmi les labels de l'analyse ;
  - **visuelle** (`source=visual`) : la capture est comparée aux **pages d'exemple** des labels qui en ont, par le
    worker `worker/template_matching` (file `template_matching`, la réponse est attendue `VISUAL_TIMEOUT_SECONDS`).
    La prédiction dit quelle page de quel exemple a été reconnue (`example_id`, `example_page_number`) : l'extraction
    y reporte les zones des entités. Voir `app/visual.py`. **Un label sans exemple n'est classé que par la
    textuelle** ; sans aucun exemple dans l'analyse, pas de classification visuelle. Une page qui ne ressemble assez à
    aucun exemple n'a pas de label visuel. Un échec visuel n'interrompt pas la textuelle ; une page sans capture n'a
    pas de classification visuelle. `VISUAL_CLASSIFICATION_ENABLED=false` la désactive.
- Mono-label par défaut ; multi-label si `analyses.multi_label` est vrai (une prédiction par label retenu ; en visuel,
  tous ceux dont un exemple atteint le seuil de ressemblance de `worker/template_matching`).
- Aucun modèle embarqué : ni torch ni poids dans l'image.
- Il parle au backend par l'API interne (`/api/internal/*`) : aucun accès direct à la base.

Variables : `CELERY_BROKER_URL` / `CELERY_RESULT_BACKEND` (ou `REDIS_URL`), `BACKEND_INTERNAL_URL`,
`INTERNAL_WORKER_TOKEN`, `AWS_*` (S3), `OPENAI_API_KEY`, `OPENAI_API_BASE_URL`, `LLM_MODEL`, `VLM_MODEL`,
`VISUAL_CLASSIFICATION_ENABLED`, `TEMPLATE_MATCHING_QUEUE`, `VISUAL_TIMEOUT_SECONDS`.

Tests : `uv run pytest`.
