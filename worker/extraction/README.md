# worker/extraction

Worker Celery **dédié à l'extraction des entités** d'un dossier. Code, image et file Celery séparés de
`worker/classification`.

- File : `entity_extraction` (le backend y dépose `app.tasks.extract_dossier_entities`, voir
  `backend/app/celery_client.py`).
- Deux extractions de même niveau par document, déposées avec un champ `source` et chacune dans sa propre unité de
  calcul. Chaque définition d'entité a une **nature** (`entité` ou `sémantique`) qui décide de l'extraction :
  - **extraction sémantique par LLM** (`source=textual`), pour les définitions `sémantique` (valeur à comprendre ou à
    déduire). Elle reprend aussi les entités que l'agent RAG ne peut pas extraire (booléens) et toutes les entités quand
    `RAG_ENABLED=false`. Le texte des pages est découpé en lots selon un budget de jetons (`EXTRACTION_*`),
    chaque lot est envoyé au LLM en structured output avec un groupe de définitions d'entités, puis les doublons
    entre lots sont fusionnés ;
  - **extraction d'entités par un agent RAG** (`source=rag`), pour les définitions `entité` : par document, les pages
    (dans la portée de l'entité) sont découpées en passages (`RAG_CHUNK_SIZE`, `RAG_CHUNK_OVERLAP`) et vectorisés par
    le modèle d'embeddings du hub (`RAG_EMBEDDING_MODEL` ; vide ou en échec, la recherche est lexicale). La requête de
    chaque entité est sa **définition**, ou son **nom + type** sans définition. L'agent part des `RAG_TOP_K` passages
    les plus proches de chaque définition, peut relancer lui-même des recherches (`RAG_AGENT_MAX_STEPS` tours), puis
    rend valeur, confiance et passages recopiés mot pour mot, retrouvés dans la page pour les offsets et les zones.
    Les entités de type booléen restent à l'extraction sémantique. Un échec de l'agent n'interrompt pas l'extraction
    LLM. `RAG_ENABLED=false` le désactive. Chaque étape est journalisée (logs du worker et journal de l'étape du
    dossier) : index (passages, recherche dense ou lexicale), passages retenus par définition (`debug`), tours de
    recherche de l'agent et leurs requêtes (`debug`), entités rendues, déposées ou ignorées, durée. Voir `app/rag.py` et `app/entity_agent.py`.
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
- Aucun modèle local : l'image ne contient ni torch ni poids, la mémoire reste faible.
- Pas de S3 : seul le texte des pages est lu, via l'API interne du backend (`/api/internal/*`).

Variables : `CELERY_BROKER_URL` / `CELERY_RESULT_BACKEND` (ou `REDIS_URL`), `BACKEND_INTERNAL_URL`,
`INTERNAL_WORKER_TOKEN`, `OPENAI_API_KEY`, `OPENAI_API_BASE_URL`, `LLM_MODEL`, `EXTRACTION_*`, `RAG_ENABLED`,
`RAG_EMBEDDING_MODEL`, `RAG_EMBEDDING_BATCH_SIZE`, `RAG_CHUNK_SIZE`, `RAG_CHUNK_OVERLAP`, `RAG_TOP_K`,
`RAG_MAX_CONTEXT_CHARS`, `RAG_AGENT_MAX_STEPS`, `ZONE_LOCATION_ENABLED`, `TEMPLATE_MATCHING_QUEUE`,
`ZONE_LOCATE_TIMEOUT_SECONDS`.

Tests : `uv run pytest`.
