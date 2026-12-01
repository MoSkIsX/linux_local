# Compléter des méthodes existantes

1. Ouvrez `src/OutilsNotes.java`.
2. **Exécuter** `TestsOutilsNotes` : les tests de `mediane` et `compterAuDessus` échouent (méthodes vides).
3. Onglet **Assistant IA**, mode **Compléter / modifier le fichier ouvert**, consigne par exemple :
   « Complète mediane (sans modifier la liste reçue) et compterAuDessus, sans changer les signatures. »
4. **Voir les différences**, puis **Appliquer**, **Compiler**, **Exécuter** les tests.

Solution possible (à ne lire qu'après essai) :

```java
public static double mediane(List<Double> notes) {
    if (notes.isEmpty()) {
        throw new IllegalArgumentException("liste vide");
    }
    List<Double> triees = new ArrayList<>(notes);
    Collections.sort(triees);
    int n = triees.size();
    if (n % 2 == 1) {
        return triees.get(n / 2);
    }
    return (triees.get(n / 2 - 1) + triees.get(n / 2)) / 2;
}

public static int compterAuDessus(List<Double> notes, double seuil) {
    int nb = 0;
    for (double note : notes) {
        if (note >= seuil) {
            nb++;
        }
    }
    return nb;
}
```
