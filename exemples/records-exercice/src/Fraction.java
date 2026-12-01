/** Fraction toujours stockée sous forme irréductible, dénominateur positif. */
public record Fraction(long num, long den) implements Comparable<Fraction> {

    public Fraction {
        if (den == 0) {
            throw new ArithmeticException("dénominateur nul");
        }
        if (den < 0) {              // signe porté par le numérateur
            num = -num;
            den = -den;
        }
        long d = pgcd(Math.abs(num), den);
        num = num / d;
        den = den / d;
    }

    public static Fraction entier(long n) {
        return new Fraction(n, 1);
    }

    private static long pgcd(long a, long b) {
        return b == 0 ? (a == 0 ? 1 : a) : pgcd(b, a % b);
    }

    public Fraction plus(Fraction f) {
        return new Fraction(num * f.den + f.num * den, den * f.den);
    }

    public Fraction fois(Fraction f) {
        return new Fraction(num * f.num, den * f.den);
    }

    public double valeur() {
        return (double) num / den;
    }

    @Override
    public int compareTo(Fraction f) {
        return Long.compare(num * f.den, f.num * den);   // dénominateurs positifs : le sens est conservé
    }

    @Override
    public String toString() {      // on peut redéfinir toString dans un record
        return den == 1 ? String.valueOf(num) : num + "/" + den;
    }
}
