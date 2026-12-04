#!/bin/bash
# Génère du code C (programmation système Linux/POSIX) à partir d'une consigne en français, avec l'IA locale.
# Aucune connexion nécessaire. Si gcc est présent, la syntaxe est vérifiée et les erreurs peuvent être corrigées par l'IA.
# Usage : bash scripts/ia_c.sh                      (la consigne est demandée)
#         bash scripts/ia_c.sh "Écris un programme C qui ..."
# Résultat : c/<date-heure>/ (fichiers .c/.h + reponse.md)
cd "$(dirname "$0")/.." && exec python3 serveur/ia_code.py c "$@"
