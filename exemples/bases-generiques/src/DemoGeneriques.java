import java.util.List;

public class DemoGeneriques {

    /** Méthode générique bornée : T doit savoir se comparer à lui-même. */
    static <T extends Comparable<T>> T max(List<T> liste) {
        if (liste.isEmpty()) {
            throw new IllegalArgumentException("liste vide");
        }
        T meilleur = liste.get(0);
        for (T x : liste) {
            if (x.compareTo(meilleur) > 0) {
                meilleur = x;
            }
        }
        return meilleur;
    }

    /** Joker « ? extends Number » : accepte List<Integer>, List<Double>... en lecture. */
    static double somme(List<? extends Number> nombres) {
        double s = 0;
        for (Number n : nombres) {
            s += n.doubleValue();
        }
        return s;
    }

    public static void main(String[] args) {
        Paire<String, Integer> p = new Paire<>("âge", 42);
        String cle = p.getPremier();          // pas de conversion : le type est connu
        int valeur = p.getSecond();           // auto-unboxing Integer -> int
        System.out.println(p + " -> " + cle + " = " + valeur + " ; inversée : " + p.inverser());

        System.out.println("max entiers : " + max(List.of(3, 17, 5)));
        System.out.println("max chaînes : " + max(List.of("poire", "abricot", "zeste")));
        System.out.println("somme : " + somme(List.of(1, 2, 3)) + " et " + somme(List.of(1.5, 2.5)));

        // Les types primitifs ne sont pas permis : List<int> est interdit, on écrit List<Integer>.
        // List<Object> objets = List.of("a");  serait accepté, mais
        // List<Object> objets = listeDeString; est refusé : List<String> n'est pas une List<Object>.
    }
}
