# Assistant du dossier : questions en trop, fichiers inconnus, définitions inaccessibles

## Symptômes

- L'assistant pose presque systématiquement des questions, par exemple pour savoir où trouver une information.
- Interrogé sur les documents du dossier, il répond qu'il n'y en a pas.
- Il ne sait pas répondre sur le sens d'un label ou d'une entité de l'analyse.

## Causes (établies à la lecture du code, non reproduites)

| Cause | Effet |
| --- | --- |
| La liste des fichiers n'était donnée qu'au planificateur, pas au modèle qui répond ni à la boucle d'outils. | « Il n'y a pas de document » ; questions pour savoir où chercher. |
| La boucle d'outils pouvait poser une question avec une consigne large, sans savoir pourquoi la recherche était vide. | Interroger la personne plutôt que chercher. |
| La définition de l'analyse n'était lisible qu'en mode outils. | Une question sur une définition était cherchée dans les documents. |
| `view_entities` ne gardait que la première valeur d'une entité, avec les pages de toutes. | Une valeur fausse attribuée à une page, au chat comme aux agents. |
| Les listes lisaient les valeurs du modèle, pas les corrections. | Une valeur corrigée ou rejetée ressortait telle quelle. |

## Correctifs de cette livraison

1. **Fichiers connus** : nom, source, nombre de pages et état du texte, donnés à la réponse rapide, à la boucle d'outils et
   au planificateur.
2. **Moins de questions** : interdiction de demander où se trouve une information ; une question seulement si la demande
   a plusieurs sens, et une seule.
3. **Recherche vide expliquée** : la boucle d'outils sait que la recherche n'a rien donné et doit lire les pages, puis dire
   pourquoi elle ne trouve pas.
4. **Définitions** : la réponse rapide reçoit la définition de l'analyse (labels, entités, consignes).
5. **Valeurs justes** : toutes les valeurs, chacune avec ses fichiers et pages, la correction d'un instructeur en priorité,
   les valeurs rejetées écartées, et la mention « trouvée hors de l'endroit demandé ».

Les consignes 2 et 3 sont des instructions au modèle : le code ne les impose pas.

## À vérifier après déploiement

| Question à poser | Attendu |
| --- | --- |
| « Quels documents y a-t-il ? » | La liste des fichiers, avec leur état. |
| « C'est quoi l'entité X ? » | Sa définition dans l'analyse, sans recherche dans les documents. |
| « Quelle est la date de Y ? » (absente) | « Je ne la trouve pas », sans question en retour. |
| Une entité à plusieurs valeurs | Chaque valeur avec ses propres pages. |

Le détail d'une réponse (bouton à côté des pouces) dit quel chemin elle a pris.

## Reste à faire

- **`read_page` ne distingue pas les fichiers** : il prend un numéro de page seul, et deux fichiers ont chacun une page 1.
  Seule celle du dernier fichier est lisible. Il faut ajouter le fichier à l'outil.
- Dans le journal des tâches : choisir une tâche, et noter « en attente de la classification » ou « de l'extraction de
  texte ».
- Si la recherche reste vide sur un dossier dont le texte est disponible : vérifier son indexation.
