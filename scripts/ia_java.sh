#!/bin/bash
# Génère du code Java (uniquement du code) avec l'IA locale, sans connexion :
#   1. à partir d'une consigne en français, ou 2. en complétant du code Java.
# Modèle : toujours qwen-coder-7b-q3 (fermer Firefox). Une seule passe : ni compilation ni correction automatique.
# Usage : bash scripts/ia_java.sh                    (menu)
#         bash scripts/ia_java.sh "Écris une classe Pile générique avec empiler, depiler et sommet"
#         bash scripts/ia_java.sh Pile.java ["précision"]
# Option : --rapide (petit modèle à la place du 7B)
# Résultat : java/<date-heure>/ (fichiers .java + reponse.md)
cd "$(dirname "$0")/.." && exec python3 serveur/ia_java.py "$@"
