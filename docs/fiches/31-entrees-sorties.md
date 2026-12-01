# Entrées et sorties : clavier, arguments, fichiers

Mots-clés : Scanner, System.in, nextInt, nextLine, hasNext, args, arguments, fichier, Files, readAllLines, BufferedReader, écrire, printf

## Lire l'entrée standard (clavier)

```java
import java.util.Scanner;

Scanner sc = new Scanner(System.in);
int n = sc.nextInt();            // un entier
double x = sc.nextDouble();      // attention : dépend de la langue du système (virgule ou point)
String mot = sc.next();          // un mot (jusqu'à l'espace)
String ligne = sc.nextLine();    // le reste de la ligne
while (sc.hasNextInt()) { ... }  // lire jusqu'à la fin de l'entrée
```

Dans l'atelier, l'entrée se saisit dans l'onglet **Entrée standard** de la console **avant** d'exécuter
(ou en **mode interactif** pendant l'exécution). Sans entrée, `nextInt()` lève `NoSuchElementException`.

Pour accepter « 12,5 » et « 12.5 » : `Double.parseDouble(sc.next().replace(',', '.'))`.

**Piège classique** : après `nextInt()`, le retour à la ligne reste ; un `nextLine()` suivant renvoie une chaîne vide.
Solution : appeler un `nextLine()` supplémentaire, ou tout lire avec `nextLine()` puis `Integer.parseInt(...)`.

## Arguments de la ligne de commande

`main(String[] args)` reçoit les arguments (champ **Arguments** de l'atelier ; guillemets pour un argument avec espaces) :

```java
if (args.length < 1) {
    System.out.println("Usage : java Programme <nombre>");
    return;
}
int n = Integer.parseInt(args[0]);
```

## Fichiers texte

Le programme s'exécute depuis la **racine du projet** : un fichier importé (`donnees.csv`) s'ouvre avec un chemin relatif.

```java
import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.List;

List<String> lignes = Files.readAllLines(Path.of("donnees.csv"), StandardCharsets.UTF_8);   // lire
Files.writeString(Path.of("resultat.txt"), "Bonjour\n");                                    // écrire (Java 11+)
Files.write(Path.of("sortie.txt"), lignes, StandardCharsets.UTF_8);                         // écrire des lignes
```

Ces méthodes lèvent `IOException` (vérifiée) : `throws IOException` sur `main`, ou `try/catch`.
Exemple : **« Mini-projet : promotion d'étudiants »** (lecture d'un CSV).

## Afficher proprement

```java
System.out.printf("%-10s|%5d|%8.2f%n", "nom", 42, 3.14159);   // aligné à gauche, largeur 5, 2 décimales
String s = String.format("%03d", 7);                           // "007"
```

Générateurs sans IA : **« Lire des nombres (Scanner) »** et **« Menu console »**.
