# Qualité et métriques

## Juger les résultats d'une analyse (#100)

- À la fin de chaque étape (classification, extraction), la conversation du dossier affiche une **carte de relecture** : les résultats de l'analyse courante, les moins sûrs d'abord (`GET /api/dossiers/{id}/analyse-dossier/review`). Les mêmes boutons sont sur la page d'analyse du dossier.
- **Juste** ou **Faux** avec une raison (mauvaise classe, valeur erronée, élément en trop, élément manquant, mauvaise page ou source, autre) et un commentaire facultatif.
- **Toute personne qui voit le dossier peut juger.** Corriger la valeur demande toujours la permission de modifier.
- **Rien n'est effacé** : la prédiction du modèle reste ; chaque jugement s'ajoute (`analysis_element_verdicts`, ajout seul) et porte sur la version jugée. L'avis d'une personne est son dernier jugement ; ceux des autres restent visibles.
- Seule l'analyse la plus récente, non figée, se juge.

## Métriques d'une analyse (#102)

`GET /api/analyses/{id}/quality?version=&model=`, pour qui a « Configurer une analyse » (ou super admin). Onglet « Qualité » de l'analyse.

- Par classe (valeur proposée par le modèle) et par entité : résultats, **jugés**, **justes** (le dernier jugement est « juste »), corrigés, rejetés, ajoutés à la main.
- **Un résultat non jugé n'est pas compté juste.**
- Exemples de corrections, pris dans les seuls dossiers visibles de la personne.
- Fiabilité : étapes en échec, documents sans texte, durée médiane, jetons par dossier.
- Comparaison : la même route pour une autre version.

## Qualité du chat (#101)

Réservé aux **super admins** (rôle administrateur de Keycloak). Onglet « Qualité du chat » de l'administration.

- `GET /api/admin/chat-quality?days=` : chiffres sans contenu ni nom (pouces, raisons, durée, erreurs, outils, jetons du chat).
- `GET /api/admin/chat-quality/audit` : les réponses mal notées, sans leur contenu.
- `GET /api/admin/chat-quality/audit/{message_id}` : la question, la réponse, les sources et les étapes. **Chaque ouverture est inscrite au journal du dossier** (`conversation_audited`), visible de ses membres.

À faire hors code : informer les utilisateurs qu'un audit est possible, et fixer avec la protection des données la durée pendant laquelle il l'est.
