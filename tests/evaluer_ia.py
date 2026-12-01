#!/usr/bin/env python3
"""Évalue l'IA locale RÉELLEMENT installée : vitesse mesurée et qualité sur 4 tâches Java.

Pour chaque tâche, la réponse est extraite, compilée avec javac puis exécutée.
Usage (avec scripts/lancer.sh déjà démarré) : python3 tests/evaluer_ia.py [http://127.0.0.1:8081]
Ce test ne garantit rien pour d'autres consignes : il donne un ordre de grandeur sur VOTRE machine.
"""
import http.client
import json
import os
import re
import subprocess
import sys
import tempfile
import time
import urllib.parse

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "serveur"))
import ia  # noqa: E402  (même consigne système que l'atelier)

def url_par_defaut():
    """Adresse de l'IA lancée par scripts/lancer.sh (fichier .ports), sinon 8081."""
    try:
        with open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), ".ports")) as f:
            for ligne in f:
                if ligne.startswith("IA="):
                    return "http://127.0.0.1:" + ligne.strip()[3:]
    except OSError:
        pass
    return "http://127.0.0.1:8081"


URL = sys.argv[1] if len(sys.argv) > 1 else url_par_defaut()
ENV = {k: v for k, v in os.environ.items() if k not in ("JAVA_TOOL_OPTIONS", "_JAVA_OPTIONS")}

TACHES = [
    ("Programme simple", "Écris une classe Main avec une méthode static int factorielle(int n) récursive "
     "et un main qui affiche factorielle(5) puis factorielle(10).", "Main", "", ["120", "3628800"]),
    ("Records et Comparator", "Écris un record Etudiant(String nom, double moyenne) et une classe Main dont le main crée "
     "Alice 12.5, Bob 15.0 et Chloe 9.0 dans une ArrayList, les trie par moyenne décroissante avec un Comparator "
     "et affiche uniquement les noms dans l'ordre, un par ligne.", "Main", "", ["Bob\nAlice\nChloe"]),
    ("Lecture clavier", "Écris une classe Main qui lit avec Scanner un entier n puis n entiers et affiche "
     "« Somme : » suivi de leur somme.", "Main", "3\n4 5 6\n", ["15"]),
    ("Correction d'erreur", "Corrige ce programme et renvoie le fichier complet :\n```java\npublic class Main {\n"
     "    public static void main(String[] args) {\n        int total = 0\n        for (int i = 1; i <= 4; i++) {\n"
     "            totl += i;\n        }\n        System.out.println(\"Total : \" + total);\n    }\n}\n```\n"
     "Erreurs de javac :\nMain.java:3: error: ';' expected", "Main", "", ["Total : 10"]),
]


def demander(consigne, max_tokens=700):
    u = urllib.parse.urlparse(URL)
    c = http.client.HTTPConnection(u.hostname, u.port, timeout=900)
    corps = {"messages": [{"role": "system", "content": ia.SYSTEME}, {"role": "user", "content": consigne}],
             "stream": True, "temperature": 0.2, "max_tokens": max_tokens}
    debut = time.time()
    premier = None
    c.request("POST", "/v1/chat/completions", json.dumps(corps).encode(), {"Content-Type": "application/json"})
    r = c.getresponse()
    texte, timings = "", {}
    for ligne in r:
        ligne = ligne.decode("utf-8", "replace").strip()
        if not ligne.startswith("data:") or ligne.endswith("[DONE]"):
            continue
        d = json.loads(ligne[5:])
        timings = d.get("timings", timings)
        for ch in d.get("choices", []):
            morceau = ch.get("delta", {}).get("content") or ""
            if morceau and premier is None:
                premier = time.time() - debut
            texte += morceau
    return texte, premier or 0, time.time() - debut, timings


def verifier(texte, classe, entree, attendus):
    blocs = re.findall(r"```(?:java)?\s*\n(.*?)```", texte, re.DOTALL)
    blocs = [b for b in blocs if re.search(r"\b(class|record|interface|enum)\s+\w+", b)]
    if not blocs:
        return "pas de code Java dans la réponse"
    with tempfile.TemporaryDirectory() as tmp:
        for b in blocs:
            m = re.search(r"public\s+(?:final\s+)?(?:class|record|interface|enum)\s+(\w+)", b) or \
                re.search(r"(?:class|record|interface|enum)\s+(\w+)", b)
            with open(os.path.join(tmp, m.group(1) + ".java"), "w", encoding="utf-8") as f:
                f.write(b)
        fichiers = [os.path.join(tmp, n) for n in os.listdir(tmp)]
        p = subprocess.run(["javac", "-d", tmp] + fichiers, capture_output=True, text=True, env=ENV)
        if p.returncode != 0:
            return "ne compile pas : " + (p.stderr.strip().splitlines() or ["?"])[0]
        try:
            p = subprocess.run(["java", "-cp", tmp, classe], input=entree, capture_output=True, text=True,
                               timeout=10, env=ENV)
        except subprocess.TimeoutExpired:
            return "compile, mais ne se termine pas"
        sortie = p.stdout.replace("\r", "")
        manquants = [a for a in attendus if a not in sortie]
        if p.returncode != 0 or manquants:
            detail = sortie.strip() or (p.stderr.strip().splitlines() or [""])[0]
            return "compile, mais résultat inattendu : " + detail[:120].replace("\n", " | ")
    return None


def main():
    print("IA testée :", URL)
    reussis = 0
    for nom, consigne, classe, entree, attendus in TACHES:
        texte, premier, total, t = demander(consigne)
        probleme = verifier(texte, classe, entree, attendus)
        if probleme is None:
            reussis += 1
        print("%-24s %s" % (nom, "RÉUSSI" if probleme is None else "ÉCHEC (" + probleme + ")"))
        print("    premier mot après %.1f s, réponse complète en %.1f s ; lecture %s t/s, écriture %s t/s" % (
            premier, total, round(t.get("prompt_per_second", 0), 1), round(t.get("predicted_per_second", 0), 1)))
    print("---\n%d/%d tâches réussies. Un échec ne bloque pas l'atelier : le mode sans IA reste disponible." % (
        reussis, len(TACHES)))


if __name__ == "__main__":
    main()
