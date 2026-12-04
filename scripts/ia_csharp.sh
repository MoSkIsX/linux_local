#!/bin/bash
# Génère du code C# à partir d'une consigne en français, avec l'IA locale (aucune connexion nécessaire).
# Usage : bash scripts/ia_csharp.sh ["consigne"]   Résultat : csharp/<date-heure>/
cd "$(dirname "$0")/.." && exec python3 serveur/ia_code.py csharp "$@"
