# Exceptions : try, catch, finally

Mots-clés : exception, try, catch, finally, throw, throws, checked, vérifiée, RuntimeException, pile d'appels, stack trace, try-with-resources

## L'essentiel

Une **exception** signale une situation anormale. Non attrapée, elle arrête le programme et affiche la **pile d'appels** :

```
Exception in thread "main" java.lang.ArithmeticException: / by zero
	at Calcul.diviser(Calcul.java:5)
	at Calcul.main(Calcul.java:10)
```

Lire : le **type** et le **message** (1re ligne), puis la première ligne `at` qui concerne **votre** code (fichier et ligne).

## Attraper

```java
try {
    int n = Integer.parseInt(texte);
    System.out.println(100 / n);
} catch (NumberFormatException e) {
    System.out.println("Pas un nombre : " + texte);
} catch (ArithmeticException e) {
    System.out.println("Division par zéro");
} finally {
    System.out.println("Toujours exécuté (fermeture de ressources...)");
}
```

- Les `catch` sont testés dans l'ordre : le plus **spécifique** d'abord.
- `catch (A | B e)` attrape plusieurs types.
- Ne pas laisser un `catch` vide : au minimum afficher `e.getMessage()`.

## Lever et déclarer

```java
public void retirer(double montant) {
    if (montant > solde) {
        throw new IllegalArgumentException("solde insuffisant");   // throw : lever
    }
    solde -= montant;
}

public String lire(Path p) throws IOException {      // throws : déclarer une exception vérifiée
    return Files.readString(p);
}
```

## Vérifiées ou non

| Catégorie | Exemples | Obligation |
|---|---|---|
| **Vérifiées** (héritent d'`Exception`) | `IOException`, `FileNotFoundException` | les attraper **ou** les déclarer avec `throws` |
| **Non vérifiées** (héritent de `RuntimeException`) | `NullPointerException`, `IllegalArgumentException`, `ArrayIndexOutOfBoundsException`, `ArithmeticException`, `NumberFormatException` | aucune |
| **Erreurs** (`Error`) | `StackOverflowError`, `OutOfMemoryError` | ne pas les attraper en général |

Exception personnalisée : `public class StockVideException extends RuntimeException { public StockVideException(String m) { super(m); } }`.

## try-with-resources

Ferme automatiquement les ressources (fichiers, Scanner…) :

```java
try (BufferedReader r = Files.newBufferedReader(Path.of("donnees.txt"))) {
    String ligne;
    while ((ligne = r.readLine()) != null) {
        System.out.println(ligne);
    }
} catch (IOException e) {
    System.out.println("Lecture impossible : " + e.getMessage());
}
```

## Pièges fréquents

- « unreported exception ... must be caught or declared to be thrown » : exception vérifiée non traitée.
- Attraper `Exception` partout : masque les vraies erreurs.
- Un `return` dans `finally` écrase le résultat ou l'exception.

Exemples : **« Exceptions : try, catch, finally, throw, throws »** ; générateur **« Exception personnalisée »**.
La fiche [Erreurs fréquentes](fiche:40-erreurs-frequentes) explique les messages courants.
