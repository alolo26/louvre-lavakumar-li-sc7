import random
import time
from utils import charger_fichier, ecrire_json, noter_au_journal
from personnages import VISITEURS, EMPLOYES, CODES
from indices import choisir_indices, analyser, afficher_cartes, afficher_scores
from mini_jeux import enigme_logique, mots_cles, incoherence, horaires
from enquete import trouver_personne, interroger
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
    print("d'Apollon a été cambriolée. Quatre pièces majeures ont disparu ! »")
    time.sleep(1)
    print("\nListe des pièces disparues :")
    for objet in charger_fichier("objets_voles.json"):
        print("  • {} — {} — vitrine {}, {} — {}".format(
            objet["id"], objet["nom"], objet["vitrine"],
            objet["emplacement"], _formater_montant(objet["valeur_estimee"])))
        time.sleep(0.5)
    print("\nValeur totale estimée : {}".format(_formater_montant(verite["vol_au_depart"])))
    print("\nVous rejoignez la Galerie d'Apollon : quatre vitrines vides, un sas d'alarme")
    print("neutralisé, et un personnel sous le choc. L'enquête commence.")
    noter_au_journal("Chapitre 1 terminé : découverte du vol de quatre bijoux.")
    detective["chapitre"] = 2
    entrer()


def _relever_indice(detective, code, verite):
    if code in choisir_indices(verite["type_affaire"]):
        if code not in detective["indices_trouves"]:
            detective["indices_trouves"].append(code)
            print("[+ Indice {} ajouté à votre dossier]".format(code))


def _chapitre2(detective, contexte, verite):
    print("\n" + "=" * 62)
    print("CHAPITRE 2 — INSPECTION DE LA SCÈNE")
    print("=" * 62)
    time.sleep(1)
    vitrines = []
    for objet in charger_fichier("objets_voles.json"):
        vitrines.append(objet["vitrine"])
    print("La scène est bouclée, rubalises déployées. Vous examinez les vitrines :")
    print("les serrures {} présentent des micro-rayures récentes,".format(", ".join(vitrines)))
    print("et le système d'alarme a été neutralisé de 23 h 52 à 00 h 01.")
    time.sleep(1)
    _relever_indice(detective, "I01", verite)
    print("\nSeule une personne connaissant le code de maintenance a pu agir ainsi.")
    print("Le directeur vous confie les accès : « Ouvrez la salle des caméras pour")
    print("consulter les enregistrements de la nuit. »")
    time.sleep(1)
    reussite = enigme_logique(detective)
    if reussite:
        print("\nLa salle des caméras est ouverte grâce au code.")
        noter_au_journal("Chapitre 2 : alarme neutralisée (I01), salle des caméras ouverte avec le code.")
    else:
        print("\nLa porte cède : la salle des caméras est ouverte.")
        noter_au_journal("Chapitre 2 : alarme neutralisée (I01), salle des caméras forcée.")
    print("Les images sont copiées ; leur analyse demandera quelques heures")
    print("(elle sera disponible au chapitre 4).")
    detective["chapitre"] = 3
    entrer()


def _chapitre3(detective, contexte, verite):
    print("\n" + "=" * 62)
    print("CHAPITRE 3 — INTERROGATOIRES")
    print("=" * 62)
    time.sleep(1)
    print("Sept visiteurs étaient présents au musée durant la nuit :")
    for personne in VISITEURS:
        print("  {} — {} ({})".format(personne[0], personne[1], personne[2]))
    print("\nCinq employés étaient de service :")
    for personne in EMPLOYES:
        print("  {} — {} ({})".format(personne[0], personne[1], personne[2]))
    print("\nInterrogez les personnes une à une. Tapez un code (V01 à V07, E01 à")
    print("E05), 'aide' pour rappeler la liste, ou 'suite' pour passer au chapitre")
    print("suivant.")

    termine = False
    while not termine:
        saisie = input("\nCode : ").strip()
        if saisie.lower() == "suite":
            termine = True
        elif saisie.lower() == "aide":
            print("Visiteurs : V01 à V07. Employés : E01 à E05.")
        else:
            code = saisie.upper()
            categorie, nom, role = trouver_personne(code)
            if categorie == None:
                print("Code inconnu. Tapez 'aide' pour afficher les codes disponibles.")
            else:
                interroger(detective, code, verite, contexte)

    print("\nAvant de quitter le musée, un gardien vous remet le registre de nuit")
    print("retrouvé sur une clé USB dans le bureau de la sécurité.")
    _relever_indice(detective, "I03", verite)
    reussite = mots_cles(detective)
    if reussite:
        _relever_indice(detective, "I04", verite)
    else:
        print("Le registre reste inexploitable : vous n'en tirez rien de plus.")
    if "I05" in choisir_indices(verite["type_affaire"]):
        print("\nEn recoupant les déclarations, vous repérez une contradiction nette.")
        _relever_indice(detective, "I05", verite)

    if reussite:
        resultat = "réussi"
    else:
        resultat = "échoué"
    noter_au_journal("Chapitre 3 : {} personne(s) interrogée(s), mini-jeu des mots-clés {}.".format(len(contexte["interroges"]), resultat))
    detective["chapitre"] = 4
    entrer()


def _chapitre4(detective, contexte, verite):
    print("\n" + "=" * 62)
    print("CHAPITRE 4 — ANALYSE DES INDICES")
    print("=" * 62)
    time.sleep(1)
    print("Le laboratoire et le service vidéo rendent leurs conclusions :")
    nombre_avant = len(detective["indices_trouves"])
    _relever_indice(detective, "I02", verite)
    _relever_indice(detective, "I06", verite)
    if verite["type_affaire"] == "mise_en_scene":
        _relever_indice(detective, "I08", verite)
    if len(detective["indices_trouves"]) == nombre_avant:
        print("Leurs analyses n'apportent aucun élément nouveau.")
    time.sleep(1)

    afficher_cartes(detective, verite)
    time.sleep(1)

    print("\nUn détail vous chiffonne dans le dossier. Examinez les incohérences.")
    reussite = incoherence(detective, verite)

    print("\nVous confrontez chaque indice aux emplois du temps : les scores de")
    print("suspicion évoluent.")
    scores = analyser(detective, verite)
    afficher_scores(scores)

    if reussite:
        resultat = "identifiée"
    else:
        resultat = "non identifiée"
    noter_au_journal("Chapitre 4 : analyse de {} indice(s), incohérence {}.".format(len(detective["indices_trouves"]), resultat))
    detective["chapitre"] = 5
    entrer()


def _chapitre5(detective, contexte, verite):
    print("\n" + "=" * 62)
    print("CHAPITRE 5 — RECONSTITUTION CHRONOLOGIQUE")
    print("=" * 62)
    time.sleep(1)
    print("Les journaux techniques de la nuit sont enfin exploitables.")
    print("Reconstituez le déroulé des faits pour comprendre la mécanique du vol.")
    reussite = horaires(detective)

    if reussite:
        _relever_indice(detective, "I07", verite)
        if verite["type_affaire"] == "faux_vol":
            _relever_indice(detective, "I09", verite)
    else:
        print("\nLa chronologie reste floue : aucun nouvel indice n'est relevé.")
    time.sleep(1)

    afficher_cartes(detective, verite)

    if reussite:
        resultat = "reconstituée"
    else:
        resultat = "non reconstituée"
    noter_au_journal("Chapitre 5 : chronologie de la nuit {}, {} indice(s) au dossier.".format(resultat, len(detective["indices_trouves"])))
    detective["chapitre"] = 6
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
        elif detective["chapitre"] == 2:
            _chapitre2(detective, contexte, verite)
        elif detective["chapitre"] == 3:
            _chapitre3(detective, contexte, verite)
        elif detective["chapitre"] == 4:
            _chapitre4(detective, contexte, verite)
        elif detective["chapitre"] == 5:
            _chapitre5(detective, contexte, verite)
        else:
            print("\nLe chapitre {} n'est pas encore disponible.".format(detective["chapitre"]))
            return
        sauvegarder(detective, contexte, verite)

    effacer()