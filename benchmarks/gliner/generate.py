"""Génère les jeux de données fictifs, avec la vérité attendue et sa position dans le texte.

    python3 generate.py            # 600 documents par type dans data/dev/ et data/test/

Tout est inventé (noms, numéros, adresses). Même graine, mêmes données. Un document par ligne (JSONL) :

    {"id": "facture-0001", "type": "facture", "variante": "ocr", "texte": "…",
     "attendu": {"client": ["Julien MARTIN"], "total_ttc": ["120,00 €"]}, "absentes": ["iban"]}

Variantes d'un document : `propre`, `ocr` (bruit de lecture), `tableau` (les lignes « clé : valeur » en tableau),
`long` (noyé dans des paragraphes sans réponse, au-delà d'une fenêtre du modèle). Le jeu `dev` sert à choisir les
réglages, `test` à les vérifier. Un gabarit sur trois des phrases d'un type est réservé au test.
"""

import json
import random
import re
import shutil
from datetime import date, timedelta
from pathlib import Path

from schemas import DOC_TYPES

OUT = Path(__file__).parent / "data"
PER_TYPE = 600
VARIANTS = ("propre", "ocr", "tableau", "long")

FIRST = (
    "Julien Sophie Karim Élodie Camille Mehdi Amandine Thierry Nadia Olivier Fatou Lucas Chloé Rachid Hélène Maxime "
    "Yasmine Bruno Aurélie Kevin Mathilde Sébastien Inès Laurent Awa Romain Pauline Youssef Margaux Didier Léa Hugo "
    "Sandrine Ibrahim Manon Pascal Clara Nicolas Zoé Moussa"
).split()
LAST = (
    "MARTIN BERNARD PETIT ROUSSEAU DURAND LEROY MOREAU FAURE BENALI NGUYEN GARNIER LEFEBVRE MERCIER DIALLO ROBIN "
    "MASSON HENRY PERRIN MORIN LAMBERT FONTAINE CHEVALIER TRAORÉ BLANCHARD GUERIN BOYER LEGRAND GAUTHIER ARNAUD "
    "VASSEUR MEUNIER HAMON BARBIER SCHMITT COLIN BRUNET PICARD ROCHE AUBERT KONÉ"
).split()
CITIES = (
    ("Limoges", "87000"),
    ("Angers", "49100"),
    ("Tourcoing", "59200"),
    ("Brest", "29200"),
    ("Nantes", "44000"),
    ("Dijon", "21000"),
    ("Villeurbanne", "69100"),
    ("Montauban", "82000"),
    ("Chambéry", "73000"),
    ("Évreux", "27000"),
    ("Saint-Nazaire", "44600"),
    ("Roubaix", "59100"),
    ("Béziers", "34500"),
    ("La Rochelle", "17000"),
    ("Colmar", "68000"),
    ("Bourg-en-Bresse", "01000"),
    ("Les Ponts-de-Cé", "49130"),
    ("Aix-en-Provence", "13090"),
)
STREETS = (
    "rue des Lilas",
    "avenue Foch",
    "boulevard Gambetta",
    "impasse du Port",
    "rue Victor-Hugo",
    "allée des Tilleuls",
    "place de la Mairie",
    "chemin des Vignes",
    "rue de la Gare",
    "avenue Jean-Jaurès",
)
COMPANIES = (
    "Transports Valmont",
    "Boulangerie Aubier",
    "Établissements Kerlan",
    "SAS Novéa Logistique",
    "Garage du Moulin",
    "Clinique Sainte-Aude",
    "SARL Pierre et Bois",
    "Coopérative Les Trois Chênes",
    "Hexaline Services",
    "Atelier Ferrand",
    "Menuiserie Delorme",
    "Imprimerie Castel",
)
MONTHS = "janvier février mars avril mai juin juillet août septembre octobre novembre décembre".split()
COUNTRIES = (
    "l'Algérie",
    "le Maroc",
    "la Tunisie",
    "le Sénégal",
    "la Géorgie",
    "l'Albanie",
    "le Mali",
    "la Turquie",
)
NATIONS = (
    "algérienne",
    "marocaine",
    "tunisienne",
    "sénégalaise",
    "géorgienne",
    "albanaise",
    "malienne",
    "turque",
)
JOBS = (
    "préparateur de commandes",
    "aide-soignante",
    "conducteur routier",
    "comptable",
    "technicien de maintenance",
    "vendeuse en boulangerie",
    "chargé de clientèle",
    "électricien",
    "agent d'entretien",
    "développeuse web",
)


class Maker:
    """Les valeurs fictives d'un document, tirées d'une graine."""

    def __init__(self, rng: random.Random):
        self.r = rng
        self.base = date(2020, 1, 1) + timedelta(days=rng.randrange(1500))

    def pick(self, values):
        return self.r.choice(values)

    def person(self, civility=False):
        name = f"{self.pick(FIRST)} {self.pick(LAST)}"
        return f"{self.pick(['M.', 'Mme'])} {name}" if civility else name

    def date(self, offset=None):
        day = self.base + timedelta(
            days=self.r.randrange(900) if offset is None else offset
        )
        return self.fmt(day)

    def birth(self):
        return self.fmt(date(1950, 1, 1) + timedelta(days=self.r.randrange(19000)))

    def fmt(self, day):
        style = self.r.random()
        if style < 0.65:
            return day.strftime("%d/%m/%Y")
        if style < 0.9:
            return f"{day.day if day.day > 1 else '1er'} {MONTHS[day.month - 1]} {day.year}"
        return day.strftime("%d.%m.%Y")

    def city(self):
        return self.pick(CITIES)

    def address(self):
        name, code = self.city()
        return f"{self.r.randrange(1, 140)} {self.pick(STREETS)}, {code} {name}"

    def digits(self, n):
        return "".join(str(self.r.randrange(10)) for _ in range(n))

    def money(self, low, high, cents=True):
        value = self.r.randrange(low, high)
        text = f"{value:,}".replace(",", " ")
        if cents and self.r.random() < 0.6:
            text += f",{self.digits(2)}"
        return f"{text} {self.pick(['euros', '€'])}"

    def letters(self, n):
        return "".join(self.r.choice("ABCDEFGHJKLMNPRSTVWXYZ") for _ in range(n))


# --- Gabarits -------------------------------------------------------------------------------------------------------
# Chaque type rend (valeurs, blocs). Un bloc est une liste de formulations possibles d'une même information ; `{x}`
# y est remplacé par la valeur de l'entité `x`, `{x!}` par une valeur qui n'est PAS demandée (leurre). Un bloc dont une
# entité est retirée du document disparaît : l'entité est alors « absente » et rien ne doit être trouvé pour elle.


def requete_permis(m):
    city = m.city()[0]
    return {
        "requerant": m.person(),
        "avocat": m.person(),
        "date_naissance": m.birth(),
        "lieu_naissance": m.city()[0],
        "adresse_requerant": m.address(),
        "tribunal": f"tribunal administratif de {city}",
        "numero_dossier": m.digits(7),
        "numero_permis": m.digits(12),
        "date_decision": m.date(),
        "date_infraction": m.date(),
        "lieu_infraction": f"RN {m.r.randrange(1, 180)} à {m.city()[0]}",
        "somme_demandee": m.money(800, 3500, cents=False),
        "moyen": m.pick(
            [
                "l'information préalable n'a pas été délivrée",
                "la réalité de l'infraction n'est pas établie",
                "la décision n'a pas été régulièrement notifiée",
                "le signataire n'avait pas compétence",
                "les retraits de points successifs sont entachés d'irrégularité",
            ]
        ),
        "adresse_cabinet!": m.address(),
        "date_depot!": m.date(),
        "autre_date!": m.date(),
    }, [
        [
            "REQUÊTE EN ANNULATION enregistrée sous le n° {numero_dossier}",
            "Recours n° {numero_dossier} - Télérecours",
            "Dossier {numero_dossier} - requête introductive d'instance",
        ],
        [
            "devant le {tribunal}",
            "Juridiction saisie : {tribunal}",
            "À Mesdames et Messieurs les membres du {tribunal}",
        ],
        [
            "POUR : {requerant}",
            "Requérant : {requerant}",
            "À la demande de {requerant}, qui entend contester.",
        ],
        [
            "Né(e) le {date_naissance}",
            "Date de naissance : {date_naissance}",
            "L'intéressé est né le {date_naissance}.",
        ],
        [
            "à {lieu_naissance}",
            "Lieu de naissance : {lieu_naissance}",
            "Sa commune de naissance est {lieu_naissance}.",
        ],
        [
            "Demeurant {adresse_requerant}",
            "Adresse : {adresse_requerant}",
            "Domicile : {adresse_requerant}",
        ],
        [
            "Ayant pour avocat Maître {avocat}, {adresse_cabinet!}",
            "Conseil : Me {avocat}",
            "Représenté par Maître {avocat}, au cabinet duquel domicile est élu.",
        ],
        [
            "Contre la décision 48SI du {date_decision}.",
            "Décision attaquée : 48SI en date du {date_decision}",
            "Il demande l'annulation de la décision du {date_decision}.",
        ],
        [
            "Permis n° {numero_permis}",
            "Numéro de dossier du permis de conduire : {numero_permis}",
            "Le permis, enregistré sous le numéro {numero_permis}, a été invalidé.",
        ],
        [
            "Les faits : une infraction a été relevée le {date_infraction}.",
            "Date de l'infraction : {date_infraction}",
            "Le {date_infraction}, un contrôle a donné lieu à un procès-verbal.",
        ],
        [
            "Lieu de l'infraction : {lieu_infraction}",
            "Les faits se sont produits sur la {lieu_infraction}.",
        ],
        [
            "Il soutient que {moyen}.",
            "Moyen : {moyen}",
            "La décision est illégale car {moyen}.",
        ],
        [
            "CONDAMNER l'État à verser {somme_demandee} au titre de l'article L.761-1.",
            "Frais demandés : {somme_demandee}",
            "Il est demandé {somme_demandee} pour les frais exposés.",
        ],
        ["Requête déposée le {date_depot!}.", "Fait le {autre_date!}."],
    ]


def releve_information(m):
    return {
        "titulaire": m.person(),
        "numero_permis": m.digits(12),
        "date_edition": m.date(),
        "solde_points": str(m.r.randrange(0, 12)),
        "capital_points": m.pick(["6", "8", "12"]),
        "etat_dossier": m.pick(["VALIDE", "INVALIDE", "SUSPENDU", "ANNULÉ"]),
        "date_infraction": m.date(),
        "points_retires": str(m.r.randrange(1, 7)),
        "code_natinf": m.digits(5),
        "date_definitive": m.date(),
        "date_naissance!": m.birth(),
        "date_obtention!": m.date(),
    }, [
        ["RELEVÉ D'INFORMATION INTÉGRAL"],
        ["Édité le : {date_edition}", "Date d'édition : {date_edition}"],
        ["Titulaire : {titulaire}", "Nom du conducteur : {titulaire}"],
        ["Né(e) le : {date_naissance!}"],
        ["N° de dossier : {numero_permis}", "Numéro de permis : {numero_permis}"],
        ["Permis obtenu le : {date_obtention!}"],
        ["État du dossier : {etat_dossier}", "Situation : {etat_dossier}"],
        ["Solde de points : {solde_points}", "Points restants : {solde_points}"],
        ["Capital maximum : {capital_points}", "Capital maximal : {capital_points}"],
        [
            "Date de l'infraction : {date_infraction}",
            "Infraction du : {date_infraction}",
        ],
        ["Code NATINF : {code_natinf}", "NATINF : {code_natinf}"],
        ["Points retirés : {points_retires}", "Retrait de points : {points_retires}"],
        [
            "Définitive le : {date_definitive}",
            "Infraction devenue définitive le : {date_definitive}",
        ],
    ]


def arrete_oqtf(m):
    index = m.r.randrange(len(NATIONS))
    city = m.city()[0]
    return {
        "etranger": m.person(),
        "signataire": m.person(),
        "nationalite": NATIONS[index],
        "date_naissance": m.birth(),
        "prefecture": f"préfecture de {city}",
        "numero_etranger": m.digits(10),
        "date_arrete": m.date(),
        "date_entree": m.date(),
        "delai_depart": f"{m.pick([15, 30, 60, 90])} jours",
        "pays_destination": COUNTRIES[index],
        "motif": m.pick(
            [
                "sa demande d'asile a été définitivement rejetée",
                "il se maintient en France après l'expiration de son visa",
                "son comportement constitue une menace pour l'ordre public",
                "le renouvellement de son titre a été refusé",
                "il ne justifie d'aucune entrée régulière",
            ]
        ),
        "date_asile!": m.date(),
    }, [
        ["ARRÊTÉ portant obligation de quitter le territoire français"],
        [
            "Pris par la {prefecture}",
            "Autorité : {prefecture}",
            "Le préfet, {prefecture},",
        ],
        [
            "Date de l'arrêté : {date_arrete}",
            "Arrêté du {date_arrete}",
            "Fait le {date_arrete}",
        ],
        [
            "Concernant : {etranger}",
            "Vu la situation de {etranger},",
            "L'intéressé, {etranger}, est visé.",
        ],
        ["De nationalité {nationalite}", "Nationalité : {nationalite}"],
        ["Né(e) le {date_naissance}", "Date de naissance : {date_naissance}"],
        ["Numéro étranger : {numero_etranger}", "N° AGDREF {numero_etranger}"],
        [
            "Entré en France le {date_entree}",
            "Date d'entrée sur le territoire : {date_entree}",
            "Il déclare être arrivé le {date_entree}.",
        ],
        ["Vu le rejet de la demande d'asile notifié le {date_asile!}"],
        [
            "Considérant que {motif}.",
            "Motif : {motif}",
            "La mesure est justifiée dès lors que {motif}.",
        ],
        [
            "Un délai de {delai_depart} lui est accordé.",
            "Délai de départ volontaire : {delai_depart}",
        ],
        [
            "Il pourra être reconduit vers {pays_destination}.",
            "Pays de destination : {pays_destination}",
        ],
        [
            "Signé : {signataire}",
            "Pour le préfet et par délégation, {signataire}",
            "Le signataire : {signataire}",
        ],
    ]


def demande_logement(m):
    return {
        "demandeur": m.person(),
        "conjoint": m.person(),
        "date_naissance": m.birth(),
        "adresse_actuelle": m.address(),
        "commune_souhaitee": m.city()[0],
        "telephone": "0" + m.pick("67") + " " + " ".join(m.digits(2) for _ in range(4)),
        "courriel": f"{m.pick(FIRST).lower()}.{m.pick(LAST).lower()}@exemple.fr",
        "revenu": m.money(900, 4200),
        "loyer": m.money(300, 1300),
        "nombre_enfants": m.pick(["1", "2", "3", "4"]),
        "employeur": m.pick(COMPANIES),
        "motif": m.pick(
            [
                "le logement actuel est devenu trop petit",
                "le bail prend fin à la demande du propriétaire",
                "l'appartement est insalubre et humide",
                "un rapprochement du lieu de travail est nécessaire",
                "une séparation impose de trouver un autre toit",
            ]
        ),
        "naissance_conjoint!": m.birth(),
    }, [
        ["DEMANDE DE LOGEMENT SOCIAL"],
        [
            "Demandeur : {demandeur}",
            "Je soussigné(e) {demandeur} sollicite un logement.",
        ],
        ["Né(e) le {date_naissance}", "Date de naissance : {date_naissance}"],
        [
            "Conjoint : {conjoint}, né(e) le {naissance_conjoint!}",
            "Je vis avec {conjoint}.",
            "Co-titulaire : {conjoint}",
        ],
        ["Adresse actuelle : {adresse_actuelle}", "J'habite au {adresse_actuelle}."],
        ["Téléphone : {telephone}", "Joignable au {telephone}."],
        ["Courriel : {courriel}", "Mon adresse électronique est {courriel}"],
        ["Employeur : {employeur}", "Je travaille pour {employeur}."],
        ["Revenu net mensuel : {revenu}", "Notre foyer perçoit {revenu} par mois."],
        ["Loyer actuel : {loyer}", "Je paie aujourd'hui {loyer} de loyer."],
        [
            "Enfants à charge : {nombre_enfants}",
            "Nous avons {nombre_enfants} enfant(s).",
        ],
        [
            "Commune souhaitée : {commune_souhaitee}",
            "Nous voudrions habiter à {commune_souhaitee}.",
        ],
        [
            "Motif : {motif}",
            "Nous faisons cette demande car {motif}.",
            "En effet, {motif}.",
        ],
    ]


def avis_imposition(m):
    return {
        "declarant": m.person(),
        "numero_fiscal": m.digits(13),
        "reference_avis": m.digits(2) + m.letters(2) + m.digits(9),
        "annee_revenus": str(m.base.year - 1),
        "revenu_fiscal": m.money(9000, 80000, cents=False),
        "nombre_parts": m.pick(["1", "1,5", "2", "2,5", "3"]),
        "montant_impot": m.money(100, 9000, cents=False),
        "date_mise_recouvrement": m.date(),
        "date_limite": m.date(),
        "date_edition!": m.date(),
        "revenu_brut!": m.money(9000, 90000, cents=False),
    }, [
        ["AVIS D'IMPÔT SUR LE REVENU"],
        [
            "Revenus de l'année {annee_revenus}",
            "Impôt sur les revenus perçus en {annee_revenus}",
        ],
        ["Déclarant : {declarant}", "Destinataire : {declarant}"],
        ["Numéro fiscal : {numero_fiscal}", "N° fiscal du déclarant : {numero_fiscal}"],
        ["Référence de l'avis : {reference_avis}", "Réf. avis : {reference_avis}"],
        ["Établi le : {date_edition!}"],
        ["Revenu brut global : {revenu_brut!}"],
        ["Revenu fiscal de référence : {revenu_fiscal}", "RFR : {revenu_fiscal}"],
        ["Nombre de parts : {nombre_parts}", "Parts fiscales : {nombre_parts}"],
        ["Montant de votre impôt : {montant_impot}", "Impôt à payer : {montant_impot}"],
        [
            "Mise en recouvrement : {date_mise_recouvrement}",
            "Date de mise en recouvrement : {date_mise_recouvrement}",
        ],
        ["À payer avant le : {date_limite}", "Date limite de paiement : {date_limite}"],
    ]


def contrat_travail(m):
    return {
        "salarie": m.person(),
        "representant": m.person(),
        "entreprise": m.pick(COMPANIES),
        "siret": m.digits(14),
        "poste": m.pick(JOBS),
        "date_debut": m.date(),
        "date_signature": m.date(),
        "salaire": m.money(1800, 5200),
        "duree_essai": m.pick(["un mois", "deux mois", "trois mois", "quatre mois"]),
        "lieu_travail": m.city()[0],
        "adresse_salarie!": m.address(),
    }, [
        ["CONTRAT DE TRAVAIL À DURÉE INDÉTERMINÉE"],
        ["Entre la société {entreprise}", "Employeur : {entreprise}"],
        ["SIRET {siret}", "Immatriculée sous le numéro SIRET {siret}"],
        [
            "Représentée par {representant}",
            "Prise en la personne de {representant}, gérant,",
        ],
        [
            "Et {salarie}, demeurant {adresse_salarie!}",
            "Salarié : {salarie}",
            "Il est convenu d'embaucher {salarie}.",
        ],
        ["Poste : {poste}", "L'intéressé exercera les fonctions de {poste}."],
        ["Prise de fonction le {date_debut}", "Le contrat débute le {date_debut}."],
        [
            "Lieu de travail : {lieu_travail}",
            "Les fonctions s'exercent à {lieu_travail}.",
        ],
        [
            "Salaire mensuel brut : {salaire}",
            "La rémunération est fixée à {salaire} bruts par mois.",
        ],
        [
            "Période d'essai : {duree_essai}",
            "Le contrat comporte un essai de {duree_essai}.",
        ],
        [
            "Fait et signé le {date_signature}",
            "Signé en deux exemplaires, le {date_signature}",
        ],
    ]


def bulletin_paie(m):
    gross = m.r.randrange(1800, 5200)
    return {
        "salarie": m.person(),
        "entreprise": m.pick(COMPANIES),
        "matricule": m.letters(2) + m.digits(5),
        "numero_securite_sociale": f"{m.pick('12')} {m.digits(2)} {m.digits(2)} {m.digits(2)} {m.digits(3)} {m.digits(3)}",
        "periode": f"{m.pick(MONTHS)} {m.base.year}",
        "salaire_brut": f"{gross},00 €",
        "net_a_payer": f"{int(gross * 0.78)},{m.digits(2)} €",
        "date_paiement": m.date(),
        "net_imposable!": f"{int(gross * 0.81)},{m.digits(2)} €",
        "cotisations!": f"{int(gross * 0.22)},{m.digits(2)} €",
    }, [
        ["BULLETIN DE PAIE"],
        ["Employeur : {entreprise}", "{entreprise}"],
        ["Salarié : {salarie}", "Nom et prénom : {salarie}"],
        ["Matricule : {matricule}"],
        [
            "N° de sécurité sociale : {numero_securite_sociale}",
            "N° SS : {numero_securite_sociale}",
        ],
        ["Période : {periode}", "Paie du mois de {periode}"],
        ["Salaire brut : {salaire_brut}", "Total brut : {salaire_brut}"],
        ["Total des cotisations : {cotisations!}"],
        ["Net imposable : {net_imposable!}"],
        ["Net à payer : {net_a_payer}", "NET PAYÉ : {net_a_payer}"],
        ["Virement effectué le {date_paiement}", "Date de paiement : {date_paiement}"],
    ]


def facture(m):
    ht = m.r.randrange(80, 9000)
    return {
        "fournisseur": m.pick(COMPANIES),
        "client": m.person(),
        "numero_facture": f"F{m.base.year}-{m.digits(4)}",
        "date_facture": m.date(),
        "date_echeance": m.date(),
        "total_ht": f"{ht},00 €",
        "total_tva": f"{ht * 0.2:.2f} €".replace(".", ","),
        "total_ttc": f"{ht * 1.2:.2f} €".replace(".", ","),
        "iban": f"FR76 {m.digits(4)} {m.digits(4)} {m.digits(4)} {m.digits(4)} {m.digits(3)}",
        "date_livraison!": m.date(),
        "adresse_client!": m.address(),
    }, [
        ["FACTURE N° {numero_facture}", "Facture : {numero_facture}"],
        ["Émise par {fournisseur}", "Fournisseur : {fournisseur}"],
        ["Facturé à : {client}, {adresse_client!}", "Client : {client}"],
        ["Date : {date_facture}", "Date d'émission : {date_facture}"],
        ["Livraison effectuée le {date_livraison!}"],
        ["Total HT : {total_ht}", "Montant hors taxes : {total_ht}"],
        ["TVA 20 % : {total_tva}", "Montant TVA : {total_tva}"],
        ["Total TTC : {total_ttc}", "Net à régler : {total_ttc}"],
        ["Échéance : {date_echeance}", "À régler avant le {date_echeance}"],
        ["IBAN : {iban}", "Virement sur le compte {iban}"],
    ]


def declaration_sinistre(m):
    return {
        "assure": m.person(),
        "tiers": m.person(),
        "numero_contrat": m.letters(3) + "-" + m.digits(7),
        "date_sinistre": m.date(),
        "date_declaration": m.date(),
        "lieu_sinistre": f"{m.pick(STREETS)} à {m.city()[0]}",
        "immatriculation": f"{m.letters(2)}-{m.digits(3)}-{m.letters(2)}",
        "montant_estime": m.money(200, 15000, False),
        "circonstances": m.pick(
            [
                "un véhicule m'a percuté par l'arrière à un feu rouge",
                "j'ai heurté un portail en reculant",
                "une branche est tombée sur le capot pendant la tempête",
                "la voiture a été forcée pendant la nuit",
                "j'ai glissé sur une plaque de verglas et touché la glissière",
            ]
        ),
        "degats": m.pick(
            [
                "le pare-chocs arrière est enfoncé",
                "la vitre conducteur est brisée",
                "le capot et le pare-brise sont abîmés",
                "l'aile avant droite est froissée",
                "le phare gauche ne fonctionne plus",
            ]
        ),
        "date_contrat!": m.date(),
    }, [
        ["DÉCLARATION DE SINISTRE AUTOMOBILE"],
        [
            "Contrat n° {numero_contrat}, souscrit le {date_contrat!}",
            "Numéro de contrat : {numero_contrat}",
        ],
        ["Assuré : {assure}", "Je soussigné(e) {assure} déclare ce qui suit."],
        [
            "Immatriculation : {immatriculation}",
            "Mon véhicule immatriculé {immatriculation}",
        ],
        [
            "Date du sinistre : {date_sinistre}",
            "Les faits remontent au {date_sinistre}.",
        ],
        ["Lieu : {lieu_sinistre}", "Cela s'est passé {lieu_sinistre}."],
        ["Circonstances : {circonstances}", "Voici les faits : {circonstances}."],
        ["Dégâts : {degats}", "Après le choc, {degats}."],
        ["Autre conducteur : {tiers}", "Le tiers impliqué est {tiers}."],
        [
            "Estimation : {montant_estime}",
            "Le garagiste évalue les réparations à {montant_estime}.",
        ],
        [
            "Déclaration faite le {date_declaration}",
            "Le {date_declaration}, signature de l'assuré.",
        ],
    ]


def courrier_reclamation(m):
    return {
        "expediteur": m.person(),
        "destinataire": m.pick(
            [
                "Caisse d'allocations familiales",
                "service des impôts des particuliers",
                "Pôle emploi",
                "mairie de " + m.city()[0],
                "caisse primaire d'assurance maladie",
            ]
        ),
        "reference": m.letters(2) + "/" + m.digits(6),
        "date_courrier": m.date(),
        "date_decision": m.date(),
        "montant_conteste": m.money(80, 6000),
        "objet_reclamation": m.pick(
            [
                "le trop-perçu qui m'est réclamé",
                "la suspension de mes droits",
                "la majoration appliquée à mon dossier",
                "le refus de prise en charge",
                "le calcul de mes allocations",
            ]
        ),
        "demande": m.pick(
            [
                "un échelonnement de la dette sur douze mois",
                "l'annulation pure et simple de la décision",
                "un réexamen complet de mon dossier",
                "la remise gracieuse de la somme",
                "un rendez-vous avec un conseiller",
            ]
        ),
        "difficulte": m.pick(
            [
                "je suis sans emploi depuis six mois",
                "j'élève seul mes deux enfants",
                "mes revenus ont fortement baissé",
                "je sors d'une longue hospitalisation",
                "je ne peux plus payer mon loyer",
            ]
        ),
        "date_reception!": m.date(),
    }, [
        ["{expediteur}", "De la part de {expediteur}"],
        ["À l'attention de la {destinataire}", "Destinataire : {destinataire}"],
        ["Le {date_courrier}", "Fait le {date_courrier}"],
        ["Référence : {reference}", "Objet : dossier {reference}"],
        ["Madame, Monsieur,"],
        ["J'ai reçu le {date_reception!} votre courrier."],
        [
            "Je conteste votre décision du {date_decision}.",
            "Votre décision datée du {date_decision} m'a surpris.",
        ],
        [
            "Je ne suis pas d'accord avec {objet_reclamation}.",
            "Ma réclamation porte sur {objet_reclamation}.",
        ],
        [
            "La somme de {montant_conteste} me paraît injustifiée.",
            "Vous me réclamez {montant_conteste}.",
        ],
        ["Je vous précise que {difficulte}.", "Il faut savoir que {difficulte}."],
        ["Je sollicite {demande}.", "Je vous demande donc {demande}."],
        ["Veuillez agréer mes salutations distinguées."],
    ]


BUILDERS = {
    f.__name__: f
    for f in (
        requete_permis,
        releve_information,
        arrete_oqtf,
        demande_logement,
        avis_imposition,
        contrat_travail,
        bulletin_paie,
        facture,
        declaration_sinistre,
        courrier_reclamation,
    )
}

FILLER = (
    "Le présent paragraphe rappelle le cadre général applicable et ne contient aucune information propre au dossier.",
    "Il convient de se reporter aux dispositions législatives et réglementaires en vigueur à la date des faits.",
    "Les pièces jointes sont produites à l'appui de la présente et numérotées dans l'ordre de leur citation.",
    "Toute correspondance ultérieure devra rappeler les références indiquées en tête du document.",
    "La procédure suivie respecte le principe du contradictoire et les droits de la défense.",
    "Les informations recueillies font l'objet d'un traitement conforme à la protection des données personnelles.",
    "En cas de difficulté, il est possible de se rapprocher du service compétent aux heures d'ouverture.",
    "La jurisprudence constante admet que la charge de la preuve pèse sur celui qui se prévaut d'un fait.",
)
OCR_SWAPS = {
    "é": "e",
    "è": "e",
    "à": "a",
    "ê": "e",
    "l": "1",
    "O": "0",
    "S": "5",
    "rn": "m",
    "o": "0",
    "i": "í",
}


def noise(text: str, rng: random.Random, rate: float) -> str:
    """Bruit de lecture : accents perdus, caractères confondus, espaces en trop."""
    out = []
    for char in text:
        draw = rng.random()
        if draw < rate and char in OCR_SWAPS:
            out.append(OCR_SWAPS[char])
        elif draw < rate / 6 and char == " ":
            out.append("  ")
        else:
            out.append(char)
    return "".join(out)


def render(blocks, values, absent, rng, variant, held_out):
    """Le texte du document et les valeurs attendues avec leur position."""
    truth, parts, length = [], [], 0

    def add(piece):
        nonlocal length
        parts.append(piece)
        length += len(piece)

    rate = rng.choice((0.02, 0.05, 0.1)) if variant == "ocr" else 0.0
    in_table = False
    if variant == "long":
        for _ in range(rng.randrange(8, 22)):
            add(rng.choice(FILLER) + " ")
        add("\n")
    for choices in blocks:
        # Le test garde la dernière formulation pour lui quand il y en a plusieurs ; le dev ne la voit jamais.
        usable = (
            choices if len(choices) == 1 else (choices if held_out else choices[:-1])
        )
        line = rng.choice(usable)
        if any("{" + name + "}" in line for name in absent):
            continue
        match = re.fullmatch(r"([^{}:.]{2,60}?) : (\{[a-z_]+\})", line)
        if variant == "tableau" and match:
            if not in_table:
                add("| Rubrique | Valeur |\n|---|---|\n")
                in_table = True
            add(f"| {match.group(1)} | ")
            line, end = match.group(2), " |\n"
        else:
            in_table, end = False, "\n"
        for piece in re.split(r"(\{[a-z_]+!?\})", line):
            token = re.fullmatch(r"\{([a-z_]+)(!?)\}", piece)
            if not token:
                add(noise(piece, rng, rate))
                continue
            key = token.group(1) + token.group(2)
            written = noise(values[key], rng, rate / 2)
            if not token.group(2):
                truth.append(
                    {
                        "entity": key,
                        "value": written,
                        "start": length,
                        "end": length + len(written),
                    }
                )
            add(written)
        add(end)
        if variant == "long" and rng.random() < 0.5:
            for _ in range(rng.randrange(1, 4)):
                add(rng.choice(FILLER) + " ")
            add("\n")
    return "".join(parts), truth


def build(doc_type: str, index: int) -> tuple[str, dict]:
    rng = random.Random(f"{doc_type}-{index}")
    variant = VARIANTS[index % len(VARIANTS)]
    split = "dev" if (index // len(VARIANTS)) % 3 == 0 else "test"
    values, blocks = BUILDERS[doc_type](Maker(rng))
    names = [e["name"] for e in DOC_TYPES[doc_type]]
    absent = set(rng.sample(names, rng.choice((0, 0, 1, 1, 2, 3))))
    text, truth = render(blocks, values, absent, rng, variant, held_out=split == "test")
    expected: dict[str, list[str]] = {}
    for found in truth:
        assert text[found["start"] : found["end"]] == found["value"], found
        if found["value"] not in expected.setdefault(found["entity"], []):
            expected[found["entity"]].append(found["value"])
    return split, {
        "id": f"{doc_type}-{index:04d}",
        "type": doc_type,
        "variante": variant,
        "texte": text,
        "attendu": expected,
        "absentes": [n for n in names if n not in expected],
    }


def main() -> None:
    shutil.rmtree(OUT, ignore_errors=True)
    total, values = 0, 0
    for doc_type, entities in DOC_TYPES.items():
        docs = [build(doc_type, i) for i in range(PER_TYPE)]
        seen = {name for _, d in docs for name in d["attendu"]}
        assert seen == {e["name"] for e in entities}, (
            doc_type,
            seen ^ {e["name"] for e in entities},
        )
        for split in ("dev", "test"):
            (OUT / split).mkdir(parents=True, exist_ok=True)
            lines = [
                json.dumps(d, ensure_ascii=False) + "\n" for s, d in docs if s == split
            ]
            (OUT / split / f"{doc_type}.jsonl").write_text("".join(lines))
        total += len(docs)
        values += sum(len(v) for _, d in docs for v in d["attendu"].values())
    (OUT / "entites.json").write_text(
        json.dumps(DOC_TYPES, ensure_ascii=False, indent=1) + "\n"
    )
    print(f"{total} documents, {values} valeurs attendues, {len(DOC_TYPES)} types")


if __name__ == "__main__":
    main()
