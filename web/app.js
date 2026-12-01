/* Atelier Java — interface (JavaScript sans bibliothèque externe). */
"use strict";

const $ = (id) => document.getElementById(id);
const etat = {
  projet: null,
  fichiers: [],
  ouvert: null,            // chemin du fichier affiché
  tampons: {},             // chemin -> { contenu, original }
  erreursCompil: [],
  sortieCompil: "",
  compileOk: false,
  modifDepuisCompil: true,
  execution: null,         // { id, position, texte }
  config: {},
  ia: { disponible: false },
  controleur: null,
  formulaires: [],
  exemples: [],
  fiches: [],
};

/* ---------- Jeton d'accès ----------
   lancer.sh ouvre http://127.0.0.1:PORT/?jeton=... ; on le garde dans le navigateur puis on l'efface de l'adresse.
   Sur une machine partagée, cela empêche les autres comptes de piloter VOTRE atelier. */
function lireJeton() {
  const p = new URLSearchParams(window.location.search);
  let j = p.get("jeton");
  if (j) {
    try { localStorage.setItem("atelier.jeton", j); } catch (e) { /* stockage indisponible */ }
    window.history.replaceState(null, "", window.location.pathname);
    return j;
  }
  try { j = localStorage.getItem("atelier.jeton"); } catch (e) { j = null; }
  return j || "";
}
let JETON = lireJeton();

function demanderJeton() {
  const champ = el("input", { type: "text", placeholder: "jeton affiché par scripts/lancer.sh" });
  ouvrirModale("Accès à l'atelier", el("div", {},
    el("p", {}, "Ouvrez l'atelier avec le lien complet affiché dans le terminal de scripts/lancer.sh " +
      "(http://127.0.0.1:…/?jeton=…), ou collez ici le jeton (fichier .jeton du dossier de l'atelier)."), champ), [
    { texte: "Valider", principal: true, action: () => {
      JETON = champ.value.trim().replace(/^.*jeton=/, "");
      try { localStorage.setItem("atelier.jeton", JETON); } catch (e) { /* rien */ }
      window.location.reload();
    } },
  ]);
}

function entetes(json) {
  const h = { "X-Atelier": "1", "X-Atelier-Jeton": JETON };
  if (json) h["Content-Type"] = "application/json";
  return h;
}

/* ---------- Utilitaires ---------- */

async function api(chemin, donnees) {
  const options = donnees === undefined ? { headers: entetes(false) } : {
    method: "POST",
    headers: entetes(true),
    body: JSON.stringify(donnees),
  };
  let reponse;
  try {
    reponse = await fetch(chemin, options);
  } catch (e) {
    throw new Error("Serveur de l'atelier injoignable. Est-il lancé (scripts/lancer.sh) ?");
  }
  if (reponse.status === 401) { demanderJeton(); throw new Error("Jeton d'accès manquant ou incorrect."); }
  const json = await reponse.json().catch(() => ({ erreur: "Réponse illisible du serveur" }));
  if (!reponse.ok || (json && json.erreur)) throw new Error(json.erreur || reponse.statusText);
  return json;
}

let minuterieMessage = null;
function message(texte, type) {
  let boite = $("messageFlottant");
  if (!boite) {
    boite = document.createElement("div");
    boite.id = "messageFlottant";
    boite.style.cssText = "position:fixed;bottom:14px;left:50%;transform:translateX(-50%);z-index:20;" +
      "padding:7px 14px;border-radius:5px;max-width:80vw;box-shadow:0 3px 12px rgba(0,0,0,.3);font-size:14px";
    document.body.appendChild(boite);
  }
  boite.textContent = texte;
  boite.style.background = type === "erreur" ? "var(--rouge)" : type === "ok" ? "var(--vert)" : "var(--accent)";
  boite.style.color = "#fff";
  boite.style.display = "block";
  clearTimeout(minuterieMessage);
  minuterieMessage = setTimeout(() => { boite.style.display = "none"; }, type === "erreur" ? 7000 : 3500);
}

function erreur(e) { message(e.message || String(e), "erreur"); }

function el(balise, attributs, ...enfants) {
  const n = document.createElement(balise);
  Object.entries(attributs || {}).forEach(([k, v]) => {
    if (k === "onclick") n.addEventListener("click", v);
    else if (k === "html") n.innerHTML = v;
    else if (k === "classe") n.className = v;
    else n.setAttribute(k, v);
  });
  enfants.forEach(e => { if (e !== null && e !== undefined) n.append(e); });
  return n;
}

function bouton(texte, action, classe) { return el("button", { onclick: action, classe: classe || "" }, texte); }

function copier(texte) {
  if (navigator.clipboard && window.isSecureContext) {
    navigator.clipboard.writeText(texte).then(() => message("Copié."), () => copierSecours(texte));
  } else copierSecours(texte);
}
function copierSecours(texte) {
  const z = el("textarea"); z.value = texte; document.body.appendChild(z); z.select();
  try { document.execCommand("copy"); message("Copié."); } catch (e) { message("Copie impossible", "erreur"); }
  z.remove();
}

/* ---------- Fenêtre modale ---------- */

function ouvrirModale(titre, contenu, boutons, large) {
  $("modaleTitre").textContent = titre;
  const corps = $("modaleCorps");
  corps.innerHTML = "";
  if (typeof contenu === "string") corps.innerHTML = contenu; else corps.append(contenu);
  const zone = $("modaleBoutons");
  zone.innerHTML = "";
  (boutons || [{ texte: "Fermer" }]).forEach(b => {
    zone.append(bouton(b.texte, async () => {
      if (b.action) { const garder = await b.action(); if (garder === true) return; }
      fermerModale();
    }, b.principal ? "principal" : ""));
  });
  $("modale").classList.toggle("large", !!large);
  $("voile").classList.remove("cache");
  const premier = corps.querySelector("input, textarea, select");
  if (premier) premier.focus();
}
function fermerModale() { $("voile").classList.add("cache"); }

/* Demande des valeurs à l'utilisateur ; renvoie une promesse (null si annulé). */
function demander(titre, champs, texteOk) {
  return new Promise(resolve => {
    const form = el("form");
    form.addEventListener("submit", ev => { ev.preventDefault(); valider(); });
    const entrees = {};
    champs.forEach(c => {
      let saisie;
      if (c.type === "choix") {
        saisie = el("select");
        c.options.forEach(([v, t]) => saisie.append(el("option", { value: v }, t)));
        saisie.value = c.defaut || "";
      } else {
        saisie = el("input", { type: "text" });
        saisie.value = c.defaut || "";
        if (c.indication) saisie.placeholder = c.indication;
      }
      entrees[c.nom] = saisie;
      form.append(el("label", {}, c.libelle, saisie));
      if (c.aide) form.append(el("div", { classe: "gris petit" }, c.aide));
    });
    form.append(el("button", { type: "submit", classe: "cache" }));
    let fini = false;
    const valider = () => {
      fini = true;
      const v = {};
      Object.entries(entrees).forEach(([k, s]) => { v[k] = s.value.trim(); });
      fermerModale();
      resolve(v);
    };
    ouvrirModale(titre, form, [
      { texte: texteOk || "Valider", principal: true, action: () => { valider(); } },
      { texte: "Annuler", action: () => { fini = true; resolve(null); } },
    ]);
    $("voile").onclick = ev => { if (ev.target === $("voile") && !fini) { fini = true; fermerModale(); resolve(null); } };
  });
}

/* ---------- Onglets ---------- */

function activerOnglets(idBarre) {
  const barre = $(idBarre);
  barre.querySelectorAll("button[data-onglet]").forEach(b => {
    b.addEventListener("click", () => montrerOnglet(idBarre, b.dataset.onglet));
  });
}
function montrerOnglet(idBarre, cible) {
  const barre = $(idBarre);
  barre.querySelectorAll("button[data-onglet]").forEach(b => {
    b.classList.toggle("actif", b.dataset.onglet === cible);
    $(b.dataset.onglet).classList.toggle("cache", b.dataset.onglet !== cible);
    if (b.dataset.onglet === cible) b.classList.remove("alerte-onglet");
  });
  if (cible === "pLib") chargerBibliotheques();
  if (cible === "pConsignes") chargerConsignes();
}

/* ---------- État général ---------- */

async function chargerEtat() {
  try {
    const e = await api("/api/etat");
    etat.config = e.config;
    const pj = $("etatJava");
    if (e.javac) {
      pj.textContent = "Java " + (e.jdk || "?") + (e.cfr ? " + CFR" : "");
      pj.className = "pastille " + (e.records ? "ok" : "moyen");
      pj.title = e.java + "\n" + e.javac + (e.cfr ? "" : "\nCFR absent : décompilation impossible") +
        (e.records ? "" : "\nJava trop ancien pour les records (16+ requis)");
    } else {
      pj.textContent = "Java absent";
      pj.className = "pastille ko";
      pj.title = "javac introuvable : installez le JDK (scripts/installer.sh)";
    }
    $("lienJavadoc").classList.toggle("cache", !e.javadoc);
    majEtatIA(e.ia);
  } catch (err) { erreur(err); }
}

function majEtatIA(ia) {
  etat.ia = ia;
  const p = $("etatIA");
  if (ia.disponible) {
    p.textContent = "IA : " + (ia.modele || "prête").replace(/\.gguf$/, "");
    p.className = "pastille ok";
    p.title = "Modèle local chargé dans llama-server (127.0.0.1)";
    $("iaIndispo").classList.add("cache");
  } else {
    p.textContent = "IA indisponible";
    p.className = "pastille moyen";
    p.title = ia.message || "";
    const a = $("iaIndispo");
    a.innerHTML = "<b>IA locale indisponible.</b> " + echapperHtml(ia.message || "") +
      "<br>Tout le reste fonctionne : onglets <b>Sans IA</b> et <b>Documentation</b>, compilation et exécution.";
    a.classList.remove("cache");
  }
}

setInterval(async () => {
  try { majEtatIA(await api("/api/ia/etat")); } catch (e) { /* serveur arrêté */ }
}, 15000);

/* ---------- Projets ---------- */

async function chargerProjets(selection) {
  const liste = await api("/api/projets");
  const sel = $("choixProjet");
  sel.innerHTML = "";
  if (!liste.length) sel.append(el("option", { value: "" }, "(aucun projet)"));
  liste.forEach(p => sel.append(el("option", { value: p.nom }, p.nom)));
  let cible = selection || etat.projet;
  if (!cible) { try { cible = localStorage.getItem("atelier.projet"); } catch (e) { cible = null; } }
  if (!liste.some(p => p.nom === cible)) cible = liste.length ? liste[0].nom : null;
  if (cible) { sel.value = cible; await ouvrirProjet(cible); }
  else { etat.projet = null; afficherFichiers(); }
}

async function ouvrirProjet(nom) {
  if (etat.projet && etat.projet !== nom && modificationsEnAttente()) {
    await enregistrerTout();
  }
  etat.projet = nom;
  etat.tampons = {};
  etat.ouvert = null;
  etat.erreursCompil = [];
  etat.compileOk = false;
  etat.modifDepuisCompil = true;
  try { localStorage.setItem("atelier.projet", nom); } catch (e) { /* stockage indisponible */ }
  const info = await rafraichirProjet();
  const r = info.reglages || {};
  $("arguments").value = r.args || "";
  $("entreeStandard").value = r.entree || "";
  majClasses(info.principales, r.classe);
  const premier = info.fichiers.find(f => f.categorie === "source" && f.chemin.endsWith("/" + (r.classe || "Main").split(".").pop() + ".java"))
    || info.fichiers.find(f => f.categorie === "source")
    || info.fichiers.find(f => !f.binaire);
  if (premier) await ouvrirFichier(premier.chemin);
  else afficherEditeur();
  $("consCompil").innerHTML = '<span class="gris">Projet « ' + echapperHtml(nom) + ' » ouvert. Cliquez sur « Compiler ».</span>';
  $("sortieProg").innerHTML = "";
  $("aideExecution").innerHTML = "";
  if (!$("pConsignes").classList.contains("cache")) chargerConsignes();
  if (!$("pLib").classList.contains("cache")) chargerBibliotheques();
}

async function rafraichirProjet() {
  const info = await api("/api/projet?nom=" + encodeURIComponent(etat.projet));
  etat.fichiers = info.fichiers;
  afficherFichiers();
  majListeFichiersIA();
  return info;
}

function majClasses(principales, choix) {
  const sel = $("choixClasse");
  const actuel = choix || sel.value;
  sel.innerHTML = "";
  (principales || []).forEach(c => sel.append(el("option", { value: c }, c)));
  if (actuel && !(principales || []).includes(actuel)) sel.append(el("option", { value: actuel }, actuel));
  if (actuel) sel.value = actuel;
}

async function nouveauProjet() {
  if (!etat.exemples.length) await chargerExemples();
  const options = [["", "Projet vide (Main.java)"]].concat(
    etat.exemples.map(e => [e.id, (e.chapitre ? e.chapitre + " — " : "") + e.titre]));
  const v = await demander("Nouveau projet", [
    { nom: "nom", libelle: "Nom du projet", indication: "ex. exercice1", aide: "Lettres, chiffres, - et _ (pas d'espace)." },
    { nom: "exemple", libelle: "Contenu de départ", type: "choix", options: options },
  ], "Créer");
  if (!v || !v.nom) return null;
  try {
    await api("/api/projets", { nom: v.nom, exemple: v.exemple });
    message("Projet « " + v.nom + " » créé.", "ok");
    await chargerProjets(v.nom);
    return v.nom;
  } catch (e) { erreur(e); return null; }
}

async function creerProjetDepuisExemple(id, titre) {
  const v = await demander("Créer un projet à partir de « " + titre + " »", [
    { nom: "nom", libelle: "Nom du projet", defaut: id },
  ], "Créer");
  if (!v || !v.nom) return;
  try {
    await api("/api/projets", { nom: v.nom, exemple: id });
    await chargerProjets(v.nom);
    message("Projet créé. Compilez puis exécutez.", "ok");
  } catch (e) { erreur(e); }
}

/* ---------- Liste des fichiers ---------- */

function afficherFichiers() {
  const zone = $("listeFichiers");
  zone.innerHTML = "";
  if (!etat.projet) {
    zone.append(el("div", { classe: "gris", style: "padding:8px" }, "Créez un projet avec « Nouveau projet »."));
    return;
  }
  const groupes = [
    ["source", "Sources (src)"], ["autre", "Autres fichiers"], ["classe", "Classes importées (.class)"],
    ["jar", "Archives (.jar)"], ["decompile", "Décompilé (lecture)"],
  ];
  groupes.forEach(([cat, titre]) => {
    const fichiers = etat.fichiers.filter(f => f.categorie === cat);
    if (!fichiers.length) return;
    zone.append(el("div", { classe: "groupe" }, titre));
    fichiers.forEach(f => {
      const nomAffiche = cat === "source" ? f.chemin.replace(/^src\//, "") :
        cat === "classe" ? f.chemin.replace(/^lib\/classes\//, "") : f.chemin;
      const modifie = etat.tampons[f.chemin] && etat.tampons[f.chemin].contenu !== etat.tampons[f.chemin].original;
      const ligne = el("div", {
        classe: "fichier" + (f.chemin === etat.ouvert ? " actif" : "") + (f.binaire ? " binaire" : ""),
        title: f.chemin + " (" + f.taille + " octets)",
      }, nomAffiche, modifie ? el("span", { classe: "modif" }, " ●") : null);
      ligne.addEventListener("click", () => {
        if (f.binaire) { montrerOnglet("ongletsOutils", "pLib"); message("Fichier binaire : utilisez l'onglet Bibliothèques."); }
        else ouvrirFichier(f.chemin);
      });
      zone.append(ligne);
    });
  });
}

/* ---------- Éditeur ---------- */

const zoneCode = () => $("code");

async function ouvrirFichier(chemin, ligne) {
  if (!etat.projet) return;
  memoriserTampon();
  if (!etat.tampons[chemin]) {
    try {
      const r = await api("/api/fichier?projet=" + encodeURIComponent(etat.projet) + "&chemin=" + encodeURIComponent(chemin));
      etat.tampons[chemin] = { contenu: r.contenu, original: r.contenu };
    } catch (e) { erreur(e); return; }
  }
  etat.ouvert = chemin;
  afficherEditeur();
  afficherFichiers();
  majListeFichiersIA();
  if (ligne) allerLigne(ligne);
}

function memoriserTampon() {
  if (etat.ouvert && etat.tampons[etat.ouvert]) etat.tampons[etat.ouvert].contenu = zoneCode().value;
}

function afficherEditeur() {
  const t = etat.ouvert ? etat.tampons[etat.ouvert] : null;
  zoneCode().value = t ? t.contenu : "";
  zoneCode().disabled = !t;
  $("nomFichier").textContent = etat.ouvert || "Aucun fichier ouvert";
  majGouttiere(true);
  majMarqueModif();
  zoneCode().scrollTop = 0;
  zoneCode().setSelectionRange(0, 0);
  majPosition();
}

let nbLignesGouttiere = -1;
function majGouttiere(forcer) {
  const n = zoneCode().value.split("\n").length;
  if (!forcer && n === nbLignesGouttiere) return;
  nbLignesGouttiere = n;
  const erreursIci = new Set(etat.erreursCompil.filter(e => e.fichier === etat.ouvert && e.type === "erreur").map(e => e.ligne));
  const lignes = [];
  for (let i = 1; i <= n; i++) lignes.push(erreursIci.has(i) ? '<span class="err">' + i + "</span>" : String(i));
  $("gouttiere").innerHTML = lignes.join("\n") + "\n ";
  $("gouttiere").scrollTop = zoneCode().scrollTop;
}

function majMarqueModif() {
  const t = etat.ouvert ? etat.tampons[etat.ouvert] : null;
  const modifie = t && zoneCode().value !== t.original;
  $("marqueModif").classList.toggle("cache", !modifie);
}

function majPosition() {
  const z = zoneCode();
  const avant = z.value.slice(0, z.selectionStart);
  const lignes = avant.split("\n");
  $("position").textContent = "L" + lignes.length + " C" + (lignes[lignes.length - 1].length + 1);
}

function allerLigne(n) {
  const z = zoneCode();
  const lignes = z.value.split("\n");
  n = Math.max(1, Math.min(n, lignes.length));
  let pos = 0;
  for (let i = 0; i < n - 1; i++) pos += lignes[i].length + 1;
  z.focus();
  z.setSelectionRange(pos, pos + lignes[n - 1].length);
  const hauteur = 19;
  z.scrollTop = Math.max(0, (n - 6) * hauteur);
  majPosition();
}

function insererTexte(texte) {
  const z = zoneCode();
  z.focus();
  // execCommand conserve l'historique d'annulation (Ctrl+Z) dans la plupart des navigateurs
  if (!document.execCommand || !document.execCommand("insertText", false, texte)) {
    z.setRangeText(texte, z.selectionStart, z.selectionEnd, "end");
    z.dispatchEvent(new Event("input"));
  }
}

function gererTouches(ev) {
  const z = zoneCode();
  if ((ev.ctrlKey || ev.metaKey) && ev.key.toLowerCase() === "s") { ev.preventDefault(); enregistrerCourant(); return; }
  if ((ev.ctrlKey || ev.metaKey) && ev.key.toLowerCase() === "b") { ev.preventDefault(); compiler(); return; }
  if ((ev.ctrlKey || ev.metaKey) && ev.key === "Enter") { ev.preventDefault(); executer(); return; }
  if (ev.key === "Tab") {
    ev.preventDefault();
    const debut = z.selectionStart, fin = z.selectionEnd;
    const valeur = z.value;
    if (debut === fin && !ev.shiftKey) { insererTexte("    "); return; }
    // indentation / désindentation des lignes sélectionnées
    const debutLigne = valeur.lastIndexOf("\n", debut - 1) + 1;
    const bloc = valeur.slice(debutLigne, fin);
    const nouveau = ev.shiftKey ? bloc.replace(/^ {1,4}/gm, "") : bloc.replace(/^/gm, "    ");
    z.setSelectionRange(debutLigne, fin);
    insererTexte(nouveau);
    z.setSelectionRange(debutLigne, debutLigne + nouveau.length);
    return;
  }
  if (ev.key === "Enter" && !ev.ctrlKey && !ev.altKey) {
    ev.preventDefault();
    const avant = z.value.slice(0, z.selectionStart);
    const ligne = avant.slice(avant.lastIndexOf("\n") + 1);
    let indentation = (ligne.match(/^\s*/) || [""])[0];
    if (/[{(]\s*$/.test(ligne)) indentation += "    ";
    insererTexte("\n" + indentation);
    return;
  }
  if (ev.key === "}" ) {
    const avant = z.value.slice(0, z.selectionStart);
    const ligne = avant.slice(avant.lastIndexOf("\n") + 1);
    if (/^ {4,}$/.test(ligne) && z.selectionStart === z.selectionEnd) {
      ev.preventDefault();
      z.setSelectionRange(z.selectionStart - 4, z.selectionStart);
      insererTexte("}");
    }
  }
}

function modificationsEnAttente() {
  memoriserTampon();
  return Object.values(etat.tampons).some(t => t.contenu !== t.original);
}

async function enregistrer(chemin) {
  const t = etat.tampons[chemin];
  if (!t || t.contenu === t.original) return false;
  await api("/api/fichier", { projet: etat.projet, chemin: chemin, contenu: t.contenu });
  t.original = t.contenu;
  etat.modifDepuisCompil = true;
  return true;
}

async function enregistrerCourant() {
  if (!etat.ouvert) return;
  memoriserTampon();
  try {
    if (await enregistrer(etat.ouvert)) message("Enregistré (ancienne version conservée).", "ok");
    majMarqueModif();
    await rafraichirProjet();
  } catch (e) { erreur(e); }
}

async function enregistrerTout() {
  memoriserTampon();
  let n = 0;
  for (const chemin of Object.keys(etat.tampons)) if (await enregistrer(chemin)) n++;
  majMarqueModif();
  if (n) await rafraichirProjet();
  return n;
}

async function nouveauFichier() {
  if (!etat.projet) return message("Créez d'abord un projet.", "erreur");
  const v = await demander("Nouveau fichier", [
    { nom: "nom", libelle: "Nom du fichier", indication: "ex. Etudiant.java ou modele/Etudiant.java",
      aide: "Un fichier .java est placé dans src/. Un dossier devient un package (modele/Etudiant.java → package modele)." },
    { nom: "genre", libelle: "Type", type: "choix", options: [["class", "Classe"], ["main", "Classe avec main"],
      ["record", "Record"], ["interface", "Interface"], ["enum", "Enum"], ["vide", "Fichier vide"]] },
  ], "Créer");
  if (!v || !v.nom) return;
  let chemin = v.nom.replace(/^\/+/, "");
  let contenu = "";
  if (chemin.endsWith(".java") || (!chemin.includes(".") && v.genre !== "vide")) {
    if (!chemin.endsWith(".java")) chemin += ".java";
    if (!chemin.startsWith("src/")) chemin = "src/" + chemin;
    const morceaux = chemin.slice(4, -5).split("/");
    const classe = morceaux.pop();
    if (!/^[A-Za-z_]\w*$/.test(classe)) return message("Nom de classe invalide : " + classe, "erreur");
    const pkg = morceaux.length ? "package " + morceaux.join(".") + ";\n\n" : "";
    const corps = {
      class: "public class " + classe + " {\n\n}\n",
      main: "public class " + classe + " {\n    public static void main(String[] args) {\n        \n    }\n}\n",
      record: "public record " + classe + "(String nom) {\n}\n",
      interface: "public interface " + classe + " {\n\n}\n",
      enum: "public enum " + classe + " {\n    A, B, C\n}\n",
      vide: "",
    }[v.genre];
    contenu = pkg + corps;
  }
  if (etat.fichiers.some(f => f.chemin === chemin)) return message("Ce fichier existe déjà.", "erreur");
  try {
    await api("/api/fichier", { projet: etat.projet, chemin: chemin, contenu: contenu });
    await rafraichirProjet();
    await ouvrirFichier(chemin);
  } catch (e) { erreur(e); }
}

async function renommerFichier() {
  if (!etat.ouvert) return;
  const v = await demander("Renommer " + etat.ouvert, [{ nom: "nom", libelle: "Nouveau chemin", defaut: etat.ouvert }], "Renommer");
  if (!v || !v.nom || v.nom === etat.ouvert) return;
  try {
    await enregistrerTout();
    await api("/api/fichier/renommer", { projet: etat.projet, ancien: etat.ouvert, nouveau: v.nom });
    delete etat.tampons[etat.ouvert];
    etat.ouvert = null;
    await rafraichirProjet();
    await ouvrirFichier(v.nom);
    message("Renommé. Pensez à renommer aussi la classe dans le code si besoin.");
  } catch (e) { erreur(e); }
}

async function supprimerFichier() {
  if (!etat.ouvert) return;
  const chemin = etat.ouvert;
  ouvrirModale("Supprimer " + chemin + " ?", "<p>Une copie de secours est conservée dans le projet (bouton « Versions » après recréation du fichier, ou dossier .atelier/sauvegardes).</p>", [
    { texte: "Supprimer", principal: true, action: async () => {
      try {
        await api("/api/fichier/supprimer", { projet: etat.projet, chemin: chemin });
        delete etat.tampons[chemin];
        etat.ouvert = null;
        afficherEditeur();
        await rafraichirProjet();
        etat.modifDepuisCompil = true;
      } catch (e) { erreur(e); }
    } },
    { texte: "Annuler" },
  ]);
}

async function historique() {
  if (!etat.ouvert) return;
  const chemin = etat.ouvert;
  try {
    const liste = await api("/api/sauvegardes?projet=" + encodeURIComponent(etat.projet) + "&chemin=" + encodeURIComponent(chemin));
    const corps = el("div");
    if (!liste.length) {
      corps.append(el("p", {}, "Aucune version précédente : une copie est créée à chaque enregistrement qui modifie le fichier."));
      return ouvrirModale("Versions de " + chemin, corps);
    }
    const sel = el("select");
    liste.forEach(h => sel.append(el("option", { value: h },
      h.replace(/^(\d{4})(\d\d)(\d\d)-(\d\d)(\d\d)(\d\d).*/, "$3/$2/$1 $4:$5:$6"))));
    const diff = el("div", { classe: "diff" });
    let contenu = "";
    const charger = async () => {
      const r = await api("/api/sauvegarde?projet=" + encodeURIComponent(etat.projet) + "&chemin=" +
        encodeURIComponent(chemin) + "&horodatage=" + sel.value);
      contenu = r.contenu;
      diff.innerHTML = diffEnHtml(zoneCode().value, contenu);
    };
    sel.addEventListener("change", charger);
    corps.append(el("label", {}, "Version enregistrée ", sel),
      el("p", { classe: "gris petit" }, "Différences : en rouge la version actuelle, en vert la version choisie."), diff);
    ouvrirModale("Versions de " + chemin, corps, [
      { texte: "Restaurer dans l'éditeur", principal: true, action: () => {
        zoneCode().value = contenu; memoriserTampon(); majGouttiere(true); majMarqueModif(); afficherFichiers();
        message("Version restaurée dans l'éditeur : enregistrez pour la conserver.");
      } },
      { texte: "Fermer" },
    ], true);
    await charger();
  } catch (e) { erreur(e); }
}

/* ---------- Import / export ---------- */

function importer() {
  if (!etat.projet) return message("Créez ou ouvrez d'abord un projet.", "erreur");
  const corps = el("div", {},
    el("p", {}, "Formats acceptés :"),
    el("ul", { html:
      "<li><b>.java</b> → rangé dans src/ selon sa ligne <code>package</code></li>" +
      "<li><b>.class</b> → rangé dans lib/classes/ selon son package réel (lu dans le fichier)</li>" +
      "<li><b>.jar</b> → lib/ (ajouté au classpath)</li>" +
      "<li><b>.zip</b> → son contenu est importé avec les mêmes règles</li>" +
      "<li>autres fichiers (.txt, .csv…) → racine du projet (le programme s'exécute depuis cette racine)</li>" }),
    el("p", { classe: "gris petit" }, "Un fichier existant différent est remplacé après copie de secours. Les classes importées ne sont pas exécutées pendant l'analyse."));
  ouvrirModale("Importer dans « " + etat.projet + " »", corps, [
    { texte: "Choisir des fichiers…", principal: true, action: () => { $("selFichiers").click(); } },
    { texte: "Choisir un dossier…", action: () => { $("selDossier").click(); } },
    { texte: "Annuler" },
  ]);
}

function lireBase64(fichier) {
  return new Promise((resolve, reject) => {
    const lecteur = new FileReader();
    lecteur.onload = () => resolve(String(lecteur.result).split(",")[1] || "");
    lecteur.onerror = () => reject(lecteur.error);
    lecteur.readAsDataURL(fichier);
  });
}

async function envoyerImport(liste) {
  const fichiers = Array.from(liste);
  if (!fichiers.length) return;
  const total = fichiers.reduce((s, f) => s + f.size, 0);
  if (total > 45 * 1024 * 1024) return message("Trop volumineux (45 Mo maximum par import).", "erreur");
  try {
    message("Import de " + fichiers.length + " fichier(s)…");
    const donnees = [];
    for (const f of fichiers) donnees.push({ nom: f.webkitRelativePath || f.name, base64: await lireBase64(f) });
    const r = await api("/api/importer", { projet: etat.projet, fichiers: donnees });
    const lignes = r.rapport.map(l => "<li>" + echapperHtml(l.fichier) + " → " +
      (l.erreur ? '<span class="ko">' + echapperHtml(l.erreur) + "</span>" : "<code>" + echapperHtml(l.destination) + "</code>" +
        (l.info ? ' <span class="gris">(' + echapperHtml(l.info) + ")</span>" : "")) + "</li>").join("");
    ouvrirModale("Résultat de l'import", "<ul>" + lignes + "</ul>");
    etat.tampons = {};
    const ouvert = etat.ouvert;
    await rafraichirProjet();
    if (ouvert && etat.fichiers.some(f => f.chemin === ouvert)) { etat.ouvert = null; await ouvrirFichier(ouvert); }
    etat.modifDepuisCompil = true;
    if (r.rapport.some(l => (l.destination || "").startsWith("lib/"))) chargerBibliotheques();
  } catch (e) { erreur(e); }
  $("selFichiers").value = "";
  $("selDossier").value = "";
}

/* ---------- Compilation ---------- */

async function compiler() {
  if (!etat.projet) return false;
  $("btnCompiler").disabled = true;
  montrerOnglet("ongletsConsole", "consCompil");
  $("consCompil").innerHTML = '<span class="gris">Compilation en cours…</span>';
  try {
    await enregistrerTout();
    const r = await api("/api/compiler", { projet: etat.projet });
    etat.erreursCompil = r.erreurs;
    etat.sortieCompil = r.sortie;
    etat.compileOk = r.ok;
    etat.modifDepuisCompil = false;
    afficherCompilation(r);
    majClasses(r.principales);
    majGouttiere(true);
    return r.ok;
  } catch (e) {
    erreur(e);
    $("consCompil").textContent = e.message;
    return false;
  } finally {
    $("btnCompiler").disabled = false;
  }
}

function afficherAides(aides) {
  return (aides || []).map(a => '<div class="aide">💡 <b>' + echapperHtml(a.titre) + "</b> — " +
    echapperHtml(a.explication) + "<br><span class=\"gris\">Conseil : " + echapperHtml(a.conseil) + "</span></div>").join("");
}

function afficherCompilation(r) {
  const zone = $("consCompil");
  zone.innerHTML = "";
  if (r.ok) {
    zone.append(el("div", { classe: "succes" }, "✔ Compilation réussie (" + r.duree + " s)."));
    zone.append(el("div", { classe: "aide gris" },
      "Cela signifie seulement que la syntaxe et les types sont corrects : exécutez et testez pour vérifier le comportement."));
  } else {
    const nb = r.erreurs.filter(e => e.type === "erreur").length;
    zone.append(el("div", { classe: "ko", style: "font-family:var(--sans);font-weight:bold" },
      "✘ Compilation échouée" + (nb ? " : " + nb + " erreur(s). Cliquez sur une erreur pour aller à la ligne." : ".")));
    $("ongletsConsole").querySelector('[data-onglet="consCompil"]').classList.add("alerte-onglet");
  }
  r.erreurs.forEach(e => {
    const bloc = el("div", { classe: "erreurCompil" + (e.type === "avertissement" ? " avertissement" : "") },
      el("div", {}, el("b", {}, e.fichier + ":" + e.ligne), " — " + e.message),
      e.extrait ? el("pre", {}, e.extrait) : null);
    bloc.insertAdjacentHTML("beforeend", afficherAides(e.aide));
    bloc.addEventListener("click", () => ouvrirFichier(e.fichier, e.ligne));
    zone.append(bloc);
  });
  if (!r.erreurs.length && !r.ok) {
    zone.append(el("pre", {}, r.sortie));
    zone.insertAdjacentHTML("beforeend", afficherAides(r.aide));
  }
  const details = el("details", {}, el("summary", { classe: "gris petit" }, "Sortie brute de javac et commande"),
    el("pre", {}, (r.sortie || "(aucun message)") + "\n\n$ " + r.commande));
  zone.append(details);
}

/* ---------- Exécution ---------- */

async function executer() {
  if (!etat.projet) return;
  if (etat.execution && etat.execution.enCours) return message("Un programme tourne déjà : arrêtez-le d'abord.", "erreur");
  memoriserTampon();
  if (modificationsEnAttente() || etat.modifDepuisCompil || !etat.compileOk) {
    const ok = await compiler();
    if (!ok) return message("Corrigez d'abord les erreurs de compilation.", "erreur");
  }
  const classe = $("choixClasse").value;
  if (!classe) return message("Aucune classe avec main trouvée.", "erreur");
  const interactif = $("modeInteractif").checked;
  try {
    const r = await api("/api/executer", {
      projet: etat.projet, classe: classe, args: $("arguments").value,
      entree: $("entreeStandard").value, interactif: interactif,
    });
    etat.execution = { id: r.id, position: 0, texte: "", erreurs: "", enCours: true };
    $("sortieProg").innerHTML = "";
    $("aideExecution").innerHTML = "";
    montrerOnglet("ongletsConsole", "consProg");
    $("btnArreter").disabled = false;
    $("btnExecuter").disabled = true;
    $("ligneInteractive").classList.toggle("cache", !interactif);
    if (interactif) $("saisieInteractive").focus();
    suivreExecution();
  } catch (e) { erreur(e); }
}

async function suivreExecution() {
  const ex = etat.execution;
  if (!ex) return;
  let r;
  try {
    r = await api("/api/execution?id=" + ex.id + "&depuis=" + ex.position);
  } catch (e) { erreur(e); finExecution(); return; }
  const sortie = $("sortieProg");
  const enBas = sortie.parentElement.scrollTop + sortie.parentElement.clientHeight >= sortie.parentElement.scrollHeight - 30;
  r.morceaux.forEach(([flux, texte]) => {
    const span = el("span", { classe: flux }, texte);
    sortie.append(span);
    ex.texte += texte;
    if (flux === "erreur") ex.erreurs += texte;
  });
  ex.position = r.position;
  if (enBas) sortie.parentElement.scrollTop = sortie.parentElement.scrollHeight;
  if (r.statut === "en_cours") setTimeout(suivreExecution, 250);
  else {
    finExecution();
    if (ex.erreurs || r.statut !== "termine" || r.code) {
      try {
        const aides = await api("/api/expliquer-execution", { texte: ex.erreurs + ex.texte.slice(-3000) });
        $("aideExecution").innerHTML = afficherAides(aides);
      } catch (e) { /* facultatif */ }
    }
  }
}

function finExecution() {
  if (etat.execution) etat.execution.enCours = false;
  $("btnArreter").disabled = true;
  $("btnExecuter").disabled = false;
  $("ligneInteractive").classList.add("cache");
}

async function arreter() {
  if (!etat.execution || !etat.execution.enCours) return;
  try { await api("/api/arreter", { id: etat.execution.id }); } catch (e) { erreur(e); }
}

async function envoyerLigne(fermer) {
  if (!etat.execution || !etat.execution.enCours) return;
  const saisie = $("saisieInteractive");
  const texte = fermer ? "" : saisie.value + "\n";
  try {
    await api("/api/entree", { id: etat.execution.id, texte: texte, fermer: !!fermer });
    saisie.value = "";
  } catch (e) { erreur(e); }
}

/* ---------- Propositions de fichiers (IA, formulaires, exemples d'appel) ---------- */

function extraireFichiers(texte) {
  const resultat = new Map();
  const motif = /```[ \t]*([\w+-]*)[ \t]*\r?\n([\s\S]*?)```/g;
  let m;
  while ((m = motif.exec(texte))) {
    const langue = (m[1] || "").toLowerCase();
    if (langue && langue !== "java") continue;
    const code = m[2];
    const type = code.match(/public\s+(?:final\s+|abstract\s+|sealed\s+|non-sealed\s+|strictfp\s+)*(?:class|interface|record|enum)\s+(\w+)/) ||
      code.match(/^(?:final\s+|abstract\s+)*(?:class|interface|record|enum)\s+(\w+)/m);
    if (!type) continue;
    const pkg = code.match(/^\s*package\s+([\w.]+)\s*;/m);
    // Le chemin découle du code : le fichier doit porter le nom de la classe public et suivre son package
    const chemin = "src/" + (pkg ? pkg[1].replace(/\./g, "/") + "/" : "") + type[1] + ".java";
    resultat.set(chemin, code.replace(/\s+$/, "") + "\n");
  }
  return Array.from(resultat, ([chemin, code]) => ({ chemin, code }));
}

async function contenuActuel(chemin) {
  if (etat.tampons[chemin]) { memoriserTampon(); return etat.tampons[chemin].contenu; }
  if (!etat.fichiers.some(f => f.chemin === chemin)) return null;
  try {
    const r = await api("/api/fichier?projet=" + encodeURIComponent(etat.projet) + "&chemin=" + encodeURIComponent(chemin));
    return r.contenu;
  } catch (e) { return null; }
}

function classeDuChemin(chemin) {
  return chemin.replace(/^src\//, "").replace(/\.java$/, "").replace(/\//g, ".");
}

/* Si le fichier contient main, le propose comme classe à exécuter. */
function choisirClasseSiMain(chemin, code) {
  if (/static\s+(public\s+)?void\s+main\s*\(/.test(code) && chemin.startsWith("src/")) majClasses(null, classeDuChemin(chemin));
}

async function appliquerFichier(chemin, code) {
  await api("/api/fichier", { projet: etat.projet, chemin: chemin, contenu: code });
  etat.tampons[chemin] = { contenu: code, original: code };
  etat.modifDepuisCompil = true;
  await rafraichirProjet();
  await ouvrirFichier(chemin);
  choisirClasseSiMain(chemin, code);
}

function afficherPropositions(zone, fichiers, options) {
  options = options || {};
  zone.innerHTML = "";
  if (!fichiers.length) return;
  zone.append(el("h3", {}, "Fichiers proposés (" + fichiers.length + ")"));
  zone.append(el("p", { classe: "gris petit" },
    "Vérifiez les différences avant d'appliquer. L'ancienne version est sauvegardée automatiquement."));
  fichiers.forEach(f => {
    const etiquette = el("span", { classe: "gris" }, " …");
    const diff = el("div", { classe: "diff cache" });
    const appliquer = bouton("Appliquer", async () => {
      if (!etat.projet) {
        const nom = await nouveauProjet();
        if (!nom) return;
      }
      try {
        await appliquerFichier(f.chemin, f.code);
        appliquer.disabled = true;
        etiquette.textContent = " ✔ appliqué";
        if (options.classe) majClasses(null, options.classe);
        if (options.entree !== undefined && options.entree !== null && options.entree !== "") $("entreeStandard").value = options.entree;
        message("Fichier " + f.chemin + " appliqué.", "ok");
      } catch (e) { erreur(e); }
    }, "principal");
    const carte = el("div", { classe: "proposition" },
      el("div", {}, el("span", { classe: "titre" }, f.chemin), etiquette),
      el("div", { classe: "boutons" },
        bouton("Voir le code / les différences", async () => {
          const actuel = await contenuActuel(f.chemin);
          diff.innerHTML = actuel === null ? diffEnHtml("", f.code) : diffEnHtml(actuel, f.code);
          diff.classList.toggle("cache");
        }), appliquer, bouton("Copier", () => copier(f.code))),
      diff);
    zone.append(carte);
    if (etat.projet) contenuActuel(f.chemin).then(actuel => {
      etiquette.textContent = actuel === null ? " (nouveau fichier)" : actuel === f.code ? " (identique)" : " (remplace le fichier existant)";
    });
  });
  if (fichiers.length > 1) {
    zone.append(el("div", { classe: "boutons" }, bouton("Appliquer tous les fichiers", async () => {
      if (!etat.projet && !(await nouveauProjet())) return;
      try {
        for (const f of fichiers) await api("/api/fichier", { projet: etat.projet, chemin: f.chemin, contenu: f.code });
        Object.keys(etat.tampons).forEach(k => { if (fichiers.some(f => f.chemin === k)) delete etat.tampons[k]; });
        etat.modifDepuisCompil = true;
        await rafraichirProjet();
        await ouvrirFichier(fichiers[fichiers.length - 1].chemin);
        fichiers.forEach(f => choisirClasseSiMain(f.chemin, f.code));
        if (options.classe) majClasses(null, options.classe);
        if (options.entree) $("entreeStandard").value = options.entree;
        zone.querySelectorAll(".proposition .titre + span").forEach(s => { s.textContent = " ✔ appliqué"; });
        message(fichiers.length + " fichiers appliqués.", "ok");
      } catch (e) { erreur(e); }
    }, "principal")));
  }
}

/* ---------- Assistant IA ---------- */

function majListeFichiersIA() {
  const zone = $("iaListeFichiers");
  const coches = new Set(Array.from(zone.querySelectorAll("input:checked")).map(c => c.value));
  zone.innerHTML = "";
  const candidats = etat.fichiers.filter(f => f.categorie === "source" || f.categorie === "decompile" ||
    (f.categorie === "autre" && /\.(md|txt)$/i.test(f.chemin)));
  candidats.forEach(f => {
    const c = el("input", { type: "checkbox", value: f.chemin });
    if (f.chemin === etat.ouvert) { c.checked = true; c.disabled = true; } else if (coches.has(f.chemin)) c.checked = true;
    zone.append(el("label", { classe: "petit", style: "margin:1px 0" }, c, " " + f.chemin));
  });
  $("iaNbFichiers").textContent = "(" + (candidats.length ? "fichier ouvert + cochés" : "aucun") + ")";
}

function majModeIA() {
  const mode = $("iaMode").value;
  $("iaErreursBloc").classList.toggle("cache", mode !== "corriger");
  const indications = {
    generer: "Ex. : Écris un programme qui lit 5 notes au clavier et affiche la moyenne et la meilleure note.",
    completer: "Ex. : Complète la méthode moyenne() qui renvoie la moyenne des notes (0 si la liste est vide).",
    expliquer: "Facultatif : une question précise sur le code.",
    corriger: "Facultatif : ce que le programme devrait faire.",
    tester: "Facultatif : cas particuliers à vérifier.",
    question: "Ex. : Quelle différence entre Comparable et Comparator ?",
  };
  $("iaConsigne").placeholder = indications[mode] || "";
}

function demanderCorrection() {
  let texte = "";
  if (etat.erreursCompil.length || (!etat.compileOk && etat.sortieCompil)) {
    texte = etat.sortieCompil;
    // inclure les fichiers concernés
    const concernes = new Set(etat.erreursCompil.map(e => e.fichier));
    $("iaListeFichiers").querySelectorAll("input").forEach(c => { if (concernes.has(c.value)) c.checked = true; });
    if (concernes.size && !concernes.has(etat.ouvert)) ouvrirFichier(Array.from(concernes)[0]);
  } else if (etat.execution && etat.execution.texte) {
    texte = "Sortie du programme " + $("choixClasse").value + " :\n" + etat.execution.texte.slice(-2500);
  }
  if (!texte) return message("Aucune erreur récente : compilez ou exécutez d'abord.", "erreur");
  $("iaMode").value = "corriger";
  majModeIA();
  $("iaErreurs").value = texte;
  montrerOnglet("ongletsOutils", "pIA");
  $("iaConsigne").focus();
}

async function genererIA() {
  if (!etat.projet) return message("Créez ou ouvrez d'abord un projet.", "erreur");
  const mode = $("iaMode").value;
  const consigne = $("iaConsigne").value.trim();
  if ((mode === "generer" || mode === "question" || mode === "completer") && !consigne)
    return message("Écrivez d'abord une consigne.", "erreur");
  if (["completer", "expliquer", "tester"].includes(mode) && !etat.ouvert)
    return message("Ouvrez d'abord le fichier concerné.", "erreur");
  await enregistrerTout();
  const fichiers = Array.from($("iaListeFichiers").querySelectorAll("input:checked")).map(c => c.value)
    .filter(c => c !== etat.ouvert);
  const corps = {
    projet: etat.projet, mode: mode, consigne: consigne,
    fichier: (mode === "generer" || mode === "question") && !fichiers.length ? "" : (etat.ouvert || ""),
    fichiers: fichiers, erreurs: mode === "corriger" ? $("iaErreurs").value : "",
  };
  const ctrl = new AbortController();
  etat.controleur = ctrl;
  $("btnGenerer").disabled = true;
  $("btnInterrompre").disabled = false;
  $("iaReponse").innerHTML = "";
  $("iaPropositions").innerHTML = "";
  $("iaResume").textContent = "";
  const debut = Date.now();
  let texte = "";
  let dernierRendu = 0;
  const statut = $("iaStatut");
  statut.textContent = "Préparation du contexte…";
  const horloge = setInterval(() => {
    const s = Math.round((Date.now() - debut) / 1000);
    statut.textContent = (texte ? "Génération… " : "Lecture de la consigne par le modèle… ") + s + " s" +
      (texte ? " (" + texte.length + " caractères)" : "");
  }, 500);
  const rendre = () => {
    $("iaReponse").innerHTML = markdownEnHtml(texte);
    ajouterBoutonsCopie($("iaReponse"));
  };
  let interrompu = false;
  let vitesse = null;
  try {
    const reponse = await fetch("/api/ia/generer", {
      method: "POST", headers: entetes(true),
      body: JSON.stringify(corps), signal: ctrl.signal,
    });
    if (!reponse.ok) {
      const j = await reponse.json().catch(() => ({}));
      throw new Error(j.erreur || reponse.statusText);
    }
    const lecteur = reponse.body.getReader();
    const decodeur = new TextDecoder();
    let tampon = "";
    for (;;) {
      const { value, done } = await lecteur.read();
      if (done) break;
      tampon += decodeur.decode(value, { stream: true });
      let k;
      while ((k = tampon.indexOf("\n\n")) >= 0) {
        const evenement = tampon.slice(0, k);
        tampon = tampon.slice(k + 2);
        if (!evenement.startsWith("data: ")) continue;
        const d = JSON.parse(evenement.slice(6));
        if (d.t) texte += d.t;
        if (d.contexte) $("iaResume").textContent = "Contexte envoyé : " + (d.contexte.join(" · ") || "consigne seule");
        if (d.erreur) throw new Error(d.erreur);
        if (d.vitesse) vitesse = d.vitesse;
      }
      if (Date.now() - dernierRendu > 150) { rendre(); dernierRendu = Date.now(); }
    }
  } catch (e) {
    if (e.name === "AbortError") interrompu = true;
    else { erreur(e); texte += "\n\n> " + e.message; }
  } finally {
    clearInterval(horloge);
    etat.controleur = null;
    $("btnGenerer").disabled = false;
    $("btnInterrompre").disabled = true;
    const duree = Math.round((Date.now() - debut) / 1000);
    statut.textContent = (interrompu ? "Interrompu" : "Terminé") + " en " + duree + " s" +
      (vitesse ? " — lecture " + vitesse.prompt_n + " tokens à " + vitesse.prompt_par_s + " t/s, écriture " +
        vitesse.predicted_n + " tokens à " + vitesse.predicted_par_s + " t/s." : ".");
    if (interrompu) texte += "\n\n> Génération interrompue.";
    rendre();
    const fichiers = extraireFichiers(texte);
    afficherPropositions($("iaPropositions"), fichiers, {});
    if (fichiers.length) $("iaPropositions").insertAdjacentHTML("beforeend",
      '<p class="alerte petit">Le code proposé par l\'IA peut contenir des erreurs : appliquez, compilez, exécutez et vérifiez le résultat.</p>');
  }
}

function interrompreIA() { if (etat.controleur) etat.controleur.abort(); }

function ajouterBoutonsCopie(zone) {
  zone.querySelectorAll("pre").forEach(pre => {
    if (pre.querySelector(".copier")) return;
    const b = el("button", { classe: "copier" }, "Copier");
    b.addEventListener("click", () => copier(pre.querySelector("code") ? pre.querySelector("code").textContent : pre.textContent));
    pre.append(b);
  });
}

/* ---------- Sans IA : formulaires et exemples ---------- */

async function chargerFormulaires() {
  etat.formulaires = await api("/api/formulaires");
  const sel = $("choixFormulaire");
  sel.innerHTML = "";
  etat.formulaires.forEach(f => sel.append(el("option", { value: f.id }, f.titre)));
  afficherFormulaire();
}

function afficherFormulaire() {
  const f = etat.formulaires.find(x => x.id === $("choixFormulaire").value);
  const form = $("formulaire");
  form.innerHTML = "";
  $("resultatFormulaire").innerHTML = "";
  if (!f) return;
  $("descFormulaire").textContent = f.description;
  f.champs.forEach(c => {
    let s;
    if (c.type === "zone") { s = el("textarea", { name: c.nom, rows: "4" }); s.value = c.defaut || ""; }
    else if (c.type === "choix") {
      s = el("select", { name: c.nom });
      c.options.forEach(([v, t]) => s.append(el("option", { value: v }, t)));
      s.value = c.defaut;
    } else if (c.type === "case") {
      s = el("input", { type: "checkbox", name: c.nom });
      s.checked = !!c.defaut;
      form.append(el("label", {}, s, " " + c.libelle));
      return;
    } else { s = el("input", { type: "text", name: c.nom }); s.value = c.defaut || ""; }
    form.append(el("label", {}, c.libelle, s));
    if (c.aide) form.append(el("div", { classe: "gris petit" }, c.aide));
  });
}

async function genererFormulaire() {
  const id = $("choixFormulaire").value;
  const valeurs = {};
  $("formulaire").querySelectorAll("[name]").forEach(s => { valeurs[s.name] = s.type === "checkbox" ? s.checked : s.value; });
  try {
    const r = await api("/api/formulaire", { id: id, valeurs: valeurs });
    const zone = $("resultatFormulaire");
    const fichiers = Object.entries(r.fichiers).map(([chemin, code]) => ({ chemin, code }));
    const propositions = el("div");
    zone.innerHTML = "";
    zone.append(el("p", { classe: "note" }, r.explication + (r.entree ? " Entrée d'exemple : appliquée dans « Entrée standard »." : "")));
    zone.append(propositions);
    afficherPropositions(propositions, fichiers, { classe: r.classe, entree: r.entree });
    zone.append(el("div", { classe: "boutons" }, bouton("Créer un nouveau projet avec ces fichiers", async () => {
      const nom = await nouveauProjet();
      if (!nom) return;
      try {
        for (const f of fichiers) await api("/api/fichier", { projet: nom, chemin: f.chemin, contenu: f.code });
        if (!fichiers.some(f => f.chemin === "src/Main.java")) await api("/api/fichier/supprimer", { projet: nom, chemin: "src/Main.java" });
        await api("/api/reglages", { projet: nom, reglages: { classe: r.classe, args: "", entree: r.entree || "" } });
        await ouvrirProjet(nom);
        message("Projet prêt : cliquez sur Exécuter.", "ok");
      } catch (e) { erreur(e); }
    })));
  } catch (e) { erreur(e); }
}

async function chargerExemples() {
  etat.exemples = await api("/api/exemples");
  afficherExemples();
}

function afficherExemples() {
  const filtre = $("filtreExemples").value.toLowerCase();
  const zone = $("listeExemples");
  zone.innerHTML = "";
  etat.exemples.filter(e => !filtre || (e.titre + " " + (e.chapitre || "") + " " + (e.description || "") + " " +
    (e.motscles || []).join(" ")).toLowerCase().includes(filtre)).forEach(e => {
    zone.append(el("div", { classe: "carte" },
      el("div", { classe: "titre" }, e.titre),
      el("div", { classe: "gris petit" }, (e.chapitre || "") + (e.genre ? " · " + e.genre : "")),
      el("div", { classe: "petit" }, e.description || ""),
      el("div", { classe: "actions" },
        bouton("Voir", () => voirExemple(e.id)),
        bouton("Créer un projet", () => creerProjetDepuisExemple(e.id, e.titre)))));
  });
}

async function voirExemple(id) {
  try {
    const r = await api("/api/exemple?id=" + encodeURIComponent(id));
    let md = "";
    if (r.fichiers["ENONCE.md"]) md += r.fichiers["ENONCE.md"] + "\n\n---\n\n";
    Object.entries(r.fichiers).forEach(([chemin, contenu]) => {
      if (chemin === "ENONCE.md") return;
      md += "### " + chemin + "\n\n```" + (chemin.endsWith(".java") ? "java" : "") + "\n" + contenu + "\n```\n\n";
    });
    const corps = el("div", { classe: "markdown", html: markdownEnHtml(md) });
    ajouterBoutonsCopie(corps);
    ouvrirModale(r.meta.titre, corps, [
      { texte: "Créer un projet avec cet exemple", principal: true, action: () => { creerProjetDepuisExemple(id, r.meta.titre); } },
      { texte: "Fermer" },
    ], true);
  } catch (e) { erreur(e); }
}

/* ---------- Documentation ---------- */

async function chargerFiches() {
  etat.fiches = await api("/api/fiches");
  const zone = $("listeFiches");
  zone.innerHTML = "<h3>Fiches</h3>";
  etat.fiches.forEach(f => {
    const ligne = el("div", { classe: "fiche" }, f.titre);
    ligne.addEventListener("click", () => ouvrirFiche(f.id));
    zone.append(ligne);
  });
}

async function ouvrirFiche(id, section) {
  try {
    const f = await api("/api/fiche?id=" + encodeURIComponent(id));
    const zone = $("ficheOuverte");
    zone.innerHTML = markdownEnHtml(f.texte);
    ajouterBoutonsCopie(zone);
    zone.prepend(el("div", { classe: "boutons" },
      bouton("↑ Liste des fiches", () => { $("pDoc").scrollTop = 0; }),
      bouton("Agrandir", () => {
        const c = el("div", { classe: "markdown", html: markdownEnHtml(f.texte) });
        ajouterBoutonsCopie(c);
        ouvrirModale(f.titre, c, null, true);
      })));
    zone.querySelectorAll("a[data-fiche]").forEach(a => a.addEventListener("click", ev => {
      ev.preventDefault(); ouvrirFiche(a.dataset.fiche);
    }));
    let cible = zone;
    if (section) {
      const titre = Array.from(zone.querySelectorAll("h2, h3")).find(h => h.textContent.trim() === section.trim());
      if (titre) cible = titre;
    }
    cible.scrollIntoView({ block: "start" });
  } catch (e) { erreur(e); }
}

async function rechercherDoc() {
  const q = $("rechercheDoc").value.trim();
  const zone = $("resultatsDoc");
  zone.innerHTML = "";
  if (!q) return;
  try {
    const res = await api("/api/recherche?q=" + encodeURIComponent(q));
    if (!res.length) { zone.append(el("p", { classe: "gris" }, "Aucun résultat. Essayez un autre mot (ex. « tri », « record », « iterator »).")); return; }
    zone.append(el("h3", {}, res.length + " résultat(s)"));
    res.forEach(r => {
      const carte = el("div", { classe: "carte resultat" },
        el("div", { classe: "titre" }, (r.type === "exemple" ? "📦 Exemple : " : "📄 ") + r.titre + (r.section && r.type === "fiche" ? " › " + r.section : "")),
        el("div", { classe: "petit gris" }, r.extrait));
      carte.addEventListener("click", () => {
        if (r.type === "fiche") ouvrirFiche(r.id, r.section); else voirExemple(r.id);
      });
      zone.append(carte);
    });
  } catch (e) { erreur(e); }
}

/* ---------- Bibliothèques (.class / .jar) ---------- */

async function chargerBibliotheques() {
  if (!etat.projet) return;
  const zone = $("infosLib");
  try {
    const inv = await api("/api/bibliotheques?projet=" + encodeURIComponent(etat.projet));
    zone.innerHTML = "";
    if (!inv.classes.length) {
      zone.append(el("p", { classe: "gris" }, "Aucune classe importée dans ce projet. Utilisez « Importer » (fichiers ou dossier) pour ajouter des .class ou des .jar."));
      return;
    }
    if (inv.dependances_absentes.length) {
      zone.append(el("div", { classe: "alerte petit" }, "Classes référencées mais absentes (dépendances manquantes ?) : " +
        inv.dependances_absentes.slice(0, 20).join(", ") + (inv.dependances_absentes.length > 20 ? "…" : "")));
    }
    const jars = new Set(inv.classes.map(c => c.origine).filter(o => o.endsWith(".jar")));
    jars.forEach(j => zone.append(el("div", { classe: "boutons" }, el("code", {}, j),
      bouton("Décompiler le jar (CFR)", () => decompiler(j)))));
    const table = el("table", { classe: "lib" });
    table.append(el("tr", {}, el("th", {}, "Classe"), el("th", {}, "Java"), el("th", {}, "Actions")));
    inv.classes.forEach(c => {
      const actions = el("td");
      if (!c.erreur || c.nom_interne) {
        actions.append(bouton("Signatures", () => javap(c.nom, false)));
        actions.append(bouton("Tout (privé)", () => javap(c.nom, true)));
        if (c.public && !c.nom.includes("$")) actions.append(bouton("Exemple d'appel", () => exempleAppel(c.nom)));
        if (c.origine === "lib/classes") actions.append(bouton("Décompiler", () => decompiler(c.nom)));
      }
      const java = c.java ? "Java " + c.java : "?";
      const ligne = el("tr", {},
        el("td", { classe: "nom" }, c.nom || "?",
          el("div", { classe: "gris" }, (c.genre || "") + (c.public === false ? " (non public)" : "") + " · " + c.origine),
          c.erreur ? el("div", { classe: "ko" }, c.erreur) : null,
          c.dependances_absentes && c.dependances_absentes.length ? el("div", { classe: "ko" }, "dépend de : " + c.dependances_absentes.join(", ")) : null),
        el("td", { classe: c.incompatible ? "ko" : "" }, java + (c.incompatible ? " > JDK " + inv.jdk + " : incompatible !" : "")),
        actions);
      table.append(ligne);
    });
    zone.append(table);
  } catch (e) { zone.textContent = e.message; }
}

async function javap(classe, prive) {
  const zone = $("sortieLib");
  zone.innerHTML = '<p class="gris">javap en cours…</p>';
  try {
    const r = await api("/api/javap", { projet: etat.projet, classe: classe, prive: prive });
    zone.innerHTML = "";
    zone.append(el("h3", {}, "Signatures de " + classe + (prive ? " (y compris privées)" : " (public et protected)")),
      el("pre", { classe: "bloc" }, r.texte),
      el("p", { classe: "gris petit" }, "Ces signatures sont lues dans le bytecode : ce sont les seules méthodes qu'on peut appeler (les private ne sont pas accessibles depuis votre code)."));
    zone.scrollIntoView({ block: "start" });
  } catch (e) { zone.textContent = e.message; }
}

async function exempleAppel(classe) {
  const zone = $("sortieLib");
  zone.innerHTML = '<p class="gris">Analyse…</p>';
  try {
    const r = await api("/api/exemple-appel", { projet: etat.projet, classe: classe });
    zone.innerHTML = "";
    zone.append(el("h3", {}, "Exemple d'appel de " + classe),
      el("p", { classe: "gris petit" }, "Construit uniquement à partir des signatures réelles (javap). Remplacez les valeurs d'exemple et les TODO par des valeurs utiles."));
    const props = el("div");
    zone.append(props);
    afficherPropositions(props, [{ chemin: r.fichier, code: r.code }], { classe: r.fichier.replace(/^src\//, "").replace(/\.java$/, "") });
    zone.scrollIntoView({ block: "start" });
  } catch (e) { zone.textContent = e.message; }
}

async function decompiler(cible) {
  const zone = $("sortieLib");
  zone.innerHTML = '<p class="gris">Décompilation avec CFR… (peut prendre un moment)</p>';
  try {
    const r = await api("/api/decompiler", { projet: etat.projet, cible: cible });
    zone.innerHTML = "";
    zone.append(el("h3", {}, "Décompilation de " + cible),
      el("p", { classe: "alerte petit" }, "Le code décompilé est une reconstruction : commentaires, noms de variables locales et mise en forme d'origine peuvent être perdus, et certaines constructions peuvent différer. Les fichiers binaires d'origine sont conservés intacts dans lib/."));
    if (!r.fichiers.length) zone.append(el("pre", { classe: "bloc" }, r.sortie || "Aucun fichier produit."));
    r.fichiers.forEach(f => {
      const l = el("div", { classe: "fichier" }, f);
      l.addEventListener("click", () => { delete etat.tampons[f]; ouvrirFichier(f); });
      zone.append(l);
    });
    if (r.fichiers.length) zone.append(el("p", { classe: "gris petit" }, "Cliquez pour lire. Ces fichiers (dossier decompile/) ne sont pas compilés avec le projet ; cochez-les dans « Fichiers envoyés à l'IA » pour les utiliser comme contexte."));
    await rafraichirProjet();
  } catch (e) { zone.textContent = e.message; }
}

/* ---------- Consignes ---------- */

async function chargerConsignes() {
  if (!etat.projet) return;
  const zone = $("listeConsignes");
  try {
    const liste = await api("/api/consignes?projet=" + encodeURIComponent(etat.projet));
    zone.innerHTML = "";
    if (!liste.length) zone.append(el("p", { classe: "gris" }, "Aucune consigne enregistrée."));
    liste.slice().reverse().forEach(c => {
      const carte = el("div", { classe: "carte" },
        el("div", { classe: "gris petit" }, c.date + " · " + c.mode),
        el("div", { style: "white-space:pre-wrap" }, c.texte || "(sans texte)"),
        el("div", { classe: "actions" },
          bouton("Réutiliser", () => {
            $("iaConsigne").value = c.texte;
            if ([...$("iaMode").options].some(o => o.value === c.mode)) $("iaMode").value = c.mode;
            majModeIA();
            montrerOnglet("ongletsOutils", "pIA");
          }),
          c.reponse ? bouton("Voir la réponse", () => {
            const corps = el("div", { classe: "markdown", html: markdownEnHtml(c.reponse) });
            ajouterBoutonsCopie(corps);
            const props = el("div");
            corps.append(props);
            afficherPropositions(props, extraireFichiers(c.reponse), {});
            ouvrirModale("Réponse du " + c.date, corps, null, true);
          }) : null));
      zone.append(carte);
    });
  } catch (e) { zone.textContent = e.message; }
}

async function garderConsigne() {
  const texte = $("nouvelleConsigne").value.trim();
  if (!texte || !etat.projet) return;
  try {
    await api("/api/consigne", { projet: etat.projet, mode: "note", texte: texte });
    $("nouvelleConsigne").value = "";
    chargerConsignes();
  } catch (e) { erreur(e); }
}

/* ---------- Réglages et aide ---------- */

async function reglages() {
  await chargerEtat();
  const c = etat.config;
  const champs = [
    ["delai_execution_s", "Délai maximal d'exécution (secondes)"],
    ["memoire_java_mo", "Mémoire maximale Java (-Xmx, en Mo)"],
    ["pile_java_ko", "Taille de pile (-Xss, en Ko) — récursivité profonde"],
    ["sortie_max_caracteres", "Taille maximale de la sortie console (caractères)"],
    ["release_javac", "Option --release de javac (vide = version du JDK)"],
    ["ia_url", "Adresse de llama-server"],
    ["ia_contexte_tokens", "Contexte IA (tokens) — identique au -c de llama-server"],
    ["ia_max_tokens", "Longueur maximale d'une réponse IA (tokens)"],
    ["ia_temperature", "Température IA (0 = déterministe, 0.2 conseillé)"],
    ["ia_extraits_doc", "Nombre d'extraits de fiches ajoutés au contexte IA"],
  ];
  const v = await demander("Réglages", champs.map(([k, l]) => ({ nom: k, libelle: l, defaut: String(c[k] === undefined ? "" : c[k]) })), "Enregistrer");
  if (!v) return;
  try {
    etat.config = await api("/api/config", v);
    message("Réglages enregistrés.", "ok");
  } catch (e) { erreur(e); }
}

function aide() {
  ouvrirModale("Guide rapide", markdownEnHtml([
    "1. **Nouveau projet** (vide ou à partir d'un exemple), ou choisissez un projet dans la liste.",
    "2. Écrivez une **consigne** dans l'onglet *Assistant IA* puis **Générer** — ou utilisez l'onglet *Sans IA* (formulaires et exemples).",
    "3. Vérifiez les fichiers proposés puis **Appliquer** (l'ancienne version est sauvegardée).",
    "4. **Compiler** (Ctrl+B) : les erreurs s'affichent avec une explication ; cliquez pour aller à la ligne.",
    "5. **Exécuter** (Ctrl+Entrée) : choisissez la classe, les arguments et l'entrée standard.",
    "6. **Arrêter** coupe un programme bloqué (le délai maximal l'arrête aussi automatiquement).",
    "7. **Demander une correction** envoie les erreurs exactes à l'IA.",
    "8. **Exporter** télécharge le projet en .zip.",
    "",
    "Raccourcis : Ctrl+S enregistrer · Tab / Maj+Tab indenter · Ctrl+Z annuler.",
    "",
    "Fichiers .class / .jar fournis : **Importer**, puis onglet *Bibliothèques* (signatures, exemple d'appel, décompilation).",
    "",
    "Le guide complet est dans le fichier **README.md** du dossier de l'atelier (et DEPANNAGE.md), et la fiche *Utiliser l'atelier* dans *Documentation*.",
  ].join("\n")));
}

/* ---------- Démarrage ---------- */

function brancher() {
  activerOnglets("ongletsConsole");
  activerOnglets("ongletsOutils");
  $("choixProjet").addEventListener("change", e => { if (e.target.value) ouvrirProjet(e.target.value).catch(erreur); });
  $("btnNouveauProjet").addEventListener("click", nouveauProjet);
  $("btnImporter").addEventListener("click", importer);
  $("btnExporter").addEventListener("click", async () => {
    if (!etat.projet) return;
    await enregistrerTout();
    window.location.href = "/api/exporter?projet=" + encodeURIComponent(etat.projet) + "&jeton=" + encodeURIComponent(JETON);
  });
  $("btnReglages").addEventListener("click", reglages);
  $("btnAide").addEventListener("click", aide);
  $("btnNouveauFichier").addEventListener("click", nouveauFichier);
  $("btnRenommer").addEventListener("click", renommerFichier);
  $("btnSupprimer").addEventListener("click", supprimerFichier);
  $("btnEnregistrer").addEventListener("click", enregistrerCourant);
  $("btnHistorique").addEventListener("click", historique);
  $("btnCompiler").addEventListener("click", compiler);
  $("btnExecuter").addEventListener("click", executer);
  $("btnArreter").addEventListener("click", arreter);
  $("btnViderConsole").addEventListener("click", () => {
    $("sortieProg").innerHTML = ""; $("aideExecution").innerHTML = ""; $("consCompil").innerHTML = "";
  });
  $("btnCorrigerIA").addEventListener("click", demanderCorrection);
  $("btnEnvoyerLigne").addEventListener("click", () => envoyerLigne(false));
  $("btnFinEntree").addEventListener("click", () => envoyerLigne(true));
  $("saisieInteractive").addEventListener("keydown", e => { if (e.key === "Enter") { e.preventDefault(); envoyerLigne(false); } });
  $("selFichiers").addEventListener("change", e => envoyerImport(e.target.files));
  $("selDossier").addEventListener("change", e => envoyerImport(e.target.files));
  $("btnGenerer").addEventListener("click", genererIA);
  $("btnInterrompre").addEventListener("click", interrompreIA);
  $("iaMode").addEventListener("change", majModeIA);
  $("choixFormulaire").addEventListener("change", afficherFormulaire);
  $("btnGenererFormulaire").addEventListener("click", genererFormulaire);
  $("filtreExemples").addEventListener("input", afficherExemples);
  $("btnRechercheDoc").addEventListener("click", rechercherDoc);
  $("rechercheDoc").addEventListener("keydown", e => { if (e.key === "Enter") rechercherDoc(); });
  $("btnActualiserLib").addEventListener("click", chargerBibliotheques);
  $("btnGarderConsigne").addEventListener("click", garderConsigne);
  $("voile").addEventListener("click", e => { if (e.target === $("voile")) fermerModale(); });
  document.addEventListener("keydown", e => {
    if (e.key === "Escape" && !$("voile").classList.contains("cache")) fermerModale();
    if ((e.ctrlKey || e.metaKey) && e.key === "Enter" && document.activeElement !== zoneCode()) { e.preventDefault(); executer(); }
  });

  const z = zoneCode();
  z.addEventListener("keydown", gererTouches);
  z.addEventListener("input", () => {
    majGouttiere(false); majMarqueModif(); etat.modifDepuisCompil = true;
    if (etat.ouvert && etat.tampons[etat.ouvert]) {
      const avant = etat.tampons[etat.ouvert].contenu !== etat.tampons[etat.ouvert].original;
      memoriserTampon();
      const apres = etat.tampons[etat.ouvert].contenu !== etat.tampons[etat.ouvert].original;
      if (avant !== apres) afficherFichiers();
    }
  });
  z.addEventListener("scroll", () => { $("gouttiere").scrollTop = z.scrollTop; });
  ["keyup", "click"].forEach(ev => z.addEventListener(ev, majPosition));
  window.addEventListener("beforeunload", e => {
    if (modificationsEnAttente()) { e.preventDefault(); e.returnValue = ""; }
  });
}

async function demarrer() {
  brancher();
  majModeIA();
  await chargerEtat();
  try {
    await Promise.all([chargerFormulaires(), chargerExemples(), chargerFiches()]);
    await chargerProjets();
  } catch (e) { erreur(e); }
}

demarrer();
