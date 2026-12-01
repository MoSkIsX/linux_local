# Exercice : record Fraction

Écrire `record Fraction(long num, long den) implements Comparable<Fraction>` tel que :

1. Le constructeur compact refuse `den == 0` (`ArithmeticException`), **simplifie** par le PGCD
   et met le signe au numérateur : `new Fraction(2, -4)` donne `Fraction[num=-1, den=2]`.
2. Grâce à cette normalisation, `new Fraction(1, 2).equals(new Fraction(2, 4))` est **vrai**
   (equals généré compare les composants : il faut donc une forme unique).
3. Méthodes `plus(Fraction)`, `fois(Fraction)`, `valeur()` (double), et `compareTo`.
4. Une fabrique statique `Fraction.entier(long n)`.

Questions :
- Pourquoi ne peut-on pas écrire `this.num = ...` dans un constructeur compact ?
  *Réponse : les champs sont affectés automatiquement à la fin du constructeur compact ; on modifie les paramètres.*
- Pourquoi comparer `a/b` et `c/d` avec `a*d` et `c*b` plutôt qu'avec des `double` ?
  *Réponse : calcul exact sur des entiers (attention toutefois au débordement pour de très grandes valeurs).*

Correction : `src/Fraction.java` ; tests : `src/TestsFraction.java`.
