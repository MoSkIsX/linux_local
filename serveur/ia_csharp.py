#!/usr/bin/env python3
"""Génère du code C# à partir d'une consigne en français, avec l'IA locale (aucune connexion).

Usage : bash scripts/ia_csharp.sh                      (la consigne est demandée)
        bash scripts/ia_csharp.sh "Écris un programme qui..."
Les fichiers .cs produits sont rangés dans csharp/<date-heure>/ (réponse complète : reponse.md).
"""
import os
import re
import subprocess
import sys
import tempfile
import time

RACINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DOSSIER_SORTIE = os.path.join(RACINE, "csharp")

SYSTEME = """Tu es un assistant de programmation C# pour une personne débutante. Réponds toujours en français.
Règles :
- C# moderne (.NET 8 ou plus récent), uniquement la bibliothèque standard de .NET, sans paquet NuGet.
- Code simple, lisible et commenté en français. Pas de technique avancée inutile.
- Pour CHAQUE fichier : écris une ligne « Fichier : Nom.cs » puis le code COMPLET dans un bloc ```csharp (tous les using, l'espace de noms, toutes les méthodes).
- Un programme exécutable contient une classe Program avec static void Main(string[] args).
- Après le code : une explication courte (5 lignes maximum) et comment le compiler et l'exécuter.
- Ne dis jamais que le code est correct : il doit être compilé et testé."""


def lire_reglage(cle, defaut):
    try:
        import json
        with open(os.path.join(RACINE, "config.json"), encoding="utf-8") as f:
            return json.load(f).get(cle, defaut)
    except (OSError, ValueError):
        return defaut


def moteur():
    for c in ("outils/llama/llama-completion", "outils/bin/llama-completion"):
        p = os.path.join(RACINE, c)
        if os.access(p, os.X_OK):
            return p
    return None


def modele():
    dossier = os.path.join(RACINE, "modeles")
    try:
        with open(os.path.join(dossier, "actif.txt")) as f:
            m = os.path.join(dossier, f.read().strip())
        if os.path.isfile(m):
            return m
    except OSError:
        pass
    if os.path.isdir(dossier):
        for nom in sorted(os.listdir(dossier)):
            if nom.endswith(".gguf") and not re.search(r"-0000[2-9]-of-", nom):
                return os.path.join(dossier, nom)
    return None


def coeurs():
    try:
        sortie = subprocess.run(["lscpu", "-p=Core,Socket"], capture_output=True, text=True).stdout
        n = len({l for l in sortie.splitlines() if not l.startswith("#")})
        if n:
            return n
    except OSError:
        pass
    return os.cpu_count() or 4


_TYPE = re.compile(r"\b(?:class|record|struct|interface|enum)\s+(\w+)")


def extraire_fichiers(texte):
    """Blocs de code C# de la réponse -> {nom.cs: code}. Le nom vient de « Fichier : X.cs » ou du premier type."""
    fichiers = {}
    for m in re.finditer(r"```[ \t]*(csharp|cs|c#)?[ \t]*\r?\n(.*?)```", texte, re.DOTALL | re.IGNORECASE):
        code = m.group(2)
        if not m.group(1) and not re.search(r"\busing\s+System|\bnamespace\b|\bclass\b|Console\.", code):
            continue  # bloc d'une autre nature (commande, sortie...)
        avant = texte[max(0, m.start() - 200):m.start()]
        noms = re.findall(r"([\w.-]+\.cs)\b", avant)
        if noms:
            nom = os.path.basename(noms[-1])
        else:
            t = _TYPE.search(code)
            nom = (t.group(1) if t else "Program") + ".cs"
        base, n = nom[:-3], 2
        while nom in fichiers:
            nom = "%s%d.cs" % (base, n)
            n += 1
        fichiers[nom] = code.rstrip() + "\n"
    return fichiers


def lire_consigne():
    if len(sys.argv) > 1:
        return " ".join(sys.argv[1:])
    print("Consigne en français (terminez par une ligne contenant seulement un point « . ») :")
    lignes = []
    while True:
        try:
            ligne = input()
        except EOFError:
            break
        if ligne.strip() == ".":
            break
        lignes.append(ligne)
    return "\n".join(lignes).strip()


def principal():
    exe, mod = moteur(), modele()
    if not exe or not mod:
        print("IA locale absente : lancez d'abord  bash scripts/installer.sh  (avec Internet).")
        return 1
    consigne = lire_consigne()
    if not consigne:
        print("Consigne vide.")
        return 1
    dossier = os.path.join(DOSSIER_SORTIE, time.strftime("%Y%m%d-%H%M%S"))
    os.makedirs(dossier)
    tmp = tempfile.mkdtemp()
    with open(os.path.join(tmp, "systeme.txt"), "w", encoding="utf-8") as f:
        f.write(SYSTEME)
    with open(os.path.join(tmp, "demande.txt"), "w", encoding="utf-8") as f:
        f.write("Consigne : " + consigne + "\n\nÉcris le programme C# complet qui répond à la consigne.")
    cmd = [exe, "-m", mod, "-sysf", os.path.join(tmp, "systeme.txt"), "-f", os.path.join(tmp, "demande.txt"),
           "-cnv", "-st", "--no-display-prompt", "--simple-io",
           "-n", str(lire_reglage("ia_max_tokens", 1024)), "--temp", str(lire_reglage("ia_temperature", 0.2)),
           "-c", str(lire_reglage("ia_contexte_tokens", 4096)), "-t", str(coeurs())]
    print("Chargement du modèle puis réponse (Ctrl+C pour interrompre)...\n")
    debut = time.time()
    with open(os.path.join(RACINE, "modeles", "llama-completion.log"), "w") as journal:
        p = subprocess.Popen(cmd, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=journal)
        morceaux = []
        try:
            while True:
                bloc = os.read(p.stdout.fileno(), 256)
                if not bloc:
                    break
                morceaux.append(bloc)
                sys.stdout.write(bloc.decode("utf-8", "replace"))
                sys.stdout.flush()
            p.wait()
        except KeyboardInterrupt:
            p.kill()
            p.wait()
            print("\n[Génération interrompue]")
    texte = b"".join(morceaux).decode("utf-8", "replace")
    with open(os.path.join(dossier, "reponse.md"), "w", encoding="utf-8") as f:
        f.write("# Consigne\n\n" + consigne + "\n\n# Réponse\n\n" + texte)
    fichiers = extraire_fichiers(texte)
    for nom, code in fichiers.items():
        with open(os.path.join(dossier, nom), "w", encoding="utf-8") as f:
            f.write(code)
    print("\n\n[%.0f s] Réponse enregistrée dans : %s" % (time.time() - debut, dossier))
    if fichiers:
        print("Fichiers C# : " + ", ".join(sorted(fichiers)))
        print("Le code d'une IA peut contenir des erreurs : relisez-le, compilez-le et testez-le.")
    else:
        print("Aucun bloc de code C# détecté : voir reponse.md.")
    return 0


if __name__ == "__main__":
    sys.exit(principal())
