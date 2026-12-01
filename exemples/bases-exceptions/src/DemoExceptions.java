import java.io.BufferedReader;
import java.io.IOException;
import java.io.StringReader;

public class DemoExceptions {

    /** Lève une exception si l'âge est invalide (non vérifiée : pas besoin de throws). */
    static int lireAge(String texte) {
        int age = Integer.parseInt(texte.trim());        // peut lever NumberFormatException
        if (age < 0) {
            throw new IllegalArgumentException("âge négatif : " + age);
        }
        return age;
    }

    /** IOException est VÉRIFIÉE : il faut la déclarer avec throws ou l'attraper. */
    static int compterLignes(String contenu) throws IOException {
        int n = 0;
        try (BufferedReader lecteur = new BufferedReader(new StringReader(contenu))) {  // fermé automatiquement
            while (lecteur.readLine() != null) {
                n++;
            }
        }
        return n;
    }

    public static void main(String[] args) {
        String[] essais = {"25", "douze", "-3"};
        for (String e : essais) {
            try {
                System.out.println("Âge lu : " + lireAge(e));
            } catch (NumberFormatException ex) {
                System.out.println("« " + e + " » n'est pas un nombre");
            } catch (IllegalArgumentException ex) {     // après NumberFormatException (qui en est une sous-classe)
                System.out.println("Refusé : " + ex.getMessage());
            } finally {
                System.out.println("   (finally : toujours exécuté)");
            }
        }

        try {
            System.out.println("Lignes : " + compterLignes("a\nb\nc"));
        } catch (IOException ex) {
            System.out.println("Erreur de lecture : " + ex.getMessage());
        }

        // Une exception non attrapée arrête le programme et affiche la pile d'appels :
        // la première ligne « at » indique où elle a été levée.
        int[] t = new int[3];
        System.out.println("Accès hors limites volontaire :");
        t[3] = 1;
        System.out.println("Jamais affiché");
    }
}
