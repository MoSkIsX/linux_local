# ★ Récursivité

Mots-clés : récursif, récursivité, cas de base, pile d'appels, StackOverflowError, factorielle, somme, dichotomie, fibonacci, mémorisation, itératif

## L'essentiel

Une méthode **récursive** s'appelle elle-même sur un problème **plus petit**.
Elle a toujours deux parties :

1. **Cas de base** : un cas simple résolu directement, **sans** appel récursif.
2. **Cas récursif** : un appel sur une donnée **qui se rapproche** du cas de base (n − 1, n / 2, indice + 1, sous-tableau…).

Si le cas de base n'est jamais atteint, les appels s'empilent jusqu'au `StackOverflowError`.

```java
static long factorielle(int n) {
    if (n == 0) {
        return 1;                    // cas de base
    }
    return n * factorielle(n - 1);   // progression : n diminue
}
```

Méthode pour écrire une fonction récursive :
1. Écrire la **signature** et ce que la fonction renvoie, en une phrase.
2. Trouver le **plus petit cas** (0, tableau vide, chaîne vide, intervalle vide).
3. Supposer que l'appel sur un cas plus petit **fonctionne** (« confiance récursive ») et l'utiliser.
4. Vérifier que **chaque** appel se rapproche du cas de base.

## La pile d'appels

Chaque appel crée un **cadre** (ses paramètres et variables locales) sur la **pile d'appels**.
Le cadre reste en place jusqu'au `return`. Pour `factorielle(3)` :

```
factorielle(3) attend 3 * factorielle(2)
  factorielle(2) attend 2 * factorielle(1)
    factorielle(1) attend 1 * factorielle(0)
      factorielle(0) renvoie 1        <- cas de base
    renvoie 1 * 1 = 1
  renvoie 2 * 1 = 2
renvoie 3 * 2 = 6
```

- Mémoire utilisée : proportionnelle à la **profondeur** maximale des appels (ici n cadres → O(n)).
- La pile est limitée (réglage `-Xss` de l'atelier, 1 Mo par défaut) : quelques milliers à dizaines de milliers d'appels selon la méthode.
- Au-delà : `java.lang.StackOverflowError`. Cause habituelle : **cas de base oublié ou jamais atteint** (ex. `f(n - 1)` avec n négatif au départ).

## Exemple complet

```java
public class Somme {
    /** Somme des éléments de t à partir de l'indice i. */
    static int somme(int[] t, int i) {
        if (i == t.length) {
            return 0;                       // cas de base : plus d'élément
        }
        return t[i] + somme(t, i + 1);      // progression : i augmente
    }

    public static void main(String[] args) {
        int[] t = {3, 1, 4, 1, 5};
        System.out.println(somme(t, 0));    // 14
    }
}
```

Exemples complets dans l'onglet *Sans IA* : **« Récursivité : factorielle, somme, dichotomie, Fibonacci »** (avec affichage de la pile d'appels et tests).

## Recherche dichotomique récursive

Dans un tableau **trié**, on compare avec l'élément du milieu et on ne garde qu'une moitié.

```java
static int dichotomie(int[] t, int x, int debut, int fin) {
    if (debut > fin) {
        return -1;                                  // cas de base : zone vide
    }
    int milieu = debut + (fin - debut) / 2;         // évite le débordement de debut + fin
    if (t[milieu] == x) {
        return milieu;                              // cas de base : trouvé
    } else if (x < t[milieu]) {
        return dichotomie(t, x, debut, milieu - 1);
    } else {
        return dichotomie(t, x, milieu + 1, fin);
    }
}
```

Complexité : la taille de la zone est divisée par 2 à chaque appel → au plus log₂(n) + 1 appels : **O(log n)** en temps et en pile.

## Récursif ou itératif ?

| | Récursif | Itératif (boucle) |
|---|---|---|
| Lisibilité | naturelle pour les structures récursives (arbres, diviser pour régner) | naturelle pour un simple parcours |
| Mémoire | O(profondeur) pour la pile | souvent O(1) |
| Risque | StackOverflowError si trop profond | aucun lié à la pile |

Toute fonction récursive peut s'écrire avec une boucle (parfois avec une pile explicite).
Pour `factorielle`, `somme` ou la dichotomie, la boucle est aussi simple :

```java
static long factorielleIterative(int n) {
    long r = 1;
    for (int i = 2; i <= n; i++) {
        r = r * i;
    }
    return r;
}
```

Java n'optimise **pas** la récursivité terminale : même une récursion « en fin de méthode » consomme la pile.

## Fibonacci : naïf et mémorisé

```java
static long fibNaif(int n) {
    if (n <= 1) {
        return n;
    }
    return fibNaif(n - 1) + fibNaif(n - 2);   // recalcule les mêmes valeurs des milliers de fois
}
```

`fibNaif(30)` fait environ 2,7 millions d'appels : le temps est **exponentiel**, environ O(1,6ⁿ), qu'on majore par **O(2ⁿ)**.
La pile reste O(n) (profondeur maximale n).

**Mémorisation** : on stocke chaque résultat la première fois, puis on le réutilise.

```java
static long fibMemo(int n, long[] memo) {
    if (n <= 1) {
        return n;
    }
    if (memo[n] != 0) {
        return memo[n];                        // déjà calculé
    }
    memo[n] = fibMemo(n - 1, memo) + fibMemo(n - 2, memo);
    return memo[n];
}
// appel : fibMemo(50, new long[51])
```

Chaque valeur n'est calculée qu'une fois : **O(n)** en temps et en mémoire. Une boucle avec deux variables donne O(n) en temps et **O(1)** en mémoire.

## Complexité des fonctions récursives

Méthode : compter le **nombre d'appels** × le **travail par appel** (hors appels récursifs).

| Fonction | Appels | Travail par appel | Temps | Pile |
|---|---|---|---|---|
| factorielle(n) | n + 1 | O(1) | O(n) | O(n) |
| somme(t, 0) | n + 1 | O(1) | O(n) | O(n) |
| dichotomie | ≤ log₂ n + 1 | O(1) | O(log n) | O(log n) |
| fibNaif(n) | ≈ 1,6ⁿ | O(1) | O(2ⁿ) | O(n) |
| fibMemo(n) | ≤ 2n | O(1) | O(n) | O(n) |
| tri fusion | 2n − 1 | O(taille du morceau) | O(n log n) | O(log n) + tableau auxiliaire O(n) |
| inverser(s) avec substring | n | O(n) (copie de chaîne) | O(n²) | O(n) |

## Modèle à adapter

```java
static TypeResultat resoudre(Donnee d) {
    if (/* d est le plus petit cas */) {
        return /* réponse directe */;
    }
    Donnee plusPetite = /* d réduite : n - 1, n / 2, i + 1, moitié... */;
    TypeResultat partiel = resoudre(plusPetite);
    return /* combiner d et partiel */;
}
```

Générateur sans IA : onglet *Sans IA* → formulaire **« Algorithme récursif + tests »** (factorielle, somme, puissance rapide, dichotomie, Fibonacci, PGCD, palindrome, Hanoï).

## Exercice corrigé

Énoncé, correction et tests : exemple **« Exercice corrigé : quatre fonctions récursives »** (nombre de chiffres, somme des chiffres, inverser une chaîne, maximum d'un tableau).

Correction de la première question :

```java
static int nombreDeChiffres(int n) {
    if (n < 10) {
        return 1;                              // cas de base : un seul chiffre
    }
    return 1 + nombreDeChiffres(n / 10);       // n / 10 retire le dernier chiffre
}
```

## Tester une fonction récursive

- Le **cas de base** lui-même (0, vide, un élément).
- Le premier cas récursif (1, deux éléments).
- Un cas courant dont on connaît la réponse.
- Les **cas limites** : plus grande valeur acceptée (20! tient dans un `long`, 21! non), entrée invalide (n négatif).
- Comparer avec une version **itérative** sur de nombreuses entrées (voir `TestsRecursivite`).

## Pièges fréquents

- Oublier le cas de base, ou le placer **après** l'appel récursif.
- Progression qui ne rapproche pas du cas de base : `f(n)` appelle `f(n)`, ou `f(n - 2)` alors que le cas de base est seulement `n == 0` (n impair → jamais atteint).
- Oublier le `return` devant l'appel récursif : `dichotomie(t, x, debut, milieu - 1);` sans `return` perd le résultat.
- Modifier une variable `static` partagée sans la réinitialiser entre deux appels « externes ».
- Calculer `(debut + fin) / 2` sur de très grands indices : débordement ; préférer `debut + (fin - debut) / 2`.
- Utiliser `int` pour factorielle : 13! dépasse déjà `Integer.MAX_VALUE`.
