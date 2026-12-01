# ★ Iterator et Iterable

Mots-clés : iterator, iterable, itérateur, hasNext, next, remove, for-each, NoSuchElementException, ConcurrentModificationException, removeIf, parcours

## L'essentiel

| Interface | Rôle | Méthode à écrire |
|---|---|---|
| `Iterable<T>` (java.lang) | « je peux être parcouru » : une collection, un intervalle… | `Iterator<T> iterator()` |
| `Iterator<T>` (java.util) | « je parcours » : retient **où on en est** | `boolean hasNext()`, `T next()`, (facultatif) `void remove()` |

- `hasNext()` : reste-t-il un élément ? Ne doit **rien modifier** (on peut l'appeler plusieurs fois).
- `next()` : renvoie l'élément suivant **et avance**. S'il n'y en a plus : `NoSuchElementException`.
- `remove()` : supprime le dernier élément renvoyé par `next()`. Par défaut : `UnsupportedOperationException`.

Un `Iterable` fournit un **nouvel** itérateur à chaque appel d'`iterator()` : deux parcours sont indépendants.

## Le for-each

Tout objet `Iterable` (et tout tableau) peut être parcouru avec for-each :

```java
for (String s : liste) {
    System.out.println(s);
}
```

Le compilateur le transforme en :

```java
Iterator<String> it = liste.iterator();
while (it.hasNext()) {
    String s = it.next();
    System.out.println(s);
}
```

## Exemple complet : un itérateur personnalisé

```java
import java.util.Iterator;
import java.util.NoSuchElementException;

public class Compte implements Iterable<Integer> {
    private final int debut;
    private final int fin;

    public Compte(int debut, int fin) {
        this.debut = debut;
        this.fin = fin;
    }

    @Override
    public Iterator<Integer> iterator() {
        return new Iterator<Integer>() {
            private int courant = debut;        // état : prochaine valeur à renvoyer

            @Override
            public boolean hasNext() {
                return courant <= fin;
            }

            @Override
            public Integer next() {
                if (!hasNext()) {
                    throw new NoSuchElementException();
                }
                return courant++;               // renvoie puis avance
            }
        };
    }

    public static void main(String[] args) {
        for (int x : new Compte(3, 6)) {
            System.out.print(x + " ");          // 3 4 5 6
        }
        System.out.println();
    }
}
```

Exemples dans l'onglet *Sans IA* : **« Iterator et Iterable : intervalle, parcours, suppression »**.

## Itérateur d'une collection maison

Pour une classe qui stocke ses éléments dans un tableau, l'itérateur garde un **indice** :

```java
private class Parcours implements Iterator<T> {
    private int position = 0;
    public boolean hasNext() { return position < taille; }
    public T next() {
        if (!hasNext()) throw new NoSuchElementException();
        return elements[position++];
    }
}
public Iterator<T> iterator() { return new Parcours(); }
```

Pour une structure **chaînée**, il garde une référence vers le **maillon courant** (voir l'exercice « pile chaînée »).

## Fin d'itération

- `next()` après le dernier élément doit lever `NoSuchElementException` (contrat de l'interface).
- Ne pas renvoyer `null` pour signaler la fin : `null` peut être un élément valide.
- Toujours tester `hasNext()` avant `next()` dans une boucle `while`.

## Supprimer pendant un parcours

Modifier une `ArrayList`, `HashSet`… pendant un for-each provoque (en général) une `ConcurrentModificationException` :
l'itérateur détecte que la collection a changé « dans son dos ».

```java
for (String s : liste) {
    if (s.isEmpty()) {
        liste.remove(s);                // ERREUR : ConcurrentModificationException
    }
}
```

Solutions correctes :

```java
Iterator<String> it = liste.iterator();
while (it.hasNext()) {
    if (it.next().isEmpty()) {
        it.remove();                    // supprime via l'itérateur : autorisé
    }
}

liste.removeIf(s -> s.isEmpty());       // plus simple (Java 8+)
```

Limites :
- `it.remove()` ne peut être appelé qu'**une fois** par `next()` (sinon `IllegalStateException`).
- `List.of(...)`, `Collections.unmodifiableList(...)` : pas de suppression (`UnsupportedOperationException`).
- La détection n'est **pas garantie** dans tous les cas (« au mieux ») : ne jamais compter sur l'exception pour un programme correct.
- Ajouter pendant un parcours pose le même problème : construire une **nouvelle** liste à part.
- Une boucle `for (int i = 0; i < liste.size(); i++)` avec `remove(i)` ne lève pas d'exception mais **saute** l'élément suivant (penser à `i--` ou parcourir à l'envers).

## Modèle à adapter

```java
import java.util.Iterator;
import java.util.NoSuchElementException;

public class MaCollection<T> implements Iterable<T> {
    // ... stockage des éléments ...

    @Override
    public Iterator<T> iterator() {
        return new Iterator<T>() {
            // état du parcours (indice, maillon courant...)

            @Override
            public boolean hasNext() {
                return /* reste-t-il un élément ? */ false;
            }

            @Override
            public T next() {
                if (!hasNext()) {
                    throw new NoSuchElementException();
                }
                // renvoyer l'élément courant puis avancer
                return null;
            }
        };
    }
}
```

Générateur sans IA : formulaire **« Collection Iterable + itérateur »** (avec `remove()` en option).

## Exercice corrigé

Exemple **« Exercice corrigé : pile chaînée itérable et itérateur filtrant »** : `Pile<T>` parcourue du sommet vers le bas,
et `Filtre<T>` qui ne renvoie que les éléments vérifiant une condition (technique de lecture anticipée).

## Tester un itérateur

- Collection vide : `hasNext()` faux dès le départ.
- Ordre et nombre d'éléments renvoyés (comparer avec une `List` attendue).
- `hasNext()` appelé deux fois de suite ne saute pas d'élément.
- `next()` en trop → `NoSuchElementException`.
- Deux parcours successifs donnent le même résultat ; le parcours ne modifie pas la collection.
- Si `remove()` est fourni : supprimer le premier, le dernier, tous ; `remove()` deux fois → `IllegalStateException`.

## Pièges fréquents

- Faire avancer l'itérateur dans `hasNext()`.
- Renvoyer le même itérateur à chaque appel d'`iterator()` (le deuxième for-each ne parcourt rien).
- Appeler `it.next()` deux fois dans le même tour de boucle (on saute un élément sur deux).
- `Iterator` sans `import java.util.Iterator;` (alors qu'`Iterable` n'a pas besoin d'import).
- Oublier le type : `implements Iterable` au lieu de `implements Iterable<Integer>` (le for-each ne connaît plus le type).
