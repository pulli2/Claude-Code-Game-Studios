"""Gruppe A der Obergeschosse: Buchhandlung (Buchhändlerpaar, Studenten-WG, Schriftsteller), Bäckerei (Großmutter),
Uhrmacher (Uhrmacher, Sterngucker) und Spielwaren (Spielzeugmacher)."""
from mathutils import Vector

import kita as ki
import stockmoebel as sm
from stockmoebel import *  # noqa: F401,F403
from stockwerke import T, Y1


# ==== Bausteine der Gruppe A ==================================================================================
VORN, QUER = Matrix.Rotation(HALF, 4, "X"), Matrix.Rotation(HALF, 4, "Y")      # Drehkörperachse nach vorn (-y) bzw. nach rechts (+x)


def weg(E, seite, d):
    """Verschiebung um d nach +u (S, N) bzw. +y (B, F) als x-Wert eines Ortes an dieser Wand."""
    return d * {"S": -E.s, "N": E.s, "B": E.s, "F": -E.s}[seite]


def rund(b, prof, p, mat, lage=None, n=20):
    """Drehkörper mit Achse nach oben (lage None), nach vorn (VORN) oder nach rechts (QUER) an Punkt p."""
    k = MeshBuilder()
    k.lathe(prof, 0, 0, mat, n)
    b.add(k, Matrix.Translation(p) @ (lage or Matrix()))


def reif(b, p, R, r, mat, lage=None, n=36, m=8, bis=1.0):
    """Ring (Torus) um p mit Achse wie bei rund()."""
    M = Matrix.Translation(p) @ (lage or Matrix())
    P = [[M @ Vector(((R + r * math.cos(TAU * j / m)) * math.cos(TAU * bis * i / n), (R + r * math.cos(TAU * j / m)) * math.sin(TAU * bis * i / n), r * math.sin(TAU * j / m))) for j in range(m)] for i in range(n + 1)]
    for i in range(n):
        for j in range(m):
            b.face([P[i][j], P[i + 1][j], P[i + 1][(j + 1) % m], P[i][(j + 1) % m]], mat, True)


def rohr(b, pts, r, mat, n=16):
    """Gebogenes Rohr in einer Ebene x = const, ohne Verdrillung."""
    P, rs, u = [Vector(p) for p in pts], [], Vector((1, 0, 0))
    for i, p in enumerate(P):
        w = (P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]).normalized().cross(u).normalized()
        rs.append([p + r * (math.cos(TAU * k / n) * u + math.sin(TAU * k / n) * w) for k in range(n)])
    loft(b, rs, mat)


def kreis(r, n=32, a0=0.0, cx=0.0, cy=0.0):
    return [(cx + r * math.cos(a0 + TAU * i / n), cy + r * math.sin(a0 + TAU * i / n)) for i in range(n)]


def schrift(o, txt, size, mat, x, y, z, font="Playfair", dick=.0006, solid=False):
    n = f"schrift_{txt}_{size}_{mat}_{font}"
    if n not in h.CACHE:
        h.CACHE[n] = h.text_mesh(txt, size, mat, dick, font)
        h.CACHE[n].name = n.replace(" ", "")
    o.fix(h.CACHE[n], x, y, z, solid=solid)


def blindfenster(E, stoff="gardine"):
    """Fenster, das genau vor der Treppenhauswand sitzt: innen mit der Wand verschließen (die Wandfläche kann kein halbes Loch),
    außen hinter dem Glas eine zugezogene Gardine zeigen."""
    halb = [f for f in E.fenster if f["seite"] == "S" and f["u"] - f["w"] / 2 < E.K0 and f["u"] + f["w"] / 2 > E.U]
    E.fenster = [f for f in E.fenster if f not in halb]
    for f in halb:
        w, hh = f["w"], f["z1"] - f["z0"]

        def tuch():
            b = MeshBuilder()
            b.box(-w / 2 - .02, .0, -hh - .02, w / 2 + .02, .004, .02, "stoff_weiss")
            b.add(curtain(w, hh, 3, 14, "stoff_weiss", .010, (6, 8)), Matrix.Translation((-w / 2, -.03, 0)))
            return b
        E.H.z(piece(f"gardine_blind_{w}_{hh:.2f}", tuch, 0), f["x"], T - .012, E.z + f["z1"], 0)


# ---- Bücher ---------------------------------------------------------------------------------------------------
STIL = dict(bunt=("k_ziegel", "k_senf", "k_taube", "k_creme", "lack_blau", "lack_rot", "k_salbei", "lack_schwarz", "papier", "k_ziegel_hell", "lack_petrol", "lack_gelb", "k_nebel"),
            alt=("leder", "lack_wein", "lack_petrol", "k_salbei_dunkel", "lack_ocker", "lack_schwarz", "leder", "k_nacht", "k_grau"),
            roman=("k_creme", "papier", "k_creme", "k_ziegel", "k_nebel", "papier", "k_nacht", "k_senf"))


def reihe(w, hh, stil, seed):
    """Stehende Bücher von x = 0 bis w, Rücken bei y = 0, nach hinten 11 bis 17 cm tief; das letzte lehnt sich an."""
    r, b, x = random.Random(seed * 77 + 5), MeshBuilder(), 0.0
    while True:
        d = r.uniform(.013, .042)
        if x + d > w - .05:
            break
        z, tief, m = hh * r.uniform(.66, .95), r.uniform(.11, .165), r.choice(STIL[stil])
        lehnt = x + d + .045 > w - .05
        q = MeshBuilder()
        q.prism([(0, .004), (d / 2, 0), (d, .004), (d, .006), (0, .006)], [], 0, z, plan(), m)
        q.box(0, .006, 0, .0022, tief, z, m)
        q.box(d - .0022, .006, 0, d, tief, z, m)
        q.box(.0022, .006, .003, d - .0022, tief - .004, z - .004, "papier")
        t = r.choice(("schriftgold", "papier", "schriftgold", "lack_schwarz"))
        if t != m:
            for a in r.choice(((.12, .86), (.80,), (.10, .14, .84, .88), (.72, .76))):
                q.box(.0008, -.0004, z * a, d - .0008, .004, z * a + r.choice((.003, .006, .018)), t)
        y = r.uniform(0, .012)
        b.add(q, Matrix.Translation((x + (.05 if lehnt else 0), y, 0)) @ Matrix.Rotation(-.17 if lehnt else 0, 4, "Y"))
        x += d + r.choice((.0004, .0004, .0012))
    return b


def liegend(seed, w=.2):
    """Fünf liegende Bücher als fester Stapel, 11 cm hoch."""
    r, b, z = random.Random(seed), MeshBuilder(), 0.0
    for i in range(5):
        d, l, t, m = r.uniform(.016, .030), r.uniform(.19, .24), r.uniform(.13, .16), r.choice(STIL["bunt"])
        q = MeshBuilder()
        q.box(-l / 2, 0, 0, l / 2, t, .0025, m)
        q.box(-l / 2, 0, d - .0025, l / 2, t, d, m)
        q.box(-l / 2, 0, .0025, l / 2, .003, d - .0025, m)
        q.box(-l / 2 + .003, .003, .0025, l / 2 - .003, t - .003, d - .0025, "papier")
        b.add(q, Matrix.Translation((r.uniform(-.01, .01), r.uniform(0, .01), z)) @ Matrix.Rotation(r.uniform(-.09, .09), 4, "Z"))
        z += d + .0004
    return b


def regal(o, w=1.0, hh=2.0, m="eiche", n=6, stil="bunt", seed=1, deko=(), tief=.28, voll=.8, back=None, kranz=False, frei=()):
    """Regal mit einzelnen, verschieden hohen Büchern. deko = [(Modell, Optionen)]; frei = leere Böden (für eigene Dinge)."""
    r = random.Random(seed)
    q = o.neu(-w / 2)

    def korpus():
        b = la.wall_shelf(w, hh, tief, m, n, .08, kranz, back)
        if not kranz:
            b.box(-.010, -tief - .010, hh, w + .010, 0, hh + .024, m)
        return b
    q.fix(piece(f"aregal_{w}_{hh}_{m}_{n}_{tief}_{back}_{kranz}", korpus, .002))
    k = max(1, round(w / 1.05))
    p, fz = (w - .028) / k, (hh - .08) / n - .028
    deko = list(deko)
    for i, z in enumerate(la.levels(hh, n, .08)):
        for f in range(k):
            if i in frei:
                continue
            x0, L = f * p + .036, p - .044
            x, v = x0, r.randrange(5)
            a = r.choice((1.0, 1.0, .62, .5)) if r.random() < voll else 0
            if a:
                bw = round(L * a, 2)
                q.fix(piece(f"buchreihe_{bw}_{fz:.2f}_{stil}_{v}", lambda: reihe(bw, min(fz, .30), stil, v), 0), x, -tief + .02, z + .001, solid=False)
                x += bw + .02
            if x0 + L - x > .26 and r.random() < .55:
                q.fix(piece(f"buchlage_{v}", lambda: liegend(v), 0), x + .125, -tief + .03, z + .001, solid=False)
                x += .27
            while x0 + L - x > .16 and deko:
                name, opt = deko.pop(0)
                q.p(name, x + .09, -tief * .52, z + .002, r.uniform(-25, 25), **dict(dict(solid=False), **opt))
                x += opt.get("platz", .22)
    return la.levels(hh, n, .08)


# ---- Licht ----------------------------------------------------------------------------------------------------
def tischlampe(o, x=0, y=0, z=0, fuss="ceramic_vase_01", skala=.6, hoehe=.24, schirm="papier_creme", R=.15, **k):
    """Tischlampe: eine Vase als Fuß (anklickbar), darauf ein Stoffschirm."""
    def f():
        b, n = MeshBuilder(), 32
        for a, c, s in ((R, R * .68, 1), (R - .002, R * .68 - .002, -1)):
            for i in range(n):
                p = [(q * math.cos(TAU * j / n), q * math.sin(TAU * j / n), zz) for q, j, zz in ((a, i, 0), (a, i + 1, 0), (c, i + 1, R * 1.25), (c, i, R * 1.25))]
                b.face(p[::s], schirm, True)
        for q, zz in ((R, 0), (R * .68, R * 1.25)):
            reif(b, (0, 0, zz), q, .003, "messing", None, 32, 5)
        b.tube([(0, 0, -.05), (0, 0, R * .5)], .006, "messing", 8)
        for i in range(3):
            b.tube([(0, 0, R * .5), (R * .85 * math.cos(TAU * i / 3), R * .85 * math.sin(TAU * i / 3), R * .5)], .0018, "messing", 4)
        b.lathe([(.013, R * .5), (.014, R * .5 + .03), (.026, R * .5 + .055), (.022, R * .5 + .08), (.004, R * .5 + .092)], 0, 0, "opalglas_aus", 14)
        return b
    o.p(fuss, x, y, z, k.pop("deg", 0), scale=skala, solid=False, an="licht", lz=hoehe + .03 + R * .5 + .06, **dict(dict(energie=.6, reichweite=3.4), **k))
    o.fix(piece(f"schirm_{schirm}_{R}", f, 0), x, y, z + hoehe + .03, solid=False)


def stehlampe(R, u, y, schirm="papier_creme", mat="messing", hoehe=1.55, energie=.55, reichweite=3.6):
    """Stehlampe; hängt mit am Lichtschalter des Raumes."""
    o = R.frei(u, y)

    def f():
        b, r, n = MeshBuilder(), .21, 36
        b.lathe([(.15, 0), (.15, .012), (.13, .022), (.03, .032), (.013, .05), (.012, hoehe - .30), (.018, hoehe - .28), (.018, hoehe - .20)], 0, 0, mat, 28)
        for a, c, s in ((r, r * .72, 1), (r - .002, r * .72 - .002, -1)):
            for i in range(n):
                p = [(q * math.cos(TAU * j / n), q * math.sin(TAU * j / n), zz) for q, j, zz in ((a, i, hoehe - .30), (a, i + 1, hoehe - .30), (c, i + 1, hoehe), (c, i, hoehe))]
                b.face(p[::s], schirm, True)
        for q, zz in ((r, hoehe - .30), (r * .72, hoehe)):
            reif(b, (0, 0, zz), q, .003, mat, None, 36, 5)
        for i in range(3):
            b.tube([(0, 0, hoehe - .20), (r * .85 * math.cos(TAU * i / 3), r * .85 * math.sin(TAU * i / 3), hoehe - .20)], .002, mat, 4)
        b.lathe([(.016, hoehe - .20), (.03, hoehe - .165), (.025, hoehe - .135), (.004, hoehe - .12)], 0, 0, "opalglas", 14)
        return b
    o.fix(piece(f"stehlampe_{schirm}_{mat}_{hoehe}", f, 0))
    R.lampe("", u, y, energie, reichweite, R.E.hoehe - hoehe + .06)


def lichterkette(o, w, z, seed=0, bogen=3, farbe="leuchtschrift", an="r"):
    """Lichterkette an der Wand mit kleinem Schalter am rechten (oder linken) Ende: E schaltet sie ein."""
    punkt = lambda t: (-w / 2 + w * t, -.012, z - .13 * math.sin(math.pi * ((t * bogen) % 1)))
    n = round(w / .11)

    def kabel():
        b = MeshBuilder()
        b.tube([punkt(i / (bogen * 10)) for i in range(bogen * 10)] + [(w / 2, -.012, z)], .0022, "gummi", 5)
        s = w / 2 if an == "r" else -w / 2
        b.tube([(s, -.012, z), (s, -.012, 1.25)], .0022, "gummi", 5)
        for i in range(bogen + 1):
            rund(b, [(.002, 0), (.004, .008), (.009, .012), (.002, .016)], (-w / 2 + i * w / bogen, 0, z), "messing", VORN, 10)
        return b

    def birnen():
        b = MeshBuilder()
        for i in range(n):
            x, y, zz = punkt((i + .5) / n)
            b.lathe([(.002, zz - .034), (.009, zz - .026), (.010, zz - .016), (.005, zz - .004), (.004, zz)], x, y, "opalglas_aus", 10)
        return b

    def taster():
        b = MeshBuilder()
        b.box(-.022, -.026, -.04, .022, 0, .04, "lack_schwarz")
        b.box(-.010, -.031, -.014, .010, -.026, .014, "lack_rot")
        return b
    k = f"{w}_{z}_{bogen}_{an}_{seed}".replace(".", "p")
    o.fix(piece("lichterkabel_" + k, kabel, 0), solid=False)
    o.fix(piece("lichterbirnen_" + k, birnen, 0), solid=False)
    t = o.move(piece("kettentaster", taster, .002), w / 2 if an == "r" else -w / 2, 0, 1.22, ("kipp", 4))
    o.geraet("leuchten", t, netz="lichterbirnen_" + k, mat=farbe)
    o.geraet("klang", t, 0, 0, 1.2, datei="klick")


# ---- Möbel ----------------------------------------------------------------------------------------------------
def schreibtisch(o, w=1.4, d=.65, m="eiche", top=None, links=True, rechts=True, z=.76, seite=.42):
    """Schreibtisch mit Schubladenblöcken (Schubladen laufen), Rückseite bei y = 0."""
    hh = z - .036

    def f():
        b = MeshBuilder()
        b.box(-w / 2, -d - .02, hh, w / 2, .0, z, top or m)
        a = -w / 2 + (seite if links else .06)
        c = w / 2 - (seite if rechts else .06)
        b.box(a, -.05, z - .36, c, -.03, hh, m)
        b.box(a, -d + .03, hh - .07, c, -d + .05, hh, m)
        for s, da in ((-1, links), (1, rechts)):
            if not da:
                for y in (-d + .05, -.09):
                    k = MeshBuilder()
                    k.prism(rect(-.026, -.026, .026, .026), [], 0, .001, plan(), m)
                    loft(b, [[(s * (w / 2 - .06) + q * px, y + q * py, zz) for px, py in ((-.027, -.027), (.027, -.027), (.027, .027), (-.027, .027))] for q, zz in ((.62, 0), (1, hh))], m)
                b.box(s * (w / 2 - .06) - .012, -d + .05, hh - .07, s * (w / 2 - .06) + .012, -.09, hh, m)
        return b
    o.fix(piece(f"schreibtisch_{w}_{d}_{m}_{top}_{links}_{rechts}_{z}_{seite}", f, .004))
    for da, x in ((links, -w / 2 + .012), (rechts, w / 2 - seite)):
        if da:
            h.base_unit(o.H, *o.at(x, -.01, 0), o.rot, seite - .012, hh, d - .03, m, "lade", .07)


def kleiderstange(o, w=1.0, n=4, seed=0, mat="lack_schwarz"):
    """Freistehende Kleiderstange mit Jacken und Kleidern, unten ein Ablagebrett."""
    def f():
        b, z = MeshBuilder(), 1.62
        for s in (-1, 1):
            x = s * w / 2
            b.tube([(x, -.42, .03), (x, -.02, .03)], .013, mat, 10)
            b.tube([(x, -.22, .03), (x, -.22, z)], .013, mat, 10)
        b.tube([(-w / 2 - .04, -.22, z), (w / 2 + .04, -.22, z)], .013, mat, 10)
        b.box(-w / 2, -.38, .14, w / 2, -.06, .16, "kiefer")
        for y in (-.34, -.10):
            b.tube([(-w / 2, y, .13), (w / 2, y, .13)], .008, mat, 8)
        r = random.Random(seed)
        for i in range(n):
            x = -w / 2 + (i + .7) * w / (n + .4)
            b.tube([(x, -.22, z + .016), (x, -.236, z + .008), (x, -.236, z - .02), (x, -.22, z - .045), (x, -.22, z - .07)], .002, "edelstahl", 6)
            q = MeshBuilder()
            sm._jacke(q, 0, 0, ("stoff_ziegel", "stoff_taube", "stoff_senf", "stoff_salbei", "stoff_weiss", "vorhang_dunkel")[(i + seed) % 6], r.random() * 9, r.uniform(.62, .95))
            b.add(q, Matrix.Translation((x, -.22, z - .05)) @ Matrix.Rotation(HALF + r.uniform(-.2, .2), 4, "Z") @ Matrix.Translation((0, .12, 0)))
        return b
    o.fix(piece(f"kleiderstange_{w}_{n}_{seed}_{mat}", f, .001))


def matratze(b, x0, x1, y0, y1, z0, z1, mat="stoff_weiss"):
    cx, cy, a, c = (x0 + x1) / 2, (y0 + y1) / 2, (x1 - x0) / 2, (y1 - y0) / 2
    loft(b, [ellipse_ring(cx, cy, a - k, c - k, z, 16, 56) for k, z in ((.03, z0), (.0, z0 + .03), (.0, z1 - .03), (.03, z1))], mat)


def palettenbett(o, w=1.2, l=2.0, decke="stoff_taube", kissen="stoff_weiss", seed=2):
    """Bett aus Transportpaletten, Kopfende an der Wand."""
    def f():
        b, r = MeshBuilder(), random.Random(seed)
        W = w + .10
        for z in (0, .145):
            for x in (-W / 2, -.05, W / 2 - .10):
                b.box(x, -l - .04, z, x + .10, -.02, z + .022, "kantholz")
                for y in (-l - .03, -l / 2 - .08, -.17):
                    b.box(x, y, z + .022, x + .10, y + .14, z + .10, "kantholz")
            n = 13
            for i in range(n):
                y = -l - .04 + i * (l + .02 - .10) / (n - 1)
                b.box(-W / 2 + r.uniform(-.006, .006), y, z + .10, W / 2 + r.uniform(-.006, .006), y + .098, z + .122, "bretter")
        matratze(b, -w / 2, w / 2, -l, -.04, .27, .45)
        mo.duvet(b, w, -.60, -l, .45, decke, seed, .20)
        for i, (x, t) in enumerate(((-w / 4, .32), (w / 4, .24)) if w > 1.1 else ((0, .3),)):
            mo.pillow(b, x, -.30, .55, min(.66, w * .52), .44, .17, kissen, t, .07 * (-1) ** i, seed + i)
        return b
    o.fix(piece(f"palettenbett_{w}_{decke}_{seed}", f, .003))


def hochbett(o, l=2.06, w=.98, z=1.52, holz="kiefer", decke="stoff_senf", leiter="r", seed=4):
    """Hochbett, lange Seite an der Wand, darunter eine Arbeitsplatte (Höhe .74, Tiefe .58). Ursprung Mitte der Wandseite."""
    q = 1 if leiter == "r" else -1

    def f():
        b, X = MeshBuilder(), l / 2
        for x in (-X, X - .07):
            for y in (-w, -.07):
                b.box(x, y, 0, x + .07, y + .07, z + (.42 if y < -.1 or True else 0), holz)
            for zz in (z - .10, z + .16, z + .31):
                b.box(x + .02, -w + .07, zz, x + .045, -.07, zz + .09, holz)
            b.box(x + .02, -w + .07, .20, x + .045, -.07, .29, holz)
        for y in (-w + .012, -.047):
            b.box(-X + .07, y, z - .10, X - .07, y + .03, z + .05, holz)
        for zz in (.16, .31):
            a, c = (-X + .07, X - .55) if q > 0 else (-X + .55, X - .07)
            b.box(a, -w + .012, z + zz, c, -w + .037, z + zz + .09, holz)
        for zz in (.16,):
            b.box(-X + .07, -.047, z + zz, X - .07, -.022, z + zz + .09, holz)
        xg = X - .55 if q > 0 else -X + .48
        b.box(xg, -w, z - .02, xg + .07, -w + .03, z + .42, holz)
        for i in range(15):
            b.box(-X + .10 + i * (l - .28) / 14, -w + .04, z - .03, -X + .18 + i * (l - .28) / 14, -.04, z - .01, holz)
        matratze(b, -X + .07, X - .07, -w + .045, -.05, z - .01, z + .13)
        d = MeshBuilder()
        mo.duvet(d, w - .16, 0, -1.32, 0, decke, seed, .04)
        b.add(d, Matrix.Translation((-q * (X - .64), -w / 2, z + .115)) @ Matrix.Rotation(q * HALF, 4, "Z"))
        mo.pillow(b, -q * (X - .36), -w / 2, z + .20, .42, .66, .15, "stoff_weiss", 0, .06, seed)
        # Leiter, leicht angestellt
        x0, x1 = sorted((q * (X - .09), q * (X - .47)))
        for x in (x0, x1 - .035):
            b.prism([(-w - .30, 0), (-w - .22, 0), (-w - .001, z + .02), (-w - .001, z + .36), (-w - .04, z + .36), (-w - .06, z + .02)], [], x, x + .035, side(), holz)
        for i in range(5):
            t = (i + 1) / 6
            b.box(x0 + .035, -w - .27 + .24 * t, z * t + .02, x1 - .035, -w - .19 + .24 * t, z * t + .045, holz)
        # Arbeitsplatte und Bord darunter
        b.box(-X + .045, -.60, .715, X - .045, -.012, .745, holz)
        for x in (-X + .07, X - .10):
            b.box(x, -.58, .67, x + .03, -.05, .715, holz)
        b.box(-X + .07, -.20, 1.17, X - .07, -.012, 1.192, holz)
        for x in (-.5, .5):
            b.box(x - .012, -.17, 1.09, x + .012, -.012, 1.17, holz)
        return b
    o.fix(piece(f"hochbett_{l}_{w}_{z}_{holz}_{decke}_{leiter}", f, .004))


def wolldecke(o, m1, m2, w=.9, l=1.3, x=0, y=0, z=0, rot=0.0, seed=0, n=9, solid=False):
    """Gehäkelte Decke aus bunten Quadraten, flach mit weichen Falten."""
    pal = m1

    def f():
        b, N, M = MeshBuilder(), 27, 36
        P = [[(w * (i / N - .5), l * (j / M - .5), .010 + .012 * math.sin(i * .9 + seed) * math.sin(j * .55 + seed)) for i in range(N + 1)] for j in range(M + 1)]
        r = random.Random(seed)
        far = {}
        for j in range(M):
            for i in range(N):
                a, c = i // 3, j // 3
                mitte = i % 3 == 1 and j % 3 == 1
                m = far.setdefault((a, c, mitte), r.choice(pal)) if mitte or (i % 3 + j % 3) % 2 else m2
                b.face([P[j][i], P[j][i + 1], P[j + 1][i + 1], P[j + 1][i]], m, True, True)
        return b
    o.fix(piece(f"wolldecke_{w}_{l}_{seed}_{m2}", f, 0), x, y, z, rot, solid=solid)


# ---- Jugend und Musik -------------------------------------------------------------------------------------------
def fahrrad(o, x=0, y=-.30, z=0, farbe="k_ziegel_hell", korb=True):
    """Stadtrad, Fahrtrichtung nach rechts; beide Räder drehen sich auf E."""
    r, H1, V = .335, (-.52, 0, .34), (.53, 0, .34)
    TL, SR, ST, HT, HB = (-.07, 0, .28), (-.235, 0, .74), (-.262, 0, .86), (.355, 0, .80), (.395, 0, .66)

    def rahmen():
        b = MeshBuilder()
        T_ = lambda p, q, d=.015, m=farbe: b.tube([p, q], d, m, 14)
        T_(TL, SR, .0155)
        T_((-.222, 0, .705), (.362, 0, .775), .014)
        T_(TL, (.388, 0, .685), .0175)
        T_((HT[0] - .008, 0, HT[2] + .02), (HB[0] + .006, 0, HB[2] - .02), .020)
        for s in (-1, 1):
            T_((-.09, s * .025, .285), (H1[0], s * .062, H1[2]), .009)
            T_((-.222, s * .018, .71), (H1[0], s * .062, H1[2]), .008)
            b.tube([(.402, s * .035, .635), (.44, s * .052, .54), (.50, s * .055, .40), (V[0], s * .055, V[2])], .011, farbe, 12)
        b.box(.388, -.045, .625, .418, .045, .648, farbe)
        T_(SR, ST, .012, "edelstahl")
        rund(b, [(.02, -.035), (.024, -.03), (.024, .03), (.02, .035)], TL, "edelstahl", VORN, 18)
        # Sattel
        ringe = []
        for t in range(11):
            a = t / 10
            br = .012 + .072 * max(0, 1 - a * 1.25) ** .8 + .010 * (1 - a)
            zz = ST[2] + .030 + .012 * abs(a - .45) * 2
            ringe.append([(ST[0] - .115 + a * .255, br * math.cos(TAU * k / 16), zz + (.022 if math.sin(TAU * k / 16) > 0 else .030) * math.sin(TAU * k / 16)) for k in range(16)])
        loft(b, ringe, "leder")
        # Lenker
        b.tube([HT, (.345, 0, .93), (.36, 0, .945), (.40, 0, .955)], .011, "edelstahl", 12)
        b.tube([(.21, -.29, .985), (.30, -.27, .995), (.385, -.17, .985), (.40, 0, .957), (.385, .17, .985), (.30, .27, .995), (.21, .29, .985)], .011, "edelstahl", 12)
        for s in (-1, 1):
            b.tube([(.19, s * .294, .982), (.31, s * .266, .996)], .016, "leder", 14)
            b.tube([(.34, s * .235, .975), (.24, s * .275, .955)], .005, "edelstahl", 8)
        rund(b, [(.018, 0), (.022, .004), (.020, .014), (.004, .022)], (.37, .11, 1.0), "messing", None, 18)
        # Kurbel, Kettenblatt, Pedale
        rund(b, [(.085, .038), (.088, .040), (.088, .043), (.085, .045), (.02, .045)], TL, "edelstahl", VORN, 40)
        rund(b, [(.034, .038), (.034, .044)], H1, "edelstahl", VORN, 20)
        for s in (-1, 1):
            e_ = (TL[0] + s * .115, s * -.065, TL[2] - s * .12)
            b.tube([(TL[0], s * -.055, TL[2]), e_], .009, "edelstahl", 10)
            b.box(e_[0] - .045, min(e_[1], e_[1] - s * .09), e_[2] - .010, e_[0] + .045, max(e_[1], e_[1] - s * .09), e_[2] + .010, "gummi")
        kt = [(TL[0] + .088 * math.sin(a), -.0415, TL[2] + .088 * math.cos(a)) for a in [math.radians(q) for q in range(-5, 190, 15)]]
        kt += [(H1[0] + .036 * math.sin(a), -.0415, H1[2] + .036 * math.cos(a)) for a in [math.radians(q) for q in range(185, 356, 24)]]
        b.tube(kt + kt[:1], .0045, "lack_schwarz", 6)
        # Schutzbleche, Gepäckträger, Licht, Ständer
        for c, a0, a1 in ((H1, 55, 215), (V, 60, 170)):
            for i in range(14):
                t0, t1 = (math.radians(a0 + (a1 - a0) * (i + k) / 14) for k in (0, 1))
                P = lambda t, yy, d=0: (c[0] + (r + .032 + d) * math.cos(t), yy, c[2] + (r + .032 + d) * math.sin(t))
                for d, s in ((0, 1), (-.002, -1)):
                    b.face([P(t0, -.026, d), P(t1, -.026, d), P(t1, .026, d), P(t0, .026, d)][::s], farbe, True)
        for s in (-1, 1):
            b.tube([(-.30, s * .05, .735), (-.74, s * .065, .735)], .005, "edelstahl", 8)
            b.tube([(-.66, s * .063, .735), (H1[0], s * .066, H1[2])], .005, "edelstahl", 8)
        for i in range(5):
            b.tube([(-.34 - i * .095, -.055, .735), (-.34 - i * .095, .055, .735)], .004, "edelstahl", 6)
        rund(b, [(.012, -.05), (.036, -.01), (.038, .012), (.034, .016)], (.455, 0, .80), "edelstahl", QUER, 20)
        rund(b, [(.033, .016), (.030, .021), (.004, .023)], (.455, 0, .80), "opalglas_aus", QUER, 20)
        b.tube([(.40, 0, .79), (.44, 0, .795)], .006, "edelstahl", 6)
        b.box(-.775, -.03, .69, -.755, .03, .74, "lack_rot")
        b.tube([(-.10, .03, .265), (-.14, .19, .012)], .009, "edelstahl", 8)
        if korb:                                                   # Drahtkorb vorn
            z0, z1 = .87, 1.06
            for zz, q in ((z0, .82), (z0 + .06, .87), (z0 + .12, .93), (z1, 1)):
                P = [(.62 + .13 * q * a, .17 * q * c, zz) for a, c in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
                b.tube(P + P[:1], .0035, "edelstahl", 6)
            for i in range(9):
                for s in (-1, 1):
                    a = -1 + i / 4
                    b.tube([(.62 + .13 * .82 * a, s * .17 * .82, z0), (.62 + .13 * a, s * .17, z1)], .002, "edelstahl", 4)
                    b.tube([(.62 + s * .13 * .82, .17 * .82 * a, z0), (.62 + s * .13, .17 * a, z1)], .002, "edelstahl", 4)
                b.tube([(.62 - .106, .17 * .82 * (-1 + i / 4), z0), (.62 + .106, .17 * .82 * (-1 + i / 4), z0)], .002, "edelstahl", 4)
            b.tube([(.41, 0, .945), (.50, 0, .92)], .008, "edelstahl", 8)
        return b

    def rad():
        b = MeshBuilder()
        reif(b, (0, 0, 0), r - .018, .018, "gummi", QUER, 48, 10)
        reif(b, (0, 0, 0), r - .038, .009, "edelstahl", QUER, 48, 6)
        rund(b, [(.010, -.05), (.018, -.045), (.018, -.03), (.011, -.026), (.011, .026), (.018, .03), (.018, .045), (.010, .05)], (0, 0, 0), "edelstahl", QUER, 16)
        for i in range(24):
            a, c = TAU * i / 24, TAU * i / 24 + (.28 if i % 4 < 2 else -.28)
            s = -1 if i % 2 else 1
            b.tube([(s * .03, .017 * math.cos(c), .017 * math.sin(c)), (0, (r - .042) * math.cos(a), (r - .042) * math.sin(a))], .0011, "edelstahl", 3)
        b.tube([(0, 0, r - .04), (0, 0, r - .075)], .003, "lack_schwarz", 6)
        return b
    o.fix(piece(f"fahrrad_{farbe}_{korb}", rahmen, 0), x, y, z)
    for c in (H1, V):
        n = o.move(piece("fahrrad_laufrad", rad, 0), x + c[0], y, z + c[2], ("kipp", 360), HALF)
        o.geraet("klang", n, x, y, z + .4, datei="ticken")


def radhaken(o, z):
    """Zwei gepolsterte Wandhaken für ein Fahrrad unter dem Oberrohr."""
    def f():
        b = MeshBuilder()
        for s in (-1, 1):
            b.box(s * .16 - .03, -.012, -.08, s * .16 + .03, 0, .06, "eiche")
            b.tube([(s * .16, 0, 0), (s * .16, -.30, -.01), (s * .16, -.345, .035)], .013, "gummi", 10)
        return b
    o.fix(piece("radhaken", f, .002), 0, 0, z, solid=False)


def tasten(o, x=0, y=-.22, z=0, m="lack_schwarz"):
    """Digitalpiano auf Scherenständer; ein angeschlagener Akkord klingt auf E."""
    n, p = 36, 1.10 / 36

    def f():
        b = MeshBuilder()
        b.box(-.62, -.16, .74, .62, .16, .80, m)
        b.box(-.62, .02, .80, .62, .16, .835, m)
        for i in range(6):
            rund(b, [(.010, 0), (.010, .010), (.007, .013)], (-.52 + i * .05, .09, .835), "edelstahl", None, 14)
        b.box(-.10, .055, .835, .12, .125, .838, "lack_petrol")
        for i in range(n):
            if i not in (14, 16, 18):
                b.box(-.55 + i * p + .0008, -.145, .80, -.55 + (i + 1) * p - .0008, .018, .816, "porzellan")
            if i % 7 in (0, 1, 3, 4, 5) and i < n - 1:
                b.box(-.55 + (i + 1) * p - .007, -.075, .816, -.55 + (i + 1) * p + .007, .018, .827, "lack_schwarz")
        for s in (-1, 1):
            b.tube([(-.42 * s, s * .035, .02), (.42 * s, s * .035, .73)], .016, "edelstahl", 10)
            b.tube([(s * .42, -.17, .02), (s * .42, .17, .02)], .016, "gummi", 10)
            b.tube([(s * .42, -.15, .73), (s * .42, .15, .73)], .013, "edelstahl", 10)
        b.box(-.20, .10, .838, .20, .112, .845, m)
        for s in (-1, 1):                                          # Notenheft
            b.add(_platte(.20, .28, .002, "papier"), Matrix.Translation((s * .101, .115, .985)) @ Matrix.Rotation(-.22, 4, "X"))
        return b

    def akkord():
        b = MeshBuilder()
        for i in (0, 2, 4):
            b.box(-2.5 * p + i * p + .0008, -.163, 0, -1.5 * p + i * p - .0008, 0, .016, "porzellan")
        return b
    o.fix(piece("digitalpiano_" + m, f, .0015), x, y, z)
    k = o.move(piece("akkord", akkord, .001), x - .55 + 16.5 * p, y + .018, z + .80, ("kipp", 3))
    o.geraet("klang", k, x, y, z + .9, datei="klavier")


def _platte(w, hh, d, m):
    b = MeshBuilder()
    b.box(-w / 2, -d, -hh / 2, w / 2, 0, hh / 2, m)
    return b


def leuchtschrift(o, txt, z, size=.34, farbe="leuchtrot", x=0):
    """Neonschrift mit Schalter: E am Kästchen darunter."""
    n = "neon_" + "".join(c for c in txt if c.isalnum())
    if n not in h.CACHE:
        h.CACHE[n] = h.text_mesh(txt, size, "milchglas", .004, "Pacifico")
        h.CACHE[n].name = n
    o.fix(h.CACHE[n], x, -.035, z, solid=False)

    def trafo():
        b = MeshBuilder()
        b.box(-.09, -.03, -.03, .09, 0, .03, "lack_schwarz")
        b.box(-.015, -.036, -.010, .015, -.03, .010, "lack_rot")
        b.tube([(.05, -.015, .03), (.05, -.015, .16)], .003, "gummi", 6)
        return b
    t = o.move(piece("neontrafo", trafo, .003), x, 0, z - size * .86, ("kipp", 3))
    o.geraet("leuchten", t, netz=n, mat=farbe)
    o.geraet("klang", t, x, 0, z, datei="klick")


def verstaerker(o, x=0, y=-.16, z=0):
    def f():
        b = MeshBuilder()
        b.box(-.24, -.13, .015, .24, .12, .43, "leder")
        b.box(-.215, -.136, .04, .215, -.129, .325, "k_grau")
        for i in range(17):
            b.box(-.213 + i * .0265, -.1375, .042, -.209 + i * .0265, -.136, .323, "leinwand")
        for i in range(11):
            b.box(-.213, -.1378, .045 + i * .0265, .213, -.1363, .048 + i * .0265, "leinwand")
        b.box(-.215, -.138, .345, .215, -.129, .41, "messing")
        for i in range(7):
            rund(b, [(.013, 0), (.013, .010), (.009, .016)], (-.17 + i * .05, -.138, .377), "lack_schwarz", VORN, 14)
        b.tube([(-.08, 0, .43), (-.07, 0, .455), (.07, 0, .455), (.08, 0, .43)], .010, "leder", 8)
        for sx in (-1, 1):
            for sy in (-.10, .09):
                b.lathe([(.016, 0), (.018, .015)], sx * .20, sy, "gummi", 12)
        b.sweep(rect(-.235, .02, .235, .425), [(0, 0), (0, .006), (-.012, .006), (-.012, 0)], front(-.13), "messing", closed=True)
        return b
    o.fix(piece("verstaerker", f, .003), x, y, z)


def gitarre(o, x=0, y=-.14, z=0, farbe="lack_rot"):
    """E-Gitarre auf Ständer."""
    def f():
        b = MeshBuilder()
        g = MeshBuilder()
        um = [(0, 0), (.09, .005), (.145, .06), (.15, .13), (.115, .20), (.115, .25), (.135, .30), (.125, .365), (.085, .385), (.05, .345), (.028, .33),
              (-.028, .33), (-.05, .355), (-.10, .40), (-.135, .375), (-.135, .30), (-.112, .25), (-.115, .19), (-.15, .13), (-.145, .06), (-.09, .005)]
        um = [tuple(p)[:2] for p in ki.smooth([(*p, 0) for p in um + um[:1]], 4)][:-1]
        g.prism(um, [], -.02, .02, front(), farbe)
        g.prism([(a * .62 + .03, c * .62 + .07) for a, c in um], [], .02, .0225, front(), "papier")
        g.box(-.026, -.034, .30, .026, -.010, .80, "eiche")
        g.box(-.027, -.039, .29, .027, -.034, .80, "eiche_dunkel")
        for i in range(17):
            zz = .80 - .50 * (1 - 2 ** (-i / 12)) * 1.62
            if zz > .30:
                g.box(-.027, -.0402, zz, .027, -.0385, zz + .0014, "edelstahl")
        g.prism([(-.028, .80), (.028, .80), (.045, .86), (.040, .95), (-.015, .97), (-.045, .90)], [], .006, .020, front(), farbe)
        for i in range(6):
            g.tube([(-.020 + i * .008, -.043, .10), (-.020 + i * .008, -.041, .80), (-.026 + i * .0104, -.022, .83 + i * .02)], .0006, "edelstahl", 3)
            rund(g, [(.003, 0), (.003, .008), (.006, .009), (.006, .012)], (-.026 + i * .0104, -.020, .83 + i * .02), "edelstahl", VORN, 8)
        for zz in (.15, .245):
            g.box(-.045, -.030, zz, .045, -.0225, zz + .035, "lack_schwarz")
        g.box(-.045, -.040, .085, .045, -.0225, .11, "edelstahl")
        for i in range(3):
            rund(g, [(.012, 0), (.012, .008), (.009, .012)], (.085, -.02, .06 + i * .032 - .01), "schriftgold", VORN, 14)
        b.add(g, Matrix.Translation((0, -.015, .13)) @ Matrix.Rotation(-.16, 4, "X"))
        for s in (-1, 1):
            b.tube([(s * .14, -.15, .008), (s * .05, .0, .13), (0, .06, .30)], .008, "lack_schwarz", 8)
            b.tube([(s * .07, -.02, .10), (s * .07, -.085, .095), (s * .07, -.095, .12)], .007, "gummi", 8)
        b.tube([(0, .20, .008), (0, .06, .30), (0, .085, .62)], .008, "lack_schwarz", 8)
        b.tube([(-.05, .035, .63), (-.045, .085, .62), (.045, .085, .62), (.05, .035, .63)], .007, "gummi", 8)
        return b
    o.fix(piece("egitarre_" + farbe, f, 0), x, y, z)


def waeschestaender(o, seed=0, l=1.0):
    """Wäscheständer mit Hemden, Socken und Tüchern."""
    def f():
        b, r, z = MeshBuilder(), random.Random(seed), .94
        for s in (-1, 1):
            b.tube([(s * l / 2, -.24, 0), (s * l / 2, .22, z)], .009, "lack_weiss", 8)
            b.tube([(s * l / 2, .24, 0), (s * l / 2, -.22, z)], .009, "lack_weiss", 8)
        for y in (-.24, .24):
            b.tube([(-l / 2, y, .006), (l / 2, y, .006)], .009, "lack_weiss", 8)
        ys = [-.24 + .08 * i for i in range(7)]
        for y in ys:
            b.tube([(-l / 2, y, z), (l / 2, y, z)], .0035, "edelstahl", 6)
        for s in (-1, 1):
            b.tube([(s * l / 2, -.25, z), (s * l / 2, .25, z)], .008, "lack_weiss", 8)

        def tuch(x, y, w, lang, m, k):
            def g(u, v):
                t = (v - .45) * lang
                n = .010 * math.sin(u * 14 + k) * min(1, abs(t) * 6)
                return x + (u - .5) * w * (1 - .06 * min(1, abs(t) * 3)), y + (-.007 if t < 0 else .007) + n * .6, z + .005 - abs(t) - .004 * math.sin(u * 9 + k)
            mo.cloth(b, g, 16, 14, m)
        for x, y, w, lang, m in ((-.22, ys[0], .46, 1.05, "stoff_taube"), (.24, ys[0], .34, .80, "stoff_weiss"), (-.12, ys[2], .62, 1.15, "stoff_gelb"), (.32, ys[3], .24, .72, "stoff_ziegel"),
                                 (-.28, ys[4], .36, .92, "stoff_weiss"), (.17, ys[5], .48, 1.10, "stoff_salbei"), (-.30, ys[6], .28, .66, "stoff_sterne")):
            tuch(x, y, w, lang, m, r.random() * 6)
        for i in range(5):                                         # Socken
            tuch(.10 + i * .075, ys[6], .055, .34, ("stoff_ziegel", "stoff_ziegel", "stoff_senf", "stoff_senf", "stoff_taube")[i], i)
        return b
    o.fix(piece(f"waeschestaender_{seed}_{l}", f, 0), solid=True)


# ---- Plakate ----------------------------------------------------------------------------------------------------
def plakat(o, art, z, w=.5, hh=.7, x=0, rahmen=None, kipp=0.0):
    """Plakat aus flachen Farbflächen. art: sonne, kreise, welle, berge, festival, mond, blatt, kakteen."""
    def f():
        b, X, Z, n = MeshBuilder(), w / 2, hh / 2, [0]

        def fl(p, m):
            """Fläche auf das Blatt beschneiden und eine Lage höher setzen."""
            n[0] += 1
            for ax, lim, s in ((0, -X, 1), (0, X, -1), (1, -Z, 1), (1, Z, -1)):
                q = []
                for a, c in zip(p, p[1:] + p[:1]):
                    ia, ic = s * (a[ax] - lim) >= 0, s * (c[ax] - lim) >= 0
                    if ia:
                        q.append(a)
                    if ia != ic:
                        t = (lim - a[ax]) / (c[ax] - a[ax])
                        q.append((a[0] + t * (c[0] - a[0]), a[1] + t * (c[1] - a[1])))
                p = q
                if len(p) < 3:
                    return
            b.face([(a, -.0016 - n[0] * .0005, c) for a, c in p], m, False, True)
        kr = lambda cx, cz, q, k=48: [(cx + q * math.cos(TAU * i / k), cz + q * math.sin(TAU * i / k)) for i in range(k)]
        re = lambda a, c, d, g: [(a, c), (d, c), (d, g), (a, g)]
        b.box(-X, -.0012, -Z, X, 0, Z, "papier")
        if art == "sonne":
            fl(re(-X, -Z, X, Z), "k_nacht")
            for i, m in enumerate(("k_ziegel", "k_ziegel_hell", "k_senf", "lack_gelb", "k_creme")):
                fl(kr(0, .04, w * (.46 - .078 * i)), m)
            fl(re(-X, -Z, X, -.10), "lack_petrol")
            for i in range(9):
                q = w * (.42 - i * .036)
                fl(re(-q, -.125 - i * .026, q, -.117 - i * .026), ("k_senf", "k_ziegel_hell")[i % 2])
        elif art == "kreise":
            fl(re(-X, -Z, X, Z), "k_creme")
            fl(kr(-w * .12, hh * .16, w * .32), "lack_rot")
            fl(re(-X * .2, -Z * .75, X * .65, Z * .05), "lack_blau")
            fl(kr(w * .22, -hh * .05, w * .20), "lack_gelb")
            fl([(-X * .8, -Z * .8), (X * .1, -Z * .8), (-X * .8, -Z * .05)], "lack_schwarz")
            for i in range(6):
                fl(re(X * .1, Z * (.42 + i * .075), X * .85, Z * (.45 + i * .075)), "lack_schwarz")
        elif art == "welle":
            fl(re(-X, -Z, X, Z), "k_creme")
            fl(kr(w * .18, hh * .22, w * .17), "lack_rot")
            for i, m in enumerate(("k_nebel", "k_taube", "lack_petrol", "k_nacht")):
                zz = hh * (.06 - i * .13)
                p = [(-X + w * t / 24, zz + hh * .045 * math.sin(t / 24 * 9 + i * 1.7)) for t in range(25)]
                fl_ = p + [(X, -Z), (-X, -Z)]
                for a, c in zip(p, p[1:]):                         # streifenweise, damit jede Fläche konvex bleibt
                    n[0] -= 1
                    fl([a, c, (c[0], -Z), (a[0], -Z)], m)
                n[0] += 1
        elif art == "berge":
            fl(re(-X, -Z, X, Z), "k_senf")
            fl(kr(-w * .16, hh * .20, w * .15), "k_creme")
            for i, (m, p) in enumerate((("k_ziegel_hell", (-.2, .16)), ("k_ziegel", (.22, .06)), ("k_taube", (-.28, -.06)), ("k_nacht", (.12, -.17)))):
                fl([(w * p[0] - w * .62, -Z), (w * p[0] + w * .62, -Z), (w * p[0], hh * p[1])], m)
            fl(re(-X, -Z, X, -Z + hh * .12), "k_creme")
        elif art == "festival":
            fl(re(-X, -Z, X, Z), "lack_rosa")
            for i in range(24):
                a, c = TAU * i / 24, TAU * (i + .5) / 24
                n[0] -= 1 if i else 0
                fl([(0, 0), (w * math.cos(a) * 1.3, w * math.sin(a) * 1.3), (w * math.cos(c) * 1.3, w * math.sin(c) * 1.3)], "k_creme")
            fl(kr(0, .02, w * .26), "lack_petrol")
            fl(kr(0, .02, w * .10), "lack_gelb")
            fl(kr(0, .02, w * .016), "lack_schwarz")
            fl(re(-X, Z - hh * .17, X, Z), "lack_petrol")
            fl(re(-X, -Z, X, -Z + hh * .19), "lack_petrol")
        elif art == "mond":
            fl(re(-X, -Z, X, Z), "lack_schwarz")
            for i in range(8):
                a = i / 7
                cx, cz = X * .60 * math.cos(math.pi * (1 - a)), hh * .13 * math.sin(math.pi * a) + hh * .1
                fl(kr(cx, cz, w * .062, 28), "k_creme")
                fl(kr(cx + (a - .5) * w * .20, cz, w * .064, 28), "lack_schwarz" if i not in (3, 4) else "k_creme")
            fl(kr(0, -hh * .16, w * .22), "k_senf")
            fl(kr(w * .07, -hh * .14, w * .19), "lack_schwarz")
        elif art == "blatt":
            fl(re(-X, -Z, X, Z), "k_creme")
            for i in range(7):
                for s in (-1, 1):
                    zz = -Z * .55 + i * hh * .115
                    l = w * (.40 - i * .035)
                    fl([(0, zz), (s * l * .35, zz + hh * .005), (s * l * .8, zz + hh * .05), (s * l, zz + hh * .13), (s * l * .55, zz + hh * .115), (s * l * .18, zz + hh * .07)], "k_salbei_dunkel" if (i + (s > 0)) % 2 else "k_salbei")
            fl(re(-.004, -Z * .85, .004, Z * .78), "k_salbei_dunkel")
        elif art == "kakteen":
            fl(re(-X, -Z, X, Z), "k_ziegel_hell")
            fl(kr(0, hh * .12, w * .34), "k_creme")
            for cx, zz, b_, l in ((0, -Z * .7, .062, hh * .62), (-w * .20, -Z * .35, .035, hh * .22), (w * .20, -Z * .20, .035, hh * .24)):
                fl(re(cx - b_, zz, cx + b_, zz + l), "k_salbei_dunkel")
                fl(kr(cx, zz + l, b_, 24), "k_salbei_dunkel")
            for s, zz in ((-1, -Z * .35), (1, -Z * .20)):
                fl(re(min(0, s * w * .20 + s * .035), zz, max(0, s * w * .20 + s * .035), zz + .06), "k_salbei_dunkel")
            fl(re(-X, -Z, X, -Z * .68), "k_senf")
        if rahmen:
            b.sweep(rect(-X, -Z, X, Z), [(0, 0), (0, .020), (-.018, .020), (-.018, 0)], front(), rahmen, closed=True)
        else:
            for sx in (-1, 1):                                     # Klebestreifen
                for sz in (-1, 1):
                    q = MeshBuilder()
                    q.box(-.03, -.0095, -.009, .03, -.009, .009, "k_creme")
                    b.add(q, Matrix.Translation((sx * (X - .012), 0, sz * (Z - .012))) @ Matrix.Rotation(-sx * sz * .75, 4, "Y"))
        if kipp:
            k = MeshBuilder()
            k.add(b, Matrix.Rotation(kipp, 4, "Y"))
            return k
        return b
    o.fix(piece(f"plakat_{art}_{w}_{hh}_{rahmen}_{kipp}", f, 0), x, 0, z, solid=False)
    if art == "festival":
        schrift(o, "LES NUITS", w * .19, "k_creme", x, -.012, z + hh * .415, "BebasNeue")
        schrift(o, "DU QUAI · 2026", w * .13, "lack_gelb", x, -.012, z - hh * .405, "BebasNeue")
    elif art == "mond":
        schrift(o, "Ciné-Club", w * .17, "k_senf", x, -.012, z + hh * .38, "Limelight")
    elif art == "berge":
        schrift(o, "ALPES", w * .14, "k_nacht", x, -.012, z - hh * .44, "BebasNeue")


def putzplan(o, z=1.5, x=0):
    """Weiße Tafel mit dem Putzplan der WG."""
    def f():
        b = MeshBuilder()
        b.box(-.30, -.010, -.21, .30, 0, .21, "porzellan")
        b.sweep(rect(-.30, -.21, .30, .21), [(0, 0), (0, .014), (-.012, .014), (-.012, 0)], front(), "edelstahl", closed=True)
        b.box(-.2, -.05, -.225, .2, 0, -.215, "edelstahl")
        for i in range(5):
            b.box(-.27, -.0106, .10 - i * .062, .27, -.010, .1015 - i * .062, "k_grau")
        for xx in (-.10, .025, .15):
            b.box(xx, -.0106, -.18, xx + .0015, -.010, .13, "k_grau")
        r = random.Random(3)
        for i in range(4):
            for j in range(4):
                xx, zz = -.26 + (0 if j == 0 else .045) + j * .125, .055 - i * .062
                if j == 0:
                    pts = [(xx + k * .012, -.0108, zz + r.uniform(-.008, .012)) for k in range(11)]
                    b.tube(pts, .0012, ("lack_blau", "lack_rot", "lack_gruen", "lack_schwarz")[i], 4)
                elif (i + j) % 3:
                    b.tube([(xx, -.0108, zz + .006), (xx + .012, -.0108, zz - .010), (xx + .036, -.0108, zz + .022)], .0016, "lack_gruen", 4)
                else:
                    b.tube([(xx, -.0108, zz - .01), (xx + .03, -.0108, zz + .02)], .0016, "lack_rot", 4)
                    b.tube([(xx, -.0108, zz + .02), (xx + .03, -.0108, zz - .01)], .0016, "lack_rot", 4)
        for i, m in enumerate(("lack_blau", "lack_rot", "lack_gruen")):
            q = MeshBuilder()
            q.lathe([(.007, 0), (.007, .09), (.0075, .09), (.0075, .12)], 0, 0, m, 10)
            b.add(q, Matrix.Translation((-.15 + i * .13, -.03, -.207)) @ QUER)
        return b
    o.fix(piece("putzplan", f, 0), x, 0, z, solid=False)
    schrift(o, "PUTZPLAN", .055, "lack_blau", x, -.011, z + .155, "BebasNeue")


def skateboard(o, x=0, y=0, z=0, rot=0.0):
    def f():
        b = MeshBuilder()
        ringe = []
        for i in range(21):
            t = i / 20 * 2 - 1
            br = .10 * (1 - abs(t) ** 7) ** .5 + .004
            zz = .095 + (.045 * max(0, abs(t) - .68) / .32 * 1.1)
            ringe.append([(t * .39, y_, zz + q) for y_, q in ((-br, 0), (-br, .010), (br, .010), (br, 0))])
        for a, c in zip(ringe, ringe[1:]):
            b.face([a[0], c[0], c[3], a[3]], "k_ziegel_hell", True)
            b.face([a[1], a[2], c[2], c[1]], "gummi", True)
            b.face([a[0], a[1], c[1], c[0]], "kiefer", True)
            b.face([a[3], c[3], c[2], a[2]], "kiefer", True)
        b.face(ringe[0], "kiefer")
        b.face(ringe[-1][::-1], "kiefer")
        for xx in (-.22, .22):
            b.box(xx - .035, -.03, .085, xx + .035, .03, .096, "edelstahl")
            b.box(xx - .02, -.02, .045, xx + .02, .02, .086, "edelstahl")
            b.tube([(xx, -.085, .028), (xx, .085, .028)], .008, "edelstahl", 8)
            for s in (-1, 1):
                rund(b, [(.010, -.018), (.026, -.016), (.028, 0), (.026, .016), (.010, .018)], (xx, s * .085, .028), "k_creme", VORN, 18)
        return b
    lose(o, piece("skateboard", f, 0), x, y, z, rot, 2.2)


def stadtmodell(o, x=0, y=0, z=0, w=.80, d=.55, seed=1):
    """Architekturmodell aus weißer Pappe auf einer Korkplatte."""
    def f():
        b, r = MeshBuilder(), random.Random(seed)
        b.box(-w / 2, -d / 2, 0, w / 2, d / 2, .018, "kork")
        b.box(-w / 2 + .01, -.045, .018, w / 2 - .01, .025, .020, "k_nebel")
        b.box(-.04, -d / 2 + .01, .018, .03, d / 2 - .01, .0205, "k_nebel")
        for i in range(6):
            for j in range(4):
                cx, cy = -w / 2 + .08 + i * (w - .16) / 5, -d / 2 + .07 + j * (d - .14) / 3
                if abs(cx) < .07 or abs(cy + .01) < .06:
                    continue
                a, c, hh = r.uniform(.035, .055), r.uniform(.035, .055), r.uniform(.05, .17)
                m = "papier" if (i, j) != (4, 3) else "k_ziegel_hell"
                b.box(cx - a, cy - c, .018, cx + a, cy + c, .018 + hh, m)
                if r.random() < .5:
                    b.prism([(cy - c - .003, .018 + hh), (cy + c + .003, .018 + hh), (cy, .018 + hh + c * .9)], [], cx - a - .003, cx + a + .003, side(), m)
                else:
                    b.box(cx - a * .5, cy - c * .4, .018 + hh, cx + a * .3, cy + c * .4, .03 + hh, m)
                for k in range(int(hh / .028)):
                    for q in (-.6, -.2, .2, .6):
                        b.box(cx + a * q - .004, cy - c - .0008, .030 + k * .026, cx + a * q + .004, cy - c, .042 + k * .026, "k_taube")
        for i in range(14):
            xx = -w / 2 + .05 + i * .055
            for yy in (-.055, .035):
                b.lathe([(.0015, .018), (.0015, .034)], xx, yy, "eiche", 6)
                rund(b, [(.002, -.014), (.010, -.008), (.013, 0), (.010, .009), (.002, .014)], (xx, yy, .044), "k_salbei", None, 10)
        return b
    o.fix(piece(f"stadtmodell_{w}_{seed}", f, 0), x, y, z, solid=False)


def zimmerpflanzen(o, plaetze):
    """plaetze = [(Art, x, y, z, Skala der Pflanze)]"""
    for art, x, y, z in plaetze:
        o.p("blume:" + art, x, y, z, (x * 777) % 360, solid=False)


def getraenkekiste(o, x=0, y=0, z=0, m="lack_gruen", rot=0.0, flaschen=11, seed=0):
    """Kasten Limonade mit Flaschen."""
    def f():
        b, r = MeshBuilder(), random.Random(seed)
        for q in ((-.20, -.15, .20, -.138), (-.20, .138, .20, .15), (-.20, -.138, -.188, .138), (.188, -.138, .20, .138)):
            for a, c in ((0, .13), (.185, .235)):
                b.box(q[0], q[1], a, q[2], q[3], c, m)
        for sx in (-1, 1):
            for sy in (-1, 1):
                b.box(sx * .194 - .008, sy * .144 - .008, .13, sx * .194 + .008, sy * .144 + .008, .185, m)
        b.box(-.19, -.14, .004, .19, .14, .012, m)
        pl = [(i, j) for i in range(4) for j in range(3)]
        for i, j in r.sample(pl, flaschen):
            xx, yy = -.141 + i * .094, -.092 + j * .092
            b.lathe([(.030, .012), (.032, .018), (.032, .15), (.026, .18), (.012, .215), (.011, .265)], xx, yy, "wasserpflanze", 14)
            b.lathe([(.0145, .262), (.0145, .270), (.012, .273)], xx, yy, ("lack_rot", "schriftgold")[(i + j) % 2], 12)
        return b
    lose(o, piece(f"getraenkekiste_{m}_{seed}_{flaschen}", f, .0015), x, y, z, rot, 7)


# ---- Schriftsteller -------------------------------------------------------------------------------------------------
def balken(R, us, mat="eiche_dunkel", b_=.13, t_=.12):
    """Sichtbare Deckenbalken von der Straßenwand nach hinten."""
    E, (u0, y0, u1, y1) = R.E, R.r
    for u in us:
        def f():
            b = MeshBuilder()
            b.box(-b_ / 2, 0, -t_, b_ / 2, y1 - y0 - .016, .004, mat)
            return b
        E.H.z(piece(f"balken_{y1 - y0:.2f}_{b_}_{t_}_{mat}", f, .012), E.x(u), y0 + .008, E.zt, 0)


def knaeuel(o, x, y, z=0, seed=0, r=.035):
    """Zerknülltes Blatt Papier, greifbar."""
    def f():
        from mathutils import noise
        b, rs = MeshBuilder(), []
        for j in range(9):
            a = -HALF + math.pi * j / 8
            ring = []
            for i in range(12):
                w = TAU * i / 12
                p = Vector((math.cos(a) * math.cos(w), math.cos(a) * math.sin(w), math.sin(a)))
                q = r * (.86 + .55 * noise.noise(p * 2.6 + Vector((seed, 0, 0))) + .30 * noise.noise(p * 6 + Vector((0, seed, 0))))
                p = p * max(q, r * .4)
                ring.append((p.x, p.y, max(p.z, -r * .55)))
            rs.append(ring)
        zz = min(p[2] for g in rs for p in g)
        rs = [[(p[0], p[1], p[2] - zz) for p in g] for g in rs]
        n = len(rs[0])
        for a, c in zip(rs, rs[1:]):
            for k in range(n):
                b.face([a[k], a[(k + 1) % n], c[(k + 1) % n], c[k]], "papier")
        return b
    lose(o, piece(f"knaeuel_{seed}", f, 0), x, y, z, seed * 1.3, .1)


def papierkorb(o, x=0, y=0, z=0, voll=True):
    """Drahtkorb mit zerknüllten Seiten."""
    def f():
        b = MeshBuilder()
        for zz, r in ((.004, .115), (.15, .132), (.31, .150)):
            reif(b, (0, 0, zz), r, .004, "lack_schwarz", None, 28, 6)
        for i in range(28):
            a, c = TAU * i / 28, TAU * (i + 2) / 28
            for p, q in ((a, c), (c, a)):
                b.tube([(.115 * math.cos(p), .115 * math.sin(p), .004), (.150 * math.cos(q), .150 * math.sin(q), .31)], .0014, "lack_schwarz", 4)
        b.lathe([(.114, 0), (.114, .003)], 0, 0, "lack_schwarz", 28)
        return b
    o.fix(piece("papierkorb", f, 0), x, y, z)
    if voll:
        for i, (a, c, zz) in enumerate(((.05, .0, .006), (-.045, .035, .006), (-.03, -.055, .006), (.02, .02, .075), (-.02, -.02, .13))):
            k = piece(f"knaeuel_{i + 20}", lambda: _ball(i + 20), 0)
            o.fix(k, x + a, y + c, z + zz, i * 1.1, solid=False)


def _ball(seed, r=.042):
    from mathutils import noise
    b, rs = MeshBuilder(), []
    for j in range(8):
        a = -HALF + math.pi * j / 7
        rs.append([tuple(Vector((math.cos(a) * math.cos(w), math.cos(a) * math.sin(w), math.sin(a))) * r * (.9 + .6 * noise.noise(Vector((math.cos(w) * 2 + seed, math.sin(w) * 2, a * 2)))) + Vector((0, 0, r))) for w in [TAU * i / 11 for i in range(11)]])
    for a, c in zip(rs, rs[1:]):
        for k in range(11):
            b.face([a[k], a[(k + 1) % 11], c[(k + 1) % 11], c[k]], "papier")
    return b


def manuskript(o, x, y, z, dick=.045, rot=0.0, titel="ROMAN"):
    """Papierstapel mit Titelblatt, greifbar."""
    def f():
        b, r = MeshBuilder(), random.Random(3)
        n = 9
        for i in range(n):
            a, c = r.uniform(-.004, .004), r.uniform(-.004, .004)
            b.box(-.105 + a, -.148 + c, dick * i / n, .105 + a, .148 + c, dick * (i + .93) / n, "papier")
        for j, (w, zz) in enumerate(((.06, .05), (.085, .02), (.03, -.10))):
            b.box(-w, zz, dick, w, zz + .008, dick + .0005, "lack_schwarz")
        b.tube([(-.03, -.03, dick + .001), (.0, -.045, dick + .001), (.05, -.032, dick + .001)], .0015, "lack_rot", 4)
        return b
    lose(o, piece(f"manuskript_{dick}", f, 0), x, y, z, rot, 1.5)


def brennholz(o, x=0, y=0, z=0, w=.62, hh=.55, seed=1):
    """Schmiedeeiserner Korb mit Scheiten."""
    def f():
        b, r = MeshBuilder(), random.Random(seed)
        for s in (-1, 1):
            for yy in (-.15, .15):
                b.tube([(s * w / 2, yy, 0), (s * w / 2, yy, hh)], .009, "schmiedeeisen", 8)
            b.tube([(s * w / 2, -.15, hh), (s * w / 2, .15, hh)], .009, "schmiedeeisen", 8)
            b.tube([(s * w / 2, -.15, .06), (s * w / 2, .15, .06)], .009, "schmiedeeisen", 8)
        for yy in (-.15, .15):
            b.tube([(-w / 2, yy, .06), (w / 2, yy, .06)], .009, "schmiedeeisen", 8)
        zz, reihe_ = .072, 0
        while zz < hh - .06:
            xx = -w / 2 + .065 + (reihe_ % 2) * .035
            while xx < w / 2 - .05:
                q, rad, a0 = MeshBuilder(), r.uniform(.040, .050), r.uniform(0, 6)
                p = [(rad * math.cos(a) * r.uniform(.92, 1.05), rad * math.sin(a) * r.uniform(.92, 1.05)) for a in [TAU * k / 11 for k in range(11 if r.random() < .5 else 7)]]
                l = r.uniform(.15, .175)
                q.prism(p, [], -l, l, lambda u, v, d: (u, d, v), "kiefer", "kiefer", "rundholz" if r.random() < .3 else "eiche_dunkel")
                b.add(q, Matrix.Translation((xx, r.uniform(-.01, .01), zz + .045)) @ Matrix.Rotation(a0, 4, "Y"))
                xx += .098
            zz += .086
            reihe_ += 1
        return b
    o.fix(piece(f"brennholz_{w}_{hh}_{seed}", f, 0), x, y, z)


def _zylinder(b, x, y, z0, z1, r, m, n=24):
    b.lathe([(r, z0), (r, z1)], x, y, m, n)


def _rohrstueck(oben):
    b = MeshBuilder()
    b.lathe([(.108, 2.30), (.112, 2.305), (.112, 2.33), (.104, 2.335), (.104, oben - .014), (.15, oben - .012), (.15, oben)], 0, 0, "schmiedeeisen", 32)
    return b


def glas(o, x, y, z, inhalt="lack_ocker", hoch=.09, r=.036):
    """Trinkglas, halb gefüllt, greifbar."""
    def f():
        b = MeshBuilder()
        b.lathe([(r * .88, 0), (r, hoch), (r - .003, hoch), (r * .84, .010), (.0005, .009)], 0, 0, "glas", 24)
        if inhalt:
            b.lathe([(r * .83, .011), (r * .90, hoch * .45), (.0005, hoch * .45 + .0004)], 0, 0, inhalt, 24)
        return b
    lose(o, piece(f"glas_{inhalt}_{hoch}_{r}", f, 0), x, y, z, 0, .2)


def tasse(o, x, y, z, m="porzellan", rot=0.0, kaffee=True):
    def f():
        b = MeshBuilder()
        b.lathe([(.026, 0), (.030, .004), (.040, .03), (.041, .085), (.038, .085), (.037, .032), (.026, .008), (.0005, .007)], 0, 0, m, 26)
        if kaffee:
            b.lathe([(.0372, .066), (.0374, .068), (.0005, .0682)], 0, 0, "eiche_dunkel", 26)
        b.tube([(.039, 0, .070), (.062, 0, .070), (.070, 0, .048), (.058, 0, .026), (.038, 0, .024)], .005, m, 8)
        return b
    lose(o, piece(f"tasse_{m}_{kaffee}", f, 0), x, y, z, rot, .3)


# ---- Uhren ----------------------------------------------------------------------------------------------------------------
def zeiger(o, x, y, z, l1, l2, mat="lack_schwarz", vor=0.0, h1=10, m1=9):
    """Uhrzeiger: Der große macht auf E eine ganze Runde (Ticken), der kleine steht."""
    a1, a2 = TAU * ((h1 % 12) + m1 / 60) / 12, TAU * m1 / 60

    def nadel(l, w, a):
        b = MeshBuilder()
        q = [(-w, -l * .18), (w, -l * .18), (w * 1.1, l * .55), (0, l), (-w * 1.1, l * .55)]
        c, s = math.cos(a), math.sin(a)
        b.prism([(-(p * c + v * s), v * c - p * s) for p, v in q], [], -.0012, .0012, side(), mat)      # Ebene x = Wandnormale
        return b
    k = f"{l1 * 1000:.0f}_{l2 * 1000:.0f}_{mat}_{h1}_{m1}"
    o.fix(piece("zeiger_k_" + k, lambda: nadel(l1, l1 * .07, a1), 0), x, y, z, HALF, solid=False)

    def gross():
        b = nadel(l2, l2 * .04, a2)
        rund(b, [(l2 * .07, -.003), (l2 * .07, .003)], (0, 0, 0), mat, QUER, 12)
        return b
    n = o.move(piece("zeiger_g_" + k, gross, 0), x, y - .005, z, ("kipp", 360), HALF)
    o.geraet("klang", n, x, y, z, datei="ticken")
    return n


def zifferblatt(b, r, mat="papier", strich="lack_schwarz", y=0.0, minuten=True):
    """Zifferblatt um den Ursprung, Fläche bei y nach vorn."""
    b.prism(kreis(r, 48), [], -y, -y + .003, front(), mat)
    for i in range(60 if minuten else 12):
        fuenf = i % 5 == 0 or not minuten
        a = TAU * i / (60 if minuten else 12)
        w, l = (r * .022 if i % 15 or not minuten else r * .034, r * .17) if fuenf else (r * .007, r * .07)
        P = lambda u, v, a=a: (math.sin(a) * v + math.cos(a) * u, math.cos(a) * v - math.sin(a) * u)
        b.prism([P(-w, r * .93 - l), P(w, r * .93 - l), P(w, r * .93), P(-w, r * .93)], [], -y + .003, -y + .0036, front(), strich)


def wanduhr(o, x, z, art="rund", r=.15, holz="eiche_dunkel", blatt="papier", h1=10, m1=9):
    """Wanduhr mit drehbarem Zeiger. art: rund, achteck, sonne, emaille, brett."""
    def f():
        b = MeshBuilder()
        if art == "rund":
            zifferblatt(b, r, blatt, y=-.030)
            k = [(r + .036, 0), (r + .038, .012), (r + .026, .030), (r + .016, .046), (r + .002, .046), (r - .004, .030)]
            for (a, y0), (c, y1) in zip(k, k[1:]):
                for i in range(48):
                    p, q = TAU * i / 48, TAU * (i + 1) / 48
                    b.face([(a * math.cos(p), -y0, a * math.sin(p)), (a * math.cos(q), -y0, a * math.sin(q)), (c * math.cos(q), -y1, c * math.sin(q)), (c * math.cos(p), -y1, c * math.sin(p))], holz, True, True)
        elif art == "achteck":
            um = kreis((r + .055) / math.cos(math.pi / 8), 8, math.pi / 8)
            b.prism(um, [], 0, .035, front(), holz)
            b.sweep(um, [(0, .035), (.012, .042), (.026, .035)], front(), holz, closed=True)
            zifferblatt(b, r, blatt, y=-.037)
            reif(b, (0, -.040, 0), r + .004, .007, "messing", VORN, 48, 8)
        elif art == "sonne":
            for i in range(32):
                a, l = TAU * i / 32, r * (2.3 if i % 2 else 1.75)
                P = lambda u, v, a=a: (math.sin(a) * v + math.cos(a) * u, math.cos(a) * v - math.sin(a) * u)
                b.prism([P(-r * .075, r * .9), P(r * .075, r * .9), P(r * .02, l), P(-r * .02, l)], [], .004 + .004 * (i % 2), .010 + .004 * (i % 2), front(), "schriftgold")
            b.prism(kreis(r + .012, 40), [], 0, .022, front(), "schriftgold")
            zifferblatt(b, r, blatt, y=-.023, minuten=False)
        elif art == "emaille":
            b.prism(kreis(r + .012, 48), [], 0, .030, front(), "lack_petrol")
            zifferblatt(b, r - .002, "porzellan", y=-.031)
            reif(b, (0, -.032, 0), r + .006, .008, "edelstahl", VORN, 48, 8)
        else:                                                          # brett: geschnitztes Schild
            um = [(-r * .55, -r * 1.75), (r * .55, -r * 1.75), (r * .75, -r * 1.25), (r * 1.25, -r * 1.1), (r * 1.3, r * .7), (r * .9, r * 1.05), (r * .35, r * 1.25), (0, r * 1.75),
                  (-r * .35, r * 1.25), (-r * .9, r * 1.05), (-r * 1.3, r * .7), (-r * 1.25, -r * 1.1), (-r * .75, -r * 1.25)]
            um = [tuple(p)[:2] for p in ki.smooth([(*p, 0) for p in um + um[:1]], 5)][:-1]
            b.prism(um, [], 0, .026, front(), "k_creme")
            b.sweep(um, [(0, .022), (0, .032), (.012, .032), (.014, .022)], front(), holz, closed=True)
            for s in (-1, 1):
                for zz in (-1.35, 1.25):
                    rund(b, [(.001, 0), (r * .13, .001), (r * .10, .006), (.001, .008)], (s * r * .38 * (1 if zz < 0 else .4), -.026, zz * r), "k_ziegel", VORN, 12)
                    rund(b, [(.001, 0), (r * .07, .001), (.001, .009)], (s * r * .15, -.026, zz * r - .01), "k_salbei_dunkel", VORN, 10)
            zifferblatt(b, r, blatt, y=-.027)
        return b
    o.fix(piece(f"wanduhr_{art}_{r}_{holz}_{blatt}", f, 0), x, 0, z, solid=False)
    vor = dict(rund=.034, achteck=.042, sonne=.027, emaille=.036, brett=.032)[art]
    zeiger(o, x, -vor - .003, z, r * .52, r * .80, "lack_schwarz" if blatt != "lack_schwarz" else "schriftgold", 0, h1, m1)


def regulator(o, x, z, m="eiche_dunkel"):
    """Pendeluhr im Glaskasten (0,46 x 1,05 m): Tür geht auf, Pendel schwingt auf E, der Schlag ertönt beim Aufziehen (Tür)."""
    def kasten():
        b, w, hh, d, t_ = MeshBuilder(), .46, .86, .17, .018
        b.box(-w / 2, -d, -hh / 2, -w / 2 + t_, 0, hh / 2, m)
        b.box(w / 2 - t_, -d, -hh / 2, w / 2, 0, hh / 2, m)
        b.box(-w / 2, -d, -hh / 2, w / 2, 0, -hh / 2 + t_, m)
        b.box(-w / 2, -d, hh / 2 - t_, w / 2, 0, hh / 2, m)
        b.box(-w / 2 + t_, -.012, -hh / 2 + t_, w / 2 - t_, 0, hh / 2 - t_, "k_creme")
        b.sweep([(w / 2, 0), (w / 2, -d), (-w / 2, -d), (-w / 2, 0)], [(0, hh / 2), (-.02, hh / 2 + .01), (-.035, hh / 2 + .035), (-.035, hh / 2 + .05), (0, hh / 2 + .05)], plan(), m)
        b.box(-w / 2 - .03, -d - .03, hh / 2 + .035, w / 2 + .03, 0, hh / 2 + .05, m)
        b.prism([(-.19, 0), (.19, 0), (.15, .05), (.07, .07), (0, .13), (-.07, .07), (-.15, .05)], [], .06, .085, lambda u, v, q: (u, -q, hh / 2 + .05 + v), m)
        b.sweep([(w / 2, 0), (w / 2, -d), (-w / 2, -d), (-w / 2, 0)], [(0, -hh / 2 + .004), (-.02, -hh / 2 - .005), (-.02, -hh / 2 - .025), (0, -hh / 2 - .03)], plan(), m)
        b.prism([(-.15, 0), (.15, 0), (.05, -.08), (-.05, -.08)], [], .02, .13, lambda u, v, q: (u, -q, -hh / 2 - .025 + v), m)
        for s in (-1, 1):
            b.lathe([(.013, -hh / 2 + .02), (.013, -hh / 2 + .06), (.009, -hh / 2 + .08), (.012, 0), (.009, hh / 2 - .08), (.013, hh / 2 - .06), (.013, hh / 2 - .02)], s * (w / 2 - .012), -d - .006, m, 14)
            rund(b, [(.001, -.02), (.016, -.01), (.010, .01), (.004, .035), (.001, .04)], (s * .20, -d + .02, hh / 2 + .07), "messing", None, 12)
        k = MeshBuilder()
        zifferblatt(k, .115, "porzellan", y=-.055)
        k.prism(kreis(.125, 40), [], .012, .055, front(), "messing")
        b.add(k, Matrix.Translation((0, 0, .235)))
        return b

    def pendel():
        b = MeshBuilder()
        b.box(-.0015, -.006, -.33, .0015, .006, 0, "eiche")
        rund(b, [(.001, -.010), (.03, -.009), (.052, -.002), (.052, .002), (.03, .009), (.001, .010)], (0, 0, -.36), "messing", QUER, 32)
        return b

    def tuer():
        b, w, a, c = MeshBuilder(), .424, -.408, .408
        b.sweep(rect(0, a, w, c), [(0, 0), (0, .016), (.030, .016), (.030, 0)], front(), m, closed=True)
        b.box(.028, -.008, a + .028, w - .028, -.005, c - .028, "glas")
        rund(b, [(.004, 0), (.004, .010), (.010, .014), (.008, .022), (.001, .024)], (w - .014, -.016, 0), "messing", VORN, 12)
        return b
    o.fix(piece("regulator_" + m, kasten, .002), x, 0, z)
    zeiger(o, x, -.062, z + .235, .062, .094)
    o.move(piece("regulatorpendel", pendel, 0), x, -.10, z + .105, ("pendel", 20), HALF)
    n = o.move(piece("regulatortuer_" + m, tuer, .001), x - .212, -.152 - .018, z, ("dreh", -110))
    o.geraet("klang", n, x, -.1, z, datei="gong")


def kuckucksuhr(o, x, z):
    """Schwarzwälder Kuckucksuhr: E am Türchen lässt den Kuckuck heraus, das Pendel schwingt."""
    def haus():
        b = MeshBuilder()
        b.box(-.115, -.15, -.13, .115, 0, .09, "eiche_dunkel")
        b.prism([(-.115, .09), (.115, .09), (0, .20)], [], 0, .15, front(), "eiche_dunkel")
        for s in (-1, 1):
            q = MeshBuilder()
            q.box(0, -.185, 0, .185, .0, .014, "eiche_dunkel")
            for i in range(5):
                q.box(.012 + i * .035, -.188, .012, .044 + i * .035, -.0, .018, "leder")
            b.add(q, Matrix.Translation((0, 0, .218)) @ Matrix.Rotation(HALF * .487 if s > 0 else math.pi - HALF * .487, 4, "Y") @ (Matrix() if s > 0 else Matrix.Scale(-1, 4, (0, 0, 1))))
        # Blattwerk am Rand
        blatt = [(0, 0), (.018, .012), (.030, .035), (.022, .062), (0, .085), (-.022, .062), (-.030, .035), (-.018, .012)]
        for px, pz, a, k in ((-.12, -.10, 2.2, 1), (.12, -.10, -2.2, 1), (-.13, -.02, 1.7, 1.05), (.13, -.02, -1.7, 1.05), (-.125, .06, 1.1, 1), (.125, .06, -1.1, 1), (-.05, -.135, 2.7, .95), (.05, -.135, -2.7, .95), (0, -.14, math.pi, 1.05),
                             (-.03, .20, .55, .9), (.03, .20, -.55, .9), (0, .205, 0, 1.1)):
            P = [(px + k * (u * math.cos(a) - v * math.sin(a)), pz + k * (u * math.sin(a) + v * math.cos(a))) for u, v in blatt]
            b.prism(P, [], .145, .172, front(), "eiche")
            b.tube([(px, -.173, pz), (px - k * .078 * math.sin(a), -.173, pz + k * .078 * math.cos(a))], .0022, "eiche_dunkel", 5)
        k = MeshBuilder()
        k.prism(kreis(.068, 40), [], .150, .160, front(), "eiche")
        zifferblatt(k, .062, "eiche_dunkel", "papier", y=-.160, minuten=False)
        b.add(k, Matrix.Translation((0, 0, -.035)))
        b.box(-.034, -.152, .062, .034, -.148, .125, "lack_schwarz")
        # Ketten mit Tannenzapfen
        for s, l in ((-1, .52), (1, .74)):
            b.tube([(s * .035, -.075, -.13), (s * .035, -.075, -l)], .0022, "messing", 5)
            for i in range(int(l / .02) - 6):
                b.box(s * .035 - .004, -.077, -.14 - i * .02, s * .035 + .004, -.073, -.132 - i * .02, "messing")
            b.lathe([(.004, -l - .13), (.017, -l - .115), (.024, -l - .08), (.022, -l - .045), (.012, -l - .012), (.004, -l)], s * .035, -.075, "eiche_dunkel", 12)
            for j in range(5):
                for i in range(8):
                    a = TAU * (i + .5 * (j % 2)) / 8
                    rr = (.020, .025, .025, .021, .015)[j]
                    b.box(s * .035 + rr * math.cos(a) - .004, -.075 + rr * math.sin(a) - .004, -l - .113 + j * .022, s * .035 + rr * math.cos(a) + .004, -.075 + rr * math.sin(a) + .004, -l - .099 + j * .022, "leder")
        return b

    def vogel():
        b = MeshBuilder()
        b.box(-.030, -.004, -.028, .030, .0, .030, "eiche")                         # Türchen
        b.box(-.012, .0, -.022, .012, .055, -.018, "eiche")
        b.lathe([(.001, -.018), (.012, -.012), (.014, 0), (.010, .012), (.010, .020), (.006, .028), (.001, .030)], 0, .028, "k_creme", 14)
        b.prism([(.006, .017), (.018, .021), (.018, .023), (.006, .025)], [], -.003, .003, lambda u, v, d: (d, .028 - u, v), "k_senf")
        return b

    def pendel():
        b = MeshBuilder()
        b.box(-.0015, -.003, -.21, .0015, .003, 0, "eiche")
        b.add(_blattscheibe(), Matrix.Translation((0, 0, -.24)))
        return b

    def _blattscheibe():
        b = MeshBuilder()
        rund(b, [(.001, -.004), (.026, -.003), (.026, .003), (.001, .005)], (0, 0, 0), "eiche", QUER, 20)
        return b
    o.fix(piece("kuckucksuhr", haus, .001), x, 0, z, solid=False)
    zeiger(o, x, -.166, z - .035, .032, .050, "papier")
    n = o.move(piece("kuckuck", vogel, 0), x, -.152, z + .094, ("zug", 7))
    o.geraet("klang", n, x, -.15, z, datei="gong")
    o.move(piece("kuckuckspendel", pendel, 0), x, -.03, z - .13, ("pendel", 20), HALF)


# ---- Großmutter --------------------------------------------------------------------------------------------------------------
def kachelofen(o, m="fliesen_gruen", w=.86, d=.62, kachel="k_salbei_dunkel"):
    """Kachelofen mit Sims, Feuertür (geht auf, Glut dahinter) und Ofenbank. Rückseite an der Wand."""
    def f():
        b = MeshBuilder()
        b.box(-w / 2 - .03, -d - .03, 0, w / 2 + .03, 0, .12, "k_creme")
        b.box(-w / 2 + .03, -d + .03, .12, w / 2 - .03, -.0, 1.72, kachel)
        # Kacheln mit Kissen
        nz, z0, hz = 7, .14, .20
        def feld(M, L, n, frei=lambda i, k: False):
            p = L / n
            for k in range(nz):
                for i in range(n):
                    if frei(i, k):
                        continue
                    x0, z_ = -L / 2 + i * p + .004, z0 + k * hz + (.09 if k > 3 else 0) + .004
                    x1, z1 = x0 + p - .008, z_ + hz - .008
                    q = MeshBuilder()
                    R_ = lambda e_, y: [(x0 + e_, y, z_ + e_), (x1 - e_, y, z_ + e_), (x1 - e_, y, z1 - e_), (x0 + e_, y, z1 - e_)]
                    ks = [R_(0, 0), R_(.0, -.010), R_(.012, -.016), R_(.030, -.010), R_(.038, -.008), R_(.075, -.020)]
                    for u, v in zip(ks, ks[1:]):
                        for j in range(4):
                            q.face([u[j], u[(j + 1) % 4], v[(j + 1) % 4], v[j]], kachel)
                    q.face(ks[-1], kachel)
                    b.add(q, M)
        feld(Matrix.Translation((0, -d + .03, 0)), w - .06, 4, lambda i, k: i in (1, 2) and k in (1, 2))
        for s in (-1, 1):
            feld(Matrix.Translation((s * (w / 2 - .03), -(d - .03) / 2, 0)) @ Matrix.Rotation(s * HALF, 4, "Z"), d - .03, 3)
        for z, k in ((.12, .018), (.945, .03), (1.655, .055)):
            b.sweep([(w / 2 - .03, 0), (w / 2 - .03, -d + .03), (-w / 2 + .03, -d + .03), (-w / 2 + .03, 0)], [(0, z), (-k * .5, z), (-k, z + .03), (-k, z + .05), (-k * .4, z + .085), (0, z + .085)], plan(), kachel)
        b.box(-w / 2 - .02, -d - .02, 1.74, w / 2 + .02, 0, 1.775, kachel)
        # Feuerraum
        x = (w - .06) / 4
        b.box(-x, -d + .024, .345, x, -d + .031, .735, "schmiedeeisen")
        b.box(-x + .05, -d + .021, .40, x - .05, -d + .025, .68, "lack_schwarz")
        for i, xx in enumerate((-.09, -.03, .03, .09)):
            rund(b, [(.018, -.05), (.020, 0), (.016, .05)], (xx, -d + .017, .435), "leuchtschrift" if i % 2 else "lack_rot", QUER, 8)
        b.sweep(rect(-x, .345, x, .735), [(0, 0), (0, .012), (.022, .012), (.026, 0)], front(-d + .024), "schmiedeeisen", closed=True)
        # Ofenrohr
        rohr(b, [(0, -.24, 1.775), (0, -.24, 2.08)] + [(0, -.13 - .11 * math.cos(HALF * i / 6), 2.08 + .11 * math.sin(HALF * i / 6)) for i in range(1, 7)] + [(0, .0, 2.19)], .062, "schmiedeeisen", 24)
        rund(b, [(.085, 0), (.085, .012), (.064, .018)], (0, 0, 2.19), "messing", VORN, 24)
        return b

    def tuer():
        x = (w - .06) / 4 * 2 - .05
        b = MeshBuilder()
        b.box(0, -.014, 0, x, 0, .33, "schmiedeeisen")
        b.sweep(rect(.02, .02, x - .02, .31), [(0, .014), (0, .022), (.012, .022), (.016, .014)], front(), "schmiedeeisen", closed=True)
        for i in range(5):
            b.box(x * .28 + i * x * .10, -.017, .07, x * .28 + i * x * .10 + .012, -.013, .26, "leuchtschrift")
        b.tube([(x - .03, -.014, .15), (x - .03, -.045, .155), (x - .03, -.045, .20)], .007, "messing", 8)
        return b
    o.fix(piece(f"kachelofen_{w}_{d}_{kachel}", f, .0))
    x = (w - .06) / 4 * 2 - .05
    n = o.move(piece(f"ofentuer_{x * 100:.0f}", tuer, .001), -x / 2, -d + .010, .375, ("dreh", -115))
    o.geraet("klang", n, 0, -d, .5, datei="holz")


def naehmaschine(o, x=0, y=0, z=0):
    """Tretnähmaschine auf gusseisernem Gestell; Handrad dreht sich (E), Schublade geht auf."""
    def tisch_():
        b = MeshBuilder()
        b.box(-.44, -.44, .735, .44, -.01, .765, "eiche_dunkel")
        for a in (-.43, .22):
            b.box(a, -.42, .60, a + .210, -.03, .609, "eiche_dunkel")
            b.box(a, -.42, .609, a + .013, -.03, .735, "eiche_dunkel")
            b.box(a + .197, -.42, .609, a + .210, -.03, .735, "eiche_dunkel")
            b.box(a + .013, -.042, .609, a + .197, -.03, .735, "eiche_dunkel")
        for s in (-1, 1):                                              # Gussgestell
            xx = s * .33
            for p in ([(-.40, 0), (-.36, .06), (-.30, .30), (-.225, .37), (-.15, .44), (-.09, .60)], [(-.05, 0), (-.09, .06), (-.15, .30), (-.225, .37), (-.30, .44), (-.36, .60)]):
                b.tube([(xx, a, c) for a, c in p], .013, "schmiedeeisen", 8)
            reif(b, (xx, -.225, .37), .055, .008, "schmiedeeisen", QUER, 20, 6)
            reif(b, (xx, -.225, .16), .065, .007, "schmiedeeisen", QUER, 20, 6)
            b.box(xx - .015, -.43, .0, xx + .015, -.02, .022, "schmiedeeisen")
            b.box(xx - .015, -.40, .585, xx + .015, -.05, .60, "schmiedeeisen")
        for zz in (.10, .50):
            b.tube([(-.33, -.09, zz), (.33, -.09, zz)], .009, "schmiedeeisen", 8)
        b.tube([(-.33, -.225, .12), (.33, -.225, .12)], .008, "schmiedeeisen", 8)
        b.box(-.17, -.36, .105, .17, -.10, .118, "schmiedeeisen")
        for i in range(7):
            b.box(-.16, -.345 + i * .036, .118, .16, -.333 + i * .036, .122, "schmiedeeisen")
        reif(b, (.29, -.225, .36), .165, .010, "schmiedeeisen", QUER, 40, 8)
        for i in range(6):
            a = TAU * i / 6
            b.tube([(.29, -.225, .36), (.29, -.225 + .16 * math.cos(a), .36 + .16 * math.sin(a))], .006, "schmiedeeisen", 6)
        b.tube([(.26, -.22, .50), (.24, -.22, .77), (.23, -.22, .90)], .003, "leder", 5)
        return b

    def kopf():
        b, m = MeshBuilder(), "lack_schwarz"
        b.box(-.21, -.09, 0, .21, .09, .035, m)
        b.box(-.215, -.095, 0, .215, .095, .010, "eiche_dunkel")
        S = lambda x_, z_, ry, rz: [(x_, ry * math.cos(TAU * k / 20), z_ + rz * math.sin(TAU * k / 20)) for k in range(20)]
        loft(b, [S(-.205, .245, .030, .042), S(-.19, .25, .036, .050), S(-.13, .25, .034, .044), S(0, .245, .030, .034), S(.09, .24, .034, .040), S(.15, .235, .040, .050), S(.185, .235, .036, .045), S(.20, .235, .025, .032)], m)
        Q = lambda z_, rx, ry, cx: [(cx + rx * math.cos(TAU * k / 20), ry * math.sin(TAU * k / 20), z_) for k in range(20)]
        loft(b, [Q(.03, .075, .060, .125), Q(.07, .052, .045, .13), Q(.14, .040, .036, .135), Q(.22, .040, .036, .14)], m)
        b.box(-.205, -.030, .10, -.155, .030, .25, m)                 # Kopfstück
        b.box(-.200, -.034, .115, -.160, -.030, .235, "edelstahl")
        b.tube([(-.18, 0, .30), (-.18, 0, .04)], .005, "edelstahl", 8)
        b.box(-.19, -.012, .040, -.17, .006, .043, "edelstahl")
        b.box(-.205, -.06, .035, -.11, .06, .038, "edelstahl")
        rund(b, [(.018, 0), (.020, .004), (.020, .010), (.006, .014), (.004, .022)], (-.18, -.034, .17), "edelstahl", VORN, 18)
        b.lathe([(.004, .28), (.004, .345)], .02, 0, "edelstahl", 8)
        b.lathe([(.016, .285), (.016, .290), (.010, .292), (.010, .328), (.016, .330), (.016, .335)], .02, 0, "lack_rot", 16)
        b.tube([(.02, -.010, .31), (-.10, -.02, .30), (-.18, -.05, .20), (-.18, -.012, .06)], .0006, "lack_rot", 3)
        for x0, x1 in ((-.13, .08),):                                  # Goldzier
            for s in (-1, 1):
                b.tube([(x0, s * .0345, .262), (x1, s * .0345, .254)], .0012, "schriftgold", 4)
                b.tube([(x0, s * .0345, .236), (x1, s * .0345, .230)], .0012, "schriftgold", 4)
        for s in (-1, 1):
            b.box(-.19, s * .0905 - .0004, .008, .19, s * .0905 + .0004, .011, "schriftgold")
        return b

    def handrad():
        b = MeshBuilder()
        reif(b, (0, 0, 0), .058, .008, "edelstahl", QUER, 32, 8)
        for i in range(5):
            a = TAU * i / 5
            b.tube([(0, 0, 0), (0, .056 * math.cos(a), .056 * math.sin(a))], .005, "lack_schwarz", 6)
        rund(b, [(.014, -.018), (.016, -.012), (.016, .010), (.008, .014)], (0, 0, 0), "edelstahl", QUER, 16)
        return b

    def lade_():
        b = drawer(.18, .115, .34, "eiche_dunkel")
        return b
    o.fix(piece("naehtisch", tisch_, .002), x, y, z)
    q = o.neu(x, y - .215, z + .765)
    q.fix(piece("naehkopf", kopf, .001), solid=False)
    n = q.move(piece("naehrad", handrad, 0), .222, 0, .235, ("kipp", 360))
    q.geraet("klang", n, 0, 0, .1, datei="tippen")
    for s in (-1, 1):
        o.move(piece("naehlade", lade_, .0015), x + s * .325 - .09, y - .42, z + .61, ("zug", 24))

    def stoff():
        b = MeshBuilder()
        def g(u, v):
            a = -.19 + .10 * (u - .5) * 2 - .02
            y_ = -.24 + v * .42
            fall = max(0, -.20 - y_)
            return a + .01 * math.sin(v * 9), (-.225 if fall else y_) - .015 * math.sin(u * 8) * (1 if fall else 0), .042 + .004 * math.sin(v * 14 + u * 4) - fall * 4.5
        mo.cloth(b, g, 14, 26, "stoff_ziegel")
        return b
    q.fix(piece("naehstoff", stoff, 0), solid=False)


def wolle(b, x, y, z, r, m, seed=0):
    """Wollknäuel."""
    ki.ball(b, x, y, z + r, r * .97, r * .97, r * .97, m, 18)
    rr = random.Random(seed)
    for i in range(9):
        a, c, d = rr.random() * 3.14, rr.random() * 3.14, rr.uniform(-.3, .3)
        q = r * math.cos(d)
        M = Matrix.Translation((x, y, z + r)) @ Matrix.Rotation(a, 4, "Z") @ Matrix.Rotation(c, 4, "X")
        P = [M @ Vector((q * 1.0 * math.cos(TAU * k / 20), q * 1.0 * math.sin(TAU * k / 20), r * math.sin(d))) for k in range(21)]
        b.tube(P, r * .055, m, 5)


def strickkorb(o, x=0, y=0, z=0):
    """Weidenkorb mit Wolle, Nadeln und angefangenem Schal."""
    o.p("wicker_basket_01", x, y, z, 0, solid=False)

    def f():
        b = MeshBuilder()
        for i, (a, c, zz, r, m) in enumerate(((-.10, .05, .025, .050, "wolle_ziegel"), (.0, .06, .03, .052, "wolle_senf"), (.10, .05, .025, .050, "wolle_taube"), (-.06, -.05, .03, .050, "wolle_creme"), (.05, -.045, .03, .048, "wolle_salbei"))):
            wolle(b, a, c, zz, r, m, i)
        for s in (-1, 1):
            b.tube([(-.02 + s * .05, .02, .05), (.04 - s * .12, -.03, .28)], .0028, "edelstahl", 6)
            rund(b, [(.001, -.006), (.006, 0), (.001, .006)], (.04 - s * .12, -.03, .28), "lack_rot", None, 10)
        def schal(u, v):
            t = v * .62
            yy, zz = (-.06 - t * .5, .128 + .02 * math.sin(t * 9)) if t < .20 else (-.16 - .012 * math.sin(t * 20), .128 - (t - .20) * .95 if t < .325 else .010)
            return -.03 + (u - .5) * .15, max(-.32, yy) - (max(0, t - .325)), max(zz, .010) if t < .325 else .010 + .003 * math.sin(u * 20)
        mo.cloth(b, schal, 12, 30, "wolle_senf")
        return b
    o.fix(piece("strickzeug", f, 0), x, y, z, solid=False)


def roehrenradio(o, x=0, y=0, z=0):
    """Röhrenradio mit Stoffbespannung und Skala; der Knopf schaltet die Musik ein und die Skala leuchtet."""
    def f():
        b = MeshBuilder()
        um = [(-.24, 0), (.24, 0), (.24, .22), (.205, .275), (.14, .295), (-.14, .295), (-.205, .275), (-.24, .22)]
        um = um[:2] + [(.24 - .06 + .06 * math.cos(a), .235 + .06 * math.sin(a)) for a in [HALF * i / 6 for i in range(7)]] + [(-.24 + .06 + .06 * math.cos(a), .235 + .06 * math.sin(a)) for a in [HALF + HALF * i / 6 for i in range(7)]]
        b.prism([(p, q + .012) for p, q in um], [], 0, .20, front(), "eiche_dunkel")
        b.box(-.205, -.206, .115, .205, -.199, .275, "leinwand")
        for i in range(15):
            b.box(-.203 + i * .0288, -.2075, .117, -.2005 + i * .0288, -.206, .273, "schriftgold" if i % 2 else "leder")
        b.sweep(rect(-.21, .11, .21, .28), [(0, .199), (0, .212), (.008, .212), (.010, .199)], front(), "messing", closed=True)
        b.sweep(rect(-.135, .032, .135, .094), [(0, .199), (0, .208), (.005, .208), (.006, .199)], front(), "messing", closed=True)
        for s in (-1, 1):
            for yy in (-.17, -.03):
                b.lathe([(.013, 0), (.015, .013)], s * .20, yy, "gummi", 12)
            rund(b, [(.024, 0), (.024, .012), (.020, .018), (.001, .019)], (.185, -.200, .062), "k_creme", VORN, 20) if s > 0 else None
        return b

    def skala():
        b = MeshBuilder()
        b.box(-.133, -.2025, .034, .133, -.199, .092, "k_creme")
        return b

    def striche():
        b = MeshBuilder()
        for i in range(25):
            b.box(-.12 + i * .010, -.2032, .064, -.1190 + i * .010, -.2026, .078 if i % 4 else .086, "lack_schwarz")
        for zz in (.044, .054):
            for i in range(7):
                b.box(-.12 + i * .036, -.2032, zz, -.10 + i * .036, -.2026, zz + .004, "leder")
        b.box(.030, -.2040, .036, .0318, -.2030, .090, "lack_rot")
        return b

    def knopf():
        b = MeshBuilder()
        rund(b, [(.024, 0), (.024, .012), (.020, .018), (.001, .019)], (0, 0, 0), "k_creme", VORN, 20)
        b.box(-.0015, -.0195, 0, .0015, -.0185, .018, "messing")
        return b
    o.fix(piece("roehrenradio", f, .002), x, y, z, solid=False)
    o.fix(piece("radioskala", skala, 0), x, y, z, solid=False)
    o.fix(piece("radiostriche", striche, 0), x, y, z, solid=False)
    n = o.move(piece("radioknopf", knopf, 0), x - .185, y - .200, z + .062, ("kipp", 3))
    o.geraet("klang", n, x, y - .2, z + .2, datei="radio")
    o.geraet("leuchten", n, netz="radioskala", mat="leuchtschrift")


def deckchen(o, x, y, z, r=.15, m="stoff_weiss"):
    """Gehäkeltes Spitzendeckchen."""
    def f():
        b, n = MeshBuilder(), 48
        ringe = [(0.02, .16), (.20, .34), (.38, .55), (.60, .72), (.78, .92)]
        for a, c in ringe:
            for i in range(n):
                p, q = TAU * i / n, TAU * (i + 1) / n
                wa = lambda t, k: r * k * (1 + (.06 * abs(math.sin(t * 8)) if k > .9 else 0))
                b.face([(wa(p, a) * math.cos(p), wa(p, a) * math.sin(p), .0012), (wa(p, c) * math.cos(p), wa(p, c) * math.sin(p), .0012), (wa(q, c) * math.cos(q), wa(q, c) * math.sin(q), .0012), (wa(q, a) * math.cos(q), wa(q, a) * math.sin(q), .0012)], m, True, True)
        for i in range(24):
            a = TAU * i / 24
            P = [(r * k * math.cos(a + d), r * k * math.sin(a + d), .001) for k, d in ((.1, -.03), (.95, -.012), (.95, .012), (.1, .03))]
            b.face(P, m, True, True)
        return b
    o.fix(piece(f"deckchen_{r}_{m}", f, 0), x, y, z, solid=False)


def stickbild(o, x, z, art=0, r=.13):
    """Kreuzstich im runden Stickrahmen."""
    def f():
        b, rr = MeshBuilder(), random.Random(art)
        b.prism(kreis(r, 40), [], .004, .008, front(), "leinwand")
        reif(b, (0, -.008, 0), r + .004, .006, "eiche", VORN, 40, 8)
        reif(b, (0, -.008, 0), r - .006, .004, "eiche", VORN, 40, 6)
        b.box(-.008, -.016, r + .004, .008, -.002, r + .026, "messing")
        s = .0095
        def st(i, j, m):
            for q in (.6, -.6):
                k = MeshBuilder()
                k.box(-s * .62, -.0095, -.0011, s * .62, -.0082, .0011, m)
                b.add(k, Matrix.Translation((i * s, 0, j * s)) @ Matrix.Rotation(q * 1.3, 4, "Y"))
        if art == 0:                                                   # Blumenstrauß
            for cx, cz, m in ((-4, 3, "lack_rot"), (3, 4, "k_senf"), (0, 7, "lack_blau"), (6, 0, "lack_rosa"), (-7, -1, "k_ziegel_hell")):
                for i in range(-2, 3):
                    for j in range(-2, 3):
                        if abs(i) + abs(j) <= 2:
                            st(cx + i, cz + j, "lack_gelb" if i == j == 0 else m)
                for k in range(1, 6):
                    st(round(cx * (1 - k / 6)), cz - 2 - k if cz - 2 - k > -8 else -8, "k_salbei_dunkel")
        elif art == 1:                                                 # Haus mit Herz
            for i in range(-5, 6):
                for j in range(-6, 2):
                    st(i, j, "lack_blau" if (abs(i) in (3,) and j in (-2, -3)) or (abs(i) < 1 and j < -3) else "k_ziegel_hell")
            for j in range(2, 8):
                for i in range(-7 + (j - 2), 8 - (j - 2)):
                    st(i, j, "lack_wein")
            for i in range(-10, 11):
                st(i, -7, "k_salbei_dunkel")
        else:                                                          # Herz
            for i in range(-8, 9):
                for j in range(-8, 8):
                    x_, y_ = i / 7, j / 7 + .1
                    if (x_ * x_ + y_ * y_ - .62) ** 3 - x_ * x_ * y_ ** 3 < 0:
                        st(i, j, "lack_rot" if (i + j) % 5 else "k_creme")
        return b
    o.fix(piece(f"stickbild_{art}_{r}", f, 0), x, 0, z, solid=False)


def altes_bett(o, seed=5):
    """Eisenbett mit Matratze, Flickendecke und dicken Kissen; Kopfende an der Wand."""
    o.p("old_bed_frame", 0, -1.02, 0, 0)

    def f():
        b, r = MeshBuilder(), random.Random(seed)
        matratze(b, -.41, .41, -1.93, -.10, .495, .655, "stoff_weiss")
        w, L, pal = .84, 1.36, ("stoff_rot", "stoff_weiss", "stoff_salbei", "stoff_senf", "stoff_taube", "stoff_ziegel", "stoff_leinen", "vorhang_d")
        NX, NY = 24, 30
        def P(i, j):
            s, t_ = (i / NX * 2 - 1) * (w / 2 + .22), j / NY * L
            x, z = s, .70
            ov = max(0, abs(s) - w / 2)
            if ov:
                x = math.copysign(w / 2 + .025 + .02 * min(ov / .06, 1) + .008 * math.sin(t_ * 17), s)
                z -= ov
            else:
                z += -.028 * max(0, 1 - (w / 2 - abs(s)) / .10) ** 2 + .008 * math.sin(s * 9 + t_ * 5)
            z += .006 * abs(math.sin(i * math.pi / 3)) + .006 * abs(math.sin(j * math.pi / 3))
            return x, -.58 - t_, z
        farbe = {}
        for j in range(NY):
            for i in range(NX):
                m = farbe.setdefault((i // 3, j // 3), r.choice(pal))
                b.face([P(i, j), P(i + 1, j), P(i + 1, j + 1), P(i, j + 1)], m, True, True)
        mo.pillow(b, 0, -.30, .75, .72, .46, .20, "stoff_weiss", .28, .03, 2)
        mo.pillow(b, .04, -.42, .84, .46, .34, .15, "stoff_rot", .55, -.12, 6)
        return b
    o.fix(piece("eisenbettzeug", f, 0), 0, 0, 0, solid=False)


def nudelholz(o, x, y, z, rot=0.0):
    def f():
        b = MeshBuilder()
        b.add(_nh(), Matrix.Translation((0, 0, .03)) @ QUER)
        return b

    def _nh():
        k = MeshBuilder()
        k.lathe([(.006, -.21), (.012, -.205), (.013, -.16), (.009, -.135), (.028, -.13), (.030, -.125), (.030, .125), (.028, .13), (.009, .135), (.013, .16), (.012, .205), (.006, .21)], 0, 0, "kiefer", 24)
        return k
    lose(o, piece("nudelholz", f, 0), x, y, z, rot, .6)


def brotlaib(o, x, y, z, rot=0.0, l=.30, seed=1):
    lose(o, piece(f"laib_{l}_{seed}", lambda: la.loaf(l, .15, .12, seed), 0), x, y, z, rot, .6)


def tischtuch(o, l, w, z, m="stoff_weiss", fall=.22, rand="stoff_ziegel"):
    """Tischdecke auf einem Tisch (Ursprung Mitte)."""
    def f():
        b, NX, NY = MeshBuilder(), 40, 28
        def P(i, j):
            s, t_ = (i / NX * 2 - 1) * (l / 2 + fall), (j / NY * 2 - 1) * (w / 2 + fall)
            ox, oy = max(0, abs(s) - l / 2), max(0, abs(t_) - w / 2)
            x, y, zz = min(abs(s), l / 2), min(abs(t_), w / 2), z + .002
            d = max(ox, oy)
            fa = .014 * math.sin((s if oy > ox else t_) * 26) * min(1, d / .08)
            if ox:
                x += .010 + fa + ox * .06
            if oy:
                y += .010 + fa + oy * .06
            return math.copysign(x, s), math.copysign(y, t_), zz - d
        for j in range(NY):
            for i in range(NX):
                k = min(i, NX - 1 - i, j, NY - 1 - j)
                b.face([P(i, j), P(i + 1, j), P(i + 1, j + 1), P(i, j + 1)], rand if k == 1 else m, True, True)
        return b
    o.fix(piece(f"tischtuch_{l}_{w}_{z}_{m}_{fall}", f, 0), solid=False)


# ---- Uhrmacher ---------------------------------------------------------------------------------------------------------------
def zahnrad(b, M, r, n, d=.003, m="messing", speichen=4):
    """Zahnrad in der lokalen Ebene (Achse z)."""
    um = []
    for i in range(n):
        for t, q in ((0, .90), (.22, .90), (.34, 1), (.66, 1), (.78, .90)):
            a = TAU * (i + t) / n
            um.append((r * q * math.cos(a), r * q * math.sin(a)))
    loch = []
    if speichen:
        for i in range(speichen):
            a0, a1 = TAU * i / speichen + .22, TAU * (i + 1) / speichen - .22
            A = [a0 + (a1 - a0) * k / 7 for k in range(8)]
            loch.append([(r * .76 * math.cos(a), r * .76 * math.sin(a)) for a in A] + [(r * .26 * math.cos(a), r * .26 * math.sin(a)) for a in A[::-1]])
    q = MeshBuilder()
    q.prism(um, loch, -d / 2, d / 2, plan(), m)
    q.lathe([(r * .12, -d * 2), (r * .12, d * 2)], 0, 0, "edelstahl", 10)
    b.add(q, M)


def uhrwerk(o, x=0, y=0, z=0):
    """Offenes Großuhrwerk auf Holzsockel; das Hauptrad dreht sich auf E."""
    def f():
        b = MeshBuilder()
        b.box(-.10, -.06, 0, .10, .06, .025, "eiche_dunkel")
        for yy in (-.030, .026):
            b.prism([(-.07, .04), (.07, .04), (.07, .19), (.04, .23), (-.04, .23), (-.07, .19)], [kreis(.024, 20, 0, 0, .095)[::-1], kreis(.014, 16, 0, -.035, .165)[::-1], kreis(.014, 16, 0, .035, .165)[::-1]], yy, yy + .004, lambda u, v, d: (u, d, v), "messing")
        for sx in (-1, 1):
            for zz in (.05, .18):
                b.tube([(sx * .06, -.030, zz), (sx * .06, .030, zz)], .004, "messing", 10)
                for yy in (-.034, .034):
                    rund(b, [(.006, -.002), (.006, .002)], (sx * .06, yy, zz), "edelstahl", VORN, 12)
            b.box(sx * .05 - .008, -.032, .02, sx * .05 + .008, .032, .045, "messing")
        for p, r, n, yy in (((-.022, .155), .030, 26, -.012), ((.030, .160), .025, 22, .006), ((.0, .205), .017, 16, -.004)):
            zahnrad(b, Matrix.Translation((p[0], yy, p[1])) @ VORN, r, n)
        rund(b, [(.024, -.014), (.027, -.013), (.027, .013), (.024, .014)], (0, .0, .095), "messing", VORN, 26)
        b.tube([(.0, -.04, .205), (.0, -.075, .20), (0, -.08, .11)], .0018, "edelstahl", 6)
        rund(b, [(.001, -.003), (.014, -.002), (.014, .002), (.001, .003)], (0, -.08, .10), "messing", VORN, 18)
        return b

    def rad():
        b = MeshBuilder()
        zahnrad(b, QUER, .044, 40, .004, "schriftgold", 5)
        b.tube([(-.016, 0, 0), (.016, 0, 0)], .004, "edelstahl", 10)
        b.tube([(-.014, 0, 0), (-.014, .030, 0), (-.030, .030, 0)], .003, "edelstahl", 8)
        return b
    o.fix(piece("uhrwerk", f, 0), x, y, z, solid=False)
    n = o.move(piece("uhrwerkrad", rad, 0), x, y - .044, z + .095, ("kipp", 360), HALF)
    o.geraet("klang", n, x, y, z + .1, datei="ticken")


def glasglocke(o, x, y, z, r=.075, hh=.20):
    """Glasglocke auf Holzfuß mit einer Taschenuhr am Haken."""
    def f():
        b = MeshBuilder()
        b.lathe([(r + .018, 0), (r + .020, .008), (r + .012, .018), (r + .006, .022), (.001, .022)], 0, 0, "eiche_dunkel", 32)
        p = [(r, .022), (r, hh - r * .9)] + [(r * math.cos(a), hh - r * .9 + r * .9 * math.sin(a)) for a in (.3, .6, .9, 1.2, 1.45)]
        for (a, z0), (c, z1) in zip(p, p[1:]):
            for i in range(28):
                q, s = TAU * i / 28, TAU * (i + 1) / 28
                b.face([(a * math.cos(q), a * math.sin(q), z0), (a * math.cos(s), a * math.sin(s), z0), (c * math.cos(s), c * math.sin(s), z1), (c * math.cos(q), c * math.sin(q), z1)], "glas", True, True)
        b.lathe([(.006, hh), (.010, hh + .010), (.004, hh + .020), (.001, hh + .021)], 0, 0, "glas", 12)
        b.tube([(.03, 0, .022), (.03, 0, hh * .68), (.015, 0, hh * .74), (0, 0, hh * .70), (0, 0, hh * .66)], .002, "messing", 6)
        return b
    o.fix(piece(f"glasglocke_{r}_{hh}", f, 0), x, y, z, solid=False)
    o.p("vintage_pocket_watch", x, y, z + hh * .66 - .080, 0, solid=False, scale=.9)


def uhrmachertisch(o, w=1.5, d=.62):
    """Uhrmachertisch mit hoher Arbeitsfläche, Randleiste, zehn kleinen Schubladen und Ledermatte."""
    z, sw = .90, .36

    def f():
        b, m = MeshBuilder(), "eiche_dunkel"
        b.box(-w / 2, -d, z - .035, w / 2, 0, z, m)
        b.box(-w / 2, -.018, z, w / 2, 0, z + .10, m)
        for s in (-1, 1):
            b.prism([(-d + .03, z), (0, z), (0, z + .10), (-.12, z + .10), (-d + .03, z + .025)], [], s * (w / 2 - .009) - .009, s * (w / 2 - .009) + .009, side(), m)
        b.box(-w / 2 + .018, -d + .0, z, w / 2 - .018, -d + .012, z + .012, m)
        for s in (-1, 1):
            x0 = s * (w / 2 - sw / 2 - .02)
            for a in (-1, 1):
                b.box(x0 + a * (sw / 2 - .009) - .009, -d + .04, .08, x0 + a * (sw / 2 - .009) + .009, -.02, z - .035, m)
            b.box(x0 - sw / 2, -.032, .08, x0 + sw / 2, -.02, z - .035, m)
            b.box(x0 - sw / 2, -d + .04, .08, x0 + sw / 2, -.02, .10, m)
            for yy in (-d + .07, -.07):
                for a in (-1, 1):
                    b.lathe([(.014, 0), (.024, .02), (.020, .05), (.028, .08)], x0 + a * (sw / 2 - .04), yy, m, 14)
        b.box(-w / 2 + sw + .02, -.05, .55, w / 2 - sw - .02, -.03, z - .035, m)
        b.box(-.30, -d + .06, z, .30, -.10, z + .004, "leder")
        b.sweep(rect(-.29, -d + .07, .29, -.11), [(0, .003), (0, .0046), (.004, .0046), (.004, .003)], plan(z), "schriftgold", closed=True)
        return b
    o.fix(piece(f"uhrmachertisch_{w}", f, .003))
    n = 5
    hh = (z - .035 - .10) / n
    for s in (-1, 1):
        for i in range(n):
            o.move(piece(f"uhrenlade_{hh:.3f}", lambda: drawer(sw - .040, hh - .004, d - .08, "eiche_dunkel"), .0015), s * (w / 2 - sw / 2 - .02) - sw / 2 + .020, -d + .06, .102 + i * hh, ("zug", 26))


def feinwerkzeug(o, x, y, z, seed=0):
    """Ständer mit Schraubendrehern und Pinzetten, dazu Döschen mit Kleinteilen und lose Zahnräder."""
    def f():
        b, r = MeshBuilder(), random.Random(seed)
        b.box(-.12, -.035, 0, .12, .035, .045, "eiche")
        for i in range(8):
            xx = -.10 + i * .0285
            m = ("lack_rot", "lack_gelb", "lack_blau", "lack_gruen", "schriftgold", "lack_schwarz", "k_ziegel", "edelstahl")[i]
            b.lathe([(.0022, .035), (.0022, .085), (.0055, .088), (.0055, .135), (.0045, .140), (.0065, .142), (.0065, .148), (.001, .150)], xx, 0, m, 12)
        for i in range(6):
            xx, yy = -.10 + (i % 3) * .055, -.10 - (i // 3) * .055
            b.lathe([(.021, 0), (.022, .012), (.020, .012), (.019, .003), (.0005, .003)], xx, yy, "edelstahl", 22)
            for k in range(7):
                a, q = r.random() * 6, r.random() * .012
                if i % 2:
                    zahnrad(b, Matrix.Translation((xx + q * math.cos(a), yy + q * math.sin(a), .0045 + k * .0012)), .0055, 10, .0008, r.choice(("messing", "edelstahl")), 0)
                else:
                    b.lathe([(.0012, .003), (.0012, .008), (.0028, .008), (.0028, .010)], xx + q * math.cos(a), yy + q * math.sin(a), "edelstahl", 6)
        for i, (xx, yy, q) in enumerate(((.10, -.10, .022), (.135, -.13, .015), (.085, -.145, .012), (.12, -.17, .018))):
            zahnrad(b, Matrix.Translation((xx, yy, .002 + .002 * (i % 2))), q, 14 + i * 4, .002, "messing", 4)
        b.box(.02, -.155, .0, .10, -.151, .0012, "edelstahl")
        return b
    o.fix(piece(f"feinwerkzeug_{seed}", f, 0), x, y, z, solid=False)


# ---- Sterngucker ---------------------------------------------------------------------------------------------------------------
STERNBILDER = (
    ((165.9, 61.8), (165.5, 56.4), (178.5, 53.7), (183.9, 57), (165.9, 61.8), (183.9, 57), (193.5, 56), (201, 54.9), (206.9, 49.3)),
    ((37.9, 89.2), (263, 86.6), (251.5, 82), (236, 77.8), (244.4, 75.8), (230.2, 71.8), (222.7, 74.2), (236, 77.8)),
    ((2.3, 59.1), (10.1, 56.5), (14.2, 60.7), (21.5, 60.2), (28.6, 63.7)),
    ((81.3, 6.3), (88.8, 7.4), (85.2, -1.9), (86.9, -9.7), (78.6, -8.2), (83, -.3), (81.3, 6.3)), ((85.2, -1.9), (84.1, -1.2), (83, -.3)),
    ((310.4, 45.3), (305.6, 40.3), (292.7, 28)), ((311.6, 34), (305.6, 40.3), (296.2, 45.1)),
    ((279.2, 38.8), (282.5, 33.4), (284.7, 32.7), (281.2, 37.6), (279.2, 38.8)),
    ((152.1, 12), (154.9, 19.8), (168.5, 20.5), (177.3, 14.6), (168.6, 15.4), (152.1, 12)),
    ((113.6, 31.9), (116.3, 28), (99.4, 16.4), (95.7, 22.5), (113.6, 31.9)),
    ((2.1, 29.1), (17.4, 35.6), (31, 42.3), (51.1, 49.9), (47, 41)), ((2.1, 29.1), (3.3, 15.2), (346.2, 15.2), (345.9, 28.1), (2.1, 29.1)),
    ((213.9, 19.2), (221.2, 27.1), (218, 38.3), (225.5, 40.4), (228.9, 33.3), (213.9, 19.2)),
    ((79.2, 46), (89.9, 44.9), (89.9, 37.2), (81.6, 28.6), (74.2, 33.2), (79.2, 46)), ((69, 16.5), (81.6, 28.6)), ((69, 16.5), (84.4, 21.1)))


def _himmel(ra, dec, R):
    a, r = math.radians(ra), (90 - dec) / 105 * R
    return r * math.sin(a), r * math.cos(a)


def sternkarte(o, x, z, R=.52):
    """Große Karte des Nordhimmels mit echten Sternbildern, Messing auf Nachtblau."""
    def f():
        b, r = MeshBuilder(), random.Random(5)
        w, hh = R * 1.16, R * 1.34
        b.box(-w, -.010, -hh, w, 0, hh, "k_nacht")
        b.sweep(rect(-w, -hh, w, hh), [(0, 0), (0, .026), (-.012, .030), (-.032, .022), (-.034, 0)], front(), "eiche_dunkel", closed=True)
        b.sweep(rect(-w + .02, -hh + .02, w - .02, hh - .02), [(0, .010), (0, .0112), (.004, .0112), (.004, .010)], front(), "schriftgold", closed=True)
        q = MeshBuilder()
        q.prism(kreis(R, 72), [], .010, .0112, front(), "lack_blau")
        for k in (30, 60, 90, 105):
            reif(q, (0, -.0114, 0), R * k / 105, .0011 if k < 105 else .003, "schriftgold", VORN, 72, 4)
        for i in range(12):
            a = TAU * i / 12
            q.tube([(R * .286 * math.sin(a), -.0114, R * .286 * math.cos(a)), (R * math.sin(a), -.0114, R * math.cos(a))], .0007, "schriftgold", 3)
        for i in range(72):
            a = TAU * i / 72
            q.tube([(R * math.sin(a), -.0114, R * math.cos(a)), (R * (1.03 if i % 6 else 1.055) * math.sin(a), -.0114, R * (1.03 if i % 6 else 1.055) * math.cos(a))], .001, "schriftgold", 3)
        pt = lambda px, pz, s, m="papier": rund(q, [(s, .0), (s * .7, .0016), (.0003, .002)], (px, -.0112, pz), m, VORN, 7)
        for i in range(260):
            a, c = r.random() * TAU, R * .98 * math.sqrt(r.random())
            pt(c * math.cos(a), c * math.sin(a), r.choice((.0011, .0011, .0016, .0021)))
        for bild in STERNBILDER:
            P = [_himmel(*s, R) for s in bild]
            for p, c in zip(P, P[1:]):
                q.tube([(p[0], -.0118, p[1]), (c[0], -.0118, c[1])], .0010, "schriftgold", 4)
            for p in P:
                pt(p[0], p[1], .0048, "papier")
        b.add(q, Matrix.Translation((0, 0, hh - R * 1.10)))
        for s in (-1, 1):                                          # Mondphasen unten
            for i in range(3):
                cx, cz = s * (.10 + i * .075), -hh + .075
                b.prism(kreis(.024, 24, 0, cx, cz), [], .010, .0114, front(), "papier")
                b.prism(kreis(.024, 24, 0, cx + s * (.008 + i * .009), cz), [], .0114, .0118, front(), "k_nacht")
        b.prism(kreis(.030, 28, 0, 0, -hh + .075), [], .010, .0116, front(), "papier")
        return b
    o.fix(piece(f"sternkarte_{R}", f, 0), x, 0, z, solid=False)


def sternhimmel(R, u, y, r=1.15, schalter=None):
    """Leuchtsterne an der Decke; schalter = (Seite, Position) für das Kästchen, das sie zum Leuchten bringt."""
    E = R.E

    def f():
        b, q = MeshBuilder(), random.Random(8)
        def stern(px, py, s):
            P = [(px + s * (1 if i % 2 == 0 else .42) * math.cos(TAU * i / 10 + 1.57), py + s * (1 if i % 2 == 0 else .42) * math.sin(TAU * i / 10 + 1.57)) for i in range(10)]
            b.prism(P, [], -.003, 0, plan(), "papier_creme")
        for bild in STERNBILDER:
            for s in dict.fromkeys(bild):
                p = _himmel(*s, r)
                stern(p[0], p[1], .022)
        for i in range(90):
            a, c = q.random() * TAU, r * math.sqrt(q.random())
            stern(c * math.cos(a), c * math.sin(a) * .85, q.choice((.007, .009, .012)))
        return b
    E.H.z(piece("leuchtsterne", f, 0), E.x(u), y, E.zt - .001, 0)

    def taster():
        b = MeshBuilder()
        b.box(-.035, -.022, -.035, .035, 0, .035, "k_nacht")
        b.prism([(.012 * (1 if i % 2 == 0 else .42) * math.cos(TAU * i / 10 + 1.57), .012 * (1 if i % 2 == 0 else .42) * math.sin(TAU * i / 10 + 1.57)) for i in range(10)], [], .022, .025, front(), "schriftgold")
        return b
    o = R.an(*schalter)
    n = o.move(piece("sterntaster", taster, .002), 0, 0, 1.25, ("kipp", 4))
    o.geraet("leuchten", n, netz="leuchtsterne", mat="leuchtweiss")
    o.geraet("klang", n, 0, 0, 1.25, datei="klick")


def teleskop(o, hoehe=1.32, neigung=34):
    """Messingfernrohr auf Holzstativ, zeigt nach vorn oben; schwenkt auf E."""
    def stativ():
        b = MeshBuilder()
        for i in range(3):
            a = TAU * i / 3 + math.pi / 2
            c, s = math.cos(a), math.sin(a)
            K = lambda q, t, zz: (q * c - t * s, q * s + t * c, zz)
            for t in (-.022, .022):
                b.tube([K(.05, t, hoehe - .08), K(.28, t, .55)], .011, "eiche", 8)
            b.tube([K(.10, 0, hoehe - .20), K(.44, 0, .02)], .013, "eiche_dunkel", 10)
            b.tube([K(.44, 0, .025), K(.449, 0, 0)], .006, "messing", 8)
            b.tube([K(.055, -.035, hoehe - .08), K(.055, .035, hoehe - .08)], .012, "messing", 10)
            rund(b, [(.018, 0), (.018, .012), (.008, .018)], K(.27, 0, .575), "messing", None, 14)
            b.tube([K(0, 0, .60), K(.235, 0, .66)], .005, "messing", 6)
        b.lathe([(.02, .58), (.035, .59), (.035, .61), (.02, .62)], 0, 0, "messing", 18)
        b.lathe([(.045, hoehe - .13), (.065, hoehe - .11), (.065, hoehe - .05), (.05, hoehe - .035), (.05, hoehe - .012), (.03, hoehe - .005)], 0, 0, "messing", 28)
        return b

    def rohr_():
        b, t = MeshBuilder(), MeshBuilder()
        b.lathe([(.046, -.005), (.046, .015), (.030, .025), (.022, .05), (.022, .07)], 0, 0, "messing", 24)
        for s in (-1, 1):
            b.prism([(-.028, .06), (.028, .06), (.020, .17), (-.020, .17)], [], s * .062 - .006, s * .062 + .006, side(), "messing")
            rund(b, [(.018, -.004), (.018, .010), (.010, .016)], (s * .068, 0, .15), "eiche_dunkel", QUER if s > 0 else QUER @ Matrix.Rotation(math.pi, 4, "X"), 16)
        b.box(-.068, -.028, .055, .068, .028, .068, "messing")
        # Tubus entlang -y (vorn = Objektiv)
        t.lathe([(.046, -.38), (.050, -.375), (.050, -.36), (.046, -.355), (.046, .50), (.050, .505), (.050, .52), (.046, .525), (.058, .53), (.060, .535), (.060, .74), (.057, .745), (.055, .74), (.055, .56), (.0005, .555)], 0, 0, "messing", 36)
        t.lathe([(.0462, -.34), (.0475, -.335), (.0475, .485), (.0462, .49)], 0, 0, "leder", 36)
        t.lathe([(.053, .562), (.053, .566), (.0005, .570)], 0, 0, "turmglas", 30)
        t.lathe([(.046, -.38), (.034, -.395), (.034, -.42), (.024, -.425), (.024, -.52), (.028, -.525), (.028, -.535), (.020, -.54)], 0, 0, "messing", 24)
        t.lathe([(.020, -.54), (.020, -.575), (.026, -.58), (.026, -.60), (.012, -.605), (.010, -.598), (.0005, -.598)], 0, 0, "lack_schwarz", 22)
        for s in (-1, 1):
            rund(t, [(.006, 0), (.006, .022), (.015, .022), (.015, .034), (.010, .036)], (s * .024, 0, -.45), "messing", QUER if s > 0 else QUER @ Matrix.Rotation(math.pi, 4, "X"), 16)
        rund(t, [(.053, -.03), (.056, -.028), (.056, .028), (.053, .03)], (0, 0, 0), "messing", None, 32)
        # Sucher
        q = MeshBuilder()
        q.lathe([(.007, -.12), (.010, -.115), (.010, -.09), (.008, -.085), (.008, .08), (.012, .085), (.012, .13), (.0005, .128)], 0, 0, "messing", 16)
        t.add(q, Matrix.Translation((0, .078, -.16)))
        for zz in (-.22, -.10):
            t.box(-.004, .045, zz - .004, .004, .070, zz + .004, "messing")
        b.add(t, Matrix.Translation((0, 0, .15)) @ Matrix.Rotation(math.radians(90 - neigung), 4, "X"))
        return b
    o.fix(piece(f"stativ_{hoehe}", stativ, 0))
    n = o.move(piece(f"fernrohr_{neigung}", rohr_, 0), 0, 0, hoehe, ("dreh", 55))
    o.geraet("klang", n, 0, 0, hoehe, datei="ticken")


def planetarium(o, x=0, y=0, z=0):
    """Tellurium: Sonne und fünf Planeten auf Messingarmen, jeder Arm dreht sich einzeln."""
    def fuss():
        b = MeshBuilder()
        b.lathe([(.12, 0), (.125, .008), (.115, .02), (.06, .032), (.030, .05), (.016, .08), (.012, .10), (.012, .205)], 0, 0, "eiche_dunkel", 32)
        b.lathe([(.118, .0205), (.120, .022), (.100, .026), (.098, .0245)], 0, 0, "messing", 40)
        zahnrad(b, Matrix.Translation((0, 0, .09)), .050, 48, .004, "messing", 5)
        ki.ball(b, 0, 0, .225, .034, .034, .034, "schriftgold", 26)
        return b
    o.fix(piece("telluriumfuss", fuss, 0), x, y, z, solid=False)
    for i, (r, q, m, w, a) in enumerate(((.075, .008, "k_creme", 280, .4), (.115, .012, "k_senf", -220, 2.2), (.160, .013, "lack_blau", 180, 4.0), (.205, .010, "k_ziegel", -140, 5.4), (.265, .024, "k_ziegel_hell", 100, 1.3))):
        def arm():
            b, zz = MeshBuilder(), 0
            b.lathe([(.016, -.004), (.016, .004)], 0, 0, "messing", 16)
            b.tube([(0, 0, 0), (r - .012, 0, 0), (r, 0, .012), (r, 0, .10 - i * .012)], .0022, "messing", 8)
            b.tube([(0, 0, 0), (-r * .3, 0, 0)], .0022, "messing", 8)
            ki.ball(b, -r * .3, 0, 0, .006, .006, .006, "messing", 10)
            ki.ball(b, r, 0, .10 - i * .012 + q, q, q, q, m, 20)
            if i == 2:
                b.tube([(r, 0, .078), (r + .024, 0, .082), (r + .024, 0, .092)], .0010, "messing", 5)
                ki.ball(b, r + .024, 0, .095, .0038, .0038, .0038, "papier", 10)
            if i == 4:
                reif(b, (r, 0, .10 - i * .012 + q), q * 1.55, .0022, "schriftgold", Matrix.Rotation(.35, 4, "X"), 36, 4)
            return b
        o.move(piece(f"planetenarm{i}", arm, 0), x, y, z + .180 - i * .012, ("dreh", w), a)


def sextant(o, x=0, y=0, z=0, rot=0.0):
    """Messingsextant im aufgeklappten Mahagonikasten (Deckel klappt)."""
    q = o.neu(x, y, z, rot)

    def kasten():
        b, m = MeshBuilder(), "eiche_dunkel"
        for r in ((-.15, -.14, .15, -.128), (-.15, .128, .15, .14), (-.15, -.128, -.138, .128), (.138, -.128, .15, .128)):
            b.box(r[0], r[1], 0, r[2], r[3], .075, m)
        b.box(-.138, -.128, 0, .138, .128, .010, "samt_rot")
        s = MeshBuilder()
        A = [math.radians(-125 + 70 * i / 16) for i in range(17)]
        s.prism([(.17 * math.cos(a), .17 * math.sin(a)) for a in A] + [(.150 * math.cos(a), .150 * math.sin(a)) for a in A[::-1]], [], 0, .006, plan(), "messing")
        for a in (A[0], A[-1], (A[0] + A[-1]) / 2 + .25):
            s.tube([(0, 0, .003), (.155 * math.cos(a), .155 * math.sin(a), .003)], .0045 if a != (A[0] + A[-1]) / 2 + .25 else .006, "messing", 8)
        for i in range(29):
            a = A[0] + (A[-1] - A[0]) * i / 28
            s.tube([(.160 * math.cos(a), .160 * math.sin(a), .0065), (.168 * math.cos(a), .168 * math.sin(a), .0065)], .0006, "lack_schwarz", 3)
        s.lathe([(.014, 0), (.014, .012), (.006, .016)], 0, 0, "messing", 18)
        s.box(-.018, -.003, .008, .018, .003, .038, "spiegel")
        t = MeshBuilder()
        t.lathe([(.011, -.05), (.011, .02), (.015, .024), (.015, .05), (.0005, .048)], 0, 0, "lack_schwarz", 16)
        s.add(t, Matrix.Translation((.045, -.075, .020)) @ QUER)
        s.box(-.075, -.085, .006, -.069, -.055, .036, "spiegel")
        for i, m_ in enumerate(("lack_rot", "wasserpflanze", "lack_schwarz")):
            s.lathe([(.010, .007 + i * .003), (.010, .009 + i * .003)], -.045 + i * .006, -.028, m_, 14)
        b.add(s, Matrix.Translation((0, .095, .028)))
        return b

    def deckel():
        b, m = MeshBuilder(), "eiche_dunkel"
        b.box(-.15, -.28, .0, .15, 0, .010, m)
        for r in ((-.15, -.28, .15, -.268), (-.15, -.012, .15, 0), (-.15, -.268, -.138, -.012), (.138, -.268, .15, -.012)):
            b.box(r[0], r[1], -.022, r[2], r[3], .0, m)
        b.box(-.03, -.283, -.012, .03, -.279, .004, "messing")
        for s in (-1, 1):
            b.box(s * .08 - .015, -.004, -.018, s * .08 + .015, .003, .004, "messing")
        return b
    q.fix(piece("sextantkasten", kasten, .001), solid=False)
    n = q.move(piece("sextantdeckel", deckel, .001), 0, .14, .097, ("kipp", -105))
    q.geraet("klang", n, 0, 0, .05, datei="holz")


def kartenrollen(o, x=0, y=0, z=0, hh=.45, n=7, seed=0):
    """Hoher Korb mit gerollten Seekarten."""
    def f():
        b, r = MeshBuilder(), random.Random(seed)
        for i in range(9):
            zz = .02 + i * hh / 9
            reif(b, (0, 0, zz), .125 + .012 * math.sin(i * .35), .013, "seil", None, 30, 7)
        b.lathe([(.12, 0), (.12, .012)], 0, 0, "seil", 24)
        for i in range(n):
            a, q = TAU * i / n, .062 if i else 0
            l, rr = r.uniform(.62, .95), r.uniform(.018, .027)
            k = MeshBuilder()
            k.lathe([(rr, 0), (rr, l), (rr * .72, l), (rr * .72, l - .05), (.0005, l - .05)], 0, 0, r.choice(("papier", "k_creme", "leinwand")), 16)
            k.lathe([(rr + .0006, l * .62), (rr + .0006, l * .65)], 0, 0, r.choice(("lack_rot", "lack_blau", "schriftgold")), 16)
            b.add(k, Matrix.Translation((q * math.cos(a), q * math.sin(a), .012)) @ Matrix.Rotation(.10 * (1 if i else .3), 4, Vector((-math.sin(a), math.cos(a), 0))))
        return b
    o.fix(piece(f"kartenrollen_{hh}_{n}_{seed}", f, 0), x, y, z)


def barometer(o, x, z):
    """Banjo-Barometer mit Thermometer."""
    def f():
        b, m = MeshBuilder(), "eiche_dunkel"
        um = [(-.03, .26), (-.045, .18), (-.032, .06), (-.05, .02), (-.095, -.03), (-.115, -.10), (-.085, -.175), (-.035, -.205), (0, -.24), (.035, -.205), (.085, -.175), (.115, -.10), (.095, -.03), (.05, .02), (.032, .06), (.045, .18), (.03, .26), (0, .31)]
        um = [tuple(p)[:2] for p in ki.smooth([(*p, 0) for p in um + um[:1]], 4)][:-1]
        b.prism(um, [], 0, .025, front(), m)
        k = MeshBuilder()
        zifferblatt(k, .075, "porzellan", y=-.026)
        reif(k, (0, -.028, 0), .080, .007, "messing", VORN, 40, 8)
        k.prism([(-.002, -.02), (.002, -.02), (.001, .055), (-.001, .055)], [], .031, .0325, front(), "lack_blau")
        rund(k, [(.006, 0), (.006, .004)], (0, -.030, 0), "messing", VORN, 12)
        b.add(k, Matrix.Translation((0, 0, -.10)) @ Matrix.Rotation(.5, 4, "Y"))
        b.box(-.014, -.029, .05, .014, -.025, .24, "messing")
        b.tube([(0, -.030, .065), (0, -.030, .17)], .0022, "lack_rot", 6)
        b.tube([(0, -.030, .17), (0, -.030, .23)], .0022, "glas", 6)
        rund(b, [(.0055, 0), (.0055, .004), (.001, .006)], (0, -.028, .062), "lack_rot", VORN, 10)
        return b
    o.fix(piece("barometer", f, .001), x, 0, z, solid=False)


# ---- Spielzeugmacher ---------------------------------------------------------------------------------------------------------------
BAHN_R, BAHN_X = .455, -.42                                        # Gleiskreis: Radius und Mitte auf dem Tisch


def modellbahn(o, l=1.95, w=1.24, z=.80):
    """Modellbahnanlage auf eigenem Tisch: Kreis mit Tunnel, Bahnhof, Dorf, See und Windmühle. Der Zug fährt auf E einen halben Kreis,
    der Hebel am Trafo macht Licht in den Häusern. Ursprung Tischmitte."""
    X, Y = l / 2, w / 2
    from mathutils import noise

    def gestell():
        b, m = MeshBuilder(), "eiche"
        b.box(-X, -Y, z - .09, X, Y, z - .0, "eiche")
        for q in ((-X - .02, -Y - .02, X + .02, -Y), (-X - .02, Y, X + .02, Y + .02), (-X - .02, -Y, -X, Y), (X, -Y, X + .02, Y)):
            b.box(q[0], q[1], z - .10, q[2], q[3], z + .03, "eiche_dunkel")
        for sx in (-1, 1):
            for sy in (-1, 1):
                b.box(sx * (X - .07) - .035, sy * (Y - .07) - .035, 0, sx * (X - .07) + .035, sy * (Y - .07) + .035, z - .09, m)
            b.box(sx * (X - .07) - .015, -Y + .10, .20, sx * (X - .07) + .015, Y - .10, .28, m)
        b.box(-X + .06, -.02, .215, X - .06, .02, .265, m)
        b.box(-X + .09, -Y + .12, .28, X - .09, Y - .12, .30, "kiefer")
        return b

    def baum(b, x, y, z0, s, art):
        b.lathe([(.005 * s, z0), (.004 * s, z0 + .03 * s)], x, y, "eiche_dunkel", 7)
        if art:
            for k in range(3):
                b.lathe([(.030 * s * (1 - .22 * k), z0 + (.022 + k * .024) * s), (.003, z0 + (.066 + k * .026) * s)], x, y, "k_salbei_dunkel", 11)
        else:
            for dx, dy, dz, q in ((0, 0, .052, .026), (.012, .008, .040, .018), (-.012, .004, .042, .019), (.002, -.013, .045, .017)):
                ki.ball(b, x + dx * s, y + dy * s, z0 + dz * s, q * s, q * s, q * s * .9, "wasserpflanze", 9, .1, x * 9)

    def haus(b, f, x, y, z0, w_, d_, hh, m, dach, rot=0.0, k=2):
        q, g = MeshBuilder(), MeshBuilder()
        q.box(-w_ / 2, -d_ / 2, 0, w_ / 2, d_ / 2, hh, m)
        q.prism([(-d_ / 2, hh), (d_ / 2, hh), (0, hh + d_ * .55)], [], -w_ / 2, w_ / 2, side(), m)
        for s in (-1, 1):
            a, c = (s * (d_ / 2 + .008), hh - .008), (0, hh + d_ * .55 + .001)
            q.prism([a, c, (c[0], c[1] + .006), (a[0], a[1] + .006)][::s], [], -w_ / 2 - .008, w_ / 2 + .008, side(), dach)
        q.box(w_ * .18, -.008, hh + d_ * .3, w_ * .18 + .014, .008, hh + d_ * .72, "k_ziegel")
        n = max(2, round(w_ / .032))
        for e_ in range(k):
            for i in range(n):
                xx, zz = -w_ / 2 + w_ * (i + .5) / n, hh * (e_ + .38) / k
                for s in (-1, 1):
                    if e_ == 0 and i == n // 2 and s < 0:
                        q.box(xx - .007, -d_ / 2 - .0015, 0, xx + .007, -d_ / 2, .024, "eiche_dunkel")
                        continue
                    q.box(xx - .0075, s * d_ / 2 - .0012, zz - .002, xx + .0075, s * d_ / 2 + .0012, zz + .018, "lack_weiss")
                    g.box(xx - .0055, s * d_ / 2 - .0020, zz, xx + .0055, s * d_ / 2 + .0020, zz + .016, "k_nacht")
        M = Matrix.Translation((x, y, z0)) @ Matrix.Rotation(rot, 4, "Z")
        b.add(q, M)
        f.add(g, M)

    HAEUSER = ((.50, .36, .13, .09, .085, "k_creme", "k_ziegel", .05), (.70, .40, .10, .09, .11, "k_senf", "k_taube", -.10), (.86, .33, .09, .10, .075, "k_ziegel_hell", "k_ziegel", 1.5),
               (.84, .10, .10, .08, .085, "k_nebel", "k_ziegel", 1.4), (.55, .16, .09, .08, .07, "k_creme", "k_salbei_dunkel", 3.1), (-.83, .47, .10, .08, .07, "k_ziegel_hell", "k_taube", .5), (-.42, .10, .09, .075, .065, "k_creme", "k_ziegel", 2.4))
    fenster = MeshBuilder()

    def huegel(x, y):
        """Geländehöhe über der Platte."""
        a = math.hypot(x - BAHN_X, y)
        in_ = .115 * max(0, 1 - ((x - BAHN_X + .10) / .26) ** 2 - ((y + .06) / .28) ** 2)
        eck = .16 * max(0, 1 - ((x + X) / .30) ** 2 - ((y + Y) / .34) ** 2)
        dorf = .02 * max(0, 1 - ((x - .70) / .34) ** 2 - ((y - .30) / .26) ** 2)
        frei_ = min(1, max(0, (abs(a - BAHN_R) - .035) / .05))
        return (max(in_, eck, dorf) + .008 * (noise.noise(Vector((x * 5, y * 5, 2))) + .5) * (1 if in_ + eck > .01 else .35)) * frei_

    def land():
        b, NX, NY = MeshBuilder(), 78, 50
        P = [[(-X + l * i / NX, -Y + w * j / NY) for i in range(NX + 1)] for j in range(NY + 1)]
        Q = [[(x, y, z + .001 + huegel(x, y)) for x, y in r] for r in P]
        for j in range(NY):
            for i in range(NX):
                x, y = P[j][i]
                hm = Q[j][i][2] - z
                steil = max(abs(Q[j][i][2] - Q[j][i + 1][2]), abs(Q[j][i][2] - Q[j + 1][i][2]))
                m = "k_grau" if False else ("stein_grau" if steil > .024 else ("k_salbei_dunkel" if hm > .06 else "wolle_salbei"))
                b.face([Q[j][i], Q[j][i + 1], Q[j + 1][i + 1], Q[j + 1][i]], m, True, True)
        # Gleis: Schotter, Schwellen, Schienen
        def gleis(P0, z_):
            pass
        n = 96
        for a, c, za, zc in ((.036, .024, .001, .009), (.024, -.024, .009, .009), (-.024, -.036, .009, .001)):
            for i in range(n):
                p, q = TAU * i / n, TAU * (i + 1) / n
                R0, R1 = BAHN_R + a, BAHN_R + c
                b.face([(BAHN_X + R0 * math.cos(p), R0 * math.sin(p), z + za + .001), (BAHN_X + R0 * math.cos(q), R0 * math.sin(q), z + za + .001), (BAHN_X + R1 * math.cos(q), R1 * math.sin(q), z + zc + .001), (BAHN_X + R1 * math.cos(p), R1 * math.sin(p), z + zc + .001)], "kies", True, True)
        for i in range(120):
            k = MeshBuilder()
            k.box(BAHN_R - .020, -.004, .009, BAHN_R + .020, .004, .0125, "eiche_dunkel")
            b.add(k, Matrix.Translation((BAHN_X, 0, z)) @ Matrix.Rotation(TAU * i / 120, 4, "Z"))
        for s in (-1, 1):
            reif(b, (BAHN_X, 0, z + .0140), BAHN_R + s * .0125, .0016, "edelstahl", None, 96, 5)
        # Bahnhofsgleis mit Prellbock
        gx0, gx1, gy = .13, .90, -.33
        b.box(gx0, gy - .030, z, gx1, gy + .030, z + .009, "kies")
        for i in range(32):
            xx = gx0 + .012 + i * (gx1 - gx0 - .024) / 31
            b.box(xx - .004, gy - .020, z + .009, xx + .004, gy + .020, z + .0125, "eiche_dunkel")
        for s in (-1, 1):
            b.tube([(gx0, gy + s * .0125, z + .014), (gx1, gy + s * .0125, z + .014)], .0016, "edelstahl", 5)
        for xx in (gx0 + .008, gx1 - .008):
            b.box(xx - .004, gy - .02, z + .009, xx + .004, gy + .02, z + .034, "lack_rot")
        # Bahnsteig und Bahnhof
        b.box(.20, gy - .085, z, .84, gy - .036, z + .016, "stein_hell")
        for i in range(5):
            xx = .27 + i * .125
            b.tube([(xx, gy - .062, z + .016), (xx, gy - .062, z + .065)], .0022, "schmiedeeisen", 6)
        b.prism([(gy - .092, z + .062), (gy - .062, z + .070), (gy - .034, z + .062), (gy - .034, z + .066), (gy - .062, z + .075), (gy - .092, z + .066)], [], .22, .82, side(), "k_salbei_dunkel")
        haus(b, fenster, .52, gy - .155, z, .22, .10, .085, "k_ziegel_hell", "k_taube", 0, 2)
        haus(b, fenster, .37, gy - .155, z, .09, .085, .05, "k_ziegel_hell", "k_taube", 0, 1)
        haus(b, fenster, .67, gy - .155, z, .09, .085, .05, "k_ziegel_hell", "k_taube", 0, 1)
        for x, y, w_, d_, hh, m, dach, rot in HAEUSER:
            haus(b, fenster, x, y, z + huegel(x, y) - .002, w_, d_, hh, m, dach, rot)
        # Kirche
        haus(b, fenster, .68, .22, z + .012, .075, .055, .06, "k_creme", "k_ziegel", 0, 1)
        b.box(.605, .195, z + .012, .645, .245, z + .13, "k_creme")
        b.lathe([(.034, z + .13), (.001, z + .20)], .625, .22, "k_taube", 4, False)
        # Straßen
        # See
        see = [(tuple(p)[0], tuple(p)[1]) for p in ki.smooth([(.18, .02, 0), (.32, -.06, 0), (.50, -.05, 0), (.60, -.13, 0), (.46, -.21, 0), (.26, -.20, 0), (.15, -.12, 0), (.18, .02, 0)], 6)][:-1]
        b.prism(see, [], .0055, .0062, plan(z), "wasser_still")
        b.tube([(p[0], p[1], z + .006) for p in see] + [(see[0][0], see[0][1], z + .006)], .005, "sand_fein", 6)
        b.prism([(.34, -.14), (.36, -.150), (.41, -.150), (.43, -.14), (.41, -.130), (.36, -.130)], [], .006, .014, plan(z), "lack_rot")
        b.tube([(.385, -.14, z + .014), (.385, -.14, z + .055)], .0012, "eiche", 5)
        b.face([(.387, -.14, z + .018), (.415, -.14, z + .018), (.387, -.14, z + .053)], "papier", False, True)
        # Windmühle auf dem Hügel in der Kreismitte
        mx, my = BAHN_X - .10, -.06
        mz = z + huegel(mx, my) - .004
        b.lathe([(.034, mz), (.024, mz + .085), (.027, mz + .088)], mx, my, "k_creme", 12)
        b.lathe([(.029, mz + .088), (.020, mz + .108), (.002, mz + .118)], mx, my, "k_ziegel", 12)
        # Bäume
        r = random.Random(11)
        n = 0
        while n < 46:
            x, y = r.uniform(-X + .03, X - .03), r.uniform(-Y + .03, Y - .03)
            a = math.hypot(x - BAHN_X, y)
            if abs(a - BAHN_R) < .07 or (x > .08 and y < -.28) or (.10 < x < .66 and -.25 < y < .05) or math.hypot(x - mx, y - my) < .07 or any(math.hypot(x - q[0], y - q[1]) < .085 for q in HAEUSER) or math.hypot(x - .66, y - .22) < .08:
                continue
            n += 1
            baum(b, x, y, z + huegel(x, y) - .002, r.uniform(.8, 1.35), r.random() < (.8 if huegel(x, y) > .03 else .35))
        # Tunnel: Felsschlauch über dem Gleis
        R0, a0, a1, N, K = BAHN_R, math.radians(195), math.radians(252), 16, 13
        ringe = []
        for i in range(N + 1):
            a = a0 + (a1 - a0) * i / N
            aussen, innen = [], []
            for k in range(K):
                t = math.pi * k / (K - 1)
                u = -math.cos(t)
                f_ = 1 + .16 * noise.noise(Vector((math.cos(a) * 7, math.sin(a) * 7, k * .7)))
                rr, zz = R0 + u * .125 * f_, .150 * math.sin(t) ** .75 * f_
                aussen.append((BAHN_X + rr * math.cos(a), rr * math.sin(a), z + zz))
                rr, zz = R0 + u * .034, .012 + (.062 * math.sin(t) ** .5 if 0 < k < K - 1 else 0)
                innen.append((BAHN_X + rr * math.cos(a), rr * math.sin(a), z + zz))
            ringe.append((aussen, innen))
        for (A, I), (C, J) in zip(ringe, ringe[1:]):
            for k in range(K - 1):
                hoch_ = A[k][2] - z > .11
                b.face([A[k], C[k], C[k + 1], A[k + 1]], "k_salbei_dunkel" if hoch_ else "stein_grau", True, True)
                b.face([I[k], I[k + 1], J[k + 1], J[k]], "lack_schwarz", True, True)
        for (A, I), s in ((ringe[0], 1), (ringe[-1], -1)):
            for k in range(K - 1):
                b.face([A[k], A[k + 1], I[k + 1], I[k]][::s], "ziegel_dunkel", False, True)
        # Signal und Bahnübergang
        for ang in (30, 330):
            a = math.radians(ang)
            x, y = BAHN_X + (BAHN_R + .055) * math.cos(a), (BAHN_R + .055) * math.sin(a)
            b.tube([(x, y, z), (x, y, z + .085)], .0022, "lack_weiss", 6)
            b.box(x - .002, y - .004, z + .070, x + .032, y + .004, z + .078, "lack_rot")
        return b

    def zug():
        """Dampflok, Tender und drei Wagen auf dem Gleiskreis; Ursprung Kreismitte, Schienenoberkante z = 0."""
        b = MeshBuilder()

        def raeder(q, ys, r_, d=.0135):
            for yy in ys:
                for s in (-1, 1):
                    rund(q, [(r_ + .0015, -.001), (r_ + .0015, .0005), (r_, .001), (r_, .0035), (r_ * .5, .004)], (s * d, yy, r_), "lack_rot", QUER if s > 0 else QUER @ Matrix.Rotation(math.pi, 4, "X"), 16)

        def lok():
            q = MeshBuilder()
            q.box(-.013, -.066, .014, .013, .060, .020, "lack_schwarz")
            rund(q, [(.0135, 0), (.0145, .002), (.0145, .083), (.0125, .087), (.001, .088)], (0, .022, .036), "lack_gruen", VORN, 22)
            for yy in (-.004, -.028, -.052):
                reif(q, (0, yy, .036), .0147, .0007, "schriftgold", VORN, 22, 4)
            rund(q, [(.0125, 0), (.0125, .004), (.004, .006)], (0, -.0655, .036), "lack_schwarz", VORN, 20)
            q.box(-.0165, .020, .020, .0165, .056, .058, "lack_gruen")
            q.prism([(-.020, .058), (.020, .058), (.015, .064), (-.015, .064)], [], .015, .062, lambda u, v, d: (u, d, v), "lack_schwarz")
            for s in (-1, 1):
                q.box(s * .0166 - .0004, .028, .036, s * .0166 + .0004, .048, .052, "k_nacht")
                q.tube([(s * .0175, -.040, .0105), (s * .0175, .018, .0105)], .0013, "edelstahl", 6)
                q.box(s * .0165 - .004, -.060, .010, s * .0165 + .004, -.044, .020, "lack_rot")
            q.lathe([(.0045, .048), (.004, .064), (.0065, .068), (.0065, .071), (.004, .071)], 0, -.052, "lack_schwarz", 14)
            q.lathe([(.0055, .048), (.0055, .053), (.001, .058)], 0, -.030, "messing", 12)
            q.lathe([(.004, .048), (.004, .055), (.001, .057)], 0, -.008, "messing", 12)
            q.box(-.015, -.070, .012, .015, -.066, .020, "lack_rot")
            for s in (-1, 1):
                rund(q, [(.003, 0), (.003, .003)], (s * .010, -.070, .023), "leuchtweiss", VORN, 10)
            raeder(q, (-.052,), .0065)
            raeder(q, (-.026, -.004, .018), .0105)
            raeder(q, (.045,), .0065)
            return q

        def tender():
            q = MeshBuilder()
            q.box(-.013, -.034, .014, .013, .034, .020, "lack_schwarz")
            q.box(-.016, -.032, .020, .016, .032, .046, "lack_gruen")
            q.box(-.013, -.026, .046, .013, .020, .050, "gummi")
            for s in (-1, 1):
                q.box(s * .0162 - .0003, -.027, .0245, s * .0162 + .0003, .027, .0255, "schriftgold")
            raeder(q, (-.022, .0, .022), .0065)
            return q

        def wagen(m, m2):
            q = MeshBuilder()
            q.box(-.013, -.058, .013, .013, .058, .018, "lack_schwarz")
            q.box(-.0165, -.056, .018, .0165, .056, .052, m)
            q.box(-.0168, -.0565, .033, .0168, .0565, .0345, m2)
            q.prism([(-.0185, .052), (.0185, .052), (.014, .059), (.006, .062), (-.006, .062), (-.014, .059)], [], -.059, .059, lambda u, v, d: (u, d, v), "k_grau")
            for i in range(6):
                for s in (-1, 1):
                    q.box(s * .0168 - .0004, -.050 + i * .0175, .037, s * .0168 + .0004, -.0385 + i * .0175, .048, "k_creme")
            raeder(q, (-.044, -.032, .032, .044), .0060)
            return q
        pos = 0.0
        teile = [(lok(), .136), (tender(), .072), (wagen("lack_wein", "schriftgold"), .122), (wagen("lack_wein", "schriftgold"), .122), (wagen("k_nacht", "schriftgold"), .122)]
        ges = sum(t[1] for t in teile)
        for q, l_ in teile:
            a = (pos + l_ / 2 - ges / 2) / BAHN_R
            pos += l_
            b.add(q, Matrix.Rotation(-a, 4, "Z") @ Matrix.Translation((BAHN_R, 0, .0)))
        for i in range(4):
            pass
        return b

    def fluegel():
        b = MeshBuilder()
        for i in range(4):
            q = MeshBuilder()
            q.box(-.001, -.002, 0, .001, .002, .070, "eiche_dunkel")
            q.box(-.0006, .002, .016, .0006, .016, .068, "leinwand")
            b.add(q, Matrix.Rotation(HALF * i + .4, 4, "X"))
        rund(b, [(.005, -.012), (.005, .003), (.001, .006)], (0, 0, 0), "messing", QUER, 10)
        return b

    def trafo():
        b = MeshBuilder()
        b.prism([(-.055, 0), (.055, 0), (.055, .055), (-.030, .055), (-.055, .030)], [], -.075, .075, side(), "lack_schwarz")
        b.box(-.06, -.030, .055, .06, .045, .057, "edelstahl")
        for i in range(9):
            a = math.radians(200 - i * 27)
            b.box(-.03 + .024 * math.cos(a) - .001, .008 + .024 * math.sin(a) - .001, .057, -.03 + .024 * math.cos(a) + .001, .008 + .024 * math.sin(a) + .001, .058, "lack_rot")
        b.lathe([(.013, .057), (.014, .070), (.010, .073), (.001, .074)], -.03, .008, "lack_rot", 18)
        for i in range(2):
            b.tube([(-.02 + i * .04, .055, .02), (-.05 + i * .06, .13, .003), (-.10 + i * .05, .20, .003)], .0018, ("lack_rot", "lack_gelb")[i], 5)
        return b

    def hebel():
        b = MeshBuilder()
        b.box(-.005, -.004, 0, .005, .004, .020, "edelstahl")
        ki.ball(b, 0, 0, .024, .007, .007, .007, "lack_gelb", 12)
        return b
    o.fix(piece(f"bahntisch_{l}_{w}_{z}", gestell, .003))
    o.fix(piece("bahnland", land, 0), solid=False)
    if "bahnfenster" not in h.CACHE:
        piece("bahnfenster", lambda: fenster, 0)
    o.fix(h.CACHE["bahnfenster"], solid=False)
    n = o.move(piece("modellzug", zug, 0), BAHN_X, 0, z + .0156, ("dreh", 180), math.radians(20))
    o.geraet("klang", n, 0, 0, z, datei="motor")
    mx, my = BAHN_X - .10, -.06
    n = o.move(piece("muehlenfluegel", fluegel, 0), mx, my - .040, z + huegel(mx, my) + .078, ("kipp", 360), HALF)
    q = o.neu(X - .16, -Y + .09, z)
    q.fix(piece("bahntrafo", trafo, .001), 0, 0, .002, solid=False)
    n = q.move(piece("trafohebel", hebel, 0), .035, .008, .058, ("kipp", -40))
    q.geraet("leuchten", n, netz="bahnfenster", mat="leuchtschrift")
    q.geraet("klang", n, 0, 0, .05, datei="klick")


def marionette(o, x, z, arm=.34):
    """Holzpuppe an Fäden, hängt an einem Wandarm und schwingt auf E."""
    def halter():
        b = MeshBuilder()
        b.box(-.025, -.014, -.12, .025, 0, .05, "eiche_dunkel")
        b.tube([(0, 0, .02), (0, -arm, .02), (0, -arm - .012, .034)], .008, "schmiedeeisen", 8)
        b.tube([(0, -.008, -.09), (0, -arm * .7, .015)], .006, "schmiedeeisen", 8)
        return b

    def puppe():
        b, m = MeshBuilder(), "kiefer"
        q = MeshBuilder()                                             # von vorn gesehen: x rechts, -y vorn
        q.box(-.09, -.012, -.085, .09, .012, -.070, "eiche")
        q.box(-.012, -.075, -.070, .012, .075, -.056, "eiche")
        q.tube([(0, 0, -.056), (0, 0, -.02), (0, 0, .012)], .0015, "seil", 5)
        Z = -.46                                                      # Halsansatz
        ki.ball(q, 0, 0, Z + .058, .046, .044, .050, "k_creme", 24)
        rund(q, [(.0075, 0), (.0055, .055), (.001, .062)], (0, -.040, Z + .055), "k_ziegel_hell", VORN, 12)
        for s in (-1, 1):
            ki.ball(q, s * .017, -.038, Z + .070, .0085, .006, .0095, "papier", 12)
            ki.ball(q, s * .017, -.0435, Z + .070, .0042, .003, .0050, "lack_schwarz", 10)
            ki.ball(q, s * .030, -.033, Z + .048, .008, .004, .007, "k_ziegel_hell", 10)
        q.tube([(-.016, -.038, Z + .034), (0, -.042, Z + .029), (.016, -.038, Z + .034)], .0018, "lack_rot", 6)
        q.lathe([(.052, Z + .092), (.050, Z + .096), (.036, Z + .100), (.030, Z + .135), (.004, Z + .165)], 0, 0, "lack_gelb", 24)
        q.lathe([(.0372, Z + .100), (.0360, Z + .110)], 0, 0, "lack_rot", 24)
        q.lathe([(.012, Z - .005), (.012, Z + .016)], 0, 0, m, 12)
        q.lathe([(.036, Z - .115), (.044, Z - .09), (.040, Z - .03), (.026, Z - .004), (.010, Z)], 0, 0, "lack_gelb", 22)   # Hemd
        q.lathe([(.046, Z - .160), (.047, Z - .12), (.044, Z - .095), (.036, Z - .092)], 0, 0, "lack_rot", 22)              # Hose
        for s in (-1, 1):
            q.box(s * .020 - .004, -.045, Z - .10, s * .020 + .004, -.036, Z - .03, "lack_rot")
            P = lambda a, c, r_, mm: (q.tube([a, c], r_, mm, 10), ki.ball(q, *c, r_ * 1.25, r_ * 1.25, r_ * 1.25, mm, 10))
            hoch = s > 0
            P((s * .040, 0, Z - .020), (s * .085, -.010, Z - .075 if not hoch else Z - .030), .0100, "lack_gelb")
            hand = (s * .100, -.045, Z - .135) if not hoch else (s * .125, -.035, Z + .045)
            P((s * .085, -.010, Z - .075 if not hoch else Z - .030), hand, .0078, m)
            ki.ball(q, *hand, .014, .010, .014, m, 12)
            q.lathe([(.024, Z - .195), (.022, Z - .155)], s * .022, 0, "lack_rot", 14)
            knie = (s * .026, -.018 * (1 if hoch else -.2), Z - .245)
            P((s * .023, 0, Z - .19), knie, .0085, m)
            fuss = (s * .028, .004, Z - .325)
            P(knie, fuss, .0078, m)
            q.lathe([(.0092, Z - .312), (.0092, Z - .285)], s * .0275, .002, "k_creme", 10)
            loft(q, [[(p[0], p[1] - .014, zz) for p in ellipse_ring(s * .028, 0, .017 * k, .032 * k, 0, 2.3, 18)] for k, zz in ((1, Z - .350), (1.05, Z - .342), (.95, Z - .328), (.6, Z - .318))], "eiche_dunkel")
            q.tube([hand, (s * .085, 0, -.080)], .0007, "papier", 4)
            q.tube([knie, (s * .008, -.070, -.066)], .0007, "papier", 4)
            q.tube([(s * .040, 0, Z + .085), (s * .03, 0, -.080)], .0007, "papier", 4)
        q.prism([(-.022, .010), (0, 0), (-.022, -.010)], [], .036, .046, lambda u, v, d: (u, -d, Z - .012 + v), "lack_blau")
        q.prism([(.022, .010), (0, 0), (.022, -.010)], [], .036, .046, lambda u, v, d: (u, -d, Z - .012 + v), "lack_blau")
        b.add(q, Matrix.Rotation(-HALF, 4, "Z"))
        return b
    o.fix(piece(f"puppenarm_{arm}", halter, .001), x, 0, z, solid=False)
    n = o.move(piece("marionette", puppe, 0), x, -arm, z, ("pendel", 20), HALF)
    o.geraet("klang", n, x, -arm, z - .5, datei="holz")


def lochwand(o, w=1.5, hh=.75, z=1.55):
    """Werkzeugwand: gelochte Platte mit gemalten Umrissen und Haken."""
    def f():
        b = MeshBuilder()
        b.box(-w / 2, -.012, z - hh / 2, w / 2, 0, z + hh / 2, "k_senf")
        b.sweep(rect(-w / 2, z - hh / 2, w / 2, z + hh / 2), [(0, 0), (0, .020), (-.022, .020), (-.022, 0)], front(), "eiche", closed=True)
        for i in range(int(w / .05) - 1):
            for j in range(int(hh / .05) - 1):
                xx, zz = -w / 2 + .05 + i * .05, z - hh / 2 + .05 + j * .05
                b.face([(xx + .0035 * math.cos(TAU * k / 6), -.0124, zz + .0035 * math.sin(TAU * k / 6)) for k in range(6)], "lack_schwarz", False, True)
        return b
    o.fix(piece(f"lochwand_{w}_{hh}_{z}", f, 0), solid=False)


def stechbeitel(o, x, z, n=6):
    """Leiste mit Stechbeiteln und Feilen."""
    def f():
        b = MeshBuilder()
        b.box(-n * .03, -.055, -.012, n * .03, -.012, .012, "eiche")
        for i in range(n):
            xx = -n * .03 + .03 + i * .06
            b.lathe([(.008, .012), (.013, .018), (.014, .07), (.011, .10), (.013, .108), (.004, .112)], xx, -.034, ("eiche_dunkel", "lack_rot", "kiefer")[i % 3], 14)
            b.box(xx - .003 - i * .0012, -.0365, -.13 - .008 * (i % 3), xx + .003 + i * .0012, -.0325, .0, "edelstahl")
        return b
    o.fix(piece(f"stechbeitel_{n}", f, 0), x, 0, z, solid=False)


def farbdosen(o, x, y, z, seed=0):
    """Dosen mit Spielzeuglack und Pinselglas."""
    def f():
        b, r = MeshBuilder(), random.Random(seed)
        for i, m in enumerate(("lack_rot", "lack_blau", "lack_gelb", "lack_gruen", "lack_weiss")):
            xx, yy, q = -.17 + i * .085, r.uniform(-.02, .02), .034
            b.lathe([(q, 0), (q + .001, .002), (q, .004), (q, .068), (q + .001, .070), (q + .0015, .073), (q - .004, .073), (q - .005, .062), (.0005, .062)], xx, yy, "edelstahl", 24)
            b.lathe([(q + .0005, .012), (q + .0005, .058)], xx, yy, m, 24)
            b.lathe([(q - .0055, .0622), (.0005, .0626)], xx, yy, m, 24)
            b.tube([(xx + .02, yy + .026, .073), (xx + .012, yy + .034, .055), (xx - .02, yy + .028, .073)], .0012, m, 5)
        b.lathe([(.030, 0), (.031, .085), (.028, .085), (.027, .006), (.0005, .005)], .26, 0, "glas", 20)
        for i in range(6):
            a = TAU * i / 6
            p, q = Vector((.26 + .012 * math.cos(a), .012 * math.sin(a), .008)), Vector((.26 + .034 * math.cos(a), .034 * math.sin(a), .20 + .01 * (i % 3)))
            b.tube([p, q], .0028, ("lack_rot", "kiefer", "lack_blau")[i % 3], 6)
            d = (q - p).normalized()
            b.tube([q, q + d * .012], .0038, "messing", 6)
            b.tube([q + d * .012, q + d * .034], .0034, ("leder", "papier", "lack_rot")[i % 3], 6)
        return b
    o.fix(piece(f"farbdosen_{seed}", f, 0), x, y, z, solid=False)


def spielregal(o, w=1.6, hh=2.0, n=5, m="lack_rot", inhalt=()):
    """Regal für Spielzeug, inhalt = je Boden eine Liste (x, Funktion(ort))."""
    q = o.neu(-w / 2)

    def f():
        b = la.wall_shelf(w, hh, .36, m, n, .10, False, "lack_creme")
        b.box(-.012, -.372, hh, w + .012, 0, hh + .028, m)
        return b
    q.fix(piece(f"spielregal_{w}_{hh}_{n}_{m}", f, .002))
    for z, dinge in zip(la.levels(hh, n, .10), inhalt):
        for x, fn in dinge:
            fn(o.neu(x, -.18, z + .002))


def spielzeug(art, rot=0.0, masse=.4, **k):
    """Fertiges Spielzeug zum Anfassen: teddy, auto, ringe, zug, kreisel, xylophon."""
    def stellen(o):
        if art == "teddy":
            lose(o, piece("a_teddy", lambda: ki.teddy("stoff_ziegel"), 0), 0, 0, 0, rot, masse)
        elif art == "auto":
            m = k.get("m", "k_ziegel")
            lose(o, piece("a_holzauto_" + m, lambda: ki.holzauto(m), 0), 0, 0, 0, rot, masse)
        elif art == "ringe":
            lose(o, piece("a_ringe", ki.ringpyramide, 0), 0, 0, 0, rot, masse)
        elif art == "xylophon":
            o.fix(piece("a_xylophon", ki.xylophon, 0), 0, 0, 0, rot, solid=False)
        elif art == "abakus":
            o.fix(piece("a_abakus", ki.abakus, 0), -.17, 0, 0, rot, solid=False)
        elif art == "ente":
            def f():
                b = MeshBuilder()
                ki.ball(b, 0, .01, .085, .045, .075, .045, "lack_gelb", 20)
                ki.ball(b, 0, -.055, .150, .032, .034, .032, "lack_gelb", 18)
                b.box(-.014, -.115, .140, .014, -.080, .150, "lack_orange")
                for s in (-1, 1):
                    ki.ball(b, s * .022, -.075, .160, .005, .005, .006, "lack_schwarz", 8)
                    ki.ball(b, s * .046, .02, .090, .010, .045, .024, "k_senf", 14)
                    for yy in (-.035, .05):
                        rund(b, [(.024, 0), (.026, .003), (.026, .009), (.022, .012), (.004, .014)], (s * .040, yy, .026), "lack_rot", QUER if s > 0 else QUER @ Matrix.Rotation(math.pi, 4, "X"), 18)
                b.box(-.038, -.055, .030, .038, .070, .045, "kiefer")
                return b
            lose(o, piece("a_ziehente", f, 0), 0, 0, 0, rot, masse)
        elif art == "kreisel":
            def f():
                b = MeshBuilder()
                b.lathe([(.002, 0), (.012, .016), (.050, .042), (.054, .052), (.046, .062), (.014, .072), (.006, .078), (.006, .115), (.010, .118), (.010, .128), (.002, .130)], 0, 0, "lack_rot", 28)
                for r_, z_, m in ((.0525, .046, "lack_gelb"), (.047, .0615, "lack_blau"), (.033, .0665, "lack_gelb")):
                    reif(b, (0, 0, z_), r_, .0025, m, None, 28, 5)
                k_ = MeshBuilder()
                k_.add(b, Matrix.Translation((0, 0, .012)) @ Matrix.Rotation(.95, 4, "X"))
                zz = min(p[2] for p in k_.v)
                k_.v = [(p[0], p[1], p[2] - zz) for p in k_.v]
                return k_
            o.fix(piece("a_kreisel", f, 0), 0, 0, 0, rot, solid=False)
        elif art == "nussknacker":
            def f():
                b = MeshBuilder()
                b.box(-.055, -.045, 0, .055, .045, .022, "eiche_dunkel")
                for s in (-1, 1):
                    b.lathe([(.017, .022), (.019, .06), (.017, .14)], s * .021, 0, "lack_schwarz" if False else "k_creme", 14)
                    b.lathe([(.020, .022), (.020, .055)], s * .021, 0, "lack_schwarz", 14)
                    b.tube([(s * .050, 0, .245), (s * .062, -.004, .19), (s * .056, -.012, .145)], .012, "lack_rot", 10)
                    ki.ball(b, s * .056, -.013, .136, .012, .012, .012, "k_creme", 10)
                    ki.ball(b, s * .048, 0, .252, .017, .015, .012, "schriftgold", 12)
                    ki.ball(b, s * .013, -.030, .315, .005, .004, .006, "lack_schwarz", 8)
                b.lathe([(.040, .14), (.043, .16), (.036, .19), (.044, .24), (.040, .258), (.015, .265)], 0, 0, "lack_rot", 22)
                b.lathe([(.0425, .172), (.0375, .186)], 0, 0, "lack_schwarz", 22)
                b.lathe([(.016, .26), (.030, .275), (.034, .30), (.032, .335)], 0, 0, "k_creme", 20)
                b.box(-.016, -.037, .270, .016, -.026, .292, "papier")
                b.box(-.018, -.0345, .294, .018, -.029, .300, "lack_schwarz")
                b.box(-.012, -.0385, .240, .012, -.030, .276, "k_creme")
                b.lathe([(.036, .335), (.037, .34), (.034, .40), (.036, .404), (.030, .41), (.001, .412)], 0, 0, "lack_schwarz", 22)
                b.lathe([(.0375, .340), (.0372, .350)], 0, 0, "schriftgold", 22)
                b.box(-.008, -.040, .365, .008, -.034, .385, "schriftgold")
                for i in range(3):
                    ki.ball(b, 0, -.044 + .003 * abs(i - 1), .200 + i * .020, .004, .003, .004, "schriftgold", 8)
                return b
            lose(o, piece("a_nussknacker", f, 0), 0, 0, 0, rot, masse)
    return stellen


def puppenhaus(o, x=0, y=0, z=0):
    o.fix(piece("a_puppenhaus", ki.puppenhaus, 0), x - .43, y, z)


def zirkel(o, x, y, z):
    """Kartenzirkel und Parallellineal aus Messing, liegen auf der Karte."""
    def f():
        b = MeshBuilder()
        for s in (-1, 1):
            b.tube([(0, .07, .004), (s * .022, -.03, .004)], .0032, "messing", 8)
            b.tube([(s * .022, -.03, .004), (s * .030, -.075, .002)], .0014, "edelstahl", 6)
        b.lathe([(.007, 0), (.007, .010), (.004, .012)], 0, .072, "messing", 14)
        q = MeshBuilder()
        for yy in (0, .032):
            q.box(-.14, yy, 0, .14, yy + .022, .004, "eiche_dunkel")
            q.box(-.14, yy + .001, .004, .14, yy + .003, .0045, "schriftgold")
        for xx in (-.09, .07):
            q.tube([(xx, .011, .006), (xx + .02, .043, .006)], .0022, "messing", 6)
        b.add(q, Matrix.Translation((.05, -.17, 0)) @ Matrix.Rotation(.25, 4, "Z"))
        return b
    o.fix(piece("zirkel", f, 0), x, y, z, solid=False)


def buch2(E):
    """2. OG: Wohnung des Buchhändlerpaars. Bibliothek zur Straße, Küche in der Kammer, ruhiges Schlafzimmer zum Hof."""
    U, K0, K1, B = E.U, E.K0, E.K1, E.hof
    blindfenster(E)
    E.huelle(kammer=E.tuer(4.4, "+", "+", "glas"))
    E.wand("y", 5.20, 0, U, E.tuer(U - 1.3, "+", "-", "glas"))
    E.wand("y", 7.30, 0, U, E.tuer(B - .75, "+", "+"), E.tuer(U - 1.05, "+", "-"))
    E.wand("u", B - .02, 7.44, Y1)
    # Bibliothek
    R = E.raum("wohnen", 0, T, U, 5.20, "tapete_damast_gruen", "parkett", stuck=.16, stoff="leinen_natur", gardine=True)
    R.lampe("Chandelier_01", 2.45, 2.9, 1.5, 7.0, .75)
    for y, s in ((1.48, 3), (4.17, 4)):
        buecherwand(R.an("B", y), 2.0, 2.45, "eiche_dunkel", 7, s)
    R.an("B", 2.825).p("vintage_grandfather_clock_01", 0, -.23, scale=.85, an="klang:gong")
    R.an("N", 1.75).p("Sofa_01", 0, -.62, scale=1.25)
    R.an("N", 1.75).p("throw_pillows_01", -.50, -.46, .50, 12, first=True, solid=False, scale=.9)
    R.bild("N", 1.75, 1.72, "gemaelde_2", 1.1, .8)
    R.teppich(.85, 1.55, 3.75, 4.05, "teppich")
    o = R.frei(2.05, 2.75, "F", .012)
    o.p("CoffeeTable_01")
    o.p("chess_set", -.38, 0, .52, 8, mass=1.0, scale=.75)
    buchstapel(o, 4, .45, .12, .52, 5)
    o.p("round_spectacles", .42, -.22, .52, 30, mass=.1)
    for y, d in ((2.2, -78), (3.45, -104)):
        R.frei(3.62, y, d, .012).p("ArmChair_01")
    R.frei(3.72, 2.82, "B", .012).p("side_table_tall_01", mass=5.0, scale=.72)
    R.frei(3.72, 2.82, "B", .012).p("vintage_oil_lamp", 0, 0, .547, an="licht", lz=.28, scale=.62, energie=.6, solid=False)
    o = R.an("F", 1.62)
    o.p("GothicCommode_01", 0, -.32)
    globus(o, -.32, -.30, 1.212)
    o.p("marble_bust_01", .34, -.30, 1.212, -12, mass=6.0, scale=.72)
    R.an("F", 2.95).p("potted_plant_02", 0, -.40, 0, 40, scale=.95)
    R.an("F", 1.62).p("fancy_picture_frame_02", 0, 0, 1.98, mode="wall")
    # Diele
    R = E.raum("diele", 0, 5.34, U, 7.30, "wand_flur", "parkett", paneel=.95, paneelfarbe="k_salbei")
    R.lampe(u=U - 1.4)
    R.lampe(u=1.4)
    buecherwand(R.an("B", 6.32), 1.8, 2.45, "eiche_dunkel", 7, 8)
    R.an("S", 1.75).p("chinese_console_table", 0, -.24, scale=.9)
    R.an("S", 1.75).p("antique_ceramic_vase_01", -.55, -.22, .595, 0, mass=2.0, scale=.9)
    R.an("S", 1.75).p("ornate_mirror_01", .1, 0, 1.55, mode="wall", scale=1.2)
    buchstapel(R.an("S", 1.75), 5, .45, -.2, .595, 9)
    garderobe(R.an("F", 5.78), .6, 2, 1)
    schuhe(R.an("F", 5.78), "leder", 0, -.2)
    R.teppich(1.0, 5.9, 4.2, 6.8, "teppich_rot")
    # Schlafzimmer
    R = E.raum("schlafen", 0, 7.44, B - .02, Y1, "tapete_streifen_blau", "parkett", stuck=.12, stoff="leinen_taube", gardine=True)
    R.lampe()
    bett(R.an("B", 10.0), 1.6, "eiche_dunkel", "stoff_salbei")
    schrank(R.an("S", .95))
    R.teppich(1.0, 8.6, 2.75, 10.9, "teppich_blau")
    R.an("F", 9.7).p("chinese_stool", 0, -.32, mass=4.0, scale=.8)
    buchstapel(R.an("F", 9.7), 3, 0, -.3, .505, 12)
    R.bild("B", 10.0, 1.75, "gemaelde_5", .9, .66)
    # Bad
    R = E.raum("bad", B + .12, 7.44, U, Y1, "wand_bad", "boden_bad", kachel=("fliesen", 1.45), stuck=.06, vorhang="rollo", stoff="stoff_weiss", heizung=False)
    R.lampe(energie=1.0, reichweite=4.5)
    wanne(R.an("N", (B + .12 + U) / 2 - .06))
    waschbecken(R.an("F", 9.55))
    wc(R.an("F", 8.65))
    handtuch(R.an("B", 9.4), "stoff_taube")
    R.an("B", 10.35).p("side_table_01", 0, -.26, mass=5.0, scale=.8)
    R.an("B", 10.35).p("rubber_duck_toy", 0, -.24, .44, 200, mass=.2, scale=.4)
    # Küche
    R = E.raum("kueche", K0, T, K1, 5.86, "wand_kueche", "boden_schach", vorhang="gardine", stoff="vorhang_b", stuck=.10)
    R.lampe(u=K0 + 1.2, y=1.9)
    R.lampe(u=K0 + 1.35, y=4.4)
    kueche(R.an("F", 3.0).neu(-1.2), "lack_petrol", "eiche", "fliesen", "porzellan", "l")
    o = R.an("B", 1.75, .42)
    tisch(o.neu(0, 0, 0, HALF), .74, 1.0)
    for x, d in ((-.72, 90), (.72, -90)):
        o.p("painted_wooden_chair_01", x, 0, 0, d, mass=4.0)
    o.p("jug_01", -.05, .12, .752, 30, mass=.8)
    o.p("wooden_bowl_01", .12, -.12, .752, 0, mass=.5)
    o.p("food_apple_01", .13, -.10, .79, 0, mass=.15, scale=.85)
    R.an("N", K0 + 1.0).p("painted_wooden_cabinet_02", 0, -.40, scale=.92)
    R.an("B", 2.95).p("wall_clock", 0, 0, 1.95, mode="wall")


def buch3(E):
    """3. OG: Studenten-WG. Diele als gemeinsames Wohnzimmer, zur Straße eine Botanikerin und ein Musiker, zum Hof ein Architekturstudent."""
    U, K0, K1, B = E.U, E.K0, E.K1, E.hof
    E.H.n = 1000 * E.k                                        # eindeutige Objektnamen je Etage
    blindfenster(E)
    E.huelle(kammer=E.tuer(5.22, "+", "+", "glas"))
    E.wand("y", 4.55, 0, U, E.tuer(1.52, "-", "+", mat="k_salbei"), E.tuer(2.86, "-", "-", mat="k_ziegel_hell"))
    E.wand("u", 2.15, T, 4.55)
    E.wand("y", 7.30, 0, U, E.tuer(B - .75, "+", "+", mat="k_senf"), E.tuer(U - .62, "+", "+"))
    E.wand("u", B - .02, 7.44, Y1)

    # Diele: Sofaecke, Fahrrad an der Wand, Putzplan
    R = E.raum("diele", 0, 4.69, U, 7.30, "wand_weiss", "parkett_eiche", waende=dict(B="wand_gruen"), stuck=.06)
    R.lampe("modern_ceiling_lamp_01", 1.35, 6.0, 1.1, 6.0, .85)
    R.lampe(u=3.9, y=6.0)
    o = R.an("B", 6.0)
    o.p("sofa_02", 0, -.45)
    o.p("throw_pillows_01", .52, -.36, .40, -14, first=True, solid=False, scale=.85)
    radhaken(o, 2.03)
    fahrrad(o, 0, -.31, 1.24, "lack_gelb", False)
    R.teppich(.55, 4.95, 2.6, 7.05, "teppich_blau")
    o = R.frei(1.62, 6.0, "F", .012)
    o.p("modern_coffee_table_01", 0, 0, 0, 0)
    o.p("gamepad", -.06, .28, .392, 30, mass=.2, scale=.7)
    o.p("wooden_bowl_02", .10, -.05, .392, 0, mass=.3)
    buchstapel(o, 2, -.05, -.38, .392, 4)
    R.frei(2.62, 6.85, 60).p("Ottoman_01", 0, 0, 0, 0, mass=9.0, scale=.72)
    putzplan(R.an("S", 4.80), 1.55)
    o = R.an("S", 3.98)
    regal(o, .86, 1.05, "kiefer", 3, "bunt", 6, [("rubber_duck_toy", dict(scale=.6)), ("wooden_bowl_02", {})], voll=1.0)
    o.p("dartboard", 0, 0, 1.75, mode="wall")
    o.p("potted_plant_04", -.28, -.15, 1.076, 0, mass=.5)
    o.p("football", .20, -.15, 1.076, 0, only=["inflated"], scale=.9, solid=False)
    o = R.an("N", 3.45)
    garderobe(o, .96, 3, 2)
    schuhe(o, "leder", -.30, -.2)
    schuhe(o, "k_ziegel", .02, -.17)
    skateboard(o, .1, -.42, 0, .05)
    lichterkette(R.an("N", .92), 1.5, 2.25, 1, 3, an="l")
    plakat(R.an("N", .92), "festival", 1.45, .56, .80)

    # Zimmer der Botanikerin: Hochbett mit Arbeitsplatz, Pflanzen
    R = E.raum("zimmer_lea", 0, T, 2.15, 4.55, "wand_eltern", "dielen", vorhang="rollo", stoff="leinen_natur", stuck=.06)
    R.lampe(u=1.45, y=2.0)
    o = R.an("B", 3.47)
    hochbett(o, leiter="r", decke="stoff_salbei")
    o.p("classic_laptop", -.12, -.30, .747, 0, scale=.62, solid=False)
    o.p("desk_lamp_arm_01", -.70, -.30, .747, 0, scale=.55, an="licht", lz=.40, ly=-.10, solid=False, reichweite=2.6)
    o.p("vintage_microscope", .42, -.22, .747, -20, mass=1.2, scale=.85)
    o.p("stationery_supplies", .22, -.16, .747, 0, only=["pencilcup"], solid=False)
    o.fix(piece("buchreihe_0.8_0.24_bunt_2", lambda: reihe(.8, .24, "bunt", 2), 0), -.94, -.19, 1.193, solid=False)
    zimmerpflanzen(o, (("calathea_orbifolia_01", .15, -.11, 1.193), ("fern_02", .70, -.11, 1.193)))
    R.frei(1.05, 3.35, "B").p("wooden_stool_01", 0, 0, 0, 10, mass=3.0)
    o = R.an("B", 1.90)
    o.p("steel_frame_shelves_02", 0, -.26, scale=.92)
    for x, y, z, a in ((-.12, -.26, 1.905, "fern_02"), (.12, -.22, 1.45, "calathea_orbifolia_01"), (-.13, -.28, 1.45, "anthurium_botany_01"), (.0, -.25, .99, "periwinkle_plant")):
        o.p("blume:" + a, x, y, z + .03, x * 500, solid=False)
    o.p("watering_can_metal_01", 0, -.25, .13, 80, mass=.8)
    o.p("seeding_tray_01", .13, -.25, .57, 5, solid=False)
    o.p("trowel_01", -.13, -.26, .57, 90, mass=.3, scale=.8)
    kleiderstange(R.an("F", 1.42), .95, 5, 3)
    R.frei(.62, 1.02, -20).fix(piece("sitzsack_senf", lambda: ki.sitzsack("stoff_senf"), 0))
    plakat(R.an("F", 2.55), "blatt", 1.55, .50, .72)
    plakat(R.an("F", 3.18), "kakteen", 1.55, .42, .60, rahmen="kiefer")

    # Zimmer des Musikers
    R = E.raum("zimmer_max", 2.29, T, U, 4.55, "wand_atelier", "dielen", waende=dict(F="wand_musik", B="wand_atelier"), stoff="leinen_nacht", stuck=.06)
    R.lampe(u=3.6, y=2.4)
    o = R.an("N", U - .72)
    palettenbett(o, 1.2, decke="stoff_blau")
    o = R.an("F", 3.45)
    leuchtschrift(o, "encore!", 1.72, .52)
    o = R.an("F", 1.55)
    tasten(o, 0, -.22)
    R.frei(4.55, 1.55, "F").p("metal_stool_02", 0, 0, 0, 0, mass=4.0)
    verstaerker(R.an("F", 2.30), 0, -.18)
    o = R.an("B", 1.55)
    schreibtisch(o, 1.25, .58, "eiche", "lack_schwarz", rechts=False)
    o.p("boombox", weg(E, "B", -.30), -.22, .762, 8, an="klang:radio", scale=.8, solid=False)
    o.p("industrial_pipe_lamp", weg(E, "B", .45), -.20, .762, 20, an="licht", lz=.24, ly=-.08, solid=False)
    o.p("cassette_player", weg(E, "B", .08), -.30, .762, 10, solid=False, scale=.8)
    papiere(o, weg(E, "B", .15), -.42, .762, 5, 3, .25, .15)
    R.frei(3.14, 1.60, 80).p("SchoolChair_01", 0, 0, 0, 0, mass=4.0)
    o = R.an("B", 2.86)
    o.p("small_wooden_table_01", 0, -.23)
    o.p("television_02", weg(E, "B", -.18), -.21, .53, 0, solid=False)
    o.geraet("tv", None, weg(E, "B", -.18), -.395, .755, w=.31, h=.235)
    o.p("gaming_console", weg(E, "B", .24), -.24, .53, 0, mass=1.5, scale=.8)
    plakat(o, "sonne", 1.62, .56, .80)
    gitarre(R.an("S", 4.12), 0, -.20)
    R.teppich(2.98, 1.0, 3.92, 3.6, "teppich_rot")
    plakat(R.an("B", 1.55), "kreise", 1.60, .60, .82)
    plakat(R.an("B", .86), "mond", 1.66, .42, .60, kipp=.03)
    R.frei(3.62, 3.72, 20, .0).p("dirty_football", 0, 0, 0, 0, mass=.4)

    # Zimmer des Architekturstudenten
    R = E.raum("zimmer_jan", 0, 7.44, B - .02, Y1, "wand_weiss", "parkett_eiche", waende=dict(B="ziegel_weiss"), stoff="leinen_senf", stuck=.06)
    R.lampe(u=1.7, y=9.4)
    o = R.an("S", .72)
    bett(o, 1.2, "kiefer", "stoff_senf", .85, 7, 1, None)
    o = R.an("B", 10.58)
    mo.set_plan_chest(o.H, *o.at(-.625, 0, 0), o.rot)
    stadtmodell(o, 0, -.42, .916)
    R.an("B", 10.58).p("bild:abzuege", 0, 0, 1.75, w=.98, h=.64)
    schrank(R.an("F", 9.12), "kiefer")
    o = R.an("F", 10.70)
    schreibtisch(o, 1.36, .62, "kiefer", "k_creme", links=False)
    o.p("classic_laptop", 0, -.26, .762, 0, scale=.62, solid=False)
    o.p("desk_lamp_arm_01", weg(E, "F", .5), -.22, .762, 0, scale=.62, an="licht", lz=.42, ly=-.12, solid=False)
    o.p("Camera_01", weg(E, "F", -.42), -.22, .762, 20, mass=.7, scale=.75)
    o.p("stationery_supplies", weg(E, "F", .30), -.16, .762, 0, only=["pencilcup"], solid=False)
    plakat(o, "berge", 1.62, .50, .70, weg(E, "F", -.30), rahmen="eiche_dunkel")
    plakat(o, "welle", 1.62, .50, .70, weg(E, "F", .32), rahmen="eiche_dunkel")
    R.frei(2.02, 10.70, "F").p("painted_wooden_chair_01", 0, 0, 0, 0, mass=4.0)
    R.teppich(1.45, 8.35, 2.25, 10.0, "wolle_senf")
    lichterkette(R.an("B", 8.5), 1.7, 2.1, 2, 3)

    # Bad mit Waschmaschine und Wäscheständer
    R = E.raum("bad", B + .12, 7.44, U, Y1, "wand_weiss", "boden_terrazzo", kachel=("fliesen_bad", 1.45), stuck=.05, vorhang="rollo", stoff="stoff_gelb", heizung=False)
    R.lampe(energie=1.0, reichweite=4.5)
    dusche(R.an("S", B + .135), "l")
    wc(R.an("F", 9.0))
    waschbecken(R.an("F", 9.95))
    waschmaschine(R.an("N", U - .36))
    o = R.an("N", U - .36)
    o.p("all_purpose_cleaner", -.15, -.28, .852, 20, mass=.8)
    o.p("multi_cleaner_bottle", .08, -.22, .852, 0, mass=.4, first=True)
    waeschestaender(R.frei(3.52, 10.05, "F"))
    o = R.an("N", 3.62)
    o.p("wicker_basket_02", 0, -.24, 0, 0, mass=1.0, scale=1.25, only=["base"])
    handtuch(R.an("B", 8.75), "stoff_senf")

    # Küche
    R = E.raum("kueche", K0, T, K1, 5.86, "wand_sonne", "boden_schach", vorhang="rollo", stoff="stoff_gruen", stuck=.05)
    R.lampe(u=K0 + 1.3, y=1.7)
    R.lampe(u=K0 + 1.35, y=4.4)
    kueche(R.an("F", 2.1).neu(-1.2), "lack_ocker", "eiche", "fliesen", "emaille_mint", "r")
    o = R.an("B", 2.35)
    tisch(o.neu(0, -.42), 1.6, .78, .75, "eiche", "lack_schwarz")
    o.neu(-1.02, -.42).p("SchoolChair_01", 0, 0, 0, 90, mass=4.0)
    o.neu(1.02, -.42).p("painted_wooden_chair_02", 0, 0, 0, -90, mass=4.0, scale=.82)
    o.neu(-.38, -.98).p("painted_wooden_chair_01", 0, 0, 0, 174, mass=4.0)
    o.neu(.40, -.98).p("folding_wooden_stool", 0, 0, 0, 186, mass=3.0)
    o.p("long_life_food", .45, -.18, .752, 0, only=["milk"], mass=.6)
    o.p("pot_enamel_01", .05, -.38, .752, 20, mass=1.5)
    o.p("wooden_bowl_01", -.42, -.40, .752, 0, mass=.5)
    o.p("lemon", -.45, -.42, .79, 0, mass=.1)
    o.p("food_apple_01", -.37, -.38, .79, 0, mass=.15, scale=.85)
    o.p("bild:karte", 0, 0, 1.62, w=1.25, h=.755)
    o = R.an("N", K0 + 1.78)
    regal(o, 1.05, 2.0, "kiefer", 5, "bunt", 4, frei=(0, 1, 2, 3, 4), tief=.32)
    lv = la.levels(2.0, 5, .08)
    o.p("vintage_microwave", .02, -.18, lv[2] + .002, 0, scale=.62, solid=False)
    for i, (n, x, kw) in enumerate((("long_life_food", -.32, dict(only=["tomatoes"])), ("long_life_food", -.2, dict(only=["beans"])), ("long_life_food", -.08, dict(only=["beans"])), ("russian_food_cans_01", .10, {}), ("wooden_bowl_02", .35, {}))):
        o.p(n, x, -.16, lv[3] + .002, i * 40, solid=False, **kw)
    o.p("wine_bottles_01", -.05, -.16, lv[4] + .002, 0, solid=False)
    o.p("brass_pan_01", -.28, -.17, lv[1] + .002, 90, solid=False, scale=.9)
    o.p("metal_jug", .30, -.16, lv[1] + .002, 0, solid=False)
    o.p("cardboard_box_01", -.24, -.17, lv[0] + .002, 90, solid=False, scale=.7)
    getraenkekiste(o, .24, -.16, lv[0] + .002, flaschen=12)
    getraenkekiste(R.an("F", 4.70), 0, -.22, 0, "k_ziegel", HALF, 7, 1)
    getraenkekiste(R.an("F", 4.70), .0, -.22, .237, "lack_gruen", HALF + .03, 9, 2)


def buch4(E):
    """4. OG: Schriftsteller unterm Dach. Arbeitsraum mit Backsteinwand, Ofen und Pinnwand, offen zur Diele."""
    U, K0, K1, B = E.U, E.K0, E.K1, E.hof
    E.H.n = 1000 * E.k
    blindfenster(E)
    E.huelle(kammer=E.tuer(4.4, "+", "+", "glas"))
    E.wand("y", 5.20, 0, U, E.tuer(4.15, art="durchgang", w=1.5, hh=2.2))
    E.wand("y", 7.30, 0, U, E.tuer(B - .75, "+", "+", mat="eiche_dunkel"), E.tuer(U - 1.05, "+", "-", mat="eiche_dunkel"))
    E.wand("u", B - .02, 7.44, Y1)

    # Arbeitsraum
    R = E.raum("schreiben", 0, T, U, 5.20, "wand_atelier", "dielen", waende=dict(B="ziegel_hell"), stuck=.03, stoff="leinen_natur")
    balken(R, (.85, 2.13, 4.03))
    R.lampe(u=2.9, y=2.9, energie=.9, reichweite=6.5)
    o = R.an("B", 1.95)
    pinnwand(o, 1.9, 1.1, 1.62, 4)
    q = R.frei(2.42, 1.95, "B", .012)
    schreibtisch(q, 1.7, .78, "eiche_dunkel")
    schreibmaschine(q, 0, -.36, .762, "lack_petrol")
    manuskript(q, .42, -.42, .762, .055, .10)
    papiere(q, -.44, -.42, .762, 7, 11, .22, .20)
    tischlampe(q, -.66, -.20, .762, "brass_vase_02", .55, .30, "papier_senf", .14, hell=True, energie=.7)
    tasse(q, .66, -.52, .762, "k_nacht", 2.2)
    buchstapel(q, 3, .66, -.20, .762, 21)
    q.p("round_spectacles", -.24, -.62, .763, 30, mass=.1)
    q.p("stationery_supplies", .26, -.14, .762, 0, only=["pencilcup"], solid=False)
    R.frei(1.28, 1.98, 98, .012).p("gallinera_chair", 0, 0, 0, 0, mass=9.0, scale=.95)
    R.teppich(.75, .85, 3.0, 3.10, "teppich_rot")
    papierkorb(R.frei(1.95, 3.0, "B", .012))
    for i, (u, y) in enumerate(((1.62, 3.12), (2.12, 3.30), (1.70, 3.42), (1.30, 2.92), (2.75, 3.25))):
        knaeuel(R.frei(u, y, "S", .001 if y > 3.10 else .013), 0, 0, 0, i)
    # Ofen mit Holz
    o = R.an("B", 4.32)
    o.p("scandinavian_masonry_heater", 0, -.69, scale=1.0)
    # das Rohr des Modells endet bei 2,36 m: Verlängerung mit Rosette bis zur Decke
    H_ = E.hoehe
    o.fix(piece("ofenrohr_dach", lambda: _rohrstueck(H_ - .006), 0), .104, -1.17, 0, solid=False)
    brennholz(R.an("B", 3.42), 0, -.20, 0, .56, .50)
    # Bücherwand und Leseecke
    regal(R.an("N", 2.22), 2.1, 2.36, "eiche_dunkel", 7, "roman", 5, voll=1.0, deko=[("marble_bust_01", dict(scale=.45)), ("ceramic_vase_04", dict(scale=.7)), ("horse_statue_01", {}), ("standing_picture_frame_01", {}), ("brass_vase_04", {}), ("vintage_pocket_watch", {}), ("Camera_01", dict(scale=.8))])
    regal(R.an("F", 2.95), 1.05, 2.36, "eiche_dunkel", 7, "alt", 8, voll=1.0, deko=[("horse_head", dict(scale=.55)), ("brass_vase_03", {}), ("ceramic_vase_02", dict(scale=.7)), ("mantel_clock_01", dict(platz=.36))])
    R.frei(3.95, 1.62, -52, .014).p("mid_century_lounge_chair", 0, 0)
    R.frei(3.22, 2.44, -52, .014).p("Ottoman_01", 0, 0, 0, 0, mass=9.0, scale=.66)
    ab = R.frei(4.95, 1.02, "B", .0)
    ab.p("chinese_stool", 0, 0, 0, 0, scale=.86)
    tischlampe(ab, .10, .08, .543, "ceramic_vase_02", .62, .20, "papier_creme", .13, reichweite=3.6)
    glas(ab, -.12, -.10, .543)
    buchstapel(R.frei(4.98, 1.62, "B", .0), 5, 0, 0, 0, 33)
    R.frei(3.90, 1.72, 0).fix(piece("rundteppich_creme", lambda: ki.rundteppich(1.02, ("wolle_creme", "wolle_taube", "wolle_creme", "wolle_taube", "wolle_creme", "wolle_taube")), 0), solid=False)
    R.an("S", 2.13).p("potted_plant_02", 0, -.42, 0, 60, scale=.62)
    R.an("S", 4.03).p("bild:foto_0", 0, 0, 1.55, w=.42, h=.60, holz=1)
    R.an("B", .72).p("vintage_suitcase", 0, -.17, 0, 0, only=["01_"], solid=False)

    # Diele
    R = E.raum("diele", 0, 5.34, U, 7.30, "wand_arbeit", "dielen", stuck=.03)
    R.lampe(u=U - 1.3)
    R.lampe(u=1.2)
    regal(R.an("B", 6.32), 1.86, 2.36, "eiche", 7, "bunt", 14, voll=1.0, deko=[("ceramic_vase_03", dict(scale=.6)), ("vintage_video_camera", {}), ("wooden_bowl_02", {})])
    garderobe(R.an("F", 5.76), .55, 2, 4)
    schuhe(R.an("F", 5.76), "leder", 0, -.2)
    R.an("S", 1.85).p("WoodenTable_03", 0, -.31)
    o = R.an("S", 1.85)
    buchstapel(o, 4, .42, -.26, .832, 40)
    o.p("ceramic_vase_01", -.42, -.24, .832, 0, mass=1.0)
    o.p("binder_notebook", .02, -.28, .832, 0, solid=False, only=["closed"])
    for i, (a, b_) in enumerate((("mond", -.36), ("welle", .36))):
        plakat(o, a, 1.62, .48, .68, b_, rahmen="eiche_dunkel")
    R.teppich(1.0, 5.95, 4.1, 6.75, "teppich_blau")
    buchstapel(R.an("N", 3.25), 7, 0, -.16, 0, 50)
    buchstapel(R.an("N", 3.52), 4, 0, -.17, 0, 51)
    R.bild("N", 3.38, 1.62, "gemaelde_3", .58, .62)
    R.bild("N", 1.0, 1.62, "gemaelde_1", .95, .68)

    # Schlafzimmer
    R = E.raum("schlafen", 0, 7.44, B - .02, Y1, "tapete_streifen_salbei", "dielen", stuck=.05, stoff="stoff_ziegel")
    R.lampe(energie=1.0)
    R.an("B", 10.0).p("GothicBed_01", 0, -1.03)
    for y, s in ((8.98, 1), (11.02, 2)):
        R.an("B", y).p("painted_wooden_stool", 0, -.24, 0, 0, scale=.95)
    tischlampe(R.an("B", 8.98), 0, -.24, .552, "ceramic_vase_04", .55, .187, "papier_salbei", .12)
    buchstapel(R.an("B", 11.02), 3, 0, -.24, .552, 61)
    schrank(R.an("S", .95), "eiche_dunkel")
    R.bild("B", 10.0, 1.88, "gemaelde_4", .54, .58)
    R.teppich(1.0, 8.5, 2.75, 11.0, "teppich_blau")
    R.an("F", 9.9).p("GreenChair_01", 0, -.40, 0, 0)
    R.an("F", 10.95).p("potted_plant_01", 0, -.36, 0, 0, scale=.8)
    R.an("F", 9.9).p("hanging_picture_frame_03", 0, 0, 1.62, mode="wall")

    # Bad
    R = E.raum("bad", B + .12, 7.44, U, Y1, "wand_weiss", "boden_schach", kachel=("fliesen_gruen", 1.45), stuck=.05, vorhang="rollo", stoff="stoff_weiss", heizung=False)
    R.lampe(energie=1.0, reichweite=4.5)
    wanne(R.an("N", (B + .12 + U) / 2 - .06))
    waschbecken(R.an("F", 9.55))
    wc(R.an("F", 8.62))
    handtuch(R.an("B", 8.6), "stoff_ziegel")
    o = R.an("B", 9.75)
    o.p("painted_wooden_shelves", 0, -.19)
    o.p("multi_cleaner_bottle", .1, -.18, .64, 0, first=True, solid=False)

    # Küche
    R = E.raum("kueche", K0, T, K1, 5.86, "wand_weiss", "boden_terra", vorhang="gardine", stoff="leinen_taube", stuck=.05)
    R.lampe(u=K0 + 1.2, y=1.9)
    R.lampe(u=K0 + 1.35, y=4.4)
    kueche(R.an("F", 2.6).neu(-1.2), "lack_taube", "eiche", "fliesen", "porzellan", "r")
    o = R.an("B", 1.95)
    q = o.neu(0, -.47)
    q.p("round_wooden_table_02", 0, 0)
    for a, d in ((-.60, 90), (.60, -90)):
        q.p("dining_chair_02", a, 0, 0, d, mass=6.0)
    q.p("wine_bottles_01", .16, .14, .752, 0, only=["bordeaux"], mass=.9)
    glas(q, -.10, -.10, .752, "lack_wein", .11, .034)
    q.p("croissant", .02, -.20, .752, 40, mass=.1)
    tasse(q, .20, -.12, .752, "k_creme", 1)
    R.bild("B", 1.95, 1.62, "gemaelde_6", .62, .76)
    o = R.an("N", K0 + 1.55)
    o.p("painted_wooden_cabinet", 0, -.33)
    o.p("wicker_basket_02", .32, -.3, 1.182, 0, mass=.6, only=["base"], scale=.8)
    o.p("pot_enamel_01", -.30, -.3, 1.182, 30, mass=1.2)
    o.p("wall_clock", 0, 0, 1.95, mode="wall")


def baeckerei2(E):
    """2. OG: Großmutter des Bäckers. Blümchentapete, Kachelofen, Nähmaschine, Spinnrad und Kuckucksuhr."""
    U, K0, K1 = E.U, E.K0, E.K1
    E.H.n = 1000 * E.k
    blindfenster(E)
    E.huelle(kammer=E.tuer(4.4, "+", "+", "glas"))
    E.wand("y", 5.20, 0, U, E.tuer(3.35, "+", "-", "glas"))
    E.wand("y", 7.30, 0, U, E.tuer(.62, art="durchgang", w=.95, hh=2.1), E.tuer(3.55, "+", "+"))
    E.wand("u", 1.56, 7.44, 9.10)
    E.wand("y", 9.10, 0, U, E.tuer(.52, "+", "-"))

    # Stube
    R = E.raum("stube", 0, T, U, 5.20, "tapete_ranken_rosa", "dielen", paneel=.85, paneelfarbe="k_creme", stuck=.07, vorhang="gardine", stoff="leinen_natur")
    R.lampe(u=2.0, y=2.7)
    kachelofen(R.an("B", 4.55), kachel="k_salbei_dunkel")
    o = R.an("B", 2.92)
    o.p("vintage_day_bed", 0, -.46)
    stickbild(o, -.45, 1.62, 0)
    stickbild(o, .0, 1.70, 1, .15)
    stickbild(o, .45, 1.62, 2)
    R.frei(1.95, 3.45, -62, .012).p("Rockingchair_01", 0, 0, 0, 0, mass=8.0)
    strickkorb(R.frei(1.42, 4.12, -30, .0))
    R.teppich(.95, 1.75, 2.75, 3.95, "teppich")
    q = R.frei(1.58, 2.45, "B", .012)
    q.p("chinese_tea_table", 0, 0, 0, 0, scale=.86)
    deckchen(q, 0, 0, .432, .22)
    q.p("tea_set_01", 0, 0, .434, 0, solid=False, scale=.9, only=["teapot_01"])
    for i, (a, c) in enumerate(((-.22, -.14), (.20, .16))):
        tasse(q, a, c, .432, "porzellan", i * 2.0)
    q.p("strawberry_chocolate_cake", .20, -.17, .432, 0, mass=.5, scale=.85)
    naehmaschine(R.an("F", 1.30))
    R.frei(3.50, 1.30, "F").p("painted_wooden_chair_02", 0, 0, 0, 0, mass=4.0, scale=.82)
    R.an("F", 2.86).p("vintage_cabinet_01", 0, -.35, scale=.94)
    R.frei(.66, 1.22, 30).p("spinning_wheel_01", 0, 0)
    o = R.an("S", 1.68)
    o.p("side_table_01", 0, -.27, scale=1.0)
    o.p("Television_01", 0, -.27, .55, 0, solid=False, scale=.9)
    o.geraet("tv", None, -.055, -.478, .765, w=.35, h=.27)
    o = R.an("N", 1.92)
    o.p("painted_wooden_cabinet", 0, -.33, 0, 0, scale=.86)
    deckchen(o, -.18, -.27, 1.016, .20)
    roehrenradio(o, -.18, -.14, 1.018)
    o.p("standing_picture_frame_02", .28, -.24, 1.016, 15, solid=False)
    o.p("blume:periwinkle_plant", .40, -.22, 1.016, 0, solid=False)
    kuckucksuhr(R.an("N", 2.62), 0, 1.92)
    o.p("hanging_picture_frame_03", 0, 0, 1.72, mode="wall")

    # Diele
    R = E.raum("diele", 0, 5.34, U, 7.30, "tapete_streifen_creme", "dielen", paneel=.85, paneelfarbe="k_creme", stuck=.07)
    R.lampe(u=2.3)
    garderobe(R.an("F", 5.80), .60, 2, 1)
    schuhe(R.an("F", 5.80), "k_ziegel", 0, -.2)
    o = R.an("S", 1.45)
    o.p("ClassicConsole_01", 0, -.30, scale=.88)
    o.p("ornate_mirror_01", 0, 0, 1.55, mode="wall", scale=1.1)
    deckchen(o, 0, -.24, .838, .16)
    o.p("jug_01", 0, -.24, .840, 20, mass=.8)
    R.an("B", 6.32).p("vintage_telephone_wall_clock", 0, -.10, 1.25, an="klang:klick", solid=False)
    R.an("B", 5.70).p("potted_plant_01", 0, -.33, 0, 0, scale=.8)
    R.teppich(.9, 5.95, 3.4, 6.75, "teppich_rot")
    R.bild("N", 2.05, 1.62, "gemaelde_5", .72, .55)
    o = R.an("N", 2.10)
    o.p("small_wooden_table_01", 0, -.24, scale=.9)
    zimmerpflanzen(o, (("anthurium_botany_01", -.22, -.2, .478), ("periwinkle_plant", .02, -.2, .478), ("fern_02", .26, -.2, .478)))

    # Schrankgang
    R = E.raum("gang", 0, 7.44, 1.56, 9.10, "tapete_streifen_creme", "dielen", stuck=.05, paneel=.85, paneelfarbe="k_creme")
    R.lampe(energie=.7, reichweite=3.5)
    schrank(R.an("F", 8.27), "eiche")
    R.an("B", 8.35).p("hanging_picture_frame_03", 0, 0, 1.6, mode="wall")

    # Bad
    R = E.raum("bad", 1.70, 7.44, U, 9.10, "wand_rosa", "boden_bad", kachel=("fliesen", 1.45), stuck=.05, heizung=False)
    R.lampe(energie=1.0, reichweite=4.0)
    wanne(R.an("N", 2.62))
    waschbecken(R.an("S", 2.28))
    wc(R.an("N", 4.02))
    handtuch(R.an("B", 8.05), "stoff_rot", .5)

    # Schlafzimmer
    R = E.raum("schlafen", 0, 9.24, U, Y1, "tapete_ranken", "dielen", stuck=.06, vorhang="gardine", stoff="leinen_natur")
    R.lampe(energie=1.0)
    altes_bett(R.an("F", 10.42))
    o = R.an("F", 9.60)
    o.p("painted_wooden_nightstand", 0, -.28, scale=.92)
    deckchen(o, 0, -.28, .571, .15)
    o.p("vintage_oil_lamp", .06, -.22, .572, 0, an="licht", lz=.30, scale=.62, energie=.55, solid=False)
    o.p("alarm_clock_01", -.13, -.34, .572, 20, mass=.3, scale=.8)
    o.p("round_spectacles", .08, -.42, .572, 60, mass=.1)
    o = R.an("B", 10.88)
    o.p("vintage_wooden_drawer_01", 0, -.36, scale=.70)
    deckchen(o, 0, -.36, .764, .26)
    o.p("antique_ceramic_vase_01", 0, -.32, .766, 0, mass=1.5, scale=.7)
    o.p("standing_picture_frame_01", -.38, -.30, .764, -15, solid=False)
    o.p("wooden_candlestick", .38, -.30, .764, 0, mass=.4)
    R.bild("B", 10.88, 1.60, "gemaelde_2", .80, .60)
    R.an("F", 10.42).p("hanging_picture_frame_03", 0, 0, 1.70, mode="wall")
    R.teppich(1.3, 9.75, 2.55, 11.1, "teppich")
    R.an("S", 2.0).p("GreenChair_01", 0, -.36, 0, 0)

    # Küche
    R = E.raum("kueche", K0, T, K1, 5.86, "wand_kueche", "boden_kueche", vorhang="gardine", stoff="stoff_rot", stuck=.05)
    R.lampe(u=K0 + 1.0, y=1.9)
    R.lampe(u=K0 + 1.1, y=4.4)
    kueche(R.an("F", 2.55).neu(-1.2), "lack_creme", "eiche", "fliesen", "emaille_rot", "l")
    o = R.an("B", 1.75)
    q = o.neu(0, -.36)
    q.p("wooden_table_02", 0, 0, 0, 0)
    tischtuch(q, 1.13, .71, .80, "stoff_weiss")
    for a, d in ((-.78, 90), (.78, -90)):
        q.p("painted_wooden_chair_01", a, 0, 0, d, mass=4.0)
    brotlaib(q, -.25, .05, .804, .4)
    q.p("croissant", .02, -.12, .804, 20, mass=.1)
    q.p("croissant", .12, -.02, .804, 100, mass=.1)
    nudelholz(q, .22, .20, .804, .1)
    q.p("carrot_cake", .36, -.08, .804, 0, mass=.6)
    stickbild(o, -.28, 1.60, 0, .11)
    o.p("wall_clock", .22, 0, 1.66, mode="wall")
    o = R.an("N", K0 + 1.62)
    o.p("painted_wooden_cabinet_02", 0, -.36, scale=.90)


def _grundriss_schmal(E, tuer_stube, mat="lack_weiss"):
    """Häuser mit nur einem Hoffenster: Diele, dahinter Schrankgang und innenliegendes Bad, ganz hinten das Schlafzimmer."""
    U = E.U
    E.wand("y", 5.20, 0, U, tuer_stube)
    E.wand("y", 7.30, 0, U, E.tuer(.62, art="durchgang", w=.95, hh=2.1), E.tuer(U - .80, "+", "+", mat=mat))
    E.wand("u", 1.38, 7.44, 9.10)
    E.wand("y", 9.10, 0, U, E.tuer(.52, "+", "-", mat=mat))


def uhren2(E):
    """2. OG: der Uhrmacher. Werkstube mit Uhrmachertisch und einer Wand voller Uhren."""
    U, K0, K1 = E.U, E.K0, E.K1
    E.H.n = 1000 * E.k
    blindfenster(E)
    E.huelle(kammer=E.tuer(4.4, "+", "+", "glas"))
    _grundriss_schmal(E, E.tuer(2.95, "+", "+", "glas"))

    # Werkstube
    R = E.raum("werkstube", 0, T, U, 5.20, "tapete_damast_gold", "parkett", stuck=.12, stoff="stoff_ziegel", paneel=.95, paneelfarbe="lack_petrol")
    R.lampe("Chandelier_03", 1.95, 3.0, 1.3, 6.5, .72)
    o = R.an("F", 1.55)
    uhrmachertisch(o)
    q = o.neu(0, 0, .904)
    uhrwerk(q, weg(E, "F", .0), -.30, .0)
    feinwerkzeug(q, weg(E, "F", -.52), -.12, -.004)
    glasglocke(q, weg(E, "F", .58), -.16, -.004)
    glasglocke(q, weg(E, "F", .42), -.13, -.004, .06, .17)
    q.p("desk_lamp_arm_01", weg(E, "F", -.24), -.13, .0, 0, scale=.72, an="licht", hell=True, lz=.50, ly=-.16, solid=False, energie=.6)
    q.p("alarm_clock_01", weg(E, "F", .30), -.40, -.004, 15, mass=.3)
    o.p("vintage_telephone_wall_clock", 0, 0, 1.70, mode="wall", solid=False)
    wanduhr(o, weg(E, "F", -.52), 1.72, "rund", .13, "eiche")
    wanduhr(o, weg(E, "F", .52), 1.72, "achteck", .12, "eiche_dunkel")
    R.frei(2.82, 1.62, "F").p("metal_stool_01", 0, 0, 0, 0, mass=5.0, scale=.74)
    o = R.an("F", 3.12)
    o.p("GothicCommode_01", 0, -.31, 0, 0, scale=.86)
    o.p("mantel_clock_01", 0, -.24, 1.045, 0, an="klang:gong", solid=False, scale=1.1)
    glasglocke(o, .36, -.26, 1.043, .085, .24)
    o.p("brass_vase_03", -.38, -.26, 1.043, 0, mass=.4)
    R.an("F", 3.12).p("fancy_picture_frame_02", 0, 0, 1.80, mode="wall", scale=.85)
    # Uhrenwand
    o = R.an("B", .98)
    o.p("vintage_grandfather_clock_01", 0, -.23, an="klang:gong")
    regulator(R.an("B", 1.78), 0, 1.72)
    for y, z, art, r, holz, blatt in ((2.42, 2.02, "sonne", .10, "eiche", "papier"), (2.44, 1.42, "rund", .10, "lack_wein", "papier"), (2.98, 1.70, "achteck", .15, "eiche_dunkel", "papier"), (3.02, 2.24, "emaille", .10, "eiche", "porzellan"),
                                       (3.55, 2.10, "rund", .16, "eiche", "k_creme"), (3.50, 1.48, "brett", .085, "k_ziegel", "papier")):
        wanduhr(R.an("B", y), 0, z, art, r, holz, blatt)
    kuckucksuhr(R.an("B", 4.08), 0, 2.06)
    wanduhr(R.an("B", 4.62), 0, 1.75, "rund", .19, "eiche_dunkel", "porzellan")
    o = R.an("B", 3.02)
    o.p("Sofa_01", 0, -.42, 0, 0, scale=1.12)
    R.teppich(.95, 1.9, 2.55, 4.1, "teppich")
    o = R.frei(1.62, 3.02, "F", .012)
    o.p("chinese_tea_table", 0, 0, 0, 0, scale=.80)
    o.p("tea_set_01", -.12, .10, .402, 0, only=["teapot_01"], solid=False, scale=.9)
    tasse(o, .14, -.10, .402, "porzellan", 1.0)
    buchstapel(o, 3, .12, .16, .402, 70)
    regal(R.an("N", 1.35), 1.0, 2.1, "eiche_dunkel", 6, "alt", 12, voll=1.0, deko=[("alarm_clock_01", {}), ("brass_vase_04", {}), ("mantel_clock_01", dict(platz=.36, scale=.8))])
    R.an("S", 2.13).p("potted_plant_01", 0, -.36, 0, 0, scale=.78)

    # Diele
    R = E.raum("diele", 0, 5.34, U, 7.30, "wand_flur", "parkett", paneel=.95, paneelfarbe="lack_petrol", stuck=.10)
    R.lampe(u=1.95)
    garderobe(R.an("F", 5.80), .60, 2, 2)
    schuhe(R.an("F", 5.80), "leder", 0, -.2)
    o = R.an("B", 6.30)
    wanduhr(o, 0, 1.75, "emaille", .24, "eiche", "porzellan")
    o.p("painted_wooden_bench", 0, -.27, 0, 0, scale=.92)
    o.p("throw_pillows_01", .28, -.24, .43, 0, first=True, solid=False, scale=.7)
    R.teppich(.75, 5.95, 3.0, 6.75, "teppich_rot")
    R.bild("S", 1.30, 1.62, "gemaelde_1", .92, .66)
    R.bild("N", 1.75, 1.62, "foto_3", .60, .40)

    # Schrankgang
    R = E.raum("gang", 0, 7.44, 1.38, 9.10, "wand_flur", "parkett", stuck=.05)
    R.lampe(energie=.7, reichweite=3.5)
    o = R.an("F", 8.27)
    regal(o, 1.5, 2.1, "eiche_dunkel", 6, "alt", 15, voll=1.0, tief=.30, deko=[("vintage_microscope", dict(scale=.6)), ("wooden_bowl_02", {}), ("ceramic_vase_02", dict(scale=.7))])

    # Bad
    R = E.raum("bad", 1.52, 7.44, U, 9.10, "wand_weiss", "boden_schach", kachel=("fliesen_gruen", 1.45), stuck=.05, heizung=False)
    R.lampe(energie=1.0, reichweite=4.0)
    dusche(R.an("N", 1.535), "r")
    waschbecken(R.an("N", 2.86))
    wc(R.an("N", 3.56))
    handtuch(R.an("S", 2.05), "stoff_ziegel", .5)

    # Schlafzimmer
    R = E.raum("schlafen", 0, 9.24, U, Y1, "tapete_streifen_creme", "parkett", stuck=.10, stoff="stoff_taube")
    R.lampe(energie=1.0)
    bett(R.an("F", 10.52), 1.2, "eiche_dunkel", "stoff_ziegel", 1.05, 9, 1, None)
    o = R.an("F", 9.58)
    o.p("painted_wooden_nightstand", 0, -.27, 0, 0, scale=.90)
    tischlampe(o, .06, -.20, .560, "brass_vase_04", .9, .153, "papier_senf", .11)
    o.p("alarm_clock_01", -.12, -.34, .560, 20, mass=.3, scale=.8)
    o = R.an("B", 10.82)
    o.p("drawer_cabinet", 0, -.26, 0, 0, scale=.94)
    lv = 0
    R.teppich(.9, 9.95, 1.75, 11.1, "teppich_blau")
    R.bild("F", 10.52, 1.65, "gemaelde_5", .80, .61)
    R.an("S", 1.95).p("dining_chair_02", 0, -.34, 0, 0, mass=6.0)
    R.an("S", 2.6).p("hanging_picture_frame_03", 0, 0, 1.6, mode="wall")

    # Küche
    R = E.raum("kueche", K0, T, K1, 5.86, "wand_kueche", "boden_schach", vorhang="gardine", stoff="stoff_ziegel", stuck=.08)
    R.lampe(u=K0 + 1.0, y=1.9)
    R.lampe(u=K0 + 1.1, y=4.4)
    kueche(R.an("F", 2.3).neu(-1.2), "lack_petrol", "marmor", "fliesen", "porzellan", "r")
    o = R.an("B", 1.75)
    q = o.neu(0, -.36)
    tisch(q, 1.0, .68, .75, "eiche_dunkel", "eiche_dunkel")
    for a, d in ((-.72, 90), (.72, -90)):
        q.p("dining_chair_02", a, 0, 0, d, mass=6.0)
    tasse(q, -.22, -.08, .752, "k_creme", .5)
    q.p("jug_01", .02, .14, .752, 20, mass=.8)
    q.p("wooden_bowl_01", .22, -.02, .752, 0, mass=.5)
    q.p("food_pears_asian_01", .22, -.02, .785, 0, solid=False, scale=.9)
    wanduhr(o, 0, 1.68, "rund", .15, "lack_rot", "porzellan")
    o = R.an("N", K0 + 1.62)
    o.p("painted_wooden_cabinet", 0, -.33, 0, 0, scale=.95)
    o.p("vintage_microwave", 0, -.30, 1.122, 0, scale=.62, solid=False)


def uhren3(E):
    """3. OG: Amateurastronom und Navigator unter niedriger Decke. Fernrohr, Sternkarte, Tellurium, Seekarten, Leuchtsterne über dem Bett."""
    U, K0, K1 = E.U, E.K0, E.K1
    E.H.n = 1000 * E.k
    blindfenster(E)
    E.huelle(kammer=E.tuer(4.4, "+", "+", "glas", "k_nacht"))
    _grundriss_schmal(E, E.tuer(2.70, art="durchgang", w=1.5, hh=2.08), "k_nacht")

    # Sternwarte
    R = E.raum("sternwarte", 0, T, U, 5.20, "wand_blau", "dielen", stuck=.03, stoff="leinen_senf", vorhang="rollo")
    R.lampe(u=2.0, y=3.2, energie=1.0)
    teleskop(R.frei(1.12, 1.42, "S"), 1.22, 32)
    o = R.an("B", 3.10)
    sternkarte(o, 0, 1.46, .50)
    q = R.an("B", 3.10)
    schreibtisch(q, 1.7, .55, "eiche_dunkel", "leder", z=.70)
    planetarium(q, weg(E, "B", -.05), -.29, .702)
    globus(q, weg(E, "B", .62), -.26, .702)
    q.p("vintage_binocular", weg(E, "B", -.52), -.30, .702, 25, mass=1.0)
    R.frei(1.02, 3.0, "B").p("gallinera_chair", 0, 0, 0, 0, mass=9.0, scale=.92)
    # Kartentisch
    q = R.frei(2.92, 2.55, "S")
    tisch(q.neu(0, 0, 0, HALF), 1.35, .82, .80, "eiche", "eiche_dunkel")
    k = q.neu(0, 0, .8015, HALF)
    k.p("bild:karte", 0, 0, 0, w=1.12, h=.68, flach=1)
    sextant(k, .40, .10, .004, -.35)
    k.p("wooden_candlestick", -.52, .26, .002, 0, mass=.4)
    zirkel(k, -.10, -.05, .004)
    buchstapel(k, 2, -.45, -.22, .003, 77)
    kartenrollen(R.an("F", 3.62), 0, -.20)
    o = R.an("F", 2.45)
    barometer(o, weg(E, "F", .62), 1.52)
    o.p("bild:foto_2", weg(E, "F", -.05), 0, 1.50, w=.50, h=.70, holz=1)
    plakat(o, "mond", 1.50, .42, .60, weg(E, "F", -.72), rahmen="eiche_dunkel")
    o = R.an("F", 1.05)
    o.p("vintage_suitcase", 0, -.18, 0, 0, only=["01_"], solid=False)
    regal(R.an("N", .92), 1.55, 2.02, "eiche_dunkel", 6, "alt", 23, voll=.9, deko=[("vintage_video_camera", {}), ("carved_wooden_elephant", {}), ("vintage_microscope", dict(scale=.6)), ("Camera_01", dict(scale=.8)), ("brass_vase_03", {}), ("ceramic_vase_02", dict(scale=.7)), ("standing_picture_frame_01", {})])
    R.teppich(1.75, 1.45, 3.55, 3.55, "teppich_blau")
    R.an("S", 2.13).p("side_table_tall_01", 0, -.24, 0, 0, scale=1.0)
    R.an("S", 2.13).p("dutch_ship_medium", 0, -.24, .762, 90, scale=.020, solid=False)

    # Diele
    R = E.raum("diele", 0, 5.34, U, 7.30, "wand_ruhe", "dielen", stuck=.03)
    R.lampe(u=1.95)
    garderobe(R.an("F", 5.80), .60, 2, 3)
    R.an("F", 5.80).p("rubber_boots", 0, -.2, 0, 0, only=["boots_l", "boots_r"], solid=False)
    o = R.an("B", 6.30)
    o.p("wooden_crate_01", 0, -.24, 0, 0, scale=1.15)
    o.p("vintage_oil_lamp", weg(E, "B", .22), -.24, .402, 0, scale=.62, an="licht", lz=.28, energie=.5, solid=False)
    o.p("horse_statue_01", weg(E, "B", -.22), -.24, .402, 20, mass=1.0)
    o.p("bild:foto_0", 0, 0, 1.45, w=.50, h=.72, holz=1)
    R.teppich(.75, 5.95, 3.0, 6.75, "teppich_blau")
    R.an("N", 1.75).p("bild:foto_3", 0, 0, 1.5, w=.62, h=.40, holz=1)

    # Schrankgang
    R = E.raum("gang", 0, 7.44, 1.38, 9.10, "wand_ruhe", "dielen", stuck=.03)
    R.lampe(energie=.7, reichweite=3.5)
    kleiderstange(R.an("F", 8.25), 1.25, 6, 5, "messing")
    R.an("B", 8.6).p("hanging_picture_frame_03", 0, 0, 1.5, mode="wall")

    # Bad
    R = E.raum("bad", 1.52, 7.44, U, 9.10, "wand_weiss", "boden_bad", kachel=("fliesen_bad", 1.45), stuck=.03, heizung=False)
    R.lampe(energie=1.0, reichweite=4.0)
    wanne(R.an("N", 2.47))
    waschbecken(R.an("S", 2.02))
    wc(R.an("N", 3.60))
    handtuch(R.an("B", 8.05), "stoff_sterne", .5)

    # Schlafzimmer mit Sternenhimmel
    R = E.raum("schlafen", 0, 9.24, U, Y1, "wand_blau", "dielen", stuck=0, stoff="leinen_nacht")
    R.lampe(u=.75, y=10.4, energie=.9)
    sternhimmel(R, 2.55, 10.42, 1.14, ("F", 9.72))
    bett(R.an("F", 10.55), 1.2, "eiche", "stoff_sterne", .95, 12, 1, None)
    o = R.an("F", 9.56)
    o.p("wooden_stool_01", 0, -.26, 0, 0, scale=1.05)
    o.p("industrial_pipe_lamp", 0, -.26, .464, 0, an="licht", lz=.24, ly=-.08, solid=False, scale=.85)
    o = R.an("B", 10.82)
    o.p("vintage_wooden_drawer_01", 0, -.38, scale=.72)
    o.p("bronze_whale_statue", weg(E, "B", -.30), -.34, .787, 200, scale=.26, mass=2.0)
    buchstapel(o, 3, weg(E, "B", .30), -.34, .787, 80)
    R.bild("B", 10.82, 1.50, "foto_1", .80, .52)
    R.teppich(1.0, 9.95, 1.80, 11.1, "wolle_creme")

    # Küche: Kombüse
    R = E.raum("kueche", K0, T, K1, 5.86, "wand_weiss", "dielen", vorhang="rollo", stoff="stoff_blau", stuck=.03)
    R.lampe(u=K0 + 1.0, y=1.9)
    R.lampe(u=K0 + 1.1, y=4.4)
    kueche(R.an("F", 2.3).neu(-1.2), "k_nacht", "eiche", "fliesen_bad", "emaille_mint", "r")
    o = R.an("B", 1.75)
    q = o.neu(0, -.40)
    q.p("round_wooden_table_02", 0, 0, 0, 0, scale=.95)
    for a, d in ((-.62, 90), (.62, -90)):
        q.p("wooden_stool_01", a, 0, 0, d, mass=3.0)
    q.p("modified_thermos", .12, .10, .714, 0, mass=.7)
    tasse(q, -.14, -.08, .714, "k_nacht", .5)
    q.p("long_life_food", .14, -.12, .714, 0, only=["sardines"], mass=.2)
    plakat(o, "welle", 1.52, .50, .70, 0, rahmen="kiefer")
    o = R.an("N", K0 + 1.55)
    regal(o, 1.1, 1.9, "kiefer", 5, "bunt", 31, frei=(0, 1, 2, 3, 4))
    lv = la.levels(1.9, 5, .08)
    for i, (n, x, z, kw) in enumerate((("long_life_food", 0, 3, {}), ("russian_food_cans_01", .36, 3, {}), ("wine_bottles_01", 0, 1, {}), ("metal_jug", -.35, 2, {}), ("brass_pot_01", 0, 2, dict(scale=.8)), ("pot_enamel_01", .34, 2, {}), ("wicker_basket_01", -.25, 0, {}), ("wooden_bucket_01", .28, 0, dict(scale=.55)), ("brass_goblets", -.02, 4, dict(scale=.7)))):
        o.p(n, x, -.15, lv[z] + .002, 0, solid=False, **kw)


def spielzeug2(E):
    """2. OG: der Spielzeugmacher. Werkstatt mit Modellbahn zur Straße, kleine Stube daneben, Schlafzimmer zum Hof."""
    U, K0, K1, B = E.U, E.K0, E.K1, E.hof
    E.H.n = 1000 * E.k
    E.huelle(kammer=E.tuer(4.4, "+", "+", "glas"))
    E.wand("y", 5.20, 0, U, E.tuer(2.15, "+", "-", mat="lack_rot"), E.tuer(4.45, "+", "-", "glas"))
    E.wand("u", 2.95, T, 5.20)
    E.wand("y", 7.30, 0, U, E.tuer(B - .75, "+", "+", mat="lack_blau"), E.tuer(U - 1.0, "+", "+", mat="lack_blau"))
    E.wand("u", B - .02, 7.44, Y1)

    # Werkstatt
    R = E.raum("werkstatt", 0, T, 2.95, 5.20, "wand_familie", "dielen", stuck=.08, stoff="markise_rot", paneel=1.0, paneelfarbe="lack_salbei")
    R.lampe(u=1.75, y=2.7)
    modellbahn(R.frei(2.27, 2.55, "B"))
    o = R.an("B", 1.72)
    o.fix(piece("werkbank_kurz", lambda: la.workbench(1.7, .68), .004), -.85)
    lochwand(o, 1.5, .72, 1.62)
    o.p("bench_vice_01", weg(E, "B", -.62), -.50, .872, 0, scale=.8)
    o.p("handsaw_wood", weg(E, "B", -.28), -.035, 1.76, 90, solid=False)
    o.p("wooden_hammer_01", weg(E, "B", .18), 0 - .012, 1.80, mode="wall")
    o.p("hatchet", weg(E, "B", .32), -.03, 1.66, 90, solid=False)
    o.p("vintage_hand_drill", weg(E, "B", .50), -.085, 1.44, 0, solid=False, scale=.9)
    stechbeitel(o, weg(E, "B", -.30), 1.50)
    farbdosen(o, weg(E, "B", .10), -.14, .872)
    o.p("hand_plane_no4", weg(E, "B", .56), -.42, .872, 70, mass=1.5)
    spielzeug("auto", .5, m="k_ziegel")(o.neu(weg(E, "B", -.12), -.44, .872))
    spielzeug("nussknacker", .2)(o.neu(weg(E, "B", .20), -.36, .872))
    o.p("screwdrivers_02", weg(E, "B", -.33), -.40, .872, 40, solid=False)
    o.p("industrial_pipe_lamp", weg(E, "B", .74), -.16, .872, 0, an="licht", hell=True, lz=.25, ly=-.08, solid=False)
    R.frei(1.02, 1.95, "B").p("metal_stool_02", 0, 0, 0, 0, mass=4.0)
    o.p("cardboard_box_01", weg(E, "B", .45), -.36, .232, 90, solid=False, scale=.8)
    o.p("metal_toolbox", weg(E, "B", -.25), -.36, .232, 0, solid=False)
    # Spielzeugregal
    A = spielzeug
    spielregal(R.an("B", 3.85), 1.75, 1.95, 5, "lack_blau", (
        ((-.60, A("ente", .5)), (-.25, A("auto", 1.2, m="lack_gelb")), (.30, A("abakus")), (.68, A("ringe"))),
        ((-.62, A("teddy", .1)), (-.28, A("auto", 1.0, m="lack_rot")), (.18, A("kreisel")), (.55, A("teddy", -.2))),
        ((-.55, A("xylophon")), (-.12, A("nussknacker", .1)), (.05, A("nussknacker", -.1)), (.40, A("ente", -.6)), (.70, A("ringe"))),
        ((-.65, A("ringe")), (-.32, A("auto", .8, m="k_taube")), (.02, A("auto", 1.4, m="k_senf")), (.36, A("kreisel", 1)), (.66, A("nussknacker"))),
        ((-.45, lambda o: o.p("dutch_ship_medium", 0, 0, 0, 0, scale=.013, solid=False)), (.10, A("ente", .3)), (.55, lambda o: o.p("carved_wooden_elephant", 0, 0, 0, 30, mass=.4, scale=1.3)))))
    marionette(R.an("N", .98), 0, 2.05)
    R.bild("F", 4.55, 1.62, "kind_3", .56, .40)
    R.bild("S", 2.42, 1.55, "kind_2", .42, .30)

    # Stube
    R = E.raum("stube", 3.09, T, U, 5.20, "tapete_deco_petrol", "parkett", stuck=.12, stoff="leinen_senf")
    R.lampe(u=4.35, y=2.4)
    o = R.an("B", 2.55)
    o.p("painted_wooden_sofa", 0, -.42, 0, 0, scale=.86)
    o.p("throw_pillows_01", .60, -.40, .42, -10, first=True, solid=False, scale=.9)
    R.bild("B", 2.55, 1.70, "gemaelde_6", .70, .86)
    R.teppich(3.95, 1.6, 4.95, 3.5, "teppich_rot")
    q = R.frei(4.35, 2.55, "F", .012)
    q.p("chinese_tea_table", 0, 0, 0, 0, scale=.76)
    spielzeug("kreisel", .4)(q.neu(.12, .08, .382))
    tasse(q, -.14, -.10, .382, "lack_blau", .8)
    fernseher(R.an("F", 2.45), .95, 1.3, "eiche")
    R.an("F", 1.12).p("potted_plant_01", 0, -.36, 0, 30, scale=.85)
    regal(R.an("N", 3.52), .80, 2.1, "eiche", 6, "bunt", 41, voll=.9, deko=[("horse_statue_01", {}), ("carved_wooden_elephant", {}), ("ceramic_vase_02", dict(scale=.7)), ("rubber_duck_toy", dict(scale=.5))])
    stehlampe(R, 3.42, 1.02, "papier_senf")

    # Diele
    R = E.raum("diele", 0, 5.34, U, 7.30, "wand_familie", "parkett", stuck=.08, paneel=.95, paneelfarbe="lack_salbei")
    R.lampe(u=U - 1.4)
    R.lampe(u=1.4)
    o = R.an("B", 6.32)
    o.p("small_wooden_table_01", 0, -.24, 0, 0, scale=1.05)
    puppenhaus(o, 0, -.05, .557)
    garderobe(R.an("F", 5.78), .60, 2, 1)
    schuhe(R.an("F", 5.78), "k_ziegel", 0, -.2)
    R.frei(3.30, 5.72, 90).fix(piece("a_schaukelpferd", ki.schaukelpferd, 0))
    R.teppich(1.1, 5.95, 4.2, 6.75, "strassenteppich")
    o = R.an("S", 3.30)
    for i, k in enumerate(("kind_1", "kind_4")):
        o.p("bild:" + k, weg(E, "S", -.36 + i * .72), 0, 1.70, w=.56, h=.40, holz=1)
    R.bild("N", 3.65, 1.62, "kind_5", .62, .44)
    o = R.an("S", .85)
    o.p("wooden_crate_01", 0, -.24, 0, 0, scale=1.05)
    spielzeug("teddy", .2)(o.neu(-.16, -.22, .369))
    spielzeug("auto", 1.1, m="lack_gruen")(o.neu(.22, -.22, .369))

    # Schlafzimmer
    R = E.raum("schlafen", 0, 7.44, B - .02, Y1, "tapete_streifen_blau", "parkett", stuck=.10, stoff="stoff_ziegel")
    R.lampe()
    bett(R.an("B", 10.0), 1.4, "eiche", "stoff_ziegel", 1.0, 6, 2, "side_table_01", False)
    for y, s in ((8.92, 1), (11.08, 2)):
        tischlampe(R.an("B", y), 0, -.26, .552, "ceramic_vase_01", .42, .168, "papier_creme", .12)
    schrank(R.an("S", 1.0), "eiche")
    R.teppich(1.1, 8.5, 2.8, 11.0, "teppich_blau")
    R.bild("B", 10.0, 1.70, "gemaelde_2", .90, .68)
    o = R.an("F", 9.95)
    o.p("WoodenTable_03", 0, -.31, 0, 0, scale=.95)
    o.p("ornate_mirror_01", 0, 0, 1.55, mode="wall", scale=1.1)
    o.p("blume:anthurium_botany_01", -.38, -.28, .79, 0, solid=False)
    spielzeug("ringe")(o.neu(.36, -.28, .791))

    # Bad
    R = E.raum("bad", B + .12, 7.44, U, Y1, "wand_bad_gelb", "boden_bad", kachel=("fliesen", 1.45), stuck=.06, vorhang="rollo", stoff="stoff_blau", heizung=False)
    R.lampe(energie=1.0, reichweite=4.5)
    dusche(R.an("S", B + .135), "l")
    waschbecken(R.an("F", 9.65))
    wc(R.an("F", 8.85))
    waschmaschine(R.an("N", U - .40))
    o = R.an("B", 10.0)
    o.p("side_table_01", 0, -.26, 0, 0)
    o.p("rubber_duck_toy", 0, -.24, .552, 200, mass=.2, scale=.5)
    handtuch(R.an("B", 9.1), "stoff_blau")
    handtuch(R.an("B", 10.9), "stoff_senf")

    # Küche
    R = E.raum("kueche", K0, T, K1, 5.86, "wand_kueche", "boden_terra", vorhang="gardine", stoff="markise_rot", stuck=.08)
    R.lampe(u=K0 + 1.2, y=1.9)
    R.lampe(u=K0 + 1.35, y=4.4)
    kueche(R.an("F", 2.2).neu(-1.2), "lack_rot", "eiche", "fliesen", "porzellan", "r")
    o = R.an("B", 1.95)
    q = o.neu(0, -.42)
    tisch(q, 1.35, .80, .75, "kiefer", "lack_blau")
    for a, d in ((-.90, 90), (.90, -90)):
        q.p("painted_wooden_chair_02", a, 0, 0, d, mass=4.0, scale=.82)
    q.p("bananas", -.15, .12, .752, 20, mass=.6, only=["bunch"], scale=.9)
    q.p("strawberry_chocolate_cake", .22, .0, .752, 0, mass=.5)
    tasse(q, -.42, -.10, .752, "lack_gelb", 2)
    tasse(q, .50, .10, .752, "lack_gruen", 0)
    R.bild("B", 1.95, 1.62, "kind_7", .80, .57)
    o = R.an("N", K0 + 1.62)
    o.p("painted_wooden_cabinet_02", 0, -.37, 0, 0, scale=.94)


PLAN = {("buch", 2): buch2, ("buch", 3): buch3, ("buch", 4): buch4, ("baeckerei", 2): baeckerei2,
        ("uhren", 2): uhren2, ("uhren", 3): uhren3, ("spielzeug", 2): spielzeug2}
