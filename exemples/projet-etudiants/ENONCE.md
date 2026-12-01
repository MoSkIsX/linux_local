# Mini-projet : promotion d'étudiants

Ce projet réunit plusieurs notions :

| Fichier | Notions |
|---|---|
| `src/ecole/Etudiant.java` | record, constructeur compact (validation), méthode, Comparator constants |
| `src/ecole/Promotion.java` | encapsulation, `Iterable<Etudiant>`, itérateur filtrant, tri, recherche **dichotomique récursive** |
| `src/app/Main.java` | packages et imports, lecture du fichier `etudiants.csv`, affichages |
| `src/app/TestsPromotion.java` | tests sans bibliothèque (OK / ÉCHEC) |

Le fichier `etudiants.csv` est lu depuis la racine du projet (dossier de travail du programme).

Pistes d'extension (à faire avec l'IA ou à la main) :
1. Ajouter `moyenneParGroupe()` qui renvoie une `Map<String, Double>`.
2. Ajouter un itérateur `admis()` (moyenne ≥ 10) en réutilisant `filtre(...)`.
3. Trier par groupe, puis par moyenne décroissante.
