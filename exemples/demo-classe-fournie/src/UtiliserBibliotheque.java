import com.exemple.geometrie.Cercle;
import com.exemple.geometrie.Mesurable;
import com.exemple.geometrie.Point;
import com.exemple.stats.Statistiques;

import java.util.ArrayList;
import java.util.List;

/** Utilise uniquement les méthodes publiques relevées par javap sur les classes fournies. */
public class UtiliserBibliotheque {
    public static void main(String[] args) {
        Point a = new Point(0, 0);
        Point b = new Point(3, 4);
        System.out.println("distance " + a + " -> " + b + " = " + a.distance(b));
        System.out.println("b translaté : " + b.translater(1, -1));

        Cercle c = new Cercle(a, 5);
        Mesurable m = c;                       // Cercle implémente l'interface Mesurable
        System.out.printf("aire du cercle : %.2f%n", m.aire());
        System.out.println("le cercle contient b : " + c.contient(b));

        List<Double> distances = new ArrayList<>();
        for (int i = 0; i <= 4; i++) {
            distances.add(a.distance(new Point(i, i)));
        }
        System.out.printf("moyenne des distances : %.3f ; écart-type : %.3f%n",
                Statistiques.moyenne(distances), Statistiques.ecartType(distances));
    }
}
