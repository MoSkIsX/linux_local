import java.util.function.IntConsumer;

public class TestsFragments {
    static long compter(IntConsumer f, int n) {
        Fragments.ops = 0;
        f.accept(n);
        return Fragments.ops;
    }

    static int log2(int n) {
        return 31 - Integer.numberOfLeadingZeros(n);   // partie entière de log2(n)
    }

    public static void main(String[] args) {
        System.out.println("   n   f1      f2  f3        f4      f5          f6  f7 (n/20)  f8");
        for (int n = 16; n <= 256; n *= 2) {
            System.out.printf("%4d %6d %4d %8d %6d %10d %4d %8d %6d%n", n,
                    compter(Fragments::f1, n), compter(Fragments::f2, n), compter(Fragments::f3, n),
                    compter(Fragments::f4, n), compter(Fragments::f5, n), compter(Fragments::f6, n),
                    compter(Fragments::f7, n / 20), compter(Fragments::f8, n));
        }
        int n = 1024;
        Verif.egal(10L * n, compter(Fragments::f1, n), "f1 : 10n");
        Verif.egal((long) log2(n), compter(Fragments::f2, n), "f2 : log2(n) pour n puissance de 2");
        Verif.egal((long) n * (n - 1) / 2, compter(Fragments::f3, n), "f3 : n(n-1)/2");
        Verif.egal((long) n * log2(n), compter(Fragments::f4, n), "f4 : n log2(n)");
        Verif.egal(64L * 64 * 64, compter(Fragments::f5, 64), "f5 : n³ (n = 64)");
        Verif.egal((long) log2(n) + 1, compter(Fragments::f6, n), "f6 : log2(n) + 1 appels");
        Verif.egal((1L << 13) - 1, compter(Fragments::f7, 12), "f7 : 2^(n+1) - 1 appels (n = 12)");
        Verif.egal((long) n - 1, compter(Fragments::f8, n), "f8 : n - 1 tours");
        Verif.bilan();
    }
}
