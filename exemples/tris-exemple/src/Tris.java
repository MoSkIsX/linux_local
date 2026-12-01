import java.util.ArrayList;
import java.util.Arrays;
import java.util.Comparator;
import java.util.List;

/** Implémentations pédagogiques des tris classiques. */
public class Tris {

    /** Affiche le tableau après chaque étape si vrai. */
    public static boolean trace = false;
    /** Nombre de comparaisons entre éléments effectuées par le dernier tri. */
    public static long comparaisons = 0;

    private static boolean plusPetit(int a, int b) {
        comparaisons++;
        return a < b;
    }

    private static void afficher(int[] t, String etape) {
        if (trace) {
            System.out.println("   " + Arrays.toString(t) + "   " + etape);
        }
    }

    private static void echanger(int[] t, int i, int j) {
        int tmp = t[i];
        t[i] = t[j];
        t[j] = tmp;
    }

    /**
     * SÉLECTION : on cherche le minimum de la partie non triée et on le place au début.
     * Comparaisons : n(n-1)/2 dans TOUS les cas -> O(n²). Au plus n-1 échanges. En place. Non stable.
     */
    public static void selection(int[] t) {
        comparaisons = 0;
        for (int i = 0; i < t.length - 1; i++) {
            int iMin = i;
            for (int j = i + 1; j < t.length; j++) {
                if (plusPetit(t[j], t[iMin])) {
                    iMin = j;
                }
            }
            echanger(t, i, iMin);
            afficher(t, "min placé en " + i);
        }
    }

    /**
     * INSERTION : on insère chaque élément à sa place dans la partie gauche déjà triée.
     * Pire cas (ordre inverse) O(n²), meilleur cas (déjà trié) O(n). En place. Stable.
     */
    public static void insertion(int[] t) {
        comparaisons = 0;
        for (int i = 1; i < t.length; i++) {
            int cle = t[i];
            int j = i - 1;
            while (j >= 0 && plusPetit(cle, t[j])) {   // strictement plus petit : stabilité
                t[j + 1] = t[j];                        // décalage vers la droite
                j--;
            }
            t[j + 1] = cle;
            afficher(t, "insertion de " + cle);
        }
    }

    /**
     * BULLES : on échange les voisins mal ordonnés ; le plus grand « remonte » à la fin à chaque passe.
     * Pire cas O(n²) ; meilleur cas O(n) grâce à l'arrêt si aucune permutation. En place. Stable.
     */
    public static void bulles(int[] t) {
        comparaisons = 0;
        for (int fin = t.length - 1; fin > 0; fin--) {
            boolean echange = false;
            for (int j = 0; j < fin; j++) {
                if (plusPetit(t[j + 1], t[j])) {
                    echanger(t, j, j + 1);
                    echange = true;
                }
            }
            afficher(t, "fin de passe, position " + fin + " définitive");
            if (!echange) {
                return;                                 // déjà trié : arrêt anticipé
            }
        }
    }

    /**
     * FUSION : on coupe en deux, on trie chaque moitié (récursivement), puis on fusionne.
     * O(n log n) dans tous les cas. Mémoire auxiliaire O(n). Stable. Pas en place.
     */
    public static void fusion(int[] t) {
        comparaisons = 0;
        if (t.length > 1) {
            fusion(t, new int[t.length], 0, t.length - 1);
        }
    }

    private static void fusion(int[] t, int[] aux, int debut, int fin) {
        if (debut >= fin) {
            return;                                     // 0 ou 1 élément : déjà trié
        }
        int milieu = debut + (fin - debut) / 2;
        fusion(t, aux, debut, milieu);
        fusion(t, aux, milieu + 1, fin);
        System.arraycopy(t, debut, aux, debut, fin - debut + 1);
        int i = debut;
        int j = milieu + 1;
        for (int k = debut; k <= fin; k++) {
            if (i > milieu) {
                t[k] = aux[j++];
            } else if (j > fin) {
                t[k] = aux[i++];
            } else if (plusPetit(aux[j], aux[i])) {     // à égalité on prend à gauche : stable
                t[k] = aux[j++];
            } else {
                t[k] = aux[i++];
            }
        }
        afficher(t, "fusion [" + debut + ".." + fin + "]");
    }

    /**
     * RAPIDE (quicksort) : on place un pivot, les plus petits à gauche, les autres à droite, puis récursion.
     * Moyenne O(n log n) ; pire cas O(n²) (pivots toujours extrêmes). En place (pile O(log n) en moyenne). Non stable.
     */
    public static void rapide(int[] t) {
        comparaisons = 0;
        rapide(t, 0, t.length - 1);
    }

    private static void rapide(int[] t, int debut, int fin) {
        if (debut >= fin) {
            return;
        }
        int milieu = debut + (fin - debut) / 2;
        echanger(t, milieu, fin);                       // pivot du milieu, rangé à la fin
        int pivot = t[fin];
        int i = debut;
        for (int j = debut; j < fin; j++) {
            if (plusPetit(t[j], pivot)) {
                echanger(t, i, j);
                i++;
            }
        }
        echanger(t, i, fin);                            // le pivot est à sa place définitive
        afficher(t, "pivot " + pivot + " en position " + i);
        rapide(t, debut, i - 1);
        rapide(t, i + 1, fin);
    }

    /**
     * Tri fusion GÉNÉRIQUE sur une liste, avec un Comparator. Renvoie une nouvelle liste triée (stable).
     * Fonctionne pour n'importe quel type d'objet : String, records, classes...
     */
    public static <T> List<T> fusionListe(List<T> liste, Comparator<? super T> ordre) {
        if (liste.size() <= 1) {
            return new ArrayList<>(liste);
        }
        int milieu = liste.size() / 2;
        List<T> gauche = fusionListe(liste.subList(0, milieu), ordre);
        List<T> droite = fusionListe(liste.subList(milieu, liste.size()), ordre);
        List<T> resultat = new ArrayList<>(liste.size());
        int i = 0;
        int j = 0;
        while (i < gauche.size() && j < droite.size()) {
            if (ordre.compare(droite.get(j), gauche.get(i)) < 0) {
                resultat.add(droite.get(j++));
            } else {
                resultat.add(gauche.get(i++));
            }
        }
        while (i < gauche.size()) {
            resultat.add(gauche.get(i++));
        }
        while (j < droite.size()) {
            resultat.add(droite.get(j++));
        }
        return resultat;
    }
}
