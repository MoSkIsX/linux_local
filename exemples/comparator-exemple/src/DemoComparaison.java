import java.util.ArrayList;
import java.util.Collections;
import java.util.Comparator;
import java.util.List;
import java.util.TreeSet;

public class DemoComparaison {

    static void afficher(String titre, List<?> liste) {
        System.out.println(titre);
        for (Object o : liste) {
            System.out.println("   " + o);
        }
    }

    public static void main(String[] args) {
        List<Personne> personnes = new ArrayList<>(List.of(
                new Personne("Martin", "Léa", 31), new Personne("Durand", "Paul", 25),
                new Personne("Martin", "Hugo", 19), new Personne("Bernard", "Zoé", 25)));

        // 1. Ordre naturel (Comparable) : Collections.sort ou liste.sort(null)
        Collections.sort(personnes);
        afficher("Ordre naturel (nom, prénom) :", personnes);

        // 2. Comparator : un ordre choisi au moment du tri, sans modifier la classe
        personnes.sort(Comparator.comparingInt(Personne::getAge));
        afficher("Par âge croissant (stable : à âge égal, l'ordre précédent est gardé) :", personnes);

        personnes.sort(Comparator.comparingInt(Personne::getAge).reversed()
                .thenComparing(Personne::getNom));
        afficher("Âge décroissant, puis nom :", personnes);

        // 3. Comparator écrit « à la main » (classe anonyme) : équivalent au comparingInt ci-dessus
        Comparator<Personne> parAge = new Comparator<Personne>() {
            @Override
            public int compare(Personne a, Personne b) {
                return Integer.compare(a.getAge(), b.getAge());
            }
        };
        System.out.println("compare(Hugo, Léa) = " + parAge.compare(personnes.get(3), personnes.get(0)) + " (négatif : Hugo avant)");

        // 4. Records et plusieurs critères
        List<Produit> produits = new ArrayList<>(List.of(
                new Produit("stylo", 1.5, 120), new Produit("cahier", 3.2, 40),
                new Produit("gomme", 1.5, 300), new Produit("agenda", 12.0, 40)));
        produits.sort(Comparator.comparingDouble(Produit::prix)
                .thenComparing(Produit::nom, Comparator.reverseOrder()));
        afficher("Prix croissant, puis nom décroissant :", produits);
        produits.sort(Comparator.comparingInt(Produit::stock).thenComparing(Produit::nom));
        afficher("Stock croissant, puis nom :", produits);
        System.out.println("Produit le moins cher : " + Collections.min(produits, Comparator.comparingDouble(Produit::prix)));

        // 5. Piège : comparer par soustraction déborde
        Comparator<Integer> faux = (a, b) -> a - b;
        Comparator<Integer> juste = Integer::compare;
        int grand = Integer.MAX_VALUE;
        int petit = -10;
        System.out.println("(a - b) : MAX_VALUE comparé à -10 = " + faux.compare(grand, petit) + " -> négatif : FAUX !");
        System.out.println("Integer.compare : " + juste.compare(grand, petit) + " -> positif : correct");

        // 6. TreeSet utilise compare : deux éléments « égaux » pour le comparateur sont fusionnés
        TreeSet<Produit> parPrix = new TreeSet<>(Comparator.comparingDouble(Produit::prix));
        parPrix.addAll(produits);
        System.out.println("TreeSet trié par prix seulement : " + parPrix.size() + " produits sur " + produits.size()
                + " (stylo et gomme ont le même prix !)");
    }
}
