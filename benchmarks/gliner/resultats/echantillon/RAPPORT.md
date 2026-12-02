# Mesures GLiNER — echantillon

Générées par score.py le 2026-12-02, commit 969ebbfe. Jeux fictifs. `s/doc` dépend de la machine : à comparer entre réglages, pas dans l'absolu.


## Le code de production (`worker/extraction/app/gliner.py`)

| jeu | mesure | précédente | actuelle | écart |
|---|---|---|---|---|
| dev | rappel | 89% | 89% | +0.0 points |
| dev | précision | 84% | 84% | +0.0 points |
| dev | F1 | 86% | 86% | +0.0 points |
| dev | fausses alertes | 23% | 23% | +0.0 points |
| test | rappel | 85% | 85% | +0.0 points |
| test | précision | 80% | 80% | +0.0 points |
| test | F1 | 82% | 82% | +0.0 points |
| test | fausses alertes | 29% | 29% | +0.0 points |


## Vérification sur le jeu test, documents courts — meilleur seuil de chaque réglage

| réglage | seuil | rappel | précision | F1 | F1 large | fausses alertes | s/doc | documents |
|---|---|---|---|---|---|---|---|---|
| lisible | 0.7 | 85% | 85% | 85% | 89% | 22% | 0.98 | 120 |
| prod | 0.8 | 84% | 83% | 83% | 89% | 25% | 3.17 | 120 |
| worker | 0.5 | 85% | 80% | 82% | 89% | 29% | 4.42 | 140 |


### Les mêmes au seuil actuel (0,5)

| réglage | seuil | rappel | précision | F1 | F1 large | fausses alertes | s/doc | documents |
|---|---|---|---|---|---|---|---|---|
| lisible | 0.5 | 86% | 83% | 85% | 90% | 24% | 0.98 | 120 |
| prod | 0.5 | 85% | 81% | 83% | 89% | 28% | 3.17 | 120 |
| worker | 0.5 | 85% | 80% | 82% | 89% | 29% | 4.42 | 140 |


## Comparaison des réglages sur le jeu dev, documents courts — meilleur seuil de chaque réglage

| réglage | seuil | rappel | précision | F1 | F1 large | fausses alertes | s/doc | documents |
|---|---|---|---|---|---|---|---|---|
| lisible_gliner20 | 0.8 | 88% | 95% | 91% | 93% | 14% | 1.17 | 120 |
| lisible_courte | 0.7 | 89% | 88% | 89% | 93% | 21% | 1.12 | 120 |
| lisible_une_valeur | 0.6 | 88% | 90% | 89% | 93% | 25% | 0.78 | 120 |
| lisible | 0.6 | 90% | 87% | 88% | 92% | 25% | 1.01 | 120 |
| lisible_longue | 0.5 | 90% | 87% | 88% | 93% | 21% | 2.87 | 120 |
| lisible_nested | 0.7 | 89% | 88% | 88% | 92% | 22% | 1.05 | 120 |
| lisible_seuil_0.3 | 0.3 | 90% | 85% | 88% | 92% | 26% | 1.01 | 120 |
| lisible_seuil_0.5 | 0.5 | 90% | 87% | 88% | 92% | 25% | 0.65 | 120 |
| lisible_seuil_0.7 | 0.7 | 88% | 88% | 88% | 92% | 22% | 1.08 | 120 |
| lisible_base_anglais | 0.8 | 84% | 89% | 87% | 90% | 25% | 1.00 | 120 |
| prod | 0.9 | 86% | 88% | 87% | 92% | 14% | 3.18 | 120 |
| prod_courte | 0.9 | 86% | 89% | 87% | 92% | 14% | 1.05 | 120 |
| prod_gliner20 | 0.8 | 81% | 93% | 87% | 89% | 11% | 2.01 | 120 |
| lisible_par8 | 0.9 | 85% | 87% | 86% | 88% | 35% | 1.37 | 120 |
| technique | 0.7 | 87% | 85% | 86% | 90% | 21% | 0.83 | 120 |
| worker | 0.5 | 89% | 84% | 86% | 92% | 23% | 4.44 | 140 |
| prod_par8 | 0.9 | 85% | 85% | 85% | 88% | 30% | 3.20 | 120 |
| lisible_par4 | 0.9 | 84% | 80% | 82% | 84% | 43% | 1.53 | 120 |
| prod_par4 | 0.9 | 84% | 78% | 81% | 84% | 45% | 2.95 | 120 |
| lisible_par1 | 0.9 | 82% | 63% | 72% | 74% | 61% | 4.02 | 120 |
| prod_par1 | 0.9 | 84% | 61% | 71% | 73% | 59% | 7.28 | 120 |
| lisible_small_anglais | 0.5 | 65% | 72% | 69% | 77% | 25% | 0.26 | 120 |
| lisible_longest | 0.7 | 53% | 91% | 67% | 69% | 14% | 0.81 | 120 |


### Les mêmes au seuil actuel (0,5)

| réglage | seuil | rappel | précision | F1 | F1 large | fausses alertes | s/doc | documents |
|---|---|---|---|---|---|---|---|---|
| lisible | 0.5 | 90% | 87% | 88% | 92% | 25% | 1.01 | 120 |
| lisible_base_anglais | 0.5 | 86% | 86% | 86% | 90% | 32% | 1.00 | 120 |
| lisible_courte | 0.5 | 90% | 86% | 88% | 93% | 23% | 1.12 | 120 |
| lisible_gliner20 | 0.5 | 91% | 91% | 91% | 94% | 24% | 1.17 | 120 |
| lisible_longest | 0.5 | 54% | 89% | 67% | 70% | 16% | 0.81 | 120 |
| lisible_longue | 0.5 | 90% | 87% | 88% | 93% | 21% | 2.87 | 120 |
| lisible_nested | 0.5 | 90% | 85% | 88% | 92% | 25% | 1.05 | 120 |
| lisible_par1 | 0.5 | 90% | 53% | 67% | 70% | 80% | 4.02 | 120 |
| lisible_par4 | 0.5 | 88% | 73% | 80% | 83% | 57% | 1.53 | 120 |
| lisible_par8 | 0.5 | 89% | 81% | 85% | 88% | 43% | 1.37 | 120 |
| lisible_seuil_0.5 | 0.5 | 90% | 87% | 88% | 92% | 25% | 0.65 | 120 |
| lisible_small_anglais | 0.5 | 65% | 72% | 69% | 77% | 25% | 0.26 | 120 |
| lisible_une_valeur | 0.5 | 88% | 89% | 89% | 93% | 25% | 0.78 | 120 |
| prod | 0.5 | 89% | 85% | 87% | 92% | 21% | 3.18 | 120 |
| prod_courte | 0.5 | 89% | 84% | 87% | 93% | 22% | 1.05 | 120 |
| prod_gliner20 | 0.5 | 82% | 89% | 86% | 90% | 16% | 2.01 | 120 |
| prod_par1 | 0.5 | 88% | 53% | 66% | 70% | 73% | 7.28 | 120 |
| prod_par4 | 0.5 | 88% | 73% | 80% | 84% | 55% | 2.95 | 120 |
| prod_par8 | 0.5 | 88% | 79% | 83% | 88% | 37% | 3.20 | 120 |
| technique | 0.5 | 88% | 84% | 86% | 90% | 25% | 0.83 | 120 |
| worker | 0.5 | 89% | 84% | 86% | 92% | 23% | 4.44 | 140 |


## Comparaison des réglages sur le jeu dev, documents longs — meilleur seuil de chaque réglage

| réglage | seuil | rappel | précision | F1 | F1 large | fausses alertes | s/doc | documents |
|---|---|---|---|---|---|---|---|---|
| long_768_128 | 0.7 | 85% | 86% | 85% | 89% | 43% | 5.34 | 20 |
| long_prod | 0.9 | 85% | 85% | 85% | 88% | 24% | 11.97 | 20 |
| long_384_0 | 0.7 | 85% | 84% | 84% | 87% | 43% | 3.89 | 20 |
| long_384_64 | 0.7 | 86% | 82% | 84% | 87% | 52% | 4.96 | 20 |
| long_512_96 | 0.7 | 85% | 83% | 84% | 87% | 52% | 4.92 | 20 |
| long_384_128 | 0.7 | 86% | 81% | 83% | 86% | 52% | 5.01 | 20 |
| long_256_64 | 0.6 | 85% | 80% | 82% | 85% | 43% | 5.71 | 20 |
| long_128_32 | 0.8 | 83% | 80% | 81% | 83% | 38% | 6.22 | 20 |


### Les mêmes au seuil actuel (0,5)

| réglage | seuil | rappel | précision | F1 | F1 large | fausses alertes | s/doc | documents |
|---|---|---|---|---|---|---|---|---|
| long_128_32 | 0.5 | 85% | 77% | 81% | 84% | 38% | 6.22 | 20 |
| long_256_64 | 0.5 | 86% | 79% | 82% | 85% | 43% | 5.71 | 20 |
| long_384_0 | 0.5 | 86% | 82% | 84% | 86% | 43% | 3.89 | 20 |
| long_384_128 | 0.5 | 86% | 79% | 82% | 86% | 52% | 5.01 | 20 |
| long_384_64 | 0.5 | 86% | 80% | 83% | 86% | 52% | 4.96 | 20 |
| long_512_96 | 0.5 | 85% | 81% | 83% | 86% | 52% | 4.92 | 20 |
| long_768_128 | 0.5 | 85% | 85% | 85% | 88% | 48% | 5.34 | 20 |
| long_prod | 0.5 | 88% | 80% | 84% | 89% | 33% | 11.97 | 20 |


## Effet du seuil — prod, dev

| réglage | seuil | rappel | précision | F1 | F1 large | fausses alertes | s/doc | documents |
|---|---|---|---|---|---|---|---|---|
| prod | 0.1 | 90% | 82% | 85% | 91% | 29% | 3.18 | 120 |
| prod | 0.2 | 89% | 83% | 86% | 92% | 25% | 3.18 | 120 |
| prod | 0.3 | 89% | 84% | 86% | 92% | 23% | 3.18 | 120 |
| prod | 0.4 | 89% | 84% | 87% | 92% | 22% | 3.18 | 120 |
| prod | 0.5 | 89% | 85% | 87% | 92% | 21% | 3.18 | 120 |
| prod | 0.6 | 88% | 85% | 87% | 92% | 20% | 3.18 | 120 |
| prod | 0.7 | 88% | 86% | 87% | 92% | 20% | 3.18 | 120 |
| prod | 0.8 | 87% | 87% | 87% | 92% | 19% | 3.18 | 120 |
| prod | 0.9 | 86% | 88% | 87% | 92% | 14% | 3.18 | 120 |


## Effet du seuil — lisible, dev

| réglage | seuil | rappel | précision | F1 | F1 large | fausses alertes | s/doc | documents |
|---|---|---|---|---|---|---|---|---|
| lisible | 0.1 | 91% | 83% | 86% | 91% | 28% | 1.01 | 120 |
| lisible | 0.2 | 90% | 84% | 87% | 91% | 27% | 1.01 | 120 |
| lisible | 0.3 | 90% | 85% | 88% | 92% | 26% | 1.01 | 120 |
| lisible | 0.4 | 90% | 86% | 88% | 92% | 25% | 1.01 | 120 |
| lisible | 0.5 | 90% | 87% | 88% | 92% | 25% | 1.01 | 120 |
| lisible | 0.6 | 90% | 87% | 88% | 92% | 25% | 1.01 | 120 |
| lisible | 0.7 | 88% | 88% | 88% | 92% | 22% | 1.01 | 120 |
| lisible | 0.8 | 87% | 89% | 88% | 91% | 21% | 1.01 | 120 |
| lisible | 0.9 | 85% | 90% | 88% | 91% | 20% | 1.01 | 120 |


## Effet du seuil — prod, test

| réglage | seuil | rappel | précision | F1 | F1 large | fausses alertes | s/doc | documents |
|---|---|---|---|---|---|---|---|---|
| prod | 0.1 | 86% | 78% | 82% | 89% | 31% | 3.17 | 120 |
| prod | 0.2 | 86% | 79% | 82% | 89% | 30% | 3.17 | 120 |
| prod | 0.3 | 86% | 80% | 82% | 89% | 30% | 3.17 | 120 |
| prod | 0.4 | 85% | 80% | 83% | 89% | 30% | 3.17 | 120 |
| prod | 0.5 | 85% | 81% | 83% | 89% | 28% | 3.17 | 120 |
| prod | 0.6 | 85% | 81% | 83% | 89% | 27% | 3.17 | 120 |
| prod | 0.7 | 84% | 82% | 83% | 89% | 27% | 3.17 | 120 |
| prod | 0.8 | 84% | 83% | 83% | 89% | 25% | 3.17 | 120 |
| prod | 0.9 | 82% | 84% | 83% | 88% | 22% | 3.17 | 120 |


## Effet du seuil — lisible, test

| réglage | seuil | rappel | précision | F1 | F1 large | fausses alertes | s/doc | documents |
|---|---|---|---|---|---|---|---|---|
| lisible | 0.1 | 87% | 79% | 83% | 88% | 30% | 0.98 | 120 |
| lisible | 0.2 | 87% | 81% | 84% | 89% | 28% | 0.98 | 120 |
| lisible | 0.3 | 87% | 82% | 84% | 90% | 27% | 0.98 | 120 |
| lisible | 0.4 | 86% | 82% | 84% | 89% | 26% | 0.98 | 120 |
| lisible | 0.5 | 86% | 83% | 85% | 90% | 24% | 0.98 | 120 |
| lisible | 0.6 | 85% | 84% | 85% | 89% | 24% | 0.98 | 120 |
| lisible | 0.7 | 85% | 85% | 85% | 89% | 22% | 0.98 | 120 |
| lisible | 0.8 | 84% | 86% | 85% | 89% | 19% | 0.98 | 120 |
| lisible | 0.9 | 81% | 87% | 84% | 88% | 19% | 0.98 | 120 |


## Par famille d'entité — prod, test, seuil 0.8

| clé | rappel | précision | F1 | F1 large | fausses alertes | attendues |
|---|---|---|---|---|---|---|
| phrase | 29% | 36% | 32% | 77% | 13% | 93 |
| choix | 90% | 74% | 81% | 81% | 51% | 235 |
| organisation | 82% | 90% | 86% | 88% | 0% | 55 |
| role | 84% | 88% | 86% | 87% | 31% | 152 |
| lieu | 87% | 86% | 86% | 96% | 17% | 84 |
| identifiant | 83% | 97% | 90% | 90% | 9% | 181 |
| nombre | 96% | 92% | 94% | 97% | 14% | 159 |
| date | 96% | 96% | 96% | 100% | 0% | 50 |
| personne | 98% | 96% | 97% | 97% | 33% | 54 |


## Par famille d'entité — lisible, test, seuil 0.7

| clé | rappel | précision | F1 | F1 large | fausses alertes | attendues |
|---|---|---|---|---|---|---|
| phrase | 29% | 43% | 35% | 69% | 13% | 93 |
| choix | 91% | 76% | 83% | 83% | 54% | 235 |
| lieu | 86% | 83% | 84% | 91% | 33% | 84 |
| organisation | 84% | 92% | 88% | 90% | 0% | 55 |
| identifiant | 87% | 93% | 90% | 95% | 9% | 181 |
| role | 91% | 90% | 91% | 92% | 12% | 152 |
| nombre | 94% | 93% | 93% | 94% | 0% | 159 |
| personne | 98% | 96% | 97% | 99% | 17% | 54 |
| date | 100% | 100% | 100% | 100% | 0% | 50 |


## Par variante de document — prod, test, seuil 0.8

| clé | rappel | précision | F1 | F1 large | fausses alertes | attendues |
|---|---|---|---|---|---|---|
| ocr | 82% | 81% | 82% | 88% | 24% | 358 |
| tableau | 84% | 84% | 84% | 89% | 27% | 355 |
| propre | 85% | 84% | 85% | 89% | 24% | 350 |


## Par variante de document — lisible, test, seuil 0.7

| clé | rappel | précision | F1 | F1 large | fausses alertes | attendues |
|---|---|---|---|---|---|---|
| tableau | 84% | 83% | 83% | 89% | 29% | 355 |
| ocr | 85% | 86% | 86% | 90% | 17% | 358 |
| propre | 87% | 85% | 86% | 89% | 20% | 350 |


## Par type de document — prod, test, seuil 0.8

| clé | rappel | précision | F1 | F1 large | fausses alertes | attendues |
|---|---|---|---|---|---|---|
| courrier_reclamation | 34% | 41% | 37% | 63% | 38% | 95 |
| arrete_oqtf | 76% | 77% | 77% | 83% | 14% | 118 |
| requete_permis | 79% | 86% | 82% | 84% | 13% | 141 |
| bulletin_paie | 96% | 77% | 86% | 88% | 33% | 75 |
| facture | 87% | 85% | 86% | 88% | 21% | 94 |
| declaration_sinistre | 87% | 88% | 87% | 94% | 20% | 100 |
| releve_information | 94% | 86% | 90% | 90% | 53% | 103 |
| contrat_travail | 91% | 90% | 91% | 96% | 0% | 114 |
| demande_logement | 92% | 91% | 91% | 96% | 19% | 128 |
| avis_imposition | 100% | 98% | 99% | 99% | 15% | 95 |


## Par type de document — lisible, test, seuil 0.7

| clé | rappel | précision | F1 | F1 large | fausses alertes | attendues |
|---|---|---|---|---|---|---|
| courrier_reclamation | 44% | 51% | 47% | 75% | 15% | 95 |
| arrete_oqtf | 80% | 85% | 82% | 89% | 21% | 118 |
| requete_permis | 80% | 88% | 84% | 84% | 13% | 141 |
| facture | 90% | 78% | 84% | 86% | 50% | 94 |
| bulletin_paie | 93% | 80% | 86% | 86% | 33% | 75 |
| declaration_sinistre | 86% | 90% | 88% | 93% | 15% | 100 |
| releve_information | 90% | 86% | 88% | 89% | 24% | 103 |
| demande_logement | 92% | 93% | 93% | 96% | 19% | 128 |
| contrat_travail | 97% | 91% | 94% | 96% | 0% | 114 |
| avis_imposition | 100% | 98% | 99% | 99% | 15% | 95 |


## Par entité — prod, test, seuil 0.8

| clé | rappel | précision | F1 | F1 large | fausses alertes | attendues |
|---|---|---|---|---|---|---|
| courrier_reclamation.date_courrier | 0% | 0% | 0% | 0% | 100% | 11 |
| courrier_reclamation.objet_reclamation | 0% | 0% | 0% | 38% | 100% | 10 |
| courrier_reclamation.demande | 0% | 0% | 0% | 100% | 0% | 11 |
| courrier_reclamation.difficulte | 0% | 0% | 0% | 84% | 0% | 11 |
| arrete_oqtf.prefecture | 10% | 17% | 12% | 25% | 0% | 10 |
| courrier_reclamation.expediteur | 9% | 100% | 17% | 17% | 0% | 11 |
| demande_logement.motif | 18% | 22% | 20% | 80% | 0% | 11 |
| requete_permis.numero_dossier | 17% | 67% | 27% | 40% | — | 12 |
| declaration_sinistre.circonstances | 36% | 40% | 38% | 95% | 0% | 11 |
| facture.numero_facture | 25% | 100% | 40% | 40% | — | 12 |
| requete_permis.moyen | 30% | 60% | 40% | 53% | 0% | 10 |
| arrete_oqtf.pays_destination | 45% | 45% | 45% | 100% | 0% | 11 |
| courrier_reclamation.reference | 30% | 100% | 46% | 46% | 0% | 10 |
| arrete_oqtf.date_arrete | 67% | 44% | 53% | 53% | — | 12 |
| bulletin_paie.net_a_payer | 100% | 42% | 59% | 59% | 100% | 10 |
| requete_permis.date_infraction | 50% | 86% | 63% | 63% | — | 12 |
| arrete_oqtf.motif | 58% | 70% | 64% | 73% | — | 12 |
| contrat_travail.salaire | 64% | 64% | 64% | 100% | 0% | 11 |
| facture.date_facture | 100% | 48% | 65% | 65% | 100% | 10 |
| declaration_sinistre.degats | 56% | 83% | 67% | 80% | 0% | 9 |
| requete_permis.date_decision | 92% | 55% | 69% | 69% | — | 12 |
| releve_information.date_infraction | 100% | 55% | 71% | 71% | 83% | 6 |
| bulletin_paie.salaire_brut | 100% | 58% | 74% | 74% | 100% | 7 |
| bulletin_paie.periode | 75% | 75% | 75% | 100% | 0% | 8 |
| courrier_reclamation.destinataire | 75% | 75% | 75% | 75% | — | 12 |
| contrat_travail.salarie | 67% | 89% | 76% | 76% | — | 12 |
| releve_information.numero_permis | 82% | 75% | 78% | 78% | 100% | 11 |
| requete_permis.lieu_infraction | 80% | 80% | 80% | 90% | 0% | 10 |
| arrete_oqtf.signataire | 75% | 90% | 82% | 82% | — | 12 |
| facture.fournisseur | 82% | 82% | 82% | 100% | 0% | 11 |
| requete_permis.lieu_naissance | 89% | 80% | 84% | 84% | 67% | 9 |
| releve_information.solde_points | 92% | 79% | 85% | 85% | — | 12 |
| contrat_travail.representant | 100% | 75% | 86% | 86% | — | 12 |
| releve_information.titulaire | 90% | 82% | 86% | 86% | 100% | 10 |
| releve_information.etat_dossier | 75% | 100% | 86% | 86% | 0% | 8 |
| declaration_sinistre.date_sinistre | 100% | 77% | 87% | 87% | 100% | 10 |
| demande_logement.date_naissance | 100% | 79% | 88% | 88% | 100% | 11 |
| facture.client | 89% | 89% | 89% | 89% | 0% | 9 |
| arrete_oqtf.etranger | 100% | 83% | 91% | 91% | 100% | 10 |
| contrat_travail.lieu_travail | 91% | 91% | 91% | 100% | 0% | 11 |
| declaration_sinistre.tiers | 100% | 83% | 91% | 91% | 100% | 10 |
| requete_permis.adresse_requerant | 91% | 91% | 91% | 91% | 0% | 11 |
| contrat_travail.duree_essai | 92% | 92% | 92% | 100% | — | 12 |
| releve_information.points_retires | 100% | 86% | 92% | 92% | — | 12 |
| demande_logement.conjoint | 89% | 100% | 94% | 94% | 0% | 9 |
| courrier_reclamation.montant_conteste | 100% | 90% | 95% | 95% | 33% | 9 |
| declaration_sinistre.numero_contrat | 90% | 100% | 95% | 95% | 0% | 10 |
| declaration_sinistre.date_declaration | 90% | 100% | 95% | 95% | 0% | 10 |
| arrete_oqtf.delai_depart | 91% | 100% | 95% | 95% | 0% | 11 |
| avis_imposition.numero_fiscal | 100% | 91% | 95% | 95% | 50% | 10 |
| avis_imposition.nombre_parts | 100% | 91% | 95% | 95% | 50% | 10 |
| bulletin_paie.entreprise | 91% | 100% | 95% | 95% | 0% | 11 |
| courrier_reclamation.date_decision | 100% | 91% | 95% | 95% | 50% | 10 |
| demande_logement.loyer | 100% | 91% | 95% | 95% | 50% | 10 |
| facture.date_echeance | 100% | 91% | 95% | 95% | 50% | 10 |
| requete_permis.avocat | 91% | 100% | 95% | 95% | 0% | 11 |
| requete_permis.numero_permis | 91% | 100% | 95% | 95% | 0% | 11 |
| demande_logement.demandeur | 100% | 92% | 96% | 96% | 100% | 11 |
| releve_information.date_edition | 100% | 92% | 96% | 96% | 100% | 11 |
| arrete_oqtf.nationalite | 100% | 100% | 100% | 100% | 0% | 11 |
| arrete_oqtf.date_naissance | 100% | 100% | 100% | 100% | 0% | 11 |
| arrete_oqtf.numero_etranger | 100% | 100% | 100% | 100% | 0% | 9 |
| arrete_oqtf.date_entree | 100% | 100% | 100% | 100% | 0% | 9 |
| avis_imposition.declarant | 100% | 100% | 100% | 100% | 0% | 11 |
| avis_imposition.reference_avis | 100% | 100% | 100% | 100% | 0% | 10 |
| avis_imposition.annee_revenus | 100% | 100% | 100% | 100% | 0% | 11 |
| avis_imposition.revenu_fiscal | 100% | 100% | 100% | 100% | 0% | 8 |
| avis_imposition.montant_impot | 100% | 100% | 100% | 100% | — | 12 |
| avis_imposition.date_mise_recouvrement | 100% | 100% | 100% | 100% | — | 12 |
| avis_imposition.date_limite | 100% | 100% | 100% | 100% | 0% | 11 |
| bulletin_paie.salarie | 100% | 100% | 100% | 100% | 0% | 11 |
| bulletin_paie.matricule | 100% | 100% | 100% | 100% | 0% | 9 |
| bulletin_paie.numero_securite_sociale | 100% | 100% | 100% | 100% | 0% | 9 |
| bulletin_paie.date_paiement | 100% | 100% | 100% | 100% | 0% | 10 |
| contrat_travail.entreprise | 100% | 100% | 100% | 100% | 0% | 11 |
| contrat_travail.siret | 100% | 100% | 100% | 100% | — | 12 |
| contrat_travail.poste | 100% | 100% | 100% | 100% | 0% | 11 |
| contrat_travail.date_debut | 100% | 100% | 100% | 100% | 0% | 11 |
| contrat_travail.date_signature | 100% | 100% | 100% | 100% | 0% | 11 |
| declaration_sinistre.assure | 100% | 100% | 100% | 100% | 0% | 11 |
| declaration_sinistre.lieu_sinistre | 100% | 100% | 100% | 100% | 0% | 10 |
| declaration_sinistre.immatriculation | 100% | 100% | 100% | 100% | 0% | 9 |
| declaration_sinistre.montant_estime | 100% | 100% | 100% | 100% | 0% | 10 |
| demande_logement.adresse_actuelle | 100% | 100% | 100% | 100% | 0% | 11 |
| demande_logement.commune_souhaitee | 100% | 100% | 100% | 100% | 0% | 11 |
| demande_logement.telephone | 100% | 100% | 100% | 100% | 0% | 11 |
| demande_logement.courriel | 100% | 100% | 100% | 100% | — | 12 |
| demande_logement.revenu | 100% | 100% | 100% | 100% | 0% | 9 |
| demande_logement.nombre_enfants | 100% | 100% | 100% | 100% | 0% | 10 |
| demande_logement.employeur | 100% | 100% | 100% | 100% | — | 12 |
| facture.total_ht | 100% | 100% | 100% | 100% | 0% | 9 |
| facture.total_tva | 100% | 100% | 100% | 100% | 0% | 11 |
| facture.total_ttc | 100% | 100% | 100% | 100% | 0% | 10 |
| facture.iban | 100% | 100% | 100% | 100% | — | 12 |
| releve_information.capital_points | 100% | 100% | 100% | 100% | — | 12 |
| releve_information.code_natinf | 100% | 100% | 100% | 100% | — | 12 |
| releve_information.date_definitive | 100% | 100% | 100% | 100% | 0% | 9 |
| requete_permis.requerant | 100% | 100% | 100% | 100% | 0% | 11 |
| requete_permis.date_naissance | 100% | 100% | 100% | 100% | 0% | 10 |
| requete_permis.tribunal | 100% | 100% | 100% | 100% | 0% | 11 |
| requete_permis.somme_demandee | 100% | 100% | 100% | 100% | 0% | 11 |


## Par entité — lisible, test, seuil 0.7

| clé | rappel | précision | F1 | F1 large | fausses alertes | attendues |
|---|---|---|---|---|---|---|
| courrier_reclamation.date_courrier | 0% | 0% | 0% | 0% | 100% | 11 |
| courrier_reclamation.objet_reclamation | 0% | 0% | 0% | 47% | 50% | 10 |
| courrier_reclamation.demande | 0% | 0% | 0% | 74% | 0% | 11 |
| courrier_reclamation.difficulte | 0% | 0% | 0% | 78% | 0% | 11 |
| demande_logement.motif | 18% | 33% | 24% | 71% | 0% | 11 |
| requete_permis.moyen | 20% | 40% | 27% | 27% | 0% | 10 |
| requete_permis.numero_dossier | 17% | 100% | 29% | 29% | — | 12 |
| courrier_reclamation.reference | 30% | 30% | 30% | 100% | 0% | 10 |
| declaration_sinistre.circonstances | 27% | 33% | 30% | 80% | 100% | 11 |
| arrete_oqtf.pays_destination | 45% | 42% | 43% | 87% | 100% | 11 |
| releve_information.solde_points | 50% | 55% | 52% | 52% | — | 12 |
| arrete_oqtf.prefecture | 60% | 60% | 60% | 70% | 0% | 10 |
| arrete_oqtf.numero_etranger | 56% | 71% | 62% | 88% | 0% | 9 |
| bulletin_paie.net_a_payer | 100% | 45% | 62% | 62% | 100% | 10 |
| arrete_oqtf.motif | 50% | 86% | 63% | 63% | — | 12 |
| facture.date_echeance | 90% | 56% | 69% | 69% | 100% | 10 |
| releve_information.points_retires | 75% | 64% | 69% | 69% | — | 12 |
| requete_permis.date_infraction | 58% | 88% | 70% | 70% | — | 12 |
| bulletin_paie.entreprise | 55% | 100% | 71% | 71% | 0% | 11 |
| requete_permis.date_decision | 92% | 61% | 73% | 73% | — | 12 |
| bulletin_paie.salaire_brut | 100% | 58% | 74% | 74% | 100% | 7 |
| facture.total_ht | 100% | 60% | 75% | 75% | 67% | 9 |
| facture.date_facture | 100% | 62% | 77% | 77% | 100% | 10 |
| facture.total_ttc | 70% | 88% | 78% | 78% | 0% | 10 |
| arrete_oqtf.signataire | 67% | 100% | 80% | 80% | — | 12 |
| declaration_sinistre.degats | 67% | 100% | 80% | 80% | 0% | 9 |
| releve_information.date_infraction | 100% | 67% | 80% | 80% | 50% | 6 |
| contrat_travail.representant | 92% | 73% | 81% | 81% | — | 12 |
| facture.fournisseur | 82% | 82% | 82% | 100% | 0% | 11 |
| contrat_travail.salarie | 100% | 71% | 83% | 83% | — | 12 |
| declaration_sinistre.lieu_sinistre | 80% | 89% | 84% | 84% | 0% | 10 |
| requete_permis.lieu_naissance | 89% | 80% | 84% | 84% | 67% | 9 |
| courrier_reclamation.destinataire | 75% | 100% | 86% | 86% | — | 12 |
| requete_permis.adresse_requerant | 91% | 83% | 87% | 87% | 0% | 11 |
| demande_logement.date_naissance | 100% | 79% | 88% | 88% | 100% | 11 |
| facture.client | 89% | 89% | 89% | 89% | 0% | 9 |
| releve_information.titulaire | 90% | 90% | 90% | 100% | 0% | 10 |
| requete_permis.lieu_infraction | 90% | 90% | 90% | 90% | 0% | 10 |
| arrete_oqtf.etranger | 100% | 83% | 91% | 91% | 50% | 10 |
| avis_imposition.numero_fiscal | 100% | 83% | 91% | 91% | 100% | 10 |
| contrat_travail.lieu_travail | 91% | 91% | 91% | 100% | 0% | 11 |
| declaration_sinistre.date_sinistre | 100% | 83% | 91% | 91% | 50% | 10 |
| facture.numero_facture | 83% | 100% | 91% | 91% | — | 12 |
| contrat_travail.duree_essai | 92% | 92% | 92% | 100% | — | 12 |
| demande_logement.conjoint | 89% | 100% | 94% | 94% | 0% | 9 |
| declaration_sinistre.tiers | 90% | 100% | 95% | 95% | 0% | 10 |
| declaration_sinistre.date_declaration | 100% | 91% | 95% | 95% | 50% | 10 |
| requete_permis.numero_permis | 91% | 100% | 95% | 95% | 0% | 11 |
| arrete_oqtf.nationalite | 100% | 92% | 96% | 96% | 100% | 11 |
| demande_logement.demandeur | 100% | 92% | 96% | 96% | 100% | 11 |
| demande_logement.commune_souhaitee | 100% | 92% | 96% | 96% | 100% | 11 |
| facture.total_tva | 100% | 92% | 96% | 96% | 100% | 11 |
| releve_information.date_edition | 100% | 92% | 96% | 96% | 100% | 11 |
| arrete_oqtf.date_naissance | 100% | 100% | 100% | 100% | 0% | 11 |
| arrete_oqtf.date_arrete | 100% | 100% | 100% | 100% | — | 12 |
| arrete_oqtf.date_entree | 100% | 100% | 100% | 100% | 0% | 9 |
| arrete_oqtf.delai_depart | 100% | 100% | 100% | 100% | 0% | 11 |
| avis_imposition.declarant | 100% | 100% | 100% | 100% | 0% | 11 |
| avis_imposition.reference_avis | 100% | 100% | 100% | 100% | 0% | 10 |
| avis_imposition.annee_revenus | 100% | 100% | 100% | 100% | 0% | 11 |
| avis_imposition.revenu_fiscal | 100% | 100% | 100% | 100% | 0% | 8 |
| avis_imposition.nombre_parts | 100% | 100% | 100% | 100% | 0% | 10 |
| avis_imposition.montant_impot | 100% | 100% | 100% | 100% | — | 12 |
| avis_imposition.date_mise_recouvrement | 100% | 100% | 100% | 100% | — | 12 |
| avis_imposition.date_limite | 100% | 100% | 100% | 100% | 0% | 11 |
| bulletin_paie.salarie | 100% | 100% | 100% | 100% | 0% | 11 |
| bulletin_paie.matricule | 100% | 100% | 100% | 100% | 0% | 9 |
| bulletin_paie.numero_securite_sociale | 100% | 100% | 100% | 100% | 0% | 9 |
| bulletin_paie.periode | 100% | 100% | 100% | 100% | 0% | 8 |
| bulletin_paie.date_paiement | 100% | 100% | 100% | 100% | 0% | 10 |
| contrat_travail.entreprise | 100% | 100% | 100% | 100% | 0% | 11 |
| contrat_travail.siret | 100% | 100% | 100% | 100% | — | 12 |
| contrat_travail.poste | 100% | 100% | 100% | 100% | 0% | 11 |
| contrat_travail.date_debut | 100% | 100% | 100% | 100% | 0% | 11 |
| contrat_travail.date_signature | 100% | 100% | 100% | 100% | 0% | 11 |
| contrat_travail.salaire | 100% | 100% | 100% | 100% | 0% | 11 |
| courrier_reclamation.expediteur | 100% | 100% | 100% | 100% | 0% | 11 |
| courrier_reclamation.date_decision | 100% | 100% | 100% | 100% | 0% | 10 |
| courrier_reclamation.montant_conteste | 100% | 100% | 100% | 100% | 0% | 9 |
| declaration_sinistre.assure | 100% | 100% | 100% | 100% | 0% | 11 |
| declaration_sinistre.numero_contrat | 100% | 100% | 100% | 100% | 0% | 10 |
| declaration_sinistre.immatriculation | 100% | 100% | 100% | 100% | 0% | 9 |
| declaration_sinistre.montant_estime | 100% | 100% | 100% | 100% | 0% | 10 |
| demande_logement.adresse_actuelle | 100% | 100% | 100% | 100% | 0% | 11 |
| demande_logement.telephone | 100% | 100% | 100% | 100% | 0% | 11 |
| demande_logement.courriel | 100% | 100% | 100% | 100% | — | 12 |
| demande_logement.revenu | 100% | 100% | 100% | 100% | 0% | 9 |
| demande_logement.loyer | 100% | 100% | 100% | 100% | 0% | 10 |
| demande_logement.nombre_enfants | 100% | 100% | 100% | 100% | 0% | 10 |
| demande_logement.employeur | 100% | 100% | 100% | 100% | — | 12 |
| facture.iban | 100% | 100% | 100% | 100% | — | 12 |
| releve_information.numero_permis | 100% | 100% | 100% | 100% | 0% | 11 |
| releve_information.capital_points | 100% | 100% | 100% | 100% | — | 12 |
| releve_information.etat_dossier | 100% | 100% | 100% | 100% | 0% | 8 |
| releve_information.code_natinf | 100% | 100% | 100% | 100% | — | 12 |
| releve_information.date_definitive | 100% | 100% | 100% | 100% | 0% | 9 |
| requete_permis.requerant | 100% | 100% | 100% | 100% | 0% | 11 |
| requete_permis.avocat | 100% | 100% | 100% | 100% | 0% | 11 |
| requete_permis.date_naissance | 100% | 100% | 100% | 100% | 0% | 10 |
| requete_permis.tribunal | 100% | 100% | 100% | 100% | 0% | 11 |
| requete_permis.somme_demandee | 100% | 100% | 100% | 100% | 0% | 11 |


## Seuil unique ou par entité — prod, choisi sur dev, mesuré sur test

| méthode | rappel | précision | F1 | fausses alertes |
|---|---|---|---|---|
| seuil unique 0.9 | 82% | 84% | 83% | 22% |
| un seuil par entité | 85% | 82% | 83% | 28% |


## Seuil unique ou par entité — lisible, choisi sur dev, mesuré sur test

| méthode | rappel | précision | F1 | fausses alertes |
|---|---|---|---|---|
| seuil unique 0.6 | 85% | 84% | 85% | 24% |
| un seuil par entité | 86% | 84% | 85% | 23% |
