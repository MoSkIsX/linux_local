package app;

import ecole.Etudiant;
import ecole.Promotion;

import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.List;

public class Main {
    public static void main(String[] args) throws IOException {
        String fichier = args.length > 0 ? args[0] : "etudiants.csv";
        Promotion promo = new Promotion("L1 Info");
        List<String> lignes = Files.readAllLines(Path.of(fichier), StandardCharsets.UTF_8);
        for (int i = 1; i < lignes.size(); i++) {          // ligne 0 : en-tête
            if (!lignes.get(i).isBlank()) {
                promo.ajouter(Etudiant.depuisCsv(lignes.get(i)));
            }
        }
        System.out.println(promo.taille() + " étudiants lus dans " + fichier);

        System.out.println("\nClassement par mérite :");
        int rang = 1;
        for (Etudiant e : promo.triee(Etudiant.PAR_MERITE)) {
            System.out.printf("%2d. %-8s %-6s groupe %s  %5.2f %s%n", rang++, e.nom(), e.prenom(), e.groupe(),
                    e.moyenne(), e.estAdmis() ? "" : "(non admis)");
        }

        System.out.println("\nÉtudiants du groupe A (itérateur filtrant) :");
        for (Etudiant e : promo.filtre(e -> e.groupe().equals("A"))) {
            System.out.println("   " + e.prenom() + " " + e.nom());
        }

        System.out.printf("%nMoyenne générale : %.2f%n", promo.moyenneGenerale());
        String cherche = "Petit";
        Etudiant trouve = promo.rechercherParNom(cherche);
        System.out.println("Recherche dichotomique de « " + cherche + " » : " + (trouve == null ? "absent" : trouve));
    }
}
