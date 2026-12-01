# Banc d'essai GLiNER

Mesure l'extraction d'entités « Simple » (GLiNER, `worker/extraction/app/gliner.py`) sur des documents français **entièrement inventés**.

## Contenu

| Fichier | Rôle |
|---|---|
| `data/dev/`, `data/test/` | 6 000 documents, un par ligne (JSONL) : `texte`, `attendu` (entité → valeurs), `absentes`, `variante` |
| `data/entites.json` | Les entités de chaque type : nom technique, libellé lisible, définitions courte et détaillée, famille |
| `parametres.json` | Les réglages comparés. Modifier ce fichier suffit pour en essayer d'autres |
| `generate.py`, `schemas.py` | Refont les données (même graine, mêmes données) |
| `run.py`, `score.py` | Extraction, puis métriques |
| `resultats/<mode>/` | `RAPPORT.md`, `metriques.csv`, `historique.csv` (une ligne par mesure), `resume.json` ; commités par la CI |

Variantes : `propre`, `ocr` (bruit de lecture), `tableau`, `long` (plusieurs fenêtres du modèle). `dev` sert à choisir les réglages, `test` à les vérifier : une formulation par information est réservée au test.

## Paramètres de `parametres.json`

| Clé | Effet |
|---|---|
| `modele` | Modèle Hugging Face |
| `libelles` | Ce qui est envoyé : `prod` (nom technique + définition détaillée), `prod_courte`, `technique`, `lisible`, `lisible_courte`, `lisible_longue` |
| `par_appel` | Entités par appel (0 : toutes celles du type) |
| `taille_morceau`, `recouvrement` | Découpage des longs textes, en mots |
| `chevauchement` | `flat`, `nested`, `longest` |
| `seuil` | 0,05 : les autres seuils sont calculés en filtrant ; sinon le modèle tourne à ce seuil |
| `valeurs` | `list` (toutes les occurrences) ou `str` (une seule valeur) |
| `documents` | `courts`, `longs`, `tous` |
| `via` | `worker` : appelle le code de production |
| `verifier`, `complet` | Mesuré aussi sur `test` ; inclus dans le mode complet |

## Sur la CI

Le workflow `GLiNER benchmark` se lance quand le code d'inférence (`gliner.py`, `config.py`, dépendances) ou ce dossier change. Il ne bloque rien, et commite `resultats/` sur la branche : faire `git pull` ensuite. Les prédictions brutes restent 30 jours dans les artefacts.

- **echantillon** (automatique) : tous les réglages, sur 4 documents courts et 2 longs par couple (type, variante).
- **complet** (à la main, onglet Actions, une fois le workflow sur `main`) : les 6 000 documents pour `worker`, `prod` et `lisible`, en 8 parts.

## Limites

Documents fabriqués à partir de gabarits : les chiffres servent à comparer des réglages et à voir une régression, pas à prédire la qualité sur de vrais dossiers.
