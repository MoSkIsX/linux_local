import java.util.Iterator;
import java.util.NoSuchElementException;

/** Pile chaînée générique : le dernier élément empilé est le premier dépilé (LIFO). */
public class Pile<T> implements Iterable<T> {

    /** Un maillon contient une valeur et un lien vers le maillon du dessous. */
    private static class Maillon<T> {
        final T valeur;
        final Maillon<T> suivant;

        Maillon(T valeur, Maillon<T> suivant) {
            this.valeur = valeur;
            this.suivant = suivant;
        }
    }

    private Maillon<T> haut = null;
    private int taille = 0;

    public void empiler(T valeur) {
        haut = new Maillon<>(valeur, haut);
        taille++;
    }

    public T depiler() {
        if (estVide()) {
            throw new NoSuchElementException("pile vide");
        }
        T v = haut.valeur;
        haut = haut.suivant;
        taille--;
        return v;
    }

    public T sommet() {
        if (estVide()) {
            throw new NoSuchElementException("pile vide");
        }
        return haut.valeur;
    }

    public boolean estVide() {
        return haut == null;
    }

    public int taille() {
        return taille;
    }

    /** Parcours du sommet vers le bas, sans modifier la pile. */
    @Override
    public Iterator<T> iterator() {
        return new Iterator<T>() {
            private Maillon<T> courant = haut;

            @Override
            public boolean hasNext() {
                return courant != null;
            }

            @Override
            public T next() {
                if (courant == null) {
                    throw new NoSuchElementException();
                }
                T v = courant.valeur;
                courant = courant.suivant;
                return v;
            }
        };
    }
}
