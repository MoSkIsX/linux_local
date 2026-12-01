/** Les records peuvent implémenter des interfaces (mais ne peuvent pas hériter d'une classe). */
public interface Forme {
    double aire();

    record Cercle(double rayon) implements Forme {
        public double aire() {
            return Math.PI * rayon * rayon;
        }
    }

    record Rectangle(double largeur, double hauteur) implements Forme {
        public double aire() {
            return largeur * hauteur;
        }
    }
}
