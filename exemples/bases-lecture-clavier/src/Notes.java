import java.util.Locale;
import java.util.Scanner;

/** Lit n notes et affiche moyenne, minimum, maximum et mention. Remplir la zone « Entrée standard ». */
public class Notes {
    public static void main(String[] args) {
        Scanner sc = new Scanner(System.in);
        System.out.print("Nombre de notes : ");
        int n = sc.nextInt();
        if (n <= 0) {
            System.out.println("Il faut au moins une note.");
            return;
        }
        double[] notes = new double[n];
        for (int i = 0; i < n; i++) {
            System.out.print("Note " + (i + 1) + " : ");
            String texte = sc.next().replace(',', '.');    // accepte 12,5 et 12.5
            double note = Double.parseDouble(texte);
            if (note < 0 || note > 20) {
                System.out.println("Note invalide, remplacée par 0.");
                note = 0;
            }
            notes[i] = note;
        }
        System.out.println();
        double somme = 0;
        double min = notes[0];
        double max = notes[0];
        for (double note : notes) {
            somme += note;
            if (note < min) {
                min = note;
            }
            if (note > max) {
                max = note;
            }
        }
        double moyenne = somme / n;
        System.out.println(String.format(Locale.FRANCE, "Moyenne : %.2f (min %.1f, max %.1f)", moyenne, min, max));
        String mention;
        if (moyenne >= 16) {
            mention = "Très bien";
        } else if (moyenne >= 14) {
            mention = "Bien";
        } else if (moyenne >= 12) {
            mention = "Assez bien";
        } else if (moyenne >= 10) {
            mention = "Passable";
        } else {
            mention = "Ajourné";
        }
        System.out.println("Mention : " + mention);
    }
}
