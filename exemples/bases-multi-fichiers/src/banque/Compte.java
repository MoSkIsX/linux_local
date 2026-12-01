package banque;

/** Compte bancaire : le solde est privé, on ne le modifie qu'avec des méthodes contrôlées. */
public class Compte {
    private static int prochainNumero = 1;     // partagé par tous les comptes (static)

    private final int numero;                   // final : fixé une fois pour toutes
    private final String titulaire;
    private double solde;

    public Compte(String titulaire, double depotInitial) {
        if (depotInitial < 0) {
            throw new IllegalArgumentException("dépôt initial négatif");
        }
        this.numero = prochainNumero++;
        this.titulaire = titulaire;
        this.solde = depotInitial;
    }

    public void deposer(double montant) {
        if (montant <= 0) {
            throw new IllegalArgumentException("montant doit être positif");
        }
        solde += montant;
    }

    public void retirer(double montant) throws SoldeInsuffisantException {
        if (montant > solde) {
            throw new SoldeInsuffisantException("solde " + solde + " insuffisant pour retirer " + montant);
        }
        solde -= montant;
    }

    public int getNumero() {
        return numero;
    }

    public String getTitulaire() {
        return titulaire;
    }

    public double getSolde() {
        return solde;
    }

    @Override
    public String toString() {
        return "Compte n°" + numero + " (" + titulaire + ") : " + solde + " €";
    }
}
