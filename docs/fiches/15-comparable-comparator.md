# ★ Comparable et Comparator

Mots-clés : comparable, comparator, compareTo, compare, comparing, comparingInt, comparingDouble, thenComparing, reversed, reverseOrder, naturalOrder, tri, plusieurs critères, décroissant

## L'essentiel

| | `Comparable<T>` | `Comparator<T>` |
|---|---|---|
| Sens | **ordre naturel** de la classe | ordre **choisi** au moment du tri |
| Où ? | dans la classe : `class X implements Comparable<X>` | à côté : objet, lambda, `Comparator.comparing(...)` |
| Méthode | `int compareTo(T autre)` | `int compare(T a, T b)` |
| Combien ? | un seul par classe | autant qu'on veut |
| Utilisé par | `Collections.sort(liste)`, `TreeSet`, `Arrays.sort(objets)` | `liste.sort(c)`, `Collections.sort(liste, c)`, `new TreeSet<>(c)` |

Le résultat est un `int` dont seul le **signe** compte :
- **négatif** : le premier vient **avant** ;
- **zéro** : équivalents pour cet ordre ;
- **positif** : le premier vient **après**.

`String`, `Integer`, `Double`, `LocalDate`… implémentent déjà `Comparable`.

## Comparable : ordre naturel

```java
public class Personne implements Comparable<Personne> {
    private final String nom;
    private final int age;

    public Personne(String nom, int age) {
        this.nom = nom;
        this.age = age;
    }

    @Override
    public int compareTo(Personne autre) {
        int c = nom.compareTo(autre.nom);        // d'abord le nom
        if (c != 0) {
            return c;
        }
        return Integer.compare(age, autre.age);  // puis l'âge
    }
}
// Collections.sort(personnes);  trie par nom puis âge
```

## Comparator : ordres personnalisés

```java
import java.util.*;

public class TriProduits {
    record Produit(String nom, double prix, int stock) { }

    public static void main(String[] args) {
        List<Produit> p = new ArrayList<>(List.of(
                new Produit("stylo", 1.5, 120), new Produit("cahier", 3.2, 40),
                new Produit("gomme", 1.5, 300)));

        p.sort(Comparator.comparingDouble(Produit::prix));                   // prix croissant
        p.sort(Comparator.comparingDouble(Produit::prix).reversed());        // prix décroissant
        p.sort(Comparator.comparingDouble(Produit::prix)
                .thenComparing(Produit::nom));                               // prix, puis nom
        p.sort(Comparator.comparingInt(Produit::stock).reversed()
                .thenComparing(Produit::nom, Comparator.reverseOrder()));    // stock desc, nom desc
        System.out.println(p);

        Comparator<Produit> parNom = (a, b) -> a.nom().compareTo(b.nom());   // lambda écrite à la main
        p.sort(parNom);
        System.out.println(p);
    }
}
```

Méthodes utiles :

| Méthode | Effet |
|---|---|
| `Comparator.comparing(T::cle)` | compare selon une clé `Comparable` (String, Integer…) |
| `comparingInt / comparingLong / comparingDouble(T::cle)` | idem pour une clé primitive (pas de boxing) |
| `.reversed()` | inverse **tout** le comparateur construit jusque-là |
| `.thenComparing(T::cle)` | critère suivant en cas d'égalité |
| `.thenComparing(T::cle, Comparator.reverseOrder())` | critère suivant en ordre décroissant |
| `.thenComparingInt(...)`, `.thenComparingDouble(...)` | critère suivant primitif |
| `Comparator.naturalOrder()`, `Comparator.reverseOrder()` | ordre naturel et son inverse |
| `Comparator.nullsFirst(c)`, `nullsLast(c)` | accepter des valeurs `null` |
| `String.CASE_INSENSITIVE_ORDER` | chaînes sans tenir compte des majuscules |

## Croissant, décroissant, plusieurs critères

- Croissant : `comparing(...)`. Décroissant : `comparing(...).reversed()`.
- **Attention** à la place de `reversed()` :

```java
// Points décroissants, PUIS nom croissant :
Comparator.comparingInt(Athlete::points).reversed().thenComparing(Athlete::nom)      // correct

// Ici reversed() inverse AUSSI le nom :
Comparator.comparingInt(Athlete::points).thenComparing(Athlete::nom).reversed()      // nom décroissant !
```

- Équivalent « à la main » :

```java
Comparator<Athlete> ordre = (a, b) -> {
    if (a.points() != b.points()) {
        return Integer.compare(b.points(), a.points());   // b avant a : décroissant
    }
    return a.nom().compareTo(b.nom());
};
```

## Avec des records

Un record n'a pas d'ordre naturel par défaut. Deux possibilités :

```java
record Etudiant(String nom, double moyenne) implements Comparable<Etudiant> {
    public int compareTo(Etudiant autre) {
        return nom.compareTo(autre.nom);
    }
    static final Comparator<Etudiant> PAR_MOYENNE =
            Comparator.comparingDouble(Etudiant::moyenne).reversed().thenComparing(Etudiant::nom);
}
```

Les accesseurs des records (`Etudiant::moyenne`) s'utilisent directement comme clés.
Générateur sans IA : formulaire **« Record + tri par Comparator »** (choix des champs et des critères).

## Le contrat de comparaison

Pour que les tris et `TreeSet` fonctionnent, il faut :

1. **Antisymétrie** : `signe(compare(a, b)) == -signe(compare(b, a))`.
2. **Transitivité** : si a < b et b < c alors a < c.
3. **Cohérence** : si `compare(a, b) == 0` alors a et b se comparent pareil à tout autre c.
4. Conseillé : **cohérent avec equals** (`compareTo == 0` ⇔ `equals`). Sinon un `TreeSet` considère comme doublons
   des objets différents (deux produits de même prix fusionnent dans un `TreeSet` trié par prix seulement).

Un comparateur incohérent peut provoquer `IllegalArgumentException: Comparison method violates its general contract!`

## Débordement avec la soustraction

```java
Comparator<Integer> faux = (a, b) -> a - b;              // NE PAS FAIRE
faux.compare(Integer.MAX_VALUE, -10);                    // négatif : « MAX_VALUE avant -10 » : faux !
Comparator<Integer> juste = (a, b) -> Integer.compare(a, b);
```

`a - b` dépasse la capacité d'un `int` quand a et b sont grands et de signes opposés.
Utiliser `Integer.compare`, `Long.compare`, `Double.compare`, ou `Comparator.comparingInt(...)`.
Pour les `double`, `(int) (a - b)` est doublement faux : 0,3 − 0,1 donne 0 après conversion.

## Exercice corrigé

Exemple **« Exercice corrigé : classement sportif multi-critères »** : points décroissants, temps croissant, nom ;
version manuelle et version `comparing`, vérification d'équivalence sur des données aléatoires, podium sans modifier la liste.
Exemple complet : **« Comparable et Comparator : ordre naturel, plusieurs critères »**.

## Tester un comparateur

- Signe pour a < b, a > b, a égal à b.
- Antisymétrie sur quelques paires ; transitivité sur un triplet.
- Trier une petite liste et comparer à l'ordre attendu **écrit à la main**.
- Valeurs extrêmes (`Integer.MAX_VALUE`, négatifs), égalités sur le premier critère.

## Pièges fréquents

- `implements Comparable` sans `<Personne>` : la méthode devient `compareTo(Object o)`.
- Comparer des `String` avec `<` (impossible) ou `==` : utiliser `compareTo` / `equals`.
- `reversed()` mal placé (voir plus haut).
- `Collections.sort(liste)` sur une classe qui n'implémente pas `Comparable` : erreur de compilation « no suitable method found ».
- Trier une liste non modifiable (`List.of`) : `UnsupportedOperationException`.
- Ordre des majuscules : `"Zoé".compareTo("ali") < 0` (les majuscules passent avant).
