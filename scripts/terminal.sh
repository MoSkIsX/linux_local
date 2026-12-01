#!/bin/bash
# ============================================================================
#  PLAN DE SECOURS : l'atelier dans le terminal, SANS AUCUNE CONNEXION (ni Internet, ni 127.0.0.1, ni navigateur).
#  À utiliser si le mode examen empêche l'interface web (connexions locales bloquées, navigateur filtré).
#  Projets, compilation, exécution, IA locale, formulaires, documentation, .class/.jar : tout est disponible.
#  Usage : bash scripts/terminal.sh
# ============================================================================
RACINE="$(cd "$(dirname "$0")/.." && pwd)"
cd "$RACINE"
exec python3 serveur/terminal.py
