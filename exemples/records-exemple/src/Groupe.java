import java.util.List;

/**
 * Un record est immuable SUPERFICIELLEMENT : le champ « membres » ne peut pas être réaffecté,
 * mais si c'était une ArrayList, son contenu pourrait changer. On fait donc une copie non modifiable.
 */
public record Groupe(String nom, List<String> membres) {
    public Groupe {
        membres = List.copyOf(membres);   // copie défensive, non modifiable (refuse aussi les null)
    }
}
