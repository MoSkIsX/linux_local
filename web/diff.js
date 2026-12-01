/* Différences ligne à ligne (plus longue sous-séquence commune), pour vérifier avant d'appliquer. */
"use strict";

function calculerDiff(ancien, nouveau) {
  const a = ancien.replace(/\r\n/g, "\n").split("\n");
  const b = nouveau.replace(/\r\n/g, "\n").split("\n");
  // Retire le début et la fin communs pour limiter le calcul
  let debut = 0;
  while (debut < a.length && debut < b.length && a[debut] === b[debut]) debut++;
  let finA = a.length - 1, finB = b.length - 1;
  while (finA >= debut && finB >= debut && a[finA] === b[finB]) { finA--; finB--; }
  const ma = a.slice(debut, finA + 1), mb = b.slice(debut, finB + 1);
  const n = ma.length, m = mb.length;
  let milieu = [];
  if (n * m > 4000000) {
    ma.forEach(l => milieu.push(["-", l]));
    mb.forEach(l => milieu.push(["+", l]));
  } else {
    const t = [];
    for (let i = 0; i <= n; i++) t.push(new Uint32Array(m + 1));
    for (let i = n - 1; i >= 0; i--)
      for (let j = m - 1; j >= 0; j--)
        t[i][j] = ma[i] === mb[j] ? t[i + 1][j + 1] + 1 : Math.max(t[i + 1][j], t[i][j + 1]);
    let i = 0, j = 0;
    while (i < n && j < m) {
      if (ma[i] === mb[j]) { milieu.push([" ", ma[i]]); i++; j++; }
      else if (t[i + 1][j] >= t[i][j + 1]) { milieu.push(["-", ma[i]]); i++; }
      else { milieu.push(["+", mb[j]]); j++; }
    }
    while (i < n) milieu.push(["-", ma[i++]]);
    while (j < m) milieu.push(["+", mb[j++]]);
  }
  return a.slice(0, debut).map(l => [" ", l]).concat(milieu, a.slice(finA + 1).map(l => [" ", l]));
}

/* HTML compact : n'affiche que 3 lignes de contexte autour des changements. */
function diffEnHtml(ancien, nouveau) {
  const lignes = calculerDiff(ancien, nouveau);
  const garder = new Array(lignes.length).fill(false);
  lignes.forEach((l, k) => {
    if (l[0] !== " ") for (let d = -3; d <= 3; d++) if (k + d >= 0 && k + d < lignes.length) garder[k + d] = true;
  });
  const html = [];
  let saut = false, numA = 0, numB = 0;
  lignes.forEach((l, k) => {
    if (l[0] !== "+") numA++;
    if (l[0] !== "-") numB++;
    if (!garder[k]) { saut = true; return; }
    if (saut) { html.push('<div class="saut">⋯</div>'); saut = false; }
    const classe = l[0] === "+" ? "ajout" : l[0] === "-" ? "retrait" : "";
    const num = l[0] === "-" ? numA : numB;
    html.push('<div class="' + classe + '">' + String(num).padStart(4) + " " + l[0] + " " + echapperHtml(l[1]) + "</div>");
  });
  if (!lignes.some(l => l[0] !== " ")) return '<div class="saut">Aucune différence.</div>';
  return html.join("");
}
