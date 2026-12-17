"""
Catalogue et tarifs 2027 du studio Oloustream (tarifs proposés en décembre 2026).

Source unique des prix affichés sur le site : la page Tarifs, son calculateur, les fiches
des décors et la page « Offres du moment » lisent toutes ce fichier. Pour changer un prix,
modifier la valeur ici puis relancer les tests.

Tous les montants sont en FCFA, hors taxes. Les colonnes suivent l'ordre de TARIFFS :
Créateur, Entrepreneur, Entreprise. Le tarif Partenaire se calcule à partir du tarif Entreprise.
"""

CATALOGUE_YEAR = 2027
PRICES_DATE = "décembre 2026"

OPENING = "7 jours sur 7, de 8 h à 20 h, sur réservation"
WHATSAPP_DISPLAY = "+226 64 09 31 96"

# ---------- Question 1 : que voulez-vous que nous fassions ? ----------
FORMULAS = [
    {
        "code": "espace",
        "name": "Espace",
        "anchor": "formule-espace",
        "you": "Vous avez votre matériel et votre équipe",
        "we": "Nous ouvrons le studio, le décor et la lumière",
        "result": "Vos propres images",
        "lead": "Le studio est à vous. Vous tournez avec votre matériel, votre équipe et vos règles.",
    },
    {
        "code": "tournage",
        "name": "Tournage",
        "anchor": "formule-tournage",
        "you": "Vous parlez, vous montez la vidéo ensuite",
        "we": "Nous filmons et enregistrons le son",
        "result": "Vos rushs, copiés à la fin de la séance",
        "lead": "Nous filmons. Vous repartez avec vos rushs et vous montez à votre manière.",
    },
    {
        "code": "allinone",
        "name": "All in One",
        "anchor": "formule-all-in-one",
        "you": "Vous venez avec une idée",
        "we": "Nous préparons, tournons, montons et livrons",
        "result": "Une vidéo finie et ses extraits pour les réseaux",
        "lead": "Vous parlez du projet. Nous nous occupons du reste.",
    },
]

# ---------- Question 2 : à quoi servira la vidéo ? ----------
TARIFFS = [
    {
        "code": "createur",
        "name": "Créateur",
        "who": "Jeunes créateurs, influenceurs, particuliers, étudiants",
        "rule": "Contenu personnel, publié sur vos propres comptes, sans marque ni commanditaire",
    },
    {
        "code": "entrepreneur",
        "name": "Entrepreneur",
        "who": "Commerçants, jeunes entreprises, coachs, formateurs, conférenciers",
        "rule": "La vidéo fait connaître ou vend votre propre activité",
    },
    {
        "code": "entreprise",
        "name": "Entreprise",
        "who": "Entreprises, ONG, projets, institutions",
        "rule": "La vidéo est commandée par une organisation, ou payée par une marque",
    },
    {
        "code": "partenaire",
        "name": "Partenaire",
        "who": "Agences événementielles et de communication",
        "rule": "Tarif Entreprise avec 20 % de remise (10 % sur All in One)",
    },
]

# Remise Partenaire appliquée au tarif Entreprise, selon la formule
PARTNER_DISCOUNT = {"espace": 20, "tournage": 20, "allinone": 10}

# ---------- Question 3 : quelle durée et combien de personnes ? ----------
INCLUDED_PEOPLE = 2          # 1 à 2 personnes à l'image comprises
MAX_PEOPLE = 5               # au-delà : sur devis
EXTRA_PERSON_PRICE = 10_000  # de la 3e à la 5e personne, par séance

DURATIONS = [
    {"code": "1h", "label": "1 heure", "hours": 1},
    {"code": "2h", "label": "2 heures", "hours": 2},
    {"code": "4h", "label": "Demi-journée (4 h)", "hours": 4},
    {"code": "8h", "label": "Journée (8 h)", "hours": 8},
]

# ---------- Formule Espace ----------
ESPACE_PRICES = {
    "1h": (20_000, 30_000, 50_000),
    "2h": (35_000, 55_000, 90_000),
    "4h": (60_000, 90_000, 150_000),
    "8h": (100_000, 150_000, 240_000),
}
ESPACE_INCLUDED = [
    "Un décor au choix, installé avant votre arrivée",
    "Plateau climatisé et lumière en place",
    "Une personne pour vous ouvrir et vous montrer le fonctionnement",
    "Une bouteille d'eau par participant",
]
ESPACE_NOT_INCLUDED = [
    "Caméras, micros et technicien : choisissez la formule Tournage",
    "Second décor dans la même séance : 10 000 FCFA",
]
ESPACE_NOTE = (
    "L'installation et le rangement font partie du temps réservé. Une caution remboursable de "
    "50 000 FCFA est demandée à l'entrée. Elle est rendue après vérification du plateau."
)

# ---------- Formule Tournage (par nombre de caméras) ----------
TOURNAGE_PRICES = {
    1: {
        "1h": (35_000, 50_000, 75_000),
        "2h": (60_000, 85_000, 130_000),
        "4h": (105_000, 145_000, 220_000),
        "8h": (180_000, 240_000, 360_000),
    },
    2: {
        "1h": (45_000, 65_000, 95_000),
        "2h": (75_000, 110_000, 165_000),
        "4h": (130_000, 185_000, 270_000),
        "8h": (220_000, 300_000, 430_000),
    },
    3: {
        "1h": (55_000, 80_000, 115_000),
        "2h": (90_000, 135_000, 200_000),
        "4h": (155_000, 220_000, 320_000),
        "8h": (260_000, 360_000, 500_000),
    },
}
TOURNAGE_NOTE = (
    "Compris : un décor installé, la lumière, un micro par personne jusqu'à deux, l'assistance technique, "
    "une boisson par participant et la copie des rushs sur votre support. Prévoyez un disque ou une clé "
    "d'au moins 128 Go. La séance démarre quand le plateau est prêt : notre temps de réglage n'est pas décompté."
)

# ---------- Formule All in One (selon la durée de la vidéo finie) ----------
ALL_IN_ONE = [
    {"code": "3", "label": "Jusqu'à 3 min", "included": "1 h de plateau, 1 caméra, 1 extrait",
     "prices": (65_000, 95_000, 150_000), "delivery": "3 jours ouvrés"},
    {"code": "7", "label": "De 3 à 7 min", "included": "1 h de plateau, 2 caméras, 2 extraits",
     "prices": (90_000, 135_000, 200_000), "delivery": "3 jours ouvrés"},
    {"code": "13", "label": "De 7 à 13 min", "included": "2 h de plateau, 2 caméras, 3 extraits",
     "prices": (120_000, 175_000, 280_000), "delivery": "5 jours ouvrés"},
    {"code": "26", "label": "De 13 à 26 min", "included": "2 h de plateau, 2 caméras, 4 extraits",
     "prices": (145_000, 215_000, 350_000), "delivery": "5 jours ouvrés"},
    {"code": "55", "label": "De 26 à 55 min", "included": "2 h de plateau, 3 caméras, 5 extraits",
     "prices": (180_000, 265_000, 450_000), "delivery": "7 jours ouvrés"},
]
ALL_IN_ONE_EXTRACT = (
    "Un extrait est une vidéo verticale de 30 à 60 secondes, prête pour WhatsApp, TikTok, Reels ou Shorts."
)
ALL_IN_ONE_STEPS = [
    ("On parle du projet.", "30 minutes d'échange pour fixer le message, le public et la durée."),
    ("On propose le décor.", "Vous le validez avant le jour du tournage."),
    ("On tourne.", "L'équipe vous guide, vous vous concentrez sur ce que vous dites."),
    ("On monte.", "Image, son, titres simples et votre logo."),
    ("On ajuste.", "Deux séries de corrections sont comprises."),
    ("On livre.", "La vidéo principale et ses extraits, par lien de téléchargement."),
]
DELIVERY_TIMES = [
    ("Jusqu'à 7 minutes", "3 jours ouvrés"),
    ("De 7 à 26 minutes", "5 jours ouvrés"),
    ("De 26 à 55 minutes", "7 jours ouvrés"),
]
EXPRESS_PERCENT = 30  # livraison en 24 à 48 h, après accord du monteur

# ---------- Packs ----------
PACKS = [
    {"name": "Premier Pas", "for": "Créateurs et particuliers",
     "content": "3 vidéos de 3 minutes maximum, tournées en une séance de 2 heures, 1 extrait par vidéo",
     "price": 150_000, "instead": 195_000},
    {"name": "Ma Marque en Vidéo", "for": "Commerçants et jeunes entrepreneurs",
     "content": "1 podcast vidéo de 7 à 13 minutes, 5 extraits, habillage à vos couleurs",
     "price": 200_000, "instead": 235_000},
    {"name": "Saison Podcast, Créateur", "for": "Créateurs et influenceurs",
     "content": "4 épisodes de 26 à 55 minutes sur un mois, 20 extraits",
     "price": 650_000, "instead": 720_000},
    {"name": "Saison Podcast, Expert", "for": "Coachs, formateurs, conférenciers",
     "content": "4 épisodes de 26 à 55 minutes sur un mois, 20 extraits",
     "price": 950_000, "instead": 1_060_000},
    {"name": "Formateur", "for": "Cours en ligne et programmes",
     "content": "6 modules de 7 à 13 minutes, tournés en une journée",
     "price": 750_000, "instead": 1_050_000},
    {"name": "La Voix de l'Entreprise", "for": "Entreprises, par mois",
     "content": "4 vidéos de 3 à 7 minutes, 8 extraits, engagement de 3 mois",
     "price": 680_000, "instead": 800_000},
    {"name": "Redevabilité", "for": "ONG et projets",
     "content": "1 film de 13 à 26 minutes, 3 témoignages de 3 minutes maximum, sous-titres en français, "
                "tournés en une journée au studio",
     "price": 700_000, "instead": 850_000},
]
PACKS_NOTE = (
    "Pour les packs Formateur et Redevabilité, la remise vient du tournage groupé sur une seule journée. "
    "Les images de terrain, les voix en langues nationales et les traductions font l'objet d'un devis."
)
PARTNER_PERKS = [
    "20 % de remise sur les tarifs Entreprise des formules Espace et Tournage",
    "10 % de remise sur la formule All in One au tarif Entreprise",
    "Carnet de 10 heures de tournage à 2 caméras : 700 000 FCFA HT au lieu de 950 000, valable 3 mois",
    "Marque blanche et interlocuteur unique",
]

# ---------- Options ----------
MAKEUP_PRICE = 15_000
SECOND_SET_PRICE = 10_000
OPTIONS = [
    ("Personne supplémentaire", "De la 3e à la 5e, par séance", "10 000"),
    ("Caméra supplémentaire", "Avec All in One, dans la limite de 3 caméras, par séance", "15 000"),
    ("Second décor", "Changement pendant la séance", "10 000"),
    ("Maquillage sur place", "Par personne, à réserver 48 heures avant", "15 000"),
    ("Extrait vertical", "30 à 60 secondes", "15 000"),
    ("Extrait sous-titré et habillé", "30 à 60 secondes", "20 000"),
    ("5 extraits simples", "Tirés du même tournage", "65 000"),
    ("10 extraits simples", "Tirés du même tournage", "120 000"),
    ("Sous-titres en français", "Vidéo jusqu'à 13 minutes", "10 000"),
    ("Sous-titres en français", "Vidéo de 13 à 55 minutes", "20 000"),
    ("Miniature YouTube", "À l'unité", "7 500"),
    ("Habillage graphique", "Titres et bandeaux à vos couleurs", "Dès 30 000"),
    ("Générique personnalisé", "Ouverture et fermeture", "Dès 40 000"),
    ("Animateur, direct, photo", "Selon le projet", "Sur devis"),
]
DRINKS = [
    ("Thé ou infusion Voxell, Made in Burkina, servi chaud ou frais", "1 000"),
    ("Café moulu", "1 000"),
    ("Café Nespresso", "1 500"),
    ("Cappuccino", "2 000"),
    ("Boisson fraîche", "1 000"),
]

# ---------- Exemples ----------
EXAMPLES = [
    ("Un jeune créateur veut tourner deux vidéos TikTok avec son téléphone",
     "Espace, 1 heure, tarif Créateur", 20_000),
    ("Une commerçante présente sa nouvelle collection",
     "All in One jusqu'à 3 min, tarif Entrepreneur (95 000), et maquillage (15 000)", 110_000),
    ("Un coach enregistre un épisode et le monte lui-même",
     "Tournage, 2 heures, 2 caméras, tarif Entrepreneur", 110_000),
    ("Une entreprise réunit quatre responsables pour son bilan",
     "All in One de 26 à 55 min, tarif Entreprise (450 000), et 2 personnes supplémentaires (20 000)", 470_000),
    ("Une agence filme les interviews de son client",
     "Tournage, demi-journée, 3 caméras, tarif Partenaire (320 000 moins 20 %)", 256_000),
]

# ---------- Réserver ----------
BOOKING_INFOS = [
    "La formule : Espace, Tournage ou All in One",
    "Le sujet et l'usage de la vidéo",
    "Le nombre de personnes à l'image",
    "La durée souhaitée et le décor repéré",
    "Le jour et l'heure, avec une seconde possibilité",
]

# ---------- Les règles du jeu ----------
SURCHARGE_PERCENT = 25  # dimanche, jours fériés et après 20 h
SURCHARGE_MIN_HOURS = 2
RULES = [
    ("Acompte", "50 % à la réservation. Le solde est réglé le jour de la séance pour Espace et Tournage, "
                "avant la livraison finale pour All in One."),
    ("Packs mensuels", "Réglés au début de chaque mois."),
    ("Dimanche, jours fériés et après 20 h", "Supplément de 25 %, 2 heures minimum."),
    ("Report", "Gratuit une fois, jusqu'à 48 heures avant la séance. Passé ce délai, l'acompte est conservé."),
    ("Retard", "Le temps réservé court à partir de l'heure prévue. Prévenez-nous : si le créneau suivant "
               "est libre, nous décalons."),
    ("Dépassement", "Par tranche de 30 minutes, à la moitié du tarif d'une heure de votre formule. "
                    "Pour All in One, le tarif Tournage s'applique."),
    ("Corrections", "Deux séries comprises avec All in One. Les suivantes, ou un changement de message "
                    "après validation, sont sur devis."),
    ("Conservation des fichiers", "30 jours après la livraison. Pensez à les sauvegarder."),
    ("Droits et images", "Vous restez responsable de vos propos, des musiques que vous apportez et de l'accord "
                         "des personnes filmées. Nous demandons votre autorisation avant de montrer un extrait."),
    ("Remises", "Les remises et les packs ne se cumulent pas."),
    ("Taxes", "Les prix sont hors taxes. La TVA s'ajoute au taux en vigueur lorsqu'elle s'applique."),
]

# ---------- Le studio ----------
STUDIO_FACTS = [
    ("Espace", "Plateau climatisé, traitement acoustique mural, éclairage en place"),
    ("Capacité", "1 à 5 personnes à l'image"),
    ("Image", "1 à 3 caméras selon la formule"),
    ("Son", "Micros sur bras, micro de table ou micro sur pied"),
    ("Accueil", "Boissons fraîches, café, thé et infusions Voxell, Made in Burkina"),
    ("Horaires", OPENING),
]


# ---------- Calculs ----------
def partner_price(enterprise_price, formula_code):
    """Tarif Partenaire : tarif Entreprise moins la remise de la formule."""
    return enterprise_price * (100 - PARTNER_DISCOUNT[formula_code]) // 100


def starting_prices():
    """Prix d'appel affichés sur les fiches des décors (tarif Créateur, le plus bas)."""
    return {
        "espace": ESPACE_PRICES["1h"][0],
        "tournage": TOURNAGE_PRICES[1]["1h"][0],
        "allinone": ALL_IN_ONE[0]["prices"][0],
    }


def calculator_data():
    """Données du calculateur, sérialisées en JSON dans la page Tarifs."""
    return {
        "tariffs": [{"code": t["code"], "name": t["name"]} for t in TARIFFS],
        "durations": DURATIONS,
        "espace": ESPACE_PRICES,
        "tournage": {str(cameras): prices for cameras, prices in TOURNAGE_PRICES.items()},
        "allinone": [{"code": row["code"], "label": row["label"], "included": row["included"],
                      "prices": row["prices"], "delivery": row["delivery"]} for row in ALL_IN_ONE],
        "partnerDiscount": PARTNER_DISCOUNT,
        "includedPeople": INCLUDED_PEOPLE,
        "maxPeople": MAX_PEOPLE,
        "extraPerson": EXTRA_PERSON_PRICE,
        "makeup": MAKEUP_PRICE,
        "surchargePercent": SURCHARGE_PERCENT,
        "surchargeMinHours": SURCHARGE_MIN_HOURS,
        "expressPercent": EXPRESS_PERCENT,
    }


TARIFF_INDEX = {"createur": 0, "entrepreneur": 1, "entreprise": 2, "partenaire": 2}


def estimate(formula, tariff, *, duration="1h", cameras=1, video="3", people=1,
             makeup=False, surcharge=False, express=False):
    """
    Estimation indicative d'une séance, selon les règles du catalogue.
    Même calcul que le calculateur de la page Tarifs (static/js/tarifs.js) : les deux sont
    vérifiés par les tests sur les exemples du catalogue.

    Retourne {"lines": [(libellé, montant)], "total": int} ou {"on_quote": True} au-delà de 5 personnes.
    """
    if people > MAX_PEOPLE:
        return {"on_quote": True, "lines": [], "total": None}

    index = TARIFF_INDEX[tariff]
    hours = {d["code"]: d["hours"] for d in DURATIONS}
    lines = []

    if formula in ("espace", "tournage"):
        if surcharge and hours[duration] < SURCHARGE_MIN_HOURS:
            duration = "2h"  # dimanche, jour férié ou après 20 h : 2 heures minimum
        table = ESPACE_PRICES if formula == "espace" else TOURNAGE_PRICES[cameras]
        base = table[duration][index]
    else:
        base = next(row for row in ALL_IN_ONE if row["code"] == video)["prices"][index]

    if tariff == "partenaire":
        base = partner_price(base, formula)
    lines.append(("Formule", base))

    extra = max(0, people - INCLUDED_PEOPLE)
    if extra:
        lines.append(("Personnes supplémentaires", extra * EXTRA_PERSON_PRICE))
    if makeup:
        lines.append(("Maquillage", people * MAKEUP_PRICE))
    if surcharge:
        lines.append(("Dimanche, jour férié ou après 20 h", base * SURCHARGE_PERCENT // 100))
    if express and formula == "allinone":
        lines.append(("Livraison express", base * EXPRESS_PERCENT // 100))

    return {"on_quote": False, "lines": lines, "total": sum(amount for _, amount in lines)}
