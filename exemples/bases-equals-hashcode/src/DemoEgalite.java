import java.util.HashSet;
import java.util.Objects;
import java.util.Set;

public class DemoEgalite {

    static class SansEquals {
        final String code;
        SansEquals(String code) {
            this.code = code;
        }
    }

    static class EqualsSeul {
        final String code;
        EqualsSeul(String code) {
            this.code = code;
        }
        @Override
        public boolean equals(Object o) {
            return o instanceof EqualsSeul && ((EqualsSeul) o).code.equals(code);
        }
        // hashCode oublié : deux objets égaux ont (presque toujours) des hashCode différents
    }

    static class Correct {
        final String code;
        final int annee;
        Correct(String code, int annee) {
            this.code = code;
            this.annee = annee;
        }
        @Override
        public boolean equals(Object o) {
            if (this == o) {
                return true;
            }
            if (o == null || getClass() != o.getClass()) {
                return false;
            }
            Correct autre = (Correct) o;
            return annee == autre.annee && Objects.equals(code, autre.code);
        }
        @Override
        public int hashCode() {
            return Objects.hash(code, annee);    // mêmes champs que equals
        }
    }

    public static void main(String[] args) {
        String a = new String("java");
        String b = new String("java");
        System.out.println("a == b : " + (a == b) + "  (deux objets distincts)");
        System.out.println("a.equals(b) : " + a.equals(b) + "  (même contenu)");

        Set<SansEquals> s1 = new HashSet<>();
        s1.add(new SansEquals("X"));
        s1.add(new SansEquals("X"));
        System.out.println("Sans equals : " + s1.size() + " éléments (doublon non détecté)");

        Set<EqualsSeul> s2 = new HashSet<>();
        s2.add(new EqualsSeul("X"));
        s2.add(new EqualsSeul("X"));
        System.out.println("equals sans hashCode : " + s2.size() + " éléments (le HashSet cherche d'abord par hashCode)");

        Set<Correct> s3 = new HashSet<>();
        s3.add(new Correct("X", 2024));
        s3.add(new Correct("X", 2024));
        System.out.println("equals + hashCode : " + s3.size() + " élément ; contains -> " + s3.contains(new Correct("X", 2024)));
        System.out.println("Règle : a.equals(b) implique a.hashCode() == b.hashCode(). Les records le font automatiquement.");
    }
}
