import random
import time
from utils import charger_fichier, ecrire_json, noter_au_journal
from personnages import VISITEURS, EMPLOYES, CODES
from indices import choisir_indices
from sauvegarde import verifier, charger, sauvegarder, effacer

TYPES_AFFAIRE = ["voleur_unique", "voleur_complice", "mise_en_scene", "faux_vol"]


def entrer():
    input("\nAppuyez sur Entrée pour continuer…")


def _formater_montant(montant):
    texte = str(montant)
    resultat = ""
    for i in range(len(texte)):
        if i > 0 and (len(texte) - i) % 3 == 0:
            resultat = resultat + " "
        resultat = resultat + texte[i]
    return resultat + " €"


def _generer_partie():
    type_affaire = random.choice(TYPES_AFFAIRE)

    codes_visiteurs = []
    for personne in VISITEURS:
        codes_visiteurs.append(personne[0])
    codes_employes = []
    for personne in EMPLOYES:
        codes_employes.append(personne[0])

    coupable = None
    complice = None
    innocente = None
    if type_affaire != "faux_vol":
        coupable = random.choice(codes_visiteurs)
    if type_affaire == "voleur_complice":
        complice = random.choice(codes_employes)
    if type_affaire == "mise_en_scene":
        autres_visiteurs = []
        for code in codes_visiteurs:
            if code != coupable:
                autres_visiteurs.append(code)
        innocente = random.choice(autres_visiteurs)

    scores_de_base = {}
    for code in codes_visiteurs + codes_employes:
        scores_de_base[code] = random.randint(5, 30)

    vol_au_depart = 0
    for objet in charger_fichier("objets_voles.json"):
        vol_au_depart = vol_au_depart + objet["valeur_estimee"]

    verite = {
        "coupable_principal": coupable,
        "complice": complice,
        "type_affaire": type_affaire,
        "innocente": innocente,
        "vol_au_depart": vol_au_depart,
        "scores_de_base": scores_de_base
    }
    ecrire_json(verite, "verite_partie.json")
    return verite


def _afficher_etat(detective, verite):
    print("\n--- État de l'enquête — Chapitre {} ---".format(detective["chapitre"]))
    print("Score du détective : {}".format(detective["score"]))
    noms = []
    for code in detective["suspects_identifies"]:
        noms.append(CODES[code])
    print("Suspects identifiés ({}/{}) : {}".format(len(noms), len(VISITEURS), ", ".join(noms)))
    indices = detective["indices_trouves"]
    total = len(choisir_indices(verite["type_affaire"]))
    print("Indices trouvés ({}/{}) : {}".format(len(indices), total, ", ".join(indices)))


def _chapitre1(detective, contexte, verite):
    print("\n" + "=" * 62)
    print("CHAPITRE 1 — DÉCOUVERTE DU VOL")
    print("=" * 62)
    time.sleep(1)
    print("Paris, 8 h 05. Une nuit froide de mars vient de s'achever.")
    print("Le téléphone sonne : le directeur du musée du Louvre est au bout du fil.")
    print("« Détective {}, il faut venir immédiatement ! Cette nuit, la Galerie".format(detective["nom"]))
    print("d'Apollon a été dérobée. Quatre pièces majeures ont disparu »")
    time.sleep(1)
    print("\nListe des pièces disparues :")
    for objet in charger_fichier("objets_voles.json"):
        print("  • {} — {} — vitrine {}, {} — {}".format(
            objet["id"], objet["nom"], objet["vitrine"],
            objet["emplacement"], _formater_montant(objet["valeur_estimee"])))
        time.sleep(0.5)
    print("\nValeur totale estimée : {}".format(_formater_montant(verite["vol_au_depart"])))
    print("\nVous gagnez la Galerie d'Apollon : quatre vitrines vides, un sas d'alarme")
    print("neutralisé, et un personnel sous le choc. L'enquête commence.")
    noter_au_journal("Chapitre 1 terminé : découverte du vol de quatre bijoux.")
    detective["chapitre"] = 2
    entrer()


def debuter_enquete(detective):
    reprise = False
    if verifier():
        reponse = input("Une enquête sauvegardée existe. La reprendre ? (oui/non) : ").strip().lower()
        while reponse != "oui" and reponse != "non":
            reponse = input("Répondez par 'oui' ou 'non' : ").strip().lower()
        if reponse == "oui":
            reprise = True

    if reprise:
        detective, contexte, verite = charger()
        print("\nReprise de l'enquête du détective {}.".format(detective["nom"]))
        _afficher_etat(detective, verite)
        noter_au_journal("Reprise de l'enquête au chapitre {}.".format(detective["chapitre"]))
    else:
        verite = _generer_partie()
        contexte = {"interroges": []}
        noter_au_journal("Nouvelle enquête ouverte par le détective {}.".format(detective["nom"]))

    while detective["chapitre"] <= 6:
        if detective["chapitre"] == 1:
            _chapitre1(detective, contexte, verite)
        else:
            print("\nLe chapitre {} n'est pas encore disponible.".format(detective["chapitre"]))
            return
        sauvegarder(detective, contexte, verite)

    effacer()