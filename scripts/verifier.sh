#!/bin/bash
# ============================================================================
#  DIAGNOSTIC — hors ligne. Signale les fichiers et programmes manquants.
#  Usage : bash scripts/verifier.sh            (vérifications rapides)
#          bash scripts/verifier.sh --complet  (compile et teste aussi tous les exemples, ~1 à 5 min)
# ============================================================================
RACINE="$(cd "$(dirname "$0")/.." && pwd)"
cd "$RACINE"
PROBLEMES=0
ok()    { echo "  [OK]      $*"; }
ko()    { echo "  [MANQUE]  $*"; PROBLEMES=$((PROBLEMES + 1)); }
info()  { echo "  [INFO]    $*"; }

echo "Programmes"
if command -v python3 >/dev/null; then
  V=$(python3 -c 'import sys; print("%d.%d" % sys.version_info[:2])')
  python3 -c 'import sys; sys.exit(0 if sys.version_info >= (3, 9) else 1)' && ok "python3 $V" || ko "python3 $V trop ancien (3.9 minimum)"
else ko "python3 (sudo apt install python3)"; fi
unset JAVA_TOOL_OPTIONS _JAVA_OPTIONS
for c in java javac javap jar; do
  if command -v $c >/dev/null; then ok "$c"; else ko "$c (un JDK 17 ou plus est nécessaire)"; fi
done
if command -v javac >/dev/null; then
  VJ=$(javac -version 2>&1 | grep -v '^Picked up' | grep -oE '[0-9]+' | head -1)
  if [ "${VJ:-0}" -ge 16 ]; then ok "JDK $VJ : records disponibles"; else ko "JDK ${VJ:-?} trop ancien pour les records (16+ ; 17 ou 21 conseillé)"; fi
fi
if command -v xdg-open >/dev/null || command -v firefox-esr >/dev/null || command -v firefox >/dev/null || command -v chromium >/dev/null; then
  ok "navigateur"
else ko "navigateur (sudo apt install firefox-esr)"; fi

echo "Fichiers de l'atelier"
for f in serveur/atelier.py serveur/terminal.py web/index.html web/app.js documentation.html; do [ -f "$f" ] && ok "$f" || ko "$f"; done
NB_FICHES=$(ls docs/fiches/*.md 2>/dev/null | wc -l)
NB_EX=$(ls exemples/*/exemple.json 2>/dev/null | wc -l)
[ "$NB_FICHES" -ge 20 ] && ok "$NB_FICHES fiches" || ko "fiches incomplètes ($NB_FICHES)"
[ "$NB_EX" -ge 20 ] && ok "$NB_EX exemples" || ko "exemples incomplets ($NB_EX)"
if [ -f outils/cfr.jar ]; then
  echo "f686e8f3ded377d7bc87d216a90e9e9512df4156e75b06c655a16648ae8765b2  outils/cfr.jar" | sha256sum -c --quiet 2>/dev/null \
    && ok "CFR (décompilateur) vérifié" || ko "outils/cfr.jar présent mais empreinte inattendue"
else ko "outils/cfr.jar (décompilation impossible ; scripts/installer.sh)"; fi
[ -d exemples/demo-classe-fournie/lib/classes/com ] && ok "classes de démonstration (.class/.jar)" || ko "classes de démonstration (bash scripts/preparer_demo.sh)"
ls /usr/share/doc/openjdk-*/api/index.html >/dev/null 2>&1 && ok "documentation officielle Java hors ligne" || info "documentation officielle Java absente (facultative : paquet openjdk-XX-doc)"

echo "IA locale"
LLAMA=""
for candidat in outils/llama/llama-server outils/bin/llama-server; do [ -x "$candidat" ] && { LLAMA="$candidat"; break; }; done
if [ -n "$LLAMA" ]; then
  if "$LLAMA" --version >/dev/null 2>&1; then ok "$LLAMA ($("$LLAMA" --version 2>&1 | grep -m1 version))"
  else ko "$LLAMA ne démarre pas : $("$LLAMA" --version 2>&1 | head -1) (DEPANNAGE.md)"; fi
else info "llama-server absent : l'atelier fonctionnera en mode sans IA"; fi
if ls modeles/*.gguf >/dev/null 2>&1; then
  for m in modeles/*.gguf; do ok "modèle $(basename "$m") ($(du -h "$m" | cut -f1))"; done
  [ -f modeles/actif.txt ] && ok "modèle actif : $(cat modeles/actif.txt)"
  if [ -f modeles/SHA256SUMS ]; then
    echo "  (vérification de l'intégrité des modèles, quelques dizaines de secondes...)"
    (cd modeles && sha256sum -c --quiet SHA256SUMS) && ok "empreintes des modèles correctes" || ko "modèle corrompu : retélécharger AVANT la coupure"
  fi
else info "aucun modèle dans modeles/ : mode sans IA"; fi

echo "Restrictions possibles (mode examen, salle informatique)"
OPTIONS=$(findmnt -no OPTIONS -T . 2>/dev/null)
if echo ",$OPTIONS," | grep -q ",noexec,"; then
  ko "dossier de l'atelier monté « noexec » : le moteur d'IA ne peut pas s'y exécuter (Java, Python et l'atelier fonctionnent)"
else
  ok "exécution de programmes autorisée dans le dossier de l'atelier"
fi
python3 - <<'PY'
import socket
s = socket.socket(); s.bind(("127.0.0.1", 0)); s.listen(1)
c = socket.create_connection(s.getsockname(), timeout=3)
print("  [OK]      connexions locales 127.0.0.1 autorisées (indispensables à l'atelier)")
PY
[ $? -eq 0 ] || ko "connexions locales 127.0.0.1 bloquées : l'atelier ne peut pas fonctionner"
POLITIQUES=$(ls /etc/firefox/policies/policies.json /usr/lib/firefox*/distribution/policies.json \
  /etc/chromium/policies/managed/*.json 2>/dev/null)
if [ -n "$POLITIQUES" ]; then
  if grep -qiE "WebsiteFilter|URLBlocklist|URLAllowlist|Proxy" $POLITIQUES 2>/dev/null; then
    info "le navigateur a des règles imposées (filtrage d'adresses ou proxy) : vérifiez qu'il ouvre http://127.0.0.1 ($POLITIQUES)"
  else
    info "politiques du navigateur présentes, sans filtrage d'adresses détecté"
  fi
fi

echo "Ressources"
TYPE_FS=$(stat -f -c %T . 2>/dev/null)
case "$TYPE_FS" in nfs*|cifs|smb*|fuse*)
  info "dossier de l'atelier sur un disque RÉSEAU ($TYPE_FS) : il doit rester accessible pendant le défi" ;;
esac
if command -v quota >/dev/null; then
  Q=$(quota -s 2>/dev/null | tail -n +3 | head -2)
  [ -n "$Q" ] && info "quota disque : $(echo $Q | tr -s ' ')"
fi
RAM_MO=$(awk '/MemAvailable/ {print int($2/1024)}' /proc/meminfo)
info "RAM disponible maintenant : $RAM_MO Mo"
LIBRE=$(df -Pm . | awk 'NR==2 {print $4}')
[ "$LIBRE" -ge 500 ] && ok "espace disque libre : $LIBRE Mo" || ko "espace disque faible : $LIBRE Mo"
PORT=$(python3 -c "import json
try: print(json.load(open('config.json')).get('port', 8080))
except Exception: print(8080)" 2>/dev/null)
python3 -c "import socket,sys; s=socket.socket(); sys.exit(1 if s.connect_ex(('127.0.0.1', $PORT))==0 else 0)" \
  && ok "port $PORT libre" || info "port $PORT occupé : lancer.sh prendra automatiquement le suivant libre"

if [ "${1:-}" = "--complet" ]; then
  echo "Tests complets (exemples, générateurs, fiches, scénarios)"
  python3 tests/verifier_exemples.py > /tmp/atelier-verif.log 2>&1 \
    && ok "exemples, générateurs et fiches : $(tail -1 /tmp/atelier-verif.log)" \
    || { ko "exemples : voir /tmp/atelier-verif.log"; grep ÉCHEC /tmp/atelier-verif.log | head -5; }
  python3 tests/test_api.py > /tmp/atelier-api.log 2>&1 \
    && ok "scénarios d'acceptation (IA simulée) : $(tail -1 /tmp/atelier-api.log)" \
    || { ko "scénarios : voir /tmp/atelier-api.log"; grep ÉCHEC /tmp/atelier-api.log | head -5; }
  # Plan de secours : mode terminal, testé si possible SANS AUCUN réseau (même 127.0.0.1 coupé)
  ISOLE=""; unshare --user --map-root-user --net true 2>/dev/null && ISOLE="unshare --user --map-root-user --net"
  $ISOLE python3 tests/test_terminal.py > /tmp/atelier-terminal.log 2>&1 \
    && ok "mode terminal (plan de secours)$([ -n "$ISOLE" ] && echo ', sans aucune connexion') : $(tail -1 /tmp/atelier-terminal.log)" \
    || { ko "mode terminal : voir /tmp/atelier-terminal.log"; grep ÉCHEC /tmp/atelier-terminal.log | head -5; }
fi

echo
if [ "$PROBLEMES" -eq 0 ]; then echo "Aucun problème bloquant."; else echo "$PROBLEMES problème(s) à corriger (voir DEPANNAGE.md)."; fi
exit $([ "$PROBLEMES" -eq 0 ] && echo 0 || echo 1)
