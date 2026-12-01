#!/bin/bash
# ============================================================================
#  PHASE EN LIGNE — à exécuter AVANT le défi, avec Internet.
#  Installe : JDK (java, javac, javap) + documentation Java hors ligne,
#             Python 3, CFR (décompilateur), llama.cpp (IA locale) + un modèle.
#  Peut être relancé sans risque : ce qui est déjà présent est conservé.
#
#  Usage : bash scripts/installer.sh                 (tout, modèle choisi selon la RAM)
#          bash scripts/installer.sh --modele qwen-coder-0.5b|qwen-coder-1.5b|qwen-coder-3b|qwen-coder-7b
#          bash scripts/installer.sh --sans-ia       (sans llama.cpp ni modèle)
# ============================================================================
set -e
RACINE="$(cd "$(dirname "$0")/.." && pwd)"
cd "$RACINE"
MODELE="auto"
SANS_IA=0
while [ $# -gt 0 ]; do
  case "$1" in
    --modele) MODELE="$2"; shift 2 ;;
    --sans-ia) SANS_IA=1; shift ;;
    *) echo "Option inconnue : $1"; exit 1 ;;
  esac
done

LLAMA_VERSION="v1.1.0"   # version de llama.cpp testée avec l'atelier
CFR_VERSION="0.152"
CFR_SHA256="f686e8f3ded377d7bc87d216a90e9e9512df4156e75b06c655a16648ae8765b2"

etape() { echo; echo "=== $* ==="; }

# --- Droits administrateur pour apt ---
if [ "$(id -u)" -eq 0 ]; then
  SUDO=""
elif command -v sudo >/dev/null 2>&1; then
  SUDO="sudo"
else
  SUDO=""
  PAS_DE_SUDO=1
fi

etape "1/7 Vérification de la connexion Internet"
if ! curl -sI --max-time 15 https://deb.debian.org >/dev/null; then
  echo "Pas d'accès à Internet : cette étape d'installation en a besoin."; exit 1
fi
echo "Connexion OK."

etape "2/7 Paquets Debian (JDK, Python, outils de compilation)"
JDK=""
for v in 21 17; do
  if apt-cache show "openjdk-$v-jdk" >/dev/null 2>&1; then JDK=$v; break; fi
done
if [ -z "$JDK" ]; then
  echo "Aucun paquet openjdk-21-jdk ni openjdk-17-jdk trouvé. Version de Debian trop ancienne ? (voir DEPANNAGE.md)"; exit 1
fi
PAQUETS="openjdk-$JDK-jdk python3 curl ca-certificates"
[ "$SANS_IA" -eq 0 ] && PAQUETS="$PAQUETS git cmake build-essential"
if ! command -v firefox >/dev/null && ! command -v firefox-esr >/dev/null && ! command -v chromium >/dev/null; then
  PAQUETS="$PAQUETS firefox-esr"
fi
echo "JDK retenu : $JDK (records disponibles sans option preview)."
echo "Paquets : $PAQUETS"
if [ -n "${PAS_DE_SUDO:-}" ]; then
  echo "sudo n'est pas disponible. Ouvrez un terminal administrateur et tapez :"
  echo "  su -c 'apt-get update && apt-get install -y $PAQUETS openjdk-$JDK-doc'"
  echo "puis relancez ce script."
  read -r -p "Appuyez sur Entrée quand c'est fait (ou Ctrl+C pour arrêter)... " _
else
  $SUDO apt-get update
  $SUDO apt-get install -y $PAQUETS
  # Documentation officielle de l'API Java (hors ligne) : facultative, ~ 300 Mo
  $SUDO apt-get install -y "openjdk-$JDK-doc" || echo "Documentation openjdk-$JDK-doc indisponible : les fiches de l'atelier restent utilisables."
fi
javac -version

etape "3/7 Décompilateur CFR $CFR_VERSION (licence MIT)"
mkdir -p outils
if [ -f outils/cfr.jar ] && echo "$CFR_SHA256  outils/cfr.jar" | sha256sum -c --quiet 2>/dev/null; then
  echo "CFR déjà présent et vérifié."
else
  curl -L --fail --retry 5 -o outils/cfr.jar.part \
    "https://github.com/leibnitz27/cfr/releases/download/$CFR_VERSION/cfr-$CFR_VERSION.jar"
  echo "$CFR_SHA256  outils/cfr.jar.part" | sha256sum -c --quiet || { echo "Empreinte de CFR incorrecte."; exit 1; }
  mv outils/cfr.jar.part outils/cfr.jar
  echo "CFR installé : outils/cfr.jar"
fi

etape "4/7 Classes de démonstration (.class / .jar)"
bash scripts/preparer_demo.sh

if [ "$SANS_IA" -eq 0 ]; then
  etape "5/7 llama.cpp $LLAMA_VERSION (moteur d'IA local, licence MIT) — compilation : 10 à 40 minutes"
  if [ -x outils/bin/llama-server ]; then
    echo "llama-server déjà compilé : outils/bin/llama-server"
  else
    if [ ! -d outils/llama.cpp/.git ]; then
      git clone --depth 1 --branch "$LLAMA_VERSION" https://github.com/ggml-org/llama.cpp outils/llama.cpp
    fi
    # Compilation statique (un seul exécutable, déplaçable) optimisée pour CE processeur (GGML_NATIVE).
    # Aucune option ne télécharge quoi que ce soit au lancement.
    cmake -S outils/llama.cpp -B outils/llama.cpp/build -DCMAKE_BUILD_TYPE=Release -DBUILD_SHARED_LIBS=OFF \
      -DLLAMA_OPENSSL=OFF -DLLAMA_BUILD_TESTS=OFF -DLLAMA_BUILD_EXAMPLES=OFF -DLLAMA_USE_PREBUILT_UI=OFF
    cmake --build outils/llama.cpp/build --config Release -j "$(nproc)" --target llama-server
    mkdir -p outils/bin
    cp outils/llama.cpp/build/bin/llama-server outils/bin/llama-server
    echo "llama-server compilé : outils/bin/llama-server"
  fi
  outils/bin/llama-server --version 2>&1 | head -2 || true

  etape "6/7 Modèle d'IA"
  bash scripts/telecharger_modele.sh "$MODELE"
else
  etape "5-6/7 IA ignorée (--sans-ia)"
fi

etape "7/7 Vérification complète (hors ligne)"
bash scripts/verifier.sh --complet || true

echo
echo "Installation terminée."
echo "Prochaines étapes :"
echo "  1. bash scripts/lancer.sh               (ouvre l'atelier dans le navigateur)"
echo "  2. python3 tests/evaluer_ia.py          (dans un 2e terminal : vitesse et qualité réelles de l'IA)"
echo "  3. bash scripts/sauvegarder.sh          (copie de secours complète)"
echo "  4. Couper Internet, puis : bash scripts/repetition.sh"
