package ecole;

import java.util.Comparator;

/** Un étudiant : données immuables, validées à la création. */
public record Etudiant(String nom, String prenom, String groupe, double moyenne) {

    /** Ordre alphabétique nom puis prénom (utilisé pour la recherche dichotomique). */
    public static final Comparator<Etudiant> PAR_NOM =
            Comparator.comparing(Etudiant::nom).thenComparing(Etudiant::prenom);

    /** Meilleure moyenne d'abord, puis ordre alphabétique. */
    public static final Comparator<Etudiant> PAR_MERITE =
            Comparator.comparingDouble(Etudiant::moyenne).reversed().thenComparing(PAR_NOM);

    public Etudiant {
        if (nom == null || nom.isBlank() || prenom == null || prenom.isBlank()) {
            throw new IllegalArgumentException("nom et prénom obligatoires");
        }
        if (moyenne < 0 || moyenne > 20) {
            throw new IllegalArgumentException("moyenne hors de [0, 20] : " + moyenne);
        }
        nom = nom.trim();
        prenom = prenom.trim();
        groupe = groupe == null ? "" : groupe.trim();
    }

    public boolean estAdmis() {
        return moyenne >= 10;
    }

    /** Lit une ligne « nom;prenom;groupe;moyenne ». */
    public static Etudiant depuisCsv(String ligne) {
        String[] champs = ligne.split(";");
        if (champs.length != 4) {
            throw new IllegalArgumentException("ligne CSV invalide : " + ligne);
        }
        return new Etudiant(champs[0], champs[1], champs[2], Double.parseDouble(champs[3].trim().replace(',', '.')));
    }
}
