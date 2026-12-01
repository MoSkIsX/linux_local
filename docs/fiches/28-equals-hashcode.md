# equals et hashCode

Mots-clés : equals, hashCode, ==, égalité, HashSet, HashMap, Objects.equals, Objects.hash, contrat

## L'essentiel

- `==` compare les **références** (même objet en mémoire) pour les objets, les **valeurs** pour les primitifs.
- `equals` compare le **contenu**, si la classe le redéfinit. Par défaut (`Object`), `equals` fait comme `==`.
- `hashCode` donne un entier utilisé par `HashSet` et `HashMap` pour ranger les objets dans des cases.

**Règle** : si `a.equals(b)` est vrai, alors `a.hashCode() == b.hashCode()`. On redéfinit donc **toujours les deux ensemble**,
avec **les mêmes attributs**.

## Écrire equals et hashCode

```java
import java.util.Objects;

public class Livre {
    private final String isbn;
    private final int annee;

    public Livre(String isbn, int annee) {
        this.isbn = isbn;
        this.annee = annee;
    }

    @Override
    public boolean equals(Object o) {                 // paramètre de type Object, obligatoirement
        if (this == o) return true;
        if (o == null || getClass() != o.getClass()) return false;
        Livre autre = (Livre) o;
        return annee == autre.annee && Objects.equals(isbn, autre.isbn);
    }

    @Override
    public int hashCode() {
        return Objects.hash(isbn, annee);
    }
}
```

Les **records** génèrent equals et hashCode automatiquement (tous les composants).

## Contrat de equals

- Réflexif : `a.equals(a)` ; symétrique : `a.equals(b) == b.equals(a)` ; transitif ;
- cohérent (même résultat tant que les objets ne changent pas) ; `a.equals(null)` est faux.

## Conséquences en pratique

| Situation | Effet |
|---|---|
| ni equals ni hashCode | `HashSet` garde des doublons de même contenu ; `contains` ne les trouve pas |
| equals sans hashCode | comportement aléatoire dans `HashSet`/`HashMap` |
| attribut modifié après insertion dans un HashSet | l'objet devient introuvable |

Utiliser de préférence des attributs **final** dans equals/hashCode.

## Pièges fréquents

- `public boolean equals(Livre l)` : c'est une **surcharge**, pas une redéfinition ; `@Override` le signale.
- Comparer des `String` ou des `Integer` avec `==`.
- `double` : comparer avec `Double.compare(a, b) == 0` dans equals.

Exemple : **« equals et hashCode : pourquoi les redéfinir ensemble »** ; générateur **« Classe encapsulée »** (option equals/hashCode).
