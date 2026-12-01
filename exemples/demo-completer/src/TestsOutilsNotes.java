import java.util.ArrayList;
import java.util.List;

public class TestsOutilsNotes {
    public static void main(String[] args) {
        List<Double> notes = new ArrayList<>(List.of(12.0, 8.0, 15.0, 10.0));
        Verif.environ(11.25, OutilsNotes.moyenne(notes), 1e-9, "moyenne");
        Verif.environ(11.0, OutilsNotes.mediane(notes), 1e-9, "médiane, taille paire");
        Verif.environ(12.0, OutilsNotes.mediane(List.of(12.0, 3.0, 19.0)), 1e-9, "médiane, taille impaire");
        Verif.egal(List.of(12.0, 8.0, 15.0, 10.0), notes, "la liste n'est pas modifiée");
        Verif.leve(IllegalArgumentException.class, () -> OutilsNotes.mediane(List.of()), "liste vide refusée");
        Verif.egal(2, OutilsNotes.compterAuDessus(notes, 12), "notes >= 12");
        Verif.egal(0, OutilsNotes.compterAuDessus(notes, 20), "aucune note >= 20");
        Verif.bilan();
    }
}
