# Conditions et boucles

Mots-clés : if, else, switch, while, do while, for, for-each, break, continue, boucle, condition, boucle infinie

## Conditions

```java
if (note >= 16) {
    mention = "Très bien";
} else if (note >= 10) {
    mention = "Admis";
} else {
    mention = "Ajourné";
}

String type = (n % 2 == 0) ? "pair" : "impair";   // opérateur ternaire
```

`switch` (forme classique, compatible avec toutes les versions) :

```java
switch (choix) {
    case 1:
        ajouter();
        break;                 // sans break, l'exécution continue dans le case suivant
    case 2:
        afficher();
        break;
    default:
        System.out.println("Choix invalide");
}
```

Forme moderne (Java 14+) : `case 1 -> ajouter();` sans `break`.

## Boucles

```java
for (int i = 0; i < 5; i++) { ... }          // nombre de tours connu : i = 0, 1, 2, 3, 4

while (solde < objectif) { ... }             // tant que la condition est vraie (peut ne jamais s'exécuter)

do { ... } while (reponse != 0);             // au moins une fois

for (String nom : noms) { ... }              // for-each : chaque élément d'un tableau ou d'une collection
```

- `break` : sort de la boucle ; `continue` : passe au tour suivant.
- Boucles imbriquées : la boucle intérieure fait tous ses tours pour **chaque** tour de l'extérieure.

## Boucle infinie

Une boucle dont la condition ne devient jamais fausse :

```java
int i = 0;
while (i < 10) {
    System.out.println(i);     // oubli de i++ : boucle infinie
}
```

Dans l'atelier : bouton **Arrêter**, ou arrêt automatique après le délai maximal (Réglages).
Exemple : **« Démonstration : arrêter une boucle infinie »**.

## Pièges fréquents

- `if (x = 5)` : affectation au lieu de comparaison `==` (erreur de compilation en Java, heureusement).
- `if (condition);` : le point-virgule termine le `if` ; le bloc suivant s'exécute toujours.
- `for (int i = 0; i <= t.length; i++)` : un tour de trop (`ArrayIndexOutOfBoundsException`).
- Modifier la variable de boucle dans le corps d'un `for` : difficile à suivre.
- Oublier `break` dans un `switch` classique.
