# Présence, version et capacités des workers

Chaque worker Celery publie dans Redis une fiche à durée de vie courte ; le backend la lit (épique #629). **Indicateur seulement** : aucune tâche n'est refusée parce qu'un worker paraît absent. Ni table, ni migration, ni route appelée par les workers.

## Clés Redis

| Clé | Type | Écrite par | Contenu | Durée de vie |
|---|---|---|---|---|
| `worker:presence:{worker}:{instance_id}` | texte (JSON) | thread de présence | la fiche | 60 s, réécrite toutes les 20 s |
| `worker:outcomes:{worker}:{instance_id}` | liste | fin de chaque tâche | `ok` ou `error`, le plus récent en tête, 20 au plus | 1 h après la dernière tâche |

`instance_id` est le nom de nœud Celery (`celery@<pod>`). La base Redis est celle de `REDIS_URL` ; à défaut, le broker. Le backend lit `REDIS_URL`.

## Fiche

`schema_version` (1), `instance_id`, `worker`, `version` (`dev` à défaut), `description`, `capabilities`, `queues` (réellement consommées), `models`, `concurrency`, `active_tasks`, `started_at`, `last_beat_at`.

Une fiche invalide ou d'une autre `schema_version` est ignorée ; une capacité inconnue du backend est laissée de côté. **Aucun secret** : ni URL, ni clé, ni message d'erreur, ni nom de document.

Le module `app/presence.py` est identique dans les huit workers (référence : `worker/document_process`), chacun ne déclarant que son manifeste dans `app/celery_app.py`.

## États

| État | Instance | Capacité (toutes ses instances) |
|---|---|---|
| `available` | moins de tâches que de places | au moins une disponible |
| `busy` | plus de place | aucune disponible, au moins une occupée |
| `degraded` | les 3 derniers résultats sont `error` | toutes dégradées |
| `absent` | | aucune instance |
| `unknown` | | Redis illisible |

Les capacités attendues sont fixées dans `backend/app/schemas/worker.py`.

Limites : trois documents illisibles à la suite suffisent à marquer une instance « dégradée » ; une tâche qui traite elle-même son erreur sans la laisser remonter compte comme un succès ; « en veille » (zéro réplica) ne se distingue pas d'« absent ».

## API

- `GET /api/admin/workers` (administrateurs) : capacités, états et instances. Toujours 200.
- `GET /api/workers/capabilities` (connectés) : les seules capacités `absent` ou `degraded`, sans autre détail. **Vide tant que `WORKER_NOTICES_ENABLED` n'est pas `true`** : à n'activer qu'après avoir vérifié qu'aucun environnement ne descend à zéro réplica.

La disponibilité du backend (`readiness`) ne dépend pas des workers.
