"""Schulviertel: Grundschule mit Turnhalle und Schulhof, Kindergarten mit Garten, öffentlicher Spielplatz.

Aufruf: python schule.py <zielordner>  ->  schule.glb und schule.json
Koordinaten je Haus: x an der Straßenseite, y vom Betrachter weg, z = 0 auf dem Fußboden; das Gelände liegt 30 cm tiefer.
Beim Spielplatz liegt z = 0 auf dem Gelände.
"""
import json
import math
import os
import random
import sys

import bpy
from mathutils import Matrix, Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import house as h  # noqa: E402
import kit  # noqa: E402
import moebel as mo  # noqa: E402
import wohnhaus as wh  # noqa: E402
from kit import *  # noqa: E402,F403
from laeden import BOOKS, kitchen_run, mirror_glass, shelf_props, wall_shelf, walls  # noqa: E402
from strasse import modern_window  # noqa: E402
from wohnhaus import GELAENDE, Haus, bath, fit, op, plate, tiles  # noqa: E402
import kita as ki  # noqa: E402
from kita import KF, KS, ausbau, vorhaenge, wall  # noqa: E402

piece = h.piece
HALF = math.pi / 2
FARBEN = ("lack_rot", "lack_blau", "lack_gelb", "lack_gruen")


class Ort_(Haus):
    """Haus mit Angaben für Klettern und Rutschen."""

    def __init__(self, name, frame="lack_weiss"):
        super().__init__(name, frame)
        self.oeffnungen, self.extra = [], {}
        self.kletter, self.rutschen, self.anzeige = [], [], None  # ["box", x0..z1, fest?] | ["huelle", Punkte, fest?]; Rutschen als Punktzüge


# ---- Gemeinsame Bauteile ----------------------------------------------------------------------------------------
def double_door(H, at, rot, w, hh, mat, th, light=.55, glazed=1, deg=88):
    """Zweiflügelige Tür mit Oberlicht; at = Mitte unten in der Wandvorderseite, Blockrahmen in der Wand."""
    M = Matrix.Translation(at) @ Matrix.Rotation(rot, 4, "Z")
    d = hh - light
    y = min(.14, th * .4)

    def rahmen():
        b = MeshBuilder()
        frame_rect(b, -w / 2, 0, w / 2, hh, .06, y, y + .10, mat, .001)
        if light:
            b.box(-w / 2 + .06, y, d, w / 2 - .06, y + .10, d + .07, mat)
            for i in range(1, 4):
                x = -w / 2 + w * i / 4
                b.box(x - .014, y + .03, d + .07, x + .014, y + .08, hh - .06, mat)
            b.box(-w / 2 + .05, y + .05, d + .06, w / 2 - .05, y + .056, hh - .05, "fensterscheibe")
        return b
    H.w(piece(f"doppelrahmen_{w}x{hh}_{mat}_{th:.2f}", rahmen, .002), *at, rot)
    lw, lh = w / 2 - .065, d - .02
    name = f"{w}x{hh}_{mat}_{glazed}"
    leaf = lambda: panel_door(lw, lh, mat, (.24, .46) if glazed < 2 else (.36,), t=.055, glazed=glazed)
    for s in (-1, 1):
        p = (M @ Matrix.Translation((s * (w / 2 - .06), y + .02, .01))).translation
        H.put(piece(f"fluegeltuer_{name}{'l' if s < 0 else 'r'}", leaf if s < 0 else lambda: h.mirror(leaf()), .003), *p, rot, move=("dreh", -s * deg))


def slope_roof(b, W, D, ZE, pitch, over, tile, verge=.35, holes=((), ()), sparren="lack_weiss"):
    """Satteldach, First entlang x, Traufhöhe ZE an den Wänden. Liefert die Firsthöhe."""
    c, s = math.cos(pitch), math.sin(pitch)
    SL = (D / 2 + over) / c
    z0 = ZE - over * math.tan(pitch) + .06
    for k in (0, 1):
        ey, sy = (-over, 1) if k == 0 else (D + over, -1)
        to = lambda u, v, q, ey=ey, sy=sy: (u, ey + sy * (v * c - q * s), z0 + v * s + q * c)
        b.prism(rect(-verge, 0, W + verge, SL + .02), list(holes[k]), .0, -.05, to, tile)
        b.prism(rect(-verge + .05, .06, W + verge - .05, SL - .02), list(holes[k]), -.05, -.22, to, "lack_weiss")
        n = round((W + 2 * verge - .3) / .82)
        for i in range(n + 1):                                 # Sparrenköpfe unter dem Überstand
            x = -verge + .15 + i * (W + 2 * verge - .3) / n
            b.prism([(x - .05, .10), (x + .05, .10), (x + .05, over / c + .04), (x - .05, over / c + .04)], [], -.22, -.36, to, sparren)
        for x0, x1 in ((-verge - .035, -verge + .015), (W + verge - .015, W + verge + .035)):   # Ortgangbrett mit Blech
            b.prism(rect(x0, -.01, x1, SL + .01), [], .03, -.30, to, "lack_weiss")
            b.prism(rect(x0 - .012, -.02, x1 + .012, SL + .01), [], .045, .03, to, "zink")
        for i in range(round(W / 1.1)):                        # Schneefang
            x = .3 + i * (W - .6) / max(1, round(W / 1.1) - 1)
            b.prism([(0, 0), (.14, 0), (0, .15)], [], x - .006, x + .006, lambda u, v, d, to=to: to(d, over / c + .25 + u, v + .004), "zink")
        for q in (.05, .10):
            b.prism(rect(.2, over / c + .245, W - .2, over / c + .257), [], q + .012, q, to, "zink")
        yg = ey - sy * .06
        pr = [(.075 * math.cos(math.radians(a)), .075 * math.sin(math.radians(a))) for a in range(180, 361, 30)]
        pr += [(.068 * math.cos(math.radians(a)), .068 * math.sin(math.radians(a))) for a in range(360, 179, -30)]
        b.prism([(yg + p[0], z0 - .03 + p[1]) for p in pr], [], -verge, W + verge, side(), "zink")
    top = ZE + D / 2 * math.tan(pitch) + .06
    b.tube([(-verge, D / 2, top + .03), (W + verge, D / 2, top + .03)], .10, tile, 8)
    return top


def pipe(b, x, y0, y1, zt, zb):
    """Fallrohr von der Rinne (y0) an die Wand (y1)."""
    b.tube([(x, y0, zt), (x, y0, zt - .1), (x, y1, zt - .6), (x, y1, zb)], .05, "zink", 10)


def lettering(H, txt, size, x, y, z, rot=0.0, mat="schriftgold", font="Playfair", depth=.02):
    H.z(h.text_mesh(txt, size, mat, depth, font), x, y, z, rot)


def clock_face(r=.75):
    """Turmuhr, Rückseite bei y = 0, Mitte im Ursprung."""
    b = MeshBuilder()
    disc = lambda q: [(q * math.cos(math.tau * i / 48), q * math.sin(math.tau * i / 48)) for i in range(48)]
    b.prism(disc(r), [], 0, .05, front(), "papier")
    b.prism(disc(r + .09), [disc(r - .005)[::-1]], 0, .10, front(), "stein_hell")
    for i in range(12):
        a = i * math.tau / 12
        w, l = (.032, .17) if i % 3 == 0 else (.018, .10)
        p = lambda u, v, a=a: (math.sin(a) * v + math.cos(a) * u, math.cos(a) * v - math.sin(a) * u)
        b.prism([p(-w, r - .06 - l), p(w, r - .06 - l), p(w, r - .06), p(-w, r - .06)], [], .045, .058, front(), "lack_schwarz")
    for a, l, w, d in ((math.radians(325), r * .52, .035, .064), (math.radians(60), r * .78, .024, .072)):   # zehn vor elf
        p = lambda u, v, a=a: (math.sin(a) * v + math.cos(a) * u, math.cos(a) * v - math.sin(a) * u)
        b.prism([p(-w, -.14), p(w, -.14), p(w * .4, l), p(-w * .4, l)], [], d - .01, d, front(), "lack_schwarz")
    b.prism([(.05 * math.cos(math.tau * i / 16), .05 * math.sin(math.tau * i / 16)) for i in range(16)], [], .05, .085, front(), "messing")
    return b


def hooks(n, pitch=.28, seed=0, z=1.35, bags=True, mats=("stoff_ziegel", "stoff_taube", "stoff_senf", "stoff_salbei", "stoff_leinen")):
    """Hakenleiste mit Turnbeuteln. Ursprung links, Rückseite y = 0."""
    b, r = MeshBuilder(), random.Random(seed)
    b.box(0, -.022, z, n * pitch, 0, z + .11, "eiche")
    for i in range(n):
        x = (i + .5) * pitch
        b.tube([(x, -.022, z + .06), (x, -.075, z + .055), (x, -.09, z + .085)], .007, "messing", 6)
        if bags and r.random() < .72:
            m, l, w = r.choice(mats), r.uniform(.30, .42), r.uniform(.085, .115)
            b.tube([(x - .03, -.06, z - .07), (x, -.08, z + .06), (x + .03, -.06, z - .07)], .004, "seil", 5)
            R = lambda q, y, zz: ellipse_ring(x, -.065, q, y, zz, 2.6, 18)
            loft(b, [R(.035, .025, z - .05), R(.030, .022, z - .09), R(w * .85, .042, z - .15), R(w, .052, z - l * .75), R(w * .92, .048, z - l), R(w * .5, .02, z - l - .03)], m)
    return b


def bench(l=1.6, z=.42, d=.32, mat="kiefer", legs="schmiedeeisen"):
    b = MeshBuilder()
    n = 4
    for i in range(n):
        y = -d + i * d / n
        b.box(0, y + .006, z - .03, l, y + d / n - .006, z, mat)
    for x in (.12, l - .15):
        b.box(x, -d + .02, 0, x + .03, -d + .05, z - .03, legs)
        b.box(x, -.05, 0, x + .03, -.02, z - .03, legs)
        b.box(x, -d + .02, z - .07, x + .03, -.02, z - .03, legs)
    return b


def taps(o, x0, z, n):
    """Bewegliche Hebel über der Waschrinne; Godot lässt dazu Wasser laufen."""
    def lever():
        b = MeshBuilder()
        b.lathe([(.016, -.01), (.016, .012), (.004, .018)], 0, 0, "edelstahl", 10)
        b.tube([(0, 0, .008), (0, -.075, .022)], .007, "edelstahl", 8)
        return b
    for i in range(n):
        o.move(piece("wasserhahn", lever, 0), x0 + (i + .5) * .62, -.042, z + .205, ("dreh", 70))


def light_switch(H, x, y, z, rot, room):
    """Lichtschalter; room = Raumname, dessen Lampen er schaltet."""
    def plate_():
        b = MeshBuilder()
        b.box(-.042, -.009, -.042, .042, 0, .042, "papier")
        return b
    def key():
        b = MeshBuilder()
        b.box(-.026, -.010, -.026, .026, .004, .026, "lack_weiss")
        return b
    M = Matrix.Translation((x, y, z)) @ Matrix.Rotation(rot, 4, "Z")
    H.w(piece("schalterplatte", plate_, .002), x, y, z, rot)
    H.put(piece(f"lichtschalter_{room}", key, .002), *(M @ Matrix.Translation((0, -.010, 0))).translation, rot, move=("kipp", 14))


def frame_board(w, hh, wood="eiche", rail=True, back=None):
    """Rahmen um eine Tafel oder Pinnwand: Mitte unten, Rückseite y = 0."""
    b = MeshBuilder()
    frame_rect(b, -w / 2 - .05, -.05, w / 2 + .05, hh + .05, .05, -.045, 0, wood)
    if back:
        b.box(-w / 2, -.02, 0, w / 2, 0, hh, back)
    if rail:
        b.box(-w / 2 - .05, -.13, -.075, w / 2 + .05, 0, -.05, wood)
        b.box(-w / 2 - .05, -.13, -.05, w / 2 + .05, -.118, -.03, wood)
        for x, m in ((-.4, "papier"), (-.28, "lack_gelb"), (.35, "papier")):
            b.box(x, -.09, -.05, x + .08, -.078, -.038, m)
        b.box(.7, -.10, -.05, .86, -.05, -.012, "stoff_ocker")
    return b


def wing(w, hh, mat="tafel"):
    b = MeshBuilder()
    frame_rect(b, 0, 0, w, hh, .03, -.022, 0, "eiche")
    b.box(.03, -.018, .03, w - .03, -.004, hh - .03, mat)
    return b


def globe_stand():
    b = MeshBuilder()
    b.lathe([(.11, 0), (.11, .012), (.05, .025), (.014, .05), (.014, .10)], 0, 0, "eiche_dunkel", 24)
    b.tube([(.165 * math.sin(math.radians(a)), 0, .265 - .165 * math.cos(math.radians(a))) for a in range(0, 181, 15)], .006, "messing", 6)
    return b


def opal_lamp():
    """Schulleuchte: Baldachin, Messingrohr, Opalglaskugel; hängt vom Ursprung 1,2 m nach unten."""
    b = MeshBuilder()
    b.lathe([(.001, 0), (.062, 0), (.058, -.02), (.02, -.05), (.008, -.06), (.008, -.86), (.03, -.88), (.075, -.90), (.078, -.94), (.001, -.94)][::-1], 0, 0, "messing", 24)
    b.lathe([(.17 * math.sin(math.radians(a)), -1.08 - .17 * math.cos(math.radians(a))) for a in range(0, 166, 11)], 0, 0, "opalglas", 28)
    return b


def stall_door(w, hh, mat):
    b = MeshBuilder()
    b.box(.004, 0, .12, w - .004, .03, hh, mat)
    b.tube([(w - .07, -.05, 1.0), (w - .07, .08, 1.0)], .012, "edelstahl", 8)
    b.lathe([(.022, .985), (.022, 1.015)], w - .07, -.05, "edelstahl", 12)
    return b


def stalls(H, o, n, w, d, hh, mat, wc="toilette", side_="r"):
    """WC-Kabinen entlang einer Wand: o = Bezugsrahmen, Trennwände in Resopal, Türen beweglich."""
    b = MeshBuilder()
    for i in range(n + 1):
        x = i * w
        b.box(x - .015, -d, .12, x + .015, -.02, hh, mat)
        b.box(x - .02, -d - .02, 0, x + .02, -d + .02, hh + .06, "edelstahl")
    b.box(-.02, -d - .02, hh + .02, n * w + .02, -d + .02, hh + .06, "edelstahl")
    for i in range(n):
        b.box(i * w + .72, -d - .012, .12, (i + 1) * w - .02, -d + .012, hh, mat)
    o.fix(to_mesh(b, "kabinen", .002))
    for i in range(n):
        o.fix(piece("toilette", toilet, 0), i * w + w / 2, 0)
        o.move(piece(f"kabinentuer_{mat}_{hh}", lambda: stall_door(.70, hh, mat), .002), i * w + .02, -d - .012, 0, ("dreh", -80))


def basin_row(n, z=.82, mat="porzellan"):
    """Waschrinne mit n Hähnen, Ursprung links, Rückseite y = 0."""
    b, w = MeshBuilder(), n * .62
    b.box(0, -.46, z - .16, w, 0, z - .13, mat)
    for x0, y0, x1, y1 in ((0, -.46, w, -.43), (0, -.06, w, 0), (0, -.43, .03, -.06), (w - .03, -.43, w, -.06)):
        b.box(x0, y0, z - .13, x1, y1, z, mat)
    for x in (.15, w - .18):
        b.box(x, -.40, z - .30, x + .03, 0, z - .16, "edelstahl")
    for i in range(n):
        x = (i + .5) * .62
        b.tube([(x, -.03, z), (x, -.03, z + .16), (x, -.09, z + .19), (x, -.17, z + .16), (x, -.18, z + .12)], .012, "edelstahl", 8)
        b.lathe([(.02, z), (.02, z + .02), (.013, z + .03)], x, -.03, "edelstahl", 12)
        for s in (-1, 1):
            b.tube([(x, -.03, z + .06), (x + s * .05, -.03, z + .06)], .008, "edelstahl", 6)
    b.tube([(w / 2, -.25, z - .16), (w / 2, -.25, z - .42), (w / 2, -.02, z - .46)], .02, "edelstahl", 8)
    return b


# ---- Turnhalle ----------------------------------------------------------------------------------------------------
def wall_bars(n=3):
    b, w, hh = MeshBuilder(), .90, 2.55
    for i in range(n + 1):
        b.box(i * w - .02, -.14, 0, i * w + .02, 0, hh, "kiefer")
    for k in range(15):
        z = .14 + k * .165
        b.tube([(0, -.10 if k < 14 else -.17, z), (n * w, -.10 if k < 14 else -.17, z)], .019, "kiefer", 8)
    return b


def vault_box():
    """Sprungkasten: fünf Teile, Lederpolster."""
    b = MeshBuilder()
    H_, L0, L1, W0, W1 = .95, .82, .72, .42, .23
    for i in range(5):
        t0, t1 = i / 5, (i + 1) / 5
        z0, z1 = i * H_ / 5 + .004, (i + 1) * H_ / 5 - .004
        q = lambda t: (L0 + (L1 - L0) * t, W0 + (W1 - W0) * t)
        (l0, w0), (l1, w1) = q(t0), q(t1)
        r = [[(-l, -w, z), (l, -w, z), (l, w, z), (-l, w, z)] for l, w, z in ((l0, w0, z0), (l1, w1, z1))]
        for k in range(4):
            b.face([r[0][k], r[0][(k + 1) % 4], r[1][(k + 1) % 4], r[1][k]], "kiefer")
        b.face(r[0][::-1], "kiefer")
        b.face(r[1], "kiefer")
        for s in (-1, 1):
            b.box(s * (l0 + l1) / 2 - .012, -.07, (z0 + z1) / 2 - .018, s * (l0 + l1) / 2 + .012, .07, (z0 + z1) / 2 + .018, "eiche_dunkel")
    m = [ellipse_ring(0, 0, (L1 + .02) * k, (W1 + .02) * k, z, 9, 32) for k, z in ((.98, H_), (1.02, H_ + .02), (1.02, H_ + .08), (.96, H_ + .11), (.7, H_ + .12))]
    loft(b, m, "leder")
    return b


def mat_(l, w, t, m="matte_blau", handles=True):
    b = MeshBuilder()
    e = [ellipse_ring(0, 0, l / 2 * k, w / 2 * k, z, 24, 40) for k, z in ((.992, 0), (1, .012), (1, t - .012), (.992, t))]
    loft(b, e, m)
    if handles:
        for x in (-l * .28, l * .28):
            for s in (-1, 1):
                b.tube([(x - .07, s * (w / 2), t * .5), (x - .06, s * (w / 2 + .02), t * .5), (x + .06, s * (w / 2 + .02), t * .5), (x + .07, s * (w / 2), t * .5)], .008, "stoff_weiss", 6)
    return b


def net_tube(b, r0, r1, z0, z1, n=12, rows=4, mat="stoff_weiss", rad=.004):
    """Kreisnetz mit Rauten (Korb)."""
    ring = [[((r0 + (r1 - r0) * j / rows) * math.cos(math.tau * (i + .5 * (j % 2)) / n), (r0 + (r1 - r0) * j / rows) * math.sin(math.tau * (i + .5 * (j % 2)) / n), z0 + (z1 - z0) * j / rows) for i in range(n)] for j in range(rows + 1)]
    for j in range(rows):
        for i in range(n):
            a = ring[j][i]
            for k in ((i, i - 1) if j % 2 == 0 else (i, (i + 1) % n)):
                b.tube([a, ring[j + 1][k % n]], rad, mat, 4)


def hoop(arm=1.0):
    """Basketballkorb: Rückseite an der Wand (y = 0), Ringhöhe im Ursprung."""
    b = MeshBuilder()
    y = -arm
    b.box(-.90, y - .03, -.15, .90, y, .90, "lack_weiss")
    for r_ in ((-.90, -.15, .90, .90), (-.30, .0, .30, .45)):
        frame_rect(b, *r_, .05, y - .034, y - .028, "lack_rot")
    for x in (-.45, .45):
        b.box(x - .03, y, .05, x + .03, 0, .11, "schmiedeeisen")
        b.box(x - .03, y, .62, x + .03, 0, .68, "schmiedeeisen")
        b.tube([(x, 0, .08), (x, y, .65)], .018, "schmiedeeisen", 6)
    q = MeshBuilder()
    q.tube([(.225 * math.cos(math.tau * i / 24), .225 * math.sin(math.tau * i / 24), 0) for i in range(25)], .010, "lack_orange", 8)
    net_tube(q, .225, .13, 0, -.42)
    b.add(q, Matrix.Translation((0, y - .03 - .38, 0)))
    b.box(-.07, y - .18, -.03, .07, y - .03, .02, "lack_orange")
    return b


def goal(w=3.0, hh=2.0, d=.9):
    """Tor mit Netz, Ursprung Mitte Torlinie, Netz nach +y."""
    b = MeshBuilder()
    for s in (-1, 1):
        n = 8
        for i in range(n):
            b.box(s * w / 2 - .04, -.04, i * hh / n, s * w / 2 + .04, .04, (i + 1) * hh / n, "lack_rot" if i % 2 else "lack_weiss")
        b.tube([(s * w / 2, .0, hh - .03), (s * w / 2, d * .45, hh - .05), (s * w / 2, d, .03), (s * w / 2, 0, .03)], .016, "zink", 8)
    n = 12
    for i in range(n):
        b.box(-w / 2 - .04 + i * (w + .08) / n, -.04, hh, -w / 2 - .04 + (i + 1) * (w + .08) / n, .04, hh + .08, "lack_rot" if i % 2 else "lack_weiss")
    b.tube([(-w / 2, d, .03), (w / 2, d, .03)], .016, "zink", 8)
    prof = [(0, hh), (d * .45, hh - .05), (d * .72, hh * .5), (d, .05)]
    for i in range(int(w / .15) + 1):
        x = -w / 2 + i * w / int(w / .15)
        b.tube([(x, *p) for p in prof], .0035, "stoff_weiss", 3)
    for k in range(15):
        t = k / 14 * 3
        a, c = prof[min(2, int(t))], prof[min(2, int(t)) + 1]
        f = t - min(2, int(t))
        y, z = a[0] + (c[0] - a[0]) * f, a[1] + (c[1] - a[1]) * f
        b.tube([(-w / 2, y, z), (w / 2, y, z)], .0035, "stoff_weiss", 3)
    return b


def climbing_rope(l):
    b = MeshBuilder()
    b.tube([(0, 0, 0), (0, 0, -l)], .019, "seil", 10)
    b.lathe([(.002, -l - .10), (.05, -l - .09), (.055, -l - .03), (.03, -l + .02), (.019, -l + .03)], 0, 0, "seil", 12)
    b.box(-.03, -.03, -.05, .03, .03, .02, "schmiedeeisen")
    return b


def basketball():
    b = MeshBuilder()
    r = .12
    prof = [(max(.0004, r * math.sin(math.pi * i / 14)), r - r * math.cos(math.pi * i / 14)) for i in range(15)]
    b.lathe(prof, 0, 0, "ballgummi", 24)
    for k in range(3):
        a = k * math.pi / 3
        b.tube([(r * 1.002 * math.sin(t) * math.cos(a), r * 1.002 * math.sin(t) * math.sin(a), r - r * 1.002 * math.cos(t)) for t in (math.tau * i / 32 for i in range(33))], .0022, "lack_schwarz", 4)
    return b


def ball_rack():
    b = MeshBuilder()
    for x in (0, 1.5):
        for y in (-.45, 0):
            b.box(x - .015, y - .015, 0, x + .015, y + .015, .95, "schmiedeeisen")
    for z in (.18, .52, .86):
        for y in (-.36, -.10):
            b.tube([(0, y, z), (1.5, y, z)], .012, "zink", 8)
        for x in (0, 1.5):
            b.tube([(x, -.45, z), (x, 0, z)], .012, "zink", 8)
    return b


def gym(H, b, X0, X1, Y0, Y1, TOP):
    """Turnhalle östlich am Schulhaus: teilt die Ostwand des Hauses für y < 13."""
    T, D = .36, 13.0
    out, inn = "ziegel_rot", "wand_weiss"
    xm = (X0 + X1) / 2
    rise = 2.6
    hi = lambda u, w=2.6: op(u, w, 3.45, 1.9, "fest", teil=.5, m="lack_gruen", bank=False)
    wall(H, b, (X0, Y0), (X1, Y0), -.02, TOP, [hi(4.2), hi(7.5), hi(10.8)], out, inn, T, "stein_hell", top=[(X1 - X0, TOP), (xm - X0, TOP + rise), (0, TOP)])
    wall(H, b, (X1, Y0), (X1, Y1), -.02, TOP, [hi(u) for u in (3.0, 6.9, 10.8, 14.7, 18.3)], out, inn, T)
    wall(H, b, (X1, Y1), (X0, Y1), -.02, TOP, [hi(4.2)], out, inn, T, "stein_hell", top=[(X1 - X0, TOP), (xm - X0, TOP + rise), (0, TOP)])
    wall(H, b, (X0, Y1), (X0, D), -.02, TOP, [op(Y1 - 15.6, 1.9, .02, 2.55, "frei"), hi(Y1 - 19.4), hi(Y1 - 22.9)], out, inn, T)
    double_door(H, (X0, 15.6, 0), -HALF, 1.9, 2.55, "lack_gruen", T, .40, 2)
    b.box(X0 - .0, Y0 - .03, GELAENDE - .3, X1 + .03, Y1 + .03, -.02, "stein_grau")
    r = [X0, Y0 + T, X1 - T, Y1 - T]
    plate(b, [X0, Y0 + T, X1 - T, D], 0, "sportboden")
    plate(b, [X0 + T, D, X1 - T, Y1 - T], 0, "sportboden")
    # Prallschutz und Sockel
    for x0, y0, x1, y1 in ((X1 - T - .03, r[1], X1 - T, r[3]), (X0 + T, r[1], X1 - T, r[1] + .03), (X0 + T, r[3] - .03, X1 - T, r[3])):
        b.box(x0, y0, 0, x1, y1, 2.2, "kiefer")
        b.box(min(x0, x1 - .045), y0 if y1 - y0 > .1 or y0 < 10 else y0 - .015, 2.2, x1, y1 if y1 - y0 > .1 or y0 > 10 else y1 + .015, 2.25, "eiche")
    # Decke in der Dachschräge mit Bindern
    sl = math.atan2(rise, xm - X0)
    for s in (-1, 1):
        ex = X0 if s < 0 else X1
        pts = lambda dz: [(ex + s * .02, TOP - .10 + dz), (xm, TOP + rise - .10 + dz), (xm, TOP + rise - .06 + dz), (ex + s * .02, TOP - .06 + dz)]
        b.prism(pts(0), [], r[1], r[3], lambda u, v, d: (u, d, v), "kiefer")
    for y in (7.4, 10.9, 14.4, 17.9, 21.4):
        b.box(X0 + (.02 if y < D else T), y - .08, TOP - .55, X1 - T, y + .08, TOP - .30, "eiche")
        b.box(xm - .07, y - .07, TOP - .30, xm + .07, y + .07, TOP + rise - .12, "eiche")
        for s in (-1, 1):
            b.prism([(xm + s * (xm - X0 - T), TOP - .32), (xm + s * (xm - X0 - T), TOP - .10), (xm, TOP + rise - .32), (xm, TOP + rise - .54)], [], y - .07, y + .07, lambda u, v, d: (u, d, v), "eiche")
            b.prism([(xm + s * .05, TOP - .30), (xm + s * .19, TOP - .30), (xm + s * 2.75, TOP + 1.0), (xm + s * 2.60, TOP + 1.05)], [], y - .05, y + .05, lambda u, v, d: (u, d, v), "eiche")
    H.G = dict(r=r, xm=xm, rise=rise, sl=sl)
    # Dachhaut
    R = MeshBuilder()
    over = .45
    c, sn = math.cos(sl), math.sin(sl)
    for s in (-1, 1):
        ex = X0 - .0 if s < 0 else X1 + over
        L = (xm - X0) / c if s < 0 else (X1 + over - xm) / c
        ze = TOP + .08 - (0 if s < 0 else over * math.tan(sl))
        to = lambda u, v, q, ex=ex, s=s, ze=ze: (ex - s * (v * c - q * sn), u, ze + v * sn + q * c)
        if s < 0:                                              # am Schulhaus ohne Überstand, dahinter mit
            R.prism([(Y0 - .35, 0), (D, 0), (D, -over / c), (Y1 + .35, -over / c), (Y1 + .35, L + .02), (Y0 - .35, L + .02)], [], 0, -.10, to, "zink")
        else:
            R.prism(rect(Y0 - .35, 0, Y1 + .35, L + .02), [], 0, -.10, to, "zink")
        n = int((Y1 - Y0 + .7) / .6)
        for i in range(n + 1):                                 # Stehfalze
            y = Y0 - .34 + i * (Y1 - Y0 + .68) / n
            v0 = -over / c if s < 0 and y > D else 0
            R.prism(rect(y - .012, v0 + .02, y + .012, L), [], .035, 0, to, "zink")
    R.tube([(xm, Y0 - .36, TOP + rise + .12), (xm, Y1 + .36, TOP + rise + .12)], .07, "zink", 8)
    H.z(to_mesh(R, "hallendach"))
    # Spielfeldlinien
    L_ = MeshBuilder()
    x0, y0, x1, y1 = X0 + 1.2, Y0 + 1.6, X1 - 1.5, Y1 - 1.6
    ln = lambda a, c_, d, e, m: L_.box(min(a, d), min(c_, e), -.002, max(a, d), max(c_, e), .0035, m)
    for a in ((x0, y0, x1, y0 + .05), (x0, y1 - .05, x1, y1), (x0, y0 + .05, x0 + .05, y1 - .05), (x1 - .05, y0 + .05, x1, y1 - .05)):
        ln(*a, "lack_weiss")
    ym = (y0 + y1) / 2
    ln(x0 + .05, ym - .025, x1 - .05, ym + .025, "lack_weiss")
    ring = lambda cx, cy, q, m, a0=0, a1=360, w=.05: [L_.prism([(cx + k * math.cos(math.radians(a)), cy + k * math.sin(math.radians(a))) for k, a in ((q, s_), (q, s_ + 10), (q - w, s_ + 10), (q - w, s_))], [], -.002, .0045, plan(), m) for s_ in range(a0, a1, 10)]
    cx = (x0 + x1) / 2
    ring(cx, ym, 1.8, "lack_blau")
    ring(cx, y0, 4.2, "lack_rot", 0, 180)
    ring(cx, y1, 4.2, "lack_rot", 180, 360)
    H.z(to_mesh(L_, "linien"))
    # Geräte
    E = walls(H, [X0, Y0 + T, X1 - T - .03, Y1 - T])
    e = E["O"]                                                 # Ostwand: Sprossenwände
    for x in (3.2, 6.5, 9.8, 13.1):
        e.fix(piece("sprossenwand", wall_bars, .002), x, -.0, solid=False)
        ya = Y1 - T - x
        H.kletter.append(["box", X1 - T - .19, ya - 2.7, 0, X1 - T - .03, ya, 2.55, True])
    S = walls(H, [X0, Y0 + T + .03, X1 - T, Y1 - T - .03])
    S["S"].fix(piece("korb", hoop, 0), S_mid(X0, X1, xm, True), 0, 3.05)
    S["N"].fix(piece("korb", hoop, 0), xm - X0, 0, 3.05)
    H.w(piece("tor", goal, 0), xm, Y0 + T + 1.1, 0, math.pi)
    H.w(piece("tor", goal, 0), xm, Y1 - T - 1.1, 0, 0)
    for x in (X1 - 3.6, X1 - 4.8, X1 - 6.0):                   # Klettertaue am Binder
        H.put(piece("klettertau", lambda: climbing_rope(TOP - .55 - .5), 0), x, 17.9, TOP - .55, 0, move=("pendel", 20))
        H.kletter.append(["box", x - .06, 17.84, .5, x + .06, 17.96, TOP - .6, False])
    H.w(piece("kasten", vault_box, .003), X0 + 3.0, 8.2, 0, .1)
    H.w(piece("sprungmatte", lambda: mat_(2.0, 1.25, .08), 0), X0 + 5.2, 8.45, 0, .08)
    H.w(piece("weichboden", lambda: mat_(3.0, 2.0, .30, "matte_rot"), 0), X0 + 2.0, 20.6, 0, HALF)
    for i in range(6):
        H.w(piece("sprungmatte", lambda: mat_(2.0, 1.25, .08), 0), X0 + 1.55, 22.9 + .0, i * .081, .03 * math.sin(i * 2.1))
    H.w(piece("turnbank", lambda: bench(3.6, .32, .24, "kiefer", "kiefer"), .003), X0 + .55, 9.6, 0, -HALF)
    H.w(piece("turnbank", lambda: bench(3.6, .32, .24, "kiefer", "kiefer"), .003), X1 - 4.3, Y0 + 1.0, 0, 0)
    H.w(piece("ballregal", ball_rack, 0), X0 + 7.2 + 5.2, Y1 - T - .06, 0, 0)
    for i in range(12):
        x, z = X0 + 12.4 + .2 + (i % 4) * .36, (.18, .52, .86)[i // 4] + .012
        H.p("football" if i % 3 else "basketball", x, Y1 - T - .06 - .23, z, i * 50, **(dict(only=["inflated"]) if i % 3 else {}), solid=False)
    for x, y in ((X0 + 6.8, 12.2), (X0 + 9.4, 14.8), (X0 + 4.3, 17.0)):
        H.p("basketball", x, y, .005, x * 40, mass=.6)
    H.p("football", X0 + 7.6, 6.4, .005, 0, only=["inflated"], mass=.43)
    # Kletterwand an der Nordwand
    k = MeshBuilder()
    k.box(X0 + .8, Y1 - T - .16, 0, X0 + 5.2, Y1 - T - .03, 4.6, "kletterwand")
    r_ = random.Random(4)
    for i in range(70):
        x, z = X0 + 1.0 + r_.random() * 4.0, .35 + r_.random() * 4.0
        q, m = r_.uniform(.035, .075), r_.choice(FARBEN + ("lack_orange",))
        g = MeshBuilder()
        g.lathe([(q, 0), (q * r_.uniform(.8, 1.0), q * .45), (q * .5, q * .8), (.002, q * .9)], 0, 0, m, 8)
        k.add(g, Matrix.Translation((x, Y1 - T - .16, z)) @ Matrix.Rotation(r_.random() * 6, 4, "Y") @ Matrix.Rotation(HALF, 4, "X"))
    H.w(to_mesh(k, "kletterwand"))
    H.kletter.append(["box", X0 + .8, Y1 - T - .20, 0, X0 + 5.2, Y1 - T - .03, 4.6, False])
    # Anzeigetafel
    a = MeshBuilder()
    a.box(-1.0, -.10, 0, 1.0, 0, .75, "lack_schwarz")
    S["N"].fix(to_mesh(a, "anzeige", .004), 7.5, 0, 4.60)
    a = MeshBuilder()
    H.anzeige = [X0 + 7.5, Y1 - T - .03 - .107, 4.90]
    H.z(h.text_mesh("LOCAUX          VISITEURS", .09, "lack_weiss", .003, "BebasNeue"), X0 + 7.5, Y1 - T - .03 - .105, 5.23)
    for x in (xm - 3.6, xm + 3.6):
        for y in (9.2, 16.2, 21.4 + 1.4):
            H.lamps.append(["caged_hanging_light", x, y, TOP - .02, 2.6, 11.0, 1.0])
            for q in (-.2, .2):                                # Stangen bis unter die Dachschräge
                a.tube([(x + q * .75, y, TOP - .56), (x + q, y, TOP - .06), (x + q, y, TOP - .08 + rise * (1 - abs(x + q - xm) / ((X1 - X0) / 2)))], .008, "zink", 6)
    H.z(to_mesh(a, "lampenstangen"))
    H.p("wall_clock", X1 - T, 14.4, 3.0, -90, mode="wall", scale=1.5)
    return r


def S_mid(X0, X1, xm, south):
    return X1 - .36 - xm if south else xm - X0


# ---- Schule ------------------------------------------------------------------------------------------------------
def classroom(H, r, z, board, bild, seed, desk_="SchoolDesk_01"):
    """Klassenzimmer: Tafel an der Wand 'O' oder 'W', Pulte in Reihen, Lehrertisch, Regale, Anschauungsbilder."""
    W = walls(H, r, z)
    rnd = random.Random(seed)
    o = W[board]
    L, B = r[3] - r[1], r[2] - r[0]                            # Tafelwand entlang y
    m = L / 2
    o.fix(piece("tafelrahmen", lambda: frame_board(3.0, 1.0), .003), m, 0, .95)
    o.p("bild:" + bild, m, -.0, 1.45, 0, w=3.0, h=1.0)
    for s in (-1, 1):
        o.move(piece(f"tafelfluegel_{'l' if s < 0 else 'r'}", (lambda: h.mirror(wing(1.05, 1.0))) if s < 0 else (lambda: wing(1.05, 1.0)), .002), m + s * 1.56, -.05, .95, ("dreh", -s * 165))
    s = 1 if board == "W" else -1                              # Richtung von der Tafel in den Raum
    x0 = r[0] if s > 0 else r[2]
    H.p("metal_office_desk", x0 + s * 1.45, r[1] + 1.75, z, 90 * s, solid=True)
    H.p("GreenChair_01", x0 + s * .62, r[1] + 1.75, z, 90 * s)
    H.p("desk_lamp_arm_01", x0 + s * 1.35, r[1] + 1.05, z + .79, 90 * s, scale=.6)
    H.p("binder_notebook", x0 + s * 1.5, r[1] + 1.8, z + .79, 90 * s + 8, only=["closed"], solid=False)
    H.p("stationery_supplies", x0 + s * 1.4, r[1] + 2.45, z + .79, 30, solid=False)
    H.p("food_apple_01", x0 + s * 1.75, r[1] + 2.3, z + .79, 0, mass=.15, scale=.85)
    n = int((B - 3.7) / 1.32)
    for i in range(n):
        for j in range(4):
            x, y = x0 + s * (3.15 + i * 1.32), r[1] + 1.35 + j * 1.95
            H.p(desk_, x, y, z, 90 * s + rnd.uniform(-2, 2) + 180, solid=True)
            H.p("SchoolChair_01", x + s * .56, y + rnd.uniform(-.05, .05), z, 90 * s + rnd.uniform(-9, 9) + 180, mass=4.0)
            if rnd.random() < .55:
                H.p(rnd.choice(["binder_notebook", "binder_notebook", "clipboard"]), x + s * .02, y, z + .885, 90 * s + rnd.uniform(-20, 20), only=["closed"], solid=False, scale=.9) if rnd.random() < .7 else H.p("stationery_supplies", x, y + .1, z + .885, rnd.uniform(0, 360), solid=False)
    # Rückwand: Regal, Karte, Bilder
    q = W["W" if board == "O" else "O"]
    q.fix(piece("klassenregal", lambda: wall_shelf(3.2, 1.05, .34, "kiefer", 3, .08, False), .002), .5, 0)
    shelf_props(q, 3.2 + .5, 1.05, 3, .34, [BOOKS, BOOKS, ("wicker_basket_02", dict(scale=.5), .36), ("ceramic_vase_02", dict(scale=.7), .2), ("wooden_bowl_01", dict(scale=.8), .3)], rnd, .08, x0=.6)
    q.p("potted_plant_04", .9, -.17, 1.055, 0, solid=False)
    q.p("globus", 1.9, -.17, 1.055, 30)
    ki.set_regal(H, q, 4.35, 3, 2, ((0, 0), (1, 0), (2, 0), (0, 1), (2, 1)), seed)
    q.p("teil:abakus", 4.75, -.20, .612, 6, solid=False)
    q.p("potted_plant_04", 5.35, -.20, .612, 0, solid=False)
    ki.set_buecher(H, q, 6.05, 4, 3, seed)
    for i in range(5):
        q.p(f"bild:kind_{(i * 3 + seed) % 7 + 1}", 4.55 + i * .74, -.0, (1.62, 1.55)[i % 2] + .25, 0, w=.56, h=.40, holz=1)
    H.w(piece("stiftebecher", lambda: ki.farbglaeser(seed), 0), x0 + s * 1.30, r[1] + 2.2, z + .79, .5)
    return W


def school():
    H = Ort_("schule")
    W, D, C1, Z1, A, I = 32.0, 13.0, 3.62, 4.0, .40, .16
    C2, ZE = Z1 + 3.5, 8.0
    XC, RX0, RX1 = 13.2, 9.6, 16.8                             # Mittelrisalit
    out, trim = "ziegel_rot", "stein_hell"
    b, G = MeshBuilder(), GELAENDE - .3
    b.box(-.0, -.0, G, W, D, -.02, "stein_grau")
    WI = lambda u, w=1.35, z=.87, hh=2.35: op(u, w, z, hh)
    XF = [1.55, 3.35, 5.15, 6.95, 8.65, 18.1, 20.5, 23.5, 25.3, 27.1, 28.9, 30.6]
    f = [WI(x) for x in XF] + [WI(x, z=Z1 + .87) for x in XF]
    f += [op(XC, 2.1, .02, 3.05, "frei"), WI(10.75, .95, 1.1, 2.0), WI(15.65, .95, 1.1, 2.0)] + [WI(x, 1.35, Z1 + .87) for x in (10.9, 13.2, 15.5)]
    wall(H, b, (0, 0), (W, 0), -.02, ZE, f, out, "wand_flur", A, trim, top=[(W, ZE), (RX1, ZE), (RX1, ZE + 1.0), (XC, ZE + 4.0), (RX0, ZE + 1.0), (RX0, ZE), (0, ZE)])
    double_door(H, (XC, 0, 0), 0, 2.1, 3.05, "lack_gruen", A, .62)
    gable = lambda: [(D, ZE), (D / 2, ZE + D / 2 * math.tan(PI35)), (0, ZE)]
    wall(H, b, (W, 0), (W, D), -.02, ZE, [WI(2.2), WI(2.2, z=Z1 + .87), op(11.0, 1.7, .02, 2.45, "frei")], out, "wand_flur", A, trim, top=gable())
    double_door(H, (W, 11.0, 0), HALF, 1.7, 2.45, "lack_gruen", A, 0, 2)
    XB = [8.0, 11.0, 18.2, 21.4, 24.6, 27.8, 30.4]
    f = [WI(W - x) for x in XB] + [WI(W - x, z=Z1 + .87) for x in XB + [14.6]] + [op(W - 14.6, 2.0, .02, 2.95, "frei")]
    f += [op(W - x, 1.0, z + 1.9, 1.2, "fest", teil=.5, m="lack_weiss") for x in (1.8, 4.4) for z in (0, Z1)]
    wall(H, b, (W, D), (0, D), -.02, ZE, f, out, "wand_flur", A, trim)
    double_door(H, (14.6, D, 0), math.pi, 2.0, 2.95, "lack_gruen", A, .55)
    wall(H, b, (0, D), (0, 0), -.02, ZE, [WI(D - y, z=z + .87) for y in (2.4, 5.0, 7.5) for z in (0, Z1)], out, "wand_flur", A, trim, top=gable())
    # Innenwände: je Geschoss gleich, andere Farben
    cols = [dict(a="wand_familie", b="wand_kind", l="wand_eltern"), dict(a="wand_gruen", b="wand_bad_gelb", l="wand_bad")]
    FL = "wand_treppe"
    y1, y2, xe = 9.3, 9.46, W - A
    for k, (z, zt) in enumerate(((0, C1 + .02), (Z1, C2 + .02))):
        c = cols[k]
        dr = lambda u, deg=88, w=1.02, hh=2.15: op(u, w, 0, hh, "innen", deg=deg)
        wall(H, b, (A, y1), (9.88, y1), z, zt, [dr(8.75 - A)], c["a"], FL, I)
        wall(H, b, (9.88, y1), (16.48, y1), z, zt, [op(14.55 - 9.88, 3.3, 0, 2.95, "frei")], FL, FL, I)
        wall(H, b, (16.48, y1), (22.08, y1), z, zt, [dr(17.6 - 16.48, -88)], c["l"], FL, I)
        wall(H, b, (22.08, y1), (xe, y1), z, zt, [dr(23.2 - 22.08, -88)], c["b"], FL, I)
        wall(H, b, (9.96, A), (9.96, y1), z, zt, [], FL, c["a"], I)
        wall(H, b, (16.56, A), (16.56, y1), z, zt, [], c["l"], FL, I)
        wall(H, b, (22.16, A), (22.16, y1), z, zt, [], c["b"], c["l"], I)
        wall(H, b, (5.96, y2), (5.96, D - A), z, zt, [op(1.3, .92, 0, 2.05, "innen", deg=88)], FL, "wand_weiss", I)
    R = dict(klasse_a=[A, A, 9.80, y1], halle=[9.96, A, 16.40, y1], lehrer=[16.56, A, 22.0, y1], klasse_b=[22.16, A, xe, y1], flur=[5.96, y2, xe, D - A], wc=[A, y2, 5.80, D - A])
    ys = 4.2                                                   # Antritt der Treppe
    sx0, sx1 = 9.97, 12.61
    fl = dict(klasse_a="parkett_eiche", klasse_b="parkett", lehrer="parkett_schraeg", halle="boden_schach", flur="boden_schach", wc="boden_bad")
    for k, r in R.items():
        plate(b, r, 0, fl[k])
    b.box(12.7, y1 - .01, -.012, 16.2, y2 + .01, 0, "boden_schach")
    fl.update(klasse_a="parkett_schraeg", halle="parkett_eiche", flur="parkett_eiche", lehrer="parkett_eiche")
    for k, r in R.items():
        if k == "halle":
            plate(b, [r[0], r[1], r[2], ys], Z1, fl[k])
            plate(b, [sx1, ys, r[2], r[3]], Z1, fl[k])
        else:
            plate(b, r, Z1, fl[k])
    b.box(12.9, y1 - .01, Z1 - .012, 16.2, y2 + .01, Z1, "parkett_eiche")
    for k, x, w, z in [(0, 8.75, 1.02, z) for z in (0, Z1)] + [(0, 17.6, 1.02, z) for z in (0, Z1)] + [(0, 23.2, 1.02, z) for z in (0, Z1)]:
        b.box(x - w / 2, y1 - .01, z - .012, x + w / 2, y2 + .01, z, "eiche")
    for z in (0, Z1):
        b.box(5.79, y2 + 1.3 - .46, z - .012, 5.97, y2 + 1.3 + .46, z, "marmor")
    for r in ([A, A, 9.96, D - A], [9.96, A, 16.48, ys - .0], [sx1, ys, 16.48, y1 + .1], [9.96, y1, xe, D - A], [16.48, A, xe, y1]):
        b.box(r[0], r[1], C1, r[2], r[3], Z1 - .015, "decke")
    b.box(A, A, C2, xe, D - A, C2 + .25, "decke")
    ausbau(H, b, R["klasse_a"], 0, C1, .80, "k_salbei")
    ausbau(H, b, R["klasse_b"], 0, C1, .80, "k_taube")
    ausbau(H, b, R["klasse_b"], Z1, C2, .80, "k_senf")
    ausbau(H, b, R["lehrer"], 0, C1, .80, "eiche_dunkel", "eiche_dunkel", "eiche_dunkel")
    ausbau(H, b, R["klasse_a"], Z1, C2, .80, "eiche_dunkel", "eiche_dunkel", "eiche_dunkel", beams=[("y", y) for y in (2.3, 4.2, 6.1, 8.0)], beam="eiche_dunkel")
    ausbau(H, b, R["lehrer"], Z1, C2, .80, "k_creme", "eiche", beams=[("y", y) for y in (1.7, 4.3, 5.4, 7.9)], beam="eiche")
    weg = [("W", ys - A - .1, 9), ("N", 0, 2.75)]
    ausbau(H, b, R["halle"], 0, C1, .95, "k_salbei_dunkel", "eiche_dunkel", "eiche_dunkel", crown=0, skip=weg)
    ausbau(H, b, R["halle"], Z1, C2, .95, "k_salbei_dunkel", "eiche_dunkel", "eiche_dunkel", skip=weg, beams=[("y", y) for y in (1.4, 3.4, 5.4, 8.2)], beam="eiche_dunkel")
    H.w(to_mesh(b, "mauern"))
    s, ye, zm = h.stairs(sx0, sx1, ys, 0, Z1, y1, True)
    H.z(to_mesh(s, "treppe"))
    H.stairs.append(dict(x0=sx0, x1=sx1, z0=0, z1=Z1, ye=ye, y0=ys, D1=y1))
    g = MeshBuilder()
    xm = (sx0 + sx1) / 2
    g.add(railing(sx1 - xm - .06, .95, fine=False), Matrix.Translation((xm + .06, ys - .04, Z1)))
    g.add(railing(y1 - ys - .02, .95, fine=False), Matrix.Translation((sx1 + .04, ys, Z1)) @ Matrix.Rotation(HALF, 4, "Z"))
    H.w(to_mesh(g, "galerie"))
    # Fliesensockel in Fluren, Halle und Toiletten
    b = MeshBuilder()
    for z in (0, Z1):
        tiles(b, R["flur"], z, 1.35, "fliesen_gruen", "SW", [("S", 8.18, 9.32, 0), ("S", 12.9, 16.2, 0), ("S", 17.03, 18.17, 0), ("S", 22.63, 23.77, 0), ("W", y2 + .78, y2 + 1.82, 0)])
        b.box(5.965, D - A - .012, z, xe, D - A, z + .87, "fliesen_gruen") if z else None
        tiles(b, R["wc"], z, 1.75, "fliesen", "SNWO", [("O", y2 + .78, y2 + 1.82, 0)])
        for x0, x1 in ((5.97, 8.17), (9.33, 12.89), (16.21, 17.02), (18.18, 22.62), (23.78, xe)):
            b.box(x0, y2 - .0, z + 1.35, x1, y2 + .022, z + 1.40, "eiche")
    b.box(5.965, D - A - .012, 0, 13.6, D - A, .87, "fliesen_gruen")
    b.box(15.6, D - A - .012, 0, xe, D - A, .87, "fliesen_gruen")
    H.z(to_mesh(b, "fliesenspiegel"))
    # Außenschmuck: Sockel, Gurtgesims, Stürze, Ecksteine, Zahnfries
    b = MeshBuilder()
    def band(z0, z1, d, m, gaps=()):
        for (x0, y0, x1, y1_), k in (((-d, -d, W + d, 0), "S"), ((-d, D, W + d, D + d), "N"), ((-d, 0, 0, D), "W"), ((W, 0, W + d, 4.0 if z0 < 7 else D), "O")):
            cuts = sorted((a, c) for t, a, c in gaps if t == k)
            u = x0
            if k in "SN":
                if k == "N" and z0 < 7:
                    x1 = W
                for a, c in cuts:
                    b.box(u, y0, z0, a, y1_, z1, m)
                    u = c
                b.box(u, y0, z0, x1, y1_, z1, m)
            else:
                b.box(x0, y0, z0, x1, y1_, z1, m)
    band(GELAENDE - .1, .62, .05, "sandstein", (("S", XC - 1.35, XC + 1.35), ("N", 13.6, 15.6)))
    band(.62, .70, .075, trim, (("S", XC - 1.35, XC + 1.35), ("N", 13.6, 15.6)))
    band(Z1 - .16, Z1 + .06, .07, trim, (("S", XC - 1.55, XC + 1.55),))
    band(ZE - .34, ZE - .22, .05, trim)
    for x in [i * .32 for i in range(int(W / .32) + 1)]:
        if not RX0 - .1 < x < RX1:
            b.box(x, -.15, ZE - .22, x + .16, .0, ZE - .04, "ziegel_rot")
        b.box(x, D, ZE - .22, x + .16, D + .15, ZE - .04, "ziegel_rot")
    for x0, x1 in ((0, RX0), (RX1, W)):                       # Traufgesims über dem Zahnfries
        b.sweep([(x1, ZE - .04), (x0, ZE - .04)], [(-p, q) for p, q in p_cornice(.18, .30)], front(), trim)
    def gewaende(x, z, w, hh, y, s):
        """Steinernes Gewände mit Verzahnung; die Fenster liegen dadurch sichtbar tief in der Wand."""
        for sx in (-1, 1):
            for i in range(round(hh / .29)):
                l = .17 if i % 2 else .10
                a, c = sorted((x + sx * w / 2, x + sx * (w / 2 + l)))
                e, f = sorted((y - s * .02, y + s * .065))
                b.box(a, e, z + i * hh / round(hh / .29) + .004, c, f, z + (i + 1) * hh / round(hh / .29) - .004, trim)
        e, f = sorted((y - s * .02, y + s * .13))
        b.box(x - w / 2 - .26, e, z - .16, x + w / 2 + .26, f, z - .04, trim)
        for sx in (-1, 1):                                     # Konsolen unter der Sohlbank
            e, f = sorted((y, y + s * .10))
            b.box(x + sx * (w / 2 + .10) - .06, e, z - .32, x + sx * (w / 2 + .10) + .06, f, z - .16, trim)
        if s < 0:
            spur(b, x - w / 2 - .02, x + w / 2 + .02, z - .16, .7)
    for z in (0, Z1):
        for x in XF:
            gewaende(x, z + .85, 1.35, 2.35, 0, -1)
        for x in XB:
            gewaende(x, z + .85, 1.35, 2.35, D, 1)
    for x in (10.9, 13.2, 15.5):
        gewaende(x, Z1 + .85, 1.35, 2.35, 0, -1)
    for x in (10.75, 15.65):
        gewaende(x, 1.08, .95, 2.0, 0, -1)
    for x in (.50, 7.80, 19.3, 22.0, 31.72 - .22):             # Lisenen aus Ziegeln gliedern die Front
        b.box(x - .20, -.11, .70, x + .20, 0, Z1 - .16, "ziegel_rot") if 1 < x < 31 else None
        b.box(x - .20, -.11, Z1 + .06, x + .20, 0, ZE - .34, "ziegel_rot") if 1 < x < 31 else None
    def lintel(x, z, w, y, s):
        """Sturz mit Keilstein; s = -1 vorn, 1 hinten."""
        n = 9
        L = w + .44
        for i in range(n):
            u = x - L / 2 + i * L / n
            m = trim if i in (0, n // 2, n - 1) else "ziegel_dunkel"
            a, c = sorted((y, y + s * (.13 if i == n // 2 else .075)))
            b.box(u + .004, a, z, u + L / n - .004, c, z + (.38 if i == n // 2 else .30), m)
    for x in XF:
        for z in (0, Z1):
            lintel(x, z + 3.20, 1.35, 0, -1)
    for x in (10.9, 13.2, 15.5):
        lintel(x, Z1 + 3.20, 1.35, 0, -1)
    for x in (10.75, 15.65):
        lintel(x, 3.08, .95, 0, -1)
    for x in XB + [14.6]:
        for z in (0, Z1):
            if z or x != 14.6:
                lintel(x, z + 3.20, 1.35, D, 1)
    for x, y, sx, sy in ((0, 0, -1, -1), (W, 0, 1, -1), (0, D, -1, 1)):
        for i in range(22):
            z = .72 + i * .33
            if z + .3 > ZE - .36:
                break
            if Z1 - .5 < z < Z1 + .06:
                continue
            l, l2 = (.46, .28) if i % 2 else (.28, .46)
            b.box(min(x + sx * .03, x - sx * l), min(y + sy * .03, y - sy * .01), z, max(x + sx * .03, x - sx * l), max(y + sy * .03, y - sy * .01), z + .30, trim)
            b.box(min(x + sx * .03, x - sx * .01), min(y - sy * .01, y - sy * l2), z, max(x + sx * .03, x - sx * .01), max(y - sy * .01, y - sy * l2), z + .30, trim)
    for x in (RX0, RX1):                                       # Lisenen des Risalits
        s_ = 1 if x == RX0 else -1
        b.box(min(x, x + s_ * .42), -.075, .70, max(x, x + s_ * .42), 0, Z1 - .16, trim)
        b.box(min(x, x + s_ * .42), -.075, Z1 + .06, max(x, x + s_ * .42), 0, ZE + .88, trim)
    b.box(RX0 - .05, -.12, ZE + .02, RX1 + .05, 0, ZE + .20, trim)
    # Portal
    for s_ in (-1, 1):
        x = XC + s_ * 1.30
        b.box(x - .24, -.74, GELAENDE, x + .24, 0, .34, "granit")                                # Sockel, freie Säule, Wandpfeiler
        b.box(x - .19, -.10, .34, x + .19, 0, 3.12, trim)
        b.lathe([(.20, .34), (.20, .40), (.17, .44), (.185, .48), (.155, .54), (.150, 1.5), (.128, 2.90), (.15, 2.93), (.15, 2.97), (.19, 3.06), (.19, 3.12)], x, -.52, trim, 24)
        b.box(x - .22, -.74, 3.12, x + .22, 0, 3.26, trim)
    b.box(XC - 1.56, -.72, 3.26, XC + 1.56, 0, 3.76, trim)
    b.sweep([(XC + 1.60, 3.76), (XC - 1.60, 3.76)], [(-p, q) for p, q in p_cornice(.20, .26)] + [(-.20, -.70), (0, -.70)], front(-.70), trim)
    b.prism([(XC - 1.62, 3.96), (XC + 1.62, 3.96), (XC, 4.62)], [], -.02, .78, front(), trim)
    for s2 in (-1, 1):                                         # geneigtes Giebelgesims
        b.prism([(XC + s2 * 1.80, 3.95), (XC + s2 * 1.80, 4.04), (XC, 4.76), (XC, 4.62)][::s2], [], -.02, .92, front(), trim)
    import detail as de
    de.wandleuchte(b, XC - 1.95, 2.35, 0, "schmiedeeisen", .6)
    de.wandleuchte(b, XC + 1.95, 2.35, 0, "schmiedeeisen", .6)
    b.box(XC - 1.06, -.0, 3.05, XC + 1.06, .05, 3.27, trim)
    # Giebelkanten in Stein
    for s_ in (-1, 1):
        b.prism([(XC + s_ * 3.72, ZE + .86), (XC + s_ * 3.72, ZE + 1.12), (XC, ZE + 4.22), (XC, ZE + 3.92)], [], -.05, .12, front(), trim)
    H.z(to_mesh(b, "schmuck", .004))
    H.z(to_mesh(clock_face(.78), "uhr"), XC, -.01, ZE + 1.95)
    lettering(H, "ÉCOLE PRIMAIRE", .27, XC, -.722, 3.50, mat="schriftgold")
    lettering(H, "1898", .30, XC, -.03, ZE + .62, mat=trim)
    # Dach mit Quergiebel, Dachreiter und Schornsteinen
    b = MeshBuilder()
    ridge = slope_roof(b, W, D, ZE, PI35, .5, "schiefer_grau", .30)
    t35 = math.tan(PI35)
    a = math.atan2(3.0, 3.6)
    ca, sa = math.cos(a), math.sin(a)
    zr = ZE + 4.0 + .12
    for s_ in (-1, 1):                                         # v = Abstand vom First in der Schräge, u = y
        SL = 3.98 / ca
        to = lambda u, v, q, s_=s_: (XC + s_ * (v * ca + q * sa), u, zr - v * sa + q * ca)
        yb = lambda v: (zr - v * sa - ZE - .06) / t35 + .25
        b.prism([(-.32, 0), (-.32, SL), (yb(SL), SL), (yb(0), 0)], [], 0, -.05, to, "schiefer_grau")
        b.prism([(-.27, .02), (-.27, SL - .05), (yb(SL) - .3, SL - .05), (yb(0) - .3, .02)], [], -.05, -.20, to, "lack_weiss")
    b.tube([(XC, -.34, zr + .03), (XC, (zr - ZE) / t35 + .1, zr + .03)], .09, "schiefer_grau", 8)
    # Dachreiter mit Schulglocke
    tx, ty, tz = XC, D / 2, ridge - .45
    b.box(tx - .62, ty - .62, tz - .6, tx + .62, ty + .62, tz + .75, "zink")
    for sx in (-1, 1):
        for sy in (-1, 1):
            b.box(tx + sx * .50 - .07, ty + sy * .50 - .07, tz + .75, tx + sx * .50 + .07, ty + sy * .50 + .07, tz + 1.95, "lack_weiss")
    b.box(tx - .66, ty - .66, tz + 1.95, tx + .66, ty + .66, tz + 2.08, "lack_weiss")
    apex = (tx, ty, tz + 3.9)
    q = [(tx - .74, ty - .74, tz + 2.08), (tx + .74, ty - .74, tz + 2.08), (tx + .74, ty + .74, tz + 2.08), (tx - .74, ty + .74, tz + 2.08)]
    for i in range(4):
        b.face([q[i], q[(i + 1) % 4], apex], "schiefer_grau")
    b.face(q[::-1], "schiefer_grau")
    b.tube([apex, (tx, ty, tz + 4.7)], .025, "schmiedeeisen", 6)
    b.lathe([(.01, tz + 4.05), (.09, tz + 4.15), (.09, tz + 4.2), (.01, tz + 4.3)], tx, ty, "messing", 12)
    b.lathe([(.27, tz + 1.05), (.25, tz + 1.12), (.17, tz + 1.35), (.14, tz + 1.55), (.03, tz + 1.62)], tx, ty, "messing", 20)
    b.box(tx - .5, ty - .03, tz + 1.62, tx + .5, ty + .03, tz + 1.70, "eiche")
    from strasse import chimney
    chimney(b, 5.0, 8.4, ZE + 2.6, ridge + .7, "ziegel_rot", 2)
    chimney(b, 25.0, 8.4, ZE + 2.6, ridge + .7, "ziegel_rot", 2)
    ey = .5
    zg = ZE - ey * t35 + .03
    for x in (.35, RX0 - .25, RX1 + .25, W - .35):
        pipe(b, x, -ey - .06, -.13, zg, GELAENDE + .05)
    for x in (.35, 12.4, 20.0, W - .35):
        pipe(b, x, D + ey + .06, D + .13, zg, GELAENDE + .05)
    H.z(to_mesh(b, "dach"))
    # Stufen
    b = MeshBuilder()
    b.box(XC - 1.75, -1.7, G, XC + 1.75, 0, -.03, "granit")
    b.box(XC - 2.1, -2.05, G, XC + 2.1, -1.7, -.165, "granit")
    b.box(13.2, D, G, 16.0, D + 1.3, -.03, "granit")
    b.box(12.9, D + 1.3, G, 16.3, D + 1.65, -.165, "granit")
    H.w(to_mesh(b, "stufen", .005))
    # Turnhalle
    b = MeshBuilder()
    rg = gym(H, b, W, 47.0, 4.0, 25.0, 6.2)
    b.box(30.6, 15.6 - 1.2, G, W, 15.6 + 1.2, -.03, "granit")
    b.box(30.2, 15.6 - 1.2, G, 30.6, 15.6 + 1.2, -.165, "granit")
    H.w(to_mesh(b, "turnhalle"))
    lettering(H, "GYMNASE", .42, 39.5, 3.985, 6.85, mat=trim)
    # Räume einrichten --------------------------------------------------------------------------------------------
    classroom(H, R["klasse_a"], 0, "O", "tafel_1", 11)
    classroom(H, R["klasse_b"], 0, "W", "tafel_2", 12)
    classroom(H, R["klasse_b"], Z1, "W", "tafel_1", 13)
    w = walls(H, R["klasse_a"])
    w["N"].p("bild:alphabet", 2.6, 0, 1.9, 0, w=1.9, h=1.32, holz=1)
    w["N"].p("bild:kind_2", 4.7, 0, 2.05, 0, w=.56, h=.40, holz=1)
    w["N"].p("bild:kind_4", 4.7, 0, 1.55, 0, w=.56, h=.40, holz=1)
    w["N"].p("bild:kind_7", 5.5, 0, 2.05, 0, w=.56, h=.40, holz=1)
    w["N"].p("bild:kind_1", 5.5, 0, 1.55, 0, w=.56, h=.40, holz=1)
    w["N"].p("wall_clock", 7.0, 0, 2.6, 0, mode="wall")
    w = walls(H, R["klasse_b"])
    w["N"].p("bild:karte", 5.4, 0, 1.95, 0, w=2.6, h=1.57)
    w["N"].p("bild:einmaleins", 2.6, 0, 1.95, 0, w=1.1, h=1.22)
    w["N"].p("wall_clock", 8.0, 0, 2.6, 0, mode="wall")
    w = walls(H, R["klasse_b"], Z1)
    w["N"].p("bild:einmaleins", 6.6, 0, 1.95, 0, w=1.1, h=1.22)
    w["N"].p("bild:alphabet", 4.0, 0, 1.95, 0, w=1.9, h=1.32)
    w["N"].p("wall_clock", 8.2, 0, 2.6, 0, mode="wall")
    for r, z, zc in ((R["klasse_a"], 0, C1), (R["klasse_b"], 0, C1), (R["klasse_b"], Z1, C2)):
        vorhaenge(H, r, z, zc, "leinen_natur")
        for x in (.28, .74):
            for y in (.28, .74):
                H.lamp("hanging_industrial_lamp", r[0] + (r[2] - r[0]) * x, r[1] + (r[3] - r[1]) * y, zc, .75, 7.0, 1.2)
    # Heizkörper unter den Fenstern
    for z in (0, Z1):
        for x in (3.35, 6.95, 20.5, 25.3, 28.9):
            H.w(piece("heizkoerper_schule", lambda: radiator(1.2, .62), 0), x, A + .02, z, math.pi)
        for x in (18.2, 24.6):
            H.w(piece("heizkoerper_schule", lambda: radiator(1.2, .62), 0), x, D - A - .02, z, 0)
    # Halle
    H.p("painted_wooden_bench", 16.05, 2.6, 0, -90)
    H.p("painted_wooden_bench", 16.05, 4.2, 0, -90)
    H.w(piece("pinnwand", lambda: frame_board(2.4, 1.2, "eiche", False, "kork"), .003), 16.40, 3.4, 1.25, -HALF)
    for i, (n, y, z) in enumerate((("kind_1", 4.3, 2.1), ("kind_5", 3.7, 2.05), ("kind_6", 3.1, 2.12), ("kind_3", 2.5, 2.06), ("kind_7", 4.2, 1.58), ("kind_2", 3.55, 1.55), ("kind_4", 2.75, 1.6))):
        H.p("bild:" + n, 16.375, y, z, -90, w=.50, h=.36)
    H.p("potted_plant_01", 10.5, 1.0, 0, 0)
    H.p("potted_plant_02", 15.9, 1.0, 0, 40)
    H.p("korean_fire_extinguisher_01", 16.2, 8.6, 0, -90)
    H.lamp("modern_ceiling_lamp_01", 13.4, 2.4, C1, 1.4, 7.5)
    H.lamp("modern_ceiling_lamp_01", 14.6, 7.0, C1, 1.3, 7.0)
    H.lamp("modern_ceiling_lamp_01", 13.4, 2.4, C2, 1.4, 7.5)
    H.lamp("modern_ceiling_lamp_01", 14.4, 7.0, C2, 1.2, 7.0)
    # Flur: Hakenleisten mit Bänken, Schränke
    for z, zc in ((0, C1), (Z1, C2)):
        f = walls(H, R["flur"], z)["S"]                        # Ursprung am rechten Ende (x = xe), läuft nach -x
        for x in (24.4, 27.6, 18.4) if z == 0 else (24.4, 27.6, 9.6):
            u = xe - x - 2.9
            f.fix(piece(f"haken_{int(x)}_{int(z)}", lambda: hooks(10, .29, int(x + z)), 0), u, -.022, 0, solid=False)
            f.fix(piece("flurbank", lambda: bench(2.9, .42, .32), .003), u, -.03)
        for x in (8.6, 18.0, 27.0):
            H.lamp("modern_ceiling_lamp_01", x, 11.0, zc, 1.1, 7.0)
    H.p("wall_clock", 20.0, y2, 2.5, 180, mode="wall")
    H.p("vintage_cabinet_01", 10.7, y2 + .36, 0, 180)
    for i in range(3):
        H.p(("hanging_picture_frame_01", "hanging_picture_frame_02", "hanging_picture_frame_03")[i], 26.0 + i * 1.2, y2, 2.35, 180, mode="wall")
    # Toiletten unten und oben
    for z, zc, m in ((0, C1, "lack_taube"), (Z1, C2, "lack_ocker")):
        q = walls(H, R["wc"], z)
        stalls(H, q["W"], 3, .98, 1.45, 2.0, m)
        q["S"].fix(piece("waschrinne", lambda: basin_row(4), .004), .55, -.012)
        taps(q["S"], .55, .82, 4)
        q["S"].fix(piece("wc_spiegel", lambda: mirror_glass(2.2, .7, "edelstahl"), .002), .55 + 1.24, -.014, 1.15)
        H.lamp("modern_ceiling_lamp_01", 2.0, 11.0, zc, 1.0, 5.0)
        H.lamp("modern_ceiling_lamp_01", 4.4, 11.0, zc, 1.0, 5.0)
        H.p("metal_trash_can", 5.4, 12.2, z, 0, only=["trash_can", "handle_left", "handle_right"], scale=.7)
    # Lehrerzimmer
    vorhaenge(H, R["lehrer"], 0, C1, "leinen_natur")
    vorhaenge(H, R["lehrer"], Z1, C2, "leinen_natur")
    vorhaenge(H, R["klasse_a"], Z1, C2, "leinen_senf")
    vorhaenge(H, R["halle"], Z1, C2, "leinen_senf")
    q = walls(H, R["lehrer"])
    for y, n, w_, hh in ((4.55, "gemaelde_1", .62, .46), (5.40, "gemaelde_3", .80, .60), (6.30, "gemaelde_4", .62, .46), (7.7, "karte", 1.5, .91)):
        H.p("bild:" + n, 16.56, y, 1.85, 90, w=w_, h=hh, holz=1)
    H.w(piece("lehrertisch", lambda: mo.table(3.0, 1.2, .76, "eiche", "eiche_dunkel"), .003), 19.3, 4.6, 0, HALF)
    for y in (3.6, 4.6, 5.6):
        H.p("dining_chair_02", 18.35, y, 0, 90, mass=5.0)
        H.p("dining_chair_02", 20.25, y, 0, -90, mass=5.0)
    H.p("tea_set_01", 19.3, 4.3, .762, 20, solid=False)
    H.p("office_notepads", 19.4, 5.4, .762, 80, solid=False)
    H.p("binder_notebook", 19.1, 3.6, .762, 100, only=["closed"], solid=False)
    H.p("classic_laptop", 19.05, 5.75, .762, 90, scale=.9)
    q["O"].fix(piece("lehrerregal", lambda: wall_shelf(3.0, 2.2, .34, "eiche_dunkel", 5, .1), .002), 1.0, 0)
    shelf_props(q["O"], 4.0, 2.2, 5, .34, [BOOKS, BOOKS, BOOKS, ("ceramic_vase_01", dict(scale=.6), .22), ("cardboard_box_01", dict(scale=.42), .34)], random.Random(5), .1, x0=1.08)
    H.p("vintage_cabinet_01", 16.95, 7.75, 0, 90)
    H.p("pachira_aquatica_01", 21.4, .95, .30, 0, only=["_bark_d", "_leaves_d"], scale=.8, solid=False)
    H.p("planter_pot_clay", 21.4, .95, 0, 0, scale=1.1)
    H.p("CoffeeCart_01", 21.2, 2.2, 0, -90, scale=.8)
    H.p("sofa_02", 17.2, 5.3, 0, 90)
    H.p("potted_plant_01", 17.1, 1.0, 0, 0)
    H.w(piece("pinnwand_klein", lambda: frame_board(1.6, 1.0, "eiche", False, "kork"), .003), 16.56, 2.6, 1.3, HALF)
    H.p("bild:einmaleins", 16.585, 2.4, 1.8, 90, w=.55, h=.61)
    H.p("wall_clock", 19.9, y1, 2.5, 0, mode="wall")
    H.lamp("hanging_industrial_lamp", 19.3, 3.6, C1, .85, 7.0, 1.2)
    H.lamp("hanging_industrial_lamp", 19.3, 6.4, C1, .85, 7.0, 1.2)
    H.rugs.append([18.0, 2.7, 20.6, 6.5, "teppich_blau", 0])
    # Bibliothek
    r = R["klasse_a"]
    q = walls(H, r, Z1)
    rnd = random.Random(21)
    for o, x, w_ in ((q["O"], .5, 3.6), (q["O"], 4.4, 3.6), (q["N"], .6, 3.4), (q["N"], 4.2, 3.4)):
        o.fix(piece(f"buecherwand_{w_}", lambda: wall_shelf(w_, 2.3, .34, "eiche_dunkel", 6, .1), .002), x, 0)
        shelf_props(o, x + w_, 2.3, 6, .34, [BOOKS] * 9 + [("ceramic_vase_02", dict(scale=.7), .2)], rnd, .1, x0=x + .06, skip=.06)
    for x in (3.0, 6.0):
        H.w(piece("lesetisch", lambda: mo.table(1.8, 1.0, .74, "eiche", "eiche_dunkel"), .003), x, 3.4, Z1)
        for dx in (-.45, .45):
            H.p("painted_wooden_chair_02", x + dx, 2.62, Z1, 180, mass=4.0)
            H.p("painted_wooden_chair_02", x + dx, 4.18, Z1, 0, mass=4.0)
        H.p("desk_lamp_arm_01", x, 3.75, Z1 + .742, 180, scale=.6)
        H.p("binder_notebook", x + .5, 3.1, Z1 + .742, 12, only=["closed"], solid=False)
    H.p("globus", 6.6, 3.5, Z1 + .742, 0)
    H.p("mid_century_lounge_chair", 1.4, 6.6, Z1, 60)
    H.p("modern_arm_chair_01", 1.4, 8.2, Z1, 120)
    H.p("side_table_01", 2.4, 7.5, Z1, 0, scale=.8)
    H.rugs += [[1.0, 6.0, 3.9, 8.7, "teppich", Z1]]
    H.z(piece("rundteppich_bib", lambda: ki.rundteppich(1.45, ("wolle_ziegel", "wolle_creme", "wolle_ziegel", "wolle_creme", "wolle_senf", "wolle_ziegel")), 0), 6.1, 6.75, Z1 + .001)
    for x, y, m in ((5.2, 6.3, "stoff_taube"), (6.2, 7.5, "stoff_senf"), (6.9, 6.2, "stoff_salbei")):
        H.w(piece("sitzsack_" + m, lambda: ki.sitzsack(m), 0), x, y, Z1 + .01, x)
    H.p("bild:gemaelde_2", A, 6.3, Z1 + 1.9, 90, w=.9, h=.66)
    for x, y in ((3.0, 3.4), (6.0, 3.4), (2.4, 7.4), (7.0, 7.2)):
        H.lamp("hanging_industrial_lamp", x, y, C2, .7, 6.5, 1.2)
    # Naturkunde
    r = R["lehrer"]
    q = walls(H, r, Z1)
    for y in (3.0, 5.6):
        H.w(piece("labortisch", lambda: mo.table(2.6, .9, .86, "lack_schwarz", "eiche"), .003), 19.2, y, Z1)
        for x in (18.3, 19.2, 20.1):
            H.p("wooden_stool_01", x, y + .82, Z1, x * 30, mass=3.0)
    H.p("vintage_microscope", 18.4, 3.0, Z1 + .862, 200, solid=False)
    H.p("vintage_microscope", 19.9, 5.6, Z1 + .862, 170, solid=False)
    H.p("chemistry_set", 19.4, 3.0, Z1 + .862, 0, solid=False)
    H.p("magnifying_glass_01", 18.6, 5.5, Z1 + .862, 40, solid=False)
    q["O"].fix(piece("sammlung", lambda: wall_shelf(3.6, 2.2, .40, "eiche", 5, .1), .002), 2.6, 0)
    items = [("bronze_whale_statue", dict(scale=.55), .44), ("horse_statue_01", dict(scale=.7), .30), ("carved_wooden_elephant", {}, .30), ("vintage_binocular", {}, .3), ("marble_bust_01", dict(scale=.55), .24), ("ceramic_vase_03", dict(scale=.6), .22), BOOKS]
    items = [i for i in items if i[0] != "vintage_binocular"]
    shelf_props(q["O"], 6.2, 2.2, 5, .40, items, random.Random(9), .1, x0=2.7, skip=.05)
    q["W"].fix(piece("tafelrahmen_klein", lambda: frame_board(1.8, .9, "eiche"), .003), 4.2, 0, 1.0)
    H.p("bild:tafel_2", 16.56, A + 4.2, Z1 + 1.45, 90, w=1.8, h=.6)
    H.w(piece("tafelgrund", lambda: _panel(1.8, .9, "tafel"), 0), 16.562, A + 4.2, Z1 + 1.0, HALF)
    H.p("filmstrip_projector_8mm", 17.5, 7.9, Z1 + .80, 180, solid=False)
    H.w(piece("filmtisch", lambda: mo.table(.7, .5, .80, "eiche", "eiche"), .003), 17.5, 7.9, Z1, HALF)
    H.p("vintage_cabinet_01", 16.95, 3.1, Z1, 90)
    H.p("bild:gemaelde_3", 16.56, 7.7, Z1 + 1.8, 90, w=.9, h=.68, holz=1)
    H.p("projector_screen", 17.5, 1.3, Z1, 180, solid=False)
    H.p("pachira_aquatica_01", 21.4, 1.0, Z1 + .30, 0, only=["_bark_d", "_leaves_d"], scale=.9, solid=False)
    H.p("planter_pot_clay", 21.4, 1.0, Z1, 0, scale=1.15)
    H.lamp("hanging_industrial_lamp", 19.2, 3.0, C2, .85, 7.0, 1.2)
    H.lamp("hanging_industrial_lamp", 19.2, 6.4, C2, .85, 7.0, 1.2)
    # Obere Halle
    for y, n in ((5.6, "gemaelde_2"), (7.5, "gemaelde_5")):     # über dem Treppenlauf
        H.p("bild:" + n, 9.96, y, Z1 + 1.85, 90, w=1.35, h=1.0, holz=1)
    H.p("Sofa_01", 15.2, 1.1, Z1, 180)
    H.p("potted_plant_02", 10.6, 1.0, Z1, 0)
    q = walls(H, R["halle"], Z1)
    q["W"].fix(piece("hallenvitrine", lambda: wall_shelf(2.4, 2.2, .34, "eiche_dunkel", 5, .1), .002), 1.2, 0)
    shelf_props(q["W"], 3.6, 2.2, 5, .34, [BOOKS, BOOKS, ("ceramic_vase_03", dict(scale=.6), .22), ("horse_statue_01", dict(scale=.7), .30), ("carved_wooden_elephant", {}, .30)], random.Random(31), .1, x0=1.28)
    H.rugs += [[12.2, 1.5, 16.0, 3.5, "teppich", Z1], [13.2, 4.6, 15.2, 8.7, "teppich", Z1]]
    H.p("coffee_table_round_01", 14.5, 2.5, Z1, 0)
    H.p("modern_arm_chair_01", 12.7, 2.6, Z1, 90)
    H.p("painted_wooden_bench", 16.05, 7.7, Z1, -90)
    for i, n in enumerate(("kind_5", "kind_6", "kind_7")):
        H.p("bild:" + n, 16.40, 7.0 + i * .72, Z1 + 1.75, -90, w=.56, h=.40)
    H.p("marble_bust_01", 13.2, 1.0, Z1, 200, scale=1.3)
    H.p("bild:karte", 16.40, 5.0, Z1 + 1.9, -90, w=2.2, h=1.33)
    H.rooms = {k: v + [0, C1] for k, v in R.items()}
    H.rooms.update({k + "_oben": v + [Z1, C2] for k, v in R.items()})
    for k, x, y, z, r_ in (("klasse_a", 8.0, y1, 0, 0), ("klasse_b", 24.0, y1, 0, 0), ("lehrer", 18.4, y1, 0, 0), ("klasse_a_oben", 8.0, y1, Z1, 0), ("klasse_b_oben", 24.0, y1, Z1, 0), ("lehrer_oben", 18.4, y1, Z1, 0),
                           ("halle", 12.0, A, 0, math.pi), ("flur", 16.2 + .4, y2, 0, math.pi), ("flur_oben", 16.6, y2, Z1, math.pi), ("wc", 5.80, 9.75, 0, -HALF), ("wc_oben", 5.80, 9.75, Z1, -HALF), ("turnhalle", W, 9.6, 0, HALF)):
        light_switch(H, x, y, z + 1.18, r_, k)
    H.w(piece("glocke_wand", bell_board, .002), 12.35, y2 - .0, 2.0, math.pi)
    H.put(piece("schulglocke", bell_cord, 0), 12.35, y2 + .13, 1.86, math.pi, move=("dreh", 25))
    H.rooms["halle_oben"] = [9.96, A, 16.40, ys, Z1, C2]
    H.rooms["turnhalle"] = [W, 4.36, 46.6, 24.6, 0, 8.6]
    H.finish()
    H.size = dict(W=W, D=D, top=ZE)
    return H


PI35 = math.radians(35)


def bell_board():
    """Schulglocke an der Wand, Rückseite y = 0."""
    b = MeshBuilder()
    b.box(-.12, -.02, -.12, .12, 0, .22, "eiche_dunkel")
    b.tube([(0, 0, .16), (0, -.13, .19), (0, -.13, .12)], .012, "messing", 8)
    b.lathe([(.09, -.06), (.082, -.04), (.058, .03), (.045, .09), (.01, .12)], 0, -.13, "messing", 24)
    return b


def bell_cord():
    b = MeshBuilder()
    b.tube([(0, 0, .06), (0, 0, -.52)], .006, "seil", 8)
    b.lathe([(.004, -.60), (.022, -.585), (.022, -.55), (.006, -.52)], 0, 0, "seil", 10)
    b.lathe([(.002, .02), (.018, .035), (.002, .055)], 0, 0, "schmiedeeisen", 10)
    return b


def _panel(w, hh, m):
    b = MeshBuilder()
    b.box(-w / 2, -.012, 0, w / 2, 0, hh, m)
    return b


# ---- Schulhof ------------------------------------------------------------------------------------------------------
def table_tennis():
    b = MeshBuilder()
    b.box(-1.37, -.76, .70, 1.37, .76, .76, "lack_gruen")
    for x0, y0, x1, y1 in ((-1.37, -.76, 1.37, -.74), (-1.37, .74, 1.37, .76), (-1.37, -.74, -1.35, .74), (1.35, -.74, 1.37, .74), (-1.35, -.004, 1.35, .004)):
        b.box(x0, y0, .755, x1, y1, .7625, "lack_weiss")
    for x in (-.85, .85):
        b.box(x - .10, -.45, -.1, x + .10, .45, .70, "stein_grau")
    b.box(-.012, -.86, .76, .012, .86, .76 + .15, "zink")
    return b


def bike_rack(n=6):
    b = MeshBuilder()
    for i in range(n):
        x = i * .7
        b.tube([(x, 0, -.05), (x, 0, .72)] + [(x, .30 - .30 * math.cos(a), .72 + .12 * math.sin(a)) for a in (.6, 1.2, 1.57, 1.95, 2.5)] + [(x, .60, .72), (x, .60, -.05)], .022, "zink", 8)
    return b


def fountain():
    """Trinkbrunnen."""
    b = MeshBuilder()
    b.lathe([(.26, -.1), (.26, .04), (.19, .08), (.15, .16), (.13, .55), (.17, .64), (.30, .74), (.32, .80), (.29, .81), (.20, .76), (.03, .74)], 0, 0, "stein_hell", 28)
    b.tube([(0, .12, .75), (0, .12, .90), (0, .06, .94), (0, .02, .90)], .012, "messing", 8)
    b.lathe([(.02, .9), (.028, .92), (.02, .94)], .05, .12, "messing", 10)
    return b


def yard():
    """Schulhof hinter der Schule: gleiche Koordinaten wie das Schulhaus, Gelände bei -0,30."""
    H = Ort_("schulhof")
    g = GELAENDE
    # Pausendach an der Westmauer
    b = MeshBuilder()
    x0, x1, ys = .3, 5.2, [18.0 + i * 3.6 for i in range(5)]
    for y in ys:
        for x in (x0 + .25, x1 - .3):
            b.lathe([(.13, g - .05), (.13, g + .12), (.075, g + .18), (.06, g + .5), (.055, g + 2.7), (.085, g + 2.78), (.085, g + 2.86)], x, y, "gusseisen", 14)
        b.prism([(x0, g + 2.86), (x1, g + 2.86), (x1, g + 3.0), ((x0 + x1) / 2, g + 4.05), (x0, g + 3.0)], [[(x0 + .7, g + 3.02), ((x0 + x1) / 2, g + 3.85), (x1 - .7, g + 3.02)]], y - .06, y + .06, lambda u, v, d: (u, d, v), "eiche")
        for s, x in ((1, x0 + .25), (-1, x1 - .3)):
            b.tube([(x + s * .5 * (1 - math.cos(a)), y, g + 2.30 + .55 * math.sin(a)) for a in (0, .4, .8, 1.2, 1.57)], .02, "gusseisen", 6)
    for x in (x0 + .02, x1 - .14):
        b.box(x, ys[0] - .3, g + 2.86, x + .12, ys[-1] + .3, g + 3.02, "eiche")
    for s in (-1, 1):
        xm = (x0 + x1) / 2
        e = xm + s * ((x1 - x0) / 2 + .35)
        k = 1.05 / ((x1 - x0) / 2)
        pts = [(xm, g + 4.08), (e, g + 4.08 - k * abs(e - xm)), (e, g + 4.14 - k * abs(e - xm)), (xm, g + 4.14)]
        b.prism(pts, [], ys[0] - .5, ys[-1] + .5, lambda u, v, d: (u, d, v), "schiefer_grau")
        for i in range(6):
            t = (i + .5) / 6
            x = xm + (e - xm) * t
            z = g + 4.08 - k * abs(x - xm)
            b.box(x - .03, ys[0] - .45, z - .07, x + .03, ys[-1] + .45, z - .012, "kiefer")
    H.w(to_mesh(b, "pausendach", .002))
    for y in (19.8, 23.4, 27.0, 30.6):
        H.w(piece("hofbank", lambda: bench(2.4, .44, .36, "kiefer"), .003), .5, y - 1.2, g, HALF)
    # Hofmauer mit Pfeilern: West, Nord, Ost
    b = MeshBuilder()
    def mauer(xa, ya, xb, yb, hh=2.0):
        L = math.dist((xa, ya), (xb, yb))
        n = max(1, round(L / 3.4))
        hor = abs(xb - xa) > abs(yb - ya)
        t = .13
        X0, X1, Y0, Y1 = min(xa, xb), max(xa, xb), min(ya, yb), max(ya, yb)
        b.box(X0 - (0 if hor else t), Y0 - (t if hor else 0), g - .2, X1 + (0 if hor else t), Y1 + (t if hor else 0), g + hh, "ziegel_rot")
        b.box(X0 - (0 if hor else t + .05), Y0 - (t + .05 if hor else 0), g + hh, X1 + (0 if hor else t + .05), Y1 + (t + .05 if hor else 0), g + hh + .09, "stein_hell")
        for i in range(n + 1):
            x, y = xa + (xb - xa) * i / n, ya + (yb - ya) * i / n
            b.box(x - .21, y - .21, g - .2, x + .21, y + .21, g + hh + .16, "ziegel_rot")
            b.box(x - .27, y - .27, g + hh + .16, x + .27, y + .27, g + hh + .27, "stein_hell")
    mauer(0, 13.25, 0, 38.0)
    mauer(0, 38.0, 47.0, 38.0)
    mauer(47.0, 38.0, 47.0, 25.4)
    H.w(to_mesh(b, "hofmauer", .003))
    # Geräte: Tischtennis, Körbe, Fahrradständer, Brunnen, Spielfeld
    for x, y in ((9.6, 32.6), (13.6, 33.4)):
        H.w(piece("tischtennis", table_tennis, .003), x, y, g, .12 if x < 10 else -.05)
    k = MeshBuilder()
    k.tube([(0, 0, -.2), (0, 0, 3.4), (0, -.35, 3.75)], .055, "zink", 12)
    k.add(hoop(.35), Matrix.Translation((0, 0, 3.05)))
    H.w(to_mesh(k, "hofkorb", 0), 45.6 - 7.0, 36.6, g, 0)
    H.w(piece("fahrradstaender", bike_rack, 0), 18.2, 14.0, g, 0)
    H.w(piece("trinkbrunnen", fountain, 0), 10.4, 14.3, g, math.pi)
    # Baumscheiben mit Rundbank
    for x, y in ((14.5, 22.5), (23.5, 28.5)):
        q = MeshBuilder()
        n = 8
        for i in range(n):
            a0, a1 = math.tau * i / n, math.tau * (i + 1) / n
            for r0, r1, z0, z1, m in ((.95, 1.06, -.05, .40, "stein_grau"), (.90, 1.02, .40, .44, "kiefer"), (1.04, 1.18, .40, .44, "kiefer"), (1.20, 1.36, .40, .44, "kiefer")):
                p = [(r_ * math.cos(a), r_ * math.sin(a)) for r_, a in ((r0, a0 + .012), (r1, a0 + .012), (r1, a1 - .012), (r0, a1 - .012))]
                q.prism(p, [], z0, z1, plan(), m)
            a = (a0 + a1) / 2
            q.tube([(1.06 * math.cos(a), 1.06 * math.sin(a), .33), (1.34 * math.cos(a), 1.34 * math.sin(a), .39)], .014, "schmiedeeisen", 6)
        q.lathe([(.94, -.05), (.94, .30), (.001, .33)], 0, 0, "erde", 8, False)
        H.w(piece("rundbank", lambda: q, .003), x, y, g)
    # Bemalung: Himmel und Hölle, Zahlenschlange, Spielfeld
    b = MeshBuilder()
    L_ = lambda x0, y0, x1, y1, m="lack_weiss": b.box(x0, y0, g - .004, x1, y1, g + .004, m)
    def feld(x, y, w, m):
        for r_ in ((x, y, x + w, y + .05), (x, y + w - .05, x + w, y + w), (x, y + .05, x + .05, y + w - .05), (x + w - .05, y + .05, x + w, y + w - .05)):
            L_(*r_, m)
    hx, hy, w = 20.4, 18.0, .46
    cells = [(0, 0), (0, 1), (0, 2), (-.5, 3), (.5, 3), (0, 4), (-.5, 5), (.5, 5), (0, 6)]
    for i, (a, c) in enumerate(cells):
        feld(hx + a * w, hy + c * w, w + .02, FARBEN[i % 4])
        T = h.text_mesh(str(i + 1), .26, "lack_weiss", .002, "BebasNeue")
        T = T.copy()
        T.transform(Matrix.Rotation(-HALF, 4, "X"))
        H.z(T, hx + a * w + w / 2, hy + c * w + w / 2, g + .003)
    x0, y0, x1, y1 = 30.0, 27.0, 45.6, 36.2                    # Bolzplatz
    for r_ in ((x0, y0, x1, y0 + .07), (x0, y1 - .07, x1, y1), (x0, y0 + .07, x0 + .07, y1 - .07), (x1 - .07, y0 + .07, x1, y1 - .07), ((x0 + x1) / 2 - .035, y0 + .07, (x0 + x1) / 2 + .035, y1 - .07)):
        L_(*r_)
    for i in range(36):
        a0, a1 = math.tau * i / 36, math.tau * (i + 1) / 36
        b.prism([(37.8 + r_ * math.cos(a), 31.6 + r_ * math.sin(a)) for r_, a in ((1.6, a0), (1.6, a1), (1.53, a1), (1.53, a0))], [], g - .004, g + .004, plan(), "lack_weiss")
    H.z(to_mesh(b, "bemalung"))
    H.w(piece("tor", goal, 0), 30.0, 31.6, g, HALF)
    H.w(piece("tor", goal, 0), 45.6, 31.6, g, -HALF)
    # Vorgarten: Sockelmauer mit Eisenzaun, Tor
    b = MeshBuilder()
    for xa, xb in ((0, 11.6), (14.8, 47.0)):
        b.box(xa, -5.25, g - .2, xb, -5.0, g + .45, "ziegel_rot")
        b.box(xa - .04, -5.30, g + .45, xb + .04, -4.95, g + .53, "stein_hell")
        n = round((xb - xa) / .13)
        for i in range(1, n):
            x = xa + i * (xb - xa) / n
            b.box(x - .008, -5.133, g + .53, x + .008, -5.117, g + 1.45, "gusseisen")
            b.lathe([(.008, g + 1.45), (.016, g + 1.48), (.001, g + 1.55)], x, -5.125, "gusseisen", 4)
        for z in (.62, 1.32):
            b.box(xa, -5.14, g + z, xb, -5.11, g + z + .035, "gusseisen")
    for x in (11.6, 14.8, 0, 47.0):
        b.box(x - .25, -5.375, g - .2, x + .25, -4.875, g + 1.75, "ziegel_rot")
        b.box(x - .32, -5.445, g + 1.75, x + .32, -4.805, g + 1.87, "stein_hell")
        b.lathe([(.10, g + 1.87), (.17, g + 1.98), (.19, g + 2.1), (.15, g + 2.23), (.02, g + 2.30)], x, -5.125, "stein_hell", 16)
    H.w(to_mesh(b, "vorgarten", 0))
    import hof
    for s in (-1, 1):
        x = 13.2 + s * 1.34
        me = lambda: school_gate(1.32, 1.55)
        H.put(piece(f"gartentor_schule_{'l' if s < 0 else 'r'}", me if s < 0 else lambda: h.mirror(me()), 0), x, -5.125, g + .06, 0, move=("dreh", -s * 95))
    # Fahnenmast
    b = MeshBuilder()
    b.tube([(0, 0, -.2), (0, 0, 6.6)], .045, "lack_weiss", 12)
    b.lathe([(.01, 6.58), (.07, 6.64), (.07, 6.70), (.01, 6.76)], 0, 0, "messing", 12)
    for i, m in enumerate(("stoff_blau", "stoff_weiss", "stoff_rot")):
        def fl(u, v, i=i):
            x = .06 + (i + u) * .5
            return x, .10 * math.sin(x * 3.6) * min(1, x), 5.25 + v * 1.0 - .05 * x * x * .4
        mo.cloth(b, fl, 10, 4, m)
    H.z(to_mesh(b, "fahnenmast"), 7.2, -3.4, g)
    H.finish()
    H.size = dict(W=47, D=38, top=4)
    return H


def school_gate(w, hh):
    """Flügel eines Eisentors, Ursprung an der Bandseite unten."""
    b = MeshBuilder()
    frame_rect(b, 0, 0, w, hh, .035, -.0175, .0175, "gusseisen")
    b.box(.035, -.015, .55, w - .035, .015, .59, "gusseisen")
    n = 9
    for i in range(1, n):
        x = i * w / n
        b.box(x - .008, -.008, .035, x + .008, .008, hh - .035, "gusseisen")
        b.lathe([(.008, hh), (.016, hh + .03), (.001, hh + .10)], x, 0, "gusseisen", 4)
    b.box(w - .10, -.03, .95, w - .03, .03, 1.09, "gusseisen")
    b.tube([(w - .065, -.07, 1.02), (w - .065, .07, 1.02)], .010, "messing", 8)
    b.tube([(w - .065, -.07, 1.02), (w - .17, -.07, 1.02)], .010, "messing", 8)
    return b


# ---- Kindergarten ----------------------------------------------------------------------------------------------------
def cubbies(n, seed):
    """Garderobe: Bank mit Fächern, Haken, Taschen und Symbolschildern."""
    b, p = MeshBuilder(), .30
    w = n * p
    b.box(0, -.34, .26, w, 0, .29, "kiefer")
    b.box(0, -.30, .10, w, 0, .12, "kiefer")
    b.box(0, -.26, 1.22, w, 0, 1.25, "kiefer")
    b.box(0, -.26, 1.46, w, 0, 1.49, "kiefer")
    for i in range(n + 1):
        x = min(i * p, w - .02)
        b.box(x, -.33 if i in (0, n) else -.30, 0, x + .02, 0, .26, "kiefer")
        b.box(x, -.25, 1.25, x + .02, 0, 1.46, "kiefer")
        if i in (0, n):
            b.box(x, -.26, .29, x + .02, 0, 1.22, "kiefer")
    b.box(0, -.012, .29, w, 0, 1.22, "lack_creme")
    b.add(hooks(n, p, seed, .98), Matrix.Translation((0, -.012, 0)))
    r = random.Random(seed)
    for i in range(n):                                         # Symbole an jedem Platz
        x, m = (i + .5) * p, KF[(i + seed) % 4]
        q = r.choice((4, 3, 24, 5, 6))
        a0 = r.random()
        b.prism([(x + .04 * math.cos(a0 + math.tau * k / q), 1.17 + .04 * math.sin(a0 + math.tau * k / q)) for k in range(q)], [], .012, .022, front(), m)
        if r.random() < .6:
            m = r.choice(("stoff_ziegel", "stoff_taube", "stoff_senf", "stoff_salbei"))
            b.box(x - .10, -.20, 1.251, x + .10, -.04, 1.30 + r.random() * .06, m)
    return b


def play_kitchen(H, o, x):
    """Kinderküche mit beweglicher Backofentür, Schrank und Schublade."""
    def body():
        b = MeshBuilder()
        b.add(carcass(.55, .52, .34, "lack_creme", shelves=()))
        b.add(carcass(.55, .52, .34, "lack_creme", shelves=()), Matrix.Translation((.55, 0, 0)))
        b.box(-.01, -.36, .52, 1.11, 0, .545, "eiche")
        b.box(0, -.012, .545, 1.10, 0, 1.0, "lack_creme")
        b.box(0, -.12, .98, 1.10, 0, 1.0, "eiche")
        for cx in (.16, .39):
            b.lathe([(.075, .545), (.075, .551), (.003, .553)], cx, -.19, "lack_schwarz", 20)
        b.box(.66, -.29, .5455, .98, -.08, .549, "edelstahl")
        b.box(.68, -.27, .548, .96, -.10, .550, "lack_grau")
        b.tube([(.82, -.05, .545), (.82, -.05, .66), (.82, -.10, .69), (.82, -.15, .65)], .009, "messing", 8)
        for i in range(4):
            k = MeshBuilder()
            k.lathe([(.016, 0), (.014, .018), (.002, .02)], 0, 0, KF[i], 10)
            b.add(k, Matrix.Translation((.09 + i * .12, -.012, .70)) @ Matrix.Rotation(HALF, 4, "X"))
        return b
    o.fix(piece("kinderkueche", body, .002), x, 0)
    def oven():
        b = front_panel(.50, .40, "k_ziegel", None, False)
        b.box(.08, -.026, .10, .42, -.019, .32, "lack_schwarz")
        return b
    o.move(piece("kinderofen", oven, .003), x + .025, -.34, .06, ("kipp", 85))
    o.move(piece("kinderschrank", lambda: front_panel(.50, .40, "k_senf", "r"), .003), x + 1.075, -.34, .06, ("dreh", 100))
    o.p("brass_pot_01", x + .16, -.19, .556, 0, scale=.5, solid=False)
    o.p("food_apple_01", x + .82, -.2, .552, 0, scale=.8, mass=.12)
    o.p("lemon", x + .74, -.17, .552, 50, scale=.8, mass=.1)


def tipi():
    """Spielzelt aus Stoffbahnen und Stangen, Eingang nach -y."""
    b = MeshBuilder()
    R, H_ = .72, 1.62
    n = 6
    P = [(R * math.cos(math.tau * (i + .5) / n - HALF), R * math.sin(math.tau * (i + .5) / n - HALF)) for i in range(n)]
    for x, y in P:
        b.tube([(x * 1.03, y * 1.03, 0), (-x * .16, -y * .16, H_ * 1.16)], .012, "kiefer", 8)
    mats = ("stoff_senf", "stoff_weiss")
    for i in range(n):
        a, c = P[i], P[(i + 1) % n]
        front_ = i == n - 1
        for s0, s1 in (((0, .20), (.80, 1)) if front_ else ((0, 1),)):
            def f(u, v, a=a, c=c, s0=s0, s1=s1):
                t = s0 + (s1 - s0) * u
                if front_:
                    k = .5 if v > .72 else (v / .72) ** 2 * .3
                    t = s0 + (s1 - s0) * u + (k * (u if s0 == 0 else u - 1)) * 1.0
                q = 1 - v * .93
                sag = -.05 * math.sin(math.pi * t) * math.sin(math.pi * v)
                x, y = a[0] + (c[0] - a[0]) * t, a[1] + (c[1] - a[1]) * t
                return x * (q + sag), y * (q + sag), .01 + v * H_
            mo.cloth(b, f, 8, 10, mats[i % 2])
    return b


def loft_platform():
    """Spielpodest 2,4 x 1,7 m, Höhe 1,14 m: Treppe links, Rutsche rechts, Höhle darunter. Ursprung linke hintere Ecke, Front -y."""
    b, w, d, z = MeshBuilder(), 2.4, 1.7, 1.14
    b.box(0, -d, z - .05, w, 0, z, "kiefer")
    for x in (0, w - .08):
        for y in (-d, -.08):
            b.box(x, y, 0, x + .08, y + .08, z + .85, "eiche")
    for x0, y0, x1, y1 in ((.08, -.06, w - .08, -.02), (.08, -d + .02, w - .08, -d + .06)):
        for q in (.16, .80):
            b.box(x0, y0, z + q, x1, y1, z + q + .05, "eiche")
        n = 18
        for i in range(n):
            x = x0 + (i + .5) * (x1 - x0) / n
            b.tube([(x, (y0 + y1) / 2, z + .20), (x, (y0 + y1) / 2, z + .81)], .011, "kiefer", 10)
    for x in (.02, w - .06):                                   # Seiten offen für Treppe und Rutsche
        for q in (.16, .80):
            b.box(x, -.55 if x < 1 else -.50, z + q, x + .04, -.08, z + q + .05, "eiche")
        for i in range(3):
            y = -.45 + i * .13
            b.tube([(x + .02, y, z + .20), (x + .02, y, z + .81)], .011, "kiefer", 10)
    for i in range(5):                                         # Stufen außen links, 19 cm
        b.box(-1.25 + i * .25, -1.62, 0, -1.0 + i * .25, -.62, (i + 1) * .19, "kiefer")
        b.box(-1.25 + i * .25 - .01, -1.62, (i + 1) * .19 - .025, -1.0 + i * .25, -.62, (i + 1) * .19 + .0, "eiche")
    return b


SLIDE_K = [(round(p[0], 3), round(p[2], 3)) for p in ki.smooth([(2.38, 0, 1.16), (2.62, 0, 1.10), (3.00, 0, .84), (3.45, 0, .46), (3.80, 0, .26), (4.10, 0, .205), (4.35, 0, .20)], 5)]


def slide(profile, w, mat, rim=.16, rimmat=None, base=None):
    """Rutsche entlang x: profile = [(x, z)], Breite w um y = 0, Wangen beidseitig."""
    b, t = MeshBuilder(), .035
    low = [(x, z - t) for x, z in reversed(profile)]
    b.prism(profile + low, [], -w / 2, w / 2, lambda u, v, d: (u, d, v), mat)
    up = [(x, z + rim) for x, z in profile]
    for s in (-1, 1):
        a, c = sorted((s * w / 2, s * (w / 2 + .03)))
        b.prism(up + low, [], a, c, lambda u, v, d: (u, d, v), rimmat or mat)
        b.tube([(x, (a + c) / 2, z) for x, z in up], .026, rimmat or mat, 8)
    if base is not None:                                       # Stützen
        for x, z in profile[2:-1]:
            for s in (-1, 1):
                b.tube([(x, s * (w / 2 - .04), z - t), (x, s * (w / 2 + .06), base)], .024, "zink", 8)
    return b


def bunting(ends, sag=.30, n=None):
    """Wimpelkette zwischen zwei Punkten, durchhängend, Stoffdreiecke in wechselnden Farben."""
    b = MeshBuilder()
    (x0, y0, z0), (x1, y1, z1) = ends
    L = math.dist((x0, y0), (x1, y1))
    n = n or round(L / .26)
    at = lambda t: (x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, z0 + (z1 - z0) * t - sag * 4 * t * (1 - t))
    b.tube([at(i / 32) for i in range(33)], .003, "stoff_weiss", 5)
    for i in range(n):
        p, q = at((i + .12) / n), at((i + .88) / n)
        m = ((p[0] + q[0]) / 2, (p[1] + q[1]) / 2 + .012 * (-1) ** i, (p[2] + q[2]) / 2 - .24)
        mat = ("stoff_ziegel", "stoff_senf", "stoff_taube", "stoff_salbei")[i % 4]
        b.face([p, m, q], mat)
        b.face([(q[0], q[1] - .002, q[2]), (m[0], m[1] - .002, m[2]), (p[0], p[1] - .002, p[2])], mat)
    return b


def upright(d0=0.0):
    """Zeichnung in der Wandebene: u nach rechts, v nach oben, Tiefe nach vorn (-y)."""
    return lambda u, v, d: (u, -d0 - d, v)


def rainbow():
    """Regenbogen aus bemaltem Sperrholz mit zwei Wolken."""
    b = MeshBuilder()
    arc = lambda r, a0, a1, n=18: [(r * math.cos(a0 + (a1 - a0) * i / n), r * math.sin(a0 + (a1 - a0) * i / n)) for i in range(n + 1)]
    for i, m in enumerate(("k_ziegel", "k_ziegel_hell", "k_senf", "k_salbei", "k_taube")):
        r = .52 - i * .07
        b.prism(arc(r, 0, math.pi) + arc(r - .068, math.pi, 0), [], .002, .016, upright(), m)
    for s in (-1, 1):
        for x, y, r in ((0, 0, .11), (-.12, -.02, .08), (.12, -.02, .08), (.03, .07, .08)):
            b.prism(arc(r, 0, math.tau, 20)[:-1], [], .018 + abs(x) * .03, .030 + abs(x) * .03, lambda u, v, d, s=s, x=x, y=y: (s * .38 + x + u, -d, y + v), "lack_weiss")
    return b


def wall_sun():
    b = MeshBuilder()
    c = [(.24 * math.cos(math.tau * i / 32), .24 * math.sin(math.tau * i / 32)) for i in range(32)]
    b.prism(c, [], .002, .022, upright(), "k_senf")
    for i in range(12):
        a = math.tau * i / 12
        r = .46 if i % 2 else .39
        q = [(.27 * math.cos(a - .15), .27 * math.sin(a - .15)), (r * math.cos(a), r * math.sin(a)), (.27 * math.cos(a + .15), .27 * math.sin(a + .15))]
        b.prism(q, [], .002, .014, upright(), "k_ziegel_hell" if i % 2 else "k_senf")
    for s in (-1, 1):
        b.prism([(s * .085 + .022 * math.cos(math.tau * i / 14), .06 + .030 * math.sin(math.tau * i / 14)) for i in range(14)], [], .022, .025, upright(), "schmiedeeisen")
    b.tube([(.12 * math.cos(a), -.024, -.02 + .12 * math.sin(a)) for a in [math.pi + .5 + (math.pi - 1.0) * i / 12 for i in range(13)]], .007, "k_ziegel", 6)
    return b


def wall_fish(m, fin):
    b = MeshBuilder()
    e = [(.21 * math.cos(math.tau * i / 28), .115 * math.sin(math.tau * i / 28)) for i in range(28)]
    b.prism(e, [], .002, .018, upright(), m)
    b.prism([(-.18, 0), (-.33, .12), (-.29, 0), (-.33, -.12)][::-1], [], .002, .014, upright(), fin)
    b.prism([(.02, .10), (-.12, .19), (-.10, .08)], [], .002, .014, upright(), fin)
    b.prism([(-.04, 0), (.0, .05), (.0, -.05)][::-1], [], .018, .024, upright(), fin)
    b.prism([(.13 + .018 * math.cos(math.tau * i / 14), .03 + .018 * math.sin(math.tau * i / 14)) for i in range(14)], [], .018, .021, upright(), "lack_weiss")
    b.prism([(.134 + .009 * math.cos(math.tau * i / 12), .03 + .009 * math.sin(math.tau * i / 12)) for i in range(12)], [], .021, .023, upright(), "schmiedeeisen")
    return b


def _slide_foot():
    b = MeshBuilder()
    for y in (-.26, .22):
        b.box(-.035, y, 0, .035, y + .04, .168, "kiefer")
    b.box(-.035, -.22, .03, .035, .22, .07, "kiefer")
    return b


def kindergarten():
    H = Ort_("kindergarten", "k_taube")
    W, D, A, I, C, ZE = 24.0, 11.0, .36, .12, 2.85, 3.20
    out = "putz_neu_ocker"
    b, G = MeshBuilder(), GELAENDE - .3
    b.box(-.03, -.03, G, W + .03, D + .03, -.02, "stein_grau")
    FE = lambda u, w=1.6, z=.47, hh=1.95, m="k_taube": op(u, w, z, hh, m=m)
    XC = 12.0
    top = [(W, ZE), (14.6, ZE), (14.6, ZE + .25), (XC, ZE + 2.45), (9.4, ZE + .25), (9.4, ZE), (0, ZE)]
    wall(H, b, (0, 0), (W, 0), -.02, ZE, [FE(1.9, m="k_ziegel"), FE(4.7, m="k_senf"), FE(7.5, m="k_salbei"), op(XC, 2.0, .02, 2.55, "frei"),
         FE(16.0, 1.2, 1.05, 1.35, "k_ziegel"), FE(18.0, 1.2, 1.05, 1.35, "k_senf"), FE(21.4, 1.2, 1.35, 1.05, "k_salbei")], out, "wand_sonne", A, "lack_weiss", top=top)
    double_door(H, (XC, 0, 0), 0, 2.0, 2.55, "k_taube", A, .38, 2)
    t35 = math.tan(PI35)
    gb = lambda: [(D, ZE), (D / 2, ZE + D / 2 * t35), (0, ZE)]
    wall(H, b, (W, 0), (W, D), -.02, ZE, [FE(5.4, m="k_ziegel"), FE(8.4, m="k_taube")], out, "wand_fische", A, "lack_weiss", top=gb())
    wall(H, b, (W, D), (0, D), -.02, ZE, [op(W - 19.3, 4.8, .02, 2.35, "schiebe", lauf=1, m="lack_weiss"), op(W - XC, 1.9, .02, 2.45, "frei"), FE(W - 3.0, 1.5, m="k_senf"), FE(W - 6.6, 1.5, m="k_ziegel")], out, "wand_fische", A, "lack_weiss")
    double_door(H, (XC, D, 0), math.pi, 1.9, 2.45, "k_taube", A, .30, 2)
    wall(H, b, (0, D), (0, 0), -.02, ZE, [FE(D - 3.7, 1.6, m="k_salbei"), FE(D - 8.8, 1.2, 1.0, 1.4, "k_taube")], out, "wand_sonne", A, "lack_weiss", top=gb())
    zi, xe, ye = C + .02, W - A, D - A
    dr = lambda u, deg=88, w=.98, hh=2.1: op(u, w, 0, hh, "innen", deg=deg)
    FL = "wand_sonne"
    wall(H, b, (9.2, A), (9.2, 7.06), 0, zi, [dr(5.4 - A)], FL, "wand_sonne", I)
    wall(H, b, (9.2, 7.06), (9.2, ye), 0, zi, [dr(8.6 - 7.06)], FL, "wand_ruhe", I)
    wall(H, b, (14.92, A), (14.92, 3.84), 0, zi, [dr(2.6 - A, -88)], "wand_weiss", FL, I)
    wall(H, b, (14.92, 3.84), (14.92, ye), 0, zi, [dr(6.0 - 3.84, -88)], "wand_fische", FL, I)
    wall(H, b, (A, 7.0), (9.08, 7.0), 0, zi, [], "wand_sonne", "wand_ruhe", I)
    wall(H, b, (14.92, 3.78), (19.26, 3.78), 0, zi, [], "wand_weiss", "wand_fische", I)
    wall(H, b, (19.26, 3.78), (xe, 3.78), 0, zi, [dr(22.6 - 19.26)], "wand_weiss", "wand_fische", I)
    wall(H, b, (19.32, A), (19.32, 3.78), 0, zi, [], "wand_weiss", "wand_weiss", I)
    R = dict(gruppe_sonne=[A, A, 9.08, 7.0], ruheraum=[A, 7.12, 9.08, ye], halle=[9.2, A, 14.8, ye], kueche=[14.92, A, 19.2, 3.78], kinderbad=[19.32, A, xe, 3.78], gruppe_fische=[14.92, 3.90, xe, ye])
    for k, m in dict(gruppe_sonne="parkett_eiche", ruheraum="teppich_blau", halle="boden_terra", kueche="boden_kueche", kinderbad="boden_bad", gruppe_fische="parkett_eiche").items():
        plate(b, R[k], 0, m)
    for x, y in ((9.14, 5.4), (9.14, 8.6), (14.86, 2.6), (14.86, 6.0)):
        b.box(x - .07, y - .49, -.012, x + .07, y + .49, 0, "eiche")
    b.box(22.11, 3.77, -.012, 23.09, 3.91, 0, "eiche")
    b.box(A, A, C, xe, ye, C + .2, "decke")
    ausbau(H, b, R["gruppe_sonne"], 0, C, .92, "k_salbei", beams=[("x", x) for x in (1.0, 2.2, 3.4, 4.6, 5.8, 7.0, 8.2)])
    ausbau(H, b, R["gruppe_fische"], 0, C, .92, "k_taube", beams=[("x", x) for x in (15.8, 17.0, 18.2, 19.4, 20.6, 21.8, 23.0)])
    ausbau(H, b, R["ruheraum"], 0, C, .92, "k_nacht", beams=[("x", x) for x in (1.6, 3.4, 5.2, 7.0)])
    ausbau(H, b, R["halle"], 0, C, 1.0, "k_creme", beams=[("y", y) for y in (1.7, 3.6, 4.8, 6.7, 7.8, 9.7)])
    ausbau(H, b, R["kueche"], 0, C, None)
    ausbau(H, b, R["kinderbad"], 0, C, None, sides="")
    H.w(to_mesh(b, "mauern"))
    # Klinkersockel, Faschen, bunte Punkte
    b = MeshBuilder()
    for x0, y0, x1, y1 in ((-.05, -.05, XC - 1.0, 0), (XC + 1.0, -.05, W + .05, 0), (-.05, D, XC - .95, D + .05), (XC + .95, D, 16.9, D + .05), (21.7, D, W + .05, D + .05), (-.05, 0, 0, D), (W, 0, W + .05, D)):
        b.box(x0, y0, GELAENDE - .1, x1, y1, .36, "ziegel_rot")
        b.box(x0 - .01 if x1 - x0 > .1 else x0 - .012, y0 - .01 if y1 - y0 < .1 else y0, .36, x1 + .01 if x1 - x0 > .1 else x1 + .012, y1 + .01 if y1 - y0 < .1 else y1, .41, "stein_hell")
    r_ = random.Random(3)
    for x, w, z, hh, m in ((1.9, 1.6, .47, 1.95, "k_ziegel"), (4.7, 1.6, .47, 1.95, "k_senf"), (7.5, 1.6, .47, 1.95, "k_salbei"), (16.0, 1.2, 1.05, 1.35, "k_ziegel"), (18.0, 1.2, 1.05, 1.35, "k_senf"), (21.4, 1.2, 1.35, 1.05, "k_salbei")):
        z -= .02
        o_, w2 = .13, w / 2
        b.box(x - w2 - o_ - .05, -.13, z - .075, x + w2 + o_ + .05, .0, z - .005, "stein_hell")
        spur(b, x - w2 - o_, x + w2 + o_, z - .075, min(.5, z + .1))
        b.box(x - w2 - o_ - .03, -.10, z + hh + o_, x + w2 + o_ + .03, .0, z + hh + o_ + .05, "lack_weiss")
        [b.box(*q, "lack_weiss") for q in ((x - w2 - o_, -.06, z, x - w2, 0, z + hh + o_), (x + w2, -.06, z, x + w2 + o_, 0, z + hh + o_), (x - w2, -.06, z + hh, x + w2, 0, z + hh + o_))]
    for i in range(11):                                        # Handabdrücke als bunte Kacheln neben dem Eingang
        x, z = (9.75 + (i % 3) * .30, 1.0 + (i // 3) * .32) if i < 6 else (13.45 + ((i - 6) % 3) * .30, 1.0 + ((i - 6) // 3) * .32)
        b.box(x, -.018, z, x + .24, 0, z + .24, FARBEN[(i * 3 + i // 3) % 4])
        cx, cz = x + .12, z + .10
        b.prism([(cx + .035 * math.cos(k), cz + .035 * math.sin(k)) for k in (j * math.tau / 10 for j in range(10))], [], .018, .024, front(), "lack_weiss")
        for k in range(5):
            a = math.radians(30 + k * 30)
            q = MeshBuilder()
            q.tube([(cx + .03 * math.cos(a), -.021, cz + .03 * math.sin(a)), (cx + .075 * math.cos(a), -.021, cz + .075 * math.sin(a))], .009, "lack_weiss", 6)
            b.add(q)
    H.z(to_mesh(b, "schmuck", .002))
    sb = MeshBuilder()                                         # Namensschild am Balken der Vorhalle
    sb.box(XC - 1.35, -1.63, ZE - .12, XC + 1.35, -1.585, ZE + .38, "k_creme")
    frame_rect(sb, XC - 1.39, ZE - .16, XC + 1.39, ZE + .42, .05, -1.65, -1.585, "k_taube")
    H.z(to_mesh(sb, "namensschild", .003))
    lettering(H, "École maternelle", .27, XC, -1.635, ZE + .06, mat="k_taube", font="Pacifico", depth=.02)
    b = MeshBuilder()                                          # Sonne im Giebel
    sx, sz = XC, ZE + 1.42
    b.prism([(sx + .26 * math.cos(math.tau * i / 28), sz + .26 * math.sin(math.tau * i / 28)) for i in range(28)], [], .0, .05, front(), "k_senf")
    for i in range(12):
        a = math.tau * i / 12
        p = lambda q, e, a=a: (sx + q * math.cos(a) - e * math.sin(a), sz + q * math.sin(a) + e * math.cos(a))
        b.prism([p(.31, -.035), p(.44 if i % 2 else .50, 0), p(.31, .035)], [], .0, .04, front(), "k_ziegel_hell")
    H.z(to_mesh(b, "sonne", .003))
    # Dach mit Quergiebel
    b = MeshBuilder()
    ridge = slope_roof(b, W, D, ZE, PI35, .55, "ziegel_ton", .40, sparren="kiefer")
    a = math.atan2(2.2, 2.6)
    ca, sa = math.cos(a), math.sin(a)
    zr = ZE + 2.45 + .12
    for s_ in (-1, 1):
        SL = 3.05 / ca
        to = lambda u, v, q, s_=s_: (XC + s_ * (v * ca + q * sa), u, zr - v * sa + q * ca)
        yb = lambda v: (zr - v * sa - ZE - .06) / t35 + .25
        b.prism([(-1.75, 0), (-1.75, SL), (yb(SL), SL), (yb(0), 0)], [], 0, -.05, to, "ziegel_ton")
        b.prism([(-1.70, .02), (-1.70, SL - .05), (yb(SL) - .3, SL - .05), (yb(0) - .3, .02)], [], -.05, -.18, to, "kiefer")
    b.tube([(XC, -1.77, zr + .03), (XC, (zr - ZE) / t35 + .1, zr + .03)], .09, "ziegel_ton", 8)
    from strasse import chimney
    chimney(b, 17.2, 7.0, ZE + 1.8, ridge + .6, "ziegel_rot", 1)
    for x in (.3, 8.6, 15.4, W - .3):
        pipe(b, x, -.61, -.12, ZE - .40, GELAENDE + .05)
    for x in (.3, 10.4, W - .3):
        pipe(b, x, D + .61, D + .12, ZE - .40, GELAENDE + .05)
    H.z(to_mesh(b, "dach"))
    b = MeshBuilder()                                          # Vorhalle, Stufe, Rampe, Terrasse
    for x in (9.75, 14.25):
        b.box(x - .12, -1.58, .02, x + .12, -1.34, ZE + .22, "eiche")
        b.box(x - .13, -1.59, GELAENDE - .1, x + .13, -1.33, .04, "stein_grau")
        s_ = 1 if x < XC else -1
        b.prism([(x + s_ * .12, ZE - .72), (x + s_ * .12, ZE - .56), (x + s_ * .66, ZE + .03), (x + s_ * .82, ZE + .03)][::s_], [], 1.41, 1.51, front(), "eiche")   # Kopfbänder
    b.box(9.5, -1.58, ZE + .02, 14.5, -1.34, ZE + .24, "eiche")
    b.box(XC - 1.7, -1.6, G, XC + 1.7, 0, -.03, "stein_hell")
    b.box(XC - 1.7, -1.95, G, XC + .4, -1.6, -.165, "stein_hell")
    b.prism([(-3.6, GELAENDE - .01), (-1.6, -.03), (-1.6, G), (-3.6, G)], [], XC + .5, XC + 1.7, side(), "stein_grau")
    b.box(10.4, D, G, 23.4, D + 3.0, -.05, "bretter_boden")
    b.box(10.4, D + 3.0, G, 23.4, D + 3.35, -.175, "bretter_boden")
    for i in range(6):                                         # Pergola
        x = 16.2 + i * 1.3
        b.box(x - .04, D + .02, 2.72, x + .04, D + 3.1, 2.86, "eiche")
    for x in (16.2, 22.7):
        b.box(x - .06, D + 2.8, -.06, x + .06, D + 2.92, 2.62, "eiche")
    b.box(16.0, D + 2.78, 2.60, 22.9, D + 2.94, 2.72, "eiche")
    b.box(16.0, D + .0, 2.60, 22.9, D + .08, 2.72, "eiche")
    H.w(to_mesh(b, "aussen", .004))
    # Gruppe Sonne: Spielpodest, Bauecke, Puppenhaus, Maltische ----------------------------------------------------
    r = R["gruppe_sonne"]
    w = walls(H, r)
    vorhaenge(H, r, 0, C, "leinen_senf")
    # Podest an der Rückwand (Norden), Treppe links, Rutsche rechts
    px, py = 1.9, 6.97
    H.w(piece("spielpodest", loft_platform, .003), px, py, 0)
    H.w(piece("kinderrutsche", lambda: slide(SLIDE_K, .52, "k_creme", .14, "k_ziegel"), 0), px, py - 1.1, 0)
    H.rutschen.append([[px + x, py - 1.1, z] for x, z in SLIDE_K])
    H.w(piece("rutschenfuss", lambda: _slide_foot(), .004), px + 4.18, py - 1.1, 0)
    H.w(piece("hoehlenkissen", lambda: mat_(1.9, 1.3, .12, "stoff_taube", False), 0), px + 1.2, py - .85, 0)
    H.p("throw_pillows_01", px + .8, py - .5, .125, 20, only=["pillow01"], scale=.8, solid=False)
    H.p("throw_pillows_01", px + 1.5, py - .4, .125, -30, only=["pillow02"], scale=.8, solid=False)
    H.p("teil:teddy_stoff_taube", px + 1.15, py - .55, .135, 12, mass=.3)
    # Baustelle: Straßenteppich mit Autos und Klötzen
    H.z(piece("spielteppich", ki.spielteppich, 0), 5.55, 2.95, .001)
    for x, y, d, m in ((5.80, 3.62, 0, 0), (6.85, 3.35, 182, 1), (7.30, 4.65, 92, 2), (6.10, 4.64, -88, 3)):
        H.p("teil:holzauto_" + KF[m], x, y, .013, d, mass=.25)
    for i, (x, y) in enumerate(((5.20, 3.10), (5.30, 3.45), (8.36, 5.02), (6.55, 2.72), (5.15, 4.60))):
        H.p("klotz", x, y, .003, i * 47)
    # Eisenbahntisch
    H.w(piece("bahntisch", ki.bahntisch, .002), 5.05, 1.45, 0)
    H.extra["bahn"] = [5.05, 1.45, .439, *ki.BAHN]
    # Leseecke
    H.z(piece("rundteppich", ki.rundteppich, 0), 7.75, 1.55, .001)
    for x, y, m in ((7.25, 1.15, 0), (8.15, 1.05, 1), (7.20, 2.05, 2), (8.20, 2.10, 3)):
        H.p("teil:kissen_" + KS[m], x, y, .016, x * 90, mass=.6)
    H.p("teil:teddy_stoff_senf", 7.72, .98, .018, 185, mass=.3)
    ki.set_buecher(H, w["O"], 4.80, 4, 3, 1)                   # y = 7,0 - u: zwischen 1,06 und 2,2
    ki.set_regal(H, w["O"], 3.18, 3, 3, ((0, 0), (1, 0), (2, 0), (0, 1), (2, 1)), 0)
    sx = lambda i, k: ki.fach(i, k)
    fo = lambda n, i, k, **o: w["O"].p(n, 3.18 + sx(i, k)[0] + .18, -.22, sx(i, k)[1] + .002, o.pop("deg", 0), **o)
    fo("teil:ringpyramide", 1, 1, solid=False)
    fo("teil:holzauto_k_senf", 0, 2, deg=78, solid=False)
    fo("wicker_basket_02", 1, 2, scale=.36, solid=False)
    fo("rubber_duck_toy", 2, 2, deg=30, solid=False)
    w["O"].p("teil:teddy_stoff_ziegel", 3.42, -.22, .878, 8, mass=.3)
    w["O"].p("teil:abakus", 3.85, -.20, .878, -6, solid=False)
    w["O"].p("potted_plant_04", 4.20, -.20, .878, 0, solid=False)
    # Fensterwand: Heizkörper, Puppenhaus, Pflanzen auf den Bänken
    H.w(piece("heizkoerper_kita", lambda: radiator(.80, .60), 0), 3.30, A + .055, 0, math.pi)
    w["S"].fix(piece("puppenhaus", ki.puppenhaus, .002), 2.56, -.05, 0)
    for x, n in ((1.45, "potted_plant_04"), (4.30, "ceramic_vase_02"), (8.05, "potted_plant_04")):
        H.p(n, x, .30, .505, x * 50, scale=.8, solid=False)
    # Maltische
    ki.set_regal(H, w["W"], 1.05 - A, 3, 2, ((0, 0), (2, 0), (1, 1)), 2)
    w["W"].p("teil:xylophon", .95, -.21, .612, 4, solid=False)
    w["W"].p("carved_wooden_elephant", 1.45, -.2, .612, 0, solid=False)
    H.p("teil:holzauto_k_ziegel", .60, 1.32, .345, 80, solid=False)
    for x, y, a, m in ((2.55, 1.85, .0, 0), (2.65, 4.05, .10, 1)):
        H.w(piece("maltisch", ki.tisch, .002), x, y, 0, a)
        H.w(piece(f"farbglaeser_{m}", lambda: ki.farbglaeser(m), 0), x + .05, y + .02, .501, a + .4)
        for q, (dx, dy, d) in enumerate(((-.30, -.52, 180), (.30, -.54, 180), (-.28, .54, 0), (.32, .52, 0))):
            H.p("teil:kinderstuhl_" + KF[(q + m * 2) % 4], x + dx, y + dy, 0, d + 12 * math.sin(q * 5 + m), mass=1.8)
            if q != 1:
                H.p(f"bild:kind_{(q * 2 + m * 3) % 7 + 1}", x + dx * .92, y + (dy > 0 and .19 or -.19), .5005, d + 6 * math.sin(q * 3), w=.27, h=.19, flach=1)
                H.z(piece(f"stifte_{q}_{m}", lambda: ki.malblatt(q + m * 4), 0), x + dx * .92, y + (dy > 0 and .19 or -.19), .501, math.radians(d))
    H.put(piece("schaukelpferd_sitz", ki.schaukelpferd, .003), 7.75, 6.05, 0, 1.2, move=("feder", 16))
    # Wände: Waldrelief, Messlatte, Kinderbilder an der Leine
    H.z(piece("waldrelief_a", lambda: ki.waldrelief(2.20, 5), .001), 6.65, 6.978, .962)
    w["O"].fix(piece("messlatte", ki.messlatte, .001), .62, -.0, .962, solid=False)
    H.w(piece("wandsonne", wall_sun, .002), 9.078, 6.55, 2.30, -HALF)
    for i, n in enumerate((6, 4, 1, 5, 7, 2)):
        w["O"].p(f"bild:kind_{n}", 3.35 + (i % 3) * .56, 0, 1.50 + (i // 3) * .46, 0, w=.48, h=.35, holz=1)
    H.p("bild:alphabet", .36, 5.75, 1.62, 90, w=1.3, h=.90, holz=1)
    H.p("wall_clock", 5.6, 7.0, 2.30, 0, mode="wall")
    for x, y, m, R_, dr_ in ((4.05, 3.35, "papier_creme", .21, .42), (4.75, 3.85, "papier_senf", .16, .62), (4.20, 4.30, "papier_salbei", .14, .36), (7.60, 1.45, "papier_ziegel", .15, .50), (8.40, 1.95, "papier_creme", .19, .38), (1.45, 3.05, "papier_creme", .17, .40)):
        ki.set_lampion(H, x, y, C, m, R_, dr_)
    H.lamp("hanging_industrial_lamp", 2.8, 2.6, C, .55, 6.5, .7)
    H.lamp("hanging_industrial_lamp", 6.4, 2.2, C, .55, 6.5, .7)
    H.lamp("hanging_industrial_lamp", 6.4, 4.7, C, .55, 6.5, .7)
    # Ruheraum: sechs Kinderbetten
    for i in range(4):
        H.w(piece(f"kinderbett_{i % 2}", lambda: mo.bed(.72, 1.40, "kiefer", ("stoff_taube", "stoff_senf")[i % 2], "stoff_weiss", .55, 30 + i, 1), .003), 1.2 + i * 1.75, 10.64, 0)
        if i < 3:
            H.p("side_table_01", 1.95 + i * 1.75, 10.35, 0, 0, scale=.5)
    H.w(piece("spielzelt", tipi, 0), 1.35, 8.1, 0, HALF)
    vorhaenge(H, R["ruheraum"], 0, C, "leinen_nacht")
    for i in range(4):
        H.p("teil:teddy_" + KS[i], 1.02 + i * 1.75, 10.12, .585, 8 - i * 9, solid=False)
    H.z(piece("rundteppich_ruhe", lambda: ki.rundteppich(.95, ("wolle_creme", "wolle_taube", "wolle_creme", "wolle_senf", "wolle_taube")), 0), 5.9, 8.35, .001)
    for i, (x, y, m, q, dr_) in enumerate(((2.6, 8.8, "papier_creme", .20, .45), (6.2, 8.6, "papier_senf", .15, .55), (7.9, 9.0, "papier_creme", .17, .40))):
        ki.set_lampion(H, x, y, C, m, q, dr_)
    H.p("Rockingchair_01", 7.0, 7.9, 0, 200, scale=.9)
    ki.set_buecher(H, walls(H, R["ruheraum"])["S"], 4.05, 4, 3, 4)
    H.p("bild:kind_3", 6.2, 7.12, 1.55, 180, w=.62, h=.44, holz=1)
    H.z(piece("waldrelief_b", lambda: ki.waldrelief(2.4, 8), .001), 3.75, 7.142, .962, math.pi)
    H.lamp("hanging_industrial_lamp", 4.6, 9.0, C, .4, 6.5, .7)
    # Halle mit Garderobe
    q = walls(H, R["halle"])
    q["W"].fix(piece("garderobe_a", lambda: cubbies(12, 2), .002), .9, 0)
    q["O"].fix(piece("garderobe_b", lambda: cubbies(11, 7), .002), .3, 0)
    H.z(to_mesh(bunting([(9.24, 3.2, 2.64), (14.76, 3.2, 2.64)]), "wimpel_halle_a"))
    H.z(to_mesh(bunting([(9.24, 7.6, 2.64), (14.76, 7.6, 2.64)]), "wimpel_halle_b"))
    H.w(piece("regenbogen", rainbow, .002), 9.92, 10.638, 1.62, 0)
    H.z(to_mesh(bunting([(14.96, 6.2, 2.64), (23.60, 6.2, 2.64)]), "wimpel_fische"))
    for i, (y, zz) in enumerate(((4.45, 1.75), (6.7, 1.95), (7.25, 1.55), (9.75, 1.8), (10.2, 1.45))):
        H.w(piece(f"wandfisch_{i % 4}", lambda i=i: wall_fish(KF[(i + 1) % 4], KF[(i + 2) % 4]), .002), 23.638, y, zz, -HALF)
    for x, y in ((9.42, 1.6), (9.42, 2.5), (14.58, 8.6), (14.58, 9.6)):
        H.p("rubber_boots", x, y, .125, 90 if x < 12 else -90, scale=.62, solid=False)
    H.z(piece("rundteppich_halle", lambda: ki.rundteppich(1.55, ("wolle_creme", "wolle_ziegel", "wolle_creme", "wolle_senf", "wolle_creme", "wolle_salbei", "wolle_creme", "wolle_taube")), 0), 12.0, 5.7, .001)
    q["O"].fix(piece("hallenbank", lambda: bench(1.5, .32, .30), .003), 5.50, -.03)
    for i, n in enumerate((2, 6, 3)):
        q["O"].p(f"bild:kind_{n}", 5.65 + i * .60, 0, 1.62, 0, w=.50, h=.36, holz=1)
    for i, n in enumerate((5, 1, 7)):
        q["W"].p(f"bild:kind_{n}", 6.05 + i * .58, 0, 1.62, 0, w=.48, h=.35, holz=1)
    H.w(piece("kindertisch_rund", lambda: round_kids_table(), .003), 12.0, 5.7, 0)
    for x, y, m, q, dr_ in ((11.2, 4.2, "papier_creme", .19, .40), (12.9, 7.2, "papier_salbei", .16, .52)):
        ki.set_lampion(H, x, y, C, m, q, dr_)
    for k in range(4):
        a_ = k * HALF + .5
        H.p("teil:kinderstuhl_" + KF[k], 12.0 + .72 * math.cos(a_), 5.7 + .72 * math.sin(a_), 0, math.degrees(a_) - 90, mass=1.8)
    H.p("wooden_bowl_01", 12.0, 5.7, .503, 0, solid=False)
    H.p("bananas", 12.0, 5.7, .55, 30, solid=False)
    H.p("korean_fire_extinguisher_01", 14.6, 1.2, 0, -90)
    H.p("potted_plant_02", 9.6, 10.2, 0, 0)
    for y in (2.6, 5.7, 8.8):
        H.lamp("hanging_industrial_lamp", 12.0, y, C, .95, 6.5, .7)
    # Küche
    k = walls(H, R["kueche"])["O"]
    kitchen_run(H, k_shift(k, .5), "lack_salbei", "eiche", "fliesen")
    kk = k_shift(k, .5)
    kk.p("electric_stove", 1.5, -.30)
    kk.p("brass_pot_01", 1.45, -.28, .865, 0, mass=1.2, scale=.8)
    kk.p("vintage_electric_kettle", .75, -.3, .905, 40, mass=1.0)
    mo.set_fridge(H, 17.9, 3.77, 0, 0, "emaille_mint")
    H.w(piece("kuechentisch", lambda: mo.table(1.2, .7, .75, "eiche", "lack_weiss"), .003), 16.4, 1.5, 0, HALF)
    H.p("wooden_cutting_board", 16.4, 1.4, .752, 80, solid=False)
    H.p("food_apple_01", 16.45, 1.6, .775, 0, mass=.15, scale=.85)
    H.p("food_pears_asian_01", 16.3, 1.75, .752, 0, solid=False)
    H.lamp("hanging_industrial_lamp", 17.0, 2.0, C, .75, 5.5, .7)
    vorhaenge(H, R["kueche"], 0, C, "leinen_senf")
    kw = walls(H, R["kueche"])
    kw["W"].fix(piece("geschirrregal", lambda: wall_shelf(1.40, 1.90, .32, "kiefer", 5, .08), .002), .15, -.022)
    shelf_props(kw["W"], 1.55, 1.90, 5, .32, [("wooden_bowl_01", dict(scale=.8), .30), ("wooden_bowl_02", dict(scale=.8), .30), ("brass_pot_01", dict(scale=.75), .30), ("pot_enamel_01", dict(scale=.7), .30), ("ceramic_vase_02", dict(scale=.7), .20), ("wicker_basket_02", dict(scale=.42), .34), ("tea_set_01", dict(scale=.55), .34)], random.Random(8), .08, x0=.25, skip=.04)
    kw["N"].p("wall_clock", .60, 0, 2.15, 0, mode="wall")
    kw["N"].p("bild:kind_5", 1.55, 0, 1.70, 0, w=.62, h=.44, holz=1)
    kw["N"].fix(piece("schuerzenleiste", lambda: ki.handtuchleiste(4, .22, False), 0), 1.10, -.0, 1.12, solid=False)
    for x, y, a_ in ((15.75, 1.25, 80), (15.80, 1.80, 95)):
        H.p("wooden_stool_01", x, y, 0, a_, mass=3.0, scale=.9)
    # Kinderbad
    q = walls(H, R["kinderbad"])
    small = lambda: scaled(toilet(), .72)
    b = MeshBuilder()
    for i in range(3):
        x = 19.33 + .0
        b.box(x, .62 + i * .85 + .0, .10, x + 1.0, .65 + i * .85, 1.25, KF[i])
        b.box(x + .97, .60 + i * .85, 0, x + 1.03, .67 + i * .85, 1.32, "edelstahl")
    H.w(to_mesh(b, "wctrennwand", .002))
    for i in range(2):
        H.w(piece("kindertoilette", small, 0), 19.34, 1.06 + i * .85, 0, HALF)
    q["O"].fix(piece("kinderwaschrinne", lambda: basin_row(4, .58), .004), .75, 0)
    taps(q["O"], .75, .58, 4)
    q["O"].fix(piece("badspiegel", lambda: mirror_glass(2.3, .6, "k_taube"), .002), .75 + 1.24, -.002, .92)
    b = MeshBuilder()
    tiles(b, R["kinderbad"], 0, 1.45, "fliesen_bad", "SWO", [("S", 20.8, 22.0, 1.33)])
    tiles(b, R["kinderbad"], 0, 1.45, "fliesen_bad", "N", [("N", 22.0, 23.2, 0)])
    H.z(to_mesh(b, "badfliesen"))
    for i in range(2):                                         # niedrige Türen vor den Kindertoiletten
        H.put(piece(f"kabinentuer_kita_{i}", lambda: ki.kabinentuer(KF[(i + 1) % 4]), .003), 20.335, .672 + i * .85, 0, HALF, move=("dreh", -75))
    q["N"].fix(piece("handtuchleiste", ki.handtuchleiste, 0), .55, -.012, .92, solid=False)
    H.p("potted_plant_02", 23.30, 3.40, 0, 0, scale=.7)
    for x, y, a in ((22.75, 1.35, 1.65), (22.80, 2.35, 1.50)):
        H.w(piece("tritthocker", ki.tritthocker, .003), x, y, 0, a)
    H.z(piece("badematte", ki.badematte, 0), 22.1, 1.85, .001, HALF)
    H.z(piece("badematte_b", lambda: ki.badematte("wolle_senf"), 0), 20.75, 1.55, .001, HALF)
    q["S"].fix(piece("wandfisch_1", lambda: wall_fish(KF[2], KF[3]), .002), .80, -.0, 1.95, solid=False)
    q["N"].p("bild:kind_2", 1.35, 0, 1.95, 0, w=.62, h=.44, holz=1)
    H.p("rubber_duck_toy", 23.45, 1.0, .585, 200, solid=False)
    H.lamp("hanging_industrial_lamp", 21.4, 2.0, C, .75, 5.5, .7)
    # Gruppe Fische: Kinderküche, Lesecke, Staffelei
    q = walls(H, R["gruppe_fische"])
    play_kitchen(H, q["S"], 5.0)
    vorhaenge(H, R["gruppe_fische"], 0, C, "leinen_taube")
    for x, y, a, m in ((18.0, 5.9, 0, 0), (17.5, 8.4, .1, 1)):
        H.w(piece("maltisch", ki.tisch, .002), x, y, 0, a)
        for q, (dx, dy, d) in enumerate(((-.30, -.52, 180), (.30, -.54, 180), (-.28, .54, 0), (.32, .52, 0))):
            H.p("teil:kinderstuhl_" + KF[(q + m * 2 + 1) % 4], x + dx, y + dy, 0, d + 11 * math.sin(q * 4 + m), mass=1.8)
    H.w(piece("farbglaeser_1", lambda: ki.farbglaeser(1), 0), 17.55, 8.42, .501, .3)
    for q, (x, y, d) in enumerate(((17.2, 8.2, 185), (17.8, 8.6, 4))):
        H.p(f"bild:kind_{q * 3 + 2}", x, y, .5005, d, w=.27, h=.19, flach=1)
        H.z(piece(f"stifte_{q}_1", lambda: ki.malblatt(q + 4), 0), x, y, .501, math.radians(d))
    for x, y, m, R_, dr_ in ((19.2, 7.4, "papier_creme", .21, .44), (20.0, 8.0, "papier_taube", .16, .60), (22.6, 8.6, "papier_creme", .18, .40), (16.4, 6.6, "papier_senf", .15, .48)):
        ki.set_lampion(H, x, y, C, m, R_, dr_)
    # Südwand: Aquarium, Spielregal, Bilderbücher, Fischschwarm
    q = walls(H, R["gruppe_fische"])
    q["S"].fix(piece("aquarium", ki.aquarium, 0), 2.35, -.024)
    H.extra["aquarium"] = [*q["S"].at(2.35, -.024, 0), *ki.TANK, ki.SCHRANK]
    ki.set_buecher(H, q["S"], 7.05, 4, 3, 6)
    ki.set_regal(H, q["W"], 3.35, 3, 3, ((0, 0), (1, 0), (2, 0), (1, 1)), 1)
    for n_, i_, k_ in (("ringpyramide", 0, 1), ("holzauto_k_taube", 2, 1), ("holzauto_k_salbei", 0, 2)):
        f_ = ki.fach(i_, k_)
        q["W"].p("teil:" + n_, 3.35 + f_[0] + .18, -.21, f_[1] + .002, 74, solid=False)
    q["W"].p("teil:xylophon", 4.05, -.22, .878, 5, solid=False)
    q["W"].p("teil:teddy_stoff_salbei", 3.60, -.22, .878, -6, mass=.3)
    for i, (x, z, m) in enumerate(((2.05, 1.95, 0), (2.70, 2.25, 1), (3.35, 1.80, 2), (3.95, 2.15, 3), (4.55, 1.85, 0))):
        q["S"].fix(piece(f"wandfisch_{(m + 0) % 4}", lambda: wall_fish(KF[(m + 1) % 4], KF[(m + 2) % 4]), .002), x, -.002, z, solid=False)
    for i in range(3):
        q["S"].p(f"bild:kind_{i * 2 + 1}", 7.22 + i * .56, 0, 1.62, 0, w=.48, h=.35, holz=1)
    ki.set_kaufladen(H, 20.55, 6.05, math.pi)
    H.p("tea_set_01", 18.0, 5.9, .503, 0, scale=.8, solid=False)
    H.z(piece("rundteppich_fische", lambda: ki.rundteppich(1.35, ("wolle_creme", "wolle_taube", "wolle_creme", "wolle_salbei", "wolle_creme", "wolle_taube")), 0), 21.95, 8.15, .001)
    for x, y, m in ((21.2, 8.9, "stoff_ziegel"), (22.4, 9.0, "stoff_senf"), (22.5, 7.5, "stoff_salbei")):
        H.w(piece("sitzsack_" + m, lambda: ki.sitzsack(m), 0), x, y, .012, x)
    q = walls(H, R["gruppe_fische"])
    q["O"].fix(piece("buecherregal_kind", lambda: wall_shelf(1.4, .95, .30, "kiefer", 3, .08, False), .002), 2.1 + .3, 0)
    shelf_props(q["O"], 3.8, .95, 3, .30, [BOOKS, BOOKS, ("wooden_bowl_01", dict(scale=.7), .3)], random.Random(31), .08, x0=2.46)
    H.w(piece("kinderstaffelei", lambda: scaled(mo.easel(), .72), .003), 15.7, 9.7, 0, 2.4)
    H.p("bild:kind_5", 14.92, 8.6, 1.6, 90, w=.62, h=.44, holz=1)
    H.p("bild:kind_7", 14.92, 7.6, 1.6, 90, w=.62, h=.44, holz=1)
    H.p("globus", 23.40, 6.95, .955, 0)
    H.lamp("hanging_industrial_lamp", 17.6, 7.0, C, .55, 7.0, .7)
    H.lamp("hanging_industrial_lamp", 21.2, 7.2, C, .55, 7.0, .7)
    for k_, x, y, r_ in (("gruppe_sonne", 9.08, 4.6, -HALF), ("ruheraum", 9.08, 7.8, -HALF), ("halle", 10.6, A, math.pi), ("kueche", 14.92, 3.35, HALF), ("kinderbad", 21.8, 3.78, 0), ("gruppe_fische", 14.92, 5.25, HALF)):
        light_switch(H, x, y, 1.12, r_, k_)
    # Garten: Sandkasten mit Sonnensegel, Matschtisch, Hochbeet
    g = GELAENDE
    b = MeshBuilder()
    x0, y0, x1, y1 = 2.2, 14.6, 6.2, 18.2
    for r_ in ((x0 - .16, y0 - .16, x1 + .16, y0), (x0 - .16, y1, x1 + .16, y1 + .16), (x0 - .16, y0, x0, y1), (x1, y0, x1 + .16, y1)):
        b.box(r_[0], r_[1], g - .2, r_[2], r_[3], g + .24, "kiefer")
    b.box(x0, y0, g - .2, x1, y1, g + .13, "sand_fein")
    H.w(to_mesh(b, "sandkasten", .006))
    b = MeshBuilder()
    P = [(x0 - .7, y0 - .7, 2.5), (x1 + .7, y0 - .7, 2.0), (x1 + .7, y1 + .7, 2.5), (x0 - .7, y1 + .7, 2.0)]
    for x, y, z in P:
        b.tube([(x, y, g - .1), (x, y, g + z + .1)], .045, "zink", 10)
    def sail(u, v):
        x = P[0][0] + (P[1][0] - P[0][0]) * u
        y = P[0][1] + (P[3][1] - P[0][1]) * v
        inx, iny = .35 * math.sin(math.pi * v) * (1 - 2 * u), .35 * math.sin(math.pi * u) * (1 - 2 * v)
        z = 2.5 * (1 - u) * (1 - v) + 2.0 * u * (1 - v) + 2.5 * u * v + 2.0 * (1 - u) * v
        return x + inx, y + iny, g + z
    mo.cloth(b, sail, 14, 14, "stoff_gelb")
    H.w(to_mesh(b, "sonnensegel"))
    H.finish()
    H.rooms = {k_: v + [0, C] for k_, v in R.items()}
    H.size = dict(W=W, D=D, top=ZE)
    return H


def k_shift(o, dx):
    import copy
    c = copy.copy(o)
    c.M = o.M @ Matrix.Translation((dx, 0, 0))
    return c


def scaled(b, k):
    b.v = [(p[0] * k, p[1] * k, p[2] * k) for p in b.v]
    return b


def round_kids_table():
    b = MeshBuilder()
    b.lathe([(.50, .474), (.525, .474), (.525, .497), (.50, .497)], 0, 0, "kiefer", 48, True)
    b.lathe([(.519, .497), (.519, .500), (.002, .500)], 0, 0, "k_creme", 48, False)
    for k in range(4):
        a = k * HALF + .4
        b.tube([(.40 * math.cos(a), .40 * math.sin(a), 0), (.34 * math.cos(a), .34 * math.sin(a), .47)], .024, "kiefer", 10)
    return b


# ---- Spielplatz --------------------------------------------------------------------------------------------------------
def swing_frame(L, hh, bays=1):
    """Schaukelgestell aus Rundholz mit Stahlverbindern, Mitte im Ursprung, Balken entlang x."""
    b = MeshBuilder()
    for i in range(bays + 1):
        x = -L / 2 + i * L / bays
        for s in (-1, 1):
            b.tube([(x, s * 1.15, -.3), (x, s * .05, hh)], .065, "rundholz", 14)
            b.lathe([(.10, -.02), (.10, .05), (.07, .06)], x, s * 1.02, "zink", 14)
        b.tube([(x, -.52, hh * .54), (x, .52, hh * .54)], .045, "rundholz", 10)
    b.tube([(-L / 2 - .22, 0, hh + .06), (L / 2 + .22, 0, hh + .06)], .075, "rundholz", 16)
    return b


def chain(b, x0, y0, z0, x1, y1, z1, r=.0075):
    b.tube([(x0, y0, z0), (x1, y1, z1)], r, "zink", 6)
    n = int(abs(z0 - z1) / .06)
    for i in range(n):
        t = (i + .5) / n
        x, y, z = x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, z0 + (z1 - z0) * t
        e = (.014, .004) if i % 2 else (.004, .014)
        b.box(x - e[0], y - e[1], z - .022, x + e[0], y + e[1], z + .022, "zink")


def swing_seat(l, baby=False):
    b = MeshBuilder()
    for s in (-1, 1):
        chain(b, s * .23, 0, -.02, s * .225, 0, -l + .02)
        b.lathe([(.022, -.03), (.022, .01)], s * .23, 0, "zink", 10)
    if baby:
        for q in ((-.23, -.17, .23, -.13), (-.23, .13, .23, .17), (-.23, -.13, -.19, .13), (.19, -.13, .23, .13)):
            b.box(q[0], q[1], -l + .20, q[2], q[3], -l + .26, "gummi")
        b.box(-.20, -.14, -l - .02, .20, .14, -l + .015, "gummi")
        for x in (-.21, .21):
            for y in (-.15, .15):
                b.box(x - .012, y - .012, -l, x + .012, y + .012, -l + .22, "gummi")
        b.box(-.018, -.16, -l, .018, -.135, -l + .2, "gummi")
    else:
        pr = [(-.24, .012), (-.12, -.006), (0, -.012), (.12, -.006), (.24, .012), (.24, -.022), (.12, -.040), (0, -.046), (-.12, -.040), (-.24, -.022)]
        b.prism(pr, [], -.085, .085, lambda u, v, d: (u, d, -l + v), "gummi")
    return b


def nest_seat(l):
    b, R = MeshBuilder(), .56
    ring = [(R * math.cos(math.tau * i / 36), R * math.sin(math.tau * i / 36), -l) for i in range(37)]
    b.tube(ring, .042, "stoff_blau", 10)
    for k in range(-4, 5):
        q = k * R / 4.7
        c = math.sqrt(R * R - q * q)
        sag = lambda u: -l - .10 * (1 - (u * u + q * q) / (R * R))
        for ax in (0, 1):
            pts = [(-c + 2 * c * i / 10) for i in range(11)]
            b.tube([(u, q, sag(u)) if ax == 0 else (q, u, sag(u) + .012) for u in pts], .011, "stoff_blau", 6)
    for sx in (-1, 1):
        for sy in (-1, 1):
            b.tube([(sx * .62, 0, -.02), (sx * R * .72, sy * R * .70, -l + .03)], .011, "stoff_blau", 8)
        b.lathe([(.024, -.03), (.024, .01)], sx * .62, 0, "zink", 10)
    return b


def seesaw_beam():
    """Wippbalken entlang y, Drehachse im Ursprung."""
    b = MeshBuilder()
    b.box(-.065, -1.75, -.02, .065, 1.75, .10, "lack_rot")
    for s in (-1, 1):
        y = s * 1.50
        b.box(-.15, y - .17, .10, .15, y + .17, .135, "gummi")
        yy = s * 1.17
        b.tube([(0, yy, .10), (0, yy, .34)], .018, "zink", 8)
        b.tube([(-.17, yy, .34), (.17, yy, .34)], .017, "zink", 8)
        for q in (-1, 1):
            b.tube([(q * .17, yy, .34), (q * .20, yy, .34)], .022, "gummi", 8)
        w = MeshBuilder()
        w.lathe([(.05, -.05), (.12, -.05), (.12, .05), (.05, .05)], 0, 0, "gummi", 18)
        b.add(w, Matrix.Translation((0, s * 1.62, -.10)) @ Matrix.Rotation(HALF, 4, "Y"))
    return b


def carousel():
    """Drehscheibe mit Haltebügeln und Bänken."""
    b, R = MeshBuilder(), 1.15
    b.lathe([(R - .02, .10), (R, .12), (R, .16), (R - .02, .175)], 0, 0, "riffelblech", 48, False)
    b.lathe([(R + .001, .12), (R + .02, .125), (R + .02, .155), (R + .001, .16)], 0, 0, "lack_gelb", 48)
    b.lathe([(.06, .17), (.06, .92), (.0005, .95)], 0, 0, "lack_rot", 20)
    w = [(.0005, .72), (.34, .72), (.36, .735), (.34, .75), (.0005, .75)]
    b.lathe(w, 0, 0, "lack_gelb", 36)
    for k in range(4):
        a = k * HALF
        c, s = math.cos(a), math.sin(a)
        p = lambda r, t, z: (r * c - t * s, r * s + t * c, z)
        b.tube([p(1.06, -.42, .17), p(1.06, -.42, .70), p(1.03, -.36, .80), p(1.03, .36, .80), p(1.06, .42, .70), p(1.06, .42, .17)], .02, "lack_rot", 10)
        q = [p(.62, -.34, 0)[:2], p(.94, -.42, 0)[:2], p(.94, .42, 0)[:2], p(.62, .34, 0)[:2]]
        b.prism(q, [], .46, .49, plan(), FARBEN[k])
        for t in (-.26, .26):
            b.tube([p(.80, t, .17), p(.80, t, .46)], .02, "zink", 8)
    return b


def spring_rider(kind):
    """Federtier: Feder am Boden (Ursprung), Tier darüber, Kopf nach -y."""
    b = MeshBuilder()
    b.tube([(.085 * math.cos(t), .085 * math.sin(t), .02 + .36 * t / (math.tau * 6)) for t in (i * math.tau / 14 for i in range(85))], .013, "lack_schwarz", 8)
    b.lathe([(.12, 0), (.12, .02)], 0, 0, "zink", 20)
    b.lathe([(.12, .38), (.12, .40)], 0, 0, "zink", 20)
    if kind == "ente":
        pts = [(-.46, .72), (-.60, .70), (-.62, .76), (-.48, .80), (-.44, .94), (-.30, 1.0), (-.18, .92), (-.16, .78), (-.12, .66), (.12, .62), (.40, .72), (.56, .86), (.54, .62), (.40, .44), (.14, .38), (-.18, .38), (-.36, .48), (-.36, .62)]
        m, eye = "lack_gelb", (-.36, .88)
    else:
        pts = [(-.62, .50), (-.44, .74), (-.18, .86), (.14, .84), (.38, .68), (.52, .60), (.72, .80), (.68, .58), (.74, .38), (.50, .52), (.34, .42), (.0, .37), (-.36, .40)]
        m, eye = "lack_blau", (-.40, .60)
    for s in (-1, 1):
        a, c = sorted((s * .13, s * .16))
        b.prism(pts, [], a, c, side(), m)
        e = [(eye[0] + .035 * math.cos(math.tau * i / 14), eye[1] + .035 * math.sin(math.tau * i / 14)) for i in range(14)]
        a, c = sorted((s * .158, s * .166))
        b.prism(e, [], a, c, side(), "lack_schwarz")
    b.box(-.13, -.14, .585, .13, .22, .62, "gummi")
    b.box(-.13, -.10, .40, .13, .14, .585, m)
    b.tube([(-.27, -.22, .84), (.27, -.22, .84)], .016, "zink", 10)
    b.tube([(-.24, -.04, .36), (.24, -.04, .36)], .018, "zink", 10)
    for s in (-1, 1):
        b.tube([(s * .19, -.22, .84), (s * .29, -.22, .84)], .023, "gummi", 10)
    return b


def dome(R=2.0):
    """Kletterkuppel aus Stahlrohr (Ringe und Dreiecke). Liefert Bauteil und Knoten."""
    b = MeshBuilder()
    lay = [(R, 0.0, 10), (R * .93, R * .40, 10), (R * .70, R * .74, 10), (R * .34, R * .95, 5)]
    rings = []
    for j, (r, z, n) in enumerate(lay):
        off = .5 * (j % 2)
        rings.append([(r * math.cos(math.tau * (i + off) / n), r * math.sin(math.tau * (i + off) / n), z) for i in range(n)])
    top = (0, 0, R * 1.03)
    cols = ("lack_rot", "lack_blau", "lack_gelb", "lack_gruen")
    e = lambda p, q, m: b.tube([p, q], .021, m, 8)
    for j, rg in enumerate(rings):
        for i in range(len(rg)):
            if j:
                e(rg[i], rg[(i + 1) % len(rg)], cols[j])
            if j < 2:
                up = rings[j + 1]
                k = i if j % 2 == 0 else i + 1
                e(rg[i], up[k % 10], cols[(j + 1) % 4])
                e(rg[i], up[(k - 1) % 10], cols[(j + 1) % 4])
            elif j == 2:
                e(rg[i], rings[3][(i // 2) % 5], cols[0])
            else:
                e(rg[i], top, cols[2])
    for p in [q for rg in rings for q in rg] + [top]:
        b.lathe([(.002, p[2] - .035), (.028, p[2] - .02), (.036, p[2]), (.028, p[2] + .02), (.002, p[2] + .035)], p[0], p[1], "lack_schwarz", 10)
    for x, y, _ in rings[0]:
        b.tube([(x, y, -.25), (x, y, 0)], .03, "zink", 8)
    return b, [q for rg in rings for q in rg] + [top]


def net_pyramid(R=2.7, hh=4.6):
    """Seilpyramide um einen Mast."""
    b = MeshBuilder()
    b.tube([(0, 0, -.2), (0, 0, hh + .22)], .06, "zink", 14)
    b.lathe([(.06, hh + .2), (.12, hh + .28), (.12, hh + .36), (.01, hh + .46)], 0, 0, "lack_gelb", 16)
    n, rows = 8, 8
    P = lambda i, t: ((R * (1 - t) + .10 * t) * math.cos(math.tau * i / n), (R * (1 - t) + .10 * t) * math.sin(math.tau * i / n), .12 + t * (hh - .05))
    for i in range(n):
        b.tube([P(i, 0), P(i, 1)], .013, "seil_rot", 8)
        b.tube([(P(i, 0)[0], P(i, 0)[1], -.2), P(i, 0)], .035, "zink", 8)
        for q in (.25, .5, .75):                              # Zwischenseile
            a = lambda t: tuple(u * (1 - q) + w * q for u, w in zip(P(i, t), P(i + 1, t)))
            b.tube([a(0), a(.82 if q == .5 else .55)], .010, "seil_rot", 6)
    for j in range(rows):
        t = j / rows
        b.tube([P(i, t) for i in range(n + 1)], .010, "seil_rot", 6)
    for j in range(1, rows):
        for i in range(n):
            x, y, z = P(i, j / rows)
            b.lathe([(.004, z - .025), (.022, z - .012), (.022, z + .012), (.004, z + .025)], x, y, "lack_schwarz", 8)
    H_ = [P(i, 0)[:2] + (0.0,) for i in range(n)] + [P(i, .97) for i in range(n)]
    return b, H_


def rail_side(b, x0, y0, x1, y1, z, hh=.80, mats=FARBEN):
    """Brüstung aus bunten Stäben zwischen zwei Punkten."""
    L = math.dist((x0, y0), (x1, y1))
    for q in (.12, hh - .05):
        b.tube([(x0, y0, z + q), (x1, y1, z + q)], .028, "rundholz", 8)
    n = int(L / .115)
    for i in range(1, n):
        t = i / n
        x, y = x0 + (x1 - x0) * t, y0 + (y1 - y0) * t
        b.tube([(x, y, z + .12), (x, y, z + hh - .05)], .014, mats[i % len(mats)], 6)


def tower_roof(b, x, y, z, w, m):
    """Zeltdach aus Brettern."""
    s, t = w / 2 + .22, z + .85
    q = [(x - s, y - s, z), (x + s, y - s, z), (x + s, y + s, z), (x - s, y + s, z)]
    for i in range(4):
        a, c = q[i], q[(i + 1) % 4]
        n = 6
        for k in range(n):                                    # Bretterlagen
            f0, f1 = k / n, (k + 1) / n
            p = lambda e, f: (e[0] + (x - e[0]) * f, e[1] + (y - e[1]) * f, e[2] + (t - z) * f)
            u = [p(a, f0), p(c, f0), p(c, f1), p(a, f1)]
            v_ = [(r[0], r[1], r[2] + (.03 if j < 2 else .012)) for j, r in enumerate(u)]
            for f_ in (u[::-1], v_, [u[0], u[1], v_[1], v_[0]], [u[1], u[2], v_[2], v_[1]], [u[2], u[3], v_[3], v_[2]], [u[3], u[0], v_[0], v_[3]]):
                b.face(f_, m if k % 2 else "bretter")
    b.lathe([(.05, t - .02), (.09, t + .05), (.05, t + .12), (.004, t + .16)], x, y, "lack_gelb", 14)


def tube_slide(P, r=.42, mat="lack_gruen"):
    """Röhrenrutsche entlang eines Punktzugs (Rohrachse), in den Windungen oben offen, mit geschlossenen Bögen."""
    b = MeshBuilder()
    n = 24
    rings = []
    V = [Vector(p) for p in P]
    for i, p in enumerate(V):
        d = (V[min(i + 1, len(V) - 1)] - V[max(i - 1, 0)]).normalized()
        u = d.cross(Vector((0, 0, 1))).normalized()
        w = u.cross(d).normalized()
        f = 1.0 if i % 8 else 1.05
        rings.append([[p + q * (math.cos(math.tau * k / n) * u + math.sin(math.tau * k / n) * w) for k in range(n)] for q in (r * f, r - .012)])
    lo, hi = 2, 10                                             # offene Oberseite zwischen diesen Rippen
    N = len(rings) - 1
    offen = lambda i: 5 <= i < N - 5 and i % 14 not in (4, 5)  # Mündungen und einzelne Bögen bleiben geschlossen
    for i, (a, c) in enumerate(zip(rings, rings[1:])):
        for k in range(n):
            j = (k + 1) % n
            if offen(i) and lo <= k < hi:
                continue
            b.face([a[0][k], a[0][j], c[0][j], c[0][k]], mat, True)
            b.face([a[1][j], a[1][k], c[1][k], c[1][j]], mat, True)
        if offen(i):
            for k in (lo, hi):                                 # runder Wulst an den Kanten
                b.tube([a[0][k], c[0][k]], .024, mat, 8)
            for q, r_ in ((a, not offen(i - 1)), (c, not offen(i + 1))):
                if r_:
                    b.tube([q[0][k] for k in range(lo, hi + 1)], .024, mat, 8)
    for e in (rings[0], rings[-1]):
        for k in range(n):
            j = (k + 1) % n
            b.face([e[0][k], e[0][j], e[1][j], e[1][k]], mat)
    return b


def ladder(b, x, y0, y1, z0, z1, m="rundholz"):
    for y in (y0, y1):
        b.tube([(x, y, z0 - .1), (x, y, z1)], .035, m, 10)
    n = int((z1 - z0) / .27)
    for i in range(1, n + 1):
        z = z0 + i * (z1 - z0) / (n + .3)
        b.tube([(x, y0, z), (x, y1, z)], .022, "zink", 8)


def play_tower(H):
    """Turmanlage: Turm A (1,5 m) mit Treppe und Wellenrutsche, Hängebrücke zu Turm B (1,5 m und 3,6 m) mit Leiter, Kletterwand, Röhrenrutsche."""
    b = MeshBuilder()
    za, zb, w = 1.52, 3.62, 1.6
    ax, bx, y = 6.0, 10.4, 7.0                                 # Mitten der Türme
    e = w / 2
    for cx, top in ((ax, za + 2.05), (bx, zb + 2.05)):
        for sx in (-1, 1):
            for sy in (-1, 1):
                b.tube([(cx + sx * e, y + sy * e, -.3), (cx + sx * e, y + sy * e, top)], .075, "rundholz", 14)
                b.lathe([(.085, top - .02), (.085, top + .02)], cx + sx * e, y + sy * e, "zink", 14)
    def deck(cx, z, hole=None):
        n = 11
        for i in range(n):
            x0, x1 = cx - e + i * w / n, cx - e + (i + 1) * w / n
            if hole and x0 >= hole[0] - .01 and x1 <= hole[2] + .01:
                for a, c in ((y - e, hole[1]), (hole[3], y + e)):
                    if c - a > .05:
                        b.box(x0 + .004, a, z - .045, x1 - .004, c, z, "bretter_boden")
            else:
                b.box(x0 + .004, y - e, z - .045, x1 - .004, y + e, z, "bretter_boden")
        for yy in (y - e + .05, y + e - .12):
            b.box(cx - e, yy, z - .16, cx + e, yy + .07, z - .045, "rundholz")
    deck(ax, za)
    deck(bx, za)
    lh = (bx - e, y + .06, bx - e + 7 * w / 11, y + e)         # Durchstieg für die innere Leiter
    deck(bx, zb, lh)
    tower_roof(b, ax, y, za + 2.05, w, "lack_rot")
    tower_roof(b, bx, y, zb + 2.05, w, "lack_blau")
    # Treppe an Turm A (von -x), acht Stufen zu 19 cm
    for i in range(8):
        x1 = ax - e - .02 - i * .27
        z = za - i * .19
        b.box(x1 - .29, y - .50, z - .19 - .05, x1, y + .50, z - .19, "bretter_boden") if i < 7 else None
    for s in (-1, 1):
        yy = y + s * .53
        b.prism([(ax - e, za - .02), (ax - e, za - .32), (ax - e - 2.1, -.05), (ax - e - 2.3, -.05), (ax - e - 2.3, .06)], [], min(yy, yy + s * .05), max(yy, yy + s * .05), lambda u, v, d: (u, d, v), "rundholz")
        b.tube([(ax - e, yy + s * .03, za + .80), (ax - e - 2.15, yy + s * .03, .86), (ax - e - 2.15, yy + s * .03, -.1)], .025, "lack_rot", 8)
    # Brüstungen
    for x0, y0, x1, y1, z in ((ax - e, y + .56, ax - e, y + e, za), (ax - e, y - e, ax - e, y - .56, za), (ax - e, y + e, ax + e, y + e, za), (ax - e, y - e, ax - .36, y - e, za), (ax + .36, y - e, ax + e, y - e, za),
                              (ax + e, y - e, ax + e, y - .45, za), (ax + e, y + .45, ax + e, y + e, za), (bx - e, y - e, bx - e, y - .45, za), (bx - e, y + .45, bx - e, y + e, za), (bx - e, y - e, bx + e, y - e, za),
                              (bx + e, y - e, bx + e, y + e, za), (bx - e, y - e, bx - e, y + e, zb), (bx - e, y + e, bx + e, y + e, zb), (bx + e, y - e, bx + e, y + e, zb), (bx - e, y - e, bx - .46, y - e, zb), (bx + .46, y - e, bx + e, y - e, zb)):
        rail_side(b, x0, y0, x1, y1, z)
    # Innere Leiter von 1,5 auf 3,6 m
    lx = lh[2] - .06
    ladder(b, lx, y + .16, y + .66, za, zb + .02)
    H.w(to_mesh(b, "spielturm"))
    H.kletter.append(["box", lx - .04, y + .14, za, lx + .04, y + .68, zb + .05, False])
    # Hängebrücke
    b = MeshBuilder()
    X0, X1 = ax + e, bx - e
    n = 17
    zc = lambda t: za - .16 * math.sin(math.pi * t)
    for i in range(n):
        t = (i + .5) / n
        x = X0 + (X1 - X0) * t
        b.box(x - .072, y - .42, zc(t) - .035, x + .072, y + .42, zc(t), "bretter_boden")
    for s in (-1, 1):
        for q, r in ((0, .014), (.42, .010), (.82, .016)):
            b.tube([(X0 + (X1 - X0) * i / 16, y + s * .44, zc(i / 16) + q - .02) for i in range(17)], r, "seil_rot", 8)
        for i in range(1, 16):
            x = X0 + (X1 - X0) * i / 16
            b.tube([(x, y + s * .44, zc(i / 16) - .02), (x, y + s * .44, zc(i / 16) + .80)], .008, "seil_rot", 6)
    H.w(to_mesh(b, "haengebruecke"))
    # Kletterwand an Turm B (Rückseite, +y), führt auf 1,5 m
    b = MeshBuilder()
    ky = y + e + .02
    b.prism([(ky + .62, -.05), (ky + .56, -.05), (ky + .02, za), (ky + .08, za)], [], bx - e + .1, bx + e - .1, side(), "kiefer")
    r_ = random.Random(8)
    for i in range(20):
        t = .1 + .85 * ((i // 4) + r_.random() * .5) / 5
        x = bx - e + .3 + (i % 4) * .34 + r_.uniform(-.06, .06)
        g = MeshBuilder()
        q = r_.uniform(.045, .07)
        g.lathe([(q, 0), (q * .9, q * .5), (q * .45, q * .8), (.002, q * .85)], 0, 0, FARBEN[i % 4], 9)
        b.add(g, Matrix.Translation((x, ky + .62 - .54 * t, za * t)) @ Matrix.Rotation(-HALF + .34, 4, "X"))
    H.w(to_mesh(b, "turmkletterwand"))
    H.kletter.append(["huelle", [[bx + sx * (e - .1), ky + q, z] for sx in (-1, 1) for q, z in ((.66, 0), (.0, 0), (.10, za), (.0, za))], False])
    # Wellenrutsche aus Edelstahl nach vorn (-y) aus Turm A
    prof = [(0.0, za + .02), (.30, za - .03), (1.05, 1.02), (1.45, .86), (1.85, .74), (2.55, .30), (2.95, .19), (3.45, .17)]
    H.w(piece("wellenrutsche", lambda: slide(prof, .56, "edelstahl", .17, "lack_rot", -.2), 0), ax, y - e + .02, 0, -HALF)
    H.rutschen.append([[ax, y - e + .02 - q, z] for q, z in prof])
    b = MeshBuilder()
    for s in (-1, 1):
        b.tube([(ax + s * .33, y - e, za), (ax + s * .33, y - e, za + .95)], .028, "lack_rot", 8)
    b.tube([(ax - .33, y - e, za + .95), (ax + .33, y - e, za + .95)], .028, "lack_rot", 8)
    # Röhrenrutsche: aus Turm B nach vorn, eineinviertel Windungen
    R = 1.25
    P = [(bx, y - e + .05, zb + .44), (bx, y - e - .20, zb + .42), (bx, y - e - .45, zb + .35)]
    cx, cy = bx + R, y - e - .60
    turns, N = 1.25, 56
    for i in range(N + 1):
        a = math.pi + math.tau * turns * i / N
        P.append((cx + R * math.cos(a), cy + R * math.sin(a), zb + .28 - (zb - .30) * i / N))
    x_, y_, z_ = P[-1]
    P += [(x_ + .35, y_, z_ - .04), (x_ + .75, y_, z_ - .05)]
    H.w(to_mesh(tube_slide(P), "roehrenrutsche"))
    H.rutschen.append([[p[0], p[1], p[2] - .40] for p in P])
    for i in (11, 21, 32, 43):
        p = P[i]
        ox, oy = p[0] - cx, p[1] - cy
        k = 1 + .47 / R
        q = (cx + ox * k, cy + oy * k)
        b.tube([(q[0], q[1], -.3), (q[0], q[1], p[2] + .1)], .04, "zink", 10)
    for s in (-1, 1):
        b.box(bx + s * .44 - .02, y - e - .03, zb, bx + s * .44 + .02, y - e + .03, zb + .95, "rundholz")
    H.w(to_mesh(b, "rutschenstuetzen"))
    return ax, bx


def edge(b, x0, y0, x1, y1, m, z=.0, wood="rundholz"):
    """Fallschutzfläche mit Holzeinfassung."""
    b.box(x0, y0, -.3, x1, y1, z + .02, m)
    for r in ((x0 - .14, y0 - .14, x1 + .14, y0), (x0 - .14, y1, x1 + .14, y1 + .14), (x0 - .14, y0, x0, y1), (x1, y0, x1 + .14, y1)):
        b.box(r[0], r[1], -.3, r[2], r[3], .11, wood)


def playground():
    H = Ort_("spielplatz")
    W, D = 27.0, 26.0
    b = MeshBuilder()
    edge(b, 1.6, 2.4, 15.0, 11.6, "mulch")                     # Turmanlage
    edge(b, 17.6, 2.4, 25.4, 8.6, "sand_fein")                 # Schaukeln
    edge(b, 17.8, 11.4, 25.4, 17.6, "gummiboden")              # Karussell, Federtiere, Wippe
    edge(b, 1.6, 14.4, 7.6, 20.4, "mulch")                     # Kuppel
    edge(b, 9.2, 15.4, 16.0, 22.2, "sand_fein")                # Seilpyramide
    H.w(to_mesh(b, "fallschutz", .006))
    play_tower(H)
    # Schaukeln: zwei Bretter, ein Babysitz, eine Nestschaukel
    y, hh = 5.5, 2.45
    H.w(piece("schaukelgestell", lambda: swing_frame(6.6, hh, 2), 0), 21.5, y, 0)
    for x, bb in ((19.05, False), (20.55, True)):
        H.put(piece("spielschaukel_sitz_" + ("baby" if bb else "brett"), lambda: swing_seat(1.95, bb), .002), x, y, hh, 0, move=("pendel", 40))
    H.put(piece("nestschaukel_sitz", lambda: nest_seat(1.85), 0), 23.15, y, hh, 0, move=("pendel", 30))
    # Karussell, Wippe, Federtiere
    H.put(piece("karussell_sitz", carousel, 0), 20.0, 13.6, 0, 0, move=("kreisel", 360))
    b = MeshBuilder()
    for s in (-1, 1):
        b.prism([(-.22, 0), (.22, 0), (.06, .56), (-.06, .56)], [], s * .11 - .03, s * .11 + .03, side(), "zink")
    b.tube([(-.16, 0, .50), (.16, 0, .50)], .03, "zink", 12)
    H.w(to_mesh(b, "wippenbock"), 23.9, 14.4, .02)
    H.put(piece("wippe_sitz", seesaw_beam, .003), 23.9, 14.4, .52, 0, move=("wippe", 14))
    H.put(piece("federtier_sitz_ente", lambda: spring_rider("ente"), .002), 18.9, 16.3, .02, .5, move=("feder", 16))
    H.put(piece("federtier_sitz_fisch", lambda: spring_rider("fisch"), .002), 21.2, 16.5, .02, -.4, move=("feder", 16))
    # Kletterkuppel und Seilpyramide
    d, pts = dome()
    H.z(to_mesh(d, "kletterkuppel"), 4.6, 17.4, .02)
    H.kletter.append(["huelle", [[4.6 + p[0], 17.4 + p[1], p[2] + .02] for p in pts], True])
    d, pts = net_pyramid()
    H.z(to_mesh(d, "seilpyramide"), 12.6, 18.8, .02)
    H.kletter.append(["huelle", [[12.6 + p[0], 18.8 + p[1], p[2] + .02] for p in pts], True])
    # Reckstangen und Balancierbalken
    b = MeshBuilder()
    for i, z in enumerate((1.05, 1.35, 1.75)):
        x = 18.6 + i * 1.5
        b.tube([(x, 20.6, z), (x + 1.5, 20.6, z)], .019, "edelstahl", 10)
    for i, z in enumerate((1.05, 1.35, 1.75, 1.75)):
        b.tube([(18.6 + i * 1.5, 20.6, -.2), (18.6 + i * 1.5, 20.6, z + .16)], .055, "rundholz", 12)
    pts = [(18.4, 23.2), (20.6, 22.9), (22.6, 23.6), (24.8, 23.1)]
    for a, c in zip(pts, pts[1:]):
        b.tube([(*a, .28), (*c, .28)], .095, "rundholz", 14)
    for p in pts:
        b.tube([(*p, -.2), (*p, .40)], .085, "rundholz", 14)
    H.w(to_mesh(b, "reck"))
    # Tor zum Platz und Zaun
    for s in (-1, 1):
        me = lambda: school_gate(1.02, 1.0)
        H.put(piece(f"gartentor_platz_{'l' if s < 0 else 'r'}", me if s < 0 else lambda: h.mirror(me()), 0), 13.5 + s * 1.04, .0, .06, 0, move=("dreh", -s * 95))
    b = MeshBuilder()
    def eisen(xa, ya, xb, yb, hh_=1.05):
        L = math.dist((xa, ya), (xb, yb))
        n = round(L / .125)
        dx, dy = (xb - xa) / L, (yb - ya) / L
        for i in range(n + 1):
            x, y = xa + (xb - xa) * i / n, ya + (yb - ya) * i / n
            if i % 16 == 0 or i == n:
                b.box(x - .03, y - .03, -.2, x + .03, y + .03, hh_ + .08, "gusseisen")
            else:
                b.box(x - .008, y - .008, .10, x + .008, y + .008, hh_ - .02, "gusseisen")
        for z in (.10, hh_ - .05):
            b.box(min(xa, xb) - abs(dy) * .014, min(ya, yb) - abs(dx) * .014, z, max(xa, xb) + abs(dy) * .014, max(ya, yb) + abs(dx) * .014, z + .035, "gusseisen")
    eisen(0, 0, 12.4, 0)
    eisen(14.6, 0, W, 0)
    for x in (12.4, 14.6):
        b.box(x - .16, -.16, -.2, x + .16, .16, 1.35, "stein_grau")
        b.box(x - .21, -.21, 1.35, x + .21, .21, 1.43, "stein_hell")
    H.w(to_mesh(b, "zaun"))
    # Schild
    b = MeshBuilder()
    for x in (10.3, 11.9):
        b.tube([(x, .35, -.2), (x, .35, 1.95)], .045, "rundholz", 12)
    b.box(10.34, .32, 1.15, 11.86, .36, 1.88, "lack_gruen")
    H.w(to_mesh(b, "schild", .003))
    lettering(H, "Aire de jeux", .22, 11.1, .318, 1.60, mat="lack_weiss", font="Pacifico", depth=.004)
    lettering(H, "2 - 12 ans", .13, 11.1, .318, 1.31, mat="lack_gelb", font="Pacifico", depth=.004)
    H.w(piece("trinkbrunnen", fountain, 0), 15.8, 1.3, 0, 0)
    H.finish()
    H.size = dict(W=W, D=D, top=5)
    return H


def main(out):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    kit.SPUREN = True                                         # Möbel und Spielgeräte mit Gebrauchsspuren
    roots, data = [], []
    for fn in (school, yard, kindergarten, playground):
        H = fn()
        roots.append(H.root)
        print(H.name, sum(sum(len(p.vertices) - 2 for p in o.data.polygons) for o in H.root.children), "Dreiecke", len(H.root.children), "Objekte")
        data.append(dict(name=H.name, **H.size, raeume=H.rooms, treppen=H.stairs, dinge=H.props, lampen=H.lamps, teppiche=H.rugs, kletter=H.kletter, rutschen=H.rutschen, anzeige=H.anzeige,
                         fenster=[[round(v, 3) for v in ((o['p'][0] + o['q'][0]) / 2, (o['p'][1] + o['q'][1]) / 2, o['z'], o['w'], o['h'], -o['d'][1], o['d'][0], o['th'])] for o in H.oeffnungen if o['aussen'] and o['art'] in ('fenster', 'fest', 'schiebe')], **H.extra))
    h.export(roots, os.path.join(out, "schule.glb"))
    P = Ort_("teile")                                          # lose Einzelteile für Godot
    lose = [("kinderstuhl_" + m, ki.stuhl(m), .0015) for m in KF] + [("teddy_" + m, ki.teddy(m), 0) for m in KS] + [("holzauto_" + m, ki.holzauto(m), .0015) for m in KF]
    lose += [("ringpyramide", ki.ringpyramide(), 0), ("xylophon", ki.xylophon(), .001), ("abakus", ki.abakus(), .001)] + [("kissen_" + m, ki.sitzkissen(m), 0) for m in KS] + [("fisch_a", ki.fisch("fisch_orange", "fisch_weiss"), 0), ("fisch_b", ki.fisch("fisch_blau", "fisch_gelb"), 0)] + [("bahn_" + k, ki.bahnteil(k), .0006) for k in ("lok", "wagen_a", "wagen_b")]
    for n, b, f in lose:
        P.put(to_mesh(b, n, f), name=n)
    for n, me in (("basketball", to_mesh(basketball(), "basketball")), ("globusfuss", to_mesh(globe_stand(), "globusfuss")), ("opallampe", to_mesh(opal_lamp(), "opallampe"))):
        P.put(me, name=n)
    h.export([P.root], os.path.join(out, "schulteile.glb"))
    json.dump(data, open(os.path.join(out, "schule.json"), "w"), ensure_ascii=False, separators=(",", ":"))


if __name__ == "__main__":
    main(sys.argv[1])
