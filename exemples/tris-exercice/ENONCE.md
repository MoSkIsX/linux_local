# Exercice : tri par insertion générique

On dispose du record `Joueur(String nom, int score)`.

1. Écrire `static <T> void insertion(T[] t, Comparator<? super T> ordre)` qui trie le tableau **en place** par insertion.
2. Écrire `static <T> boolean estTrie(T[] t, Comparator<? super T> ordre)`.
3. Trier un tableau de joueurs **déjà rangés par nom** selon le score **décroissant**.
   Vérifier qu'à score égal, les joueurs restent dans l'ordre alphabétique : c'est la **stabilité**.
4. Donner la complexité du tri dans le meilleur et le pire cas.

Indice : dans la boucle `while`, il faut décaler tant que l'élément de gauche est **strictement** plus grand ;
avec « plus grand ou égal », le tri ne serait plus stable.

Correction : `src/TriGenerique.java`. Tests : `src/TestsTriGenerique.java`.

**Réponse à la question 4** : meilleur cas (tableau déjà trié) n − 1 comparaisons, O(n) ;
pire cas (ordre inverse) n(n − 1)/2 comparaisons, O(n²). Mémoire auxiliaire O(1).
