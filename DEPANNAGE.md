# Dépannage

Premier réflexe : `bash scripts/verifier.sh` (liste ce qui manque). Pour tout retester : `bash scripts/verifier.sh --complet`.

## Installation

**`commande introuvable` / `command not found`**
Le logiciel n'est pas installé (ou mal orthographié). Les paquets s'installent avec `bash scripts/installer.sh` (Internet requis).

**`sudo : commande introuvable` ou « n'apparaît pas dans le fichier sudoers »**
Sur Debian, `sudo` n'est pas toujours configuré. L'installateur affiche alors une commande à taper après `su -` (mot de passe *root*).

**Aucun paquet openjdk-17/21 trouvé**
Debian 10 ou plus ancienne : mettre à jour Debian, ou installer un JDK manuellement (voir « JDK plus récent » ci-dessous).

**Pas de droits administrateur (salle informatique)**
Normal : si Java 17+ et Python 3 sont présents, `installer.sh` n'en a pas besoin. S'il en manque un, demander à
l'administrateur, ou installer un JDK dans le dossier personnel (voir « JDK plus récent »).

**`llama-server` ne démarre pas : `error while loading shared libraries: libgomp.so.1`**
Relancer `bash scripts/installer.sh` : il tente de récupérer la bibliothèque sans droits administrateur.
Sinon : demander l'installation du paquet `libgomp1`, ou `bash scripts/installer.sh --compiler` (si `cmake` et `g++` existent).

**`Illegal instruction` au lancement de l'IA**
Le binaire officiel choisit seul la variante adaptée au processeur ; si l'erreur persiste, utiliser `--compiler`.

**La compilation de llama.cpp échoue (option `--compiler`)**
- Vérifier `cmake --version` (3.14 minimum) et `g++ --version` ; installer `cmake build-essential`.
- Manque de mémoire pendant la compilation : relancer avec moins de tâches parallèles :
  `cmake --build outils/llama.cpp/build -j 1 --target llama-server && mkdir -p outils/bin && cp outils/llama.cpp/build/bin/llama-server outils/bin/`
- Sinon, l'atelier fonctionne sans IA : `bash scripts/installer.sh --sans-ia`.

**Téléchargement du modèle interrompu**
Relancer la même commande : il reprend où il s'était arrêté (`modeles/*.part`).

**« Le fichier reçu n'est pas un modèle GGUF »**
Le serveur a renvoyé une page d'erreur (adresse modifiée, accès refusé). Vérifier sur la page du dépôt indiquée par le script
que le nom de fichier existe toujours ; corriger le nom dans `scripts/telecharger_modele.sh` si Qwen l'a renommé.

## Lancement

**La page ne s'ouvre pas**
Ouvrir à la main `http://127.0.0.1:8080` dans Firefox. Fonctionne sans Internet (c'est l'ordinateur lui-même).

**Port déjà utilisé**
`lancer.sh` prend automatiquement le port libre suivant (8081, 8082…) et affiche l'adresse exacte : utilisez celle-ci.

**« Jeton d'accès absent ou incorrect » / fenêtre « Accès à l'atelier »**
Ouvrir l'adresse **complète** affichée par `lancer.sh` (avec `?jeton=…`), ou coller le contenu du fichier `.jeton`
du dossier de l'atelier (`cat ~/atelier-java/.jeton`). Le jeton empêche les autres comptes de la machine d'utiliser votre atelier.

**La page affiche une ancienne version / se comporte bizarrement**
Recharger sans cache : `Ctrl+Maj+R`.

**« Serveur de l'atelier injoignable »**
Le terminal de `lancer.sh` a été fermé ou arrêté : relancer `bash scripts/lancer.sh`.

## Mode examen

**La page de l'atelier ne s'ouvre pas, ou « adresse bloquée » / « accès refusé par le proxy »**
Le mode examen filtre peut-être le navigateur ou les connexions locales. Utiliser le **mode terminal** :
`bash ~/atelier-java/scripts/terminal.sh`, et la documentation autonome `documentation.html` (Ctrl+O dans Firefox).

**Dans le mode terminal, l'éditeur**
`nano` est utilisé par défaut : `Ctrl+O` puis Entrée pour enregistrer, `Ctrl+X` pour quitter.
Pour un autre éditeur : `EDITOR=gedit bash scripts/terminal.sh` (ou `mousepad`, `xed`, `kate`…).
Pour taper une consigne sur plusieurs lignes, terminer par une ligne contenant seulement un point.

## IA

**Pastille « IA indisponible »**
- « IA en cours de chargement » : attendre (de quelques secondes à une minute).
- « non démarrée » : pas de modèle (`ls modeles/`) ou llama-server absent (`ls outils/llama/`). Lire `modeles/llama-server.log`.
- `failed to allocate` / `out of memory` dans le journal, ou ordinateur qui rame : modèle trop gros pour la RAM.
  Fermer les autres applications, ou choisir un modèle plus petit :
  `bash scripts/telecharger_modele.sh qwen-coder-0.5b` (Internet requis s'il n'est pas déjà téléchargé),
  ou réduire le contexte : Réglages → « Contexte IA » = 2048, puis relancer `lancer.sh`.

**L'IA est très lente**
Mesurer : `python3 tests/evaluer_ia.py`. Réduire « Longueur maximale d'une réponse » (Réglages), décocher les fichiers inutiles dans
« Fichiers envoyés à l'IA », utiliser un modèle plus petit, fermer le navigateur des autres onglets. Un processeur sans AVX2
(voir `scripts/materiel.sh`) est nettement plus lent. Le bouton **Interrompre** arrête une réponse trop longue.

**Revenir à un modèle déjà téléchargé**
`bash scripts/telecharger_modele.sh qwen-coder-1.5b` : s'il est présent, rien n'est téléchargé, il redevient simplement actif.
Puis relancer `lancer.sh`.

**« Réponse coupée : limite de longueur atteinte »**
Augmenter « Longueur maximale d'une réponse » dans Réglages, ou demander un seul fichier à la fois.

**L'IA invente des méthodes ou fait des erreurs**
Normal pour un petit modèle. Toujours compiler et tester. Pour des classes fournies, vérifier que l'onglet *Bibliothèques* les liste :
leurs signatures réelles sont alors envoyées à l'IA. Préciser la consigne, ou passer par les exemples et formulaires.

**Aucun fichier proposé sous la réponse**
L'IA n'a pas renvoyé de bloc ```java complet avec une classe. Utiliser **Copier** sur le bloc, ou redemander « donne le fichier complet ».

## Java

**`javac` introuvable alors que `java` fonctionne**
Seul le JRE est installé : `sudo apt install openjdk-17-jdk` (ou 21).

**Plusieurs versions de Java installées**
`sudo update-alternatives --config java` puis `sudo update-alternatives --config javac` (choisir la même version).
Ou indiquer un JDK précis dans `config.json` : `{"jdk": "/usr/lib/jvm/java-21-openjdk-amd64"}`.

**JDK plus récent nécessaire (`.class` compilés pour Java 21 sur Debian 12)**
Avant la coupure : télécharger une archive « JDK 21, Linux x64, tar.gz » d'Eclipse Temurin
(github.com/adoptium/temurin21-binaries, rubrique *Releases*), puis :

```bash
mkdir -p ~/jdk && tar -xzf ~/Téléchargements/OpenJDK21U-jdk_x64_linux_hotspot_*.tar.gz -C ~/jdk
ls ~/jdk
```

et écrire dans `~/atelier-java/config.json` : `{"jdk": "/home/VOTRE_NOM/jdk/jdk-21.0.X+Y"}` (le dossier affiché par `ls`).

**`Could not find or load main class`**
Choisir la classe avec son package (ex. `app.Main`) ; compiler d'abord.

**Le programme attend sans rien faire puis est arrêté (« délai dépassé »)**
Il lit le clavier (`Scanner`) : remplir l'onglet *Entrée standard* avant d'exécuter, ou cocher *Mode interactif*.
Sinon, c'est une boucle infinie : voir la fiche « Conditions et boucles ».

**`StackOverflowError` sur une récursivité correcte mais profonde**
Réglages → « Taille de pile » (ex. 8192 Ko). Si la récursivité ne se termine jamais, l'augmentation ne servira à rien.

**`OutOfMemoryError`**
Réglages → « Mémoire maximale Java » (ex. 512), si la RAM le permet.

**Accents mal affichés**
Les fichiers sont lus et écrits en UTF-8. Un fichier importé dans un autre encodage (Windows-1252) peut afficher des caractères
étranges : le réenregistrer en UTF-8 dans l'éditeur.

**Décompilation impossible**
`outils/cfr.jar` absent : `bash scripts/installer.sh` (Internet requis) ou restaurer la sauvegarde. Seules les classes de
`lib/classes` se décompilent une par une ; pour un `.jar`, utiliser « Décompiler le jar ».

## Fichiers et projets

**Récupérer une version précédente d'un fichier**
Bouton **Versions** au-dessus de l'éditeur. Toutes les copies sont aussi dans `projets/NOM/.atelier/sauvegardes/`.

**Fichier supprimé par erreur**
Ses copies sont dans `projets/NOM/.atelier/sauvegardes/<date>/…` : recréer le fichier puis **Versions**, ou copier à la main.

**Revenir aux réglages d'origine**
Supprimer `config.json` à la racine de l'atelier.

**Dossier personnel sur le réseau (NFS) indisponible**
Si le dossier personnel est sur un serveur et que la salle du défi n'y a pas accès, l'atelier n'est plus là. Vérifier avant
le défi, dans la salle même, en se connectant. Plan B : copier l'archive de `sauvegarder.sh` sur une clé USB et la
décompresser sur un disque local accessible en écriture (par exemple `/tmp`, qui est souvent vidé au redémarrage).

**Quota dépassé (`Disk quota exceeded`)**
La commande `quota` n'existe pas toujours ; `du -sh ~ ~/atelier-java/*` montre la place utilisée.
Un téléchargement interrompu par le quota se reprend en relançant la même commande après avoir libéré de la place. Le modèle 1,5B occupe ~1,1 Go, `outils/llama` ~60 Mo. Libérer de la place
(anciens fichiers, `~/.cache`), ou choisir `qwen-coder-0.5b`, ou `--sans-ia`.

**`sans_reseau.sh` : « Impossible de créer un espace réseau isolé »**
Les espaces de noms utilisateur sont désactivés sur ce poste. La répétition se fait alors dans une salle réellement privée
d'Internet (en vérifiant que le dossier personnel reste accessible). L'atelier lui-même n'en a pas besoin.

**Firefox ne s'ouvre pas dans la répétition sans réseau**
Ouvrir l'adresse affichée dans le terminal avec : `bash scripts/sans_reseau.sh firefox --no-remote --profile /tmp/profil-atelier ADRESSE`
(un Firefox ordinaire, hors de l'espace isolé, ne peut pas joindre l'atelier isolé).

**Disque plein**
`df -h ~`. Supprimer les sauvegardes anciennes, les modèles non utilisés (`modeles/`), ou `outils/llama.cpp/build`
(une fois `outils/bin/llama-server` présent : ce dossier n'est plus nécessaire).
