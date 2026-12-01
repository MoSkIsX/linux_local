"""Dialogue avec l'IA locale (llama-server de llama.cpp, API compatible OpenAI).

Aucune connexion Internet : llama-server tourne sur 127.0.0.1.
Le contexte envoyé est limité : on choisit les fichiers utiles, les erreurs exactes,
les signatures réelles des classes importées et quelques extraits de fiches.
"""
import http.client
import json
import os
import subprocess
import urllib.parse

import config
import javaoutils
import projets
import recherche

SYSTEME = """Tu es un assistant de programmation Java pour une personne débutante. Réponds toujours en français.
Règles :
- Java standard (version 17), sans bibliothèque externe, sauf les classes fournies listées dans le contexte.
- Code simple et lisible, adapté à un exercice. Pas de technique avancée inutile.
- Pour CHAQUE fichier : écris une ligne « Fichier : src/chemin/Nom.java » puis le code COMPLET dans un bloc ```java (package, imports, toutes les méthodes).
- Une seule classe public par fichier ; le nom du fichier est le nom de la classe.
- Pour les classes fournies (.class/.jar), utilise UNIQUEMENT les constructeurs et méthodes listés dans « Signatures réelles ». N'invente aucune méthode. Si une information manque, dis-le.
- Après le code, une explication courte (5 lignes maximum) et comment tester.
- Ne dis jamais que le code est correct : il doit être compilé et testé."""

CONSIGNES_MODE = {
    "generer": ("Consigne : {consigne}\n\nÉcris le programme Java complet qui répond à la consigne. "
                "Ajoute une classe Main avec une méthode main qui montre le fonctionnement sur un petit exemple."),
    "completer": ("Complète le fichier {fichier} selon la consigne suivante : {consigne}\n\n"
                  "Renvoie le fichier COMPLET modifié. Conserve les signatures existantes, remplace les TODO."),
    "expliquer": ("Explique simplement, ligne par ligne si utile, ce que fait le code du fichier {fichier}. {consigne}\n"
                  "Ne réécris pas le code, sauf pour montrer une petite correction."),
    "corriger": ("Le projet ne fonctionne pas. {consigne}\n\nVoici les messages exacts :\n```\n{erreurs}\n```\n"
                 "1) Explique chaque erreur en une phrase simple. 2) Donne le ou les fichiers corrigés COMPLETS."),
    "tester": ("Écris une classe de test TestsAuto (sans JUnit) avec une méthode main qui vérifie {fichier} : "
               "plusieurs cas normaux et cas limites ; afficher « OK » ou « ÉCHEC » pour chaque vérification "
               "et un bilan final. {consigne}"),
    "question": "{consigne}",
}


def _url():
    u = urllib.parse.urlparse(config.charger()["ia_url"])
    return u.hostname or "127.0.0.1", u.port or 8081


def etat():
    hote, port = _url()
    try:
        c = http.client.HTTPConnection(hote, port, timeout=2)
        c.request("GET", "/health")
        r = c.getresponse()
        corps = r.read().decode("utf-8", errors="replace")
        c.close()
        if r.status == 200:
            modele = ""
            try:
                c = http.client.HTTPConnection(hote, port, timeout=2)
                c.request("GET", "/v1/models")
                donnees = json.loads(c.getresponse().read())
                modele = os.path.basename(donnees["data"][0]["id"])
                c.close()
            except Exception:  # noqa: BLE001 - information facultative
                pass
            return {"disponible": True, "modele": modele}
        return {"disponible": False, "message": "IA en cours de chargement (%s)" % corps[:100]}
    except OSError:
        return {"disponible": False, "message": "IA locale non démarrée (lancez scripts/lancer.sh avec un modèle)."}


def _signatures(projet, limite_classes=12):
    inv = javaoutils.inventaire(projet)
    noms = [c["nom"] for c in inv["classes"] if c.get("public") and "nom" in c and "$" not in c["nom"]
            and "erreur" not in c][:limite_classes]
    if not noms:
        return "", inv
    exe = javaoutils.outil("javap")
    if not exe:
        return "", inv
    p = subprocess.run([exe, "-protected", "-cp", os.pathsep.join(javaoutils.classpath(projet, False))] + noms,
                       capture_output=True, text=True, errors="replace", timeout=120, env=javaoutils.environnement())
    texte = "\n".join(l for l in p.stdout.splitlines() if not l.startswith("Compiled from"))
    return texte, inv


def _tronquer(texte, maxi):
    if len(texte) <= maxi:
        return texte
    return texte[:maxi] + "\n[... tronqué pour tenir dans le contexte ...]"


def construire_messages(projet, mode, consigne, fichier_courant="", fichiers_inclus=None, erreurs=""):
    conf = config.charger()
    # Estimation prudente : ~3 caractères par token pour du code
    budget = max(1500, int((conf["ia_contexte_tokens"] - conf["ia_max_tokens"] - 350) * 3))
    modele = CONSIGNES_MODE.get(mode, CONSIGNES_MODE["question"])
    demande = modele.format(consigne=consigne.strip(), fichier=fichier_courant or "(aucun)",
                            erreurs=_tronquer(erreurs.strip(), 2500) or "(aucun message)")
    budget -= len(demande)
    morceaux = []
    resume = []

    ordre = []
    if fichier_courant:
        ordre.append(fichier_courant)
    for f in fichiers_inclus or []:
        if f not in ordre:
            ordre.append(f)
    for rel in ordre:
        if budget < 300:
            resume.append("fichier omis (contexte plein) : " + rel)
            continue
        try:
            contenu = projets.lire_fichier(projet, rel)
        except projets.ErreurProjet:
            continue
        bloc = "Fichier : %s\n```java\n%s\n```" % (rel, _tronquer(contenu, budget - 100))
        morceaux.append(bloc)
        budget -= len(bloc)
        resume.append("fichier : " + rel)

    try:
        signatures, inv = _signatures(projet)
    except (projets.ErreurProjet, OSError, subprocess.SubprocessError):
        signatures, inv = "", {"dependances_absentes": []}
    if signatures and budget > 300:
        bloc = "Signatures réelles des classes fournies (obtenues avec javap) :\n```\n%s\n```" % _tronquer(
            signatures, min(budget - 100, 3500))
        if inv.get("dependances_absentes"):
            bloc += "\nDépendances absentes du classpath : " + ", ".join(inv["dependances_absentes"][:15])
        morceaux.append(bloc)
        budget -= len(bloc)
        resume.append("signatures javap des classes importées")

    nb = conf["ia_extraits_doc"]
    if nb > 0 and budget > 600 and mode in ("generer", "completer", "question", "tester", "expliquer"):
        for titre, texte in recherche.passages(consigne, nombre=nb, taille_max=min(1500, budget - 200)):
            if budget < 600:
                break
            bloc = "Extrait de la documentation locale (%s) :\n%s" % (titre, texte)
            morceaux.append(bloc)
            budget -= len(bloc)
            resume.append("fiche : " + titre)

    contenu = ("\n\n".join(morceaux) + "\n\n---\n\n" if morceaux else "") + demande
    messages = [{"role": "system", "content": SYSTEME}, {"role": "user", "content": contenu}]
    return messages, resume


def generer(messages, stats=None):
    """Générateur de morceaux de texte ; fermer le générateur interrompt la génération côté llama-server.

    stats (dict facultatif) reçoit les mesures de vitesse renvoyées par llama-server (« timings »).
    """
    conf = config.charger()
    hote, port = _url()
    corps = json.dumps({
        "messages": messages, "stream": True, "temperature": conf["ia_temperature"],
        "max_tokens": conf["ia_max_tokens"], "cache_prompt": True,
    })
    connexion = http.client.HTTPConnection(hote, port, timeout=600)
    try:
        connexion.request("POST", "/v1/chat/completions", body=corps.encode("utf-8"),
                          headers={"Content-Type": "application/json"})
        reponse = connexion.getresponse()
        if reponse.status != 200:
            detail = reponse.read().decode("utf-8", errors="replace")[:500]
            raise RuntimeError("llama-server a répondu %d : %s" % (reponse.status, detail))
        while True:
            ligne = reponse.readline()
            if not ligne:
                break
            ligne = ligne.decode("utf-8", errors="replace").strip()
            if not ligne.startswith("data:"):
                continue
            donnee = ligne[5:].strip()
            if donnee == "[DONE]":
                break
            try:
                objet = json.loads(donnee)
            except ValueError:
                continue
            t = objet.get("timings")
            if t and stats is not None:
                stats.update({
                    "prompt_n": t.get("prompt_n"), "prompt_par_s": round(t.get("prompt_per_second") or 0, 1),
                    "predicted_n": t.get("predicted_n"), "predicted_par_s": round(t.get("predicted_per_second") or 0, 1),
                })
            for choix in objet.get("choices", []):
                delta = choix.get("delta", {})
                texte = delta.get("content")
                if texte:
                    yield texte
                if choix.get("finish_reason") == "length":
                    yield "\n\n[Réponse coupée : limite de longueur atteinte (réglage « ia_max_tokens »).]"
    finally:
        connexion.close()

