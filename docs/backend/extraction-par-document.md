# Extraction par document, groupes de définitions et empreintes

Issue : [#126](https://github.com/IA-Generative/mille-feuille/issues/126) (parent [#113](https://github.com/IA-Generative/mille-feuille/issues/113)). Prépare la relance incrémentale ([#119](https://github.com/IA-Generative/mille-feuille/issues/119)).

## Pourquoi

Avant, l'extraction découpait **toutes les pages du dossier** en lots de 5, tous documents confondus, avec **toutes les définitions dans un seul appel**. Conséquences :
- ajouter ou retirer une page décalait tous les lots suivants : tout aurait été recalculé à la moindre modification ;
- une entité qui s'étend sur deux lots était tronquée (ses pages sont filtrées sur celles du lot) ;
- les numéros de page sont propres à chaque document, mais la correspondance numéro → page était commune à tout le dossier : avec deux documents ayant chacun une page 1, une entité trouvée dans le second pouvait être rattachée à la page 1 du premier.

## Le nouveau découpage

Pour chaque **document**, chaque **groupe de définitions** et chaque **lot de pages**, un appel au LLM = une **unité de calcul** (voir #112).

1. **Par document** : aucun lot ne chevauche deux documents.
2. **Lots définis par un budget de jetons**, pas par un nombre de pages. Le budget compte ensemble le texte du lot, les définitions du groupe, le prompt, l'instruction fixe et la réponse attendue. Un document qui tient dans le budget donne un seul lot ; une page plus grande que le budget forme son propre lot (elle n'est pas coupée).
3. **Recouvrement** d'une page entre deux lots consécutifs d'un même document, pour ne pas couper une entité. Les doublons qui en résultent (même définition, même valeur, casse et espaces ignorés) sont fusionnés.
4. **Groupes de définitions de taille fixe**, dans l'ordre de la liste de l'analyse. Ajouter une définition **à la fin** ne change que le dernier groupe ; en insérer une **au milieu** décale les suivants (ils seront recalculés).

Les jetons sont **estimés** (un jeton ≈ 4 caractères), sans dépendance à un tokenizer : c'est une approximation.

## Les empreintes

Chaque unité est déclarée au backend avec l'**empreinte de ses entrées** (`input_fingerprint`, sha256) :

| Unité | Entrées hachées |
|---|---|
| Classification (une page) | texte de la page, capture (clé S3), labels, prompt, modèle LLM et modèle VLM |
| Extraction (lot × groupe) | texte de chaque page du lot (dans l'ordre), définitions du groupe, prompt, modèle |
| Agent (une étape) | prompt, outils, modèle de l'agent **et** empreintes des unités de classification et d'extraction qu'il lit |

Toutes incluent une **version du pipeline** (`PIPELINE_VERSION` côté worker, `AGENT_PIPELINE_VERSION` côté backend) à incrémenter quand la logique d'une étape change de façon à modifier ses résultats.

Une empreinte ne dépend **ni de la valeur du résultat, ni des identifiants** de page ou d'exécution : deux exécutions aux entrées identiques donnent les mêmes empreintes. Elles servent à la **relance incrémentale** (#119) : une unité dont l'empreinte est inchangée est reprise de l'analyse précédente au lieu d'être recalculée (voir `relance-incrementale.md`).

## Réglages (worker)

| Variable | Défaut | Rôle |
|---|---|---|
| `EXTRACTION_MODE` | `by_document` | `legacy` restaure l'ancien comportement (lots de `EXTRACTION_BATCH_SIZE` pages sur tout le dossier, toutes les définitions en un appel) |
| `EXTRACTION_MAX_TOKENS` | `8000` | budget total d'un appel |
| `EXTRACTION_RESERVED_OUTPUT_TOKENS` | `1500` | part réservée à la réponse |
| `EXTRACTION_OVERLAP_PAGES` | `1` | pages communes entre lots consécutifs |
| `EXTRACTION_DEFINITIONS_PER_GROUP` | `8` | taille des groupes (`0` : un seul groupe) |
| `EXTRACTION_BATCH_SIZE` | `5` | mode `legacy` uniquement |

**Ces valeurs sont des points de départ, pas des valeurs mesurées.** Elles doivent être ajustées sur de vrais dossiers, avec la fenêtre de contexte du modèle utilisé (`LLM_MODEL`).

## Ce qui n'est pas mesuré

- **La qualité d'extraction** : le nouveau découpage change ce que voit le LLM à chaque appel (moins de contexte par appel, mais plus d'appels). À comparer avant/après sur de vrais dossiers : entités trouvées, entités manquantes ou en trop, confiance.
- **Le coût** : plusieurs groupes de définitions renvoient le même texte au LLM.
- **La fusion des doublons** écarte aussi une valeur légitimement répétée (même définition, même valeur) à plusieurs endroits d'un même document.

Pour revenir en arrière le temps de la validation : `EXTRACTION_MODE=legacy` sur le worker `agent_execution` (les empreintes sont alors calculées aussi, sur l'ancien découpage). Ce mode garde l'ancien défaut de correspondance des numéros de page entre documents.

## Code

- `worker/agent_execution/app/extraction_planner.py` : groupes, budget, lots, doublons (fonctions pures).
- `worker/agent_execution/app/fingerprint.py` : empreintes.
- `worker/agent_execution/app/tasks/extraction.py`, `classification.py` : unités déclarées avec leur empreinte.
- `backend/app/services/analysis_builder.py` : empreinte des unités d'agent.
- Tests : `worker/agent_execution/tests/test_extraction_planner.py`, `test_tasks.py` ; `backend/tests/test_analysis_generation.py`.

## Nature des définitions : entité ou sémantique

Chaque définition d'entité porte une **nature** (`entity_definitions.nature`) qui décide de l'extraction qui la traite. Les deux extractions sont de même niveau, chacune dans ses propres unités de calcul :

- **`entité`** (« simple » à l'écran) : valeur littéralement présente dans le texte (nom, date, numéro). Extraite par l'**agent RAG** (`source=rag`) : il cherche les passages proches de la définition (ou du nom + type) dans l'**index de recherche du dossier** (voir `recherche-dossier.md` ; la tâche attend qu'il soit à jour, et sans index les entités reviennent au LLM), puis en extrait la valeur. GLiNER a été retiré ; ses anciennes prédictions gardent `source=gliner`. **Limite** : l'agent ne lit que les passages les plus proches (`RAG_TOP_K`, `RAG_MAX_CONTEXT_CHARS`, tours de recherche de l'agent), pas tout le document : une valeur éloignée de la définition ou répétée à beaucoup d'endroits peut être manquée. Pour une extraction exhaustive, la nature `sémantique` (lecture de toutes les pages par le LLM) ou des réglages plus larges.
- **`sémantique`** (par défaut pour une nouvelle entité, y compris quand l'API ne précise pas la nature) : valeur qui demande de comprendre le texte (résumé, objet de la demande, déduction). Extraite par le **LLM** (`source=textual`), avec le découpage par document ci-dessus.

Le LLM reprend aussi les entités que l'agent RAG ne peut pas extraire (type booléen) et toutes les entités quand `RAG_ENABLED=false` : elles ne resteraient sinon extraites par personne. La migration passe en `sémantique` les définitions existantes de type booléen ; les autres restent des entités. La nature entre dans l'empreinte des unités (`PIPELINE_VERSION` passe à `pipeline-2` : la première relance recalcule tout).

## Groupes d'extraction

Un **groupe** réunit des entités qui décrivent un même objet : le requérant (groupe `unique`), ou chaque infraction (`plusieurs`) avec sa date, son lieu et ses points.

**Définition.** `analyses.extraction_groups` : `[{id, name, instructions, cardinality}]`. Une entité d'un groupe porte son nom (`group_name`), `identifies` (elle identifie l'objet) et `multiple` (plusieurs valeurs par objet). Elle est sémantique et porte les labels et les zones de son groupe : la portée et son contrôle sont ceux d'une entité seule. `PUT /api/analyses/{id}/extraction/entities` reçoit `entities` et `groups` ; sans `groups`, les groupes existants sont conservés. Avec des groupes, les noms d'entités sont uniques, et un groupe a au moins une entité. Les groupes sont versionnés et restaurés avec les entités.

**Extraction** (`worker/extraction/app/groups.py`). Par document et par groupe, une unité de calcul : un appel au LLM par lot de pages, avec un schéma construit depuis le groupe (une liste d'objets, un champ par entité). Les objets des lots sont ensuite fusionnés :

- groupe `unique` : un seul objet ; deux valeurs différentes d'un champ sont gardées toutes les deux et signalées dans le journal ;
- groupe `plusieurs` : deux objets de lots différents sont le même si leurs champs d'identification sont présents et égaux ; à défaut, seulement s'ils sont identiques. Deux objets d'un même lot restent distincts.

**Doutes.** Deux objets restent distincts mais sont signalés quand ils viennent de lots différents (le modèle ne les a pas vus côte à côte), ont une valeur en commun et qu'aucun champ à une seule valeur ne les oppose. Leurs valeurs, comme les valeurs contradictoires d'un champ à une seule valeur, sont déposées avec `review_reason` : leurs éléments d'analyse sont « à revoir », la raison est affichée au-dessus du groupe et le journal du traitement les cite.

Un document où le groupe a été trouvé là où il était attendu (labels, zones) n'est pas relu ailleurs pour lui. Une réponse illisible fait échouer l'étape.

**Résultats.** Chaque prédiction d'un champ porte `group_name` et `group_object` (numéro de l'objet dans le document). La vue des résultats d'un dossier les range en fiche (groupe unique) ou en tableau, avec les champs de `GET /api/dossiers/{id}/extraction-groups` ; une valeur mène à sa page.

**Corrections.** `POST /api/dossiers/{id}/analyses-dossier/{analysis_id}/objects` (droit « valider ») change, retire, ajoute ou déplace les valeurs des objets d'un groupe dans un document. Un geste est enregistré en bloc (409 si une valeur a changé entre-temps ou est verrouillée). Le numéro d'objet est porté par les **versions** (`analysis_element_versions.group_object`) : un déplacement s'historise et se restaure.

**Relance.** Une unité de groupe inchangée est reprise telle quelle. Sinon (`app/services/object_carryover.py`), chaque ancien objet est rapproché d'un nouveau par ce que le modèle y avait trouvé, les champs d'identification d'abord (des identifiants différents interdisent le rapprochement). Les corrections sont rejouées sur l'objet reconnu et marquées « à revoir » ; sans correspondance, la valeur de la personne garde un objet à part ; un objet entièrement retiré le reste, signalé « à revoir » dans l'analyse du dossier.

**Pages vérifiées.** Pour un champ de groupe, ce qu'une page « vérifiée en entier » couvre inclut le groupe, sa cardinalité, sa consigne et « plusieurs valeurs » : les changer remet la page « à revérifier » pour ces champs seulement. Changer les labels, les zones ou les champs d'identification ne le fait pas.

**Agents et conversation.** L'outil `view_entities` (agents, conversation, réponses préparées) rend les valeurs des groupes **par objet**, d'après l'analyse courante, avec les champs absents ; elles ne figurent plus dans la liste à plat, qui fusionne les valeurs identiques.

**Modèles de documents.** Un champ de modèle peut avoir pour source un groupe (`element_kind: group`, type `objects`). Le brouillon reprend les objets de la révision de l'analyse, en tableau que la personne corrige (cela ne change que le document). Le fichier ODT répète une ligne par objet (`{%tr for objet in infraction %}{{ objet.date }}`) ; un groupe unique se lit `{{ requerant.nom }}`. Les clés viennent des noms de champs (`app/services/document_objects.py`, même règle à l'écran). L'agent de rédaction ne remplit pas ces champs.

**Présentation et rapprochements.** La présentation d'un dossier (`GET /api/dossiers/{id}/presentation`) rend les objets dans `groups` (`name`, `single`, `objects[].values`) ; `entities` ne garde que les valeurs hors groupe. Les thèmes de ressemblance n'accordent deux champs d'un même groupe que dans le même objet. La recherche et les points communs comparent des valeurs une à une : les groupes n'y changent rien.

**Lire les valeurs par l'API et les SDK.** Il n'y a pas de liste d'objets toute faite : on range les valeurs par (document, `group_name`, `group_object`). Le numéro d'objet n'a de sens qu'à l'intérieur d'un document.

| Source | Où est l'objet |
|---|---|
| Prédictions d'un dossier, résultats de l'API éphémère et son SDK | `group_name` et `group_object` de chaque entité |
| Analyse d'un dossier (corrections comprises, à préférer) | `group_name` de l'élément, `group_object` de sa version retenue |

La réponse préparée d'un dossier est recalculée quand une valeur change d'objet. Les résumés lisent les documents et les synthèses des agents, pas les entités.

**Pas encore fait** : l'API éphémère rend les numéros d'objet mais ne permet pas de déclarer des groupes (#793).

## Texte brut, span et bbox d'une valeur sémantique

Une valeur sémantique est souvent reformulée (« M. Dupont », un résumé) : elle n'est pas dans le texte. Le LLM renvoie donc en plus, pour chaque valeur, les **passages** du texte sur lesquels elle repose (numéro de page + texte recopié mot pour mot). Le worker retrouve chaque passage dans le contenu de sa page (casse et espaces ignorés) et dépose la prédiction avec :

- `passages` : par page, le **texte brut de la page** à cet endroit (pas la copie du LLM) et son intervalle `[char_start, char_end[` (table `prediction_passages`, exposée dans `passages` de la prédiction) ;
- `bounding_box_ids` : une bbox par ligne couverte par ces intervalles ;
- `page_ids` : les pages des passages retrouvés (à défaut, celles que le LLM a citées).

Un passage introuvable, hors du lot ou d'une page inconnue est écarté. Sans aucun passage localisable, le worker retombe sur l'ancienne recherche de la valeur elle-même. Une même occurrence répétée dans la page prend la première.

Les entités de l'agent RAG ont le même contenu : l'agent cite le passage mot pour mot, retrouvé dans la page, donc `passages` reprend le texte de la page à cet endroit et son intervalle. Le détail d'un dossier (`GET /api/dossiers/{id}/extractions`) et le résultat d'un run éphémère exposent les `passages` **de la page courante** de chaque entité, à côté de ses `boxes` ; l'explorateur d'extraction les affiche sous la valeur (citation, avec l'intervalle en infobulle).
