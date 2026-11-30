# worker/template_matching - classification visuelle par les exemples des labels, et report des zones

Worker Celery qui **reconnaît une page** d'après les documents d'exemple des labels, et **reporte sur elle les zones**
tracées sur la page d'exemple reconnue. Repris du worker du même nom de Croquembouche, avec les labels et leurs
exemples à la place des modèles. Il ne lit ni n'écrit la base : tout arrive dans le message (labels, clés S3 des
captures), et le résultat est la valeur de retour, attendue par le worker qui a demandé.

- File `template_matching`. Les workers `worker/classification` (classification visuelle) et `worker/extraction`
  (report des zones) y déposent leurs demandes ; le backend y dépose l'indexation et le retrait des exemples.
- **Les exemples** : le backend découpe un PDF d'exemple en captures, une par page, à l'envoi
  (`<clé de l'exemple>.pages/<n>.png`) ; une image est sa seule page. Un label arrive comme
  `{label_id, name, examples: [{example_id, pages: [{page_number, key}]}]}`.
- **Les vecteurs** (`app/index.py`) : chaque page d'exemple, tournée des quatre façons, est mise en vecteur par
  **SigLIP2** (`EMBEDDING_MODEL`, `google/siglip2-base-patch16-224` par défaut, fastembed en **ONNX** : ni torch ni
  GPU) et rangée dans **Qdrant** (`QDRANT_URL`, `QDRANT_API_KEY`), collection `QDRANT_COLLECTION--<modèle>` : un autre
  modèle a d'autres vecteurs, donc sa collection. Chaque point porte le label (identifiant et nom), l'exemple et le
  numéro de page. Son identifiant est tiré de (exemple, page, rotation) : indexer de nouveau remplace.
- **Classer** (`app/classify.py`) : la page est comparée aux pages d'exemple **des seuls labels donnés** ; le score
  d'un label est la meilleure ressemblance (cosinus, 0 à 1) d'une de ses pages d'exemple, avec la page et la rotation
  qui l'ont donnée. « autre » vaut le seuil (`CLASSIFY_THRESHOLD`, 0,80) : une page qui ne l'atteint pour aucun label
  est « autre ». Avant de classer, les pages d'exemple pas encore indexées le sont : l'index se remet à jour tout
  seul (analyse copiée, base de vecteurs vidée).
- **Reporter les zones** (`app/project.py`) : la page d'exemple et la page du dossier sont comparées par leurs points
  clés (SIFT), les correspondances qui s'accordent sur une homographie (RANSAC) disent où l'exemple se trouve sur la
  page, et les zones y sont reportées. Une page qui porte plusieurs fois l'exemple a plusieurs résultats.

## Tâches

| Tâche | Prend | Rend |
| ----- | ----- | ---- |
| `template_matching.classify_pages` | `labels`, `page_keys` (captures des pages, clés S3) | `[{page, classifications: [{label_id, label_name, example_id, page_number, confidence, rotation}]}]`, la plus probable d'abord, « autre » sans label |
| `template_matching.locate_zones` | `example_page_key`, `page_key`, `zones` (polygones `[{x, y}]` en fractions de la page) | `[{confidence, inliers, zones}]`, le plus sûr d'abord ; rien si la page n'est pas celle de l'exemple |
| `template_matching.index_labels` | `labels` | `{pages, vectors}` |
| `template_matching.remove_example` | `example_id` | - |
| `template_matching.ping` | - | `"pong"` |

## Image

`python:3.12-slim`, `pip` retiré, non root. Le modèle d'images est téléchargé **au build** (`--build-arg
EMBEDDING_MODEL=...`) et embarqué : le pod ne télécharge rien (`HF_HUB_OFFLINE=1`). Chaque processus Celery charge le
modèle (~0,4 Go) : prévoir ~1 Go par processus.

Variables : `CELERY_BROKER_URL` / `CELERY_RESULT_BACKEND` (ou `REDIS_URL`), `CELERY_QUEUE_NAME`, `AWS_*` (S3),
`QDRANT_URL`, `QDRANT_API_KEY`, `QDRANT_COLLECTION`, `EMBEDDING_MODEL`, `EMBEDDING_CACHE_DIR`, `CLASSIFY_THRESHOLD`,
`CLASSIFY_NEIGHBOURS`, `SSL_VERIFY`, `SSL_CA_BUNDLE`.

## Tests

```bash
uv run pytest     # Qdrant en mémoire et un faux modèle d'images ; le report des zones sur de vraies images
```
