#!/usr/bin/env python3
"""Joue le mode terminal (scripts/terminal.sh) avec des réponses préparées, idéalement sans AUCUN réseau :
  unshare -rn python3 tests/test_terminal.py      (127.0.0.1 lui-même est désactivé)
"""
import json
import os
import shutil
import subprocess
import sys
import tempfile

RACINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(RACINE, "serveur"))
import recherche  # noqa: E402

resultats = []


def note(ok, message, detail=""):
    resultats.append(ok)
    print(("OK     " if ok else "ÉCHEC  ") + message + ("" if ok else "\n" + detail[-3000:]))


def indice_exemple(ident):
    return str([e["id"] for e in recherche.lister_exemples()].index(ident) + 1)


def jouer(reponses, dossier, delai=300):
    dossier_projets = tempfile.mkdtemp(dir=dossier)          # dossier neuf pour chaque scénario
    env = dict(os.environ, ATELIER_PROJETS=dossier_projets,
               ATELIER_CONFIG=os.path.join(dossier, "config.json"))
    p = subprocess.run([sys.executable, os.path.join(RACINE, "serveur", "terminal.py")], input="\n".join(reponses) + "\n",
                       capture_output=True, text=True, env=env, timeout=delai)
    return p.stdout + p.stderr


def main():
    try:
        import socket
        socket.create_connection(("127.0.0.1", 9), timeout=1)
    except OSError as e:
        print("Réseau local : %s" % e)
    tmp = tempfile.mkdtemp()
    with open(os.path.join(tmp, "config.json"), "w") as f:
        json.dump({"delai_execution_s": 5, "ia_max_tokens": 40}, f)
    try:
        # 1. Erreur de compilation expliquée
        s = jouer(["1", "2", indice_exemple("demo-erreurs-compilation"), "erreurs", "n", "3", "0"], tmp)
        note("src/AvecErreurs.java:4" in s and "Point-virgule manquant" in s, "compilation : erreur localisée et expliquée", s)

        # 2. Tests récursifs exécutés
        s = jouer(["1", "2", indice_exemple("recursivite-exemple"), "recursif", "4", "2", "", "0"], tmp)
        note("vérification(s) réussie(s)" in s and "code de sortie 0" in s, "exécution de TestsRecursivite", s)

        # 3. Formulaire record + Comparator appliqué puis exécuté
        s = jouer(["1", "1", "rec", "6", "1", "", "o", "o", "o", "o", "o", "4", "", "", "0"], tmp)
        note("Après le tri" in s and "Refusé" in s, "formulaire record + Comparator, application et exécution", s)

        # 4. Projet multi-fichiers avec packages
        s = jouer(["1", "2", indice_exemple("bases-multi-fichiers"), "banque", "4", "1", "", "0"], tmp)
        note("Virement refusé" in s, "multi-fichiers : app.Main", s)

        # 5. Classe fournie en .class / .jar : javap
        if os.path.isdir(os.path.join(RACINE, "exemples", "demo-classe-fournie", "lib", "classes")):
            s = jouer(["1", "2", indice_exemple("demo-classe-fournie"), "fournie", "n", "8", "3", "1", "4", "", "", "0"], tmp)
            note("public double distance(com.exemple.geometrie.Point)" in s and "distance (0.0, 0.0)" in s,
                 "bibliothèques : javap puis programme utilisant les .class et le .jar", s)

        # 6. Boucle infinie arrêtée automatiquement
        s = jouer(["1", "2", indice_exemple("demo-boucle-infinie"), "boucle", "4", "1", "", "0"], tmp, delai=120)
        note("ARRÊT AUTOMATIQUE" in s, "boucle infinie arrêtée après le délai", s)

        # 7. Documentation sans IA
        s = jouer(["7", "hasNext", "1", "0"], tmp)
        note("NoSuchElementException" in s, "recherche « hasNext » et affichage", s)

        # 8. IA locale par llama-completion (aucune connexion)
        moteur = os.path.join(RACINE, "outils", "llama", "llama-completion")
        if os.access(moteur, os.X_OK) and any(n.endswith(".gguf") for n in os.listdir(os.path.join(RACINE, "modeles"))):
            s = jouer(["1", "1", "ia", "5", "1", "Écris un programme qui affiche bonjour.", ".", "n", "n", "0"], tmp)
            note("Contexte envoyé" in s and "s]" in s and "Traceback" not in s, "IA en mode terminal (réponse produite)", s)
        else:
            print("(IA non installée : test 8 ignoré)")
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    print("---\n%d/%d vérifications réussies" % (resultats.count(True), len(resultats)))
    sys.exit(0 if all(resultats) else 1)


if __name__ == "__main__":
    main()
