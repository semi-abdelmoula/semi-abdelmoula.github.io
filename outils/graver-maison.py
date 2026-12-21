"""
graver-maison.py : GRAVE les dessins de la page « Coordinates of a House » dans la page.
Mis en place le 21/12/2026, avec Claude.

À QUOI ÇA SERT
La page 3d/coordinates/index.html contient ses dessins (plan de situation, planche des
trois vues) et le tableau de l'exercice TELS QUELS, écrits dans le fichier : ils restent
lisibles sans JavaScript, à l'impression, et par les archives du web. Ce script les
fabrique (avec le tableau des réponses) à partir de la recette (outils/maison-dessins.js) et des cotes
(3d/coordinates/maison-donnees.js), puis les recopie dans la page, entre les repères
<!-- graver:... --> et <!-- /graver:... -->.

QUAND LE LANCER
Seulement après avoir modifié une cote (maison-donnees.js) ou un dessin
(maison-dessins.js). Sinon, inutile.

COMMENT
    pip install playwright
    python -m playwright install chromium
    python outils/graver-maison.py        (depuis la racine du dépôt)
Puis vérifier la page dans un navigateur et publier (commit) les fichiers modifiés.
"""
import http.server, threading, functools, pathlib, re, sys
from playwright.sync_api import sync_playwright

RACINE = pathlib.Path(__file__).resolve().parent.parent
PAGE = RACINE / '3d' / 'coordinates' / 'index.html'

def serveur():
    class Discret(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *a): pass          # pas de bavardage dans la console
    h = functools.partial(Discret, directory=str(RACINE))
    s = http.server.ThreadingHTTPServer(('127.0.0.1', 0), h)
    threading.Thread(target=s.serve_forever, daemon=True).start()
    return s

def main():
    s = serveur()
    url = f'http://127.0.0.1:{s.server_address[1]}/outils/graver-maison.html'
    with sync_playwright() as p:
        nav = p.chromium.launch()
        pg = nav.new_page()
        erreurs = []
        pg.on('pageerror', lambda e: erreurs.append(str(e)))
        pg.goto(url)
        pg.wait_for_selector('body[data-fini="1"]', timeout=10000)
        if erreurs: sys.exit('Erreur dans la recette : ' + erreurs[0])
        morceaux = {
            'v-situation': pg.eval_on_selector('#v-situation', 'e => e.outerHTML'),
            'v-planche': pg.eval_on_selector('#v-planche', 'e => e.outerHTML'),
            'tableau': pg.eval_on_selector('#tableau tbody', 'e => e.outerHTML'),
            'reponses': pg.eval_on_selector('#tableau-reponses tbody', 'e => e.outerHTML'),
        }
        nav.close()
    s.shutdown()
    texte = PAGE.read_text(encoding='utf-8')
    for nom, html in morceaux.items():
        motif = re.compile(r'(<!-- graver:%s -->).*?(<!-- /graver:%s -->)' % (nom, nom), re.S)
        if not motif.search(texte): sys.exit('Repère introuvable dans la page : graver:' + nom)
        texte = motif.sub(lambda m: m.group(1) + html + m.group(2), texte)
    PAGE.write_text(texte, encoding='utf-8')
    print('Dessins et tableau gravés dans', PAGE.relative_to(RACINE))

if __name__ == '__main__':
    main()
