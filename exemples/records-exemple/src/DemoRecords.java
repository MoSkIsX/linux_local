import java.util.ArrayList;
import java.util.Collections;
import java.util.Comparator;
import java.util.HashSet;
import java.util.List;
import java.util.Set;

public class DemoRecords {
    public static void main(String[] args) {
        // Création et accesseurs (sans « get »)
        Point p = new Point(3, 4);
        System.out.println("p = " + p + " ; x = " + p.x() + " ; distance à l'origine = " + p.distance(Point.ORIGINE));
        Point q = p.deplace(1, 0);
        System.out.println("p.deplace(1, 0) = " + q + " ; p est inchangé : " + p);

        // equals et hashCode comparent les valeurs des composants
        Point p2 = new Point(3, 4);
        System.out.println("p == p2 : " + (p == p2) + " ; p.equals(p2) : " + p.equals(p2));
        Set<Point> ensemble = new HashSet<>(List.of(p, p2, q));
        System.out.println("HashSet de {p, p2, q} : " + ensemble.size() + " éléments (p et p2 sont égaux)");

        // Validation dans le constructeur compact
        List<Note> notes = new ArrayList<>(List.of(new Note("Maths", 14, 3), new Note(" Java ", 17.5, 2),
                new Note("Anglais", 12)));
        try {
            notes.add(new Note("Physique", 25, 1));
        } catch (IllegalArgumentException e) {
            System.out.println("Note refusée : " + e.getMessage());
        }
        System.out.println("Matière normalisée : [" + notes.get(1).matiere() + "]");

        // Records + Comparator
        notes.sort(Comparator.comparingDouble(Note::valeur).reversed());
        System.out.println("Notes par valeur décroissante : " + notes);
        double somme = 0;
        double coefs = 0;
        for (Note n : notes) {
            somme += n.valeur() * n.coefficient();
            coefs += n.coefficient();
        }
        System.out.printf("Moyenne pondérée : %.2f%n", somme / coefs);

        List<Point> points = new ArrayList<>(List.of(new Point(2, 1), new Point(1, 5), new Point(1, 2)));
        Collections.sort(points);
        System.out.println("Points (ordre naturel x puis y) : " + points);

        // Immutabilité superficielle et copie défensive
        List<String> liste = new ArrayList<>(List.of("Ali", "Béa"));
        Groupe g = new Groupe("TD1", liste);
        liste.add("Intrus");
        System.out.println("Groupe après modification de la liste d'origine : " + g.membres());
        try {
            g.membres().add("Autre");
        } catch (UnsupportedOperationException e) {
            System.out.println("g.membres().add(...) : UnsupportedOperationException (liste non modifiable)");
        }

        // Record implémentant une interface
        List<Forme> formes = List.of(new Forme.Cercle(1), new Forme.Rectangle(2, 3));
        for (Forme f : formes) {
            System.out.printf("%s : aire %.2f%n", f, f.aire());
        }
    }
}
