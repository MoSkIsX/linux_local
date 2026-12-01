import java.util.List;

public class Entreprise {
    public static void main(String[] args) {
        List<Employe> equipe = List.of(new Salarie("Nadia", 2400), new Freelance("Tom", 45, 30),
                new Salarie("Lou", 2100));
        double total = 0;
        for (Employe e : equipe) {
            System.out.println(e.fichePaie());         // la bonne version est choisie à l'exécution
            total += e.montantAPayer();
        }
        System.out.printf("Total : %.2f €%n", total);

        Employe e = equipe.get(1);
        if (e instanceof Freelance) {                   // test du type réel
            System.out.println(e.nom + " est freelance.");
        }
        Payable p = new Salarie("Ana", 1900);           // une variable de type interface
        System.out.println("Via l'interface : " + p.montantAPayer());
    }
}
