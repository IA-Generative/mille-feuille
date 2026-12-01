# Où chercher une entité : labels, exemples et zones

Un **label** de classification a des **documents d'exemple**. Une **entité** peut dire où elle est **attendue** : les pages
classées dans **un ou plusieurs labels** et, facultatif, des **zones** tracées sur ces exemples. Elle est cherchée dans
**tout le dossier** dans tous les cas ; chaque valeur dit si elle a été trouvée là où elle était attendue.

## Définitions

- **Exemples d'un label** (`label_examples`, fichiers dans S3 sous `analyses/{id}/label-examples/`) : PDF, PNG, JPEG ou
  WebP, 10 Mo au plus, 10 par label. Routes sous `/api/analyses/{id}/classification/labels/{label}/examples` : liste,
  ajout (tout ou rien), fichier, suppression. Ils sont aussi dans `GET /api/analyses/{id}` (`labels[].examples`).
  Retirer un label ou supprimer l'analyse supprime leurs fichiers.
- `EntityDefinition.label_ids` (table `entity_definition_labels`) : labels de l'analyse où l'entité est attendue
  (aucun : nulle part en particulier). Un label utilisé par une entité ne peut pas être retiré (422, avec le nom des entités).
- `EntityDefinition.zones` : rectangles `{x0, y0, x1, y1, example_id?}` en **fractions** de la page (0 à 1,
  `x1 > x0`, `y1 > y0`), 20 au plus. `example_id` : l'exemple sur lequel la zone a été tracée ; supprimer l'exemple
  garde le rectangle mais efface ce lien. Une zone suppose des documents de même gabarit (formulaires).
- **Identifiants stables** : `PUT /classification/labels` et `PUT /extraction/entities` acceptent un `id` par élément
  et le conservent (avant, chaque enregistrement recréait les lignes). Un `id`, un label ou un exemple inconnu de
  l'analyse est refusé (422). L'ordre est porté par `position`.
- **Historique** : les versions sauvegardent `id`, `label_ids` et `zones` ; les anciennes (sans ces champs) se
  restaurent toujours. À la restauration, un label ou un exemple disparu depuis est écarté (l'entité cherche alors
  partout, ou sur toute la page).

## Droits

Modifier les **labels**, les **entités** et les **exemples** (ajout, retrait, restauration d'une version) est réservé au
**créateur de l'analyse et aux administrateurs** (403 sinon), comme le nom et la description. La lecture reste ouverte à
toute personne connectée : l'analyse, la liste des exemples et leurs fichiers. L'interface passe en lecture seule pour les
autres (pas de bouton de modification, de suppression ni de restauration). Le reste de la configuration d'une analyse
(prompts, agents, statuts…) reste ouvert à tout utilisateur connecté en attendant #576.

## À l'extraction

Le worker `extraction` applique la portée (`worker/extraction/app/scope.py`) :

1. Une entité avec des labels attend la fin de la classification du dossier (nouvelle tentative toutes les 5 s, une heure au plus) ; une classification en échec n'est pas attendue.
2. `GET /api/internal/dossiers/{id}/page-labels` donne les labels de chaque page selon la **valeur retenue** de l'analyse courante : la correction d'un instructeur prime, un label rejeté ne compte pas. Une page est lue si elle est classée dans **l'un** des labels de l'entité.
3. Les définitions de **même portée** (mêmes labels, mêmes zones) sont extraites ensemble. Avec des zones, le texte de la page est **masqué hors des zones**, sans changer sa longueur : GLiNER et le LLM ne lisent que la zone, passages et bbox restent exacts.
4. **Puis tout le reste** : les pages hors des labels et, sur celles des labels, le texte hors des zones. Les deux passes ne se recouvrent pas : chaque texte est lu une fois. Chaque prédiction porte `in_scope` (`true` : là où c'était attendu ; `false` : ailleurs ; vide : rien d'attendu). Une valeur trouvée ailleurs est marquée « à vérifier » dans l'analyse et signalée à l'écran. Aucune page dans les labels, ou page sans texte positionné quand une zone est demandée : le texte est lu comme « ailleurs », et l'étape le dit.
5. Sans redressement de la page, la zone s'applique telle quelle : elle suppose des documents de même gabarit.

Les empreintes de la relance incrémentale suivent les pages et le texte lus : changer un label ou une zone recalcule les unités de ce groupe, pas celles des autres.

Des entités sémantiques **liées** sont lues aux endroits de chacune d'elles : voir [extraction par document](extraction-par-document.md#entités-liées).

## Pas encore fait

- Les agents et les réponses préparées lisent les valeurs sans distinguer celles trouvées ailleurs.

- Les **exemples ne sont pas versionnés** (ajout et retrait ne passent pas par l'historique des labels).
- L'API éphémère et le MCP ne permettent pas de définir la portée d'une entité.
