/** Un programme Java = au moins une classe ; l'exécution commence dans main. */
public class Bonjour {
    public static void main(String[] args) {
        System.out.println("Bonjour !");

        // Variables : type nom = valeur;
        int age = 20;                 // entier
        double taille = 1.75;         // nombre à virgule (point décimal !)
        boolean majeur = age >= 18;   // vrai ou faux
        char initiale = 'J';          // un caractère, entre apostrophes
        String prenom = "Jade";       // texte, entre guillemets
        System.out.println(prenom + " (" + initiale + ") a " + age + " ans, mesure " + taille + " m, majeur : " + majeur);

        // Opérateurs et division entière
        System.out.println("7 / 2 = " + (7 / 2) + "   (division entière)");
        System.out.println("7 % 2 = " + (7 % 2) + "   (reste)");
        System.out.println("7 / 2.0 = " + (7 / 2.0) + " (un des deux est un double)");
        System.out.println("(double) 7 / 2 = " + ((double) 7 / 2));

        // Conversions
        int arrondi = (int) Math.round(2.6);          // double -> int : conversion explicite
        int depuisTexte = Integer.parseInt("42");     // String -> int
        String versTexte = String.valueOf(3.5);       // double -> String
        System.out.println(arrondi + " " + depuisTexte + " " + versTexte);
        System.out.printf("Formatage : %.2f | %5d | %s%n", Math.PI, 42, "fin");

        // Attention au dépassement de capacité des int
        int grand = Integer.MAX_VALUE;
        System.out.println("Integer.MAX_VALUE + 1 = " + (grand + 1) + " (dépassement !) ; en long : " + ((long) grand + 1));

        // Arguments : champ « Arguments » de l'atelier, ex. : Alice 3
        System.out.println("Nombre d'arguments reçus : " + args.length);
        for (int i = 0; i < args.length; i++) {
            System.out.println("  args[" + i + "] = " + args[i]);
        }
    }
}
