#!/bin/bash
# Fabrique les classes « fournies » de l'exemple demo-classe-fournie :
#   lib/classes/com/exemple/geometrie/*.class  et  lib/outils-stats.jar
# Les sources restent dans outils/bibliotheque-demo (elles ne sont pas copiées dans l'exemple).
set -e
RACINE="$(cd "$(dirname "$0")/.." && pwd)"
SRC="$RACINE/outils/bibliotheque-demo/src"
DEST="$RACINE/exemples/demo-classe-fournie/lib"
TMP="$(mktemp -d)"
trap 'rm -rf "$TMP"' EXIT
unset JAVA_TOOL_OPTIONS _JAVA_OPTIONS
VERSION=$(javac -version 2>&1 | grep -oE '[0-9]+' | head -1)
RELEASE=""
if [ "${VERSION:-0}" -ge 17 ]; then RELEASE="--release 17"; fi
mkdir -p "$TMP/geo" "$TMP/stats" "$DEST/classes"
javac $RELEASE -encoding UTF-8 -d "$TMP/geo" "$SRC"/com/exemple/geometrie/*.java
javac $RELEASE -encoding UTF-8 -d "$TMP/stats" "$SRC"/com/exemple/stats/*.java
rm -rf "$DEST/classes/com"
cp -r "$TMP/geo/com" "$DEST/classes/"
rm -f "$DEST/outils-stats.jar"
jar --create --file "$DEST/outils-stats.jar" -C "$TMP/stats" .
echo "Classes de démonstration prêtes dans $DEST"
