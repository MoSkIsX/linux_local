/** Affiche sans fin et sans pause : l'atelier coupe le programme quand la sortie dépasse la limite. */
public class SortieEnorme {
    public static void main(String[] args) {
        long n = 0;
        while (true) {
            System.out.println("ligne " + n++);
        }
    }
}
