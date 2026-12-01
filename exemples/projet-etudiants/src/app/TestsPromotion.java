package app;

import ecole.Etudiant;
import ecole.Promotion;

import java.util.ArrayList;
import java.util.List;

public class TestsPromotion {
    static int total = 0;
    static int echecs = 0;

    static void verifier(boolean condition, String description) {
        total++;
        if (!condition) {
            echecs++;
        }
        System.out.println((condition ? "OK     " : "ÉCHEC  ") + description);
    }

    static Promotion exemple() {
        Promotion p = new Promotion("test");
        p.ajouter(new Etudiant("Martin", "Léa", "A", 14.5));
        p.ajouter(new Etudiant("Durand", "Paul", "B", 9.25));
        p.ajouter(new Etudiant("Bernard", "Zoé", "A", 17));
        p.ajouter(new Etudiant("Petit", "Hugo", "B", 14.5));
        return p;
    }

    public static void main(String[] args) {
        Promotion p = exemple();
        verifier(p.taille() == 4, "4 étudiants");
        verifier(Math.abs(p.moyenneGenerale() - 13.8125) < 1e-9, "moyenne générale");
        verifier(new Promotion("vide").moyenneGenerale() == 0, "moyenne d'une promotion vide");

        List<Etudiant> merite = p.triee(Etudiant.PAR_MERITE);
        verifier(merite.get(0).nom().equals("Bernard"), "meilleure moyenne en premier");
        verifier(merite.get(1).nom().equals("Martin") && merite.get(2).nom().equals("Petit"),
                "ex æquo (14.5) départagés par le nom");
        verifier(merite.get(3).nom().equals("Durand"), "plus faible en dernier");

        List<String> groupeA = new ArrayList<>();
        for (Etudiant e : p.filtre(e -> e.groupe().equals("A"))) {
            groupeA.add(e.nom());
        }
        verifier(groupeA.equals(List.of("Martin", "Bernard")), "itérateur filtrant groupe A");
        int n = 0;
        for (Etudiant e : p.filtre(e -> e.moyenne() > 20)) {
            n++;
        }
        verifier(n == 0, "filtre sans résultat");

        verifier(p.rechercherParNom("Petit") != null, "dichotomie : Petit trouvé");
        verifier(p.rechercherParNom("Bernard").prenom().equals("Zoé"), "dichotomie : premier de la liste");
        verifier(p.rechercherParNom("Zidane") == null, "dichotomie : absent");

        boolean refuse = false;
        try {
            new Etudiant("X", "Y", "A", 21);
        } catch (IllegalArgumentException e) {
            refuse = true;
        }
        verifier(refuse, "moyenne > 20 refusée");
        verifier(Etudiant.depuisCsv("Roux ; Noah ; B ; 15,5").moyenne() == 15.5, "lecture CSV avec virgule décimale");

        boolean nonModifiable = false;
        try {
            p.iterator().remove();
        } catch (UnsupportedOperationException | IllegalStateException e) {
            nonModifiable = true;
        }
        verifier(nonModifiable, "le parcours ne permet pas de supprimer");
        System.out.println("---\n" + (total - echecs) + "/" + total + " vérification(s) réussie(s)");
        if (echecs > 0) {
            System.exit(1);
        }
    }
}
