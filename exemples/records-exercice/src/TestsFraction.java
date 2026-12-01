import java.util.ArrayList;
import java.util.Collections;
import java.util.List;

public class TestsFraction {
    public static void main(String[] args) {
        Fraction f = new Fraction(2, -4);
        Verif.egal(-1L, f.num(), "signe au numérateur et simplification");
        Verif.egal(2L, f.den(), "dénominateur positif");
        Verif.egal(new Fraction(1, 2), new Fraction(2, 4), "1/2 equals 2/4 grâce à la normalisation");
        Verif.egal(new Fraction(1, 2).hashCode(), new Fraction(3, 6).hashCode(), "hashCode cohérent");
        Verif.egal(new Fraction(0, 1), new Fraction(0, -7), "zéro unique");
        Verif.leve(ArithmeticException.class, () -> new Fraction(1, 0), "dénominateur nul refusé");

        Verif.egal(new Fraction(5, 6), new Fraction(1, 2).plus(new Fraction(1, 3)), "1/2 + 1/3 = 5/6");
        Verif.egal(Fraction.entier(1), new Fraction(1, 2).plus(new Fraction(1, 2)), "1/2 + 1/2 = 1");
        Verif.egal(new Fraction(1, 3), new Fraction(2, 3).fois(new Fraction(1, 2)), "2/3 × 1/2 = 1/3");
        Verif.environ(0.75, new Fraction(3, 4).valeur(), 1e-12, "valeur décimale");
        Verif.egal("3/4", new Fraction(6, 8).toString(), "toString redéfini");
        Verif.egal("2", Fraction.entier(2).toString(), "entier affiché sans dénominateur");

        List<Fraction> l = new ArrayList<>(List.of(new Fraction(1, 2), new Fraction(-1, 3), new Fraction(2, 3)));
        Collections.sort(l);
        Verif.egal("[-1/3, 1/2, 2/3]", l.toString(), "tri par ordre naturel");
        Verif.bilan();
    }
}
