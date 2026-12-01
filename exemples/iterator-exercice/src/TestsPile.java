import java.util.ArrayList;
import java.util.Iterator;
import java.util.List;
import java.util.NoSuchElementException;

public class TestsPile {
    public static void main(String[] args) {
        Pile<String> p = new Pile<>();
        Verif.vrai(p.estVide(), "nouvelle pile vide");
        Verif.leve(NoSuchElementException.class, p::depiler, "depiler sur pile vide");
        p.empiler("a");
        p.empiler("b");
        p.empiler("c");
        Verif.egal(3, p.taille(), "taille 3");
        Verif.egal("c", p.sommet(), "sommet = dernier empilé");

        List<String> vus = new ArrayList<>();
        for (String s : p) {
            vus.add(s);
        }
        Verif.egal(List.of("c", "b", "a"), vus, "for-each du sommet vers le bas");
        Verif.egal(3, p.taille(), "le parcours ne modifie pas la pile");
        Verif.egal("c", p.depiler(), "depiler renvoie c");
        Verif.egal("b", p.depiler(), "puis b");
        Verif.egal(1, p.taille(), "taille 1");

        Iterator<String> vide = new Pile<String>().iterator();
        Verif.vrai(!vide.hasNext(), "itérateur d'une pile vide");

        List<Integer> nombres = List.of(1, 2, 3, 4, 5, 6, 7, 8);
        Filtre<Integer> pairs = new Filtre<>(nombres.iterator(), x -> x % 2 == 0);
        List<Integer> res = new ArrayList<>();
        while (pairs.hasNext()) {
            res.add(pairs.next());
        }
        Verif.egal(List.of(2, 4, 6, 8), res, "filtre des nombres pairs");
        Verif.leve(NoSuchElementException.class, pairs::next, "filtre terminé");

        Filtre<Integer> aucun = new Filtre<>(nombres.iterator(), x -> x > 100);
        Verif.vrai(!aucun.hasNext(), "aucun élément valide");

        Filtre<Integer> f = new Filtre<>(List.of(10, 3, 20).iterator(), x -> x >= 10);
        Verif.vrai(f.hasNext() && f.hasNext(), "hasNext() répété ne saute pas d'élément");
        Verif.egal(10, f.next(), "premier filtré");
        Verif.egal(20, f.next(), "deuxième filtré");
        Verif.bilan();
    }
}
