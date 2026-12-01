# Utiliser l'atelier

Mots-clés : atelier, aide, guide, projet, compiler, exécuter, arrêter, exporter, importer, IA, sans IA, raccourcis

## Lancement

`bash ~/atelier-java/scripts/lancer.sh` puis ouvrir l'adresse affichée (elle contient votre **jeton** personnel :
sur une machine partagée, il empêche les autres comptes d'utiliser votre atelier). L'adresse se retient : les fois suivantes,
`http://127.0.0.1:8080` suffit dans le même navigateur.

## Parcours habituel

1. **Projet** : choisir dans la liste en haut, ou **Nouveau projet** (vide, ou à partir d'un exemple).
2. **Consigne** : onglet *Assistant IA* → choisir l'action → écrire la consigne en français → **Générer**.
   Sans IA : onglet *Sans IA* → formulaire → **Générer**, ou un exemple complet.
3. **Vérifier** les fichiers proposés (**Voir le code / les différences**) puis **Appliquer**. L'ancienne version est sauvegardée.
4. **Modifier** dans l'éditeur (Ctrl+S pour enregistrer).
5. **Compiler** (Ctrl+B). Cliquer sur une erreur pour aller à la ligne ; une explication en français est affichée.
6. **Exécuter** (Ctrl+Entrée) : choisir la **classe** (celle qui contient `main`), les **arguments**, l'**entrée standard**.
7. Lire le résultat. En cas d'erreur : **Demander une correction** (envoie les messages exacts à l'IA).
8. **Exporter** télécharge le projet en `.zip`.

## Console

- Onglet **Compilation** : messages de `javac`, explications, commande exacte utilisée.
- Onglet **Programme** : sortie normale en noir, erreurs en rouge, messages de l'atelier en gris.
- Onglet **Entrée standard** : texte envoyé au programme au démarrage. Case **Mode interactif** : taper des lignes pendant l'exécution
  (bouton **Fin d'entrée** pour signaler la fin).
- **Arrêter** coupe le programme. Il est aussi arrêté automatiquement après le **délai maximal**, si sa sortie est trop longue,
  et sa mémoire est limitée (**Réglages**). Ces limites gardent l'atelier utilisable ; ce n'est **pas** une isolation de sécurité.

## Assistant IA

| Action | Utilisation |
|---|---|
| Générer un programme | consigne libre → fichiers complets |
| Compléter / modifier le fichier ouvert | remplacer des TODO, ajouter une méthode |
| Expliquer le fichier ouvert | comprendre un code importé ou décompilé |
| Corriger à partir des erreurs | erreurs de compilation ou d'exécution (rempli par « Demander une correction ») |
| Écrire des tests | classe de tests sans bibliothèque |
| Question libre | question de cours |

- **Fichiers envoyés à l'IA** : le fichier ouvert est toujours inclus ; cochez les autres fichiers utiles.
  Les signatures des `.class`/`.jar` importés et des extraits des fiches sont ajoutés automatiquement.
- **Interrompre** arrête une génération trop longue.
- Une petite IA locale se trompe souvent : **toujours compiler, exécuter et tester**. Un code qui compile n'est pas forcément correct.
- Consignes efficaces : courtes, précises, avec un exemple d'entrée et de sortie attendue, et les noms de classes souhaités.

Exemple de consigne : « Écris une classe Etudiant (record : nom, moyenne) et un Main qui lit des étudiants au clavier
(nom puis moyenne, jusqu'à la fin de l'entrée) et affiche la liste triée par moyenne décroissante. »

## Mode sans IA

- **Formulaires** : record + tri, classe encapsulée, tris, récursivité, itérateur, lecture Scanner, menu, interface, exception, tests.
- **Exemples complets** : un par notion, avec tests, plus des exercices corrigés.
- Limite : ces outils **adaptent des modèles prévus à l'avance** ; ils ne comprennent pas une consigne arbitraire.

## Fichiers et sauvegardes

- `src/` : vos sources (un dossier = un package). `lib/` : `.jar` et `lib/classes/` : `.class` importés. `decompile/` : code décompilé.
- Chaque enregistrement qui modifie un fichier garde l'ancienne version : bouton **Versions** pour comparer et restaurer.
- Tous les projets sont dans le dossier `projets/` de l'atelier.

## Raccourcis

| Touche | Action |
|---|---|
| Ctrl+S | enregistrer |
| Ctrl+B | compiler |
| Ctrl+Entrée | exécuter |
| Tab / Maj+Tab | indenter / désindenter (aussi sur une sélection) |
| Ctrl+Z / Ctrl+Y | annuler / rétablir |
| Échap | fermer une fenêtre |
