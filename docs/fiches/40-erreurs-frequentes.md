# Erreurs fréquentes : compilation et exécution

Mots-clés : erreur, cannot find symbol, expected, incompatible types, missing return, NullPointerException, ArrayIndexOutOfBoundsException, StackOverflowError, NumberFormatException, InputMismatchException, ConcurrentModificationException, javac

## Lire un message de javac

```
src/Main.java:7: error: cannot find symbol
        totl = total + i;
        ^
  symbol:   variable totl
  location: class Main
```

- `src/Main.java:7` : fichier et **ligne** (cliquer dessus dans l'atelier).
- `cannot find symbol` : le **type** d'erreur. Le `^` montre la position.
- Corriger **la première erreur** puis recompiler : les suivantes en sont souvent la conséquence.

## Erreurs de compilation

| Message (anglais) | Signification | Correction habituelle |
|---|---|---|
| `';' expected` | point-virgule manquant | regarder la fin de la ligne indiquée **ou de la précédente** |
| `cannot find symbol` | nom inconnu | orthographe, majuscules, déclaration, `import` manquant |
| `incompatible types: String cannot be converted to int` | mauvais type | `Integer.parseInt(...)`, changer le type |
| `possible lossy conversion from double to int` | perte de précision | cast `(int)` ou type `double` |
| `missing return statement` | un chemin sans `return` | ajouter `return` à la fin ou dans le `else` |
| `variable x might not have been initialized` | lue avant d'avoir une valeur | initialiser à la déclaration |
| `variable x is already defined` | déclarée deux fois | retirer le type à la 2e utilisation |
| `class X is public, should be declared in a file named X.java` | nom de fichier | renommer fichier ou classe |
| `non-static method ... cannot be referenced from a static context` | appel depuis `main` | créer un objet ou rendre la méthode static |
| `unreported exception ... must be caught or declared to be thrown` | exception vérifiée | `try/catch` ou `throws` |
| `reached end of file while parsing` | `}` manquante | compter les accolades |
| `class, interface, enum, or record expected` | code hors de la classe | une `}` en trop plus haut |
| `cannot be applied to given types` | mauvais arguments | comparer « required » et « found » |
| `has private access` | membre private | utiliser un getter |
| `is not abstract and does not override abstract method` | méthode d'interface manquante | l'ajouter avec la même signature |
| `method does not override or implement a method from a supertype` | `@Override` sur une signature erronée | vérifier nom et paramètres |
| `bad operand types for binary operator` | opérateur impossible | comparer des objets avec `equals`/`compareTo` |
| `unreachable statement` | instruction après `return`/`break` | la déplacer |
| `package ... does not exist` | import inconnu | orthographe, ou importer le `.jar` |
| `class file has wrong version 65.0, should be 61.0` | `.class` pour Java 21 utilisé avec Java 17 | installer un JDK plus récent |

## Erreurs à l'exécution

| Exception | Cause habituelle |
|---|---|
| `NullPointerException` | objet non créé (`null`) utilisé ; le message indique souvent lequel |
| `ArrayIndexOutOfBoundsException` | indice < 0 ou ≥ `length` ; boucle avec `<=` |
| `IndexOutOfBoundsException` | `liste.get(i)` hors limites |
| `StringIndexOutOfBoundsException` | `charAt`/`substring` hors limites |
| `StackOverflowError` | récursivité sans cas de base atteint |
| `ArithmeticException: / by zero` | division entière par 0 |
| `NumberFormatException` | `parseInt` sur un texte non numérique (espace, virgule) |
| `InputMismatchException` | `Scanner.nextInt()` sur autre chose qu'un entier |
| `NoSuchElementException` | `Scanner` sans entrée ; `next()` d'un itérateur terminé |
| `ConcurrentModificationException` | collection modifiée pendant un for-each |
| `ClassCastException` | cast vers un type qui ne correspond pas |
| `UnsupportedOperationException` | modification d'une liste non modifiable (`List.of`) |
| `OutOfMemoryError` | liste qui grossit sans fin, ou mémoire trop faible (Réglages) |
| `Could not find or load main class` | mauvais nom de classe (oubli du package) ou projet non compilé |

## Lire une pile d'appels

```
Exception in thread "main" java.lang.NullPointerException: Cannot invoke "String.length()" because "nom" is null
	at Etudiant.initiale(Etudiant.java:12)
	at Main.main(Main.java:8)
```

Ligne 1 : type et message. Puis, de haut en bas : où l'erreur s'est produite, puis qui a appelé.
Aller à la **première ligne qui concerne vos fichiers**.

L'atelier affiche une explication en français sous la console et propose **Demander une correction** pour l'IA.
Exemple d'entraînement : **« Démonstration : comprendre les erreurs de compilation »**.
