"""
avenue.py : génère le bandeau « avenue de palmiers » du site Vanishing Point,
en perspective centrale CALCULÉE (un seul point de fuite).

Repère : X vers la droite (m), Z = profondeur devant l'œil (m), Y vers le haut (m).
Œil à la hauteur H_OEIL au-dessus du sol, regard horizontal.
Projection : x_écran = VX + F·X/Z ; y_écran = VY + F·(H_OEIL − Y)/Z.
Le point de fuite est donc (VX, VY), sur l'horizon y = VY.
Soleil unique, derrière l'œil et à gauche : l'ombre d'un point de hauteur Y
tombe au sol décalée de (SX·Y, SZ·Y).
Usage : python3 avenue.py  -> écrit avenue.svg
"""
import random, math
random.seed(11)
W, H = 1200, 500
VX, VY = 600, 235          # point de fuite
F = 600                     # distance focale (px)
H_OEIL = 5.0                # hauteur de l'œil (m) : vue d'un premier étage
SX, SZ = 0.30, 0.85         # direction des ombres au sol (par mètre de hauteur)
ROUTE, TROTTOIR = 6.0, 10.5 # demi-largeur de la route, bord extérieur du trottoir
FACADE = 11.5               # alignement des façades
ZMIN, ZMAX = 2.0, 2000.0
CIEL_HAUT, CIEL_BAS = (88, 150, 205), (214, 231, 240)
BRUME = (214, 226, 232)

def P(X, Y, Z):
    return (VX + F * X / Z, VY + F * (H_OEIL - Y) / Z)
def hexa(c): return '#%02x%02x%02x' % tuple(max(0, min(255, round(v))) for v in c)
def rgb(h): h = h.lstrip('#'); return tuple(int(h[i:i+2], 16) for i in (0, 2, 4))
def brume(c, Z, force=1.0):
    """perspective atmosphérique : la couleur se fond dans la brume avec la distance"""
    t = force * (1 - math.exp(-Z / 260.0))
    c = rgb(c) if isinstance(c, str) else c
    return hexa(tuple(c[i] * (1 - t) + BRUME[i] * t for i in range(3)))
def ombre_de(c, k=0.62):
    c = rgb(c); return hexa(tuple(v * k for v in c))
def poly(pts, fill, extra=''):
    return '<polygon points="%s" fill="%s"%s/>' % (' '.join('%.0f,%.0f' % p for p in pts), fill, extra)
def sol(pts, fill, extra=''):     # polygone posé au sol : [(X, Z), ...]
    return poly([P(x, 0, z) for x, z in pts], fill, extra)

out = []
# ---------- ciel ----------
out.append('<defs><linearGradient id="ciel" x1="0" y1="0" x2="0" y2="1">'
           '<stop offset="0" stop-color="%s"/><stop offset="1" stop-color="%s"/></linearGradient></defs>'
           % (hexa(CIEL_HAUT), hexa(CIEL_BAS)))
out.append('<rect x="0" y="0" width="%d" height="%d" fill="url(#ciel)"/>' % (W, VY + 1))
for cx, cy, s in [(190, 70, 1.0), (960, 50, 1.25), (1090, 150, 0.7), (400, 175, 0.55)]:
    for dx, dy, rx, ry in [(0, 0, 70, 16), (-45, 6, 42, 12), (48, 5, 50, 13), (10, -10, 40, 14)]:
        out.append('<ellipse cx="%.0f" cy="%.0f" rx="%.0f" ry="%.0f" fill="#f7f1e3" opacity=".88"/>'
                   % (cx + dx * s, cy + dy * s, rx * s, ry * s))
# ---------- sol : pelouses, trottoirs, route ----------
out.append('<rect x="0" y="%d" width="%d" height="%d" fill="%s"/>' % (VY, W, H - VY, brume('#9aa86a', 120)))
for sgn in (-1, 1):   # bandes de pelouse dégradées par la brume
    for z1, z2 in [(ZMIN, 30), (30, 90), (90, 250)]:
        out.append(sol([(sgn*TROTTOIR, z1), (sgn*60, z1), (sgn*60, z2), (sgn*TROTTOIR, z2)], brume('#8f9e5c', (z1+z2)/2)))
    out.append(sol([(sgn*ROUTE, ZMIN), (sgn*TROTTOIR, ZMIN), (sgn*TROTTOIR, ZMAX), (sgn*ROUTE, ZMAX)], '#e8d6ad'))
    for z in range(3, 120, 3):   # joints des dalles du trottoir
        if z < 120:
            out.append('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="%s" stroke-width="%.2f"/>'
                       % (*P(sgn*ROUTE, 0, z), *P(sgn*TROTTOIR, 0, z), brume('#cdb98f', z), max(0.3, 30 / z)))
out.append(sol([(-ROUTE, ZMIN), (ROUTE, ZMIN), (ROUTE, ZMAX), (-ROUTE, ZMAX)], '#8e8798'))
for sgn in (-1, 1):   # bordures
    out.append(sol([(sgn*ROUTE, ZMIN), (sgn*(ROUTE+0.25), ZMIN), (sgn*(ROUTE+0.25), ZMAX), (sgn*ROUTE, ZMAX)], '#f4ead2'))
for z in range(4, 600, 10):   # pointillés : 3 m de trait, 7 m d'espace
    out.append(sol([(-0.12, z), (0.12, z), (0.12, z + 3), (-0.12, z + 3)], brume('#f6efdc', z, 0.6)))

# ---------- maisons (boîtes) et palmiers ----------
PAL_MAISONS = ['#d9663f', '#e3a857', '#c9874a', '#d98e73', '#b5653a', '#e8c27a', '#c45a5a', '#efd9b0', '#d7a5a0']
objets = []
for sgn in (-1, 1):
    z = 15.0 if sgn < 0 else 21.0
    while z < 380:
        L = random.uniform(9, 15); haut = random.uniform(5.5, 9.5); prof = random.uniform(8, 12)
        objets.append(('maison', sgn, z, z + L, haut, prof, random.choice(PAL_MAISONS)))
        z += L + random.uniform(1.5, 4.5)
for sgn, z0 in [(-1, 21.0), (1, 26.5)]:          # rangées décalées de 5,5 m
    z = z0
    while z < 420:
        objets.append(('palmier', sgn, z, random.uniform(8.5, 11.0), random.uniform(-0.7, 0.7), random.randint(0, 10**6)))
        z += 11.0

def ombres():
    o = []
    for ob in objets:
        if ob[0] == 'maison' and ob[1] < 0:       # ombre des maisons de gauche sur leur trottoir
            _, sgn, z1, z2, haut, prof, c = ob
            x0 = -FACADE
            o.append(sol([(x0, z1), (x0 + SX*haut, z1 + SZ*haut), (x0 + SX*haut, z2 + SZ*haut), (x0, z2)], brume('#000000', z1, 0.0), ' opacity=".18"'))
        if ob[0] == 'palmier':
            _, sgn, z, ht, pen, s = ob
            x = sgn * 7.6
            o.append(sol([(x - .25, z), (x + .25, z), (x + .25 + SX*ht, z + SZ*ht), (x - .25 + SX*ht, z + SZ*ht)], '#000', ' opacity=".16"'))
            cx, cz = x + pen + SX*ht, z + SZ*ht
            rr = random.Random(s)
            o.append(sol([(cx + (2.2+1.4*rr.random())*math.cos(a), cz + (1.6+1.2*rr.random())*math.sin(a)) for a in [i*math.pi/10 for i in range(20)]], '#000', ' opacity=".10"'))
    return o
out += ombres()

def maison(sgn, z1, z2, haut, prof, c):
    s = []
    xa, xb = sgn*FACADE, sgn*(FACADE + prof)
    zm = (z1 + z2) / 2
    lum = 1.0 if sgn > 0 else 0.68          # soleil à gauche : façades de droite au soleil
    cf = hexa(tuple(v*lum for v in rgb(c)))
    # face tournée vers nous (plan Z = z1) : éclairée (soleil derrière l'œil)
    s.append(poly([P(xa, 0, z1), P(xb, 0, z1), P(xb, haut, z1), P(xa, haut, z1)], brume(hexa(tuple(v*0.9 for v in rgb(c))), z1)))
    if z1 < 120:
        nbf = max(1, int(prof / 3.4))
        for k in range(nbf):
            xa_ = xa + sgn*(0.9 + k*prof/nbf); xb_ = xa_ + sgn*(prof/nbf - 1.8)
            for y0 in ([1.2, 4.0] if haut > 7 else [1.4]):
                if y0 + 1.7 < haut - .6:
                    s.append(poly([P(xa_, y0, z1), P(xb_, y0, z1), P(xb_, y0+1.7, z1), P(xa_, y0+1.7, z1)], brume('#3e5c76', z1)))
    # façade sur l'avenue (plan X = xa)
    s.append(poly([P(xa, 0, z1), P(xa, 0, z2), P(xa, haut, z2), P(xa, haut, z1)], brume(cf, zm)))
    # acrotère clair
    s.append(poly([P(xa, haut-.35, z1), P(xa, haut-.35, z2), P(xa, haut, z2), P(xa, haut, z1)], brume('#f1e4c8', zm, .8)))
    # fenêtres et porte (quadrilatères sur la façade fuyante)
    if z1 < 260:
        fen = brume('#3e5c76' if sgn > 0 else '#33475a', zm)
        nb = max(1, int((z2 - z1 - 1.5) / 3.2))
        pas = (z2 - z1) / nb
        etages = [1.2, 4.0] if haut > 7 else [1.4]
        for k in range(nb):
            za, zb = z1 + k*pas + 0.9, z1 + k*pas + pas - 0.9
            for y0 in etages:
                if y0 + 1.7 < haut - .6:
                    s.append(poly([P(xa, y0, za), P(xa, y0, zb), P(xa, y0+1.7, zb), P(xa, y0+1.7, za)], fen))
    return s

def palmier(sgn, z, ht, pen, graine):
    r = random.Random(graine); s = []
    x = sgn * 7.6
    # tronc : légèrement courbe et incliné, plus fin en haut
    n = 10; gauche = []; droite = []
    for i in range(n + 1):
        t = i / n; y = ht * t
        dx = pen * t**1.6
        lg = 0.28 - 0.1*t
        gauche.append(P(x + dx - lg, y, z)); droite.append(P(x + dx + lg, y, z))
    tronc = brume('#8a6a45', z)
    s.append(poly(gauche + droite[::-1], tronc))
    for i in range(1, int(ht*1.4)) if z < 120 else []:            # anneaux du tronc
        y = i / 1.4; t = y / ht; dx = pen * t**1.6; lg = 0.28 - 0.1*t
        a, b = P(x+dx-lg, y, z), P(x+dx+lg, y, z)
        s.append('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="%s" stroke-width="%.2f"/>' % (*a, *b, brume('#6f5236', z), max(.3, 8/z)))
    # couronne : palmes de longueurs, angles et verts différents (vue de face, à la profondeur z)
    cx, cy = x + pen, ht
    verts = ['#5f7d3a', '#7a9440', '#4c6b35', '#8ea24a', '#6b8a3c', '#9bb05a', '#46632f']
    nb = r.randint(15, 19) if z < 180 else 11
    palmes = []
    for i in range(nb):
        ang = -160 + 320 * i / (nb - 1) + r.uniform(-10, 10)          # 0° = vers le haut
        L = r.uniform(3.4, 4.8)
        chute = r.uniform(0.6, 1.8)
        palmes.append((abs(ang), ang, L, chute, r.choice(verts)))
    for _, ang, L, chute, vc in sorted(palmes, reverse=True):     # palmes du fond d'abord
        a = math.radians(ang)
        dxu, dyu = math.sin(a), math.cos(a)
        def C(t):   # axe de la palme : part du cœur, monte un peu puis retombe
            return (cx + L*t*dxu, cy + L*t*dyu + 1.0*t - (chute + 1.9)*t*t)
        gauche, droite = [], []
        N = 22 if z < 70 else (12 if z < 180 else 6)
        for k in range(N + 1):
            t = k / N
            px_, py_ = C(t); qx, qy = C(min(1, t + 0.02))
            tx, ty = qx - px_, qy - py_; nrm = math.hypot(tx, ty) or 1
            nx, ny = -ty / nrm, tx / nrm
            w = 0.42 * math.sin(math.pi * min(t, 0.98)) ** 0.7 * (1.0 if k % 2 else 0.45)
            gauche.append(P(px_ + w*nx, py_ + w*ny, z)); droite.append(P(px_ - w*nx, py_ - w*ny, z))
        s.append(poly(gauche + droite[::-1], brume(vc, z)))
        if z < 160:
            pts = ' '.join('%.1f,%.1f' % P(*C(k/8), z) for k in range(9))
            s.append('<polyline points="%s" stroke="%s" stroke-width="%.2f" fill="none"/>' % (pts, brume('#3f5a2c', z), max(.3, 7/z)))
    # quelques palmes sèches pendantes
    for i in range(r.randint(0, 2)):
        a = math.radians(r.choice([-1, 1]) * r.uniform(150, 170))
        pe = P(cx + 2.2*math.sin(a), cy - 2.6, z)
        s.append('<path d="M%.1f,%.1f L%.1f,%.1f" stroke="%s" stroke-width="%.1f"/>' % (*P(cx, cy-.2, z), *pe, brume('#a4834f', z), max(.5, 14/z)))
    return s

# maisons d'abord (du fond vers l'avant), puis palmiers (du fond vers l'avant)
for ob in sorted([o for o in objets if o[0] == 'maison'], key=lambda o: -o[2]):
    out += maison(*ob[1:])
for ob in sorted([o for o in objets if o[0] == 'palmier'], key=lambda o: -o[2]):
    out += palmier(*ob[1:])
pass
out.append('<circle cx="%d" cy="%d" r="3.5" fill="#2b2a33" opacity=".55"/>' % (VX, VY))
svg = '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %d %d" role="img" aria-label="An avenue lined with palm trees, drawn in exact central perspective: every receding line meets at one vanishing point on the horizon.">\n%s\n</svg>' % (W, H, '\n'.join(out))
open('avenue.svg', 'w').write(svg)
print(len(svg))
