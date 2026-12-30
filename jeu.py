import random
import time
from utils import charger_fichier, ecrire_json, noter_au_journal, remplacer_rapport
from personnages import VISITEURS, EMPLOYES, CODES
from indices import choisir_indices, analyser, afficher_cartes, afficher_scores
from mini_jeux import enigme_logique, mots_cles, incoherence, horaires
from enquete import trouver_personne, interroger
from sauvegarde import verifier, charger, sauvegarder, effacer

TYPES_AFFAIRE = ["voleur_unique", "voleur_complice", "mise_en_scene", "faux_vol"]

POINTS_DENOUEMENT = {
    "affaire_resolue": 60,
    "coupable_trouve_complice_manquant": 30,
    "erreur_judiciaire": 10,
    "affaire_non_resolue": 5
}


def entrer():
    input("\nAppuyez sur Entrée pour continuer…")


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
        texte = str(objet["valeur_estimee"])
        montant = ""
        for i in range(len(texte)):
            if i > 0 and (len(texte) - i) % 3 == 0:
                montant = montant + " "
            montant = montant + texte[i]
        print("  • {} — {} — vitrine {}, {} — {} €".format(
            objet["id"], objet["nom"], objet["vitrine"], objet["emplacement"], montant))
        time.sleep(0.5)

    texte = str(verite["vol_au_depart"])
    total = ""
    for i in range(len(texte)):
        if i > 0 and (len(texte) - i) % 3 == 0:
            total = total + " "
        total = total + texte[i]
    print("\nValeur totale estimée : {} €".format(total))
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


def _chapitre6(detective, contexte, verite):
    print("\n" + "=" * 62)
    print("CHAPITRE 6 — ACCUSATION FINALE")
    print("=" * 62)
    time.sleep(1)
    if verite["type_affaire"] == "faux_vol":
        print("Un dernier rapport arrive des réserves du musée :")
        _relever_indice(detective, "I10", verite)
        afficher_cartes(detective, verite)

    scores = analyser(detective, verite)
    afficher_scores(scores)

    print("\nLe procureur attend votre mandat. Qui est le coupable ?")
    print("Codes : V01 à V07 — ou 'aucun' si vous pensez qu'il n'y a pas de vol.")
    code_accuse = None
    choisi = False
    while not choisi:
        saisie = input("Coupable (V01 à V07, ou 'aucun') : ").strip()
        if saisie.lower() == "aucun":
            choisi = True
        else:
            categorie, nom, role = trouver_personne(saisie.upper())
            if categorie == "visiteur":
                code_accuse = saisie.upper()
                choisi = True
            else:
                print("Code inconnu : choisissez un visiteur (V01 à V07) ou tapez 'aucun'.")

    code_complice = None
    if code_accuse != None:
        print("\nLe coupable a-t-il bénéficié d'un complice parmi le personnel ?")
        print("Codes : E01 à E05 — ou 'aucun' si le coupable a agi seul.")
        choisi = False
        while not choisi:
            saisie = input("Complice (E01 à E05, ou 'aucun') : ").strip()
            if saisie.lower() == "aucun":
                choisi = True
            else:
                categorie, nom, role = trouver_personne(saisie.upper())
                if categorie == "employe":
                    code_complice = saisie.upper()
                    choisi = True
                else:
                    print("Code inconnu : choisissez un employé (E01 à E05) ou tapez 'aucun'.")

    _conclure(detective, contexte, verite, code_accuse, code_complice)
    detective["chapitre"] = 7


def _conclure(detective, contexte, verite, code_accuse, code_complice):
    type_affaire = verite["type_affaire"]
    coupable = verite["coupable_principal"]
    complice = verite["complice"]
    piege = verite["innocente"]

    if type_affaire == "faux_vol":
        if code_accuse == None:
            denouement = "affaire_resolue"
        else:
            denouement = "erreur_judiciaire"
    elif code_accuse == None:
        denouement = "affaire_non_resolue"
    elif code_accuse != coupable:
        denouement = "erreur_judiciaire"
    elif complice != None:
        if code_complice == complice:
            denouement = "affaire_resolue"
        else:
            denouement = "coupable_trouve_complice_manquant"
    elif code_complice == None:
        denouement = "affaire_resolue"
    else:
        denouement = "erreur_judiciaire"

    detective["score"] = detective["score"] + POINTS_DENOUEMENT[denouement]

    nom_coupable = "aucun (le vol n'a jamais eu lieu)"
    if coupable != None:
        nom_coupable = CODES[coupable]
    nom_complice = "aucun"
    if complice != None:
        nom_complice = CODES[complice]
    nom_accuse = "aucun"
    if code_accuse != None:
        nom_accuse = CODES[code_accuse]
    nom_complice_accuse = "aucun"
    if code_complice != None:
        nom_complice_accuse = CODES[code_complice]

    print("\n" + "=" * 62)
    print("VERDICT")
    print("=" * 62)
    time.sleep(1)

    if denouement == "affaire_resolue":
        if type_affaire == "faux_vol":
            print("Votre intuition était la bonne : aucun bijou n'a quitté le musée.")
            print("Les quatre pièces sont retrouvées dans la réserve des galeries, hors")
            print("inventaire. L'affaire est close sans qu'aucun innocent soit inquiété.")
        else:
            if complice != None:
                print("Grâce à votre mandat, {} et son complice {} sont arrêtés.".format(nom_coupable, nom_complice))
            else:
                print("Grâce à votre mandat, {} est arrêté(e) : il (elle) avait agi seul(e).".format(nom_coupable))
            if type_affaire == "mise_en_scene":
                print("La vidéo truquée ne vous a pas trompé : {} est mis(e) hors de cause.".format(CODES[piege]))
            print("Les quatre bijoux sont retrouvés. L'affaire du Louvre est résolue.")
    elif denouement == "coupable_trouve_complice_manquant":
        print("{} est arrêté(e), mais son complice {} reste en liberté.".format(nom_coupable, nom_complice))
        if code_complice != None:
            print("Pire : {} est accusé(e) à tort à sa place.".format(nom_complice_accuse))
        print("Une partie des bijoux reste introuvable. L'enquête n'est qu'à moitié réussie.")
    elif denouement == "erreur_judiciaire":
        if type_affaire == "faux_vol":
            print("Vous faites arrêter {}, mais aucun vol n'a eu lieu : les bijoux".format(nom_accuse))
            print("dormaient dans la réserve. Un(e) innocent(e) a été inquiété(e) pour rien.")
        elif code_accuse != coupable:
            if code_accuse == piege:
                print("Vous êtes tombé(e) dans le piège de la vidéo truquée.")
            print("Vous faites arrêter {}, qui est innocent(e). Pendant ce temps, le".format(nom_accuse))
            print("véritable coupable, {}, disparaît avec les bijoux.".format(nom_coupable))
        else:
            print("{} est bien arrêté(e), mais vous accusez à tort {}".format(nom_coupable, nom_complice_accuse))
            print("de complicité : le coupable avait agi seul(e). L'erreur entache l'enquête.")
    else:
        print("Faute d'accusation, le parquet classe l'affaire sans suite.")
        print("{} n'est jamais inquiété(e) et les bijoux restent".format(nom_coupable))
        print("introuvables. L'affaire du Louvre restera non résolue.")

    print("\nType d'affaire réel : {}".format(type_affaire))
    print("Coupable réel : {}".format(nom_coupable))
    if complice != None:
        print("Complice réel : {}".format(nom_complice))
    if piege != None:
        print("Visiteur piégé : {}".format(CODES[piege]))
    print("Score final du détective : {}".format(detective["score"]))

    rapport = "RAPPORT FINAL D'ENQUÊTE — LE MYSTÈRE DU LOUVRE\n"
    rapport = rapport + "=" * 62 + "\n"
    rapport = rapport + "Date : {}\n".format(time.strftime("%d/%m/%Y %H:%M:%S"))
    rapport = rapport + "Détective : {}\n".format(detective["nom"])
    rapport = rapport + "Type d'affaire : {}\n".format(type_affaire)
    rapport = rapport + "Coupable réel : {}\n".format(nom_coupable)
    rapport = rapport + "Complice réel : {}\n".format(nom_complice)
    rapport = rapport + "Coupable désigné : {}\n".format(nom_accuse)
    rapport = rapport + "Complice désigné : {}\n".format(nom_complice_accuse)
    rapport = rapport + "Dénouement : {}\n".format(denouement)
    rapport = rapport + "Score final : {}\n".format(detective["score"])
    remplacer_rapport(rapport)
    noter_au_journal("Fin de l'enquête : {}, score final {}.".format(denouement, detective["score"]))

    print("\nRapport final enregistré dans data/rapport_final.txt")
    print("Journal de bord enregistré dans data/journal_enquete.txt")
    print("Merci d'avoir enquêté, Détective {}.".format(detective["nom"]))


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
        elif detective["chapitre"] == 6:
            _chapitre6(detective, contexte, verite)
        sauvegarder(detective, contexte, verite)

    effacer()