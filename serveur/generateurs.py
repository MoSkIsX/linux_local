"""Générateurs par formulaires (mode sans IA).

Ils adaptent des modèles prévus à l'avance : noms, types, champs, critères de tri...
Ils ne comprennent pas une consigne libre (c'est le rôle de l'IA).
"""
import re

TYPES_SIMPLES = {"String", "int", "long", "double", "boolean", "char"}
MOTS_RESERVES = set("""abstract assert boolean break byte case catch char class const continue default do double
else enum extends final finally float for goto if implements import instanceof int interface long native new
package private protected public return short static strictfp super switch synchronized this throw throws
transient try void volatile while true false null record var yield""".split())


class ErreurFormulaire(Exception):
    pass


def _ident(texte, quoi, majuscule=None):
    texte = (texte or "").strip()
    if not re.match(r"^[A-Za-z_][A-Za-z0-9_]*$", texte):
        raise ErreurFormulaire("%s invalide : « %s » (lettres sans accent, chiffres, _ ; pas d'espace)." % (quoi, texte))
    if texte in MOTS_RESERVES:
        raise ErreurFormulaire("%s : « %s » est un mot réservé de Java." % (quoi, texte))
    if majuscule is True and not texte[0].isupper():
        texte = texte[0].upper() + texte[1:]
    if majuscule is False and not texte[0].islower():
        texte = texte[0].lower() + texte[1:]
    return texte


def _champs(texte, types_autorises=TYPES_SIMPLES):
    champs = []
    for ligne in (texte or "").replace(",", "\n").splitlines():
        ligne = ligne.strip().rstrip(";")
        if not ligne:
            continue
        morceaux = ligne.split()
        if len(morceaux) != 2:
            raise ErreurFormulaire("Champ mal écrit : « %s ». Format attendu : type nom (ex. int age)." % ligne)
        type_, nom = morceaux
        if types_autorises and type_ not in types_autorises:
            raise ErreurFormulaire("Type « %s » non pris en charge ici. Types possibles : %s."
                                   % (type_, ", ".join(sorted(types_autorises))))
        champs.append((type_, _ident(nom, "Nom de champ", majuscule=False)))
    if not champs:
        raise ErreurFormulaire("Indiquez au moins un champ.")
    noms = [n for _t, n in champs]
    if len(set(noms)) != len(noms):
        raise ErreurFormulaire("Deux champs portent le même nom.")
    return champs


def _maj(nom):
    return nom[0].upper() + nom[1:]


_VALEURS = {
    "String": ['"Alice"', '"Bruno"', '"Chloé"', '"David"', '"Emma"'],
    "int": ["20", "19", "22", "19", "21"],
    "long": ["300L", "150L", "300L", "75L", "220L"],
    "double": ["14.5", "12.0", "16.25", "12.0", "9.75"],
    "boolean": ["true", "false", "true", "false", "true"],
    "char": ["'A'", "'C'", "'B'", "'A'", "'D'"],
}


def _valeur_exemple(type_, i, nom):
    if type_ == "String" and nom.lower() not in ("nom", "prenom", "name"):
        return '"%s%d"' % (nom, (i * 7) % 5 + 1)
    return _VALEURS[type_][i % 5]


def _comparateur(classe, criteres, champs):
    types = dict((n, t) for t, n in champs)
    lignes = []
    for i, (nom, desc) in enumerate(criteres):
        t = types[nom]
        ref = "%s::%s" % (classe, nom)
        if i == 0:
            if t == "int":
                expr = "Comparator.comparingInt(%s)" % ref
            elif t == "long":
                expr = "Comparator.comparingLong(%s)" % ref
            elif t == "double":
                expr = "Comparator.comparingDouble(%s)" % ref
            else:
                expr = "Comparator.comparing(%s)" % ref
            if desc:
                expr += ".reversed()"
            lignes.append(expr)
        else:
            if desc:
                if t in ("int", "long", "double"):
                    suffixe = {"int": "Int", "long": "Long", "double": "Double"}[t]
                    lignes.append(".thenComparing(Comparator.comparing%s(%s).reversed())" % (suffixe, ref))
                else:
                    lignes.append(".thenComparing(%s, Comparator.reverseOrder())" % ref)
            else:
                suffixe = {"int": "Int", "long": "Long", "double": "Double"}.get(t, "")
                lignes.append(".thenComparing%s(%s)" % (suffixe, ref))
    return "\n                ".join(lignes)


def _criteres(texte, champs):
    noms = [n for _t, n in champs]
    criteres = []
    for ligne in (texte or "").replace(",", "\n").splitlines():
        morceaux = ligne.split()
        if not morceaux:
            continue
        nom = morceaux[0]
        if nom not in noms:
            raise ErreurFormulaire("Critère de tri inconnu : « %s ». Champs disponibles : %s." % (nom, ", ".join(noms)))
        sens = morceaux[1].lower() if len(morceaux) > 1 else "croissant"
        criteres.append((nom, sens in ("desc", "decroissant", "décroissant", "d", "-")))
    return criteres


# ---------------------------------------------------------------------------

def gen_record(v):
    classe = _ident(v.get("nom"), "Nom du record", majuscule=True)
    champs = _champs(v.get("champs"))
    criteres = _criteres(v.get("tri"), champs)
    valider = v.get("validation") in (True, "true", "on", "1")
    params = ", ".join("%s %s" % (t, n) for t, n in champs)
    code = ["import java.util.Objects;", "", "/** Record %s : données immuables (accesseurs %s). */" % (
        classe, ", ".join(n + "()" for _t, n in champs)), "public record %s(%s) {" % (classe, params)]
    if valider:
        code.append("")
        code.append("    /** Constructeur compact : vérifie les valeurs avant de créer l'objet. */")
        code.append("    public %s {" % classe)
        for t, n in champs:
            if t == "String":
                code.append('        Objects.requireNonNull(%s, "%s ne doit pas être null");' % (n, n))
                code.append('        if (%s.isBlank()) {' % n)
                code.append('            throw new IllegalArgumentException("%s ne doit pas être vide");' % n)
                code.append("        }")
            elif t in ("int", "long", "double"):
                code.append("        if (%s < 0) {" % n)
                code.append('            throw new IllegalArgumentException("%s doit être positif ou nul : " + %s);' % (n, n))
                code.append("        }")
        code.append("    }")
    code.append("}")
    if not valider:
        code.remove("import java.util.Objects;")
        code.remove("")
    record_src = "\n".join(code) + "\n"

    exemples = []
    for i in range(5):
        exemples.append("                new %s(%s)" % (classe, ", ".join(_valeur_exemple(t, i, n) for t, n in champs)))
    main = ["import java.util.ArrayList;", "import java.util.Comparator;", "import java.util.List;", "",
            "public class Main {", "    public static void main(String[] args) {",
            "        List<%s> liste = new ArrayList<>(List.of(" % classe, ",\n".join(exemples), "        ));",
            "",
            '        System.out.println("Avant le tri :");',
            "        for (%s e : liste) {" % classe,
            '            System.out.println("  " + e);', "        }"]
    if criteres:
        description = ", puis ".join("%s %s" % (n, "décroissant" if d else "croissant") for n, d in criteres)
        main += ["",
                 "        // Tri : %s" % description,
                 "        Comparator<%s> ordre = %s;" % (classe, _comparateur(classe, criteres, champs)),
                 "        liste.sort(ordre);",
                 "",
                 '        System.out.println("Après le tri (%s) :");' % description,
                 "        for (%s e : liste) {" % classe,
                 '            System.out.println("  " + e);', "        }"]
    t0, n0 = champs[0]
    main += ["",
             "        // Accès à un composant avec son accesseur :",
             '        System.out.println("%s du premier : " + liste.get(0).%s());' % (n0, n0),
             "        // equals compare les valeurs de tous les composants :",
             "        %s copie = new %s(%s);" % (classe, classe, ", ".join("liste.get(0).%s()" % n for _t, n in champs)),
             '        System.out.println("copie.equals(premier) = " + copie.equals(liste.get(0)));']
    if valider:
        valeurs_invalides = []
        for t, n in champs:
            valeurs_invalides.append({"String": '""', "int": "-1", "long": "-1L", "double": "-1.0"}.get(t, _valeur_exemple(t, 0, n)))
        main += ["",
                 "        // La validation refuse les valeurs incorrectes :",
                 "        try {",
                 "            new %s(%s);" % (classe, ", ".join(valeurs_invalides)),
                 "        } catch (IllegalArgumentException e) {",
                 '            System.out.println("Refusé : " + e.getMessage());',
                 "        }"]
    main += ["    }", "}"]
    if not criteres:
        main.remove("import java.util.Comparator;")
    return {"fichiers": {"src/%s.java" % classe: record_src, "src/Main.java": "\n".join(main) + "\n"},
            "classe": "Main",
            "explication": "Record %s avec %d composant(s)%s. Main crée 5 exemples%s." % (
                classe, len(champs), " et validation dans le constructeur compact" if valider else "",
                " et les trie avec un Comparator" if criteres else "")}


def gen_classe(v):
    classe = _ident(v.get("nom"), "Nom de la classe", majuscule=True)
    champs = _champs(v.get("champs"))
    setters = v.get("setters") in (True, "true", "on", "1")
    egalite = v.get("egalite") in (True, "true", "on", "1")
    l = []
    if egalite:
        l += ["import java.util.Objects;", ""]
    l += ["/** Classe %s : attributs privés (encapsulation), accès par méthodes. */" % classe,
          "public class %s {" % classe]
    for t, n in champs:
        l.append("    private %s%s %s;" % ("" if setters else "final ", t, n))
    l += ["", "    public %s(%s) {" % (classe, ", ".join("%s %s" % (t, n) for t, n in champs))]
    for _t, n in champs:
        l.append("        this.%s = %s;" % (n, n))
    l.append("    }")
    for t, n in champs:
        prefixe = "is" if t == "boolean" else "get"
        l += ["", "    public %s %s%s() {" % (t, prefixe, _maj(n)), "        return %s;" % n, "    }"]
        if setters:
            l += ["", "    public void set%s(%s %s) {" % (_maj(n), t, n), "        this.%s = %s;" % (n, n), "    }"]
    l += ["", "    @Override", "    public String toString() {",
          '        return "%s{" + %s + "}";' % (classe, ' + ", " + '.join('"%s=" + %s' % (n, n) for _t, n in champs)),
          "    }"]
    if egalite:
        comparaisons = []
        for t, n in champs:
            if t == "double":
                comparaisons.append("Double.compare(%s, autre.%s) == 0" % (n, n))
            elif t in ("int", "long", "boolean", "char"):
                comparaisons.append("%s == autre.%s" % (n, n))
            else:
                comparaisons.append("Objects.equals(%s, autre.%s)" % (n, n))
        l += ["", "    @Override", "    public boolean equals(Object o) {",
              "        if (this == o) {", "            return true;", "        }",
              "        if (!(o instanceof %s)) {" % classe, "            return false;", "        }",
              "        %s autre = (%s) o;" % (classe, classe),
              "        return " + "\n                && ".join(comparaisons) + ";", "    }",
              "", "    @Override", "    public int hashCode() {",
              "        return Objects.hash(%s);" % ", ".join(n for _t, n in champs), "    }"]
    l.append("}")
    t0, n0 = champs[0]
    getter0 = ("is" if t0 == "boolean" else "get") + _maj(n0)
    m = ["public class Main {", "    public static void main(String[] args) {",
         "        %s a = new %s(%s);" % (classe, classe, ", ".join(_valeur_exemple(t, 0, n) for t, n in champs)),
         "        %s b = new %s(%s);" % (classe, classe, ", ".join(_valeur_exemple(t, 2, n) for t, n in champs)),
         '        System.out.println(a);', '        System.out.println(b);',
         '        System.out.println("%s de a : " + a.%s());' % (n0, getter0)]
    if setters:
        m += ["        a.set%s(%s);" % (_maj(n0), _valeur_exemple(t0, 3, n0)),
              '        System.out.println("Après modification : " + a);']
    if egalite:
        m += ["        %s c = new %s(%s);" % (classe, classe, ", ".join("a.%s%s()" % ("is" if t == "boolean" else "get", _maj(n)) for t, n in champs)),
              '        System.out.println("a.equals(c) = " + a.equals(c) + " ; mêmes hashCode : " + (a.hashCode() == c.hashCode()));']
    m += ["    }", "}"]
    return {"fichiers": {"src/%s.java" % classe: "\n".join(l) + "\n", "src/Main.java": "\n".join(m) + "\n"},
            "classe": "Main",
            "explication": "Classe %s encapsulée (attributs private, constructeur, accesseurs%s%s)." % (
                classe, ", modificateurs" if setters else "", ", equals/hashCode" if egalite else "")}


_TRIS_INT = {
    "selection": """    /** Tri par sélection : O(n²) comparaisons dans tous les cas, en place, non stable. */
    public static void trier(int[] t) {
        for (int i = 0; i < t.length - 1; i++) {
            int iMin = i;
            for (int j = i + 1; j < t.length; j++) {
                if (t[j] < t[iMin]) {
                    iMin = j;
                }
            }
            int tmp = t[i];
            t[i] = t[iMin];
            t[iMin] = tmp;
            trace(t, "étape " + (i + 1) + " (minimum placé en " + i + ")");
        }
    }
""",
    "insertion": """    /** Tri par insertion : O(n²) au pire, O(n) si déjà trié, en place, stable. */
    public static void trier(int[] t) {
        for (int i = 1; i < t.length; i++) {
            int cle = t[i];
            int j = i - 1;
            while (j >= 0 && t[j] > cle) {
                t[j + 1] = t[j];
                j--;
            }
            t[j + 1] = cle;
            trace(t, "étape " + i + " (insertion de " + cle + ")");
        }
    }
""",
    "bulles": """    /** Tri à bulles : O(n²) au pire, O(n) si déjà trié (arrêt anticipé), en place, stable. */
    public static void trier(int[] t) {
        for (int fin = t.length - 1; fin > 0; fin--) {
            boolean echange = false;
            for (int j = 0; j < fin; j++) {
                if (t[j] > t[j + 1]) {
                    int tmp = t[j];
                    t[j] = t[j + 1];
                    t[j + 1] = tmp;
                    echange = true;
                }
            }
            trace(t, "passe terminée, le plus grand est en position " + fin);
            if (!echange) {
                return;
            }
        }
    }
""",
    "fusion": """    /** Tri fusion : O(n log n) dans tous les cas, stable, mémoire auxiliaire O(n). */
    public static void trier(int[] t) {
        if (t.length > 1) {
            trierFusion(t, new int[t.length], 0, t.length - 1);
        }
    }

    private static void trierFusion(int[] t, int[] aux, int debut, int fin) {
        if (debut >= fin) {
            return;                       // cas de base : 0 ou 1 élément
        }
        int milieu = (debut + fin) / 2;
        trierFusion(t, aux, debut, milieu);
        trierFusion(t, aux, milieu + 1, fin);
        fusionner(t, aux, debut, milieu, fin);
        trace(t, "fusion de [" + debut + ".." + fin + "]");
    }

    private static void fusionner(int[] t, int[] aux, int debut, int milieu, int fin) {
        for (int k = debut; k <= fin; k++) {
            aux[k] = t[k];
        }
        int i = debut;
        int j = milieu + 1;
        for (int k = debut; k <= fin; k++) {
            if (i > milieu) {
                t[k] = aux[j++];
            } else if (j > fin) {
                t[k] = aux[i++];
            } else if (aux[j] < aux[i]) {   // < strict : garde la stabilité
                t[k] = aux[j++];
            } else {
                t[k] = aux[i++];
            }
        }
    }
""",
    "rapide": """    /** Tri rapide : O(n log n) en moyenne, O(n²) au pire, en place, non stable. */
    public static void trier(int[] t) {
        trierRapide(t, 0, t.length - 1);
    }

    private static void trierRapide(int[] t, int debut, int fin) {
        if (debut >= fin) {
            return;                       // cas de base
        }
        int p = partitionner(t, debut, fin);
        trace(t, "pivot " + t[p] + " placé en position " + p);
        trierRapide(t, debut, p - 1);
        trierRapide(t, p + 1, fin);
    }

    /** Partition de Lomuto avec le pivot pris au milieu (évite le pire cas sur un tableau déjà trié). */
    private static int partitionner(int[] t, int debut, int fin) {
        int milieu = debut + (fin - debut) / 2;
        echanger(t, milieu, fin);
        int pivot = t[fin];
        int i = debut;
        for (int j = debut; j < fin; j++) {
            if (t[j] < pivot) {
                echanger(t, i, j);
                i++;
            }
        }
        echanger(t, i, fin);
        return i;
    }

    private static void echanger(int[] t, int a, int b) {
        int tmp = t[a];
        t[a] = t[b];
        t[b] = tmp;
    }
""",
}

NOMS_TRIS = {"selection": "Selection", "insertion": "Insertion", "bulles": "Bulles", "fusion": "Fusion",
             "rapide": "Rapide"}


def gen_tri(v):
    algo = v.get("algorithme", "insertion")
    if algo not in _TRIS_INT:
        raise ErreurFormulaire("Algorithme inconnu.")
    trace = v.get("trace") in (True, "true", "on", "1")
    classe = "Tri" + NOMS_TRIS[algo]
    valeurs = v.get("valeurs") or "5 2 9 1 5 6"
    try:
        nombres = [int(x) for x in valeurs.replace(",", " ").split()]
    except ValueError:
        raise ErreurFormulaire("Valeurs : entiers séparés par des espaces.")
    corps = _TRIS_INT[algo]
    code = ("import java.util.Arrays;\nimport java.util.Random;\n\npublic class %s {\n\n"
            "    /** Mettre à true pour afficher le déroulement du tri. */\n"
            "    static boolean afficherEtapes = %s;\n\n%s\n"
            "    private static void trace(int[] t, String message) {\n"
            "        if (afficherEtapes) {\n"
            "            System.out.println(\"  \" + Arrays.toString(t) + \"  <- \" + message);\n"
            "        }\n    }\n\n"
            "    public static void main(String[] args) {\n"
            "        int[] t = {%s};\n"
            "        System.out.println(\"Départ : \" + Arrays.toString(t));\n"
            "        trier(t);\n"
            "        System.out.println(\"Trié   : \" + Arrays.toString(t));\n\n"
            "        // Test : comparaison avec Arrays.sort sur 1000 tableaux aléatoires\n"
            "        afficherEtapes = false;\n"
            "        Random hasard = new Random(42);\n"
            "        int echecs = 0;\n"
            "        for (int essai = 0; essai < 1000; essai++) {\n"
            "            int[] a = new int[hasard.nextInt(20)];\n"
            "            for (int i = 0; i < a.length; i++) {\n"
            "                a[i] = hasard.nextInt(10) - 5;\n"
            "            }\n"
            "            int[] attendu = a.clone();\n"
            "            Arrays.sort(attendu);\n"
            "            trier(a);\n"
            "            if (!Arrays.equals(a, attendu)) {\n"
            "                echecs++;\n"
            "            }\n"
            "        }\n"
            "        System.out.println(echecs == 0 ? \"Tests : OK (1000 tableaux)\" : \"Tests : \" + echecs + \" ÉCHEC(S)\");\n"
            "    }\n}\n") % (classe, "true" if trace else "false", corps, ", ".join(str(n) for n in nombres))
    return {"fichiers": {"src/%s.java" % classe: code}, "classe": classe,
            "explication": "Tri %s sur un int[] avec %s et un test automatique contre Arrays.sort." % (
                algo, "affichage des étapes" if trace else "affichage désactivé (afficherEtapes = false)")}


def gen_iterable(v):
    classe = _ident(v.get("nom"), "Nom de la collection", majuscule=True)
    type_ = (v.get("type") or "String").strip()
    if type_ not in ("String", "Integer", "Double", "Character", "Long", "Boolean"):
        type_ = _ident(type_, "Type des éléments", majuscule=True)
    avec_remove = v.get("remove") in (True, "true", "on", "1")
    remove = ""
    if avec_remove:
        remove = """
        /** Supprime le dernier élément renvoyé par next() (une seule fois par next). */
        @Override
        public void remove() {
            if (dernier < 0) {
                throw new IllegalStateException("appeler next() avant remove()");
            }
            for (int k = dernier; k < taille - 1; k++) {
                elements[k] = elements[k + 1];
            }
            elements[taille - 1] = null;
            taille--;
            position = dernier;      // l'élément suivant a glissé à cette place
            dernier = -1;
        }
"""
    code = """import java.util.Arrays;
import java.util.Iterator;
import java.util.NoSuchElementException;

/** Collection simple de %(T)s, utilisable dans un for-each car elle implémente Iterable. */
public class %(C)s implements Iterable<%(T)s> {
    private Object[] elements = new Object[4];
    private int taille = 0;

    public void ajouter(%(T)s e) {
        if (taille == elements.length) {
            elements = Arrays.copyOf(elements, taille * 2);   // agrandissement
        }
        elements[taille] = e;
        taille++;
    }

    public int taille() {
        return taille;
    }

    @SuppressWarnings("unchecked")
    public %(T)s get(int i) {
        if (i < 0 || i >= taille) {
            throw new IndexOutOfBoundsException("indice " + i + ", taille " + taille);
        }
        return (%(T)s) elements[i];
    }

    @Override
    public Iterator<%(T)s> iterator() {
        return new Parcours();
    }

    /** Itérateur : retient la position du prochain élément. */
    private class Parcours implements Iterator<%(T)s> {
        private int position = 0;
        private int dernier = -1;

        @Override
        public boolean hasNext() {
            return position < taille;
        }

        @Override
        @SuppressWarnings("unchecked")
        public %(T)s next() {
            if (!hasNext()) {
                throw new NoSuchElementException("fin du parcours");
            }
            dernier = position;
            position++;
            return (%(T)s) elements[dernier];
        }
%(R)s    }
}
""" % {"C": classe, "T": type_, "R": remove}
    exemples = {"String": ['"pomme"', '"kiwi"', '"poire"', '"banane"', '"cerise"'],
                "Integer": ["4", "8", "15", "16", "23"], "Double": ["1.5", "2.0", "3.25", "4.0", "0.5"],
                "Character": ["'a'", "'b'", "'c'", "'d'", "'e'"], "Long": ["1L", "2L", "3L", "4L", "5L"],
                "Boolean": ["true", "false", "true", "true", "false"]}
    valeurs = exemples.get(type_)
    if valeurs is None:
        valeurs = ["new %s(/* TODO : arguments */)" % type_] * 2
    m = ["import java.util.Iterator;", "", "public class Main {", "    public static void main(String[] args) {",
         "        %s c = new %s();" % (classe, classe)]
    for val in valeurs:
        m.append("        c.ajouter(%s);" % val)
    m += ["", '        System.out.println("Parcours avec for-each :");',
          "        for (%s e : c) {" % type_, '            System.out.println("  " + e);', "        }",
          "", '        System.out.println("Parcours explicite avec hasNext()/next() :");',
          "        Iterator<%s> it = c.iterator();" % type_, "        while (it.hasNext()) {",
          '            System.out.println("  " + it.next());', "        }"]
    if avec_remove:
        m += ["", "        // Suppression pendant le parcours : uniquement avec it.remove()",
              "        Iterator<%s> it2 = c.iterator();" % type_,
              "        int indice = 0;",
              "        while (it2.hasNext()) {",
              "            it2.next();",
              "            if (indice % 2 == 0) {",
              "                it2.remove();   // supprime un élément sur deux",
              "            }",
              "            indice++;",
              "        }",
              '        System.out.println("Après suppression d\'un élément sur deux : " + c.taille() + " élément(s)");',
              "        for (%s e : c) {" % type_, '            System.out.println("  " + e);', "        }"]
    m += ["", "        try {", "            it.next();", "        } catch (java.util.NoSuchElementException e) {",
          '            System.out.println("Fin d\'itération : " + e);', "        }", "    }", "}"]
    return {"fichiers": {"src/%s.java" % classe: code, "src/Main.java": "\n".join(m) + "\n"}, "classe": "Main",
            "explication": "Collection %s<%s> implémentant Iterable, avec un itérateur interne%s." % (
                classe, type_, " qui gère remove()" if avec_remove else "")}


_RECURSIFS = {
    "factorielle": ("Factorielle", """    /** n! = n × (n-1)! ; cas de base 0! = 1. Temps O(n), pile O(n). */
    public static long factorielle(int n) {
        if (n < 0) {
            throw new IllegalArgumentException("n doit être >= 0");
        }
        if (n == 0) {
            return 1;                               // cas de base
        }
        return n * factorielle(n - 1);             // progression : n diminue
    }

    /** Version itérative : même résultat, pile O(1). */
    public static long factorielleIterative(int n) {
        long r = 1;
        for (int i = 2; i <= n; i++) {
            r *= i;
        }
        return r;
    }
""", """        verifier(factorielle(0) == 1, "0! = 1");
        verifier(factorielle(1) == 1, "1! = 1");
        verifier(factorielle(5) == 120, "5! = 120");
        verifier(factorielle(20) == 2432902008176640000L, "20! (limite du type long)");
        for (int n = 0; n <= 20; n++) {
            verifier(factorielle(n) == factorielleIterative(n), "récursif = itératif pour n=" + n);
        }
        System.out.println("5! = " + factorielle(5));
"""),
    "somme": ("SommeTableau", """    /** Somme des éléments à partir de l'indice i. Cas de base : i == longueur. Temps O(n), pile O(n). */
    public static int somme(int[] t, int i) {
        if (i == t.length) {
            return 0;                               // cas de base : plus rien à additionner
        }
        return t[i] + somme(t, i + 1);              // progression : i augmente
    }

    public static int sommeIterative(int[] t) {
        int s = 0;
        for (int x : t) {
            s += x;
        }
        return s;
    }
""", """        verifier(somme(new int[] {}, 0) == 0, "tableau vide");
        verifier(somme(new int[] {7}, 0) == 7, "un élément");
        verifier(somme(new int[] {1, 2, 3, 4}, 0) == 10, "1+2+3+4");
        verifier(somme(new int[] {-5, 5, -1}, 0) == -1, "valeurs négatives");
        int[] grand = new int[1000];
        java.util.Arrays.fill(grand, 2);
        verifier(somme(grand, 0) == sommeIterative(grand), "récursif = itératif (1000 éléments)");
        System.out.println("somme(1,2,3,4) = " + somme(new int[] {1, 2, 3, 4}, 0));
"""),
    "puissance": ("Puissance", """    /** x^n par exponentiation rapide : O(log n) appels. Cas de base n == 0. */
    public static long puissance(long x, int n) {
        if (n < 0) {
            throw new IllegalArgumentException("n doit être >= 0");
        }
        if (n == 0) {
            return 1;                               // cas de base
        }
        long moitie = puissance(x, n / 2);         // progression : n divisé par 2
        return (n % 2 == 0) ? moitie * moitie : moitie * moitie * x;
    }
""", """        verifier(puissance(2, 0) == 1, "2^0");
        verifier(puissance(2, 10) == 1024, "2^10");
        verifier(puissance(3, 5) == 243, "3^5");
        verifier(puissance(-2, 3) == -8, "(-2)^3");
        verifier(puissance(10, 18) == 1_000_000_000_000_000_000L, "10^18");
        System.out.println("2^10 = " + puissance(2, 10));
"""),
    "dichotomie": ("RechercheDichotomique", """    /** Indice de x dans le tableau TRIÉ t entre debut et fin (inclus), ou -1. O(log n). */
    public static int rechercher(int[] t, int x, int debut, int fin) {
        if (debut > fin) {
            return -1;                              // cas de base : zone vide, absent
        }
        int milieu = debut + (fin - debut) / 2;     // évite le débordement de (debut + fin)
        if (t[milieu] == x) {
            return milieu;                          // cas de base : trouvé
        } else if (x < t[milieu]) {
            return rechercher(t, x, debut, milieu - 1);   // moitié gauche
        } else {
            return rechercher(t, x, milieu + 1, fin);     // moitié droite
        }
    }

    public static int rechercher(int[] t, int x) {
        return rechercher(t, x, 0, t.length - 1);
    }
""", """        int[] t = {1, 3, 5, 7, 9, 11, 13};
        verifier(rechercher(t, 1) == 0, "premier élément");
        verifier(rechercher(t, 13) == 6, "dernier élément");
        verifier(rechercher(t, 7) == 3, "élément du milieu");
        verifier(rechercher(t, 4) == -1, "absent (entre deux valeurs)");
        verifier(rechercher(t, 100) == -1, "absent (trop grand)");
        verifier(rechercher(new int[] {}, 5) == -1, "tableau vide");
        for (int i = 0; i < t.length; i++) {
            verifier(rechercher(t, t[i]) == i, "retrouve t[" + i + "]");
        }
        System.out.println("indice de 7 : " + rechercher(t, 7));
"""),
    "fibonacci": ("Fibonacci", """    /** Version naïve : O(2^n) appels environ ; inutilisable au-delà de n ≈ 40. */
    public static long fibNaif(int n) {
        if (n < 2) {
            return n;                               // cas de base : fib(0)=0, fib(1)=1
        }
        return fibNaif(n - 1) + fibNaif(n - 2);
    }

    /** Avec mémorisation : chaque valeur n'est calculée qu'une fois. Temps O(n), mémoire O(n). */
    public static long fibMemo(int n, long[] memo) {
        if (n < 2) {
            return n;
        }
        if (memo[n] != 0) {
            return memo[n];                         // déjà calculé
        }
        memo[n] = fibMemo(n - 1, memo) + fibMemo(n - 2, memo);
        return memo[n];
    }

    public static long fib(int n) {
        return fibMemo(n, new long[n + 1]);
    }
""", """        long[] attendus = {0, 1, 1, 2, 3, 5, 8, 13, 21, 34, 55};
        for (int n = 0; n < attendus.length; n++) {
            verifier(fibNaif(n) == attendus[n], "fibNaif(" + n + ")");
            verifier(fib(n) == attendus[n], "fib(" + n + ")");
        }
        verifier(fib(90) == 2880067194370816120L, "fib(90) avec mémorisation");
        System.out.println("fib(50) = " + fib(50));
"""),
    "pgcd": ("Pgcd", """    /** Algorithme d'Euclide : pgcd(a, b) = pgcd(b, a mod b) ; cas de base b == 0. O(log min(a,b)). */
    public static int pgcd(int a, int b) {
        if (b == 0) {
            return Math.abs(a);                     // cas de base
        }
        return pgcd(b, a % b);                     // progression : le reste diminue
    }
""", """        verifier(pgcd(12, 18) == 6, "pgcd(12, 18)");
        verifier(pgcd(17, 5) == 1, "nombres premiers entre eux");
        verifier(pgcd(0, 9) == 9, "avec zéro");
        verifier(pgcd(-12, 8) == 4, "avec un négatif");
        System.out.println("pgcd(48, 36) = " + pgcd(48, 36));
"""),
    "palindrome": ("Palindrome", """    /** Vrai si s se lit pareil dans les deux sens. Cas de base : longueur 0 ou 1. */
    public static boolean estPalindrome(String s) {
        if (s.length() <= 1) {
            return true;                            // cas de base
        }
        if (s.charAt(0) != s.charAt(s.length() - 1)) {
            return false;
        }
        return estPalindrome(s.substring(1, s.length() - 1));   // on retire les deux extrémités
    }
""", """        verifier(estPalindrome(""), "chaîne vide");
        verifier(estPalindrome("a"), "une lettre");
        verifier(estPalindrome("kayak"), "kayak");
        verifier(estPalindrome("abba"), "abba (longueur paire)");
        verifier(!estPalindrome("java"), "java n'est pas un palindrome");
        System.out.println("radar ? " + estPalindrome("radar"));
"""),
    "hanoi": ("Hanoi", """    static int nbDeplacements = 0;

    /** Déplace n disques de depart vers arrivee. 2^n - 1 déplacements : O(2^n). */
    public static void hanoi(int n, char depart, char arrivee, char intermediaire, boolean afficher) {
        if (n == 0) {
            return;                                 // cas de base : rien à déplacer
        }
        hanoi(n - 1, depart, intermediaire, arrivee, afficher);
        nbDeplacements++;
        if (afficher) {
            System.out.println("disque " + n + " : " + depart + " -> " + arrivee);
        }
        hanoi(n - 1, intermediaire, arrivee, depart, afficher);
    }
""", """        hanoi(3, 'A', 'C', 'B', true);
        verifier(nbDeplacements == 7, "3 disques : 7 déplacements");
        nbDeplacements = 0;
        hanoi(10, 'A', 'C', 'B', false);
        verifier(nbDeplacements == 1023, "10 disques : 1023 déplacements");
"""),
}


def gen_recursif(v):
    choix = v.get("algorithme", "factorielle")
    if choix not in _RECURSIFS:
        raise ErreurFormulaire("Algorithme inconnu.")
    classe, corps, tests = _RECURSIFS[choix]
    code = ("public class %s {\n\n%s\n    // --- Tests simples (sans bibliothèque) ---\n"
            "    static int echecs = 0;\n\n"
            "    static void verifier(boolean condition, String description) {\n"
            "        System.out.println((condition ? \"OK     \" : \"ÉCHEC  \") + description);\n"
            "        if (!condition) {\n            echecs++;\n        }\n    }\n\n"
            "    public static void main(String[] args) {\n%s"
            "        System.out.println(echecs == 0 ? \"Tous les tests passent.\" : echecs + \" test(s) en échec.\");\n"
            "    }\n}\n") % (classe, corps, tests)
    return {"fichiers": {"src/%s.java" % classe: code}, "classe": classe,
            "explication": "Algorithme récursif « %s » avec cas de base commenté et tests." % choix}


def gen_lecture(v):
    format_ = v.get("format", "n_puis_valeurs")
    calculs = v.get("calculs") or "somme,min,max,moyenne"
    voulus = [c.strip() for c in calculs.replace(" ", ",").split(",") if c.strip()]
    inconnus = [c for c in voulus if c not in ("somme", "min", "max", "moyenne", "tri")]
    if inconnus:
        raise ErreurFormulaire("Calculs possibles : somme, min, max, moyenne, tri (inconnu : %s)." % ", ".join(inconnus))
    l = ["import java.util.ArrayList;", "import java.util.Collections;", "import java.util.List;",
         "import java.util.Scanner;", "", "public class Main {", "    public static void main(String[] args) {",
         "        Scanner sc = new Scanner(System.in);",
         "        List<Integer> nombres = new ArrayList<>();"]
    if format_ == "n_puis_valeurs":
        l += ["        // Entrée attendue : d'abord n, puis n entiers (séparés par espaces ou retours à la ligne)",
              "        int n = sc.nextInt();",
              "        for (int i = 0; i < n; i++) {",
              "            nombres.add(sc.nextInt());",
              "        }"]
        entree = "5\n12 7 3 20 8\n"
    elif format_ == "jusqua_fin":
        l += ["        // Entrée attendue : des entiers jusqu'à la fin de l'entrée",
              "        while (sc.hasNextInt()) {",
              "            nombres.add(sc.nextInt());",
              "        }"]
        entree = "12 7 3\n20 8\n"
    elif format_ == "lignes":
        l += ["        // Entrée attendue : une valeur par ligne ; les lignes vides sont ignorées",
              "        while (sc.hasNextLine()) {",
              "            String ligne = sc.nextLine().trim();",
              "            if (ligne.isEmpty()) {",
              "                continue;",
              "            }",
              "            try {",
              "                nombres.add(Integer.parseInt(ligne));",
              "            } catch (NumberFormatException e) {",
              '                System.out.println("Ligne ignorée (pas un entier) : " + ligne);',
              "            }",
              "        }"]
        entree = "12\n7\nabc\n3\n20\n8\n"
    else:
        raise ErreurFormulaire("Format inconnu.")
    l += ["", "        if (nombres.isEmpty()) {", '            System.out.println("Aucun nombre lu.");',
          "            return;", "        }", '        System.out.println("Nombres lus : " + nombres);']
    if "somme" in voulus or "moyenne" in voulus:
        l += ["        long somme = 0;", "        for (int x : nombres) {", "            somme += x;", "        }"]
    if "somme" in voulus:
        l.append('        System.out.println("Somme : " + somme);')
    if "min" in voulus:
        l.append('        System.out.println("Minimum : " + Collections.min(nombres));')
    if "max" in voulus:
        l.append('        System.out.println("Maximum : " + Collections.max(nombres));')
    if "moyenne" in voulus:
        l.append('        System.out.printf("Moyenne : %.2f%n", (double) somme / nombres.size());')
    if "tri" in voulus:
        l += ["        List<Integer> triee = new ArrayList<>(nombres);", "        Collections.sort(triee);",
              '        System.out.println("Triés : " + triee);']
    l += ["    }", "}"]
    code = "\n".join(l) + "\n"
    if "Collections." not in code.split("public class")[1]:
        code = code.replace("import java.util.Collections;\n", "")
    return {"fichiers": {"src/Main.java": code}, "classe": "Main", "entree": entree,
            "explication": "Lecture avec Scanner. Remplissez la zone « Entrée standard » avant d'exécuter "
                           "(exemple pré-rempli)."}


def gen_menu(v):
    titre = (v.get("titre") or "Menu").replace('"', "'")
    options = [o.strip().replace('"', "'") for o in (v.get("options") or "").splitlines() if o.strip()]
    if not options:
        raise ErreurFormulaire("Indiquez au moins une option (une par ligne).")
    methodes = []
    for o in options:
        base = re.sub(r"[^A-Za-z0-9 ]", "", o.encode("ascii", "ignore").decode())
        mots_ = base.split() or ["option"]
        nom = mots_[0].lower() + "".join(w.capitalize() for w in mots_[1:])
        if not re.match(r"^[a-z_]", nom) or nom in MOTS_RESERVES:
            nom = "option" + _maj(nom)
        while nom in methodes:
            nom += "2"
        methodes.append(nom)
    l = ["import java.util.Scanner;", "", "public class Main {", "", "    public static void main(String[] args) {",
         "        Scanner sc = new Scanner(System.in);", "        int choix = -1;",
         "        while (choix != 0) {", '            System.out.println();',
         '            System.out.println("=== %s ===");' % titre]
    for i, o in enumerate(options, 1):
        l.append('            System.out.println("%d. %s");' % (i, o))
    l += ['            System.out.println("0. Quitter");', '            System.out.print("Votre choix : ");',
          "            if (!sc.hasNextInt()) {", '                System.out.println("Fin de l\'entrée.");',
          "                break;", "            }", "            choix = sc.nextInt();",
          "            switch (choix) {"]
    for i, m in enumerate(methodes, 1):
        l += ["                case %d:" % i, "                    %s(sc);" % m, "                    break;"]
    l += ["                case 0:", '                    System.out.println("Au revoir.");', "                    break;",
          "                default:", '                    System.out.println("Choix invalide.");', "            }",
          "        }", "    }"]
    for o, m in zip(options, methodes):
        l += ["", "    static void %s(Scanner sc) {" % m,
              '        System.out.println("-> %s");' % o, "        // TODO : écrire le traitement de cette option", "    }"]
    l.append("}")
    entree = "1\n%d\n0\n" % len(options)
    return {"fichiers": {"src/Main.java": "\n".join(l) + "\n"}, "classe": "Main", "entree": entree,
            "explication": "Menu console en boucle avec switch ; chaque option appelle une méthode à compléter (TODO)."}


def gen_interface(v):
    nom_itf = _ident(v.get("nom"), "Nom de l'interface", majuscule=True)
    signatures = []
    for ligne in (v.get("methodes") or "").splitlines():
        ligne = ligne.strip().rstrip(";")
        if not ligne:
            continue
        m = re.match(r"^(\w+)\s+(\w+)\s*\(\s*\)$", ligne)
        if not m:
            raise ErreurFormulaire("Méthode mal écrite : « %s ». Format : type nom() — ex. double aire()" % ligne)
        type_ = m.group(1)
        if type_ not in TYPES_SIMPLES | {"void"}:
            raise ErreurFormulaire("Type de retour non pris en charge : " + type_)
        signatures.append((type_, _ident(m.group(2), "Nom de méthode", majuscule=False)))
    if not signatures:
        raise ErreurFormulaire("Indiquez au moins une méthode.")
    impls = []
    for ligne in (v.get("implementations") or "").splitlines():
        if not ligne.strip():
            continue
        if ":" in ligne:
            nom, champs_txt = ligne.split(":", 1)
        else:
            nom, champs_txt = ligne, ""
        nom = _ident(nom.strip(), "Nom de classe", majuscule=True)
        champs = _champs(champs_txt) if champs_txt.strip() else []
        impls.append((nom, champs))
    if not impls:
        raise ErreurFormulaire("Indiquez au moins une classe d'implémentation.")
    fichiers = {}
    itf = ["/** Interface %s : ce que toutes les implémentations savent faire. */" % nom_itf,
           "public interface %s {" % nom_itf]
    for t, n in signatures:
        itf.append("    %s %s();" % (t, n))
    itf.append("}")
    fichiers["src/%s.java" % nom_itf] = "\n".join(itf) + "\n"
    defauts = {"int": "0", "long": "0L", "double": "0.0", "boolean": "false", "char": "' '", "String": '""'}
    for nom, champs in impls:
        c = ["public class %s implements %s {" % (nom, nom_itf)]
        for t, n in champs:
            c.append("    private final %s %s;" % (t, n))
        c += ["", "    public %s(%s) {" % (nom, ", ".join("%s %s" % (t, n) for t, n in champs))]
        for _t, n in champs:
            c.append("        this.%s = %s;" % (n, n))
        c.append("    }")
        for t, n in signatures:
            c += ["", "    @Override", "    public %s %s() {" % (t, n),
                  "        // TODO : calcul propre à %s" % nom]
            if t == "void":
                c.append('        System.out.println("%s.%s()");' % (nom, n))
            else:
                c.append("        return %s;" % defauts[t])
            c.append("    }")
        c += ["", "    @Override", "    public String toString() {",
              ('        return "%s(" + %s + ")";' % (nom, ' + ", " + '.join(n for _t, n in champs))) if champs
              else '        return "%s";' % nom, "    }", "}"]
        fichiers["src/%s.java" % nom] = "\n".join(c) + "\n"
    m = ["import java.util.List;", "", "public class Main {", "    public static void main(String[] args) {",
         "        // Polymorphisme : une liste du type de l'interface contient des objets de classes différentes",
         "        List<%s> objets = List.of(" % nom_itf]
    creations = []
    for nom, champs in impls:
        creations.append("                new %s(%s)" % (nom, ", ".join(_valeur_exemple(t, i, n) for i, (t, n) in enumerate(champs))))
    m.append(",\n".join(creations))
    m += ["        );", "        for (%s o : objets) {" % nom_itf]
    for t, n in signatures:
        if t == "void":
            m.append("            o.%s();" % n)
        else:
            m.append('            System.out.println(o + " -> %s() = " + o.%s());' % (n, n))
    m += ["        }", "    }", "}"]
    fichiers["src/Main.java"] = "\n".join(m) + "\n"
    return {"fichiers": fichiers, "classe": "Main",
            "explication": "Interface %s et %d implémentation(s). Les corps de méthodes sont à compléter (TODO)." % (
                nom_itf, len(impls))}


def gen_exception(v):
    nom = _ident(v.get("nom"), "Nom de l'exception", majuscule=True)
    if not nom.endswith("Exception"):
        nom += "Exception"
    verifiee = v.get("verifiee") in (True, "true", "on", "1")
    parent = "Exception" if verifiee else "RuntimeException"
    code = ("/** Exception %s (%s). */\npublic class %s extends %s {\n"
            "    public %s(String message) {\n        super(message);\n    }\n}\n") % (
        nom, "vérifiée : à déclarer avec throws ou à attraper" if verifiee else "non vérifiée", nom, parent, nom)
    main = ("public class Main {\n\n"
            "    static int retirer(int solde, int montant)%s {\n"
            "        if (montant > solde) {\n"
            "            throw new %s(\"solde insuffisant : \" + solde + \" < \" + montant);\n"
            "        }\n        return solde - montant;\n    }\n\n"
            "    public static void main(String[] args) {\n"
            "        try {\n"
            "            System.out.println(\"Nouveau solde : \" + retirer(100, 30));\n"
            "            System.out.println(\"Nouveau solde : \" + retirer(100, 500));\n"
            "            System.out.println(\"Cette ligne n'est pas atteinte.\");\n"
            "        } catch (%s e) {\n"
            "            System.out.println(\"Erreur attrapée : \" + e.getMessage());\n"
            "        } finally {\n"
            "            System.out.println(\"finally : toujours exécuté\");\n"
            "        }\n    }\n}\n") % (" throws " + nom if verifiee else "", nom, nom)
    return {"fichiers": {"src/%s.java" % nom: code, "src/Main.java": main}, "classe": "Main",
            "explication": "Exception personnalisée %s héritant de %s, avec un exemple try/catch/finally." % (nom, parent)}


def gen_tests(v):
    classe = _ident(v.get("classe") or "Calcul", "Classe testée", majuscule=True)
    verif = """/** Mini-outil de test sans bibliothèque : affiche OK / ÉCHEC et compte les échecs. */
public class Verif {
    private static int total = 0;
    private static int echecs = 0;

    public static void egal(Object attendu, Object obtenu, String description) {
        total++;
        boolean ok = (attendu == null) ? obtenu == null : attendu.equals(obtenu);
        if (ok) {
            System.out.println("OK     " + description);
        } else {
            echecs++;
            System.out.println("ÉCHEC  " + description + " : attendu <" + attendu + "> mais obtenu <" + obtenu + ">");
        }
    }

    public static void vrai(boolean condition, String description) {
        egal(true, condition, description);
    }

    public static void environ(double attendu, double obtenu, double tolerance, String description) {
        vrai(Math.abs(attendu - obtenu) <= tolerance, description + " (" + obtenu + " ≈ " + attendu + ")");
    }

    /** Vérifie qu'un morceau de code lève bien une exception du type donné. */
    public static void leve(Class<? extends Throwable> type, Runnable code, String description) {
        try {
            code.run();
            egal(type.getSimpleName(), "aucune exception", description);
        } catch (Throwable t) {
            egal(type.getSimpleName(), t.getClass().getSimpleName(), description);
        }
    }

    public static void bilan() {
        System.out.println("---");
        System.out.println((total - echecs) + "/" + total + " vérification(s) réussie(s)"
                + (echecs == 0 ? "." : " ; " + echecs + " ÉCHEC(S)."));
        if (echecs > 0) {
            System.exit(1);   // code de sortie 1 : signale l'échec
        }
    }
}
"""
    tests = ("public class Tests%s {\n    public static void main(String[] args) {\n"
             "        // Remplacez ces exemples par des appels aux méthodes de %s.\n"
             "        // Pensez aux cas normaux, aux cas limites (0, vide, un seul élément) et aux erreurs.\n"
             "        Verif.egal(4, 2 + 2, \"exemple : 2 + 2\");\n"
             "        Verif.vrai(\"abc\".length() == 3, \"exemple : longueur de abc\");\n"
             "        Verif.environ(0.3, 0.1 + 0.2, 1e-9, \"exemple : comparaison de double avec tolérance\");\n"
             "        Verif.leve(ArithmeticException.class, () -> System.out.println(1 / 0), \"exemple : division par zéro\");\n"
             "        Verif.bilan();\n    }\n}\n") % (classe, classe)
    return {"fichiers": {"src/Verif.java": verif, "src/Tests%s.java" % classe: tests}, "classe": "Tests" + classe,
            "explication": "Outil Verif (OK/ÉCHEC) et squelette Tests%s à compléter." % classe}


CASE = {"type": "case"}

FORMULAIRES = [
    {"id": "record", "titre": "Record + tri par Comparator", "fonction": gen_record,
     "description": "Crée un record (données immuables) et un Main qui trie une liste avec un Comparator multi-critères.",
     "champs": [
         {"nom": "nom", "libelle": "Nom du record", "defaut": "Etudiant"},
         {"nom": "champs", "libelle": "Composants (type nom, un par ligne)", "type": "zone",
          "defaut": "String nom\nint age\ndouble moyenne", "aide": "Types : String, int, long, double, boolean, char"},
         {"nom": "tri", "libelle": "Critères de tri (nom croissant|decroissant, un par ligne)", "type": "zone",
          "defaut": "moyenne decroissant\nnom croissant"},
         {"nom": "validation", "libelle": "Valider dans un constructeur compact (non vide, positif)", "type": "case",
          "defaut": True}]},
    {"id": "classe", "titre": "Classe encapsulée", "fonction": gen_classe,
     "description": "Classe avec attributs privés, constructeur, accesseurs, toString, et en option modificateurs et equals/hashCode.",
     "champs": [
         {"nom": "nom", "libelle": "Nom de la classe", "defaut": "Livre"},
         {"nom": "champs", "libelle": "Attributs (type nom, un par ligne)", "type": "zone",
          "defaut": "String titre\nString auteur\nint annee"},
         {"nom": "setters", "libelle": "Ajouter des modificateurs (setX)", "type": "case", "defaut": False},
         {"nom": "egalite", "libelle": "Ajouter equals et hashCode", "type": "case", "defaut": True}]},
    {"id": "tri", "titre": "Algorithme de tri sur int[]", "fonction": gen_tri,
     "description": "Sélection, insertion, bulles, fusion ou rapide, avec affichage des étapes et test automatique.",
     "champs": [
         {"nom": "algorithme", "libelle": "Algorithme", "type": "choix", "defaut": "insertion",
          "options": [["selection", "Sélection"], ["insertion", "Insertion"], ["bulles", "Bulles"],
                      ["fusion", "Fusion"], ["rapide", "Rapide"]]},
         {"nom": "valeurs", "libelle": "Tableau de départ", "defaut": "5 2 9 1 5 6"},
         {"nom": "trace", "libelle": "Afficher le déroulement", "type": "case", "defaut": True}]},
    {"id": "recursif", "titre": "Algorithme récursif + tests", "fonction": gen_recursif,
     "description": "Fonction récursive commentée (cas de base, progression), version itérative si utile, tests.",
     "champs": [
         {"nom": "algorithme", "libelle": "Algorithme", "type": "choix", "defaut": "factorielle",
          "options": [["factorielle", "Factorielle"], ["somme", "Somme d'un tableau"], ["puissance", "Puissance rapide"],
                      ["dichotomie", "Recherche dichotomique"], ["fibonacci", "Fibonacci (naïf et mémorisé)"],
                      ["pgcd", "PGCD (Euclide)"], ["palindrome", "Palindrome"], ["hanoi", "Tours de Hanoï"]]}]},
    {"id": "iterable", "titre": "Collection Iterable + itérateur", "fonction": gen_iterable,
     "description": "Collection personnalisée utilisable dans un for-each, avec son Iterator (option remove).",
     "champs": [
         {"nom": "nom", "libelle": "Nom de la collection", "defaut": "Panier"},
         {"nom": "type", "libelle": "Type des éléments", "defaut": "String",
          "aide": "String, Integer, Double... ou une de vos classes"},
         {"nom": "remove", "libelle": "Gérer remove() pendant le parcours", "type": "case", "defaut": True}]},
    {"id": "lecture", "titre": "Lire des nombres (Scanner)", "fonction": gen_lecture,
     "description": "Programme qui lit des entiers sur l'entrée standard et calcule somme, min, max, moyenne, tri.",
     "champs": [
         {"nom": "format", "libelle": "Format de l'entrée", "type": "choix", "defaut": "n_puis_valeurs",
          "options": [["n_puis_valeurs", "n puis n entiers"], ["jusqua_fin", "Entiers jusqu'à la fin"],
                      ["lignes", "Un entier par ligne (lignes invalides ignorées)"]]},
         {"nom": "calculs", "libelle": "Calculs (séparés par des virgules)", "defaut": "somme,min,max,moyenne,tri"}]},
    {"id": "menu", "titre": "Menu console", "fonction": gen_menu,
     "description": "Boucle de menu avec switch ; une méthode à compléter par option.",
     "champs": [
         {"nom": "titre", "libelle": "Titre du menu", "defaut": "Gestion des notes"},
         {"nom": "options", "libelle": "Options (une par ligne)", "type": "zone",
          "defaut": "Ajouter une note\nAfficher les notes\nCalculer la moyenne"}]},
    {"id": "interface", "titre": "Interface + implémentations", "fonction": gen_interface,
     "description": "Interface, classes qui l'implémentent et Main polymorphe (corps des méthodes à compléter).",
     "champs": [
         {"nom": "nom", "libelle": "Nom de l'interface", "defaut": "Forme"},
         {"nom": "methodes", "libelle": "Méthodes (type nom(), une par ligne)", "type": "zone",
          "defaut": "double aire()\ndouble perimetre()"},
         {"nom": "implementations", "libelle": "Classes (Nom: type champ, type champ)", "type": "zone",
          "defaut": "Cercle: double rayon\nRectangle: double largeur, double hauteur"}]},
    {"id": "exception", "titre": "Exception personnalisée", "fonction": gen_exception,
     "description": "Classe d'exception et exemple try/catch/finally.",
     "champs": [
         {"nom": "nom", "libelle": "Nom", "defaut": "SoldeInsuffisantException"},
         {"nom": "verifiee", "libelle": "Exception vérifiée (extends Exception)", "type": "case", "defaut": False}]},
    {"id": "tests", "titre": "Outil de tests sans JUnit", "fonction": gen_tests,
     "description": "Classe Verif (egal, vrai, environ, leve, bilan) et squelette de classe de tests.",
     "champs": [{"nom": "classe", "libelle": "Classe à tester", "defaut": "Calcul"}]},
]


def lister():
    return [{k: v for k, v in f.items() if k != "fonction"} for f in FORMULAIRES]


def generer(ident, valeurs):
    for f in FORMULAIRES:
        if f["id"] == ident:
            return f["fonction"](valeurs or {})
    raise ErreurFormulaire("Formulaire inconnu : " + str(ident))
