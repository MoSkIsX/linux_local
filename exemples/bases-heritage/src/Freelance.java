public class Freelance extends Employe {
    private final double tauxHoraire;
    private final int heures;

    public Freelance(String nom, double tauxHoraire, int heures) {
        super(nom);
        this.tauxHoraire = tauxHoraire;
        this.heures = heures;
    }

    @Override
    public String statut() {
        return "freelance, " + heures + " h";
    }

    @Override
    public double montantAPayer() {
        return tauxHoraire * heures;
    }
}
