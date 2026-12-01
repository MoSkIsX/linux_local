/** Classe générique : A et B sont des types choisis à l'utilisation (Paire<String, Integer>...). */
public class Paire<A, B> {
    private final A premier;
    private final B second;

    public Paire(A premier, B second) {
        this.premier = premier;
        this.second = second;
    }

    public A getPremier() {
        return premier;
    }

    public B getSecond() {
        return second;
    }

    public Paire<B, A> inverser() {
        return new Paire<>(second, premier);
    }

    @Override
    public String toString() {
        return "(" + premier + ", " + second + ")";
    }
}
