# ★ Tris

Mots-clés : tri, trier, sélection, insertion, bulles, fusion, rapide, quicksort, stable, en place, Arrays.sort, Collections.sort, List.sort

## L'essentiel

| Tri | Meilleur cas | Moyen | Pire cas | Mémoire auxiliaire | Stable | En place |
|---|---|---|---|---|---|---|
| Sélection | O(n²) | O(n²) | O(n²) | O(1) | non | oui |
| Insertion | **O(n)** (déjà trié) | O(n²) | O(n²) | O(1) | **oui** | oui |
| Bulles (avec arrêt anticipé) | O(n) | O(n²) | O(n²) | O(1) | oui | oui |
| Fusion | O(n log n) | O(n log n) | O(n log n) | **O(n)** | **oui** | non |
| Rapide | O(n log n) | O(n log n) | **O(n²)** | O(log n) de pile en moyenne | non | oui |

- **Stable** : deux éléments égaux pour le critère gardent leur ordre de départ. Indispensable pour trier sur plusieurs critères « en plusieurs passes ».
- **En place** : le tri réorganise le tableau sans en créer un autre de même taille.
- En pratique, on utilise les tris **standard** de Java (voir plus bas) ; on implémente un tri pour apprendre ou si l'exercice le demande.

## Tri par sélection

On cherche le minimum de la partie non triée et on l'échange avec la première case non triée.

```java
static void selection(int[] t) {
    for (int i = 0; i < t.length - 1; i++) {
        int iMin = i;
        for (int j = i + 1; j < t.length; j++) {
            if (t[j] < t[iMin]) {
                iMin = j;
            }
        }
        int tmp = t[i];
        t[i] = t[iMin];
        t[iMin] = tmp;
    }
}
```

Déroulement sur `{5, 2, 9, 1}` :

```
[5, 2, 9, 1]  minimum 1 échangé avec la case 0 -> [1, 2, 9, 5]
[1, 2, 9, 5]  minimum de [2, 9, 5] = 2, déjà en place -> [1, 2, 9, 5]
[1, 2, 9, 5]  minimum de [9, 5] = 5 -> [1, 2, 5, 9]
```

Toujours n(n − 1)/2 comparaisons, même si le tableau est déjà trié. Non stable : l'échange peut faire passer un élément devant un égal.

## Tri par insertion

Comme pour ranger des cartes : chaque nouvel élément est inséré à sa place dans la partie gauche, déjà triée.

```java
static void insertion(int[] t) {
    for (int i = 1; i < t.length; i++) {
        int cle = t[i];
        int j = i - 1;
        while (j >= 0 && t[j] > cle) {     // > strict : garde la stabilité
            t[j + 1] = t[j];                // décale vers la droite
            j--;
        }
        t[j + 1] = cle;
    }
}
```

Déroulement sur `{5, 2, 9, 1}` :

```
[5 | 2, 9, 1]  insérer 2 : 5 décalé       -> [2, 5 | 9, 1]
[2, 5 | 9, 1]  insérer 9 : rien à décaler -> [2, 5, 9 | 1]
[2, 5, 9 | 1]  insérer 1 : 9, 5, 2 décalés -> [1, 2, 5, 9]
```

Très efficace sur un tableau **presque trié**. Meilleur cas : n − 1 comparaisons.

## Tri à bulles

On parcourt en échangeant les voisins mal ordonnés ; après chaque passe, le plus grand est à la fin.
Avec un indicateur « aucun échange » on s'arrête dès que c'est trié (meilleur cas O(n)).

```java
static void bulles(int[] t) {
    for (int fin = t.length - 1; fin > 0; fin--) {
        boolean echange = false;
        for (int j = 0; j < fin; j++) {
            if (t[j] > t[j + 1]) {
                int tmp = t[j];
                t[j] = t[j + 1];
                t[j + 1] = tmp;
                echange = true;
            }
        }
        if (!echange) {
            return;
        }
    }
}
```

## Tri fusion

**Diviser pour régner** : couper en deux, trier chaque moitié récursivement, puis **fusionner** deux listes triées.

```java
static void fusion(int[] t, int[] aux, int debut, int fin) {
    if (debut >= fin) {
        return;                                      // 0 ou 1 élément
    }
    int milieu = debut + (fin - debut) / 2;
    fusion(t, aux, debut, milieu);
    fusion(t, aux, milieu + 1, fin);
    for (int k = debut; k <= fin; k++) {
        aux[k] = t[k];
    }
    int i = debut, j = milieu + 1;
    for (int k = debut; k <= fin; k++) {
        if (i > milieu)              t[k] = aux[j++];
        else if (j > fin)            t[k] = aux[i++];
        else if (aux[j] < aux[i])    t[k] = aux[j++];   // < strict : stable
        else                         t[k] = aux[i++];
    }
}
// appel : fusion(t, new int[t.length], 0, t.length - 1);
```

Il y a log₂(n) niveaux de découpe, et chaque niveau fusionne n éléments au total : **O(n log n)** dans tous les cas. Mémoire auxiliaire O(n).

## Tri rapide (quicksort)

On choisit un **pivot**, on place à sa gauche les plus petits et à sa droite les autres (partition), puis on trie chaque côté.

```java
static void rapide(int[] t, int debut, int fin) {
    if (debut >= fin) {
        return;
    }
    int m = debut + (fin - debut) / 2;
    int tmp = t[m]; t[m] = t[fin]; t[fin] = tmp;     // pivot du milieu placé à la fin
    int pivot = t[fin];
    int i = debut;
    for (int j = debut; j < fin; j++) {
        if (t[j] < pivot) {
            tmp = t[i]; t[i] = t[j]; t[j] = tmp;
            i++;
        }
    }
    tmp = t[i]; t[i] = t[fin]; t[fin] = tmp;         // le pivot rejoint sa place définitive
    rapide(t, debut, i - 1);
    rapide(t, i + 1, fin);
}
```

En moyenne O(n log n) et très rapide en pratique. **Pire cas O(n²)** si le pivot est toujours le plus petit ou le plus grand
(ex. premier élément choisi comme pivot sur un tableau déjà trié). Prendre le pivot au milieu ou au hasard limite ce risque.
Beaucoup de valeurs égales dégradent aussi cette version simple.

## Tableaux et listes : utiliser les tris standard

```java
import java.util.*;

int[] t = {4, 1, 3};
Arrays.sort(t);                                    // tableau de primitifs

String[] noms = {"Zoé", "ali", "Bob"};
Arrays.sort(noms);                                 // ordre naturel : majuscules avant minuscules !
Arrays.sort(noms, String.CASE_INSENSITIVE_ORDER);  // avec un Comparator

List<Integer> liste = new ArrayList<>(List.of(3, 1, 2));
Collections.sort(liste);                           // ordre naturel
liste.sort(Comparator.reverseOrder());             // ordre décroissant
```

- `Arrays.sort` sur des **objets** et `List.sort` / `Collections.sort` sont **stables** (tri fusion adaptatif, TimSort), O(n log n).
- `Arrays.sort` sur des **primitifs** (`int[]`…) utilise un tri rapide à double pivot : non stable, mais sans importance pour des nombres.
- Pour des objets sans ordre naturel (records, classes), il faut un `Comparator` : voir la fiche [Comparable et Comparator](fiche:15-comparable-comparator).
- `List.of(...)` est **non modifiable** : `List.of(3, 1).sort(...)` lève `UnsupportedOperationException`. Copier d'abord : `new ArrayList<>(List.of(...))`.

## Modèle à adapter

Tri générique (n'importe quel type, n'importe quel ordre) :

```java
static <T> void insertion(T[] t, Comparator<? super T> ordre) {
    for (int i = 1; i < t.length; i++) {
        T cle = t[i];
        int j = i - 1;
        while (j >= 0 && ordre.compare(t[j], cle) > 0) {
            t[j + 1] = t[j];
            j--;
        }
        t[j + 1] = cle;
    }
}
```

Générateur sans IA : formulaire **« Algorithme de tri sur int[] »** (avec affichage du déroulement et test automatique).
Exemple complet : **« Tris : sélection, insertion, bulles, fusion, rapide »** (compteur de comparaisons, tri fusion générique sur `List<T>`).

## Exercice corrigé

Exemple **« Exercice corrigé : tri par insertion générique et stabilité »** : trier des joueurs par score décroissant
et vérifier qu'à score égal, l'ordre alphabétique initial est conservé.

## Tester un tri

- Tableau vide, un élément, éléments tous égaux, déjà trié, ordre inverse, doublons, nombres négatifs.
- Comparer avec `Arrays.sort` sur des centaines de tableaux **aléatoires** (`new Random(42)` pour reproduire).
- Vérifier qu'aucun élément n'est perdu (même taille, mêmes valeurs).
- Stabilité : trier des objets dont plusieurs ont la même clé et vérifier l'ordre relatif.

## Pièges fréquents

- `for (int j = 0; j < t.length; j++)` puis `t[j + 1]` : sortie du tableau (`ArrayIndexOutOfBoundsException`).
- `>=` au lieu de `>` dans l'insertion : le tri fonctionne mais n'est plus stable.
- Oublier de copier dans le tableau auxiliaire avant de fusionner.
- Trier une copie et afficher l'original (ou l'inverse) : `int[] b = a;` ne copie pas, utiliser `a.clone()`.
- Croire qu'un tri « compile donc fonctionne » : toujours tester sur des cas variés.
