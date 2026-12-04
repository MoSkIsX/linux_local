#!/bin/bash
# Génère du code C# à partir d'une consigne en français, avec l'IA locale (aucune connexion nécessaire).
# Usage : bash scripts/ia_csharp.sh                  (la consigne est demandée)
#         bash scripts/ia_csharp.sh "Écris un programme C# qui ..."
# Résultat : csharp/<date-heure>/ (fichiers .cs + reponse.md)
cd "$(dirname "$0")/.." && exec python3 serveur/ia_csharp.py "$@"
