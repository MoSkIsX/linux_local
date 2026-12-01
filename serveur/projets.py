"""Gestion des projets locaux : fichiers, copies de secours, import, export."""
import base64
import io
import json
import os
import re
import shutil
import time
import zipfile

import config
import classfile

NOM_VALIDE = re.compile(r"^[\w\-]{1,60}$", re.UNICODE)
DOSSIERS_CACHES = {"build", ".atelier"}
EXTENSIONS_BINAIRES = {".class", ".jar", ".zip", ".png", ".jpg", ".jpeg", ".gif", ".pdf", ".gguf"}
TAILLE_MAX_TEXTE = 2 * 1024 * 1024

MAIN_PAR_DEFAUT = """public class Main {
    public static void main(String[] args) {
        System.out.println("Bonjour !");
    }
}
"""


class ErreurProjet(Exception):
    pass


def _verifier_nom(nom):
    if not nom or not NOM_VALIDE.match(nom):
        raise ErreurProjet("Nom de projet invalide (lettres, chiffres, - et _ uniquement, 60 caractères max).")
    return nom


def dossier_projet(nom, doit_exister=True):
    _verifier_nom(nom)
    chemin = os.path.join(config.DOSSIER_PROJETS, nom)
    if doit_exister and not os.path.isdir(chemin):
        raise ErreurProjet("Projet introuvable : " + nom)
    return chemin


def chemin_sur(projet, relatif, ecriture=False):
    """Renvoie un chemin absolu garanti à l'intérieur du projet."""
    base = os.path.realpath(dossier_projet(projet))
    relatif = (relatif or "").replace("\\", "/").lstrip("/")
    if not relatif:
        raise ErreurProjet("Chemin de fichier vide.")
    absolu = os.path.realpath(os.path.join(base, relatif))
    if not absolu.startswith(base + os.sep):
        raise ErreurProjet("Chemin hors du projet refusé : " + relatif)
    premier = os.path.relpath(absolu, base).split(os.sep)[0]
    if ecriture and premier in DOSSIERS_CACHES:
        raise ErreurProjet("Ce dossier est géré par l'atelier : " + premier)
    return absolu


def lister_projets():
    os.makedirs(config.DOSSIER_PROJETS, exist_ok=True)
    resultat = []
    for nom in sorted(os.listdir(config.DOSSIER_PROJETS), key=str.lower):
        chemin = os.path.join(config.DOSSIER_PROJETS, nom)
        if os.path.isdir(chemin) and NOM_VALIDE.match(nom):
            resultat.append({"nom": nom, "modifie": os.path.getmtime(chemin)})
    return resultat


def creer_projet(nom, exemple_id=None):
    dossier = dossier_projet(nom, doit_exister=False)
    if os.path.exists(dossier):
        raise ErreurProjet("Un projet porte déjà ce nom : " + nom)
    if exemple_id:
        source = _dossier_exemple(exemple_id)
        shutil.copytree(source, dossier, ignore=shutil.ignore_patterns("build", "exemple.json"))
        os.makedirs(os.path.join(dossier, "src"), exist_ok=True)
        meta = lire_meta_exemple(exemple_id)
        reglages = {"classe": meta.get("classe_principale", ""), "args": "", "entree": meta.get("entree", "")}
    else:
        os.makedirs(os.path.join(dossier, "src"))
        with open(os.path.join(dossier, "src", "Main.java"), "w", encoding="utf-8") as f:
            f.write(MAIN_PAR_DEFAUT)
        reglages = {"classe": "Main", "args": "", "entree": ""}
    os.makedirs(os.path.join(dossier, "lib", "classes"), exist_ok=True)
    os.makedirs(os.path.join(dossier, ".atelier", "sauvegardes"), exist_ok=True)
    ecrire_reglages(nom, reglages)
    return nom


def _dossier_exemple(exemple_id):
    if not NOM_VALIDE.match(exemple_id or ""):
        raise ErreurProjet("Exemple invalide.")
    chemin = os.path.join(config.DOSSIER_EXEMPLES, exemple_id)
    if not os.path.isfile(os.path.join(chemin, "exemple.json")):
        raise ErreurProjet("Exemple introuvable : " + exemple_id)
    return chemin


def lire_meta_exemple(exemple_id):
    with open(os.path.join(_dossier_exemple(exemple_id), "exemple.json"), encoding="utf-8") as f:
        return json.load(f)


def _categorie(relatif):
    parties = relatif.split("/")
    if parties[0] == "src" and relatif.endswith(".java"):
        return "source"
    if parties[0] == "lib" and relatif.endswith(".jar"):
        return "jar"
    if parties[0] == "lib" and relatif.endswith(".class"):
        return "classe"
    if parties[0] == "decompile":
        return "decompile"
    return "autre"


def lister_fichiers(projet):
    base = dossier_projet(projet)
    fichiers = []
    for dossier, sous, noms in os.walk(base):
        rel_dossier = os.path.relpath(dossier, base)
        if rel_dossier == ".":
            sous[:] = [s for s in sous if s not in DOSSIERS_CACHES]
        sous.sort()
        for nom in sorted(noms):
            rel = os.path.normpath(os.path.join(rel_dossier, nom)).replace(os.sep, "/")
            fichiers.append({
                "chemin": rel,
                "taille": os.path.getsize(os.path.join(dossier, nom)),
                "categorie": _categorie(rel),
                "binaire": os.path.splitext(nom)[1].lower() in EXTENSIONS_BINAIRES,
            })
    return fichiers


def lire_fichier(projet, relatif):
    chemin = chemin_sur(projet, relatif)
    if not os.path.isfile(chemin):
        raise ErreurProjet("Fichier introuvable : " + relatif)
    if os.path.splitext(chemin)[1].lower() in EXTENSIONS_BINAIRES:
        raise ErreurProjet("Fichier binaire : utilisez l'onglet « Bibliothèques » (javap, décompilation).")
    if os.path.getsize(chemin) > TAILLE_MAX_TEXTE:
        raise ErreurProjet("Fichier trop volumineux pour l'éditeur.")
    with open(chemin, "r", encoding="utf-8", errors="replace") as f:
        return f.read()


def _sauvegarder_copie(projet, absolu):
    """Copie de secours d'un fichier existant dans .atelier/sauvegardes/<horodatage>/."""
    if not os.path.isfile(absolu):
        return None
    base = os.path.realpath(dossier_projet(projet))
    rel = os.path.relpath(absolu, base)
    horodatage = time.strftime("%Y%m%d-%H%M%S") + "-%03d" % (int(time.time() * 1000) % 1000)
    dest = os.path.join(base, ".atelier", "sauvegardes", horodatage, rel)
    os.makedirs(os.path.dirname(dest), exist_ok=True)
    shutil.copy2(absolu, dest)
    return horodatage


def ecrire_fichier(projet, relatif, contenu):
    chemin = chemin_sur(projet, relatif, ecriture=True)
    copie = None
    if os.path.isfile(chemin):
        with open(chemin, "r", encoding="utf-8", errors="replace") as f:
            if f.read() == contenu:
                return {"modifie": False, "copie": None}
        copie = _sauvegarder_copie(projet, chemin)
    os.makedirs(os.path.dirname(chemin), exist_ok=True)
    with open(chemin, "w", encoding="utf-8", newline="\n") as f:
        f.write(contenu)
    return {"modifie": True, "copie": copie}


def supprimer_fichier(projet, relatif):
    chemin = chemin_sur(projet, relatif, ecriture=True)
    if not os.path.isfile(chemin):
        raise ErreurProjet("Fichier introuvable : " + relatif)
    copie = _sauvegarder_copie(projet, chemin)
    os.remove(chemin)
    return {"copie": copie}


def renommer_fichier(projet, ancien, nouveau):
    src = chemin_sur(projet, ancien, ecriture=True)
    dst = chemin_sur(projet, nouveau, ecriture=True)
    if not os.path.isfile(src):
        raise ErreurProjet("Fichier introuvable : " + ancien)
    if os.path.exists(dst):
        raise ErreurProjet("Le fichier existe déjà : " + nouveau)
    _sauvegarder_copie(projet, src)
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    os.rename(src, dst)


def lister_sauvegardes(projet, relatif):
    base = os.path.join(dossier_projet(projet), ".atelier", "sauvegardes")
    resultat = []
    if os.path.isdir(base):
        for horodatage in sorted(os.listdir(base), reverse=True):
            candidat = os.path.join(base, horodatage, relatif)
            if os.path.isfile(candidat):
                resultat.append(horodatage)
    return resultat


def lire_sauvegarde(projet, relatif, horodatage):
    if not re.match(r"^[\d\-]+$", horodatage or ""):
        raise ErreurProjet("Sauvegarde invalide.")
    chemin_sur(projet, relatif)  # contrôle du chemin
    base = os.path.realpath(os.path.join(dossier_projet(projet), ".atelier", "sauvegardes", horodatage))
    chemin = os.path.realpath(os.path.join(base, relatif))
    if not chemin.startswith(base + os.sep) or not os.path.isfile(chemin):
        raise ErreurProjet("Sauvegarde introuvable.")
    with open(chemin, "r", encoding="utf-8", errors="replace") as f:
        return f.read()


# --- Import -------------------------------------------------------------

def _destination_java(nom, contenu):
    m = re.search(r"^\s*package\s+([\w.]+)\s*;", contenu, re.MULTILINE)
    base = os.path.basename(nom)
    if m:
        return "src/" + m.group(1).replace(".", "/") + "/" + base
    return "src/" + base


def _importer_un(projet, nom, donnees, rapport):
    nom = nom.replace("\\", "/")
    base = os.path.basename(nom)
    if not base or base.startswith("."):
        return
    ext = os.path.splitext(base)[1].lower()
    if ext == ".java":
        texte = donnees.decode("utf-8", errors="replace")
        dest = _destination_java(nom, texte)
    elif ext == ".class":
        try:
            info = classfile.lire(donnees)
        except classfile.ErreurClasse as e:
            rapport.append({"fichier": nom, "erreur": "Fichier .class illisible : " + str(e)})
            return
        dest = "lib/classes/" + info["nom_interne"] + ".class"
    elif ext == ".jar":
        try:
            zipfile.ZipFile(io.BytesIO(donnees)).namelist()
        except zipfile.BadZipFile:
            rapport.append({"fichier": nom, "erreur": "Archive .jar invalide."})
            return
        dest = "lib/" + base
    elif ext == ".zip":
        try:
            archive = zipfile.ZipFile(io.BytesIO(donnees))
        except zipfile.BadZipFile:
            rapport.append({"fichier": nom, "erreur": "Archive .zip invalide."})
            return
        for entree in archive.infolist():
            if entree.is_dir() or entree.file_size > 50 * 1024 * 1024:
                continue
            if "/build/" in "/" + entree.filename or "/.atelier/" in "/" + entree.filename:
                continue
            _importer_un(projet, entree.filename, archive.read(entree), rapport)
        return
    else:
        dest = base
    absolu = chemin_sur(projet, dest, ecriture=True)
    copie = None
    if os.path.isfile(absolu):
        with open(absolu, "rb") as f:
            if f.read() == donnees:
                rapport.append({"fichier": nom, "destination": dest, "info": "identique, ignoré"})
                return
        copie = _sauvegarder_copie(projet, absolu)
    os.makedirs(os.path.dirname(absolu), exist_ok=True)
    with open(absolu, "wb") as f:
        f.write(donnees)
    ligne = {"fichier": nom, "destination": dest}
    if copie:
        ligne["info"] = "ancienne version sauvegardée (" + copie + ")"
    rapport.append(ligne)


def importer(projet, fichiers):
    """fichiers : liste de {nom, base64}. Les .class sont rangés selon leur package réel."""
    dossier_projet(projet)
    rapport = []
    for f in fichiers:
        try:
            donnees = base64.b64decode(f.get("base64", ""))
        except (ValueError, TypeError):
            rapport.append({"fichier": f.get("nom"), "erreur": "Contenu illisible."})
            continue
        try:
            _importer_un(projet, f.get("nom", ""), donnees, rapport)
        except ErreurProjet as e:
            rapport.append({"fichier": f.get("nom"), "erreur": str(e)})
    return rapport


def exporter(projet):
    """Archive zip du projet (sans build/ ni copies de secours)."""
    base = dossier_projet(projet)
    tampon = io.BytesIO()
    with zipfile.ZipFile(tampon, "w", zipfile.ZIP_DEFLATED) as z:
        for dossier, sous, noms in os.walk(base):
            rel_dossier = os.path.relpath(dossier, base)
            if rel_dossier == ".":
                sous[:] = [s for s in sous if s != "build"]
            if rel_dossier.replace(os.sep, "/").startswith(".atelier/sauvegardes"):
                continue
            for nom in noms:
                absolu = os.path.join(dossier, nom)
                z.write(absolu, os.path.join(projet, os.path.relpath(absolu, base)))
    return tampon.getvalue()


# --- Réglages et consignes ---------------------------------------------

def _fichier_atelier(projet, nom):
    dossier = os.path.join(dossier_projet(projet), ".atelier")
    os.makedirs(dossier, exist_ok=True)
    return os.path.join(dossier, nom)


def lire_reglages(projet):
    try:
        with open(_fichier_atelier(projet, "reglages.json"), encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError):
        return {"classe": "", "args": "", "entree": ""}


def ecrire_reglages(projet, reglages):
    propre = {k: str(reglages.get(k, "")) for k in ("classe", "args", "entree")}
    with open(_fichier_atelier(projet, "reglages.json"), "w", encoding="utf-8") as f:
        json.dump(propre, f, ensure_ascii=False, indent=2)
    return propre


def lire_consignes(projet):
    try:
        with open(_fichier_atelier(projet, "consignes.json"), encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError):
        return []


def ajouter_consigne(projet, mode, texte, reponse=""):
    liste = lire_consignes(projet)
    liste.append({"date": time.strftime("%Y-%m-%d %H:%M:%S"), "mode": mode,
                  "texte": texte, "reponse": reponse[:20000]})
    liste = liste[-200:]
    with open(_fichier_atelier(projet, "consignes.json"), "w", encoding="utf-8") as f:
        json.dump(liste, f, ensure_ascii=False, indent=1)
    return liste
