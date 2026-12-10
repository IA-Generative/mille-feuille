# Classification et extraction d'un document : guide d'utilisation (API + clé)

Ce guide montre comment classer les pages d'un document et en extraire les entités **avec une clé d'API**, en
`curl`. Chaque page / chaque document peut recevoir **deux résultats**, un par méthode :

| Route | Source `textual` | Autre source |
|---|---|---|
| Classification | texte de la page : OCR + description VLM + LLM | `visual` : la capture comparée aux **pages d'exemple** des labels (SigLIP2 en ONNX, CPU) ; seulement pour les labels qui ont des exemples |
| Extraction | LLM, sur le texte des pages | `rag` : un **agent** qui cherche les passages proches de vos définitions (RAG) puis en extrait les valeurs |

Le principe général de l'API éphémère (TTL, purge, `persist`) est décrit dans [ephemeral-api.md](ephemeral-api.md).

> En Python, le SDK [`millefeuille-ephemeral`](../sdks/python/millefeuille-ephemeral/README.md) fait tout cela en un appel : `client.classify(...)` et `client.extract(...)` créent le run, attendent le résultat et le renvoient typé.

Dans les exemples, la clé est dans `$KEY` et l'adresse du serveur dans `$BASE` (à remplacer) :

```bash
export BASE=https://mille-feuille.example.com
export KEY=la-cle-renvoyee-a-la-creation
```

## 1. Obtenir une clé d'API

Une clé d'API (« token d'application ») identifie un compte de service. Elle se crée **une fois**, depuis une session
connectée (Keycloak) ; elle n'est affichée **qu'à la création** : conservez-la.

**Depuis un terminal** (compte Keycloak avec mot de passe) : on obtient d'abord un jeton de session, puis on crée la
clé.

```bash
ACCESS=$(curl -sS -X POST "$BASE/api/auth/token" --get \
  --data-urlencode "username=prenom.nom" --data-urlencode "password=…" | jq -r .access_token)

curl -sS -X POST "$BASE/api/app-tokens" \
  -H "Authorization: Bearer $ACCESS" -H "Content-Type: application/json" \
  -d '{"name": "mon-integration"}'
```

**Depuis le navigateur** : ouvrez `$BASE/api/auth/login`, connectez-vous, puis allez sur `$BASE/api/docs` (Swagger) et
exécutez `POST /api/app-tokens` avec `{"name": "mon-integration"}` (la session est réutilisée).

La réponse contient le champ `token`, la clé à conserver :

```json
{ "id": "6b0f…", "name": "mon-integration", "created_by": "…", "created_at": "…", "token": "k3J9…" }
```

Ensuite, **chaque appel** envoie la clé, au choix, dans l'en-tête `X-App-Token` ou en jeton Bearer. Les deux sont
équivalents (même identité, mêmes droits) :

```bash
-H "X-App-Token: $KEY"
# ou
-H "Authorization: Bearer $KEY"
```

Ces routes acceptent aussi un **access token Keycloak** en Bearer (`Authorization: Bearer $ACCESS`, voir ci-dessus) :
les runs sont alors rattachés à votre compte plutôt qu'à la clé, et seul ce compte les voit. Dans les exemples
suivants, `X-App-Token` peut toujours être remplacé par l'une de ces formes.

Sans clé valide : `401`. Une clé ne voit que les runs qu'elle a créés (un run d'une autre clé répond `404`).

### Variante : clé d'API de l'environnement (sans compte)

Si l'exploitant a défini la variable d'environnement `EPHEMERAL_API_KEY` du backend, cette valeur sert directement de
clé : pas de compte Keycloak ni de `POST /api/app-tokens`. Elle s'envoie comme les autres clés (`X-App-Token` ou
`Authorization: Bearer`). Contraintes :

- **toujours non persistant** : `persist=true` répond `403`, sur toutes les routes de création ;
- **limitée à ses propres analyses** : elle ne peut lancer un run que sur une analyse éphémère qu'elle a créée, jamais
  sur une analyse classique de la plateforme ni sur celle d'un autre (`404`) ;
- tous ses porteurs partagent les mêmes ressources (une seule identité).

## 2. Classification : labels, définitions, mono ou multi-label

### Lancer

```bash
curl -sS -X POST "$BASE/api/ephemeral/classifications" \
  -H "X-App-Token: $KEY" \
  -F "file=@./dossier-client.pdf" \
  -F 'labels=[
        {"name": "CNI",      "definition": "Carte nationale d identité française"},
        {"name": "RIB",      "definition": "Relevé d identité bancaire"},
        {"name": "Facture",  "definition": "Facture avec montants et TVA"}
      ]' \
  -F "multi_label=false"
```

| Champ (multipart) | Obligatoire | Rôle |
|---|---|---|
| `file` | oui | Un seul document (PDF, Office, image). |
| `labels` | oui | **JSON** : liste `[{"name", "definition"}]`, au moins un label. |
| `multi_label` | non (`false`) | `false` : un seul label par page et par source. `true` : un ou plusieurs. |
| `classification_prompt` | non | Consigne complémentaire pour la classification textuelle (LLM). |
| `persist` | non (`false`) | `true` : conserve le run indéfiniment au lieu de le purger. |
| `?ttl_hours=48` | non (24) | Durée de conservation du **résultat** après la fin du run (1 à 17520). |

Réponse `201` :

```json
{ "run_id": "0c6e2f1e-3b0a-4f0e-9d65-2f5b1c9f7a10" }
```

### Lire le résultat

Le traitement est asynchrone : relancez le `GET` jusqu'à ce que `status` vaille `terminé` (ou `échec`).

```bash
RUN=0c6e2f1e-3b0a-4f0e-9d65-2f5b1c9f7a10

curl -sS "$BASE/api/ephemeral/classifications/$RUN" -H "X-App-Token: $KEY" | jq
```

Statuts : `en_attente`, `en_cours`, `terminé`, `arrêté`, `échec` (alors `error` contient le message). Un script qui
attend la fin est donné en fin de document.

```json
{
  "run_id": "0c6e2f1e-3b0a-4f0e-9d65-2f5b1c9f7a10",
  "status": "terminé",
  "error": null,
  "expires_at": "2026-10-14T10:32:00Z",
  "documents": [
    {
      "name": "dossier-client.pdf",
      "pages": [
        {
          "page_number": 1,
          "labels": [
            { "prediction_id": "7c1e…", "name": "CNI", "confidence": 0.96, "source": "textual" },
            { "prediction_id": "a94b…", "name": "CNI", "confidence": 0.99, "source": "visual" }
          ]
        },
        {
          "page_number": 2,
          "labels": [
            { "prediction_id": "03d2…", "name": "RIB", "confidence": 0.91, "source": "textual" },
            { "prediction_id": "e5f0…", "name": "Facture", "confidence": 0.62, "source": "visual" }
          ]
        }
      ]
    }
  ]
}
```

Comment le lire :

- `labels` est **une liste par page** : les labels `textual` d'abord, puis les `visual`, chacun trié par confiance
  décroissante. Ici la page 2 est classée « RIB » par le texte mais « Facture » par l'apparence : c'est l'intérêt
  d'avoir les deux.
- **Filtrez sur `source`** plutôt que de supposer que les deux sont présents. Une page n'a pas de label `visual`
  si aucun label de l'analyse n'a de document d'exemple (les labels passés directement dans la requête n'en ont
  jamais), si elle n'a pas de capture, si elle ne ressemble assez à aucun exemple, ou si la comparaison a échoué (la
  classification textuelle n'en est jamais affectée).
- Avec `multi_label=true`, chaque source peut renvoyer plusieurs labels. En visuel, tous les labels dont un exemple
  atteint le seuil de ressemblance (0,80 par défaut) sont retenus.
- La confiance `visual` est la **ressemblance** (cosinus, de 0 à 1) entre la page et la page d'exemple la plus proche
  du label, pas une part partagée entre vos labels. Elle ne se compare pas directement à la confiance `textual`.

Ne garder qu'une source avec `jq` :

```bash
curl -sS "$BASE/api/ephemeral/classifications/$RUN" -H "X-App-Token: $KEY" \
  | jq '[.documents[].pages[] | {page: .page_number, visual: [.labels[] | select(.source=="visual")]}]'
```

### Conseils pour la source `visual`

La page est comparée aux **documents d'exemple** de chaque label (un PDF compte une page d'exemple par page, chacune
indexée tournée des quatre façons). Ajoutez un exemple par variante du document (recto, verso, ancienne et nouvelle
version d'un formulaire) : c'est ce qui marche le mieux pour les documents à mise en page stable. Un courrier libre
se reconnaît mieux par son texte.

## 3. Extraction d'entités : définitions et résultat par page

### Lancer

```bash
curl -sS -X POST "$BASE/api/ephemeral/extractions" \
  -H "X-App-Token: $KEY" \
  -F "file=@./dossier-client.pdf" \
  -F 'entities=[
        {"name": "nom",            "definition": "Nom de famille de la personne", "type": "texte"},
        {"name": "date_naissance", "definition": "Date de naissance",             "type": "date"},
        {"name": "adresse",        "definition": "Adresse postale complète",      "type": "texte"},
        {"name": "montant",        "definition": "Montant en euros",              "type": "nombre"}
      ]'
```

| Champ (multipart) | Obligatoire | Rôle |
|---|---|---|
| `file` | oui | Un seul document. |
| `entities` | oui | **JSON** : liste `[{"name", "definition", "type"}]`, au moins une entité. |
| `extraction_prompt` | non | Consigne complémentaire pour l'extraction par le LLM. |
| `persist`, `?ttl_hours=` | non | Comme pour la classification. |

`type` : `texte`, `date`, `nombre`, `booléen` ou `identifiant`. **La `definition` est importante** : c'est elle que
L'agent RAG cherche avec la définition de l'entité, ou son nom et son type sans définition. Les entités de type
`booléen` ne sont extraites que par le LLM : l'agent extrait du texte présent dans le document, pas des oui/non.

Réponse `201` : `{ "run_id": "…" }`.

### Lire le résultat

```bash
curl -sS "$BASE/api/ephemeral/extractions/$RUN" -H "X-App-Token: $KEY" | jq
```

```json
{
  "run_id": "…",
  "status": "terminé",
  "error": null,
  "expires_at": "2026-10-14T10:32:00Z",
  "documents": [
    {
      "name": "dossier-client.pdf",
      "pages": [
        {
          "page_number": 1,
          "entities": [
            { "prediction_id": "11aa…", "name": "nom", "value": "Dupont", "confidence": 0.9, "source": "textual", "pages": [1, 2] },
            { "prediction_id": "22bb…", "name": "nom", "value": "Dupont", "confidence": 0.97, "source": "rag", "pages": [1, 2] },
            { "prediction_id": "33cc…", "name": "date_naissance", "value": "12 mars 1985", "confidence": 0.99, "source": "rag", "pages": [1] }
          ]
        },
        {
          "page_number": 2,
          "entities": [
            { "prediction_id": "11aa…", "name": "nom", "value": "Dupont", "confidence": 0.9, "source": "textual", "pages": [1, 2] },
            { "prediction_id": "22bb…", "name": "nom", "value": "Dupont", "confidence": 0.97, "source": "rag", "pages": [1, 2] }
          ]
        }
      ]
    }
  ]
}
```

Comment le lire :

- Les entités sont **rangées par page**. Une entité trouvée sur plusieurs pages apparaît sur **chacune d'elles**, et
  `pages` donne **toutes** ses pages (ici `[1, 2]`).
- Les entités `textual` (LLM) viennent d'abord, puis les `rag`. La même valeur peut apparaître avec les deux
  sources : c'est un signal de fiabilité.
- L'agent RAG ne lit que les passages proches de la définition et cite le texte **mot pour mot** ; le LLM lit les pages
  entières et peut reformuler ou normaliser la valeur.
- Côté agent RAG, une même valeur trouvée sur plusieurs pages (casse ignorée) est fusionnée en une seule entité, avec la
  meilleure confiance.

Valeurs de chaque entité, toutes sources confondues :

```bash
curl -sS "$BASE/api/ephemeral/extractions/$RUN" -H "X-App-Token: $KEY" \
  | jq '[.documents[].pages[].entities[] | {name, value, source}] | unique'
```

## 4. Dire si c'est bon ou mauvais, et obtenir des métriques

Chaque label et chaque entité porte un `prediction_id`. Vous pouvez dire, prédiction par prédiction, si elle est **bonne**
(`correct`) ou **mauvaise** (`incorrect`) ; l'API en tire des métriques par méthode (`source`), par label ou entité, et par
run.

### Donner des verdicts

```bash
curl -sS -X POST "$BASE/api/ephemeral/runs/$RUN/feedback" \
  -H "X-App-Token: $KEY" -H "Content-Type: application/json" \
  -d '{
    "items": [
      {"prediction_id": "7c1e…", "verdict": "correct"},
      {"prediction_id": "e5f0…", "verdict": "incorrect", "expected_name": "RIB"},
      {"prediction_id": "22bb…", "verdict": "incorrect"}
    ]
  }'
```

- `verdict` : `correct` ou `incorrect`. Un nouveau verdict sur la même prédiction **remplace** le précédent.
- `expected_name` (facultatif, labels seulement, avec `incorrect`) : le label qui était attendu. Il alimente la matrice de
  confusion.
- Jusqu'à 500 verdicts par appel. `422` si un `prediction_id` n'appartient pas au run, ou si `expected_name` vise une entité.
- Relire vos verdicts : `GET /api/ephemeral/runs/$RUN/feedback`.

### Lire les métriques

```bash
# D'un run
curl -sS "$BASE/api/ephemeral/runs/$RUN/metrics" -H "X-App-Token: $KEY" | jq

# De tous vos runs (filtres : kind=label|entity, source=textual|visual|rag (gliner : anciens résultats), since=date ISO)
curl -sS "$BASE/api/ephemeral/metrics?source=visual" -H "X-App-Token: $KEY" | jq
```

Métriques d'un run (extrait) :

```json
{
  "run_id": "…",
  "status": "terminé",
  "document_count": 1,
  "page_count": 2,
  "duration_seconds": 41.2,
  "steps": [ { "kind": "classification", "status": "terminé", "duration_seconds": 12.4 } ],
  "volume": [
    { "kind": "label", "source": "textual", "predictions": 2, "pages": 2, "avg_confidence": 0.935, "min_confidence": 0.91, "max_confidence": 0.96 },
    { "kind": "label", "source": "visual",  "predictions": 2, "pages": 2, "avg_confidence": 0.805, "min_confidence": 0.62, "max_confidence": 0.99 }
  ],
  "by_name": [ { "kind": "label", "source": "textual", "name": "CNI", "predictions": 1, "avg_confidence": 0.96 } ],
  "classification_agreement": { "pages_compared": 2, "pages_agreeing": 1, "agreement_rate": 0.5 },
  "quality": [
    { "kind": "label", "source": "textual", "evaluated": 2, "correct": 2, "incorrect": 0, "precision": 1.0,
      "avg_confidence_correct": 0.935, "avg_confidence_incorrect": null },
    { "kind": "label", "source": "visual", "evaluated": 2, "correct": 1, "incorrect": 1, "precision": 0.5,
      "avg_confidence_correct": 0.99, "avg_confidence_incorrect": 0.62 }
  ],
  "confusion": [ { "source": "visual", "predicted": "Facture", "expected": "RIB", "count": 1 } ]
}
```

- **`volume`, `by_name`, `steps`, `classification_agreement`** existent **sans aucun verdict** : volumes, confiances,
  durées, et accord entre la classification textuelle et la visuelle page par page (deux méthodes indépendantes qui
  s'accordent sont plus fiables).
- **`quality`** n'apparaît qu'avec des verdicts. `precision` = part des prédictions jugées bonnes parmi celles qui ont reçu
  un verdict. `avg_confidence_correct` et `avg_confidence_incorrect` montrent si la confiance est bien calibrée (la
  première doit être nettement plus haute que la seconde).
- **`confusion`** : combien de fois « prédit » a été pris pour « attendu » (`expected_name`).
- `GET /api/ephemeral/metrics` agrège tous vos runs et ajoute `by_name` (précision par label ou entité et par méthode).
- Vos métriques ne concernent que vos runs : une clé ne voit jamais celles d'une autre (`404` pour un run d'autrui).

### Ce qui est conservé (et ce qui ne l'est pas)

Un run éphémère est supprimé pour ne pas garder le contenu des documents. Les métriques reposent donc sur un
**condensé non sensible**, conservé à part, qui contient seulement : les **noms** des labels et entités (ceux de votre
analyse), la **méthode** (`source`), la **confiance**, le **numéro de page** et le **rang du document**, le statut et les
durées. Il ne contient **jamais** le contenu des pages, les **valeurs extraites** (le `value` d'une entité), ni les noms
de fichiers.

- Ce condensé et vos verdicts **survivent à la purge du résultat** : vous pouvez encore lire les métriques d'un run, et
  même lui donner des verdicts, après `expires_at`. En revanche les valeurs ne sont plus lisibles à ce moment-là : si
  vous devez les relire pour juger, jugez avant l'expiration.
- Durée de conservation : `EPHEMERAL_METRICS_RETENTION_DAYS` (365 jours par défaut ; `0` = jamais supprimé).
- Tout supprimer pour un run : `DELETE /api/ephemeral/runs/$RUN/metrics` (supprime son condensé et vos verdicts).
  Supprimer le run lui-même (`DELETE /api/ephemeral/runs/$RUN`) ne les efface pas.

## 5. Nettoyage, arrêt, erreurs

```bash
# Arrêter un run en cours
curl -sS -X POST "$BASE/api/ephemeral/runs/$RUN/stop" -H "X-App-Token: $KEY"

# Supprimer le run et son résultat tout de suite (sans attendre le TTL)
curl -sS -X DELETE "$BASE/api/ephemeral/runs/$RUN" -H "X-App-Token: $KEY"
```

Sans `persist=true`, le document, ses pages et l'analyse créée pour l'appel sont **supprimés dès la fin du run** ; seul
le résultat reste lisible jusqu'à `expires_at`.

| Code | Cause |
|---|---|
| `400` | `ttl_hours` hors bornes (1 à 17520). |
| `401` | Clé absente ou invalide. |
| `404` | Run inconnu, expiré (sauf pour les métriques et verdicts, conservés plus longtemps), ou créé par une autre clé. |
| `422` | `labels` / `entities` : JSON invalide, liste vide, champ manquant ou `type` inconnu ; ou `file` manquant. |

## 6. Exemple complet (script)

```bash
#!/usr/bin/env bash
# Usage : BASE=… KEY=… ./classer.sh mon-document.pdf
set -euo pipefail
: "${BASE:?}" "${KEY:?}"
H=(-H "X-App-Token: $KEY")

RUN=$(curl -sS -X POST "$BASE/api/ephemeral/classifications" "${H[@]}" \
  -F "file=@$1" \
  -F 'labels=[{"name":"CNI","definition":"Carte nationale d identité"},{"name":"RIB","definition":"Relevé d identité bancaire"}]' \
  -F multi_label=false | jq -r .run_id)

while :; do
  OUT=$(curl -sS "$BASE/api/ephemeral/classifications/$RUN" "${H[@]}")
  STATUS=$(jq -r .status <<<"$OUT")
  [[ "$STATUS" == "en_attente" || "$STATUS" == "en_cours" ]] || break
  sleep 3
done

[[ "$STATUS" == "terminé" ]] || { jq -r '.error // .status' <<<"$OUT" >&2; exit 1; }
jq -r '.documents[].pages[] | "page \(.page_number): " + ([.labels[] | "\(.name) (\(.source), \(.confidence))"] | join(", "))' <<<"$OUT"
```

Le même script fonctionne pour l'extraction en remplaçant `classifications` par `extractions` et le champ `labels` par
`entities`.

## Pour les exploitants

Les deux sources supplémentaires tournent **sur CPU**, dans les workers dédiés `worker/template_matching` (SigLIP2 en
ONNX, vecteurs des exemples dans Qdrant, appelé par `worker/classification`) et `worker/extraction` (agent RAG, sans modèle local : embeddings par le hub), dont le premier embarque son
modèle dans l'image (rien n'est téléchargé au démarrage) ; prévoir ~1 Go de mémoire pour lui. Elles
se désactivent sans toucher au code avec `VISUAL_CLASSIFICATION_ENABLED=false` (worker de classification) et
`RAG_ENABLED=false` : l'API répond alors avec la seule source `textual`. Détails dans les README des workers.
