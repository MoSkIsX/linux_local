import java.util.ArrayList;
import java.util.Arrays;
import java.util.Comparator;
import java.util.List;
import java.util.Random;

public class TestsTris {

    record Carte(int valeur, String couleur) { }

    interface Tri {
        void trier(int[] t);
    }

    public static void main(String[] args) {
        String[] noms = {"selection", "insertion", "bulles", "fusion", "rapide"};
        Tri[] tris = {Tris::selection, Tris::insertion, Tris::bulles, Tris::fusion, Tris::rapide};
        Random hasard = new Random(2024);

        for (int k = 0; k < tris.length; k++) {
            // Cas limites
            int[] vide = {};
            tris[k].trier(vide);
            Verif.egal(0, vide.length, noms[k] + " : tableau vide");
            int[] un = {7};
            tris[k].trier(un);
            Verif.vrai(Arrays.equals(un, new int[] {7}), noms[k] + " : un seul élément");
            int[] egaux = {3, 3, 3};
            tris[k].trier(egaux);
            Verif.vrai(Arrays.equals(egaux, new int[] {3, 3, 3}), noms[k] + " : éléments tous égaux");

            // Comparaison avec Arrays.sort sur des tableaux aléatoires (avec doublons et négatifs)
            boolean ok = true;
            for (int essai = 0; essai < 300; essai++) {
                int[] a = new int[hasard.nextInt(40)];
                for (int i = 0; i < a.length; i++) {
                    a[i] = hasard.nextInt(21) - 10;
                }
                int[] attendu = a.clone();
                Arrays.sort(attendu);
                tris[k].trier(a);
                if (!Arrays.equals(a, attendu)) {
                    ok = false;
                }
            }
            Verif.vrai(ok, noms[k] + " : identique à Arrays.sort sur 300 tableaux aléatoires");
        }

        // Insertion : meilleur cas linéaire (n-1 comparaisons sur un tableau trié)
        int[] trie = new int[100];
        for (int i = 0; i < trie.length; i++) {
            trie[i] = i;
        }
        Tris.insertion(trie);
        Verif.egal(99L, Tris.comparaisons, "insertion sur tableau trié : n-1 comparaisons");
        Tris.selection(trie.clone());
        Verif.egal(4950L, Tris.comparaisons, "sélection : toujours n(n-1)/2 comparaisons");

        // Stabilité du tri fusion générique : à valeur égale, l'ordre d'origine est conservé
        List<Carte> cartes = new ArrayList<>();
        String[] couleurs = {"pique", "coeur", "trefle", "carreau"};
        for (int i = 0; i < 40; i++) {
            cartes.add(new Carte(hasard.nextInt(5), couleurs[i % 4] + i));
        }
        List<Carte> triees = Tris.fusionListe(cartes, Comparator.comparingInt(Carte::valeur));
        boolean stable = true;
        for (int i = 1; i < triees.size(); i++) {
            Carte a = triees.get(i - 1);
            Carte b = triees.get(i);
            if (a.valeur() > b.valeur()) {
                stable = false;
            }
            if (a.valeur() == b.valeur() && cartes.indexOf(a) > cartes.indexOf(b)) {
                stable = false;
            }
        }
        Verif.vrai(stable, "fusionListe : triée et stable");
        Verif.egal(40, triees.size(), "fusionListe : aucun élément perdu");
        Verif.bilan();
    }
}
