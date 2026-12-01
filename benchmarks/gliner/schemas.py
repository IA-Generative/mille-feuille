"""Les entités demandées par type de document.

Chaque entité : nom technique, libellé lisible, définition courte, définition détaillée (comme on en écrit dans une
analyse) et famille (ce qu'elle demande au modèle).

Familles : personne, date, nombre, identifiant, lieu, organisation, role (même type, rôle différent), choix (une valeur
parmi plusieurs du même type), phrase (passage à repérer, demande de compréhension).
"""


def E(name, label, family, short, long=None):
    return {
        "name": name,
        "label": label,
        "family": family,
        "short": short,
        "long": long
        or f"{short}. Valeur à extraire telle qu'elle est écrite dans le document ; ne pas la confondre avec une autre "
        "valeur du même type, et ne rien renvoyer si elle n'y figure pas.",
    }


DOC_TYPES = {
    "requete_permis": [
        E("requerant", "nom du requérant", "role", "Personne qui saisit le tribunal"),
        E("avocat", "nom de l'avocat", "role", "Avocat qui représente le requérant"),
        E(
            "date_naissance",
            "date de naissance",
            "date",
            "Date de naissance du requérant",
        ),
        E(
            "lieu_naissance",
            "lieu de naissance",
            "lieu",
            "Commune de naissance du requérant",
        ),
        E(
            "adresse_requerant",
            "adresse du requérant",
            "lieu",
            "Adresse du domicile du requérant",
        ),
        E(
            "tribunal",
            "tribunal saisi",
            "organisation",
            "Juridiction devant laquelle le recours est porté",
        ),
        E(
            "numero_dossier",
            "numéro de dossier du tribunal",
            "identifiant",
            "Numéro d'enregistrement du recours",
        ),
        E(
            "numero_permis",
            "numéro de permis de conduire",
            "identifiant",
            "Numéro du dossier de permis",
        ),
        E(
            "date_decision",
            "date de la décision attaquée",
            "choix",
            "Date de la décision contestée",
        ),
        E(
            "date_infraction",
            "date de l'infraction",
            "choix",
            "Date de l'infraction relevée",
        ),
        E(
            "lieu_infraction",
            "lieu de l'infraction",
            "lieu",
            "Endroit où l'infraction a été relevée",
        ),
        E(
            "somme_demandee",
            "montant des frais demandés",
            "nombre",
            "Somme réclamée à l'État au titre des frais",
        ),
        E(
            "moyen",
            "argument juridique soulevé",
            "phrase",
            "Raison pour laquelle la décision serait illégale",
        ),
    ],
    "releve_information": [
        E(
            "titulaire",
            "titulaire du permis",
            "personne",
            "Personne titulaire du permis",
        ),
        E(
            "numero_permis",
            "numéro de dossier du permis",
            "identifiant",
            "Numéro du dossier de permis",
        ),
        E(
            "date_edition",
            "date d'édition du relevé",
            "choix",
            "Date à laquelle le relevé a été édité",
        ),
        E("solde_points", "solde de points", "nombre", "Nombre de points restants"),
        E(
            "capital_points",
            "capital maximal de points",
            "nombre",
            "Nombre maximal de points du permis",
        ),
        E(
            "etat_dossier",
            "état du dossier",
            "phrase",
            "État administratif du dossier de permis",
        ),
        E(
            "date_infraction",
            "date de l'infraction",
            "choix",
            "Date de l'infraction listée",
        ),
        E(
            "points_retires",
            "points retirés",
            "nombre",
            "Nombre de points retirés pour l'infraction",
        ),
        E(
            "code_natinf",
            "code NATINF",
            "identifiant",
            "Code de nature de l'infraction",
        ),
        E(
            "date_definitive",
            "date où l'infraction est devenue définitive",
            "choix",
            "Date de caractère définitif",
        ),
    ],
    "arrete_oqtf": [
        E(
            "etranger",
            "personne visée par l'arrêté",
            "role",
            "Ressortissant étranger concerné par la mesure",
        ),
        E(
            "signataire",
            "signataire de l'arrêté",
            "role",
            "Autorité qui signe l'arrêté",
        ),
        E("nationalite", "nationalité", "personne", "Nationalité de la personne visée"),
        E(
            "date_naissance",
            "date de naissance",
            "date",
            "Date de naissance de la personne visée",
        ),
        E("prefecture", "préfecture", "organisation", "Préfecture qui prend l'arrêté"),
        E(
            "numero_etranger",
            "numéro étranger",
            "identifiant",
            "Numéro AGDREF de la personne",
        ),
        E("date_arrete", "date de l'arrêté", "choix", "Date de signature de l'arrêté"),
        E(
            "date_entree",
            "date d'entrée en France",
            "choix",
            "Date d'arrivée sur le territoire",
        ),
        E(
            "delai_depart",
            "délai de départ volontaire",
            "nombre",
            "Délai laissé pour quitter la France",
        ),
        E(
            "pays_destination",
            "pays de destination",
            "lieu",
            "Pays vers lequel la personne sera renvoyée",
        ),
        E(
            "motif",
            "motif de la décision",
            "phrase",
            "Raison pour laquelle la mesure est prise",
        ),
    ],
    "demande_logement": [
        E("demandeur", "nom du demandeur", "role", "Personne qui demande le logement"),
        E("conjoint", "nom du conjoint", "role", "Conjoint ou partenaire du demandeur"),
        E(
            "date_naissance",
            "date de naissance du demandeur",
            "choix",
            "Date de naissance du demandeur",
        ),
        E(
            "adresse_actuelle",
            "adresse actuelle",
            "lieu",
            "Adresse où vit le demandeur aujourd'hui",
        ),
        E(
            "commune_souhaitee",
            "commune souhaitée",
            "lieu",
            "Commune où le logement est demandé",
        ),
        E("telephone", "numéro de téléphone", "identifiant", "Téléphone du demandeur"),
        E("courriel", "adresse électronique", "identifiant", "Courriel du demandeur"),
        E("revenu", "revenu mensuel", "nombre", "Revenu net mensuel du foyer"),
        E("loyer", "loyer actuel", "nombre", "Loyer payé aujourd'hui"),
        E("nombre_enfants", "nombre d'enfants", "nombre", "Nombre d'enfants à charge"),
        E(
            "employeur",
            "employeur",
            "organisation",
            "Entreprise qui emploie le demandeur",
        ),
        E(
            "motif",
            "motif de la demande",
            "phrase",
            "Raison pour laquelle un logement est demandé",
        ),
    ],
    "avis_imposition": [
        E(
            "declarant",
            "nom du déclarant",
            "personne",
            "Contribuable destinataire de l'avis",
        ),
        E(
            "numero_fiscal",
            "numéro fiscal",
            "identifiant",
            "Numéro fiscal du déclarant",
        ),
        E(
            "reference_avis",
            "référence de l'avis",
            "identifiant",
            "Référence de l'avis d'imposition",
        ),
        E(
            "annee_revenus",
            "année des revenus",
            "date",
            "Année au cours de laquelle les revenus ont été perçus",
        ),
        E(
            "revenu_fiscal",
            "revenu fiscal de référence",
            "nombre",
            "Montant du revenu fiscal de référence",
        ),
        E("nombre_parts", "nombre de parts", "nombre", "Nombre de parts fiscales"),
        E(
            "montant_impot",
            "montant de l'impôt",
            "nombre",
            "Impôt sur le revenu à payer",
        ),
        E(
            "date_mise_recouvrement",
            "date de mise en recouvrement",
            "choix",
            "Date de mise en recouvrement",
        ),
        E(
            "date_limite",
            "date limite de paiement",
            "choix",
            "Date avant laquelle l'impôt doit être payé",
        ),
    ],
    "contrat_travail": [
        E("salarie", "nom du salarié", "role", "Personne embauchée"),
        E(
            "representant",
            "représentant de l'employeur",
            "role",
            "Personne qui signe pour l'entreprise",
        ),
        E("entreprise", "entreprise", "organisation", "Société qui embauche"),
        E("siret", "numéro SIRET", "identifiant", "Numéro SIRET de l'entreprise"),
        E("poste", "poste occupé", "personne", "Intitulé de l'emploi"),
        E(
            "date_debut",
            "date de début du contrat",
            "choix",
            "Date de prise de fonction",
        ),
        E(
            "date_signature",
            "date de signature",
            "choix",
            "Date à laquelle le contrat est signé",
        ),
        E("salaire", "salaire mensuel brut", "nombre", "Rémunération brute mensuelle"),
        E(
            "duree_essai",
            "durée de la période d'essai",
            "nombre",
            "Durée de la période d'essai",
        ),
        E(
            "lieu_travail",
            "lieu de travail",
            "lieu",
            "Endroit où le travail est exercé",
        ),
    ],
    "bulletin_paie": [
        E("salarie", "nom du salarié", "personne", "Salarié concerné par le bulletin"),
        E("entreprise", "employeur", "organisation", "Société qui verse le salaire"),
        E("matricule", "matricule", "identifiant", "Matricule du salarié"),
        E(
            "numero_securite_sociale",
            "numéro de sécurité sociale",
            "identifiant",
            "Numéro de sécurité sociale",
        ),
        E("periode", "période de paie", "date", "Mois payé"),
        E("salaire_brut", "salaire brut", "choix", "Total brut du mois"),
        E("net_a_payer", "net à payer", "choix", "Somme effectivement versée"),
        E("date_paiement", "date de paiement", "date", "Date du virement"),
    ],
    "facture": [
        E("fournisseur", "fournisseur", "role", "Société qui émet la facture"),
        E("client", "client", "role", "Personne ou société facturée"),
        E("numero_facture", "numéro de facture", "identifiant", "Numéro de la facture"),
        E("date_facture", "date de la facture", "choix", "Date d'émission"),
        E("date_echeance", "date d'échéance", "choix", "Date limite de règlement"),
        E("total_ht", "total hors taxes", "choix", "Montant total hors taxes"),
        E("total_tva", "montant de la TVA", "choix", "Montant de la taxe"),
        E(
            "total_ttc",
            "total toutes taxes comprises",
            "choix",
            "Montant total à payer",
        ),
        E("iban", "IBAN", "identifiant", "Compte bancaire à créditer"),
    ],
    "declaration_sinistre": [
        E(
            "assure",
            "nom de l'assuré",
            "role",
            "Personne assurée qui déclare le sinistre",
        ),
        E("tiers", "nom du tiers", "role", "Autre personne impliquée"),
        E(
            "numero_contrat",
            "numéro de contrat",
            "identifiant",
            "Numéro du contrat d'assurance",
        ),
        E(
            "date_sinistre",
            "date du sinistre",
            "choix",
            "Jour où le sinistre a eu lieu",
        ),
        E(
            "date_declaration",
            "date de la déclaration",
            "choix",
            "Jour où la déclaration est faite",
        ),
        E(
            "lieu_sinistre",
            "lieu du sinistre",
            "lieu",
            "Endroit où le sinistre a eu lieu",
        ),
        E(
            "immatriculation",
            "immatriculation",
            "identifiant",
            "Plaque du véhicule assuré",
        ),
        E(
            "montant_estime",
            "montant estimé des dégâts",
            "nombre",
            "Estimation du coût des réparations",
        ),
        E("circonstances", "circonstances du sinistre", "phrase", "Ce qui s'est passé"),
        E("degats", "dégâts constatés", "phrase", "Ce qui a été abîmé"),
    ],
    "courrier_reclamation": [
        E("expediteur", "auteur du courrier", "role", "Personne qui écrit"),
        E(
            "destinataire",
            "destinataire du courrier",
            "role",
            "Organisme à qui le courrier est adressé",
        ),
        E(
            "reference",
            "référence du dossier",
            "identifiant",
            "Référence citée en objet",
        ),
        E(
            "date_courrier",
            "date du courrier",
            "choix",
            "Date à laquelle la lettre est écrite",
        ),
        E(
            "date_decision",
            "date de la décision contestée",
            "choix",
            "Date de la décision dont on se plaint",
        ),
        E(
            "montant_conteste",
            "montant contesté",
            "nombre",
            "Somme dont le paiement est contesté",
        ),
        E(
            "objet_reclamation",
            "objet de la réclamation",
            "phrase",
            "Ce que la personne conteste",
        ),
        E("demande", "ce qui est demandé", "phrase", "Ce que la personne veut obtenir"),
        E(
            "difficulte",
            "difficulté invoquée",
            "phrase",
            "Situation personnelle mise en avant",
        ),
    ],
}
