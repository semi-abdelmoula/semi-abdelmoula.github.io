# Vanishing Point

Central perspective, from geometry to painting.

**Website:** https://semi-abdelmoula.github.io/
**French companion site:** https://semi-abdelmoula.com

## What this is

A small website about central perspective, written by Sémi Abdelmoula,
a retired high school math teacher and amateur painter.

My French site starts from paintings and works its way to the math.
This one goes the other way: it starts from geometry and code (three.js)
and heads back toward painting. It's meant for curious amateurs,
high school students and early college students.

## What's in this repository

- `index.html`: the home page
- `church/`: a 3D model of the Church of Saint-Pierre-et-Saint-Paul
  in Plouër-sur-Rance (Brittany), built with three.js
  (`eglise-donnees.json` holds the coordinates)
- `outils/`: small scripts used to draw some of the images
- `3d/coordinates/`: the article "Coordinates of a House". The drawings and the
  exercise table are written into the page itself, so they show up without
  JavaScript. `maison-donnees.js` holds the house's measurements (the only place
  they're written). If you change them, or a drawing in `outils/maison-dessins.js`,
  run `python outils/graver-maison.py` to redraw them into the page.
- `sitemap.xml`, `robots.txt`: for search engines
- `googlec1742474d8a79c71.html`: Google Search Console verification.
  Please don't delete it.

## License

Text and images: CC BY-NC 4.0. You're welcome to reuse them for
non-commercial purposes, as long as you credit the author and link
back to the site.

## Credits

Drawings and formulas started in GeoGebra. The code was written
with help from Claude (Anthropic) and ChatGPT (OpenAI).
