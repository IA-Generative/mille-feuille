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

## Jeu de référence (précision, rappel, F1)

Il mesure ce que le modèle **trouve et manque**, ce que les relectures ne disent pas.

### Le jeu

Une **version** du jeu fige les pages vérifiées en entier des dossiers de l'analyse visibles de la personne qui la
crée, avec leurs résultats attendus (validés, corrigés ou ajoutés à la main, sans les rejetés), copiés. Sont écartées :
les pages où un résultat attend une décision, celles d'un dossier dont la classification ou l'extraction n'a pas
abouti, et celles dont la vérification ne couvre plus aucune classe ni entité en cours. Supprimer un dossier retire ses
pages de toutes les versions.

### La mesure

« Mesurer la version en cours » relance les modèles sur les pages d'une version du jeu, avec les définitions telles
qu'au lancement. **Rien n'est écrit sur les pages ni dans les dossiers**, et leurs résultats existants ne sont pas
mesurés. La classification (textuelle et visuelle) passe d'abord, puis l'extraction (LLM et agent RAG, à portée limitée
d'après les classes trouvées par la mesure elle-même). Seules les pages du jeu sont lues : une valeur qui demande une
page voisine, absente du jeu, ne sera pas trouvée.

- Une page (classification) ou un document (extraction) en échec ne compte pas, et la mesure est « incomplète ».
- Une mesure arrêtée ou en échec ne montre pas de chiffres.
- Une seule mesure à la fois par analyse. Les jetons consommés sont comptés par mesure (`token_usages.measure_id`).
- Un worker arrêté brutalement laisse la mesure « en cours » : l'arrêter à la main avant d'en relancer une.

### Les comptes

Seules les propositions sont enregistrées ; comptes et erreurs sont calculés à la lecture
(`app/services/reference_compare.py`). Texte : casse, accents et espaces ignorés. Dates, nombres et booléens : par leur
valeur. Identifiants : sans ponctuation. Une valeur fausse compte « en trop » et « manquée ». Classes et entités sont
rapprochées par identifiant ; une page ne mesure que celles pour lesquelles elle a été vérifiée.

Précision = justes / (justes + en trop) ; rappel = justes / (justes + manqués). Sans cas, le taux n'est pas donné : ce
n'est pas 0 %.

### Qui voit quoi

Tout demande « Configurer une analyse ». Les comptes portent sur toutes les pages du jeu ; le détail des erreurs
(valeurs, document, page) n'est donné que pour les dossiers visibles de la personne, les autres sont seulement comptées.

## Mesure par objet (groupes d'extraction)

Quand l'analyse a des [groupes d'extraction](extraction-par-document.md#groupes-dextraction), une mesure compte aussi, par groupe et par document : les objets retrouvés, manqués et en trop, et par champ les valeurs justes, **mal placées** (bonne valeur dans un autre objet), en trop et manquées. Précision : justes / (justes + mal placées + en trop). Rappel : justes / (justes + mal placées + manquées).

Les objets attendus et trouvés sont rapprochés comme à la relance : des champs d'identification différents l'interdisent, puis il faut des valeurs communes. Les valeurs se comparent comme dans le reste de la mesure, et une page ne compte pour un champ que si elle a été vérifiée pour lui.

Le jeu retient le numéro d'objet de chaque valeur depuis la migration `e7a9c1d3f5b8` : une version figée avant ne se mesure pas par objet. Une valeur ajoutée depuis le tableau des résultats est rattachée à une page (celle choisie, sinon celle de son objet). Une valeur annotée dans la liseuse porte l'objet choisi (`group_object` à la création de l'élément ; un groupe unique a l'objet 1). Limites : une valeur annotée avant ce choix, ou ajoutée par l'API sans `group_object`, n'entre pas dans les objets attendus ; la comparaison entre deux mesures ne porte pas sur les objets. Les erreurs se lisent avec `GET /api/analyses/{id}/reference-set/measures/{measure_id}/object-errors?group=`.
