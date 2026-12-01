/** Correction de l'exercice « quatre fonctions récursives ». */
public class ExerciceRecursif {

    /**
     * Cas de base : n < 10 (un seul chiffre).
     * Progression : n / 10 retire un chiffre.
     * Complexité : O(nombre de chiffres) = O(log n) appels.
     */
    public static int nombreDeChiffres(int n) {
        if (n < 0) {
            throw new IllegalArgumentException("n doit être positif");
        }
        if (n < 10) {
            return 1;
        }
        return 1 + nombreDeChiffres(n / 10);
    }

    /** Cas de base : n == 0. Progression : n / 10. Complexité O(log n). */
    public static int sommeDesChiffres(int n) {
        if (n < 0) {
            throw new IllegalArgumentException("n doit être positif");
        }
        if (n == 0) {
            return 0;
        }
        return n % 10 + sommeDesChiffres(n / 10);
    }

    /**
     * Cas de base : chaîne vide ou d'un caractère.
     * Progression : on retire le premier caractère et on le place à la fin.
     * Complexité : n appels, mais chaque substring et concaténation copie la chaîne : O(n²) au total.
     */
    public static String inverser(String s) {
        if (s.length() <= 1) {
            return s;
        }
        return inverser(s.substring(1)) + s.charAt(0);
    }

    /**
     * Cas de base : i est le dernier indice.
     * Progression : i + 1.
     * Complexité : O(n) appels, pile O(n).
     */
    public static int maximum(int[] t, int i) {
        if (i == t.length - 1) {
            return t[i];
        }
        int maxReste = maximum(t, i + 1);
        return Math.max(t[i], maxReste);
    }
}
