#!/bin/bash
# ============================================================================
#  RÉPÉTITION GÉNÉRALE HORS LIGNE (sans débrancher le câble : voir scripts/sans_reseau.sh).
#  1. tests automatiques complets sans réseau ; 2. mesure de l'IA sans réseau ;
#  3. ouverture de l'atelier sans réseau pour jouer les scénarios à la main.
#  Usage : bash scripts/repetition.sh
# ============================================================================
RACINE="$(cd "$(dirname "$0")/.." && pwd)"
cd "$RACINE"
if [ -z "${ATELIER_ISOLE:-}" ]; then
  exec bash scripts/sans_reseau.sh bash scripts/repetition.sh "$@"
fi

echo; echo "=== 1. Diagnostic et tests complets, sans réseau (1 à 5 minutes) ==="
bash scripts/verifier.sh --complet

echo; echo "=== 2. IA sans réseau : vitesse et qualité réelles ==="
LLAMA_OK=0
{ [ -x outils/llama/llama-server ] || [ -x outils/bin/llama-server ]; } && ls modeles/*.gguf >/dev/null 2>&1 && LLAMA_OK=1
if [ "$LLAMA_OK" -eq 1 ]; then
  rm -f .ports
  bash scripts/lancer.sh --sans-navigateur > /tmp/atelier-repetition-$$.log 2>&1 &
  PID_LANCEUR=$!
  for _ in $(seq 1 60); do [ -f .ports ] && break; sleep 1; done
  PORT_IA=$(grep '^IA=' .ports 2>/dev/null | cut -d= -f2)
  echo "Chargement du modèle..."
  PRET=0
  for _ in $(seq 1 180); do
    python3 -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:$PORT_IA/health', timeout=2)" 2>/dev/null && { PRET=1; break; }
    sleep 1
  done
  if [ "$PRET" -eq 1 ]; then
    python3 tests/evaluer_ia.py "http://127.0.0.1:$PORT_IA"
  else
    echo "L'IA n'a pas démarré en 3 minutes : voir modeles/llama-server.log"
  fi
  kill -TERM "$PID_LANCEUR" 2>/dev/null; wait "$PID_LANCEUR" 2>/dev/null
else
  echo "IA non installée : étape ignorée (le mode sans IA reste disponible)."
fi

cat <<'LISTE'

=== 3. Scénarios à réaliser à la main (l'atelier va s'ouvrir SANS RÉSEAU dans un Firefox séparé) ===
 [ ] Générer : Assistant IA > « Générer un programme », consigne française > Générer > Appliquer > Exécuter
 [ ] Compléter : Nouveau projet depuis « Démonstration : compléter des méthodes existantes »,
     ouvrir OutilsNotes.java, mode « Compléter », Générer, Voir les différences, Appliquer, exécuter TestsOutilsNotes
 [ ] Multi-fichiers : projet « Projet multi-fichiers avec packages : banque », Exécuter app.Main
 [ ] Classe fournie : projet « Démonstration : utiliser des classes fournies… », onglet Bibliothèques :
     Signatures, Exemple d'appel, Décompiler ; Exécuter UtiliserBibliotheque
 [ ] Records + Comparator : Sans IA > « Record + tri par Comparator » > Générer > Créer un nouveau projet > Exécuter
 [ ] Récursif : projet « Récursivité… », Exécuter TestsRecursivite (tout OK)
 [ ] Erreur de compilation : projet « Démonstration : comprendre les erreurs… », Compiler, cliquer l'erreur,
     lire l'explication, « Demander une correction »
 [ ] Boucle infinie : projet « Démonstration : arrêter une boucle infinie », Exécuter puis Arrêter
 [ ] Sans IA : Documentation > rechercher « comparator plusieurs critères » > ouvrir la fiche
 [ ] Exporter un projet (.zip)
 [ ] Plan de secours n°1 : dans un terminal, « bash scripts/terminal.sh » (menus : projet, compiler, exécuter, IA...)
 [ ] Plan de secours n°2 : ouvrir le fichier documentation.html dans Firefox (Fichier > Ouvrir un fichier)
 Quand c'est fini : fermer ce Firefox, puis Ctrl+C dans ce terminal.
 Ensuite : se déconnecter (ou redémarrer), se reconnecter, relancer « bash scripts/sans_reseau.sh »
 et vérifier que les projets sont toujours là.
LISTE
read -r -p "Appuyez sur Entrée pour ouvrir l'atelier sans réseau... " _
exec bash scripts/sans_reseau.sh
