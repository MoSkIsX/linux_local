/** Cliquez sur « Arrêter », ou attendez le délai maximal (Réglages). */
public class BoucleInfinie {
    public static void main(String[] args) throws InterruptedException {
        int i = 0;
        // Erreur typique : la condition ne devient jamais fausse (i n'est jamais modifié)
        while (i < 10) {
            System.out.println("tour... (i vaut toujours " + i + ")");
            Thread.sleep(500);
        }
        System.out.println("Jamais atteint");
    }
}
