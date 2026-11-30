# worker/extraction

Worker Celery **dédié à l'extraction des entités** d'un dossier. Code, image et file Celery séparés de
`worker/classification`.

- File : `entity_extraction` (le backend y dépose `app.tasks.extract_dossier_entities`, voir
  `backend/app/celery_client.py`).
- Deux extractions de même niveau par document, déposées avec un champ `source` et chacune dans sa propre unité de
  calcul. Chaque définition d'entité a une **nature** (`entité` ou `sémantique`) qui décide de l'extraction :
  - **extraction sémantique par LLM** (`source=textual`), pour les définitions `sémantique` (valeur à comprendre ou à
    déduire). Elle reprend aussi les entités que GLiNER ne peut pas extraire (booléens) et toutes les entités quand
    `GLINER_ENABLED=false`. Le texte des pages est découpé en lots selon un budget de jetons (`EXTRACTION_*`),
    chaque lot est envoyé au LLM en structured output avec un groupe de définitions d'entités, puis les doublons
    entre lots sont fusionnés ;
  - **extraction d'entités par GLiNER2.5** (`source=gliner`), pour les définitions `entité` : un modèle d'extraction (CPU, torch) reçoit les définitions comme descriptions
    (`nom -> définition`) et extrait des valeurs littéralement présentes dans chaque page, au-dessus de
    `GLINER_THRESHOLD`. Une même valeur trouvée sur plusieurs pages est une seule entité qui couvre ces pages. Les
    entités de type booléen sont ignorées (ce ne sont pas des empans de texte). Voir `app/gliner.py`. Un échec
    GLiNER n'interrompt pas l'extraction LLM. `GLINER_ENABLED=false` le désactive.
- **Où chercher** : une définition peut être limitée aux pages classées dans **un ou plusieurs labels** et,
  facultatif, à des **zones** de la page (`label_ids`, `zones`). Les définitions de même portée sont extraites ensemble, dans le dossier
  tel qu'elles le voient (`app/scope.py`) : seulement les pages de ces labels (valeur retenue de la classification, lue par
  `GET /api/internal/dossiers/{id}/page-labels`) et, avec des zones, le texte de la page **masqué hors des zones**
  (même longueur, les intervalles de caractères restent exacts). Une zone tracée sur une page d'exemple est
  **reportée** sur chaque page du dossier où la classification visuelle a reconnu cette page d'exemple (worker
  `worker/template_matching`, points clés et homographie : un scan décalé, tourné ou à une autre échelle garde ses
  zones) ; sans reconnaissance, ou si le report échoue, la zone s'applique telle qu'elle a été tracée
  (`app/zone_location.py`, `ZONE_LOCATION_ENABLED`). Une entité dont une zone est tracée sur un exemple attend donc
  aussi la classification. Une entité limitée à des labels attend la fin de la
  classification (nouvelle tentative toutes les 5 s, une heure au plus) ; une classification en échec n'est pas
  attendue. Aucune page dans ces labels : rien n'est extrait, et l'étape le dit. Une page sans texte positionné (OCR)
  est écartée quand une zone est demandée.
- Le modèle (`GLINER_MODEL`, `fastino/gliner2.5-multi-v1` par défaut, multilingue) est embarqué dans l'image au
  build : le worker ne télécharge rien au démarrage. Prévoir ~1,5 Go de mémoire.
- Pas de S3 : seul le texte des pages est lu, via l'API interne du backend (`/api/internal/*`).

Variables : `CELERY_BROKER_URL` / `CELERY_RESULT_BACKEND` (ou `REDIS_URL`), `BACKEND_INTERNAL_URL`,
`INTERNAL_WORKER_TOKEN`, `OPENAI_API_KEY`, `OPENAI_API_BASE_URL`, `LLM_MODEL`, `EXTRACTION_*`, `GLINER_ENABLED`,
`GLINER_MODEL`, `GLINER_NUM_THREADS`, `GLINER_THRESHOLD`, `ZONE_LOCATION_ENABLED`, `TEMPLATE_MATCHING_QUEUE`,
`ZONE_LOCATE_TIMEOUT_SECONDS`.

Tests : `uv run pytest`.
