package com.exemple.geometrie;

/** Classe fournie uniquement compilée (.class) dans l'exemple « demo-classe-fournie ». */
public class Point {
    private final double x;
    private final double y;

    public Point(double x, double y) {
        this.x = x;
        this.y = y;
    }

    public double getX() {
        return x;
    }

    public double getY() {
        return y;
    }

    public double distance(Point autre) {
        return Math.hypot(x - autre.x, y - autre.y);
    }

    public Point translater(double dx, double dy) {
        return new Point(x + dx, y + dy);
    }

    private String secret() {
        return "méthode privée : visible avec javap -p, mais inutilisable";
    }

    @Override
    public String toString() {
        return "(" + x + ", " + y + ")";
    }
}
