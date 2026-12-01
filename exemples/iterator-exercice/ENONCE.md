# Exercice : pile chaînée itérable et itérateur filtrant

**Partie 1.** Écrire `Pile<T>` avec des maillons chaînés (classe interne `Maillon` : une valeur et un lien `suivant`) :
`empiler(T)`, `depiler()` (lève `NoSuchElementException` si vide), `sommet()`, `estVide()`, `taille()`.
La pile doit implémenter `Iterable<T>` : le for-each parcourt **du sommet vers le bas** sans modifier la pile.

**Partie 2.** Écrire `Filtre<T> implements Iterator<T>` qui reçoit un itérateur source et un `Predicate<T>`
et ne renvoie que les éléments qui vérifient le prédicat.

Difficulté : `hasNext()` doit savoir s'il **reste** un élément valide. Technique : chercher
le prochain élément valide à l'avance et le garder en réserve (« lecture anticipée »).

Correction : `src/Pile.java`, `src/Filtre.java` ; tests : `src/TestsPile.java`.

Complexités : `empiler`, `depiler`, `sommet` en O(1) ; parcours complet en O(n) ; mémoire O(n) pour la pile, O(1) pour un itérateur.
