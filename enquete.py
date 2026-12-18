import random
from utils import charger_fichier
from personnages import VISITEURS, EMPLOYES


def trouver_personne(code):
    for personne in VISITEURS:
        if personne[0] == code:
            return ("visiteur", personne[1], personne[2])
    for personne in EMPLOYES:
        if personne[0] == code:
            return ("employe", personne[1], personne[2])
    return (None, None, None)


def interroger(detective, code, verite, contexte):
    categorie, nom, role = trouver_personne(code)
    if categorie == None:
        print("Aucune personne ne correspond au code {}.".format(code))
        return

    fiche = {}
    for personne in charger_fichier("temoignages.json"):
        if personne["code"] == code:
            fiche = personne

    implique = False
    if code == verite["coupable_principal"] or code == verite["complice"]:
        implique = True

    if implique:
        declaration = random.choice(fiche["coupable"])
        nerveux = True
    else:
        declaration = random.choice(fiche["innocent"])
        nerveux = False

    if random.randint(1, 10) <= 3:
        nerveux = not nerveux

    print("\nVous interrogez {}, {} (présent(e) hier soir).".format(nom, role))
    print("{} déclare : « {} »".format(nom, declaration))
    if nerveux:
        print("(Micro-attitude : le témoin est nerveux, évite votre regard et hésite.)")
    else:
        print("(Micro-attitude : le témoin est calme et répond avec précision.)")

    if code not in contexte["interroges"]:
        contexte["interroges"].append(code)
        detective["score"] = detective["score"] + 5

    if categorie == "visiteur":
        if code not in detective["suspects_identifies"]:
            detective["suspects_identifies"].append(code)