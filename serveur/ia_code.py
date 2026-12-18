#!/usr/bin/env python3
"""Génère du code (C pour la programmation système, ou C#) à partir d'une consigne en français,
avec l'IA locale, sans aucune connexion.

Usage : python3 serveur/ia_code.py c [consigne...]
        python3 serveur/ia_code.py csharp [consigne...]
Pour le C, si gcc est présent, la syntaxe du code produit est vérifiée (gcc -fsyntax-only, rien n'est
compilé ni exécuté) et les erreurs exactes peuvent être renvoyées à l'IA pour correction.
Les fichiers sont rangés dans <langage>/<date-heure>/ (réponses complètes : reponse*.md).
"""
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time

RACINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

SYSTEME_C = """Tu es un assistant de programmation système en C sous Linux (POSIX) pour une personne débutante. Réponds toujours en français.
Règles :
- C11 avec les appels système POSIX (unistd.h, fcntl.h, sys/types.h, sys/stat.h, sys/wait.h, signal.h, pthread.h, sys/socket.h, sys/mman.h, errno.h...). Aucune bibliothèque externe.
- Le code doit compiler sans avertissement avec : gcc -std=gnu11 -Wall -Wextra -pthread fichier.c -o programme
- Inclure TOUS les en-têtes nécessaires.
- Vérifier le résultat de CHAQUE appel système et de malloc (fork, exec*, open, read, write, pipe, dup2, wait, socket, pthread_create...). En cas d'échec : perror("nom_de_l_appel") puis exit(EXIT_FAILURE).
- Fermer les descripteurs inutiles (en particulier les extrémités de tubes non utilisées), attendre les processus fils (waitpid), libérer la mémoire, joindre les threads.
- Pour CHAQUE fichier : une ligne « Fichier : nom.c » (ou nom.h) puis le code COMPLET dans un bloc ```c.
- Code simple et lisible, commentaires en français. Pas de technique avancée inutile.
- Après le code : la commande gcc pour compiler, comment exécuter, et une explication courte (5 lignes maximum).
- Ne dis jamais que le code est correct : il doit être compilé et testé."""

SYSTEME_CSHARP = """Tu es un assistant de programmation C# pour une personne débutante. Réponds toujours en français.
Règles :
- C# moderne (.NET 8 ou plus récent), uniquement la bibliothèque standard de .NET, sans paquet NuGet.
- Code simple, lisible et commenté en français. Pas de technique avancée inutile.
- Pour CHAQUE fichier : écris une ligne « Fichier : Nom.cs » puis le code COMPLET dans un bloc ```csharp (tous les using, l'espace de noms, toutes les méthodes).
- Un programme exécutable contient une classe Program avec static void Main(string[] args).
- Après le code : une explication courte (5 lignes maximum) et comment le compiler et l'exécuter.
- Ne dis jamais que le code est correct : il doit être compilé et testé."""

LANGAGES = {
    "c": {"nom": "C", "systeme": SYSTEME_C, "etiquettes": ("c", "h"), "extensions": (".c", ".h"),
          "indice": r"#include|\bint\s+main\b|\w+\s*\([^)]*\)\s*\{", "demande": "Écris le programme C complet qui répond à la consigne."},
    "csharp": {"nom": "C#", "systeme": SYSTEME_CSHARP, "etiquettes": ("csharp", "cs", "c#"), "extensions": (".cs",),
               "indice": r"\busing\s+System|\bnamespace\b|\bclass\b|Console\.",
               "demande": "Écris le programme C# complet qui répond à la consigne."},
}


def lire_reglage(cle, defaut):
    try:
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


def extraire_fichiers(texte, langage):
    """Blocs de code de la réponse -> {nom: code}. Nom donné par « Fichier : x.c » juste avant le bloc, sinon deviné."""
    conf = LANGAGES[langage]
    fichiers = {}
    for m in re.finditer(r"```[ \t]*([\w#+]*)[ \t]*\r?\n(.*?)```", texte, re.DOTALL):
        etiquette, code = m.group(1).lower(), m.group(2)
        if etiquette and etiquette not in conf["etiquettes"]:
            continue                      # bloc bash, sortie, autre langage...
        if not etiquette and not re.search(conf["indice"], code):
            continue
        avant = texte[max(0, m.start() - 200):m.start()]
        noms = re.findall(r"([\w.-]+(?:%s))\b" % "|".join(re.escape(e) for e in conf["extensions"]), avant)
        if noms:
            nom = os.path.basename(noms[-1])
        elif langage == "c":
            nom = "main.c" if re.search(r"\bint\s+main\s*\(", code) else (
                "module.h" if etiquette == "h" or re.search(r"#ifndef\s+\w+_H", code) else "module.c")
        else:
            t = re.search(r"\b(?:class|record|struct|interface|enum)\s+(\w+)", code)
            nom = (t.group(1) if t else "Program") + ".cs"
        base, ext = os.path.splitext(nom)
        n = 2
        while nom in fichiers:
            nom = "%s%d%s" % (base, n, ext)
            n += 1
        fichiers[nom] = code.rstrip() + "\n"
    return fichiers


def verifier_c(dossier, fichiers):
    """Vérifie la syntaxe et les types avec gcc -fsyntax-only (rien n'est compilé ni exécuté).
    Renvoie (texte des messages, nombre d'erreurs) ou (None, 0) si gcc est absent."""
    gcc = shutil.which("gcc") or shutil.which("cc")
    sources = [n for n in fichiers if n.endswith(".c")]
    if not gcc or not sources:
        return None, 0
    messages = []
    for nom in sources:
        p = subprocess.run([gcc, "-std=gnu11", "-Wall", "-Wextra", "-fsyntax-only", "-I", dossier, nom],
                           cwd=dossier, capture_output=True, text=True)
        messages.append(p.stderr.strip())
    texte = "\n".join(m for m in messages if m)
    return texte, texte.count(" error: ") + texte.count(" erreur: ") + texte.count(" erreur : ")


def generer(conf, demande, journal, chemin_modele=None, contexte=None, max_tokens=None):
    """Lance llama-completion ; affiche la réponse au fil de l'eau ; renvoie (texte, vitesse)."""
    tmp = tempfile.mkdtemp()
    with open(os.path.join(tmp, "systeme.txt"), "w", encoding="utf-8") as f:
        f.write(conf["systeme"])
    with open(os.path.join(tmp, "demande.txt"), "w", encoding="utf-8") as f:
        f.write(demande)
    cmd = [moteur(), "-m", chemin_modele or modele(), "-sysf", os.path.join(tmp, "systeme.txt"), "-f", os.path.join(tmp, "demande.txt"),
           "-cnv", "-st", "--no-display-prompt", "--simple-io",
           "-n", str(max_tokens or lire_reglage("ia_max_tokens", 1024)),
           "--temp", str(lire_reglage("ia_temperature", 0.2)),
           "-c", str(contexte or lire_reglage("ia_contexte_tokens", 4096)), "-t", str(coeurs())]
    morceaux = []
    with open(journal, "w") as j:
        p = subprocess.Popen(cmd, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=j)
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
    shutil.rmtree(tmp, ignore_errors=True)
    vitesse = {}
    try:
        with open(journal, encoding="utf-8", errors="replace") as j:
            for ligne in j:
                m = re.search(r"(prompt eval|\beval) time.*?([\d.]+) tokens per second", ligne)
                if m:
                    vitesse["lecture" if m.group(1) == "prompt eval" else "ecriture"] = float(m.group(2))
    except OSError:
        pass
    return b"".join(morceaux).decode("utf-8", "replace"), vitesse


def lire_consigne(args):
    if args:
        return " ".join(args)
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
    langage = sys.argv[1] if len(sys.argv) > 1 and sys.argv[1] in LANGAGES else "c"
    conf = LANGAGES[langage]
    if not moteur() or not modele():
        print("IA locale absente : lancez d'abord  bash scripts/installer.sh  (avec Internet).")
        return 1
    consigne = lire_consigne(sys.argv[2:])
    if not consigne:
        print("Consigne vide.")
        return 1
    dossier = os.path.join(RACINE, langage, time.strftime("%Y%m%d-%H%M%S"))
    os.makedirs(dossier)
    journal = os.path.join(RACINE, "modeles", "llama-completion.log")
    interactif = sys.stdin.isatty() and len(sys.argv) <= 2
    print("Modèle : %s\nChargement du modèle puis réponse (Ctrl+C pour interrompre)...\n" % os.path.basename(modele()))
    demande = "Consigne : " + consigne + "\n\n" + conf["demande"]
    fichiers = {}
    for tour in range(1, 4):
        debut = time.time()
        texte, vitesse = generer(conf, demande, journal)
        nom_reponse = "reponse.md" if tour == 1 else "reponse-correction%d.md" % (tour - 1)
        with open(os.path.join(dossier, nom_reponse), "w", encoding="utf-8") as f:
            f.write("# Consigne\n\n" + consigne + "\n\n# Réponse\n\n" + texte)
        print("\n\n[%.0f s%s]" % (time.time() - debut, (" — lecture %.1f tokens/s, écriture %.1f tokens/s"
                                                         % (vitesse.get("lecture", 0), vitesse.get("ecriture", 0)))
                                   if vitesse else ""))
        nouveaux = extraire_fichiers(texte, langage)
        if not nouveaux:
            print("Aucun bloc de code %s détecté : voir %s." % (conf["nom"], os.path.join(dossier, nom_reponse)))
            break
        fichiers.update(nouveaux)
        for nom, code in fichiers.items():
            with open(os.path.join(dossier, nom), "w", encoding="utf-8") as f:
                f.write(code)
        print("Fichiers : " + ", ".join(sorted(fichiers)) + "  →  " + dossier)
        if langage != "c":
            break
        messages, nb_erreurs = verifier_c(dossier, fichiers)
        if messages is None:
            print("(gcc absent : pas de vérification automatique de la syntaxe.)")
            break
        if not messages:
            print("Vérification gcc (syntaxe et types, sans compiler) : aucune erreur ni aucun avertissement.")
            break
        print("\nVérification gcc : %d erreur(s)\n%s" % (nb_erreurs, messages[:3000]))
        if tour == 3:
            print("\nToujours des messages après 2 corrections : corrigez à la main ou reformulez la consigne.")
            break
        if interactif:
            try:
                rep = input("\nDemander à l'IA de corriger ces messages ? (o/n) [o] : ").strip().lower()
            except EOFError:
                rep = "n"
            if rep.startswith("n"):
                break
        elif nb_erreurs == 0:
            break
        contenu = "\n\n".join("Fichier : %s\n```c\n%s```" % (n, c) for n, c in sorted(fichiers.items()))
        demande = ("Consigne initiale : %s\n\nVoici ton code :\n\n%s\n\nMessages exacts de gcc :\n```\n%s\n```\n\n"
                   "Corrige toutes les erreurs et tous les avertissements. Renvoie les fichiers COMPLETS corrigés."
                   % (consigne, contenu, messages[:2500]))
        print("\n=== Correction n°%d ===\n" % tour)
    print("Le code d'une IA peut contenir des erreurs%s : relisez-le et testez-le."
          % (" même sans message de gcc" if langage == "c" else ""))
    return 0


if __name__ == "__main__":
    try:
        sys.exit(principal())
    except KeyboardInterrupt:
        print()
