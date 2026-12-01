import java.util.ArrayList;
import java.util.LinkedList;
import java.util.List;

/**
 * La complexité décrit comment le nombre d'opérations grandit avec la taille n des données.
 * On la JUSTIFIE par un raisonnement ; on peut l'ILLUSTRER par un comptage ou une mesure.
 */
public class Complexite {

    static long operations = 0;

    /** O(1) : nombre d'opérations indépendant de n. */
    static int premier(int[] t) {
        operations++;
        return t[0];
    }

    /** O(log n) : la zone de recherche est divisée par 2 à chaque tour. */
    static int dichotomie(int[] t, int x) {
        int debut = 0;
        int fin = t.length - 1;
        while (debut <= fin) {
            operations++;
            int milieu = debut + (fin - debut) / 2;
            if (t[milieu] == x) {
                return milieu;
            } else if (t[milieu] < x) {
                debut = milieu + 1;
            } else {
                fin = milieu - 1;
            }
        }
        return -1;
    }

    /** O(n) : une boucle simple de n tours. */
    static long somme(int[] t) {
        long s = 0;
        for (int x : t) {
            operations++;
            s += x;
        }
        return s;
    }

    /** O(n log n) : tri fusion (log n niveaux, n opérations par niveau). */
    static void triFusion(int[] t, int[] aux, int debut, int fin) {
        if (debut >= fin) {
            return;
        }
        int milieu = (debut + fin) >>> 1;
        triFusion(t, aux, debut, milieu);
        triFusion(t, aux, milieu + 1, fin);
        int i = debut;
        int j = milieu + 1;
        for (int k = debut; k <= fin; k++) {
            operations++;
            if (j > fin || (i <= milieu && t[i] <= t[j])) {
                aux[k] = t[i++];
            } else {
                aux[k] = t[j++];
            }
        }
        System.arraycopy(aux, debut, t, debut, fin - debut + 1);
    }

    /** O(n²) : deux boucles imbriquées ; le tour interne fait n-1, n-2, ... 1 itérations -> n(n-1)/2. */
    static int pairesEgales(int[] t) {
        int nb = 0;
        for (int i = 0; i < t.length; i++) {
            for (int j = i + 1; j < t.length; j++) {
                operations++;
                if (t[i] == t[j]) {
                    nb++;
                }
            }
        }
        return nb;
    }

    /** O(2^n) : nombre de sous-ensembles de n éléments dont la somme vaut cible. */
    static int sousEnsembles(int[] t, int i, int cible) {
        operations++;
        if (i == t.length) {
            return cible == 0 ? 1 : 0;
        }
        return sousEnsembles(t, i + 1, cible - t[i]) + sousEnsembles(t, i + 1, cible);
    }

    static int[] tableau(int n) {
        int[] t = new int[n];
        for (int i = 0; i < n; i++) {
            t[i] = i;
        }
        return t;
    }

    public static void main(String[] args) {
        System.out.println("1) Nombre d'opérations quand n double (comptage exact, indépendant de la machine)");
        System.out.printf("%8s %8s %10s %8s %12s %12s%n", "n", "O(1)", "O(log n)", "O(n)", "O(n log n)", "O(n²)");
        for (int n = 1000; n <= 16000; n *= 2) {
            int[] t = tableau(n);
            long[] c = new long[5];
            operations = 0; premier(t); c[0] = operations;
            operations = 0; dichotomie(t, -1); c[1] = operations;
            operations = 0; somme(t); c[2] = operations;
            operations = 0; triFusion(t.clone(), new int[n], 0, n - 1); c[3] = operations;
            operations = 0; pairesEgales(t); c[4] = operations;
            System.out.printf("%8d %8d %10d %8d %12d %12d%n", n, c[0], c[1], c[2], c[3], c[4]);
        }
        System.out.println("   Quand n double : O(log n) +1, O(n) x2, O(n log n) un peu plus que x2, O(n²) x4.");

        System.out.println();
        System.out.println("2) O(2^n) : chaque élément en plus DOUBLE le nombre d'appels");
        for (int n = 10; n <= 20; n += 2) {
            operations = 0;
            sousEnsembles(tableau(n), 0, 5);
            System.out.printf("   n = %2d : %,d appels%n", n, operations);
        }

        System.out.println();
        System.out.println("3) Mesure chronométrée de O(n²) (dépend de la machine et varie d'un essai à l'autre)");
        for (int n = 1000; n <= 8000; n *= 2) {
            int[] t = tableau(n);
            pairesEgales(t);                          // échauffement de la JVM
            long debut = System.nanoTime();
            pairesEgales(t);
            long ms = (System.nanoTime() - debut) / 1_000_000;
            System.out.printf("   n = %6d : %5d ms%n", n, ms);
        }

        System.out.println();
        System.out.println("4) Hypothèse sur les collections : get(i) est O(1) sur ArrayList, O(n) sur LinkedList");
        for (int n = 2500; n <= 10000; n *= 2) {
            List<Integer> a = new ArrayList<>();
            List<Integer> l = new LinkedList<>();
            for (int i = 0; i < n; i++) {
                a.add(i);
                l.add(i);
            }
            System.out.printf("   n = %6d : parcours par get(i) ArrayList %4d ms, LinkedList %5d ms%n",
                    n, chrono(a), chrono(l));
        }
        System.out.println("   Avec LinkedList, une boucle de get(i) devient O(n²) : utilisez for-each (itérateur).");
    }

    static long chrono(List<Integer> liste) {
        long debut = System.nanoTime();
        long s = 0;
        for (int i = 0; i < liste.size(); i++) {
            s += liste.get(i);
        }
        if (s == -1) {
            System.out.println();                     // empêche la JVM d'ignorer le calcul
        }
        return (System.nanoTime() - debut) / 1_000_000;
    }
}
