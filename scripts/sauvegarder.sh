#!/bin/bash
# ============================================================================
#  SAUVEGARDE du dossier complet de l'atelier (outils, modèles, projets...).
#  Usage : bash scripts/sauvegarder.sh [DOSSIER_DESTINATION] [--sans-modeles] [--projets]
#     DOSSIER_DESTINATION : par défaut ~/sauvegardes-atelier (une clé USB : /media/$USER/NOM_CLE)
#     --sans-modeles      : n'inclut pas les modèles d'IA (beaucoup plus petit)
#     --projets           : sauvegarde uniquement vos projets
# ============================================================================
set -e
RACINE="$(cd "$(dirname "$0")/.." && pwd)"
NOM=$(basename "$RACINE")
DEST="$HOME/sauvegardes-atelier"
SANS_MODELES=0
PROJETS=0
for a in "$@"; do
  case "$a" in
    --sans-modeles) SANS_MODELES=1 ;;
    --projets) PROJETS=1 ;;
    *) DEST="$a" ;;
  esac
done
mkdir -p "$DEST"
DATE=$(date +%Y%m%d-%H%M)
EXCLUS=(--exclude="$NOM/projets/*/build" --exclude="*/__pycache__" --exclude="$NOM/outils/llama.cpp/build"
        --exclude="$NOM/modeles/*.part" --exclude="$NOM/outils/cfr.jar.part")
if [ "$PROJETS" -eq 1 ]; then
  ARCHIVE="$DEST/atelier-projets-$DATE.tar.gz"
  tar -czf "$ARCHIVE" "${EXCLUS[@]}" -C "$RACINE/.." "$NOM/projets"
else
  [ "$SANS_MODELES" -eq 1 ] && EXCLUS+=(--exclude="$NOM/modeles/*.gguf")
  ARCHIVE="$DEST/atelier-complet-$DATE.tar.gz"
  BESOIN=$(du -sm "$RACINE" | cut -f1)
  LIBRE=$(df -Pm "$DEST" | awk 'NR==2 {print $4}')
  echo "Taille du dossier : ~$BESOIN Mo ; espace libre à destination : $LIBRE Mo"
  [ "$LIBRE" -gt "$BESOIN" ] || { echo "Espace insuffisant à destination."; exit 1; }
  echo "Création de $ARCHIVE (peut prendre plusieurs minutes avec les modèles)..."
  tar -czf "$ARCHIVE" "${EXCLUS[@]}" -C "$RACINE/.." "$NOM"
fi
(cd "$DEST" && sha256sum "$(basename "$ARCHIVE")" > "$(basename "$ARCHIVE").sha256")
echo "Vérification de l'archive..."
tar -tzf "$ARCHIVE" > /dev/null && echo "Archive lisible : $ARCHIVE ($(du -h "$ARCHIVE" | cut -f1))"
echo
echo "Pour restaurer (hors ligne) :"
echo "  cd \"$DEST\" && sha256sum -c $(basename "$ARCHIVE").sha256"
echo "  tar -xzf \"$ARCHIVE\" -C \"\$HOME\"        # recrée \$HOME/$NOM"
echo "  bash \"\$HOME/$NOM/scripts/verifier.sh\""
