from utils import charger_fichier

def _lire_personnages(nom_fichier):
    donnees = charger_fichier(nom_fichier)
    liste = []
    for personne in donnees :
        liste.append((personne["code"], personne["nom"], personne["role"]))
    return tuple(liste)

VISITEURS = _lire_personnages("visiteurs.json")
EMPLOYES = _lire_personnages("employes.json")

CODES = {}
for personne in VISITEURS:
    CODES[personne[0]] = personne[1]
for personne in EMPLOYES:
    CODES[personne[0]] = personne[1]