public class Produit {
    /** Constante de classe : static (une seule pour toute la classe) et final (non modifiable). */
    public static final double TVA = 0.20;
    /** Compteur partagé par tous les objets Produit. */
    private static int nombreCrees = 0;

    private final String nom;      // final : fixé par le constructeur, jamais modifié
    private double prixHT;         // private : accessible seulement par les méthodes de la classe

    public Produit(String nom, double prixHT) {
        this.nom = nom;            // this.nom = l'attribut ; nom = le paramètre
        setPrixHT(prixHT);
        nombreCrees++;
    }

    public String getNom() {
        return nom;
    }

    public double getPrixHT() {
        return prixHT;
    }

    public void setPrixHT(double prixHT) {
        if (prixHT < 0) {
            throw new IllegalArgumentException("prix négatif");
        }
        this.prixHT = prixHT;
    }

    /** Méthode d'instance : utilise les attributs de CET objet. */
    public double prixTTC() {
        return arrondir(prixHT * (1 + TVA));
    }

    /** Méthode static : ne dépend d'aucun objet ; appel Produit.arrondir(...). */
    public static double arrondir(double x) {
        return Math.round(x * 100) / 100.0;
    }

    public static int getNombreCrees() {
        return nombreCrees;
    }

    @Override
    public String toString() {
        return nom + " : " + prixHT + " € HT, " + prixTTC() + " € TTC";
    }
}
