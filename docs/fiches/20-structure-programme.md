# Structure d'un programme et méthode main

Mots-clés : main, classe, programme, structure, compiler, javac, java, println, commentaire, bloc

## L'essentiel

```java
public class Bonjour {                          // une classe public = un fichier Bonjour.java
    public static void main(String[] args) {    // point de départ du programme
        System.out.println("Bonjour !");        // instruction terminée par ;
    }
}
```

- Le fichier porte **exactement** le nom de la classe `public` (majuscules comprises) + `.java`.
- `main` doit s'écrire `public static void main(String[] args)`.
- Chaque instruction se termine par `;`. Les blocs sont délimités par `{ }`.
- Commentaires : `// sur une ligne`, `/* sur plusieurs lignes */`, `/** documentation */`.
- Java distingue majuscules et minuscules : `system.out` est une erreur.

## Compiler et exécuter

1. **Compiler** : `javac Bonjour.java` produit `Bonjour.class` (du *bytecode*).
2. **Exécuter** : `java Bonjour` (nom de la classe, sans `.class`).

Dans l'atelier : boutons **Compiler** puis **Exécuter** (les fichiers sont dans `src/`, le bytecode dans `build/`).
Un programme qui **compile** n'est pas forcément **correct** : il faut l'exécuter et le tester.

## Afficher

```java
System.out.println("texte");            // avec retour à la ligne
System.out.print("sans retour ");
System.out.printf("%d ans, %.2f m%n", 20, 1.756);   // %d entier, %.2f deux décimales, %s texte, %n retour
```

## Conventions de nommage

| Élément | Convention | Exemple |
|---|---|---|
| Classe, interface, record | `MajusculeAuDebut` | `CompteBancaire` |
| Méthode, variable | `minusculeAuDebut` | `calculerTotal`, `nombreEleves` |
| Constante | `MAJUSCULES_SOULIGNEES` | `TAUX_TVA` |
| Package | minuscules | `banque.modele` |

Éviter les accents dans les **noms** (classes, variables) ; ils sont permis dans les chaînes.

## Pièges fréquents

- `class Main` dans `main.java` : le nom du fichier doit correspondre.
- Oublier `static` dans `main` : « Main method not found ».
- Code écrit en dehors de toute méthode : « class, interface, enum, or record expected ».
- Accolade oubliée : « reached end of file while parsing ».

Exemple : **« Premier programme : variables, types, conversions »**.
