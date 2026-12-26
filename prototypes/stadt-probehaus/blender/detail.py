"""Bauteile, die Häuser aus der Nähe und von oben glaubwürdig machen: Dachtechnik, Ladenfronten, Wandleuchten, Klingeltafeln.

Alle Funktionen schreiben in einen MeshBuilder (kit.py). Fassadenebene y = 0, außen = -y; Dächer bekommen ihre Oberkante als z.
"""
import math
import random

from mathutils import Matrix

import house as h
from kit import MeshBuilder, TAU, frame_rect, front, plan, scheibe, side, spur


# ---- Dachtechnik ---------------------------------------------------------------------------------------------
def rohr(b, x, y, z, hh=.75, r=.06):
    """Strangentlüftung mit Regenhaube und Dachmanschette."""
    b.lathe([(r + .10, z), (r + .09, z + .02), (r + .012, z + .10)], x, y, "bitumen", 14)
    b.tube([(x, y, z), (x, y, z + hh)], r, "zink", 12)
    b.lathe([(r + .05, z + hh + .03), (r + .05, z + hh + .05), (.01, z + hh + .12)], x, y, "zink", 14)
    for a in range(3):
        q = a * TAU / 3
        b.tube([(x + r * math.cos(q), y + r * math.sin(q), z + hh - .02), (x + r * math.cos(q), y + r * math.sin(q), z + hh + .04)], .006, "zink", 5)


def pilz(b, x, y, z, r=.28):
    """Dachventilator: Sockelkasten, Lamellenring und Haube."""
    b.box(x - r, y - r, z, x + r, y + r, z + .28, "zink")
    b.lathe([(r * .80, z + .28), (r * .80, z + .50)], x, y, "lack_schwarz", 18)
    for k in range(3):
        b.lathe([(r * .95, z + .31 + k * .07), (r * .97, z + .315 + k * .07), (r * .82, z + .355 + k * .07), (r * .80, z + .35 + k * .07)], x, y, "zink", 18)
    b.lathe([(r * 1.15, z + .52), (r * 1.15, z + .55), (r * .8, z + .66), (.01, z + .72)], x, y, "zink", 18)


def geraet(b, x, y, z, l=2.2, w=1.1, hh=1.15, n=2, rot=0.0):
    """Lüftungs- oder Kältegerät auf Stahlträgern, oben Ventilatoren mit Schutzgitter, seitlich Lamellen."""
    m = MeshBuilder()
    for q in (-w * .36, w * .36):
        m.box(-l / 2 - .1, q - .05, 0, l / 2 + .1, q + .05, .16, "zink")
    m.box(-l / 2, -w / 2, .16, l / 2, w / 2, .16 + hh, "geraetelack")
    for s in (-1, 1):
        k_ = int((hh - .3) / .07)
        for k in range(k_):
            zz = .28 + k * .07
            m.prism([(s * w / 2, zz + .05), (s * (w / 2 + .03), zz), (s * (w / 2 + .03), zz + .008), (s * w / 2, zz + .058)][::s], [], -l / 2 + .10, l / 2 - .45, lambda u, v, d: (d, u, v), "zink")
        m.box(l / 2 - .38, min(s * w / 2, s * (w / 2 + .012)), .26, l / 2 - .06, max(s * w / 2, s * (w / 2 + .012)), .16 + hh - .08, "geraetelack")
        m.box(l / 2 - .12, min(s * w / 2, s * (w / 2 + .035)), .16 + hh * .5, l / 2 - .10, max(s * w / 2, s * (w / 2 + .035)), .16 + hh * .5 + .10, "lack_schwarz")
    zt = .16 + hh
    for i in range(n):
        cx, r = -l / 2 + (i + .5) * l / n, min(w * .40, l / n * .42)
        m.lathe([(r, zt), (r * 1.04, zt + .10), (r * .98, zt + .10), (r * .94, zt + .01)], cx, 0, "zink", 24)
        m.lathe([(.001, zt + .012), (r * .94, zt + .012)], cx, 0, "lack_schwarz", 24)
        for a in range(5):                                     # Flügel
            q = a * TAU / 5
            m.prism([(cx + .05 * math.cos(q), .05 * math.sin(q)), (cx + r * .88 * math.cos(q - .20), r * .88 * math.sin(q - .20)), (cx + r * .88 * math.cos(q + .28), r * .88 * math.sin(q + .28))], [], .045, .03, plan(zt), "zink")
        for a in range(4):
            q = a * math.pi / 4
            m.tube([(cx - r * math.cos(q), -r * math.sin(q), zt + .10), (cx + r * math.cos(q), r * math.sin(q), zt + .10)], .005, "zink", 4)
        for t in (.35, .68):
            m.tube([(cx + r * t * math.cos(TAU * a / 16), r * t * math.sin(TAU * a / 16), zt + .10) for a in range(17)], .005, "zink", 4)
    b.add(m, Matrix.Translation((x, y, z)) @ Matrix.Rotation(rot, 4, "Z"))


def kanal(b, pts, z, w=.42, hh=.36, mat="zink"):
    """Eckiger Lüftungskanal auf Böcken, pts = Weg in der Ebene, nur rechtwinklig."""
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        a, c, e, f = min(x0, x1) - w / 2, min(y0, y1) - w / 2, max(x0, x1) + w / 2, max(y0, y1) + w / 2
        b.box(a, c, z + .22, e, f, z + .22 + hh, mat)
        L = max(e - a, f - c)
        for i in range(int(L / 1.2) + 1):                      # Flansche und Füße
            t = .10 + i * (L - .2) / max(1, int(L / 1.2))
            if e - a > f - c:
                b.box(a + t - .02, c - .025, z + .195, a + t + .02, f + .025, z + .245 + hh, mat)
                b.box(a + t - .04, c, z, a + t + .04, f, z + .20, "lack_schwarz") if i % 2 == 0 else None
            else:
                b.box(a - .025, c + t - .02, z + .195, e + .025, c + t + .02, z + .245 + hh, mat)
                b.box(a, c + t - .04, z, e, c + t + .04, z + .20, "lack_schwarz") if i % 2 == 0 else None


def luke(b, x, y, z, w=.95, d=.95):
    """Dachausstieg mit gewölbtem Blechdeckel, Griff und Haltebügel."""
    b.box(x - w / 2, y - d / 2, z, x + w / 2, y + d / 2, z + .34, "zink")
    b.box(x - w / 2 - .05, y - d / 2 - .05, z + .34, x + w / 2 + .05, y + d / 2 + .05, z + .41, "zink")
    b.prism([(x - w / 2 - .02, z + .41), (x + w / 2 + .02, z + .41), (x + w * .3, z + .46), (x - w * .3, z + .46)], [], -(y - d / 2 - .02), -(y + d / 2 + .02), front(), "zink")
    b.box(x - .07, y - d / 2 - .075, z + .30, x + .07, y - d / 2 - .05, z + .345, "lack_schwarz")
    for s in (-1, 1):
        q = x + s * (w / 2 + .12)
        b.tube([(q, y + d / 2, z), (q, y + d / 2, z + 1.05), (q, y + d / 2 - .45, z + 1.05), (q, y + d / 2 - .45, z)], .02, "zink", 8)


def oberlicht(b, x, y, z, w=1.4, d=2.2):
    """Lichtkuppel über dem Treppenhaus: Aufsatzkranz und Glasdach mit Sprossen."""
    b.box(x - w / 2, y - d / 2, z, x + w / 2, y + d / 2, z + .32, "zink")
    hh, n = .42, max(2, round(d / .55))
    b.prism([(x - w / 2 + .03, z + .32), (x + w / 2 - .03, z + .32), (x, z + .32 + hh)], [], -(y - d / 2 + .03), -(y + d / 2 - .03), front(), "fensterglas")
    for i in range(n + 1):
        yy = y - d / 2 + .03 + i * (d - .06) / n
        b.tube([(x - w / 2 + .03, yy, z + .33), (x, yy, z + .335 + hh), (x + w / 2 - .03, yy, z + .33)], .018, "zink", 6)
    b.tube([(x, y - d / 2, z + .335 + hh), (x, y + d / 2, z + .335 + hh)], .03, "zink", 8)


def box_tuer(b, x, y, z, w=.95, hh=1.95):
    """Stahltür im Dachaufbau, Vorderseite bei y."""
    frame_rect(b, x, z, x + w, z + hh, .06, y - .03, y + .02, "zink")
    b.box(x + .06, y - .015, z + .02, x + w - .06, y + .01, z + hh - .06, "lack_grau")
    b.box(x + w - .16, y - .05, z + .95, x + w - .09, y - .015, z + 1.0, "lack_schwarz")


def antenne(b, x, y, z, hh=3.2, seed=0):
    """Hausantenne: Mast mit Abspannung und zwei Yagi-Reihen."""
    r = random.Random(seed)
    b.tube([(x, y, z), (x, y, z + hh)], .022, "zink", 8)
    b.lathe([(.12, z), (.12, z + .02), (.03, z + .05)], x, y, "zink", 12)
    for a in range(3):
        q = a * TAU / 3 + r.random()
        b.tube([(x, y, z + hh * .62), (x + 1.05 * math.cos(q), y + 1.05 * math.sin(q), z + .02)], .004, "schmiedeeisen", 4)
    for k, zz in enumerate((hh - .10, hh - .62)):
        q = r.uniform(0, TAU)
        c, s, L = math.cos(q), math.sin(q), .75 - k * .15
        b.tube([(x - c * L * .3, y - s * L * .3, z + zz), (x + c * L, y + s * L, z + zz)], .010, "edelstahl", 6)
        for i in range(7):
            t, e = -L * .28 + i * L * 1.24 / 6, .34 - i * .028
            px, py = x + c * t, y + s * t
            b.tube([(px - s * e, py + c * e, z + zz), (px + s * e, py - c * e, z + zz)], .005, "edelstahl", 5)


def schuessel(b, x, y, z, rot=0.6, r=.40):
    """Satellitenschüssel am Standrohr."""
    m = MeshBuilder()
    m.lathe([(.001, -.055), (r * .4, -.045), (r * .75, -.012), (r, .035), (r + .008, .035), (r * .75, -.022), (r * .4, -.058), (.001, -.068)], 0, 0, "lack_weiss", 24)
    m.tube([(0, -r * .95, .03), (0, -r * .25, .42)], .009, "zink", 6)
    m.box(-.03, -r * .25 - .03, .38, .03, -r * .25 + .03, .48, "lack_schwarz")
    b.add(m, Matrix.Translation((x, y, z + 1.0)) @ Matrix.Rotation(rot, 4, "Z") @ Matrix.Rotation(math.radians(58), 4, "X"))
    b.tube([(x, y, z), (x, y, z + 1.0)], .025, "zink", 8)
    b.box(x - .22, y - .22, z, x + .22, y + .22, z + .06, "stein_grau")


def gelaender(b, pts, z, hh=1.05, closed=True, mat="zink"):
    """Absturzsicherung um ein Flachdach: Pfosten mit Fußplatte, Knie- und Handlauf."""
    p = pts + pts[:1] if closed else pts
    for q in (hh, hh * .52):
        b.tube([(x, y, z + q) for x, y in p], .019, mat, 7)
    for (x0, y0), (x1, y1) in zip(p, p[1:]):
        L = math.dist((x0, y0), (x1, y1))
        n = max(1, round(L / 1.8))
        for i in range(n):
            x, y = x0 + (x1 - x0) * i / n, y0 + (y1 - y0) * i / n
            b.tube([(x, y, z), (x, y, z + hh)], .02, mat, 7)
            b.box(x - .06, y - .06, z, x + .06, y + .06, z + .012, mat)


def gully(b, x, y, z):
    """Dachablauf mit Laubfangkorb."""
    b.lathe([(.19, z), (.17, z + .012), (.10, z + .012)], x, y, "zink", 14)
    b.lathe([(.09, z + .01), (.09, z + .08), (.05, z + .13), (.001, z + .14)], x, y, "schmiedeeisen", 10)


def laufsteg(b, x0, y0, x1, y1, z):
    """Betonplatten als Wartungsweg auf dem Dach."""
    lang = abs(x1 - x0) > abs(y1 - y0)
    n = max(1, round((abs(x1 - x0) if lang else abs(y1 - y0)) / .52))
    r = random.Random(int(x0 * 10 + y0))
    for i in range(n):
        x, y = (min(x0, x1) + i * .52, y0) if lang else (x0, min(y0, y1) + i * .52)
        b.box(x + .01, y + .01 + r.uniform(-.01, .01), z, x + .50, y + .50, z + .035 + r.uniform(0, .006), "gehwegplatte")


# ---- Fassade -------------------------------------------------------------------------------------------------
def wandleuchte(b, x, z, y=0.0, mat="messing", hh=.62):
    """Fackelleuchte mit Milchglasschirm."""
    m = MeshBuilder()
    m.prism([(-.07, -hh * .5), (.07, -hh * .5), (.10, hh * .2), (-.10, hh * .2)], [], .03, 0, front(), mat)
    m.lathe([(.015, -hh * .55), (.05, -hh * .40), (.07, -hh * .1), (.12, hh * .05), (.12, hh * .09), (.02, hh * .09)], 0, -.14, mat, 18)
    m.lathe([(.10, hh * .09), (.135, hh * .30), (.14, hh * .5), (.125, hh * .5), (.09, hh * .12)], 0, -.14, "leuchtwarm", 18)
    m.box(-.02, -.12, -hh * .15, .02, 0, -.02, mat)
    b.add(m, Matrix.Translation((x, y, z)))


def klingeltafel(b, x, z, reihen=8, spalten=4, y=0.0):
    b.box(x - .06 - spalten * .085, y - .025, z - .10, x + .06 + spalten * .085, y, z + .16 + reihen * .052, "edelstahl")
    for i in range(spalten):
        for j in range(reihen):
            q, zz = x + (i - (spalten - 1) / 2) * .17, z + j * .052
            b.box(q - .065, y - .029, zz, q + .025, y - .024, zz + .034, "papier")
            b.box(q + .040, y - .034, zz + .006, q + .062, y - .024, zz + .028, "messing")
    b.box(x - .07, y - .030, z + .04 + reihen * .052, x + .07, y - .024, z + .11 + reihen * .052, "lack_schwarz")


def ladenfront(H, M, w, hh, art, text="", rahmen="lack_schwarz", sockel="granit_alt", schrift="Cinzel", farbe="schriftgold", markise="", tuer=True, feld=0, tief=.22, gr=.30, raum="raum_laden", breite=4.2):
    """Schaufenster in einer Wandöffnung w x hh, Ursprung Mitte unten in der Fassadenebene. art: 'laden' oder 'buero'.

    Aufbau von unten: Steinsockel, Schaufenster mit Pfosten (dahinter ein eingerichteter Raum), Schriftband, Oberlicht.
    """
    b = MeshBuilder()
    zs, zb = .48, min(3.05, hh - .55)                         # Oberkante Sockel, Unterkante Schriftband
    x0, x1 = -w / 2, w / 2
    td = 1.05 if tuer else 0
    tx = x1 - td                                              # Tür rechts
    b.box(x0, tief - .12, 0, tx, tief + .10, zs - .05, sockel)
    b.box(x0, tief - .17, zs - .05, tx, tief + .10, zs, "stein_hell_alt")
    b.prism(rect_(x0, 0, x1, hh), [rect_(x0 + .07, zs if not tuer else .0, x1 - .07, zb - .02), rect_(x0 + .07, zb + .50, x1 - .07, hh - .07)] if hh - zb > .75 else [rect_(x0 + .07, zs if not tuer else .0, x1 - .07, zb - .02)], -tief, -tief - .09, front(), rahmen)
    n = max(1, round((tx - x0) / 1.35))
    for i in range(1, n):                                     # Pfosten
        x = x0 + i * (tx - x0) / n
        b.box(x - .03, tief - .02, zs, x + .03, tief + .09, zb, rahmen)
    b.box(x0 + .05, tief, zb - .50, x1 - .05, tief + .07, zb - .455, rahmen)        # Kämpfer
    if tuer:
        b.box(tx - .035, tief - .03, 0, tx + .035, tief + .09, zb, rahmen)
        frame_rect(b, tx + .04, .01, x1 - .075, zb - .51, .085, tief + .015, tief + .065, rahmen, .20)
        b.tube([(tx + .12, tief - .05, .95), (tx + .12, tief - .05, 1.45)], .014, "messing", 8)
        for z in (.97, 1.43):
            b.tube([(tx + .12, tief - .05, z), (tx + .12, tief + .02, z)], .010, "messing", 6)
        b.box(tx, tief - .20, -.10, x1, tief + .1, .008, "granit")
    scheibe(b, x0 + .06, (zs if not tuer else .06), x1 - .06, zb - .02, tief + .045, raum, feld * 2, breite)
    b.box(x0, tief - .16, zb - .02, x1, tief + .02, zb + .50, rahmen)               # Schriftband
    b.box(x0, tief - .21, zb + .46, x1, tief + .02, zb + .52, rahmen)
    b.box(x0, tief - .18, zb - .05, x1, tief + .02, zb, rahmen)
    if hh - zb > .75:
        scheibe(b, x0 + .06, zb + .50, x1 - .06, hh - .06, tief + .045, raum, feld * 2 + 1, breite, zb + .1)
        for i in range(1, max(2, round(w / .75))):
            x = x0 + i * w / max(2, round(w / .75))
            b.box(x - .016, tief + .005, zb + .50, x + .016, tief + .06, hh - .06, rahmen)
    H.w(h.to_mesh(b, "ladenfront", 0), *M.translation, M.to_euler().z)
    put = lambda me, x, y, z: H.z(me, *(M @ Matrix.Translation((x, y, z))).translation, M.to_euler().z)
    if text:
        t = h.text_mesh(text, gr, farbe, .012, schrift, fein=False)
        W_ = max((v.co.x for v in t.vertices), default=1) - min((v.co.x for v in t.vertices), default=0)
        if W_ > w - .3:
            f = (w - .3) / W_
            t = t.copy()
            t.transform(Matrix.Diagonal((f, 1, f, 1)))
        put(t, 0, tief - .175, zb + .24)
    if markise:
        m = MeshBuilder()
        a, c, n = 1.15, .55, max(4, round(w / .28))
        for i in range(n):                                    # Stoffbahnen, unten Volant
            u0, u1 = x0 + i * w / n, x0 + (i + 1) * w / n
            f = markise if i % 2 else "stoff_weiss"
            for q in ([(u0, tief - .2, zb + .46), (u0, tief - .2 - a, zb + .46 - c), (u1, tief - .2 - a, zb + .46 - c), (u1, tief - .2, zb + .46)],
                      [(u0, tief - .2 - a, zb + .46 - c), (u0, tief - .2 - a, zb + .26 - c), (u1, tief - .2 - a, zb + .26 - c), (u1, tief - .2 - a, zb + .46 - c)]):
                d = [(x, y + .006, z - .006) for x, y, z in q]
                m.face(q, f, sheet=True)
                m.face(d[::-1], f, sheet=True)
        m.tube([(x0, tief - .2 - a, zb + .455 - c), (x1, tief - .2 - a, zb + .455 - c)], .016, "zink", 7)
        for x in (x0 + .03, x1 - .03):
            m.tube([(x, tief - .1, zb - .25), (x, tief - .2 - a, zb + .45 - c)], .012, "zink", 6)
        put(h.to_mesh(m, "markise", 0), 0, 0, 0)


def rect_(x0, z0, x1, z1):
    return [(x0, z0), (x1, z0), (x1, z1), (x0, z1)]


def glasdach(b, w, d, z, y=0.0, mat="edelstahl"):
    """Vordach aus Stahl und Glas mit Zugstangen; Ursprung Mitte an der Fassade."""
    n = max(2, round(w / 1.3))
    b.box(-w / 2, y - d, z, w / 2, y - d + .12, z + .16, mat)
    b.box(-w / 2, y - .12, z, w / 2, y, z + .16, mat)
    for i in range(n + 1):
        x = -w / 2 + .05 + i * (w - .1) / n
        b.box(x - .05, y - d + .12, z + .01, x + .05, y - .12, z + .13, mat)
        if i in (1, n - 1):
            b.tube([(x, y - d * .85, z + .14), (x, y - .02, z + 1.35)], .016, mat, 8)
            b.lathe([(.05, z + 1.28), (.05, z + 1.42)], x, y - .02, mat, 10)
    b.box(-w / 2 + .02, y - d + .02, z + .165, w / 2 - .02, y - .02, z + .185, "glas")
    for i in range(n):                                        # Einbaustrahler im Rahmen
        x = -w / 2 + .05 + (i + .5) * (w - .1) / n
        b.box(x - .22, y - d + .02, z - .008, x + .22, y - d + .08, z, "leuchtweiss")
