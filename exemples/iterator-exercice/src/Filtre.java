import java.util.Iterator;
import java.util.NoSuchElementException;
import java.util.function.Predicate;

/** Itérateur qui ne laisse passer que les éléments vérifiant une condition. */
public class Filtre<T> implements Iterator<T> {
    private final Iterator<T> source;
    private final Predicate<T> condition;
    private T reserve;            // prochain élément valide déjà trouvé
    private boolean aReserve;     // vrai si reserve contient un élément (il peut valoir null)

    public Filtre(Iterator<T> source, Predicate<T> condition) {
        this.source = source;
        this.condition = condition;
    }

    @Override
    public boolean hasNext() {
        while (!aReserve && source.hasNext()) {    // lecture anticipée
            T candidat = source.next();
            if (condition.test(candidat)) {
                reserve = candidat;
                aReserve = true;
            }
        }
        return aReserve;
    }

    @Override
    public T next() {
        if (!hasNext()) {
            throw new NoSuchElementException();
        }
        aReserve = false;
        T v = reserve;
        reserve = null;
        return v;
    }
}
