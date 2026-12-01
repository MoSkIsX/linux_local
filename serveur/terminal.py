#!/usr/bin/env python3
"""Atelier Java — MODE TERMINAL (plan de secours).

Aucune connexion réseau, même locale : ni serveur, ni navigateur. Fonctionne si le mode examen
bloque tout, y compris 127.0.0.1 ou l'ouverture de pages dans le navigateur.
Lancement : bash scripts/terminal.sh
"""
import base64
import difflib
import os
import re
import shutil
import signal
import subprocess
import sys
import tempfile
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import config  # noqa: E402
import erreurs  # noqa: E402
import generateurs  # noqa: E402
import ia  # noqa: E402
import javaoutils  # noqa: E402
import projets  # noqa: E402
import recherche  # noqa: E402

GRAS, ROUGE, VERT, GRIS, FIN = "\033[1m", "\033[31m", "\033[32m", "\033[2m", "\033[0m"
if not sys.stdout.isatty():
    GRAS = ROUGE = VERT = GRIS = FIN = ""

etat = {"projet": None, "classe": "", "args": ""}


# ---------------------------------------------------------------- saisie ----

def titre(texte):
    print("\n" + GRAS + "== " + texte + " ==" + FIN)


def demander(question, defaut=""):
    suffixe = " [%s]" % defaut if defaut else ""
    try:
        r = input(question + suffixe + " : ").strip()
    except EOFError:
        print()
        sys.exit(0)
    return r or defaut


def choisir(question, options, defaut=None):
    """options : liste de (valeur, libellé). Renvoie la valeur choisie ou None."""
    for i, (_v, libelle) in enumerate(options, 1):
        print("  %2d. %s" % (i, libelle))
    r = demander(question + " (numéro, Entrée = annuler)", defaut or "")
    if r.isdigit() and 1 <= int(r) <= len(options):
        return options[int(r) - 1][0]
    return None


def oui(question, defaut="o"):
    return demander(question + " (o/n)", defaut).lower().startswith("o")


def lire_multiligne(invite):
    print(invite + " (terminez par une ligne contenant seulement un point « . »)")
    lignes = []
    while True:
        try:
            ligne = input()
        except EOFError:
            break
        if ligne.strip() == ".":
            break
        lignes.append(ligne)
    return "\n".join(lignes)


def afficher_long(texte):
    """Affiche avec « less » si disponible (q pour quitter), sinon directement."""
    if sys.stdout.isatty() and shutil.which("less"):
        p = subprocess.Popen(["less", "-R"], stdin=subprocess.PIPE)
        try:
            p.communicate(texte.encode("utf-8"))
        except (BrokenPipeError, KeyboardInterrupt):
            pass
    else:
        print(texte)


def editeur():
    for e in (os.environ.get("VISUAL"), os.environ.get("EDITOR"), "nano", "vim.tiny", "vi"):
        if e and shutil.which(e.split()[0]):
            return e
    return None


# --------------------------------------------------------------- projets ----

def exiger_projet():
    if not etat["projet"]:
        print(ROUGE + "Choisissez d'abord un projet (menu 1)." + FIN)
        return False
    return True


def menu_projet():
    titre("Projets")
    liste = projets.lister_projets()
    options = [(p["nom"], p["nom"]) for p in liste] + [("+vide", "Nouveau projet vide"),
                                                        ("+exemple", "Nouveau projet à partir d'un exemple")]
    choix = choisir("Projet", options)
    if not choix:
        return
    if choix.startswith("+"):
        exemple = None
        if choix == "+exemple":
            exemples = recherche.lister_exemples()
            exemple = choisir("Exemple", [(e["id"], "%s — %s" % (e.get("chapitre", ""), e["titre"])) for e in exemples])
            if not exemple:
                return
        nom = demander("Nom du nouveau projet (lettres, chiffres, - _)", exemple or "")
        try:
            projets.creer_projet(nom, exemple)
        except projets.ErreurProjet as e:
            print(ROUGE + str(e) + FIN)
            return
        choix = nom
        print(VERT + "Projet créé." + FIN)
    etat["projet"] = choix
    r = projets.lire_reglages(choix)
    etat["classe"], etat["args"] = r.get("classe", ""), r.get("args", "")
    print("Projet ouvert :", choix, "— dossier :", projets.dossier_projet(choix))
    enonce = os.path.join(projets.dossier_projet(choix), "ENONCE.md")
    if os.path.isfile(enonce) and oui("Lire l'énoncé ENONCE.md ?"):
        with open(enonce, encoding="utf-8") as f:
            afficher_long(f.read())


def menu_fichiers():
    if not exiger_projet():
        return
    titre("Fichiers de « %s »" % etat["projet"])
    fichiers = [f for f in projets.lister_fichiers(etat["projet"]) if not f["binaire"]]
    options = [(f["chemin"], f["chemin"]) for f in fichiers] + [("+nouveau", "Créer un fichier .java")]
    choix = choisir("Fichier à ouvrir", options)
    if not choix:
        return
    if choix == "+nouveau":
        nom = demander("Nom (ex. Etudiant.java ou modele/Etudiant.java)")
        if not nom:
            return
        if not nom.endswith(".java"):
            nom += ".java"
        choix = nom if nom.startswith("src/") else "src/" + nom
        morceaux = choix[4:-5].split("/")
        classe = morceaux.pop()
        paquet = "package %s;\n\n" % ".".join(morceaux) if morceaux else ""
        projets.ecrire_fichier(etat["projet"], choix, paquet + "public class %s {\n\n}\n" % classe)
    chemin = projets.chemin_sur(etat["projet"], choix)
    ed = editeur()
    action = choisir("Action", [("edit", "Modifier avec %s" % (ed or "(aucun éditeur trouvé)")), ("voir", "Afficher")])
    if action == "voir":
        with open(chemin, encoding="utf-8", errors="replace") as f:
            lignes = f.read().splitlines()
        afficher_long("\n".join("%4d  %s" % (i, l) for i, l in enumerate(lignes, 1)))
    elif action == "edit" and ed:
        avant = projets.lire_fichier(etat["projet"], choix)
        copie = os.path.join(tempfile.mkdtemp(), "avant")
        with open(copie, "w", encoding="utf-8") as f:
            f.write(avant)
        subprocess.call(ed.split() + [chemin])
        apres = projets.lire_fichier(etat["projet"], choix)
        if apres != avant:
            # copie de secours de la version précédente, comme dans l'interface web
            with open(chemin, "w", encoding="utf-8") as f:
                f.write(avant)
            projets.ecrire_fichier(etat["projet"], choix, apres)
            print(VERT + "Enregistré (ancienne version conservée dans .atelier/sauvegardes)." + FIN)


# ----------------------------------------------------- compiler / exécuter ----

derniere_sortie = {"texte": ""}


def compiler():
    if not exiger_projet():
        return False
    titre("Compilation")
    r = javaoutils.compiler(etat["projet"])
    derniere_sortie["texte"] = r["sortie"]
    if r["ok"]:
        print(VERT + "Compilation réussie (%.2f s). Cela ne prouve pas que le programme est correct : exécutez et testez."
              % r.get("duree", 0) + FIN)
        if r["sortie"]:
            print(r["sortie"])
        return True
    print(ROUGE + "Compilation échouée." + FIN)
    if not r["erreurs"]:
        print(r["sortie"])
    for e in r["erreurs"]:
        couleur = ROUGE if e["type"] == "erreur" else ""
        print("%s%s:%d%s — %s" % (couleur, e["fichier"], e["ligne"], FIN, e["message"]))
        if e.get("extrait"):
            print(GRIS + e["extrait"] + FIN)
        for a in erreurs.expliquer_compilation(e["message"] + "\n" + e.get("extrait", "")):
            print("   → %s%s%s : %s\n     Conseil : %s" % (GRAS, a["titre"], FIN, a["explication"], a["conseil"]))
    return False


def executer():
    if not exiger_projet() or not compiler():
        return
    titre("Exécution")
    principales = javaoutils.classes_principales(etat["projet"])
    if not principales:
        print(ROUGE + "Aucune classe avec main." + FIN)
        return
    defaut = str(principales.index(etat["classe"]) + 1) if etat["classe"] in principales else "1"
    classe = choisir("Classe à exécuter", [(c, c) for c in principales], defaut)
    if not classe:
        return
    args = demander("Arguments (Entrée = aucun)", etat["args"])
    etat["classe"], etat["args"] = classe, args
    projets.ecrire_reglages(etat["projet"], {"classe": classe, "args": args, "entree": ""})
    conf = config.charger()
    delai = max(30, conf["delai_execution_s"])
    cmd = [javaoutils.outil("java"), "-Xmx%dm" % conf["memoire_java_mo"], "-Xss%dk" % conf["pile_java_ko"],
           "-XX:+UseSerialGC", "-Dfile.encoding=UTF-8", "-Dstdout.encoding=UTF-8",
           "-cp", os.pathsep.join(javaoutils.classpath(etat["projet"])), classe]
    import shlex
    try:
        cmd += shlex.split(args)
    except ValueError as e:
        print(ROUGE + "Arguments mal formés : %s" % e + FIN)
        return
    print(GRIS + "$ java %s %s   (le programme lit le clavier ici ; Ctrl+C l'arrête ; arrêt auto après %d s)"
          % (classe, args, delai) + FIN)
    debut = time.time()
    p = subprocess.Popen(cmd, cwd=projets.dossier_projet(etat["projet"]), env=javaoutils.environnement(),
                         stderr=subprocess.PIPE, start_new_session=False)
    erreurs_texte = []
    try:
        _sortie, err = p.communicate(timeout=delai)
        erreurs_texte.append(err.decode("utf-8", "replace"))
        statut = "code de sortie %d" % p.returncode
    except subprocess.TimeoutExpired:
        p.kill()
        _sortie, err = p.communicate()
        erreurs_texte.append(err.decode("utf-8", "replace"))
        statut = "ARRÊT AUTOMATIQUE : délai de %d s dépassé (boucle infinie ?)" % delai
    except KeyboardInterrupt:
        p.kill()
        p.wait()
        statut = "arrêté par Ctrl+C"
    err = "".join(erreurs_texte)
    if err:
        print(ROUGE + err + FIN, end="")
    print(GRIS + "[%s, %.2f s]" % (statut, time.time() - debut) + FIN)
    derniere_sortie["texte"] = err
    for a in erreurs.expliquer_execution(err):
        print("   → %s%s%s : %s\n     Conseil : %s" % (GRAS, a["titre"], FIN, a["explication"], a["conseil"]))


# ------------------------------------------------------------------- IA ----

def chemin_moteur():
    for c in ("outils/llama/llama-completion", "outils/bin/llama-completion"):
        p = os.path.join(config.RACINE, c)
        if os.access(p, os.X_OK):
            return p
    return None


def chemin_modele():
    dossier = config.DOSSIER_MODELES
    try:
        with open(os.path.join(dossier, "actif.txt")) as f:
            m = os.path.join(dossier, f.read().strip())
            if os.path.isfile(m):
                return m
    except OSError:
        pass
    for nom in sorted(os.listdir(dossier)) if os.path.isdir(dossier) else []:
        if nom.endswith(".gguf") and not re.search(r"-0000[2-9]-of-", nom):
            return os.path.join(dossier, nom)
    return None


def extraire_fichiers(texte):
    fichiers = {}
    for bloc in re.findall(r"```[ \t]*(?:java)?[ \t]*\n(.*?)```", texte, re.DOTALL):
        m = re.search(r"public\s+(?:final\s+|abstract\s+|sealed\s+)*(?:class|interface|record|enum)\s+(\w+)", bloc) or \
            re.search(r"^(?:final\s+|abstract\s+)*(?:class|interface|record|enum)\s+(\w+)", bloc, re.MULTILINE)
        if not m:
            continue
        paquet = re.search(r"^\s*package\s+([\w.]+)\s*;", bloc, re.MULTILINE)
        chemin = "src/" + (paquet.group(1).replace(".", "/") + "/" if paquet else "") + m.group(1) + ".java"
        fichiers[chemin] = bloc.rstrip() + "\n"
    return fichiers


def proposer_fichiers(fichiers, classe=None):
    """Montre les différences puis demande confirmation pour chaque fichier (copie de secours automatique)."""
    for chemin, code in fichiers.items():
        try:
            actuel = projets.lire_fichier(etat["projet"], chemin)
        except projets.ErreurProjet:
            actuel = None
        titre("Fichier proposé : %s %s" % (chemin, "(nouveau)" if actuel is None else "(remplace l'existant)"))
        if actuel == code:
            print("Identique au fichier actuel.")
            continue
        diff = difflib.unified_diff((actuel or "").splitlines(), code.splitlines(), "actuel", "proposé", lineterm="")
        texte = "\n".join(diff)
        if sys.stdout.isatty():
            texte = "\n".join((VERT + l + FIN) if l.startswith("+") else (ROUGE + l + FIN) if l.startswith("-") else l
                              for l in texte.splitlines())
        afficher_long(texte)
        if oui("Appliquer %s ?" % chemin):
            projets.ecrire_fichier(etat["projet"], chemin, code)
            print(VERT + "Appliqué." + FIN)
            if re.search(r"\bvoid\s+main\s*\(", code):
                etat["classe"] = chemin[4:-5].replace("/", ".")
    if classe:
        etat["classe"] = classe


def menu_ia():
    if not exiger_projet():
        return
    moteur, modele = chemin_moteur(), chemin_modele()
    if not moteur or not modele:
        print(ROUGE + "IA non installée (moteur ou modèle absent). Utilisez le menu « Sans IA »." + FIN)
        return
    titre("Assistant IA (local, sans aucune connexion)")
    mode = choisir("Que voulez-vous faire ?", [
        ("generer", "Générer un programme à partir d'une consigne"),
        ("completer", "Compléter / modifier un fichier"),
        ("expliquer", "Expliquer un fichier"),
        ("corriger", "Corriger à partir des dernières erreurs"),
        ("tester", "Écrire des tests pour un fichier"),
        ("question", "Question libre sur Java")])
    if not mode:
        return
    fichier = ""
    sources = [f["chemin"] for f in projets.lister_fichiers(etat["projet"])
               if f["categorie"] in ("source", "decompile")]
    if mode in ("completer", "expliquer", "tester", "corriger") and sources:
        fichier = choisir("Fichier concerné", [(s, s) for s in sources]) or ""
    consigne = lire_multiligne("Consigne en français")
    erreurs_txt = derniere_sortie["texte"] if mode == "corriger" else ""
    if mode == "corriger" and not erreurs_txt:
        print("Aucune erreur récente : compilez ou exécutez d'abord.")
        return
    messages, resume = ia.construire_messages(etat["projet"], mode, consigne, fichier, [], erreurs_txt)
    print(GRIS + "Contexte envoyé : " + (" · ".join(resume) or "consigne seule") + FIN)
    conf = config.charger()
    dossier_tmp = tempfile.mkdtemp()
    with open(os.path.join(dossier_tmp, "systeme.txt"), "w", encoding="utf-8") as f:
        f.write(messages[0]["content"])
    with open(os.path.join(dossier_tmp, "demande.txt"), "w", encoding="utf-8") as f:
        f.write(messages[1]["content"])
    coeurs = os.cpu_count() or 4
    try:
        sortie = subprocess.run(["lscpu", "-p=Core,Socket"], capture_output=True, text=True).stdout
        coeurs = len({l for l in sortie.splitlines() if not l.startswith("#")}) or coeurs
    except OSError:
        pass
    cmd = [moteur, "-m", modele, "-sysf", os.path.join(dossier_tmp, "systeme.txt"),
           "-f", os.path.join(dossier_tmp, "demande.txt"), "-cnv", "-st", "--no-display-prompt", "--simple-io",
           "-n", str(conf["ia_max_tokens"]), "--temp", str(conf["ia_temperature"]),
           "-c", str(conf["ia_contexte_tokens"]), "-t", str(coeurs)]
    journal = open(os.path.join(config.DOSSIER_MODELES, "llama-completion.log"), "w")
    print(GRIS + "Chargement du modèle puis réponse (Ctrl+C pour interrompre)..." + FIN)
    debut = time.time()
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
        p.send_signal(signal.SIGKILL)
        p.wait()
        print("\n[Génération interrompue]")
    journal.close()
    shutil.rmtree(dossier_tmp, ignore_errors=True)
    texte = b"".join(morceaux).decode("utf-8", "replace")
    print(GRIS + "\n[%.0f s]" % (time.time() - debut) + FIN)
    projets.ajouter_consigne(etat["projet"], mode, consigne, texte)
    fichiers = extraire_fichiers(texte)
    if fichiers:
        print("Le code de l'IA peut contenir des erreurs : vérifiez, compilez, exécutez.")
        proposer_fichiers(fichiers)
    else:
        print("(Aucun fichier Java complet dans la réponse ; elle est enregistrée dans l'historique du projet.)")


# ---------------------------------------------------------------- sans IA ----

def menu_sans_ia():
    titre("Sans IA : formulaires")
    print("Ces formulaires adaptent des modèles prévus à l'avance ; ils ne comprennent pas une consigne libre.")
    form = choisir("Formulaire", [(f["id"], "%s — %s" % (f["titre"], f["description"])) for f in generateurs.lister()])
    if not form:
        return
    definition = next(f for f in generateurs.lister() if f["id"] == form)
    valeurs = {}
    for c in definition["champs"]:
        if c.get("type") == "case":
            valeurs[c["nom"]] = oui(c["libelle"], "o" if c.get("defaut") else "n")
        elif c.get("type") == "choix":
            print(c["libelle"] + " :")
            valeurs[c["nom"]] = choisir("Choix", [(v, l) for v, l in c["options"]]) or c["defaut"]
        elif c.get("type") == "zone":
            print("%s — valeur proposée :\n%s" % (c["libelle"], GRIS + c.get("defaut", "") + FIN))
            valeurs[c["nom"]] = c.get("defaut", "") if oui("Garder cette valeur ?") else lire_multiligne(c["libelle"])
        else:
            valeurs[c["nom"]] = demander(c["libelle"], c.get("defaut", ""))
    try:
        r = generateurs.generer(form, valeurs)
    except generateurs.ErreurFormulaire as e:
        print(ROUGE + str(e) + FIN)
        return
    print(VERT + r["explication"] + FIN)
    if not etat["projet"]:
        nom = demander("Nom du nouveau projet pour ces fichiers", form)
        try:
            projets.creer_projet(nom)
        except projets.ErreurProjet as e:
            print(ROUGE + str(e) + FIN)
            return
        etat["projet"] = nom
    proposer_fichiers(r["fichiers"], r["classe"])
    if r.get("entree"):
        print("Entrée d'exemple à taper à l'exécution :\n" + r["entree"])


# --------------------------------------------------------- documentation ----

def menu_doc():
    titre("Documentation")
    q = demander("Recherche (ex. comparator plusieurs critères) — Entrée = liste des fiches")
    if q:
        res = recherche.chercher(q, limite=12)
        if not res:
            print("Aucun résultat.")
            return
        choix = choisir("Résultat", [((r["type"], r["id"]), "%s %s%s" % (
            "[exemple]" if r["type"] == "exemple" else "[fiche]  ", r["titre"],
            " › " + r["section"] if r["type"] == "fiche" and r["section"] else "")) for r in res])
    else:
        choix = choisir("Fiche", [(("fiche", f["id"]), f["titre"]) for f in recherche.lister_fiches()])
    if not choix:
        return
    genre, ident = choix
    if genre == "fiche":
        texte = next(f["texte"] for f in recherche.lister_fiches() if f["id"] == ident)
    else:
        texte = "\n\n".join("===== %s =====\n%s" % (c, v) for c, v in recherche.fichiers_exemple(ident).items())
        texte += "\n\n(Pour l'utiliser : menu 1, « Nouveau projet à partir d'un exemple ».)"
    afficher_long(texte)


# ----------------------------------------------------------- bibliothèques ----

def menu_bibliotheques():
    if not exiger_projet():
        return
    titre("Bibliothèques (.class / .jar) — analyse sans exécuter les classes")
    inv = javaoutils.inventaire(etat["projet"])
    if not inv["classes"]:
        print("Aucune. Utilisez le menu « Importer ».")
        return
    for c in inv["classes"]:
        alerte = (ROUGE + " INCOMPATIBLE avec JDK %s" % inv["jdk"] + FIN) if c.get("incompatible") else ""
        print("  %-45s Java %-3s %s%s" % (c.get("nom"), c.get("java", "?"), c.get("origine", ""), alerte))
    if inv["dependances_absentes"]:
        print(ROUGE + "Dépendances absentes : " + ", ".join(inv["dependances_absentes"]) + FIN)
    noms = [c["nom"] for c in inv["classes"] if "nom_interne" in c]
    classe = choisir("Classe", [(n, n) for n in noms])
    if not classe:
        return
    action = choisir("Action", [("javap", "Signatures (javap)"), ("prive", "Tout, y compris private"),
                                ("appel", "Exemple d'appel"), ("cfr", "Décompiler (CFR)")])
    if action in ("javap", "prive"):
        afficher_long(javaoutils.javap(etat["projet"], classe, action == "prive"))
    elif action == "appel":
        r = javaoutils.exemple_appel(etat["projet"], classe)
        proposer_fichiers({r["fichier"]: r["code"]})
    elif action == "cfr":
        cible = classe
        origine = next(c["origine"] for c in inv["classes"] if c.get("nom") == classe)
        if origine.endswith(".jar"):
            cible = origine
        try:
            r = javaoutils.decompiler(etat["projet"], cible)
        except projets.ErreurProjet as e:
            print(ROUGE + str(e) + FIN)
            return
        print("Code reconstruit (commentaires et noms locaux d'origine perdus) :", ", ".join(r["fichiers"]) or r["sortie"])


def menu_importer():
    if not exiger_projet():
        return
    titre("Importer")
    chemin = os.path.expanduser(demander("Chemin d'un fichier ou d'un dossier (.java, .class, .jar, .zip...)"))
    if not chemin or not os.path.exists(chemin):
        print("Introuvable.")
        return
    a_lire = []
    if os.path.isdir(chemin):
        for d, _s, noms in os.walk(chemin):
            a_lire += [os.path.join(d, n) for n in noms]
    else:
        a_lire = [chemin]
    fichiers = []
    for f in a_lire:
        with open(f, "rb") as h:
            fichiers.append({"nom": os.path.relpath(f, os.path.dirname(chemin)),
                             "base64": base64.b64encode(h.read()).decode()})
    for ligne in projets.importer(etat["projet"], fichiers):
        print("  %s → %s" % (ligne["fichier"], ligne.get("destination") or ROUGE + ligne.get("erreur", "") + FIN))


# ----------------------------------------------------------------- menu ----

def principal():
    os.makedirs(config.DOSSIER_PROJETS, exist_ok=True)
    recherche.reconstruire()
    print(GRAS + "Atelier Java — mode terminal (aucune connexion réseau utilisée)" + FIN)
    if not javaoutils.outil("javac"):
        print(ROUGE + "javac introuvable : compilation impossible." + FIN)
    ia_ok = bool(chemin_moteur() and chemin_modele())
    actions = [
        ("1", "Choisir ou créer un projet", menu_projet),
        ("2", "Fichiers : ouvrir, modifier, créer", menu_fichiers),
        ("3", "Compiler", compiler),
        ("4", "Exécuter", executer),
        ("5", "Assistant IA" + ("" if ia_ok else " (non installé)"), menu_ia),
        ("6", "Sans IA : formulaires", menu_sans_ia),
        ("7", "Documentation et exemples", menu_doc),
        ("8", "Bibliothèques .class / .jar", menu_bibliotheques),
        ("9", "Importer des fichiers", menu_importer),
    ]
    while True:
        titre("Menu — projet : %s" % (etat["projet"] or "aucun"))
        for cle, libelle, _f in actions:
            print("  %s. %s" % (cle, libelle))
        print("  0. Quitter")
        choix = demander("Choix")
        if choix == "0":
            return
        for cle, _l, fonction in actions:
            if choix == cle:
                try:
                    fonction()
                except KeyboardInterrupt:
                    print("\n(annulé)")
                except (projets.ErreurProjet, generateurs.ErreurFormulaire) as e:
                    print(ROUGE + str(e) + FIN)


if __name__ == "__main__":
    try:
        principal()
    except KeyboardInterrupt:
        print()
