# Atelier Java hors ligne

Un atelier pour écrire, compiler, exécuter et comprendre du Java **sans Internet**, sur un ordinateur Debian peu puissant.
Il s'ouvre dans le navigateur et tout fonctionne sur la machine.

- **Assistant IA local** (facultatif) : consigne en français → fichiers Java complets ; compléter, expliquer, corriger à partir des
  erreurs exactes du compilateur, écrire des tests. Réponse affichée au fur et à mesure, bouton **Interrompre**.
- **Mode sans IA** : 10 générateurs par formulaires, 26 exemples complets avec tests, 21 fiches en français avec recherche.
- **Compilation et exécution réelles** (`javac`, `java`) : projets multi-fichiers, packages, bibliothèques `.class`/`.jar`,
  entrée standard, arguments, arrêt d'une boucle infinie, erreurs expliquées en français.
- **Fichiers `.class` et `.jar` fournis** : signatures réelles (`javap`), exemple d'appel construit sur ces signatures,
  décompilation (CFR), dépendances absentes et versions de Java signalées — sans jamais exécuter ces classes pour les analyser.

> L'atelier aide, il ne garantit rien : un programme qui compile n'est pas forcément correct, et une petite IA locale se trompe
> souvent. Il faut **exécuter et tester**. Chaque projet garde une copie de secours avant tout remplacement de fichier.

---

## 1. Connaître son ordinateur (à faire en premier)

**Ouvrir un terminal** : touche *Super* (logo Windows) puis taper « Terminal » ; ou menu *Applications → Outils système → Terminal* ;
ou souvent `Ctrl+Alt+T`. On colle avec `Ctrl+Maj+V` (et non `Ctrl+V`).

Copiez-collez ce bloc entier puis envoyez **tout le résultat** :

```bash
cat /etc/debian_version; grep PRETTY_NAME /etc/os-release
uname -m; LC_ALL=C lscpu | grep -E "Model name|^CPU\(s\)|Thread|Core|Flags" | cut -c1-200
free -h
df -h ~
java -version; javac -version
```

Une ligne `bash: javac : commande introuvable` (ou *command not found*) signifie simplement que le logiciel **n'est pas installé** :
ce n'est pas une erreur grave.

Une fois l'atelier téléchargé, le script `bash scripts/materiel.sh` fait le même diagnostic, plus détaillé, avec une recommandation de modèle.

---

## 2. Architecture retenue

```
Navigateur (HTML/CSS/JS, aucun framework, aucune ressource externe)
        │  http://127.0.0.1:8080
        ▼
Serveur Python (bibliothèque standard uniquement) ── javac / java / javap (JDK 17 ou plus récent)
        │                                        └─ CFR (décompilateur, un .jar)
        │  http://127.0.0.1:8081
        ▼
llama-server (binaire officiel llama.cpp, sans installation système) + un modèle GGUF (Qwen2.5-Coder)
```

Pourquoi ce choix : Python 3 et un navigateur sont déjà présents sur Debian ; le serveur n'utilise que la bibliothèque standard
(aucun `pip install`, rien à télécharger au lancement) ; llama.cpp est le moteur le plus léger pour faire tourner un modèle
sur processeur ; son binaire officiel précompilé s'utilise **sans droits administrateur**, depuis le dossier personnel.
Ni Docker, ni Electron, ni base vectorielle : la recherche dans la documentation est une simple recherche par mots-clés.

**localhost sans Internet** : `127.0.0.1` (ou `localhost`) désigne l'ordinateur lui-même. Le navigateur parle au serveur
à l'intérieur de la machine, sans passer par le réseau : cela fonctionne avec le Wi-Fi coupé. Les serveurs n'écoutent **que**
sur cette adresse : ils ne sont pas joignables depuis un autre appareil. Sur une machine partagée (salle informatique),
d'autres comptes connectés au même ordinateur pourraient joindre `127.0.0.1` : l'atelier exige donc un **jeton personnel**
(fichier `.jeton`, lisible par vous seul), transmis automatiquement par le lien qu'affiche `lancer.sh`.

---

## 3. Arborescence

```
atelier-java/
├── README.md                 ce guide
├── documentation.html        fiches + exemples en un fichier autonome (secours, s'ouvre sans serveur)
├── INSTALLATION.md           phase en ligne / hors ligne, téléchargements exacts, modèles, répétition
├── DEPANNAGE.md              problèmes courants et solutions
├── scripts/
│   ├── materiel.sh           diagnostic du matériel (hors ligne)
│   ├── installer.sh          ★ EN LIGNE : CFR, llama.cpp, modèle (sans droits admin si Java et Python sont présents)
│   ├── telecharger_modele.sh EN LIGNE : télécharger / changer de modèle
│   ├── lancer.sh             ★ HORS LIGNE : démarre l'IA, l'atelier et le navigateur
│   ├── terminal.sh           ★ SECOURS : tout l'atelier dans le terminal, sans aucune connexion
│   ├── ia_java.sh            ★ code Java seul : consigne en français ou complétion de code (hors ligne)
│   ├── verifier.sh           HORS LIGNE : fichiers et programmes manquants (--complet : tous les tests)
│   ├── sauvegarder.sh        copie complète du dossier (clé USB…)
│   ├── repetition.sh         répétition générale sans Internet (coupure simulée)
│   ├── sans_reseau.sh        lance l'atelier (ou une commande) privé de tout réseau, sans débrancher le câble
│   ├── creer_raccourci.sh    icône « Atelier Java » dans le menu
│   └── preparer_demo.sh      fabrique les .class/.jar de démonstration
├── serveur/                  serveur Python (atelier.py, javaoutils.py, ia.py, recherche.py, generateurs.py…)
├── web/                      interface (index.html, style.css, app.js, markdown.js, diff.js)
├── docs/fiches/              21 fiches en Markdown (6 chapitres prioritaires marqués ★)
├── exemples/                 26 exemples et exercices corrigés (chacun : exemple.json, src/, tests)
├── tests/                    vérifications automatiques (exemples, scénarios, interface, évaluation de l'IA)
├── outils/                   cfr.jar, llama/ (llama-server officiel) (créés par installer.sh)
├── modeles/                  modèle(s) .gguf (créés par telecharger_modele.sh)
└── projets/                  VOS projets (un dossier par projet)
```

Dans chaque projet : `src/` (sources, un dossier = un package), `lib/` (`.jar`), `lib/classes/` (`.class` importés),
`decompile/` (code décompilé), `build/` (bytecode, recréé à chaque compilation), `.atelier/` (copies de secours, consignes, réglages).

---

## 4. Installation (avec Internet, avant le défi)

1. Récupérer l'atelier dans le dossier personnel :

   ```bash
   git clone -b claude/gracious-hopper-lzhiuz https://github.com/MoSkIsX/linux_local.git ~/atelier-java
   ```

   (Sans `git` : sur la page GitHub du dépôt, bouton *Code → Download ZIP*, puis décompresser dans `~/atelier-java`.)

2. Lancer l'installation. Si Java (17+) et Python 3 sont déjà installés, **aucun droit administrateur** n'est demandé :
   tout est téléchargé dans `~/atelier-java` (CFR, binaire officiel de llama.cpp, modèle).

   ```bash
   cd ~/atelier-java && bash scripts/installer.sh
   ```

   Durée : quelques minutes à une demi-heure selon le débit (le modèle conseillé pèse ~1,1 Go).
   Variantes : `--sans-ia`, `--modele qwen-coder-0.5b` / `qwen-coder-1.5b` / `qwen-coder-3b` / `qwen-coder-7b`,
   `--compiler` (compiler llama.cpp soi-même au lieu du binaire officiel).

3. Lancer, mesurer l'IA, sauvegarder, puis répéter **sans Internet** : voir [INSTALLATION.md](INSTALLATION.md).
   En salle informatique, ne débranchez pas le câble pour la répétition (le dossier personnel est sur le réseau) :
   `bash scripts/repetition.sh` simule la coupure.

---

## 5. Lancer l'atelier (sans Internet)

```bash
bash ~/atelier-java/scripts/lancer.sh
```

Le navigateur s'ouvre sur l'adresse affichée dans le terminal (`http://127.0.0.1:8080/?jeton=…` ; si le port 8080 est pris,
un autre est choisi automatiquement). Sinon, copiez cette adresse complète dans le navigateur.
Laissez le terminal ouvert ; `Ctrl+C` dans le terminal arrête tout. `bash scripts/creer_raccourci.sh` ajoute une icône au menu.

Option `--sans-ia` : démarrage immédiat et toute la mémoire pour Java et le navigateur.

---

## 5 bis. Si le mode examen bloque l'interface web : plans de secours

L'atelier n'utilise jamais Internet : un simple blocage d'Internet (ports, pare-feu) ne le gêne pas, car tout passe par
`127.0.0.1`, à l'intérieur de l'ordinateur. Si malgré tout le mode examen bloquait aussi `127.0.0.1` ou filtrait les adresses
dans le navigateur, deux secours fonctionnent **sans aucune connexion, même locale** :

| Secours | Commande | Contenu |
|---|---|---|
| **Mode terminal** | `bash ~/atelier-java/scripts/terminal.sh` | menus : projets (et exemples), modifier les fichiers (nano), compiler avec explications, exécuter (le programme lit le clavier directement), **IA locale** (via `llama-completion`, sans serveur), formulaires sans IA, documentation, `.class`/`.jar` (javap, exemple d'appel, CFR), import |
| **Documentation autonome** | ouvrir `~/atelier-java/documentation.html` dans Firefox (*Fichier → Ouvrir un fichier*, ou `Ctrl+O`) | les 21 fiches et 26 exemples, avec recherche |

Et en dernier recours, `javac` et `java` restent utilisables directement dans le terminal.
Le mode terminal est testé avec **toutes** les connexions coupées, `127.0.0.1` compris (`tests/test_terminal.py`).

## 5 ter. Générer du code Java : consigne en français ou complétion de code

Le plus simple : l'IA locale ne répond **que par du code Java**, sans connexion.

```bash
bash ~/atelier-java/scripts/ia_java.sh
```

Un menu propose :

1. **Générer à partir d'une consigne en français** : tapez la consigne, puis une ligne contenant seulement un point `.` ;
2. **Compléter du code Java** : donnez le chemin d'un fichier `.java` (ou collez le code puis `.`), et éventuellement une
   précision. L'IA écrit les méthodes vides ou marquées `// TODO` et ce qui manque, en gardant vos noms et votre code.
   Le fichier d'origine n'est **jamais modifié**.

Raccourcis sans menu :
`bash ~/atelier-java/scripts/ia_java.sh "Écris une classe Pile générique avec empiler, depiler et sommet"` (consigne) ;
`bash ~/atelier-java/scripts/ia_java.sh Pile.java` (complétion d'un fichier, précision facultative après le nom).

- **Modèle choisi automatiquement** selon la mémoire libre au lancement (PC i5-7500, 7,6 Go) : `qwen-coder-7b-q3` s'il est
  présent et qu'il reste ~4,9 Go libres (**fermez Firefox**), sinon le 1,5B. Le nom du modèle et la raison sont affichés.
  `--rapide` force le petit modèle (réponse en quelques dizaines de secondes), `--qualite` force le plus gros.
- Le code est **vérifié par `javac`** (compilé dans un dossier temporaire, jamais exécuté) : les erreurs éventuelles
  sont affichées, à corriger à la main. L'IA n'est **pas relancée** (pas de correction automatique, le PC reste au calme).
- Résultat : `~/atelier-java/java/<date-heure>/` (fichiers `.java`, réponse complète `reponse.md`) et la commande pour exécuter.

## 5 quater. Générer du code C (programmation système) ou C# à partir d'une consigne en français

La même IA locale écrit du **C POSIX** (processus, tubes, signaux, threads, fichiers, sockets) ou du C#,
sans connexion ni téléchargement supplémentaire :

```bash
bash ~/atelier-java/scripts/ia_c.sh
```

Tapez la consigne, puis une ligne contenant seulement un point `.`. Ou en une ligne :
`bash ~/atelier-java/scripts/ia_c.sh "Écris un programme C qui crée un tube et un processus fils…"`.

- Les fichiers `.c`/`.h` et la réponse complète (`reponse.md`) sont rangés dans `~/atelier-java/c/<date-heure>/`.
- Si `gcc` est présent, la **syntaxe et les types** du code produit sont vérifiés (`gcc -fsyntax-only` : rien n'est compilé
  ni exécuté). En cas d'erreur, les messages exacts peuvent être renvoyés à l'IA pour correction (2 fois au maximum).
- La vitesse réelle (tokens/s) est affichée après chaque réponse.
- Pour le C# : `bash ~/atelier-java/scripts/ia_csharp.sh` (fichiers dans `~/atelier-java/csharp/`).

## 6. Utilisation pas à pas

| Étape | Où | Action |
|---|---|---|
| 1. Projet | barre du haut | **Nouveau projet** (vide ou depuis un exemple) ou choisir dans la liste |
| 2. Consigne | onglet *Assistant IA* | choisir l'action, écrire la consigne, **Générer** ; ou onglet *Sans IA* → formulaire → **Générer** |
| 2 bis. Importer | barre du haut | **Importer** : `.java`, `.class` (fichiers ou dossier), `.jar`, `.zip`, données |
| 3. Vérifier | sous la réponse | **Voir le code / les différences**, puis **Appliquer** (copie de secours automatique) |
| 4. Modifier | éditeur | numéros de ligne, `Tab` indente, `Ctrl+S` enregistre, **Versions** pour revenir en arrière |
| 5. Compiler | **Compiler** (`Ctrl+B`) | erreurs listées avec explication en français ; clic = aller à la ligne |
| 6. Exécuter | **Exécuter** (`Ctrl+Entrée`) | classe, arguments, onglet *Entrée standard* (ou mode interactif) |
| 7. Comprendre | console | **Arrêter**, **Demander une correction** (erreurs exactes envoyées à l'IA) |
| 8. Garder | barre du haut | **Exporter** (.zip) ; onglet *Consignes* : historique |

**Écrire une bonne consigne** : courte, précise, avec les noms de classes voulus et un exemple d'entrée/sortie.
« Écris un record Livre(titre, auteur, annee) et un Main qui trie une liste de livres par année puis par titre et les affiche. »

**Fichiers `.class` fournis** : **Importer → Choisir un dossier** conserve l'organisation en packages (les `.class` isolés sont
de toute façon rangés selon le package inscrit dans le fichier). Puis onglet *Bibliothèques* : **Signatures**, **Exemple d'appel**,
**Décompiler**. La décompilation est une reconstruction : commentaires et noms de variables d'origine peuvent manquer.

**Limites d'exécution** (onglet *Réglages*) : délai maximal (10 s), mémoire Java (256 Mo), pile (1 Mo), taille de la sortie.
Elles évitent qu'un programme bloque l'atelier ; ce n'est **pas** une isolation de sécurité : n'exécutez que du code que vous comprenez.

---

## 7. Mode sans IA : ce qu'il fait et ne fait pas

| Disponible | Limite |
|---|---|
| Formulaires : record + tri par Comparator, classe encapsulée, 5 tris, 8 algorithmes récursifs, collection Iterable, lecture Scanner, menu console, interface + implémentations, exception, outil de tests | adaptent des **modèles prévus à l'avance** (noms, types, champs, critères) ; ne comprennent pas une consigne libre |
| 26 exemples complets, compilés et testés | il faut trouver l'exemple proche puis l'adapter soi-même |
| 21 fiches et recherche par mots-clés (synonymes français/anglais) | recherche simple, pas de compréhension du sens |
| Explications des erreurs de javac et des exceptions courantes | une cinquantaine de messages reconnus ; les autres restent en anglais |
| Exemple d'appel d'une classe `.class` construit depuis `javap` | valeurs d'exemple à remplacer ; ne devine pas le rôle des méthodes |

---

## 8. Scénarios d'acceptation et état des vérifications

Tous les scénarios ci-dessous ont été joués automatiquement (`tests/test_api.py` : 58 vérifications ; `tests/test_interface.js` :
32 vérifications dans Chromium ; `tests/verifier_exemples.py` : 146 vérifications), sur Linux x86-64 avec JDK 21, Python 3.13 et 3.9.

| Scénario | Vérifié ici | Reste à vérifier sur votre machine |
|---|---|---|
| Générer un programme depuis une consigne française | flux, extraction, application, compilation (IA simulée et vrai llama-server avec un modèle de test) | **qualité** avec le vrai modèle : `tests/evaluer_ia.py` |
| Compléter une méthode existante | oui (fichier envoyé, différences, copie de secours, tests) | réponse du vrai modèle |
| Projet multi-fichiers avec packages | oui | — |
| Classe fournie uniquement en `.class` / `.jar` | oui (javap, exemple d'appel, CFR, import par package, dépendance absente, version trop récente) | vos propres fichiers |
| Trier des records avec un Comparator | oui | — |
| Algorithme récursif exécuté et testé | oui | — |
| Comprendre une erreur de compilation | oui (ligne, explication, envoi à l'IA) | — |
| Arrêter une boucle infinie | oui (bouton, délai, sortie trop longue) | — |
| Retrouver un exemple sans IA | oui | — |
| Après coupure d'Internet et redémarrage | tests complets et IA lancés dans un espace sans réseau (`sans_reseau.sh`), redémarrage, déplacement du dossier, aucune requête externe dans la page | **répétition sur votre poste** : `scripts/repetition.sh` |

Non vérifiable dans l'environnement de préparation (à faire lors de la répétition) : Debian elle-même (testé sur une distribution
dérivée), JDK 25 (tests faits avec JDK 21 ; les exemples n'utilisent que Java 17), Firefox, le dossier personnel en réseau (NFS),
le téléchargement depuis Hugging Face (inaccessible ici) et donc **la vitesse et la qualité du vrai modèle**.
Le binaire officiel de llama.cpp (build b12774) a été téléchargé, vérifié et lancé avec succès dans l'environnement de préparation.
Les tailles de fichiers des modèles sont approximatives ; le script les contrôle au téléchargement.

---

## 9. Pour aller plus loin

- Fiches : onglet *Documentation* (ou `docs/fiches/`). Les six chapitres prioritaires (★) contiennent fiche, exemple complet,
  modèle adaptable, renvoi vers un exercice corrigé, conseils de tests et pièges fréquents.
- Mini-projet de synthèse : exemple **« Mini-projet : promotion d'étudiants »** (records, comparateurs, itérateur, recherche récursive, CSV).
- Problème ? [DEPANNAGE.md](DEPANNAGE.md), puis `bash scripts/verifier.sh`.
