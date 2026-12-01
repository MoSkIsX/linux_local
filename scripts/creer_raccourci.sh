#!/bin/bash
# Crée une icône « Atelier Java » dans le menu des applications (lance scripts/lancer.sh dans un terminal).
RACINE="$(cd "$(dirname "$0")/.." && pwd)"
mkdir -p "$HOME/.local/share/applications"
FICHIER="$HOME/.local/share/applications/atelier-java.desktop"
cat > "$FICHIER" <<FIN
[Desktop Entry]
Type=Application
Name=Atelier Java
Comment=Atelier Java hors ligne
Exec=bash -c 'cd "$RACINE" && bash scripts/lancer.sh; read -p "Appuyez sur Entrée pour fermer..."'
Terminal=true
Icon=applications-development
Categories=Development;
FIN
chmod +x "$FICHIER"
echo "Raccourci créé : cherchez « Atelier Java » dans le menu des applications."
