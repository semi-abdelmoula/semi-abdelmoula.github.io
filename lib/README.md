# Dossier lib/ : la bibliothèque three.js, rangée dans le site

À QUOI ÇA SERT
Les maquettes 3D du site (par exemple l'église, page church/) sont dessinées
avec la bibliothèque three.js. Elle est copiée ici, dans le dépôt, au lieu
d'être chargée depuis un serveur extérieur (CDN comme esm.sh).
Ainsi le site ne dépend de personne : si un CDN disparaît dans vingt ans,
les maquettes continuent de fonctionner. Un « Download ZIP » du dépôt est
une sauvegarde complète.

CONTENU
- three.module.min.js : three.js, version 0.160.0 (fichier officiel, non modifié).
- OrbitControls.js : le module qui permet de tourner autour de la maquette
  à la souris ou au doigt (version 0.160.0).
  UNE SEULE LIGNE MODIFIÉE : vers la ligne 12, `from 'three'` a été remplacé
  par `from './three.module.min.js'`, pour qu'il trouve three.js dans ce dossier.
- GLTFLoader.js : le module qui lit les modèles 3D au format glTF / .glb
  (version 0.160.0). LIGNES MODIFIÉES : `from 'three'` → `from './three.module.min.js'`,
  et `from '../utils/BufferGeometryUtils.js'` → `from './BufferGeometryUtils.js'`.
- BufferGeometryUtils.js : outil dont GLTFLoader a besoin (version 0.160.0).
  UNE SEULE LIGNE MODIFIÉE : `from 'three'` → `from './three.module.min.js'`.
- LICENSE-three.txt : la licence de three.js (MIT, libre, y compris pour une
  copie comme celle-ci ; ce fichier doit rester à côté).

COMMENT L'UTILISER DANS UNE PAGE
Depuis une page rangée dans un sous-dossier (ex. church/index.html) :

    <script type="module">
    import * as THREE from '../lib/three.module.min.js';
    import { OrbitControls } from '../lib/OrbitControls.js';
    </script>

Depuis l'accueil (index.html, à la racine), écrire './lib/…' au lieu de '../lib/…'.

POUR CHANGER DE VERSION UN JOUR (à éviter sans raison)
Toutes les pages utilisent la même version : en changer peut casser une
maquette. Si on le fait, remplacer les deux fichiers par ceux de la nouvelle
version (paquet npm « three », dossiers build/ et examples/jsm/controls/),
refaire la modification d'une ligne dans OrbitControls.js, puis vérifier
chaque page en 3D. Attention : à partir de la version 0.171, three.js est
découpé en plusieurs fichiers.

Mis en place le 17/12/2026, avec Claude.
