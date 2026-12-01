#!/bin/bash
# ============================================================================
#  SIMULER LA COUPURE D'INTERNET sans débrancher le câble.
#  En salle informatique, débrancher le câble couperait aussi l'accès au dossier personnel (stocké sur un serveur).
#  Ce script lance une commande dans un « espace réseau » vide : seule l'adresse 127.0.0.1 existe, aucune
#  connexion vers Internet ni vers le réseau local n'est possible pour ces programmes. Les fichiers restent accessibles.
#  Aucun droit administrateur n'est nécessaire.
#
#  Usage : bash scripts/sans_reseau.sh                 atelier + Firefox (profil temporaire), sans réseau
#          bash scripts/sans_reseau.sh COMMANDE ...    n'importe quelle commande, sans réseau
# ============================================================================
RACINE="$(cd "$(dirname "$0")/.." && pwd)"
if [ -z "${ATELIER_ISOLE:-}" ]; then
  if ! command -v unshare >/dev/null; then echo "unshare introuvable (paquet util-linux)."; exit 1; fi
  if ! unshare --user --map-root-user --net true 2>/dev/null; then
    echo "Impossible de créer un espace réseau isolé sur cette machine (espaces de noms utilisateur désactivés)."
    echo "Plan B : faire la répétition dans une salle réellement privée d'Internet, en vérifiant l'accès au dossier personnel."
    exit 1
  fi
  U=$(id -u); G=$(id -g)
  # 1) nouvel espace réseau ; 2) activation de 127.0.0.1 ; 3) retour à votre identité habituelle
  unshare --user --map-root-user --net sh -c '
    R="$1"; U="$2"; G="$3"; shift 3
    python3 "$R/scripts/boucle_locale.py" || exit 1
    exec unshare --user --map-user="$U" --map-group="$G" env ATELIER_ISOLE=1 bash "$R/scripts/sans_reseau.sh" "$@"
  ' sh "$RACINE" "$U" "$G" "$@"
  exit $?
fi
cd "$RACINE"
if python3 -c "import socket; socket.create_connection(('github.com', 443), timeout=3)" 2>/dev/null; then
  echo "ERREUR : Internet est encore joignable, l'isolement a échoué."; exit 1
fi
echo "[sans réseau] Internet et réseau local inaccessibles pour cette session ; 127.0.0.1 disponible."
if [ $# -eq 0 ]; then
  PROFIL=$(mktemp -d)
  NAV=""
  for n in firefox-esr firefox; do command -v $n >/dev/null && { NAV="$n --no-remote --profile $PROFIL"; break; }; done
  export ATELIER_NAVIGATEUR="$NAV"
  bash scripts/lancer.sh
  rm -rf "$PROFIL"
else
  "$@"
fi
