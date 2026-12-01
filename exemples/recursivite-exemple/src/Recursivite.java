/**
 * Exemples de récursivité.
 * Une méthode récursive s'appelle elle-même sur un problème PLUS PETIT,
 * jusqu'à un CAS DE BASE résolu directement (sans appel récursif).
 */
public class Recursivite {

    /** Nombre d'appels effectués (pour comparer les versions de Fibonacci). */
    static long compteurAppels = 0;

    // ---------- Factorielle ----------

    /** n! = n × (n-1) × ... × 1, avec 0! = 1. Temps O(n), pile O(n). */
    public static long factorielle(int n) {
        if (n < 0) {
            throw new IllegalArgumentException("n doit être positif : " + n);
        }
        if (n == 0) {
            return 1;                        // CAS DE BASE
        }
        return n * factorielle(n - 1);      // PROGRESSION : n - 1 se rapproche de 0
    }

    /** Version itérative : même résultat, mémoire O(1). */
    public static long factorielleIterative(int n) {
        long resultat = 1;
        for (int i = 2; i <= n; i++) {
            resultat = resultat * i;
        }
        return resultat;
    }

    // ---------- Somme d'un tableau ----------

    /** Somme de t[i] + t[i+1] + ... + t[t.length-1]. Temps O(n), pile O(n). */
    public static int somme(int[] t, int i) {
        if (i >= t.length) {
            return 0;                        // CAS DE BASE : plus aucun élément
        }
        return t[i] + somme(t, i + 1);       // PROGRESSION : i augmente
    }

    public static int somme(int[] t) {
        return somme(t, 0);
    }

    // ---------- Recherche dichotomique ----------

    /**
     * Cherche x dans le tableau TRIÉ t, entre les indices debut et fin inclus.
     * Renvoie l'indice trouvé, ou -1. À chaque appel la zone est divisée par 2 : O(log n).
     */
    public static int dichotomie(int[] t, int x, int debut, int fin) {
        if (debut > fin) {
            return -1;                                   // CAS DE BASE : zone vide
        }
        int milieu = debut + (fin - debut) / 2;          // et non (debut+fin)/2 : évite un débordement
        if (t[milieu] == x) {
            return milieu;                               // CAS DE BASE : trouvé
        }
        if (x < t[milieu]) {
            return dichotomie(t, x, debut, milieu - 1);  // on garde la moitié gauche
        }
        return dichotomie(t, x, milieu + 1, fin);        // on garde la moitié droite
    }

    public static int dichotomie(int[] t, int x) {
        return dichotomie(t, x, 0, t.length - 1);
    }

    /** Version itérative de la dichotomie (pile O(1)). */
    public static int dichotomieIterative(int[] t, int x) {
        int debut = 0;
        int fin = t.length - 1;
        while (debut <= fin) {
            int milieu = debut + (fin - debut) / 2;
            if (t[milieu] == x) {
                return milieu;
            } else if (x < t[milieu]) {
                fin = milieu - 1;
            } else {
                debut = milieu + 1;
            }
        }
        return -1;
    }

    // ---------- Fibonacci ----------

    /** Version naïve : environ 1,6^n appels. Temps exponentiel O(2^n), pile O(n). */
    public static long fibNaif(int n) {
        compteurAppels++;
        if (n <= 1) {
            return n;                                    // CAS DE BASE : fib(0)=0, fib(1)=1
        }
        return fibNaif(n - 1) + fibNaif(n - 2);          // deux appels : recalculs en cascade
    }

    /** Avec mémorisation : chaque fib(k) est calculé une seule fois. Temps O(n), mémoire O(n). */
    public static long fibMemo(int n, long[] memo) {
        compteurAppels++;
        if (n <= 1) {
            return n;
        }
        if (memo[n] != 0) {
            return memo[n];                              // déjà connu : pas de recalcul
        }
        memo[n] = fibMemo(n - 1, memo) + fibMemo(n - 2, memo);
        return memo[n];
    }

    public static long fibMemo(int n) {
        return fibMemo(n, new long[n + 1]);
    }

    /** Version itérative : temps O(n), mémoire O(1). */
    public static long fibIteratif(int n) {
        long a = 0;
        long b = 1;
        for (int i = 0; i < n; i++) {
            long suivant = a + b;
            a = b;
            b = suivant;
        }
        return a;
    }

    // ---------- Pile d'appels ----------

    /** Affiche la descente puis la remontée des appels (pile d'appels). */
    public static int sommeJusqua(int n, String indentation) {
        System.out.println(indentation + "appel sommeJusqua(" + n + ")");
        if (n == 0) {
            System.out.println(indentation + "  cas de base -> 0");
            return 0;
        }
        int r = n + sommeJusqua(n - 1, indentation + "  ");
        System.out.println(indentation + "retour de sommeJusqua(" + n + ") = " + r);
        return r;
    }

    /** Récursivité SANS cas de base : provoque un StackOverflowError. NE PAS FAIRE. */
    static int sansFin(int n) {
        return sansFin(n + 1) + 1;
    }

    public static void main(String[] args) {
        System.out.println("5! = " + factorielle(5) + " (itératif : " + factorielleIterative(5) + ")");
        System.out.println("somme {3, 1, 4, 1, 5} = " + somme(new int[] {3, 1, 4, 1, 5}));

        int[] trie = {2, 3, 5, 7, 11, 13, 17, 19, 23};
        System.out.println("indice de 13 : " + dichotomie(trie, 13) + " ; indice de 4 : " + dichotomie(trie, 4));

        System.out.println();
        System.out.println("Pile d'appels de sommeJusqua(3) :");
        sommeJusqua(3, "");

        System.out.println();
        for (int n : new int[] {10, 20, 30}) {
            compteurAppels = 0;
            long r1 = fibNaif(n);
            long naif = compteurAppels;
            compteurAppels = 0;
            long r2 = fibMemo(n);
            System.out.println("fib(" + n + ") = " + r1 + " : " + naif + " appels en naïf, "
                    + compteurAppels + " avec mémorisation (" + r2 + ")");
        }

        System.out.println();
        try {
            sansFin(0);
        } catch (StackOverflowError e) {
            System.out.println("Sans cas de base : StackOverflowError (la pile d'appels est pleine).");
        }
    }
}
