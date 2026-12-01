# Classes, objets, constructeurs, encapsulation, static et final

Mots-clés : classe, objet, instance, new, constructeur, this, attribut, champ, encapsulation, private, public, getter, setter, static, final, toString

## L'essentiel

Une **classe** décrit un type d'objets : ses **attributs** (données) et ses **méthodes** (comportements).
Un **objet** (instance) est créé avec `new`.

```java
public class Compte {
    private final String titulaire;     // attributs privés : encapsulation
    private double solde;

    public Compte(String titulaire, double solde) {   // constructeur : même nom que la classe, pas de type de retour
        this.titulaire = titulaire;     // this.x = attribut ; x = paramètre
        this.solde = solde;
    }

    public double getSolde() {          // accesseur (getter)
        return solde;
    }

    public void deposer(double montant) {             // méthode qui protège la cohérence
        if (montant <= 0) {
            throw new IllegalArgumentException("montant invalide");
        }
        solde += montant;
    }

    @Override
    public String toString() {
        return titulaire + " : " + solde + " €";
    }
}
// Compte c = new Compte("Alice", 100); c.deposer(50); System.out.println(c);
```

## Encapsulation

- Attributs `private` : seules les méthodes de la classe les modifient, en vérifiant les valeurs.
- Méthodes `public` : ce que les autres classes peuvent utiliser.
- Visibilités : `private` (la classe), *(rien)* (le package), `protected` (package + sous-classes), `public` (tous).
- Ne fournir un *setter* que si la modification a un sens ; sinon rendre l'attribut `final`.

## Constructeurs

- Sans constructeur écrit, Java fournit un constructeur vide. Dès qu'on en écrit un, celui-ci disparaît.
- Plusieurs constructeurs possibles (surcharge) ; l'un peut appeler l'autre avec `this(...)` en première ligne.

## static

- Attribut `static` : **un seul** pour toute la classe (ex. compteur d'objets créés).
- Méthode `static` : appelée sur la classe (`Math.sqrt(2)`, `Produit.arrondir(x)`) ; n'a pas accès à `this`.
- `main` est static : pour utiliser des méthodes d'instance, créer d'abord un objet.

## final

- Variable / attribut `final` : affecté une seule fois.
- Constante : `public static final double TVA = 0.20;`
- Méthode `final` : ne peut pas être redéfinie ; classe `final` : on ne peut pas en hériter.
- Attention : une référence `final` vers une liste empêche de changer **de liste**, pas de modifier son contenu.

## Pièges fréquents

- Oublier `new` : `Compte c; c.deposer(5);` → variable non initialisée, ou `NullPointerException` pour un attribut.
- Écrire `void Compte(...)` : ce n'est plus un constructeur mais une méthode.
- Paramètre qui masque l'attribut sans `this` : `solde = solde;` ne fait rien.
- Comparer deux objets avec `==` : voir la fiche [equals et hashCode](fiche:28-equals-hashcode).

Exemples : **« Classes, objets, static et final »** ; générateur **« Classe encapsulée »** (onglet Sans IA).
