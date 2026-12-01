import java.util.ArrayList;
import java.util.List;
import java.util.Random;

public class TestsClassement {
    static List<String> noms(List<Athlete> l) {
        List<String> r = new ArrayList<>();
        for (Athlete a : l) {
            r.add(a.nom());
        }
        return r;
    }

    public static void main(String[] args) {
        List<Athlete> athletes = List.of(
                new Athlete("Inès", "FR", 30, 12.5), new Athlete("Bob", "UK", 42, 13.0),
                new Athlete("Ana", "ES", 42, 12.1), new Athlete("Jules", "FR", 30, 12.5),
                new Athlete("Mia", "UK", 10, 9.9));

        List<Athlete> trie = new ArrayList<>(athletes);
        trie.sort(Classement.ORDRE);
        Verif.egal(List.of("Ana", "Bob", "Inès", "Jules", "Mia"), noms(trie), "points desc, temps asc, nom");

        List<Athlete> trieManuel = new ArrayList<>(athletes);
        trieManuel.sort(Classement.ORDRE_MANUEL);
        Verif.egal(noms(trie), noms(trieManuel), "ordre manuel = ordre avec comparing");

        Verif.egal(List.of("Ana", "Bob", "Inès"), noms(Classement.podium(athletes)), "podium");
        Verif.egal("Inès", athletes.get(0).nom(), "la liste d'origine n'est pas modifiée");
        Verif.egal(List.of("Mia"), noms(Classement.podium(List.of(athletes.get(4)))), "podium d'un seul athlète");

        List<Athlete> parPays = new ArrayList<>(athletes);
        parPays.sort(Classement.ORDRE_PAYS);
        Verif.egal(List.of("Ana", "Inès", "Jules", "Bob", "Mia"), noms(parPays), "par pays puis classement");

        // Équivalence sur des données aléatoires (nombreux ex æquo)
        Random h = new Random(7);
        boolean identiques = true;
        for (int essai = 0; essai < 200; essai++) {
            Athlete x = new Athlete("N" + h.nextInt(3), "P", h.nextInt(3), h.nextInt(3) / 2.0);
            Athlete y = new Athlete("N" + h.nextInt(3), "P", h.nextInt(3), h.nextInt(3) / 2.0);
            if (Integer.signum(Classement.ORDRE.compare(x, y)) != Integer.signum(Classement.ORDRE_MANUEL.compare(x, y))) {
                identiques = false;
            }
        }
        Verif.vrai(identiques, "ORDRE et ORDRE_MANUEL donnent le même signe sur 200 paires aléatoires");
        Verif.bilan();
    }
}
