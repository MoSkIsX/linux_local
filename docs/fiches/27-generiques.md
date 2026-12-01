# Génériques

Mots-clés : générique, génériques, generics, type paramétré, <T>, <E>, <K, V>, extends, super, joker, wildcard, diamant

## L'essentiel

Les génériques paramètrent une classe ou une méthode par un **type** : `List<String>`, `Map<String, Integer>`.
Le compilateur vérifie alors les types et on évite les conversions.

```java
public class Boite<T> {
    private T contenu;
    public void mettre(T x) { contenu = x; }
    public T prendre() { return contenu; }
}

Boite<String> b = new Boite<>();     // <> « diamant » : type déduit
b.mettre("livre");
String s = b.prendre();             // pas de cast
// b.mettre(42);                    // erreur de compilation : 42 n'est pas un String
```

Noms habituels : `T` (type), `E` (élément), `K`/`V` (clé/valeur).

## Méthodes génériques

```java
static <T> T premier(List<T> liste) {
    return liste.get(0);
}

static <T extends Comparable<T>> T max(List<T> liste) {      // borne : T doit être comparable
    T m = liste.get(0);
    for (T x : liste) {
        if (x.compareTo(m) > 0) m = x;
    }
    return m;
}
```

## Jokers (wildcards)

- `List<? extends Number>` : une liste de Number **ou d'un sous-type** (Integer, Double…), en **lecture**.
- `Comparator<? super T>` : un comparateur de T **ou d'un parent** de T (ex. `Comparator<Object>` pour des String).
- `List<String>` n'est **pas** une `List<Object>` (sinon on pourrait y ajouter n'importe quoi).

## Limites

- Pas de types primitifs : `List<Integer>`, pas `List<int>` (conversion automatique *autoboxing*).
- Pas de `new T()` ni `new T[n]` (« generic array creation ») : utiliser une `ArrayList<T>`, ou `(T[]) new Object[n]` avec `@SuppressWarnings("unchecked")`.
- Les types génériques sont effacés à l'exécution : `instanceof List<String>` est impossible.

## Pièges fréquents

- Type « brut » `List l = new ArrayList();` : avertissement « unchecked » et perte des vérifications.
- Oublier `<T>` avant le type de retour d'une méthode générique static.

Exemple : **« Génériques : classes et méthodes paramétrées »**.
