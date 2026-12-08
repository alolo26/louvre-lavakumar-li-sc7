from utils import charger_fichier, trier
from personnages import VISITEURS, CODES


def choisir_indices(type_affaire):
    if type_affaire == "faux_vol":
        return ["I01", "I07", "I09", "I10"]
    liste = ["I01", "I02", "I03", "I04", "I05", "I06", "I07"]
    if type_affaire == "mise_en_scene":
        liste.append("I08")
    return liste


def _cibles(role, verite):
    implique = []
    innocente = []
    coupable = verite["coupable_principal"]
    complice = verite["complice"]
    piege = verite["innocente"]

    if role == "contournement_alarme" or role == "temoignage_contradictoire":
        if complice != None:
            implique.append(complice)
        elif coupable != None:
            implique.append(coupable)
    elif role == "empreinte_gants" or role == "chronologie_trou":
        if coupable != None:
            implique.append(coupable)
    elif role == "extrait_camera":
        if verite["type_affaire"] == "mise_en_scene":
            if piege != None:
                implique.append(piege)
        elif coupable != None:
            implique.append(coupable)
    elif role == "mise_en_scene":
        if piege != None:
            implique.append(piege)
    elif role == "alibi_solide":
        for personne in VISITEURS:
            if personne[0] != coupable and personne[0] != piege:
                innocente.append(personne[0])
    elif role == "faux_vol":
        for personne in VISITEURS:
            innocente.append(personne[0])

    return implique, innocente


def cartes_trouvees(detective, verite):
    toutes_les_cartes = charger_fichier("indices.json")
    cartes = []
    for code in detective["indices_trouves"]:
        for carte in toutes_les_cartes:
            if carte["id"] == code:
                implique, innocente = _cibles(carte["role"], verite)
                carte["implique"] = implique
                carte["innocente"] = innocente
                cartes.append(carte)
    return cartes


def analyser(detective, verite):
    scores = {}
    for code in verite["scores_de_base"]:
        scores[code] = verite["scores_de_base"][code]

    for carte in cartes_trouvees(detective, verite):
        for code in carte["implique"]:
            scores[code] = scores[code] + 15
        for code in carte["innocente"]:
            scores[code] = scores[code] - 20

    for code in scores:
        if scores[code] > 100:
            scores[code] = 100
        if scores[code] < 0:
            scores[code] = 0

    hypotheses = []
    for couple in trier(scores):
        nom = CODES[couple[0]]
        score = couple[1]
        if score >= 70:
            hypotheses.append("{} : très suspect — concentrez vos recherches.".format(nom))
        elif score >= 45:
            hypotheses.append("{} : suspect — à interroger en priorité.".format(nom))
        elif score <= 10:
            hypotheses.append("{} : quasiment innocenté.".format(nom))
    detective["hypotheses"] = hypotheses

    return scores


def afficher_cartes(detective, verite):
    for carte in cartes_trouvees(detective, verite):
        print("\n◈ " + carte["titre"])
        print(carte["texte"])


def afficher_scores(scores):
    print("\n--- Scores de suspicion (sur 100) ---")
    premier = True
    for couple in trier(scores):
        nom = CODES[couple[0]]
        if premier:
            print("{:<20} {:>3} ◄".format(nom, couple[1]))
            premier = False
        else:
            print("{:<20} {:>3}".format(nom, couple[1]))
