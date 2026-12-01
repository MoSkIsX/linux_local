import java.util.Iterator;
import java.util.NoSuchElementException;

/**
 * Les entiers de debut à fin (inclus), avec un pas.
 * Iterable<Integer> : la classe sait fournir un Iterator, donc on peut écrire for (int x : intervalle).
 * Aucun tableau n'est stocké : chaque valeur est calculée à la demande.
 */
public class Intervalle implements Iterable<Integer> {
    private final int debut;
    private final int fin;
    private final int pas;

    public Intervalle(int debut, int fin, int pas) {
        if (pas <= 0) {
            throw new IllegalArgumentException("le pas doit être > 0");
        }
        this.debut = debut;
        this.fin = fin;
        this.pas = pas;
    }

    public Intervalle(int debut, int fin) {
        this(debut, fin, 1);
    }

    /** Chaque appel crée un NOUVEL itérateur, indépendant des autres parcours. */
    @Override
    public Iterator<Integer> iterator() {
        return new Iterator<Integer>() {
            private int courant = debut;     // état du parcours : prochaine valeur à renvoyer

            @Override
            public boolean hasNext() {
                return courant <= fin;       // ne modifie rien : peut être appelé plusieurs fois
            }

            @Override
            public Integer next() {
                if (!hasNext()) {
                    throw new NoSuchElementException("intervalle terminé");
                }
                int valeur = courant;
                courant += pas;              // on avance
                return valeur;
            }
        };
    }
}
