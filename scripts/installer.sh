#!/bin/bash
# ============================================================================
#  PHASE EN LIGNE — à exécuter AVANT le défi, avec Internet.
#  Fonctionne SANS droits administrateur si Java (JDK 17+) et Python 3 sont déjà installés
#  (cas des salles informatiques) : tout est téléchargé dans le dossier de l'atelier.
#
#  Usage : bash scripts/installer.sh                  (tout ; modèle choisi selon la RAM)
#          bash scripts/installer.sh --modele qwen-coder-0.5b|qwen-coder-1.5b|qwen-coder-3b|qwen-coder-7b
#          bash scripts/installer.sh --sans-ia        (sans moteur ni modèle d'IA)
#          bash scripts/installer.sh --compiler       (compile llama.cpp au lieu du binaire officiel ; cmake + g++ requis)
#  Peut être relancé : ce qui est déjà présent et vérifié est conservé.
# ============================================================================
set -e
RACINE="$(cd "$(dirname "$0")/.." && pwd)"
cd "$RACINE"
MODELE="auto"; SANS_IA=0; COMPILER=0
while [ $# -gt 0 ]; do
  case "$1" in
    --modele) MODELE="$2"; shift 2 ;;
    --sans-ia) SANS_IA=1; shift ;;
    --compiler) COMPILER=1; shift ;;
    *) echo "Option inconnue : $1"; exit 1 ;;
  esac
done

# Versions vérifiées avec l'atelier
LLAMA_BUILD="b12774"        # binaire officiel ggml-org, identique à l'étiquette v1.1.0
LLAMA_SHA256="ab5837cca2317cfb7ecb5f85b550934e7355cd9df74cdde6e106581457034dbb"
LLAMA_TAG_SOURCE="v1.1.0"
CFR_VERSION="0.152"
CFR_SHA256="f686e8f3ded377d7bc87d216a90e9e9512df4156e75b06c655a16648ae8765b2"

etape() { echo; echo "=== $* ==="; }
unset JAVA_TOOL_OPTIONS _JAVA_OPTIONS

# Droits administrateur : seulement utiles s'il manque des programmes
ADMIN=""
if [ "$(id -u)" -eq 0 ]; then ADMIN="root"
elif command -v sudo >/dev/null 2>&1 && sudo -n true 2>/dev/null; then ADMIN="sudo"
fi

etape "1/7 Connexion Internet"
if ! curl -sI --max-time 15 https://github.com >/dev/null; then
  echo "Pas d'accès à Internet (github.com) : cette étape d'installation en a besoin."; exit 1
fi
echo "Connexion OK."

etape "2/7 Programmes nécessaires"
MANQUE=""
for c in java javac javap jar python3 curl tar sha256sum; do
  if command -v "$c" >/dev/null 2>&1; then echo "  [OK] $c"; else echo "  [MANQUE] $c"; MANQUE="$MANQUE $c"; fi
done
if command -v javac >/dev/null 2>&1; then
  VJ=$(javac -version 2>&1 | grep -oE '[0-9]+' | head -1)
  echo "  JDK $VJ détecté : $(javac -version 2>&1 | head -1)"
  if [ "${VJ:-0}" -lt 17 ]; then echo "  JDK trop ancien (17 minimum)."; MANQUE="$MANQUE javac"; fi
fi
if command -v python3 >/dev/null 2>&1 && ! python3 -c 'import sys; sys.exit(sys.version_info < (3, 9))'; then
  echo "  Python 3.9 minimum requis."; MANQUE="$MANQUE python3"
fi
if [ -n "$MANQUE" ]; then
  PAQUETS=""
  case "$MANQUE" in *java*|*jar*) for v in 25 21 17; do apt-cache show "openjdk-$v-jdk" >/dev/null 2>&1 && { PAQUETS="openjdk-$v-jdk"; break; }; done ;; esac
  case "$MANQUE" in *python3*) PAQUETS="$PAQUETS python3" ;; esac
  case "$MANQUE" in *curl*) PAQUETS="$PAQUETS curl" ;; esac
  if [ -n "$ADMIN" ]; then
    S=""; [ "$ADMIN" = "sudo" ] && S="sudo"
    $S apt-get update && $S apt-get install -y $PAQUETS
  else
    echo "Il manque :$MANQUE. Sans droits administrateur, il faut demander l'installation de : $PAQUETS"
    echo "(ou, pour Java seul : voir « JDK plus récent » dans DEPANNAGE.md, installation dans le dossier personnel)."
    exit 1
  fi
else
  echo "Tout est présent : aucun droit administrateur nécessaire."
fi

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

llama_fonctionne() { [ -x "$1" ] && "$1" --version >/dev/null 2>&1; }

# Si libgomp (bibliothèque de calcul parallèle) manque, on la récupère sans droits administrateur
ajouter_libgomp() {
  local cible="$1" tmp
  tmp=$(mktemp -d)
  echo "Bibliothèque libgomp absente du système : récupération du paquet Debian dans le dossier de l'atelier..."
  if (cd "$tmp" && apt-get download libgomp1 >/dev/null 2>&1) && dpkg-deb -x "$tmp"/libgomp1_*.deb "$tmp/x"; then
    cp -a "$tmp"/x/usr/lib/*/libgomp.so.1* "$cible/" || true
  fi
  rm -rf "$tmp"
}

if [ "$SANS_IA" -eq 0 ]; then
  etape "5/7 Moteur d'IA llama.cpp (licence MIT)"
  if llama_fonctionne outils/llama/llama-server || llama_fonctionne outils/bin/llama-server; then
    echo "llama-server déjà installé et fonctionnel."
  elif [ "$COMPILER" -eq 0 ]; then
    echo "Téléchargement du binaire officiel $LLAMA_BUILD (Linux x64, processeur ; ~23 Mo)."
    curl -L --fail --retry 5 -C - -o outils/llama.tar.gz.part \
      "https://github.com/ggml-org/llama.cpp/releases/download/$LLAMA_BUILD/llama-$LLAMA_BUILD-bin-ubuntu-x64.tar.gz"
    echo "$LLAMA_SHA256  outils/llama.tar.gz.part" | sha256sum -c --quiet || { echo "Empreinte incorrecte : supprimez outils/llama.tar.gz.part et relancez."; exit 1; }
    rm -rf outils/llama && mkdir -p outils/llama
    tar -xzf outils/llama.tar.gz.part -C outils/llama --strip-components=1
    rm -f outils/llama.tar.gz.part
    if ! llama_fonctionne outils/llama/llama-server; then
      if outils/llama/llama-server --version 2>&1 | grep -q libgomp; then ajouter_libgomp outils/llama; fi
    fi
    if llama_fonctionne outils/llama/llama-server; then
      echo "llama-server installé : outils/llama/llama-server"
    else
      echo "Le binaire officiel ne démarre pas :"; outils/llama/llama-server --version 2>&1 | head -3
      echo "Essayez : bash scripts/installer.sh --compiler   (ou --sans-ia). Voir DEPANNAGE.md."; exit 1
    fi
  else
    for c in git cmake g++ make; do command -v $c >/dev/null || { echo "$c manquant : compilation impossible."; exit 1; }; done
    [ -d outils/llama.cpp/.git ] || git clone --depth 1 --branch "$LLAMA_TAG_SOURCE" https://github.com/ggml-org/llama.cpp outils/llama.cpp
    cmake -S outils/llama.cpp -B outils/llama.cpp/build -DCMAKE_BUILD_TYPE=Release -DBUILD_SHARED_LIBS=OFF \
      -DLLAMA_OPENSSL=OFF -DLLAMA_BUILD_TESTS=OFF -DLLAMA_BUILD_EXAMPLES=OFF -DLLAMA_USE_PREBUILT_UI=OFF
    cmake --build outils/llama.cpp/build --config Release -j "$(nproc)" --target llama-server llama-completion
    mkdir -p outils/bin && cp outils/llama.cpp/build/bin/llama-server outils/llama.cpp/build/bin/llama-completion outils/bin/
    echo "llama-server compilé : outils/bin/llama-server"
  fi

  etape "6/7 Modèle d'IA"
  bash scripts/telecharger_modele.sh "$MODELE"
else
  etape "5-6/7 IA ignorée (--sans-ia)"
fi

chmod 700 "$RACINE/projets" 2>/dev/null || true

etape "7/7 Vérification complète (hors ligne)"
bash scripts/verifier.sh --complet || true

echo
echo "Installation terminée. Prochaines étapes :"
echo "  1. bash scripts/lancer.sh               (ouvre l'atelier dans le navigateur)"
echo "  2. python3 tests/evaluer_ia.py          (2e terminal : vitesse et qualité réelles de l'IA)"
echo "  3. bash scripts/sauvegarder.sh          (copie de secours complète)"
echo "  4. bash scripts/repetition.sh          (répétition hors ligne, SANS débrancher le câble)"
echo "  Plan de secours sans aucune connexion : bash scripts/terminal.sh"
