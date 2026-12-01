import java.util.Objects;

/** Ordre NATUREL des personnes : par nom, puis par prénom. */
public class Personne implements Comparable<Personne> {
    private final String nom;
    private final String prenom;
    private final int age;

    public Personne(String nom, String prenom, int age) {
        this.nom = nom;
        this.prenom = prenom;
        this.age = age;
    }

    public String getNom() {
        return nom;
    }

    public String getPrenom() {
        return prenom;
    }

    public int getAge() {
        return age;
    }

    /**
     * Résultat négatif : this avant autre ; zéro : équivalents ; positif : this après autre.
     * Seul le SIGNE compte (pas forcément -1 ou 1).
     */
    @Override
    public int compareTo(Personne autre) {
        int c = nom.compareTo(autre.nom);
        if (c != 0) {
            return c;
        }
        c = prenom.compareTo(autre.prenom);
        if (c != 0) {
            return c;
        }
        return Integer.compare(age, autre.age);   // jamais « age - autre.age » (débordement possible)
    }

    /** Cohérent avec compareTo : compareTo == 0 exactement quand equals est vrai. */
    @Override
    public boolean equals(Object o) {
        if (!(o instanceof Personne)) {
            return false;
        }
        Personne p = (Personne) o;
        return nom.equals(p.nom) && prenom.equals(p.prenom) && age == p.age;
    }

    @Override
    public int hashCode() {
        return Objects.hash(nom, prenom, age);
    }

    @Override
    public String toString() {
        return prenom + " " + nom + " (" + age + ")";
    }
}
