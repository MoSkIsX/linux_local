#!/usr/bin/env python3
"""Scénarios d'acceptation joués automatiquement contre le serveur de l'atelier.

- serveur lancé dans un dossier de projets temporaire ;
- IA remplacée par tests/faux_llama.py (réponse prévue) sauf si --vraie-ia est passé :
  dans ce cas, l'IA réellement lancée sur 127.0.0.1:8081 est utilisée (scripts/lancer.sh).
Usage : python3 tests/test_api.py [--vraie-ia]
"""
import base64
import http.client
import json
import os
import shutil
import socket
import subprocess
import sys
import tempfile
import time
import urllib.parse
import urllib.request

RACINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(RACINE, "tests"))
VRAIE_IA = "--vraie-ia" in sys.argv
JETON_TEST = "jeton-de-test-0123456789abcdef"
resultats = []


def note(ok, message, detail=""):
    resultats.append(bool(ok))
    print(("OK     " if ok else "ÉCHEC  ") + message + ("" if ok or not detail else "\n        " + str(detail)[:1500]),
          flush=True)


def port_libre():
    s = socket.socket()
    s.bind(("127.0.0.1", 0))
    p = s.getsockname()[1]
    s.close()
    return p


class Client:
    def __init__(self, port):
        self.base = "http://127.0.0.1:%d" % port

    def get(self, chemin, brut=False):
        req = urllib.request.Request(self.base + chemin, headers={"X-Atelier-Jeton": JETON_TEST})
        with urllib.request.urlopen(req, timeout=120) as r:
            donnees = r.read()
            return donnees if brut else json.loads(donnees)

    def post(self, chemin, objet, entetes=None):
        req = urllib.request.Request(self.base + chemin, data=json.dumps(objet).encode(), method="POST",
                                     headers=dict({"Content-Type": "application/json", "X-Atelier": "1",
                                                   "X-Atelier-Jeton": JETON_TEST}, **(entetes or {})))
        try:
            with urllib.request.urlopen(req, timeout=300) as r:
                return json.loads(r.read())
        except urllib.error.HTTPError as e:
            return json.loads(e.read())

    def attendre_execution(self, ident, maxi=60):
        fin = time.time() + maxi
        while time.time() < fin:
            e = self.get("/api/execution?id=" + ident)
            if e["statut"] != "en_cours":
                return e, "".join(t for _f, t in e["morceaux"])
            time.sleep(0.2)
        return e, "".join(t for _f, t in e["morceaux"])

    def compiler_executer(self, projet, classe, entree="", args=""):
        c = self.post("/api/compiler", {"projet": projet})
        if not c.get("ok"):
            return c, None, ""
        r = self.post("/api/executer", {"projet": projet, "classe": classe, "entree": entree, "args": args})
        e, sortie = self.attendre_execution(r["id"])
        return c, e, sortie

    def ia(self, corps, couper_apres=None):
        """Lit le flux SSE ; couper_apres = nombre de morceaux avant de fermer la connexion (interruption)."""
        u = urllib.parse.urlparse(self.base)
        conn = http.client.HTTPConnection(u.hostname, u.port, timeout=600)
        conn.request("POST", "/api/ia/generer", body=json.dumps(corps).encode(),
                     headers={"Content-Type": "application/json", "X-Atelier": "1", "X-Atelier-Jeton": JETON_TEST})
        r = conn.getresponse()
        texte, contexte, erreur, n = "", None, None, 0
        self.vitesse = None
        tampon = b""
        while True:
            bloc = r.read1(4096) if hasattr(r, "read1") else r.read(4096)
            if not bloc:
                break
            tampon += bloc
            while b"\n\n" in tampon:
                evt, tampon = tampon.split(b"\n\n", 1)
                d = json.loads(evt.decode()[6:])
                texte += d.get("t", "")
                contexte = d.get("contexte", contexte)
                erreur = d.get("erreur", erreur)
                self.vitesse = d.get("vitesse", self.vitesse)
                n += 1
            if couper_apres and n >= couper_apres:
                conn.close()
                return texte, contexte, "coupé"
        conn.close()
        return texte, contexte, erreur


def demarrer_serveur(port, dossier_projets, fichier_config):
    env = dict(os.environ, ATELIER_PORT=str(port), ATELIER_PROJETS=dossier_projets, ATELIER_CONFIG=fichier_config,
               ATELIER_JETON=JETON_TEST)
    p = subprocess.Popen([sys.executable, os.path.join(RACINE, "serveur", "atelier.py")], env=env,
                         stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    for _ in range(100):
        try:
            urllib.request.urlopen("http://127.0.0.1:%d/" % port, timeout=1)
            return p
        except OSError:
            time.sleep(0.1)
    raise RuntimeError("serveur non démarré")


def principal():
    tmp = tempfile.mkdtemp(prefix="atelier-test-")
    dossier_projets = os.path.join(tmp, "projets")
    fichier_config = os.path.join(tmp, "config.json")
    port = port_libre()
    if VRAIE_IA:
        port_ia = 8081
    else:
        import faux_llama
        port_ia = port_libre()
        faux = faux_llama.demarrer(port_ia)
    with open(fichier_config, "w") as f:
        json.dump({"ia_url": "http://127.0.0.1:%d" % port_ia, "delai_execution_s": 4,
                   "sortie_max_caracteres": 50000}, f)
    serveur = demarrer_serveur(port, dossier_projets, fichier_config)
    c = Client(port)
    try:
        # --- État général ---
        e = c.get("/api/etat")
        note(e["javac"] and e["records"], "JDK détecté avec records : " + str(e["javac"]))
        note(e["ia"]["disponible"], "IA joignable (%s)" % ("vraie IA" if VRAIE_IA else "faux serveur de test"), e["ia"])

        # --- Sécurité minimale ---
        req = urllib.request.Request(c.base + "/api/projets", data=b"{}", method="POST",
                                     headers={"Content-Type": "application/json"})
        try:
            urllib.request.urlopen(req)
            note(False, "POST sans en-tête X-Atelier refusé")
        except urllib.error.HTTPError as err:
            note(err.code == 403, "POST sans en-tête X-Atelier refusé")
        for entetes_essai, nom_essai in [({}, "sans jeton"), ({"X-Atelier-Jeton": "faux"}, "jeton faux")]:
            try:
                urllib.request.urlopen(urllib.request.Request(c.base + "/api/projets", headers=entetes_essai))
                note(False, "API refusée " + nom_essai)
            except urllib.error.HTTPError as err:
                note(err.code == 401, "API refusée " + nom_essai + " (autre compte de la machine)")
        req = urllib.request.Request(c.base + "/api/projets", headers={"Host": "exemple.com"})
        try:
            urllib.request.urlopen(req)
            note(False, "Hôte étranger refusé")
        except urllib.error.HTTPError as err:
            note(err.code == 403, "Hôte étranger refusé (protection contre le rebinding DNS)")
        c.post("/api/projets", {"nom": "securite"})
        r = c.post("/api/fichier", {"projet": "securite", "chemin": "../../evasion.txt", "contenu": "x"})
        note("erreur" in r and not os.path.exists(os.path.join(tmp, "evasion.txt")), "Écriture hors du projet refusée")
        r = c.post("/api/fichier", {"projet": "securite", "chemin": "build/X.java", "contenu": "x"})
        note("erreur" in r, "Écriture dans build/ refusée")

        # --- Scénario : générer un programme depuis une consigne française ---
        c.post("/api/projets", {"nom": "consigne"})
        texte, contexte, erreur = c.ia({"projet": "consigne", "mode": "generer",
                                        "consigne": "Écris un programme Moyenne qui lit n puis n nombres et affiche leur moyenne."})
        note(not erreur and "```java" in texte, "IA : réponse reçue en flux (%d caractères)" % len(texte), erreur)
        note(contexte is not None, "IA : résumé du contexte envoyé (%s)" % contexte)
        note(c.vitesse and c.vitesse.get("predicted_par_s"), "IA : vitesse mesurée renvoyée (%s)" % c.vitesse)
        if not VRAIE_IA:
            req_ia = json.loads(urllib.request.urlopen("http://127.0.0.1:%d/etat" % port_ia).read())["derniere_requete"]
            note(req_ia["stream"] and req_ia["messages"][0]["role"] == "system", "IA : requête en flux avec consigne système")
            debut = texte.index("```java\n") + 8
            code = texte[debut:texte.index("```", debut)]
            c.post("/api/fichier", {"projet": "consigne", "chemin": "src/Moyenne.java", "contenu": code})
            _c, ex, sortie = c.compiler_executer("consigne", "Moyenne", entree="3\n10 12 14\n")
            note(ex and "Moyenne : 12.0" in sortie, "Code généré appliqué, compilé et exécuté", sortie)
        consignes = c.get("/api/consignes?projet=consigne")
        note(len(consignes) == 1 and consignes[0]["reponse"], "Consigne et réponse enregistrées dans le projet")

        # --- Scénario : interrompre une génération ---
        if not VRAIE_IA:
            texte, _ctx, etat = c.ia({"projet": "consigne", "mode": "question", "consigne": "SANS_FIN"}, couper_apres=8)
            time.sleep(1.0)
            etat_faux = json.loads(urllib.request.urlopen("http://127.0.0.1:%d/etat" % port_ia).read())
            note(etat == "coupé" and etat_faux["interrompu"], "IA : l'interruption ferme la connexion vers llama-server")

        # --- Scénario : compléter une méthode existante ---
        c.post("/api/projets", {"nom": "completer", "exemple": "demo-completer"})
        _c, ex, sortie = c.compiler_executer("completer", "TestsOutilsNotes")
        note(ex and ex["code"] == 1 and "ÉCHEC" in sortie, "Méthodes à compléter : les tests échouent avant")
        contexte_ia = None
        if True:
            texte, contexte_ia, erreur = c.ia({"projet": "completer", "mode": "completer", "fichier": "src/OutilsNotes.java",
                                               "consigne": "Complète mediane et compterAuDessus."})
            note(contexte_ia and "fichier : src/OutilsNotes.java" in contexte_ia, "Mode compléter : le fichier ouvert est envoyé")
        source = c.get("/api/fichier?projet=completer&chemin=src/OutilsNotes.java")["contenu"]
        enonce = c.get("/api/fichier?projet=completer&chemin=ENONCE.md")["contenu"]
        solution = enonce[enonce.index("```java\n") + 8:enonce.rindex("```")]
        debut = source.index("    /**\n     * Médiane")
        nouveau = source[:debut] + "    " + solution.replace("\n", "\n    ").rstrip() + "\n}\n"
        r = c.post("/api/fichier", {"projet": "completer", "chemin": "src/OutilsNotes.java", "contenu": nouveau})
        note(r.get("copie"), "Copie de secours créée avant remplacement (%s)" % r.get("copie"))
        versions = c.get("/api/sauvegardes?projet=completer&chemin=src/OutilsNotes.java")
        ancienne = c.get("/api/sauvegarde?projet=completer&chemin=src/OutilsNotes.java&horodatage=" + versions[0])["contenu"]
        note("TODO" in ancienne, "L'ancienne version est récupérable")
        _c, ex, sortie = c.compiler_executer("completer", "TestsOutilsNotes")
        note(ex and ex["code"] == 0 and "ÉCHEC" not in sortie, "Méthodes complétées : tous les tests passent", sortie)

        # Méthode main « d'instance » de Java 25 détectée
        c.post("/api/projets", {"nom": "java25"})
        c.post("/api/fichier", {"projet": "java25", "chemin": "src/Salut.java",
                                "contenu": "class Salut {\n    void main() {\n        System.out.println(\"Salut\");\n    }\n}\n"})
        info = c.get("/api/projet?nom=java25")
        note("Salut" in info["principales"], "main d'instance (Java 25) proposée comme classe à exécuter")

        # --- Scénario : projet multi-fichiers avec packages ---
        c.post("/api/projets", {"nom": "banque", "exemple": "bases-multi-fichiers"})
        cmp, ex, sortie = c.compiler_executer("banque", "app.Main")
        note(cmp["ok"] and "app.Main" in cmp["principales"], "Multi-fichiers : compilation et détection de app.Main")
        note(ex and "Virement refusé" in sortie and ex["code"] == 0, "Multi-fichiers : exécution de app.Main", sortie)

        # --- Scénario : utiliser une classe fournie uniquement en .class / .jar ---
        c.post("/api/projets", {"nom": "fournie", "exemple": "demo-classe-fournie"})
        inv = c.get("/api/bibliotheques?projet=fournie")
        noms = {k["nom"] for k in inv["classes"]}
        note({"com.exemple.geometrie.Point", "com.exemple.stats.Statistiques"} <= noms,
             "Bibliothèques : classes de lib/classes et du .jar inventoriées")
        note(all(k.get("java") == 17 for k in inv["classes"]) and not inv["dependances_absentes"],
             "Bibliothèques : version Java 17 lue, aucune dépendance absente")
        sig = c.post("/api/javap", {"projet": "fournie", "classe": "com.exemple.geometrie.Point"})["texte"]
        note("public double distance(com.exemple.geometrie.Point)" in sig and "secret" not in sig,
             "javap : signatures publiques réelles (méthode privée cachée)")
        sig_p = c.post("/api/javap", {"projet": "fournie", "classe": "com.exemple.geometrie.Point", "prive": True})["texte"]
        note("private java.lang.String secret()" in sig_p, "javap -p : méthode privée visible")
        ex_appel = c.post("/api/exemple-appel", {"projet": "fournie", "classe": "com.exemple.geometrie.Point"})
        c.post("/api/fichier", {"projet": "fournie", "chemin": ex_appel["fichier"], "contenu": ex_appel["code"]})
        _c2, ex, sortie = c.compiler_executer("fournie", "ExemplePoint")
        note(ex and ex["code"] == 0 and "objet.distance(objet)" in ex_appel["code"],
             "Exemple d'appel généré depuis javap : compile et s'exécute", ex_appel["code"] + sortie)
        ex_stats = c.post("/api/exemple-appel", {"projet": "fournie", "classe": "com.exemple.stats.Statistiques"})
        c.post("/api/fichier", {"projet": "fournie", "chemin": ex_stats["fichier"], "contenu": ex_stats["code"]})
        _c2, ex, sortie = c.compiler_executer("fournie", "ExempleStatistiques")
        note(ex and ex["code"] == 0 and "Statistiques.moyenne(new java.util.ArrayList<>())" in ex_stats["code"],
             "Exemple d'appel d'une classe utilitaire (méthodes static, constructeur privé)", ex_stats["code"] + sortie)
        _c3, ex, sortie = c.compiler_executer("fournie", "UtiliserBibliotheque")
        note(ex and "distance (0.0, 0.0) -> (3.0, 4.0) = 5.0" in sortie, "Programme utilisant les .class et le .jar", sortie)
        dec = c.post("/api/decompiler", {"projet": "fournie", "cible": "com.exemple.geometrie.Point"})
        note(dec.get("ok") and "decompile/com/exemple/geometrie/Point.java" in dec.get("fichiers", []),
             "CFR : décompilation de Point.class", dec)
        if dec.get("ok"):
            code_dec = c.get("/api/fichier?projet=fournie&chemin=decompile/com/exemple/geometrie/Point.java")["contenu"]
            note("public double distance(Point" in code_dec, "Code décompilé lisible")
        dec_jar = c.post("/api/decompiler", {"projet": "fournie", "cible": "lib/outils-stats.jar"})
        note(dec_jar.get("ok") and any(f.endswith("Statistiques.java") for f in dec_jar.get("fichiers", [])),
             "CFR : décompilation d'un .jar", dec_jar)
        lib = os.path.join(dossier_projets, "fournie", "lib", "classes", "com", "exemple", "geometrie", "Point.class")
        note(os.path.isfile(lib), "Le .class d'origine est conservé")

        # Import de .class « à plat » : rangés selon leur package réel
        c.post("/api/projets", {"nom": "import"})
        fichiers = []
        for nom in ("Point.class", "Cercle.class", "Mesurable.class"):
            with open(os.path.join(dossier_projets, "fournie", "lib", "classes", "com", "exemple", "geometrie", nom), "rb") as f:
                fichiers.append({"nom": nom, "base64": base64.b64encode(f.read()).decode()})
        with open(os.path.join(dossier_projets, "fournie", "lib", "outils-stats.jar"), "rb") as f:
            fichiers.append({"nom": "outils-stats.jar", "base64": base64.b64encode(f.read()).decode()})
        fichiers.append({"nom": "app/Test.java", "base64": base64.b64encode(
            b"package app;\nimport com.exemple.geometrie.*;\npublic class Test {\n public static void main(String[] a) {\n"
            b"  System.out.println(new Cercle(new Point(0, 0), 1).contient(new Point(0.5, 0.5)));\n }\n}\n").decode()})
        fichiers.append({"nom": "faux.class", "base64": base64.b64encode(b"pas un class").decode()})
        rapport = c.post("/api/importer", {"projet": "import", "fichiers": fichiers})["rapport"]
        dests = {r.get("destination") for r in rapport}
        note("lib/classes/com/exemple/geometrie/Point.class" in dests and "src/app/Test.java" in dests
             and "lib/outils-stats.jar" in dests, "Import : .class rangés par package réel, .java par package, .jar dans lib/")
        note(any("erreur" in r for r in rapport if r["fichier"] == "faux.class"), "Import : faux .class signalé")
        _c4, ex, sortie = c.compiler_executer("import", "app.Test")
        note(ex and "true" in sortie, "Classes importées utilisables à la compilation et à l'exécution", sortie)

        # Dépendance manquante et version trop récente signalées
        c.post("/api/projets", {"nom": "dependance"})
        c.post("/api/importer", {"projet": "dependance", "fichiers": [fichiers[1]]})  # Cercle sans Point ni Mesurable
        inv = c.get("/api/bibliotheques?projet=dependance")
        note("com.exemple.geometrie.Point" in inv["dependances_absentes"], "Dépendance absente détectée (Point)")
        donnees = bytearray(base64.b64decode(fichiers[0]["base64"]))
        donnees[6:8] = (99).to_bytes(2, "big")                        # format de classe « Java 55 »
        c.post("/api/importer", {"projet": "dependance", "fichiers": [{"nom": "P.class", "base64": base64.b64encode(bytes(donnees)).decode()}]})
        inv = c.get("/api/bibliotheques?projet=dependance")
        note(any(k.get("incompatible") for k in inv["classes"]), "Classe compilée pour un Java plus récent signalée")

        # --- Scénario : trier des records avec un Comparator (générateur sans IA) ---
        gen = c.post("/api/formulaire", {"id": "record", "valeurs": {
            "nom": "Etudiant", "champs": "String nom\nint age\ndouble moyenne", "tri": "moyenne decroissant\nnom",
            "validation": True}})
        c.post("/api/projets", {"nom": "records"})
        for chemin, code in gen["fichiers"].items():
            c.post("/api/fichier", {"projet": "records", "chemin": chemin, "contenu": code})
        _c5, ex, sortie = c.compiler_executer("records", "Main")
        apres = sortie.split("Après le tri")[1] if "Après le tri" in sortie else ""
        ordre = [l.split("moyenne=")[1].rstrip("]") for l in apres.splitlines() if "moyenne=" in l]
        note(ordre and ordre == sorted(ordre, key=float, reverse=True), "Records triés par Comparator (moyenne décroissante)", sortie)
        note("Refusé" in sortie, "Validation du constructeur compact")

        # --- Scénario : algorithme récursif testé ---
        c.post("/api/projets", {"nom": "recursif", "exemple": "recursivite-exemple"})
        _c6, ex, sortie = c.compiler_executer("recursif", "TestsRecursivite")
        note(ex and ex["code"] == 0 and "ÉCHEC" not in sortie and sortie.count("OK ") > 30, "Tests de l'algorithme récursif")
        _c6, ex, sortie = c.compiler_executer("recursif", "Recursivite")
        note(ex and "StackOverflowError" in sortie, "Débordement de pile démontré et attrapé")

        # --- Scénario : comprendre une erreur de compilation ---
        c.post("/api/projets", {"nom": "erreurs", "exemple": "demo-erreurs-compilation"})
        cmp = c.post("/api/compiler", {"projet": "erreurs"})
        e1 = cmp["erreurs"][0] if cmp["erreurs"] else {}
        note(not cmp["ok"] and e1.get("ligne") == 4 and e1.get("fichier") == "src/AvecErreurs.java",
             "Erreur localisée : src/AvecErreurs.java ligne 4", cmp)
        note(e1.get("aide") and e1["aide"][0]["titre"] == "Point-virgule manquant", "Explication en français de l'erreur")
        src = c.get("/api/fichier?projet=erreurs&chemin=src/AvecErreurs.java")["contenu"].replace("int total = 0\n", "int total = 0;\n")
        c.post("/api/fichier", {"projet": "erreurs", "chemin": "src/AvecErreurs.java", "contenu": src})
        cmp = c.post("/api/compiler", {"projet": "erreurs"})
        titres = {a["titre"] for e in cmp["erreurs"] for a in e["aide"]}
        note({"Symbole introuvable", "Types incompatibles"} <= titres,
             "Après correction du ';' : erreurs de symbole et de type expliquées", titres)
        src = src.replace("totl =", "total =").replace("String n = 5;", "int n = 5;")
        c.post("/api/fichier", {"projet": "erreurs", "chemin": "src/AvecErreurs.java", "contenu": src})
        cmp2 = c.post("/api/compiler", {"projet": "erreurs"})
        titres2 = {a["titre"] for e in cmp2["erreurs"] for a in e["aide"]}
        note("return manquant" in titres2, "Dernière étape : « missing return statement » expliqué", titres2)
        if not VRAIE_IA:
            texte, ctx, err = c.ia({"projet": "erreurs", "mode": "corriger", "fichier": "src/AvecErreurs.java",
                                    "erreurs": cmp["sortie"], "consigne": ""})
            req_ia = json.loads(urllib.request.urlopen("http://127.0.0.1:%d/etat" % port_ia).read())["derniere_requete"]
            note("cannot find symbol" in req_ia["messages"][1]["content"], "Correction assistée : erreurs exactes transmises à l'IA")

        # --- Scénario : arrêter une boucle infinie ---
        c.post("/api/projets", {"nom": "boucle", "exemple": "demo-boucle-infinie"})
        c.post("/api/compiler", {"projet": "boucle"})
        r = c.post("/api/executer", {"projet": "boucle", "classe": "BoucleInfinie"})
        time.sleep(1.2)
        c.post("/api/arreter", {"id": r["id"]})
        e, sortie = c.attendre_execution(r["id"], 10)
        note(e["statut"] == "arrete" and "tour..." in sortie, "Bouton Arrêter : boucle infinie stoppée", e["statut"])
        debut = time.time()
        r = c.post("/api/executer", {"projet": "boucle", "classe": "BoucleInfinie"})
        e, sortie = c.attendre_execution(r["id"], 20)
        note(e["statut"] == "delai" and time.time() - debut < 10, "Arrêt automatique après le délai (4 s)", e["statut"])
        r = c.post("/api/executer", {"projet": "boucle", "classe": "SortieEnorme"})
        e, sortie = c.attendre_execution(r["id"], 20)
        note(e["statut"] == "sortie_trop_longue" and len(sortie) < 52000, "Sortie trop longue : programme coupé")

        # Entrée standard interactive
        c.post("/api/projets", {"nom": "interactif", "exemple": "bases-lecture-clavier"})
        c.post("/api/compiler", {"projet": "interactif"})
        r = c.post("/api/executer", {"projet": "interactif", "classe": "Notes", "entree": "2\n", "interactif": True})
        time.sleep(0.8)
        c.post("/api/entree", {"id": r["id"], "texte": "10\n"})
        c.post("/api/entree", {"id": r["id"], "texte": "14\n", "fermer": True})
        e, sortie = c.attendre_execution(r["id"], 20)
        note("Moyenne : 12,00" in sortie, "Entrée standard en mode interactif", sortie)
        r = c.post("/api/executer", {"projet": "interactif", "classe": "Notes", "args": "a \"b c\"", "entree": ""})
        e, sortie = c.attendre_execution(r["id"], 20)
        aides = c.post("/api/expliquer-execution", {"texte": sortie})
        note(e["code"] != 0 and any(a["titre"] == "Plus d'élément" for a in aides),
             "Entrée vide : NoSuchElementException expliquée", sortie)

        # --- Scénario : retrouver un exemple sans IA ---
        res = c.get("/api/recherche?q=" + urllib.parse.quote("trier par plusieurs critères"))
        note(res and any(r["id"].startswith("15-comparable") or r["id"].startswith("comparator") for r in res[:3]),
             "Recherche « trier par plusieurs critères » → Comparator", [r["titre"] for r in res[:3]])
        res = c.get("/api/recherche?q=" + urllib.parse.quote("pile d'appels récursif"))
        note(res and res[0]["id"].startswith("11-recursivite"), "Recherche « pile d'appels récursif » → Récursivité",
             [r["titre"] for r in res[:3]])
        res = c.get("/api/recherche?q=hasNext")
        note(res and "iterator" in res[0]["id"], "Recherche « hasNext » → Iterator", [r["titre"] for r in res[:3]])
        res = c.get("/api/recherche?q=" + urllib.parse.quote("constructeur compact"))
        note(res and "records" in res[0]["id"], "Recherche « constructeur compact » → Records", [r["titre"] for r in res[:3]])
        f = c.get("/api/fiche?id=12-tris")
        note("Tri par insertion" in f["texte"], "Fiche « Tris » consultable")

        # --- Export et persistance après redémarrage ---
        z = urllib.request.urlopen(c.base + "/api/exporter?projet=banque&jeton=" + JETON_TEST).read()
        note(z[:2] == b"PK" and len(z) > 500, "Export .zip du projet (%d octets)" % len(z))
        serveur.terminate()
        serveur.wait(10)
        serveur = demarrer_serveur(port, dossier_projets, fichier_config)
        projets = {p["nom"] for p in c.get("/api/projets")}
        note({"banque", "completer", "records", "fournie"} <= projets, "Projets retrouvés après redémarrage du serveur")
        _c7, ex, sortie = c.compiler_executer("completer", "TestsOutilsNotes")
        note(ex and ex["code"] == 0, "Après redémarrage : compilation et tests toujours fonctionnels")
    finally:
        serveur.terminate()
        shutil.rmtree(tmp, ignore_errors=True)
    echecs = resultats.count(False)
    print("---\n%d/%d vérifications réussies" % (len(resultats) - echecs, len(resultats)))
    return 1 if echecs else 0


if __name__ == "__main__":
    sys.exit(principal())
