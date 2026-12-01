import java.util.ArrayList;
import java.util.Iterator;
import java.util.List;
import java.util.NoSuchElementException;

public class TestsIterateurs {
    static List<Integer> enListe(Iterable<Integer> source) {
        List<Integer> l = new ArrayList<>();
        for (int x : source) {
            l.add(x);
        }
        return l;
    }

    public static void main(String[] args) {
        Verif.egal(List.of(1, 2, 3), enListe(new Intervalle(1, 3)), "intervalle 1..3");
        Verif.egal(List.of(0, 3, 6, 9), enListe(new Intervalle(0, 10, 3)), "pas de 3 (10 non atteint)");
        Verif.egal(List.of(5), enListe(new Intervalle(5, 5)), "intervalle d'un seul élément");
        Verif.egal(List.of(), enListe(new Intervalle(5, 4)), "intervalle vide (debut > fin)");

        Iterator<Integer> it = new Intervalle(1, 2).iterator();
        Verif.vrai(it.hasNext() && it.hasNext(), "hasNext() ne fait pas avancer");
        Verif.egal(1, it.next(), "premier next()");
        Verif.egal(2, it.next(), "deuxième next()");
        Verif.vrai(!it.hasNext(), "plus d'élément");
        Verif.leve(NoSuchElementException.class, it::next, "next() en trop -> NoSuchElementException");
        Verif.leve(UnsupportedOperationException.class, () -> new Intervalle(1, 3).iterator().remove(),
                "remove() non implémenté -> UnsupportedOperationException (comportement par défaut)");

        Intervalle reutilisable = new Intervalle(1, 3);
        Verif.egal(enListe(reutilisable), enListe(reutilisable), "deux parcours successifs donnent le même résultat");
        Verif.leve(IllegalArgumentException.class, () -> new Intervalle(1, 3, 0), "pas nul refusé");
        Verif.bilan();
    }
}
