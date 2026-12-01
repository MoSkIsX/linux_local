# Tableaux, chaînes et collections courantes

Mots-clés : tableau, array, length, String, StringBuilder, split, substring, List, ArrayList, Set, HashSet, TreeSet, Map, HashMap, TreeMap, Deque, ArrayDeque, Arrays, Collections

## Tableaux

```java
int[] t = new int[5];                 // 5 cases valant 0
int[] u = {3, 1, 4};                  // initialisé
t[0] = 10;                            // indices de 0 à length - 1
int n = u.length;                     // pas de parenthèses
int[][] grille = new int[3][4];       // 3 lignes, 4 colonnes
System.out.println(Arrays.toString(u));   // [3, 1, 4]
int[] copie = u.clone();              // vraie copie (int[] v = u; ne copie pas)
```

Taille **fixe**. Pour une taille variable : `ArrayList`.

## Chaînes (String)

Les `String` sont **immuables** : chaque « modification » crée une nouvelle chaîne.

| Méthode | Résultat |
|---|---|
| `s.length()` | longueur |
| `s.charAt(i)` | caractère à l'indice i |
| `s.substring(a, b)` | de a inclus à b exclu |
| `s.indexOf("x")` | position ou −1 |
| `s.contains("x")`, `startsWith`, `endsWith` | booléen |
| `s.toUpperCase()`, `toLowerCase()`, `trim()`, `strip()` | nouvelle chaîne |
| `s.split(";")` | tableau de morceaux |
| `s.equals(t)`, `s.equalsIgnoreCase(t)` | égalité de contenu |
| `s.compareTo(t)` | ordre alphabétique (signe) |
| `String.join(", ", liste)` | assemblage |

Construire une chaîne dans une boucle : `StringBuilder sb = new StringBuilder(); sb.append(x); sb.toString();`

## Collections (java.util)

| Interface | Implémentation courante | Caractéristiques |
|---|---|---|
| `List<E>` | `ArrayList` | ordonnée, indices, doublons permis |
| `Set<E>` | `HashSet` (sans ordre), `TreeSet` (trié) | sans doublon |
| `Map<K, V>` | `HashMap`, `TreeMap` (clés triées) | associe une clé à une valeur |
| `Deque<E>` | `ArrayDeque` | pile (`push`/`pop`) et file (`offer`/`poll`) |

```java
List<String> l = new ArrayList<>();
l.add("a"); l.add(0, "b"); l.get(0); l.set(0, "c"); l.remove("a"); l.size(); l.contains("c");

Map<String, Integer> m = new HashMap<>();
m.put("pomme", 3);
m.put("pomme", m.getOrDefault("pomme", 0) + 1);     // compter
for (Map.Entry<String, Integer> e : m.entrySet()) { e.getKey(); e.getValue(); }

Set<Integer> s = new HashSet<>(List.of(1, 2, 2, 3));   // {1, 2, 3}
```

- Les collections contiennent des **objets** : `List<Integer>` (pas `List<int>`).
- `List.of(...)`, `Set.of(...)`, `Map.of(...)` créent des collections **non modifiables**.
- `Collections.sort(l)`, `Collections.max(l)`, `Collections.reverse(l)`, `Collections.shuffle(l)`.

## Pièges fréquents

- `liste.remove(1)` sur une `List<Integer>` supprime l'**indice** 1 ; pour la valeur : `liste.remove(Integer.valueOf(1))`.
- Comparer des `Integer` avec `==` (faux au-delà de 127) : utiliser `equals`.
- `t.length` (tableau), `s.length()` (String), `l.size()` (collection).
- Modifier une collection dans un for-each : voir la fiche [Iterator et Iterable](fiche:14-iterator-iterable).

Exemple : **« Collections : List, Set, Map, Deque »**.
