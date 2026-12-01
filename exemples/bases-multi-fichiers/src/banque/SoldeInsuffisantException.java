package banque;

/** Exception vérifiée : l'appelant doit la traiter (try/catch) ou la déclarer (throws). */
public class SoldeInsuffisantException extends Exception {
    public SoldeInsuffisantException(String message) {
        super(message);
    }
}
