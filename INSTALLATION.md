# Installation, préparation hors ligne et répétition

## Ce qui demande Internet, ce qui n'en demande pas

| Étape | Internet | Commande |
|---|---|---|
| Récupérer l'atelier | **oui** | `git clone …` ou téléchargement ZIP |
| Paquets Debian, **seulement s'il manque** Java 17+ ou Python 3 (droits administrateur alors nécessaires) | **oui** | `installer.sh` (étape 2) |
| CFR (décompilateur) | **oui** | `installer.sh` (étape 3) |
| Binaire officiel de llama.cpp (ou, avec `--compiler`, ses sources) | **oui** | `installer.sh` (étape 5) |
| Modèle d'IA | **oui** | `installer.sh` (étape 6) ou `bash scripts/telecharger_modele.sh NOM` |
| Lancer l'atelier, compiler, exécuter, IA, fiches, exemples, import, décompilation | non | `bash scripts/lancer.sh` |
| Diagnostic, tests, évaluation de l'IA, sauvegarde | non | `verifier.sh`, `tests/*`, `sauvegarder.sh` |

Après l'installation, **aucun composant ne télécharge quoi que ce soit** : pas de `pip`, de `npm`, de Maven, de CDN ni de police externe.
llama-server est lancé avec `--offline` et `--no-webui`.

## Téléchargements exacts

| Élément | Version | Source | Licence |
|---|---|---|---|
| JDK | déjà présent si possible (17 minimum ; votre machine : Java 25) ; sinon `openjdk-XX-jdk` | dépôts Debian | selon le JDK |
| Python | `python3` (3.9 minimum ; Debian 13 : 3.13) | dépôts Debian | PSF |
| CFR | 0.152, `cfr-0.152.jar`, SHA-256 `f686e8f3ded377d7bc87d216a90e9e9512df4156e75b06c655a16648ae8765b2` | github.com/leibnitz27/cfr/releases | MIT |
| llama.cpp (par défaut) | binaire officiel `llama-b12774-bin-ubuntu-x64.tar.gz` (= v1.1.0), SHA-256 `ab5837cca2317cfb7ecb5f85b550934e7355cd9df74cdde6e106581457034dbb`, ~23 Mo ; choisit seul la variante adaptée au processeur (AVX2…) | github.com/ggml-org/llama.cpp/releases | MIT |
| llama.cpp (`--compiler`) | sources, étiquette `v1.1.0` ; nécessite `git cmake g++` | github.com/ggml-org/llama.cpp | MIT |

Le binaire officiel utilise des bibliothèques système standard de Debian (`libstdc++`, `libssl`, `libgomp`).
Si `libgomp` manquait, l'installateur la récupère sans droits administrateur (`apt-get download` + extraction dans `outils/llama/`).

Java 17 suffit : les records sont standard depuis Java 16, sans option *preview*. Tous les exemples n'utilisent que Java 17.
Si des `.class` fournis ont été compilés pour Java 21 (onglet *Bibliothèques* : « Java 21 »), il faut un JDK 21 : voir DEPANNAGE.md.

## Choix du modèle

Modèles officiels Qwen2.5-Coder (spécialisés code, instruits pour suivre des consignes), au format GGUF publié par Qwen :

| Nom pour le script | Dépôt officiel (huggingface.co/…) | Fichier | Taille du fichier | Mémoire totale en fonctionnement* | RAM totale conseillée | Licence |
|---|---|---|---|---|---|---|
| `qwen-coder-0.5b` | Qwen/Qwen2.5-Coder-0.5B-Instruct-GGUF | `qwen2.5-coder-0.5b-instruct-q8_0.gguf` | ~0,7 Go | ~1 Go | 2–4 Go | Apache-2.0 |
| **`qwen-coder-1.5b`** (défaut) | Qwen/Qwen2.5-Coder-1.5B-Instruct-GGUF | `qwen2.5-coder-1.5b-instruct-q4_k_m.gguf` | ~1,1 Go | ~1,5 Go | 4 Go et plus | Apache-2.0 |
| `qwen-coder-3b` | Qwen/Qwen2.5-Coder-3B-Instruct-GGUF | `qwen2.5-coder-3b-instruct-q4_k_m.gguf` | ~2,1 Go | ~2,6 Go | 8 Go et plus | Qwen Research (non commercial) |
| `qwen-coder-7b-q3` | Qwen/Qwen2.5-Coder-7B-Instruct-GGUF | `qwen2.5-coder-7b-instruct-q3_k_m.gguf` | ~3,8 Go | ~4,4 Go | 7 Go et plus (navigateur fermé) | Apache-2.0 |
| `qwen-coder-7b` | Qwen/Qwen2.5-Coder-7B-Instruct-GGUF | `…-q4_k_m-00001-of-00002.gguf` + `…-00002-of-00002.gguf` | ~4,7 Go | ~5,5 Go | 12 Go et plus | Apache-2.0 |

\* **Taille du fichier ≠ mémoire nécessaire.** En fonctionnement il faut : le modèle (≈ taille du fichier) + le cache des tokens
(proportionnel au contexte : ~28 Ko par token pour le 1,5B, soit ~115 Mo pour 4096 tokens) + des tampons de calcul (~0,2–0,4 Go).
Il faut aussi garder de la place pour Debian et le bureau (~0,7–1 Go), le navigateur (~0,5–1 Go), `javac` et le programme Java
(~0,3–0,6 Go). Sur 4 Go de RAM, le 1,5B est donc la limite raisonnable ; sous 3,5 Go, utilisez plutôt le mode sans IA.

Règle de choix appliquée par `--modele auto` : moins de 3,5 Go → 0,5B ; sinon 1,5B. Le 3B et le 7B se choisissent explicitement,
et seulement si la mesure (ci-dessous) montre une vitesse acceptable.

**Pour votre machine** (Intel Core i5-7500 : 4 cœurs, AVX2 ; 7,6 Go de RAM dont ~4 Go libres pendant la capture) :
- **retenu : `qwen-coder-1.5b`** (~1,5 Go en fonctionnement, laisse de la marge au navigateur et à Java) ;
- **plus puissant : `qwen-coder-7b-q3`** (le 7B en 3 bits, ~4,4 Go) : nettement moins d'erreurs que le 1,5B,
  mais environ 4 fois plus lent ; **conseillé pour `scripts/ia_java.sh`** (génération / complétion Java),
  `scripts/ia_c.sh` ou `scripts/terminal.sh`, **Firefox fermé**. À télécharger en plus (avec Internet) :
  `bash scripts/telecharger_modele.sh qwen-coder-7b-q3` — l'atelier web garde le 1,5B, `ia_java.sh` choisit seul
  le 7B quand la mémoire libre suffit ;
- intermédiaire : `qwen-coder-3b` (~2,6 Go ; environ 2 fois plus lent que le 1,5B ; licence non commerciale) ;
- exclu : `qwen-coder-7b` en 4 bits (~5,5 Go + système : trop juste pour 7,6 Go sans mémoire d'échange).

**Vitesse** : impossible à promettre sans mesure ; elle dépend surtout du processeur (instructions AVX2) et de la taille du modèle.
Repère arithmétique : à 3 tokens/s, une réponse de 300 tokens (un petit programme) prend 1 min 40.

## Paramètres utilisés

| Paramètre | Valeur | Où le changer |
|---|---|---|
| Contexte (`-c`) | 4096 tokens | `ia_contexte_tokens` (Réglages ou config.json), puis relancer |
| Fils de calcul (`-t`) | nombre de cœurs physiques | automatique dans `lancer.sh` |
| Requêtes simultanées (`-np`) | 1 | — |
| Cache de prompts en RAM (`--cache-ram`) | 0 (désactivé, économise la mémoire) | `lancer.sh` |
| Température | 0,2 (réponses plus stables) | Réglages |
| Longueur maximale d'une réponse | 1024 tokens | Réglages (`ia_max_tokens`) |
| Extraits de fiches ajoutés | 2 maximum, seulement s'ils sont pertinents | Réglages (`ia_extraits_doc`) |

Le contexte envoyé est limité au budget : consigne, fichier ouvert, fichiers cochés, erreurs exactes, signatures `javap`
des classes importées, puis extraits de fiches. Le résumé « Contexte envoyé » s'affiche sous le bouton **Générer**.

## Procédure complète

1. **Diagnostic** : `bash scripts/materiel.sh`.
2. **Installation** : `bash scripts/installer.sh` (ou `--modele NOM`, ou `--sans-ia`). Elle se termine par `verifier.sh --complet`.
3. **Premier lancement** : `bash scripts/lancer.sh`. La pastille « IA » devient verte quand le modèle est chargé.
4. **Mesure réelle de l'IA** (dans un second terminal, atelier lancé) :

   ```bash
   cd ~/atelier-java && python3 tests/evaluer_ia.py
   ```

   Quatre tâches Java (récursivité, records + Comparator, Scanner, correction d'erreur) : chaque réponse est compilée et exécutée ;
   le temps avant le premier mot et la vitesse (tokens/s) sont affichés. Si c'est trop lent, essayez un modèle plus petit :
   `bash scripts/telecharger_modele.sh qwen-coder-0.5b` (le dernier téléchargé devient le modèle actif, voir `modeles/actif.txt`).
   Si la qualité est insuffisante et que la RAM le permet, essayez le 3B.
5. **Raccourci** (facultatif) : `bash scripts/creer_raccourci.sh`.
6. **Sauvegarde complète** sur une clé USB :

   ```bash
   bash scripts/sauvegarder.sh /media/$USER/NOM_DE_LA_CLE
   ```

   Restauration hors ligne : voir les instructions affichées à la fin de la sauvegarde.
7. **Répétition générale sans Internet** — en salle informatique, **ne débranchez pas le câble** : le dossier personnel
   est sur un serveur du réseau et disparaîtrait avec lui. Utilisez la coupure simulée :

   ```bash
   cd ~/atelier-java && bash scripts/repetition.sh
   ```

   Le script place l'atelier dans un « espace réseau » vide (`scripts/sans_reseau.sh`, sans droits administrateur) :
   Internet et le réseau local y sont inaccessibles, seule l'adresse 127.0.0.1 existe, vos fichiers restent lisibles.
   Il lance tous les tests, mesure l'IA, puis ouvre l'atelier dans un Firefox séparé, lui aussi privé de réseau,
   pour jouer les scénarios à la main. Ensuite : se déconnecter, se reconnecter, relancer `bash scripts/sans_reseau.sh`
   et vérifier que les projets sont toujours là.
8. Le jour du défi : `bash ~/atelier-java/scripts/lancer.sh`.

## Mise à jour avant la coupure

Pour changer de version de llama.cpp : modifier `LLAMA_BUILD` et `LLAMA_SHA256` dans `scripts/installer.sh`,
supprimer le dossier `outils/llama`, relancer l'installation, puis refaire la répétition.
