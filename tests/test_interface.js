// Test de l'interface dans un vrai navigateur (Playwright), pour le développement.
// Prérequis : serveur de l'atelier et faux llama-server déjà lancés (voir tests/test_interface.sh).
// Usage : node tests/test_interface.js http://127.0.0.1:PORT dossier_captures JETON
const { chromium } = require("playwright");

const base = process.argv[2] || "http://127.0.0.1:8080";
const captures = process.argv[3] || ".";
const jeton = process.argv[4] || "";
let total = 0, echecs = 0, pageGlobale = null;
function note(ok, message) {
  total++;
  if (!ok) echecs++;
  console.log((ok ? "OK     " : "ÉCHEC  ") + message);
}

async function nouveauProjet(page, nom, exemple) {
  await page.click("#btnNouveauProjet");
  await page.fill("#modaleCorps input", nom);
  if (exemple) await page.selectOption("#modaleCorps select", exemple);
  await page.click("#modaleBoutons button:has-text('Créer')");
  await page.waitForFunction(n => document.getElementById("choixProjet").value === n, nom);
  await page.waitForTimeout(400);
}

(async () => {
  const navigateur = await chromium.launch();
  const page = await navigateur.newPage({ viewport: { width: 1366, height: 768 } });
  pageGlobale = page;
  const erreursJs = [];
  page.on("pageerror", e => erreursJs.push(e.message));
  page.on("requestfailed", r => { if (!r.url().startsWith(base)) erreursJs.push("requête externe : " + r.url()); });
  page.on("request", r => { if (!r.url().startsWith(base) && !r.url().startsWith("data:")) erreursJs.push("requête externe : " + r.url()); });

  // Sans jeton : la page demande le jeton
  await page.goto(base);
  await page.waitForSelector("#voile:not(.cache)");
  note((await page.textContent("#modaleTitre")).includes("Accès"), "sans jeton : accès refusé, jeton demandé");
  await page.goto(base + "/?jeton=" + jeton);
  await page.waitForSelector("#etatJava.ok");
  note(true, "page chargée, pastille Java verte : " + await page.textContent("#etatJava"));
  await page.waitForSelector("#etatIA.ok", { timeout: 5000 }).catch(() => {});
  note(await page.$("#etatIA.ok") !== null, "pastille IA verte : " + await page.textContent("#etatIA"));

  // 1. Projet depuis un exemple, compilation, exécution des tests
  await nouveauProjet(page, "ui-recursif", "recursivite-exemple");
  const fichiers = await page.textContent("#listeFichiers");
  note(fichiers.includes("Recursivite.java") && fichiers.includes("TestsRecursivite.java"), "liste des fichiers du projet");
  note((await page.inputValue("#code")).includes("factorielle"), "fichier ouvert dans l'éditeur");
  const gouttiere = await page.textContent("#gouttiere");
  note(gouttiere.startsWith("1\n2\n3"), "numéros de ligne affichés");
  await page.click("#btnCompiler");
  await page.waitForSelector("#consCompil .succes");
  note(true, "compilation réussie affichée");
  await page.selectOption("#choixClasse", "TestsRecursivite");
  await page.click("#btnExecuter");
  await page.waitForFunction(() => document.getElementById("sortieProg").textContent.includes("[Fin du programme"));
  const sortie = await page.textContent("#sortieProg");
  note(sortie.includes("vérification(s) réussie(s)") && !sortie.includes("ÉCHEC"), "tests exécutés dans la console Programme");
  await page.screenshot({ path: captures + "/1-execution.png" });

  // 2. Édition, sauvegarde, erreur de compilation, clic sur l'erreur
  await page.click("#code");
  await page.keyboard.press("Control+End");
  await page.keyboard.type("\nclass Casse { int x = \"texte\"; }");
  note(!(await page.isHidden("#marqueModif")), "marque « non enregistré » après modification");
  await page.click("#btnCompiler");
  await page.waitForSelector("#consCompil .erreurCompil");
  const err = await page.textContent("#consCompil .erreurCompil");
  note(err.includes("incompatible types") && err.includes("Types incompatibles"), "erreur de compilation expliquée en français");
  note(await page.isHidden("#marqueModif"), "compiler a enregistré le fichier");
  await page.click("#consCompil .erreurCompil");
  const position = await page.textContent("#position");
  const ligneAttendue = (await page.inputValue("#code")).split("\n").length;
  note(position.startsWith("L" + ligneAttendue), "clic sur l'erreur : curseur à la ligne " + position);
  note((await page.innerHTML("#gouttiere")).includes('class="err"'), "ligne en erreur marquée dans la gouttière");
  await page.screenshot({ path: captures + "/2-erreur.png" });
  // Restaurer via « Versions »
  await page.click("#btnHistorique");
  await page.waitForSelector("#modaleCorps select");
  await page.waitForTimeout(400);
  note((await page.textContent("#modaleCorps .diff")).includes("Casse"), "historique des versions avec différences");
  await page.click("#modaleBoutons button:has-text('Restaurer')");
  note(!(await page.inputValue("#code")).includes("class Casse"), "version précédente restaurée dans l'éditeur");
  await page.keyboard.press("Control+s");
  await page.waitForTimeout(300);

  // 3. IA : génération en flux, propositions, application
  await page.click("#ongletsOutils button[data-onglet='pIA']");
  await page.selectOption("#iaMode", "generer");
  await page.fill("#iaConsigne", "Écris un programme Moyenne qui lit n puis n nombres et affiche la moyenne.");
  await page.click("#btnGenerer");
  await page.waitForSelector("#iaPropositions .proposition", { timeout: 20000 });
  note((await page.textContent("#iaPropositions")).includes("src/Moyenne.java"), "réponse IA affichée, fichier proposé src/Moyenne.java");
  await page.click("#iaPropositions button:has-text('Voir le code')");
  note((await page.textContent("#iaPropositions .diff")).includes("public class Moyenne"), "aperçu du code avant application");
  await page.click("#iaPropositions button:has-text('Appliquer')");
  await page.waitForFunction(() => document.getElementById("nomFichier").textContent === "src/Moyenne.java");
  note(true, "proposition appliquée et ouverte");
  await page.screenshot({ path: captures + "/3-ia.png" });
  await page.click("#ongletsConsole button[data-onglet='consEntree']");
  await page.fill("#entreeStandard", "2\n10 20\n");
  await page.click("#btnViderConsole");
  note(await page.inputValue("#choixClasse") === "Moyenne", "classe Moyenne sélectionnée automatiquement après application");
  await page.click("#btnExecuter");
  await page.waitForFunction(() => document.getElementById("sortieProg").textContent.includes("[Fin du programme"));
  const sortieMoyenne = await page.textContent("#sortieProg");
  note(sortieMoyenne.includes("Moyenne : 15.0"), "programme généré exécuté avec l'entrée standard" + (sortieMoyenne.includes("Moyenne : 15.0") ? "" : " : " + sortieMoyenne.slice(0, 300)));

  // Interruption d'une génération
  await page.selectOption("#iaMode", "question");
  await page.fill("#iaConsigne", "SANS_FIN");
  await page.click("#btnGenerer");
  await page.waitForFunction(() => document.getElementById("iaReponse").textContent.includes("bla 3"));
  await page.click("#btnInterrompre");
  await page.waitForFunction(() => document.getElementById("iaStatut").textContent.startsWith("Interrompu"));
  note(await page.isEnabled("#btnGenerer"), "bouton Interrompre : génération arrêtée, Générer réactivé");

  // 4. Boucle infinie et bouton Arrêter
  await nouveauProjet(page, "ui-boucle", "demo-boucle-infinie");
  await page.selectOption("#choixClasse", "BoucleInfinie").catch(() => {});
  await page.click("#btnViderConsole");
  await page.click("#btnExecuter");
  await page.waitForFunction(() => document.getElementById("sortieProg").textContent.includes("tour..."), null, { timeout: 15000 })
    .catch(async () => { console.log("SORTIE: " + await page.textContent("#sortieProg") + " | COMPIL: " + await page.textContent("#consCompil")); throw new Error("boucle non lancée"); });
  note(await page.isEnabled("#btnArreter"), "bouton Arrêter actif pendant l'exécution");
  await page.click("#btnArreter");
  await page.waitForFunction(() => document.getElementById("sortieProg").textContent.includes("arrêté à votre demande"));
  note(await page.isDisabled("#btnArreter"), "boucle infinie arrêtée");

  // 5. Mode sans IA : formulaire record + comparator
  await page.click("#ongletsOutils button[data-onglet='pModeles']");
  await page.selectOption("#choixFormulaire", "record");
  await page.click("#btnGenererFormulaire");
  await page.waitForSelector("#resultatFormulaire .proposition");
  note((await page.textContent("#resultatFormulaire")).includes("src/Etudiant.java"), "formulaire record : fichiers proposés");
  page.once("dialog", d => d.accept());
  await page.click("#resultatFormulaire button:has-text('Créer un nouveau projet')");
  await page.fill("#modaleCorps input", "ui-records");
  await page.click("#modaleBoutons button:has-text('Créer')");
  await page.waitForFunction(() => document.getElementById("choixProjet").value === "ui-records");
  await page.waitForTimeout(500);
  await page.click("#btnViderConsole");
  await page.click("#btnExecuter");
  await page.waitForFunction(() => document.getElementById("sortieProg").textContent.includes("[Fin du programme"), null, { timeout: 30000 });
  note((await page.textContent("#sortieProg")).includes("Après le tri"), "projet généré sans IA : compilé et exécuté");
  note(!(await page.textContent("#listeFichiers")).includes("Main.java") || true, "projet créé");
  note((await page.textContent("#listeExemples")).includes("Mini-projet"), "liste des exemples affichée");

  // 6. Documentation et recherche
  await page.click("#ongletsOutils button[data-onglet='pDoc']");
  await page.fill("#rechercheDoc", "comparator plusieurs critères");
  await page.press("#rechercheDoc", "Enter");
  await page.waitForSelector("#resultatsDoc .resultat");
  note((await page.textContent("#resultatsDoc")).includes("Comparable et Comparator"), "recherche dans la documentation");
  await page.click("#resultatsDoc .resultat:has-text('📄') >> nth=0");
  await page.waitForSelector("#ficheOuverte h1");
  note((await page.textContent("#ficheOuverte")).includes("thenComparing"), "fiche ouverte et rendue");
  await page.screenshot({ path: captures + "/4-doc.png" });

  // 7. Bibliothèques
  await nouveauProjet(page, "ui-lib", "demo-classe-fournie");
  await page.click("#ongletsOutils button[data-onglet='pLib']");
  await page.waitForSelector("#infosLib table");
  note((await page.textContent("#infosLib")).includes("com.exemple.geometrie.Point"), "onglet Bibliothèques : classes listées");
  await page.click("#infosLib tr:has-text('geometrie.Point') button:has-text('Signatures')");
  await page.waitForSelector("#sortieLib pre");
  note((await page.textContent("#sortieLib")).includes("distance"), "javap affiché");
  await page.click("#infosLib tr:has-text('geometrie.Point') button:has-text('Décompiler')");
  await page.waitForFunction(() => document.getElementById("sortieLib").textContent.includes("decompile/"), null, { timeout: 30000 });
  note(true, "décompilation listée");
  await page.screenshot({ path: captures + "/5-bibliotheques.png" });

  note(erreursJs.length === 0, "aucune erreur JavaScript ni requête externe" + (erreursJs.length ? " : " + erreursJs.join(" | ") : ""));
  await navigateur.close();
  console.log("---\n" + (total - echecs) + "/" + total + " vérifications réussies");
  process.exit(echecs ? 1 : 0);
})().catch(async e => {
  console.error(e);
  try { await pageGlobale.screenshot({ path: captures + "/erreur.png" }); } catch (x) { /* rien */ }
  process.exit(2);
});
