"""Gemeinsame Einbauten der Obergeschosse: Bad, Küche, Fernseher, Regale, Garderobe, Hotelbett und mehr.

Alle Funktionen nehmen einen Ort (stockwerke.Ort): x nach rechts, wenn man davorsteht, y in die Wand, Front -y.
Der Ursprung ist die Mitte des Möbels an der Wand, z = 0 der Fußboden.
"""
import math
import random

from mathutils import Matrix

import house as h
import laeden as la
import moebel as mo
import schule as sc
from kit import *  # noqa: F401,F403

HALF = math.pi / 2
piece = h.piece


# ---- Bad -----------------------------------------------------------------------------------------------------
def _hebel(mat="messing"):
    b = MeshBuilder()
    b.lathe([(.013, -.004), (.013, .018), (.024, .022), (.024, .032), (.006, .036)], 0, 0, mat, 14)
    b.box(-.006, -.045, .024, .006, .0, .032, mat)
    return b


def waschbecken(o, spiegel=True, z=0.0):
    """Waschbecken mit zwei Hähnen, der linke lässt Wasser laufen."""
    def becken():
        b = MeshBuilder()
        R = lambda x, y, zz, cy=-.25: ellipse_ring(0, cy, x, y, zz, 3.0, 40)
        loft(b, [R(.10, .10, .60), R(.18, .15, .66), R(.29, .22, .76), R(.31, .235, .83), R(.312, .237, .85), R(.30, .225, .855), R(.27, .185, .85, -.27),
                 R(.24, .16, .79, -.27), R(.12, .08, .735, -.27)], "porzellan")
        loft(b, [ellipse_ring(0, -.17, .12, .10, 0), ellipse_ring(0, -.17, .085, .075, .12), ellipse_ring(0, -.17, .075, .065, .5), ellipse_ring(0, -.17, .1, .085, .66)], "porzellan")
        b.tube([(0, -.06, .85), (0, -.06, .98), (0, -.10, 1.01), (0, -.18, .99), (0, -.19, .95)], .012, "messing", 10)
        b.lathe([(.022, .736), (.022, .739), (.004, .740)], 0, -.27, "messing", 16)
        return b
    o.fix(piece("waschbecken_neu", becken, 0), 0, -.013)
    me = piece("hahn", _hebel, 0)
    n = o.move(me, -.10, -.075, .856, ("dreh", 75))
    o.move(me, .10, -.075, .856, ("dreh", -75))
    o.geraet("wasser", n, 0, -.203, .95, l=.20)
    if spiegel:
        o.p("ornate_mirror_01", 0, -.013, 1.72, mode="wall")


def wc(o):
    """Toilette mit beweglichem Deckel und Spültaste."""
    def schuessel():
        b = MeshBuilder()
        R = lambda x, y, z, cy=-.40: ellipse_ring(0, cy, x, y, z, 2.3, 36)
        loft(b, [R(.12, .17, 0, -.36), R(.115, .16, .05, -.36), R(.10, .14, .16, -.36), R(.14, .20, .28, -.39), R(.18, .25, .38), R(.185, .255, .40), R(.175, .245, .406),
                 R(.135, .195, .402), R(.125, .18, .36), R(.09, .12, .24, -.38), R(.05, .06, .19, -.36)], "porzellan")
        loft(b, [R(.088, .118, .236, -.38), R(.088, .118, .238, -.38)], "wasser_still")
        b.box(-.12, -.18, .0, .12, -.0, .40, "porzellan")
        b.box(-.20, -.17, .40, .20, -.005, .76, "porzellan")
        b.box(-.21, -.18, .76, .21, 0, .79, "porzellan")
        a, c = R(.185, .255, .412), R(.125, .185, .412)                                             # Sitzring
        for z, s in ((.428, 1), (.412, -1)):
            for i in range(36):
                q = [a[i], a[(i + 1) % 36], c[(i + 1) % 36], c[i]]
                b.face([(p[0], p[1], z) for p in q][::s], "eiche_dunkel")
        for ring, s in ((a, 1), (c, -1)):
            for i in range(36):
                p, q = ring[i], ring[(i + 1) % 36]
                b.face([(p[0], p[1], .412), (q[0], q[1], .412), (q[0], q[1], .428), (p[0], p[1], .428)][::s], "eiche_dunkel", True)
        return b

    def deckel():
        b = MeshBuilder()
        R = lambda x, y, z: ellipse_ring(0, -.255, x, y, z, 2.3, 36)
        loft(b, [R(.182, .250, 0), R(.187, .256, .004), R(.187, .256, .014), R(.17, .24, .020)], "eiche_dunkel")
        for s in (-1, 1):
            b.tube([(s * .07 - .02, 0, .006), (s * .07 + .02, 0, .006)], .009, "messing", 10)
        return b

    def taste():
        b = MeshBuilder()
        b.lathe([(.020, 0), (.020, .010), (.016, .014), (.002, .015)], 0, 0, "messing", 18)
        return b
    o.fix(piece("wc_schuessel", schuessel, 0), 0, -.005)
    n = o.move(piece("wc_deckel", deckel, 0), 0, -.150, .430, ("kipp", -98))
    o.geraet("klang", n, 0, -.3, .45, datei="holz")
    n = o.move(piece("wc_taste", taste, 0), 0, -.095, .790, ("kipp", 6))
    o.geraet("klang", n, 0, -.1, .7, datei="spuelung")


def wanne(o):
    """Freistehende Wanne, lange Seite an der Wand (1,75 m), Hahn rechts."""
    o.fix(piece("wanne", mo.bathtub, 0), 0, -.46)
    n = o.move(piece("hahn_wanne", _hebel, 0), .86, -.58, .845, ("dreh", 80))
    o.geraet("wasser", n, .67, -.46, .79, l=.55)


def dusche(o, seite="l", fliese="porzellan"):
    """Eckdusche 90 × 90 cm, Rückwand an der Wand des Ortes; seite = Lage der zweiten Wand (l oder r). Ursprung in der Ecke."""
    q = 1 if seite == "l" else -1
    s = .90
    X = lambda x: q * x

    def bx(b, x0, y0, z0, x1, y1, z1, m):
        b.box(min(X(x0), X(x1)), y0, z0, max(X(x0), X(x1)), y1, z1, m)

    def tasse():
        b = MeshBuilder()
        bx(b, 0, -s, 0, s, 0, .035, "porzellan")
        for r in ((0, -s, s, -s + .05), (0, -.05, s, 0), (0, -s + .05, .05, -.05), (s - .05, -s + .05, s, -.05)):
            bx(b, r[0], r[1], .035, r[2], r[3], .055, "porzellan")
        b.lathe([(.045, .035), (.045, .040), (.0005, .041)], X(s / 2), -s / 2, "edelstahl", 20)
        bx(b, s - .014, -s + .02, .055, s - .006, -.002, 2.0, "glas")
        for y in (-s, -.02):
            bx(b, s - .022, y, .055, s + .002, y + .02, 2.02, "messing")
        bx(b, s - .022, -s, 2.0, s + .002, 0, 2.02, "messing")
        bx(b, 0, -s, 2.0, s, -s + .02, 2.02, "messing")
        bx(b, 0, -s + .006, .055, .20, -s + .014, 2.0, "glas")
        bx(b, 0, -s, .055, .012, -s + .02, 2.0, "messing")
        x = X(.45)
        b.tube([(x, -.03, 1.02), (x, -.03, 2.10), (x, -.07, 2.17), (x, -.36, 2.17), (x, -.38, 2.14)], .011, "messing", 10)
        b.lathe([(.012, 2.15), (.02, 2.13), (.12, 2.115), (.12, 2.103), (.0005, 2.102)], x, -.38, "messing", 32)
        b.box(x - .10, -.055, 1.0, x + .10, -.018, 1.04, "messing")
        bx(b, .66, -.10, 1.12, .86, 0, 1.13, "marmor")
        return b

    def tuer():
        b = MeshBuilder()
        b.box(min(0, X(.66)), -.004, .065, max(0, X(.66)), .004, 1.99, "glas")
        for z in (.35, 1.7):
            b.box(min(X(-.02), X(.05)), -.014, z, max(X(-.02), X(.05)), .014, z + .07, "messing")
        b.tube([(X(.59), 0, .95), (X(.59), -.045, .95), (X(.59), -.045, 1.2), (X(.59), 0, 1.2)], .008, "messing", 8)
        return b
    o.fix(piece(f"duschtasse_{seite}", tasse, 0))
    o.move(piece(f"duschtuer_{seite}", tuer, 0), X(.215), -s + .01, 0, ("dreh", -88 * q))
    n = o.move(piece("hahn_dusche", _hebel, 0), X(.45), -.045, 1.04, ("dreh", 70))
    o.geraet("dusche", n, X(.45), -.38, 2.10, l=2.04)
    o.p("all_purpose_cleaner", X(.71), -.05, 1.131, 0, mass=.4, scale=.8)


def handtuch(o, m="stoff_weiss", w=.60, z=1.05):
    """Handtuchstange mit Handtuch."""
    def f():
        b = MeshBuilder()
        b.tube([(-w / 2, -.07, z), (w / 2, -.07, z)], .009, "messing", 10)
        for s in (-1, 1):
            b.tube([(s * w / 2, 0, z), (s * w / 2, -.07, z)], .009, "messing", 8)
            b.lathe([(.001, -.001), (.001, 0)], 0, 0, "messing", 3) if False else None
        def tuch(u, v):
            x = (u - .5) * w * .72
            t = v * 1.10 - .55
            n = .006 * math.sin(u * 19) * min(1, abs(t) * 3)
            y = -.07 + (-.016 if t < 0 else .016) * min(1, abs(t) / .05) + n
            return x, y, z + .012 - abs(t)
        mo.cloth(b, tuch, 26, 24, m)
        return b
    o.fix(piece(f"handtuch_{m}_{w}_{z}", f, 0), solid=False)


# ---- Küche ---------------------------------------------------------------------------------------------------
def kueche(o, front="lack_kueche", platte="marmor", fliesen="fliesen", kuehl=None, seite="r", deko=True):
    """Küchenzeile 2,4 m (mit Kühlschrank 3,1 m), Ursprung links unten. Schubladen, Türen, Herdplatten und Wasserhahn bedienbar.
    kuehl = Kühlschrankfarbe (emaille_mint, emaille_rot, porzellan) oder None; seite = rechts oder links der Zeile."""
    la.kitchen_run(o.H, o, front, platte, fliesen)
    n = o.move(piece("hahn", _hebel, 0), .40, -.07, .90, ("dreh", 75))
    o.geraet("wasser", n, .30, -.25, 1.08, l=.172)
    o.p("electric_stove", 1.50, -.30, 0)
    for x, y, r in ((1.38, -.42, .075), (1.62, -.18, .06)):
        o.geraet("herd", None, x, y, .872, r=r)
    if deko:
        o.p("brass_pot_01", 1.62, -.20, .872, 0, mass=1.2, scale=.62)
        o.p("vintage_electric_kettle", .82, -.3, .905, 40, mass=1.0)
        o.p("wooden_cutting_board", 2.08, -.3, .905, 10, mass=.6)
    if kuehl:
        x = 2.80 if seite == "r" else -.40
        mo.set_fridge(o.H, *o.at(x, -.02, 0), o.rot, kuehl)


# ---- Wohnen --------------------------------------------------------------------------------------------------
def fernseher(o, w=1.10, bank=1.6, m="eiche", wandhoch=None):
    """Flachbildfernseher auf Lowboard mit zwei Schubladen (E schaltet ihn ein). wandhoch = Höhe der Mitte bei Wandmontage ohne Möbel."""
    hh = w * 9 / 16

    def geraet():
        b = MeshBuilder()
        b.box(-w / 2 - .012, -.030, -hh / 2 - .012, w / 2 + .012, 0, hh / 2 + .012, "lack_schwarz")
        b.box(-w / 4, 0, -hh / 4, w / 4, .035, hh / 4, "lack_schwarz")
        if wandhoch is None:
            for s in (-1, 1):
                b.tube([(s * w * .30, -.02, -hh / 2), (s * w * .30, -.12, -hh / 2 - .062)], .008, "lack_schwarz", 8)
                b.tube([(s * w * .30, -.02, -hh / 2), (s * w * .30, .10, -hh / 2 - .062)], .008, "lack_schwarz", 8)
        return b
    if wandhoch is None:
        def korpus():
            b = MeshBuilder()
            b.box(-bank / 2, -.42, .10, bank / 2, 0, .13, m)
            b.box(-bank / 2, -.42, .42, bank / 2, 0, .45, m)
            for x in (-bank / 2, bank / 2 - .025):
                b.box(x, -.42, .13, x + .025, 0, .42, m)
            b.box(-bank / 2 + .025, -.012, .13, bank / 2 - .025, 0, .42, m)
            for s in (-1, 1):
                b.box(s * bank * .17 - .012, -.40, .13, s * bank * .17 + .012, -.012, .42, m)
                for y in (-.38, -.05):
                    b.lathe([(.012, 0), (.020, .10)], s * (bank / 2 - .08), y, "eiche_dunkel", 12)
            return b
        o.fix(piece(f"lowboard_{bank}_{m}", korpus, .003))
        L = bank * .33 - .037
        for x in (-bank / 2 + .027, bank * .17 + .013):
            o.move(piece(f"lowboardlade_{L:.2f}_{m}", lambda: drawer(L, .285, .40, m), .002), x, -.41, .1325, ("zug", 28))
        o.fix(piece(f"flachbild_{w}_fuss", geraet, .002), 0, -.20, .45 + .07 + hh / 2, solid=False)
        o.geraet("tv", None, 0, -.232, .45 + .07 + hh / 2, w=w, h=hh)
    else:
        o.fix(piece(f"flachbild_{w}", geraet, .002), 0, -.036, wandhoch, solid=False)
        o.geraet("tv", None, 0, -.068, wandhoch, w=w, h=hh)


def buecherwand(o, w=1.8, hh=2.2, m="eiche", n=6, seed=1, deko=("ceramic_vase_02", "wooden_bowl_01", "brass_vase_03", "carved_wooden_elephant", "potted_plant_04"), voll=.9, kranz=True):
    """Deckenhohes Regal voller Bücher; Ursprung Mitte."""
    r = random.Random(seed)
    q = o.neu(-w / 2)
    q.fix(piece(f"buecherwand_{w}_{hh}_{m}_{n}", lambda: la.wall_shelf(w, hh, .28, m, n, .10, kranz), .002))
    felder = max(1, round(w / 1.05))
    p = (w - .028) / felder
    for z in la.levels(hh, n, .10):
        for i in range(felder):
            x, ende = i * p + .035, (i + 1) * p - .01
            while x + .285 < ende:
                if r.random() < voll:
                    q.p("book_encyclopedia_set_01", x + .1425, -.145, z + .002, r.uniform(-2, 2), solid=False, scale=min(1, (hh - .1) / n / .30))
                elif deko:
                    q.p(r.choice(deko), x + .14, -.15, z + .002, r.uniform(0, 360), solid=False, scale=.6)
                x += .29


def garderobe(o, w=.9, jacken=3, seed=0):
    """Hakenleiste mit Jacken und Hutablage."""
    def f():
        b = MeshBuilder()
        b.box(-w / 2, -.022, 1.58, w / 2, 0, 1.70, "eiche_dunkel")
        b.box(-w / 2, -.24, 1.76, w / 2, 0, 1.785, "eiche_dunkel")
        for s in (-1, 1):
            b.box(s * (w / 2 - .06) - .012, -.20, 1.70, s * (w / 2 - .06) + .012, 0, 1.76, "eiche_dunkel")
        r = random.Random(seed)
        n = max(3, round(w / .16))
        haken = [-w / 2 + (i + .5) * w / n for i in range(n)]
        for x in haken:
            b.tube([(x, -.02, 1.66), (x, -.075, 1.66), (x, -.085, 1.685)], .006, "messing", 8)
            b.tube([(x, -.02, 1.62), (x, -.05, 1.60), (x, -.065, 1.62)], .006, "messing", 8)
        frei = haken[::math.ceil(.36 / (w / n))]
        for i, x in enumerate(r.sample(frei, min(jacken, len(frei)))):
            _jacke(b, x, 1.655, ("wolle_taube", "leder", "leinen_nacht", "leinen_natur", "wolle_ziegel", "leinen_taube", "wolle_salbei")[(i * 2 + seed) % 7], r.random() * 9, r.uniform(.74, .95), .74)
        return b
    o.fix(piece(f"garderobe_{w}_{jacken}_{seed}", f, 0), solid=False)


def _jacke(ziel, xx, z, m, seed, lang, schmal=.80):
    """Am Aufhänger hängender Mantel: abfallende Schultern, Ärmel mit Aufschlag, Revers, Knopfleiste und Taschen."""
    b, x = MeshBuilder(), 0.0
    r = random.Random(seed)
    f1, f2, schwung = r.random() * TAU, r.random() * TAU, r.uniform(-.02, .02)
    knick = lambda q: q * q * (3 - 2 * q)

    def halb(v):                                              # halbe Breite: Kragen, Schulter, Taille, Saum
        s = min(1.0, v / .17)
        return .050 + .125 * knick(s) ** .8 - .012 * math.exp(-((v - .48) / .16) ** 2) + .035 * max(0.0, v - .45)

    def rumpf(u, v):
        a = u * TAU
        c, q = math.cos(a), math.sin(a)
        tief = .032 + .040 * min(1.0, v / .22) + .012 * v
        fv = max(0.0, v - .15)
        zug = .010 * math.sin(a * 7 + f1) * fv + .006 * math.sin(a * 13 + f2 + v * 2) * fv      # Falten laufen zum Saum hin aus
        e = abs(c) ** .8 * (1 if c > 0 else -1)
        return (x + schwung * v + (halb(v) + zug) * e, -.085 - (tief + zug * 1.6) * q * (1.0 if q > 0 else .75) - .010 * v,
                z - .015 - v * lang - .055 * min(1.0, v / .10) * abs(e) ** 1.6 * max(0.0, 1 - v * 1.2) + .006 * math.sin(a * 5 + f2) * v)
    mo.cloth(b, rumpf, 72, 34, m)
    vorn = lambda dx, v, vor=.004: (rumpf((math.acos(max(-1, min(1, (abs(dx / halb(v)) ** 1.25) * (1 if dx > 0 else -1)))) / TAU), v)[1] - vor)
    zv = lambda v: z - .015 - v * lang
    for s in (-1, 1):
        lae = min(.62, lang * .74)

        def arm(u, v, s=s):                                   # Ärmel: aus der Schulter, leicht gebeugt nach vorn
            a = u * TAU
            q = .058 - .016 * v + .003 * math.sin(v * 24 + f1 + s) * math.sin(a + f2) + .004 * math.exp(-((v - .5) / .10) ** 2) * math.sin(v * 60)
            kopf = min(1.0, v / .06) ** .5
            return (x + schwung * v + s * (.140 + .055 * min(1.0, v * 3.2) ** .7 + .012 * v) + q * .80 * kopf * math.cos(a),
                    -.092 - .050 * v ** 1.6 + q * kopf * math.sin(a), z - .118 - v * lae)
        mo.cloth(b, arm, 24, 26, m)

        def bund(u, v, s=s):                                  # Ärmelaufschlag
            p = arm(u, .90 + .10 * v)
            mx, my = x + schwung * .95 + s * (.195 + .0114), -.092 - .050 * .92
            return mx + (p[0] - mx) * 1.10, my + (p[1] - my) * 1.10, p[2] - .002
        mo.cloth(b, bund, 24, 2, m)

        def revers(u, v, s=s):                                # Revers: vom Nacken bis unter die Brust
            q = .03 + v * .33
            br = (.070 * math.sin(math.pi * min(1.0, .22 + v * .78)) + .004) * u
            dx = s * (.004 + .034 * (1 - v) ** 1.5 + br)
            return x + schwung * q + dx, vorn(dx, q, .006 + .010 * math.sin(math.pi * u) * (1 - v)), zv(q) - .10 * abs(dx) * (1 - v)
        mo.cloth(b, revers, 8, 14, m)
        for tz in (.60,):                                     # Tasche mit Patte
            def patte(u, v, s=s, tz=tz):
                dx = s * (.050 + .095 * u)
                return x + schwung * tz + dx, vorn(dx, tz + v * .055 / lang, .006 + .003 * v), zv(tz) - v * .052 - .012 * u
            mo.cloth(b, patte, 6, 3, m)

    def kragen(u, v):                                         # stehender Kragen, nach außen umgelegt
        a = math.pi * (-.12 + 1.24 * u)
        k = 1 + .30 * math.sin(math.pi * v * .9)
        return x + .058 * k * math.cos(a), -.085 + .040 * k * math.sin(a), z + .012 * math.sin(math.pi * min(1, v * 1.4)) - .046 * v ** 1.6 - .004
    mo.cloth(b, kragen, 26, 6, m)
    for i in range(4):                                        # Knöpfe
        v = .37 + i * .13
        if v < .86:
            k = MeshBuilder()
            k.lathe([(.0095, 0), (.0105, .002), (.009, .0042), (.004, .0036)], 0, 0, "eiche_dunkel" if seed % 2 < 1 else "lack_schwarz", 12)
            b.add(k, Matrix.Translation((x + schwung * v + .012, vorn(.012, v, .004), zv(v))) @ Matrix.Rotation(HALF, 4, "X"))
    b.tube([(x - .020, -.060, z - .012), (x, -.076, z + .016), (x + .020, -.060, z - .012)], .0022, m, 6)
    ziel.add(b, Matrix.Translation((xx, 0, 0)) @ Matrix.Diagonal((schmal, 1, 1, 1)))


def bett(o, w=1.6, holz="eiche", decke="stoff_leinen", kopf=1.05, seed=3, kissen=2, tisch="ClassicNightstand_01", lampe=True, beide=True, th=.70):
    """Bett mit Kopfende an der Wand, dazu Nachttische mit schaltbaren Lampen (th = Höhe der Nachttischplatte)."""
    o.fix(piece(f"bett_{w}_{holz}_{decke}_{kopf}_{seed}_{kissen}", lambda: mo.bed(w, 1.98, holz, decke, "stoff_weiss", kopf, seed, kissen), .003))
    for s in ((-1, 1) if beide else (1,)):
        if tisch:
            o.p(tisch, s * (w / 2 + .38), -.28, 0)
            if lampe:
                o.p("desk_lamp_arm_01", s * (w / 2 + .38), -.24, th, 0, scale=.6, an="licht", lz=.34, ly=-.10, solid=False)


def schrank(o, m="eiche_dunkel"):
    """Kleiderschrank 1,5 m mit Türen und Schubladen, Ursprung Mitte."""
    x, y, z = o.at(-.75, 0, 0)
    h.wardrobe(o.H, z, x, y, o.rot, m)


def tisch(o, l=1.4, w=.8, z=.75, platte="eiche", beine="eiche", stahl=False):
    """Freistehender Tisch, Ursprung Mitte."""
    o.fix(piece(f"tisch_{l}_{w}_{z}_{platte}_{beine}_{stahl}", lambda: mo.table(l, w, z, platte, beine, stahl), .003))


def waschmaschine(o):
    mo.set_washer(o.H, *o.at(0, -.01, 0), o.rot)


def teile_regal(o, w, hh, m, n, stock, seed=1, tief=.30, step_skip=.12):
    """Offenes Regal mit Gegenständen: stock = [(Modell, Optionen, Breite)]. Ursprung Mitte."""
    q = o.neu(-w / 2)
    q.fix(piece(f"wandregal_{w}_{hh}_{tief}_{m}_{n}", lambda: la.wall_shelf(w, hh, tief, m, n, .08, False), .002))
    la.shelf_props(q, w, hh, n, tief, stock, random.Random(seed), .08, skip=step_skip)


# ---- Kleinteile ----------------------------------------------------------------------------------------------
def lose(o, me, x=0, y=0, z=0, rot=0.0, masse=.5):
    """Eigenes Bauteil als greifbarer Gegenstand (linke Maustaste), masse in kg."""
    return o.move(me, x, y, z, ("lose", max(1, round(masse * 10))), rot)


EINBAND = ("lack_wein", "lack_petrol", "lack_ocker", "lack_salbei", "lack_blau", "lack_schwarz", "leder", "lack_taube", "k_ziegel")


def buch(o, x=0, y=0, z=0, rot=0.0, art=0):
    """Ein einzelnes liegendes Buch, greifbar. Dicke: siehe buch_dicke()."""
    w, l, d = ((.15, .22, .028), (.17, .24, .040), (.13, .19, .020), (.20, .27, .032))[art % 4]
    m = EINBAND[art % len(EINBAND)]

    def f():
        b = MeshBuilder()
        b.box(-w / 2, -l / 2, 0, w / 2, l / 2, .003, m)
        b.box(-w / 2, -l / 2, d - .003, w / 2, l / 2, d, m)
        b.box(-w / 2, -l / 2, .003, -w / 2 + .004, l / 2, d - .003, m)
        b.box(-w / 2 + .004, -l / 2 + .004, .003, w / 2 - .004, l / 2 - .004, d - .003, "papier")
        for q in (.3, .38, .72):
            b.box(-w / 2 - .0008, -l / 2 + l * q, .002, -w / 2, -l / 2 + l * q + .006, d - .002, "schriftgold")
        return b
    lose(o, piece(f"buch_{art % 36}", f, .0012), x, y, z, rot, .5)
    return d


def buchstapel(o, n=5, x=0, y=0, z=0, seed=0):
    """Stapel aus n einzelnen Büchern."""
    r = random.Random(seed)
    for i in range(n):
        z += buch(o, x + r.uniform(-.012, .012), y + r.uniform(-.012, .012), z + .0005, r.uniform(-.35, .35), r.randrange(36))


def papiere(o, x=0, y=0, z=0, n=6, seed=0, w=.5, d=.35):
    """Lose Blätter auf einer Fläche."""
    def f():
        r, b = random.Random(seed), MeshBuilder()
        for i in range(n):
            q = MeshBuilder()
            q.box(-.105, -.1485, 0, .105, .1485, .0006, "papier")
            for j in range(12):
                q.box(-.085, .115 - j * .018, .0006, -.085 + r.uniform(.10, .17), .117 - j * .018, .0008, "lack_grau")
            b.add(q, Matrix.Translation((r.uniform(-w / 2, w / 2), r.uniform(-d / 2, d / 2), .0009 * i)) @ Matrix.Rotation(r.uniform(-.5, .5), 4, "Z"))
        return b
    o.fix(piece(f"papiere_{n}_{seed}_{w}_{d}", f, 0), x, y, z + .0005, solid=False)


def schreibmaschine(o, x=0, y=0, z=0, m="lack_petrol"):
    """Mechanische Schreibmaschine mit eingespanntem Blatt; E tippt."""
    def f():
        b = MeshBuilder()
        b.prism([(.0, .01), (-.30, .01), (-.31, .045), (-.17, .085), (-.13, .135), (0, .145)], [], -.16, .16, side(), m)
        for i in range(4):
            for j in range(11 - i % 2):
                x_, y_ = -.125 + j * .025 + (i % 2) * .0125, -.285 + i * .034
                z_ = .058 + i * .0145
                b.lathe([(.0025, z_ - .025), (.0025, z_), (.0095, z_ + .001), (.0095, z_ + .005), (.007, z_ + .006)], x_, y_, "papier" if (i * 7 + j) % 9 else "lack_rot", 12)
        b.box(-.07, -.312, .05, .07, -.300, .056, "lack_schwarz")
        b.lathe([(.05, 0), (.052, .004), (.03, .012), (.002, .013)], 0, 0, m, 24) if False else None
        w = MeshBuilder()
        w.lathe([(.022, -.185), (.022, .185)], 0, 0, "gummi", 20)
        for s in (-1, 1):
            w.lathe([(.010, s * .185), (.010, s * .20), (.024, s * .203), (.024, s * .222), (.018, s * .226)][::s], 0, 0, "lack_schwarz", 18)
        b.add(w, Matrix.Translation((0, -.055, .165)) @ Matrix.Rotation(HALF, 4, "Y"))
        b.box(-.19, -.10, .140, .19, -.02, .150, "edelstahl")
        b.tube([(-.18, -.10, .165), (-.225, -.13, .175), (-.24, -.16, .175)], .004, "edelstahl", 8)
        for s in (-1, 1):
            c = MeshBuilder()
            c.lathe([(.002, 0), (.040, 0), (.042, .004), (.040, .010), (.010, .012)], 0, 0, "schmiedeeisen", 24)
            b.add(c, Matrix.Translation((s * .06, -.115, .138)))
        b.box(-.105, -.034, .15, .105, -.0334, .33, "papier")
        for j in range(5):
            b.box(-.08, -.0346, .30 - j * .018, .02 + .012 * ((j * 7) % 5), -.0341, .302 - j * .018, "lack_grau")
        for s in (-1, 1):
            for y_ in (-.27, -.03):
                b.box(s * .14 - .012, y_ - .012, 0, s * .14 + .012, y_ + .012, .012, "gummi")
        return b
    o.fix(piece("schreibmaschine_" + m, f, .001), x, y, z, solid=False)

    def griff():
        b = MeshBuilder()
        b.box(-.15, -.31, .0, .15, -.17, .11, "lack_schwarz")
        return b
    def hebel():
        b = MeshBuilder()
        b.tube([(0, 0, 0), (0, -.035, .012)], .005, "edelstahl", 8)
        b.lathe([(.002, .006), (.009, .010), (.009, .018), (.002, .022)], 0, -.036, "lack_schwarz", 12)
        return b
    n = o.move(piece("zeilenhebel", hebel, 0), x + .205, y - .06, z + .185, ("dreh", -60))
    o.geraet("klang", n, x, y - .2, z + .1, datei="tippen")


def pinnwand(o, w=1.2, hh=.8, z=1.5, seed=0):
    """Korkwand mit Zetteln, Fotos und roten Fäden."""
    def f():
        r, b = random.Random(seed), MeshBuilder()
        b.box(-w / 2, -.012, z - hh / 2, w / 2, 0, z + hh / 2, "kork")
        for q in (rect(-w / 2, z - hh / 2, w / 2, z + hh / 2),):
            b.sweep(q, [(0, 0), (0, .022), (-.03, .022), (-.03, 0)], front(), "eiche", closed=True)
        pins = []
        for i in range(int(w * hh * 16)):
            a, c = r.uniform(-w / 2 + .1, w / 2 - .1), r.uniform(z - hh / 2 + .1, z + hh / 2 - .1)
            q = MeshBuilder()
            ww, h2 = r.choice(((.10, .14), (.13, .09), (.075, .075), (.09, .12)))
            q.box(-ww / 2, -.0005, -h2 / 2, ww / 2, 0, h2 / 2, r.choice(("papier", "papier", "k_senf", "k_creme", "k_taube", "k_salbei")))
            for j in range(int(h2 / .018) - 2):
                q.box(-ww / 2 + .012, -.0008, h2 / 2 - .02 - j * .016, ww / 2 - r.uniform(.012, .04), -.0004, h2 / 2 - .018 - j * .016, "lack_grau")
            b.add(q, Matrix.Translation((a, -.0125 - i * .0007, c)) @ Matrix.Rotation(r.uniform(-.15, .15), 4, "Y"))
            p = MeshBuilder()
            p.lathe([(.001, 0), (.006, .002), (.006, .010), (.002, .013)], 0, 0, r.choice(("lack_rot", "lack_gelb", "lack_blau")), 10)
            b.add(p, Matrix.Translation((a, -.014 - i * .0007, c + h2 / 2 - .012)) @ Matrix.Rotation(HALF, 4, "X"))
            pins.append((a, -.028 - i * .0007, c + h2 / 2 - .012))
        for p, q in zip(pins[::3], pins[2::3]):
            b.tube([p, q], .0012, "seil_rot", 4)
        return b
    o.fix(piece(f"pinnwand_{w}_{hh}_{z}_{seed}", f, 0), solid=False)


def schuhe(o, m="leder", x=0, y=0):
    """Ein Paar Schuhe, greifbar."""
    def f():
        b = MeshBuilder()
        R = lambda y0, w, l, z: [(p[0], p[1] + y0, z) for p in ellipse_ring(0, 0, w, l, 0, 2.6, 24)]
        loft(b, [R(0, .043, .135, 0), R(0, .046, .140, .012), R(0, .045, .138, .020)], "gummi")
        loft(b, [R(0, .043, .134, .020), R(.004, .044, .128, .040), R(.030, .040, .098, .070), R(.055, .034, .066, .100), R(.060, .033, .060, .115)], m, True, False)
        loft(b, [R(.060, .029, .056, .115), R(.055, .028, .055, .070)], "stoff_leinen", False, True)
        for i in range(4):
            b.tube([(-.018, -.030 + i * .016, .073 + i * .008), (.018, -.030 + i * .016, .073 + i * .008)], .002, "stoff_weiss", 5)
        return b
    me = piece("schuh_" + m, f, 0)
    lose(o, me, x - .06, y, 0, .06, .4)
    lose(o, me, x + .06, y - .02, 0, -.10, .4)


def globus(o, x=0, y=0, z=0):
    """Globus auf Holzfuß, dreht sich auf E."""
    o.fix(piece("globusfuss_neu", sc.globe_stand, 0), x, y, z, solid=False)
    o.p("globus", x, y, z + .265)
