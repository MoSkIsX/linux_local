package app;

import banque.Banque;
import banque.Compte;
import banque.SoldeInsuffisantException;

public class TestsBanque {
    public static void main(String[] args) throws Exception {
        int echecs = 0;
        Banque b = new Banque();
        Compte a = b.ouvrir("A", 50);
        Compte c = b.ouvrir("C", 0);
        b.virement(a, c, 20);
        if (a.getSolde() != 30 || c.getSolde() != 20) {
            echecs++;
            System.out.println("ÉCHEC  virement simple");
        } else {
            System.out.println("OK     virement simple");
        }
        try {
            b.virement(c, a, 100);
            echecs++;
            System.out.println("ÉCHEC  le virement aurait dû être refusé");
        } catch (SoldeInsuffisantException e) {
            boolean intact = a.getSolde() == 30 && c.getSolde() == 20;
            System.out.println((intact ? "OK     " : "ÉCHEC  ") + "virement refusé et soldes intacts");
            if (!intact) {
                echecs++;
            }
        }
        boolean totalOk = b.total() == 50;
        System.out.println((totalOk ? "OK     " : "ÉCHEC  ") + "total conservé : " + b.total());
        if (!totalOk) {
            echecs++;
        }
        System.out.println(echecs == 0 ? "Tous les tests passent." : echecs + " échec(s)");
        if (echecs > 0) {
            System.exit(1);
        }
    }
}
