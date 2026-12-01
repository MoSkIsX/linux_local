"""Chemins et réglages de l'atelier (bibliothèque standard uniquement)."""
import json
import os
import threading

RACINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DOSSIER_WEB = os.path.join(RACINE, "web")
DOSSIER_FICHES = os.path.join(RACINE, "docs", "fiches")
DOSSIER_EXEMPLES = os.path.join(RACINE, "exemples")
# ATELIER_PROJETS / ATELIER_CONFIG permettent d'isoler les tests automatiques
DOSSIER_PROJETS = os.environ.get("ATELIER_PROJETS") or os.path.join(RACINE, "projets")
DOSSIER_OUTILS = os.path.join(RACINE, "outils")
DOSSIER_MODELES = os.path.join(RACINE, "modeles")
FICHIER_CONFIG = os.environ.get("ATELIER_CONFIG") or os.path.join(RACINE, "config.json")
CFR_JAR = os.path.join(DOSSIER_OUTILS, "cfr.jar")

DEFAUTS = {
    # Serveur de l'atelier (n'écoute que sur la machine locale)
    "port": 8080,
    # Exécution des programmes Java
    "delai_execution_s": 10,        # arrêt automatique après ce délai
    "memoire_java_mo": 256,         # -Xmx
    "pile_java_ko": 1024,           # -Xss (taille de pile d'un thread)
    "sortie_max_caracteres": 200000,  # au-delà, le programme est arrêté
    "delai_compilation_s": 120,
    # Chemin d'un JDK précis (vide = utiliser java/javac du PATH)
    "jdk": "",
    # Option --release de javac (vide = version du JDK installé)
    "release_javac": "",
    # IA locale (llama-server de llama.cpp)
    "ia_url": "http://127.0.0.1:8081",
    "ia_contexte_tokens": 4096,     # doit correspondre au -c de llama-server
    "ia_max_tokens": 1024,          # longueur maximale d'une réponse
    "ia_temperature": 0.2,
    "ia_extraits_doc": 2,           # nombre d'extraits de fiches ajoutés au contexte
}

_verrou = threading.Lock()


def charger():
    conf = dict(DEFAUTS)
    try:
        with open(FICHIER_CONFIG, "r", encoding="utf-8") as f:
            donnees = json.load(f)
        for cle, valeur in donnees.items():
            if cle in DEFAUTS:
                conf[cle] = valeur
    except (OSError, ValueError):
        pass
    # Adresse de l'IA choisie par scripts/lancer.sh (port libre trouvé au lancement)
    if os.environ.get("ATELIER_IA_URL"):
        conf["ia_url"] = os.environ["ATELIER_IA_URL"]
    return conf


FICHIER_JETON = os.path.join(RACINE, ".jeton")


def jeton():
    """Jeton secret exigé par l'API. Sur une machine partagée, d'autres comptes peuvent joindre 127.0.0.1 :
    seul le propriétaire du fichier .jeton (droits 600) peut piloter l'atelier."""
    if os.environ.get("ATELIER_JETON"):
        return os.environ["ATELIER_JETON"]
    try:
        with open(FICHIER_JETON, encoding="ascii") as f:
            valeur = f.read().strip()
        if len(valeur) >= 20:
            os.chmod(FICHIER_JETON, 0o600)
            return valeur
    except OSError:
        pass
    import secrets
    valeur = secrets.token_urlsafe(24)
    descripteur = os.open(FICHIER_JETON, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    with os.fdopen(descripteur, "w") as f:
        f.write(valeur + "\n")
    os.chmod(FICHIER_JETON, 0o600)
    return valeur


def enregistrer(modifs):
    """Met à jour config.json avec les clés connues ; renvoie la config complète."""
    with _verrou:
        conf = charger()
        for cle, valeur in modifs.items():
            if cle not in DEFAUTS:
                continue
            defaut = DEFAUTS[cle]
            try:
                if isinstance(defaut, bool):
                    valeur = bool(valeur)
                elif isinstance(defaut, int):
                    valeur = int(valeur)
                elif isinstance(defaut, float):
                    valeur = float(valeur)
                else:
                    valeur = str(valeur)
            except (TypeError, ValueError):
                continue
            conf[cle] = valeur
        with open(FICHIER_CONFIG, "w", encoding="utf-8") as f:
            json.dump(conf, f, indent=2, ensure_ascii=False)
        return conf
