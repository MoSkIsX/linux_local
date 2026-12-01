# Packages, imports, compilation et classpath

Mots-clés : package, import, classpath, cp, javac, java, .class, .jar, bytecode, javap, décompiler, CFR, bibliothèque, version, UnsupportedClassVersionError

## Packages

Un **package** regroupe des classes, comme un dossier. Le fichier doit être dans le **dossier correspondant** :

```
src/
  app/Main.java              package app;
  banque/Compte.java         package banque;
  banque/modele/Client.java  package banque.modele;
```

```java
package app;                    // 1re instruction du fichier

import banque.Compte;           // une classe
import java.util.*;             // toutes les classes de java.util (pas les sous-packages)

public class Main { ... }
```

- Pas besoin d'importer les classes du **même** package, ni celles de `java.lang` (`String`, `Math`, `Integer`…).
- Le nom **complet** d'une classe inclut son package : `banque.Compte`. C'est ce nom qu'on donne à `java` : `java app.Main`.

## Compilation et classpath

```
javac -d build -cp lib/classes:lib/outils.jar src/app/Main.java src/banque/Compte.java
java -cp build:lib/classes:lib/outils.jar app.Main
```

- `-d build` : dossier de sortie des `.class`, rangés par package (`build/app/Main.class`).
- `-cp` (**classpath**) : liste des **dossiers racines de packages** et des **.jar** où chercher les classes, séparés par `:` sous Linux.
- Pour la classe `com.exemple.Point`, le classpath doit contenir le dossier qui contient `com/` (et non `com/exemple/`).

L'atelier fait tout cela automatiquement : sources dans `src/`, bytecode dans `build/`, bibliothèques dans `lib/classes/` et `lib/*.jar`.
La commande exacte est visible sous « Sortie brute de javac » dans la console.

## Fichiers .class et .jar fournis

- Un `.class` contient le **bytecode** d'une classe (pas le code source). Son package est inscrit dedans.
- Un `.jar` est une archive zip de `.class` (et parfois de ressources).

Dans l'atelier :
1. **Importer** des `.class` (fichiers ou dossier) : ils sont rangés dans `lib/classes/` selon leur **vrai** package (lu dans le fichier).
   Importer des `.jar` : ils vont dans `lib/`.
2. Onglet **Bibliothèques** : liste des classes, version de Java ciblée, dépendances absentes.
3. **Signatures** (`javap`) : constructeurs et méthodes `public`/`protected` — ce qu'on peut appeler.
4. **Exemple d'appel** : programme construit à partir de ces signatures réelles.
5. **Décompiler** (CFR) : reconstruction du code pour **comprendre** le fonctionnement.

Ces analyses lisent le bytecode **sans exécuter** les classes importées.

## javap

```
javap -cp lib/classes com.exemple.geometrie.Point        # membres public et package
javap -p -cp lib/classes com.exemple.geometrie.Point     # tous, y compris private
javap -c ...                                             # instructions du bytecode
```

Exemple de sortie :

```
public class com.exemple.geometrie.Point {
  public com.exemple.geometrie.Point(double, double);    <- constructeur
  public double distance(com.exemple.geometrie.Point);   <- méthode d'instance
  public static double moyenne(java.util.List<java.lang.Double>);  <- méthode static
}
```

Les noms des paramètres ne sont généralement pas conservés : seuls leurs **types** apparaissent.

## Décompilation : limites

Le code décompilé est une **reconstruction** : les commentaires sont perdus, les noms de variables locales peuvent être
remplacés (`n`, `string2`…), les boucles et conditions peuvent être réécrites différemment, et certaines constructions
(lambdas, switch sur chaînes, classes internes) peuvent apparaître sous une forme inhabituelle. Il peut contenir des erreurs.
Les fichiers d'origine restent intacts dans `lib/`.

## Versions de Java

Chaque `.class` indique la version minimale de Java nécessaire (affichée dans l'onglet Bibliothèques) :

| Version du format | Java |
|---|---|
| 52 | 8 |
| 55 | 11 |
| 61 | 17 |
| 65 | 21 |

Une classe compilée pour Java 21 ne peut **pas** être utilisée avec un JDK 17 :
`UnsupportedClassVersionError` à l'exécution, ou « class file has wrong version » à la compilation.
Solution : installer un JDK au moins aussi récent (voir le guide d'installation).

## Pièges fréquents

- `package` qui ne correspond pas au dossier : la classe est introuvable.
- Lancer `java Main` au lieu de `java app.Main` : « Could not find or load main class ».
- Oublier une dépendance d'une bibliothèque : `NoClassDefFoundError` (l'onglet Bibliothèques liste les classes référencées absentes).
- Appeler une méthode `private` vue avec `javap -p` : « has private access ».

Exemples : **« Projet multi-fichiers avec packages : banque »** et **« Démonstration : utiliser des classes fournies en .class et .jar »**.
