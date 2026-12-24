"""Hochhäuser und Wolkenkratzer: Wohnhochhaus, Kontorhaus, Art-déco-Turm und gedrehter Glasturm.

Aufruf: python hochhaus.py <zielordner>  ->  hochhaus.glb und hochhaus.json
Jedes Geschoss ist ein Netz, das für alle gleichen Geschosse wiederverwendet wird (die Grafikkarte zeichnet es gebündelt).
Begehbar sind je Turm die Eingangshalle und ein oberes Geschoss; der Aufzug verbindet beide (src/aufzug.gd).
Koordinaten: Mitte der Straßenseite bei x = 0, y = 0, Gebäude in +y; z = 0 Fußboden der Halle.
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
import moebel as mo  # noqa: E402
from kit import *  # noqa: E402,F403
from laeden import Ort, desk, kitchen_run  # noqa: E402
from strasse import glass_door  # noqa: E402
from wohnhaus import Haus, bath, op, plate, tiles, wall  # noqa: E402

piece, HALF = h.piece, math.pi / 2


def T(x=0, y=0, z=0, rot=0.0):
    return Matrix.Translation((x, y, z)) @ Matrix.Rotation(rot, 4, "Z")


class Turm(Haus):
    """Zusätzlich zu Haus: Geschossnetze (Name endet auf _schale, ohne Kollision) und Aufzüge."""

    def __init__(self, name, frame="lack_anthrazit"):
        super().__init__(name, frame)
        self.lifts = []

    def shell(self, me, M):
        self.n += 1
        o = bpy.data.objects.new(f"{self.name}_schale_{self.n}", me)
        bpy.context.scene.collection.objects.link(o)
        o.parent = self.root
        o.matrix_local = M


def perimeter(b, poly, pitch, bay, skip=()):
    """Teilt jede Seite des gegen den Uhrzeigersinn laufenden Umrisses in Felder; bay(b, Breite, i, n, Seite) baut bei x 0..Breite, außen = -y."""
    feld = 0
    for s, (p, q) in enumerate(zip(poly, poly[1:] + poly[:1])):
        L = math.dist(p, q)
        n = max(1, round(L / pitch))
        rot = math.atan2(q[1] - p[1], q[0] - p[0])
        for i in range(n):
            if (s, i) in skip:
                continue
            m = MeshBuilder()
            bay(m, L / n, i, n, s)
            m.uv2 = {k: [(feld + i + m.v[a][0] * n / L, m.v[a][2]) for a in f] for k, f in enumerate(m.f) if m.m[k].startswith("raum")}
            b.add(m, T(p[0], p[1], 0, rot) @ T(i * L / n))
        feld += n


def box_poly(x0, y0, x1, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


# ---- Aufzug ----------------------------------------------------------------------------------------------
def cabin():
    """Kabine 1,9 x 1,7 m, Öffnung bei -y, Mitte der Türschwelle im Ursprung."""
    b = MeshBuilder()
    b.box(-.95, .10, -.05, .95, 1.80, 0, "granit")
    b.box(-.95, .10, 2.40, .95, 1.80, 2.46, "lack_weiss")
    for x0, y0, x1, y1 in ((-1.0, .10, -.95, 1.85), (.95, .10, 1.0, 1.85), (-.95, 1.80, .95, 1.85)):
        b.box(x0, y0, -.05, x1, y1, 2.46, "eiche_dunkel")
    b.box(-.70, 1.785, .95, .70, 1.80, 2.15, "spiegel")
    for x0, y0, x1, y1 in ((-.95, .10, -.55, .16), (.55, .10, .95, .16)):
        b.box(x0, y0, 0, x1, y1, 2.40, "edelstahl")
    b.box(-.55, .10, 2.12, .55, .16, 2.40, "edelstahl")
    for p in ([(-.90, .3, .92), (-.90, 1.6, .92)], [(-.7, 1.74, .88), (.7, 1.74, .88)]):
        b.tube(p, .018, "messing", 10)
    b.box(.935, .32, .92, .95, .54, 1.62, "messing")
    for i in range(6):
        for j in range(2):
            m = MeshBuilder()
            m.lathe([(.001, .012), (.014, .012), (.016, .006), (.016, 0)], 0, 0, "leuchtweiss", 12)
            b.add(m, Matrix.Translation((.935, .39 + j * .08, 1.02 + i * .09)) @ Matrix.Rotation(-HALF, 4, "Y"))
    b.box(-.5, .5, 2.385, .5, 1.4, 2.40, "leuchtweiss")
    return b


def lift(H, name, x, y, z, rot, wallmat="marmor"):
    H.w(piece("kabine", cabin, .001), x, y, z, rot)
    M = T(x, y, z, rot)
    b = MeshBuilder()                                         # Einfassung an der Wand
    b.sweep([(.62, 0), (.62, 2.18), (-.62, 2.18), (-.62, 0)], [(-.12, .0), (-.12, .03), (-.03, .05), (.07, .02), (.07, -.12), (-.12, -.12)], front(), "messing")
    b.box(-.16, -.05, 2.36, .16, -.0, 2.54, "lack_schwarz")
    b.box(.86, -.02, 1.02, .98, .0, 1.22, "messing")
    H.w(to_mesh(b, "lifteinfassung", 0), x, y, z, rot)
    for s in (-1, 1):
        o = M @ Matrix.Translation((s * .275, .02, 0))
        q = H.put(piece("lifttuer", _lift_door, .001), *o.translation, rot)
        q.name = f"lifttuer_{name}_{'l' if s < 0 else 'r'}"
    H.lifts.append(dict(name=name, x=x, y=y, z=z, rot=rot))


def _lift_door():
    b = MeshBuilder()
    b.box(-.285, 0, .005, .285, .035, 2.12, "edelstahl")
    for x in (-.14, .14):
        b.box(x - .004, -.003, .1, x + .004, 0, 2.02, "schmiedeeisen")
    return b


def columns(b, pts, z0, z1, r, mat, base="granit"):
    for x, y in pts:
        b.lathe([(r * 1.35, z0), (r * 1.35, z0 + .12), (r * 1.15, z0 + .18), (r, z0 + .24), (r, z1 - .25), (r * 1.25, z1 - .12), (r * 1.25, z1)], x, y, mat, 24)


def _kasten(b, x, y, z, r, nur=0):
    """Blumenkasten mit Hängepflanzen, an der Innenseite der Brüstung."""
    if not nur:                                                # nur > 0: Kasten steht schon, nur bepflanzen
        b.box(x - .40, y - .09, z, x + .40, y + .09, z + .17, "terrakotta")
        b.box(x - .385, y - .075, z + .165, x + .385, y + .075, z + .175, "erde")
    bl = r.choice(("lack_rot", "lack_rosa", "lack_gelb", "lack_weiss"))
    for k in range(46):
        px, py, q, l = x + r.uniform(-.37, .37), y + r.uniform(-.06, .06), r.uniform(0, TAU), r.uniform(.10, .22)
        top = z + .17 + l
        dx, dy = math.cos(q) * l * .8, math.sin(q) * l * .5
        for t_ in (.55, .8, 1.0):                              # Blätter am Stiel
            c = Vector((px + dx * t_, py + dy * t_, z + .17 + l * t_ * (1.25 - .45 * t_)))
            a = q + r.uniform(-1.3, 1.3)
            e, g = Vector((math.cos(a), math.sin(a), r.uniform(-.4, .5))) * .045, Vector((-math.sin(a), math.cos(a), .2)) * .022
            b.face([c, c + e * .5 + g, c + e, c + e * .5 - g], "blatt", sheet=True)
        if k % 3 == 0:
            b.lathe([(.001, top - .02), (.024, top - .005), (.016, top + .014), (.001, top + .016)], px + dx, py + dy, bl, 7)


def _stuhl(b, x, y, rot, m):
    c = MeshBuilder()
    for k in range(5):
        c.box(-.20, -.19 + k * .08, .43, .20, -.13 + k * .08, .447, m)
    for k in range(3):
        c.box(-.20, .20 + k * .02, .58 + k * .09, .20, .215 + k * .02, .64 + k * .09, m)
    for s in (-1, 1):
        c.tube([(s * .21, -.24, .01), (s * .21, .20, .55), (s * .21, .26, .86)], .011, "lack_schwarz", 6)
        c.tube([(s * .19, .24, .01), (s * .19, -.19, .43)], .011, "lack_schwarz", 6)
    b.add(c, T(x, y, .012, rot))


# ---- 1: Wohnhochhaus (16 Geschosse, 47 m) ---------------------------------------------------------------------
def wohnturm():
    H = Turm("wohnturm")
    X, D, FH, N, Z = 13.0, 15.0, 2.95, 16, 3.60
    P = box_poly(-X, 0, X, D)
    def bay(var):
        def f(b, w, i, n, s):
            loggia = s in (0, 2) and (i % 4 in (1, 2))
            t = .30
            r = random.Random(i * 7 + s * 31 + var * 101)
            tafel = lambda m, holes=(): (b.prism(rect(.011, .011, w - .011, FH - .011), holes, 0, -t, front(), m),       # Betontafel, Fugen zum Nachbarn
                                         b.box(0, .028, 0, w, t, FH, "fuge_dunkel") if not holes else [b.box(*q, "fuge_dunkel") for q in ((0, .028, 0, .012, t, FH), (w - .012, .028, 0, w, t, FH), (0, .028, 0, w, t, .012), (0, .028, FH - .012, w, t, FH))])
            if s in (1, 3) and i not in (1, n - 2):            # Giebelseiten geschlossen, mit eingelegten Feldern
                tafel("putz_weiss" if i % 2 else "putz_grau")
                if i % 2 == 0:
                    for k in range(5):
                        x = .32 + k * (w - .64) / 5
                        b.box(x + .03, -.03, .30, x + (w - .64) / 5 - .03, .0, FH - .30, "putz_grau")
                return
            m = "putz_weiss"
            ww, hh, z = (w - .7, 2.25, .12) if loggia else (1.5, 1.45, .90)
            x0, x1 = w / 2 - ww / 2, w / 2 + ww / 2
            tafel(m if not loggia else "putz_grau", [rect(x0, z, x1, z + hh)])
            frame_rect(b, x0, z, x1, z + hh, .055, .12, .20, "lack_weiss")
            b.box(w / 2 - .045, .11, z, w / 2 + .045, .20, z + hh, "lack_weiss")
            for a, c in ((x0 + .055, w / 2 - .045), (w / 2 + .045, x1 - .055)):   # Flügelrahmen mit Dichtung
                frame_rect(b, a, z + .055, c, z + hh - .055, .042, .132, .19, "lack_weiss")
                frame_rect(b, a + .042, z + .097, c - .042, z + hh - .097, .008, .150, .18, "gummi")
            b.tube([(w / 2 + .012, .108, z + hh * .42), (w / 2 + .012, .085, z + hh * .42), (w / 2 + .012, .085, z + hh * .42 + .11)], .009, "edelstahl", 6) if loggia else None
            b.box(x0 + .09, .165, z + .09, x1 - .09, .172, z + hh - .09, "raum_loggia" if loggia else "raum_wohn")
            if not loggia:                                     # Fensterbank aus Blech mit Tropfkante und Bordstücken
                b.prism([(-.075, z - .012), (.12, z + .018), (.12, z + .026), (-.075, z - .004)], [], x0 - .04, x1 + .04, lambda u, v, d: (d, u, v), "zink")
                b.box(x0 - .04, -.077, z - .045, x1 + .04, -.071, z - .004, "zink")
                for x in (x0 - .044, x1 + .038):
                    b.box(x, -.077, z - .03, x + .006, .0, z + .045, "zink")
                b.sweep([(x1 + .10, z - .02), (x1 + .10, z + hh + .10), (x0 - .10, z + hh + .10), (x0 - .10, z - .02)], [(-.10, .0), (-.10, .022), (0, .022), (0, .0)], front(), "putz_grau")
            if loggia:                                         # Balkon mit farbiger Brüstung
                d = 1.45
                b.box(-.02, -d, -.16, w + .02, .02, .0, "stein_hell")
                b.box(-.02, -d + .05, -.172, w + .02, -d + .07, -.16, "fuge_dunkel")          # Tropfkante
                b.box(.0, -d + .10, .0, w, -.01, .012, "boden_terra")
                b.box(-.02, -d - .012, -.035, w + .02, -d + .02, .016, "zink")
                col = ("lack_ocker", "lack_petrol", "lack_wein", "lack_salbei")[(var + i // 4) % 4]
                k_, br = 16, (w - .12) / 16                      # Trapezblech
                for k in range(k_):
                    x = .06 + k * br
                    b.box(x, -d + .035, .10, x + br * .5, -d + .05, .92, col)
                    b.box(x + br * .5, -d + .015, .10, x + br, -d + .03, .92, col)
                    for x_ in (x, x + br * .5):
                        b.box(x_ - .008, -d + .015, .10, x_ + .008, -d + .05, .92, col)
                for h_ in (.095, .915):
                    b.box(.0, -d + .01, h_, w, -d + .06, h_ + .03, "edelstahl")
                b.box(.0, -d, .985, w, -d + .07, 1.03, "edelstahl")
                if i % 4 == 1:
                    b.box(.0, -d + .02, .10, .02, 0, .95, "milchglas")
                    b.box(.0, -d, .985, .05, 0, 1.03, "edelstahl")
                else:                                          # Trennwand zum Nachbarn
                    b.box(w - .035, -d + .06, .10, w - .015, -.03, 2.3, "milchglas")
                    for z_ in (.06, 2.3):
                        b.box(w - .05, -d + .02, z_, w, 0, z_ + .04, "edelstahl")
                    b.tube([(w - .09, -.07, -.16), (w - .09, -.07, FH - .16)], .042, "zink", 10)   # Fallrohr
                for x in (.0, w / 3 - .02, 2 * w / 3 - .02, w - .04):
                    b.box(x, -d + .06, 0, x + .04, -d + .10, 1.0, "edelstahl")
                    b.box(x - .03, -d + .04, .0, x + .07, -d + .14, .018, "edelstahl")
                b.lathe([(.001, FH - .235), (.10, FH - .23), (.12, FH - .20), (.12, FH - .165)], w / 2, -.7, "milchglas", 16)
                k = r.random()
                if k < .62:                                    # Blumenkästen an der Brüstung
                    for x in (w * .28, w * .72) if k < .3 else (w * .28,):
                        _kasten(b, x, -d + .17, .74, r)
                if .25 < k < .8:                               # Klappstuhl und Tisch
                    _stuhl(b, w * .60, -.75, r.uniform(-.5, .5), r.choice(("kiefer", "lack_weiss", "lack_blau")))
                    b.lathe([(.27, .69), (.28, .70), (.28, .715), (.001, .715)], w * .34, -.62, "lack_weiss", 20)
                    b.tube([(w * .34, -.62, .02), (w * .34, -.62, .70)], .018, "lack_weiss", 8)
                    b.lathe([(.19, .012), (.19, .03), (.02, .06)], w * .34, -.62, "lack_weiss", 16)
                    b.lathe([(.05, .715), (.065, .80), (.06, .81)], w * .34 + .1, -.6, "terrakotta", 10)
                if k > .74:                                    # Wäscheständer
                    for y in (-1.05, -.45):
                        b.tube([(w * .22, y, .012), (w * .22, y, .92), (w * .66, y, .92), (w * .66, y, .012)], .010, "edelstahl", 6)
                    for q in range(6):
                        x = w * .25 + q * w * .075
                        b.tube([(x, -1.05, .92), (x, -.45, .92)], .004, "edelstahl", 4)
                        if q % 5 != 2:
                            h_ = r.uniform(.28, .55)
                            b.box(x - .006, -.98 + r.uniform(0, .1), .925 - h_, x + .006, -.52 - r.uniform(0, .12), .93, r.choice(("stoff_weiss", "stoff_blau", "stoff_rot", "stoff_leinen", "stoff_ocker")))
        return f
    mods = []
    for v in range(4):
        b = MeshBuilder()
        perimeter(b, P, 3.25, bay(v))
        b.box(-X + .3, .3, FH - .22, X - .3, D - .3, FH - .02, "decke")
        mods.append(to_mesh(b, f"wohnturm_geschoss_{v}"))
    LIVE = 9                                                  # begehbares Geschoss
    for k in range(N):
        if k != LIVE:
            H.shell(mods[(k * 3 + k // 4) % 4], T(0, 0, Z + k * FH))
    zt = Z + N * FH
    b = MeshBuilder()                                         # Dach
    b.box(-X, 0, zt, X, D, zt + .25, "bitumen")
    for r in ((-X, 0, X, .3), (-X, D - .3, X, D), (-X, 0, -X + .3, D), (X - .3, 0, X, D)):
        b.box(*r[:2], zt, *r[2:], zt + .95, "putz_weiss")
        b.box(r[0] - .03, r[1] - .03, zt + .95, r[2] + .03, r[3] + .03, zt + 1.0, "zink")
    b.box(-4, 4, zt, 3, 10, zt + 3.1, "putz_grau")
    for i in range(3):
        b.box(5 + i * 2.2, 6, zt + .25, 6.6 + i * 2.2, 8, zt + 1.6, "zink")
        b.lathe([(.55, zt + 1.6), (.55, zt + 1.75), (.5, zt + 1.75)], 5.8 + i * 2.2, 7, "lack_schwarz", 18)
    b.tube([(-3, 5, zt + 3), (-3, 5, zt + 9)], .05, "edelstahl", 8)
    # Sockelgeschoss: Halle mit Glasfront in der Mitte, seitlich Lochwände
    wall(H, b, (-X, 0), (-3.3, 0), -.6, Z, [op(1.9 + i * 3.2, 2.0, 2.0, .9, "fest") for i in range(3)], "ziegel_dunkel_a", "wand_weiss", .3)
    wall(H, b, (3.3, 0), (X, 0), -.6, Z, [op(1.4 + i * 3.2, 2.0, 2.0, .9, "fest") for i in range(3)], "ziegel_dunkel_a", "wand_weiss", .3)
    wall(H, b, (X, 0), (X, D), -.6, Z, [], "ziegel_dunkel_a", "wand_weiss", .3)
    wall(H, b, (X, D), (-X, D), -.6, Z, [op(3 + i * 4, 1.4, 2.0, .9, "fest") for i in range(6)], "ziegel_dunkel_a", "wand_weiss", .3)
    wall(H, b, (-X, D), (-X, 0), -.6, Z, [], "ziegel_dunkel_a", "wand_weiss", .3)
    b.box(-X + .3, .3, Z - .25, X - .3, D - .3, Z - .02, "decke")
    b.box(-X + .3, .3, -.3, X - .3, D - .3, -.014, "stein_grau")
    lobby = [-5.0, .3, 5.0, 8.2]
    plate(b, lobby, 0, "boden_terrazzo")
    wall(H, b, (-5.0, 8.2), (-5.0, .3), 0, Z - .02, [], "putz_grau", "wand_gruen", -.12)
    wall(H, b, (5.0, .3), (5.0, 8.2), 0, Z - .02, [], "putz_grau", "wand_weiss", -.12)
    wall(H, b, (-5.0, 8.2), (5.0, 8.2), 0, Z - .02, [op(3.4, 1.1, 0, 2.12, "frei"), op(6.6, 1.1, 0, 2.12, "frei")], "kiefer", "wand_weiss", .12)
    H.w(to_mesh(b, "sockel"))
    glass_entry(H, 6.6, Z - .35, 0, "lack_anthrazit")
    lift(H, "wohnturm_u", -1.6, 8.2, 0, 0)
    lift(H, "blind1", 1.6, 8.2, 0, 0)
    canopy(H, 7.6, 2.6, 3.1, "lack_ocker", "RÉSIDENCE BELLEVUE")
    b = MeshBuilder()                                         # Briefkästen
    for i in range(8):
        for j in range(4):
            b.box(-4.86, 2.0 + i * .34, .75 + j * .30, -4.62, 2.32 + i * .34, 1.03 + j * .30, "edelstahl")
            b.box(-4.622, 2.05 + i * .34, .94 + j * .30, -4.612, 2.27 + i * .34, .965 + j * .30, "lack_schwarz")
    H.w(to_mesh(b, "briefkaesten", .002))
    H.p("painted_wooden_bench", 4.5, 3.4, 0, -90)
    H.p("potted_plant_01", 4.3, 1.2, 0, 0)
    H.p("potted_plant_02", 4.3, 5.9, 0, 40)
    H.p("WetFloorSign_01", -2.8, 5.6, 0, 30, mass=1.2)
    H.p("bild:gemaelde_5", 4.88, 3.4, 1.9, -90, w=1.6, h=1.1)
    for x, y in ((-2, 2.4), (2, 2.4), (0, 6.0)):
        H.lamp("modern_ceiling_lamp_01", x, y, Z - .25, 1.2, 7.0)
    wohnung(H, Z + LIVE * FH, FH, X, D)
    H.finish()
    H.size = dict(W=2 * X, D=D, top=zt, oben=Z + LIVE * FH)
    return H


def glass_entry(H, w, hh, y, m, x=0.0, z=0.0, rot=0.0):
    """Verglaste Front mit zwei Pendelflügeln in der Mitte."""
    def f():
        b = MeshBuilder()
        frame_rect(b, -w / 2, -.02, w / 2, hh, .07, .10, .22, m, .001)
        b.box(-1.16, .10, 0, -1.08, .22, hh, m)
        b.box(1.08, .10, 0, 1.16, .22, hh, m)
        b.box(-w / 2, .10, 2.44, w / 2, .22, 2.52, m)
        for a, c in ((-w / 2 + .06, -1.12), (1.12, w / 2 - .06)):
            n = max(1, round((c - a) / 1.5))
            for i in range(n):
                p = (c - a) / n
                if i:
                    b.box(a + i * p - .025, .12, 0, a + i * p + .025, .20, hh, m)
            b.box(a, .156, .02, c, .164, 2.46, "glas")
            b.box(a, .10, 0, c, .22, .10, m)
        b.box(-w / 2 + .05, .156, 2.5, w / 2 - .05, .164, hh - .04, "glas")
        return b
    H.w(piece(f"glashalle_{w}x{hh:.2f}_{m}", f, .002), x, y, z, rot)
    M = T(x, y, z, rot)
    H.put(piece("hallentuer_l_" + m, lambda: glass_door(1.07, m), .002), *(M @ Matrix.Translation((-1.08, .13, .01))).translation, rot, move=("dreh", 88))
    H.put(piece("hallentuer_r_" + m, lambda: h.mirror(glass_door(1.07, m)), .002), *(M @ Matrix.Translation((1.08, .13, .01))).translation, rot, move=("dreh", -88))


def canopy(H, w, d, z, m, text, font="BebasNeue", tm="leuchtweiss", size=.42):
    b = MeshBuilder()
    b.box(-w / 2, -d, z, w / 2, 0, z + .22, m)
    b.box(-w / 2 + .08, -d + .08, z - .012, w / 2 - .08, -.08, z, "decke")
    for i in range(4):
        x = (i - 1.5) * w / 4.5
        b.lathe([(.001, z - .03), (.09, z - .03), (.10, z - .012)], x, -d / 2, "leuchtweiss", 16)
    H.w(to_mesh(b, "vordach", .006))
    H.z(h.text_mesh(text, size, tm, .03, font), 0, -d + .02, z + .22 + size * .55)


def wohnung(H, z, hh, X, D):
    """Wohnung mit Balkon in der Mitte der Straßenseite (x -6,5..6,5, y 0..8), dahinter Etagenflur und Aufzug."""
    c = z + hh - .27
    b = MeshBuilder()
    t = .30
    # Straßenfront der Etage
    ops = []
    for i in range(8):
        x = 1.625 + i * 3.25
        ops.append(op(x, 2.55, .12, 2.25, "schiebe", lauf=0, m="lack_weiss") if i % 4 in (1, 2) and 2 <= i <= 6 else op(x, 1.5, .9, 1.45, "fenster", m="lack_weiss"))
    wall(H, b, (-X, 0), (X, 0), z, z + hh, ops, "putz_weiss", "wand_weiss", t, "putz_weiss")
    wall(H, b, (X, 0), (X, D), z, z + hh, [], "putz_weiss", "wand_weiss", t)
    wall(H, b, (X, D), (-X, D), z, z + hh, [op(1.625 + i * 3.25, 1.5, .9, 1.45, "fenster", m="lack_weiss") for i in range(8)], "putz_weiss", "wand_weiss", t)
    wall(H, b, (-X, D), (-X, 0), z, z + hh, [], "putz_weiss", "wand_weiss", t)
    b.box(-X + .3, .3, c, X - .3, D - .3, z + hh - .02, "decke")
    b.box(-X, 0, z - .24, X, D, z - .014, "stein_hell")
    # Balkone
    for i in range(8):
        if i % 4 not in (1, 2):
            continue
        x0, w, d = -X + i * 3.25, 3.25, 1.45
        b.box(x0 - .02, -d, z - .16, x0 + w + .02, .02, z - .0, "stein_hell")
        b.box(x0 + .06, -d + .02, z + .10, x0 + w - .06, -d + .05, z + .92, "lack_ocker")
        b.box(x0, -d, z + .96, x0 + w, -d + .07, z + 1.01, "edelstahl")
        a = x0 if i % 4 == 1 else x0 + w - .05
        b.box(a, -d + .02, z + .10, a + .05, 0, z + 1.0, "milchglas")
    # Grundriss: links Schlafen und Bad, Mitte Wohnen, rechts Küche; Flur hinten
    y1, y2 = 7.2, 9.4
    G = 4.55
    wall(H, b, (-X + .3, y1), (X - .3, y1), z, c + .02, [op(X - .3 + 1.2, 1.12, .0, 2.16, "haustuer", t="lack_petrol")], "wand_familie", "wand_weiss", .2)
    wall(H, b, (-3.4, y1), (-3.4, .3), z, c + .02, [op(1.2, .85, 0, 2.05, "innen", deg=-88), op(4.6, .85, 0, 2.05, "innen", deg=88)], "wand_blau", "wand_familie", .12)
    wall(H, b, (-X + .3 + 3.2, 4.6), (-3.4 - .12, 4.6), z, c + .02, [], "wand_blau", "wand_bad", .12)
    wall(H, b, (-9.5, y1), (-9.5, .3), z, c + .02, [], "wand_weiss", "wand_blau", .12)
    wall(H, b, (6.3, .3), (6.3, y1), z, c + .02, [], "wand_weiss", "wand_familie", -.12)
    plate(b, [-3.4, .3, 6.3, y1], z, "parkett")
    plate(b, [-9.5, .3, -3.4, 4.6], z, "parkett")
    plate(b, [-9.5, 4.6, -3.4, y1], z, "boden_bad")
    plate(b, [-X + .3, y1, X - .3, D - .3], z, "boden_terrazzo")
    wall(H, b, (-X + .3, y2), (X - .3, y2), z, c + .02, [op(X - .3 - 1.6, 1.1, 0, 2.12, "frei"), op(X - .3 + 1.6, 1.1, 0, 2.12, "frei")], "wand_weiss", "wand_weiss", .12)
    H.w(to_mesh(b, "wohnung"))
    lift(H, "wohnturm_o", -1.6, y2, z, 0)
    lift(H, "blind2", 1.6, y2, z, 0)
    for x in (-9, -5, 5, 9):                                  # Türen der Nachbarwohnungen
        H.w(piece("nachbartuer", lambda: _shut_door(), .002), x, y1 + .2, z, math.pi)
        H.lamp("modern_ceiling_lamp_01", x, 8.3, c, .8, 5.0) if abs(x) == 5 else None
    k = Ort(H, 6.18, 5.2, z, -HALF)
    kitchen_run(H, k, "lack_kueche", "eiche", "fliesen_gruen")
    H.props += [["electric_stove", *[round(v, 3) for v in k.at(1.5, -.30)], -90, {}], ["brass_pot_01", *[round(v, 3) for v in k.at(1.45, -.28, .865)], 0, dict(mass=1.2, scale=.8)],
                ["vintage_electric_kettle", *[round(v, 3) for v in k.at(.75, -.3, .905)], 40, dict(mass=1.0)]]
    H.w(piece("esstisch_hh", lambda: mo.table(1.5, .85, .75, "eiche", "schmiedeeisen", True), .003), 3.6, 4.4, z, HALF)
    for x, y, d in ((2.9, 4.0, 90), (2.9, 4.8, 90), (4.3, 4.0, -90), (4.3, 4.8, -90)):
        H.p("SchoolChair_01", x, y, z, d, mass=4.0)
    H.p("ceramic_vase_03", 3.6, 4.4, z + .752, 0, mass=1.0, scale=.6)
    H.lamp("hanging_industrial_lamp", 3.6, 4.4, c, 1.3, 6.0, 1.2)
    H.p("sofa_02", -.4, 5.55 + 1.05, z, 0, scale=1.1)
    H.p("coffee_table_round_01", -.4, 5.2, z + .012, 0, scale=.8)
    H.p("drawer_cabinet", -3.08, 3.4 - 1.9, z, 90)
    H.p("television_02", -3.06, 1.5, z + .79, 90, scale=1.2)
    H.p("modern_arm_chair_01", 1.6, 5.4, z + .012, -60)
    H.p("potted_plant_01", 5.6, .9, z, 0)
    H.p("bild:gemaelde_3", -.4, y1, z + 1.75, 0, w=1.3, h=.9)
    H.rugs.append([-1.8, 4.0, 1.0, 6.2, "teppich_blau", z])
    H.lamp("modern_ceiling_lamp_01", -.4, 4.4, c, 1.3, 7.0)
    H.w(piece("bett_hh", lambda: mo.bed(1.6, 2.0, "eiche", "stoff_ocker", "stoff_weiss", .95, 11), .003), -9.38, 2.6, z, HALF)
    H.p("ClassicNightstand_01", -9.1, 1.4, z, 90)
    H.p("desk_lamp_arm_01", -9.1, 1.4, z + .7, 90, scale=.6)
    H.p("painted_wooden_cabinet_02", -5.4, 4.24, z, 0, scale=.85)
    H.lamp("modern_ceiling_lamp_01", -6.4, 2.4, c, 1.2, 6.0)
    bath(H, None, z, (-4.6, y1 - .01, 0), (-5.8, y1 - .01, 0), (-8.3, y1 - .48, 0))
    H.lamp("modern_ceiling_lamp_01", -6.0, 5.9, c, 1.0, 5.0)
    for x, w, m, top in ((-1.625, 1.5, "vorhang_b", 2.5), (1.625, 1.5, "vorhang_b", 2.5), (4.875, 2.35, "vorhang_b", 2.5), (-4.875, 2.35, "vorhang_c", 2.5)):
        H.w(piece(f"schals_{m}_{w}", lambda: h.curtain_set(w, 2.46, m, 3, w < 2), 0), x, t + .13, z + top, math.pi)
        if w < 2:
            H.w(piece(f"heizkoerper_{w:.1f}", lambda: h.radiator(1.3, .55), 0), x, t + .175, z, math.pi)
    for i, x in enumerate((3.3, 4.75)):
        H.p("wooden_bookshelf_worn", x, y1 - .36, z, 0)
        H.p("buecher", x, y1 - .36, z, 0, seed=70 + i)
    H.rugs.append([2.4, 3.1, 4.8, 5.7, "teppich", z])
    H.p("potted_plant_02", -2.9, .85, z, 0)
    H.p("Ottoman_01", .9, 4.4, z + .012, 20, scale=.9)
    H.p("bild:gemaelde_1", -3.34, 2.9, z + 1.6, 90, w=.8, h=.6)
    H.p("round_wooden_table_02", 4.0, -.75, z, 0, scale=.7)
    H.p("metal_stool_02", 4.9, -.7, z, 30, mass=3.0)
    H.p("potted_plant_04", 4.0, -.75, z + .53, 0, scale=.8, mass=.8)


def _shut_door():
    b = MeshBuilder()
    b.add(h.door_frame(1.0, 2.12, .02), Matrix.Translation((0, 0, 0)))
    b.add(panel_door(.92, 2.07, "lack_petrol", (.24, .56), t=.03), Matrix.Translation((-.46, -.01, .01)))
    return b


# ---- 2: Kontorhaus (20 Geschosse, 78 m) -------------------------------------------------------------------------
def kontor():
    H = Turm("kontor", "lack_schwarz")
    X, D, FH, Z = 14.4, 22.0, 3.55, 6.4
    def bay(arch=False, ornament=0):
        def f(b, w, i, n, s):
            p, t, S = .42, .34, "stein_hell_alt"
            top = FH - .32
            b.box(-p, -.16, 0, p, t, FH, "ziegel_rot_a")
            for x in (-p, p - .11):                            # Rollschichten an den Pfeilerkanten
                b.box(x, -.185, 0, x + .11, -.16, FH, "ziegel_rot_a")
            b.box(-.10, -.24, 0, .10, -.16, FH, S)
            for x in (-.10, .06):
                b.box(x, -.265, 0, x + .04, -.24, FH, S)
            b.box(-.24, -.22, top + .02, .24, -.16, FH - .02, S)   # Pfeilerkopf in Deckenhöhe
            b.box(-.30, -.25, FH - .09, .30, -.16, FH - .02, S)
            b.box(p, 0, 0, w - p, t, .62, "ziegel_rot_a")
            b.prism([(-.10, .62), (t, .66), (t, .78), (-.02, .78), (-.10, .74)], [], p, w - p, lambda u, v, d: (d, u, v), S)   # Sohlbank mit Gefälle
            if ornament:
                b.sweep(rect(p + .2, .12, w - p - .2, .50), [(0, -.01), (0, .05), (.05, .03), (.05, -.01)], front(), S, closed=True)
                q = MeshBuilder()                              # Raute mit Rosette im Brüstungsfeld
                q.prism([(-.17, 0), (0, -.13), (.17, 0), (0, .13)], [], .035, 0, front(), S)
                q.lathe([(.001, .02), (.05, .018), (.065, 0)], 0, 0, S, 16)
                for x in (w / 2 - .75, w / 2, w / 2 + .75):
                    m_ = MeshBuilder()
                    m_.prism([(-.17, 0), (0, -.13), (.17, 0), (0, .13)], [], .035, 0, front(), S)
                    m_.prism([(.06 * math.cos(TAU * k / 14), .06 * math.sin(TAU * k / 14)) for k in range(14)], [], .055, .034, front(), S)
                    b.add(m_, Matrix.Translation((x, 0, .31)))
            else:
                for x in (w / 2 - .9, w / 2, w / 2 + .9):         # Zierverband: vorstehende Köpfe
                    for k in range(5):
                        b.box(x - .06 + (k - 2) * .13, -.022, .20 + abs(k - 2) * .07, x + .05 + (k - 2) * .13, .0, .265 + abs(k - 2) * .07, "ziegel_rot_a")
            b.box(p, -.02, top, w - p, t, FH, S if ornament else "ziegel_rot_a")
            b.box(p, -.055, FH - .07, w - p, -.02, FH, S)
            if ornament:
                for k in range(11):                            # Zahnschnitt
                    x = p + .06 + k * (w - 2 * p - .2) / 10.5
                    b.box(x, -.05, FH - .13, x + .10, -.02, FH - .07, S)
            m = (w - 2 * p) / 3
            for k in range(3):
                x = p + k * m
                frame_rect(b, x + .015, .78, x + m - .015, top, .05, .12, .24, "lack_schwarz")
                if k:
                    b.box(x - .03, .06, .78, x + .03, .22, top, "lack_schwarz")          # Gusseisenpfosten
                    b.box(x - .012, .045, .78, x + .012, .06, top, "lack_schwarz")
                b.box(x + .04, .11, 2.28, x + m - .04, .24, 2.35, "lack_schwarz")         # Kämpfer
                for z0, z1 in ((.83, 1.56), (1.56, 2.28)):          # Schiebefenster, untere Hälfte innen
                    frame_rect(b, x + .065, z0, x + m - .065, z1, .035, .15 + (.03 if z0 < 1 else 0), .185 + (.03 if z0 < 1 else 0), "lack_schwarz")
                b.box(x + m / 2 - .009, .155, 2.35, x + m / 2 + .009, .19, top - .05, "lack_schwarz")
                b.box(x + .05, .205, .80, x + m - .05, .212, top - .04, "raum_kontor")
        return f
    lower, upper = box_poly(-X, 0, X, D), box_poly(-X + 3.6, 3.6, X - 3.6, D - 3.6)
    for k in range(14):
        me = piece(f"kontor_unten_{k % 3}", lambda: _ring(lower, 3.6, bay(ornament=(k % 3) == 0), FH, X - .4, .4, D - .4), 0)
        if k != 11:
            H.shell(me, T(0, 0, Z + k * FH))
    zs = Z + 14 * FH
    for k in range(5):
        H.shell(piece(f"kontor_oben_{k % 2}", lambda: _ring(upper, 3.6, bay(ornament=k % 2), FH, X - 4, 4, D - 4), 0), T(0, 0, zs + .9 + k * FH))
    zt = zs + .9 + 5 * FH
    b = MeshBuilder()
    for P, z, hh, d in ((lower, Z - .5, .6, .45), (lower, zs - .1, 1.0, .75), (upper, zt - .1, 1.2, .8)):   # Gesimse
        b.sweep(P, [(-q, p) for p, q in p_cornice(hh, d)][::-1], plan(z), "stein_hell_alt", closed=True)
    b.box(-X + .1, .1, zs, X - .1, D - .1, zs + .5, "bitumen")
    b.box(-X + 3.7, 3.7, zt, X - 3.7, D - 3.7, zt + .6, "bitumen")
    for x in range(-12, 13, 4):                               # Vasen auf der Brüstung
        for y in (.3, D - .3):
            b.lathe([(.22, zs + .9), (.28, zs + 1.0), (.12, zs + 1.15), (.32, zs + 1.6), (.36, zs + 1.75), (.22, zs + 1.8)], x, y, "stein_hell_alt", 14)
    b.lathe([(1.9, zt + 3.4), (1.9, zt + 6.6)], 4, 10, "kantholz", 24)                          # Wasserbehälter
    b.lathe([(2.1, zt + 6.6), (.05, zt + 8.0)], 4, 10, "zink", 24)
    b.lathe([(.05, zt + 3.4), (1.9, zt + 3.4)], 4, 10, "kantholz", 24)
    for z in (3.6, 4.4, 5.4, 6.3):
        b.lathe([(1.9, zt + z), (1.93, zt + z), (1.93, zt + z + .06), (1.9, zt + z + .06)], 4, 10, "schmiedeeisen", 24)
    for x, y in ((2.8, 8.8), (5.2, 8.8), (2.8, 11.2), (5.2, 11.2)):
        b.tube([(x, y, zt + .5), (x, y, zt + 3.5)], .09, "schmiedeeisen", 8)
    b.box(-6, 8, zt, -1, 14, zt + 3.4, "ziegel_rot_a")
    b.sweep(box_poly(-6, 8, -1, 14), [(-q, p) for p, q in p_cornice(.4, .3)][::-1], plan(zt + 3.2), "stein_hell", closed=True)
    # Halle
    t = .5
    sockel_ops = lambda L: [op(2.4 + i * 3.6, 2.2, .9, 4.0, "fest", teil=.99) for i in range(int((L - 1.5) / 3.6))]
    for p, q in (((-X, 0), (-2.4, 0)), ((2.4, 0), (X, 0)), ((X, 0), (X, D)), ((X, D), (-X, D)), ((-X, D), (-X, 0))):
        wall(H, b, p, q, -.6, Z, sockel_ops(math.dist(p, q)), "sandstein_a", "wand_salon", t)
    wall(H, b, (-2.4, 0), (2.4, 0), 4.6, Z, [], "sandstein_a", "wand_salon", t)
    b.box(-X + t, t, Z - .35, X - t, D - t, Z - .02, "decke")
    b.box(-X + t, t, -.4, X - t, D - t, -.014, "stein_grau")
    lob = [-8.0, t, 8.0, 12.0]
    plate(b, lob, 0, "boden_schach")
    wall(H, b, (-8, 12), (-8, t), 0, Z - .02, [], "marmor", "wand_salon", -.2)
    wall(H, b, (8, t), (8, 12), 0, Z - .02, [], "marmor", "wand_salon", -.2)
    wall(H, b, (-8, 12), (8, 12), 0, Z - .02, [op(8 + x, 1.1, 0, 2.12, "frei") for x in (-4.2, -1.4, 1.4, 4.2)], "marmor", "wand_salon", .2)
    columns(b, [(x, y) for x in (-4.6, 4.6) for y in (3.4, 7.6)], 0, Z - .35, .34, "marmor")
    b.sweep(rect(-7.8, t, 7.8, 12), [(q, p) for p, q in p_crown(.4, .4)], plan(Z - .35), "stuck_innen", closed=True)
    for p, q in ((((-X, 0), (-3.7, 0))), ((3.7, 0), (X, 0)), ((X, 0), (X, D)), ((X, D), (-X, D)), ((-X, D), (-X, 0))):    # Granitsockel und Gurt
        L = math.dist(p, q)
        m = MeshBuilder()
        m.box(-.07, -.07, -.6, L + .07, .02, .62, "granit_alt")
        m.box(-.09, -.10, .62, L + .09, .02, .70, "granit_alt")
        m.sweep([(L + .1, 5.05), (-.1, 5.05)], [(-a_, c_) for a_, c_ in p_cornice(.26, .16)] + [(-.26, 0)], front(), "stein_hell_alt") if L < 1 else m.box(-.06, -.08, 5.08, L + .06, .02, 5.30, "stein_hell_alt")
        b.add(m, T(p[0], p[1], 0, math.atan2(q[1] - p[1], q[0] - p[0])))
    H.w(to_mesh(b, "sockel", 0))
    b = MeshBuilder()                                         # Portal
    for s in (-1, 1):
        b.box(s * 3.1 - .45, -.7, -.3, s * 3.1 + .45, .02, 4.4, "granit_alt")
        b.box(s * 3.1 - .55, -.8, 4.4, s * 3.1 + .55, .02, 4.75, "stein_hell_alt")
    b.box(-3.7, -.8, 4.75, 3.7, .02, 5.65, "stein_hell_alt")
    b.sweep([(3.7, 5.6), (-3.7, 5.6)], [(-p, q + .75) for p, q in p_cornice(.45, .35)] + [(-.45, .0), (0, .0)], front(), "stein_hell_alt")
    b.box(-3.6, -1.6, -.6, 3.6, 0, -.02, "granit")
    b.box(-3.9, -2.0, -.6, 3.9, -1.6, -.16, "granit")
    H.w(to_mesh(b, "portal", .01))
    H.z(h.text_mesh("KONTORHAUS MERCURE", .44, "schriftgold", .03, "Cinzel"), 0, -.82, 5.18)
    glass_entry(H, 4.8, 4.55, .1, "messing")
    for x, n in ((-4.2, "blind3"), (-1.4, "kontor_u"), (1.4, "blind4"), (4.2, "blind5")):
        lift(H, n, x, 12.0, 0, 0)
    o = Ort(H, 5.0, 8.0 - .0, 0, 0)
    H.w(piece("pfoertner", lambda: desk(2.6, .7, 1.10, "eiche_dunkel", "marmor"), .003), 6.9, 6.8, 0, -HALF)
    H.p("vintage_oil_lamp", 6.55, 6.3, 1.14, 0, solid=False)
    H.p("office_notepads", 6.55, 5.4, 1.14, -80, only=["_yellow_pad"], solid=False)
    H.p("wall_clock", 0, 12.0, 3.4, 0, mode="wall", scale=1.8)
    H.p("Sofa_01", -7.2, 3.4, 0, 90, scale=1.2)
    H.p("Sofa_01", -7.2, 7.4, 0, 90, scale=1.2)
    H.p("coffee_table_round_01", -5.9, 5.4, 0, 0, scale=.8)
    H.p("potted_plant_01", -7.1, 5.4, 0, 0)
    H.p("potted_plant_01", 7.2, 1.5, 0, 90)
    H.p("marble_bust_01", 7.2, 10.8, .0, -90)
    H.p("bild:gemaelde_1", -7.8, 5.4, 2.6, 90, w=2.4, h=1.6)
    H.lamps += [["Chandelier_03", 0, 6.0, Z - .35, 2.6, 11.0, 1.25], ["Chandelier_03", 0, 2.6, Z - .35, 1.8, 8.0, 1.25], ["Chandelier_03", 0, 9.8, Z - .35, 1.8, 8.0, 1.25]]
    buero(H, Z + 11 * FH, FH, X, D, bay())
    H.finish()
    H.size = dict(W=2 * X, D=D, top=zt, oben=Z + 11 * FH)
    return H


def _ring(P, pitch, bay, FH, x, y0, y1):
    b = MeshBuilder()
    perimeter(b, P, pitch, bay)
    b.box(-x, y0, FH - .3, x, y1, FH - .02, "decke")
    return b


def swap(b, old, new):
    b.m = [new if m == old else m for m in b.m]


def buero(H, z, FH, X, D, bay):
    """Redaktion im 12. Stock: Großraum an der Straße, Aufzugkern dahinter, Chefzimmer rechts."""
    b, m = MeshBuilder(), MeshBuilder()
    def live(b_, w, i, n, s):
        q = MeshBuilder()
        bay(q, w, i, n, s)
        keep = [k for k, f in enumerate(q.f) if q.m[k] not in ("wand_dunkel",)]
        q.f, q.s, q.m = [q.f[k] for k in keep], [q.s[k] for k in keep], ["glas" if q.m[k] == "fensterglas" else q.m[k] for k in keep]
        q.sheets = set()
        b_.add(q)
        for z0, z1 in ((0, .78), (FH - .34, FH)):             # Innenseite verputzt
            b_.box(0, .34, z0, w, .36, z1, "wand_weiss")
        for x0, x1 in ((0, .44), (w - .44, w)):
            b_.box(x0, .34, 0, x1, .36, FH, "wand_weiss")
        b_.box(.42, .24, .76, w - .42, .42, .79, "eiche")
    perimeter(m, box_poly(-X, 0, X, D), 3.6, live)
    b.add(m, T(0, 0, z))
    c = z + FH - .32
    b.box(-X + .36, .36, c, X - .36, D - .36, z + FH - .02, "decke")
    b.box(-X + .3, .3, z - .3, X - .3, D - .3, z - .014, "stein_grau")
    plate(b, [-X + .36, .36, X - .36, D - .36], z, "dielen")
    wall(H, b, (-X + .36, 10.0), (X - .36, 10.0), z, c + .02, [op(X - .36 + x, 1.1, 0, 2.12, "frei") for x in (-4.2, -1.4, 1.4, 4.2)], "ziegel_rot", "wand_weiss", .2)
    wall(H, b, (8.0, .36), (8.0, 10.0), z, c + .02, [op(6.4, .95, 0, 2.1, "innen", deg=-88), op(2.8, 3.6, .9, 1.7, "fest", m="lack_schwarz", bank=False)], "wand_gruen", "wand_weiss", -.12)
    H.w(to_mesh(b, "redaktion"))
    for x, n in ((-4.2, "blind6"), (-1.4, "kontor_o"), (1.4, "blind7"), (4.2, "blind8")):
        lift(H, n, x, 10.0, z, 0)
    r = random.Random(4)
    for i, x in enumerate((-11.6, -7.6, -3.6, .4, 4.4)):
        for j, y in enumerate((2.2, 5.4)):
            H.p("metal_office_desk", x, y, z, 180 if j else 0)
            s = -1 if j else 1
            H.p(("SchoolChair_01", "GreenChair_01")[(i + j) % 2], x + .1, y - s * .85, z, 180 if s > 0 else 0, **(dict(mass=4.0) if (i + j) % 2 == 0 else {}))
            H.p(("classic_laptop", "vintage_radio_transceiver", "classic_laptop")[(i + j) % 3], x + .25, y, z + .78, 0 if j else 180, solid=False)
            H.p("office_notepads", x - .45, y, z + .78, r.uniform(0, 90), only=[("_yellow_pad", "_note_stack", "_a4_a")[(i * 2 + j) % 3]], solid=False)
            if (i + j) % 2:
                H.p("desk_lamp_arm_01", x + .65, y + s * .15, z + .78, 0 if s > 0 else 180, scale=.6)
            if (i * j + i) % 3 == 0:
                H.p("tea_set_01", x - .15, y - s * .2, z + .78, 0, only=["cup_small_01"], mass=.25)
    for i in range(3):
        H.p("wooden_bookshelf_worn", -13.0 + i * 1.5, 9.76, z, 0)
        H.p("buecher", -13.0 + i * 1.5, 9.76, z, 0, seed=40 + i)
        H.lamp("hanging_industrial_lamp", -11 + i * 6, 3.8, c, 1.7, 9.0, 1.4)
    H.p("wall_clock", 0, 10.0, z + 2.8, 0, mode="wall", scale=1.3)
    H.p("potted_plant_01", 6.9, 9.3, z, 0)
    H.p("potted_plant_02", -13.4, .9, z, 0)
    H.p("cardboard_box_01", 6.6, 1.1, z, 20, mass=2.0)
    H.lamp("modern_ceiling_lamp_01", 0, 8.4, c, 1.2, 7.0)
    # Chefzimmer
    H.w(piece("cheftisch", lambda: desk(2.2, .95, .76, "eiche_dunkel", "eiche_dunkel", False), .003), 10.0, 5.6, z)
    H.p("ArmChair_01", 11.1, 6.9, z, 0, scale=.9)
    H.p("vintage_oil_lamp", 11.9, 5.1, z + .80, 0, solid=False)
    H.p("classic_laptop", 11.0, 5.2, z + .80, 0, solid=False)
    H.p("chinese_cabinet", 9.6, 9.6, z, 0)
    H.p("vintage_grandfather_clock_01", 13.6, 9.6, z, 0)
    H.p("Sofa_01", 10.4, 1.4 + .0, z, 180, scale=1.2)
    H.p("bild:gemaelde_2", 11.6, 10.0, z + 1.9, 0, w=1.5, h=1.0)
    H.rugs.append([9.2, 2.6, 13.2, 6.8, "teppich", z])
    H.lamp("modern_ceiling_lamp_01", 11.0, 4.6, c, 1.5, 7.5)


# ---- 3: Art-déco-Wolkenkratzer (212 m mit Spitze) ------------------------------------------------------------------
def deco():
    H = Turm("deco", "messing")
    FH, Z = 3.9, 9.0
    CY = 20.0
    def bay(mid):
        def f(b, w, i, n, s):
            p, S, B, h_ = .55, "stein_hell_alt", "messing_alt", 1.15
            for z0, z1 in ((.012, FH / 2 - .006), (FH / 2 + .006, FH)):                   # Pfeiler aus Werkstücken mit Lagerfugen
                b.box(-p, -.42, z0, p, .3, z1, S)
                b.prism([(-.18, -.42), (-.10, -.52), (0, -.58), (.10, -.52), (.18, -.42)], [], z0, z1, plan(), S)
                for x in (-.46, .34):
                    b.box(x, -.47, z0, x + .12, -.42, z1, S)
            b.box(-p + .02, -.40, 0, p - .02, .29, FH, "fuge_dunkel")
            b.box(p, .02, 0, w - p, .3, h_, "lack_petrol")
            b.box(p, -.02, h_ - .09, w - p, .10, h_, B)
            b.box(p, -.02, 0, w - p, .06, .06, B)
            c0, c1 = p, w - p
            for g0, g1 in ((c0, w / 2 - .09), (w / 2 + .09, c1)):                         # Sonnenfächer in jedem halben Brüstungsfeld
                c, z_ = (g0 + g1) / 2, .09
                for k in range(9):
                    q = math.pi * (k + 1) / 10
                    r0, r1 = .20, min(.92, (g1 - g0) / 2 / max(abs(math.cos(q)), .01) - .03) if k != 4 else .92
                    r1 = min(r1, (h_ - .15) / math.sin(q))
                    dq = .055
                    b.prism([(c - r0 * math.cos(q - dq), z_ + r0 * math.sin(q - dq)), (c - r1 * math.cos(q - dq * .9), z_ + r1 * math.sin(q - dq * .9)), (c - (r1 + .02) * math.cos(q), z_ + (r1 + .02) * math.sin(q)), (c - r1 * math.cos(q + dq * .9), z_ + r1 * math.sin(q + dq * .9)), (c - r0 * math.cos(q + dq), z_ + r0 * math.sin(q + dq))][::-1], [], .035 if k % 2 else .02, -.03, front(), B)
                b.prism([(c + .16 * math.cos(math.pi * k / 12), z_ + .16 * math.sin(math.pi * k / 12)) for k in range(13)], [], .05, -.03, front(), B)
            b.box(w / 2 - .09, -.12, 0, w / 2 + .09, .3, FH, S)
            b.box(w / 2 - .035, -.16, 0, w / 2 + .035, -.12, FH, B)
            for a, c in ((p, w / 2 - .09), (w / 2 + .09, w - p)):
                frame_rect(b, a, h_, c, FH, .06, .09, .2, "lack_anthrazit")
                b.box(a, .08, 2.95, c, .2, 3.02, "lack_anthrazit")
                for z0, z1 in ((h_ + .06, 2.06), (2.06, 2.95)):
                    frame_rect(b, a + .06, z0, c - .06, z1, .035, .10 + (.025 if z0 < 2 else 0), .14 + (.025 if z0 < 2 else 0), "lack_anthrazit")
                b.box(a, .17, h_, c, .177, FH, "raum_deco")
        return f
    # Stufen: (halbe Breite x, halbe Tiefe y, Geschosse)
    steps = [(18.0, 18.0, 14), (14.4, 14.4, 14), (10.8, 10.8, 13), (7.2, 7.2, 5)]
    z = Z
    b = MeshBuilder()
    P0 = lambda a, e: box_poly(-a, CY - e, a, CY + e)
    for j, (a, e, n) in enumerate(steps):
        me = piece(f"deco_{j}", lambda: _solid_ring(P0(a, e), 3.6, bay(j), FH, a, e, CY), 0)
        for k in range(n):
            H.shell(me, T(0, 0, z + k * FH))
        z += n * FH
        a2 = steps[j + 1][0] if j + 1 < len(steps) else 4.6
        # Zinnenkranz mit aufsteigenden Pfeilerköpfen
        for (p, q) in zip(P0(a, e), P0(a, e)[1:] + P0(a, e)[:1]):
            L = math.dist(p, q)
            rot = math.atan2(q[1] - p[1], q[0] - p[0])
            m = MeshBuilder()
            nn = round(L / 3.6)
            m.box(-.3, -.30, 0, L + .3, .4, 1.3, "stein_hell_alt")
            for i in range(nn + 1):
                x = i * L / nn
                hh = 2.2 + 1.8 * (1 - abs(i / nn - .5) * 2)
                m.box(x - .55, -.45, 0, x + .55, .45, hh, "stein_hell_alt")
                m.prism([(x - .55, hh), (x + .55, hh), (x, hh + .9)], [], .45, -.45, front(), "messing" if j == 3 else "stein_hell_alt")
            b.add(m, T(p[0], p[1], z, rot))
        b.box(-a + .2, CY - e + .2, z - .05, a - .2, CY + e - .2, z + .35, "bitumen")
    # Krone: gestaffelte Bögen und Spitze
    for i in range(5):
        a, hh = 5.6 - i * 1.0, 3.6
        zz = z + i * hh
        b.box(-a, CY - a, zz, a, CY + a, zz + hh, "stein_hell_alt")
        for s in range(4):
            m = MeshBuilder()
            for r_, mat, d in ((a * .82, "messing", .16), (a * .66, "turmglas", .20)):
                pts = [(-r_, .3), (r_, .3)] + [(r_ * math.cos(math.pi * k / 16), .3 + (hh - .5) * r_ / a / .82 * math.sin(math.pi * k / 16)) for k in range(1, 16)]
                m.prism(pts, [], d, -.05, front(), mat)
            b.add(m, T(0, CY, zz, s * HALF) @ T(0, -a, 0))
        b.box(-a - .15, CY - a - .15, zz + hh - .25, a + .15, CY + a + .15, zz + hh, "messing")
    zz = z + 5 * 3.6
    b.lathe([(1.5, zz), (1.2, zz + 2), (.75, zz + 7), (.35, zz + 15), (.10, zz + 24), (.001, zz + 25)], 0, CY, "edelstahl", 16)
    for q in (3, 6, 10):
        b.lathe([(1.35 - q * .07, zz + q), (1.6 - q * .08, zz + q + .1), (1.35 - q * .07, zz + q + .3)], 0, CY, "messing", 16)
    H.shell(to_mesh(b, "deco_krone"), T())
    top = zz + 25
    # Sockel mit Halle
    b = MeshBuilder()
    a, t = 18.0, .6
    y0, y1 = CY - a, CY + a
    ops = [op(3.6 + i * 3.6, 2.0, 1.0, 5.6, "fest", teil=.99, m="messing") for i in range(3)]
    wall(H, b, (-a, y0), (-3.6, y0), -.6, Z, ops, "quader_hell_a", "marmor", t)
    wall(H, b, (3.6, y0), (a, y0), -.6, Z, ops, "quader_hell_a", "marmor", t)
    wall(H, b, (-3.6, y0), (3.6, y0), 7.0, Z, [], "quader_hell_a", "marmor", t)
    for p, q in (((a, y0), (a, y1)), ((a, y1), (-a, y1)), ((-a, y1), (-a, y0))):
        wall(H, b, p, q, -.6, Z, [op(3.6 + i * 3.6, 2.0, 1.0, 5.6, "fest", teil=.99, m="messing") for i in range(9)], "quader_hell_a", "marmor", t)
    for u, w in ((-a - .1, -3.6), (3.6, a + .1)):
        b.box(u, y0 - .1, -.6, w, y0 + .02, .8, "granit_alt")
    b.box(-a + t, y0 + t, Z - .4, a - t, y1 - t, Z - .02, "decke")
    b.box(-a + t, y0 + t, -.4, a - t, y1 - t, -.014, "stein_grau")
    L0, L1 = y0 + t, y0 + 17.0
    plate(b, [-9, L0, 9, L1], 0, "marmor_dunkel")
    for i in range(8):                                        # Strahlenmuster im Boden
        q = i * math.pi / 8 + math.pi / 16
        for s in (-1, 1):
            c_, s_ = math.cos(q), math.sin(q)
            m = MeshBuilder()
            m.box(1.0, -.06, .0, 5.4, .06, .004, "messing")
            b.add(m, T(0, (L0 + L1) / 2, 0, q + (0 if s > 0 else math.pi)))
    wall(H, b, (-9, L1), (-9, L0), 0, Z - .02, [], "marmor", "wand_salon", -.3)
    wall(H, b, (9, L0), (9, L1), 0, Z - .02, [], "marmor", "wand_salon", -.3)
    wall(H, b, (-9, L1), (9, L1), 0, Z - .02, [op(9 + x, 1.1, 0, 2.12, "frei") for x in (-5.4, -1.8, 1.8, 5.4)], "marmor_dunkel", "wand_salon", .3)
    for x in (-7.0, 7.0):
        for y in (L0 + 3.0, L0 + 8.2, L0 + 13.4):
            for r_, z0, z1 in ((.62, 0, .5), (.5, .5, Z - 2.0), (.62, Z - 2.0, Z - 1.6), (.8, Z - 1.6, Z - 1.2), (1.0, Z - 1.2, Z - .4)):
                m = MeshBuilder()
                m.box(-r_, -r_, z0, r_, r_, z1, "marmor_dunkel" if z1 < 7.5 else "messing")
                b.add(m, T(x, y))
            for s in range(4):
                m = MeshBuilder()
                m.box(-.09, -.56, .5, .09, -.50, Z - 2.0, "messing")
                b.add(m, T(x, y, 0, s * HALF))
    H.w(to_mesh(b, "sockel", 0))
    b = MeshBuilder()                                         # Portal mit Strahlen
    for i in range(4):
        w = 3.6 + i * .55
        for s in (-1, 1):
            b.box(min(s * w, s * (w + .55)), y0 - .9 + i * .22, -.3, max(s * w, s * (w + .55)), y0 + .02, 8.2 + i * .45, "granit_alt" if i % 2 else "stein_hell_alt")
        b.box(-w - .55, y0 - .9 + i * .22, 7.0 + i * .5, w + .55, y0 + .02, 7.5 + i * .5, "messing" if i == 0 else "stein_hell_alt")
    for i in range(13):
        q = math.pi * (i + 1) / 14
        m = MeshBuilder()
        m.prism([(-.02, .7), (.02, .7), (.10, 3.0), (-.10, 3.0)], [], .10, 0, front(), "messing")
        b.add(m, Matrix.Translation((0, y0 - .50, 8.6)) @ Matrix.Rotation(HALF - q, 4, "Y"))
    b.box(-5.6, y0 - .55, 8.2, 5.6, y0, 12.6, "stein_hell_alt")
    b.box(-6, y0 - 2.2, -.6, 6, y0, -.02, "granit")
    b.box(-6.4, y0 - 2.6, -.6, 6.4, y0 - 2.2, -.16, "granit")
    H.w(to_mesh(b, "portal", .01))
    H.z(h.text_mesh("TOUR ÉTOILE", .62, "schriftgold", .05, "Limelight"), 0, y0 - .93, 7.25)
    glass_entry(H, 7.2, 6.9, y0 + .1, "messing")
    for x, n in ((-5.4, "blind9"), (-1.8, "deco_u"), (1.8, "blind10"), (5.4, "blind11")):
        lift(H, n, x, L1, 0, 0)
    H.w(piece("deco_theke", lambda: desk(4.2, .8, 1.12, "marmor_dunkel", "marmor"), .004), -2.1, L0 + 11.5, 0)
    H.p("antique_ceramic_vase_01", 1.6, L0 + 11.1, 1.16, 0, mass=1.5)
    H.p("vintage_oil_lamp", -1.7, L0 + 11.1, 1.16, 0, solid=False)
    for s in (-1, 1):
        H.p("Sofa_01", s * 8.2, L0 + 5.6, 0, 90 * -s, scale=1.25)
        H.p("Sofa_01", s * 8.2, L0 + 10.8, 0, 90 * -s, scale=1.25)
        H.p("potted_plant_01", s * 8.0, L0 + 1.0, 0, 0, scale=1.4)
        H.lamps += [["Chandelier_03", s * 3.4, L0 + 5.6, Z - .4, 3.0, 13.0, 1.5], ["Chandelier_03", s * 3.4, L0 + 11.0, Z - .4, 2.4, 11.0, 1.5]]
    H.p("horse_statue_01", 0, L0 + 11.1, 1.16, 90, scale=2.0, solid=False)
    H.p("wall_clock", 0, L1, 4.2, 0, mode="wall", scale=2.4)
    # Dachterrasse mit Bar auf der dritten Stufe
    z3 = Z + (14 + 14) * FH + .35
    e1, e2 = 14.4, 10.8
    b = MeshBuilder()
    plate(b, [-e1 + .4, CY - e1 + .4, e1 - .4, CY - e2 - .3], z3, "bretter_boden", .2)
    # Aufzughaus auf der Terrasse
    ya, yc = CY - e2 - 2.42, CY - e2 - .3
    wall(H, b, (-1.0, ya), (-1.0, yc), z3, z3 + 3.0, [op(1.06, 1.1, 0, 2.12, "frei")], "stein_hell", "stein_hell", .12)
    b.box(-3.15, ya - .12, z3, -1.0, ya, z3 + 3.0, "stein_hell")
    b.box(-3.15, ya, z3, -3.0, yc, z3 + 3.0, "stein_hell")
    b.box(-3.3, ya - .27, z3 + 3.0, -.85, yc, z3 + 3.2, "messing")
    yb = CY - e1 + .55
    b.box(-e1 + .5, yb - .01, z3 + .9, e1 - .5, yb + .01, z3 + 1.5, "glas")
    H.w(to_mesh(b, "dachterrasse"))
    lift(H, "deco_o", -1.0, CY - e2 - 1.36, z3, HALF)
    o = Ort(H, 4.2, CY - e2 - 1.3, z3, 0)
    o.fix(piece("dachbar", lambda: desk(4.0, .65, 1.10, "lack_petrol", "marmor"), .003))
    for i in range(4):
        o.p("bar_chair_round_01", .5 + i * 1.0, -1.15, 0, i * 30, mass=5.0)
    for i, q in enumerate(("bordeaux", "champagne", "alsace")):
        o.p("wine_bottles_01", 2.8 + i * .16, -.3, 1.14, i * 60, only=[q], mass=1.2)
    o.p("brass_goblets", 1.2, -.3, 1.14, 0, solid=False)
    for i, x in enumerate((-10.8, -8.2, -5.6)):
        H.p("round_wooden_table_02", x, CY - e2 - 2.0, z3, 0)
        for s in (-1, 1):
            H.p("dining_chair_02", x + s * .64, CY - e2 - 2.0, z3, -90 * s, mass=5.0)
        H.p("potted_plant_04", x, CY - e2 - 2.0, z3 + .752, i * 50, scale=.8, mass=.8)
    for x in (-12.6, 12.6, 2.6):
        H.p("potted_plant_01", x, CY - e2 - 1.0, z3, x * 9, scale=1.2)
    H.finish()
    H.size = dict(W=2 * a, D=CY + a, top=top, oben=z3)
    return H


def _solid_ring(P, pitch, bay, FH, a, e, cy):
    b = MeshBuilder()
    perimeter(b, P, pitch, bay)
    b.box(-a + .25, cy - e + .25, 0, a - .25, cy + e - .25, .3, "wand_dunkel")
    return b


# ---- 4: Gedrehter Glasturm (258 m) ---------------------------------------------------------------------------------
def glas():
    H = Turm("glas", "edelstahl")
    FH, Z, R, CY, NF = 3.9, 10.0, 17.0, 20.0, 62
    def outline(r, n=48, e=3.2):
        return [(math.copysign(abs(math.cos(q)) ** (2 / e), math.cos(q)) * r, math.copysign(abs(math.sin(q)) ** (2 / e), math.sin(q)) * r) for q in [TAU * i / n for i in range(n)]]
    def floor(glass, live=False):
        b = MeshBuilder()
        P = outline(R)
        def bay(m, w, i, n, s):
            m.box(0, -.22, FH - .10, w, .30, FH, "edelstahl")                 # Sonnenschutz in Deckenhöhe
            m.box(0, -.24, FH - .115, w, -.20, FH + .015, "edelstahl")
            m.box(0, -.02, FH - .30, w, .30, FH - .10, "lack_anthrazit")
            raum = glass != "glas"
            m.box(0, 0, 0, w, .04, FH - .3, glass)
            if raum:
                m.box(0, -.012, 0, w, .02, .34, "turmglas")                   # Brüstungsstreifen aus emailliertem Glas
                m.box(0, -.035, .34, w, .02, .385, "lack_anthrazit")
            m.box(0, -.035, FH - .345, w, .02, FH - .30, "lack_anthrazit")
            m.box(-.03, -.10, 0, .03, .06, FH - .3, "lack_anthrazit")
            m.box(-.012, -.30, 0, .012, -.10, FH - .10, "edelstahl")               # Glasschwert mit Klemmen
            for z_ in (.5, 1.9, 3.1):
                m.box(-.022, -.16, z_, .022, -.08, z_ + .10, "edelstahl")
            if s % 8 == 0:
                m.box(-.16, -.34, 0, .16, .1, FH, "lack_weiss")
        perimeter(b, P, 99, bay)
        if live:
            b.prism(P, [], 0, -.02, plan(), "boden_terrazzo")
            b.prism(P, [], FH - .02, FH - .30, plan(), "decke")
        else:
            b.prism([(x * .97, y * .97) for x, y in P], [], FH - .3, FH - .02, plan(), "wand_dunkel")
        return b
    std, open_ = to_mesh(floor("raum_glas"), "glas_geschoss"), to_mesh(floor("glas", True), "glas_aussicht")
    f = lambda k: (math.radians(1.45 * k), 1.0 - .34 * (k / NF) ** 1.7)
    LIVE = 58
    for k in range(NF):
        q, s = f(k)
        if k != LIVE:
            H.shell(std, T(0, CY, Z + k * FH, q) @ Matrix.Diagonal((s, s, 1, 1)))
    q, s = f(LIVE)
    zl = Z + LIVE * FH
    M = T(0, CY, zl, q) @ Matrix.Diagonal((s, s, 1, 1))
    H.solid.append((open_, M))
    q, s = f(NF)
    zt = Z + NF * FH
    b = MeshBuilder()                                         # Krone: Lamellenkranz, schräg ansteigend
    P = outline(R * s)
    for i, (x, y) in enumerate(P):
        hh = 7.0 + 5.0 * math.cos(TAU * i / len(P))
        m = MeshBuilder()
        m.box(-.10, -.25, 0, .10, .25, hh, "edelstahl")
        b.add(m, T(x, y, 0, TAU * i / len(P)))
    b.prism([(x * .96, y * .96) for x, y in P], [], 0, .5, plan(), "bitumen")
    b.lathe([(4.0, .5), (4.0, 4.0), (.01, 4.2)], 0, 0, "lack_anthrazit", 32)
    b.tube([(0, 0, 4), (0, 0, 22)], .22, "lack_weiss", 10)
    b.lathe([(.001, 22), (.30, 22.1), (.30, 22.5), (.001, 22.6)], 0, 0, "leuchtrot", 12)
    H.shell(to_mesh(b, "glas_krone"), T(0, CY, zt, q))
    # Halle: 10 m hoch, rundum Glas, innerer Kern
    b = MeshBuilder()
    P = outline(R, 48)
    P2 = [(x, y + CY) for x, y in P]
    def entry(m, w, i, n, s):
        m.box(0, 0, Z - .6, w, .3, Z, "edelstahl")
        m.box(-.06, -.2, 2.5 if s == 36 else 0, .06, .10, Z - .6, "lack_weiss" if s % 4 == 0 else "lack_anthrazit")
        if s not in (35, 36):
            m.box(0, .02, 0, w, .035, Z - .6, "glas")
            m.box(0, -.02, -.3, w, .10, .12, "edelstahl")
        else:
            m.box(0, .02, 2.55, w, .035, Z - .6, "glas")
            m.box(0, -.04, 2.44, w, .10, 2.56, "edelstahl")
    perimeter(b, P2, 99, entry)
    b.prism(P2, [], Z - .3, Z - .02, plan(), "decke")
    b.prism(P2, [], -.4, -.0, plan(), "boden_terrazzo")
    ey = CY + P[36][1]
    b.box(-5, ey - 3.0, -.6, 5, ey + .3, -.02, "stein_hell")
    b.box(-5.4, ey - 3.4, -.6, 5.4, ey - 3.0, -.16, "stein_hell")
    core = lambda z0, z1, mat: (wall(H, b, (-4.6, CY - 4.2), (4.6, CY - 4.2), z0, z1, [op(4.6 + x, 1.1, 0, 2.12, "frei") for x in (-2.8, 0, 2.8)], mat, "wand_weiss", .2),
                                wall(H, b, (4.6, CY - 4.2), (4.6, CY + 4.2), z0, z1, [], mat, "wand_weiss", .2),
                                wall(H, b, (4.6, CY + 4.2), (-4.6, CY + 4.2), z0, z1, [], mat, "wand_weiss", .2),
                                wall(H, b, (-4.6, CY + 4.2), (-4.6, CY - 4.2), z0, z1, [], mat, "wand_weiss", .2))
    core(0, Z - .3, "eiche")
    core(zl, zl + FH - .3, "eiche")
    columns(b, [(10.5 * math.cos(a), CY + 10.5 * math.sin(a)) for a in [TAU * (i + .5) / 8 for i in range(8)]], 0, Z - .3, .42, "stein_hell")
    H.w(to_mesh(b, "halle", 0))
    H.z(h.text_mesh("SPIRALE", .95, "leuchtweiss", .06, "BebasNeue"), 0, ey - .24, Z - .35)
    p36, p35 = P[36], P[35]
    w = math.dist(P[35], P[37])
    M = T(0, ey, 0)
    H.put(piece("hallentuer_l_lack_anthrazit", lambda: glass_door(1.07, "lack_anthrazit"), .002), -1.10, ey + .06, .01, 0, move=("dreh", 88))
    H.put(piece("hallentuer_r_lack_anthrazit", lambda: h.mirror(glass_door(1.07, "lack_anthrazit")), .002), 1.10, ey + .06, .01, 0, move=("dreh", -88))
    b = MeshBuilder()
    for s in (-1, 1):
        x1 = P[37][0] if s > 0 else P[35][0]
        b.box(min(s * 1.11, x1), ey + .09, 0, max(s * 1.11, x1), ey + .10, 2.45, "glas")
        b.box(s * 1.13 - .03, ey + .04, 0, s * 1.13 + .03, ey + .14, 2.45, "lack_anthrazit")
    H.w(to_mesh(b, "eingang"))
    for x, a, c in ((-2.8, "blind12", "blind13"), (0, "glas_u", "glas_o"), (2.8, "blind14", "blind15")):
        lift(H, a, x, CY - 4.2, 0, 0)
        lift(H, c, x, CY - 4.2, zl, 0)
    H.w(piece("glas_theke", lambda: desk(3.6, .8, 1.05, "lack_weiss", "eiche", False), .004), 5.6, CY - 8.6, 0, -.5)
    for x, y, d in ((-8.0, CY - 8.6, 40), (-9.6, CY - 5.0, 80), (8.6, CY + 3.0, -90), (-8.6, CY + 3.0, 90)):
        H.p("sofa_02", x, y, 0, d, scale=1.1)
    for x, y in ((-7.0, CY - 6.6), (7.0, CY + 3.0), (-7.0, CY + 3.0)):
        H.p("industrial_coffee_table", x, y, 0, 0, scale=.72)
    for a in range(6):
        q = TAU * (a + .25) / 6
        H.p("potted_plant_01", 13.4 * math.cos(q), CY + 13.4 * math.sin(q), 0, a * 60, scale=1.3)
        H.lamp("hanging_industrial_lamp", 7.4 * math.cos(q), CY + 7.4 * math.sin(q), Z - .3, 2.2, 13.0, 1.4)
    # Aussichtsgeschoss
    rr = R * f(LIVE)[1]
    c = zl + FH - .3
    for a in range(8):
        q = TAU * (a + .5) / 8
        x, y = (rr - 1.7) * math.cos(q), CY + (rr - 1.7) * math.sin(q)
        H.p("painted_wooden_bench", x, y, zl, round(-90 - math.degrees(q)) * -1, mass=9.0) if a % 2 else H.p("potted_plant_02", x, y, zl, 0)
        if a % 2 == 0:
            H.lamp("modern_ceiling_lamp_01", 7.0 * math.cos(q), CY + 7.0 * math.sin(q), c, 1.0, 7.0)
    H.w(piece("fernrohr", telescope, .002), -3.0, CY - rr + 1.5, zl, 0)
    H.w(piece("fernrohr", telescope, .002), 3.0, CY - rr + 1.5, zl, 0)
    b = MeshBuilder()                                         # Schutzgeländer
    ring = [(x * f(LIVE)[1] * .945, y * f(LIVE)[1] * .945) for x, y in outline(R, 48)]
    rot = f(LIVE)[0]
    pts = [(x * math.cos(rot) - y * math.sin(rot), CY + x * math.sin(rot) + y * math.cos(rot)) for x, y in ring]
    b.tube([(x, y, zl + 1.05) for x, y in pts + pts[:1]], .025, "edelstahl", 8)
    b.tube([(x, y, zl + .55) for x, y in pts + pts[:1]], .012, "edelstahl", 6)
    for x, y in pts[::2]:
        b.tube([(x, y, zl), (x, y, zl + 1.05)], .018, "edelstahl", 8)
    H.w(to_mesh(b, "gelaender"))
    H.finish()
    H.size = dict(W=2 * R, D=CY + R, top=zt + 22, oben=zl)
    return H


def telescope():
    b = MeshBuilder()
    b.lathe([(.22, 0), (.22, .03), (.06, .08), (.05, .95), (.09, 1.0), (.09, 1.04)], 0, 0, "lack_petrol", 18)
    m = MeshBuilder()
    m.lathe([(.05, -.32), (.06, -.30), (.06, .0), (.085, .02), (.085, .26), (.075, .27), (.001, .26)], 0, 0, "messing", 18)
    b.add(m, Matrix.Translation((0, 0, 1.18)) @ Matrix.Rotation(HALF + .08, 4, "X"))
    b.box(-.05, -.06, 1.02, .05, .06, 1.16, "lack_petrol")
    return b


def main(out):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    roots, data = [], []
    for fn in (wohnturm, kontor, deco, glas):
        H = fn()
        roots.append(H.root)
        meshes = {o.data for o in H.root.children}
        cnt = lambda me: sum(len(p.vertices) - 2 for p in me.polygons)
        print(f"{H.name}: {sum(cnt(o.data) for o in H.root.children)} Dreiecke gezeichnet, {sum(cnt(m) for m in meshes)} gespeichert, {len(H.root.children)} Objekte, Höhe {H.size['top']:.0f} m")
        data.append(dict(name=H.name, **H.size, dinge=H.props, lampen=H.lamps, teppiche=H.rugs, aufzuege=H.lifts))
    h.export(roots, os.path.join(out, "hochhaus.glb"))
    json.dump(data, open(os.path.join(out, "hochhaus.json"), "w"), ensure_ascii=False, separators=(",", ":"))


if __name__ == "__main__":
    main(sys.argv[1])
