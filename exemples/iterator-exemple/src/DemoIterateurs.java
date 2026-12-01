import java.util.ArrayList;
import java.util.ConcurrentModificationException;
import java.util.Iterator;
import java.util.List;
import java.util.NoSuchElementException;

public class DemoIterateurs {
    public static void main(String[] args) {
        Intervalle pairs = new Intervalle(0, 10, 2);

        // 1. for-each : possible parce que Intervalle implémente Iterable
        System.out.print("for-each       : ");
        for (int x : pairs) {
            System.out.print(x + " ");
        }
        System.out.println();

        // 2. Ce que le compilateur fait réellement pour un for-each
        System.out.print("hasNext/next   : ");
        Iterator<Integer> it = pairs.iterator();
        while (it.hasNext()) {
            int x = it.next();
            System.out.print(x + " ");
        }
        System.out.println();

        // 3. Après la fin : next() lève NoSuchElementException
        try {
            it.next();
        } catch (NoSuchElementException e) {
            System.out.println("next() après la fin -> NoSuchElementException : " + e.getMessage());
        }

        // 4. Deux parcours imbriqués : chaque iterator() est indépendant
        System.out.print("couples        : ");
        for (int a : new Intervalle(1, 2)) {
            for (int b : new Intervalle(1, 2)) {
                System.out.print("(" + a + "," + b + ") ");
            }
        }
        System.out.println();

        // 5. Supprimer pendant un parcours : SEULEMENT via iterator.remove()
        List<String> fruits = new ArrayList<>(List.of("pomme", "kiwi", "poire", "kaki", "banane"));
        Iterator<String> itf = fruits.iterator();
        while (itf.hasNext()) {
            if (itf.next().startsWith("k")) {
                itf.remove();                // supprime le dernier élément renvoyé par next()
            }
        }
        System.out.println("sans les k      : " + fruits);

        // 6. Erreur classique : modifier la liste dans un for-each
        List<String> autres = new ArrayList<>(List.of("a", "b", "c", "d"));
        try {
            for (String s : autres) {
                if (s.equals("b")) {
                    autres.remove(s);        // modification « concurrente » du parcours
                }
            }
        } catch (ConcurrentModificationException e) {
            System.out.println("remove() dans un for-each -> ConcurrentModificationException");
        }

        // 7. Alternative simple depuis Java 8
        autres = new ArrayList<>(List.of("a", "b", "c", "d"));
        autres.removeIf(s -> s.equals("b") || s.equals("d"));
        System.out.println("removeIf        : " + autres);
    }
}
