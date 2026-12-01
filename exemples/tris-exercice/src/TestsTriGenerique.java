import java.util.Arrays;
import java.util.Comparator;

public class TestsTriGenerique {
    public static void main(String[] args) {
        Integer[] nombres = {5, 2, 9, 1, 5, 6};
        TriGenerique.insertion(nombres, Comparator.naturalOrder());
        Verif.egal("[1, 2, 5, 5, 6, 9]", Arrays.toString(nombres), "entiers dans l'ordre naturel");

        String[] mots = {"poire", "kiwi", "abricot"};
        TriGenerique.insertion(mots, Comparator.reverseOrder());
        Verif.egal("[poire, kiwi, abricot]", Arrays.toString(mots), "chaînes en ordre inverse");

        Verif.vrai(TriGenerique.estTrie(new Integer[] {}, Comparator.naturalOrder()), "tableau vide trié");
        Verif.vrai(TriGenerique.estTrie(new Integer[] {1, 1, 2}, Comparator.naturalOrder()), "doublons acceptés");
        Verif.vrai(!TriGenerique.estTrie(new Integer[] {2, 1}, Comparator.naturalOrder()), "{2, 1} non trié");

        // Joueurs déjà rangés par nom
        Joueur[] joueurs = {
            new Joueur("Alice", 12), new Joueur("Bruno", 15), new Joueur("Chloé", 12),
            new Joueur("David", 20), new Joueur("Emma", 15), new Joueur("Farid", 12),
        };
        Comparator<Joueur> parScoreDecroissant = Comparator.comparingInt(Joueur::score).reversed();
        TriGenerique.insertion(joueurs, parScoreDecroissant);
        Verif.vrai(TriGenerique.estTrie(joueurs, parScoreDecroissant), "joueurs triés par score décroissant");
        StringBuilder ordre = new StringBuilder();
        for (Joueur j : joueurs) {
            ordre.append(j.nom()).append(' ');
        }
        Verif.egal("David Bruno Emma Alice Chloé Farid ", ordre.toString(),
                "stabilité : à score égal, l'ordre alphabétique initial est conservé");
        Verif.bilan();
    }
}
