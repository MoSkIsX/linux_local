#!/bin/bash
# PHASE EN LIGNE : télécharge un modèle GGUF officiel (Qwen, licence indiquée) dans modeles/.
# Usage : bash scripts/telecharger_modele.sh [qwen-coder-1.5b|qwen-coder-0.5b|qwen-coder-3b|qwen-coder-7b-q3|qwen-coder-7b|auto]
# Le téléchargement reprend là où il s'est arrêté si on relance la commande.
set -e
RACINE="$(cd "$(dirname "$0")/.." && pwd)"
DOSSIER="$RACINE/modeles"
mkdir -p "$DOSSIER"

CHOIX="${1:-auto}"
RAM_MO=$(awk '/MemTotal/ {print int($2/1024)}' /proc/meminfo)
if [ "$CHOIX" = "auto" ]; then
  if [ "$RAM_MO" -lt 3500 ]; then CHOIX="qwen-coder-0.5b"; else CHOIX="qwen-coder-1.5b"; fi
  echo "RAM : $RAM_MO Mo -> modèle choisi automatiquement : $CHOIX"
fi

# Catalogue : dépôt officiel Hugging Face | fichier(s) | taille approximative | mémoire totale estimée | licence
case "$CHOIX" in
  qwen-coder-0.5b)
    DEPOT="Qwen/Qwen2.5-Coder-0.5B-Instruct-GGUF"; FICHIERS="qwen2.5-coder-0.5b-instruct-q8_0.gguf"
    TAILLE="~0,7 Go"; MEMOIRE="~1 Go"; LICENCE="Apache-2.0"; MIN_RAM=2000 ;;
  qwen-coder-1.5b)
    DEPOT="Qwen/Qwen2.5-Coder-1.5B-Instruct-GGUF"; FICHIERS="qwen2.5-coder-1.5b-instruct-q4_k_m.gguf"
    TAILLE="~1,1 Go"; MEMOIRE="~1,5 Go"; LICENCE="Apache-2.0"; MIN_RAM=3500 ;;
  qwen-coder-3b)
    DEPOT="Qwen/Qwen2.5-Coder-3B-Instruct-GGUF"; FICHIERS="qwen2.5-coder-3b-instruct-q4_k_m.gguf"
    TAILLE="~2,1 Go"; MEMOIRE="~2,6 Go"; LICENCE="Qwen Research License (usage non commercial)"; MIN_RAM=7500 ;;
  qwen-coder-7b-q3)
    # 7B en quantification 3 bits : nettement meilleur que le 3B, tient dans ~4,4 Go (fermer le navigateur)
    DEPOT="Qwen/Qwen2.5-Coder-7B-Instruct-GGUF"; FICHIERS="qwen2.5-coder-7b-instruct-q3_k_m.gguf"
    TAILLE="~3,8 Go"; MEMOIRE="~4,4 Go"; LICENCE="Apache-2.0"; MIN_RAM=7000 ;;
  qwen-coder-7b)
    DEPOT="Qwen/Qwen2.5-Coder-7B-Instruct-GGUF"
    FICHIERS="qwen2.5-coder-7b-instruct-q4_k_m-00001-of-00002.gguf qwen2.5-coder-7b-instruct-q4_k_m-00002-of-00002.gguf"
    TAILLE="~4,7 Go (2 fichiers)"; MEMOIRE="~5,5 Go"; LICENCE="Apache-2.0"; MIN_RAM=11500 ;;
  *)
    echo "Modèle inconnu : $CHOIX"; echo "Choix : qwen-coder-0.5b, qwen-coder-1.5b, qwen-coder-3b, qwen-coder-7b-q3, qwen-coder-7b, auto"; exit 1 ;;
esac

echo "Modèle    : $CHOIX"
echo "Source    : https://huggingface.co/$DEPOT"
echo "Licence   : $LICENCE"
echo "Fichier   : $FICHIERS ($TAILLE ; mémoire en fonctionnement $MEMOIRE avec un contexte de 4096 tokens)"
if [ "$RAM_MO" -lt "$MIN_RAM" ]; then
  echo "ATTENTION : $RAM_MO Mo de RAM, moins que les $MIN_RAM Mo conseillés pour ce modèle (Debian + navigateur + Java en ont aussi besoin)."
  read -r -p "Continuer quand même ? (o/N) " R; [ "$R" = "o" ] || exit 1
fi

for F in $FICHIERS; do
  URL="${ATELIER_URL_MODELES:-https://huggingface.co}/$DEPOT/resolve/main/$F"
  if [ -f "$DOSSIER/$F" ]; then
    echo "Déjà présent : $F"
    continue
  fi
  LIBRE_MO=$(df -Pm "$DOSSIER" | awk 'NR==2 {print $4}')
  ATTENDU=$(curl -sIL --max-time 60 "$URL" | tr -d '\r' | awk -F': ' 'tolower($1)=="content-length" {v=$2} END {print v+0}')
  if [ "${ATTENDU:-0}" -gt 0 ]; then
    echo "Taille annoncée par le serveur : $((ATTENDU / 1024 / 1024)) Mo ; espace libre : $LIBRE_MO Mo"
    if [ $((ATTENDU / 1024 / 1024 + 500)) -gt "$LIBRE_MO" ]; then echo "Espace disque insuffisant."; exit 1; fi
  else
    echo "Taille inconnue (le serveur n'a pas répondu à la demande d'information) : on tente le téléchargement."
  fi
  echo "Téléchargement de $URL"
  curl -L --fail --retry 5 --retry-delay 5 -C - -o "$DOSSIER/$F.part" "$URL"
  RECU=$(stat -c %s "$DOSSIER/$F.part")
  if [ "${ATTENDU:-0}" -gt 0 ] && [ "$RECU" -ne "$ATTENDU" ]; then
    echo "Taille reçue ($RECU) différente de la taille annoncée ($ATTENDU) : relancez la commande pour reprendre."
    exit 1
  fi
  # Un fichier GGUF commence par les 4 octets « GGUF »
  if [ "$(head -c 4 "$DOSSIER/$F.part")" != "GGUF" ]; then
    echo "Le fichier reçu n'est pas un modèle GGUF (page d'erreur ?). Supprimez $F.part et vérifiez l'adresse."
    exit 1
  fi
  mv "$DOSSIER/$F.part" "$DOSSIER/$F"
  echo "Calcul de l'empreinte SHA-256 (pour vérifier le fichier hors ligne plus tard)..."
  (cd "$DOSSIER" && sha256sum "$F" >> SHA256SUMS)
done

PREMIER=$(echo $FICHIERS | awk '{print $1}')
if [ "$CHOIX" = "qwen-coder-7b-q3" ] && [ -f "$DOSSIER/actif.txt" ] && [ -f "$DOSSIER/$(cat "$DOSSIER/actif.txt")" ]; then
  # Le 7B est utilisé par scripts/ia_java.sh (navigateur fermé) ; l'interface web garde son modèle plus léger.
  echo "Modèle 7B prêt pour : bash scripts/ia_java.sh (l'atelier web garde $(cat "$DOSSIER/actif.txt"))."
  PREMIER=$(cat "$DOSSIER/actif.txt")
fi
echo "$PREMIER" > "$DOSSIER/actif.txt"
{
  echo "modele=$CHOIX"; echo "source=https://huggingface.co/$DEPOT"; echo "licence=$LICENCE"
  echo "fichiers=$FICHIERS"; echo "telecharge_le=$(date -Iseconds)"
} > "$DOSSIER/$CHOIX.info"
echo "Modèle actif : $PREMIER (modeles/actif.txt). Lancez ensuite : bash scripts/lancer.sh"
