/* Petit convertisseur Markdown -> HTML (sous-ensemble utile aux fiches et réponses de l'IA). */
"use strict";

function echapperHtml(t) {
  return String(t).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;");
}

function markdownEnLigne(t) {
  // t est déjà échappé
  const codes = [];
  t = t.replace(/`([^`]+)`/g, (_, c) => { codes.push(c); return "\u0000" + (codes.length - 1) + "\u0000"; });
  t = t.replace(/\*\*([^*]+)\*\*/g, "<b>$1</b>");
  t = t.replace(/(^|[^*\w])\*([^*\s][^*]*)\*/g, "$1<i>$2</i>");
  t = t.replace(/\[([^\]]+)\]\(([^)\s]+)\)/g, (m, txt, url) => {
    if (/^(https?:|\/|#|fiche:)/.test(url)) {
      if (url.startsWith("fiche:")) return '<a href="#" data-fiche="' + url.slice(6) + '">' + txt + "</a>";
      return '<a href="' + url + '" target="_blank">' + txt + "</a>";
    }
    return m;
  });
  return t.replace(/\u0000(\d+)\u0000/g, (_, i) => "<code>" + codes[+i] + "</code>");
}

function markdownEnHtml(source) {
  const lignes = String(source).replace(/\r\n/g, "\n").split("\n");
  const sortie = [];
  let i = 0;
  let paragraphe = [];
  const viderParagraphe = () => {
    if (paragraphe.length) {
      sortie.push("<p>" + markdownEnLigne(echapperHtml(paragraphe.join(" "))) + "</p>");
      paragraphe = [];
    }
  };
  while (i < lignes.length) {
    const ligne = lignes[i];
    const bloc = ligne.match(/^\s*```\s*([\w+-]*)/);
    if (bloc) {
      viderParagraphe();
      const langue = bloc[1] || "";
      const code = [];
      i++;
      while (i < lignes.length && !/^\s*```\s*$/.test(lignes[i])) { code.push(lignes[i]); i++; }
      i++; // ligne de fermeture
      sortie.push('<pre data-langue="' + echapperHtml(langue) + '"><code>' + echapperHtml(code.join("\n")) + "</code></pre>");
      continue;
    }
    const titre = ligne.match(/^(#{1,4})\s+(.*)$/);
    if (titre) {
      viderParagraphe();
      const n = titre[1].length;
      sortie.push("<h" + n + ">" + markdownEnLigne(echapperHtml(titre[2])) + "</h" + n + ">");
      i++;
      continue;
    }
    if (/^\s*(---|\*\*\*)\s*$/.test(ligne)) { viderParagraphe(); sortie.push("<hr>"); i++; continue; }
    if (/^\s*\|.*\|\s*$/.test(ligne)) {
      viderParagraphe();
      const rangees = [];
      while (i < lignes.length && /^\s*\|.*\|\s*$/.test(lignes[i])) { rangees.push(lignes[i].trim()); i++; }
      let html = "<table>";
      rangees.forEach((r, k) => {
        if (/^\|[\s:|-]+\|$/.test(r)) return;
        const cellules = r.slice(1, -1).split("|").map(c => markdownEnLigne(echapperHtml(c.trim())));
        const balise = k === 0 ? "th" : "td";
        html += "<tr>" + cellules.map(c => "<" + balise + ">" + c + "</" + balise + ">").join("") + "</tr>";
      });
      sortie.push(html + "</table>");
      continue;
    }
    if (/^\s*>/.test(ligne)) {
      viderParagraphe();
      const citation = [];
      while (i < lignes.length && /^\s*>/.test(lignes[i])) { citation.push(lignes[i].replace(/^\s*>\s?/, "")); i++; }
      sortie.push("<blockquote>" + markdownEnHtml(citation.join("\n")) + "</blockquote>");
      continue;
    }
    const puce = ligne.match(/^\s*([-*]|\d+[.)])\s+(.*)$/);
    if (puce) {
      viderParagraphe();
      const ordonnee = /\d/.test(puce[1]);
      const elements = [];
      while (i < lignes.length) {
        const m = lignes[i].match(/^\s*([-*]|\d+[.)])\s+(.*)$/);
        if (m) { elements.push(m[2]); i++; }
        else if (/^\s{2,}\S/.test(lignes[i]) && elements.length) { elements[elements.length - 1] += " " + lignes[i].trim(); i++; }
        else break;
      }
      const b = ordonnee ? "ol" : "ul";
      sortie.push("<" + b + ">" + elements.map(e => "<li>" + markdownEnLigne(echapperHtml(e)) + "</li>").join("") + "</" + b + ">");
      continue;
    }
    if (/^\s*$/.test(ligne)) { viderParagraphe(); i++; continue; }
    paragraphe.push(ligne.trim());
    i++;
  }
  viderParagraphe();
  return sortie.join("\n");
}
