import time
from jeu import debuter_enquete

def titre():
    print("=" * 62)
    print("                  LE MYSTÈRE DU LOUVRE")
    print("            Enquête policière interactive")
    print("=" * 62)
    print("Paris, une nuit de mars. Quatre bijoux ont disparu")
    print("de la Galerie d'Apollon. Le musée fait appel à vous.")
    print("=" * 62)

def main():
    nom = input("Entrez votre nom, Détective : ").strip()
    while nom == "" :
        nom = input("Le nom ne peut pas être vide. Entrez votre nom : ").strip()
    detective = {
        "nom" : nom,
        "chapitre" : 1,
        "score" : 0,
        "suspects_identifies" : [],
        "indices_trouves" : []
    }
    titre()
    time.sleep(1)
    print("A vous de jouer, Détective {} ! L'enquête commence...".format(nom))
    time.sleep(1)
    debuter_enquete(detective)

if __name__ == '__main__':
    main()