#!/usr/bin/env python3
"""Génère du code Java, et seulement du code Java, avec l'IA locale (aucune connexion). Deux modes :

1. Génération : une consigne en français -> programme Java complet.
2. Complétion : du code Java incomplet (méthodes vides, « // TODO », parties manquantes) -> code complété,
   en gardant les noms et le code déjà écrits. Le fichier d'origine n'est jamais modifié.

Le code produit est vérifié par javac (compilé dans un dossier temporaire, jamais exécuté) et, en cas d'erreur,
renvoyé automatiquement à l'IA pour correction (2 fois au plus).

Usage : python3 serveur/ia_java.py                          menu : 1 consigne / 2 complétion
        python3 serveur/ia_java.py "consigne en français"   génération
        python3 serveur/ia_java.py Fichier.java ["précision"] complétion du fichier
Options : --rapide (plus petit modèle)  --qualite (plus gros modèle présent, même si la mémoire est juste)
Résultat : java/<date-heure>/ (fichiers .java + reponse.md)

Choix du modèle (PC de référence : Intel Core i5-7500, 4 cœurs AVX2, 7,6 Go de RAM) :
le meilleur modèle présent dans modeles/ qui tient dans la mémoire LIBRE au moment du lancement.
- qwen-coder-7b-q3 (~4,4 Go) : le plus fiable en Java, ~3-4 tokens/s sur ce PC -> navigateur fermé ;
- qwen-coder-3b (~2,6 Go) : intermédiaire ;
- qwen-coder-1.5b (~1,5 Go) : rapide (~10-15 tokens/s), plus d'erreurs.
"""
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ia_code  # noqa: E402  (moteur llama-completion, génération au fil de l'eau)

RACINE = ia_code.RACINE
DOSSIER_MODELES = os.path.join(RACINE, "modeles")

REGLES = """Règles :
- Java 17, uniquement la bibliothèque standard (java.util, java.io, java.nio, java.time...). Aucune bibliothèque externe.
- Le code doit compiler avec javac sans erreur : tous les import, toutes les méthodes, aucun « ... » ni « TODO ».
- Une classe publique par fichier, le nom du fichier est celui de la classe.
- Pour CHAQUE fichier : une ligne « Fichier : Nom.java » puis le code COMPLET dans un bloc ```java.
- Commentaires courts en français dans le code. AUCUNE explication en dehors des blocs de code."""

SYSTEMES = {
    "consigne": "Tu es un générateur de code Java. Tu réponds UNIQUEMENT avec du code Java.\n"
                "L'utilisateur donne une consigne en français : écris le programme Java complet qui y répond, "
                "avec une classe Main contenant public static void main(String[] args) si un programme "
                "exécutable est attendu.\n" + REGLES,
    "completion": "Tu complètes du code Java. Tu réponds UNIQUEMENT avec du code Java.\n"
                  "L'utilisateur donne du code Java incomplet : écris le corps des méthodes vides ou marquées TODO "
                  "et ajoute ce qui manque pour que le code compile et fonctionne. Garde EXACTEMENT les noms de "
                  "classes, de méthodes, de champs, les signatures et le code déjà écrit. Renvoie chaque fichier "
                  "en ENTIER, complété.\n" + REGLES,
}

# Catalogue : motif du fichier GGUF, nom, mémoire nécessaire en fonctionnement (Mo, contexte 4096), rang de qualité
CATALOGUE = [
    (r"qwen2\.5-coder-7b-instruct-q4_k_m-00001", "qwen-coder-7b", 5600, 5),
    (r"qwen2\.5-coder-7b-instruct-q3_k_m", "qwen-coder-7b-q3", 4500, 4),
    (r"qwen2\.5-coder-3b", "qwen-coder-3b", 2700, 3),
    (r"qwen2\.5-coder-1\.5b", "qwen-coder-1.5b", 1600, 2),
    (r"qwen2\.5-coder-0\.5b", "qwen-coder-0.5b", 1000, 1),
]
MARGE_MO = 400  # pour le système et javac pendant la vérification


def memoire_libre_mo():
    try:
        with open("/proc/meminfo") as f:
            for ligne in f:
                if ligne.startswith("MemAvailable:"):
                    return int(ligne.split()[1]) // 1024
    except (OSError, ValueError, IndexError):
        pass
    return 0


def modeles_presents():
    """[(chemin, nom, mémoire Mo, rang)] des modèles connus présents dans modeles/, du meilleur au plus petit."""
    trouves = []
    noms = sorted(os.listdir(DOSSIER_MODELES)) if os.path.isdir(DOSSIER_MODELES) else []
    for fichier in noms:
        if not fichier.endswith(".gguf") or re.search(r"-0000[2-9]-of-", fichier):
            continue
        for motif, nom, memoire, rang in CATALOGUE:
            if re.search(motif, fichier):
                trouves.append((os.path.join(DOSSIER_MODELES, fichier), nom, memoire, rang))
                break
        else:  # modèle inconnu : estimation d'après la taille du fichier
            taille = os.path.getsize(os.path.join(DOSSIER_MODELES, fichier)) // (1024 * 1024)
            trouves.append((os.path.join(DOSSIER_MODELES, fichier), fichier, taille + 500, 0))
    return sorted(trouves, key=lambda m: (-m[3], m[2]))


def choisir_modele(mode):
    """Renvoie (chemin, nom, raison) ou (None, None, message)."""
    presents = modeles_presents()
    if not presents:
        return None, None, "aucun modèle dans modeles/"
    libre = memoire_libre_mo()
    if mode == "qualite":
        m = presents[0]
        return m[0], m[1], "option --qualite (mémoire libre : %d Mo, nécessaire : ~%d Mo)" % (libre, m[2])
    if mode == "rapide":
        petits = [m for m in presents if 0 < m[3] <= 2] or presents
        m = max(petits, key=lambda m: m[3])
        return m[0], m[1], "option --rapide"
    for m in presents:
        if libre == 0 or m[2] + MARGE_MO <= libre:
            raison = "le plus fiable qui tient dans la mémoire libre (%d Mo libres, ~%d Mo nécessaires)" % (libre, m[2])
            if m is not presents[0]:
                raison += ("\n  (%s présent mais il faudrait ~%d Mo libres : fermez le navigateur et les autres "
                           "applications pour l'utiliser)" % (presents[0][1], presents[0][2] + MARGE_MO))
            return m[0], m[1], raison
    m = presents[-1]
    return m[0], m[1], "mémoire libre très faible (%d Mo) : plus petit modèle présent" % libre


def lire_lignes(invite):
    print(invite)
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


def lire_ligne(invite):
    try:
        return input(invite).strip()
    except EOFError:
        return ""


def code_fourni(fichiers_java, code_colle):
    morceaux = []
    for chemin in fichiers_java:
        with open(chemin, encoding="utf-8", errors="replace") as f:
            morceaux.append("Fichier : %s\n```java\n%s\n```" % (os.path.basename(chemin), f.read().rstrip()))
    if code_colle:
        morceaux.append("```java\n%s\n```" % code_colle)
    return "\n\n".join(morceaux)


def lire_demande(args):
    """Renvoie (mode, demande envoyée à l'IA). Mode « completion » si un fichier .java est donné, « consigne » sinon ;
    sans argument : menu."""
    fichiers = [a for a in args if os.path.isfile(a)]
    texte = " ".join(a for a in args if not os.path.isfile(a)).strip()
    if fichiers:
        code = code_fourni(fichiers, "")
        precision = ("\n\nPrécision : " + texte) if texte else ""
        return "completion", "Complète ce code Java :\n\n" + code + precision
    if texte:
        return "consigne", "Consigne : " + texte
    print("Que voulez-vous faire ?\n  1. Générer du code Java à partir d'une consigne en français\n"
          "  2. Compléter du code Java (méthodes vides, // TODO, parties manquantes)")
    choix = lire_ligne("Choix [1] : ")
    if choix == "2":
        source = lire_ligne("Chemin d'un fichier .java (ou Entrée pour coller le code) : ")
        if source and os.path.isfile(os.path.expanduser(source)):
            code = code_fourni([os.path.expanduser(source)], "")
        else:
            if source:
                print("Fichier introuvable : collez le code.")
            colle = lire_lignes("Collez le code Java, puis une ligne contenant seulement un point « . » :")
            if not colle:
                return "completion", ""
            code = code_fourni([], colle)
        precision = lire_ligne("Précision facultative (ce qu'il faut compléter), ou Entrée : ")
        return "completion", "Complète ce code Java :\n\n" + code + (("\n\nPrécision : " + precision) if precision else "")
    consigne = lire_lignes("Consigne en français, puis une ligne contenant seulement un point « . » :")
    return "consigne", ("Consigne : " + consigne) if consigne else ""


def extraire_java(texte):
    """Blocs ```java (ou sans étiquette mais contenant une classe) -> {chemin relatif: code}, rangés par package."""
    fichiers = {}
    for m in re.finditer(r"```[ \t]*([\w#+]*)[ \t]*\r?\n(.*?)```", texte, re.DOTALL):
        etiquette, code = m.group(1).lower(), m.group(2)
        if etiquette not in ("java", ""):
            continue
        t = re.search(r"\bpublic\s+(?:(?:final|abstract|sealed|non-sealed|strictfp)\s+)*"
                      r"(?:class|interface|record|enum|@interface)\s+(\w+)", code) or \
            re.search(r"^(?:(?:final|abstract)\s+)*(?:class|interface|record|enum)\s+(\w+)", code, re.MULTILINE)
        if not t:
            continue
        paquet = re.search(r"^\s*package\s+([\w.]+)\s*;", code, re.MULTILINE)
        chemin = (paquet.group(1).replace(".", "/") + "/" if paquet else "") + t.group(1) + ".java"
        fichiers[chemin] = code.rstrip() + "\n"
    return fichiers


def verifier_javac(dossier, fichiers):
    """Compile dans un dossier temporaire (rien n'est exécuté). Renvoie (messages, ok) ou (None, True) sans javac."""
    javac = shutil.which("javac")
    if not javac or not fichiers:
        return None, True
    sortie = tempfile.mkdtemp()
    env = dict(os.environ)
    env.pop("JAVA_TOOL_OPTIONS", None)
    env.pop("_JAVA_OPTIONS", None)
    try:
        p = subprocess.run([javac, "-encoding", "UTF-8", "-proc:none", "-d", sortie] + sorted(fichiers),
                           cwd=dossier, capture_output=True, text=True, env=env, timeout=120)
        return (p.stdout + p.stderr).strip(), p.returncode == 0
    except subprocess.TimeoutExpired:
        return "javac : délai dépassé", False
    finally:
        shutil.rmtree(sortie, ignore_errors=True)


def contexte_necessaire(systeme, demande, max_tokens):
    """Taille de contexte suffisante pour la demande (≈ 3 caractères par token) et la réponse."""
    besoin = len(demande) // 3 + len(systeme) // 3 + max_tokens + 256
    for c in (4096, 6144, 8192, 12288, 16384):
        if besoin <= c:
            return c
    return 16384


def principal():
    args = sys.argv[1:]
    mode = "auto"
    if "--rapide" in args:
        mode = "rapide"
    if "--qualite" in args:
        mode = "qualite"
    args = [a for a in args if a not in ("--rapide", "--qualite")]

    if not ia_code.moteur():
        print("IA locale absente (outils/llama/llama-completion) : lancez d'abord  bash scripts/installer.sh  (avec Internet).")
        return 1
    chemin, nom, raison = choisir_modele(mode)
    if not chemin:
        print("Aucun modèle : lancez d'abord  bash scripts/telecharger_modele.sh qwen-coder-7b-q3  (avec Internet).")
        return 1

    mode_ia, entree = lire_demande(args)
    if not entree:
        print("Rien à traiter.")
        return 1

    dossier = base = os.path.join(RACINE, "java", time.strftime("%Y%m%d-%H%M%S"))
    n = 2
    while os.path.exists(dossier):
        dossier = "%s-%d" % (base, n)
        n += 1
    os.makedirs(dossier)
    journal = os.path.join(DOSSIER_MODELES, "llama-completion.log")
    max_tokens = max(int(ia_code.lire_reglage("ia_max_tokens", 1024)), 2048)
    conf = {"systeme": SYSTEMES[mode_ia]}
    demande = entree + "\n\nRéponds uniquement avec le code Java complet."

    print("\nMode : %s" % ("génération depuis une consigne" if mode_ia == "consigne" else "complétion de code"))
    print("Modèle : %s — %s" % (nom, raison))
    print("Chargement du modèle puis génération (Ctrl+C pour interrompre)...\n")
    fichiers = {}
    for tour in range(1, 4):
        debut = time.time()
        texte, vitesse = ia_code.generer(conf, demande, journal, chemin_modele=chemin,
                                         contexte=contexte_necessaire(conf["systeme"], demande, max_tokens), max_tokens=max_tokens)
        nom_reponse = "reponse.md" if tour == 1 else "reponse-correction%d.md" % (tour - 1)
        with open(os.path.join(dossier, nom_reponse), "w", encoding="utf-8") as f:
            f.write("# Demande\n\n" + entree + "\n\n# Réponse\n\n" + texte)
        print("\n\n[%.0f s%s]" % (time.time() - debut, (" — %.1f tokens/s" % vitesse["ecriture"])
                                   if vitesse.get("ecriture") else ""))
        nouveaux = extraire_java(texte)
        if not nouveaux:
            print("Aucune classe Java détectée dans la réponse : voir %s" % os.path.join(dossier, nom_reponse))
            break
        fichiers.update(nouveaux)
        for rel, code in fichiers.items():
            os.makedirs(os.path.dirname(os.path.join(dossier, rel)), exist_ok=True)
            with open(os.path.join(dossier, rel), "w", encoding="utf-8") as f:
                f.write(code)
        print("Fichiers : %s\nDossier  : %s" % (", ".join(sorted(fichiers)), dossier))

        messages, ok = verifier_javac(dossier, fichiers)
        if messages is None:
            print("(javac absent : le code n'a pas été vérifié.)")
            break
        if ok:
            print("javac : compilation réussie" + (" (avertissements : %s)" % messages[:500] if messages else "") + ".")
            principale = next((r for r, c in sorted(fichiers.items())
                               if re.search(r"static\s+void\s+main\s*\(", c)), None)
            if principale:
                classe = principale[:-5].replace("/", ".")
                print("Exécuter : cd %s && javac -d build $(find . -name '*.java') && java -cp build %s"
                      % (dossier, classe))
            break
        print("\njavac : erreurs\n" + messages[:3000])
        if tour == 3:
            print("\nToujours des erreurs après 2 corrections : corrigez à la main ou reformulez la demande.")
            break
        contenu = "\n\n".join("Fichier : %s\n```java\n%s```" % (os.path.basename(r), c)
                              for r, c in sorted(fichiers.items()))
        demande = ("Demande initiale :\n%s\n\nTon code :\n\n%s\n\nErreurs exactes de javac :\n```\n%s\n```\n\n"
                   "Corrige toutes les erreurs%s. Renvoie uniquement les fichiers Java COMPLETS corrigés."
                   % (entree, contenu, messages[:2500],
                      " en gardant les noms et le code déjà écrits" if mode_ia == "completion" else ""))
        print("\n=== Correction automatique n°%d ===\n" % tour)
    print("Code produit par une IA : relisez-le et testez-le.")
    return 0


if __name__ == "__main__":
    try:
        sys.exit(principal())
    except KeyboardInterrupt:
        print()
