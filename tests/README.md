# Tests

| Fichier | Rôle | Internet | Prérequis |
|---|---|---|---|
| `verifier_exemples.py` | compile/exécute les 26 exemples et leurs tests, les 10 générateurs (et variantes), les programmes des fiches | non | JDK, Python 3.9+ |
| `test_api.py` | scénarios d'acceptation contre le serveur (IA simulée par `faux_llama.py`) ; `--vraie-ia` utilise l'IA lancée sur 127.0.0.1:8081 | non | JDK, Python, `outils/cfr.jar` |
| `evaluer_ia.py` | vitesse et qualité RÉELLES du modèle installé sur 4 tâches Java | non | atelier ou llama-server lancé |
| `faux_llama.py` | faux llama-server (réponse fixe) pour tester le transport sans modèle | non | Python |
| `test_interface.js` | parcours de l'interface dans Chromium (développement uniquement) | non | Node.js + Playwright |

`bash scripts/verifier.sh --complet` lance les deux premiers.
