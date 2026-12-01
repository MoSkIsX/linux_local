# Exercice : classement sportif

Record fourni : `Athlete(String nom, String pays, int points, double temps)`.

1. Écrire `Classement.ORDRE_MANUEL`, un `Comparator<Athlete>` écrit **à la main** (lambda avec des `if`) :
   points **décroissants**, puis temps **croissant**, puis nom (ordre alphabétique).
2. Écrire `Classement.ORDRE` avec `Comparator.comparingInt`, `reversed`, `thenComparingDouble`, `thenComparing`.
3. Écrire `List<Athlete> podium(List<Athlete> athletes)` : les 3 premiers, **sans modifier** la liste reçue.
4. Écrire `ORDRE_PAYS` : par pays, puis selon `ORDRE` à l'intérieur d'un même pays.

Pièges :
- `reversed()` inverse **tout** le comparateur construit jusque-là : placez-le juste après le premier critère.
- Comparer des `double` avec `Double.compare`, jamais par soustraction convertie en `int`.

Correction : `src/Classement.java` ; tests : `src/TestsClassement.java`.
