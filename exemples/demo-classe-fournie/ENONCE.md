# Utiliser des classes fournies sans leur code source

Ce projet contient :
- `lib/classes/com/exemple/geometrie/Point.class`, `Cercle.class`, `Mesurable.class` (dossier de packages) ;
- `lib/outils-stats.jar` (classe `com.exemple.stats.Statistiques`).

Ils sont générés par `scripts/installer.sh` (ou `scripts/preparer_demo.sh`) : s'ils manquent, lancez ce script.

Étapes :
1. Onglet **Bibliothèques** → **Signatures** sur `com.exemple.geometrie.Point` : constructeurs et méthodes publiques.
2. **Exemple d'appel** : un programme est produit uniquement à partir de ces signatures.
3. **Compiler** puis **Exécuter** `UtiliserBibliotheque` : les classes fournies sont dans le classpath.
4. **Décompiler** `Point` : on voit une reconstruction du code (sans les commentaires d'origine).
5. **Tout (privé)** montre aussi `secret()`, qui reste inutilisable depuis votre code (private).

Pour vos propres fichiers : **Importer** → **Choisir un dossier** (garde les packages) ou les fichiers `.class` / `.jar`.
