# Méthodes, paramètres et valeurs de retour

Mots-clés : méthode, fonction, paramètre, argument, return, void, surcharge, static, portée, passage par valeur

## L'essentiel

```java
//  visibilité  static  type retour  nom      paramètres
    public      static  double       moyenne(int[] notes) {
        double somme = 0;
        for (int n : notes) {
            somme += n;
        }
        return somme / notes.length;    // return renvoie la valeur et quitte la méthode
    }
```

- `void` : la méthode ne renvoie rien.
- Un type de retour autre que `void` exige un `return` dans **tous** les chemins (« missing return statement »).
- Appel : `double m = moyenne(t);`
- `static` : la méthode appartient à la classe (appelable depuis `main` sans objet). Sans `static` : méthode d'**instance**, appelée sur un objet.

## Paramètres : passage par valeur

Java copie la **valeur** de l'argument :
- pour un primitif (`int`…), la méthode reçoit une copie : la modifier n'affecte pas l'appelant ;
- pour un objet ou un tableau, la copie est une **référence** vers le même objet : la méthode peut modifier son **contenu**.

```java
static void incrementer(int x) { x++; }              // sans effet pour l'appelant
static void remplir(int[] t) { t[0] = 99; }          // modifie le tableau de l'appelant
```

## Surcharge

Plusieurs méthodes peuvent porter le même nom si leurs **paramètres** diffèrent :

```java
static int max(int a, int b) { return a > b ? a : b; }
static double max(double a, double b) { return a > b ? a : b; }
```

## Portée des variables

Une variable déclarée dans un bloc `{ }` n'existe que dans ce bloc. Les paramètres et variables locales disparaissent à la fin de la méthode.

## Bonnes pratiques

- Une méthode = une tâche, un nom qui commence par un verbe (`calculerTotal`, `estPair`).
- Préférer **renvoyer** une valeur plutôt qu'afficher dans la méthode : c'est testable.
- Vérifier les paramètres invalides et lever `IllegalArgumentException`.

## Pièges fréquents

- Appeler une méthode d'instance depuis `main` (static) : « non-static method cannot be referenced from a static context ».
- Ignorer la valeur renvoyée : `s.toUpperCase();` seul ne modifie pas `s` (String immuable) ; écrire `s = s.toUpperCase();`.
- Mauvais nombre ou type d'arguments : « method ... cannot be applied to given types ».
