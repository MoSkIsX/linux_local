/** Record : classe de données immuable. Java génère constructeur, accesseurs x() et y(), equals, hashCode, toString. */
public record Point(int x, int y) implements Comparable<Point> {

    /** Constante statique autorisée dans un record. */
    public static final Point ORIGINE = new Point(0, 0);

    /** Méthode d'instance : un record peut avoir des méthodes. */
    public double distance(Point autre) {
        int dx = x - autre.x;
        int dy = y - autre.y;
        return Math.sqrt(dx * dx + dy * dy);
    }

    /** « Modifier » un record = créer un nouveau record. */
    public Point deplace(int dx, int dy) {
        return new Point(x + dx, y + dy);
    }

    /** Ordre naturel : par x puis par y. */
    @Override
    public int compareTo(Point autre) {
        int c = Integer.compare(x, autre.x);
        return c != 0 ? c : Integer.compare(y, autre.y);
    }
}
