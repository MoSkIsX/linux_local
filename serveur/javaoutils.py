"""Compilation (javac), exécution (java), signatures (javap) et décompilation (CFR)."""
import codecs
import os
import re
import shlex
import shutil
import signal
import subprocess
import threading
import time
import uuid
import zipfile

import classfile
import config
import projets

# Variables d'environnement JVM qui pourraient polluer les sorties
_VARIABLES_JVM = ("JAVA_TOOL_OPTIONS", "_JAVA_OPTIONS", "JDK_JAVA_OPTIONS")


def environnement():
    env = dict(os.environ)
    for v in _VARIABLES_JVM:
        env.pop(v, None)
    env["LC_ALL"] = env.get("LC_ALL") or "C.UTF-8"
    return env


def outil(nom):
    """Chemin de java/javac/javap (JDK configuré ou PATH), ou None."""
    jdk = config.charger().get("jdk") or ""
    if jdk:
        candidat = os.path.join(jdk, "bin", nom)
        if os.access(candidat, os.X_OK):
            return candidat
    return shutil.which(nom)


def version_outil(nom):
    chemin = outil(nom)
    if not chemin:
        return None
    try:
        p = subprocess.run([chemin, "-version"], capture_output=True, text=True, timeout=20, env=environnement())
        texte = (p.stderr + p.stdout).strip().splitlines()
        return texte[0] if texte else "?"
    except (OSError, subprocess.SubprocessError):
        return None


def version_majeure_jdk():
    """Numéro de version (17, 21...) du java installé, ou 0."""
    v = version_outil("javac") or ""
    m = re.search(r"(\d+)(?:\.(\d+))?", v.replace("javac", ""))
    if not m:
        return 0
    n = int(m.group(1))
    return int(m.group(2)) if n == 1 and m.group(2) else n


# --- Classpath et sources ---------------------------------------------

def classpath(projet, avec_build=True):
    base = projets.dossier_projet(projet)
    elements = []
    if avec_build:
        elements.append(os.path.join(base, "build"))
    classes = os.path.join(base, "lib", "classes")
    if os.path.isdir(classes):
        elements.append(classes)
    lib = os.path.join(base, "lib")
    if os.path.isdir(lib):
        for nom in sorted(os.listdir(lib)):
            if nom.endswith(".jar"):
                elements.append(os.path.join(lib, nom))
    return elements


def sources(projet):
    base = os.path.join(projets.dossier_projet(projet), "src")
    resultat = []
    for dossier, _sous, noms in os.walk(base):
        for nom in noms:
            if nom.endswith(".java"):
                resultat.append(os.path.join(dossier, nom))
    return sorted(resultat)


# main classique, ou main « d'instance » de Java 25 (void main() sans static ni paramètre)
_MAIN = re.compile(r"\bvoid\s+main\s*\(\s*(\)|(final\s+)?String\s*(\[\s*\]\s*\w+|\.\.\.\s*\w+|\w+\s*\[\s*\]))")
_PACKAGE = re.compile(r"^\s*package\s+([\w.]+)\s*;", re.MULTILINE)


def classes_principales(projet):
    """Classes contenant une méthode main (détection simple dans les sources)."""
    resultat = []
    base = os.path.join(projets.dossier_projet(projet), "src")
    for chemin in sources(projet):
        try:
            with open(chemin, encoding="utf-8", errors="replace") as f:
                texte = f.read()
        except OSError:
            continue
        if not _MAIN.search(texte):
            continue
        m = _PACKAGE.search(texte)
        nom = os.path.splitext(os.path.basename(chemin))[0]
        resultat.append((m.group(1) + "." if m else "") + nom)
    return sorted(resultat, key=lambda n: (n.startswith("Test") or ".Test" in n, n))


# --- Compilation -------------------------------------------------------

_LIGNE_ERREUR = re.compile(r"^(.+?\.java):(\d+): (error|warning|erreur|avertissement): (.*)$")


def compiler(projet):
    javac = outil("javac")
    if not javac:
        return {"ok": False, "sortie": "javac est introuvable. Installez le JDK (voir scripts/installer.sh).",
                "erreurs": [], "commande": ""}
    base = projets.dossier_projet(projet)
    fichiers = sources(projet)
    if not fichiers:
        return {"ok": False, "sortie": "Aucun fichier .java dans src/.", "erreurs": [], "commande": ""}
    build = os.path.join(base, "build")
    shutil.rmtree(build, ignore_errors=True)
    os.makedirs(build)
    conf = config.charger()
    cmd = [javac, "-encoding", "UTF-8", "-d", build, "-sourcepath", os.path.join(base, "src"),
           "-Xmaxerrs", "50", "-Xlint:unchecked"]
    cp = classpath(projet, avec_build=False)
    if cp:
        cmd += ["-cp", os.pathsep.join(cp)]
    if conf.get("release_javac"):
        cmd += ["--release", str(conf["release_javac"])]
    cmd += [os.path.relpath(f, base) for f in fichiers]
    debut = time.time()
    try:
        p = subprocess.run(cmd, cwd=base, capture_output=True, text=True, errors="replace",
                           timeout=conf["delai_compilation_s"], env=environnement())
    except subprocess.TimeoutExpired:
        return {"ok": False, "sortie": "Compilation trop longue : arrêtée.", "erreurs": [], "commande": ""}
    sortie = (p.stdout + p.stderr).replace(base + os.sep, "")
    erreurs = []
    lignes = sortie.splitlines()
    for i, ligne in enumerate(lignes):
        m = _LIGNE_ERREUR.match(ligne)
        if m:
            erreurs.append({
                "fichier": m.group(1).replace(os.sep, "/"),
                "ligne": int(m.group(2)),
                "type": "avertissement" if m.group(3) in ("warning", "avertissement") else "erreur",
                "message": m.group(4),
                "extrait": "\n".join(lignes[i + 1:i + 3]),
            })
    commande = " ".join(shlex.quote(c if not c.startswith(base) else os.path.relpath(c, base)) for c in cmd)
    return {"ok": p.returncode == 0, "sortie": sortie.strip(), "erreurs": erreurs,
            "duree": round(time.time() - debut, 2), "commande": commande}


# --- Exécution ---------------------------------------------------------

class Execution:
    def __init__(self, projet, classe):
        self.id = uuid.uuid4().hex[:12]
        self.projet = projet
        self.classe = classe
        self.morceaux = []        # liste de [flux, texte]
        self.taille = 0
        self.statut = "en_cours"  # en_cours, termine, arrete, delai, sortie_trop_longue, erreur
        self.code = None
        self.debut = time.time()
        self.fin = None
        self.verrou = threading.Lock()
        self.processus = None
        self.limite = config.charger()["sortie_max_caracteres"]

    def ajouter(self, flux, texte):
        if not texte:
            return
        with self.verrou:
            if self.taille >= self.limite:
                return
            reste = self.limite - self.taille
            if len(texte) > reste:
                texte = texte[:reste]
                self.statut = "sortie_trop_longue"
            self.taille += len(texte)
            if self.morceaux and self.morceaux[-1][0] == flux:
                self.morceaux[-1][1] += texte
            else:
                self.morceaux.append([flux, texte])
        if self.statut == "sortie_trop_longue":
            self.tuer()

    def tuer(self):
        p = self.processus
        if p and p.poll() is None:
            try:
                os.killpg(p.pid, signal.SIGKILL)
            except (ProcessLookupError, PermissionError):
                try:
                    p.kill()
                except OSError:
                    pass

    def etat(self, depuis=0):
        with self.verrou:
            # morceaux renvoyés à partir de l'indice de caractère « depuis »
            resultat, position = [], 0
            for flux, texte in self.morceaux:
                fin = position + len(texte)
                if fin > depuis:
                    resultat.append([flux, texte[max(0, depuis - position):]])
                position = fin
            return {"id": self.id, "statut": self.statut, "code": self.code, "morceaux": resultat,
                    "position": position, "classe": self.classe,
                    "duree": round((self.fin or time.time()) - self.debut, 2)}


_executions = {}
_verrou_exec = threading.Lock()


def _lecteur(execution, flux_sys, nom):
    decodeur = codecs.getincrementaldecoder("utf-8")(errors="replace")
    while True:
        bloc = os.read(flux_sys.fileno(), 4096)
        if not bloc:
            break
        execution.ajouter(nom, decodeur.decode(bloc))
    execution.ajouter(nom, decodeur.decode(b"", final=True))


def executer(projet, classe, args="", entree="", interactif=False):
    java = outil("java")
    if not java:
        raise projets.ErreurProjet("java est introuvable. Installez le JDK.")
    if not re.match(r"^[\w.$]+$", classe or ""):
        raise projets.ErreurProjet("Choisissez la classe à exécuter (celle qui contient main).")
    base = projets.dossier_projet(projet)
    if not os.path.isdir(os.path.join(base, "build")):
        raise projets.ErreurProjet("Compilez d'abord le projet.")
    conf = config.charger()
    try:
        liste_args = shlex.split(args or "")
    except ValueError as e:
        raise projets.ErreurProjet("Arguments mal formés (guillemets ?) : " + str(e))
    cmd = [java, "-Xmx%dm" % conf["memoire_java_mo"], "-Xss%dk" % conf["pile_java_ko"],
           "-XX:+UseSerialGC", "-Dfile.encoding=UTF-8", "-Dstdout.encoding=UTF-8", "-Dstderr.encoding=UTF-8",
           "-cp", os.pathsep.join(classpath(projet)), classe] + liste_args
    ex = Execution(projet, classe)
    ex.ajouter("info", "$ java " + classe + (" " + " ".join(liste_args) if liste_args else "") + "\n")
    ex.processus = subprocess.Popen(cmd, cwd=base, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                                    stderr=subprocess.PIPE, env=environnement(), start_new_session=True)
    with _verrou_exec:
        _executions[ex.id] = ex
        if len(_executions) > 30:
            for ancien in sorted(_executions.values(), key=lambda e: e.debut)[:-30]:
                if ancien.statut != "en_cours":
                    _executions.pop(ancien.id, None)
    lecteurs = [threading.Thread(target=_lecteur, args=(ex, ex.processus.stdout, "sortie"), daemon=True),
                threading.Thread(target=_lecteur, args=(ex, ex.processus.stderr, "erreur"), daemon=True)]
    for t in lecteurs:
        t.start()

    def ecrire_entree():
        try:
            if entree:
                texte = entree if entree.endswith("\n") else entree + "\n"
                ex.processus.stdin.write(texte.encode("utf-8"))
                ex.processus.stdin.flush()
            if not interactif:
                ex.processus.stdin.close()
        except (BrokenPipeError, OSError, ValueError):
            pass

    threading.Thread(target=ecrire_entree, daemon=True).start()

    def surveiller():
        delai = conf["delai_execution_s"]
        try:
            ex.processus.wait(timeout=delai)
        except subprocess.TimeoutExpired:
            if ex.statut == "en_cours":
                ex.statut = "delai"
            ex.tuer()
            ex.processus.wait()
        for t in lecteurs:
            t.join(timeout=2)
        ex.code = ex.processus.returncode
        ex.fin = time.time()
        if ex.statut == "en_cours":
            ex.statut = "termine"
        messages = {
            "delai": "\n[Arrêt automatique : délai de %d s dépassé. Boucle infinie ? Lecture clavier en attente ?]\n" % delai,
            "arrete": "\n[Programme arrêté à votre demande]\n",
            "sortie_trop_longue": "\n[Arrêt : sortie trop longue (limite %d caractères)]\n" % ex.limite,
        }
        ex.limite += 1000  # place pour le message final
        ex.ajouter("info", messages.get(ex.statut, "\n[Fin du programme, code de sortie %s, %.2f s]\n"
                                         % (ex.code, ex.fin - ex.debut)))

    threading.Thread(target=surveiller, daemon=True).start()
    return ex.id


def etat_execution(ident, depuis=0):
    ex = _executions.get(ident)
    if not ex:
        raise projets.ErreurProjet("Exécution inconnue.")
    return ex.etat(depuis)


def envoyer_entree(ident, texte, fermer=False):
    ex = _executions.get(ident)
    if not ex or ex.statut != "en_cours":
        raise projets.ErreurProjet("Le programme n'est plus en cours.")
    try:
        if texte:
            ex.processus.stdin.write(texte.encode("utf-8"))
            ex.processus.stdin.flush()
            ex.ajouter("entree", texte)
        if fermer:
            ex.processus.stdin.close()
    except (BrokenPipeError, OSError, ValueError):
        raise projets.ErreurProjet("Le programme ne lit plus son entrée.")


def arreter(ident):
    ex = _executions.get(ident)
    if not ex:
        raise projets.ErreurProjet("Exécution inconnue.")
    if ex.statut == "en_cours":
        ex.statut = "arrete"
        ex.tuer()


# --- Bibliothèques : .class et .jar ------------------------------------

def _infos_lib(projet):
    """Inventaire des classes importées (sans les exécuter)."""
    base = projets.dossier_projet(projet)
    classes = []
    dossier_classes = os.path.join(base, "lib", "classes")
    if os.path.isdir(dossier_classes):
        for dossier, _s, noms in os.walk(dossier_classes):
            for nom in sorted(noms):
                if not nom.endswith(".class"):
                    continue
                chemin = os.path.join(dossier, nom)
                try:
                    with open(chemin, "rb") as f:
                        info = classfile.lire(f.read())
                except (OSError, classfile.ErreurClasse) as e:
                    classes.append({"nom": nom, "erreur": str(e), "origine": "lib/classes"})
                    continue
                attendu = os.path.relpath(chemin, dossier_classes)[:-6].replace(os.sep, "/")
                if attendu != info["nom_interne"]:
                    info["erreur"] = "Emplacement incorrect : devrait être lib/classes/%s.class" % info["nom_interne"]
                info["origine"] = "lib/classes"
                classes.append(info)
    lib = os.path.join(base, "lib")
    if os.path.isdir(lib):
        for jar in sorted(os.listdir(lib)):
            if not jar.endswith(".jar"):
                continue
            try:
                with zipfile.ZipFile(os.path.join(lib, jar)) as z:
                    for entree in z.namelist():
                        if not entree.endswith(".class") or entree.startswith("META-INF/"):
                            continue
                        if entree.endswith("module-info.class"):
                            continue
                        try:
                            info = classfile.lire(z.read(entree))
                        except classfile.ErreurClasse as e:
                            classes.append({"nom": entree, "erreur": str(e), "origine": "lib/" + jar})
                            continue
                        info["origine"] = "lib/" + jar
                        classes.append(info)
            except (OSError, zipfile.BadZipFile) as e:
                classes.append({"nom": jar, "erreur": "jar illisible : " + str(e), "origine": "lib/" + jar})
    return classes


def _classes_sources(projet):
    noms = set()
    base = os.path.join(projets.dossier_projet(projet), "src")
    for chemin in sources(projet):
        noms.add(os.path.relpath(chemin, base)[:-5].replace(os.sep, "/"))
    return noms


def inventaire(projet):
    classes = _infos_lib(projet)
    connues = {c["nom_interne"] for c in classes if "nom_interne" in c} | _classes_sources(projet)
    jdk = version_majeure_jdk()
    manquantes = set()
    for c in classes:
        if "references" not in c:
            continue
        absentes = []
        for ref in c["references"]:
            racine = ref.split("$")[0]
            if classfile.est_classe_jdk(ref) or ref in connues or racine in connues:
                continue
            absentes.append(ref.replace("/", "."))
        c["dependances_absentes"] = absentes
        manquantes.update(absentes)
        c["incompatible"] = bool(jdk and c["java"] > jdk)
        del c["references"]
    return {"classes": classes, "jdk": jdk, "dependances_absentes": sorted(manquantes)}


def javap(projet, classe, prive=False):
    """Signatures d'une classe importée (javap ne l'exécute pas)."""
    exe = outil("javap")
    if not exe:
        raise projets.ErreurProjet("javap introuvable (il fait partie du JDK).")
    if not re.match(r"^[\w.$]+$", classe or ""):
        raise projets.ErreurProjet("Nom de classe invalide.")
    cmd = [exe, "-p" if prive else "-protected", "-cp", os.pathsep.join(classpath(projet)), classe]
    p = subprocess.run(cmd, capture_output=True, text=True, errors="replace", timeout=60, env=environnement())
    return (p.stdout + p.stderr).strip()


_JAVAP_METHODE = re.compile(r"^\s*(public|protected)\s+(.*?)\s*;\s*$")


def exemple_appel(projet, classe):
    """Programme d'exemple construit uniquement à partir des signatures observées par javap."""
    texte = javap(projet, classe)
    lignes = texte.splitlines()
    entete = next((l for l in lignes if re.search(r"\b(class|interface|enum|record)\b", l)), "")
    nom_complet = classe
    simple = classe.split(".")[-1].split("$")[-1]
    constructeurs, statiques, instances = [], [], []
    for l in lignes[1:]:
        m = _JAVAP_METHODE.match(l)
        if not m or "(" not in m.group(2):
            continue
        sig = m.group(2)
        sans_throws = sig.split(" throws ")[0]
        avant, params = sans_throws.split("(", 1)
        params = params.rsplit(")", 1)[0].strip()
        mots = avant.split()
        nom = mots[-1]
        nom_simple = nom.split(".")[-1]
        if nom == nom_complet or nom_simple == simple:
            constructeurs.append((params, sig))
        elif "static" in mots:
            statiques.append((nom, mots[-2] if len(mots) >= 2 else "void", params, sig))
        else:
            instances.append((nom, mots[-2] if len(mots) >= 2 else "void", params, sig))

    a_objet = [False]   # vrai une fois la variable « objet » créée

    def valeur(type_java):
        """Valeur d'exemple pour un paramètre, ou None si on ne sait pas en fabriquer une."""
        t = type_java.strip()
        brut = t.split("<")[0]
        base = {"int": "1", "long": "1L", "double": "1.5", "float": "1.5f", "boolean": "true",
                "char": "'a'", "byte": "(byte) 1", "short": "(short) 1", "java.lang.String": "\"texte\"",
                "java.lang.Integer": "1", "java.lang.Double": "1.5", "java.lang.Long": "1L", "java.lang.Boolean": "true",
                "int[]": "new int[] {3, 1, 2}", "double[]": "new double[] {1.5, 2.5}", "long[]": "new long[] {1L, 2L}",
                "java.lang.String[]": "new String[] {\"a\", \"b\"}", "char[]": "new char[] {'a', 'b'}",
                "java.util.List": "new java.util.ArrayList<>()", "java.util.ArrayList": "new java.util.ArrayList<>()",
                "java.util.Collection": "new java.util.ArrayList<>()", "java.util.Set": "new java.util.HashSet<>()",
                "java.util.Map": "new java.util.HashMap<>()", "java.lang.Object": "\"objet\""}
        if t in base:
            return base[t]
        if brut in base:
            return base[brut]
        if t in (nom_complet, simple) and a_objet[0]:
            return "objet"
        return None

    def arguments(params):
        """Renvoie (texte des arguments, liste des types qu'on n'a pas su fabriquer)."""
        if not params:
            return "", []
        morceaux, profondeur, courant = [], 0, ""
        for ch in params:
            if ch == "<":
                profondeur += 1
            elif ch == ">":
                profondeur -= 1
            if ch == "," and profondeur == 0:
                morceaux.append(courant)
                courant = ""
            else:
                courant += ch
        morceaux.append(courant)
        textes, manquants = [], []
        for p in morceaux:
            p = p.strip()
            p = p[:-3] + "[]" if p.endswith("...") else p
            v = valeur(p)
            if v is None:
                manquants.append(p)
                v = "null"
            textes.append(v)
        return ", ".join(textes), manquants

    def ligne_appel(appel, retour, manquants, indentation="        "):
        instruction = ("System.out.println(%s);" % appel) if retour != "void" else "%s;" % appel
        if manquants:
            return [indentation + "// À compléter : fournir un objet de type " + ", ".join(manquants),
                    indentation + "// " + instruction]
        return [indentation + instruction]

    import_ligne = "import %s;\n\n" % nom_complet.replace("$", ".") if "." in nom_complet else ""
    corps = ["        // Signatures relevées par javap (valeurs d'exemple à remplacer) :", "        // " + entete.strip()]
    est_interface = " interface " in " " + entete + " "
    if constructeurs and not est_interface and "abstract" not in entete:
        # constructeur le plus simple à appeler : celui dont on sait fabriquer tous les arguments
        params, sig = min(constructeurs, key=lambda c: (len(arguments(c[0])[1]), len(c[0])))
        texte_args, manquants = arguments(params)
        corps.append("        // " + sig)
        if manquants:
            corps += ["        // À compléter : fournir un objet de type " + ", ".join(manquants),
                      "        %s objet = new %s(%s);" % (simple, simple, texte_args)]
        else:
            corps.append("        %s objet = new %s(%s);" % (simple, simple, texte_args))
        a_objet[0] = True
        corps.append('        System.out.println("Objet créé : " + objet);')
    for nom, retour, params, sig in statiques:
        corps.append("        // " + sig)
        texte_args, manquants = arguments(params)
        corps += ligne_appel("%s.%s(%s)" % (simple, nom, texte_args), retour, manquants)
    if a_objet[0]:
        for nom, retour, p2, sig2 in instances:
            if nom in ("equals", "hashCode", "toString", "wait", "notify", "notifyAll", "getClass"):
                continue
            corps.append("        // " + sig2)
            texte_args, manquants = arguments(p2)
            corps += ligne_appel("objet.%s(%s)" % (nom, texte_args), retour, manquants)
    elif instances:
        corps.append("        // Pas de constructeur public utilisable directement : méthodes d'instance disponibles :")
        for _n, _r, _p, sig2 in instances:
            corps.append("        //   " + sig2)
    code = ("%spublic class Exemple%s {\n    public static void main(String[] args) {\n%s\n    }\n}\n"
            % (import_ligne, simple, "\n".join(corps)))
    return {"fichier": "src/Exemple%s.java" % simple, "code": code, "javap": texte}


# --- Décompilation -----------------------------------------------------

def decompiler(projet, cible):
    """Décompile un .class (nom complet) ou un .jar de lib/ avec CFR, vers decompile/.

    CFR lit le bytecode : il n'exécute pas les classes. Les fichiers d'origine restent intacts.
    """
    java = outil("java")
    if not java:
        raise projets.ErreurProjet("java introuvable.")
    if not os.path.isfile(config.CFR_JAR):
        raise projets.ErreurProjet("CFR absent (outils/cfr.jar). Lancez scripts/installer.sh avant la coupure.")
    base = projets.dossier_projet(projet)
    sortie = os.path.join(base, "decompile")
    os.makedirs(sortie, exist_ok=True)
    cp = os.pathsep.join(classpath(projet, avec_build=False))
    if cible.endswith(".jar"):
        entree = projets.chemin_sur(projet, cible)
        if not os.path.isfile(entree):
            raise projets.ErreurProjet("jar introuvable : " + cible)
    else:
        if not re.match(r"^[\w.$]+$", cible):
            raise projets.ErreurProjet("Nom de classe invalide.")
        entree = os.path.join(base, "lib", "classes", cible.replace(".", os.sep) + ".class")
        if not os.path.isfile(entree):
            raise projets.ErreurProjet("Seules les classes de lib/classes se décompilent une par une ; "
                                       "pour un .jar, décompilez le .jar entier.")
    cmd = [java, "-Xmx512m", "-jar", config.CFR_JAR, entree, "--outputdir", sortie,
           "--extraclasspath", cp, "--silent", "true", "--comments", "false"]
    p = subprocess.run(cmd, capture_output=True, text=True, errors="replace", timeout=300, env=environnement())
    produits = []
    for dossier, _s, noms in os.walk(sortie):
        for nom in noms:
            if nom.endswith(".java"):
                produits.append(os.path.relpath(os.path.join(dossier, nom), base).replace(os.sep, "/"))
    return {"ok": p.returncode == 0, "sortie": (p.stdout + p.stderr).strip()[-4000:], "fichiers": sorted(produits)}
