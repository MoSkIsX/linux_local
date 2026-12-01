#!/usr/bin/env python3
"""Compile et exécute tous les exemples embarqués, lance leurs tests, et vérifie les générateurs.

Usage : python3 tests/verifier_exemples.py      (aucune connexion nécessaire)
"""
import json
import os
import shutil
import subprocess
import sys
import tempfile

RACINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(RACINE, "serveur"))
import generateurs  # noqa: E402

ENV = {k: v for k, v in os.environ.items() if k not in ("JAVA_TOOL_OPTIONS", "_JAVA_OPTIONS", "JDK_JAVA_OPTIONS")}

# Comportements attendus particuliers
COMPILATION_DOIT_ECHOUER = {"demo-erreurs-compilation": "';' expected"}
EXECUTION_ATTENDUE = {
    "demo-boucle-infinie": "delai",          # ne s'arrête jamais
    "bases-exceptions": "erreur:ArrayIndexOutOfBoundsException",
    "demo-completer": "erreur:ÉCHEC",       # les TODO ne sont pas encore écrits
}

resultats = []


def note(ok, message):
    resultats.append(ok)
    print(("OK     " if ok else "ÉCHEC  ") + message, flush=True)


def classpath(dossier):
    cp = [os.path.join(dossier, "build")]
    lib = os.path.join(dossier, "lib")
    if os.path.isdir(os.path.join(lib, "classes")):
        cp.append(os.path.join(lib, "classes"))
    if os.path.isdir(lib):
        cp += [os.path.join(lib, f) for f in sorted(os.listdir(lib)) if f.endswith(".jar")]
    return os.pathsep.join(cp)


def compiler(dossier):
    sources = []
    for d, _s, noms in os.walk(os.path.join(dossier, "src")):
        sources += [os.path.join(d, n) for n in noms if n.endswith(".java")]
    os.makedirs(os.path.join(dossier, "build"), exist_ok=True)
    p = subprocess.run(["javac", "-encoding", "UTF-8", "-Xlint:unchecked", "-d", os.path.join(dossier, "build"),
                        "-cp", classpath(dossier)] + sources, capture_output=True, text=True, env=ENV)
    return p.returncode == 0, p.stdout + p.stderr


def executer(dossier, classe, entree="", delai=60):
    try:
        p = subprocess.run(["java", "-Xmx256m", "-Xss1024k", "-cp", classpath(dossier), classe], cwd=dossier,
                           input=entree, capture_output=True, text=True, timeout=delai, env=ENV)
        return p.returncode, p.stdout, p.stderr
    except subprocess.TimeoutExpired:
        return "delai", "", ""


def verifier_exemples():
    dossier_exemples = os.path.join(RACINE, "exemples")
    for nom in sorted(os.listdir(dossier_exemples)):
        meta_chemin = os.path.join(dossier_exemples, nom, "exemple.json")
        if not os.path.isfile(meta_chemin):
            continue
        with open(meta_chemin, encoding="utf-8") as f:
            meta = json.load(f)
        with tempfile.TemporaryDirectory() as tmp:
            dossier = os.path.join(tmp, nom)
            shutil.copytree(os.path.join(dossier_exemples, nom), dossier)
            ok, sortie = compiler(dossier)
            if nom in COMPILATION_DOIT_ECHOUER:
                note(not ok and COMPILATION_DOIT_ECHOUER[nom] in sortie, nom + " : la compilation échoue comme prévu")
                continue
            if "avertissement" in sortie or "warning" in sortie:
                note(False, nom + " : avertissements de compilation\n" + sortie)
            note(ok, nom + " : compilation" + ("" if ok else "\n" + sortie))
            if not ok:
                continue
            attendu = EXECUTION_ATTENDUE.get(nom)
            delai = 3 if attendu == "delai" else 60
            code, out, err = executer(dossier, meta["classe_principale"], meta.get("entree", ""), delai)
            if attendu == "delai":
                note(code == "delai", nom + " : ne se termine pas seul (arrêt par délai)")
            elif attendu and attendu.startswith("erreur:"):
                motif = attendu.split(":", 1)[1]
                note(code not in (0, "delai") and motif in (out + err), nom + " : échoue comme prévu (" + motif + ")")
            else:
                note(code == 0 and not err.strip(), nom + " : exécution de " + meta["classe_principale"]
                     + ("" if code == 0 and not err.strip() else "\n" + out[-1500:] + err[-1500:]))
            for test in meta.get("tests", []):
                code, out, err = executer(dossier, test)
                ok = code == 0 and "ÉCHEC" not in out and not err.strip()
                nb = out.count("OK     ")
                note(ok, "%s : tests %s (%d vérifications)" % (nom, test, nb) + ("" if ok else "\n" + out[-2500:] + err))


def verifier_generateurs():
    """Chaque formulaire, avec ses valeurs par défaut et quelques variantes, doit produire du code qui compile et tourne."""
    cas = []
    for f in generateurs.FORMULAIRES:
        defauts = {c["nom"]: c.get("defaut", "") for c in f["champs"]}
        cas.append((f["id"], defauts))
    for algo in ("selection", "insertion", "bulles", "fusion", "rapide"):
        cas.append(("tri", {"algorithme": algo, "valeurs": "3 -1 2 2 0", "trace": False}))
    for algo in ("factorielle", "somme", "puissance", "dichotomie", "fibonacci", "pgcd", "palindrome", "hanoi"):
        cas.append(("recursif", {"algorithme": algo}))
    for fmt in ("n_puis_valeurs", "jusqua_fin", "lignes"):
        cas.append(("lecture", {"format": fmt, "calculs": "somme,max,tri"}))
    cas.append(("record", {"nom": "produit", "champs": "String nom\nlong stock\nboolean actif\nchar categorie",
                           "tri": "categorie\nstock desc\nnom decroissant", "validation": True}))
    cas.append(("record", {"nom": "Ville", "champs": "String nom, int habitants", "tri": "", "validation": False}))
    cas.append(("classe", {"nom": "Capteur", "champs": "boolean actif\ndouble valeur\nchar code", "setters": True,
                           "egalite": True}))
    cas.append(("iterable", {"nom": "Sac", "type": "Integer", "remove": False}))
    cas.append(("exception", {"nom": "Stock", "verifiee": True}))
    for ident, valeurs in cas:
        try:
            r = generateurs.generer(ident, valeurs)
        except generateurs.ErreurFormulaire as e:
            note(False, "générateur %s : %s" % (ident, e))
            continue
        with tempfile.TemporaryDirectory() as tmp:
            for chemin, code in r["fichiers"].items():
                dest = os.path.join(tmp, chemin)
                os.makedirs(os.path.dirname(dest), exist_ok=True)
                with open(dest, "w", encoding="utf-8") as f:
                    f.write(code)
            ok, sortie = compiler(tmp)
            propre = ok and "warning" not in sortie
            note(propre, "générateur %s %s : compilation" % (ident, valeurs.get("algorithme", valeurs.get("format", "")))
                 + ("" if propre else "\n" + sortie))
            if not ok:
                continue
            code, out, err = executer(tmp, r["classe"], r.get("entree", ""))
            ok = code == 0 and "ÉCHEC" not in out and not err.strip()
            note(ok, "générateur %s : exécution" % ident + ("" if ok else "\n" + out[-1500:] + err[-1500:]))
    # Les entrées invalides doivent être refusées proprement
    for ident, valeurs in [("record", {"nom": "1abc", "champs": "int x"}), ("record", {"nom": "A", "champs": "Date d"}),
                           ("record", {"nom": "A", "champs": "int x", "tri": "y"}), ("classe", {"nom": "class", "champs": "int x"}),
                           ("interface", {"nom": "F", "methodes": "aire", "implementations": "C"})]:
        try:
            generateurs.generer(ident, valeurs)
            note(False, "générateur %s : entrée invalide acceptée %s" % (ident, valeurs))
        except generateurs.ErreurFormulaire:
            note(True, "générateur %s : entrée invalide refusée" % ident)


def verifier_fiches():
    """Les blocs de code complets des fiches (avec main) doivent compiler et s'exécuter."""
    import re
    dossier = os.path.join(RACINE, "docs", "fiches")
    for nom in sorted(os.listdir(dossier)):
        with open(os.path.join(dossier, nom), encoding="utf-8") as f:
            texte = f.read()
        for bloc in re.findall(r"```java\n(.*?)```", texte, re.DOTALL):
            if "static void main" not in bloc:
                continue
            m = re.search(r"public\s+class\s+(\w+)", bloc)
            if not m:
                continue
            with tempfile.TemporaryDirectory() as tmp:
                os.makedirs(os.path.join(tmp, "src"))
                with open(os.path.join(tmp, "src", m.group(1) + ".java"), "w", encoding="utf-8") as f:
                    f.write(bloc)
                ok, sortie = compiler(tmp)
                note(ok, "fiche %s : programme %s compile" % (nom, m.group(1)) + ("" if ok else "\n" + sortie))
                if ok:
                    code, out, err = executer(tmp, m.group(1))
                    ok = code == 0 and not err.strip() and "ÉCHEC" not in out
                    note(ok, "fiche %s : programme %s s'exécute" % (nom, m.group(1)) + ("" if ok else "\n" + out + err))


if __name__ == "__main__":
    if not shutil.which("javac"):
        print("javac introuvable : installez le JDK.")
        sys.exit(2)
    if not os.path.isdir(os.path.join(RACINE, "exemples", "demo-classe-fournie", "lib", "classes")):
        subprocess.run([os.path.join(RACINE, "scripts", "preparer_demo.sh")], check=False)
    verifier_exemples()
    verifier_generateurs()
    verifier_fiches()
    echecs = resultats.count(False)
    print("---\n%d/%d vérifications réussies" % (len(resultats) - echecs, len(resultats)))
    sys.exit(1 if echecs else 0)
