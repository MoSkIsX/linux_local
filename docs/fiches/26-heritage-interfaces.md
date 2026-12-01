# Interfaces, classes abstraites, héritage et polymorphisme

Mots-clés : héritage, extends, super, override, interface, implements, abstract, abstraite, polymorphisme, instanceof, default, Object

## Héritage

```java
public class Animal {
    protected final String nom;
    public Animal(String nom) { this.nom = nom; }
    public String cri() { return "..."; }
}

public class Chien extends Animal {
    public Chien(String nom) {
        super(nom);                       // appel du constructeur parent, en PREMIÈRE ligne
    }
    @Override                             // vérifie qu'on redéfinit bien une méthode du parent
    public String cri() { return "Ouaf"; }
}
```

- Une classe n'a qu'**un** parent (`extends`). Toutes héritent de `Object` (`toString`, `equals`, `hashCode`).
- `super.methode()` appelle la version du parent.

## Classe abstraite

```java
public abstract class Forme {
    public abstract double aire();                     // pas de corps : les sous-classes DOIVENT la définir
    public String decrire() { return "aire = " + aire(); }   // méthode concrète partagée
}
```

On ne peut pas faire `new Forme()`. Utile quand des sous-classes partagent du code **et** un état.

## Interface

```java
public interface Payable {
    double montant();                                  // méthode abstraite (implicitement public)
    default String resume() { return "à payer : " + montant(); }   // méthode par défaut (Java 8+)
}

public class Facture implements Payable, Comparable<Facture> {   // plusieurs interfaces possibles
    private final double total;
    public Facture(double total) { this.total = total; }
    public double montant() { return total; }
    public int compareTo(Facture f) { return Double.compare(total, f.total); }
}
```

| | Interface | Classe abstraite |
|---|---|---|
| Héritage multiple | oui (`implements A, B`) | non (un seul `extends`) |
| Attributs d'instance | non (constantes seulement) | oui |
| Constructeur | non | oui |
| Usage | un **contrat** (« sait faire ») | une **base commune** (« est un ») |

## Polymorphisme

Une variable du type parent (ou de l'interface) peut désigner un objet de n'importe quelle sous-classe ;
la méthode exécutée est celle de l'**objet réel**, choisie à l'exécution.

```java
List<Forme> formes = List.of(new Cercle(1), new Rectangle(2, 3));
for (Forme f : formes) {
    System.out.println(f.aire());       // Cercle.aire() puis Rectangle.aire()
}
```

`instanceof` teste le type réel : `if (f instanceof Cercle) { Cercle c = (Cercle) f; ... }`.

## Pièges fréquents

- Oublier une méthode abstraite : « is not abstract and does not override abstract method ».
- Signature différente sans `@Override` : on **surcharge** au lieu de redéfinir (ex. `equals(Compte c)` au lieu de `equals(Object o)`).
- `super(...)` pas en première ligne, ou parent sans constructeur vide : erreur de compilation.
- Cast vers le mauvais type : `ClassCastException`.
- Les records ne peuvent pas hériter d'une classe, mais peuvent implémenter des interfaces.

Exemple : **« Héritage, classe abstraite, interface, polymorphisme »** ; générateur **« Interface + implémentations »**.
