#!/bin/bash
# Diagnostic du matériel et des logiciels (fonctionne sans Internet, sans droits administrateur).
# Usage : bash scripts/materiel.sh        (copiez-collez le résultat complet)
export LC_ALL=C   # libellés en anglais : plus faciles à analyser quelle que soit la langue du système
unset JAVA_TOOL_OPTIONS _JAVA_OPTIONS

echo "===== Système ====="
if [ -r /etc/os-release ]; then . /etc/os-release; echo "Distribution : ${PRETTY_NAME:-?}"; fi
echo "Version Debian : $(cat /etc/debian_version 2>/dev/null || echo '?')"
echo "Noyau : $(uname -r)    Architecture : $(uname -m)"

echo; echo "===== Processeur ====="
MODELE=$(grep -m1 'model name' /proc/cpuinfo 2>/dev/null | cut -d: -f2- | sed 's/^ *//')
echo "Modèle : ${MODELE:-$(lscpu 2>/dev/null | grep -m1 'Model name' | cut -d: -f2- | sed 's/^ *//')}"
echo "Cœurs logiques : $(nproc 2>/dev/null)"
PHYS=$(lscpu -p=Core,Socket 2>/dev/null | grep -v '^#' | sort -u | wc -l)
echo "Cœurs physiques : ${PHYS:-?}"
DRAPEAUX=$(grep -m1 '^flags' /proc/cpuinfo 2>/dev/null)
for f in avx avx2 fma f16c avx512f; do
  if echo " $DRAPEAUX " | grep -q " $f "; then echo "  instruction $f : oui"; else echo "  instruction $f : non"; fi
done

echo; echo "===== Mémoire ====="
free -h 2>/dev/null || cat /proc/meminfo | head -3
RAM_MO=$(awk '/MemTotal/ {print int($2/1024)}' /proc/meminfo)
echo "RAM totale : ${RAM_MO} Mo"

echo; echo "===== Disque (dossier personnel) ====="
df -h "$HOME" 2>/dev/null | tail -1 | awk '{print "Taille " $2 ", utilisé " $3 ", libre " $4 " (" $6 ")"}'

TYPE_FS=$(stat -f -c %T "$HOME" 2>/dev/null)
echo "Type du dossier personnel : $TYPE_FS"
case "$TYPE_FS" in nfs*|cifs|smb*) echo "  -> dossier personnel sur un SERVEUR RÉSEAU : il doit être accessible dans la salle du défi." ;; esac
if command -v quota >/dev/null; then echo "Quota :"; quota -s 2>&1 | head -5; else echo "Quota : commande quota absente"; fi

echo; echo "===== Droits ====="
echo "Utilisateur : $(id -un) ; groupes : $(id -Gn)"
if [ "$(id -u)" -eq 0 ]; then echo "Administrateur : oui (root)"
elif command -v sudo >/dev/null && sudo -n true 2>/dev/null; then echo "Administrateur : oui (sudo sans mot de passe)"
elif id -Gn | grep -qwE "sudo|wheel"; then echo "Administrateur : probablement (groupe sudo ; mot de passe demandé)"
else echo "Administrateur : non (l'installation se fera dans le dossier personnel)"; fi

echo; echo "===== Bibliothèques utiles à l'IA ====="
for lib in libgomp.so.1 libssl.so.3 libstdc++.so.6; do
  if ldconfig -p 2>/dev/null | grep -q "$lib" || ls /usr/lib/x86_64-linux-gnu/$lib >/dev/null 2>&1; then echo "$lib : présente"
  else echo "$lib : ABSENTE"; fi
done

echo; echo "===== Carte graphique (facultatif) ====="
if command -v lspci >/dev/null; then lspci 2>/dev/null | grep -iE 'vga|3d|display' || echo "aucune détectée"; else echo "lspci absent (paquet pciutils)"; fi

echo; echo "===== Logiciels ====="
for cmd in java javac javap jar python3 git cmake g++ curl wget firefox firefox-esr chromium; do
  if command -v $cmd >/dev/null 2>&1; then
    case $cmd in
      java|javac) V=$($cmd -version 2>&1 | grep -v '^Picked up' | head -1) ;;
      javap) V="présent" ;;
      *) V=$($cmd --version 2>&1 | head -1) ;;
    esac
    echo "$cmd : $V"
  else
    echo "$cmd : ABSENT (commande introuvable : logiciel non installé)"
  fi
done

echo; echo "===== Recommandation provisoire (à confirmer par une mesure) ====="
AVX2=non; echo " $DRAPEAUX " | grep -q " avx2 " && AVX2=oui
if [ "$RAM_MO" -lt 3500 ]; then
  echo "RAM < 3,5 Go : mode SANS IA conseillé (exemples, fiches, formulaires, compilation)."
  echo "Essai possible : modèle qwen-coder-0.5b (qualité faible)."
elif [ "$RAM_MO" -lt 11500 ]; then
  echo "Modèle conseillé : qwen-coder-1.5b (fichier ~1,1 Go, ~1,5 Go de mémoire en fonctionnement)."
  [ "$RAM_MO" -ge 7500 ] && echo "Option à essayer : qwen-coder-3b (~2,6 Go en fonctionnement ; licence non commerciale)."
else
  echo "Modèle conseillé : qwen-coder-1.5b (rapide) ; option qwen-coder-7b (~5,5 Go en fonctionnement, plus lent)."
fi
[ "$AVX2" = non ] && echo "Processeur sans AVX2 : l'IA sera nettement plus lente ; préférez le plus petit modèle."
echo "Ces conseils sont des estimations : la vitesse réelle se mesure avec tests/evaluer_ia.py."
