/* =====================================================================================
   maison-dessins.js : LA RECETTE DES DESSINS DE LA PAGE « Coordinates of a House »
   Mis en place le 21/12/2026, avec Claude.

   À quoi ça sert : ce fichier n'est PAS chargé par la page. Il sert seulement à l'outil
   outils/graver-maison.py, qui l'exécute une fois dans un navigateur, récupère :
     - le plan de situation (SVG #v-situation),
     - la planche des trois vues alignées (SVG #v-planche),
     - les lignes du tableau de l'exercice (tbody de #tableau),
     - le tableau des réponses, dans le volet « Show the answers » (tbody de #tableau-reponses),
   et les GRAVE (les copie tels quels) dans 3d/coordinates/index.html.
   Ainsi la page contient les dessins eux-mêmes, lisibles sans JavaScript, à l'impression
   et par les archives du web.
   Les cotes viennent de 3d/coordinates/maison-donnees.js (window.MAISON_VANISH).
   Pour modifier un dessin : modifier ce fichier, puis relancer outils/graver-maison.py.
   ===================================================================================== */
function dessinerMaison() {
'use strict';
const { M, POINTS, dG, dD, dMil, aF, aA, pG, pD, fF, fA, fB, fH, fmt } = window.MAISON_VANISH;
/* ============================== LES TROIS VUES (SVG) ============================== */
const NS = 'http://www.w3.org/2000/svg';
const ENCRE = '#2b2a33', COTE = '#3e5c76', GRIS = '#6b6257';
/* Charte des couleurs (celles de three.js) : gauche/droite = rouge (x), haut/bas = vert (y),
   arrière/avant = bleu (z). Les points (A à G, R) sont à l'encre foncée. */
const CX = '#c0392b', CY = '#2e8540', CZ = '#2f63b8', PT = '#3b2a40';
const ROUGE = PT;   // (ancien nom, gardé : couleur des points)
function el(svg, tag, attrs, texte) {
  const e = document.createElementNS(NS, tag);
  for (const k in attrs) e.setAttribute(k, attrs[k]);
  if (texte !== undefined) e.textContent = texte;
  svg.appendChild(e); return e;
}

/* Crée une vue : u = coordonnée horizontale (m), v = coordonnée verticale (m, vers le haut). */
function vue(id, uMin, uMax, vMin, vMax, echelle) {
  const svg = document.getElementById(id);
  const W = (uMax - uMin) * echelle, H = (vMax - vMin) * echelle;
  svg.setAttribute('viewBox', `0 0 ${W} ${H}`);
  svg.setAttribute('font-family', 'Georgia, serif');
  const X = u => (u - uMin) * echelle, Y = v => (vMax - v) * echelle;
  const V = {
    svg, X, Y, echelle,
    ligne(u1, v1, u2, v2, a = {}) { return el(svg, 'line', { x1:X(u1), y1:Y(v1), x2:X(u2), y2:Y(v2), stroke:ENCRE, 'stroke-width':1.6, ...a }); },
    poly(pts, a = {}) { return el(svg, 'polygon', { points: pts.map(([u,v]) => `${X(u)},${Y(v)}`).join(' '), stroke:ENCRE, 'stroke-width':1.8, ...a }); },
    rect(u1, v1, u2, v2, a = {}) { return V.poly([[u1,v1],[u2,v1],[u2,v2],[u1,v2]], a); },
    texte(u, v, t, a = {}) { return el(svg, 'text', { x:X(u), y:Y(v), 'font-size':13, fill:ENCRE, 'text-anchor':'middle', 'dominant-baseline':'middle', ...a }, t); },
    point(u, v, nom, du = 0.35, dv = 0.35) {
      el(svg, 'circle', { cx:X(u), cy:Y(v), r:4.5, fill:PT });
      V.texte(u + du * 1.25, v + dv * 1.25, nom, { 'font-size':25, 'font-weight':'bold', fill:PT });
    },
    /* Cote : ligne avec flèches entre (u1,v1) et (u2,v2), décalée de « dec » (m) perpendiculairement,
       avec lignes d'attache vers les points cotés. */
    cote(u1, v1, u2, v2, dec, valeur, ecart = 0.8, couleur = COTE) {
      const du = u2 - u1, dv = v2 - v1, L = Math.hypot(du, dv);
      const nu = -dv / L * dec, nv = du / L * dec;
      const a1 = [u1 + nu, v1 + nv], a2 = [u2 + nu, v2 + nv];
      const attache = { stroke:couleur, 'stroke-width':0.8, 'stroke-dasharray':'2 2', 'stroke-opacity':0.7 };
      V.ligne(u1, v1, a1[0] + nu * 0.15, a1[1] + nv * 0.15, attache);
      V.ligne(u2, v2, a2[0] + nu * 0.15, a2[1] + nv * 0.15, attache);
      const mk = 'url(#f-' + id + '-' + couleur.slice(1) + ')';
      V.ligne(a1[0], a1[1], a2[0], a2[1], { stroke:couleur, 'stroke-width':1.3, 'marker-start':mk, 'marker-end':mk });
      const mu = (a1[0] + a2[0]) / 2 + nu * ecart / Math.abs(dec), mv = (a1[1] + a2[1]) / 2 + nv * ecart / Math.abs(dec);
      V.texte(mu, mv, fmt(valeur), { fill:couleur, 'font-size':27, 'font-weight':'bold' });
    },
    fleche(u, v, du, dv, nom) {   // petite flèche d'orientation, à la couleur de son sens
      const c = { right:CX, left:CX, up:CY, ahead:CZ }[nom] || GRIS;
      V.ligne(u, v, u + du, v + dv, { stroke:c, 'stroke-width':2, 'marker-end':'url(#o-' + id + '-' + c.slice(1) + ')' });
      V.texte(u + du * 1.25 + (dv ? 0 : 0.25), v + dv * 1.3 + (du ? 0.35 : 0), nom, { 'font-size':23, fill:c, 'font-style':'italic' });
    }
  };
  const defs = el(svg, 'defs', {});
  for (const c of [COTE, GRIS, CX, CY, CZ]) {     // pointes de flèches, une série par couleur
    const m1 = el(defs, 'marker', { id:'f-' + id + '-' + c.slice(1), viewBox:'0 0 10 10', refX:5, refY:5, markerWidth:7, markerHeight:7, orient:'auto-start-reverse' });
    el(m1, 'path', { d:'M 0 1 L 9 5 L 0 9 z', fill:c });
    const m2 = el(defs, 'marker', { id:'o-' + id + '-' + c.slice(1), viewBox:'0 0 10 10', refX:8, refY:5, markerWidth:7, markerHeight:7, orient:'auto' });
    el(m2, 'path', { d:'M 0 1 L 9 5 L 0 9 z', fill:c });
  }
  return V;
}
const MUR = { fill:'#efe2c8' }, TOIT = { fill:'#b9674a' }, PORTE = { fill:'#6d4a2f' }, VITRE = { fill:'#cfe3ee' };

/* ------------------------------------------------------------------------------
   PLAN DE SITUATION (vue de dessus, à part) : montre clairement O, l'observateur,
   et la place de la maison (10 m devant O, mur de gauche à 2 m sur sa gauche).
   Coordonnées de dessin : (droite, avant).
   ------------------------------------------------------------------------------ */
{
  const V = vue('v-situation', -5.2, 8.6, -2.6, 19.4, 30);
  V.texte(1.7, 18.6, 'SITE PLAN', { 'font-size':22, 'letter-spacing':'1.5', fill:'#5a4a38' });
  V.rect(dG, aF, dD, aA, TOIT);
  V.ligne(dMil, aF, dMil, aA, { 'stroke-width':2.2 });
  V.ligne(pG, aF, pD, aF, { stroke:'#6d4a2f', 'stroke-width':6 });
  V.ligne(dD, fF, dD, fA, { stroke:'#5b8db0', 'stroke-width':6 });
  V.texte(dMil, (aF + aA) / 2, 'house', { 'font-size':22, fill:'#fffdf8', 'font-style':'italic' });
  // lignes de repère depuis O
  V.ligne(0, 0, 0, aF, { stroke:'#6b6257', 'stroke-width':1.2, 'stroke-dasharray':'6 4' });
  V.ligne(dG, aF, dG, aF - 1.6, { stroke:COTE, 'stroke-width':0.8, 'stroke-dasharray':'2 2' });
  V.cote(0, 0, 0, aF, -1.2, M.devant, undefined, CZ);
  V.cote(dG, aF - 1.3, 0, aF - 1.3, 0.0001, -dG, 0.6, CX);
  // les deux sens à partir de O
  V.ligne(0, 0, 2.6, 0, { stroke:CX, 'stroke-width':2.2, 'marker-end':'url(#o-v-situation-' + CX.slice(1) + ')' });
  V.texte(3.9, 0, 'right', { 'font-size':22, fill:CX, 'font-style':'italic' });
  V.ligne(0, 0, 0, 2.6, { stroke:CZ, 'stroke-width':2.2, 'marker-end':'url(#o-v-situation-' + CZ.slice(1) + ')' });
  V.texte(-1.25, 2.4, 'ahead', { 'font-size':22, fill:CZ, 'font-style':'italic' });
  // l'observateur en O, bien visible
  el(V.svg, 'circle', { cx:V.X(0), cy:V.Y(0), r:6, fill:PT });
  V.texte(-1.1, -1.05, 'R', { 'font-size':28, 'font-weight':'bold', 'font-style':'italic', fill:PT });
  V.texte(1.9, -1.15, 'reference point', { 'font-size':20, fill:PT, 'font-style':'italic' });
  V.texte(1.9, -2.0, '(the camera starts right above it)', { 'font-size':17, fill:PT, 'font-style':'italic' });
  V.point(dG, aF, 'A', -0.55, -0.55);
}

/* ------------------------------------------------------------------------------
   PLANCHE ALIGNÉE, convention américaine (« third-angle projection ») :
     - vue de face en bas à gauche ;
     - vue de dessus AU-DESSUS de la vue de face (même largeur : alignée verticalement) ;
     - vue de droite À DROITE de la vue de face (mêmes hauteurs : alignée horizontalement) ;
     - en haut à droite, la droite à 45° qui transfère les profondeurs (avant/arrière)
       de la vue de dessus vers la vue de droite.
   Coordonnées de dessin (en mètres) :
     face   : (droite, haut)
     droite : (SX + avant − aF, haut)           SX = bord gauche de la vue de droite
     dessus : (droite, TY + avant − aF)         TY = bord bas de la vue de dessus
   ------------------------------------------------------------------------------ */
{
  const ECART = 2.6;                         // espace entre les vues (m)
  const SX = dD + ECART + 1.2, TY = M.faite + ECART;
  const cx = a => SX + (a - aF), ty = a => TY + (a - aF);   // avant → abscisse (vue de droite) / ordonnée (vue de dessus)
  const V = vue('v-planche', -5.4, SX + M.profondeur + 3.6, -3.0, TY + M.profondeur + 2.6, 40);
  const RAPPEL = { stroke:'#9aa9b8', 'stroke-width':0.8, 'stroke-dasharray':'4 3' };
  const titre = (u, v, t) => V.texte(u, v, t, { 'font-size':15, 'font-style':'italic', fill:'#5a4a38' });

  /* 1. Lignes de rappel (dessinées d'abord, sous les vues) */
  // face ↔ dessus : les largeurs (droite) montent verticalement
  for (const d of [dG, pG, pD, dMil, dD]) V.ligne(d, d === pG || d === pD ? M.porte.hauteur : (d === dMil ? M.faite : M.mur), d, ty(aF), RAPPEL);
  // face ↔ droite : les hauteurs passent horizontalement
  for (const h of [M.mur, M.faite]) V.ligne(h === M.faite ? dMil : dD, h, cx(aF), h, RAPPEL);
  // dessus → droite à 45° → droite : les profondeurs (avant/arrière)
  for (const a of [aF, fF, fA, aA]) {
    V.ligne(dD, ty(a), cx(a), ty(a), RAPPEL);              // horizontale depuis la vue de dessus
    V.ligne(cx(a), ty(a), cx(a), a === fF || a === fA ? fH : M.faite, RAPPEL);   // verticale vers la vue de droite
  }
  // la droite à 45°
  V.ligne(cx(aF) - 0.8, ty(aF) - 0.8, cx(aA) + 0.8, ty(aA) + 0.8, { stroke:'#6b6257', 'stroke-width':1.1 });
  V.texte(cx(aA) + 1.4, ty(aA) + 1.0, '45°', { 'font-size':23, fill:'#6b6257' });

  /* 2. Vue de face */
  V.ligne(-4.4, 0, SX + M.profondeur + 3, 0, { stroke:'#8a7a62', 'stroke-width':1.2 });   // sol (commun aux deux vues du bas)
  V.rect(dG, 0, dD, M.mur, MUR);
  V.poly([[dG, M.mur], [dMil, M.faite], [dD, M.mur]], TOIT);
  V.rect(pG, 0, pD, M.porte.hauteur, PORTE);
  V.ligne(0, -2.4, 0, M.mur, { stroke:'#3e5c76', 'stroke-width':1.3, 'stroke-dasharray':'10 4 2 4' });   // ligne de référence de R (trait mixte)
  // pas de point R ici : R est 10 m devant la maison ; on trace seulement sa ligne de référence
  V.texte(0.15, -2.6, 'R line', { 'font-size':21, 'font-style':'italic', fill:'#3e5c76', 'text-anchor':'start' });
  V.ligne(dG, 0, dG, -2.4, { stroke:COTE, 'stroke-width':0.8, 'stroke-dasharray':'2 2' });
  V.cote(dG, 0, dD, 0, -0.85, M.largeur, undefined, CX);
  V.cote(dG, -2.1, 0, -2.1, 0.0001, -dG, 0.52, CX);
  V.cote(dG, 0, dG, M.mur, 0.9, M.mur, undefined, CY);
  V.cote(dG, 1.0, pG, 1.0, 0.0001, M.porte.depuisGauche, 0.52, CX);
  V.cote(pG, M.porte.hauteur + 0.12, pD, M.porte.hauteur + 0.12, 0.0001, M.porte.largeur, 0.4, CX);
  V.cote(pD + 0.35, 0, pD + 0.35, M.porte.hauteur, -0.0001, M.porte.hauteur, 0.62, CY);
  titre(dMil, -2.95 + 0.5, '');
  V.fleche(dD - 1.4, -1.75, 1.1, 0, 'right');
  V.fleche(-4.9, 0.7, 0, 1.1, 'up');
  V.point(dG, 0, 'A', -0.4, 0.42);
  V.point(dD, M.mur, 'C', 0.4, -0.38);
  V.point(dMil, M.faite, 'D', -0.45, 0.35);
  V.point(pG, M.porte.hauteur, 'F', -0.4, -0.3);

  /* 3. Vue de droite (à droite de la vue de face) */
  V.rect(cx(aF), 0, cx(aA), M.mur, MUR);
  V.rect(cx(aF), M.mur, cx(aA), M.faite, TOIT);
  V.ligne(cx(aF), M.faite, cx(aA), M.faite, { 'stroke-width':2.2 });
  V.rect(cx(fF), fB, cx(fA), fH, VITRE);
  V.ligne(cx((fF + fA) / 2), fB, cx((fF + fA) / 2), fH, { 'stroke-width':1 });
  V.cote(cx(aF), 0, cx(aA), 0, -0.85, M.profondeur, undefined, CZ);
  V.cote(cx(aA), 0, cx(aA), M.faite, -1.5, M.faite, undefined, CY);
  V.cote(cx(aF), fH + 0.15, cx(fF), fH + 0.15, 0.0001, M.fenetre.depuisFacade, 0.42, CZ);
  V.cote(cx(fF), fH + 0.15, cx(fA), fH + 0.15, 0.0001, M.fenetre.largeur, 0.42, CZ);
  V.cote(cx(fA) + 0.35, fB, cx(fA) + 0.35, fH, -0.0001, M.fenetre.hauteur, 0.62, CY);
  V.cote(cx(fA) + 0.35, 0, cx(fA) + 0.35, fB, -0.0001, M.fenetre.allege, 0.62, CY);
  V.fleche(cx(aA) - 1.0, -1.75, 1.1, 0, 'ahead');
  V.point(cx(aF), M.mur, 'C', -0.4, -0.38);
  V.point(cx(aA), 0, 'B', 0.4, 0.42);
  V.point(cx(aF), M.faite, 'D', -0.4, 0.38);
  V.point(cx(aA), M.faite, 'E', 0.4, 0.38);
  V.point(cx(fF), fH, 'G', -0.4, -0.32);

  /* 4. Vue de dessus (au-dessus de la vue de face) */
  V.rect(dG, ty(aF), dD, ty(aA), TOIT);
  V.ligne(dMil, ty(aF), dMil, ty(aA), { 'stroke-width':2.2 });
  V.ligne(pG, ty(aF), pD, ty(aF), { stroke:'#6d4a2f', 'stroke-width':5 });
  V.ligne(dD, ty(fF), dD, ty(fA), { stroke:'#5b8db0', 'stroke-width':5 });
  V.fleche(-4.4, ty(aF) + 1.6, 0, 1.1, 'ahead');
  V.fleche(dD + 0.5, ty(aA) + 1.2, 1.1, 0, 'right');
  // rappel : O est 10 m en avant de la façade, c'est-à-dire « vers le bas » de cette vue
  V.ligne(dG - 0.9, ty(aF), dG - 0.9, ty(aF) - 1.6, { stroke:CZ, 'stroke-width':1.3, 'marker-end':'url(#f-v-planche-' + CZ.slice(1) + ')' });
  V.texte(dG - 1.05, ty(aF) - 0.55, 'R: 10 m', { 'font-size':23, fill:CZ, 'text-anchor':'end' });
  V.point(dG, ty(aF), 'A', -0.45, 0.52);
  V.point(dD, ty(aA), 'B', 0.4, 0.42);
  V.point(dMil, ty(aA), 'E', 0, 0.48);

  /* 5. Titres des vues */
  titre(dMil, -2.45 + 0.0, '');
  V.texte(dMil + 2.2, -2.75, 'FRONT VIEW', { 'font-size':22, 'letter-spacing':'1.5', fill:'#5a4a38' });
  V.texte(cx(aF) + M.profondeur / 2, -2.75, 'RIGHT SIDE VIEW', { 'font-size':22, 'letter-spacing':'1.5', fill:'#5a4a38' });
  V.texte(dMil, ty(aA) + 2.15, 'TOP VIEW', { 'font-size':22, 'letter-spacing':'1.5', fill:'#5a4a38' });
}

/* ============================== LE TABLEAU DE L'EXERCICE ============================== */
const corpsTab = document.querySelector('#tableau tbody');
let lignes = '';
for (const [nom, d, a, h, indice] of POINTS) {
  const exemple = indice === null;
  lignes += `\n<tr data-nom="${nom}"${exemple ? ' class="exemple"' : ''}><td class="pt">${nom}</td>` +
    [d, a, h].map((v, i) => `<td><input inputmode="decimal" aria-label="${nom} ${['left/right','back/ahead','down/up'][i]}"${exemple ? ` value="${fmt(v)}" readonly` : ''}></td>`).join('') +
    `<td class="etat">${exemple ? '<span class="ok">Example</span>' : '<button class="indice" type="button">Hint</button>'}</td></tr>`;
  if (!exemple) lignes += `\n<tr class="ligne-indice" hidden><td colspan="5">${indice}</td></tr>`;
}
corpsTab.innerHTML = lignes + '\n';

/* ============================== LE VOLET DES RÉPONSES ============================== */
let rep = '';
const lu = v => fmt(v).replace('-', '\u2212');      // vrai signe moins (−), pas le tiret
for (const [nom, d, a, h] of POINTS) rep += `\n<tr><td class="pt">${nom}</td><td>${lu(d)}</td><td>${lu(a)}</td><td>${lu(h)}</td></tr>`;
document.querySelector('#tableau-reponses tbody').innerHTML = rep + '\n';
}
