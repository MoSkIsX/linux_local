import java.util.ArrayList;
import java.util.Comparator;
import java.util.List;

public class Classement {

    /** Version écrite à la main : on compare critère par critère. */
    public static final Comparator<Athlete> ORDRE_MANUEL = (a, b) -> {
        if (a.points() != b.points()) {
            return Integer.compare(b.points(), a.points());   // b avant a : ordre décroissant
        }
        int c = Double.compare(a.temps(), b.temps());          // croissant
        if (c != 0) {
            return c;
        }
        return a.nom().compareTo(b.nom());
    };

    /** Même ordre avec les méthodes de Comparator. */
    public static final Comparator<Athlete> ORDRE = Comparator.comparingInt(Athlete::points).reversed()
            .thenComparingDouble(Athlete::temps)
            .thenComparing(Athlete::nom);

    /** Par pays, puis selon ORDRE dans chaque pays. */
    public static final Comparator<Athlete> ORDRE_PAYS = Comparator.comparing(Athlete::pays).thenComparing(ORDRE);

    /** Les trois premiers selon ORDRE ; la liste reçue n'est pas modifiée. */
    public static List<Athlete> podium(List<Athlete> athletes) {
        List<Athlete> copie = new ArrayList<>(athletes);
        copie.sort(ORDRE);
        return copie.subList(0, Math.min(3, copie.size()));
    }
}
