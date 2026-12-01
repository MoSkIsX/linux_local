import java.util.ArrayList;
import java.util.Comparator;
import java.util.List;

public class TestsComparaison {
    static int signe(int x) {
        return Integer.signum(x);
    }

    public static void main(String[] args) {
        Personne a = new Personne("Martin", "Léa", 31);
        Personne b = new Personne("Martin", "Hugo", 19);
        Personne c = new Personne("Durand", "Paul", 25);

        Verif.egal(1, signe(a.compareTo(b)), "même nom : prénom Léa après Hugo");
        Verif.egal(-1, signe(b.compareTo(a)), "antisymétrie : signe opposé");
        Verif.egal(0, a.compareTo(new Personne("Martin", "Léa", 31)), "égaux : 0");
        Verif.vrai(a.equals(new Personne("Martin", "Léa", 31)), "cohérent avec equals");
        Verif.vrai(c.compareTo(b) < 0 && b.compareTo(a) < 0 && c.compareTo(a) < 0, "transitivité : c < b < a donc c < a");

        List<Produit> produits = new ArrayList<>(List.of(
                new Produit("stylo", 1.5, 120), new Produit("cahier", 3.2, 40),
                new Produit("gomme", 1.5, 300), new Produit("agenda", 12.0, 40)));
        produits.sort(Comparator.comparingDouble(Produit::prix).thenComparing(Produit::nom));
        Verif.egal("gomme", produits.get(0).nom(), "prix puis nom : gomme avant stylo à prix égal");
        Verif.egal("agenda", produits.get(3).nom(), "le plus cher en dernier");

        produits.sort(Comparator.comparingInt(Produit::stock).reversed().thenComparing(Produit::nom));
        Verif.egal(List.of("gomme", "stylo", "agenda", "cahier"),
                produits.stream().map(Produit::nom).toList(), "stock décroissant puis nom");

        Comparator<Integer> faux = (x, y) -> x - y;
        Verif.vrai(faux.compare(Integer.MAX_VALUE, -10) < 0, "la soustraction déborde (résultat faux)");
        Verif.vrai(Integer.compare(Integer.MAX_VALUE, -10) > 0, "Integer.compare ne déborde pas");
        Verif.bilan();
    }
}
