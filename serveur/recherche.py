"""Recherche locale simple dans les fiches et les exemples (aucun index externe)."""
import json
import os
import re
import threading
import unicodedata

import config

SYNONYMES = {
    "iterateur": ["iterator", "iterable", "hasnext"],
    "iterer": ["iterator", "iterable"],
    "parcourir": ["iterator", "for", "boucle"],
    "parcours": ["iterator", "for", "boucle"],
    "comparateur": ["comparator", "comparable", "compareto"],
    "comparer": ["comparator", "comparable", "compareto", "equals"],
    "ordre": ["comparator", "comparable"],
    "trier": ["tri", "sort", "comparator"],
    "tri": ["sort"],
    "classement": ["tri", "sort", "comparator"],
    "liste": ["list", "arraylist"],
    "tableau": ["array", "tableaux"],
    "chaine": ["string"],
    "texte": ["string"],
    "dictionnaire": ["map", "hashmap"],
    "associer": ["map", "hashmap"],
    "ensemble": ["set", "hashset"],
    "erreur": ["exception"],
    "exception": ["try", "catch"],
    "recursif": ["recursivite"],
    "recursive": ["recursivite"],
    "boucle": ["for", "while"],
    "heritage": ["extends", "super"],
    "heriter": ["extends", "heritage"],
    "enregistrement": ["record"],
    "lire": ["scanner"],
    "saisie": ["scanner"],
    "clavier": ["scanner"],
    "entree": ["scanner"],
    "aleatoire": ["random"],
    "csv": ["files", "readalllines", "split"],
    "lit": ["scanner", "lire"],
    "constante": ["final", "static"],
    "egalite": ["equals", "hashcode"],
    "complexite": ["temps", "memoire"],
    "dichotomie": ["dichotomique", "binaire"],
    "factorielle": ["recursivite"],
    "pile": ["stack", "recursivite"],
    "objet": ["classe", "new"],
    "generique": ["generiques"],
}

# Mots trop généraux pour guider la recherche (consignes du type « Écris un programme qui… »)
MOTS_VIDES = set("""le la les un une des de du et ou en a au aux ce cet cette ces qui que quoi dont pour par sur dans avec
sans est sont etre avoir fait faire il elle on je tu nous vous ils mon ma mes ton ta tes son sa ses leur leurs plus moins
tres bien comme mais donc car si ne pas puis aussi tout tous toute toutes chaque entre
ecris ecrire ecrit complete completer complet corrige corriger explique expliquer donne donner affiche afficher
programme code fichier exemple java simple petit petite utilise utiliser cree creer""".split())

_FINS = ("ations", "ation", "ements", "ement", "ees", "ee", "es", "er", "ez", "e", "s")


def normaliser(texte):
    texte = unicodedata.normalize("NFD", texte.lower())
    return "".join(c for c in texte if unicodedata.category(c) != "Mn")


def racine(mot):
    for fin in _FINS:
        if mot.endswith(fin) and len(mot) - len(fin) >= 3:
            return mot[: -len(fin)]
    return mot


def mots(texte):
    return [racine(m) for m in re.findall(r"[a-z0-9]{2,}", normaliser(texte))]


def mots_requete(texte):
    """Mots d'une requête, sans les mots vides (s'il en reste au moins un)."""
    tous = re.findall(r"[a-z0-9]{2,}", normaliser(texte))
    utiles = [m for m in tous if m not in MOTS_VIDES]
    return [racine(m) for m in (utiles or tous)]


class Document:
    __slots__ = ("type", "id", "titre", "section", "texte", "compte", "titre_mots", "cles")

    def __init__(self, type_, ident, titre, section, texte, cles=""):
        self.type, self.id, self.titre, self.section, self.texte = type_, ident, titre, section, texte
        self.compte = {}
        for m in mots(texte):
            self.compte[m] = self.compte.get(m, 0) + 1
        self.titre_mots = set(mots(titre + " " + section))
        self.cles = set(mots(cles))


_index = []
_verrou = threading.Lock()


def lister_fiches():
    fiches = []
    if not os.path.isdir(config.DOSSIER_FICHES):
        return fiches
    for nom in sorted(os.listdir(config.DOSSIER_FICHES)):
        if not nom.endswith(".md"):
            continue
        with open(os.path.join(config.DOSSIER_FICHES, nom), encoding="utf-8") as f:
            texte = f.read()
        m = re.search(r"^# (.+)$", texte, re.MULTILINE)
        cles = re.search(r"^Mots-clés\s*:\s*(.+)$", texte, re.MULTILINE)
        fiches.append({"id": nom[:-3], "titre": m.group(1).strip() if m else nom,
                       "cles": cles.group(1) if cles else "", "texte": texte})
    return fiches


def lister_exemples():
    exemples = []
    if not os.path.isdir(config.DOSSIER_EXEMPLES):
        return exemples
    for nom in sorted(os.listdir(config.DOSSIER_EXEMPLES)):
        meta_chemin = os.path.join(config.DOSSIER_EXEMPLES, nom, "exemple.json")
        if not os.path.isfile(meta_chemin):
            continue
        with open(meta_chemin, encoding="utf-8") as f:
            meta = json.load(f)
        meta["id"] = nom
        exemples.append(meta)
    return exemples


def fichiers_exemple(exemple_id):
    base = os.path.join(config.DOSSIER_EXEMPLES, exemple_id)
    resultat = {}
    for dossier, _s, noms in os.walk(base):
        if os.sep + "build" in dossier:
            continue
        for nom in sorted(noms):
            if nom == "exemple.json" or nom.endswith(".class"):
                continue
            chemin = os.path.join(dossier, nom)
            with open(chemin, encoding="utf-8", errors="replace") as f:
                resultat[os.path.relpath(chemin, base).replace(os.sep, "/")] = f.read()
    return resultat


def reconstruire():
    docs = []
    for fiche in lister_fiches():
        sections = re.split(r"^(?=## )", fiche["texte"], flags=re.MULTILINE)
        for sec in sections:
            m = re.match(r"## (.+)", sec)
            titre_sec = m.group(1).strip() if m else ""
            docs.append(Document("fiche", fiche["id"], fiche["titre"], titre_sec, sec, fiche["cles"]))
    for ex in lister_exemples():
        if not re.match(r"^[\w\-]+$", ex["id"]):
            continue
        contenu = fichiers_exemple(ex["id"])
        texte = ex.get("description", "") + "\n" + "\n".join(
            "// %s\n%s" % (k, v) for k, v in contenu.items())
        docs.append(Document("exemple", ex["id"], ex.get("titre", ex["id"]), ex.get("chapitre", ""), texte,
                             " ".join(ex.get("motscles", [])) + " " + ex.get("description", "")))
    with _verrou:
        _index[:] = docs


def _correspond(q, m):
    if q == m:
        return True
    court, long_ = (q, m) if len(q) <= len(m) else (m, q)
    return len(court) >= 5 and long_.startswith(court)


def chercher(requete, limite=15, types=None):
    if not _index:
        reconstruire()
    termes = mots_requete(requete)
    if not termes:
        return []
    etendus = []
    for t in termes:
        poids = 1.0
        etendus.append((t, poids))
        for s in SYNONYMES.get(t, []):
            etendus.append((racine(s), 0.6))
    resultats = []
    with _verrou:
        index = list(_index)
    for doc in index:
        if types and doc.type not in types:
            continue
        score = 0.0
        trouves = set()
        for t, poids in etendus:
            sous = 0.0
            for m, n in doc.compte.items():
                if _correspond(t, m):
                    sous += min(n, 8)
            for m in doc.titre_mots:
                if _correspond(t, m):
                    sous += 12
            for m in doc.cles:
                if _correspond(t, m):
                    sous += 6
            if sous:
                trouves.add(t)
                score += poids * sous
        if not score:
            continue
        # bonus si plusieurs termes de la requête sont présents
        couverture = len([t for t in termes if t in trouves]) / len(termes)
        score *= 0.5 + couverture
        if doc.type == "fiche":
            score /= max(1.0, len(doc.texte) / 3000)
        resultats.append((score, doc))
    resultats.sort(key=lambda r: -r[0])
    sortie = []
    for score, doc in resultats[:limite]:
        sortie.append({"type": doc.type, "id": doc.id, "titre": doc.titre, "section": doc.section,
                       "score": round(score, 1), "extrait": _extrait(doc.texte, termes)})
    return sortie


def _extrait(texte, termes, taille=220):
    norm = normaliser(texte)
    pos = -1
    for t in termes:
        pos = norm.find(t)
        if pos >= 0:
            break
    debut = max(0, pos - 60) if pos >= 0 else 0
    morceau = texte[debut:debut + taille].replace("\n", " ")
    return ("…" if debut else "") + morceau + ("…" if debut + taille < len(texte) else "")


def passages(requete, nombre=2, taille_max=1500):
    """Extraits de fiches pertinents pour enrichir le contexte de l'IA."""
    if not _index:
        reconstruire()
    choisis = []
    for r in chercher(requete, limite=nombre * 3, types={"fiche"}):
        if r["score"] < 20:
            break                      # pas assez pertinent : mieux vaut ne rien ajouter
        for doc in _index:
            if doc.type == "fiche" and doc.id == r["id"] and doc.section == r["section"]:
                if doc.section:
                    choisis.append((doc.titre + " — " + doc.section, doc.texte[:taille_max]))
                break
        if len(choisis) >= nombre:
            break
    return choisis
