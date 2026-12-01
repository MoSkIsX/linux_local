/** Record avec validation dans le constructeur COMPACT (pas de parenthèses, pas d'affectation des champs). */
public record Note(String matiere, double valeur, double coefficient) {

    public Note {
        if (matiere == null || matiere.isBlank()) {
            throw new IllegalArgumentException("matière obligatoire");
        }
        if (valeur < 0 || valeur > 20) {
            throw new IllegalArgumentException("note hors de [0, 20] : " + valeur);
        }
        if (coefficient <= 0) {
            throw new IllegalArgumentException("coefficient doit être > 0");
        }
        matiere = matiere.trim();     // on peut normaliser un paramètre avant l'affectation automatique
    }

    /** Constructeur supplémentaire : doit appeler le constructeur canonique avec this(...). */
    public Note(String matiere, double valeur) {
        this(matiere, valeur, 1.0);
    }
}
