#!/bin/bash
# ============================================================================
#  LANCEMENT — fonctionne entièrement hors ligne.
#  Démarre l'IA locale (si un modèle est installé), puis l'atelier, puis ouvre le navigateur.
#  Usage : bash scripts/lancer.sh            (Ctrl+C pour tout arrêter)
#          bash scripts/lancer.sh --sans-ia  (n'utilise pas l'IA : démarrage plus rapide, plus de RAM libre)
#          bash scripts/lancer.sh --sans-navigateur  (n'ouvre pas le navigateur)
# ============================================================================
RACINE="$(cd "$(dirname "$0")/.." && pwd)"
cd "$RACINE"
SANS_IA=0
SANS_NAVIGATEUR=0
for a in "$@"; do
  case "$a" in
    --sans-ia) SANS_IA=1 ;;
    --sans-navigateur) SANS_NAVIGATEUR=1 ;;
  esac
done

# Réglages lus dans config.json (valeurs par défaut sinon)
lire_reglage() {
  python3 -c "import json,sys
try: print(json.load(open('config.json')).get('$1', '$2'))
except Exception: print('$2')"
}
PORT_SOUHAITE=$(lire_reglage port 8080)
CTX=$(lire_reglage ia_contexte_tokens 4096)

port_occupe() { python3 -c "import socket,sys; s=socket.socket(); sys.exit(0 if s.connect_ex(('127.0.0.1', $1))==0 else 1)"; }
# Machine partagée : si un port est pris (autre utilisateur, autre atelier), on prend le suivant libre
port_libre() { local p=$1; while port_occupe "$p"; do p=$((p + 1)); done; echo "$p"; }
PORT=$(port_libre "$PORT_SOUHAITE")
PORT_IA=$(port_libre 8081)
[ "$PORT_IA" -eq "$PORT" ] && PORT_IA=$(port_libre $((PORT + 1)))
export ATELIER_PORT="$PORT" ATELIER_IA_URL="http://127.0.0.1:$PORT_IA"
LLAMA=""
for candidat in outils/llama/llama-server outils/bin/llama-server; do
  [ -x "$candidat" ] && { LLAMA="$candidat"; break; }
done

PID_IA=""
PID_ATELIER=""
vivant() { [ -n "$1" ] && kill -0 "$1" 2>/dev/null; }
attendre_fin() { for _ in $(seq 1 "$2"); do vivant "$1" || return 0; sleep 0.5; done; return 1; }
arreter() {
  trap '' INT TERM
  echo; echo "Arrêt de l'atelier..."
  vivant "$PID_ATELIER" && kill -TERM "$PID_ATELIER" 2>/dev/null
  if vivant "$PID_IA"; then
    # Après Ctrl+C, llama-server a déjà reçu le signal : on le laisse finir proprement
    attendre_fin "$PID_IA" 6 || { kill -INT "$PID_IA" 2>/dev/null; attendre_fin "$PID_IA" 10; } \
      || { echo "Arrêt forcé de l'IA."; kill -KILL "$PID_IA" 2>/dev/null; }
  fi
  echo "Atelier arrêté."
  exit 0
}
trap arreter INT TERM

if ! command -v python3 >/dev/null; then echo "python3 est introuvable (voir DEPANNAGE.md)."; exit 1; fi
if ! command -v javac >/dev/null; then echo "ATTENTION : javac introuvable : compilation impossible (voir DEPANNAGE.md)."; fi

# --- IA locale ---
MODELE=""
if [ -f modeles/actif.txt ]; then MODELE="modeles/$(cat modeles/actif.txt)"; fi
if [ -z "$MODELE" ] || [ ! -f "$MODELE" ]; then
  MODELE=$(ls modeles/*.gguf 2>/dev/null | grep -v -- '-0000[2-9]-of-' | head -1)
fi
if [ "$SANS_IA" -eq 1 ]; then
  echo "IA désactivée (--sans-ia)."
elif [ -z "$LLAMA" ]; then
  echo "IA non installée (llama-server absent de outils/) : mode sans IA."
elif [ -z "$MODELE" ]; then
  echo "Aucun modèle dans modeles/ : mode sans IA."
else
  COEURS=$(lscpu -p=Core,Socket 2>/dev/null | grep -v '^#' | sort -u | wc -l)
  [ "${COEURS:-0}" -lt 1 ] && COEURS=$(nproc)
  echo "Démarrage de l'IA : $(basename "$MODELE"), contexte $CTX tokens, $COEURS fils de calcul."
  echo "(Chargement en arrière-plan ; journal : modeles/llama-server.log)"
  "$LLAMA" -m "$MODELE" --host 127.0.0.1 --port "$PORT_IA" -c "$CTX" -t "$COEURS" \
    -np 1 --no-webui --offline --cache-ram 0 > modeles/llama-server.log 2>&1 &
  PID_IA=$!
fi

# --- Atelier ---
[ "$PORT" != "$PORT_SOUHAITE" ] && echo "Port $PORT_SOUHAITE occupé : l'atelier utilise le port $PORT."
python3 serveur/atelier.py > /dev/null &
PID_ATELIER=$!
for _ in $(seq 1 50); do port_occupe "$PORT" && break; sleep 0.2; done
URL="http://127.0.0.1:$PORT/?jeton=$(cat .jeton 2>/dev/null)"
echo
echo "Atelier prêt. Adresse (avec votre jeton d'accès personnel) :"
echo "  $URL"
echo "Ctrl+C dans ce terminal pour tout arrêter."
# Ports choisis, pour les autres scripts (tests, répétition)
printf 'ATELIER=%s\nIA=%s\n' "$PORT" "$PORT_IA" > .ports
if [ -n "${ATELIER_NAVIGATEUR:-}" ] && [ "$SANS_NAVIGATEUR" -eq 0 ]; then
  ($ATELIER_NAVIGATEUR "$URL" >/dev/null 2>&1 || echo "Ouvrez $URL dans le navigateur.") &
elif [ -n "${DISPLAY:-}${WAYLAND_DISPLAY:-}" ] && [ "$SANS_NAVIGATEUR" -eq 0 ]; then
  (xdg-open "$URL" >/dev/null 2>&1 || firefox-esr "$URL" >/dev/null 2>&1 || firefox "$URL" >/dev/null 2>&1 \
    || chromium "$URL" >/dev/null 2>&1 || echo "Ouvrez $URL dans le navigateur.") &
fi
wait "$PID_ATELIER"
arreter
