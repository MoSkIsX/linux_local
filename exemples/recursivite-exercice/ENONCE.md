# Exercice : quatre fonctions récursives

Écrire dans la classe `ExerciceRecursif` les méthodes **récursives** (sans boucle) :

1. `int nombreDeChiffres(int n)` : nombre de chiffres de `n` (n ≥ 0). `nombreDeChiffres(0)` vaut 1, `nombreDeChiffres(4052)` vaut 4.
2. `int sommeDesChiffres(int n)` : `sommeDesChiffres(4052)` vaut 11.
3. `String inverser(String s)` : `inverser("java")` vaut `"avaj"`.
4. `int maximum(int[] t, int i)` : plus grande valeur entre l'indice `i` et la fin (tableau non vide).

Pour chaque méthode, indiquer en commentaire le **cas de base**, la **progression** et la **complexité**.

Conseils : pour les chiffres, `n % 10` donne le dernier chiffre et `n / 10` retire le dernier chiffre.

La correction est dans `src/ExerciceRecursif.java` ; les tests dans `src/TestsExercice.java`.
