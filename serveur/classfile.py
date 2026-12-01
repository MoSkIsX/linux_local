"""Lecture minimale du format .class (sans exécuter la classe).

On en extrait : le nom complet (avec package), la version de Java ciblée,
la super-classe, les interfaces et les classes référencées (pour signaler
les dépendances manquantes).
"""
import re
import struct


class ErreurClasse(Exception):
    pass


# Version du format -> version de Java
def version_java(majeure):
    if majeure >= 53:
        return majeure - 44
    return {52: 8, 51: 7, 50: 6, 49: 5}.get(majeure, 0)


_DESCRIPTEUR = re.compile(r"L([\w/$]+);")


def lire(donnees):
    if len(donnees) < 10 or donnees[:4] != b"\xca\xfe\xba\xbe":
        raise ErreurClasse("signature CAFEBABE absente")
    mineure, majeure, nb = struct.unpack(">HHH", donnees[4:10])
    pos = 10
    pool = [None] * nb
    i = 1
    try:
        while i < nb:
            tag = donnees[pos]
            pos += 1
            if tag == 1:  # Utf8
                (longueur,) = struct.unpack(">H", donnees[pos:pos + 2])
                pos += 2
                pool[i] = ("utf8", donnees[pos:pos + longueur].decode("utf-8", errors="replace"))
                pos += longueur
            elif tag in (3, 4):
                pos += 4
            elif tag in (5, 6):
                pos += 8
                i += 1  # occupe deux entrées
            elif tag == 7:
                pool[i] = ("classe", struct.unpack(">H", donnees[pos:pos + 2])[0])
                pos += 2
            elif tag in (8, 16, 19, 20):
                pos += 2
            elif tag in (9, 10, 11, 12, 17, 18):
                pos += 4
            elif tag == 15:
                pos += 3
            else:
                raise ErreurClasse("entrée de constantes inconnue (%d)" % tag)
            i += 1
        acces, this_idx, super_idx, nb_itf = struct.unpack(">HHHH", donnees[pos:pos + 8])
        pos += 8
        interfaces_idx = struct.unpack(">" + "H" * nb_itf, donnees[pos:pos + 2 * nb_itf])
    except (IndexError, struct.error):
        raise ErreurClasse("fichier tronqué ou corrompu")

    def nom_classe(idx):
        entree = pool[idx] if 0 < idx < nb else None
        if not entree or entree[0] != "classe":
            return None
        utf = pool[entree[1]]
        return utf[1] if utf else None

    this_nom = nom_classe(this_idx)
    if not this_nom:
        raise ErreurClasse("nom de classe introuvable")
    references = set()
    for entree in pool:
        if not entree:
            continue
        if entree[0] == "classe":
            utf = pool[entree[1]]
            if utf:
                nom = utf[1]
                if nom.startswith("["):
                    references.update(_DESCRIPTEUR.findall(nom))
                else:
                    references.add(nom)
        elif entree[0] == "utf8" and ("(" in entree[1] or entree[1].startswith("L")) and ";" in entree[1]:
            references.update(_DESCRIPTEUR.findall(entree[1]))
    references.discard(this_nom)
    genre = "classe"
    if acces & 0x2000:
        genre = "annotation"
    elif acces & 0x0200:
        genre = "interface"
    elif acces & 0x4000:
        genre = "enum"
    elif nom_classe(super_idx) == "java/lang/Record":
        genre = "record"
    elif acces & 0x0400:
        genre = "classe abstraite"
    return {
        "nom_interne": this_nom,
        "nom": this_nom.replace("/", "."),
        "package": this_nom.rsplit("/", 1)[0].replace("/", ".") if "/" in this_nom else "",
        "majeure": majeure,
        "java": version_java(majeure),
        "public": bool(acces & 0x0001),
        "genre": genre,
        "super": (nom_classe(super_idx) or "").replace("/", "."),
        "interfaces": [n.replace("/", ".") for n in (nom_classe(k) for k in interfaces_idx) if n],
        "references": sorted(references),
    }


PREFIXES_JDK = ("java/", "javax/", "jdk/", "sun/", "com/sun/", "org/w3c/", "org/xml/", "org/ietf/")


def est_classe_jdk(nom_interne):
    return nom_interne.startswith(PREFIXES_JDK)
