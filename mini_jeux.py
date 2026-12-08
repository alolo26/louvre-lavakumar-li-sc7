from utils import charger_fichier

def _charger_enigme(identifiant):
    for enigme in charger_fichier("enigmes.json"):
        if enigme["id"] == identifiant:
            return enigme
    return {}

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