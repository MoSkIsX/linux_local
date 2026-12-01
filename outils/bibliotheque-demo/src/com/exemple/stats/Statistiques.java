package com.exemple.stats;

import java.util.List;

/** Fournie dans un .jar (outils-stats.jar) dans l'exemple « demo-classe-fournie ». */
public final class Statistiques {
    private Statistiques() {
    }

    public static double moyenne(List<Double> valeurs) {
        double s = 0;
        for (double v : valeurs) {
            s += v;
        }
        return valeurs.isEmpty() ? 0 : s / valeurs.size();
    }

    public static double ecartType(List<Double> valeurs) {
        double m = moyenne(valeurs);
        double s = 0;
        for (double v : valeurs) {
            s += (v - m) * (v - m);
        }
        return valeurs.isEmpty() ? 0 : Math.sqrt(s / valeurs.size());
    }
}
