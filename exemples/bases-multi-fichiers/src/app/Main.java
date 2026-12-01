package app;

import banque.Banque;
import banque.Compte;
import banque.SoldeInsuffisantException;

public class Main {
    public static void main(String[] args) {
        Banque banque = new Banque();
        Compte alice = banque.ouvrir("Alice", 100);
        Compte bob = banque.ouvrir("Bob", 20);
        try {
            banque.virement(alice, bob, 30);
            System.out.println("Virement de 30 € effectué.");
            banque.virement(bob, alice, 500);
            System.out.println("Cette ligne n'est pas affichée.");
        } catch (SoldeInsuffisantException e) {
            System.out.println("Virement refusé : " + e.getMessage());
        }
        for (Compte c : banque.getComptes()) {
            System.out.println(c);
        }
        System.out.println("Total : " + banque.total() + " €");
    }
}
