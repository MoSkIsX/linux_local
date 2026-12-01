/** Classe abstraite : on ne peut pas faire new Employe(...) ; elle factorise le code commun. */
public abstract class Employe implements Payable {
    protected final String nom;      // protected : visible dans les sous-classes

    protected Employe(String nom) {
        this.nom = nom;
    }

    /** Méthode abstraite : chaque sous-classe DOIT la définir. */
    public abstract String statut();

    @Override
    public String toString() {
        return nom + " [" + statut() + "]";
    }
}
