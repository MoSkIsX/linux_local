package com.exemple.geometrie;

public class Cercle implements Mesurable {
    private final Point centre;
    private final double rayon;

    public Cercle(Point centre, double rayon) {
        if (rayon <= 0) {
            throw new IllegalArgumentException("rayon <= 0");
        }
        this.centre = centre;
        this.rayon = rayon;
    }

    public Point getCentre() {
        return centre;
    }

    public double getRayon() {
        return rayon;
    }

    @Override
    public double aire() {
        return Math.PI * rayon * rayon;
    }

    public boolean contient(Point p) {
        return centre.distance(p) <= rayon;
    }
}
