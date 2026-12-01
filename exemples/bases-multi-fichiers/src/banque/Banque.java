package banque;

import java.util.ArrayList;
import java.util.List;

public class Banque {
    private final List<Compte> comptes = new ArrayList<>();

    public Compte ouvrir(String titulaire, double depot) {
        Compte c = new Compte(titulaire, depot);
        comptes.add(c);
        return c;
    }

    /** Virement : si le retrait échoue, rien n'est déposé. */
    public void virement(Compte source, Compte cible, double montant) throws SoldeInsuffisantException {
        source.retirer(montant);
        cible.deposer(montant);
    }

    public double total() {
        double t = 0;
        for (Compte c : comptes) {
            t += c.getSolde();
        }
        return t;
    }

    public List<Compte> getComptes() {
        return List.copyOf(comptes);    // copie non modifiable : la liste interne reste protégée
    }
}
