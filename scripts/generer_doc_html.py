#!/usr/bin/env python3
"""Produit documentation.html : fiches + exemples + recherche, dans UN fichier autonome
qui s'ouvre directement dans le navigateur (file://), sans serveur ni connexion.
Usage : python3 scripts/generer_doc_html.py"""
import json
import os
import sys

RACINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(RACINE, "serveur"))
import recherche  # noqa: E402

fiches = [{"id": f["id"], "titre": f["titre"], "texte": f["texte"]} for f in recherche.lister_fiches()]
exemples = []
for e in recherche.lister_exemples():
    fichiers = recherche.fichiers_exemple(e["id"])
    md = "# " + e["titre"] + "\n\n" + e.get("description", "") + "\n\n"
    if "ENONCE.md" in fichiers:
        md += fichiers.pop("ENONCE.md") + "\n\n"
    for chemin, contenu in fichiers.items():
        md += "### " + chemin + "\n\n```" + ("java" if chemin.endswith(".java") else "") + "\n" + contenu + "\n```\n\n"
    exemples.append({"id": e["id"], "titre": "Exemple : " + e["titre"], "texte": md})
with open(os.path.join(RACINE, "web", "markdown.js"), encoding="utf-8") as f:
    markdown_js = f.read()
donnees = json.dumps(fiches + exemples, ensure_ascii=False).replace("</", "<\\/")
page = """<!doctype html>
<html lang="fr"><head><meta charset="utf-8"><title>Documentation Java hors ligne</title>
<style>
body{margin:0;font:15px/1.45 "DejaVu Sans",Arial,sans-serif;display:flex;height:100vh;color:#1d2330}
nav{width:300px;overflow:auto;border-right:1px solid #ccc;padding:8px;background:#f4f5f7}
main{flex:1;overflow:auto;padding:10px 24px}
nav input{width:100%;box-sizing:border-box;padding:5px;margin-bottom:6px}
nav a{display:block;padding:3px 4px;color:#1d5fd1;text-decoration:none;cursor:pointer}
nav a:hover{background:#e6eefc} nav h4{margin:10px 0 2px;color:#666}
pre{background:#fbfbfc;border:1px solid #ddd;padding:8px;overflow:auto;font:13px/1.35 "DejaVu Sans Mono",monospace}
code{font-family:"DejaVu Sans Mono",monospace;font-size:13px;background:#f3f3f3}
pre code{background:none} table{border-collapse:collapse} td,th{border:1px solid #ccc;padding:2px 6px}
blockquote{border-left:3px solid #c80;margin:6px 0;padding:2px 8px;background:#fff4e0}
</style></head><body>
<nav><input id="q" placeholder="Rechercher…" autofocus><div id="liste"></div></nav>
<main id="contenu"><h1>Documentation Java hors ligne</h1><p>Choisissez une fiche ou un exemple à gauche, ou tapez un mot.</p></main>
<script>""" + markdown_js + """
const DOCS = """ + donnees + """;
const norm = t => t.toLowerCase().normalize("NFD").replace(/[\\u0300-\\u036f]/g, "");
function liste(q) {
  const z = document.getElementById("liste"); z.innerHTML = "";
  const mots = norm(q).split(/\\W+/).filter(m => m.length > 1);
  let docs = DOCS.map(d => ({d, s: mots.reduce((s, m) => s + (norm(d.titre).includes(m) ? 20 : 0)
      + Math.min(10, norm(d.texte).split(m).length - 1), 0)}));
  if (mots.length) docs = docs.filter(x => x.s > 0).sort((a, b) => b.s - a.s);
  let groupe = "";
  docs.forEach(({d}) => {
    const g = mots.length ? "Résultats" : (d.titre.startsWith("Exemple") ? "Exemples" : "Fiches");
    if (g !== groupe) { const h = document.createElement("h4"); h.textContent = g; z.appendChild(h); groupe = g; }
    const a = document.createElement("a"); a.textContent = d.titre;
    a.onclick = () => { document.getElementById("contenu").innerHTML = markdownEnHtml(d.texte);
      document.querySelectorAll("#contenu a[data-fiche]").forEach(l => l.onclick = e => { e.preventDefault();
        const f = DOCS.find(x => x.id === l.dataset.fiche); if (f) { document.getElementById("contenu").innerHTML = markdownEnHtml(f.texte); } });
      document.getElementById("contenu").scrollTop = 0; };
    z.appendChild(a);
  });
}
document.getElementById("q").addEventListener("input", e => liste(e.target.value));
liste("");
</script></body></html>
"""
with open(os.path.join(RACINE, "documentation.html"), "w", encoding="utf-8") as f:
    f.write(page)
print("documentation.html : %d fiches, %d exemples, %d Ko" % (len(fiches), len(exemples), len(page) // 1024))
