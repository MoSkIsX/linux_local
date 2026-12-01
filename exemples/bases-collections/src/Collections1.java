import java.util.ArrayDeque;
import java.util.ArrayList;
import java.util.Arrays;
import java.util.Deque;
import java.util.HashMap;
import java.util.HashSet;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.TreeMap;
import java.util.TreeSet;

public class Collections1 {
    public static void main(String[] args) {
        // Tableau : taille fixe
        int[] t = {4, 8, 15};
        t[0] = 5;
        System.out.println("tableau : " + Arrays.toString(t) + " ; longueur " + t.length);

        // String : immuable ; méthodes utiles
        String phrase = "le chat voit le chien";
        System.out.println("longueur " + phrase.length() + ", 3e caractère '" + phrase.charAt(2) + "', majuscules : "
                + phrase.toUpperCase() + ", contient chat : " + phrase.contains("chat"));
        String[] mots = phrase.split(" ");
        StringBuilder sb = new StringBuilder();            // pour construire une chaîne en boucle
        for (int i = mots.length - 1; i >= 0; i--) {
            sb.append(mots[i]).append(' ');
        }
        System.out.println("mots à l'envers : " + sb.toString().trim());
        System.out.println("comparer des chaînes : equals -> " + "abc".equals(new String("abc")));

        // List : ordonnée, doublons permis, taille variable
        List<String> liste = new ArrayList<>();
        liste.add("pomme");
        liste.add("kiwi");
        liste.add(0, "poire");                              // insertion à l'indice 0
        liste.remove("kiwi");                               // suppression par valeur
        System.out.println("liste : " + liste + " ; get(1) = " + liste.get(1) + " ; taille " + liste.size());
        List<Integer> nombres = new ArrayList<>(List.of(3, 1, 2));
        nombres.remove(Integer.valueOf(1));                 // attention : remove(1) supprimerait l'INDICE 1
        System.out.println("nombres : " + nombres);

        // Set : pas de doublons
        Set<String> uniques = new HashSet<>(Arrays.asList(mots));
        Set<String> tries = new TreeSet<>(uniques);         // TreeSet : trié
        System.out.println("mots distincts : " + uniques.size() + " -> " + tries);

        // Map : clé -> valeur ; ici, nombre d'occurrences de chaque mot
        Map<String, Integer> occurrences = new HashMap<>();
        for (String m : mots) {
            occurrences.put(m, occurrences.getOrDefault(m, 0) + 1);
        }
        System.out.println("occurrences (TreeMap pour l'ordre) : " + new TreeMap<>(occurrences));
        for (Map.Entry<String, Integer> e : new TreeMap<>(occurrences).entrySet()) {
            System.out.println("   " + e.getKey() + " : " + e.getValue());
        }

        // Deque : pile (push/pop) et file (offer/poll)
        Deque<Integer> pile = new ArrayDeque<>();
        pile.push(1);
        pile.push(2);
        pile.push(3);
        System.out.println("pile : pop -> " + pile.pop() + " (dernier entré, premier sorti)");
        Deque<String> file = new ArrayDeque<>();
        file.offer("a");
        file.offer("b");
        System.out.println("file : poll -> " + file.poll() + " (premier entré, premier sorti)");
    }
}
