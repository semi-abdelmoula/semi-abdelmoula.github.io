# figures-threejs-coordinates.py : fabrique les deux figures SVG de l article 1.2 (3d/threejs-coordinates/).
# Usage : python outils/figures-threejs-coordinates.py  -> écrit /tmp/fig1.svg et /tmp/fig2.svg, à recopier dans la page.
# Perspective cavalière : droite, devant (fuyant, coefficient 0,5 en x et 0,36 en y), haut.
# Génère les deux figures SVG de l'article 1.2 (repères ; exemple 1 en marchant)
RED,GREEN,BLUE,INK,GREY='#c0392b','#2e8540','#2f63b8','#2b2a33','#9a8f80'
def proj(o,s,v):  # perspective cavalière : droite, devant (fuyant), haut
    x,y,z=v; return (o[0]+s*(x+0.5*y), o[1]-s*(z+0.36*y))
def marker(id_,c):
    return f'<marker id="{id_}" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0 1 L9 5 L0 9z" fill="{c}"/></marker>'
def arrow(a,b,c,mid,w=3,dash=''):
    d=f' stroke-dasharray="{dash}"' if dash else ''
    return f'<line x1="{a[0]:.1f}" y1="{a[1]:.1f}" x2="{b[0]:.1f}" y2="{b[1]:.1f}" stroke="{c}" stroke-width="{w}"{d} marker-end="url(#{mid})"/>'
def txt(p,t,c=INK,size=20,bold=False,anchor='middle',italic=False):
    st=(' font-weight="bold"' if bold else '')+(' font-style="italic"' if italic else '')
    return f'<text x="{p[0]:.1f}" y="{p[1]:.1f}" fill="{c}" font-size="{size}"{st} text-anchor="{anchor}" dominant-baseline="middle">{t}</text>'
def grid(o,s,x0,x1,y0,y1):
    out=[]
    for x in range(x0,x1+1):
        a,b=proj(o,s,(x,y0,0)),proj(o,s,(x,y1,0)); out.append(f'<line x1="{a[0]:.1f}" y1="{a[1]:.1f}" x2="{b[0]:.1f}" y2="{b[1]:.1f}" stroke="#e2d8c6" stroke-width="1"/>')
    for y in range(y0,y1+1):
        a,b=proj(o,s,(x0,y,0)),proj(o,s,(x1,y,0)); out.append(f'<line x1="{a[0]:.1f}" y1="{a[1]:.1f}" x2="{b[0]:.1f}" y2="{b[1]:.1f}" stroke="#e2d8c6" stroke-width="1"/>')
    return out
def defs(prefix):
    return '<defs>'+''.join(marker(f'{prefix}{n}',c) for n,c in [('r',RED),('g',GREEN),('b',BLUE),('k',INK)])+'</defs>'

# Figure 1 : les deux repères
def fig1():
    W,H=760,330; s=95
    out=[f'<svg id="fig-reperes" viewBox="0 0 {W} {H}" role="img" aria-label="Two coordinate systems with the same origin R. Ours: arrow i to the right, j ahead, k up. three.js: arrow I to the right, J up, K back toward the viewer.">',defs('f1')]
    for ox,titre,arrows in [(150,'Our system',[((1,0,0),RED,'r','i','right'),((0,1,0),BLUE,'b','j','ahead'),((0,0,1),GREEN,'g','k','up')]),
                            (520,'three.js',[((1,0,0),RED,'r','I','right'),((0,0,1),GREEN,'g','J','up'),((0,-1,0),BLUE,'b','K','back')])]:
        o=(ox,215)
        out+=grid(o,s/2,-1,4,-2,3)
        out.append(txt((ox+70,30),titre,'#5a4a38',22,italic=True))
        for v,c,m,nom,mot in arrows:
            b=proj(o,s,v); out.append(arrow(o,b,c,'f1'+m,4))
            lab=proj(o,s,tuple(1.32*t for t in v))
            if v[1]>0: lab=(lab[0]+22,lab[1]-12)      # flèche « ahead » : étiquette décalée vers la droite
            if v[1]<0: lab=(lab[0]-14,lab[1]+10)      # flèche « back »
            out.append(txt(lab,nom,c,26,bold=True)); out.append(txt((lab[0],lab[1]+22),mot,c,16,italic=True))
        out.append(f'<circle cx="{o[0]}" cy="{o[1]}" r="5" fill="{INK}"/>'); out.append(txt((o[0]-24,o[1]-14),'R',INK,22,bold=True,italic=True))
    out.append('</svg>'); return '\n'.join(out)

# Figure 2 : l'exemple 1, P = (3, 4, 2), en marchant
def fig2():
    W,H=900,380; s=46
    out=[f'<svg id="fig-exemple1" viewBox="0 0 {W} {H}" role="img" aria-label="Example 1, point P. Left: from R, 3 steps along i, 4 along j, 2 along k. Right, with the three.js arrows: 3 steps along I, 2 along J, then 4 steps against K.">',defs('f2')]
    for ox,titre,etapes,base in [
        (70,'Our system: (3, 4, 2)',[((3,0,0),RED,'r','3 i'),((3,4,0),BLUE,'b','4 j'),((3,4,2),GREEN,'g','2 k')],[((1,0,0),RED,'r','i'),((0,1,0),BLUE,'b','j'),((0,0,1),GREEN,'g','k')]),
        (500,'three.js: (3, 2, −4)',[((3,0,0),RED,'r','3 I'),((3,0,2),GREEN,'g','2 J'),((3,4,2),BLUE,'b','−4 K')],[((1,0,0),RED,'r','I'),((0,0,1),GREEN,'g','J'),((0,-1,0),BLUE,'b','K')])]:
        o=(ox,300)
        out+=grid(o,s,-1,5,-1,5)
        out.append(txt((ox+150,28),titre,'#5a4a38',21,italic=True))
        for v,c,m,nom in base:   # petites flèches de base, en gris clair
            out.append(arrow(o,proj(o,s,v),c,'f2'+m,2))
        p=(0,0,0)
        for q,c,m,lab in etapes:
            a,b=proj(o,s,p),proj(o,s,q); out.append(arrow(a,b,c,'f2'+m,4,'7 4'))
            mid=((a[0]+b[0])/2,(a[1]+b[1])/2)
            dx,dy=(14,-14) if q[2]!=p[2] else ((0,22) if q[1]==p[1] else (22,8))
            if q[2]!=p[2]: dx,dy=(30,0)
            parts=lab.split(' ')
            out.append(f'<text x="{mid[0]+dx:.1f}" y="{mid[1]+dy:.1f}" fill="{c}" font-size="20" text-anchor="middle" dominant-baseline="middle">{parts[0]} <tspan font-weight="bold">{parts[1]}</tspan></text>')
            p=q
        P=proj(o,s,(3,4,2)); out.append(f'<circle cx="{P[0]:.1f}" cy="{P[1]:.1f}" r="6" fill="{INK}"/>'); out.append(txt((P[0]+18,P[1]-16),'P',INK,24,bold=True,italic=True))
        # pied de P en pointillé, pour lire la hauteur
        f=proj(o,s,(3,4,0)); out.append(f'<circle cx="{o[0]}" cy="{o[1]}" r="5" fill="{INK}"/>'); out.append(txt((o[0]-24,o[1]-14),'R',INK,22,bold=True,italic=True))
    out.append('</svg>'); return '\n'.join(out)
open('/tmp/fig1.svg','w').write(fig1()); open('/tmp/fig2.svg','w').write(fig2())
