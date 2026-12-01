public class Magasin {
    public static void main(String[] args) {
        Produit stylo = new Produit("stylo", 1.25);
        Produit cahier = new Produit("cahier", 3.10);
        System.out.println(stylo);
        System.out.println(cahier);
        cahier.setPrixHT(2.90);
        System.out.println("Après baisse : " + cahier);
        System.out.println("Produits créés : " + Produit.getNombreCrees() + " ; TVA : " + Produit.TVA);
        System.out.println("Arrondi : " + Produit.arrondir(2.34567));
        try {
            stylo.setPrixHT(-1);
        } catch (IllegalArgumentException e) {
            System.out.println("Encapsulation : prix négatif refusé");
        }
    }
}
