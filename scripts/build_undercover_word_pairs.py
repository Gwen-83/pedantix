#!/usr/bin/env python3
"""Construire la banque simple et lisible de mots Undercover."""

import itertools
import json
import random
import re
import unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "app" / "data" / "undercover_word_pairs.json"
PAIR_COUNT = 4_000

THEMES = {
    "fruits": "pomme poire peche fraise framboise cerise raisin melon orange citron banane ananas kiwi mangue prune abricot",
    "legumes": "carotte pomme terre tomate courgette concombre aubergine poivron salade radis navet chou brocoli epinard haricot lentille",
    "animaux": "chat chien cheval lapin loup renard ours lion tigre singe elephant girafe zbre cerf panda",
    "oiseaux": "aigle pigeon pie corbeau hibou chouette moineau perroquet canard oie cygne hirondelle autruche poule coq",
    "poissons": "requin baleine dauphin saumon thon truite crevette homard crabe poulpe seiche meduse carpe sardine cabillaud",
    "insectes": "abeille guepe fourmi papillon moustique mouche libellule scarabee criquet cafard termite chenille araignee",
    "maison": "porte fenetre mur toit sol plafond escalier garage grenier cave balcon terrasse",
    "pieces": "chambre cuisine salon salle bain bureau entree couloir cellier terrasse jardin garage cave grenier",
    "meubles": "table chaise lit armoire canape bureau banc etagere commode tabouret buffet console fauteuil",
    "cuisine": "poele casserole marmite plaque four frigo micro couteau cuillere fourchette assiette verre tasse",
    "vetements": "pantalon chemise jupe robe veste manteau pull short chaussette chaussure botte bonnet echarpe gant",
    "accessoires": "montre sac ceinture lunettes bracelet collier boucle chapeau casquette cravate parapluie porte cle",
    "corps": "tete bras jambe main pied dos ventre poitrine epaule coude poignet genou cheville nez bouche",
    "visage": "front sourcil cil oeil joue nez bouche menton oreille dent langue levre moustache barbe",
    "famille": "pere mere fils fille frere soeur oncle tante cousin neveu grandmere grandpere bebe maman papa",
    "metiers": "docteur infirmier prof boulanger boucher fermier policier pompier maitre pilote chauffeur architecte avocat",
    "ecole": "classe eleve prof devoir livre cahier crayon stylo gomme regle tableau craie examen",
    "outils": "marteau tournevis pince scie rabot foret cle meche perceuse echelle niveau colle ruban clou vis",
    "vehicules": "voiture camion bus train metro tram velo moto avion bateau scooter taxi autocar fourgon",
    "routes": "route rue avenue chemin piste autoroute pont tunnel carrefour rond virage trottoir passage",
    "transport": "gare aeroport port metro train avion bus bateau velo taxi bagage billet ticket quai",
    "nature": "foret montagne vallee riviere lac ocean mer ile plage desert prairie colline campagne",
    "paysages": "volcan falaise grotte cascade prairie champ foret jungle desert glacier dune oasis toundra",
    "mer": "plage sable vague coquillage port peche bateau phare ancre corde voile marin ecume",
    "plantes": "arbre fleur herbe buisson mousse rose tulipe jasmin lierre sapin chene bouleau bambou cactus",
    "fleurs": "rose tulipe marguerite lys orchidée jasmin tournesol coquelicot violette lavande jonquille lilas",
    "couleurs": "rouge bleu vert jaune orange violet rose noir blanc gris marron beige dore argent turquoise",
    "temps": "heure minute seconde jour soir matin midi nuit semaine mois an saison printemps ete automne hiver",
    "meteo": "soleil lune nuage pluie neige vent orage éclair tonnerre grele froid chaleur",
    "sports": "foot rugby tennis basket volley golf natation course velo ski boxe judo danse escalade",
    "sport_objets": "ballon raquette filet but balle baton casque maillot chausson gant",
    "jeux": "cartes des dames echecs loto puzzle sudoku domino billes cerfvolant lego",
    "musique": "chant flute guitare piano violon batterie trompette tambour saxophone harpe accord melodie rythme",
    "media": "radio tele journal revue livre magazine film serie pub musique chanson photo video",
    "cinema": "film acteur actrice scene ecran camera son image genre comedie drame cartoon",
    "livres": "roman conte recit poesie bd journal page ligne mot phrase titre auteur chapitre librairie",
    "manger": "soupe pain fromage viande poisson riz pate legume fruit dessert gateau biscuit cafe chocolat",
    "boissons": "eau jus lait cafe the chocolat soda limonade vin biere sirop cocktail",
    "restaurant": "table menu carte serveur addition plat verre couteau assiette nappe cuisine chef salle",
    "magasins": "boulangerie boucherie librairie fleuriste marche supermarche pharmacie bijouterie kiosque boutique",
    "argent": "prix somme billet piece taxe salaire argent compte banque carte tire caisse portefeuille",
    "emotion": "joie tristesse peur colere surprise honte amour jalousie envie calme plaisir stress detente",
    "caractere": "gentil calme joyeux triste courageux timide malin sage fou simple discret fier patient",
    "actions": "manger boire dormir marcher courir sauter lancer attraper ouvrir fermer lire écrire parler",
    "gestes": "taper toucher saisir serrer caresser frapper pousser tirer porter tenir lever baisser",
    "voyage": "valise billet passeport carte plan hotel tente guide voyage bagage depart arrivee chambre",
    "pays": "france espagne italie allemagne angleterre portugal suisse belgique canada maroc tunisie japon chine",
    "villes": "ville village rue place gare port stade marche mairie theatre musee cinema parc ecole",
    "batiments": "maison immeuble tour pont usine hotel hopital bureau mairie eglise gare musee stade chateau",
    "numerique": "ordinateur clavier souris ecran telephone tablette reseau internet jeu photo video cable chargeur",
    "formes": "rond carre triangle rectangle ovale ligne point courbe cube boule pyramide etoile coeur",
    "matieres": "bois metal verre plastique papier carton tissu cuir pierre laine coton sable terre",
    "jardinage": "terre plante fleur arbre pelle râteau arrosoir pot graines feuille branche racine jardin",
    "nettoyage": "balai brosse eponge chiffon savon eau seau aspirateur serpillere torchon lessive pinceau",
    "nourriture": "baguette croissant sandwich pizza burger salade soupe riz pates omelette fromage yaourt gateau",
    "sportif": "courir nager jouer lancer sauter boxer grimper skier patiner pedaler tirer frapper gagner",
    "corps_animaux": "patte queue aile plume bec fourrure peau corne sabot criniere museau griffes nageoire",
    "barbecue": "feu charbon grille brochette saucisse merguez viande salade pain tomate pierre",
    "fete": "gateau cadeau musique danse ballon invitation ami chandelle joie repas photo robe chapeau",
}


def normalize(word: str) -> str:
    return "".join(
        character
        for character in unicodedata.normalize("NFKD", word.lower())
        if not unicodedata.combining(character)
    ).replace(" ", "")


def build_pairs() -> list[list[str]]:
    pairs: set[tuple[str, str]] = set()
    for words_text in THEMES.values():
        words = sorted(set(normalize(word) for word in words_text.split()))
        for first, second in itertools.combinations(words, 2):
            if len(first) < 3 or len(second) < 3:
                continue
            if re.fullmatch(r"[a-z]{3,18}", first) is None:
                continue
            if re.fullmatch(r"[a-z]{3,18}", second) is None:
                continue
            if first.rstrip("s") == second.rstrip("s"):
                continue
            common_prefix = 0
            for left, right in zip(first, second):
                if left != right:
                    break
                common_prefix += 1
            if common_prefix < 4:
                pairs.add((first, second))

    if len(pairs) < PAIR_COUNT:
        raise ValueError(
            f"Expected at least {PAIR_COUNT} distinct themed pairs, found {len(pairs)}."
        )
    selected = sorted(pairs)
    random.Random(20261207).shuffle(selected)
    return [list(pair) for pair in selected[:PAIR_COUNT]]


if __name__ == "__main__":
    OUTPUT.write_text(
        json.dumps(build_pairs(), ensure_ascii=False, separators=(",", ":")) + "\n",
        encoding="utf-8",
    )
    print(f"Wrote {PAIR_COUNT:,} simple themed word pairs to {OUTPUT}")
