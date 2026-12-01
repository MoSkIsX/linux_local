# Comprendre les erreurs de compilation

1. Cliquez sur **Compiler** : la console liste chaque erreur avec le fichier, la ligne et une explication en français.
2. Cliquez sur une erreur pour aller à la ligne.
3. Corrigez **la première erreur d'abord** : une seule faute peut en provoquer plusieurs autres.
4. Recompilez après chaque correction.

Avec l'IA : bouton **Demander une correction** (les messages exacts sont envoyés).

Corrections attendues :
- ligne 4 : ajouter `;` après `int total = 0`
- ligne 6 : `totl` → `total`
- ligne 8 : `String n = 5;` → `int n = 5;` (ou `String n = "5";`)
- méthode `doubler` : ajouter un `return` pour le cas `x <= 0` (« missing return statement »)

Remarque : javac travaille par étapes. Il signale d'abord les erreurs de **syntaxe** (le `;`), puis les erreurs de **noms et de types**, et seulement ensuite les erreurs de **flot** comme « missing return statement ». De nouvelles erreurs peuvent donc apparaître après une correction : c'est normal.
