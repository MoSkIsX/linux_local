#!/usr/bin/env python3
"""Faux llama-server pour tester l'atelier sans modèle (API compatible OpenAI, réponses en flux).

Il renvoie une réponse prévue à l'avance : il ne « comprend » rien. Il sert uniquement à vérifier
le transport (flux, interruption, extraction des fichiers), pas la qualité d'une IA.
Usage : python3 tests/faux_llama.py 8081
"""
import json
import sys
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

REPONSE = """Voici un programme qui répond à la consigne.

Fichier : src/Moyenne.java
```java
import java.util.Scanner;

public class Moyenne {
    public static void main(String[] args) {
        Scanner sc = new Scanner(System.in);
        int n = sc.nextInt();
        double somme = 0;
        for (int i = 0; i < n; i++) {
            somme += sc.nextDouble();
        }
        System.out.println("Moyenne : " + (n == 0 ? 0 : somme / n));
    }
}
```

Explication : on lit n puis n nombres, et on affiche leur moyenne.
"""

ETAT = {"interrompu": False, "derniere_requete": None, "requetes": 0}


class Faux(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"

    def log_message(self, *args):
        pass

    def _json(self, objet, code=200):
        corps = json.dumps(objet).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(corps)))
        self.end_headers()
        self.wfile.write(corps)

    def do_GET(self):
        if self.path == "/health":
            return self._json({"status": "ok"})
        if self.path == "/v1/models":
            return self._json({"data": [{"id": "/modeles/faux-modele-test.gguf"}]})
        if self.path == "/etat":
            return self._json(ETAT)
        self._json({"erreur": "inconnu"}, 404)

    def do_POST(self):
        longueur = int(self.headers.get("Content-Length") or 0)
        requete = json.loads(self.rfile.read(longueur))
        ETAT["derniere_requete"] = requete
        ETAT["requetes"] += 1
        ETAT["interrompu"] = False
        sans_fin = "SANS_FIN" in json.dumps(requete, ensure_ascii=False)
        self.send_response(200)
        self.send_header("Content-Type", "text/event-stream")
        self.send_header("Transfer-Encoding", "chunked")
        self.end_headers()

        def envoyer(texte):
            donnee = ("data: " + texte + "\n\n").encode()
            self.wfile.write(b"%x\r\n%s\r\n" % (len(donnee), donnee))
            self.wfile.flush()

        try:
            if sans_fin:
                i = 0
                while True:
                    envoyer(json.dumps({"choices": [{"delta": {"content": "bla %d " % i}}]}))
                    i += 1
                    time.sleep(0.05)
            for k in range(0, len(REPONSE), 12):
                envoyer(json.dumps({"choices": [{"delta": {"content": REPONSE[k:k + 12]}}]}))
                time.sleep(0.005)
            envoyer(json.dumps({"choices": [{"delta": {}, "finish_reason": "stop"}],
                                "timings": {"prompt_n": 812, "prompt_per_second": 95.3,
                                            "predicted_n": 160, "predicted_per_second": 11.7}}))
            envoyer("[DONE]")
            self.wfile.write(b"0\r\n\r\n")
        except (BrokenPipeError, ConnectionResetError):
            ETAT["interrompu"] = True


def demarrer(port):
    serveur = ThreadingHTTPServer(("127.0.0.1", port), Faux)
    serveur.daemon_threads = True
    threading.Thread(target=serveur.serve_forever, daemon=True).start()
    return serveur


if __name__ == "__main__":
    demarrer(int(sys.argv[1]) if len(sys.argv) > 1 else 8081)
    print("Faux llama-server prêt.")
    while True:
        time.sleep(3600)
