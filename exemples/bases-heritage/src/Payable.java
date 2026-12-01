/** Interface : un contrat (des méthodes à fournir), sans état. */
public interface Payable {
    double montantAPayer();

    /** Méthode par défaut : disponible pour toutes les implémentations. */
    default String fichePaie() {
        return String.format("%s : %.2f €", this, montantAPayer());
    }
}
