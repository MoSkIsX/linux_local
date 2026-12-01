# ★ Records

Mots-clés : record, records, constructeur compact, accesseur, equals, hashCode, toString, immuable, immutabilité, validation, List.copyOf, données

## L'essentiel

Un **record** (Java 16 et plus, sans option « preview ») est une classe de **données immuables** écrite en une ligne :

```java
public record Point(int x, int y) { }
```

Java génère automatiquement :
- les champs `private final int x; private final int y;`
- le **constructeur canonique** `new Point(3, 4)` ;
- les **accesseurs** `x()` et `y()` (sans « get ») ;
- `equals` et `hashCode` (comparent **tous** les composants) ;
- `toString` → `Point[x=3, y=4]`.

## Déclaration, création, accesseurs

```java
import java.util.*;

public class DemoPoint {
    record Point(int x, int y) {
        double distanceOrigine() {                 // méthodes autorisées
            return Math.sqrt(x * x + y * y);
        }
        Point deplace(int dx, int dy) {            // « modifier » = créer un nouveau record
            return new Point(x + dx, y + dy);
        }
    }

    public static void main(String[] args) {
        Point p = new Point(3, 4);
        System.out.println(p + " x=" + p.x() + " distance=" + p.distanceOrigine());
        Point q = p.deplace(1, 0);
        System.out.println(q + " ; p inchangé : " + p);
        System.out.println(p.equals(new Point(3, 4)));      // true : mêmes valeurs
        Set<Point> s = new HashSet<>(List.of(p, new Point(3, 4)));
        System.out.println(s.size());                       // 1
    }
}
```

Un record peut contenir : des méthodes, des méthodes et champs **static**, des constructeurs supplémentaires,
des classes/records imbriqués. Il **ne peut pas** déclarer d'autres champs d'instance.

## Constructeur compact et validation

Le **constructeur compact** n'a pas de parenthèses. Il s'exécute **avant** l'affectation automatique des champs :
on y vérifie (et on peut normaliser) les **paramètres**.

```java
public record Note(String matiere, double valeur) {
    public Note {
        if (matiere == null || matiere.isBlank()) {
            throw new IllegalArgumentException("matière obligatoire");
        }
        if (valeur < 0 || valeur > 20) {
            throw new IllegalArgumentException("note hors de [0, 20] : " + valeur);
        }
        matiere = matiere.trim();      // on modifie le PARAMÈTRE ; l'affectation au champ est automatique
    }

    public Note(String matiere) {      // constructeur supplémentaire : doit appeler this(...)
        this(matiere, 0);
    }
}
```

Interdit dans un constructeur compact : `this.matiere = ...` (erreur « cannot assign a value to final variable »).

## equals, hashCode et toString

- `equals` : vrai si même type et composants égaux (avec `equals` pour les objets, `==` pour les primitifs ; `Double.compare` pour les double).
- `hashCode` cohérent avec `equals` : un record peut servir de **clé** dans `HashMap` ou d'élément de `HashSet`.
- On peut redéfinir `toString` (ou equals/hashCode, rarement utile) :

```java
record Fraction(long num, long den) {
    @Override
    public String toString() {
        return num + "/" + den;
    }
}
```

Astuce : pour que `equals` corresponde à l'égalité « mathématique » (1/2 = 2/4), **normaliser** dans le constructeur compact
(voir l'exercice Fraction).

## Implémenter des interfaces

```java
interface Forme {
    double aire();
}
record Cercle(double rayon) implements Forme {
    public double aire() {
        return Math.PI * rayon * rayon;
    }
}
record Carre(double cote) implements Forme, Comparable<Carre> {
    public double aire() {
        return cote * cote;
    }
    public int compareTo(Carre autre) {
        return Double.compare(cote, autre.cote);
    }
}
```

## Limites liées à l'héritage

- Un record **hérite implicitement** de `java.lang.Record` : il ne peut **pas** faire `extends` d'une autre classe.
- Un record est implicitement **final** : aucune classe ne peut en hériter.
- Il **peut** implémenter des interfaces (c'est ainsi qu'on obtient du polymorphisme).
- Pas de champ d'instance supplémentaire (seulement les composants) ; les champs `static` sont permis.

## Immutabilité superficielle

Les champs d'un record sont `final` : on ne peut pas les **réaffecter**. Mais si un composant est un objet **modifiable**
(une `ArrayList`, un tableau), son **contenu** peut changer :

```java
record Groupe(String nom, List<String> membres) { }

List<String> l = new ArrayList<>(List.of("Ali"));
Groupe g = new Groupe("TD1", l);
l.add("Intrus");                 // g.membres() contient maintenant "Intrus" !
g.membres().add("Autre");        // possible aussi
```

Solution : **copie défensive** non modifiable dans le constructeur compact.

```java
record Groupe(String nom, List<String> membres) {
    Groupe {
        membres = List.copyOf(membres);    // copie non modifiable (refuse les éléments null)
    }
}
```

Pour un tableau : `tableau = tableau.clone();` dans le constructeur, et renvoyer une copie dans un accesseur redéfini.
Remarque : `equals` d'un record compare les tableaux par **référence** (pas par contenu) : préférer une `List`.

## Records, collections et comparateurs

```java
record Etudiant(String nom, int age, double moyenne) { }

List<Etudiant> l = new ArrayList<>(List.of(
        new Etudiant("Léa", 20, 14.5), new Etudiant("Hugo", 19, 14.5), new Etudiant("Zoé", 21, 17)));
l.sort(Comparator.comparingDouble(Etudiant::moyenne).reversed().thenComparing(Etudiant::nom));
// Zoé (17), Hugo (14.5), Léa (14.5)

Map<String, Etudiant> parNom = new HashMap<>();
for (Etudiant e : l) {
    parNom.put(e.nom(), e);
}
```

Voir aussi la fiche [Comparable et Comparator](fiche:15-comparable-comparator).

## Modèle à adapter

```java
import java.util.Objects;

public record NomDuRecord(String texte, int nombre) {
    public NomDuRecord {
        Objects.requireNonNull(texte, "texte obligatoire");
        if (nombre < 0) {
            throw new IllegalArgumentException("nombre négatif : " + nombre);
        }
    }

    // méthodes calculées à partir des composants
    public boolean estGrand() {
        return nombre > 100;
    }
}
```

Générateur sans IA : formulaire **« Record + tri par Comparator »**.
Exemple complet : **« Records : création, validation, equals, immutabilité »**.

## Exercice corrigé

Exemple **« Exercice corrigé : record Fraction normalisée »** : constructeur compact qui simplifie par le PGCD
et place le signe au numérateur, pour que `new Fraction(1, 2).equals(new Fraction(2, 4))` soit vrai.

## Tester un record

- Accesseurs et `toString` (format `Nom[a=…, b=…]`).
- `equals` : vrai pour des valeurs égales, faux sinon ; `hashCode` identique pour deux objets égaux.
- Validation : chaque valeur refusée lève bien l'exception (voir `Verif.leve` dans les exemples).
- Immutabilité : modifier la liste d'origine ne change pas le record ; la liste renvoyée est non modifiable.

## Pièges fréquents

- Écrire `p.getX()` au lieu de `p.x()`.
- Vouloir un setter : impossible ; créer un nouveau record (`deplace`, `avecNom(...)`).
- Mettre des parenthèses au constructeur compact (`public Note() {`) : c'est alors un autre constructeur.
- Affecter `this.champ` dans le constructeur compact.
- JDK trop ancien : les records exigent Java 16+ (vérifiez la pastille « Java » de l'atelier).
- Croire qu'un record contenant une `ArrayList` est totalement immuable.
