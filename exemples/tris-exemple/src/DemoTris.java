import java.util.ArrayList;
import java.util.Arrays;
import java.util.Collections;
import java.util.Comparator;
import java.util.List;

public class DemoTris {

    interface Tri {
        void trier(int[] t);
    }

    public static void main(String[] args) {
        int[] depart = {5, 2, 9, 1, 5, 6};
        String[] noms = {"Sélection", "Insertion", "Bulles", "Fusion", "Rapide"};
        Tri[] tris = {Tris::selection, Tris::insertion, Tris::bulles, Tris::fusion, Tris::rapide};

        // 1. Déroulement sur un petit tableau
        Tris.trace = true;
        for (int k = 0; k < tris.length; k++) {
            int[] t = depart.clone();
            System.out.println(noms[k] + " sur " + Arrays.toString(t) + " :");
            tris[k].trier(t);
            System.out.println("   => " + Arrays.toString(t) + " (" + Tris.comparaisons + " comparaisons)");
            System.out.println();
        }
        Tris.trace = false;

        // 2. Nombre de comparaisons : tableau déjà trié vs ordre inverse (n = 1000)
        int n = 1000;
        int[] croissant = new int[n];
        int[] decroissant = new int[n];
        for (int i = 0; i < n; i++) {
            croissant[i] = i;
            decroissant[i] = n - i;
        }
        System.out.println("Comparaisons pour n = " + n + "     déjà trié | ordre inverse");
        for (int k = 0; k < tris.length; k++) {
            tris[k].trier(croissant.clone());
            long c1 = Tris.comparaisons;
            tris[k].trier(decroissant.clone());
            long c2 = Tris.comparaisons;
            System.out.printf("  %-10s %12d | %d%n", noms[k], c1, c2);
        }

        // 3. Utiliser les tris standard de Java (à privilégier en pratique)
        System.out.println();
        int[] t = {4, 1, 3};
        Arrays.sort(t);                                        // tableau de primitifs
        System.out.println("Arrays.sort : " + Arrays.toString(t));

        List<String> mots = new ArrayList<>(List.of("poire", "Kiwi", "abricot", "banane"));
        Collections.sort(mots);                                // ordre naturel (majuscules avant minuscules !)
        System.out.println("Collections.sort : " + mots);
        mots.sort(String.CASE_INSENSITIVE_ORDER);              // ordre insensible à la casse
        System.out.println("Insensible à la casse : " + mots);
        mots.sort(Comparator.comparingInt(String::length).thenComparing(Comparator.naturalOrder()));
        System.out.println("Par longueur puis alphabet : " + mots);

        // 4. Tri fusion générique sur une liste d'objets
        List<String> triee = Tris.fusionListe(List.of("chat", "ane", "zebre", "bison"), Comparator.naturalOrder());
        System.out.println("fusionListe : " + triee);
    }
}
