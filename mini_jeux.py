from utils import charger_fichier

def _charger_enigme(identifiant):
    for enigme in charger_fichier("enigmes.json"):
        if enigme["id"] == identifiant:
            return enigme
    return {}


def _normaliser(texte):
    texte = texte.strip().lower()
    accents = [("à", "a"), ("â", "a"),
               ("é", "e"), ("è", "e"), ("ê", "e"), ("ë", "e"),
               ("î", "i"), ("ï", "i"),
               ("ô", "o"),
               ("ù", "u"), ("û", "u"),
               ("ç", "c")]
    for couple in accents:
        texte = texte.replace(couple[0], couple[1])
    return texte


def enigme_logique(detective):
    enigme = _charger_enigme("E01")
    print("\n--- ÉNIGME LOGIQUE ---")
    print(enigme["question"])
    tentatives = 3
    while tentatives > 0:
        code = input("Code (3 chiffres) : ").strip()
        if code == enigme["reponse"]:
            print("Bien vu ! Le voyant passe au vert.")
            detective["score"] = detective["score"] + 10
            return True
        tentatives = tentatives - 1
        if tentatives > 0:
            print("Code refusé ({} tentative(s) restante(s)). Indice : {}".format(tentatives, enigme["indice"]))
    print("Code refusé. Trois échecs : vous forcez la porte avec un pied-de-biche (-10 points).")
    detective["score"] = detective["score"] - 10
    return False


def mots_cles(detective):
    enigme = _charger_enigme("E02")
    print("\n--- RECHERCHE DE MOTS-CLÉS ---")
    print("Contenu du registre (clé USB trouvée dans le bureau de la sécurité) :")
    print("« {} »".format(enigme["texte"]))
    print("Quel mot-clé revient le plus souvent dans ce registre ?")
    bonne_reponse = _normaliser(enigme["reponse"])
    tentatives = 3
    while tentatives > 0:
        reponse = input("Mot-clé : ")
        if _normaliser(reponse) == "":
            print("Veuillez saisir un mot.")
        elif _normaliser(reponse) == bonne_reponse:
            print("Exact. Ce détail confirme plusieurs présences.")
            detective["score"] = detective["score"] + 10
            return True
        else:
            detective["score"] = detective["score"] - 2
            tentatives = tentatives - 1
            if tentatives > 0:
                print("Ce n'est pas le bon mot (-2 points, {} tentative(s) restante(s)). Indice : {}".format(tentatives, enigme["indice"]))
    print("Trois erreurs. La bonne réponse était : « {} ».".format(enigme["reponse"]))
    return False


def incoherence(detective, verite):
    enigme = _charger_enigme("E03")
    version = {}
    for v in enigme["versions"]:
        if v["type"] == verite["type_affaire"]:
            version = v
    if version == {}:
        return False

    print("\n--- DÉTECTION D'INCOHÉRENCES ---")
    print(version["question"])
    lettres = []
    for lettre in version["choix"]:
        print("{}. {}".format(lettre, version["choix"][lettre]))
        lettres.append(lettre)
    texte_choix = ", ".join(lettres[:-1]) + " ou " + lettres[-1]

    tentatives = 3
    while tentatives > 0:
        choix = input("Votre choix ({}) : ".format(texte_choix)).strip().upper()
        if choix not in lettres:
            print("Choix invalide : répondez par {}.".format(texte_choix))
        elif choix == version["bonne_reponse"]:
            print("Incohérence identifiée : vous savez désormais interpréter ces éléments.")
            detective["score"] = detective["score"] + 10
            return True
        else:
            detective["score"] = detective["score"] - 3
            tentatives = tentatives - 1
            if tentatives > 0:
                print("Ce n'est pas la bonne interprétation (-3 points, {} tentative(s) restante(s)).".format(tentatives))
    bonne = version["bonne_reponse"]
    print("Trois erreurs. La bonne réponse était : {}. {}".format(bonne, version["choix"][bonne]))
    return False