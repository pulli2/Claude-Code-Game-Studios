"""Gemeinsame Baugruppen: verglaste Kabinen, Sitze, Mannschaftsraum, Armaturen, Waffenstation."""
from mil_kit import *
from kampfpanzer import rohrwaffe_mg, nebelwerfer, werkzeug, abschleppseil, schaekel, luke, raupe, schwingarme


def _quad(k, q, dick, mat, fase=.006, **o):
    """Platte aus vier Ecken (von außen gesehen gegen den Uhrzeiger), Dicke nach innen."""
    q = [Vector(p) for p in q]
    n = (q[1] - q[0]).cross(q[3] - q[0]).normalized()
    k.huelle(q + [p - n * dick for p in q], mat, fase, **o)


def platte4(k, q, dick=.03, mat='lack', innen=None, **o):
    _quad(k, q, dick, mat, **o)
    if innen:
        q = [Vector(p) for p in q]
        n = (q[1] - q[0]).cross(q[3] - q[0]).normalized()
        c = sum(q, V(0, 0, 0)) / 4
        _quad(k, [p + (c - p) * .02 - n * (dick + .001) for p in q], .012, innen, .002)


def fenster(k, q, rand=.07, dick=.04, mat='lack', innen='innen_dunkel', dichtung=.018, glas='glas'):
    """Feld mit Fensteröffnung: Rahmen, Gummidichtung, Scheibe. rand: Zahl oder (unten, rechts, oben, links)."""
    q = [Vector(p) for p in q]
    r = (rand,) * 4 if isinstance(rand, (int, float)) else rand
    ux, uy = (q[1] - q[0]).normalized(), (q[3] - q[0]).normalized()
    n = (q[1] - q[0]).cross(q[3] - q[0]).normalized()

    def innenquad(z):
        # Seiten parallel nach innen schieben und schneiden
        import mathutils
        g = []
        for i in range(4):
            a, b = q[i], q[(i + 1) % 4]
            d = (b - a).normalized()
            m = n.cross(d)
            g.append((a + m * (r[i] + z), d))
        out = []
        for i in range(4):
            (a, d), (b, e) = g[i - 1], g[i]
            p = mathutils.geometry.intersect_line_line(a, a + d, b, b + e)
            out.append(p[0])
        return out
    i0 = innenquad(0)
    for i in range(4):
        j = (i + 1) % 4
        if (q[i] - i0[i]).length + (q[j] - i0[j]).length < .004:
            continue
        ecke = [q[i], q[j], i0[j], i0[i]]
        k.huelle(ecke + [p - n * dick for p in ecke], mat, .004)
        if innen:
            k.huelle([p - n * (dick + .001) for p in ecke] + [p - n * (dick + .012) for p in ecke], innen, .002)
    i1 = innenquad(dichtung)
    for i in range(4):
        j = (i + 1) % 4
        ecke = [i0[i], i0[j], i1[j], i1[i]]
        k.huelle([p + n * .004 for p in ecke] + [p - n * (dick * .8) for p in ecke], 'gummi', .003, klein=True)
    bm = bmesh.new()
    bm.faces.new([bm.verts.new(p - n * dick * .35) for p in i1])
    k.add(bm, glas, klein=True)
    return i1


def sitz(k, m, mat='sitz', gurte=True, klappbar=False, lehne=.62):
    """Sitz, Sitzfläche bei z = 0,42 über m, blickt nach +y."""
    k.box(-.23, -.20, .33, .23, .27, .43, mat, .035, seg=3, m=m)
    k.huelle([(sx * x, y, z) for sx in (-1, 1) for x, y, z in ((.23, -.19, .40), (.23, -.28, .42), (.21, -.30, .42 + lehne), (.21, -.38, .42 + lehne), (.22, -.29, .38))], mat, .03, seg=3, m=m)
    k.box(-.13, -.40, .45 + lehne, .13, -.31, .63 + lehne, mat, .03, seg=3, m=m)
    for x in (-.15, 0, .15):
        k.box(x - .004, -.17, .428, x + .004, .24, .435, 'dunkel', 0, m=m, klein=True)
    if gurte:
        for s in (-1, 1):
            k.rohr([m @ V(s * .10, -.315, .42 + lehne), m @ V(s * .13, -.235, .70), m @ V(s * .15, -.17, .45)], .016, 'gurt', n=6)
        k.box(-.03, -.20, .47, .03, -.17, .53, 'rot', .006, m=m, klein=True)
    if klappbar:
        for s in (-1, 1):
            k.rohr([m @ V(s * .19, .2, .34), m @ V(s * .19, -.30, .10)], .012, 'stahl')
    else:
        k.box(-.19, -.16, 0, .19, .20, .33, 'innen_dunkel', .02, m=m)


def lenkrad(k, m, r=.21):
    """Lenkrad in der xy-Ebene von m, Säule nach -z."""
    k.rohr([m @ V(r * math.cos(a), r * math.sin(a), 0) for a in [TAU * i / 28 for i in range(29)]], .015, 'dunkel', n=8, rund=0)
    for a in (90, 210, 330):
        a = math.radians(a)
        k.rohr([m @ V(.04 * math.cos(a), .04 * math.sin(a), -.02), m @ V(r * math.cos(a), r * math.sin(a), 0)], .012, 'dunkel')
    k.dreh_([(0, .012), (.05, .008), (.058, -.02), (.03, -.05), (.026, -.55), (0, -.55)], 'dunkel', n=18, m=m, klein=True)


def armaturen(k, m, b=1.0, displays=2):
    """Instrumententafel, Breite b, Fläche zeigt nach -y. m: Mitte unten."""
    k.box(-b / 2, -.02, 0, b / 2, .10, .30, 'innen_dunkel', .015, m=m)
    for i in range(displays):
        x = -b / 2 + (i + .5) * b / displays
        k.box(x - .12, -.034, .07, x + .12, -.018, .25, 'dunkel', .006, m=m)
        k.box(x - .10, -.037, .09, x + .10, -.033, .23, 'display_bild', 0, m=m, klein=True)
        for j in range(5):
            k.box(x - .10 + j * .043, -.038, .073, x - .075 + j * .043, -.030, .084, 'innen', .002, m=m, klein=True)
    for i in range(int(b / .07)):
        x = -b / 2 + .05 + i * .07
        k.zyl(m @ V(x, -.018, .035), .010, .02, ['rot', 'gelb', 'innen', 'stahl'][i % 4], '-y', n=8, klein=True)


def funk(k, m):
    """Funkgerät im Einbaurahmen, Front nach -y."""
    k.box(-.22, 0, 0, .22, .26, .20, 'innen_dunkel', .012, m=m)
    k.box(-.16, -.008, .10, .02, 0, .17, 'display_bild', 0, m=m, klein=True)
    for x, z in ((.08, .13), (.15, .13), (.08, .05), (.15, .05), (-.12, .05)):
        k.zyl(m @ V(x, 0, z), .018, .025, 'dunkel', '-y', n=12, klein=True)
    for s in (-1, 1):
        k.griff(m @ V(s * .20, 0, .04), m @ V(s * .20, 0, .16), m.to_3x3() @ V(0, -.05, 0), .007, 'stahl')
    k.rohr([m @ V(-.05, -.0, .05), m @ V(-.02, -.10, -.05), m @ V(.06, -.12, .0), m @ V(.12, -.02, .05)], .006, 'gummi')


def mannschaftsraum(k, x, y0, y1, z0, z1, sitze=3):
    """Innenraum hinten: Verkleidung, Boden, Klappsitze an beiden Seiten, Licht, Feuerlöscher, Kisten."""
    k.box(-x, y0, z0, x, y1, z0 + .03, 'boden', .004)
    k.box(-x, y1 - .02, z0, x, y1, z1, 'innen', .004)
    for s in (-1, 1):
        k.box(s * x, y0, z0, s * (x - .02), y1, z1, 'innen', .003)
        for i in range(int((y1 - y0) / .5) + 1):
            y = min(y0 + .08 + i * .5, y1 - .05)
            k.box(s * (x - .02), y - .025, z0 + .03, s * (x - .05), y + .025, z1 - .02, 'innen', .006)
        L = (y1 - y0 - .3) / sitze
        for i in range(sitze):
            sitz(k, at(s * (x - .36), y0 + .15 + (i + .5) * L, z0 + .03) @ rot(0, 0, 90 if s > 0 else -90), klappbar=True, lehne=.55)
        k.rohr([(s * (x - .04), y0 + .1, z1 - .10), (s * (x - .04), y1 - .05, z1 - .10)], .013, 'dunkel')
        k.rohr([(s * (x - .06), y0 + .1, z1 - .16), (s * (x - .06), y1 - .05, z1 - .16)], .009, 'rot')
        k.griff((s * .28, y0 + .2, z1 - .02), (s * .28, y1 - .4, z1 - .02), (0, 0, -.08), .012, 'gurt')
    k.box(-x, y0, z1 - .02, x, y1, z1, 'innen', .003)
    n = max(2, int((y1 - y0) / .9))
    for i in range(n):
        y = y0 + (i + .5) * (y1 - y0) / n
        k.box(-.16, y - .05, z1 - .06, .16, y + .05, z1 - .018, 'innen_dunkel', .008)
        k.box(-.14, y - .035, z1 - .066, .14, y + .035, z1 - .058, 'innenlicht', .003, klein=True)
    m = at(-.30, y1 - .13, z0 + .5)
    k.dreh_([(0, 0), (.055, .01), (.058, .30), (.03, .36), (.02, .40), (0, .40)], 'rot', n=16, m=m)
    k.box(-.035, -.03, .40, .035, .05, .44, 'dunkel', .006, m=m, klein=True)
    funk(k, at(.25, y1 - .28, z0 + .95))
    k.box(.05, y1 - .42, z0 + .03, .60, y1 - .04, z0 + .30, 'lack_b', .012)


def waffenstation(k, p, eltern, kal='mg', turmname='turm', rohrname='rohr'):
    """Fernbediente Waffenstation: Drehkranz, Gabel, MG, Optik."""
    x, y, z = p
    k.gruppe(turmname, p, eltern)
    k.dreh_([(.26, 0), (.26, .05), (.21, .07), (.21, .14), (0, .14)], 'lack', n=36, m=at(*p), fase=.004)
    for s in (-1, 1):
        k.huelle([(x + s * d, y + b, z + c) for d in (.15, .185) for b, c in ((-.14, .10), (.12, .10), (.07, .46), (-.05, .46))], 'lack', .008)
        k.bolzen((x + s * .186, y + .01, z + .40), (s, 0, 0), .03, .02)
    k.box(x - .40, y - .16, z + .22, x - .20, y + .18, z + .46, 'lack', .012)
    k.gruppe(rohrname, (x, y, z + .40), turmname)
    rohrwaffe_mg(k, at(x, y + .05, z + .40), laenge=1.15)
    k.huelle([(x + .20 + a, y + b, z + c) for a in (0, .20) for b, c in ((-.16, .30), (.16, .30), (.18, .52), (-.14, .54))], 'lack', .012)
    k.box(x + .225, y + .165, z + .36, x + .295, y + .19, z + .47, 'optik', .004); k.box(x + .315, y + .165, z + .38, x + .375, y + .19, z + .45, 'optik', .004)
    k.gruppe('rumpf')


def spiegel_arm(k, p, s, b=.20, h=.34):
    """Außenspiegel: Bügel und Gehäuse, s = Seite."""
    x, y, z = p
    k.rohr([(x, y, z), (x + s * .14, y + .03, z + .01), (x + s * .24, y + .03, z - .03), (x + s * .24, y + .03, z - h)], .011, 'dunkel')
    c = V(x + s * .24, y, z - h * .55)
    k.box(c.x - b / 2, c.y - .01, c.z - h / 2, c.x + b / 2, c.y + .06, c.z + h / 2, 'dunkel', .02, seg=3)
    k.box(c.x - b / 2 + .015, c.y - .014, c.z - h / 2 + .015, c.x + b / 2 - .015, c.y - .009, c.z + h / 2 - .015, 'spiegel', 0, klein=True)


def bogen(cy, cz, r, a0, a1, n=12):
    return [(cy + r * math.cos(math.radians(a0 + (a1 - a0) * i / n)), cz + r * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]


def schreiben(k, z, name, ao=2048, proben=32):
    import json, os, sys, time
    os.makedirs(z, exist_ok=True)
    t = time.time()
    k.fertig(f"{z}/{name}", ao=0 if 'schnell' in sys.argv else ao, proben=proben)
    json.dump(k.info, open(f"{z}/{name}.json", 'w'), ensure_ascii=False)
    print("fertig", name, round(time.time() - t), "s")
