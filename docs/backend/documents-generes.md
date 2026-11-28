# Documents générés : droits, conservation et métriques

## Qui peut quoi

| Action | Il faut |
|---|---|
| Voir les brouillons, valeurs, journaux et documents ; télécharger | Voir le dossier |
| Créer un brouillon, renseigner des champs, générer, archiver ou rétablir un document | Permission « Générer » |
| Valider ou rejeter une valeur | Permission « Valider » |
| Gérer les modèles ; lire les métriques | Administrateur |

Un dossier non visible répond 404. Aucune route usager n'existe. Tout document est « interne » ; aucune route ne change cette visibilité (une diffusion serait une action distincte, #96).

## Conservation

- Brouillons, valeurs, journaux des champs et documents **suivent le dossier** : supprimés avec lui, fichiers du stockage compris. Aucune durée propre tant qu'une règle métier n'est pas fixée.
- Un document généré **ne se supprime pas seul** : il s'archive et se rétablit.
- Le journal du dossier garde qui a généré, téléchargé, archivé et rétabli, et quand. Un aperçu à l'écran n'est pas un téléchargement.
- Les journaux techniques ne reçoivent que des identifiants et le type des erreurs, jamais une valeur de champ.

## Métriques de génération (#145)

`GET /api/admin/document-metrics?group_by=field|template|prompt_version|model`, filtrable par `since`, `until`, `template_id`, `prompt_version`, `model` et `origin` (`agent` par défaut, ou `analysis`).

- Chaque proposition a une issue : acceptée, modifiée, rejetée, régénérée (remplacée sans décision) ou en attente. Les taux portent sur les propositions tranchées.
- Une décision est comptée avec la version de prompt et le modèle de la proposition qu'elle tranche.
- `mean_correction` va de 0 (identique) à 1 ; `not_filled` compte les champs sans valeur.
- Comparer deux prompts ou deux modèles : grouper par `prompt_version` ou `model`.
- `GET …/examples` donne les plus fortes corrections. Elles reprennent des valeurs de dossiers : réservé aux administrateurs, et tracé pour un dossier hors de leurs groupes.
