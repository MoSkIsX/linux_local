#!/bin/bash
# Génère du code Java (uniquement du code) à partir d'une consigne OU d'un code, avec l'IA locale. Aucune connexion.
# Le modèle est choisi selon la mémoire libre du PC ; le code est vérifié par javac (erreurs affichées, pas de correction automatique).
# Usage : bash scripts/ia_java.sh                         (coller le code ou écrire la consigne, finir par « . »)
#         bash scripts/ia_java.sh "Écris une classe Pile générique avec push, pop et peek"
#         bash scripts/ia_java.sh mon_code.py "traduis en Java"
# Options : --rapide (petit modèle, réponse en quelques secondes)  --qualite (plus gros modèle présent)
# Résultat : java/<date-heure>/ (fichiers .java + reponse.md)
cd "$(dirname "$0")/.." && exec python3 serveur/ia_java.py "$@"
