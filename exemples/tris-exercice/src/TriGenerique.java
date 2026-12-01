import java.util.Comparator;

public class TriGenerique {

    /** Tri par insertion en place, stable. O(n) au mieux, O(n²) au pire. */
    public static <T> void insertion(T[] t, Comparator<? super T> ordre) {
        for (int i = 1; i < t.length; i++) {
            T cle = t[i];
            int j = i - 1;
            // décaler tant que t[j] est STRICTEMENT après cle (sinon : perte de stabilité)
            while (j >= 0 && ordre.compare(t[j], cle) > 0) {
                t[j + 1] = t[j];
                j--;
            }
            t[j + 1] = cle;
        }
    }

    /** Vrai si chaque élément est inférieur ou égal au suivant selon l'ordre donné. */
    public static <T> boolean estTrie(T[] t, Comparator<? super T> ordre) {
        for (int i = 1; i < t.length; i++) {
            if (ordre.compare(t[i - 1], t[i]) > 0) {
                return false;
            }
        }
        return true;
    }
}
