package ecole;

import java.util.ArrayList;
import java.util.Collections;
import java.util.Comparator;
import java.util.Iterator;
import java.util.List;
import java.util.NoSuchElementException;
import java.util.function.Predicate;

/** Une promotion : liste d'étudiants encapsulée, parcourable avec for-each. */
public class Promotion implements Iterable<Etudiant> {
    private final String nom;
    private final List<Etudiant> etudiants = new ArrayList<>();

    public Promotion(String nom) {
        this.nom = nom;
    }

    public String getNom() {
        return nom;
    }

    public void ajouter(Etudiant e) {
        etudiants.add(e);
    }

    public int taille() {
        return etudiants.size();
    }

    /** Copie triée : la promotion elle-même n'est pas modifiée. */
    public List<Etudiant> triee(Comparator<Etudiant> ordre) {
        List<Etudiant> copie = new ArrayList<>(etudiants);
        copie.sort(ordre);
        return copie;
    }

    public double moyenneGenerale() {
        if (etudiants.isEmpty()) {
            return 0;
        }
        double somme = 0;
        for (Etudiant e : etudiants) {
            somme += e.moyenne();
        }
        return somme / etudiants.size();
    }

    /** Parcours de tous les étudiants (dans l'ordre d'ajout), en lecture seule. */
    @Override
    public Iterator<Etudiant> iterator() {
        return Collections.unmodifiableList(etudiants).iterator();
    }

    /** Itérateur qui ne renvoie que les étudiants vérifiant la condition. */
    public Iterable<Etudiant> filtre(Predicate<Etudiant> condition) {
        return () -> new Iterator<Etudiant>() {
            private int i = avancer(0);

            private int avancer(int depuis) {
                while (depuis < etudiants.size() && !condition.test(etudiants.get(depuis))) {
                    depuis++;
                }
                return depuis;
            }

            @Override
            public boolean hasNext() {
                return i < etudiants.size();
            }

            @Override
            public Etudiant next() {
                if (!hasNext()) {
                    throw new NoSuchElementException();
                }
                Etudiant e = etudiants.get(i);
                i = avancer(i + 1);
                return e;
            }
        };
    }

    /**
     * Recherche dichotomique RÉCURSIVE d'un nom dans une liste triée par PAR_NOM.
     * Renvoie l'étudiant trouvé ou null. O(log n) comparaisons.
     */
    public static Etudiant rechercher(List<Etudiant> trieeParNom, String nom, int debut, int fin) {
        if (debut > fin) {
            return null;                                     // cas de base : absent
        }
        int milieu = debut + (fin - debut) / 2;
        int c = nom.compareTo(trieeParNom.get(milieu).nom());
        if (c == 0) {
            return trieeParNom.get(milieu);                   // cas de base : trouvé
        }
        if (c < 0) {
            return rechercher(trieeParNom, nom, debut, milieu - 1);
        }
        return rechercher(trieeParNom, nom, milieu + 1, fin);
    }

    public Etudiant rechercherParNom(String nom) {
        List<Etudiant> parNom = triee(Etudiant.PAR_NOM);
        return rechercher(parNom, nom, 0, parNom.size() - 1);
    }
}
