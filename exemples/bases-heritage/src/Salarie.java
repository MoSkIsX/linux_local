public class Salarie extends Employe {
    private final double salaireMensuel;

    public Salarie(String nom, double salaireMensuel) {
        super(nom);                  // appel du constructeur parent : en première ligne
        this.salaireMensuel = salaireMensuel;
    }

    @Override
    public String statut() {
        return "salarié";
    }

    @Override
    public double montantAPayer() {
        return salaireMensuel;
    }
}
