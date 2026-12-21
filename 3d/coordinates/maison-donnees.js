/* =====================================================================================
   maison-donnees.js : LES DONNÉES DE LA MAISON (page « Coordinates of a House »)
   Mis en place le 21/12/2026, avec Claude.

   À quoi ça sert : c'est la SEULE source des cotes de la maison et des points A à G de
   l'exercice. Deux choses s'en servent :
     1. la page elle-même (3d/coordinates/index.html) : vérification de l'exercice
        et scène 3D ;
     2. l'outil outils/graver-maison.py, qui fabrique les dessins SVG et le tableau
        et les GRAVE dans la page (voir ce fichier pour le mode d'emploi).
   Si vous changez une cote ici, relancez outils/graver-maison.py : sinon les dessins
   gravés dans la page ne correspondront plus.
   Script ordinaire, sans aucune dépendance. Il crée l'objet window.MAISON_VANISH.
   ===================================================================================== */
(function () {
'use strict';

/* ======================= LA MAISON (toutes les cotes, en mètres) =======================
   Repère « humain » : d = droite (+) / gauche (−), a = avant (+) / arrière (−), h = haut.
   O = (0, 0, 0), point du sol où se tient l'observateur.                                  */
const MAISON = {
  gauche: -2,       // le mur de gauche est à 2 m sur la gauche de O
  largeur: 8,       // de gauche à droite
  devant: 10,       // le mur de façade est à 10 m devant O
  profondeur: 6,    // d'avant en arrière
  mur: 3,           // hauteur des murs
  faite: 5,         // hauteur du faîte (le faîte va d'avant en arrière, au milieu de la largeur)
  porte:   { depuisGauche: 3.5, largeur: 1, hauteur: 2.1 },               // dans la façade
  fenetre: { depuisFacade: 2.4, largeur: 1.2, allege: 1, hauteur: 1 }    // dans le mur de droite
};
const M = MAISON;
const dG = M.gauche, dD = M.gauche + M.largeur, dMil = M.gauche + M.largeur / 2;
const aF = M.devant, aA = M.devant + M.profondeur;
const pG = dG + M.porte.depuisGauche, pD = pG + M.porte.largeur;
const fF = aF + M.fenetre.depuisFacade, fA = fF + M.fenetre.largeur;
const fB = M.fenetre.allege, fH = M.fenetre.allege + M.fenetre.hauteur;

/* Points de l'exercice : [nom, d, a, h, indice] — A est l'exemple déjà rempli. */
const POINTS = [
  ['A', dG, aF, 0, null],
  ['B', dD, aA, 0, 'Top view: it is the back right corner. It sits on the ground.'],
  ['C', dD, aF, M.mur, 'Front view for left/right and height. Which wall is it on? The front wall is 10 m ahead of R.'],
  ['D', dMil, aF, M.faite, 'The ridge runs along the middle of the width.'],
  ['E', dMil, aA, M.faite, 'Same height as D, but at the back of the house.'],
  ['F', pG, aF, M.porte.hauteur, 'The door is in the front wall. Start from the left wall, then add the 3.5 m.'],
  ['G', dD, fF, fH, 'The window is in the right wall. Side view: add 2.4 m to the 10 m of the front wall.']
];

/* Écrit un nombre sans zéros inutiles : 2.40 → "2.4" */
function fmt(v) { return (Math.round(v * 100) / 100).toString(); }

window.MAISON_VANISH = { M, POINTS, dG, dD, dMil, aF, aA, pG, pD, fF, fA, fB, fH, fmt, dernieres:null };
})();
