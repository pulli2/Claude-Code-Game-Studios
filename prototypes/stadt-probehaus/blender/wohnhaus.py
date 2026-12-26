"""Zwei Einfamilienhäuser für das Wohnviertel: Klinkerhaus mit Satteldach und weißes Flachdachhaus.

Aufruf: python wohnhaus.py <zielordner>  ->  wohnhaus.glb und wohnhaus.json
Koordinaten je Haus: x an der Straßenseite, y in den Garten, z = 0 auf dem Fußboden; das Gelände liegt 30 cm tiefer.
"""
import json
import math
import os
import random
import sys

import bpy
from mathutils import Matrix

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import house as h  # noqa: E402
import moebel as mo  # noqa: E402
from kit import *  # noqa: E402,F403
from laeden import Ort, kitchen_run  # noqa: E402
from strasse import Bau, dye, flowerbox, modern_window, shutter  # noqa: E402

piece = h.piece
T = lambda x=0, y=0, z=0, rot=0.0: Matrix.Translation((x, y, z)) @ Matrix.Rotation(rot, 4, "Z")
A, I = .36, .12                                               # Außenwand, Innenwand
GELAENDE = -.30


class Haus(Bau):
    def __init__(self, name, frame):
        super().__init__(dict(name=name))
        self.frame, self.props, self.lamps, self.rugs, self.stairs, self.rooms = frame, [], [], [], [], []

    def p(self, name, x, y, z=0.0, deg=0.0, **o):
        self.props.append([name, round(x, 3), round(y, 3), round(z, 3), deg, o])

    def lamp(self, model, x, y, z, e, reach=6.5, down=.8):
        self.lamps.append([model, x, y, z, e, reach, down])


def op(u, w, z, hh, art="fenster", **k):
    """Öffnung: u = Mitte entlang der Wand, z = Unterkante über Wandfuß."""
    return dict(u=u, w=w, z=z, h=hh, art=art, **k)


def wall(H, b, p0, p1, z0, z1, ops=(), out="ziegel_rot", inn="wand_weiss", th=A, trim="stein_hell", top=None):
    """Wand von p0 nach p1; rechts der Laufrichtung liegt die Vorderseite (bei Außenwänden draußen). top: Umriss oben [(u, z)]."""
    L = math.dist(p0, p1)
    d = ((p1[0] - p0[0]) / L, (p1[1] - p0[1]) / L)
    n = (d[1], -d[0])
    to = lambda u, v, q: (p0[0] + d[0] * u + n[0] * q, p0[1] + d[1] * u + n[1] * q, v)
    outer = [(0, z0), (L, z0)] + (top or [(L, z1), (0, z1)])
    holes = [rect(o["u"] - o["w"] / 2, z0 + o["z"] + .001, o["u"] + o["w"] / 2, z0 + o["z"] + o["h"]) for o in ops]
    b.prism(outer, holes, 0, -th, to, out, inn, trim if ops else None, out if ops else None)   # Stirnseiten wie außen: liegen an den Ecken in der Fläche der Nachbarwand
    rot = math.atan2(d[1], d[0])
    for o in ops:
        fit(H, o, to(o["u"], z0 + o["z"], 0), rot, th)


def fit(H, o, at, rot, th):
    w, hh, art, col = o["w"], o["h"], o["art"], o.get("m", H.frame)
    M = Matrix.Translation(at) @ Matrix.Rotation(rot, 4, "Z")
    pos = lambda x, y, z=0: tuple((M @ Matrix.Translation((x, y, z))).translation)
    if art == "fenster":                                      # Sprossenfenster mit zwei beweglichen Flügeln
        key = f"{w}x{hh}_{col}"
        H.w(piece("wh_rahmen_" + key, lambda: dye(window(w, hh, False, False), {"lack_weiss": col}), .002), *at, rot)
        for s in (-1, 1):
            H.put(piece(f"fluegel_{key}_{'l' if s < 0 else 'r'}", lambda: dye(window_leaf(w, hh, False, s), {"lack_weiss": col}), .002), *pos(s * (w / 2 - .055), .162), rot, move=("dreh", -s * 88))
    elif art == "fest":
        H.w(piece(f"wh_fest_{w}x{hh}_{col}", lambda: modern_window(w, hh, col, o.get("teil", .5)), 0), *at, rot)
    elif art == "schiebe":                                    # Glasfront, ein Element läuft seitlich vor das andere
        n = max(2, round(w / 1.6))
        p = w / n
        def rahmen():
            b = MeshBuilder()
            frame_rect(b, -w / 2, 0, w / 2, hh, .06, .10, .24, col, .03)
            for i in range(n):
                if i == o.get("lauf", 0):
                    continue
                x = -w / 2 + i * p
                frame_rect(b, x + .03, .03, x + p + .02, hh - .05, .05, .18, .23, col)
                b.box(x + .07, .20, .07, x + p - .02, .208, hh - .09, "fensterscheibe")
            return b
        def fluegel():
            b, r = MeshBuilder(), MeshBuilder()
            frame_rect(r, 0, .03, p + .02, hh - .05, .05, .115, .165, col)
            r.box(.04, .137, .07, p - .02, .145, hh - .09, "fensterscheibe")
            r.box(.055, .085, .95, .085, .115, 1.25, "edelstahl")
            b.add(r, Matrix.Rotation(HALF, 4, "Z"))
            return b
        H.w(piece(f"wh_front_{w}x{hh}_{col}_{o.get('lauf', 0)}", rahmen, .002), *at, rot)
        H.put(piece(f"schiebetuer_{p:.2f}x{hh}_{col}", fluegel, .002), *pos(-w / 2 + o.get("lauf", 0) * p + .02, 0), rot - HALF, move=("zug", -round((p - .10) * 100)))
    elif art == "haustuer":
        m = o.get("t", "lack_petrol")
        H.w(piece(f"wh_tuerrahmen_{w}x{hh}_{col}", lambda: _door_case(w, hh, col), .002), *at, rot)
        H.put(piece(f"haustuer_wh_{m}", lambda: panel_door(1.0, 2.10, m, (.24, .56), t=.06, glazed=1), .003), *pos(-w / 2 + .06, .16, .01), rot, move=("dreh", 88))
    elif art == "innen":
        H.w(piece(f"zarge_{w}x{hh}_{th:.2f}", lambda: h.door_frame(w, hh, th), .003), *at, rot)
        s = -1 if o.get("deg", 88) > 0 else 1
        me = lambda: panel_door(w - .08, hh - .05, "lack_weiss", (.18, .46, .78))
        H.put(piece(f"innentuer_{w}{'l' if s < 0 else 'r'}", me if s < 0 else lambda: h.mirror(me()), .003), *pos(s * (w / 2 - .04), .04, .01), rot, move=("dreh", o.get("deg", 88)))
    elif art == "tor":
        H.put(piece(f"garagentor_{w}x{hh}_{col}", lambda: _garage_door(w, hh, col), .002), *pos(0, .10, hh), rot, move=("kipp", -84))
    if art in ("fenster", "fest") and o.get("bank", True):
        H.z(piece(f"wh_sohlbank_{w}", lambda: _sill(w), .002), *at, rot)
        H.w(piece(f"wh_innenbank_{w}_{th:.2f}", lambda: _board(w, th), .002), *at, rot)


HALF = math.pi / 2


def _sill(w):
    b = MeshBuilder()
    b.prism([(-.05, -.05), (-.05, -.015), (.14, .02), (.14, -.05)], [], -w / 2 - .04, w / 2 + .04, side(), "stein_grau")
    spur(b, -w / 2 - .03, w / 2 + .03, -.05, .72)
    return b


def _blumenkasten(w):
    import hochhaus as ho                                      # erst hier, sonst importieren sich beide Dateien gegenseitig
    b = flowerbox(w)
    r = random.Random(3)
    for x in (-w / 2 + .40, w / 2 - .40):
        ho._kasten(b, x, -.20, .02, r, w / 2 - .01)
    return b


def _board(w, th):
    b = MeshBuilder()
    b.box(-w / 2 - .06, .235, .0, w / 2 + .06, th + .10, .03, "marmor")
    return b


def _door_case(w, hh, col):
    b = MeshBuilder()
    frame_rect(b, -w / 2, 0, w / 2, hh, .055, .14, .24, col, .001)
    if hh > 2.3:
        b.box(-w / 2 + .05, .14, 2.12, w / 2 - .05, .24, 2.17, col)
        b.box(-w / 2 + .05, .19, 2.17, w / 2 - .05, .198, hh - .05, "fensterscheibe")
    if w > 1.2:                                               # Seitenlicht
        x = -w / 2 + 1.07
        b.box(x, .14, 0, x + .05, .24, 2.12, col)
        b.box(x + .05, .19, .05, w / 2 - .05, .198, 2.12, "fensterscheibe")
        b.box(x + .05, .15, 0, w / 2 - .05, .23, .07, col)
    return b


def _garage_door(w, hh, col):
    """Kipptor, Drehachse oben, Ursprung an der Oberkante."""
    b = MeshBuilder()
    n = 5
    for i in range(n):
        z = -hh + i * hh / n
        b.box(-w / 2 + .02, 0, z + .008, w / 2 - .02, .05, z + hh / n - .008, col)
        b.box(-w / 2 + .02, .012, z - .008, w / 2 - .02, .045, z + .008, "lack_schwarz")
    b.box(-.09, -.03, -hh * .62, .09, 0, -hh * .62 + .03, "edelstahl")
    return b


def platten(b, x0, y0, x1, y1, z0, z, mat, gross=.6, fuge=.006, seed=1):
    """Plattenbelag: einzelne Steine mit Fuge auf dunklem Bett, jede einen Hauch anders gelegt."""
    r = random.Random(seed)
    b.box(x0, y0, z0, x1, y1, z - .012, mat)
    nx, ny = max(1, round((x1 - x0) / gross)), max(1, round((y1 - y0) / gross))
    dx, dy = (x1 - x0) / nx, (y1 - y0) / ny
    for i in range(nx):
        for j in range(ny):
            d = r.uniform(-.0012, .0012)
            b.box(x0 + i * dx + (fuge / 2 if i else 0), y0 + j * dy + (fuge / 2 if j else 0), z - .03, x0 + (i + 1) * dx - (fuge / 2 if i < nx - 1 else 0), y0 + (j + 1) * dy - (fuge / 2 if j < ny - 1 else 0), z + d, mat)


def latten(b, x0, x1, z0, z1, holes, y, mat, breit=.092, fuge=.010, tief=.022, seed=1):
    """Senkrechte Holzschalung vor einer Wand (Außenseite -y); holes = [(x0, z0, x1, z1)]."""
    r = random.Random(seed)
    b.box(x0, y - .004, z0, x1, y, z1, "fuge_dunkel") if not holes else None
    n = round((x1 - x0) / (breit + fuge))
    p = (x1 - x0) / n
    for i in range(n):
        a, c = x0 + i * p + fuge / 2, x0 + (i + 1) * p - fuge / 2
        cuts = sorted((q[1], q[3]) for q in holes if q[0] < c - .004 and q[2] > a + .004)
        z = z0
        for u, v in cuts + [(z1, z1)]:
            if u - z > .02:
                d = r.uniform(0, .002)
                b.box(a, y - tief - d, z, c, y, u, r.choice(mat))
            z = max(z, v)


def plate(b, r, z, mat, t=.012):
    b.box(r[0], r[1], z - t, r[2], r[3], z, mat)


def tiles(b, r, z, hh, mat, sides="NSWO", gaps=()):
    """Fliesen als dünne Platten vor der Wand; gaps = [(Seite, von, bis, Höhe)]."""
    e = .012
    for s in sides:
        along = (r[0], r[2]) if s in "NS" else (r[1], r[3])
        cuts = sorted((a, c, q) for t, a, c, q in gaps if t == s)
        def put(a, c, z0, z1):
            if c - a < .01 or z1 - z0 < .01:
                return
            if s in "NS":
                y = r[1] if s == "S" else r[3] - e
                b.box(a, y, z0, c, y + e, z1, mat)
            else:
                x = r[0] if s == "W" else r[2] - e
                b.box(x, a, z0, x + e, c, z1, mat)
        u = along[0]
        for a, c, q in cuts:
            put(u, a, z, z + hh)
            put(a, c, z, z + min(q, hh))
            u = c
        put(u, along[1], z, z + hh)


def bath(H, r, z, wc, sink, tub=None, mirror_=True):
    """wc, sink = (x, y, rot); tub = (x, y)."""
    H.w(piece("toilette", mo.toilet if hasattr(mo, "toilet") else toilet, 0), wc[0], wc[1], z, wc[2])
    H.w(piece("waschbecken", washbasin, 0), sink[0], sink[1], z, sink[2])
    if tub:
        H.w(piece("wanne", bathtub, 0), tub[0], tub[1], z, tub[2])
    if mirror_:
        H.p("ornate_mirror_01", sink[0], sink[1], z + 1.75, round(math.degrees(sink[2])), mode="wall")


# ---- Haus 1: Klinkerhaus mit Satteldach -----------------------------------------------------------------------
def klinker():
    H = Haus("klinker", "lack_weiss")
    W, D, Z1, KN = 10.4, 9.2, 2.90, 1.05                      # Breite, Tiefe, Fußboden oben, Kniestock
    ZE, C1, C2 = Z1 + KN, 2.62, Z1 + 2.45                     # Traufe, Decken
    out, w0, w1 = "ziegel_dunkel_a", A, W - A
    b = MeshBuilder()
    G = GELAENDE - .3
    b.box(-.03, -.03, G, W + .03, D + .03, -.02, "stein_grau")
    # Putzsockel mit Tropfkante, an den Türen unterbrochen: (Wandanfang, Richtung, Länge, [(Mitte, Breite)])
    for p, rot, L, tueren in (((0, 0), 0, W, [(6.0, 1.45)]), ((W, 0), HALF, D, []), ((W, D), math.pi, W, [(W - 6.0, .98), (W - 2.6, 3.2)]), ((0, D), -HALF, D, [])):
        m, k = MeshBuilder(), [0] + sorted(x + s * w / 2 for x, w in tueren for s in (-1, 1)) + [L]
        for a, c in zip(k[::2], k[1::2]):
            m.prism([(.045, G), (.045, .30), (.0, .335), (-.02, .335), (-.02, G)], [], a - (.045 if a == 0 else 0), c + (.045 if c == L else 0), lambda u, v, d: (d, -u, v), "sockelputz")
        b.add(m, T(p[0], p[1], 0, rot))
    F = lambda u, w=1.5, hh=1.45: op(u, w, .85, hh)
    wall(H, b, (0, 0), (W, 0), -.02, ZE, [F(2.6, 1.7), op(6.0, 1.45, .02, 2.45, "haustuer"), op(8.6, 1.0, 1.25, 1.05)], out)
    y2 = lambda x: ZE + min(x, D - x)
    gable = [(D, ZE), (D / 2, ZE + D / 2), (0, ZE)]
    wall(H, b, (W, 0), (W, D), -.02, ZE, [F(4.0, 1.2), F(7.45, 1.2), op(3.3, 1.5, Z1 + .9, 1.35)], out, top=gable)
    wall(H, b, (W, D), (0, D), -.02, ZE, [F(W - 8.6, 1.5), op(W - 6.0, .98, .02, 2.12, "haustuer", t="lack_weiss"), op(W - 2.6, 3.2, .02, 2.2, "schiebe", lauf=0)], out)
    wall(H, b, (0, D), (0, 0), -.02, ZE, [F(D - 2.2, 1.2), F(D - 6.8, 1.2), op(D - 3.0, 1.2, Z1 + .9, 1.35), op(D - 6.2, 1.2, Z1 + .9, 1.35)], out, top=gable)
    # Rollschicht über allen Öffnungen, Sockelabschluss
    r = random.Random(5)
    def rollschicht(p, d, u, w, z):
        """Hochkant gestellte Steine; p = Wandanfang, d = Richtung, außen rechts davon."""
        m, n = MeshBuilder(), round((w + .24) / .075)
        m.box(-(w + .24) / 2, -.004, 0, (w + .24) / 2, .03, .24, "moertel")
        for i in range(n):
            x, q = -(w + .24) / 2 + i * (w + .24) / n, r.uniform(-.002, .002)
            m.box(x + .005, -.016 + q, .005, x + (w + .24) / n - .005, .02, .235, r.choice(("klinker_a", "klinker_a", "klinker_b", "klinker_c")))
        b.add(m, T(p[0] + d[0] * u, p[1] + d[1] * u, z, math.atan2(d[1], d[0])))
    for u, w, z in ((2.6, 1.7, 2.30), (6.0, 1.45, 2.47), (8.6, 1.0, 2.30)):
        rollschicht((0, 0), (1, 0), u, w, z - .02)
    for u, w, z in ((4.0, 1.2, 2.30), (7.45, 1.2, 2.30), (3.3, 1.5, Z1 + 2.25)):
        rollschicht((W, 0), (0, 1), u, w, z - .02)
    for u, w, z in ((W - 8.6, 1.5, 2.30), (W - 6.0, .98, 2.14), (W - 2.6, 3.2, 2.22)):
        rollschicht((W, D), (-1, 0), u, w, z - .02)
    for u, w, z in ((D - 2.2, 1.2, 2.30), (D - 6.8, 1.2, 2.30), (D - 3.0, 1.2, Z1 + 2.25), (D - 6.2, 1.2, Z1 + 2.25)):
        rollschicht((0, D), (0, -1), u, w, z - .02)
    # Innenwände Erdgeschoss
    zi = C1 + .02
    wall(H, b, (4.90, D - A), (4.90, A), 0, zi, [op(D - A - 1.55, .95, 0, 2.1, "innen", deg=-88), op(D - A - 7.45, 1.9, 0, 2.25, "frei")], "wand_familie", "wand_weiss", I)
    wall(H, b, (5.02 + 1.98, A), (5.02 + 1.98, 5.9), 0, zi, [op(1.1 - A, .85, 0, 2.05, "innen", deg=-88), op(2.47 - A, .82, 0, 2.05, "innen", deg=88)], "wand_weiss", "wand_weiss", -I)
    wall(H, b, (5.02, 5.9), (w1, 5.9), 0, zi, [], "wand_weiss", "wand_gruen", I)
    wall(H, b, (7.12, 1.90), (w1, 1.90), 0, zi, [], "wand_bad", "wand_blau", I)
    # Innenwände Dachgeschoss (Kniestock außen, Wände laufen in die Schräge)
    def attic(p0, p1, ops, m0, m1, th=I):                     # Oberkante folgt der Dachschräge
        ys = lambda p: min(C2 + .02, ZE - .16 + min(p[1], D - p[1]))
        L = math.dist(p0, p1)
        pts = [(L, ys(p1))]
        if p0[1] != p1[1]:
            s = 1 if p1[1] > p0[1] else -1
            for yk in sorted((C2 + .02 - ZE + .16, D - (C2 + .02 - ZE + .16)), reverse=s > 0):
                if min(p0[1], p1[1]) < yk < max(p0[1], p1[1]):
                    pts.append((abs(yk - p0[1]), C2 + .02))
        pts.append((0, ys(p0)))
        wall(H, b, p0, p1, Z1, 0, ops, m0, m1, th, top=pts)
    attic((4.90, D - A), (4.90, A), [op(D - A - 1.9, .85, 0, 2.05, "innen", deg=-88), op(D - A - 7.4, .85, 0, 2.05, "innen", deg=88)], "wand_schlaf", "wand_weiss")
    attic((7.0, A), (7.0, 5.9), [op(1.9 - A, .85, 0, 2.05, "innen", deg=-88)], "wand_kind", "wand_weiss", -I)
    attic((5.02, 5.9), (w1, 5.9), [], "wand_weiss", "wand_bad", I)
    # Böden und Decken
    R = dict(wohnen=[w0, A, 4.90, D - A], flur=[5.02, A, 7.0, 5.9], wc=[7.12, A, w1, 1.90], buero=[7.12, 2.02, w1, 5.9], kueche=[5.02, 6.02, w1, D - A])
    for k, m in dict(wohnen="parkett_schraeg", flur="boden_terra", wc="boden_bad", buero="dielen", kueche="boden_kueche").items():
        plate(b, R[k], 0, m)
    b.box(4.78, 6.5, -.012, 5.02, 8.4, 0, "eiche")
    y_t = 2.9                                                 # Treppenauge
    for r in ([w0, A, 5.02, D - A], [5.02, A, 7.0, y_t], [7.0, A, w1, D - A], [5.02, 5.9, 7.0, D - A]):
        b.box(r[0], r[1], C1, r[2], r[3], Z1 - .015, "decke")
    U = dict(eltern=[w0, A, 4.90, D - A], galerie=[5.02, A, 7.0, y_t], kind=[7.12, A, w1, 5.9], bad=[5.02, 6.02, w1, D - A])
    for k, m in dict(eltern="dielen", galerie="dielen", kind="teppich_blau", bad="boden_terrazzo").items():
        plate(b, U[k], Z1, m)
    b.box(4.78, 1.4, Z1 - .012, 5.02, 2.4, Z1, "eiche")
    yk = C2 - ZE + .16
    b.box(w0, yk - .05, C2, w1, D - yk + .05, C2 + .03, "decke")
    H.w(to_mesh(b, "mauern"))
    # Treppe
    s, ye, zm = h.stairs(5.03, 6.99, y_t, 0, Z1, 5.9, True)
    H.z(to_mesh(s, "treppe"))
    H.stairs.append(dict(x0=5.02, x1=7.0, z0=0, z1=Z1, ye=ye, y0=y_t, D1=5.9))
    g = MeshBuilder()
    g.add(railing(.92, .95, fine=False), Matrix.Translation((5.02 + .48 + .97, y_t - .04, Z1)))
    H.w(to_mesh(g, "galerie"))
    # Dach: Tonziegel, Dachfenster, Rinnen
    b, o = MeshBuilder(), .45
    SL = (D / 2 + o) * math.sqrt(2)
    c = math.sqrt(.5)
    for s in (0, 1):
        ey, sy = (-o, 1) if s == 0 else (D + o, -1)
        to = lambda u, v, q, ey=ey, sy=sy: (u, ey + sy * (v * c - q * c), ZE - o + .10 + v * c + q * c)
        lights = [rect(8.1, 1.75, 8.98, 2.95), rect(5.55, 1.75, 6.43, 2.95)] if s == 0 else [rect(7.6, 1.75, 8.7, 2.95), rect(2.0, 1.75, 3.1, 2.95)]
        poly = rect(-.35, 0, W + .35, SL + .02)
        b.prism(poly, lights, 0, -.05, to, "ziegel_ton")
        b.prism(rect(-.30, .06, W + .30, SL - .02), lights, -.05, -.24, to, "kiefer", "wand_weiss", "lack_weiss")
        for q in lights:
            x0, v0, x1, v1 = q[0][0], q[0][1], q[2][0], q[2][1]
            e = MeshBuilder()
            fr = lambda x_, y_, z_: to(x_, y_, z_)
            for a0, a1, k0, k1 in ((x0 - .05, x1 + .05, v0 - .05, v0 + .04), (x0 - .05, x1 + .05, v1 - .04, v1 + .05), (x0 - .05, x0 + .04, v0, v1), (x1 - .04, x1 + .05, v0, v1)):
                b.prism(rect(a0, k0, a1, k1), [], .05, -.10, to, "lack_anthrazit")
            b.prism(rect(x0 + .03, v0 + .03, x1 - .03, v1 - .03), [], .0, -.008, to, "fensterscheibe")
        ye_ = ey - sy * .06
        pr = [(.07 * math.cos(math.radians(a)), .07 * math.sin(math.radians(a))) for a in range(180, 361, 30)]
        pr += [(.063 * math.cos(math.radians(a)), .063 * math.sin(math.radians(a))) for a in range(360, 179, -30)]
        b.prism([(ye_ + p[0], ZE - o + .04 + p[1]) for p in pr], [], -.36, W + .36, side(), "zink")
        x = W - .12 if s == 0 else .12
        wy = -.07 if s == 0 else D + .07
        b.tube([(x, ye_, ZE - o), (x, ye_, ZE - o - .1), (x, wy, ZE - o - .5), (x, wy, GELAENDE + .1)], .045, "zink", 10)
    zf = ZE - o + .10 + SL * c                                 # First: einzelne halbrunde Ziegel, mit Klammern, leicht überlappend
    n = round((W + .72) / .38)
    for i in range(n):
        x0, x1 = -.36 + i * (W + .72) / n, -.36 + (i + 1) * (W + .72) / n + .035
        q = [(D / 2 + (.125 + .012 * e) * math.cos(t), zf - .045 + (.105 + .012 * e) * math.sin(t)) for e in (1,) for t in [math.pi * j / 10 for j in range(11)]]
        b.prism(q, [], x0, x1, side(), "terrakotta" if i % 5 else "terrakotta_dunkel")
        b.box(x1 - .05, D / 2 - .014, zf + .062, x1 - .035, D / 2 + .014, zf + .085, "zink")
    for s in (0, 1):
        ey, sy = (-o, 1) if s == 0 else (D + o, -1)
        to = lambda u, v, q, ey=ey, sy=sy: (u, ey + sy * (v * c - q * c), ZE - o + .10 + v * c + q * c)
        for x0, x1 in ((-.385, -.345), (W + .345, W + .385)):      # Ortgangbretter mit Blechkante
            b.prism(rect(x0, -.02, x1, SL + .01), [], .035, -.24, to, "lack_weiss")
            b.prism(rect(x0 - .012, -.03, x1 + .012, SL + .01), [], .045, .035, to, "zink")
        b.prism(rect(-.35, -.02, W + .35, .008), [], -.05, -.22, to, "lack_weiss")                # Traufbrett
        for i in range(12):                                   # Rinnenhalter
            x = -.25 + i * (W + .5) / 11
            y = ey - sy * .06
            b.tube([(x, y + sy * .10, ZE - o + .075), (x, y + sy * .078, ZE - o + .04), (x, y + sy * .055, ZE - o - .015), (x, y, ZE - o - .038), (x, y - sy * .055, ZE - o - .015), (x, y - sy * .078, ZE - o + .045)], .006, "zink", 5)
        for i in range(9):                                    # Schneefanggitter über der Traufe
            x = .4 + i * (W - .8) / 8
            b.prism([(0, 0), (.16, 0), (0, .17)], [], x - .006, x + .006, lambda u, v, d, to=to: to(d, .52 + u, v + .004), "zink")
        for q in (.05, .10, .15):
            b.prism(rect(.3, .515, W - .3, .527), [], q + .012, q, to, "zink")
        x, wy = (W - .12, -.07) if s == 0 else (.12, D + .07)
        for z in (.9, 2.4):                                    # Rohrschellen, Standrohr
            b.lathe([(.047, z - .018), (.054, z - .018), (.054, z + .018), (.047, z + .018)], x, wy, "zink", 12)
            b.box(x - .012, min(wy, wy - (wy if s == 0 else wy - D)), z - .012, x + .012, max(wy, wy - (wy if s == 0 else wy - D)), z + .012, "zink")
        b.lathe([(.056, GELAENDE), (.056, GELAENDE + .75), (.066, GELAENDE + .76), (.066, GELAENDE + .82), (.047, GELAENDE + .83)], x, wy, "gusseisen", 14)
    from strasse import chimney
    chimney(b, 4.3, 5.6, ZE + 2.6, ZE + D / 2 + .85, "ziegel_dunkel_a", 1)
    b.tube([(7.6, 6.9, ZE + 2.0), (7.6, 6.9, ZE + 3.1)], .055, "zink", 12)                         # Strangentlüftung
    b.lathe([(.055, ZE + 3.08), (.10, ZE + 3.10), (.10, ZE + 3.12), (.02, ZE + 3.20)], 7.6, 6.9, "zink", 14)
    H.z(to_mesh(b, "dach"))
    # Klappläden und Blumenkästen
    for side_, u, z, w in (("S", 2.6, .85, 1.7), ("S", 8.6, 1.25, 1.0), ("W", 3.0, Z1 + .9, 1.2), ("W", 6.2, Z1 + .9, 1.2), ("O", 3.3, Z1 + .9, 1.5)):
        hh = {.85: 1.45, 1.25: 1.05}.get(z, 1.35)
        l = piece(f"wh_laden_{w}x{hh}", lambda: shutter(w / 2 - .02, hh, "lack_salbei"), .001)
        r_ = piece(f"wh_laden_r_{w}x{hh}", lambda: h.mirror(shutter(w / 2 - .02, hh, "lack_salbei")), .001)
        rot, at = {"S": (0, lambda q: (u + q, -.002)), "W": (-HALF, lambda q: (-.002, u - q)), "O": (HALF, lambda q: (W + .002, u + q))}[side_]
        H.z(r_, *at(-w / 2 - .07), z, rot)
        H.z(l, *at(w / 2 + .07), z, rot)
    H.w(piece("wh_blumenkasten", lambda: _blumenkasten(1.5), 0), 2.6, 0, .80)
    # Vordach, Stufen, Terrasse
    b = MeshBuilder()
    b.box(4.9, -1.25, 2.72, 7.1, .02, 2.84, "lack_anthrazit")
    b.box(4.92, -1.21, 2.56, 7.08, -1.05, 2.72, "eiche")                                   # Balken vorn
    b.box(4.87, -1.29, 2.84, 7.13, .02, 2.875, "zink")
    b.box(4.87, -1.29, 2.80, 7.13, -1.27, 2.875, "zink")
    for x in (5.0, 7.0):
        b.box(x - .08, -1.21, .0, x + .08, -1.05, 2.56, "eiche")                          # Pfosten 16 x 16 auf Stahlschuh
        b.box(x - .09, -1.22, -.03, x + .09, -1.04, .06, "schmiedeeisen")
        b.box(x - .06, -1.19, 2.56, x + .06, .0, 2.72, "eiche")                              # Sattelholz zur Wand
        b.prism([(-1.05, 2.10), (-1.05, 2.24), (-.62, 2.56), (-.48, 2.56)][::-1], [], x - .04, x + .04, lambda u, v, d: (d, u, v), "eiche")   # Kopfband
    platten(b, 4.85, -1.35, 7.15, 0, G, -.03, "stein_grau", .56)
    b.box(5.1, -1.68, G, 6.9, -1.35, -.17, "stein_grau")
    b.box(.22, D, G, 7.18, D + 3.18, -.085, "fuge_dunkel")                                        # Terrassendielen einzeln, Fuge 6 mm
    n = round(3.2 / .146)
    for i in range(n):
        b.box(.2, D + i * 3.2 / n + .003, -.078, 7.2, D + (i + 1) * 3.2 / n - .003, -.05, "bretter_boden")
    b.box(.2, D + 3.2, G, 7.2, D + 3.5, -.18, "bretter_boden")
    H.w(to_mesh(b, "aussen", .004))
    # Schaukelgerüst mit Rutsche und Sandkasten im Garten
    b = MeshBuilder()
    sx, sy, g0 = 8.6, D + 6.2, GELAENDE
    for x in (sx - 1.5, sx + 1.5):
        for q in (-1, 1):
            b.tube([(x, sy + q * .95, g0 - .1), (x, sy, g0 + 2.25)], .05, "kiefer", 10)
    b.tube([(sx - 1.75, sy, g0 + 2.25), (sx + 1.75, sy, g0 + 2.25)], .06, "kiefer", 12)
    for a in ((1.6, 12.4), (1.6, 14.2)):
        b.box(a[0], D + a[1] - 9.2 + 1.6, g0 - .1, a[0] + 1.8, D + a[1] - 9.2 + 1.72, g0 + .22, "kiefer")
    for x in (1.6, 3.28):
        b.box(x, D + 4.8, g0 - .1, x + .12, D + 6.72, g0 + .22, "kiefer")
    b.box(1.7, D + 4.9, g0 - .1, 3.3, D + 6.6, g0 + .12, "sand")
    H.w(to_mesh(b, "spielplatz", .003))
    for x in (sx - .7, sx + .7):
        H.put(piece("gartenschaukel", lambda: mo.rope_swing(1.76), .002), x, sy, g0 + 2.2, 0, move=("pendel", 30))
    # Leisten
    b = MeshBuilder()
    DO = dict(wohnen=[("O", 1.0, 2.1), ("O", 6.4, 8.5), ("N", .9, 4.3)], buero=[("W", 1.98, 2.98)], kueche=[("W", 6.4, 8.5), ("N", 5.4, 6.6)])
    for k, g in DO.items():
        h.room_trim(b, *R[k], 0, C1, g, .05)
    H.z(to_mesh(b, "leisten"))
    # Einrichtung
    k = Ort(H, w1, 8.55, 0, -HALF)
    kitchen_run(H, k, "lack_salbei", "eiche", "fliesen")
    H.props += [["electric_stove", *[round(v, 3) for v in k.at(1.5, -.30)], -90, {}], ["brass_pot_01", *[round(v, 3) for v in k.at(1.45, -.28, .865)], 0, dict(mass=1.2, scale=.8)],
                ["vintage_electric_kettle", *[round(v, 3) for v in k.at(.75, -.3, .905)], 40, dict(mass=1.0)]]
    mo.set_fridge(H, 5.75 + 1.35, 6.03, 0, math.pi, "emaille_mint")
    H.w(piece("esstisch_wh", lambda: mo.table(1.5, .85, .75, "eiche", "lack_weiss"), .003), 7.4, 7.55, 0)
    for x, y, d in ((7.0, 8.15, 0), (7.8, 8.15, 0), (7.0, 6.95, 180), (7.8, 6.95, 180)):
        H.p("painted_wooden_chair_01", x, y, 0, d + 4, mass=4.0)
    H.p("wooden_bowl_01", 7.4, 7.55, .752, mass=.5)
    H.p("bananas", 7.4, 7.55, .80, 30, solid=False)
    H.lamp("hanging_industrial_lamp", 7.4, 7.5, C1, 1.4, 6.5, 1.2)
    H.p("sofa_03", .92, 4.5, 0, 90)
    H.p("throw_pillows_01", .98, 3.9, .46, 80, only=["pillow01"], mass=.4, scale=.8)
    H.p("modern_coffee_table_01", 2.3, 4.5, .012, 90)
    H.p("modern_arm_chair_01", 3.5, 5.6, .012, -130)
    H.p("drawer_cabinet", 4.62, 4.4, 0, -90)
    H.p("television_02", 4.60, 4.4, .79, -90, scale=1.2)
    H.p("wooden_bookshelf_worn", 3.7, .60, 0, 180)
    H.p("buecher", 3.7, .60, 0, 180, seed=8)
    H.p("pachira_aquatica_01", .85, 8.2, .30, 0, only=["_bark_d", "_leaves_d"], scale=.9, solid=False)
    H.p("planter_pot_clay", .85, 8.2, 0, 0, scale=1.15)
    H.p("potted_plant_02", .75, .85, 0, 0)
    H.p("football", 3.2, 7.4, .12, 0, only=["inflated"], mass=.4)
    for i, n in enumerate(("hanging_picture_frame_01", "hanging_picture_frame_02", "hanging_picture_frame_03")):
        H.p(n, .36, 3.8 + i * .7, 1.7, 90, mode="wall")
    H.rugs.append([1.3, 3.2, 4.0, 5.8, "teppich", 0])
    H.lamp("ceiling_fan", 2.6, 4.6, C1, 1.6, 7.5, .5)
    H.p("wooden_stool_01", 5.35, .75, 0, 0, mass=3.0)
    H.p("rubber_boots", 6.65, .62, 0, 160, solid=False)
    H.p("ornate_mirror_01", 5.02, 1.9, 1.7, 90, mode="wall")
    H.lamp("modern_ceiling_lamp_01", 6.0, 1.6, C1, 1.0, 5.0)
    bath(H, R["wc"], 0, (9.3, 1.88, 0), (8.2, 1.88, 0))
    H.lamp("modern_ceiling_lamp_01", 8.6, 1.1, C1, .8, 4.0)
    H.p("metal_office_desk", 9.35, 3.6, 0, -90)
    H.p("classic_laptop", 9.4, 3.6, .78, -90)
    H.p("SchoolChair_01", 8.45, 3.6, 0, 90, mass=4.0)
    H.p("steel_frame_shelves_01", 8.6, 5.55, 0, 0, scale=.1)
    H.p("cardboard_box_01", 8.3, 5.55, .642, 5, scale=.7)
    H.p("vintage_radio_transceiver", 8.85, 5.55, .642, 0, solid=False)
    H.lamp("modern_ceiling_lamp_01", 8.5, 3.8, C1, 1.1, 5.5)
    # oben
    H.w(piece("bett_eltern_wh", lambda: mo.bed(1.7, 2.0, "eiche", "stoff_leinen", "stoff_weiss", 1.0, 4), .003), w0, 4.6, Z1, HALF)
    for y in (3.4, 5.8):
        H.p("ClassicNightstand_01", .64, y, Z1, 90)
    H.p("desk_lamp_arm_01", .64, 3.4, Z1 + .7, 90, scale=.6)
    H.p("chinese_cabinet", 4.55, 4.7, Z1, -90, scale=.85)
    H.p("Rockingchair_01", 3.9, 7.3, Z1, 200)
    H.p("vintage_suitcase", 1.1, 7.9, Z1, 60)
    H.rugs.append([1.0, 3.2, 3.6, 6.0, "teppich_rot", Z1])
    H.lamp("modern_ceiling_lamp_01", 2.7, 4.6, C2, 1.3, 6.5)
    H.w(piece("bett_kind_wh", lambda: mo.bed(.95, 1.95, "kiefer", "stoff_sterne", "stoff_weiss", .8, 6, 1), .003), w1, 5.2, Z1, -HALF)
    H.p("painted_wooden_table", 9.68, 1.6, Z1, -90)
    H.p("desk_lamp_arm_01", 9.75, 1.0, Z1 + .965, -90, scale=.6)
    H.p("painted_wooden_chair_02", 8.95, 1.6, Z1, 90, mass=4.0, scale=.8)
    H.p("carved_wooden_elephant", 7.5, 4.6, Z1, 120)
    for x, y in ((8.1, 3.7), (8.5, 3.2), (7.9, 2.9)):
        H.p("klotz", x, y, Z1 + .012, x * 50)
    H.p("rubber_duck_toy", 8.3, 4.1, Z1 + .012, 40, mass=.1)
    H.rugs.append([7.5, 2.4, 9.2, 4.4, "teppich_rot", Z1])
    H.p("bild:kind_1", 7.12, 3.4, Z1 + 1.35, 90, w=.42, h=.30)
    H.p("bild:kind_3", 7.12, 4.0, Z1 + 1.5, 90, w=.42, h=.30)
    H.lamp("modern_ceiling_lamp_01", 8.5, 3.2, C2, 1.2, 6.0)
    bath(H, U["bad"], Z1, (6.2, 6.03, math.pi), (7.6, 6.03, math.pi), (9.0, 7.6, 0))
    H.p("wicker_basket_01", 5.5, 6.5, Z1, 0)
    H.lamp("modern_ceiling_lamp_01", 7.4, 6.9, C2 - .0, 1.0, 5.5)
    H.lamp("modern_ceiling_lamp_01", 6.0, 2.0, C2, .9, 5.0)
    H.rooms = dict({k: v + [0, C1] for k, v in R.items()}, **{k: v + [Z1, C2] for k, v in U.items()})
    H.finish()
    H.size = dict(W=W, D=D, top=ZE + D / 2)
    return H


# ---- Haus 2: weißes Flachdachhaus -----------------------------------------------------------------------------
def flachdach():
    H = Haus("flachdach", "lack_anthrazit")
    W, D, Z1 = 14.0, 10.0, 3.15
    C1, C2, T1, T2 = 2.78, Z1 + 2.65, 3.45, Z1 + 3.15         # Decken, Oberkanten Attika
    out = "putz_neu_weiss"
    b, G = MeshBuilder(), GELAENDE - .3
    b.box(.02, .02, G, W - .02, D - .02, -.02, "stein_grau")
    FI = lambda u, w, z, hh, t=.5: op(u, w, z, hh, "fest", teil=t)
    # Straßenseite: Garage, Eingang in Holz, Gästezimmer, Büro/Bad
    wall(H, b, (0, 0), (4.0, 0), -.02, T1, [op(2.05, 3.0, -.26 + .28, 2.35, "tor", m="lack_anthrazit")], out)
    wall(H, b, (4.0, 0), (7.45, 0), -.02, T2, [op(2.72, 1.45, .02, 2.45, "haustuer", t="eiche_dunkel"), FI(1.0, .5, .3, 2.1, .99), FI(1.7, 2.4, Z1 + .75, 1.5, .4)], "kiefer")
    wall(H, b, (7.45, 0), (11.0, 0), -.02, T2, [FI(1.7, 2.2, .75, 1.55, .35), FI(1.7, 2.4, Z1 + .75, 1.5, .6)], out)
    wall(H, b, (11.0, 0), (W, 0), -.02, T1, [FI(1.3, 1.6, 1.55, .75)], out)
    wall(H, b, (W, 0), (W, D), -.02, T1, [FI(4.7, 1.4, .75, 1.55), FI(8.0, 1.8, .3, 2.1)], out)
    wall(H, b, (W, D), (0, D), -.02, T1, [op(3.6, 5.2, .02, 2.5, "schiebe", lauf=2), op(9.3, 3.6, .02, 2.5, "schiebe", lauf=0), FI(12.6, .8, .6, 1.9, .99)], out)
    wall(H, b, (0, D), (0, 0), -.02, T1, [FI(2.2, 1.4, .75, 1.55), FI(6.8, 1.2, 1.6, .7)], out)
    op_ = [(2.72 + 4 - .725, 0, 2.72 + 4 + .725, 2.47), (4.75, .28, 5.25, 2.38), (4.5, Z1 + .73, 6.9, Z1 + 2.23)]
    latten(b, 4.0, 7.45, -.02, T2, [(q[0] - .03, q[1] - .03, q[2] + .03, q[3] + .03) for q in op_] , 0, ("laerche", "laerche", "laerche_hell", "laerche_dunkel"))
    for q in op_:                                              # Leibungsrahmen aus Aluminium vor der Schalung
        frame_rect(b, q[0] - .034, q[1] - .034, q[2] + .034, q[3] + .034, .034, -.045, .02, "lack_anthrazit")
    # Obergeschosswürfel x 4,0..11,0, y 0..7,0
    wall(H, b, (11.0, 0), (11.0, 7.0), Z1 - .01, T2, [op(2.4, 2.4, .01, 2.35, "schiebe", lauf=0)], out)
    wall(H, b, (11.0, 7.0), (4.0, 7.0), Z1 - .01, T2, [FI(1.9, 2.6, .55, 1.7), FI(5.3, 1.8, .9, 1.3)], out)
    wall(H, b, (4.0, 7.0), (4.0, 0), Z1 - .01, T2, [FI(5.6, 1.2, .9, 1.3)], out)
    zi = C1 + .02
    # Innenwände EG: Flurzone x 4,12..7,4 mit Treppe links, Durchgang rechts
    wall(H, b, (4.0, 5.92), (4.0, A), 0, zi, [op(5.92 - 1.5, .9, 0, 2.05, "innen", deg=-88)], "putz_neu_grau", "wand_weiss", -I)
    wall(H, b, (7.4, A), (7.4, 5.92), 0, zi, [op(1.5 - A, .85, 0, 2.05, "innen", deg=-88)], "wand_blau", "wand_weiss", -I)
    wall(H, b, (A, 5.92), (W - A, 5.92), 0, zi, [op(6.76 - A, 1.1, 0, 2.3, "frei"), op(12.2 - A, .85, 0, 2.05, "innen", deg=88)], "wand_weiss", "wand_weiss", I)
    wall(H, b, (10.6, A), (10.6, 5.92), 0, zi, [op(2.3 - A, .85, 0, 2.05, "innen", deg=-88)], "wand_weiss", "wand_blau", -I)
    wall(H, b, (10.72, 3.3), (W - A, 3.3), 0, zi, [], "wand_weiss", "wand_weiss", I)
    # Innenwände OG
    wall(H, b, (7.4, A), (7.4, 7.0 - A), Z1, C2 + .02, [op(1.5 - A, .85, 0, 2.05, "innen", deg=-88)], "wand_eltern", "wand_weiss", -I)
    wall(H, b, (4.36, 5.92), (7.4, 5.92), Z1, C2 + .02, [], "wand_weiss", "wand_weiss", I)
    R = dict(garage=[A, A, 4.0 - .12 + .0, 5.92], flur=[4.0, A, 7.4, 5.92], gast=[7.52, A, 10.6, 5.92], bad=[10.72, A, W - A, 3.3], buero=[10.72, 3.42, W - A, 5.92], wohnen=[A, 6.04, W - A, D - A])
    for k, m in dict(garage="boden_beton", flur="boden_terrazzo", gast="dielen_hell", bad="boden_beton", buero="dielen_hell", wohnen="boden_beton").items():
        plate(b, R[k], 0, m)
    b.box(6.2, 5.8, -.012, 7.32, 6.1, 0, "boden_beton")
    yt = 2.9
    for r in ([A, A, 4.12, D - A], [4.12, A, 7.4, yt], [6.3, yt, 7.4, 5.92], [7.4, A, W - A, D - A], [4.12, 5.92, 7.4, D - A]):
        b.box(r[0], r[1], C1, r[2], r[3], Z1 - .015, "decke")
    U = dict(galerie=[4.36, A, 7.4, yt], schlafen=[7.52, A, 11.0 - A, 7.0 - A])
    plate(b, U["galerie"], Z1, "dielen_hell")
    plate(b, [6.3, yt, 7.4, 5.92], Z1, "dielen_hell")
    plate(b, U["schlafen"], Z1, "dielen_hell")
    b.box(4.36, A, C2, 11.0 - A, 7.0 - A, C2 + .2, "decke")
    b.box(4.2, .2, T2 - .35, 10.8, 6.8, T2 - .25, "kies")
    # Dach des Erdgeschosses und Terrasse
    b.box(.2, .2, Z1 - .06, 3.9, D - .2, Z1 - .01, "kies")
    b.box(3.9, 7.05, Z1 - .06, W - .2, D - .2, Z1 - .01, "kies")
    b.box(11.02, .3, Z1 - .06, W - .3, 7.05, Z1 - .012, "bretter_boden")
    for r in ((0, 0, 4.0, A), (11.0, 0, W, A), (W - A, 0, W, D), (0, D - A, W, D), (0, 0, A, D)):
        b.box(r[0] - .03, r[1] - .03, T1, r[2] + .03 if r[2] == W else r[2], r[3] + .03 if r[3] == D else r[3], T1 + .04, "zink")
    for r in ((4.0, 0, 11.0, A), (4.0, 7.0 - A, 11.0, 7.0), (4.0, 0, 4.0 + A, 7.0), (11.0 - A, 0, 11.0, 7.0)):
        b.box(r[0] - .03, r[1] - .03, T2, r[2] + .03, r[3] + .03, T2 + .04, "zink")
    H.w(to_mesh(b, "mauern"))
    s, ye, zm = h.stairs(4.13, 6.29, yt, 0, Z1, 5.92, True)
    H.z(to_mesh(s, "treppe"))
    H.stairs.append(dict(x0=4.12, x1=6.3, z0=0, z1=Z1, ye=ye, y0=yt, D1=5.92))
    b = MeshBuilder()
    b.add(railing(1.0, .95, fine=False), Matrix.Translation((5.74, yt - .04, Z1)))
    b.add(railing(3.0, .95, fine=False), Matrix.Translation((6.34, (yt + 5.92) / 2, Z1)) @ Matrix.Rotation(HALF, 4, "Z"))
    for x0, y0, x1, y1 in ((11.05, .12, W - .12, .12), (W - .12, .12, W - .12, 7.1), (W - .12, 7.1, 11.05, 7.1)):   # Glasgeländer der Dachterrasse
        n = round(math.dist((x0, y0), (x1, y1)) / 1.2)
        for i in range(n + 1):
            x, y = x0 + (x1 - x0) * i / n, y0 + (y1 - y0) * i / n
            b.box(x - .02, y - .02, Z1 - .02, x + .02, y + .02, Z1 + 1.0, "edelstahl")
        b.box(min(x0, x1) - .008, min(y0, y1) - .008, Z1 + .08, max(x0, x1) + .008, max(y0, y1) + .008, Z1 + .94, "glas")
        b.box(min(x0, x1) - .025, min(y0, y1) - .025, Z1 + 1.0, max(x0, x1) + .025, max(y0, y1) + .025, Z1 + 1.03, "edelstahl")
    H.w(to_mesh(b, "gelaender"))
    b = MeshBuilder()                                         # Vordach, Platten, Terrasse, Pool
    b.box(4.0, -1.5, 2.62, 11.0, .02, 2.80, "putz_neu_weiss")
    b.box(10.75, -1.45, GELAENDE, 10.95, -.0, 2.62, "putz_neu_weiss")
    platten(b, 5.8, -1.6, 7.45, 0, G, -.03, "stein_hell", .8)
    for x in (4.9, 6.6, 8.3, 10.0):                           # Einbauleuchten im Vordach
        b.lathe([(.06, 2.612), (.06, 2.619), (.045, 2.619)], x, -.8, "edelstahl", 18)
        b.lathe([(.001, 2.616), (.045, 2.616)], x, -.8, "opalglas", 18)
    b.box(3.98, -1.53, 2.80, 11.02, .0, 2.835, "zink")
    for x, y, z in ((.10, D + .06, T1), (W + .06, 1.2, T1), (11.06, 6.8, T2)):   # Speier, Wasserfangkasten und Fallrohr
        q = (0, 1) if y > D else (1, 0)
        zu = GELAENDE if z == T1 else Z1 - .02
        b.box(x - .11 + q[0] * .06, y - .11 + q[1] * .06, z - .62, x + .11 + q[0] * .06, y + .11 + q[1] * .06, z - .38, "zink")
        b.box(x - .125 + q[0] * .06, y - .125 + q[1] * .06, z - .39, x + .125 + q[0] * .06, y + .125 + q[1] * .06, z - .365, "zink")
        b.tube([(x + q[0] * .02, y + q[1] * .02, z - .6), (x + q[0] * .02, y + q[1] * .02, zu)], .04, "zink", 12)
        for k in range(1, 4):
            zz = zu + (z - .7 - zu) * k / 4
            b.lathe([(.042, zz - .018), (.049, zz - .018), (.049, zz + .018), (.042, zz + .018)], x + q[0] * .02, y + q[1] * .02, "zink", 12)
    b.box(5.8, -1.95, G, 7.45, -1.6, -.17, "stein_hell")
    b.prism([(-2.2, GELAENDE), (0, -.02), (0, G), (-2.2, G)], [], .45, 3.65, side(), "stein_grau")
    platten(b, 2.0, D, W - .2, D + 3.4, G, -.04, "stein_hell", .8, seed=3)
    x0, y0, x1, y1 = 4.0, D + 4.8, 11.5, D + 8.4
    for r in ((x0 - .5, y0 - .5, x1 + .5, y0), (x0 - .5, y1, x1 + .5, y1 + .5), (x0 - .5, y0, x0, y1), (x1, y0, x1 + .5, y1)):
        platten(b, *r, G, GELAENDE + .06, "stein_hell", .5, seed=4)
    for r in ((x0 - .02, y0, x0, y1), (x1, y0, x1 + .02, y1), (x0, y0 - .02, x1, y0), (x0, y1, x1, y1 + .02)):
        b.box(r[0], r[1], -1.9, r[2], r[3], GELAENDE + .05, "fliesen_bad")
    b.box(x0, y0, -1.95, x1, y1, -1.9, "fliesen_bad")
    b.tube([(x1 - .5, y1 + .35, GELAENDE), (x1 - .5, y1 + .35, .55), (x1 - .5, y1 + .1, .62), (x1 - .5, y1 - .06, .3), (x1 - .5, y1 - .06, -1.2)], .02, "edelstahl", 8)
    b.tube([(x1 - 1.0, y1 + .35, GELAENDE), (x1 - 1.0, y1 + .35, .55), (x1 - 1.0, y1 + .1, .62), (x1 - 1.0, y1 - .06, .3), (x1 - 1.0, y1 - .06, -1.2)], .02, "edelstahl", 8)
    for z in (-.55, -.85, -1.15):
        b.box(x1 - 1.0, y1 - .12, z, x1 - .5, y1 - .02, z + .03, "edelstahl")
    H.w(to_mesh(b, "aussen", .004))
    # Küche als Zeile mit Insel an der Trennwand, Essplatz, Wohnen
    k = Ort(H, 10.5, 6.04, 0, math.pi)
    kitchen_run(H, k, "lack_schwarz", "eiche", "fliesen")
    at = lambda *q: [round(v, 3) for v in k.at(*q)]
    H.props += [["electric_stove", *at(1.5, -.30, 0), 180, {}], ["brass_pot_01", *at(1.45, -.28, .865), 0, dict(mass=1.2, scale=.8)], ["vintage_electric_kettle", *at(.75, -.3, .905), 40, dict(mass=1.0)]]
    H.w(piece("kochinsel", lambda: _island(), .003), 8.2, 8.0, 0)
    for i in range(3):
        H.p("bar_chair_round_01", 8.6 + i * .7, 8.45, 0, i * 30, mass=5.0)
    H.p("wooden_bowl_01", 9.6, 7.75, .94, mass=.5)
    H.p("food_apple_01", 9.6, 7.75, .98, 0, mass=.15, scale=.85)
    H.lamp("hanging_industrial_lamp", 9.3, 7.85, C1, 1.4, 6.5, 1.2)
    H.p("round_wooden_table_02", 12.4, 8.1, 0, 0, scale=1.2)
    for a in range(4):
        H.p("dining_chair_02", 12.4 + .98 * math.cos(a * HALF + .6), 8.1 + .98 * math.sin(a * HALF + .6), 0, round(math.degrees(a * HALF + .6)) - 90, mass=5.0)
    H.p("ceramic_vase_03", 12.4, 8.1, .902, 0, mass=1.0, scale=.7)
    H.lamp("modern_ceiling_lamp_01", 12.4, 8.1, C1, 1.0, 5.5)
    H.p("sofa_02", 3.2, 6.62, .012, 180, scale=1.1)
    H.p("industrial_coffee_table", 3.2, 8.0, .012, 0, scale=.72)
    H.p("mid_century_lounge_chair", 1.25, 8.6, .012, 60)
    H.p("throw_pillows_01", 2.6, 6.70, .50, 170, only=["pillow02"], mass=.4, scale=.8)
    H.p("pachira_aquatica_01", 6.6, 9.0, .30, 0, only=["_bark_d", "_leaves_d"], scale=1.0, solid=False)
    H.p("planter_pot_clay", 6.6, 9.0, 0, 0, scale=1.15)
    H.p("bild:gemaelde_4", 3.2, 6.04, 1.75, 180, w=1.5, h=1.0)
    H.p("steel_frame_shelves_01", .80, 7.3, 0, 90, scale=.1)
    H.p("boombox", .80, 7.3, 1.147, 90, scale=.7, solid=False)
    H.rugs.append([1.6, 6.9, 4.9, 9.3, "teppich_blau", 0])
    H.lamp("modern_ceiling_lamp_01", 3.2, 8.0, C1, 1.4, 7.0)
    # Garage
    H.p("metal_tool_chest", .85, 5.3, 0, 90)
    H.p("steel_frame_shelves_01", 2.4, 5.58, 0, 0, scale=.1)
    H.p("metal_jerrycan", 2.1, 5.58, .642, 10, scale=.7, solid=False)
    H.p("metal_toolbox", 2.75, 5.58, .642, 0, scale=.8, solid=False)
    H.p("wooden_ladder", .55, 3.4, 0, 90, solid=False)
    H.lamp("mounted_fluorescent_lights", 2.1, 3.0, C1, 1.3, 6.5, .3)
    # Flur, Gast, Bad, Büro
    H.p("ClassicConsole_01", 7.16, 4.4, 0, -90)
    H.p("vintage_oil_lamp", 7.18, 4.4, .80, 0, solid=False)
    H.p("ornate_mirror_01", 7.4, 4.4, 1.75, -90, mode="wall")
    H.lamp("modern_ceiling_lamp_01", 5.8, 1.7, C1, 1.1, 6.0)
    H.w(piece("bett_gast_wh", lambda: mo.bed(1.4, 2.0, "eiche", "stoff_ocker", "stoff_weiss", .9, 7), .003), 9.1, 5.92, 0)
    H.p("painted_wooden_nightstand", 10.2, 5.65, 0, 0)
    H.p("hanging_picture_frame_02", 9.1, 5.92, 1.7, 0, mode="wall")
    H.lamp("modern_ceiling_lamp_01", 9.1, 3.0, C1, 1.2, 6.0)
    bath(H, R["bad"], 0, (11.6, 3.29, 0), (12.7, 3.29, 0), (12.4, .85, math.pi))
    H.lamp("modern_ceiling_lamp_01", 12.2, 1.9, C1, 1.0, 5.0)
    H.p("metal_office_desk", 13.2, 4.6, 0, -90)
    H.p("classic_laptop", 13.2, 4.5, .78, -90)
    H.p("GreenChair_01", 12.2, 4.6, 0, 100)
    H.p("wooden_bookshelf_worn", 11.5, 3.66, 0, 180)
    H.p("buecher", 11.5, 3.66, 0, 180, seed=21)
    H.lamp("modern_ceiling_lamp_01", 12.2, 4.7, C1, 1.0, 5.0)
    # oben
    H.w(piece("bett_flach_wh", lambda: mo.bed(1.8, 2.05, "eiche_dunkel", "stoff_weiss", "stoff_leinen", .95, 9), .003), 9.1, 7.0 - A, Z1)
    for x in (7.85, 10.35):
        H.p("side_table_01", x, 6.3, Z1, 0, scale=.8)
    H.p("desk_lamp_arm_01", 10.35, 6.35, Z1 + .44, 180, scale=.6)
    H.p("modern_wooden_cabinet", 7.80, 3.9, Z1, 90)
    H.p("ArmChair_01", 10.0, 4.2, Z1, -110)
    H.rugs.append([7.9, 3.6, 10.3, 5.6, "teppich", Z1])
    H.lamp("modern_ceiling_lamp_01", 9.1, 3.2, C2, 1.3, 6.5)
    H.p("Ottoman_01", 5.6, 1.5, Z1, 0, scale=.8, mass=7.0)
    H.p("potted_plant_01", 4.9, .9, Z1, 0)
    H.lamp("modern_ceiling_lamp_01", 5.9, 1.7, C2, 1.0, 5.5)
    H.rooms = dict({k: v + [0, C1] for k, v in R.items()}, **{k: v + [Z1, C2] for k, v in U.items()})
    H.finish()
    H.size = dict(W=W, D=D, top=T2)
    return H


def _island():
    b = MeshBuilder()
    b.box(.05, -.40, 0, 2.15, .30, .10, "schmiedeeisen")
    b.box(.0, -.45, .10, 2.2, .20, .90, "lack_schwarz")
    for i in range(3):
        b.sweep(rect(i * .73 + .04, .14, (i + 1) * .73 - .03, .86), [(0, -.01), (0, .012), (.015, .012), (.015, -.01)], front(-.45), "lack_schwarz", closed=True)
    b.box(-.04, -.50, .90, 2.24, .62, .94, "eiche")
    return b


def main(out):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    roots, data = [], []
    for fn in (klinker, flachdach):
        H = fn()
        roots.append(H.root)
        print(H.name, sum(sum(len(p.vertices) - 2 for p in o.data.polygons) for o in H.root.children), "Dreiecke", len(H.root.children), "Objekte")
        data.append(dict(name=H.name, **H.size, raeume=H.rooms, treppen=H.stairs, dinge=H.props, lampen=H.lamps, teppiche=H.rugs))
    h.export(roots, os.path.join(out, "wohnhaus.glb"))
    json.dump(data, open(os.path.join(out, "wohnhaus.json"), "w"), ensure_ascii=False, separators=(",", ":"))


if __name__ == "__main__":
    main(sys.argv[1])
