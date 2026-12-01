/** Mini-outil de test sans bibliothèque : affiche OK / ÉCHEC et compte les échecs. */
public class Verif {
    private static int total = 0;
    private static int echecs = 0;

    public static void egal(Object attendu, Object obtenu, String description) {
        total++;
        boolean ok = (attendu == null) ? obtenu == null : attendu.equals(obtenu);
        if (ok) {
            System.out.println("OK     " + description);
        } else {
            echecs++;
            System.out.println("ÉCHEC  " + description + " : attendu <" + attendu + "> mais obtenu <" + obtenu + ">");
        }
    }

    public static void vrai(boolean condition, String description) {
        egal(true, condition, description);
    }

    public static void environ(double attendu, double obtenu, double tolerance, String description) {
        vrai(Math.abs(attendu - obtenu) <= tolerance, description + " (" + obtenu + " ≈ " + attendu + ")");
    }

    /** Vérifie qu'un morceau de code lève bien une exception du type donné. */
    public static void leve(Class<? extends Throwable> type, Runnable code, String description) {
        try {
            code.run();
            egal(type.getSimpleName(), "aucune exception", description);
        } catch (Throwable t) {
            egal(type.getSimpleName(), t.getClass().getSimpleName(), description);
        }
    }

    public static void bilan() {
        System.out.println("---");
        System.out.println((total - echecs) + "/" + total + " vérification(s) réussie(s)"
                + (echecs == 0 ? "." : " ; " + echecs + " ÉCHEC(S)."));
        if (echecs > 0) {
            System.exit(1);   // code de sortie 1 : signale l'échec
        }
    }
}
