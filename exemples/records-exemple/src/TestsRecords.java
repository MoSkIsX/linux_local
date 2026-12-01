import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;

public class TestsRecords {
    public static void main(String[] args) {
        Point p = new Point(3, 4);
        Verif.egal(3, p.x(), "accesseur x()");
        Verif.egal("Point[x=3, y=4]", p.toString(), "toString généré");
        Verif.egal(new Point(3, 4), p, "equals par valeur");
        Verif.egal(new Point(3, 4).hashCode(), p.hashCode(), "hashCode cohérent avec equals");
        Verif.vrai(!p.equals(new Point(4, 3)), "composants différents : pas égaux");
        Verif.environ(5.0, p.distance(Point.ORIGINE), 1e-9, "distance 3-4-5");
        Verif.egal(new Point(4, 4), p.deplace(1, 0), "deplace renvoie un nouveau point");
        Verif.egal(new Point(3, 4), p, "le point d'origine est inchangé");
        Verif.vrai(new Point(1, 9).compareTo(new Point(2, 0)) < 0, "compareTo par x d'abord");

        Map<Point, String> carte = new HashMap<>();
        carte.put(new Point(1, 1), "trésor");
        Verif.egal("trésor", carte.get(new Point(1, 1)), "un record sert de clé de HashMap");

        Verif.egal("Java", new Note(" Java ", 10).matiere(), "constructeur compact : normalisation");
        Verif.environ(1.0, new Note("Maths", 10).coefficient(), 0, "constructeur secondaire : coefficient 1");
        Verif.leve(IllegalArgumentException.class, () -> new Note("Maths", 21), "note > 20 refusée");
        Verif.leve(IllegalArgumentException.class, () -> new Note(" ", 10), "matière vide refusée");
        Verif.leve(IllegalArgumentException.class, () -> new Note("Maths", 10, 0), "coefficient nul refusé");

        List<String> source = new ArrayList<>(List.of("a"));
        Groupe g = new Groupe("G", source);
        source.add("b");
        Verif.egal(List.of("a"), g.membres(), "copie défensive : la liste d'origine ne change pas le record");
        Verif.leve(UnsupportedOperationException.class, () -> g.membres().add("c"), "liste interne non modifiable");
        Verif.environ(6.0, new Forme.Rectangle(2, 3).aire(), 1e-9, "record qui implémente une interface");
        Verif.bilan();
    }
}
