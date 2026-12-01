#!/usr/bin/env python3
"""Atelier Java hors ligne — serveur local.

Lancement : python3 serveur/atelier.py   (ou scripts/lancer.sh)
Le serveur n'écoute que sur 127.0.0.1 : il n'est joignable que depuis cet ordinateur,
et fonctionne sans aucune connexion Internet.
"""
import glob
import json
import mimetypes
import os
import signal
import sys
import time
import traceback
import urllib.parse
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import config  # noqa: E402
import erreurs  # noqa: E402
import generateurs  # noqa: E402
import ia  # noqa: E402
import javaoutils  # noqa: E402
import projets  # noqa: E402
import recherche  # noqa: E402

HOTE = "127.0.0.1"
TAILLE_MAX_REQUETE = 60 * 1024 * 1024


def chercher_javadoc():
    """Documentation officielle de l'API Java installée par le paquet openjdk-XX-doc, si présent."""
    candidats = sorted(glob.glob("/usr/share/doc/openjdk-*/api/index.html"), reverse=True)
    candidats += sorted(glob.glob("/usr/lib/jvm/*/docs/api/index.html"), reverse=True)
    return os.path.dirname(candidats[0]) if candidats else None


JAVADOC = chercher_javadoc()
JETON = None   # fixé dans main()


class Gestionnaire(BaseHTTPRequestHandler):
    server_version = "AtelierJava/1.0"

    def log_message(self, fmt, *args):  # journal discret
        if os.environ.get("ATELIER_DEBUG"):
            sys.stderr.write("%s - %s\n" % (self.address_string(), fmt % args))

    # --- utilitaires ---------------------------------------------------
    def _hote_autorise(self):
        hote = (self.headers.get("Host") or "").split(":")[0]
        return hote in ("127.0.0.1", "localhost")

    def _jeton_valide(self, q=None):
        import hmac
        fourni = self.headers.get("X-Atelier-Jeton") or (q or {}).get("jeton") or ""
        return bool(JETON) and hmac.compare_digest(fourni.encode(), JETON.encode())

    def _envoyer(self, code, corps, type_="application/json; charset=utf-8", entetes=None):
        if isinstance(corps, str):
            corps = corps.encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", type_)
        self.send_header("Content-Length", str(len(corps)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        for k, v in (entetes or {}).items():
            self.send_header(k, v)
        self.end_headers()
        self.wfile.write(corps)

    def _json(self, objet, code=200):
        self._envoyer(code, json.dumps(objet, ensure_ascii=False))

    def _erreur(self, message, code=400):
        self._json({"erreur": message}, code)

    def _lire_json(self):
        longueur = int(self.headers.get("Content-Length") or 0)
        if longueur > TAILLE_MAX_REQUETE:
            raise projets.ErreurProjet("Requête trop volumineuse (60 Mo maximum).")
        donnees = self.rfile.read(longueur) if longueur else b"{}"
        try:
            return json.loads(donnees.decode("utf-8"))
        except ValueError:
            raise projets.ErreurProjet("JSON invalide.")

    def _fichier_statique(self, racine, relatif):
        racine = os.path.realpath(racine)
        chemin = os.path.realpath(os.path.join(racine, relatif))
        if not chemin.startswith(racine + os.sep) and chemin != racine:
            return self._erreur("Interdit", 403)
        if os.path.isdir(chemin):
            chemin = os.path.join(chemin, "index.html")
        if not os.path.isfile(chemin):
            return self._erreur("Introuvable", 404)
        type_ = mimetypes.guess_type(chemin)[0] or "application/octet-stream"
        if type_.startswith("text/") or type_ in ("application/javascript", "application/json"):
            type_ += "; charset=utf-8"
        with open(chemin, "rb") as f:
            self._envoyer(200, f.read(), type_)

    # --- GET -----------------------------------------------------------
    def do_GET(self):
        if not self._hote_autorise():
            return self._erreur("Hôte refusé", 403)
        url = urllib.parse.urlparse(self.path)
        q = {k: v[0] for k, v in urllib.parse.parse_qs(url.query).items()}
        chemin = url.path
        try:
            if chemin == "/" or chemin == "/index.html":
                return self._fichier_statique(config.DOSSIER_WEB, "index.html")
            if chemin.startswith("/static/"):
                return self._fichier_statique(config.DOSSIER_WEB, urllib.parse.unquote(chemin[len("/static/"):]))
            if chemin.startswith("/javadoc/"):
                if not JAVADOC:
                    return self._envoyer(404, "Documentation officielle absente : installez le paquet openjdk-17-doc "
                                              "(ou openjdk-21-doc) AVANT la coupure.", "text/plain; charset=utf-8")
                return self._fichier_statique(JAVADOC, urllib.parse.unquote(chemin[len("/javadoc/"):]) or "index.html")
            if not self._jeton_valide(q):
                return self._erreur("Jeton d'accès absent ou incorrect : ouvrez l'atelier avec le lien affiché par "
                                    "scripts/lancer.sh.", 401)
            route = ROUTES_GET.get(chemin)
            if not route:
                return self._erreur("Route inconnue : " + chemin, 404)
            return route(self, q)
        except (projets.ErreurProjet, generateurs.ErreurFormulaire) as e:
            return self._erreur(str(e))
        except Exception as e:  # noqa: BLE001
            traceback.print_exc()
            return self._erreur("Erreur interne : %s" % e, 500)

    # --- POST ----------------------------------------------------------
    def do_POST(self):
        if not self._hote_autorise():
            return self._erreur("Hôte refusé", 403)
        # En-tête obligatoire : empêche un site web extérieur d'envoyer des ordres à l'atelier
        if self.headers.get("X-Atelier") != "1":
            return self._erreur("En-tête X-Atelier manquant", 403)
        if not self._jeton_valide():
            return self._erreur("Jeton d'accès absent ou incorrect : ouvrez l'atelier avec le lien affiché par "
                                "scripts/lancer.sh.", 401)
        chemin = urllib.parse.urlparse(self.path).path
        try:
            donnees = self._lire_json()
            if chemin == "/api/ia/generer":
                return self._ia_generer(donnees)
            route = ROUTES_POST.get(chemin)
            if not route:
                return self._erreur("Route inconnue : " + chemin, 404)
            return route(self, donnees)
        except (projets.ErreurProjet, generateurs.ErreurFormulaire) as e:
            return self._erreur(str(e))
        except Exception as e:  # noqa: BLE001
            traceback.print_exc()
            return self._erreur("Erreur interne : %s" % e, 500)

    # --- IA en flux ------------------------------------------------------
    def _ia_generer(self, d):
        projet = d.get("projet", "")
        projets.dossier_projet(projet)
        messages, resume = ia.construire_messages(
            projet, d.get("mode", "question"), d.get("consigne", ""), d.get("fichier", ""),
            d.get("fichiers", []), d.get("erreurs", ""))
        self.send_response(200)
        self.send_header("Content-Type", "text/event-stream; charset=utf-8")
        self.send_header("Cache-Control", "no-store")
        self.end_headers()

        def envoyer(objet):
            self.wfile.write(("data: " + json.dumps(objet, ensure_ascii=False) + "\n\n").encode("utf-8"))
            self.wfile.flush()

        texte = []
        flux = None
        try:
            envoyer({"contexte": resume})
            stats = {}
            flux = ia.generer(messages, stats)
            for morceau in flux:
                texte.append(morceau)
                envoyer({"t": morceau})
            envoyer({"fin": True, "vitesse": stats or None})
        except (BrokenPipeError, ConnectionResetError):
            pass  # le navigateur a interrompu : on ferme la connexion vers llama-server
        except (OSError, RuntimeError) as e:
            try:
                envoyer({"erreur": "IA indisponible : %s" % e})
            except OSError:
                pass
        finally:
            if flux is not None:
                flux.close()
            if d.get("consigne") or texte:
                projets.ajouter_consigne(projet, d.get("mode", ""), d.get("consigne", ""), "".join(texte))
        self.close_connection = True


# --- Routes GET ------------------------------------------------------------

def r_etat(h, q):
    jdk = javaoutils.version_majeure_jdk()
    h._json({
        "java": javaoutils.version_outil("java"),
        "javac": javaoutils.version_outil("javac"),
        "javap": bool(javaoutils.outil("javap")),
        "jdk": jdk,
        "records": jdk >= 16,
        "cfr": os.path.isfile(config.CFR_JAR),
        "javadoc": bool(JAVADOC),
        "ia": ia.etat(),
        "config": config.charger(),
    })


def r_ia_etat(h, q):
    h._json(ia.etat())


def r_projets(h, q):
    h._json(projets.lister_projets())


def r_projet(h, q):
    nom = q.get("nom", "")
    h._json({"nom": nom, "fichiers": projets.lister_fichiers(nom), "reglages": projets.lire_reglages(nom),
             "principales": javaoutils.classes_principales(nom)})


def r_fichier(h, q):
    h._json({"chemin": q.get("chemin"), "contenu": projets.lire_fichier(q.get("projet", ""), q.get("chemin", ""))})


def r_sauvegardes(h, q):
    h._json(projets.lister_sauvegardes(q.get("projet", ""), q.get("chemin", "")))


def r_sauvegarde(h, q):
    h._json({"contenu": projets.lire_sauvegarde(q.get("projet", ""), q.get("chemin", ""), q.get("horodatage", ""))})


def r_consignes(h, q):
    h._json(projets.lire_consignes(q.get("projet", "")))


def r_execution(h, q):
    h._json(javaoutils.etat_execution(q.get("id", ""), int(q.get("depuis", "0") or 0)))


def r_exporter(h, q):
    nom = q.get("projet", "")
    donnees = projets.exporter(nom)
    nom_fichier = "%s-%s.zip" % (nom, time.strftime("%Y%m%d-%H%M"))
    h._envoyer(200, donnees, "application/zip",
               {"Content-Disposition": "attachment; filename*=UTF-8''" + urllib.parse.quote(nom_fichier)})


def r_bibliotheques(h, q):
    h._json(javaoutils.inventaire(q.get("projet", "")))


def r_fiches(h, q):
    h._json([{"id": f["id"], "titre": f["titre"]} for f in recherche.lister_fiches()])


def r_fiche(h, q):
    ident = q.get("id", "")
    for f in recherche.lister_fiches():
        if f["id"] == ident:
            return h._json(f)
    h._erreur("Fiche introuvable", 404)


def r_exemples(h, q):
    h._json(recherche.lister_exemples())


def r_exemple(h, q):
    ident = q.get("id", "")
    meta = projets.lire_meta_exemple(ident)
    h._json({"meta": meta, "fichiers": recherche.fichiers_exemple(ident)})


def r_recherche(h, q):
    h._json(recherche.chercher(q.get("q", ""), limite=int(q.get("limite", "20") or 20)))


def r_formulaires(h, q):
    h._json(generateurs.lister())


ROUTES_GET = {
    "/api/etat": r_etat, "/api/ia/etat": r_ia_etat, "/api/projets": r_projets, "/api/projet": r_projet,
    "/api/fichier": r_fichier, "/api/sauvegardes": r_sauvegardes, "/api/sauvegarde": r_sauvegarde,
    "/api/consignes": r_consignes, "/api/execution": r_execution, "/api/exporter": r_exporter,
    "/api/bibliotheques": r_bibliotheques, "/api/fiches": r_fiches, "/api/fiche": r_fiche,
    "/api/exemples": r_exemples, "/api/exemple": r_exemple, "/api/recherche": r_recherche,
    "/api/formulaires": r_formulaires,
}


# --- Routes POST -----------------------------------------------------------

def p_creer_projet(h, d):
    nom = projets.creer_projet(d.get("nom", "").strip(), d.get("exemple") or None)
    h._json({"nom": nom})


def p_fichier(h, d):
    h._json(projets.ecrire_fichier(d.get("projet", ""), d.get("chemin", ""), d.get("contenu", "")))


def p_supprimer(h, d):
    h._json(projets.supprimer_fichier(d.get("projet", ""), d.get("chemin", "")))


def p_renommer(h, d):
    projets.renommer_fichier(d.get("projet", ""), d.get("ancien", ""), d.get("nouveau", ""))
    h._json({"ok": True})


def p_importer(h, d):
    h._json({"rapport": projets.importer(d.get("projet", ""), d.get("fichiers", []))})


def p_reglages(h, d):
    h._json(projets.ecrire_reglages(d.get("projet", ""), d.get("reglages", {})))


def p_compiler(h, d):
    resultat = javaoutils.compiler(d.get("projet", ""))
    for e in resultat["erreurs"]:
        e["aide"] = erreurs.expliquer_compilation(e["message"] + "\n" + e.get("extrait", ""))
    if not resultat["erreurs"] and not resultat["ok"]:
        resultat["aide"] = erreurs.expliquer_compilation(resultat["sortie"])
    resultat["principales"] = javaoutils.classes_principales(d.get("projet", ""))
    h._json(resultat)


def p_executer(h, d):
    projet = d.get("projet", "")
    projets.ecrire_reglages(projet, {"classe": d.get("classe", ""), "args": d.get("args", ""),
                                     "entree": d.get("entree", "")})
    ident = javaoutils.executer(projet, d.get("classe", ""), d.get("args", ""), d.get("entree", ""),
                                bool(d.get("interactif")))
    h._json({"id": ident})


def p_entree(h, d):
    javaoutils.envoyer_entree(d.get("id", ""), d.get("texte", ""), bool(d.get("fermer")))
    h._json({"ok": True})


def p_arreter(h, d):
    javaoutils.arreter(d.get("id", ""))
    h._json({"ok": True})


def p_expliquer_execution(h, d):
    h._json(erreurs.expliquer_execution(d.get("texte", "")))


def p_javap(h, d):
    h._json({"texte": javaoutils.javap(d.get("projet", ""), d.get("classe", ""), bool(d.get("prive")))})


def p_exemple_appel(h, d):
    h._json(javaoutils.exemple_appel(d.get("projet", ""), d.get("classe", "")))


def p_decompiler(h, d):
    h._json(javaoutils.decompiler(d.get("projet", ""), d.get("cible", "")))


def p_formulaire(h, d):
    h._json(generateurs.generer(d.get("id"), d.get("valeurs", {})))


def p_config(h, d):
    h._json(config.enregistrer(d))


def p_consigne(h, d):
    h._json(projets.ajouter_consigne(d.get("projet", ""), d.get("mode", "note"), d.get("texte", "")))


def p_reindexer(h, d):
    recherche.reconstruire()
    h._json({"ok": True})


ROUTES_POST = {
    "/api/projets": p_creer_projet, "/api/fichier": p_fichier, "/api/fichier/supprimer": p_supprimer,
    "/api/fichier/renommer": p_renommer, "/api/importer": p_importer, "/api/reglages": p_reglages,
    "/api/compiler": p_compiler, "/api/executer": p_executer, "/api/entree": p_entree,
    "/api/arreter": p_arreter, "/api/expliquer-execution": p_expliquer_execution, "/api/javap": p_javap,
    "/api/exemple-appel": p_exemple_appel, "/api/decompiler": p_decompiler, "/api/formulaire": p_formulaire,
    "/api/config": p_config, "/api/consigne": p_consigne, "/api/reindexer": p_reindexer,
}


def main():
    global JETON
    # Lancé en arrière-plan par scripts/lancer.sh, Python hériterait d'un Ctrl+C ignoré : on le rétablit.
    signal.signal(signal.SIGINT, signal.default_int_handler)
    signal.signal(signal.SIGTERM, lambda *_: (_ for _ in ()).throw(KeyboardInterrupt()))
    conf = config.charger()
    JETON = config.jeton()
    port = int(os.environ.get("ATELIER_PORT") or conf["port"])
    os.makedirs(config.DOSSIER_PROJETS, exist_ok=True)
    recherche.reconstruire()
    serveur = ThreadingHTTPServer((HOTE, port), Gestionnaire)
    serveur.daemon_threads = True
    print("Atelier Java prêt : http://127.0.0.1:%d/?jeton=%s  (Ctrl+C pour arrêter)" % (port, JETON), flush=True)
    try:
        serveur.serve_forever()
    except KeyboardInterrupt:
        print("\nArrêt de l'atelier.")
    finally:
        serveur.server_close()


if __name__ == "__main__":
    main()
