import java.util.ArrayList;
import java.util.Collections;
import java.util.List;

public class OutilsNotes {

    /** Moyenne des notes (déjà écrite). */
    public static double moyenne(List<Double> notes) {
        double somme = 0;
        for (double n : notes) {
            somme += n;
        }
        return notes.isEmpty() ? 0 : somme / notes.size();
    }

    /**
     * Médiane : valeur du milieu de la liste TRIÉE (moyenne des deux valeurs du milieu si la taille est paire).
     * Ne doit pas modifier la liste reçue. Lève IllegalArgumentException si la liste est vide.
     */
    public static double mediane(List<Double> notes) {
        // TODO : à compléter
        return 0;
    }

    /** Nombre de notes supérieures ou égales au seuil. */
    public static int compterAuDessus(List<Double> notes, double seuil) {
        // TODO : à compléter
        return 0;
    }
}
