#!/bin/bash
# ============================================================================
#  RÉPÉTITION GÉNÉRALE — à faire avec Internet COUPÉ, après un redémarrage.
#  Vérifie que tout fonctionne sans réseau, puis guide les scénarios d'acceptation.
# ============================================================================
RACINE="$(cd "$(dirname "$0")/.." && pwd)"
cd "$RACINE"
echo "1. Contrôle de la coupure d'Internet"
if curl -sI --max-time 5 https://deb.debian.org >/dev/null 2>&1; then
  echo "   ATTENTION : Internet est encore accessible. Coupez le Wi-Fi / débranchez le câble, puis relancez."
  read -r -p "   Continuer quand même ? (o/N) " R; [ "$R" = "o" ] || exit 1
else
  echo "   OK : aucune connexion Internet."
fi
echo
echo "2. Diagnostic complet hors ligne (1 à 5 minutes)"
bash scripts/verifier.sh --complet
echo
echo "3. Lancez l'atelier dans un AUTRE terminal :  bash $RACINE/scripts/lancer.sh"
read -r -p "   Appuyez sur Entrée quand la page est ouverte... " _
if python3 -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8081/health', timeout=3)" 2>/dev/null; then
  echo "   IA détectée : mesure de la vitesse et de la qualité réelles (plusieurs minutes)..."
  python3 tests/evaluer_ia.py
else
  echo "   IA non détectée (pas de modèle, ou chargement en cours) : scénarios en mode sans IA."
fi
cat <<'LISTE'

4. Scénarios à réaliser à la main dans l'atelier (cochez au fur et à mesure)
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
 [ ] Redémarrage : Ctrl+C dans le terminal de lancer.sh, relancer, vérifier que les projets sont là
 [ ] Exporter un projet (.zip) et l'ouvrir
LISTE
