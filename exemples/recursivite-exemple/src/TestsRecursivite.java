import java.util.Random;

/** Tests des fonctions récursives : cas de base, cas courants, cas limites, comparaison avec l'itératif. */
public class TestsRecursivite {
    public static void main(String[] args) {
        // Factorielle
        Verif.egal(1L, Recursivite.factorielle(0), "0! = 1 (cas de base)");
        Verif.egal(1L, Recursivite.factorielle(1), "1! = 1");
        Verif.egal(120L, Recursivite.factorielle(5), "5! = 120");
        Verif.egal(2432902008176640000L, Recursivite.factorielle(20), "20! (plus grande valeur tenant dans un long)");
        for (int n = 0; n <= 20; n++) {
            Verif.vrai(Recursivite.factorielle(n) == Recursivite.factorielleIterative(n), "factorielle récursive = itérative, n=" + n);
        }
        Verif.leve(IllegalArgumentException.class, () -> Recursivite.factorielle(-1), "factorielle(-1) refusée");

        // Somme
        Verif.egal(0, Recursivite.somme(new int[] {}), "somme d'un tableau vide");
        Verif.egal(42, Recursivite.somme(new int[] {42}), "somme d'un seul élément");
        Verif.egal(14, Recursivite.somme(new int[] {3, 1, 4, 1, 5}), "somme de {3,1,4,1,5}");

        // Dichotomie : comparée à la version itérative sur des tableaux aléatoires triés
        int[] t = {1, 3, 5, 7, 9};
        Verif.egal(0, Recursivite.dichotomie(t, 1), "dichotomie : premier élément");
        Verif.egal(4, Recursivite.dichotomie(t, 9), "dichotomie : dernier élément");
        Verif.egal(-1, Recursivite.dichotomie(t, 6), "dichotomie : absent");
        Verif.egal(-1, Recursivite.dichotomie(new int[] {}, 6), "dichotomie : tableau vide");
        Random hasard = new Random(1);
        boolean coherent = true;
        for (int essai = 0; essai < 500; essai++) {
            int[] a = new int[hasard.nextInt(30)];
            int v = 0;
            for (int i = 0; i < a.length; i++) {
                v += 1 + hasard.nextInt(3);     // valeurs strictement croissantes
                a[i] = v;
            }
            int x = hasard.nextInt(v + 2);
            if (Recursivite.dichotomie(a, x) != Recursivite.dichotomieIterative(a, x)) {
                coherent = false;
            }
        }
        Verif.vrai(coherent, "dichotomie récursive = itérative sur 500 tableaux aléatoires");

        // Fibonacci
        long[] attendus = {0, 1, 1, 2, 3, 5, 8, 13, 21, 34, 55, 89};
        for (int n = 0; n < attendus.length; n++) {
            Verif.egal(attendus[n], Recursivite.fibNaif(n), "fibNaif(" + n + ")");
            Verif.egal(attendus[n], Recursivite.fibMemo(n), "fibMemo(" + n + ")");
        }
        Verif.egal(Recursivite.fibIteratif(80), Recursivite.fibMemo(80), "fibMemo(80) = fibIteratif(80)");
        Recursivite.compteurAppels = 0;
        Recursivite.fibMemo(40);
        Verif.vrai(Recursivite.compteurAppels < 100, "mémorisation : moins de 100 appels pour fib(40) (" + Recursivite.compteurAppels + ")");
        Verif.bilan();
    }
}
