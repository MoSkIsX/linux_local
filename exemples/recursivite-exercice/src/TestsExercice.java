public class TestsExercice {
    public static void main(String[] args) {
        Verif.egal(1, ExerciceRecursif.nombreDeChiffres(0), "nombreDeChiffres(0)");
        Verif.egal(1, ExerciceRecursif.nombreDeChiffres(7), "nombreDeChiffres(7)");
        Verif.egal(2, ExerciceRecursif.nombreDeChiffres(10), "nombreDeChiffres(10) : passage à 2 chiffres");
        Verif.egal(4, ExerciceRecursif.nombreDeChiffres(4052), "nombreDeChiffres(4052)");
        Verif.egal(10, ExerciceRecursif.nombreDeChiffres(Integer.MAX_VALUE), "nombreDeChiffres(Integer.MAX_VALUE)");

        Verif.egal(0, ExerciceRecursif.sommeDesChiffres(0), "sommeDesChiffres(0)");
        Verif.egal(11, ExerciceRecursif.sommeDesChiffres(4052), "sommeDesChiffres(4052)");
        Verif.egal(1, ExerciceRecursif.sommeDesChiffres(1000), "sommeDesChiffres(1000)");

        Verif.egal("", ExerciceRecursif.inverser(""), "inverser(\"\")");
        Verif.egal("a", ExerciceRecursif.inverser("a"), "inverser(\"a\")");
        Verif.egal("avaj", ExerciceRecursif.inverser("java"), "inverser(\"java\")");
        Verif.egal("kayak", ExerciceRecursif.inverser("kayak"), "inverser d'un palindrome");

        Verif.egal(9, ExerciceRecursif.maximum(new int[] {3, 9, 2}, 0), "maximum au milieu");
        Verif.egal(-1, ExerciceRecursif.maximum(new int[] {-5, -1, -8}, 0), "maximum de négatifs");
        Verif.egal(4, ExerciceRecursif.maximum(new int[] {4}, 0), "un seul élément");
        Verif.egal(2, ExerciceRecursif.maximum(new int[] {9, 1, 2}, 1), "maximum à partir de l'indice 1");
        Verif.bilan();
    }
}
