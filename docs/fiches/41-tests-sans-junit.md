# Tester son programme sans bibliothèque

Mots-clés : test, tests, vérifier, assert, Verif, OK, ÉCHEC, cas limite, JUnit, aléatoire, Random

## Pourquoi tester ?

Un programme qui **compile** peut être **faux**. Un test exécute le code sur des cas dont on connaît la réponse
et signale toute différence. L'atelier n'utilise pas JUnit (aucune bibliothèque à télécharger) : une petite classe suffit.

## La classe Verif

Générateur **« Outil de tests sans JUnit »** (onglet Sans IA), aussi présente dans les exemples :

```java
Verif.egal(120L, Calcul.factorielle(5), "5! = 120");          // attendu, obtenu, description
Verif.vrai(liste.isEmpty(), "liste vide au départ");
Verif.environ(0.3, 0.1 + 0.2, 1e-9, "double avec tolérance");
Verif.leve(IllegalArgumentException.class, () -> new Note("", 25), "valeur refusée");
Verif.bilan();                                                // résumé ; code de sortie 1 en cas d'échec
```

Lancer la classe de tests avec **Exécuter** (choisir `TestsXxx` dans la liste des classes).

## Quels cas tester ?

1. Un **cas normal** dont la réponse est connue.
2. Les **cas limites** : 0, 1, vide, un seul élément, dernier indice, valeurs négatives, valeurs maximales.
3. Les **entrées invalides** : l'exception attendue est-elle levée ?
4. Les **propriétés** : un tri renvoie une liste triée de même taille ; une version récursive égale la version itérative.
5. Des **données aléatoires** reproductibles (`new Random(42)`) comparées à une méthode de référence (`Arrays.sort`).

## Exemple complet

```java
public class TestsMax {
    static int max(int[] t) {
        int m = t[0];
        for (int x : t) {
            if (x > m) m = x;
        }
        return m;
    }

    static int echecs = 0;
    static void verifier(boolean ok, String description) {
        System.out.println((ok ? "OK     " : "ÉCHEC  ") + description);
        if (!ok) echecs++;
    }

    public static void main(String[] args) {
        verifier(max(new int[] {3, 9, 2}) == 9, "maximum au milieu");
        verifier(max(new int[] {-5, -2}) == -2, "nombres négatifs");
        verifier(max(new int[] {7}) == 7, "un seul élément");
        System.out.println(echecs == 0 ? "Tous les tests passent." : echecs + " échec(s)");
    }
}
```

## assert

Java possède `assert condition : "message";` mais les assertions sont **désactivées par défaut** (il faut `java -ea`).
L'atelier ne les active pas : préférer `Verif` ou un `if`.

## Avec l'IA

Ouvrir le fichier à tester, action **Écrire des tests**, puis exécuter la classe produite.
Relire les valeurs attendues : une IA peut se tromper dans le test lui-même.
