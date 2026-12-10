# Changelog

## [0.98.2](https://github.com/IA-Generative/mille-feuille/compare/v0.98.1...v0.98.2) (2026-12-10)


### Bug Fixes

* **search:** journaliser les embeddings et l'indexation des documents ([7025125](https://github.com/IA-Generative/mille-feuille/commit/7025125f428c5fe2bb2fc0775a7b9c2aeaa5a210))

## [0.98.1](https://github.com/IA-Generative/mille-feuille/compare/v0.98.0...v0.98.1) (2026-12-10)


### Bug Fixes

* **extraction:** déclarer packaging, requis par le transport redis de kombu ([f9ccbb2](https://github.com/IA-Generative/mille-feuille/commit/f9ccbb231fb85640111b6c38bc8a6512b599d033))

## [0.98.0](https://github.com/IA-Generative/mille-feuille/compare/v0.97.5...v0.98.0) (2026-12-10)


### Features

* **backend:** ajouter la source de prédiction rag ([207e3ba](https://github.com/IA-Generative/mille-feuille/commit/207e3ba77bd7d4c6bcfce441ee840987d56a6d0f))
* **backend:** exposer l'index de recherche du dossier au worker d'extraction ([fd27b81](https://github.com/IA-Generative/mille-feuille/commit/fd27b81bb0e6acff3f2d6dffeb9a97a6f35882e6))
* **extraction:** journaliser la progression par groupe de définitions et par document ([0b212c8](https://github.com/IA-Generative/mille-feuille/commit/0b212c89816867d9cf829fd35c7e30fdefb01786))
* **extraction:** remplacer gliner par un agent d'extraction avec rag ([5674fff](https://github.com/IA-Generative/mille-feuille/commit/5674fffa58303bf38516d4dd9eaa47c6648c75ad))
* **frontend:** afficher la source rag des entités et mettre à jour les sdk ([db390fa](https://github.com/IA-Generative/mille-feuille/commit/db390faab55b8c699851ae867f8a8a6a491f8713))


### Code Refactoring

* **extraction:** chercher les entités dans l'index de recherche du dossier ([31e6287](https://github.com/IA-Generative/mille-feuille/commit/31e628787dc066704bc06d3921c21872ad4b9419))

## [0.97.5](https://github.com/IA-Generative/mille-feuille/compare/v0.97.4...v0.97.5) (2026-12-09)


### Bug Fixes

* **front:** correct LabelsEditor component and LabelsEditor test ([3a89f66](https://github.com/IA-Generative/mille-feuille/commit/3a89f663af8ee8813499104fc1a71bd2b5586b68))
* **ui:** turn labels into DSFR format ([52f0596](https://github.com/IA-Generative/mille-feuille/commit/52f0596255f1855ae55453a84ac3e69f2a6ff996))

## [0.97.4](https://github.com/IA-Generative/mille-feuille/compare/v0.97.3...v0.97.4) (2026-12-09)


### Bug Fixes

* **ui:** delete hover effect on cards in welcome page ([fd8e78b](https://github.com/IA-Generative/mille-feuille/commit/fd8e78bf341f6fbb616f0b362bfaaefdf223984d))

## [0.97.3](https://github.com/IA-Generative/mille-feuille/compare/v0.97.2...v0.97.3) (2026-12-07)


### Bug Fixes

* **front:** announce when entities and labels are added or deleted ([b562598](https://github.com/IA-Generative/mille-feuille/commit/b56259869e7270e626d6fa0621db3e86e1d85136))

## [0.97.2](https://github.com/IA-Generative/mille-feuille/compare/v0.97.1...v0.97.2) (2026-12-07)


### Bug Fixes

* **front:** nettoyer le HTML du rendu Markdown ([86bda24](https://github.com/IA-Generative/mille-feuille/commit/86bda24299125825414593b632c47a2cb9a2cd28))

## [0.97.1](https://github.com/IA-Generative/mille-feuille/compare/v0.97.0...v0.97.1) (2026-12-03)


### Bug Fixes

* **worker:** ne calculer les checksums s3 que lorsque l'opération l'exige ([da79f68](https://github.com/IA-Generative/mille-feuille/commit/da79f68a1f00c5928324bdc60e2abeb25bbb02e4))

## [0.97.0](https://github.com/IA-Generative/mille-feuille/compare/v0.96.0...v0.97.0) (2026-12-03)


### Features

* **dossiers:** terminer le lancement sans agents quand les documents n'ont aucun texte ([a95b718](https://github.com/IA-Generative/mille-feuille/commit/a95b718c35ccb2d827078d041cb1afc3ac042631))
* **worker:** terminer l'extraction avec un avertissement si le fichier ou le texte manque ([7be18bc](https://github.com/IA-Generative/mille-feuille/commit/7be18bc6787d23d197322600dd2f0f2487d7666f))

## [0.96.0](https://github.com/IA-Generative/mille-feuille/compare/v0.95.0...v0.96.0) (2026-12-03)


### Features

* **dossiers:** filtrer le journal des tâches par tâche ([4ddc9a2](https://github.com/IA-Generative/mille-feuille/commit/4ddc9a2e77f26d3968cf0dcbcf519e135559557d))


### Bug Fixes

* **backend:** ne calculer les checksums s3 que lorsque l'opération l'exige ([7517c77](https://github.com/IA-Generative/mille-feuille/commit/7517c779a5fb487ad76afa06e10137d1b3945168))

## [0.95.0](https://github.com/IA-Generative/mille-feuille/compare/v0.94.2...v0.95.0) (2026-12-03)


### Features

* **chat:** bloquer le chat jusqu'à l'embedding et suivre ocr/embedding dans les tâches ([afddbe0](https://github.com/IA-Generative/mille-feuille/commit/afddbe00cd441376cc8c5099bc73fbe44c1e2604))


### Bug Fixes

* **chat:** corriger les tests du chat et de l'indexation après la garde sur les documents ([b6b45a7](https://github.com/IA-Generative/mille-feuille/commit/b6b45a78f5a25ddde8a4ffe4930ac67933286379))
* **chat:** marquer les documents prêts dans les tests du chat des agents ([d536ecd](https://github.com/IA-Generative/mille-feuille/commit/d536ecd30d3cbf8cf90795d53ecbb5b5fff4e956))

## [0.94.2](https://github.com/IA-Generative/mille-feuille/compare/v0.94.1...v0.94.2) (2026-12-03)


### Bug Fixes

* **front:** correct installing dependecies ([a8eabdf](https://github.com/IA-Generative/mille-feuille/commit/a8eabdf2dac91ce939a260ed5f0ed48c96c5ab32))
* **front:** install icons locally ([48fe1ce](https://github.com/IA-Generative/mille-feuille/commit/48fe1cee36ea93764e6c4cdd86651d4e06bf48e4))

## [0.94.1](https://github.com/IA-Generative/mille-feuille/compare/v0.94.0...v0.94.1) (2026-12-02)


### Bug Fixes

* **ci:** nettoyer les images des pr fermées par lots de 20 (limite de 256 jobs) ([0cd9f16](https://github.com/IA-Generative/mille-feuille/commit/0cd9f1652daae23213b4df010d0fa3d2afe66e02))

## [0.94.0](https://github.com/IA-Generative/mille-feuille/compare/v0.93.0...v0.94.0) (2026-12-01)


### Features

* **backend:** donner les objets des groupes aux agents et à la conversation ([a6a4660](https://github.com/IA-Generative/mille-feuille/commit/a6a4660478061204952705c614172d77fb05449f))
* enregistrer l'objet d'une valeur annotée dans la liseuse ([d446ee5](https://github.com/IA-Generative/mille-feuille/commit/d446ee5abf7a5a0531841295eb8238cc45ec39f0))
* enregistrer les corrections des objets et les garder d'une relance à l'autre ([177d750](https://github.com/IA-Generative/mille-feuille/commit/177d750fd574f2952e9067187add99b018ccfe5f))
* enregistrer les groupes d'extraction et extraire un objet par ligne ([75523c1](https://github.com/IA-Generative/mille-feuille/commit/75523c1846dd54f5636994fcf080c27a3779c9d0))
* **frontend:** afficher la mesure par objet des groupes (données simulées) ([996e93e](https://github.com/IA-Generative/mille-feuille/commit/996e93ef19b02cbb523ee459e0ec7c39a9b270ab))
* **frontend:** choisir l'objet d'une valeur annotée dans la liseuse (pas encore enregistré) ([316794a](https://github.com/IA-Generative/mille-feuille/commit/316794a8e7b01397989eb3157e28095e3f4b65b1))
* **frontend:** corriger les objets d'un groupe (données simulées) ([68f7d00](https://github.com/IA-Generative/mille-feuille/commit/68f7d0082c674b6a8e4164bc4b43ba2f058e27e1))
* **frontend:** définir des groupes d'extraction (données simulées) ([37e492a](https://github.com/IA-Generative/mille-feuille/commit/37e492a1adc3383c8bba2b9c31c472bcf06d50a4))
* **frontend:** modifier les champs dans le groupe et masquer les entités rangées ([677e90f](https://github.com/IA-Generative/mille-feuille/commit/677e90fa168bd86802d6848afcc6a1949e34dccc))
* **frontend:** montrer comment reprendre un groupe dans un modèle de document (aperçu) ([5508260](https://github.com/IA-Generative/mille-feuille/commit/550826001cb9011eedb902bc23bed287467ff7b6))
* **frontend:** ranger la liseuse par objet et valider un objet d'un geste ([76bd27f](https://github.com/IA-Generative/mille-feuille/commit/76bd27f6259fa41765dc6fd845dfca9d4985a269))
* mesurer les objets des groupes sur le jeu de référence ([c0d5dac](https://github.com/IA-Generative/mille-feuille/commit/c0d5dace5eb4a3c628926a6ae26f13b9a7cb3510))
* mettre à revoir les valeurs des objets gardés distincts par doute ([c397682](https://github.com/IA-Generative/mille-feuille/commit/c397682079a793645177df41d624faa57cd7bf2c))
* présenter les objets d'un dossier et ne rapprocher que les valeurs d'un même objet ([b88e884](https://github.com/IA-Generative/mille-feuille/commit/b88e884cd476aeaf113f688ec6130fa737e94b21))
* ranger les résultats d'un dossier par groupe, un objet par ligne ([6ed3d72](https://github.com/IA-Generative/mille-feuille/commit/6ed3d72049f59cf8c8806e4e5f18931ecf737b68))
* remplir les modèles de documents avec les objets d'un groupe ([f2a42a8](https://github.com/IA-Generative/mille-feuille/commit/f2a42a86ce07aff0a5f3a3f172c429f1b2cb6590))
* retirer les entités liées, remplacées par les groupes d'extraction ([c4454a9](https://github.com/IA-Generative/mille-feuille/commit/c4454a9dcf6d3edbd5635ae27da6d8d0ffd34e82))


### Bug Fixes

* **backend:** ne pas reporter à la relance un geste annulé ([517f8a2](https://github.com/IA-Generative/mille-feuille/commit/517f8a2500f0042c959b31a9603ff5b8ea9f0d81))
* **backend:** remettre à revérifier les pages quand un groupe change ([982076f](https://github.com/IA-Generative/mille-feuille/commit/982076f39d66e882f867f61e9abfdbc482712e6d))
* rattacher à une page les valeurs ajoutées dans les objets ([ec6335c](https://github.com/IA-Generative/mille-feuille/commit/ec6335cc43d16c72e27b37c7b777b24e308a3eb9))

## [0.93.0](https://github.com/IA-Generative/mille-feuille/compare/v0.92.0...v0.93.0) (2026-12-01)


### Features

* enregistrer les entités liées et les extraire ensemble ([342fdfa](https://github.com/IA-Generative/mille-feuille/commit/342fdfa7c42ca9b0d824883be5e4b40b5ca39b87))
* **frontend:** conseiller le choix de la nature et la rédaction des définitions d'entités ([7c62295](https://github.com/IA-Generative/mille-feuille/commit/7c62295da91095e912257d4598cd7cbc57556da1))
* **frontend:** lier les entités qu'on peut confondre (données simulées) ([1a2e2fb](https://github.com/IA-Generative/mille-feuille/commit/1a2e2fbb942ecda1fc696ed76559a39a8646ee48))
* remplacer « GLiNER » par « simple » et « LLM » par « IA » à l'écran ([fa3d61a](https://github.com/IA-Generative/mille-feuille/commit/fa3d61ac6405368924650f663d8fa46ed998b7cc))
* rendre une nouvelle entité sémantique par défaut ([a51513e](https://github.com/IA-Generative/mille-feuille/commit/a51513edea0dce7ea626059dec52437fd103e59d))

## [0.92.0](https://github.com/IA-Generative/mille-feuille/compare/v0.91.0...v0.92.0) (2026-12-01)


### Features

* **backend:** enregistrer ce que couvre une page vérifiée en entier ([58e7879](https://github.com/IA-Generative/mille-feuille/commit/58e7879618bee1cfe66d59667f4c9a88265f61e1))
* **backend:** figer des versions du jeu de référence d'une analyse ([0a45373](https://github.com/IA-Generative/mille-feuille/commit/0a45373c928e8a3186c99403d0ef24d6a27968ff))
* **backend:** mesurer précision et rappel sur le jeu de référence ([659c60e](https://github.com/IA-Generative/mille-feuille/commit/659c60ed389cf112c0d70ee4110d6f5f05297cfc))
* **frontend:** aperçu du jeu de référence et de ses mesures ([166b2ac](https://github.com/IA-Generative/mille-feuille/commit/166b2acd8c5c39ac26d4f3f1e3d5abff6bf61a4b))
* **frontend:** brancher les versions du jeu de référence ([23d5b8c](https://github.com/IA-Generative/mille-feuille/commit/23d5b8c47ec404569c0e24e0565014e4d1b0e43a))
* **frontend:** expliquer les mesures en phrases au-dessus des tableaux ([d2dddca](https://github.com/IA-Generative/mille-feuille/commit/d2dddcaa9db9313308f33a5568eb11ff14464421))
* **frontend:** lancer et lire les mesures du jeu de référence ([dd638ea](https://github.com/IA-Generative/mille-feuille/commit/dd638ea1541a0e2741a4f0db97616625e9d21c9c))
* **frontend:** mettre en évidence les différences entre deux versions mesurées ([30d65d9](https://github.com/IA-Generative/mille-feuille/commit/30d65d9b4f8c274de10e3f34a6d882f321638cca))
* **frontend:** montrer l'évolution des mesures d'une version du jeu à l'autre ([cc33760](https://github.com/IA-Generative/mille-feuille/commit/cc33760c65ec958a3d7cbda4db8601b96fb9f61e))
* **frontend:** ouvrir la page d'une erreur de mesure dans la liseuse ([481acff](https://github.com/IA-Generative/mille-feuille/commit/481acffeac0ec2e06cf0192612243f6cb26ed553))
* **frontend:** paginer les tableaux et les erreurs du jeu de référence ([40288a0](https://github.com/IA-Generative/mille-feuille/commit/40288a05c420f55e6c6d8085ea1097fb30b74c9b))
* **frontend:** signaler les pages vérifiées à revérifier ([8c840b4](https://github.com/IA-Generative/mille-feuille/commit/8c840b461fc9769f5039e74ea9f963828792b498))
* **worker:** classer et extraire les pages d'une mesure sans toucher aux dossiers ([ca64c84](https://github.com/IA-Generative/mille-feuille/commit/ca64c84474c42a4119f9d1aa4bb181571ca03e38))


### Bug Fixes

* **backend:** rechiffrer le nom de qui a figé une version du jeu à la rotation des clés ([8062a16](https://github.com/IA-Generative/mille-feuille/commit/8062a16482cf835860e5782b2ccf48c6d0f5a54a))
* **frontend:** mettre les versions de l'analyse en abscisse de l'évolution ([7faddcd](https://github.com/IA-Generative/mille-feuille/commit/7faddcd02f64d168dd8363bca2897ac474d02de3))

## [0.91.0](https://github.com/IA-Generative/mille-feuille/compare/v0.90.1...v0.91.0) (2026-11-30)


### Features

* **backend:** ancrer une valeur ajoutée à la main sur sa page, et pouvoir la retirer ([06e4332](https://github.com/IA-Generative/mille-feuille/commit/06e4332209753e563d40c57ad7fee2ae7cdd95f0))
* **backend:** donner au chat et aux agents les ajouts faits à la main ([0b794d7](https://github.com/IA-Generative/mille-feuille/commit/0b794d76a8cca779a9524232d329d8ae88cfd56d))
* **backend:** garder les zones demandées par page et dire la page d'exemple reconnue ([798a1eb](https://github.com/IA-Generative/mille-feuille/commit/798a1ebc9988ebd84649b281458e8a57fad417d2))
* **backend:** refuser une décision prise sur une version dépassée ([0506a1f](https://github.com/IA-Generative/mille-feuille/commit/0506a1f938d34a4fd10617b160f452cc41637237))
* **frontend:** afficher la classification de chaque page dans la liseuse ([bc67f40](https://github.com/IA-Generative/mille-feuille/commit/bc67f40b85fe0f40cb0708d16778b643a5fcff9f)), closes [#735](https://github.com/IA-Generative/mille-feuille/issues/735)
* **frontend:** afficher la liseuse en plein écran ([73bdac7](https://github.com/IA-Generative/mille-feuille/commit/73bdac7210bffa00942af05b68083302b54f6578))
* **frontend:** afficher les valeurs et leurs zones sur les pages dans la liseuse ([5e82820](https://github.com/IA-Generative/mille-feuille/commit/5e8282094b3b012e9b22252d08e6e5fda9aa2bdf)), closes [#736](https://github.com/IA-Generative/mille-feuille/issues/736)
* **frontend:** ajouter une valeur manquée depuis la liseuse ([b70a858](https://github.com/IA-Generative/mille-feuille/commit/b70a85880c37d039e3274e0792cf2bbcfc3e1042))
* **frontend:** classer une page à la main et revoir les résultats d'extraction ([a452020](https://github.com/IA-Generative/mille-feuille/commit/a45202083bed278f5e06f36c14f5494ab26cf20d)), closes [#742](https://github.com/IA-Generative/mille-feuille/issues/742)
* **frontend:** montrer la page d'exemple reconnue et les zones demandées dans la liseuse ([d4f7e10](https://github.com/IA-Generative/mille-feuille/commit/d4f7e105b5b2051b055d1c51f62e97ae46cab4d3)), closes [#738](https://github.com/IA-Generative/mille-feuille/issues/738)
* **frontend:** redessiner la zone d'une valeur dans la liseuse ([b932768](https://github.com/IA-Generative/mille-feuille/commit/b932768aa440976bf36f42d5d54df93de42962ce)), closes [#741](https://github.com/IA-Generative/mille-feuille/issues/741)
* **frontend:** surligner dans le texte les passages d'où viennent les valeurs ([cd3867c](https://github.com/IA-Generative/mille-feuille/commit/cd3867cc59ccb92763f06d4f8e85c3a2fb258032)), closes [#737](https://github.com/IA-Generative/mille-feuille/issues/737)
* **frontend:** valider, corriger et rejeter les résultats depuis la liseuse ([49d998e](https://github.com/IA-Generative/mille-feuille/commit/49d998eaccaa9163cb69f34b8574ee43ad3c97b3)), closes [#740](https://github.com/IA-Generative/mille-feuille/issues/740)
* marquer une page « vérifiée en entier » dans la liseuse ([bd426fd](https://github.com/IA-Generative/mille-feuille/commit/bd426fdc5c55ac15c89ec4695b985b4849ee783e))
* **worker:** enregistrer les zones demandées sur chaque page ([30e8deb](https://github.com/IA-Generative/mille-feuille/commit/30e8deb0f782cf48e6ca3e6ee9b5e08c03bf571f))


### Bug Fixes

* **backend:** garder la zone redessinée sur sa page, aux versions suivantes et à la restauration ([28fe4d8](https://github.com/IA-Generative/mille-feuille/commit/28fe4d848923ee9b23c5eeb17d8f7def81cfbeab))
* **backend:** ne plus montrer les résultats qu'une relance n'a pas repris ([141ac6e](https://github.com/IA-Generative/mille-feuille/commit/141ac6e7a290f6b168fa80f0a5e5a4c4ffd124b0)), closes [#745](https://github.com/IA-Generative/mille-feuille/issues/745)
* **backend:** valider un résultat repris dans l'analyse courante ([add549e](https://github.com/IA-Generative/mille-feuille/commit/add549e678872c5b41bebcea702218db5abd7f46)), closes [#750](https://github.com/IA-Generative/mille-feuille/issues/750)

## [0.90.1](https://github.com/IA-Generative/mille-feuille/compare/v0.90.0...v0.90.1) (2026-11-30)


### Bug Fixes

* **frontend:** page blanche du dossier et colonnes de la liseuse coupées ([5ff5126](https://github.com/IA-Generative/mille-feuille/commit/5ff5126963ebb27c2cbced5c9b5f7889ccf2563c))

## [0.90.0](https://github.com/IA-Generative/mille-feuille/compare/v0.89.2...v0.90.0) (2026-11-30)


### Features

* **frontend:** voir les pages d'un document avec leur image et leur texte ([08221bd](https://github.com/IA-Generative/mille-feuille/commit/08221bd75cf758c1d5f5578d85fe949649be1efb))

## [0.89.2](https://github.com/IA-Generative/mille-feuille/compare/v0.89.1...v0.89.2) (2026-11-30)


### Bug Fixes

* **backend:** lire la page d'un fichier précis avec read_page ([60678f9](https://github.com/IA-Generative/mille-feuille/commit/60678f967bb08e4d0c34ea3ea6fa9149d82eef38)), closes [#727](https://github.com/IA-Generative/mille-feuille/issues/727)

## [0.89.1](https://github.com/IA-Generative/mille-feuille/compare/v0.89.0...v0.89.1) (2026-11-30)


### Bug Fixes

* **backend:** donner au chat les fichiers, les définitions et les vraies valeurs du dossier ([6122519](https://github.com/IA-Generative/mille-feuille/commit/6122519775523603e6636c4d3a698ee15eaa2f2a))

## [0.89.0](https://github.com/IA-Generative/mille-feuille/compare/v0.88.0...v0.89.0) (2026-11-30)


### Features

* **backend:** dire si une entité a été trouvée là où elle était demandée ([bc9e770](https://github.com/IA-Generative/mille-feuille/commit/bc9e77016c3e00ba4c8aab65be525dfef0c39040))
* **frontend:** signaler les valeurs trouvées hors de l'endroit demandé ([927ba98](https://github.com/IA-Generative/mille-feuille/commit/927ba98e35bc8e81f7d4b5c2433042090263e926))
* **worker:** chercher les entités dans tout le dossier, portée comprise ([2cf0c8f](https://github.com/IA-Generative/mille-feuille/commit/2cf0c8ff7ad715a2f12f809a53907f12744bae4c))

## [0.88.0](https://github.com/IA-Generative/mille-feuille/compare/v0.87.2...v0.88.0) (2026-11-30)


### Features

* **backend:** garder les journaux des 3 dernières exécutions et ceux de l'extraction de texte ([ffc4733](https://github.com/IA-Generative/mille-feuille/commit/ffc4733c31c443b8f7627ac7702d32de85c2674c))
* **backend:** réserver le journal des tâches aux administrateurs ([30ca2c1](https://github.com/IA-Generative/mille-feuille/commit/30ca2c1eb12684e3a3d2d63fbd425ea48f8e8ead))
* **frontend:** afficher le journal des tâches d'un dossier aux administrateurs ([1b22405](https://github.com/IA-Generative/mille-feuille/commit/1b22405840845e1c697efecd61a69c8878dd7674))
* **frontend:** choisir l'exécution et voir l'extraction de texte dans le journal ([fca0484](https://github.com/IA-Generative/mille-feuille/commit/fca04847d9cf3c32931229d0c7604d132d0cb694))
* **worker:** journaliser chaque page en classification et chaque portée en extraction ([07ba0a0](https://github.com/IA-Generative/mille-feuille/commit/07ba0a02c39ff626e0b9a6888afc8c6e6f743a96))
* **worker:** journaliser l'extraction de texte page par page ([dfd69f8](https://github.com/IA-Generative/mille-feuille/commit/dfd69f8ab2ea2a58457298e5d240fcddc9ce008d))

## [0.87.2](https://github.com/IA-Generative/mille-feuille/compare/v0.87.1...v0.87.2) (2026-11-30)


### Bug Fixes

* **backend:** suivre les étapes d'un lancement dans les tâches utilisateur ([0032a50](https://github.com/IA-Generative/mille-feuille/commit/0032a50f7aeee2909461f6b9b0b9463736dc00b1))
* **frontend:** relire les tâches même quand aucune n'était active ([38f7433](https://github.com/IA-Generative/mille-feuille/commit/38f7433c98c22adb5954e4f9102aa382c74fd9ee))

## [0.87.1](https://github.com/IA-Generative/mille-feuille/compare/v0.87.0...v0.87.1) (2026-11-30)


### Bug Fixes

* **frontend:** afficher les résultats au fil du traitement ([2b81ba6](https://github.com/IA-Generative/mille-feuille/commit/2b81ba6fa29480d35bf6ae346befce7e7497717c))

## [0.87.0](https://github.com/IA-Generative/mille-feuille/compare/v0.86.1...v0.87.0) (2026-11-30)


### Features

* **backend:** dossiers personnels et créateur membre de ses groupes ([b710442](https://github.com/IA-Generative/mille-feuille/commit/b71044201fffa8446478563a978007615080e8f3))
* **frontend:** choisir « moi uniquement » à la création d'un dossier ([23f77c7](https://github.com/IA-Generative/mille-feuille/commit/23f77c74a4cf31302cf1e67603fbcbc243dd7b58))
* **sdk:** accepter la visibilité personnelle d'un dossier ([42c0cee](https://github.com/IA-Generative/mille-feuille/commit/42c0cee0d102a516a35777b57ad17ae2b163f0f5))

## [0.86.1](https://github.com/IA-Generative/mille-feuille/compare/v0.86.0...v0.86.1) (2026-11-30)


### Bug Fixes

* **classification:** déclarer packaging, importé par le transport redis de kombu ([3d93a49](https://github.com/IA-Generative/mille-feuille/commit/3d93a4977c4de3b46b9828a6bfbc62346d227887))

## [0.86.0](https://github.com/IA-Generative/mille-feuille/compare/v0.85.2...v0.86.0) (2026-11-30)


### Features

* **backend:** découper les pdf d'exemple en pages et garder la page d'exemple reconnue ([ee04128](https://github.com/IA-Generative/mille-feuille/commit/ee04128512b2ad44afb57453d52f5b92a0206a8b))
* **classification:** remplacer clip par la comparaison aux pages d'exemple des labels ([04f9a40](https://github.com/IA-Generative/mille-feuille/commit/04f9a400df04a23fd94ded4657989f33da792693))
* **extraction:** reporter les zones d'une entité sur la page reconnue visuellement ([54817d8](https://github.com/IA-Generative/mille-feuille/commit/54817d8d01813d9b854259922b916516ad1e8d02))
* **frontend:** tracer les zones d'une entité sur chaque page d'un pdf d'exemple ([9611475](https://github.com/IA-Generative/mille-feuille/commit/9611475e800ae3e9578e91800d3d7aad4d1f7b0d))
* **worker:** ajouter le worker template_matching (classification par exemples, report des zones) ([f975c18](https://github.com/IA-Generative/mille-feuille/commit/f975c1838a0cb5299bd87a9dea41ca44a74fbd3b))


### Bug Fixes

* **backend:** oublier la page d'une zone quand son exemple est supprimé ([b4ed521](https://github.com/IA-Generative/mille-feuille/commit/b4ed521ec4c27daa2ae1563ac3a77c4bce46b196))
* **sdk:** régénérer l'openapi et aligner les modèles sur l'api ([eb80578](https://github.com/IA-Generative/mille-feuille/commit/eb80578fd54cb6ea15e0a8a18cb165f7e5cbd944))

## [0.85.2](https://github.com/IA-Generative/mille-feuille/compare/v0.85.1...v0.85.2) (2026-11-28)


### Bug Fixes

* replier les entrées secondaires de la barre latérale sous « Plus » ([9fc9c5a](https://github.com/IA-Generative/mille-feuille/commit/9fc9c5a1db4aeaad1d55e0c34ad32d0e353cfb4a))

## [0.85.2-rc](https://github.com/IA-Generative/mille-feuille/compare/v0.85.1...v0.85.2-rc) (2026-11-28)


### Bug Fixes

* replier les entrées secondaires de la barre latérale sous « Plus » ([73e44a8](https://github.com/IA-Generative/mille-feuille/commit/73e44a85eac696de3c3a6704b532e2831ab79097))

## [0.85.1](https://github.com/IA-Generative/mille-feuille/compare/v0.85.0...v0.85.1) (2026-11-28)


### Bug Fixes

* confier un dossier à la personne qui le crée ([9d89975](https://github.com/IA-Generative/mille-feuille/commit/9d89975a7f56b6bad3e30781c415a8f6bfcc30f0)), closes [#566](https://github.com/IA-Generative/mille-feuille/issues/566)

## [0.85.0](https://github.com/IA-Generative/mille-feuille/compare/v0.84.1...v0.85.0) (2026-11-28)


### Features

* limiter l'extraction d'une entité aux pages de ses labels et à ses zones ([26ad3ab](https://github.com/IA-Generative/mille-feuille/commit/26ad3aba97a59a96c3526cfef154f97546c05278)), closes [#575](https://github.com/IA-Generative/mille-feuille/issues/575)

## [0.84.1](https://github.com/IA-Generative/mille-feuille/compare/v0.84.0...v0.84.1) (2026-11-28)


### Bug Fixes

* appliquer les correctifs debian dans les images python ([1adc500](https://github.com/IA-Generative/mille-feuille/commit/1adc500f4e5667dd8818b07eb3faa7f8c1328d11)), closes [#249](https://github.com/IA-Generative/mille-feuille/issues/249)

## [0.84.0](https://github.com/IA-Generative/mille-feuille/compare/v0.83.0...v0.84.0) (2026-11-28)


### Features

* calculer les métriques d'une analyse et brancher l'onglet qualité ([f2c315c](https://github.com/IA-Generative/mille-feuille/commit/f2c315c2083ae2f9bd9537740689e4601f7cf1fb)), closes [#102](https://github.com/IA-Generative/mille-feuille/issues/102)
* juger les résultats d'une analyse depuis la conversation ([6adf853](https://github.com/IA-Generative/mille-feuille/commit/6adf85393cceba19573184f2c7a5fb6cfb85b6d6)), closes [#100](https://github.com/IA-Generative/mille-feuille/issues/100)
* mesurer la qualité du chat et auditer les réponses mal notées ([7b861a4](https://github.com/IA-Generative/mille-feuille/commit/7b861a4b5eeb9daf978ef51fd988e1d25c496a93)), closes [#101](https://github.com/IA-Generative/mille-feuille/issues/101)

## [0.83.0](https://github.com/IA-Generative/mille-feuille/compare/v0.82.1...v0.83.0) (2026-11-28)


### Features

* maquetter les retours sur les résultats et les métriques de qualité ([aff9f64](https://github.com/IA-Generative/mille-feuille/commit/aff9f647dfe0cf0bf95309ef39fbafb5909b3da3))
* relire les résultats dans la conversation, avis ajoutés sans rien effacer ([cdb422d](https://github.com/IA-Generative/mille-feuille/commit/cdb422d11695b8d1b85ebc175f0380b836e6ae47)), closes [#100](https://github.com/IA-Generative/mille-feuille/issues/100)

## [0.82.1](https://github.com/IA-Generative/mille-feuille/compare/v0.82.0...v0.82.1) (2026-11-28)


### Bug Fixes

* séparer les milliers des nombres au choix dans les documents ([706a65d](https://github.com/IA-Generative/mille-feuille/commit/706a65d0105f77d5d488df31d35516e0dccd2e4d)), closes [#691](https://github.com/IA-Generative/mille-feuille/issues/691)

## [0.82.0](https://github.com/IA-Generative/mille-feuille/compare/v0.81.0...v0.82.0) (2026-11-28)


### Features

* brancher la page des workers et prévenir quand un traitement est indisponible ([0ac9afe](https://github.com/IA-Generative/mille-feuille/commit/0ac9afe7113e1dd9a5e05121062af5954a1fa729))
* lire la présence des workers et exposer l'état des capacités ([760241f](https://github.com/IA-Generative/mille-feuille/commit/760241f55790ea42b1272968b80af3ae653b4387))
* maquetter la page d'administration des workers ([6b0492d](https://github.com/IA-Generative/mille-feuille/commit/6b0492dc690df654196ab3ee898333ccfcd3a573))
* publier la présence et les résultats des workers dans redis ([1115604](https://github.com/IA-Generative/mille-feuille/commit/1115604c6b65f79271d3ee829f0735262bad0a9d))

## [0.81.0](https://github.com/IA-Generative/mille-feuille/compare/v0.80.0...v0.81.0) (2026-11-28)


### Features

* archiver les documents générés et encadrer leur conservation ([d3a65d9](https://github.com/IA-Generative/mille-feuille/commit/d3a65d9720876e8ec74fd94652564550f2b6215f))
* exposer les métriques de qualité de la génération de documents ([ac75d82](https://github.com/IA-Generative/mille-feuille/commit/ac75d82f4a879adae14e083f6a386225ecb2160c))

## [0.80.0](https://github.com/IA-Generative/mille-feuille/compare/v0.79.0...v0.80.0) (2026-11-28)


### Features

* brancher les rapprochements sur l'api ([fb91ef6](https://github.com/IA-Generative/mille-feuille/commit/fb91ef63f4eea9929df294e7d2c235c6d559fcee))
* calculer les thèmes de ressemblance et proposer des entités équivalentes ([f40877e](https://github.com/IA-Generative/mille-feuille/commit/f40877ec766f6677c0e762df7fdd9e00ab07a24b))
* maquetter les entités équivalentes d'un thème de ressemblance ([329bf78](https://github.com/IA-Generative/mille-feuille/commit/329bf7853f2388659159bd36e2e3606443fbf773))
* rapprocher les écritures différentes d'une même valeur ([faa7327](https://github.com/IA-Generative/mille-feuille/commit/faa7327c17edefdf34c1296a4e92e8fb1e4bd312))
* retirer les entités personnalisées de la maquette des ressemblances ([1ad13d0](https://github.com/IA-Generative/mille-feuille/commit/1ad13d0ceadb7279172533b0f7081306a89381c3))


### Bug Fixes

* inclure les rapprochements écartés dans la rotation des clés ([26b6d9a](https://github.com/IA-Generative/mille-feuille/commit/26b6d9af7f4ff0fa7eee5485b992a606e97bedc8))

## [0.79.0](https://github.com/IA-Generative/mille-feuille/compare/v0.78.0...v0.79.0) (2026-11-28)


### Features

* ajouter la recherche plein texte sur les dossiers accessibles ([5df1153](https://github.com/IA-Generative/mille-feuille/commit/5df1153eb775265800c644b178c66ac6c65718c0))
* annoncer le nombre de dossiers non accessibles liés ([2795da1](https://github.com/IA-Generative/mille-feuille/commit/2795da1e84472a5b491a5c1b07d402b3d7569fa1))
* brancher la page recherche et l'exploration de dossiers sur l'api ([b59317c](https://github.com/IA-Generative/mille-feuille/commit/b59317ce1048b296abcd1981a1356c1abbfc2d66))
* lier les dossiers par valeurs et fichiers communs ([3245825](https://github.com/IA-Generative/mille-feuille/commit/3245825f30407a0c08ee4d413d021798070ecbc2))


### Code Refactoring

* partager les briques de recherche plein texte ([ba25d33](https://github.com/IA-Generative/mille-feuille/commit/ba25d3377453bb1fca3a1ba72190ae8480a730b8))

## [0.78.0](https://github.com/IA-Generative/mille-feuille/compare/v0.77.1...v0.78.0) (2026-11-28)


### Features

* afficher le nom des groupes dans l'accès aux dossiers ([bdf41d9](https://github.com/IA-Generative/mille-feuille/commit/bdf41d9328f94d5e5ee235d40391f2831b1623a3))
* ajouter l'api des accès à une analyse, avec historique ([17bb2d0](https://github.com/IA-Generative/mille-feuille/commit/17bb2d0d720fc733d8108d1bd92c1bbdff36460d))
* ajouter l'api des groupes, rôles et membres ([df94648](https://github.com/IA-Generative/mille-feuille/commit/df946488ca0af9439cc7c3fb6faa82661e182b17))
* ajouter la maquette des groupes, rôles et accès aux analyses ([c54176c](https://github.com/IA-Generative/mille-feuille/commit/c54176c9786706e58c56a29382530c8f9fde6a0b))
* ajouter le modèle des groupes, rôles et membres de l'application ([39aef45](https://github.com/IA-Generative/mille-feuille/commit/39aef454470ab2fb281b68742bd323fc2a6a8e0f))
* appliquer les permissions des rôles dans le backend ([87ad619](https://github.com/IA-Generative/mille-feuille/commit/87ad619a587208f6f6848b22aaff7ba3cefb0d87))
* brancher la page des groupes et des rôles sur l'api ([c883c61](https://github.com/IA-Generative/mille-feuille/commit/c883c6133f0ae9366158887b32510be884ba427d))
* chiffrer en base les noms et les e-mails des personnes ([cb70007](https://github.com/IA-Generative/mille-feuille/commit/cb70007734f989fcaf42d80a0d7a86f78ed32f41))
* étendre la lecture seule aux autres écrans selon les droits ([1ed65cc](https://github.com/IA-Generative/mille-feuille/commit/1ed65cc4b6be28ffc872a9efdc84c14ea45a0a04))
* gérer les accès d'une analyse dans l'interface ([726d4c8](https://github.com/IA-Generative/mille-feuille/commit/726d4c8137eeba7eaaaa1bd68ee8dc51bd8943b6))
* limiter les analyses à leurs groupes et aux personnes ajoutées ([9b4fc26](https://github.com/IA-Generative/mille-feuille/commit/9b4fc264658ad1e7720a6d53533c1291a974a679))
* lire les groupes en base, keycloak ne désignant que les super admins ([08e3d54](https://github.com/IA-Generative/mille-feuille/commit/08e3d54a85b7863e4d514f6549aa81d25314b14f))
* masquer les actions que le rôle ne permet pas ([512a153](https://github.com/IA-Generative/mille-feuille/commit/512a153525f638ee09ff526c1bb89ccb22b434c4))
* nommer les groupes dans le journal des dossiers ([bf3e08f](https://github.com/IA-Generative/mille-feuille/commit/bf3e08f93676cafbaa8237bb5a1df7f26bd55a3c))
* renvoyer les permissions avec chaque dossier de la liste ([e355a43](https://github.com/IA-Generative/mille-feuille/commit/e355a43a3110ec7a3257062cad9b60ca757a467c))
* reprendre les groupes keycloak dans les groupes de l'application ([8d0b793](https://github.com/IA-Generative/mille-feuille/commit/8d0b7931d06003d41ba8eb82504c498173f32f48))


### Bug Fixes

* laisser consulter historiques et aperçus en lecture seule ([d3c50d1](https://github.com/IA-Generative/mille-feuille/commit/d3c50d1093f3a9dc2aee36d6e870c17665998776))
* masquer lancer et arrêter sans le droit sur le dossier ([0a0ac9e](https://github.com/IA-Generative/mille-feuille/commit/0a0ac9e936a93c8e3cb3c368553642b07aaa9c62))

## [0.78.0-rc.1](https://github.com/IA-Generative/mille-feuille/compare/v0.78.0-rc...v0.78.0-rc.1) (2026-11-27)


### Features

* afficher le nom des groupes dans l'accès aux dossiers ([893ba01](https://github.com/IA-Generative/mille-feuille/commit/893ba01480fcef423222010aeb8c3803b29c3b34))
* ajouter l'api des accès à une analyse, avec historique ([fa6d59f](https://github.com/IA-Generative/mille-feuille/commit/fa6d59fc0793066818a3575619eb1bcfb5efa7ba))
* ajouter l'api des groupes, rôles et membres ([a262130](https://github.com/IA-Generative/mille-feuille/commit/a26213011c7e1ac4fe077947f3144bef7b405f9b))
* ajouter le modèle des groupes, rôles et membres de l'application ([dda95be](https://github.com/IA-Generative/mille-feuille/commit/dda95be7e632f47ecf926170ce9c794d047dd09e))
* appliquer les permissions des rôles dans le backend ([2f71fa4](https://github.com/IA-Generative/mille-feuille/commit/2f71fa42c359c43b7524e773fdbd81bf7efbfc46))
* brancher la page des groupes et des rôles sur l'api ([3db380a](https://github.com/IA-Generative/mille-feuille/commit/3db380ab6985ed008e664332ae2b859d79779d36))
* étendre la lecture seule aux autres écrans selon les droits ([7df9b57](https://github.com/IA-Generative/mille-feuille/commit/7df9b574657cbdab90c9cdb0c42999a88c4d59b3))
* gérer les accès d'une analyse dans l'interface ([270f56e](https://github.com/IA-Generative/mille-feuille/commit/270f56e1657f74a6e1f6e1358c0271b61e16e198))
* limiter les analyses à leurs groupes et aux personnes ajoutées ([ef0be38](https://github.com/IA-Generative/mille-feuille/commit/ef0be38fed1482dfb113c83c260ec737bd539bc4))
* lire les groupes en base, keycloak ne désignant que les super admins ([cab7c93](https://github.com/IA-Generative/mille-feuille/commit/cab7c933d5ade078b30668b4fe3e18c575018d02))
* masquer les actions que le rôle ne permet pas ([29035d8](https://github.com/IA-Generative/mille-feuille/commit/29035d8832130db3eb9afc17b92e82d82a1e2cb2))
* nommer les groupes dans le journal des dossiers ([4a57a5c](https://github.com/IA-Generative/mille-feuille/commit/4a57a5c25ac1a2d5a7c2acedabf6c16188db4291))
* renvoyer les permissions avec chaque dossier de la liste ([cafd241](https://github.com/IA-Generative/mille-feuille/commit/cafd2410d0f6fcf7081c973986e87778cbb5d07c))
* reprendre les groupes keycloak dans les groupes de l'application ([69aca98](https://github.com/IA-Generative/mille-feuille/commit/69aca98fc94376cfad477a9afc977984e009e0d6))


### Bug Fixes

* laisser consulter historiques et aperçus en lecture seule ([b33be45](https://github.com/IA-Generative/mille-feuille/commit/b33be45b5fe247c16a312aea86836a43209dfde9))
* masquer lancer et arrêter sans le droit sur le dossier ([84870be](https://github.com/IA-Generative/mille-feuille/commit/84870be3e9824989711645c16a196d7c26efa1d7))

## [0.78.0-rc](https://github.com/IA-Generative/mille-feuille/compare/v0.77.1...v0.78.0-rc) (2026-11-27)


### Features

* ajouter la maquette des groupes, rôles et accès aux analyses ([e14a520](https://github.com/IA-Generative/mille-feuille/commit/e14a52045647b015da3fe65e82041c05d7be2993))
* chiffrer en base les noms et les e-mails des personnes ([ee28f5d](https://github.com/IA-Generative/mille-feuille/commit/ee28f5df237af8de63c0ed69ecf1309aab35b2c7))

## [0.77.1](https://github.com/IA-Generative/mille-feuille/compare/v0.77.0...v0.77.1) (2026-11-27)


### Bug Fixes

* réserver les partages d'une analyse à son créateur et aux administrateurs ([e7cf17e](https://github.com/IA-Generative/mille-feuille/commit/e7cf17e897e58d4580c706b259beb71b069fc27e))

## [0.77.0](https://github.com/IA-Generative/mille-feuille/compare/v0.76.0...v0.77.0) (2026-11-27)


### Features

* ajouter la recherche de conversations dans la barre latérale ([17e5fda](https://github.com/IA-Generative/mille-feuille/commit/17e5fda63a92ea6badcf6ee6703abd4ef4697f5f))
* chercher dans ses conversations côté serveur ([57625db](https://github.com/IA-Generative/mille-feuille/commit/57625dbc96fc8ca26478ac5e8aeeb7b52a2a97aa))
* ouvrir la conversation sur le message trouvé par la recherche ([1457a1f](https://github.com/IA-Generative/mille-feuille/commit/1457a1f9eca34b0948d0d1531bc0340cbb4d436a))

## [0.76.0](https://github.com/IA-Generative/mille-feuille/compare/v0.75.0...v0.76.0) (2026-11-27)


### Features

* ajouter la maquette de la recherche à travers les dossiers ([11e20a7](https://github.com/IA-Generative/mille-feuille/commit/11e20a71331a88a3251e271bfc2c9a962bb64632))

## [0.75.0](https://github.com/IA-Generative/mille-feuille/compare/v0.74.2...v0.75.0) (2026-11-26)


### Features

* ranger les analyses par thème avec pagination et historique ([a02b561](https://github.com/IA-Generative/mille-feuille/commit/a02b561e479fd544b829efba7c00ec7ca49aeb53))

## [0.74.2](https://github.com/IA-Generative/mille-feuille/compare/v0.74.1...v0.74.2) (2026-11-26)


### Bug Fixes

* **front:** correct for invalide date ([f714edc](https://github.com/IA-Generative/mille-feuille/commit/f714edc706e2b12cf52ce74ff9bf33d9b36d355f))
* **front:** edit readme front and vitest setup ([dbefa38](https://github.com/IA-Generative/mille-feuille/commit/dbefa3848e0c470a67cc7716777a845c06f26ed3))

## [0.74.1](https://github.com/IA-Generative/mille-feuille/compare/v0.74.0...v0.74.1) (2026-11-26)


### Bug Fixes

* **ci:** edit workflow so that coverage doesn't bloc GitHub Actions now ([47b1c7a](https://github.com/IA-Generative/mille-feuille/commit/47b1c7afcdb0c2c55525166af50b016fa6dff362))
* **ui:** edit ChatWindow and HelperAgentModal to fix go to last message button ([2a3c4ea](https://github.com/IA-Generative/mille-feuille/commit/2a3c4ea794946f02e9e0c23d9f951fad1ee31cfa))

## [0.74.0](https://github.com/IA-Generative/mille-feuille/compare/v0.73.1...v0.74.0) (2026-11-26)


### Features

* **backend:** certificat client mtls pour les appels au s3 ([47bafee](https://github.com/IA-Generative/mille-feuille/commit/47bafee09645b0713d71e5a62160dd5d588bb3a6))

## [0.73.1](https://github.com/IA-Generative/mille-feuille/compare/v0.73.0...v0.73.1) (2026-11-26)


### Bug Fixes

* **chart:** ingress OpenShift sans bloc tls et avec port des services ([d13bda9](https://github.com/IA-Generative/mille-feuille/commit/d13bda92b778e91158cbfcc115c7cd285186839d))
* **chart:** suppression des values du secret tls des ingress openshift ([ce693e0](https://github.com/IA-Generative/mille-feuille/commit/ce693e064ce3279e610176059d8d1fdd69398547))

## [0.73.0](https://github.com/IA-Generative/mille-feuille/compare/v0.72.0...v0.73.0) (2026-11-24)


### Features

* **ui:** create paginationPage util ([72dc6f7](https://github.com/IA-Generative/mille-feuille/commit/72dc6f7f84d33e3d883022f7886987df9b60c875))


### Bug Fixes

* **ui:** addingPagerNav to needed documents for pagination and cleaning code ([e1320e6](https://github.com/IA-Generative/mille-feuille/commit/e1320e6aa70e4db25722958b30a838d83f9200e9))
* **ui:** configure PageNac and PaginationBar with paginationPages ([aea5cf2](https://github.com/IA-Generative/mille-feuille/commit/aea5cf222eb7ff8b05dc44b409edbf748c245a82))
* **ux:** edit accessibility dore Me guider pas à pas tutorial ([02bd906](https://github.com/IA-Generative/mille-feuille/commit/02bd90627d5abcf6a7d1cf21756c2faeee93116c))
* **ux:** edit pas à pas button to make it a full tutorial ([e9823a3](https://github.com/IA-Generative/mille-feuille/commit/e9823a3b152498a2da87a3214dd72b7b1404a58f))

## [0.72.0](https://github.com/IA-Generative/mille-feuille/compare/v0.71.1...v0.72.0) (2026-11-24)


### Features

* **ui:** create pageScrenneshotCache util ([ea69a1f](https://github.com/IA-Generative/mille-feuille/commit/ea69a1f6d7c213828259dfe1270f5a1f5e6c55e0))


### Bug Fixes

* **ui:** cleaning code in SourceCard and SourcePreview components ([38b106c](https://github.com/IA-Generative/mille-feuille/commit/38b106c945d02438d8d1fadbd96bc851ebf9cead))
* **ui:** edit DossierDetailPage page ([7abbbee](https://github.com/IA-Generative/mille-feuille/commit/7abbbee6e402318e479afe0bebf441e9d26aae6e))
* **ui:** edit SourceCard and SourcePreview components ([0d82d9d](https://github.com/IA-Generative/mille-feuille/commit/0d82d9dfbadfdd14dece8b868845c25bc167d241))
* **ui:** edit useDossierPageImage composable ([c3b0470](https://github.com/IA-Generative/mille-feuille/commit/c3b0470010cb113b6d1eff522502036e61cef803))
* **ui:** edit useExtratctionScreenshots composable ([8cd2a5d](https://github.com/IA-Generative/mille-feuille/commit/8cd2a5d037aadef883e12ed23773ca6cdf105d4f))

## [0.71.1](https://github.com/IA-Generative/mille-feuille/compare/v0.71.0...v0.71.1) (2026-11-23)


### Bug Fixes

* **ephemeral-frontend:** corepack pour node 26, nginx 1.30 et correctifs Alpine ([1066593](https://github.com/IA-Generative/mille-feuille/commit/1066593d7f4a6092245f198c7dcdfe4a906b29c2))
* **ephemeral-frontend:** mettre à jour nginx malgré l'épinglage de l'image de base ([52c4733](https://github.com/IA-Generative/mille-feuille/commit/52c47335f6d1573fcdd49cfb555819f7005e830b))
* **frontend:** installer corepack, absent de l'image node 26 ([aa8a87c](https://github.com/IA-Generative/mille-feuille/commit/aa8a87c1a16fdb242f01013db8c4c9b93302ff7f))
* **frontend:** mettre à jour nginx malgré l'épinglage de l'image de base ([fe6596e](https://github.com/IA-Generative/mille-feuille/commit/fe6596e4ebc5c7a447e561881339d44b83e7fd1b))

## [0.71.0](https://github.com/IA-Generative/mille-feuille/compare/v0.70.0...v0.71.0) (2026-11-23)


### Features

* **backend:** proxy dédié aux appels vers Keycloak ([0133317](https://github.com/IA-Generative/mille-feuille/commit/0133317339f31a7b06b25ff95efff6dad93566e2))

## [0.70.0](https://github.com/IA-Generative/mille-feuille/compare/v0.69.0...v0.70.0) (2026-11-23)


### Features

* **front:** add scroll utils and also edit AppModal and SourcePiker ([aa38a41](https://github.com/IA-Generative/mille-feuille/commit/aa38a419325723de3698e3ec2879e526853cf5b5))
* **front:** add useSelectedFiles composable ([ef5530b](https://github.com/IA-Generative/mille-feuille/commit/ef5530bd1ea48d2e2e8968f27e6d442c7c6cc893))
* **front:** last scroll edits and turning scroll bar visible to every modal ([dbb846f](https://github.com/IA-Generative/mille-feuille/commit/dbb846f7c3c0ec38bb9f01d02935fa36c223666d))


### Bug Fixes

* **front:** edit create dossier modal component for scroll ([8be7b3c](https://github.com/IA-Generative/mille-feuille/commit/8be7b3c77d7593d7cc2b4317f9437eccfe6ed66a))

## [0.69.0](https://github.com/IA-Generative/mille-feuille/compare/v0.68.0...v0.69.0) (2026-11-23)


### Features

* **frontend:** version et santé du backend sur la landing page ([4d13260](https://github.com/IA-Generative/mille-feuille/commit/4d13260cda4c2c865effdcc8d2340e9d2387d9ea))

## [0.68.0](https://github.com/IA-Generative/mille-feuille/compare/v0.67.0...v0.68.0) (2026-11-23)


### Features

* **front:** corrections on edits in create dossier components ([ad8898e](https://github.com/IA-Generative/mille-feuille/commit/ad8898eddead8087c5c78bceb4ce8f4cf68f4fc2))
* **front:** edit CreateDossierModal component and correctinf other files ([15bc5ef](https://github.com/IA-Generative/mille-feuille/commit/15bc5ef78c2e84607d25ab6a87827e7c90683bc6))
* **front:** edit DocumentFileList component ([616dac3](https://github.com/IA-Generative/mille-feuille/commit/616dac374ac6dfffa89bb65f1d73d107d71a4f76))
* **front:** edit GroupPicker component to make it DSFR ([18dfb9d](https://github.com/IA-Generative/mille-feuille/commit/18dfb9d4cc5c042c75201a40ca095e5987ac3f2c))
* **front:** edit sourcePicker component ([a8cf2e4](https://github.com/IA-Generative/mille-feuille/commit/a8cf2e43c907e9354ed4539dbfee29471679be64))
* **front:** edits on create dossier components ([652cb1d](https://github.com/IA-Generative/mille-feuille/commit/652cb1d0e2fdf00a103cc42fbfa8b1739d6ae680))
* **front:** last edits in configuration of create dossier pop-up ([4f86afb](https://github.com/IA-Generative/mille-feuille/commit/4f86afb2e29003cc27cae35062176c9d75860ce3))


### Bug Fixes

* **front:** clean unused style in GroupPicker component ([a3f86dd](https://github.com/IA-Generative/mille-feuille/commit/a3f86dd49483a26d8260a20c7be9c3448e223e96))

## [0.67.0](https://github.com/IA-Generative/mille-feuille/compare/v0.66.0...v0.67.0) (2026-11-23)


### Features

* **backend:** tracer chaque étape du callback de connexion Keycloak ([f6806ef](https://github.com/IA-Generative/mille-feuille/commit/f6806efdd574c209136cb1cac1d996b989dc323d))


### Bug Fixes

* **backend:** logger l'erreur Keycloak lors du callback de connexion ([fa47e16](https://github.com/IA-Generative/mille-feuille/commit/fa47e166385cac2975cd5ad494413e51928a7aeb))

## [0.66.0](https://github.com/IA-Generative/mille-feuille/compare/v0.65.0...v0.66.0) (2026-11-20)


### Features

* **front:** add AppModal, to make the same rule to all modals ([aee0dc6](https://github.com/IA-Generative/mille-feuille/commit/aee0dc628516ae689f85e4275fec5f609a5b0fdf))
* **front:** add useBackdropClose composable to have better controle on closing pop-ups ([182de59](https://github.com/IA-Generative/mille-feuille/commit/182de59cb735996146601471f75ba8054c5ae1a0))
* **front:** add useOutsideClick composable to close menus when click outside ([bbcc7f6](https://github.com/IA-Generative/mille-feuille/commit/bbcc7f60aeb19d098264b61bbabf9dbbd77e6922))
* **front:** configure backdrop in InfoModal et TaskDrawer components ([d244fe3](https://github.com/IA-Generative/mille-feuille/commit/d244fe3a888899839024fe0c8c8b685d7f132edf))
* **front:** replacing DSFRModals by AppModal component ([615ca0d](https://github.com/IA-Generative/mille-feuille/commit/615ca0d563d65ae563196fee9ee1d820b37f220b))

## [0.65.0](https://github.com/IA-Generative/mille-feuille/compare/v0.64.0...v0.65.0) (2026-11-19)


### Features

* **backend:** exemples de label et entités sur plusieurs labels ([c7b8267](https://github.com/IA-Generative/mille-feuille/commit/c7b8267d60c37a062ba228cf7c7da36c0131fadf))
* **backend:** label et zones où chercher une entité, ids stables des définitions ([1796263](https://github.com/IA-Generative/mille-feuille/commit/179626337f74deac3ca0f6b530c493d973b8525b))
* **backend:** réserver labels, entités et exemples au créateur et aux administrateurs ([b7f342e](https://github.com/IA-Generative/mille-feuille/commit/b7f342e9e3279ee59954462b12a5ddfbb26bbfe7))
* **frontend:** exemples de label et entités sur plusieurs labels avec zones ([65630c2](https://github.com/IA-Generative/mille-feuille/commit/65630c2bc823482aefe31125b56c027d07cd0cef))

## [0.64.0](https://github.com/IA-Generative/mille-feuille/compare/v0.63.0...v0.64.0) (2026-11-19)


### Features

* **fron:** put new tutorial panel into the user menu ([5a9e192](https://github.com/IA-Generative/mille-feuille/commit/5a9e192b7f226241d0eec1e939455742ff3a1926))
* **front:** add Tutorial Hint component and correct reduce button for tutorial Panel ([e33c32f](https://github.com/IA-Generative/mille-feuille/commit/e33c32f2e6df505bf85e40b1dab1bb728133e097))
* **front:** add TutorialPanel component ([4e8f8e2](https://github.com/IA-Generative/mille-feuille/commit/4e8f8e22d2760f07443033f406e983eab137bde8))
* **front:** edit app.vue ([6ac741c](https://github.com/IA-Generative/mille-feuille/commit/6ac741c00147a6c2f1e29c7fef87262bd9b7f942))
* **front:** edit useTutorials to make it more complete ([12100a6](https://github.com/IA-Generative/mille-feuille/commit/12100a6bf35fb51352872645aba927a4ee386444))


### Bug Fixes

* **dashboard:** choisir n'importe quel dossier visible pour son agenda ([3464219](https://github.com/IA-Generative/mille-feuille/commit/3464219d45ad561e5119a780e845f5b27b6abf35))
* **dashboard:** planifier aussi les dossiers non urgents dans l'agenda ([642df87](https://github.com/IA-Generative/mille-feuille/commit/642df8732a22346a92361f799e4b205b38009b11))
* **front:** cleaner code ([9024752](https://github.com/IA-Generative/mille-feuille/commit/902475249dc7e3089d20651dc019be5912314cc2))
* **front:** correct code in analyse page ([45fb969](https://github.com/IA-Generative/mille-feuille/commit/45fb96929074e8115e23c235a90d0bcf77978eb3))

## [0.63.0](https://github.com/IA-Generative/mille-feuille/compare/v0.62.0...v0.63.0) (2026-11-18)


### Features

* **chart:** values du secret TLS des Ingress OpenShift via Vault ([d0ca523](https://github.com/IA-Generative/mille-feuille/commit/d0ca52355aa9d34d3b8521434777a32912f6600a))

## [0.62.0](https://github.com/IA-Generative/mille-feuille/compare/v0.61.1...v0.62.0) (2026-11-18)


### Features

* **chart:** profil léger pour OpenShift et interrupteur ephemeral_frontend ([5b56252](https://github.com/IA-Generative/mille-feuille/commit/5b562521708e455511c8347dd065f487070d174f))


### Bug Fixes

* **chart:** déclarer le rôle postgres millefeuille avec son mot de passe ([c2062e1](https://github.com/IA-Generative/mille-feuille/commit/c2062e1e2acdf24881c67893006636a3d0af950a))

## [0.61.1](https://github.com/IA-Generative/mille-feuille/compare/v0.61.0...v0.61.1) (2026-11-18)


### Bug Fixes

* **worker:** installer l'extra redis de celery pour document_process et document_render ([a78ce0d](https://github.com/IA-Generative/mille-feuille/commit/a78ce0daa96ab152e5e624389ac649856dfda417))

## [0.61.0](https://github.com/IA-Generative/mille-feuille/compare/v0.60.1...v0.61.0) (2026-11-17)


### Features

* **chart:** values d'ingress pour OpenShift (hôtes fictifs) ([f2870f3](https://github.com/IA-Generative/mille-feuille/commit/f2870f304c5c7e2b4d5f4f4133e3bdd2afae296e))

## [0.60.1](https://github.com/IA-Generative/mille-feuille/compare/v0.60.0...v0.60.1) (2026-11-17)


### Bug Fixes

* **frontend:** healthcheck dans Dockerfile.dev (Trivy DS-0026) ([dbb533f](https://github.com/IA-Generative/mille-feuille/commit/dbb533f340f38cf2f491f4ee8377f54ca33a2b4c))

## [0.60.0](https://github.com/IA-Generative/mille-feuille/compare/v0.59.1...v0.60.0) (2026-11-17)


### Features

* **chart:** values pour désactiver la vérification TLS (dépannage) ([54335b7](https://github.com/IA-Generative/mille-feuille/commit/54335b76b1799a45f2c3c2ccf1fb82190a80e394))
* variables SSL_VERIFY et SSL_CA_BUNDLE explicites dans chaque service ([179fc8f](https://github.com/IA-Generative/mille-feuille/commit/179fc8ff0178640330f9e6b40365db482b9bf519))

## [0.59.1](https://github.com/IA-Generative/mille-feuille/compare/v0.59.0...v0.59.1) (2026-11-17)


### Bug Fixes

* **frontend:** base nginx 1.30 et apk upgrade pour corriger les alertes Trivy ([e56a9b4](https://github.com/IA-Generative/mille-feuille/commit/e56a9b43e5c8cfba1ce24bf9f34671716989fb43))

## [0.59.0](https://github.com/IA-Generative/mille-feuille/compare/v0.58.0...v0.59.0) (2026-11-17)


### Features

* **chart:** values pour tirer les images depuis ghcr sans toucher à Redis ([506185d](https://github.com/IA-Generative/mille-feuille/commit/506185d34586489744bb49c6f0d7de80c99e0b52))


### Bug Fixes

* **deps:** certifi et filelock dans les workers classification et extraction ([d40af50](https://github.com/IA-Generative/mille-feuille/commit/d40af50f479ba9bd677131a36cec3abc4c59eb37))
* **deps:** corriger les vulnérabilités des dépendances Python et frontend ([ec1fa6a](https://github.com/IA-Generative/mille-feuille/commit/ec1fa6aa74de87eb2592deaf906e3378722f6a5f))
* **deps:** mako 1.4.3 et retrait de pip des images d'exécution Python ([94b2ada](https://github.com/IA-Generative/mille-feuille/commit/94b2adaacccd752e7d02454861b53f30abc8ec34))

## [0.58.0](https://github.com/IA-Generative/mille-feuille/compare/v0.57.0...v0.58.0) (2026-11-17)


### Features

* **front:** add button auth component to welcome page and adding it in header ([3f07e1b](https://github.com/IA-Generative/mille-feuille/commit/3f07e1b18289d4f97c9cd3e158055bb4751a665c))

## [0.57.0](https://github.com/IA-Generative/mille-feuille/compare/v0.56.0...v0.57.0) (2026-11-17)


### Features

* **chart:** projet du registre d'images paramétrable via global.imageProject ([2c0234e](https://github.com/IA-Generative/mille-feuille/commit/2c0234e30cf06dc001bbcc1735a7a125e6d004c3))

## [0.56.0](https://github.com/IA-Generative/mille-feuille/compare/v0.55.0...v0.56.0) (2026-11-17)


### Features

* **chart:** compatibilité OpenShift SCC via global.openshift.enabled ([78b02f9](https://github.com/IA-Generative/mille-feuille/commit/78b02f9b284628f39b547b94ed6b9ae41f8b0130))

## [0.55.0](https://github.com/IA-Generative/mille-feuille/compare/v0.54.0...v0.55.0) (2026-11-17)


### Features

* **chart:** rendre KEDA optionnel via keda.enabled ([c0c4331](https://github.com/IA-Generative/mille-feuille/commit/c0c433177c4f8bf70c45760d9e3e4e2681f69d72))
* **front:** create EditorIntro component to describe what to do in analyses ([674ef74](https://github.com/IA-Generative/mille-feuille/commit/674ef74d85dae1641349a8bfd911641419adcf60))
* **ui:** add descriptions in steps for analysing texte ([e97fba2](https://github.com/IA-Generative/mille-feuille/commit/e97fba2519071abbe8d9929bbd7ba7154e438673))

## [0.54.0](https://github.com/IA-Generative/mille-feuille/compare/v0.53.0...v0.54.0) (2026-11-17)


### Features

* **extraction:** nature des entités et passages de texte brut des prédictions ([3faa73e](https://github.com/IA-Generative/mille-feuille/commit/3faa73e723755771c37dd4e3a59ebab15cc60e3b))
* **front:** nature des entités et texte brut dans l'explorateur d'extraction ([adc7f73](https://github.com/IA-Generative/mille-feuille/commit/adc7f73a69f9b471414e70351f58e0b437ed12c7))
* **worker:** extraction sémantique par LLM et passages avec span et bbox ([547327e](https://github.com/IA-Generative/mille-feuille/commit/547327eeeb0354137aebc739218e8e04bc7e6879))

## [0.53.0](https://github.com/IA-Generative/mille-feuille/compare/v0.52.1...v0.53.0) (2026-11-16)


### Features

* **ui:** make more accessible and create useDialogFocus composable ([810a809](https://github.com/IA-Generative/mille-feuille/commit/810a8092f6be6e8972985a66d2993a28386f4190))


### Bug Fixes

* **front:** correct code lines ([1ebb87d](https://github.com/IA-Generative/mille-feuille/commit/1ebb87de80f0717a83017e9766d04043a4e7c107))

## [0.52.1](https://github.com/IA-Generative/mille-feuille/compare/v0.52.0...v0.52.1) (2026-11-16)


### Bug Fixes

* **ui:** replace reste of colors necessery into DSFR ([414e0a2](https://github.com/IA-Generative/mille-feuille/commit/414e0a2521db0316530d4a6bf9631e497727b25e))
* **ui:** turn colors added by hand into DSFR color ([01a2c06](https://github.com/IA-Generative/mille-feuille/commit/01a2c06866ba6226c4c60919b0d68dff2ff631e9))

## [0.52.0](https://github.com/IA-Generative/mille-feuille/compare/v0.51.0...v0.52.0) (2026-11-16)


### Features

* **frontend:** make app more accessible with better info bubbles ([350e3a9](https://github.com/IA-Generative/mille-feuille/commit/350e3a9c59b297418ea7242bb924d32463c37f32))

## [0.51.0](https://github.com/IA-Generative/mille-feuille/compare/v0.50.0...v0.51.0) (2026-11-12)


### Features

* **front:** refactor code and add ErrorList component ([e7ed4ef](https://github.com/IA-Generative/mille-feuille/commit/e7ed4ef8ca1d3bf06fb650e7acf612edd6e5a058))


### Bug Fixes

* **ui:** announce error alerts to screen readers ([b6db900](https://github.com/IA-Generative/mille-feuille/commit/b6db9001bb844a9ba5adfafb4eb62cb8e3be56c6))
* **ui:** continue to edit files for DSFR error messages ([3834047](https://github.com/IA-Generative/mille-feuille/commit/383404711b3c1bc4ac56a723a7c071c21e2faf91))
* **ui:** correct DSFR error messages ([6a3489a](https://github.com/IA-Generative/mille-feuille/commit/6a3489a1265a10d4e960637cfb16592475f7f3d1))
* **ui:** correct DsfrAlert in TrackingView ([5b48811](https://github.com/IA-Generative/mille-feuille/commit/5b4881115cd8b8959c3d32ffbe12a49d5fafd4f3))
* **ui:** edit button with errors into dsfr button with dsfr errors ([d57b0d9](https://github.com/IA-Generative/mille-feuille/commit/d57b0d9831a5cf4b90a8afc530afc85f86f3dd8a))
* **ui:** edit catch errors ([d15ab05](https://github.com/IA-Generative/mille-feuille/commit/d15ab05f4ef36793342d711515f5a1e1db69da5e))
* **ui:** edit error  on pages ([f393131](https://github.com/IA-Generative/mille-feuille/commit/f39313175304053f4d754f466bdf62b03c512c5b))
* **ui:** edit errors layouting in files ([adcfdfa](https://github.com/IA-Generative/mille-feuille/commit/adcfdfa8fba01e7c0e14fac949fdca66d2aba258))
* **ui:** edit mostly catch errors ([91e92b0](https://github.com/IA-Generative/mille-feuille/commit/91e92b027109d83b1d8437309a054e631f2002f3))
* **ui:** edit other files for error message before refactoring ([6fa9826](https://github.com/IA-Generative/mille-feuille/commit/6fa9826c5327f16578fd9ccdb598d088ca9c9f4a))
* **ui:** modify alert message in report, acces and bulkaccess modal ([cfe1d94](https://github.com/IA-Generative/mille-feuille/commit/cfe1d94bd5de24df417048a38ae1c45ed0d9c570))
* **ui:** modify error messages in multiple files front ([405f358](https://github.com/IA-Generative/mille-feuille/commit/405f3583b5aaa98e13762f0025e6c1ada0342cac))
* **ui:** replace divs error messages by DsfrAlert messages ([840e273](https://github.com/IA-Generative/mille-feuille/commit/840e2735d3787e354583ddd1e49b3db170159e1b))
* **ui:** replace error message made by hand with DSFR error messages ([96be048](https://github.com/IA-Generative/mille-feuille/commit/96be04835456626fcef9764df73b1e718001b207))
* **ui:** small fix in AnalyseSourcesTab for error ([a7b5e19](https://github.com/IA-Generative/mille-feuille/commit/a7b5e1978f3091969ea0523621a7dc2c18a7ffd2))
* **ui:** tidy indentation and import order in template editor ([eee8db5](https://github.com/IA-Generative/mille-feuille/commit/eee8db542b020157a2c427e3ddde0c52fec8fa67))
* **ui:** use friendly messages in remaining error helpers ([28d912b](https://github.com/IA-Generative/mille-feuille/commit/28d912b5a201f6677df5793d124ed3d6d2a500a0))

## [0.50.0](https://github.com/IA-Generative/mille-feuille/compare/v0.49.0...v0.50.0) (2026-11-10)


### Features

* **ocr:** passage de l'ocr à pp-ocrv6 tiny en onnx ([b873b3e](https://github.com/IA-Generative/mille-feuille/commit/b873b3ea41ff589334699cc96e3a77b001b2683e))

## [0.49.0](https://github.com/IA-Generative/mille-feuille/compare/v0.48.0...v0.49.0) (2026-11-10)


### Features

* **classification:** maquette des documents d'exemple par label ([2222327](https://github.com/IA-Generative/mille-feuille/commit/222232703952179e6864ce9231ea37fb088a32ea))
* **extraction:** maquette du label où chercher et des zones par entité ([80a2860](https://github.com/IA-Generative/mille-feuille/commit/80a286035875a203ee0c8e4ee48f1fc47627cb6d))

## [0.48.0](https://github.com/IA-Generative/mille-feuille/compare/v0.47.2...v0.48.0) (2026-11-10)


### Features

* **ui:** precising what every number means in my consommation page ([e2a4ed0](https://github.com/IA-Generative/mille-feuille/commit/e2a4ed0a97c7a21574441909f7ddf93d3adef76d))


### Bug Fixes

* **front:** edit gitignore ([e6aa2d7](https://github.com/IA-Generative/mille-feuille/commit/e6aa2d7e097698c67eb19726e08cb6a10dbf70d9))
* **ui:** delete comments ([38c6f1c](https://github.com/IA-Generative/mille-feuille/commit/38c6f1c7acaf4d3c6cbb16e5fbbdda6602a3d429))

## [0.47.2](https://github.com/IA-Generative/mille-feuille/compare/v0.47.1...v0.47.2) (2026-11-10)


### Bug Fixes

* **chart:** kedaAutoscaler natif sur les workers Celery, comme ocr ([d1718ad](https://github.com/IA-Generative/mille-feuille/commit/d1718ad31816d20d923fe081d0324629580d1931))

## [0.47.1](https://github.com/IA-Generative/mille-feuille/compare/v0.47.0...v0.47.1) (2026-11-10)


### Bug Fixes

* **ui:** make buttons visible when hover ([a694974](https://github.com/IA-Generative/mille-feuille/commit/a694974fe60494dd97417db6625ef014e9dc3193))

## [0.47.0](https://github.com/IA-Generative/mille-feuille/compare/v0.46.0...v0.47.0) (2026-11-09)


### Features

* **ui:** add changes in description box for analysis ([c68688f](https://github.com/IA-Generative/mille-feuille/commit/c68688f19a5ecc6aab84cda08909ee46d3229309))
* **ui:** edit description in one analysis so it doesn't take too much space ([11cf480](https://github.com/IA-Generative/mille-feuille/commit/11cf4805ec392b17ebf84dda9814a65ab682d53c))

## [0.46.0](https://github.com/IA-Generative/mille-feuille/compare/v0.45.0...v0.46.0) (2026-11-05)


### Features

* **admin:** onglet Modèles (capacités, modèles, hub, mode) branché sur le backend ([e10cff5](https://github.com/IA-Generative/mille-feuille/commit/e10cff547ca1658e0f68504ef121fa6ed30dceb6))
* **llm:** « Auto » remplace « Modèle par défaut » dans les sélecteurs ([d1ac2d1](https://github.com/IA-Generative/mille-feuille/commit/d1ac2d18e7fb5aebd0c030734064cb31e0485b15))
* **llm:** capacités définies par l'administrateur, hub en noms, mode en base ([bab199f](https://github.com/IA-Generative/mille-feuille/commit/bab199f32902bdee75b12109895d102f518042c7))
* **llm:** modèles en base avec capacités et niveau, mode auto ([953e935](https://github.com/IA-Generative/mille-feuille/commit/953e935cca690aede2d74250042fbe26c798c753))
* **llm:** type des modèles lu sur le hub par le backend ([90f17c6](https://github.com/IA-Generative/mille-feuille/commit/90f17c65b51af528a7120aba985e74083c5a43f3))


### Bug Fixes

* **dossier:** supprimer un dossier tout juste créé ([ba72500](https://github.com/IA-Generative/mille-feuille/commit/ba72500b4c48b29a9b5456c17b523dd1374ef152))
* **tests:** des tests anyio empoisonnaient le moteur de base pour la suite ([e278ecf](https://github.com/IA-Generative/mille-feuille/commit/e278ecf962d0819138a203ec363518f6ef8a6cc5))

## [0.45.0](https://github.com/IA-Generative/mille-feuille/compare/v0.44.0...v0.45.0) (2026-11-05)


### Features

* **frontend:** compact header in dashboard ([b4d1b5f](https://github.com/IA-Generative/mille-feuille/commit/b4d1b5f15a140782d1b8386273e52bbfc7d54b92))
* **frontend:** make date and calendar fit the page as much as possible ([235efdf](https://github.com/IA-Generative/mille-feuille/commit/235efdf25c589342b7e3cba2ec320770ce9b802b))


### Bug Fixes

* **frontend:** fix dates, turn single number into minimum two numbers ([61761ed](https://github.com/IA-Generative/mille-feuille/commit/61761ed26406f809755695794fad64d8eeabc286))
* **frontend:** replace hard-coded colors and shadows in the dashboard with DSFR tokens ([dcc9225](https://github.com/IA-Generative/mille-feuille/commit/dcc922573dc9f3f4d9bf33a1530021cc6f0be7b2))

## [0.44.0](https://github.com/IA-Generative/mille-feuille/compare/v0.43.1...v0.44.0) (2026-11-05)


### Features

* **chat:** bbox par ligne sur les sources citées dans le chat ([d915a68](https://github.com/IA-Generative/mille-feuille/commit/d915a68fcafd7ec2a3ed3719846dc3da3c42b98c))
* **dossier:** supprimer un dossier (administrateur ou créateur) ([de62d05](https://github.com/IA-Generative/mille-feuille/commit/de62d0511e1be33fe4634b6f34e7230601d55e31))

## [0.43.1](https://github.com/IA-Generative/mille-feuille/compare/v0.43.0...v0.43.1) (2026-11-05)


### Bug Fixes

* **agent:** appels d'outil écrits en texte repris, conversation gardée avec l'agent ([b359807](https://github.com/IA-Generative/mille-feuille/commit/b359807728e923c2f56035b53f36300949f87945))

## [0.43.0](https://github.com/IA-Generative/mille-feuille/compare/v0.42.0...v0.43.0) (2026-11-05)


### Features

* **ui:** harminazing the Profil page presentation with the rest of the app ([8d221c6](https://github.com/IA-Generative/mille-feuille/commit/8d221c67565bbe10e65db15aebaceeaea855be06))

## [0.42.0](https://github.com/IA-Generative/mille-feuille/compare/v0.41.0...v0.42.0) (2026-11-03)


### Features

* **frontend:** create new footer but keeping old links ([fa4c29a](https://github.com/IA-Generative/mille-feuille/commit/fa4c29ad063971acddb5e1f48881905e92da5e97))
* **frontend:** create new footer but keeping old links again ([5bb905d](https://github.com/IA-Generative/mille-feuille/commit/5bb905d22c92d12521bfa3cce8426e6104979051))


### Bug Fixes

* **frontend:** clean code to avoid bugs ([2176342](https://github.com/IA-Generative/mille-feuille/commit/217634234864b922be7b7f81963b23f4b8d903d5))
* **ui:** make some buttons more visible when selected and hover ([ef9deb2](https://github.com/IA-Generative/mille-feuille/commit/ef9deb25ee27f5929f87db5451fc3b58712a5372))

## [0.41.0](https://github.com/IA-Generative/mille-feuille/compare/v0.40.0...v0.41.0) (2026-11-03)


### Features

* **frontend:** adapt light/dark mode button to profil page ([16d483b](https://github.com/IA-Generative/mille-feuille/commit/16d483b7ccc4ef962c6518f19183267351423e15))
* **frontend:** add light/dark mode button in Welcome Page ([adac05a](https://github.com/IA-Generative/mille-feuille/commit/adac05a3c7565cb092cdda34827fd2a2866efa44))
* **frontend:** add pictos to light/dark mode button ([6797acd](https://github.com/IA-Generative/mille-feuille/commit/6797acd7521ca8b3e969b8400e7d19cd12dc3dc1))
* **frontend:** adding Theme settings button configuration ([1ca86ae](https://github.com/IA-Generative/mille-feuille/commit/1ca86ae53c949d78cdd712b80f61efe173f48d3b))
* **frontend:** configuring light and dark mode ([1f1564e](https://github.com/IA-Generative/mille-feuille/commit/1f1564e790cdfd1f563bafbbe514e715e93fd6ff))
* **frontend:** create new component ThemeChoice ([f7f27da](https://github.com/IA-Generative/mille-feuille/commit/f7f27da79a58d1dbc441401fb6b1ee7e6ec88f46))

## [0.40.0](https://github.com/IA-Generative/mille-feuille/compare/v0.39.0...v0.40.0) (2026-11-03)


### Features

* **frontend:** improving landing page in Template and CSS ([5c40d5b](https://github.com/IA-Generative/mille-feuille/commit/5c40d5b429601a979b8f57a497f9990f5f74a50f))

## [0.39.0](https://github.com/IA-Generative/mille-feuille/compare/v0.38.0...v0.39.0) (2026-11-02)


### Features

* **chat:** bouton de détail de l'exécution à côté des pouces ([1a84482](https://github.com/IA-Generative/mille-feuille/commit/1a844821db043800d05736b0b4f1af279160a3dc))
* **chat:** détail de l'exécution gardé avec chaque réponse de l'assistant ([cb85c01](https://github.com/IA-Generative/mille-feuille/commit/cb85c01b026c76bae646b3fe5344f06c01075661))

## [0.38.0](https://github.com/IA-Generative/mille-feuille/compare/v0.37.1...v0.38.0) (2026-11-02)


### Features

* **analyse:** modifier et supprimer une analyse depuis sa page ([87935ae](https://github.com/IA-Generative/mille-feuille/commit/87935ae2560847b929dd18f1eb44216fa532d752))
* **analyse:** modifier, restaurer et supprimer une analyse ([6cf7f19](https://github.com/IA-Generative/mille-feuille/commit/6cf7f19046412ecefb3595750769a84edd81b4ec))


### Bug Fixes

* **agent:** réponse écrite quand la limite d'appels d'outils est atteinte ([c0d80f2](https://github.com/IA-Generative/mille-feuille/commit/c0d80f2ddcf862ccfa7c41c0116e917d39741936))
* **ui:** la page d'un dossier ne se mettait pas à jour en changeant de dossier ([c97a133](https://github.com/IA-Generative/mille-feuille/commit/c97a133cc60db24694e1af3f64badf0b6c831e4b))

## [0.37.1](https://github.com/IA-Generative/mille-feuille/compare/v0.37.0...v0.37.1) (2026-11-02)


### Bug Fixes

* **chat:** réponses vides ou en json du modèle jamais montrées ([332887d](https://github.com/IA-Generative/mille-feuille/commit/332887d0a9ce100ce11f42fdb644076cc989896c))

## [0.37.0](https://github.com/IA-Generative/mille-feuille/compare/v0.36.1...v0.37.0) (2026-11-02)


### Features

* **analyse:** labels et entités paginés, descriptions repliables ([7753e77](https://github.com/IA-Generative/mille-feuille/commit/7753e77913f109c066c81d43a41203367d16524d))
* **analyse:** onglets regroupés en 4 entrées et assistant pas à pas ([e30a894](https://github.com/IA-Generative/mille-feuille/commit/e30a894a75b5281482796ffc8b91ab8ce299dca2))


### Bug Fixes

* **ui:** flèche des liens de retour et bouton œil non affichés ([360f8bf](https://github.com/IA-Generative/mille-feuille/commit/360f8bf51b04263a0e40f53c5ec073874cfb50eb))

## [0.36.1](https://github.com/IA-Generative/mille-feuille/compare/v0.36.0...v0.36.1) (2026-11-02)


### Bug Fixes

* **analyses:** description des cartes rendue en markdown ([3b30b32](https://github.com/IA-Generative/mille-feuille/commit/3b30b32dead5fadda595a4d8de6ee578c90cfd66))
* **ui:** liste du sélecteur de modèle rognée par les parents scrollables ([b7c2dcc](https://github.com/IA-Generative/mille-feuille/commit/b7c2dcc1b8da21f76af2c5f5be31bf6877af524e))

## [0.36.0](https://github.com/IA-Generative/mille-feuille/compare/v0.35.0...v0.36.0) (2026-11-02)


### Features

* **analyse:** questions fréquentes versionnées ([6a8f86c](https://github.com/IA-Generative/mille-feuille/commit/6a8f86cd4c415432b368b784d0f8b4071028f4d6)), closes [#421](https://github.com/IA-Generative/mille-feuille/issues/421)
* **chat:** ouvrir la conversation sur la présentation du dossier ([1d4772d](https://github.com/IA-Generative/mille-feuille/commit/1d4772d7136367809cc9ea0f044713939d7f1c7f)), closes [#423](https://github.com/IA-Generative/mille-feuille/issues/423)
* **chat:** présentation du dossier et questions suggérées sur données simulées ([9500272](https://github.com/IA-Generative/mille-feuille/commit/95002726ce7f9bf7346631aa59f417fe86a4a2d3)), closes [#420](https://github.com/IA-Generative/mille-feuille/issues/420)
* **chat:** retirer DossierResults, toutes les conversations sur la présentation ([678b0a5](https://github.com/IA-Generative/mille-feuille/commit/678b0a5b01db332670a7a20b1814ca71f1da45f5)), closes [#429](https://github.com/IA-Generative/mille-feuille/issues/429)
* **dossier:** réponses prêtes aux questions fréquentes de l'analyse ([cf53dea](https://github.com/IA-Generative/mille-feuille/commit/cf53dea9628dfd2cf06e3d3553caafb46ed35b81)), closes [#422](https://github.com/IA-Generative/mille-feuille/issues/422)


### Bug Fixes

* **lint:** ligne trop longue dans la présentation du dossier ([a126176](https://github.com/IA-Generative/mille-feuille/commit/a1261761ee47b2068269313ef232292ebea6dcaf))

## [0.35.0](https://github.com/IA-Generative/mille-feuille/compare/v0.34.0...v0.35.0) (2026-11-02)


### Features

* **chat:** lire les agents du dossier depuis l'API ([6a8c4be](https://github.com/IA-Generative/mille-feuille/commit/6a8c4be9738745f77af8c723eb58587687ebcc40)), closes [#415](https://github.com/IA-Generative/mille-feuille/issues/415)
* **chat:** menu des agents de l'analyse sur données simulées ([4d8c4e9](https://github.com/IA-Generative/mille-feuille/commit/4d8c4e947923ff3adfa9dee6cbc56c99b789bff6)), closes [#415](https://github.com/IA-Generative/mille-feuille/issues/415)
* **chat:** une mention @Nom appelle l'agent à coup sûr ([2726c9f](https://github.com/IA-Generative/mille-feuille/commit/2726c9f84d4241bda43d523d88578b28b8f55369)), closes [#415](https://github.com/IA-Generative/mille-feuille/issues/415)

## [0.34.0](https://github.com/IA-Generative/mille-feuille/compare/v0.33.0...v0.34.0) (2026-11-02)


### Features

* **agent:** chaque agent lit son analyse et peut en interroger un autre ([dbcbc40](https://github.com/IA-Generative/mille-feuille/commit/dbcbc40023f9d7801f802bc4e46c234590ff2f90)), closes [#407](https://github.com/IA-Generative/mille-feuille/issues/407)
* **chat:** choisir le bon agent par recherche hybride ([41aab32](https://github.com/IA-Generative/mille-feuille/commit/41aab32af3dc5b15cacac05410576a6f6efa2394)), closes [#408](https://github.com/IA-Generative/mille-feuille/issues/408)
* **chat:** interroger un agent de l'analyse dans le chat du dossier ([2dee567](https://github.com/IA-Generative/mille-feuille/commit/2dee5671eab1f4dad70ab95f4dc2ea58b5b072aa)), closes [#406](https://github.com/IA-Generative/mille-feuille/issues/406)
* **chat:** montrer quel agent répond ([732daab](https://github.com/IA-Generative/mille-feuille/commit/732daaba1ae1e93a3747a574f270386d92f9cec2)), closes [#409](https://github.com/IA-Generative/mille-feuille/issues/409)

## [0.33.0](https://github.com/IA-Generative/mille-feuille/compare/v0.32.0...v0.33.0) (2026-11-02)


### Features

* **analyse:** modèle de description des images choisi par l'analyse ([11fd9d5](https://github.com/IA-Generative/mille-feuille/commit/11fd9d5f73f9733acbeb894b1a17d0595d128a74))
* **compose:** profil ocr pour les pods d'OCR ([fde0b3e](https://github.com/IA-Generative/mille-feuille/commit/fde0b3e4364470beabdd543d7087394c3a88386a))
* **frontend:** onglet Lecture de l'analyse pour choisir le modèle de description ([29414d5](https://github.com/IA-Generative/mille-feuille/commit/29414d5c11d2cf814d8679b5406f7496b26c73de))
* **helm:** composants worker_ocr_* désactivés par défaut ([a8ace37](https://github.com/IA-Generative/mille-feuille/commit/a8ace37c0e4013afd54421e93ee6cb52745e8802))
* **ocr:** pods PaddleOCR layout, ocr, table et vision ([c178259](https://github.com/IA-Generative/mille-feuille/commit/c178259c96094e88d11271ac5e451c59de3e591d))
* **worker:** le modèle de description vient de l'analyse du dossier ([e73a903](https://github.com/IA-Generative/mille-feuille/commit/e73a90377242a270e8f51806a2689472998e9684))
* **worker:** lecture des pages scannées par les pods d'OCR ([eb94d37](https://github.com/IA-Generative/mille-feuille/commit/eb94d3770183e1bd8ef12a0ef10d089bbc1d3a40))

## [0.32.0](https://github.com/IA-Generative/mille-feuille/compare/v0.31.0...v0.32.0) (2026-11-02)


### Features

* **agent:** l'assistant tourne dans le backend, le worker agent_execution disparaît ([195d415](https://github.com/IA-Generative/mille-feuille/commit/195d415b5f30e873ec058960defb42acdbb53a93))
* **agent:** les agents d'analyse tournent dans le backend ([dc27ed4](https://github.com/IA-Generative/mille-feuille/commit/dc27ed445693cbe3b8b642eab9316b3a3dfd91dc))
* **agent:** outils de l'agent et propositions depuis une note dans le backend ([bd0dd9b](https://github.com/IA-Generative/mille-feuille/commit/bd0dd9b0bd07559c0e5e4c3740e92cc075c5ab61))
* **agent:** résumés, suggestion d'analyse et champs de document dans le backend ([acd07fe](https://github.com/IA-Generative/mille-feuille/commit/acd07fe3fb54be8715d7ea59f471c7ce364c9646))
* **backend:** les travaux de l'agent tournent dans le backend ([f10eadd](https://github.com/IA-Generative/mille-feuille/commit/f10eadd8ec0550ff3dad83e0fe915737de97bce2))
* **chat:** le chat du dossier planifie, cherche puis répond en streaming ([0219cab](https://github.com/IA-Generative/mille-feuille/commit/0219cab228c89e79ba817e33b8ed0b4b9055c663))
* **frontend:** la réponse du chat s'affiche à mesure qu'elle s'écrit ([780614f](https://github.com/IA-Generative/mille-feuille/commit/780614fa758041c1b17be17ef06da7b48ca2d9b7))
* **search:** l'indexation des dossiers tourne dans le backend ([e215f3c](https://github.com/IA-Generative/mille-feuille/commit/e215f3c8b40c4015610f057f10356b0a259e6dc0))
* **search:** recherche hybride et indexation Qdrant dans le backend ([8372247](https://github.com/IA-Generative/mille-feuille/commit/8372247de6863991cb7fa8f2a022dcbeb40f9bbc))


### Bug Fixes

* **tests:** tests de l'assistant et de l'index stables sur une base vierge ([7219c4d](https://github.com/IA-Generative/mille-feuille/commit/7219c4d952c6bf1746b1515c90f0a8515ba19fa3))


### Code Refactoring

* **internal:** retire les routes internes que seul l'ancien worker appelait ([f98bac3](https://github.com/IA-Generative/mille-feuille/commit/f98bac35dcf743fcb7f217138007474ddedb03d7))

## [0.31.0](https://github.com/IA-Generative/mille-feuille/compare/v0.30.3...v0.31.0) (2026-11-02)


### Features

* **compose:** profil ollama pour un hub LLM local (SmolVLM-500M) ([203e49d](https://github.com/IA-Generative/mille-feuille/commit/203e49d0fef2649c3679e04367c50e5a6729e5cc))

## [0.30.3](https://github.com/IA-Generative/mille-feuille/compare/v0.30.2...v0.30.3) (2026-10-26)


### Bug Fixes

* **helm:** allow KEDA to reach Redis ([03003d6](https://github.com/IA-Generative/mille-feuille/commit/03003d6e5f80eecd09869b910422b47bad5f2a0d))

## [0.30.2](https://github.com/IA-Generative/mille-feuille/compare/v0.30.1...v0.30.2) (2026-10-23)


### Bug Fixes

* **frontend:** simplifie la création d'analyse ([3be5bd4](https://github.com/IA-Generative/mille-feuille/commit/3be5bd4b889bd87f8bb22310523059a7c67e9599))

## [0.30.1](https://github.com/IA-Generative/mille-feuille/compare/v0.30.0...v0.30.1) (2026-10-23)


### Bug Fixes

* **chart:** retire le conteneur d'init de qdrant, refusé par le quota du namespace ([828d587](https://github.com/IA-Generative/mille-feuille/commit/828d5877a91e5c18923044701f7847efac7a8d2a))

## [0.30.0](https://github.com/IA-Generative/mille-feuille/compare/v0.29.0...v0.30.0) (2026-10-23)


### Features

* **search:** découpage des pages en passages, classique et par modèle d'IA avec repli ([ca44f5c](https://github.com/IA-Generative/mille-feuille/commit/ca44f5cb3e8a64125870ba6b9e9b06d2a4095fc6))
* **search:** déploiement de Qdrant dans le chart Helm et documentation ([5516219](https://github.com/IA-Generative/mille-feuille/commit/55162194896462115585f67c750eee897af1e9d0))
* **search:** document_process dépose l'indexation du document une fois l'OCR terminé ([81fe881](https://github.com/IA-Generative/mille-feuille/commit/81fe88171584de4aea24787321392776f8a635be))
* **search:** embeddings denses par lots et vecteur creux BM25 français ([84ae02b](https://github.com/IA-Generative/mille-feuille/commit/84ae02b23c24a290cb64420f6ccec4d77b8c4fd8))
* **search:** indexation par page et réconciliation avec le dossier, reprenable ([976bc7b](https://github.com/IA-Generative/mille-feuille/commit/976bc7b8d548527d9f5dff8fde7847b0847957b2))
* **search:** mesure du retrieval (lexical, sémantique, hybride) sur un jeu de questions ([f1db9db](https://github.com/IA-Generative/mille-feuille/commit/f1db9dbb5696479274cd1b3fd70d3c953e7eb234))
* **search:** onglet Recherche de l'analyse et état de l'index d'un dossier ([f33e28f](https://github.com/IA-Generative/mille-feuille/commit/f33e28f39456b026ff7361811bec45e8fbe5f2de))
* **search:** réglages de recherche par analyse, état et reconstruction blue/green de l'index ([d1c6113](https://github.com/IA-Generative/mille-feuille/commit/d1c6113c0a393508da3ac84c58f4df4f4c3dad2d))
* **search:** réglages modifiables après indexation, reconstruction en lot plafonnée ([90e609f](https://github.com/IA-Generative/mille-feuille/commit/90e609fd319a766130c990a4b977f567ed5f90c9))
* **search:** search_documents en recherche hybride Qdrant, retrait du BM25 en mémoire ([66b6c0c](https://github.com/IA-Generative/mille-feuille/commit/66b6c0c073c76bd273059261747dcba21100ab2f))
* **search:** service Qdrant et magasin d'index par dossier (alias, hybride RRF, bascule atomique) ([1a62264](https://github.com/IA-Generative/mille-feuille/commit/1a622645a24214891113970d91de90cc25a5f22e))
* **search:** tâches d'indexation d'un document et de reconstruction blue/green ([8e51846](https://github.com/IA-Generative/mille-feuille/commit/8e51846178b44aef8b61f45560439a1c71426ccd))


### Bug Fixes

* **release:** release-please bumpe aussi la version des uv.lock du backend et des workers ([5d51621](https://github.com/IA-Generative/mille-feuille/commit/5d5162134e62e9bc3f6ecb2b36d526c58342f12b))
* **release:** versions des uv.lock alignées sur 0.29.0 ([b401e56](https://github.com/IA-Generative/mille-feuille/commit/b401e56f8d67baa934fbe3a8378cd46bae2f0385))


### Performance Improvements

* **search:** py-rust-stemmers à la place de snowballstemmer pour le vecteur creux ([e0b66bd](https://github.com/IA-Generative/mille-feuille/commit/e0b66bd635c5b414992abdb2b4bd8333e041916f))

## [0.30.0-rc](https://github.com/IA-Generative/mille-feuille/compare/v0.29.0...v0.30.0-rc) (2026-10-23)


### Features

* **search:** découpage des pages en passages, classique et par modèle d'IA avec repli ([99afef3](https://github.com/IA-Generative/mille-feuille/commit/99afef35663dc7cce4b6893a941c5bfe8ebaff1d))
* **search:** déploiement de Qdrant dans le chart Helm et documentation ([d7d0772](https://github.com/IA-Generative/mille-feuille/commit/d7d077267f7d8603c2ab0dd45784a1e095540d6d))
* **search:** document_process dépose l'indexation du document une fois l'OCR terminé ([6692573](https://github.com/IA-Generative/mille-feuille/commit/669257338b3f053af70040f1f40a11d12d43f5bf))
* **search:** embeddings denses par lots et vecteur creux BM25 français ([2933126](https://github.com/IA-Generative/mille-feuille/commit/29331269b81e9a17faee639eb450a8676d687576))
* **search:** indexation par page et réconciliation avec le dossier, reprenable ([d0f7e53](https://github.com/IA-Generative/mille-feuille/commit/d0f7e5373bbe86307dae8839313e459b1f774637))
* **search:** mesure du retrieval (lexical, sémantique, hybride) sur un jeu de questions ([c85b6fa](https://github.com/IA-Generative/mille-feuille/commit/c85b6faa67cbca0e290bfe48e8ea51c310f17379))
* **search:** onglet Recherche de l'analyse et état de l'index d'un dossier ([43b5aab](https://github.com/IA-Generative/mille-feuille/commit/43b5aab07c72afb26d873905de67f9a3a32a892c))
* **search:** réglages de recherche par analyse, état et reconstruction blue/green de l'index ([c4d984d](https://github.com/IA-Generative/mille-feuille/commit/c4d984d28e3a4421205746f59fedd50f36cd10f1))
* **search:** réglages modifiables après indexation, reconstruction en lot plafonnée ([734fcdf](https://github.com/IA-Generative/mille-feuille/commit/734fcdfb46c2a0cf504b087eac622182a4e18779))
* **search:** search_documents en recherche hybride Qdrant, retrait du BM25 en mémoire ([97b9f0a](https://github.com/IA-Generative/mille-feuille/commit/97b9f0af9917d818d8302ec53aab66451dc478af))
* **search:** service Qdrant et magasin d'index par dossier (alias, hybride RRF, bascule atomique) ([db3d641](https://github.com/IA-Generative/mille-feuille/commit/db3d641d3a540139ff018b9bebf6ef691f1b5d18))
* **search:** tâches d'indexation d'un document et de reconstruction blue/green ([db48adc](https://github.com/IA-Generative/mille-feuille/commit/db48adcc9a641f3e41f7b7fca8d256b6531442ff))


### Bug Fixes

* **release:** release-please bumpe aussi la version des uv.lock du backend et des workers ([e12cb63](https://github.com/IA-Generative/mille-feuille/commit/e12cb63415114078e635321ef246efed1b965764))
* **release:** versions des uv.lock alignées sur 0.29.0 ([d87a930](https://github.com/IA-Generative/mille-feuille/commit/d87a930714f09002c3cc49c6c055f566380a7844))


### Performance Improvements

* **search:** py-rust-stemmers à la place de snowballstemmer pour le vecteur creux ([f44f688](https://github.com/IA-Generative/mille-feuille/commit/f44f68873bb0f31fe6039f9ba77f63c34e69be2b))

## [0.29.0](https://github.com/IA-Generative/mille-feuille/compare/v0.28.0...v0.29.0) (2026-10-23)


### Features

* **chat:** cartes de sources unifiées en carrousel, numéros du texte cliquables ([c98dbb7](https://github.com/IA-Generative/mille-feuille/commit/c98dbb70569c3348d91ee87aaf2b70cd479dbbd9))
* **chat:** numéro cité des sources, une seule suite pour le dossier et la base externe ([ac283dd](https://github.com/IA-Generative/mille-feuille/commit/ac283ddbe2b7eaca2c0d2f1bfe90fa1910281c1a))
* **chat:** sources repliables, la dernière réponse montre les siennes ([74b51f2](https://github.com/IA-Generative/mille-feuille/commit/74b51f215d6f226bba6581d879e94e4fff25fa85))
* **kb:** client du contrat de la base de connaissances et collections d'une source ([f227d03](https://github.com/IA-Generative/mille-feuille/commit/f227d03dababab132a5d078a01d21613e2526812))
* **kb:** collections de la base de connaissances autorisées par analyse, versionnées ([7c32134](https://github.com/IA-Generative/mille-feuille/commit/7c321340592047d0e280e4dd7f6a91b0f58a8517))
* **kb:** écrans des sources, des collections et des sources citées par le chat ([452c77a](https://github.com/IA-Generative/mille-feuille/commit/452c77a2894fff96744c2b703b6cdb13fe10e9f2))
* **kb:** recherche dans la base de connaissances d'une analyse, au nom de la personne ([99c04b4](https://github.com/IA-Generative/mille-feuille/commit/99c04b44978e89207646709c5ea1e2cca6b57433))
* **kb:** réponse normalisée du fournisseur et sources externes d'un message ([85e0f96](https://github.com/IA-Generative/mille-feuille/commit/85e0f9651cef9b5d045e2582ec7bbb2cb16f0b95))
* **kb:** sources de connaissances avec URL, authentification et visibilité ([f8c6305](https://github.com/IA-Generative/mille-feuille/commit/f8c63057e888a58c126adb4b2cdf7750e3e1e73c))
* **worker:** l'outil base de connaissances pour le chat et les agents, passages non fiables ([f4dcd88](https://github.com/IA-Generative/mille-feuille/commit/f4dcd8894133f01ae23eb49b05aa263e0bdee14f))
* **worker:** sources numérotées du fournisseur, déposées avec le message du chat ([e60d0a9](https://github.com/IA-Generative/mille-feuille/commit/e60d0a988d45a45c3ab04d110f96c02fd0a3ae96))
* **worker:** une seule suite de numéros pour les pages du dossier et les sources externes ([89f0ea0](https://github.com/IA-Generative/mille-feuille/commit/89f0ea0f644f970ed8ca8d23832623b07bcf1c1c))

## [0.29.0-rc](https://github.com/IA-Generative/mille-feuille/compare/v0.28.0...v0.29.0-rc) (2026-10-23)


### Features

* **chat:** cartes de sources unifiées en carrousel, numéros du texte cliquables ([08e381a](https://github.com/IA-Generative/mille-feuille/commit/08e381a505cb2220ba8deef7e8a4e2cee70e075a))
* **chat:** numéro cité des sources, une seule suite pour le dossier et la base externe ([cae7a9d](https://github.com/IA-Generative/mille-feuille/commit/cae7a9daf52263031e11937faf50e03d5f95fe61))
* **chat:** sources repliables, la dernière réponse montre les siennes ([684be7b](https://github.com/IA-Generative/mille-feuille/commit/684be7b7be67297d0c465f072513424cb0260a04))
* **kb:** client du contrat de la base de connaissances et collections d'une source ([2841aac](https://github.com/IA-Generative/mille-feuille/commit/2841aaca168ecf1f5abcf859685da124b21497b0))
* **kb:** collections de la base de connaissances autorisées par analyse, versionnées ([cc8126d](https://github.com/IA-Generative/mille-feuille/commit/cc8126d6cad0676d4abe52e9f203ec0e77c6296e))
* **kb:** écrans des sources, des collections et des sources citées par le chat ([a92fa8e](https://github.com/IA-Generative/mille-feuille/commit/a92fa8e3d7bcd3de4415efa3a990fed250b3e394))
* **kb:** recherche dans la base de connaissances d'une analyse, au nom de la personne ([1e55f5c](https://github.com/IA-Generative/mille-feuille/commit/1e55f5cfb52063118d9e658751c19cd725e5eb7b))
* **kb:** réponse normalisée du fournisseur et sources externes d'un message ([31afd57](https://github.com/IA-Generative/mille-feuille/commit/31afd57206cd61d572e2e87b1660b0548f53f2b1))
* **kb:** sources de connaissances avec URL, authentification et visibilité ([37e115b](https://github.com/IA-Generative/mille-feuille/commit/37e115bc45986214b24562c7f491df61a391140c))
* **worker:** l'outil base de connaissances pour le chat et les agents, passages non fiables ([e0b5f29](https://github.com/IA-Generative/mille-feuille/commit/e0b5f29880d43b73314b8a4bcb41a5b761b906ef))
* **worker:** sources numérotées du fournisseur, déposées avec le message du chat ([5040e13](https://github.com/IA-Generative/mille-feuille/commit/5040e13368260b009121abd1af010a2c24ed157c))
* **worker:** une seule suite de numéros pour les pages du dossier et les sources externes ([91f3226](https://github.com/IA-Generative/mille-feuille/commit/91f3226a147aea31cfb9f3215d9aa080859be8c5))

## [0.28.0](https://github.com/IA-Generative/mille-feuille/compare/v0.27.0...v0.28.0) (2026-10-22)


### Features

* **chat:** carte d'autorisation des outils à onglets, refus avec texte libre ([542814e](https://github.com/IA-Generative/mille-feuille/commit/542814e58a7db29afd8b1699897257638abf5b40))
* **chat:** carte des questions à choix de l'assistant, choix multiple et texte libre ([f1167ea](https://github.com/IA-Generative/mille-feuille/commit/f1167ea64f73b28be3a9dfa86d5538b3060bea54))
* **chat:** réponse à une question à choix posée par l'assistant ([03c984a](https://github.com/IA-Generative/mille-feuille/commit/03c984a292feb9cf038f5dda0a3c5a012c92f2f7))
* **tools:** demande de confirmation d'un outil du chat, décidée plus tard par la personne ([56005f5](https://github.com/IA-Generative/mille-feuille/commit/56005f5958537964350c67c11005e08452a8c069))
* **tools:** enregistrer les outils d'un agent, internes ou de serveurs MCP ([3579971](https://github.com/IA-Generative/mille-feuille/commit/35799718ada0c7190d67a0a0acc4c4a64ca01956))
* **tools:** masquer les écrans simulés derrière VITE_TOOLS_PREVIEW ([7012eeb](https://github.com/IA-Generative/mille-feuille/commit/7012eeb341aa7535fb14613d26551e598d843f6e))
* **tools:** menu des outils du chat branché sur l'API, plus de données simulées ([1604767](https://github.com/IA-Generative/mille-feuille/commit/1604767eee60fcd3c4a878e8f778af2c64d9ccf9))
* **tools:** ne proposer que les outils exécutables et exposer leurs définitions au worker ([493d872](https://github.com/IA-Generative/mille-feuille/commit/493d872dd6319e43710a1420d8fb07888c453b0d))
* **tools:** outils d une conversation du chat : ceux de l analyse, moins ceux retirés ([5a3a638](https://github.com/IA-Generative/mille-feuille/commit/5a3a6387713ac4db01a0aba6612bb389d92be280))
* **tools:** page Mes outils, sélecteur d'outils et maquettes du chat ([951bfd8](https://github.com/IA-Generative/mille-feuille/commit/951bfd838b89eb13c341e43ffa5e49f87df50111))
* **tools:** proxy d'appel d'un tool MCP au nom de la personne ([f116b07](https://github.com/IA-Generative/mille-feuille/commit/f116b075a6b55aa8c1729e60a98e7f207c9ba330))
* **tools:** registre des serveurs MCP avec échange de jeton Keycloak ([fae2c71](https://github.com/IA-Generative/mille-feuille/commit/fae2c7143ae0710df3ba6089b8cfa23eb6036a25))
* **tools:** sélecteur d'outils d'un agent branché sur l'API, historique et restauration ([0ceb4e9](https://github.com/IA-Generative/mille-feuille/commit/0ceb4e96d7a8c4fa4c9b2016b68ea301fbaba531))
* **tools:** tester un tool MCP avec un modèle au choix ([5881421](https://github.com/IA-Generative/mille-feuille/commit/5881421356b674c62635e284f604f12748346099))
* **worker:** donner au chat les outils de la conversation, appelés au nom de son auteur ([8602a74](https://github.com/IA-Generative/mille-feuille/commit/8602a741ae227ec2aca6f32618a9f35fc7a7dd66))
* **worker:** donner aux agents leurs outils choisis : calculatrice, dates et tools MCP ([e063abd](https://github.com/IA-Generative/mille-feuille/commit/e063abd6465597e1ec866d7e79b16181790c7051))
* **worker:** l'outil ask_user pose une question à choix, la réponse relance le chat ([7cc1f74](https://github.com/IA-Generative/mille-feuille/commit/7cc1f74d972831a039d79195125f9bd5a475a5ba))
* **worker:** le chat enregistre la demande, s'arrête, puis exécute les appels autorisés ([6226bb0](https://github.com/IA-Generative/mille-feuille/commit/6226bb0b4be5b3835c1692c53f613cc8a179c560))


### Bug Fixes

* **sdk:** accepter n'importe quel identifiant d'outil d'agent ([0f9470a](https://github.com/IA-Generative/mille-feuille/commit/0f9470ae2c502e9629a1030f0ff999a7fdec471f))

## [0.28.0-rc](https://github.com/IA-Generative/mille-feuille/compare/v0.27.0...v0.28.0-rc) (2026-10-22)


### Features

* **chat:** carte d'autorisation des outils à onglets, refus avec texte libre ([7fc1796](https://github.com/IA-Generative/mille-feuille/commit/7fc1796f419351550fcac4a1bc614ddcedf64c06))
* **chat:** carte des questions à choix de l'assistant, choix multiple et texte libre ([cc2d423](https://github.com/IA-Generative/mille-feuille/commit/cc2d423ce50256afd5f6905919f5deb6cb907cf5))
* **chat:** réponse à une question à choix posée par l'assistant ([113ba36](https://github.com/IA-Generative/mille-feuille/commit/113ba3692fbbb5ceb7325e413c73c702264f8fb4))
* **tools:** demande de confirmation d'un outil du chat, décidée plus tard par la personne ([8745e6e](https://github.com/IA-Generative/mille-feuille/commit/8745e6e52b6ccd2c973baf497572364d1bbc0a09))
* **tools:** enregistrer les outils d'un agent, internes ou de serveurs MCP ([6fa4f92](https://github.com/IA-Generative/mille-feuille/commit/6fa4f9255db2a31888a3a96dfc27cc397f640f50))
* **tools:** masquer les écrans simulés derrière VITE_TOOLS_PREVIEW ([23dd7c9](https://github.com/IA-Generative/mille-feuille/commit/23dd7c9c1054eacf006abe5d70fabea751fda429))
* **tools:** menu des outils du chat branché sur l'API, plus de données simulées ([89023b8](https://github.com/IA-Generative/mille-feuille/commit/89023b818d14ac64653d6146425674901f08c841))
* **tools:** ne proposer que les outils exécutables et exposer leurs définitions au worker ([389bdd8](https://github.com/IA-Generative/mille-feuille/commit/389bdd8b3f2fc8794697b79913d31a1a86925376))
* **tools:** outils d une conversation du chat : ceux de l analyse, moins ceux retirés ([4b94429](https://github.com/IA-Generative/mille-feuille/commit/4b94429fe61f2b34fbe4423764eafc18d1462b58))
* **tools:** page Mes outils, sélecteur d'outils et maquettes du chat ([8e17802](https://github.com/IA-Generative/mille-feuille/commit/8e178028ec6c0aea9a1dee6d6bf32da61c781334))
* **tools:** proxy d'appel d'un tool MCP au nom de la personne ([5f82082](https://github.com/IA-Generative/mille-feuille/commit/5f82082d02ee072c87686bcf5e68898c6ad68a65))
* **tools:** registre des serveurs MCP avec échange de jeton Keycloak ([f8cbc2a](https://github.com/IA-Generative/mille-feuille/commit/f8cbc2a2be6712831422a1ab06c8f9b731929fc7))
* **tools:** sélecteur d'outils d'un agent branché sur l'API, historique et restauration ([46d6e5f](https://github.com/IA-Generative/mille-feuille/commit/46d6e5f16215aefec5a857eef199aace262a4b30))
* **tools:** tester un tool MCP avec un modèle au choix ([140f894](https://github.com/IA-Generative/mille-feuille/commit/140f8943dc89410da4678a51a4a04ec213789545))
* **worker:** donner au chat les outils de la conversation, appelés au nom de son auteur ([6046a63](https://github.com/IA-Generative/mille-feuille/commit/6046a6394034460efc68a0fffbb8a9741a67f969))
* **worker:** donner aux agents leurs outils choisis : calculatrice, dates et tools MCP ([006c95e](https://github.com/IA-Generative/mille-feuille/commit/006c95e16bd08665084ddbf644d77d24d89f0fbe))
* **worker:** l'outil ask_user pose une question à choix, la réponse relance le chat ([b56e086](https://github.com/IA-Generative/mille-feuille/commit/b56e0867d5af95ecb5fc8a96fffed71e7934795c))
* **worker:** le chat enregistre la demande, s'arrête, puis exécute les appels autorisés ([549678b](https://github.com/IA-Generative/mille-feuille/commit/549678b62f05cefbded565d8bbb65f63b785a7d2))


### Bug Fixes

* **sdk:** accepter n'importe quel identifiant d'outil d'agent ([67bddcb](https://github.com/IA-Generative/mille-feuille/commit/67bddcb5852f26ad293218998da8c70d6363ca86))

## [0.27.0](https://github.com/IA-Generative/mille-feuille/compare/v0.26.0...v0.27.0) (2026-10-21)


### Features

* **consommation:** attribuer les tokens d'un run éphémère à son auteur ([ac4deaf](https://github.com/IA-Generative/mille-feuille/commit/ac4deaf33eafd854349ef91e1772828826d4d309))
* **consommation:** compter les tokens des appels au LLM, avec ma consommation et la vue admin ([3e295b2](https://github.com/IA-Generative/mille-feuille/commit/3e295b2cc4e28422602357fd4bc7364321c46969))

## [0.26.0](https://github.com/IA-Generative/mille-feuille/compare/v0.25.0...v0.26.0) (2026-10-15)


### Features

* **ephemeral:** classer et extraire en une fois, avec des aides pour remplir le formulaire ([f1492b8](https://github.com/IA-Generative/mille-feuille/commit/f1492b8b717b8fc3483b7c605852240334fd19b2))


### Bug Fixes

* **ephemeral:** ouvrir une extraction en grand avec sa zone et pouvoir copier le texte ([1f9ba8d](https://github.com/IA-Generative/mille-feuille/commit/1f9ba8d8ef2a0458649ef5d892996c48c4ca8e15))

## [0.25.0](https://github.com/IA-Generative/mille-feuille/compare/v0.24.1...v0.25.0) (2026-10-15)


### Features

* **document-process:** stocker le texte des pages avec sa position (lignes et mots) ([5ed110f](https://github.com/IA-Generative/mille-feuille/commit/5ed110f4c9f8131c652ed7546166224e5efb1484))
* **dossiers:** afficher les extractions page par page avec leurs zones dans les résultats ([842a718](https://github.com/IA-Generative/mille-feuille/commit/842a71824a56ccd981c025865af0f39d94871af0))
* **ephemeral:** afficher la classification page par page avec la capture de la page ([e016a13](https://github.com/IA-Generative/mille-feuille/commit/e016a135c1aa17efdb0292c37e1edc84051cc545))
* **ephemeral:** localiser les entités extraites sur la page et les afficher sur sa capture ([881accf](https://github.com/IA-Generative/mille-feuille/commit/881accfb17f542d0a4eab06347d482d4b463aa3a))


### Bug Fixes

* **ephemeral:** enchaîner extraction de texte, analyses puis agents ([b5294cc](https://github.com/IA-Generative/mille-feuille/commit/b5294cc390f3777ef06156f992e5acd029bc79e3))

## [0.24.1](https://github.com/IA-Generative/mille-feuille/compare/v0.24.0...v0.24.1) (2026-10-14)


### Bug Fixes

* **chart:** resources du cluster CNPG pour respecter le quota du namespace ([b23f512](https://github.com/IA-Generative/mille-feuille/commit/b23f5124083871b91d842ff236b32a074477a3aa))

## [0.24.0](https://github.com/IA-Generative/mille-feuille/compare/v0.23.0...v0.24.0) (2026-10-14)


### Features

* **chart:** chemin Vault &lt;env&gt;/millefeuille/&lt;secret&gt; pour les secrets ([0cac717](https://github.com/IA-Generative/mille-feuille/commit/0cac717614031975ca7267a7671aeb80bb80c977))
* **chart:** dev par défaut pour l'environnement des chemins Vault, et README des values ([80cccae](https://github.com/IA-Generative/mille-feuille/commit/80cccae2433c29894805d64209fabc95ef86cb22))


### Bug Fixes

* **chart:** global.projectName, écrit une seule fois pour les images et Vault ([d3386c4](https://github.com/IA-Generative/mille-feuille/commit/d3386c4852f86fc53c9a049260af0123e0224270))
* **chart:** helper.vaultSecretPath lit global.env en table ou en liste ([33a3e8c](https://github.com/IA-Generative/mille-feuille/commit/33a3e8c1b26490d7cf5cbc8cfc3e85107cb151c3))

## [0.23.0](https://github.com/IA-Generative/mille-feuille/compare/v0.22.1...v0.23.0) (2026-10-14)


### Features

* **sdk:** aligne les modèles sur le contrat d'API actuel ([d3e391a](https://github.com/IA-Generative/mille-feuille/commit/d3e391a9bae33b65f5d0e5924d83f0bfc401c3b2))
* **sdk:** classification, extraction, liste des runs et version du backend ([004f87e](https://github.com/IA-Generative/mille-feuille/commit/004f87e43f189dfae14a113e0af942175de267e8))

## [0.22.1](https://github.com/IA-Generative/mille-feuille/compare/v0.22.0...v0.22.1) (2026-10-14)


### Bug Fixes

* **ephemeral-frontend:** adresse de l'API et lien MilleFeuille lus au démarrage du conteneur ([7769862](https://github.com/IA-Generative/mille-feuille/commit/7769862055c05a13ac6c55370fe96b64623f83c1))

## [0.22.0](https://github.com/IA-Generative/mille-feuille/compare/v0.21.0...v0.22.0) (2026-10-14)


### Features

* **chat:** zone d'envoi toujours visible, retour au dernier message et fichiers joints ([a143c70](https://github.com/IA-Generative/mille-feuille/commit/a143c707c544be93bc6687606a3a9a3c664a0427))


### Bug Fixes

* **chat:** zone d'envoi collante seulement quand la page tient en largeur ([fe2210d](https://github.com/IA-Generative/mille-feuille/commit/fe2210d2912b074dc6003e27ce92b4966e7a977b))

## [0.21.0](https://github.com/IA-Generative/mille-feuille/compare/v0.20.0...v0.21.0) (2026-10-14)


### Features

* **dossiers:** interface d'ajout de fichiers après coup, avec leur source ([cc1f250](https://github.com/IA-Generative/mille-feuille/commit/cc1f25074a0d6651a39257263c13db0b0c71bdc2))
* **dossiers:** sources des fichiers et ajout de fichiers à un dossier existant ([6a88142](https://github.com/IA-Generative/mille-feuille/commit/6a88142afc36e88b6cea755fe1789c82c1afccf1))
* **workers:** donne la source du document en contexte à l'IA ([e6760ac](https://github.com/IA-Generative/mille-feuille/commit/e6760ac67385476b9065ad97163d4fb7e36f7b0d))

## [0.20.0](https://github.com/IA-Generative/mille-feuille/compare/v0.19.1...v0.20.0) (2026-10-14)


### Features

* **chart:** ajoute le composant ephemeral_frontend (UneFeuille) au chart Helm ([895e714](https://github.com/IA-Generative/mille-feuille/commit/895e7147acfe0f7df9639e545868bea6b6d1c09f))
* **ephemeral:** frontend autonome UneFeuille pour l'API éphémère ([1da9f23](https://github.com/IA-Generative/mille-feuille/commit/1da9f2301ead79e70afd3f6d171bfe76aa663322))
* **ephemeral:** verdicts sur les prédictions et métriques par run, sans garder de données sensibles ([8c0043f](https://github.com/IA-Generative/mille-feuille/commit/8c0043fb94964dfed8a6d5c63d0d41b9032f6e1b))


### Bug Fixes

* **backend:** affiche la version du paquet dans Swagger au lieu de 0.1.0 ([8ab55fd](https://github.com/IA-Generative/mille-feuille/commit/8ab55fdc6629e5b02b84da671716dc56ad863fd4))

## [0.19.1](https://github.com/IA-Generative/mille-feuille/compare/v0.19.0...v0.19.1) (2026-10-13)


### Bug Fixes

* **extraction:** torch CPU pour le worker d'extraction et pas de cache uv dans les images ([d2bfc47](https://github.com/IA-Generative/mille-feuille/commit/d2bfc47f8c1f1ce6b40feaec0043610ba78b182a))

## [0.19.0](https://github.com/IA-Generative/mille-feuille/compare/v0.18.0...v0.19.0) (2026-10-13)


### Features

* **ephemeral:** clé d'API d'environnement (EPHEMERAL_API_KEY), toujours non persistante ([e4ab57a](https://github.com/IA-Generative/mille-feuille/commit/e4ab57a9d8c41e826731fe6371244b303b7d6870))

## [0.19.0-rc](https://github.com/IA-Generative/mille-feuille/compare/v0.18.0...v0.19.0-rc) (2026-10-13)


### Features

* **ephemeral:** clé d'API d'environnement (EPHEMERAL_API_KEY), toujours non persistante ([043ece7](https://github.com/IA-Generative/mille-feuille/commit/043ece73672fa22e782767016cb77116b0851353))

## [0.18.0](https://github.com/IA-Generative/mille-feuille/compare/v0.17.1...v0.18.0) (2026-10-13)


### Features

* **backend:** source gliner pour les entités extraites avec GLiNER2.5 ([d6220e7](https://github.com/IA-Generative/mille-feuille/commit/d6220e7ce0bf82a8586bab35774e567ebb175748))
* **backend:** source textuelle ou visuelle sur les prédictions de classification ([8cbaaf9](https://github.com/IA-Generative/mille-feuille/commit/8cbaaf933b0237389c49f2b4ba077ec00a832d49))
* **chart:** ajoute les workers classification et extraction au chart Helm ([e9feeb2](https://github.com/IA-Generative/mille-feuille/commit/e9feeb290427fcd221c5f7870922ab42805ce853))
* **classification:** classification visuelle avec CLIP (CPU) en plus de la textuelle ([648208f](https://github.com/IA-Generative/mille-feuille/commit/648208f812c9d9ed307bf5ed72e2585a732eb0bd))
* **ephemeral:** accepte la clé d'API en Authorization: Bearer en plus de X-App-Token ([bb03d68](https://github.com/IA-Generative/mille-feuille/commit/bb03d68dd8ac3b924a27d6563706fc6903177843))
* **ephemeral:** classification et extraction d'un document en un seul appel ([edfebc7](https://github.com/IA-Generative/mille-feuille/commit/edfebc78c5f405faed8ad63b93ef8a658e6d140a))
* **extraction:** extraction d'entités avec GLiNER2.5 (CPU) en plus du LLM ([d8707bf](https://github.com/IA-Generative/mille-feuille/commit/d8707bf9959df9cb5847e2a8d58dc9433e79f281))
* **worker:** add calendar and duration arithmetic tools ([37b1ac9](https://github.com/IA-Generative/mille-feuille/commit/37b1ac99a36afed64d1e426785de72cf029b73d8))
* **worker:** add catalog framework (clock, errors, bounds) ([56a8636](https://github.com/IA-Generative/mille-feuille/commit/56a8636cc6b7a9a071b8e720081883626f9688a3))
* **worker:** add date parsing helpers in dates_basic ([eaf7c23](https://github.com/IA-Generative/mille-feuille/commit/eaf7c2300b0e64fcb8c563aca68ad6c5a95b8aea))
* **worker:** add the 7 basic date tools in dates_basic ([4ffccd6](https://github.com/IA-Generative/mille-feuille/commit/4ffccd665dcf84fc2bdf30582b6d779389313a18))


### Code Refactoring

* **workers:** sépare la classification et l'extraction d'entités en workers dédiés ([ca3aa2c](https://github.com/IA-Generative/mille-feuille/commit/ca3aa2c3c5e8a6bec38ac0c056a9ccb00fc8931a))

## [0.18.0-rc](https://github.com/IA-Generative/mille-feuille/compare/v0.17.1...v0.18.0-rc) (2026-10-13)


### Features

* **backend:** source gliner pour les entités extraites avec GLiNER2.5 ([4bbbfbd](https://github.com/IA-Generative/mille-feuille/commit/4bbbfbd7f13ba7a4cf93d5a5970f65f4ab384932))
* **backend:** source textuelle ou visuelle sur les prédictions de classification ([f49e8e7](https://github.com/IA-Generative/mille-feuille/commit/f49e8e7008ebc0c635923db40fda3f5f95f645b1))
* **chart:** ajoute les workers classification et extraction au chart Helm ([6bec0ae](https://github.com/IA-Generative/mille-feuille/commit/6bec0aebd2d768e5d3c8c7d7881e62d43ef0e1cc))
* **classification:** classification visuelle avec CLIP (CPU) en plus de la textuelle ([5d04e78](https://github.com/IA-Generative/mille-feuille/commit/5d04e7815c08f14c21e65a6b392d67d6f09d837c))
* **ephemeral:** accepte la clé d'API en Authorization: Bearer en plus de X-App-Token ([b8de551](https://github.com/IA-Generative/mille-feuille/commit/b8de55109e2f885328b4172522c416e7dea84261))
* **ephemeral:** classification et extraction d'un document en un seul appel ([2fb0b7c](https://github.com/IA-Generative/mille-feuille/commit/2fb0b7ca572ec58dc1d105b55345774445949640))
* **extraction:** extraction d'entités avec GLiNER2.5 (CPU) en plus du LLM ([715c93c](https://github.com/IA-Generative/mille-feuille/commit/715c93c2bc14aa3f7566b1612c5b2b15d96362a2))
* **worker:** add calendar and duration arithmetic tools ([ca6d00d](https://github.com/IA-Generative/mille-feuille/commit/ca6d00d59b71dc316c26bccb8ff032c37550970a))
* **worker:** add catalog framework (clock, errors, bounds) ([d493875](https://github.com/IA-Generative/mille-feuille/commit/d493875237b1d05eb2225d13d7be7d5ab994ca71))
* **worker:** add date parsing helpers in dates_basic ([ead51f5](https://github.com/IA-Generative/mille-feuille/commit/ead51f5b2c50f439e7237279044bb41282f37e0f))
* **worker:** add the 7 basic date tools in dates_basic ([1b62625](https://github.com/IA-Generative/mille-feuille/commit/1b62625ec9c76b9528efd48375adc1f31b33ca6a))


### Code Refactoring

* **workers:** sépare la classification et l'extraction d'entités en workers dédiés ([c09f1ee](https://github.com/IA-Generative/mille-feuille/commit/c09f1eea337f627b4d256bb1c8dedca82241aa00))

## [0.17.1](https://github.com/IA-Generative/mille-feuille/compare/v0.17.0...v0.17.1) (2026-10-11)


### Bug Fixes

* **agent:** ajoute un message user initial pour éviter l'erreur 400 sur les outils ([81492ec](https://github.com/IA-Generative/mille-feuille/commit/81492ec2d0a9469951d08f02224ccc1d9df541dc))

## [0.17.0](https://github.com/IA-Generative/mille-feuille/compare/v0.16.0...v0.17.0) (2026-10-11)


### Features

* **dossier:** bandeau et bouton pour relancer l'analyse (échec ou analyse mise à jour) ([3eeb5b1](https://github.com/IA-Generative/mille-feuille/commit/3eeb5b1a867a79d2d0e8605578ed16c6b296d4b9))

## [0.17.0-rc](https://github.com/IA-Generative/mille-feuille/compare/v0.16.0...v0.17.0-rc) (2026-10-11)


### Features

* **dossier:** bandeau et bouton pour relancer l'analyse (échec ou analyse mise à jour) ([898bb8b](https://github.com/IA-Generative/mille-feuille/commit/898bb8b497429515b9b5b2882c722f1ed1ab4c78))

## [0.16.0](https://github.com/IA-Generative/mille-feuille/compare/v0.15.0...v0.16.0) (2026-10-10)


### Features

* **dossier:** carte résumé cliquable pour générer ou relancer le résumé (non généré, échec) ([21f2692](https://github.com/IA-Generative/mille-feuille/commit/21f2692e06b0f2d5aa76b1f0cbca38a9d8ea5a28))


### Bug Fixes

* **worker:** le résumé du dossier est aussi généré quand l'analyse n'a aucun agent ([35b43b1](https://github.com/IA-Generative/mille-feuille/commit/35b43b189a6e15d8557d5c72fc37a7e1724398fd))

## [0.15.0-rc](https://github.com/IA-Generative/mille-feuille/compare/v0.14.0...v0.15.0-rc) (2026-10-10)


### Features

* **analyse:** pagination des éléments et des notes (5, 10 ou 20 par page) ([057f7d6](https://github.com/IA-Generative/mille-feuille/commit/057f7d6120c8511d046be97508cc8c57d5cd45d9))
* **dossier:** carte résumé cliquable pour générer ou relancer le résumé (non généré, échec) ([3d3d30e](https://github.com/IA-Generative/mille-feuille/commit/3d3d30ed9f43ccf815af8542e8f1002e2c26e75c))


### Bug Fixes

* **worker:** le résumé du dossier est aussi généré quand l'analyse n'a aucun agent ([9478ae8](https://github.com/IA-Generative/mille-feuille/commit/9478ae8e9bce9d157a311a5c4e5e4f96cf2c8425))

## [0.15.0](https://github.com/IA-Generative/mille-feuille/compare/v0.14.0...v0.15.0) (2026-10-10)


### Features

* **analyse:** pagination des éléments et des notes (5, 10 ou 20 par page) ([057f7d6](https://github.com/IA-Generative/mille-feuille/commit/057f7d6120c8511d046be97508cc8c57d5cd45d9))

## [0.14.0](https://github.com/IA-Generative/mille-feuille/compare/v0.13.1...v0.14.0) (2026-10-10)


### Features

* **chat:** le chat peut ajouter une note interne au dossier (outil add_note) ([86e7802](https://github.com/IA-Generative/mille-feuille/commit/86e7802b9bbf06a76c052479cec8befe68119bb5))

## [0.13.1](https://github.com/IA-Generative/mille-feuille/compare/v0.13.0...v0.13.1) (2026-10-10)


### Bug Fixes

* **worker:** une proposition identique n'est déposée qu'une fois par réponse du chat ([e00d8dc](https://github.com/IA-Generative/mille-feuille/commit/e00d8dc2ea3ca9a84c070949b37bbecf70c365f7))

## [0.13.0](https://github.com/IA-Generative/mille-feuille/compare/v0.12.4...v0.13.0) (2026-10-10)


### Features

* **dossier:** détail paginé des classifications et entités, répartition par fichier ([a88ad06](https://github.com/IA-Generative/mille-feuille/commit/a88ad0634d8f2a6771fdd3aa8426d23af1ba4c4c))
* **dossier:** vignette de la page dans la liste des résultats ([e0eefbe](https://github.com/IA-Generative/mille-feuille/commit/e0eefbefb23dc38110d4ed6b8f1b101138c90c24))
* **dossier:** voir la page source depuis le détail des classifications et entités ([e50c546](https://github.com/IA-Generative/mille-feuille/commit/e50c5465d241ab9b5f0be7ac180796785fa2bbaa))

## [0.13.0-rc](https://github.com/IA-Generative/mille-feuille/compare/v0.12.4...v0.13.0-rc) (2026-10-10)


### Features

* **dossier:** détail paginé des classifications et entités, répartition par fichier ([855b764](https://github.com/IA-Generative/mille-feuille/commit/855b76430c0b9d69c5f2e8f67a18be590f910a62))
* **dossier:** vignette de la page dans la liste des résultats ([ef54b99](https://github.com/IA-Generative/mille-feuille/commit/ef54b99cc933405be78346c4822831d7c48c984b))
* **dossier:** voir la page source depuis le détail des classifications et entités ([85c5ca8](https://github.com/IA-Generative/mille-feuille/commit/85c5ca83613f6e7c04350d17b47f62f9726f8c29))

## [0.12.4](https://github.com/IA-Generative/mille-feuille/compare/v0.12.3...v0.12.4) (2026-10-10)


### Bug Fixes

* **chart:** worker_agent reçoit le secret millefeuille-openai ([491c3f4](https://github.com/IA-Generative/mille-feuille/commit/491c3f4101c9112f97b16327500c078206c62635))

## [0.12.4-rc](https://github.com/IA-Generative/mille-feuille/compare/v0.12.3...v0.12.4-rc) (2026-10-10)


### Bug Fixes

* **chart:** worker_agent reçoit le secret millefeuille-openai ([ae4bfbf](https://github.com/IA-Generative/mille-feuille/commit/ae4bfbfedd37b288a35f4ee7a59f07dde5975dd2))

## [0.12.3](https://github.com/IA-Generative/mille-feuille/compare/v0.12.2...v0.12.3) (2026-10-10)


### Bug Fixes

* **worker:** broker Celery pris dans REDIS_URL (document_process, agent_execution) ([8d6d3c5](https://github.com/IA-Generative/mille-feuille/commit/8d6d3c5907f44fda32fd8cc71ccd784df2347971))

## [0.12.2](https://github.com/IA-Generative/mille-feuille/compare/v0.12.1...v0.12.2) (2026-10-09)


### Bug Fixes

* **chart:** retirer la DATABASE_URL par défaut du job de migration ([051b73b](https://github.com/IA-Generative/mille-feuille/commit/051b73bbcd624a4671875cb9ae76e85d447e139c))

## [0.12.2-rc](https://github.com/IA-Generative/mille-feuille/compare/v0.12.1...v0.12.2-rc) (2026-10-09)


### Bug Fixes

* **chart:** retirer la DATABASE_URL par défaut du job de migration ([53bc6f4](https://github.com/IA-Generative/mille-feuille/commit/53bc6f43a9aadfbab26193517a6601a1f6291ad9))

## [0.12.1](https://github.com/IA-Generative/mille-feuille/compare/v0.12.0...v0.12.1) (2026-10-09)


### Bug Fixes

* **chart:** images Harbor en exploration/mille-feuille-&lt;service&gt; ([d22f477](https://github.com/IA-Generative/mille-feuille/commit/d22f47742f02800bfab7e38845159f0b23811b2d))

## [0.12.1-rc](https://github.com/IA-Generative/mille-feuille/compare/v0.12.0...v0.12.1-rc) (2026-10-09)


### Bug Fixes

* **chart:** images Harbor en exploration/mille-feuille-&lt;service&gt; ([5b5bf61](https://github.com/IA-Generative/mille-feuille/commit/5b5bf619024fccbf2dc9f97a56e699dfef44f71f))

## [0.12.0](https://github.com/IA-Generative/dig-dig-doc/compare/v0.11.3...v0.12.0) (2026-10-09)


### Features

* **front:** nom MilleFeuille et icône Marianne dans l'onglet ([d3aab65](https://github.com/IA-Generative/dig-dig-doc/commit/d3aab65d588940400c2685f4833f6a060432f2b1)), closes [#244](https://github.com/IA-Generative/dig-dig-doc/issues/244)


### Bug Fixes

* **ci:** gitleaks et ruff après le renommage ([d27593b](https://github.com/IA-Generative/dig-dig-doc/commit/d27593b3a7034ce24dd39de47c9da5a81e56d4e3)), closes [#244](https://github.com/IA-Generative/dig-dig-doc/issues/244)

## [0.12.0-rc](https://github.com/IA-Generative/dig-dig-doc/compare/v0.11.3...v0.12.0-rc) (2026-10-09)


### Features

* **front:** nom MilleFeuille et icône Marianne dans l'onglet ([b6436ec](https://github.com/IA-Generative/dig-dig-doc/commit/b6436eccee988609571ad6b17a607f3edb05562c)), closes [#244](https://github.com/IA-Generative/dig-dig-doc/issues/244)


### Bug Fixes

* **ci:** gitleaks et ruff après le renommage ([6809e6f](https://github.com/IA-Generative/dig-dig-doc/commit/6809e6f130fc63f4ff9853a848af4d59a04872a9)), closes [#244](https://github.com/IA-Generative/dig-dig-doc/issues/244)

## [0.11.3](https://github.com/IA-Generative/dig-dig-doc/compare/v0.11.2...v0.11.3) (2026-10-08)


### Bug Fixes

* **chart:** l'attente de la migration vise l'hôte réel de DATABASE_URL ([103b169](https://github.com/IA-Generative/dig-dig-doc/commit/103b16984151b39e1590e7accf59ef8dc66a8fc0))

## [0.11.3-rc](https://github.com/IA-Generative/dig-dig-doc/compare/v0.11.2...v0.11.3-rc) (2026-10-08)


### Bug Fixes

* **chart:** l'attente de la migration vise l'hôte réel de DATABASE_URL ([55e2945](https://github.com/IA-Generative/dig-dig-doc/commit/55e294558a398fa948ee2c081ad975fae4923d0c))

## [0.11.2](https://github.com/IA-Generative/dig-dig-doc/compare/v0.11.1...v0.11.2) (2026-10-08)


### Bug Fixes

* **chart:** init container de la migration sans ghcr.io, hooks post-install/post-upgrade ([d814b30](https://github.com/IA-Generative/dig-dig-doc/commit/d814b30db93e2112d33216654475dd5c9f16e7d3))

## [0.11.2-rc](https://github.com/IA-Generative/dig-dig-doc/compare/v0.11.1...v0.11.2-rc) (2026-10-08)


### Bug Fixes

* **chart:** init container de la migration sans ghcr.io, hooks post-install/post-upgrade ([0b35a52](https://github.com/IA-Generative/dig-dig-doc/commit/0b35a52c97f25f05be8371a9996fcc91a6e16ecd))

## [0.11.1](https://github.com/IA-Generative/dig-dig-doc/compare/v0.11.0...v0.11.1) (2026-10-08)


### Bug Fixes

* **chart:** migration lancée après l'installation, plus rapide et bornée ([b458cf9](https://github.com/IA-Generative/dig-dig-doc/commit/b458cf90f396b30e09f0f91621c39d2ae932f70a))

## [0.11.1-rc](https://github.com/IA-Generative/dig-dig-doc/compare/v0.11.0...v0.11.1-rc) (2026-10-08)


### Bug Fixes

* **chart:** migration lancée après l'installation, plus rapide et bornée ([391b943](https://github.com/IA-Generative/dig-dig-doc/commit/391b943da4090dbcdbdaa9aff95992ad77497ca5))

## [0.11.0](https://github.com/IA-Generative/dig-dig-doc/compare/v0.10.0...v0.11.0) (2026-10-08)


### Features

* **frontend:** planification rapide et déplacement des créneaux dans l'agenda ([f8cf3ea](https://github.com/IA-Generative/dig-dig-doc/commit/f8cf3ea4481d09254563d00b139d8958a3e42d4d))

## [0.11.0-rc](https://github.com/IA-Generative/dig-dig-doc/compare/v0.10.0...v0.11.0-rc) (2026-10-08)


### Features

* **frontend:** planification rapide et déplacement des créneaux dans l'agenda ([376de53](https://github.com/IA-Generative/dig-dig-doc/commit/376de532174e6cdbc3ec01e082b7cd4ac70f3d4f))

## [0.10.0](https://github.com/IA-Generative/dig-dig-doc/compare/v0.9.1...v0.10.0) (2026-10-07)


### Features

* **backend:** accès aux dossiers appliqué partout, accès administrateur tracé ([#177](https://github.com/IA-Generative/dig-dig-doc/issues/177)) ([7c76f54](https://github.com/IA-Generative/dig-dig-doc/commit/7c76f54a8a77f7e2f81e4acc7ccc026295e08bab))
* **backend:** accès aux dossiers par groupe, première partie ([#177](https://github.com/IA-Generative/dig-dig-doc/issues/177)) ([4bc330d](https://github.com/IA-Generative/dig-dig-doc/commit/4bc330da61a2b8387927432a739e124c7804ff83))
* **backend:** affectation des dossiers et annuaire local des personnes ([#173](https://github.com/IA-Generative/dig-dig-doc/issues/173)) ([b0de4aa](https://github.com/IA-Generative/dig-dig-doc/commit/b0de4aa2ec0d9c01acf4f22fc1e5a45f73c89fb1))
* **backend:** échéance des dossiers et seuils de couleur ([#172](https://github.com/IA-Generative/dig-dig-doc/issues/172)) ([5322a72](https://github.com/IA-Generative/dig-dig-doc/commit/5322a72d7906d39fd4bfe31f11700a32798cbc36))
* **backend:** journal d'événements du dossier ([#169](https://github.com/IA-Generative/dig-dig-doc/issues/169)) ([6ae067b](https://github.com/IA-Generative/dig-dig-doc/commit/6ae067b1f891a03545022a3a9b0864638ed3552f))
* **backend:** route du tableau de suivi et référence des dossiers ([#173](https://github.com/IA-Generative/dig-dig-doc/issues/173)) ([6b52db0](https://github.com/IA-Generative/dig-dig-doc/commit/6b52db06c08177db30ba579fe458f1a24aa8e1f4))
* **backend:** statuts de dossier par analyse et date de clôture ([#168](https://github.com/IA-Generative/dig-dig-doc/issues/168)) ([be238c9](https://github.com/IA-Generative/dig-dig-doc/commit/be238c9fb295d204337b7e84fa1a23cb41f86018))
* colonnes personnalisées du suivi branchées sur l'API ([#173](https://github.com/IA-Generative/dig-dig-doc/issues/173)) ([53436a6](https://github.com/IA-Generative/dig-dig-doc/commit/53436a6ad3e9919da371fc108d3019a68fb4f19d))
* créneaux de traitement personnels côté serveur ([#174](https://github.com/IA-Generative/dig-dig-doc/issues/174)) ([3b815ba](https://github.com/IA-Generative/dig-dig-doc/commit/3b815bad32756e7b6a5b5f9d375c2bfdcec5c54a))
* **frontend:** accès aux dossiers par groupe (partie UI, données simulées) ([#177](https://github.com/IA-Generative/dig-dig-doc/issues/177)) ([a3ebf49](https://github.com/IA-Generative/dig-dig-doc/commit/a3ebf49182dd5ac6a68e047864c79ccd794c0fcf))
* **frontend:** configuration des statuts de dossier, liste et changement de statut ([#170](https://github.com/IA-Generative/dig-dig-doc/issues/170)) ([9704956](https://github.com/IA-Generative/dig-dig-doc/commit/970495657a80b017335bd22a6280c720884ff88a))
* **frontend:** échéance du dossier et seuils de couleur ([#172](https://github.com/IA-Generative/dig-dig-doc/issues/172)) ([89d6267](https://github.com/IA-Generative/dig-dig-doc/commit/89d62678274119f9f790fbf9b59a1ebab5819ef9))
* **frontend:** onglet « Historique » du dossier ([#171](https://github.com/IA-Generative/dig-dig-doc/issues/171)) ([7489e72](https://github.com/IA-Generative/dig-dig-doc/commit/7489e727045f73f06e4bf5a183f43de273016d1f))
* **frontend:** tableau de bord utilisateur (partie UI, données simulées) ([#174](https://github.com/IA-Generative/dig-dig-doc/issues/174)) ([e6ace93](https://github.com/IA-Generative/dig-dig-doc/commit/e6ace936816db4ebe90abea5cf33070c6ec0d1b9))
* **frontend:** tableau de suivi branché sur l'API ([#173](https://github.com/IA-Generative/dig-dig-doc/issues/173)) ([2407fac](https://github.com/IA-Generative/dig-dig-doc/commit/2407fac211cd20e0556c92f9fa04c2a5d7a9b45a))
* **frontend:** tableau de suivi des dossiers par analyse (partie UI, données simulées) ([#173](https://github.com/IA-Generative/dig-dig-doc/issues/173)) ([6e91c9e](https://github.com/IA-Generative/dig-dig-doc/commit/6e91c9e7789c4c6eea20e54655083e05f0b405cc))
* **frontend:** vue transversale du tableau de suivi et données communes ([#186](https://github.com/IA-Generative/dig-dig-doc/issues/186)) ([ed8ad2b](https://github.com/IA-Generative/dig-dig-doc/commit/ed8ad2b719780505c8d5058595b92e8a72ec9886))
* interface d'accès aux dossiers par groupe branchée sur l'API ([#177](https://github.com/IA-Generative/dig-dig-doc/issues/177)) ([0649f9f](https://github.com/IA-Generative/dig-dig-doc/commit/0649f9ff421e39acb6639dcd42ff4c97a15196ef))
* notifications des personnes fabriquées à la lecture ([#174](https://github.com/IA-Generative/dig-dig-doc/issues/174)) ([f37ac51](https://github.com/IA-Generative/dig-dig-doc/commit/f37ac5137fa1d2e97ff75cab79252c5b9b1438ee))
* rappels de créneau générés côté serveur ([#219](https://github.com/IA-Generative/dig-dig-doc/issues/219)) ([0948be7](https://github.com/IA-Generative/dig-dig-doc/commit/0948be7be30fd74cdf6e20a8953abaf62c5ff478))
* tableau de bord branché sur une route de lecture ([#174](https://github.com/IA-Generative/dig-dig-doc/issues/174)) ([7f2e6ff](https://github.com/IA-Generative/dig-dig-doc/commit/7f2e6ff4ab75e6df071c21b0ec62b493ca6813ea))


### Bug Fixes

* **backend:** l'agent assistant agit avec les droits de la personne ([#222](https://github.com/IA-Generative/dig-dig-doc/issues/222)) ([1ba4e93](https://github.com/IA-Generative/dig-dig-doc/commit/1ba4e939d2ec4b794b36df6b6bd0ec19689ee736))
* **frontend:** cache corepack partagé dans Dockerfile.dev ([3242170](https://github.com/IA-Generative/dig-dig-doc/commit/32421705aea8068b83f8abda1a607da3c30fd49b))


### Code Refactoring

* **frontend:** « échéance » remplace « péremption » dans le suivi des dossiers ([f090f90](https://github.com/IA-Generative/dig-dig-doc/commit/f090f90147b9be3b709c49b4d87eaf4db6b93433))

## [0.10.0-rc](https://github.com/IA-Generative/dig-dig-doc/compare/v0.9.1...v0.10.0-rc) (2026-10-07)


### Features

* **backend:** accès aux dossiers appliqué partout, accès administrateur tracé ([#177](https://github.com/IA-Generative/dig-dig-doc/issues/177)) ([98b887a](https://github.com/IA-Generative/dig-dig-doc/commit/98b887a603d8033b8518c884c600631a2518ea71))
* **backend:** accès aux dossiers par groupe, première partie ([#177](https://github.com/IA-Generative/dig-dig-doc/issues/177)) ([0b6a762](https://github.com/IA-Generative/dig-dig-doc/commit/0b6a762123c024a8162ecf18533dc82f44807205))
* **backend:** affectation des dossiers et annuaire local des personnes ([#173](https://github.com/IA-Generative/dig-dig-doc/issues/173)) ([887fd54](https://github.com/IA-Generative/dig-dig-doc/commit/887fd54e3df8961f33c22c05b0cd330f5514e71c))
* **backend:** échéance des dossiers et seuils de couleur ([#172](https://github.com/IA-Generative/dig-dig-doc/issues/172)) ([1d96451](https://github.com/IA-Generative/dig-dig-doc/commit/1d9645140774e147a8ffc78821d31c6cb5befba2))
* **backend:** journal d'événements du dossier ([#169](https://github.com/IA-Generative/dig-dig-doc/issues/169)) ([558b589](https://github.com/IA-Generative/dig-dig-doc/commit/558b589bc25b59aec93bfced70aa237f9208abd4))
* **backend:** route du tableau de suivi et référence des dossiers ([#173](https://github.com/IA-Generative/dig-dig-doc/issues/173)) ([132f5e8](https://github.com/IA-Generative/dig-dig-doc/commit/132f5e8346466595d14e25ce6e0dfd675ccbcd87))
* **backend:** statuts de dossier par analyse et date de clôture ([#168](https://github.com/IA-Generative/dig-dig-doc/issues/168)) ([fd28fa5](https://github.com/IA-Generative/dig-dig-doc/commit/fd28fa565e2a33cf560e761319345c0539f5ba29))
* colonnes personnalisées du suivi branchées sur l'API ([#173](https://github.com/IA-Generative/dig-dig-doc/issues/173)) ([9499534](https://github.com/IA-Generative/dig-dig-doc/commit/94995341947343ade2a91dacb3b29a18ded7ba56))
* créneaux de traitement personnels côté serveur ([#174](https://github.com/IA-Generative/dig-dig-doc/issues/174)) ([6f10f6d](https://github.com/IA-Generative/dig-dig-doc/commit/6f10f6db2c4d1ead367df99f581f7bef315d3883))
* **frontend:** accès aux dossiers par groupe (partie UI, données simulées) ([#177](https://github.com/IA-Generative/dig-dig-doc/issues/177)) ([ea8bd41](https://github.com/IA-Generative/dig-dig-doc/commit/ea8bd418041cb57b7b8433cc19f54564ede6bd9d))
* **frontend:** configuration des statuts de dossier, liste et changement de statut ([#170](https://github.com/IA-Generative/dig-dig-doc/issues/170)) ([e7d5b91](https://github.com/IA-Generative/dig-dig-doc/commit/e7d5b91a8a9da3b2fc536ec87036832e069c74e1))
* **frontend:** échéance du dossier et seuils de couleur ([#172](https://github.com/IA-Generative/dig-dig-doc/issues/172)) ([715a051](https://github.com/IA-Generative/dig-dig-doc/commit/715a0519cc79a05972458c57ad89f02c38247fb7))
* **frontend:** onglet « Historique » du dossier ([#171](https://github.com/IA-Generative/dig-dig-doc/issues/171)) ([0c3dc1c](https://github.com/IA-Generative/dig-dig-doc/commit/0c3dc1c9abe32b1c85983f6b45b7e01911d4a6c8))
* **frontend:** tableau de bord utilisateur (partie UI, données simulées) ([#174](https://github.com/IA-Generative/dig-dig-doc/issues/174)) ([63825b2](https://github.com/IA-Generative/dig-dig-doc/commit/63825b27d00ae07dc689d2070af40f48820c54ba))
* **frontend:** tableau de suivi branché sur l'API ([#173](https://github.com/IA-Generative/dig-dig-doc/issues/173)) ([cec4051](https://github.com/IA-Generative/dig-dig-doc/commit/cec4051b319998bf6684e0a34cc789f58bda90c5))
* **frontend:** tableau de suivi des dossiers par analyse (partie UI, données simulées) ([#173](https://github.com/IA-Generative/dig-dig-doc/issues/173)) ([a99e5c2](https://github.com/IA-Generative/dig-dig-doc/commit/a99e5c2145c5e9dbfb3fe55f7d1df9a1e4305bc9))
* **frontend:** vue transversale du tableau de suivi et données communes ([#186](https://github.com/IA-Generative/dig-dig-doc/issues/186)) ([d3f533f](https://github.com/IA-Generative/dig-dig-doc/commit/d3f533f9e5984c42968afd5ca0cc2240b4809860))
* interface d'accès aux dossiers par groupe branchée sur l'API ([#177](https://github.com/IA-Generative/dig-dig-doc/issues/177)) ([62c597f](https://github.com/IA-Generative/dig-dig-doc/commit/62c597f3524559d9f723ef36a54a7ced3febaf7f))
* notifications des personnes fabriquées à la lecture ([#174](https://github.com/IA-Generative/dig-dig-doc/issues/174)) ([ea7924e](https://github.com/IA-Generative/dig-dig-doc/commit/ea7924ec94b59474c53b7f3d5ae594473f02f12f))
* rappels de créneau générés côté serveur ([#219](https://github.com/IA-Generative/dig-dig-doc/issues/219)) ([ec5a54a](https://github.com/IA-Generative/dig-dig-doc/commit/ec5a54a40cff68d30924fcb3830e42b5a3bee293))
* tableau de bord branché sur une route de lecture ([#174](https://github.com/IA-Generative/dig-dig-doc/issues/174)) ([4bbf787](https://github.com/IA-Generative/dig-dig-doc/commit/4bbf787c154876b4c498b12687bbad579bd2c1a9))


### Bug Fixes

* **backend:** l'agent assistant agit avec les droits de la personne ([#222](https://github.com/IA-Generative/dig-dig-doc/issues/222)) ([63e6ef6](https://github.com/IA-Generative/dig-dig-doc/commit/63e6ef686f4e0b7fbf09801ac0c47c6cd3450cd6))
* **frontend:** cache corepack partagé dans Dockerfile.dev ([1a1cc10](https://github.com/IA-Generative/dig-dig-doc/commit/1a1cc1031ec3f3130f42ee73dff02d200e3c535a))


### Code Refactoring

* **frontend:** « échéance » remplace « péremption » dans le suivi des dossiers ([8762df6](https://github.com/IA-Generative/dig-dig-doc/commit/8762df6b38020928a8d2c2956c7e22addd364fff))

## [0.9.1](https://github.com/IA-Generative/dig-dig-doc/compare/v0.9.0...v0.9.1) (2026-10-02)


### Code Refactoring

* S3_BUCKET et S3_VERIFY_SSL renommés en AWS_S3_BUCKET_NAME et AWS_S3_VERIFY ([b2022f7](https://github.com/IA-Generative/dig-dig-doc/commit/b2022f737c72c5baba655272a60e8bde66ac0547))
* variables S3_* renommées au standard AWS_* ([1ebcfea](https://github.com/IA-Generative/dig-dig-doc/commit/1ebcfeae5347585b67d79ee94522096b24dcf75d))

## [0.9.0](https://github.com/IA-Generative/dig-dig-doc/compare/v0.8.0...v0.9.0) (2026-10-02)


### Features

* **backend:** logs JSON et détail des dépendances en échec sur /health/ready ([43a7a81](https://github.com/IA-Generative/dig-dig-doc/commit/43a7a81de2121f81255098758a1c831c45d2fa00))


### Bug Fixes

* **backend:** formatage ruff de logging_config ([7f69480](https://github.com/IA-Generative/dig-dig-doc/commit/7f69480a0f22905b13f056c0683501ce162e38a5))

## [0.9.0-rc](https://github.com/IA-Generative/dig-dig-doc/compare/v0.8.0...v0.9.0-rc) (2026-10-02)


### Features

* **backend:** logs JSON et détail des dépendances en échec sur /health/ready ([b3a59d9](https://github.com/IA-Generative/dig-dig-doc/commit/b3a59d9cb6836ff3c1ad4bc24de96627b366ba83))


### Bug Fixes

* **backend:** formatage ruff de logging_config ([44b4835](https://github.com/IA-Generative/dig-dig-doc/commit/44b48352baf08d84357236e6b582b0af730d5cc5))

## [0.8.0](https://github.com/IA-Generative/dig-dig-doc/compare/v0.7.0...v0.8.0) (2026-10-02)


### Features

* assemblage, stockage et téléchargement du document généré, ODT et PDF ([#143](https://github.com/IA-Generative/dig-dig-doc/issues/143)) ([872cfee](https://github.com/IA-Generative/dig-dig-doc/commit/872cfeed81ccf666f3e08f3fa00c0d0e7bb8d293))
* **backend:** aperçu PDF, sources lisibles et valeurs sources modifiées d'un brouillon ([#142](https://github.com/IA-Generative/dig-dig-doc/issues/142)) ([807cc93](https://github.com/IA-Generative/dig-dig-doc/commit/807cc93841b7697c6f7aafbfd374e265cf89e3f5))
* **backend:** brouillon de document, valeurs de champs versionnées et journal ([#140](https://github.com/IA-Generative/dig-dig-doc/issues/140)) ([f55f578](https://github.com/IA-Generative/dig-dig-doc/commit/f55f57809bbd076dfceabb058a3cf65fc2a50fb5))
* **backend:** génération des champs de document, prompt versionné et API interne ([#141](https://github.com/IA-Generative/dig-dig-doc/issues/141)) ([1bb7502](https://github.com/IA-Generative/dig-dig-doc/commit/1bb7502b25a442dcca1267c5bf9c1350b0e46aef))
* **backend:** migrer les validations de prédiction vers l'analyse de dossier ([#120](https://github.com/IA-Generative/dig-dig-doc/issues/120)) ([2eaa377](https://github.com/IA-Generative/dig-dig-doc/commit/2eaa377e24e3794126b315fac9ffc7157cf8cbc6))
* **backend:** modèle de données de l'analyse de dossier ([#112](https://github.com/IA-Generative/dig-dig-doc/issues/112)) ([9094929](https://github.com/IA-Generative/dig-dig-doc/commit/90949294e4355f6a4bb78af88855b7a71f1a7152))
* **backend:** modèles de document versionnés et définition des champs ([#138](https://github.com/IA-Generative/dig-dig-doc/issues/138)) ([f658466](https://github.com/IA-Generative/dig-dig-doc/commit/f658466cf674be88749178b9f1209cb39eba56c5))
* **backend:** propositions de modification de l'analyse de dossier et journal de validation ([#114](https://github.com/IA-Generative/dig-dig-doc/issues/114)) ([0dd6609](https://github.com/IA-Generative/dig-dig-doc/commit/0dd660968d96df17a9245a6f884b680b426e4fe5))
* **backend:** routes de création instructeur de l'analyse de dossier ([#112](https://github.com/IA-Generative/dig-dig-doc/issues/112)) ([4da520c](https://github.com/IA-Generative/dig-dig-doc/commit/4da520cb223df6b6541213632acf65f754a99689))
* **backend:** un modèle de document appartient à une analyse ([#139](https://github.com/IA-Generative/dig-dig-doc/issues/139)) ([94ff074](https://github.com/IA-Generative/dig-dig-doc/commit/94ff07428c775261c90862111e5381931e3f4c16))
* contrôle des modèles à l'import (polices, champs natifs, images) ([#148](https://github.com/IA-Generative/dig-dig-doc/issues/148)) ([cfa0b30](https://github.com/IA-Generative/dig-dig-doc/commit/cfa0b30851da8ae377552e90df34f4e4f636bc20))
* empreintes d'unités et extraction par document avec groupes de définitions ([#126](https://github.com/IA-Generative/dig-dig-doc/issues/126)) ([06efc41](https://github.com/IA-Generative/dig-dig-doc/commit/06efc419460846ccd8d6cdbc02f2dc7b51147911))
* **frontend:** accès à l'assistant depuis le chat d'un dossier ([#104](https://github.com/IA-Generative/dig-dig-doc/issues/104)) ([d3b01df](https://github.com/IA-Generative/dig-dig-doc/commit/d3b01df26fd7160ee969459459ee71701cbe4704))
* **frontend:** administration des modèles de document et du prompt de génération ([#139](https://github.com/IA-Generative/dig-dig-doc/issues/139)) ([6e06b61](https://github.com/IA-Generative/dig-dig-doc/commit/6e06b61588d32947161fff9cdf9df579b8d72de2))
* **frontend:** champs d'un modèle en carrousel et aide à la rédaction ([#139](https://github.com/IA-Generative/dig-dig-doc/issues/139)) ([3a76ece](https://github.com/IA-Generative/dig-dig-doc/commit/3a76ece6f603389ca6abf7570ef7effc6a6093ec))
* **frontend:** les modèles de document dans l'onglet Documents de l'analyse ([#139](https://github.com/IA-Generative/dig-dig-doc/issues/139)) ([85f2fed](https://github.com/IA-Generative/dig-dig-doc/commit/85f2fedf029a9fef516dcf62c85ba1a5bee2da05))
* **frontend:** modèles de document par analyse, éléments sources choisis dans l'analyse ([#139](https://github.com/IA-Generative/dig-dig-doc/issues/139)) ([1c991b1](https://github.com/IA-Generative/dig-dig-doc/commit/1c991b1dc5e20c378c5524be91b43dd9b58dffb5))
* **frontend:** revue d'un brouillon avec aperçu PDF et page des documents du dossier ([#142](https://github.com/IA-Generative/dig-dig-doc/issues/142)) ([cbb2b77](https://github.com/IA-Generative/dig-dig-doc/commit/cbb2b77ee88d6f53ffa0bc04d61d4ffd807f0cfc))
* **frontend:** vue de l'analyse de dossier : provenance, historique et propositions ([#116](https://github.com/IA-Generative/dig-dig-doc/issues/116)) ([cfcac08](https://github.com/IA-Generative/dig-dig-doc/commit/cfcac080b04924f56cea2db1fc05ea31e15033d8))
* générer l'analyse de dossier à chaque exécution (analyse, unités, éléments) ([#125](https://github.com/IA-Generative/dig-dig-doc/issues/125)) ([480b13f](https://github.com/IA-Generative/dig-dig-doc/commit/480b13f4504a88be16a430d4298d4c8f91bbc1c4))
* le chat propose de modifier l'analyse de dossier, avec confirmation ([#115](https://github.com/IA-Generative/dig-dig-doc/issues/115)) ([3594da2](https://github.com/IA-Generative/dig-dig-doc/commit/3594da290445f48eb9ca1dd28de0b541c1b3a357))
* notes internes d'un dossier, versionnées, avec propositions sur demande ([#117](https://github.com/IA-Generative/dig-dig-doc/issues/117)) ([e6a08bf](https://github.com/IA-Generative/dig-dig-doc/commit/e6a08bfcf9831ad53bd104a2d28136f2390f84f8))
* proposer l'assistant depuis le chat du dossier avec la question pré-remplie ([#104](https://github.com/IA-Generative/dig-dig-doc/issues/104)) ([45c3f0a](https://github.com/IA-Generative/dig-dig-doc/commit/45c3f0a45a7bee473c731aba90e3b52c950d720f))
* relance incrémentale, reprise des unités inchangées et apports conservés ([#119](https://github.com/IA-Generative/dig-dig-doc/issues/119)) ([26b5102](https://github.com/IA-Generative/dig-dig-doc/commit/26b51022001bc3e70dcb7a56b0903d06a57fd048))
* verrou court par élément, présence et flux temps réel sur l'analyse ([#118](https://github.com/IA-Generative/dig-dig-doc/issues/118)) ([8e474f0](https://github.com/IA-Generative/dig-dig-doc/commit/8e474f08a48bd00c30d651d0754aedee3eea3c7d))
* **worker:** agent de génération des valeurs de champs d'un document ([#141](https://github.com/IA-Generative/dig-dig-doc/issues/141)) ([b2c4b71](https://github.com/IA-Generative/dig-dig-doc/commit/b2c4b71f36365d69354f597e304bf5202ca8fde7))
* **worker:** déployer document_render (CI, CD, Helm, KEDA, tests LibreOffice) ([#148](https://github.com/IA-Generative/dig-dig-doc/issues/148)) ([90e2c64](https://github.com/IA-Generative/dig-dig-doc/commit/90e2c6407fe187dd93678d2568c3445f9af2ec92))
* **worker:** worker document_render, remplissage de modèles ODT et PDF via LibreOffice ([#146](https://github.com/IA-Generative/dig-dig-doc/issues/146)) ([a33c224](https://github.com/IA-Generative/dig-dig-doc/commit/a33c22456db8d1a2a05d8db55021bd4bd9872e81))


### Bug Fixes

* **backend:** retirer un import inutilisé de la migration des notes ([#117](https://github.com/IA-Generative/dig-dig-doc/issues/117)) ([12fb0a7](https://github.com/IA-Generative/dig-dig-doc/commit/12fb0a7223f266e2f4aa17cee387ce8939443519))
* **ci:** synchroniser dev après le commit de release du chart ([c72d30e](https://github.com/IA-Generative/dig-dig-doc/commit/c72d30e3785ecd6e7d9f4a218329490b5a8b7bce))
* **worker:** configuration du worker de rendu (REDIS_URL, endpoint S3) et doc des secrets ([#148](https://github.com/IA-Generative/dig-dig-doc/issues/148)) ([ee1d369](https://github.com/IA-Generative/dig-dig-doc/commit/ee1d36975761327b2d7f0b62758a6bc2071db054))
* **worker:** corriger le healthcheck Celery des workers (celery@$HOSTNAME) ([e6c2327](https://github.com/IA-Generative/dig-dig-doc/commit/e6c23275d41f0e97a67702d9b284bda2432d7bb7))

## [0.8.0-rc.1](https://github.com/IA-Generative/dig-dig-doc/compare/v0.8.0-rc...v0.8.0-rc.1) (2026-10-02)


### Features

* assemblage, stockage et téléchargement du document généré, ODT et PDF ([#143](https://github.com/IA-Generative/dig-dig-doc/issues/143)) ([4441475](https://github.com/IA-Generative/dig-dig-doc/commit/4441475e4dfd43ae38be560099cab8290495a687))
* **backend:** aperçu PDF, sources lisibles et valeurs sources modifiées d'un brouillon ([#142](https://github.com/IA-Generative/dig-dig-doc/issues/142)) ([5e3272a](https://github.com/IA-Generative/dig-dig-doc/commit/5e3272a886d63e8d36ea5555ba0766340f0ef79c))
* **backend:** brouillon de document, valeurs de champs versionnées et journal ([#140](https://github.com/IA-Generative/dig-dig-doc/issues/140)) ([b1a7714](https://github.com/IA-Generative/dig-dig-doc/commit/b1a77140592a54024729ce9b8b8a9800558251d4))
* **backend:** génération des champs de document, prompt versionné et API interne ([#141](https://github.com/IA-Generative/dig-dig-doc/issues/141)) ([e36de42](https://github.com/IA-Generative/dig-dig-doc/commit/e36de42a0af54543ae1a5c5a93801f6937c4968a))
* **backend:** migrer les validations de prédiction vers l'analyse de dossier ([#120](https://github.com/IA-Generative/dig-dig-doc/issues/120)) ([84fcd21](https://github.com/IA-Generative/dig-dig-doc/commit/84fcd215d7254470048cb29e03c5cfe0577c7ae2))
* **backend:** modèle de données de l'analyse de dossier ([#112](https://github.com/IA-Generative/dig-dig-doc/issues/112)) ([cdf315b](https://github.com/IA-Generative/dig-dig-doc/commit/cdf315b22557fde1d2ec0b57e6343adbbc903982))
* **backend:** modèles de document versionnés et définition des champs ([#138](https://github.com/IA-Generative/dig-dig-doc/issues/138)) ([9eac56c](https://github.com/IA-Generative/dig-dig-doc/commit/9eac56ca67ab52f2c39f289158e4dffda2176f3b))
* **backend:** propositions de modification de l'analyse de dossier et journal de validation ([#114](https://github.com/IA-Generative/dig-dig-doc/issues/114)) ([bcac20e](https://github.com/IA-Generative/dig-dig-doc/commit/bcac20e95004d3f0e1ec091ad9d4d2d4214e135f))
* **backend:** routes de création instructeur de l'analyse de dossier ([#112](https://github.com/IA-Generative/dig-dig-doc/issues/112)) ([73dfde4](https://github.com/IA-Generative/dig-dig-doc/commit/73dfde42ccd99036034848dbe1d4f6cf6d32b850))
* **backend:** un modèle de document appartient à une analyse ([#139](https://github.com/IA-Generative/dig-dig-doc/issues/139)) ([4cf743f](https://github.com/IA-Generative/dig-dig-doc/commit/4cf743fcd9ca3f9e8d99bac984ec08977a1397f5))
* contrôle des modèles à l'import (polices, champs natifs, images) ([#148](https://github.com/IA-Generative/dig-dig-doc/issues/148)) ([5c3165b](https://github.com/IA-Generative/dig-dig-doc/commit/5c3165bc174ea770867f27999d2478b8ac04603e))
* empreintes d'unités et extraction par document avec groupes de définitions ([#126](https://github.com/IA-Generative/dig-dig-doc/issues/126)) ([5cabfeb](https://github.com/IA-Generative/dig-dig-doc/commit/5cabfeb881694fdea6fa73ecc0e517f8fe9f5dfa))
* **frontend:** administration des modèles de document et du prompt de génération ([#139](https://github.com/IA-Generative/dig-dig-doc/issues/139)) ([a84c33b](https://github.com/IA-Generative/dig-dig-doc/commit/a84c33b113d0d1160bc989281792237d5e3b5074))
* **frontend:** champs d'un modèle en carrousel et aide à la rédaction ([#139](https://github.com/IA-Generative/dig-dig-doc/issues/139)) ([15c1cb2](https://github.com/IA-Generative/dig-dig-doc/commit/15c1cb2fcd46675037cec5d0fa0be4ae728883da))
* **frontend:** les modèles de document dans l'onglet Documents de l'analyse ([#139](https://github.com/IA-Generative/dig-dig-doc/issues/139)) ([f1a1164](https://github.com/IA-Generative/dig-dig-doc/commit/f1a1164774b2429b7c6f6d5ce92836cbd01c05ec))
* **frontend:** modèles de document par analyse, éléments sources choisis dans l'analyse ([#139](https://github.com/IA-Generative/dig-dig-doc/issues/139)) ([c76e182](https://github.com/IA-Generative/dig-dig-doc/commit/c76e1827c408a43b7c39a69940d8f96c5cce0157))
* **frontend:** revue d'un brouillon avec aperçu PDF et page des documents du dossier ([#142](https://github.com/IA-Generative/dig-dig-doc/issues/142)) ([f63218a](https://github.com/IA-Generative/dig-dig-doc/commit/f63218a6214b12d7743fd0bd033663f490b87ee8))
* **frontend:** vue de l'analyse de dossier : provenance, historique et propositions ([#116](https://github.com/IA-Generative/dig-dig-doc/issues/116)) ([2e3a31f](https://github.com/IA-Generative/dig-dig-doc/commit/2e3a31f3d4a5b9b18ce0027237af97c02ae43a5e))
* générer l'analyse de dossier à chaque exécution (analyse, unités, éléments) ([#125](https://github.com/IA-Generative/dig-dig-doc/issues/125)) ([4f0ce47](https://github.com/IA-Generative/dig-dig-doc/commit/4f0ce47d6ac82273128e7e9ec142a571b2e6d07c))
* le chat propose de modifier l'analyse de dossier, avec confirmation ([#115](https://github.com/IA-Generative/dig-dig-doc/issues/115)) ([3664726](https://github.com/IA-Generative/dig-dig-doc/commit/3664726da350c9f413fe90ba28792dfbf4e33a32))
* notes internes d'un dossier, versionnées, avec propositions sur demande ([#117](https://github.com/IA-Generative/dig-dig-doc/issues/117)) ([454b684](https://github.com/IA-Generative/dig-dig-doc/commit/454b68421e1b59ac607f7b76239803846d5a6cab))
* relance incrémentale, reprise des unités inchangées et apports conservés ([#119](https://github.com/IA-Generative/dig-dig-doc/issues/119)) ([5299199](https://github.com/IA-Generative/dig-dig-doc/commit/5299199d2eac8b5ee56a8b789746f8ba2c327531))
* verrou court par élément, présence et flux temps réel sur l'analyse ([#118](https://github.com/IA-Generative/dig-dig-doc/issues/118)) ([db4cda9](https://github.com/IA-Generative/dig-dig-doc/commit/db4cda96ce7c18f769cbc1cfa8c9214ebeb2d74a))
* **worker:** agent de génération des valeurs de champs d'un document ([#141](https://github.com/IA-Generative/dig-dig-doc/issues/141)) ([ee8bbe3](https://github.com/IA-Generative/dig-dig-doc/commit/ee8bbe3928b3a042b1665c6d15387818c1e5bc1e))
* **worker:** déployer document_render (CI, CD, Helm, KEDA, tests LibreOffice) ([#148](https://github.com/IA-Generative/dig-dig-doc/issues/148)) ([e75688c](https://github.com/IA-Generative/dig-dig-doc/commit/e75688c7aa32999b9f9bc9f546b18beea08959d8))
* **worker:** worker document_render, remplissage de modèles ODT et PDF via LibreOffice ([#146](https://github.com/IA-Generative/dig-dig-doc/issues/146)) ([61759f5](https://github.com/IA-Generative/dig-dig-doc/commit/61759f50054b86fe20e9f391f941f182c6554ed3))


### Bug Fixes

* **backend:** retirer un import inutilisé de la migration des notes ([#117](https://github.com/IA-Generative/dig-dig-doc/issues/117)) ([77ca3fe](https://github.com/IA-Generative/dig-dig-doc/commit/77ca3fe2a3775c111434e1867306f66a15f705b6))
* **worker:** configuration du worker de rendu (REDIS_URL, endpoint S3) et doc des secrets ([#148](https://github.com/IA-Generative/dig-dig-doc/issues/148)) ([2a21a07](https://github.com/IA-Generative/dig-dig-doc/commit/2a21a079cd1e2ab0f1fdadcebf77a009a9e5b55a))
* **worker:** corriger le healthcheck Celery des workers (celery@$HOSTNAME) ([d00db19](https://github.com/IA-Generative/dig-dig-doc/commit/d00db19951331a857109e3a98198b362af343ba8))

## [0.8.0-rc](https://github.com/IA-Generative/dig-dig-doc/compare/v0.7.0...v0.8.0-rc) (2026-10-01)


### Features

* **frontend:** accès à l'assistant depuis le chat d'un dossier ([#104](https://github.com/IA-Generative/dig-dig-doc/issues/104)) ([ab6cfdf](https://github.com/IA-Generative/dig-dig-doc/commit/ab6cfdf670a841142599f395f6dff3cd46e51942))
* proposer l'assistant depuis le chat du dossier avec la question pré-remplie ([#104](https://github.com/IA-Generative/dig-dig-doc/issues/104)) ([ea6ddc0](https://github.com/IA-Generative/dig-dig-doc/commit/ea6ddc050c8b5e004a6475e9627cc1fda81ed3ef))

## [0.7.0](https://github.com/IA-Generative/dig-dig-doc/compare/v0.6.0...v0.7.0) (2026-10-01)


### Features

* **backend:** endpoint de lecture d'une page de document (texte, zones, capture) ([7f9ef98](https://github.com/IA-Generative/dig-dig-doc/commit/7f9ef98895386e10a85472888afcfde7772353ed))
* **backend:** pagination par curseur des messages d'une conversation ([8473593](https://github.com/IA-Generative/dig-dig-doc/commit/847359360610c29b982a7e2c90241a9bd858ae86)), closes [#88](https://github.com/IA-Generative/dig-dig-doc/issues/88)
* **frontend:** afficher les étapes d'outils dans ChatWindow ([a0d0259](https://github.com/IA-Generative/dig-dig-doc/commit/a0d0259f50eae9399d1607ceff5fcee9207e8837))
* **frontend:** charger les messages du chat par pages au défilement vers le haut ([284cb15](https://github.com/IA-Generative/dig-dig-doc/commit/284cb156386a34d4f7e8453e0474679af0a4f93b)), closes [#88](https://github.com/IA-Generative/dig-dig-doc/issues/88)
* **frontend:** chat façon ChatGPT, sélecteur de modèle moderne, cartes sans débordement ([37cd958](https://github.com/IA-Generative/dig-dig-doc/commit/37cd958e4ba9002afe159815ee463b2351181864)), closes [#88](https://github.com/IA-Generative/dig-dig-doc/issues/88)
* **frontend:** ouvrir une source du chat dans une modale avec la page et le passage surligné ([a842f9b](https://github.com/IA-Generative/dig-dig-doc/commit/a842f9b03588783a3ad6ed62049246cbcd3e7c92))
* **frontend:** sources du chat en pastilles compactes, extrait dans la modale ([ddd08ab](https://github.com/IA-Generative/dig-dig-doc/commit/ddd08ab854bc731b6cc7fe3eca4d1ef4c7e500b0))
* **frontend:** util groupToolEvents et composant ToolStep ([4336ecc](https://github.com/IA-Generative/dig-dig-doc/commit/4336eccf925425720f0a6201c3fff4214356a429))


### Bug Fixes

* **frontend:** aide LLM des prompts classification/extraction, modèle et brouillon pris en compte ([b5b7452](https://github.com/IA-Generative/dig-dig-doc/commit/b5b7452a6d6bc6bbedfc325548c3c06fbbdec105))
* **frontend:** ancrer la liste du ModelPicker directement sous le bouton ([500f92d](https://github.com/IA-Generative/dig-dig-doc/commit/500f92d4b9ab7771536118212224f8de7128f10b))
* **frontend:** chat responsive et réponses de l'assistant sans bulle façon ChatGPT ([9f2fc84](https://github.com/IA-Generative/dig-dig-doc/commit/9f2fc845c3cb8a91caa638d01aee90411de87242)), closes [#88](https://github.com/IA-Generative/dig-dig-doc/issues/88)
* **frontend:** lire la liste paginée des conversations d'un dossier (items) ([486adb7](https://github.com/IA-Generative/dig-dig-doc/commit/486adb7ff2ef2c6d527eef5f2eb9ac4aafb4fb18))
* **frontend:** lire la liste paginée des conversations de la barre latérale (items) ([541315e](https://github.com/IA-Generative/dig-dig-doc/commit/541315e52bf740fbb3df6f2702a2f300a662063d)), closes [#88](https://github.com/IA-Generative/dig-dig-doc/issues/88)
* **frontend:** ouvrir le flux SSE du chat après l'envoi du message pour afficher la réponse ([52006c2](https://github.com/IA-Generative/dig-dig-doc/commit/52006c207c5803c3b78cb954a00fabb4dce68109)), closes [#87](https://github.com/IA-Generative/dig-dig-doc/issues/87)
* **frontend:** remettre le sélecteur de modèle dans l'en-tête du dossier ([d93ba5a](https://github.com/IA-Generative/dig-dig-doc/commit/d93ba5af50bdccbf8a4347bf6286a10fd85f83db))
* **frontend:** remplacer findLast par une boucle dans groupToolEvents ([80b87ee](https://github.com/IA-Generative/dig-dig-doc/commit/80b87ee284d701d42ed0badb0d563c4579876f96))


### Code Refactoring

* **frontend:** retirer l'ajout de documents du chat du dossier ([8fc3b9f](https://github.com/IA-Generative/dig-dig-doc/commit/8fc3b9fcec32f2fd7a96eb3cd21441157ac515b0))
* **frontend:** retirer la section Documents de la page détail du dossier ([023c529](https://github.com/IA-Generative/dig-dig-doc/commit/023c5290c611ab7627cacffc6dc2f59712905dc8))
* **frontend:** un seul composant ModelPicker pour tous les choix de modèle ([c1cecdc](https://github.com/IA-Generative/dig-dig-doc/commit/c1cecdc6eae62b4f96f532e2c8e0464c12a63561))

## [0.7.0-rc](https://github.com/IA-Generative/dig-dig-doc/compare/v0.6.0...v0.7.0-rc) (2026-10-01)


### Features

* **backend:** endpoint de lecture d'une page de document (texte, zones, capture) ([e82ab53](https://github.com/IA-Generative/dig-dig-doc/commit/e82ab53318167838845c7026115906b18b7bc732))
* **backend:** pagination par curseur des messages d'une conversation ([db04026](https://github.com/IA-Generative/dig-dig-doc/commit/db0402600272a7cb0e5d317c6241c7dad13eaf0e)), closes [#88](https://github.com/IA-Generative/dig-dig-doc/issues/88)
* **frontend:** afficher les étapes d'outils dans ChatWindow ([936acc9](https://github.com/IA-Generative/dig-dig-doc/commit/936acc951ce03f6f9e5b77a7f80facf4168714bb))
* **frontend:** charger les messages du chat par pages au défilement vers le haut ([a90abe5](https://github.com/IA-Generative/dig-dig-doc/commit/a90abe5fab857c0d4bc98049a0872572d1d179e7)), closes [#88](https://github.com/IA-Generative/dig-dig-doc/issues/88)
* **frontend:** chat façon ChatGPT, sélecteur de modèle moderne, cartes sans débordement ([88d6b0e](https://github.com/IA-Generative/dig-dig-doc/commit/88d6b0e5c02912c8e354c8753a4f69223b6abedb)), closes [#88](https://github.com/IA-Generative/dig-dig-doc/issues/88)
* **frontend:** ouvrir une source du chat dans une modale avec la page et le passage surligné ([0e8aefe](https://github.com/IA-Generative/dig-dig-doc/commit/0e8aefe4b11ce3dd58bcf03b275005f76252e6c8))
* **frontend:** sources du chat en pastilles compactes, extrait dans la modale ([971d191](https://github.com/IA-Generative/dig-dig-doc/commit/971d191a205bae70b76f8351ae518cfe4f7cf4dd))
* **frontend:** util groupToolEvents et composant ToolStep ([382a986](https://github.com/IA-Generative/dig-dig-doc/commit/382a986e8d68ff358ef89b036330d24f2daca425))


### Bug Fixes

* **frontend:** aide LLM des prompts classification/extraction, modèle et brouillon pris en compte ([54eef98](https://github.com/IA-Generative/dig-dig-doc/commit/54eef980e0f2275f5b9b915ac5425a9bdd02ba30))
* **frontend:** ancrer la liste du ModelPicker directement sous le bouton ([f9749b6](https://github.com/IA-Generative/dig-dig-doc/commit/f9749b6ea77cf58fe67aa280ec41e68231514c75))
* **frontend:** chat responsive et réponses de l'assistant sans bulle façon ChatGPT ([60b677b](https://github.com/IA-Generative/dig-dig-doc/commit/60b677b72c982962294cfedea3e0d4fd2e4379ba)), closes [#88](https://github.com/IA-Generative/dig-dig-doc/issues/88)
* **frontend:** lire la liste paginée des conversations d'un dossier (items) ([7388393](https://github.com/IA-Generative/dig-dig-doc/commit/738839321f414b4ee400148f4c2afbe7e7418e12))
* **frontend:** lire la liste paginée des conversations de la barre latérale (items) ([5986ea4](https://github.com/IA-Generative/dig-dig-doc/commit/5986ea49f2eeaabde74dfc08260c5c3c6b4adbcb)), closes [#88](https://github.com/IA-Generative/dig-dig-doc/issues/88)
* **frontend:** ouvrir le flux SSE du chat après l'envoi du message pour afficher la réponse ([33984f5](https://github.com/IA-Generative/dig-dig-doc/commit/33984f570803a08634c535e66afc779b6b230624)), closes [#87](https://github.com/IA-Generative/dig-dig-doc/issues/87)
* **frontend:** remettre le sélecteur de modèle dans l'en-tête du dossier ([fdbc77e](https://github.com/IA-Generative/dig-dig-doc/commit/fdbc77e102b7858dcd42ba0229d40b0b5a94db48))
* **frontend:** remplacer findLast par une boucle dans groupToolEvents ([ab08611](https://github.com/IA-Generative/dig-dig-doc/commit/ab08611235ea6b53395dfb60404439aa48205c07))


### Code Refactoring

* **frontend:** retirer l'ajout de documents du chat du dossier ([369045f](https://github.com/IA-Generative/dig-dig-doc/commit/369045f00c33b3062191c99780cac9e4964da720))
* **frontend:** retirer la section Documents de la page détail du dossier ([4e20941](https://github.com/IA-Generative/dig-dig-doc/commit/4e2094149463ec4df14abb84340e0f88a933d083))
* **frontend:** un seul composant ModelPicker pour tous les choix de modèle ([25df717](https://github.com/IA-Generative/dig-dig-doc/commit/25df7171781fe3c132e3fd04949275e9385626ab))

## [0.6.0](https://github.com/IA-Generative/dig-dig-doc/compare/v0.5.5...v0.6.0) (2026-09-30)


### Features

* **chart:** composant worker_async_api pour le worker AsyncTaskAPI (désactivé par défaut) ([b913064](https://github.com/IA-Generative/dig-dig-doc/commit/b913064466097c85e90988671541390854173381)), closes [#79](https://github.com/IA-Generative/dig-dig-doc/issues/79)
* **chart:** réglages non secrets du worker async_api en env, identifiants seuls en secret ([aa38cee](https://github.com/IA-Generative/dig-dig-doc/commit/aa38ceea2c32ba35c69f3f5c6275922fac67f4f8)), closes [#79](https://github.com/IA-Generative/dig-dig-doc/issues/79)
* **ephemeral:** conserver le résultat d'un run et supprimer dossier, fichiers et analyse à sa fin ([bfb0afd](https://github.com/IA-Generative/dig-dig-doc/commit/bfb0afda0763d467847073b86c9a772586409a0f)), closes [#76](https://github.com/IA-Generative/dig-dig-doc/issues/76)
* **sdks:** ajout des SDK Python standard (digdigdoc) et éphémère (digdigdoc-ephemeral) ([81049c3](https://github.com/IA-Generative/dig-dig-doc/commit/81049c3339df917805eafc87f16befdf3f05c86a)), closes [#76](https://github.com/IA-Generative/dig-dig-doc/issues/76)
* **sdks:** modèles pydantic stricts en entrée/sortie et test de contrat OpenAPI ([13dd74d](https://github.com/IA-Generative/dig-dig-doc/commit/13dd74da8743d48288a419495cebd99106f4b3fa)), closes [#76](https://github.com/IA-Generative/dig-dig-doc/issues/76)
* **worker:** worker async_api (mic-worker, sans Celery) pour AsyncTaskAPI ([bc28e67](https://github.com/IA-Generative/dig-dig-doc/commit/bc28e6745d0629e60c697f2e874f91e2abd847af)), closes [#79](https://github.com/IA-Generative/dig-dig-doc/issues/79)


### Bug Fixes

* **sdks:** analyze(cleanup=True) tolère l'analyse déjà supprimée par le serveur ([19ac4d4](https://github.com/IA-Generative/dig-dig-doc/commit/19ac4d456dfe6ed5e826d4213a1e98fc5194af7c)), closes [#76](https://github.com/IA-Generative/dig-dig-doc/issues/76)

## [0.5.5](https://github.com/IA-Generative/dig-dig-doc/compare/v0.5.4...v0.5.5) (2026-09-25)


### Bug Fixes

* cluster cnpg ([d8ac367](https://github.com/IA-Generative/dig-dig-doc/commit/d8ac3677041685ca10dfe69247efa7a01a78f82b))

## [0.5.4](https://github.com/IA-Generative/dig-dig-doc/compare/v0.5.3...v0.5.4) (2026-09-25)


### Bug Fixes

* callback url ([56b25f7](https://github.com/IA-Generative/dig-dig-doc/commit/56b25f75fd3d73e266b8bee38123142f7901a8bc))

## [0.5.3](https://github.com/IA-Generative/dig-dig-doc/compare/v0.5.2...v0.5.3) (2026-09-25)


### Bug Fixes

* outofsync ([56ab74c](https://github.com/IA-Generative/dig-dig-doc/commit/56ab74c6e329780be93427d8af59718e1023b626))

## [0.5.2](https://github.com/IA-Generative/dig-dig-doc/compare/v0.5.1...v0.5.2) (2026-09-25)


### Bug Fixes

* service name ([b5dd75a](https://github.com/IA-Generative/dig-dig-doc/commit/b5dd75a8b38d46ac6e0b050a24ad85ef66e0b2a0))

## [0.5.1](https://github.com/IA-Generative/dig-dig-doc/compare/v0.5.0...v0.5.1) (2026-09-25)


### Bug Fixes

* common values to explo ([080dde6](https://github.com/IA-Generative/dig-dig-doc/commit/080dde6cf424af61dbf2e37a42211fb34678fb91))

## [0.5.0](https://github.com/IA-Generative/dig-dig-doc/compare/v0.4.1...v0.5.0) (2026-09-25)


### Features

* « Dossier à ranger » — suggestion automatique d'analyse via les résumés ([#54](https://github.com/IA-Generative/dig-dig-doc/issues/54)) ([388e891](https://github.com/IA-Generative/dig-dig-doc/commit/388e891d32855055f832b71902eab9b5378b12ee))
* **admin:** statistiques plateforme et introspection tâches Celery ([#60](https://github.com/IA-Generative/dig-dig-doc/issues/60)) ([209820f](https://github.com/IA-Generative/dig-dig-doc/commit/209820f68760a3b8a820e9cca593f84406e155fb))
* **backend:** add agent_conversations data model (Phase 1, issue [#50](https://github.com/IA-Generative/dig-dig-doc/issues/50)) ([f8d029f](https://github.com/IA-Generative/dig-dig-doc/commit/f8d029fa04bdadea767bb12da8d99526a23117e2))
* **backend:** add AgentConversationRepository (Phase 2, issue [#50](https://github.com/IA-Generative/dig-dig-doc/issues/50)) ([3b1a505](https://github.com/IA-Generative/dig-dig-doc/commit/3b1a50537deab45958050b949d52f2eafef63622))
* **backend:** add internal API for agent helper tools (Phase 3, issue [#50](https://github.com/IA-Generative/dig-dig-doc/issues/50)) ([b79fdf6](https://github.com/IA-Generative/dig-dig-doc/commit/b79fdf603144e7065c4e0ec5e4b297e8022dc06d))
* **backend:** add MCP helper server (Phase 6, issue [#50](https://github.com/IA-Generative/dig-dig-doc/issues/50)) ([6e1068b](https://github.com/IA-Generative/dig-dig-doc/commit/6e1068b1c83287dd551dd64739fb74b7ce4349f7))
* **backend:** add product REST API for agent conversations (Phase 5, issue [#50](https://github.com/IA-Generative/dig-dig-doc/issues/50)) ([c1ab561](https://github.com/IA-Generative/dig-dig-doc/commit/c1ab56131403f8393bc208b944e1ae3869c09985))
* bouton d'accès aux tâches en cours ([#62](https://github.com/IA-Generative/dig-dig-doc/issues/62)) ([1783433](https://github.com/IA-Generative/dig-dig-doc/commit/1783433886fa758bc9117ea6db88951f3d54ea45))
* **cgu:** cgu versionnées + blocage si non acceptées ([#58](https://github.com/IA-Generative/dig-dig-doc/issues/58)) ([729cad9](https://github.com/IA-Generative/dig-dig-doc/commit/729cad973a6a7a4389f4c9c00eedd072cd60ef87))
* **frontend:** add Marianne logo, DDD tab title, and hover tooltip ([a67181d](https://github.com/IA-Generative/dig-dig-doc/commit/a67181d1a5df85bd6f91fd62d3ec66cefafe892d))
* **frontend:** indicateur pipeline en cours dans la modal helper ([#50](https://github.com/IA-Generative/dig-dig-doc/issues/50)) ([80b8388](https://github.com/IA-Generative/dig-dig-doc/commit/80b8388620fbbcd701282d7ddebee65f022a6811))
* **frontend:** phase 8 — UI de l'agent helper ([#50](https://github.com/IA-Generative/dig-dig-doc/issues/50)) ([f90055f](https://github.com/IA-Generative/dig-dig-doc/commit/f90055f14ae30aa875b0155d94910c99def7d6fc))
* **landing:** modernise la landing page — cas d'usage, footer enrichi, animations ([1677f8b](https://github.com/IA-Generative/dig-dig-doc/commit/1677f8b4e45e10972ef64672fc53843b526fd878)), closes [#59](https://github.com/IA-Generative/dig-dig-doc/issues/59)
* model selector for helper agent + models cache routes ([260c2cc](https://github.com/IA-Generative/dig-dig-doc/commit/260c2cc7985d3583a65245480ea7f4e06fbe5cd5))
* **profile:** page profil avec thème DSFR et statistiques ([#61](https://github.com/IA-Generative/dig-dig-doc/issues/61)) ([337e4c3](https://github.com/IA-Generative/dig-dig-doc/commit/337e4c30718d5f3735d9ebdd05addd33a79fe440))
* résumés automatiques (document + dossier) avec versioning et hash de fichier ([#52](https://github.com/IA-Generative/dig-dig-doc/issues/52)) ([226e54d](https://github.com/IA-Generative/dig-dig-doc/commit/226e54dc3f097f4eaf83a270ae6e405e42445777))
* **tutorials:** bouton d'accès aux tutoriels avec progression ([5ce338e](https://github.com/IA-Generative/dig-dig-doc/commit/5ce338e1b356773f60282414507accf1b4fef011)), closes [#63](https://github.com/IA-Generative/dig-dig-doc/issues/63)
* **worker:** add helper agent LangGraph task (Phase 7, issue [#50](https://github.com/IA-Generative/dig-dig-doc/issues/50)) ([c6d14d4](https://github.com/IA-Generative/dig-dig-doc/commit/c6d14d4a65c083d06709f05ee8836c3f8839ba00))


### Bug Fixes

* assistant response not appearing after 'done' ([a4147aa](https://github.com/IA-Generative/dig-dig-doc/commit/a4147aaf4152fe5d1ea2a6851fa28d11adfa7270))
* **auth:** extraction des rôles Keycloak et mapping snake_case du profil ([76c7689](https://github.com/IA-Generative/dig-dig-doc/commit/76c768938301389f858357d749c9f5b4bdd85808))
* disable parallel tool calls for Scaleway AI compatibility ([9e3afdb](https://github.com/IA-Generative/dig-dig-doc/commit/9e3afdb38a2b7f282e6192f3d729c53d48d32b2b))
* duplicate summary property and document_process test mock ([d0debf0](https://github.com/IA-Generative/dig-dig-doc/commit/d0debf0ee50b151f7110647cc455976d39bf59a5))
* helper agent ([fe9c6bb](https://github.com/IA-Generative/dig-dig-doc/commit/fe9c6bb10775ccd72ba12fdb0f0dd6fd87139d01))
* **lint:** corrige les erreurs ruff backend et worker agent ([81b86a1](https://github.com/IA-Generative/dig-dig-doc/commit/81b86a1d7b4bf512f16ca1557cac6b9a022a260e))
* use Scaleway-available models instead of gpt-4o default ([deb2b26](https://github.com/IA-Generative/dig-dig-doc/commit/deb2b263fe8ffaf8543b94abf11b913dcdb8c986))


### Code Refactoring

* **admin:** séparation en composants par onglet ([97ef239](https://github.com/IA-Generative/dig-dig-doc/commit/97ef2399f3a6858cc93474fee9dc389e8d194e10))
* déplace le bouton Tâches dans le menu utilisateur ([#62](https://github.com/IA-Generative/dig-dig-doc/issues/62)) ([d9ec319](https://github.com/IA-Generative/dig-dig-doc/commit/d9ec319402a2d838a6ac25ff90fe83d973fbf8b8))
* **frontend:** utiliser le logo Marianne officiel DSFR (DsfrLogo) ([f4fec37](https://github.com/IA-Generative/dig-dig-doc/commit/f4fec37c8f559192100415a74a2759c7bbd160ab))

## [0.5.0-rc.3](https://github.com/IA-Generative/dig-dig-doc/compare/v0.5.0-rc.2...v0.5.0-rc.3) (2026-09-25)


### Features

* « Dossier à ranger » — suggestion automatique d'analyse via les résumés ([#54](https://github.com/IA-Generative/dig-dig-doc/issues/54)) ([487ec75](https://github.com/IA-Generative/dig-dig-doc/commit/487ec7541e0e0cfe536c5583532321a75700c4a6))
* **admin:** statistiques plateforme et introspection tâches Celery ([#60](https://github.com/IA-Generative/dig-dig-doc/issues/60)) ([eb66b87](https://github.com/IA-Generative/dig-dig-doc/commit/eb66b87de8b6cc4b69fd334b67a4ffdac899c51a))
* **backend,frontend:** choix du modèle LLM ([fe9a6a1](https://github.com/IA-Generative/dig-dig-doc/commit/fe9a6a1c42ea1eb1ca99d48823e569a9dadbeb38))
* **backend,frontend:** choix du modèle LLM pour conversations et agents ([8b0ebe7](https://github.com/IA-Generative/dig-dig-doc/commit/8b0ebe78aefbdeda4a54ce0c48b85d180b97bc60))
* **backend,frontend:** pagination des listes + système de jetons d'application ([364c499](https://github.com/IA-Generative/dig-dig-doc/commit/364c4992e28b9bef48da30923c6a045260bd5574))
* **backend,worker,frontend:** chat task with streaming + sources, markdown rendering, analyse description ([a1b11d9](https://github.com/IA-Generative/dig-dig-doc/commit/a1b11d90b50289e54977e72aee42f5cd9428b217))
* **backend:** add agent_conversations data model (Phase 1, issue [#50](https://github.com/IA-Generative/dig-dig-doc/issues/50)) ([d8d16a6](https://github.com/IA-Generative/dig-dig-doc/commit/d8d16a6f8529804f362f213a326d9f98f1c2059a))
* **backend:** add AgentConversationRepository (Phase 2, issue [#50](https://github.com/IA-Generative/dig-dig-doc/issues/50)) ([270fa96](https://github.com/IA-Generative/dig-dig-doc/commit/270fa96a971726a8f60aa8c67824c92549011c38))
* **backend:** add Dossier deletion with S3 cleanup ([#21](https://github.com/IA-Generative/dig-dig-doc/issues/21)) ([17f6b2d](https://github.com/IA-Generative/dig-dig-doc/commit/17f6b2d2ca571845fb809b278f4b18050ba8ec74))
* **backend:** add ephemeral analysis endpoints ([#22](https://github.com/IA-Generative/dig-dig-doc/issues/22)) ([9e1c854](https://github.com/IA-Generative/dig-dig-doc/commit/9e1c854469c620a31cf3b79db386d3eb3a8b73ce))
* **backend:** add ephemeral analysis/dossier association tables ([#20](https://github.com/IA-Generative/dig-dig-doc/issues/20)) ([720177e](https://github.com/IA-Generative/dig-dig-doc/commit/720177efa01b91f1d5a77586ad866dddb2f6eb89))
* **backend:** add ephemeral purge task via Celery beat ([#26](https://github.com/IA-Generative/dig-dig-doc/issues/26)) ([8f811f6](https://github.com/IA-Generative/dig-dig-doc/commit/8f811f6cf1a21b0fd5bc412146c98918ce892aa2))
* **backend:** add ephemeral run endpoints ([#23](https://github.com/IA-Generative/dig-dig-doc/issues/23)) ([604984b](https://github.com/IA-Generative/dig-dig-doc/commit/604984b1074d9362449ffc8cca8385eed6c184d8))
* **backend:** add internal API for agent helper tools (Phase 3, issue [#50](https://github.com/IA-Generative/dig-dig-doc/issues/50)) ([214c058](https://github.com/IA-Generative/dig-dig-doc/commit/214c058e2ee38f51895a24157413bd0b1ee5e1aa))
* **backend:** add MCP helper server (Phase 6, issue [#50](https://github.com/IA-Generative/dig-dig-doc/issues/50)) ([8d617e6](https://github.com/IA-Generative/dig-dig-doc/commit/8d617e636487784bf6b6312943524016f918b32a))
* **backend:** add MCP server over the ephemeral API ([#29](https://github.com/IA-Generative/dig-dig-doc/issues/29)) ([bc38e80](https://github.com/IA-Generative/dig-dig-doc/commit/bc38e803296500748399f99ee834489a9b587642))
* **backend:** add product REST API for agent conversations (Phase 5, issue [#50](https://github.com/IA-Generative/dig-dig-doc/issues/50)) ([5a56138](https://github.com/IA-Generative/dig-dig-doc/commit/5a56138d8e21660c04a44a0bb77acecb5f7cd8e9))
* **backend:** add stop and delete endpoints for ephemeral runs ([#24](https://github.com/IA-Generative/dig-dig-doc/issues/24)) ([acf4030](https://github.com/IA-Generative/dig-dig-doc/commit/acf403056433a3d605a89cb67eb9f79bccb9e5c2))
* **backend:** authentification Keycloak du BFF, comme Muffin ([bc48367](https://github.com/IA-Generative/dig-dig-doc/commit/bc483678aa54967bc415fdc72a47cbd2237a52b9))
* **backend:** compute and set the ephemeral TTL on run completion ([#25](https://github.com/IA-Generative/dig-dig-doc/issues/25)) ([2753f5f](https://github.com/IA-Generative/dig-dig-doc/commit/2753f5fe5fd4a5a275d669da357ff8428c802c23))
* **backend:** health check étendu à postgres et s3, sortie pydantic typée ([603bde0](https://github.com/IA-Generative/dig-dig-doc/commit/603bde0337c054cf1c2d48ef170d28516dacbe40))
* **backend:** logs d'exécution, prédictions par page, partage d'analyse, SSE, CI GitLab ([f338578](https://github.com/IA-Generative/dig-dig-doc/commit/f3385782f18871607496844b786002a3311b12c5))
* **backend:** modèle de données et endpoints analyses/dossiers ([b656d48](https://github.com/IA-Generative/dig-dig-doc/commit/b656d48520e359ecfefe5c29e27adc035a7da72e))
* **backend:** prédictions et sources de message comme ensembles de pages/bbox ([f05b445](https://github.com/IA-Generative/dig-dig-doc/commit/f05b445ff564810afd716be50f60f880806b30fc))
* bouton d'accès aux tâches en cours ([#62](https://github.com/IA-Generative/dig-dig-doc/issues/62)) ([d002b9e](https://github.com/IA-Generative/dig-dig-doc/commit/d002b9e09c8148c3cd658f1b230ddf8c1b9eb445))
* **cgu:** cgu versionnées + blocage si non acceptées ([#58](https://github.com/IA-Generative/dig-dig-doc/issues/58)) ([6438d1a](https://github.com/IA-Generative/dig-dig-doc/commit/6438d1af6828596d912cfed1c1af0015bb6fc815))
* connecte le frontend au backend, ajoute conversations et métadonnées de document ([687c0b1](https://github.com/IA-Generative/dig-dig-doc/commit/687c0b157e0fec64dd71fcdc3be754ee166ae198))
* extraction de texte du worker, écran d'accueil DSFR, conversations en sidebar ([5a39556](https://github.com/IA-Generative/dig-dig-doc/commit/5a3955618c5a1ce39f361869224518fe6e1398d5))
* **frontend:** add Marianne logo, DDD tab title, and hover tooltip ([e37776a](https://github.com/IA-Generative/dig-dig-doc/commit/e37776a039f370f32ca75856d8539eaf677d2caf))
* **frontend:** bandeau avec profil connexion/déconnexion et sidebar collapsable ([a686991](https://github.com/IA-Generative/dig-dig-doc/commit/a6869917ff8ebc13ecdc8d44fe16a56bd37c4c74))
* **frontend:** définition directe des outils (tools) d'un agent ([3c77f07](https://github.com/IA-Generative/dig-dig-doc/commit/3c77f07d5ae72a21610bbc88a923e5c15998c5e6))
* **frontend:** indicateur pipeline en cours dans la modal helper ([#50](https://github.com/IA-Generative/dig-dig-doc/issues/50)) ([1d269a1](https://github.com/IA-Generative/dig-dig-doc/commit/1d269a108e21f2740ae0aea3c917d7da7fe94682))
* **frontend:** modernise l'aide LLM et ajoute pagination + aide par élément ([01e9f78](https://github.com/IA-Generative/dig-dig-doc/commit/01e9f7828b68bce09e789b82afea7462d05a645c))
* **frontend:** onglets pour les trois sections d'une analyse ([9c50b33](https://github.com/IA-Generative/dig-dig-doc/commit/9c50b33157390a1d0a44eda16efc59f7f73eb40c))
* **frontend:** page Analyses (liste, recherche, pagination) et gestion d'une analyse ([e51ef82](https://github.com/IA-Generative/dig-dig-doc/commit/e51ef82ea1f6b07ab31be092578d4ee6e484cd29))
* **frontend:** page de résultat d'un dossier, sortie activable par agent ([5ba6310](https://github.com/IA-Generative/dig-dig-doc/commit/5ba63108c26d0ff85ea67c014ee4193340b1d662))
* **frontend:** page dossier façon ChatGPT, versionne tools et output ([ac3b24e](https://github.com/IA-Generative/dig-dig-doc/commit/ac3b24e23306de6076d767194e99ff1a604210be))
* **frontend:** page Dossiers (liste, exécution, documents) ([dcc0f7a](https://github.com/IA-Generative/dig-dig-doc/commit/dcc0f7aa09240644bd3c3fc000281386ddbd0950))
* **frontend:** pagination du tableau des dossiers ([eeed952](https://github.com/IA-Generative/dig-dig-doc/commit/eeed952a226795913af1aa628dcb189aafbbbd8b))
* **frontend:** phase 8 — UI de l'agent helper ([#50](https://github.com/IA-Generative/dig-dig-doc/issues/50)) ([966c92c](https://github.com/IA-Generative/dig-dig-doc/commit/966c92cd465990b443ca896fb062384aebc7238e))
* **frontend:** remet Dossiers avec le même style que Analyses ([372a6da](https://github.com/IA-Generative/dig-dig-doc/commit/372a6da3e382c5d70d2801a4b995849ecce62bd5))
* **frontend:** résultats du dossier en carrousel de cartes cliquables ([38a9e55](https://github.com/IA-Generative/dig-dig-doc/commit/38a9e5503992757b794eb30c9615f81f1b79c6a5))
* **frontend:** résultats du dossier visibles directement, jauge de confiance ([55e7ca0](https://github.com/IA-Generative/dig-dig-doc/commit/55e7ca0cd03a5e306f4aee6dadfc6f8db9218439))
* **frontend:** retire Tableau de bord/Dossiers, connexion en bas de sidebar ([13b531d](https://github.com/IA-Generative/dig-dig-doc/commit/13b531d49359e218f4fdebd66f227122782fce0b))
* **frontend:** socle DSFR avec sidebar (Vue + vue-dsfr) ([fa5cad9](https://github.com/IA-Generative/dig-dig-doc/commit/fa5cad92c53bda8cb32efea4785609727f5cdb80))
* **frontend:** versionning des labels et des entités, comme le prompt ([512f9b0](https://github.com/IA-Generative/dig-dig-doc/commit/512f9b0be6013b6a635745175b8d58b7fbeeda1c))
* **helm:** add Helm chart with redis/postgres deps and migration job ([f2b0044](https://github.com/IA-Generative/dig-dig-doc/commit/f2b00446b6d3895ba7b199d3b06d1fda5f77362d))
* **landing:** modernise la landing page — cas d'usage, footer enrichi, animations ([8fe444d](https://github.com/IA-Generative/dig-dig-doc/commit/8fe444dd611aa0f5696305a3120b92eefd48d48e)), closes [#59](https://github.com/IA-Generative/dig-dig-doc/issues/59)
* model selector for helper agent + models cache routes ([c89154b](https://github.com/IA-Generative/dig-dig-doc/commit/c89154bbe99de4fe4443172e293f940d9e0cd753))
* page d'accueil ([fcedcc2](https://github.com/IA-Generative/dig-dig-doc/commit/fcedcc277a8ee3f7330e9af88873ca6b63373402))
* **profile:** page profil avec thème DSFR et statistiques ([#61](https://github.com/IA-Generative/dig-dig-doc/issues/61)) ([a6c6c57](https://github.com/IA-Generative/dig-dig-doc/commit/a6c6c57e58b788cd2fd7a2be71526fa66ce93a5a))
* **report:** add reporting ([a5e8241](https://github.com/IA-Generative/dig-dig-doc/commit/a5e82412d96b52413379335f65087e431e07727c))
* résumés automatiques (document + dossier) avec versioning et hash de fichier ([#52](https://github.com/IA-Generative/dig-dig-doc/issues/52)) ([39aac64](https://github.com/IA-Generative/dig-dig-doc/commit/39aac645e2d071aecdd6c7abce75cedca13b7119))
* **tutorials:** bouton d'accès aux tutoriels avec progression ([0ad52d3](https://github.com/IA-Generative/dig-dig-doc/commit/0ad52d34c4f017952d01549871937d9e67ff90b7)), closes [#63](https://github.com/IA-Generative/dig-dig-doc/issues/63)
* **worker,backend:** classification & entity extraction tasks ([3f3e7f6](https://github.com/IA-Generative/dig-dig-doc/commit/3f3e7f684eb3eb05b820e13affa688f7714ff409))
* **worker,backend:** extraction de texte (issue [#4](https://github.com/IA-Generative/dig-dig-doc/issues/4)) + captures de page relayées par le backend ([6d7d564](https://github.com/IA-Generative/dig-dig-doc/commit/6d7d564b4a69db8f884b8edc81f801d9d6618237))
* **worker:** add helper agent LangGraph task (Phase 7, issue [#50](https://github.com/IA-Generative/dig-dig-doc/issues/50)) ([1625ffa](https://github.com/IA-Generative/dig-dig-doc/commit/1625ffa3cc0a5dbdefffac532d3984af0692f6ea))
* **worker:** client HTTP authentifié par jeton vers le BFF ([7a792ff](https://github.com/IA-Generative/dig-dig-doc/commit/7a792ff38f30d88bc3b4e09b99a1537840b4d938))
* **worker:** extrait aussi les bbox des blocs de mise en page ([64f753b](https://github.com/IA-Generative/dig-dig-doc/commit/64f753b2a5e28b4433e5bbadb9b13c0190da40c4))


### Bug Fixes

* assistant response not appearing after 'done' ([bd6102f](https://github.com/IA-Generative/dig-dig-doc/commit/bd6102f698e639c5bddf532ae261822a70fc4286))
* **auth:** extraction des rôles Keycloak et mapping snake_case du profil ([ce668db](https://github.com/IA-Generative/dig-dig-doc/commit/ce668db5417a82a08255ab7b55ef2d314a79723f))
* **backend:** bounding_boxes devient sa propre table, rattachée à une page ([f561bca](https://github.com/IA-Generative/dig-dig-doc/commit/f561bcae098f27c4c0e70e7cb4be71b376e5cda4))
* **backend:** make Keycloak auth respect dependency_overrides in ephemeral routes ([#27](https://github.com/IA-Generative/dig-dig-doc/issues/27)) ([cb81ac9](https://github.com/IA-Generative/dig-dig-doc/commit/cb81ac995fe73b9d3879a843735ff666143c2a49))
* **ci:** reformat backend/worker to match ruff config, allowlist Helm test fixture in gitleaks ([78ad8d1](https://github.com/IA-Generative/dig-dig-doc/commit/78ad8d192247df8bf96999e1d9d8cf8045d4f314))
* disable parallel tool calls for Scaleway AI compatibility ([637b87c](https://github.com/IA-Generative/dig-dig-doc/commit/637b87c1ddc78e94246434a433fc6f1980a4418a))
* duplicate summary property and document_process test mock ([85542ad](https://github.com/IA-Generative/dig-dig-doc/commit/85542ad3d3b6ddf2ba574b7fbe6aa92510562373))
* **frontend:** copie .dsfr.yml avant l'install pnpm dans le Dockerfile ([1d56867](https://github.com/IA-Generative/dig-dig-doc/commit/1d568675327585ab942371afff21fd29d16d9976))
* **frontend:** réserve les outils (tools) aux vrais agents ([ae8f20a](https://github.com/IA-Generative/dig-dig-doc/commit/ae8f20aedec2838fa80af34bead9b90e4c8e8218))
* **helm:** sanitize underscores out of Kubernetes object/container names ([96f2b4b](https://github.com/IA-Generative/dig-dig-doc/commit/96f2b4ba2336f93ec046f52c857b65f7279b38e2))
* helper agent ([8af5359](https://github.com/IA-Generative/dig-dig-doc/commit/8af535903dcd8857c2d25eeea84f9e42d10977b1))
* **lint:** corrige les erreurs ruff backend et worker agent ([f95df8b](https://github.com/IA-Generative/dig-dig-doc/commit/f95df8b1b9385532a3c8012c93e6850e4ccb89f4))
* remove duplicate migration file with same revision ID ([e04c5eb](https://github.com/IA-Generative/dig-dig-doc/commit/e04c5ebb4e853aa8130ab4f00b77ffc440858c55))
* unittest ([2c6a549](https://github.com/IA-Generative/dig-dig-doc/commit/2c6a54955a4f272f55168311b52427aec31e99fd))
* use Scaleway-available models instead of gpt-4o default ([085d3d8](https://github.com/IA-Generative/dig-dig-doc/commit/085d3d817436018b1f0b572887fb044230b9f1b0))


### Code Refactoring

* **admin:** séparation en composants par onglet ([04472c8](https://github.com/IA-Generative/dig-dig-doc/commit/04472c833a4c4ff1c3181c049cd057241855088b))
* déplace le bouton Tâches dans le menu utilisateur ([#62](https://github.com/IA-Generative/dig-dig-doc/issues/62)) ([634300e](https://github.com/IA-Generative/dig-dig-doc/commit/634300ed58c1f7012b37ff6be6bbfc710c42fc00))
* **frontend:** découpe les composants d'analyse, ajoute labels et entités ([b8ede37](https://github.com/IA-Generative/dig-dig-doc/commit/b8ede3774a0cb2b63ab22c260aafd8766731c3ec))
* **frontend:** la classification et l'extraction ne sont plus des agents ([a464c16](https://github.com/IA-Generative/dig-dig-doc/commit/a464c167c15166fcf5e4afa9fb6f719c9f45eb37))
* **frontend:** utiliser le logo Marianne officiel DSFR (DsfrLogo) ([61cab5d](https://github.com/IA-Generative/dig-dig-doc/commit/61cab5d70c49bc0e76333537f17dc17a8d66d02d))

## [0.5.0-rc.2](https://github.com/IA-Generative/dig-dig-doc/compare/v0.5.0-rc.1...v0.5.0-rc.2) (2026-09-25)


### Features

* **admin:** statistiques plateforme et introspection tâches Celery ([#60](https://github.com/IA-Generative/dig-dig-doc/issues/60)) ([21560bd](https://github.com/IA-Generative/dig-dig-doc/commit/21560bd579d2619d838edbaedfe51106eec5c970))
* bouton d'accès aux tâches en cours ([#62](https://github.com/IA-Generative/dig-dig-doc/issues/62)) ([16bb3e9](https://github.com/IA-Generative/dig-dig-doc/commit/16bb3e9d5b55a7a49988bc788542b972585788f6))
* **cgu:** CGU versionnées + blocage si non acceptées ([#58](https://github.com/IA-Generative/dig-dig-doc/issues/58)) ([e257653](https://github.com/IA-Generative/dig-dig-doc/commit/e257653f91d79844592ff9c64df08de37ce40652))
* **landing:** modernise la landing page — cas d'usage, footer enrichi, animations ([8fe444d](https://github.com/IA-Generative/dig-dig-doc/commit/8fe444dd611aa0f5696305a3120b92eefd48d48e)), closes [#59](https://github.com/IA-Generative/dig-dig-doc/issues/59)
* **profile:** page profil avec thème DSFR et statistiques ([#61](https://github.com/IA-Generative/dig-dig-doc/issues/61)) ([eb4a3b8](https://github.com/IA-Generative/dig-dig-doc/commit/eb4a3b82bcf7db66ced4b984d593e282c1d3fa32))
* **tutorials:** bouton d'accès aux tutoriels avec progression ([0ad52d3](https://github.com/IA-Generative/dig-dig-doc/commit/0ad52d34c4f017952d01549871937d9e67ff90b7)), closes [#63](https://github.com/IA-Generative/dig-dig-doc/issues/63)


### Bug Fixes

* **auth:** extraction des rôles Keycloak et mapping snake_case du profil ([fd4138d](https://github.com/IA-Generative/dig-dig-doc/commit/fd4138df3a97366fce5d44b7d6a8fbc02bae8ed0))


### Code Refactoring

* **admin:** séparation en composants par onglet ([fa8155a](https://github.com/IA-Generative/dig-dig-doc/commit/fa8155a1dc3871ad06b0ceb8744c7c7f346e3eec))
* déplace le bouton Tâches dans le menu utilisateur ([#62](https://github.com/IA-Generative/dig-dig-doc/issues/62)) ([a15bc41](https://github.com/IA-Generative/dig-dig-doc/commit/a15bc4129d46c0ed1eda5d08b371805a71beba69))
* **frontend:** utiliser le logo Marianne officiel DSFR (DsfrLogo) ([b2bb232](https://github.com/IA-Generative/dig-dig-doc/commit/b2bb2320b0ca9d9f28ec328fc566157f42465cd2))

## [0.5.0-rc.1](https://github.com/IA-Generative/dig-dig-doc/compare/v0.5.0-rc...v0.5.0-rc.1) (2026-09-25)


### Features

* « Dossier à ranger » — suggestion automatique d'analyse via les résumés ([#54](https://github.com/IA-Generative/dig-dig-doc/issues/54)) ([487ec75](https://github.com/IA-Generative/dig-dig-doc/commit/487ec7541e0e0cfe536c5583532321a75700c4a6))
* **frontend:** add Marianne logo, DDD tab title, and hover tooltip ([e37776a](https://github.com/IA-Generative/dig-dig-doc/commit/e37776a039f370f32ca75856d8539eaf677d2caf))
* model selector for helper agent + models cache routes ([c89154b](https://github.com/IA-Generative/dig-dig-doc/commit/c89154bbe99de4fe4443172e293f940d9e0cd753))


### Bug Fixes

* assistant response not appearing after 'done' ([bd6102f](https://github.com/IA-Generative/dig-dig-doc/commit/bd6102f698e639c5bddf532ae261822a70fc4286))
* disable parallel tool calls for Scaleway AI compatibility ([637b87c](https://github.com/IA-Generative/dig-dig-doc/commit/637b87c1ddc78e94246434a433fc6f1980a4418a))
* helper agent ([8af5359](https://github.com/IA-Generative/dig-dig-doc/commit/8af535903dcd8857c2d25eeea84f9e42d10977b1))
* use Scaleway-available models instead of gpt-4o default ([085d3d8](https://github.com/IA-Generative/dig-dig-doc/commit/085d3d817436018b1f0b572887fb044230b9f1b0))

## [0.5.0-rc](https://github.com/IA-Generative/dig-dig-doc/compare/v0.4.1...v0.5.0-rc) (2026-09-25)


### Features

* **backend:** add agent_conversations data model (Phase 1, issue [#50](https://github.com/IA-Generative/dig-dig-doc/issues/50)) ([d8d16a6](https://github.com/IA-Generative/dig-dig-doc/commit/d8d16a6f8529804f362f213a326d9f98f1c2059a))
* **backend:** add AgentConversationRepository (Phase 2, issue [#50](https://github.com/IA-Generative/dig-dig-doc/issues/50)) ([270fa96](https://github.com/IA-Generative/dig-dig-doc/commit/270fa96a971726a8f60aa8c67824c92549011c38))
* **backend:** add internal API for agent helper tools (Phase 3, issue [#50](https://github.com/IA-Generative/dig-dig-doc/issues/50)) ([214c058](https://github.com/IA-Generative/dig-dig-doc/commit/214c058e2ee38f51895a24157413bd0b1ee5e1aa))
* **backend:** add MCP helper server (Phase 6, issue [#50](https://github.com/IA-Generative/dig-dig-doc/issues/50)) ([8d617e6](https://github.com/IA-Generative/dig-dig-doc/commit/8d617e636487784bf6b6312943524016f918b32a))
* **backend:** add product REST API for agent conversations (Phase 5, issue [#50](https://github.com/IA-Generative/dig-dig-doc/issues/50)) ([5a56138](https://github.com/IA-Generative/dig-dig-doc/commit/5a56138d8e21660c04a44a0bb77acecb5f7cd8e9))
* **frontend:** indicateur pipeline en cours dans la modal helper ([#50](https://github.com/IA-Generative/dig-dig-doc/issues/50)) ([1d269a1](https://github.com/IA-Generative/dig-dig-doc/commit/1d269a108e21f2740ae0aea3c917d7da7fe94682))
* **frontend:** phase 8 — UI de l'agent helper ([#50](https://github.com/IA-Generative/dig-dig-doc/issues/50)) ([966c92c](https://github.com/IA-Generative/dig-dig-doc/commit/966c92cd465990b443ca896fb062384aebc7238e))
* résumés automatiques (document + dossier) avec versioning et hash de fichier ([#52](https://github.com/IA-Generative/dig-dig-doc/issues/52)) ([39aac64](https://github.com/IA-Generative/dig-dig-doc/commit/39aac645e2d071aecdd6c7abce75cedca13b7119))
* **worker:** add helper agent LangGraph task (Phase 7, issue [#50](https://github.com/IA-Generative/dig-dig-doc/issues/50)) ([1625ffa](https://github.com/IA-Generative/dig-dig-doc/commit/1625ffa3cc0a5dbdefffac532d3984af0692f6ea))


### Bug Fixes

* duplicate summary property and document_process test mock ([85542ad](https://github.com/IA-Generative/dig-dig-doc/commit/85542ad3d3b6ddf2ba574b7fbe6aa92510562373))

## [0.4.1](https://github.com/IA-Generative/dig-dig-doc/compare/v0.4.0...v0.4.1) (2026-09-25)


### Bug Fixes

* **helm:** sanitize underscores out of Kubernetes object/container names ([96f2b4b](https://github.com/IA-Generative/dig-dig-doc/commit/96f2b4ba2336f93ec046f52c857b65f7279b38e2))

## [0.4.1-rc](https://github.com/IA-Generative/dig-dig-doc/compare/v0.4.0...v0.4.1-rc) (2026-09-25)


### Bug Fixes

* **helm:** sanitize underscores out of Kubernetes object/container names ([4eb5fd6](https://github.com/IA-Generative/dig-dig-doc/commit/4eb5fd60a6f2eea5b7cfacff1ad6c8b438dc3b1b))

## [0.4.0](https://github.com/IA-Generative/dig-dig-doc/compare/v0.3.0...v0.4.0) (2026-09-24)


### Features

* **backend:** add Dossier deletion with S3 cleanup ([#21](https://github.com/IA-Generative/dig-dig-doc/issues/21)) ([17f6b2d](https://github.com/IA-Generative/dig-dig-doc/commit/17f6b2d2ca571845fb809b278f4b18050ba8ec74))
* **backend:** add ephemeral analysis endpoints ([#22](https://github.com/IA-Generative/dig-dig-doc/issues/22)) ([9e1c854](https://github.com/IA-Generative/dig-dig-doc/commit/9e1c854469c620a31cf3b79db386d3eb3a8b73ce))
* **backend:** add ephemeral analysis/dossier association tables ([#20](https://github.com/IA-Generative/dig-dig-doc/issues/20)) ([720177e](https://github.com/IA-Generative/dig-dig-doc/commit/720177efa01b91f1d5a77586ad866dddb2f6eb89))
* **backend:** add ephemeral purge task via Celery beat ([#26](https://github.com/IA-Generative/dig-dig-doc/issues/26)) ([8f811f6](https://github.com/IA-Generative/dig-dig-doc/commit/8f811f6cf1a21b0fd5bc412146c98918ce892aa2))
* **backend:** add ephemeral run endpoints ([#23](https://github.com/IA-Generative/dig-dig-doc/issues/23)) ([604984b](https://github.com/IA-Generative/dig-dig-doc/commit/604984b1074d9362449ffc8cca8385eed6c184d8))
* **backend:** add MCP server over the ephemeral API ([#29](https://github.com/IA-Generative/dig-dig-doc/issues/29)) ([bc38e80](https://github.com/IA-Generative/dig-dig-doc/commit/bc38e803296500748399f99ee834489a9b587642))
* **backend:** add stop and delete endpoints for ephemeral runs ([#24](https://github.com/IA-Generative/dig-dig-doc/issues/24)) ([acf4030](https://github.com/IA-Generative/dig-dig-doc/commit/acf403056433a3d605a89cb67eb9f79bccb9e5c2))
* **backend:** compute and set the ephemeral TTL on run completion ([#25](https://github.com/IA-Generative/dig-dig-doc/issues/25)) ([2753f5f](https://github.com/IA-Generative/dig-dig-doc/commit/2753f5fe5fd4a5a275d669da357ff8428c802c23))


### Bug Fixes

* **backend:** make Keycloak auth respect dependency_overrides in ephemeral routes ([#27](https://github.com/IA-Generative/dig-dig-doc/issues/27)) ([cb81ac9](https://github.com/IA-Generative/dig-dig-doc/commit/cb81ac995fe73b9d3879a843735ff666143c2a49))
* **ci:** reformat backend/worker to match ruff config, allowlist Helm test fixture in gitleaks ([78ad8d1](https://github.com/IA-Generative/dig-dig-doc/commit/78ad8d192247df8bf96999e1d9d8cf8045d4f314))

## [0.4.0-rc.1](https://github.com/IA-Generative/dig-dig-doc/compare/v0.4.0-rc...v0.4.0-rc.1) (2026-09-24)


### Features

* **backend:** add Dossier deletion with S3 cleanup ([#21](https://github.com/IA-Generative/dig-dig-doc/issues/21)) ([69f47a1](https://github.com/IA-Generative/dig-dig-doc/commit/69f47a17b3f80e52c59550e5d9909e100cbf266e))
* **backend:** add ephemeral analysis endpoints ([#22](https://github.com/IA-Generative/dig-dig-doc/issues/22)) ([ff165a0](https://github.com/IA-Generative/dig-dig-doc/commit/ff165a09ee960bd2ced248b281b10e4a493a94f6))
* **backend:** add ephemeral purge task via Celery beat ([#26](https://github.com/IA-Generative/dig-dig-doc/issues/26)) ([1e82b60](https://github.com/IA-Generative/dig-dig-doc/commit/1e82b60387f817389a9291028208b630c9f81b9f))
* **backend:** add ephemeral run endpoints ([#23](https://github.com/IA-Generative/dig-dig-doc/issues/23)) ([5663273](https://github.com/IA-Generative/dig-dig-doc/commit/5663273c2482bbe8f6d10d3bba47a4521e48f99e))
* **backend:** add MCP server over the ephemeral API ([#29](https://github.com/IA-Generative/dig-dig-doc/issues/29)) ([21dffba](https://github.com/IA-Generative/dig-dig-doc/commit/21dffba03289c07ece78891493834a40236c62ef))
* **backend:** add stop and delete endpoints for ephemeral runs ([#24](https://github.com/IA-Generative/dig-dig-doc/issues/24)) ([d8a8ff0](https://github.com/IA-Generative/dig-dig-doc/commit/d8a8ff0348feff834f04195d17fa097fa4652062))
* **backend:** compute and set the ephemeral TTL on run completion ([#25](https://github.com/IA-Generative/dig-dig-doc/issues/25)) ([dbb4817](https://github.com/IA-Generative/dig-dig-doc/commit/dbb4817fd20fe1808b7eff674170a2d8c9165406))


### Bug Fixes

* **backend:** make Keycloak auth respect dependency_overrides in ephemeral routes ([#27](https://github.com/IA-Generative/dig-dig-doc/issues/27)) ([a423d46](https://github.com/IA-Generative/dig-dig-doc/commit/a423d46d974e0e7d90995c8ef81389dd0d6cd5bf))
* **ci:** reformat backend/worker to match ruff config, allowlist Helm test fixture in gitleaks ([b1fe492](https://github.com/IA-Generative/dig-dig-doc/commit/b1fe4922b998696c67607e83888a9a7decbea156))

## [0.4.0-rc](https://github.com/IA-Generative/dig-dig-doc/compare/v0.3.0...v0.4.0-rc) (2026-09-24)


### Features

* **backend:** add ephemeral analysis/dossier association tables ([#20](https://github.com/IA-Generative/dig-dig-doc/issues/20)) ([229e1c4](https://github.com/IA-Generative/dig-dig-doc/commit/229e1c4972783a8a86106a9f466b5a406e7b5b19))

## [0.3.0](https://github.com/IA-Generative/dig-dig-doc/compare/v0.2.0...v0.3.0) (2026-09-23)


### Features

* **backend,frontend:** choix du modèle LLM ([fe9a6a1](https://github.com/IA-Generative/dig-dig-doc/commit/fe9a6a1c42ea1eb1ca99d48823e569a9dadbeb38))
* **backend,frontend:** choix du modèle LLM pour conversations et agents ([8b0ebe7](https://github.com/IA-Generative/dig-dig-doc/commit/8b0ebe78aefbdeda4a54ce0c48b85d180b97bc60))
* **backend,frontend:** pagination des listes + système de jetons d'application ([364c499](https://github.com/IA-Generative/dig-dig-doc/commit/364c4992e28b9bef48da30923c6a045260bd5574))
* **backend,worker,frontend:** chat task with streaming + sources, markdown rendering, analyse description ([a1b11d9](https://github.com/IA-Generative/dig-dig-doc/commit/a1b11d90b50289e54977e72aee42f5cd9428b217))
* **backend:** authentification Keycloak du BFF, comme Muffin ([bc48367](https://github.com/IA-Generative/dig-dig-doc/commit/bc483678aa54967bc415fdc72a47cbd2237a52b9))
* **backend:** health check étendu à postgres et s3, sortie pydantic typée ([603bde0](https://github.com/IA-Generative/dig-dig-doc/commit/603bde0337c054cf1c2d48ef170d28516dacbe40))
* **backend:** logs d'exécution, prédictions par page, partage d'analyse, SSE, CI GitLab ([f338578](https://github.com/IA-Generative/dig-dig-doc/commit/f3385782f18871607496844b786002a3311b12c5))
* **backend:** modèle de données et endpoints analyses/dossiers ([b656d48](https://github.com/IA-Generative/dig-dig-doc/commit/b656d48520e359ecfefe5c29e27adc035a7da72e))
* **backend:** prédictions et sources de message comme ensembles de pages/bbox ([f05b445](https://github.com/IA-Generative/dig-dig-doc/commit/f05b445ff564810afd716be50f60f880806b30fc))
* connecte le frontend au backend, ajoute conversations et métadonnées de document ([687c0b1](https://github.com/IA-Generative/dig-dig-doc/commit/687c0b157e0fec64dd71fcdc3be754ee166ae198))
* extraction de texte du worker, écran d'accueil DSFR, conversations en sidebar ([5a39556](https://github.com/IA-Generative/dig-dig-doc/commit/5a3955618c5a1ce39f361869224518fe6e1398d5))
* **helm:** add Helm chart with redis/postgres deps and migration job ([f2b0044](https://github.com/IA-Generative/dig-dig-doc/commit/f2b00446b6d3895ba7b199d3b06d1fda5f77362d))
* page d'accueil ([fcedcc2](https://github.com/IA-Generative/dig-dig-doc/commit/fcedcc277a8ee3f7330e9af88873ca6b63373402))
* **report:** add reporting ([a5e8241](https://github.com/IA-Generative/dig-dig-doc/commit/a5e82412d96b52413379335f65087e431e07727c))
* **worker,backend:** classification & entity extraction tasks ([3f3e7f6](https://github.com/IA-Generative/dig-dig-doc/commit/3f3e7f684eb3eb05b820e13affa688f7714ff409))
* **worker,backend:** extraction de texte (issue [#4](https://github.com/IA-Generative/dig-dig-doc/issues/4)) + captures de page relayées par le backend ([6d7d564](https://github.com/IA-Generative/dig-dig-doc/commit/6d7d564b4a69db8f884b8edc81f801d9d6618237))
* **worker:** client HTTP authentifié par jeton vers le BFF ([7a792ff](https://github.com/IA-Generative/dig-dig-doc/commit/7a792ff38f30d88bc3b4e09b99a1537840b4d938))
* **worker:** extrait aussi les bbox des blocs de mise en page ([64f753b](https://github.com/IA-Generative/dig-dig-doc/commit/64f753b2a5e28b4433e5bbadb9b13c0190da40c4))


### Bug Fixes

* **backend:** bounding_boxes devient sa propre table, rattachée à une page ([f561bca](https://github.com/IA-Generative/dig-dig-doc/commit/f561bcae098f27c4c0e70e7cb4be71b376e5cda4))
* remove duplicate migration file with same revision ID ([e04c5eb](https://github.com/IA-Generative/dig-dig-doc/commit/e04c5ebb4e853aa8130ab4f00b77ffc440858c55))
* unittest ([2c6a549](https://github.com/IA-Generative/dig-dig-doc/commit/2c6a54955a4f272f55168311b52427aec31e99fd))

## [0.3.0-rc.3](https://github.com/IA-Generative/dig-dig-doc/compare/v0.3.0-rc.2...v0.3.0-rc.3) (2026-09-23)


### Features

* **helm:** add Helm chart with redis/postgres deps and migration job ([5e3ca80](https://github.com/IA-Generative/dig-dig-doc/commit/5e3ca800274726e44f1d75b21806e795745da701))
* page d'accueil ([ba872f8](https://github.com/IA-Generative/dig-dig-doc/commit/ba872f846f26c829dd1f37134e80f4c023aa34e6))


### Bug Fixes

* remove duplicate migration file with same revision ID ([7eb72e8](https://github.com/IA-Generative/dig-dig-doc/commit/7eb72e81bbbb46ab79d374da3545a80d0d674747))

## [0.3.0-rc.2](https://github.com/IA-Generative/dig-dig-doc/compare/v0.3.0-rc.1...v0.3.0-rc.2) (2026-09-23)


### Features

* **backend,worker,frontend:** chat task with streaming + sources, markdown rendering, analyse description ([49fd177](https://github.com/IA-Generative/dig-dig-doc/commit/49fd17747e71900304a64a5b88742e23bfd260f2))
* **worker,backend:** classification & entity extraction tasks ([c1602b5](https://github.com/IA-Generative/dig-dig-doc/commit/c1602b55020fe744fa30f48d09f66cf457bb50c8))

## [0.3.0-rc.1](https://github.com/IA-Generative/dig-dig-doc/compare/v0.3.0-rc...v0.3.0-rc.1) (2026-09-23)


### Features

* **backend,frontend:** choix du modèle LLM ([613cb7b](https://github.com/IA-Generative/dig-dig-doc/commit/613cb7b7a57547a7f59c44183cfd35482a81d890))
* **backend,frontend:** choix du modèle LLM pour conversations et agents ([37bad13](https://github.com/IA-Generative/dig-dig-doc/commit/37bad13a103c3655421f43c41d7f32c87b1dd903))
* **backend,frontend:** pagination des listes + système de jetons d'application ([7923b08](https://github.com/IA-Generative/dig-dig-doc/commit/7923b0870b0c3736772306ef94a98755410d1d46))
* **backend:** health check étendu à postgres et s3, sortie pydantic typée ([c42cf64](https://github.com/IA-Generative/dig-dig-doc/commit/c42cf645347b67de45444f6bf064795e5fbafb6d))
* **backend:** logs d'exécution, prédictions par page, partage d'analyse, SSE, CI GitLab ([03cd7d9](https://github.com/IA-Generative/dig-dig-doc/commit/03cd7d9dfe3bf1d590f3451bb1e59140315ecc9f))
* **backend:** modèle de données et endpoints analyses/dossiers ([479c4d1](https://github.com/IA-Generative/dig-dig-doc/commit/479c4d1fd837abffd33dbedbe67b655e1a674ab6))
* **backend:** prédictions et sources de message comme ensembles de pages/bbox ([9654a92](https://github.com/IA-Generative/dig-dig-doc/commit/9654a922a9cc699087bd3022bbfb731c64e65f3c))
* connecte le frontend au backend, ajoute conversations et métadonnées de document ([a8cb97c](https://github.com/IA-Generative/dig-dig-doc/commit/a8cb97c467ff9bac2252e2b2d120d399a5ebf146))
* extraction de texte du worker, écran d'accueil DSFR, conversations en sidebar ([9ed9607](https://github.com/IA-Generative/dig-dig-doc/commit/9ed9607307d97d9fee3c721e90cb005389501a25))
* **report:** add reporting ([f0996e7](https://github.com/IA-Generative/dig-dig-doc/commit/f0996e74549d720edc9c2f489f38c5c1c191b688))
* **worker,backend:** extraction de texte (issue [#4](https://github.com/IA-Generative/dig-dig-doc/issues/4)) + captures de page relayées par le backend ([a705bb2](https://github.com/IA-Generative/dig-dig-doc/commit/a705bb21be914eb7b365a814461600117f9d2bd0))
* **worker:** client HTTP authentifié par jeton vers le BFF ([b448a76](https://github.com/IA-Generative/dig-dig-doc/commit/b448a7677921243a0bd913a814d9759e4395f6d0))
* **worker:** extrait aussi les bbox des blocs de mise en page ([6eea40a](https://github.com/IA-Generative/dig-dig-doc/commit/6eea40a7568d59f6bfa773b9974c3389028027b3))


### Bug Fixes

* **backend:** bounding_boxes devient sa propre table, rattachée à une page ([83013c6](https://github.com/IA-Generative/dig-dig-doc/commit/83013c6cf201a5dfb86e25b6dab76bb78b1a2d8a))
* unittest ([66c9c4c](https://github.com/IA-Generative/dig-dig-doc/commit/66c9c4c2860fedf0578db899f5597b838e8294f6))

## [0.3.0-rc](https://github.com/IA-Generative/dig-dig-doc/compare/v0.2.0...v0.3.0-rc) (2026-09-22)


### Features

* **backend:** authentification Keycloak du BFF, comme Muffin ([87bba53](https://github.com/IA-Generative/dig-dig-doc/commit/87bba53a09533295e0a35226d2fa674553904385))

## [0.2.0](https://github.com/IA-Generative/dig-dig-doc/compare/v0.1.0...v0.2.0) (2026-09-22)


### Features

* **frontend:** bandeau avec profil connexion/déconnexion et sidebar collapsable ([a686991](https://github.com/IA-Generative/dig-dig-doc/commit/a6869917ff8ebc13ecdc8d44fe16a56bd37c4c74))
* **frontend:** définition directe des outils (tools) d'un agent ([3c77f07](https://github.com/IA-Generative/dig-dig-doc/commit/3c77f07d5ae72a21610bbc88a923e5c15998c5e6))
* **frontend:** modernise l'aide LLM et ajoute pagination + aide par élément ([01e9f78](https://github.com/IA-Generative/dig-dig-doc/commit/01e9f7828b68bce09e789b82afea7462d05a645c))
* **frontend:** onglets pour les trois sections d'une analyse ([9c50b33](https://github.com/IA-Generative/dig-dig-doc/commit/9c50b33157390a1d0a44eda16efc59f7f73eb40c))
* **frontend:** page Analyses (liste, recherche, pagination) et gestion d'une analyse ([e51ef82](https://github.com/IA-Generative/dig-dig-doc/commit/e51ef82ea1f6b07ab31be092578d4ee6e484cd29))
* **frontend:** page de résultat d'un dossier, sortie activable par agent ([5ba6310](https://github.com/IA-Generative/dig-dig-doc/commit/5ba63108c26d0ff85ea67c014ee4193340b1d662))
* **frontend:** page dossier façon ChatGPT, versionne tools et output ([ac3b24e](https://github.com/IA-Generative/dig-dig-doc/commit/ac3b24e23306de6076d767194e99ff1a604210be))
* **frontend:** page Dossiers (liste, exécution, documents) ([dcc0f7a](https://github.com/IA-Generative/dig-dig-doc/commit/dcc0f7aa09240644bd3c3fc000281386ddbd0950))
* **frontend:** pagination du tableau des dossiers ([eeed952](https://github.com/IA-Generative/dig-dig-doc/commit/eeed952a226795913af1aa628dcb189aafbbbd8b))
* **frontend:** remet Dossiers avec le même style que Analyses ([372a6da](https://github.com/IA-Generative/dig-dig-doc/commit/372a6da3e382c5d70d2801a4b995849ecce62bd5))
* **frontend:** résultats du dossier en carrousel de cartes cliquables ([38a9e55](https://github.com/IA-Generative/dig-dig-doc/commit/38a9e5503992757b794eb30c9615f81f1b79c6a5))
* **frontend:** résultats du dossier visibles directement, jauge de confiance ([55e7ca0](https://github.com/IA-Generative/dig-dig-doc/commit/55e7ca0cd03a5e306f4aee6dadfc6f8db9218439))
* **frontend:** retire Tableau de bord/Dossiers, connexion en bas de sidebar ([13b531d](https://github.com/IA-Generative/dig-dig-doc/commit/13b531d49359e218f4fdebd66f227122782fce0b))
* **frontend:** socle DSFR avec sidebar (Vue + vue-dsfr) ([fa5cad9](https://github.com/IA-Generative/dig-dig-doc/commit/fa5cad92c53bda8cb32efea4785609727f5cdb80))
* **frontend:** versionning des labels et des entités, comme le prompt ([512f9b0](https://github.com/IA-Generative/dig-dig-doc/commit/512f9b0be6013b6a635745175b8d58b7fbeeda1c))


### Bug Fixes

* **frontend:** copie .dsfr.yml avant l'install pnpm dans le Dockerfile ([1d56867](https://github.com/IA-Generative/dig-dig-doc/commit/1d568675327585ab942371afff21fd29d16d9976))
* **frontend:** réserve les outils (tools) aux vrais agents ([ae8f20a](https://github.com/IA-Generative/dig-dig-doc/commit/ae8f20aedec2838fa80af34bead9b90e4c8e8218))


### Code Refactoring

* **frontend:** découpe les composants d'analyse, ajoute labels et entités ([b8ede37](https://github.com/IA-Generative/dig-dig-doc/commit/b8ede3774a0cb2b63ab22c260aafd8766731c3ec))
* **frontend:** la classification et l'extraction ne sont plus des agents ([a464c16](https://github.com/IA-Generative/dig-dig-doc/commit/a464c167c15166fcf5e4afa9fb6f719c9f45eb37))
