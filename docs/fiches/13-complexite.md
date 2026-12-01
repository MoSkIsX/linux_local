# ★ Complexité

Mots-clés : complexité, temps, mémoire, O(1), O(log n), O(n), O(n log n), O(n²), O(2^n), boucles imbriquées, chronomètre, nanoTime, ArrayList, LinkedList, HashMap

## L'essentiel

La **complexité** décrit comment le nombre d'opérations (temps) ou la mémoire **grandit** quand la taille `n` des données grandit.
On garde le **terme dominant** et on oublie les constantes : `3n² + 5n + 7` est **O(n²)**.

| Notation | Nom | Exemple | Si n double… |
|---|---|---|---|
| O(1) | constante | `t[i]`, `liste.get(i)` sur ArrayList, `map.get(cle)` sur HashMap (en moyenne) | identique |
| O(log n) | logarithmique | recherche dichotomique | +1 étape |
| O(n) | linéaire | parcours, somme, recherche séquentielle | ×2 |
| O(n log n) | quasi linéaire | tri fusion, `Arrays.sort`, `Collections.sort` | un peu plus que ×2 |
| O(n²) | quadratique | deux boucles imbriquées, tri par insertion (pire cas) | ×4 |
| O(2ⁿ) | exponentielle | tous les sous-ensembles, Fibonacci naïf | **au carré** ; +1 élément → ×2 |

Ordre de grandeur pour n = 1 000 000 : O(log n) ≈ 20 ; O(n log n) ≈ 20 millions (rapide) ; O(n²) = 10¹² (des heures).
Avec O(2ⁿ), on dépasse le raisonnable dès n ≈ 40.

## Analyser des boucles

**Boucle simple** de n tours avec un corps en O(1) : O(n).

```java
for (int i = 0; i < n; i++) { total += t[i]; }        // O(n)
```

**Boucles successives** : on additionne, puis on garde le plus grand : O(n) + O(n) = O(n).

**Boucles imbriquées** : on multiplie.

```java
for (int i = 0; i < n; i++)
    for (int j = 0; j < n; j++)
        ...                                            // n × n = O(n²)

for (int i = 0; i < n; i++)
    for (int j = i + 1; j < n; j++)
        ...                                            // (n-1) + (n-2) + ... + 1 = n(n-1)/2 = O(n²)
```

**Boucle multiplicative** : la variable double (ou est divisée par 2) à chaque tour.

```java
for (int i = 1; i < n; i = i * 2) { ... }             // log₂(n) tours : O(log n)

for (int i = 0; i < n; i++)
    for (int j = 1; j < n; j = j * 2) { ... }          // n × log n = O(n log n)
```

**Attention aux appels cachés** : une méthode appelée dans une boucle compte avec sa propre complexité.

```java
for (int i = 0; i < liste.size(); i++) {
    if (liste.contains(x)) { ... }                    // contains est O(n) -> boucle O(n²) au total
}
```

## Exemples récursifs

On compte le nombre d'appels et le travail de chaque appel :

- `f(n)` appelle `f(n - 1)` une fois, travail O(1) : n appels → **O(n)**.
- `f(n)` appelle `f(n / 2)` une fois : log₂ n appels → **O(log n)** (dichotomie).
- `f(n)` appelle `f(n - 1)` **deux fois** : 1 + 2 + 4 + … + 2ⁿ = 2ⁿ⁺¹ − 1 appels → **O(2ⁿ)**.
- `f(n)` appelle `f(n / 2)` deux fois et fait O(n) de travail : log n niveaux de O(n) → **O(n log n)** (tri fusion).

Voir la fiche [Récursivité](fiche:11-recursivite) pour un tableau complet.

## Temps et mémoire

- **Temps** : nombre d'opérations élémentaires.
- **Mémoire** (espace) : mémoire **supplémentaire** utilisée en plus des données d'entrée, y compris la **pile d'appels**.

| Algorithme | Temps | Mémoire supplémentaire |
|---|---|---|
| Somme itérative | O(n) | O(1) |
| Somme récursive | O(n) | O(n) (pile) |
| Tri par insertion | O(n²) | O(1) |
| Tri fusion | O(n log n) | O(n) |
| Fibonacci mémorisé | O(n) | O(n) (tableau + pile) |
| Copier une liste | O(n) | O(n) |

On peut souvent **échanger de la mémoire contre du temps** : la mémorisation ou un `HashSet` de valeurs déjà vues
transforment un algorithme O(n²) en O(n) au prix de O(n) mémoire.

## Mesurer ou justifier ?

- La **justification théorique** (compter les tours de boucle) donne la complexité ; elle ne dépend pas de la machine.
- La **mesure chronométrée** (`System.nanoTime()`) donne un temps réel ; elle dépend de la machine, de la charge, du « réchauffement » de la JVM
  (compilation à la volée), du ramasse-miettes. Elle sert à **illustrer** ou vérifier une tendance, pas à prouver.

Bonne pratique pour mesurer : exécuter une fois « à vide », répéter la mesure, faire doubler n et regarder le **rapport** des temps
(≈ 2 pour O(n), ≈ 4 pour O(n²)). Ne pas tirer de conclusion de temps de quelques millisecondes.

```java
public class Chrono {
    static long pairesEgales(int[] t) {
        long nb = 0;
        for (int i = 0; i < t.length; i++)
            for (int j = i + 1; j < t.length; j++)
                if (t[i] == t[j]) nb++;
        return nb;
    }

    public static void main(String[] args) {
        for (int n = 1000; n <= 8000; n *= 2) {
            int[] t = new int[n];
            pairesEgales(t);                                  // échauffement
            long debut = System.nanoTime();
            pairesEgales(t);
            long ms = (System.nanoTime() - debut) / 1_000_000;
            System.out.println("n = " + n + " : " + ms + " ms");  // ≈ ×4 quand n double
        }
    }
}
```

## Hypothèses sur les collections

Une complexité n'a de sens qu'avec ses **hypothèses**. Coûts habituels (documentation Java) :

| Opération | ArrayList | LinkedList | HashSet / HashMap | TreeSet / TreeMap |
|---|---|---|---|---|
| get(i) | O(1) | **O(n)** | — | — |
| add à la fin | O(1) amorti | O(1) | O(1) moyen | O(log n) |
| add / remove au début | **O(n)** (décalage) | O(1) | — | — |
| contains | O(n) | O(n) | **O(1) en moyenne** | O(log n) |
| remove(objet) | O(n) | O(n) | O(1) moyen | O(log n) |

- « amorti » : de temps en temps l'`ArrayList` s'agrandit (copie O(n)) mais en moyenne sur beaucoup d'ajouts c'est O(1).
- « en moyenne » pour HashMap : suppose un `hashCode` bien réparti ; dans le pire cas (toutes les clés dans la même case) c'est plus lent.
- Une boucle `for (int i...) liste.get(i)` sur une `LinkedList` coûte O(n²) ; le for-each (itérateur) reste O(n).

## Modèle à adapter

Compter les opérations au lieu de chronométrer :

```java
static long ops = 0;

static void monAlgo(int n) {
    for (int i = 0; i < n; i++) {
        ops++;                      // placer le compteur dans la boucle la plus interne
    }
}

// dans main :
for (int n = 1000; n <= 16000; n *= 2) {
    ops = 0;
    monAlgo(n);
    System.out.println(n + " -> " + ops);   // regarder le rapport quand n double
}
```

Exemple complet : **« Complexité : compter les opérations et chronométrer »** (six algorithmes, ArrayList contre LinkedList).

## Exercice corrigé

Exemple **« Exercice corrigé : trouver la complexité de 8 fragments de code »** : énoncé avec tableau de correction,
code des fragments et tests qui vérifient les formules exactes (10n, log₂ n, n(n−1)/2, n log₂ n, n³, 2ⁿ⁺¹ − 1, n − 1).

## Tester

On ne « teste » pas une complexité directement, mais on peut :
- compter les opérations pour plusieurs n et vérifier la **formule exacte** attendue (voir `TestsFragments`) ;
- vérifier un **rapport** quand n double (avec une marge, car les temps varient).

## Pièges fréquents

- Confondre « rapide sur mon exemple » et « bonne complexité » : tester avec un grand n.
- Oublier le coût des méthodes appelées (`contains`, `indexOf`, `remove(0)`, concaténation de `String` dans une boucle → O(n²) ; utiliser `StringBuilder`).
- Oublier la mémoire de la pile pour les fonctions récursives.
- Comparer des mesures de quelques millisecondes sans échauffement ni répétition.
- Dire O(2n) ou O(n/2) : on écrit O(n).
