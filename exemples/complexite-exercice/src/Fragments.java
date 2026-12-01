/** Fragments à analyser. Le compteur ops compte les passages dans la ligne la plus interne. */
public class Fragments {
    static long ops = 0;

    static void f1(int n) {
        for (int i = 0; i < n; i++) {
            for (int j = 0; j < 10; j++) {
                ops++;
            }
        }
    }

    static void f2(int n) {
        for (int i = 1; i < n; i = i * 2) {
            ops++;
        }
    }

    static void f3(int n) {
        for (int i = 0; i < n; i++) {
            for (int j = 0; j < i; j++) {
                ops++;
            }
        }
    }

    static void f4(int n) {
        for (int i = 0; i < n; i++) {
            for (int j = 1; j < n; j = j * 2) {
                ops++;
            }
        }
    }

    static void f5(int n) {
        for (int i = 0; i < n; i++) {
            for (int j = 0; j < n; j++) {
                for (int k = 0; k < n; k++) {
                    ops++;
                }
            }
        }
    }

    static void f6(int n) {
        ops++;
        if (n <= 1) {
            return;
        }
        f6(n / 2);
    }

    static void f7(int n) {
        ops++;
        if (n == 0) {
            return;
        }
        f7(n - 1);
        f7(n - 1);
    }

    static void f8(int n) {
        int i = 0;
        int j = n - 1;
        while (i < j) {
            ops++;
            if ((i + j) % 2 == 0) {
                i++;
            } else {
                j--;
            }
        }
    }
}
