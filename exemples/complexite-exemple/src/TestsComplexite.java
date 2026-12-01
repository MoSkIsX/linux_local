/** Vérifie les comptages d'opérations (les justifications théoriques donnent des formules exactes ici). */
public class TestsComplexite {
    static long compter(Runnable r) {
        Complexite.operations = 0;
        r.run();
        return Complexite.operations;
    }

    public static void main(String[] args) {
        for (int n : new int[] {10, 100, 1000}) {
            int[] t = Complexite.tableau(n);
            Verif.egal(1L, compter(() -> Complexite.premier(t)), "O(1) : 1 opération pour n=" + n);
            Verif.egal((long) n, compter(() -> Complexite.somme(t)), "O(n) : n opérations pour n=" + n);
            Verif.egal((long) n * (n - 1) / 2, compter(() -> Complexite.pairesEgales(t)), "O(n²) : n(n-1)/2 pour n=" + n);
            long log = compter(() -> Complexite.dichotomie(t, -1));
            Verif.vrai(log <= 1 + (long) (Math.log(n) / Math.log(2)), "O(log n) : au plus 1 + log2(n) tours pour n=" + n + " (" + log + ")");
        }
        long a = compter(() -> Complexite.sousEnsembles(Complexite.tableau(10), 0, 5));
        long b = compter(() -> Complexite.sousEnsembles(Complexite.tableau(11), 0, 5));
        Verif.egal(2 * a + 1, b, "O(2^n) : un élément de plus double le nombre d'appels (+1)");
        Verif.egal((long) Math.pow(2, 11) - 1, a, "sousEnsembles(n=10) : 2^(n+1) - 1 appels");
        Verif.bilan();
    }
}
