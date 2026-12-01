# Variables, types, opérateurs et conversions

Mots-clés : variable, type, int, long, double, boolean, char, String, opérateur, division entière, modulo, cast, conversion, parseInt, var, constante

## Types primitifs et String

| Type | Contenu | Exemple | Remarque |
|---|---|---|---|
| `int` | entier sur 32 bits | `int n = 42;` | de −2 147 483 648 à 2 147 483 647 |
| `long` | entier sur 64 bits | `long grand = 3_000_000_000L;` | suffixe `L` |
| `double` | nombre à virgule | `double x = 3.14;` | **point** décimal ; valeurs approchées |
| `boolean` | `true` / `false` | `boolean ok = n > 0;` | |
| `char` | un caractère | `char c = 'A';` | apostrophes simples |
| `String` | texte (objet) | `String s = "Bonjour";` | guillemets ; immuable |

Déclarer puis affecter : `int n; n = 5;`. Une variable **locale** doit recevoir une valeur avant d'être lue.

## Opérateurs

- Arithmétiques : `+ - * / %` (`%` : reste). `7 / 2` vaut **3** (division entière entre deux `int`) ; `7 / 2.0` vaut 3.5.
- Comparaison : `== != < <= > >=` (pour les `String` : `equals`, pas `==`).
- Logiques : `&&` (et), `||` (ou), `!` (non). `&&` et `||` n'évaluent la droite que si nécessaire.
- Raccourcis : `x += 3;` `x++;` `x--;`
- Concaténation : `"total : " + 3 + 4` donne `"total : 34"` ; écrire `"total : " + (3 + 4)`.

## Conversions

```java
double d = 7;                       // int -> double : automatique (élargissement)
int i = (int) 7.9;                  // double -> int : cast explicite, TRONQUE : 7
long r = Math.round(7.5);           // arrondi : 8 (renvoie un long)
int n = Integer.parseInt("42");     // String -> int (NumberFormatException si invalide)
double x = Double.parseDouble("3.5");
String s = String.valueOf(42);      // nombre -> String (ou "" + 42)
char c = "abc".charAt(0);           // String -> char
int code = 'A';                     // char -> int : 65
double moyenne = (double) somme / nb;   // éviter la division entière
```

## Dépassement et précision

- `Integer.MAX_VALUE + 1` donne `Integer.MIN_VALUE` **sans erreur** : utiliser `long` si nécessaire.
- `0.1 + 0.2` vaut `0.30000000000000004` : comparer des `double` avec une tolérance `Math.abs(a - b) < 1e-9`.

## Constantes et var

```java
final int MAX = 100;           // ne peut plus être modifiée
var liste = new ArrayList<String>();   // type déduit (Java 10+), uniquement pour les variables locales
```

## Pièges fréquents

- `int moyenne = somme / n;` : division entière, partie décimale perdue.
- `if (s == "oui")` : compare les références ; écrire `"oui".equals(s)`.
- `double prix = 12,5;` : erreur ; le séparateur décimal est le point.
- « possible lossy conversion from double to int » : ajouter un cast `(int)` ou changer le type.
