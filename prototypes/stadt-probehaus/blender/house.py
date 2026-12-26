"""Setzt aus dem Baukasten Häuser zusammen und exportiert sie als glTF für Godot.

Aufruf: python house.py <zielordner>
Geometrie ohne Bilder: Die Materialien (gleicher Name) liegen in Godot in src/materials.gd.
"""
import json
import math
import os
import random
import sys

import bpy
from mathutils import Matrix

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *  # noqa: E402,F403

T = .42                                   # Außenwand
F = [0.0, 4.2, 7.6, 11.0]                 # Fußboden je Geschoss
TOP = 14.35                               # Oberkante Außenwand
SLAB = .30


class House:
    fern = False

    def __init__(self, name, origin=(0, 0, 0), rot=0.0):
        self.name, self.root = name, bpy.data.objects.new(name, None)
        bpy.context.scene.collection.objects.link(self.root)
        self.root.matrix_world = Matrix.Translation(origin) @ Matrix.Rotation(rot, 4, "Z")
        self.n = 0

    def put(self, mesh, x=0, y=0, z=0, rot=0.0, name=None, move=None):
        """move: ('dreh', Grad offen) oder ('zug', cm nach vorn); Godot liest das aus dem Objektnamen."""
        self.n += 1
        if move:
            name = f"{move[0]}_{'m' if move[1] < 0 else 'p'}{abs(move[1])}_{self.n}_{mesh.name}"
        o = bpy.data.objects.new(name or f"{self.name}_{mesh.name}_{self.n}", mesh)
        bpy.context.scene.collection.objects.link(o)
        o.parent = self.root
        o.matrix_local = Matrix.Translation((x, y, z)) @ Matrix.Rotation(rot, 4, "Z")
        return o


CACHE = {}


def piece(name, fn, bevel=0.003):
    if name not in CACHE:
        CACHE[name] = to_mesh(fn(), name, bevel)
    return CACHE[name]


def openings(axes, balc):
    """Fensteröffnungen je Obergeschoss: (x, breite, unterkante, höhe, tür)."""
    out = []
    for k in (1, 2, 3):
        for i, x in enumerate(axes):
            if i in balc and k < 3:
                out.append((k, x, 1.25, F[k] + .02, 2.72, True))
            else:
                h = 1.95 if k < 3 else 1.75
                out.append((k, x, 1.15, F[k] + .78, h, False))
    return out


def facade(H, W, axes, balc, eg, wall="putz", styles=("giebel", "gesims", "schlicht"), ruf="putz_eg", moving=()):
    """Komplette Straßenfassade. eg: Öffnungen im Erdgeschoss (x0, x1, z0, z1)."""
    ops = openings(axes, balc)
    b = MeshBuilder()
    doors = [(a, c, h) for a, c, z, h in eg if z <= .01]
    b.prism(notched(0, 0, W, F[1], doors), [rect(a, z, c, h) for a, c, z, h in eg if z > .01], 0, -T, front(),
            ruf, "wand_innen", ruf)
    b.prism(rect(0, F[1], W, TOP), [rect(x - w / 2, z, x + w / 2, z + h) for _, x, w, z, h, _ in ops], 0, -T, front(),
            wall, "wand_innen", "stuck")
    H.put(to_mesh(b, H.name + "_wand"))

    b = MeshBuilder()                                         # Rustika im Erdgeschoss
    cuts = sorted((a, c, z, h) for a, c, z, h in eg)
    z, i = .62, 0
    while z < F[1] - .35:
        zz = min(z + .40, F[1] - .30)
        xs, x = [], .0
        for a, c, z0, h in cuts:
            if z0 < zz and h > z + .02:
                xs.append((x, a))
                x = c
        xs.append((x, W))
        for a, c in xs:
            n = max(1, round((c - a) / .95))
            if c - a < .05:
                continue
            p = (c - a) / n
            st = [a] + [a + p * (k + (.5 if i % 2 and n > 1 else 0)) for k in range(0 if i % 2 and n > 1 else 1, n)] + [c]
            for u, v in zip(st, st[1:]):
                b.box(u + (.011 if u > a else 0), -.035, z + .011, v - (.011 if v < c else 0), .01, zz - .011, ruf)
        z, i = zz, i + 1
    H.put(to_mesh(b, H.name + "_rustika", .012))

    b = MeshBuilder()
    x = 0
    for a, c, z0, h in cuts + [(W, W, 0, 1)]:                 # Sockel aus Granit
        if z0 > .7:
            continue
        if a - x > .05:
            b.box(x, -.075, -.2, a, .01, .60, "granit")
            b.sweep([(a, .60), (x, .60)], [(0, -.01), (0, .075), (-.03, .05), (-.03, -.01)], front(), "granit")
        x = c
    b.sweep([(W, F[1] - .30), (0, F[1] - .30)], [(-p, q) for p, q in p_cornice(.32, .22)], front(), "stuck")
    for z, h, d in ((F[2] - .16, .13, .07), (F[3] - .22, .18, .12)):
        b.sweep([(W, z), (0, z)], [(-p, q) for p, q in p_cornice(h, d)], front(), "stuck")
    b.sweep([(W, F[1] + .56), (0, F[1] + .56)], [(-p, q) for p, q in p_cornice(.07, .05)], front(), "stuck")
    # Kranzgesims mit Fries, Zahnschnitt und Konsolen
    b.box(0, -.05, TOP - 1.02, W, .01, TOP - .42, "stuck")
    b.sweep([(W, TOP - 1.06), (0, TOP - 1.06)], [(-p, q) for p, q in p_cornice(.10, .11)], front(), "stuck")
    b.sweep([(W, TOP - .42), (0, TOP - .42)], [(-p, q) for p, q in p_cornice(.42, .62)], front(), "stuck")
    n = int(W / .14)
    for i in range(n):
        x = (i + .5) * W / n
        b.box(x - .042, -.105, TOP - .52, x + .042, .0, TOP - .42, "stuck")
    H.put(to_mesh(b, H.name + "_gesimse", .004))
    kc = piece("kragkonsole", lambda: console(.15, .42, .42))
    n = round(W / .77)
    for i in range(n + 1):
        H.put(kc, .16 + i * (W - .32) / n, -.04, TOP - .43)

    b = MeshBuilder()                                         # Eckquader
    z, i = F[1] + .66, 0
    while z < TOP - 1.2:
        w = .62 if i % 2 else .42
        for a, c in ((0, w), (W - w, W)):
            b.box(a, -.045, z + .01, c, .01, z + .36, "stuck")
        z, i = z + .37, i + 1
    H.put(to_mesh(b, H.name + "_quader", .012))

    for n, (k, x, w, z, h, door) in enumerate(ops):
        key = f"{w}x{h}{'t' if door else ''}"
        st = styles[k - 1]
        put_window(H, w, h, door, x, 0, z, k in moving)
        H.put(piece(f"fasche_{st}_{key}", lambda: surround(w, h, st), .003), x, 0, z)
        if door:
            H.put(piece("balkon", lambda: balcony(2.0, .95), .002) if moving else
                  piece("balkon_fern", lambda: balcony(2.0, .95, False), 0), x, 0, F[k] - .01)
        else:
            H.put(piece(f"sohlbank_{w}", lambda: sill(w)), x, 0, z)
    return ops


def put_window(H, w, h, door, x, y, z, moving, rot=0.0):
    key = f"{w}x{h}{'t' if door else ''}"
    if H.fern:                                               # Nachbarn: ohne Fasen, viermal leichter
        H.put(piece("fensterfern_" + key, lambda: window(w, h, door), 0), x, y, z, rot)
        return
    if not moving:
        H.put(piece("fenster_" + key, lambda: window(w, h, door), .0025), x, y, z, rot)
        return
    H.put(piece("fensterrahmen_" + key, lambda: window(w, h, door, False), .0025), x, y, z, rot)
    M = Matrix.Translation((x, y, z)) @ Matrix.Rotation(rot, 4, "Z")
    for s in (-1, 1):
        p = M @ Matrix.Translation((s * (w / 2 - .055), .162, 0))
        H.put(piece(f"fluegel_{key}_{'l' if s < 0 else 'r'}", lambda: window_leaf(w, h, door, s), .0025), *p.translation, rot,
              move=("dreh", -s * 88))


def roof(H, W, D, dormers, seed=0):
    """Mansarddach mit Schiefer, Gauben, Rinne, Fallrohr und Schornsteinen."""
    b = MeshBuilder()
    z0, z1, run = TOP, TOP + 2.75, .95
    b.prism([(-.02, z0 - .05), (D + .02, z0 - .05), (D - run, z1), (run, z1)], [], 0.0, W, side(), "schiefer")
    b.prism([(run - .08, z1 - .02), (D - run + .08, z1 - .02), (D / 2, z1 + .55)], [], 0.0, W, side(), "bitumen")
    b.sweep([(W, z1 - .06), (0, z1 - .06)], [(0, -.1), (0, .1), (-.05, .12), (-.10, .08), (-.12, -.1)], front(run), "zink")
    b.box(0, -.60, TOP - .015, W, .10, TOP + .012, "zink")    # Blechabdeckung
    r = random.Random(seed)
    for x in (.0, W - .32):                                   # Brandwände
        b.prism([(-.02, z0), (D, z0), (D - run + .1, z1 + .30), (D / 2, z1 + .85), (run - .22, z1 + .30)], [], x, x + .32,
                side(), "ziegel")
        b.prism([(run - .28, z1 + .30), (D / 2, z1 + .85), (D - run + .16, z1 + .30), (D - run + .16, z1 + .36),
                 (D / 2, z1 + .91), (run - .28, z1 + .36)], [], x - .03, x + .35, side(), "zink")
    for x, y in ((W * .3, D * .45), (W * .72, D * .55)):
        b.box(x - .55, y - .3, z1, x + .55, y + .3, z1 + 1.75, "ziegel")
        b.box(x - .62, y - .37, z1 + 1.75, x + .62, y + .37, z1 + 1.87, "stuck")
        for i in (-1, 0, 1):
            b.lathe([(.10, z1 + 1.87), (.12, z1 + 1.92), (.095, z1 + 1.97), (.09, z1 + 2.25), (.11, z1 + 2.28), (.07, z1 + 2.28)],
                    x + i * .34, y, "terrakotta", 14)
    for x in dormers:
        w, h, y0 = 1.5, 2.0, .10
        b.prism(rect(x - w / 2, z0 + .1, x + w / 2, z0 + h), [rect(x - .5, z0 + .42, x + .5, z0 + 1.82)], -y0, -y0 - .12, front(),
                "zink", "zink", "lack_weiss")
        for s in (-1, 1):
            b.box(x + s * (w / 2 - .03) - .03, y0 + .1, z0 + .1, x + s * (w / 2 - .03) + .03, 1.4, z0 + h, "schiefer")
            b.box(x + s * (w / 2 - .11) - .11, y0 - .05, z0 + .1, x + s * (w / 2 - .11) + .11, y0 + .01, z0 + h, "lack_weiss")
        b.sweep([(x + w / 2 + .12, z0 + h), (x - w / 2 - .12, z0 + h)], [(-p, q) for p, q in p_cornice(.16, .22)], front(y0), "lack_weiss")
        b.prism([(x - w / 2 - .1, z0 + h + .15)] + [(x + (w / 2 + .1) * math.cos(a), z0 + h + .15 + .42 * math.sin(a))
                 for a in [math.pi * (1 - i / 14) for i in range(1, 14)]] + [(x + w / 2 + .1, z0 + h + .15)],
                [], -y0 + .14, -1.7, front(), "zink")
        b.box(x - .62, y0 - .12, z0 + .36, x + .62, y0 + .02, z0 + .42, "zink")
    H.put(to_mesh(b, H.name + "_dach", .004))
    for x in dormers:
        H.put(piece("gaubenfenster", lambda: window(1.0, 1.4), .0025), x, -.03, z0 + .42)
        H.put(piece("dunkel_box", lambda: void_box(1.2, 1.6, 1.0)), x, .30, z0 + .35)
    b = MeshBuilder()                                         # Rinne und Fallrohr
    pr = [(.075 * math.cos(math.radians(a)), .075 * math.sin(math.radians(a))) for a in range(180, 361, 20)]
    pr += [(.068 * math.cos(math.radians(a)), .068 * math.sin(math.radians(a))) for a in range(360, 179, -20)]
    b.prism([(-.69 + p[0], TOP + .075 + p[1]) for p in pr], [], 0, W, side(), "zink")
    X = W - .13
    b.tube([(X, -.69, TOP + .02), (X, -.69, TOP - .12), (X, -.52, TOP - .5), (X, -.20, TOP - .95), (X, -.15, TOP - 1.15), (X, -.15, F[1] + .2),
            (X, -.32, F[1] - .02), (X, -.32, F[1] - .2), (X, -.15, F[1] - .5), (X, -.15, .22), (X, -.2, .08), (X, -.3, .04)], .052, "zink", 14)
    for z in (1.6, 3.2, F[1] + 1.4, F[2], F[2] + 1.8, F[3] + 1.0):
        b.lathe([(.053, z - .02), (.06, z - .02), (.06, z + .02), (.053, z + .02)], X, -.15, "zink", 14)
        b.box(X - .012, -.1, z - .012, X + .012, .0, z + .012, "zink")
    H.put(to_mesh(b, H.name + "_rinne"))


def void_box(w, h, d):
    """Nach vorn offene dunkle Kammer hinter Gaubenfenstern."""
    b = MeshBuilder()
    x = w / 2
    for q in ([(-x, d, 0), (x, d, 0), (x, d, h), (-x, d, h)], [(-x, 0, 0), (-x, d, 0), (-x, d, h), (-x, 0, h)],
              [(x, d, 0), (x, 0, 0), (x, 0, h), (x, d, h)], [(-x, 0, 0), (x, 0, 0), (x, d, 0), (-x, d, 0)],
              [(-x, d, h), (x, d, h), (x, 0, h), (-x, 0, h)]):
        b.face(q, "wand_dunkel", sheet=True)
    return b


# ---- Erdgeschoss ------------------------------------------------------------------------------
def shop_window(w, h, m="lack_laden"):
    """Hölzerne Ladenfront: Brüstung mit Füllungen, Pilaster, große Scheibe, Oberlicht."""
    b, x, y = MeshBuilder(), w / 2, .10
    for s in (-1, 1):
        a = s * (x - .09)
        b.box(a - .09, y - .04, 0, a + .09, y + .12, h, m)
        b.box(a - .055, y - .055, .75, a + .055, y - .03, h - .35, m)
        b.box(a - .105, y - .065, 0, a + .105, y - .03, .16, m)
        b.box(a - .105, y - .07, h - .30, a + .105, y - .03, h - .22, m)
    b.box(-x + .18, y, 0, x - .18, y + .10, .62, m)
    n = round((w - .36) / .8)
    p = (w - .36) / n
    for i in range(n):
        a = -x + .18 + i * p
        b.sweep(rect(a + .07, .16, a + p - .07, .54), [(0, -.01), (0, .018), (.018, .022), (.035, .004), (.035, -.01)], front(y), m, closed=True)
        b.box(a + .15, y - .012, .24, a + p - .15, y, .46, m)
    b.sweep([(x - .16, .62), (-x + .16, .62)], [(.02, -.1), (.02, .03), (0, .07), (-.03, .07), (-.05, .03), (-.05, -.1)], front(y), m)
    k = h - .72
    b.box(-x + .18, y - .01, k - .035, x - .18, y + .09, k + .035, m)
    b.box(-x + .18, y - .01, h - .07, x - .18, y + .09, h, m)
    b.box(-x + .18, y + .035, .66, x - .18, y + .045, k - .03, "fensterscheibe")
    b.box(-x + .18, y + .035, k + .03, x - .18, y + .045, h - .06, "fensterscheibe")
    for i in range(1, 2 * n):
        a = -x + .18 + i * p / 2
        b.box(a - .016, y + .01, k + .03, a + .016, y + .07, h - .06, m)
    b.box(-x + .18, y + .08, .60, x - .18, y + .52, .645, "eiche")   # Auslagebrett
    return b


def shop_door(w, h, m="lack_laden"):
    """Zurückgesetzter Ladeneingang: Rahmen, Seitenteile, Oberlicht (Türblatt separat)."""
    b, x, y = MeshBuilder(), w / 2, .10
    k = h - .72
    dw = .56
    for s in (-1, 1):
        a = s * (x - .09)
        b.box(a - .09, y - .04, 0, a + .09, y + .12, h, m)
        b.box(a - .105, y - .065, 0, a + .105, y - .03, .16, m)
        b.box(a - .055, y - .055, .75, a + .055, y - .03, h - .35, m)
        c = s * (dw + .05)
        b.box(c - .05, y - .01, 0, c + .05, y + .09, k, m)
        l, r = sorted((c + s * .05, s * (x - .18)))
        b.box(l, y, 0, r, y + .08, .62, m)
        b.box(l, y - .01, .62, r, y + .09, .69, m)
        b.box(l, y + .035, .68, r, y + .045, k, "fensterscheibe")
    b.box(-x + .18, y - .01, k - .035, x - .18, y + .09, k + .035, m)
    b.box(-x + .18, y - .01, h - .07, x - .18, y + .09, h, m)
    b.box(-x + .18, y + .035, k + .03, x - .18, y + .045, h - .06, "fensterscheibe")
    b.box(-x, -.07, -.16, x, T, .0, "granit")
    return b


def awning(w, d=1.15, drop=.55, stripe="markise_b", box="lack_laden"):
    """Markise mit Volant und Gelenkarmen, Ursprung: Mitte oben an der Wand."""
    b = MeshBuilder()
    x, n = w / 2, int(w / .16)
    for i in range(n):
        a, c = -x + i * w / n, -x + (i + 1) * w / n
        m = "markise_a" if i % 2 else stripe
        P = [(0, 0), (-d * .5, -drop * .53), (-d, -drop), (-d - .005, -drop - .20)]
        for (y0, z0), (y1, z1) in zip(P, P[1:]):
            b.face([(a, y0, z0), (a, y1, z1), (c, y1, z1), (c, y0, z0)], m, sheet=True)
    b.box(-x - .02, -.14, -.02, x + .02, .0, .12, box)
    b.tube([(-x, -d, -drop), (x, -d, -drop)], .018, "zink", 10)
    for s in (-1, 1):
        X = s * (x - .08)
        b.tube([(X, -.04, -.34), (X - s * .02, -d * .55, -.52), (X, -d + .02, -drop)], .014, "zink", 8)
    return b


def text_mesh(txt, size, mat, depth=.018, font=None, align="CENTER", fein=True):
    """Schriftzug als Netz; fein=False ohne gerundete Kanten (ein Zehntel der Dreiecke), für Fassaden."""
    cu = bpy.data.curves.new("t_" + txt, "FONT")
    cu.body, cu.size, cu.extrude, cu.bevel_depth = txt, size, depth, .003 if fein else 0
    cu.resolution_u = 4 if fein else 3
    cu.align_x, cu.align_y = align, "CENTER"
    cu.space_character = 1.12
    font = os.path.join(os.path.dirname(os.path.abspath(__file__)), "schriften", font + ".ttf") if font else "/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf"
    if os.path.exists(font):
        cu.font = bpy.data.fonts.load(font, check_existing=True)
    o = bpy.data.objects.new("t", cu)
    bpy.context.scene.collection.objects.link(o)
    bpy.context.view_layer.update()
    me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    me.transform(Matrix.Rotation(math.pi / 2, 4, "X"))
    me.materials.clear()
    me.materials.append(bpy.data.materials.get(mat) or bpy.data.materials.new(mat))
    bpy.data.objects.remove(o)
    me.name = "schrift_" + txt
    return me


def entrance_frame(w, h, key=True):
    """Hauseingang: Stuckrahmen, Blendrahmen, Oberlicht mit Ziergitter, Stufe."""
    b, x = MeshBuilder(), w / 2
    b.sweep([(x, 0), (x, h), (-x, h), (-x, 0)], [(-o, d) for o, d in p_architrave(.2, .10)], front(), "stuck")
    z = h + .20
    b.sweep([(x + .34, z + .1), (-x - .34, z + .1)], [(-p, q) for p, q in p_cornice(.17, .28)], front(), "stuck")
    b.box(-x - .2, -.05, z, x + .2, .02, z + .1, "stuck")
    for s in (-1, 1):
        b.add(console(.16, .42, .22), Matrix.Translation((s * (x + .11), -.05, z + .1)))
    if key:
        b.prism([(-.11, h - .02), (.11, h - .02), (.15, z + .1), (-.15, z + .1)], [], 0, .14, front(), "stuck")
    k = 2.42
    b.box(-x, .20, 0, -x + .08, .30, h, "eiche_dunkel")
    b.box(x - .08, .20, 0, x, .30, h, "eiche_dunkel")
    b.box(-x, .20, h - .08, x, .30, h, "eiche_dunkel")
    b.box(-x, .17, k, x, .32, k + .10, "eiche_dunkel")
    b.box(-x + .08, .245, k + .1, x - .08, .252, h - .08, "fensterscheibe")
    zc = (k + .1 + h - .08) / 2
    R = (h - k - .18) / 2
    for i in range(-3, 4):
        c = i * R * 1.02
        if abs(c) + R * .5 < x - .06:
            b.tube([(c + R * .5 * math.cos(TAU * a / 20), .22, zc + R * .96 * math.sin(TAU * a / 20)) for a in range(21)], .007, "schmiedeeisen", 6)
    b.box(-x - .12, -.34, -.2, x + .12, T, .0, "granit")
    return b


def door_frame(w, h, t, casing=True):
    """Zarge und Bekleidung einer Innentür. Ursprung: Mitte unten, Wandvorderseite, Wandstärke t."""
    b, x = MeshBuilder(), w / 2
    path = [(x - .03, 0), (x - .03, h - .03), (-x + .03, h - .03), (-x + .03, 0)]
    b.sweep(path, [(0, 0), (0, t), (-.03, t), (-.03, 0)], lambda u, v, d: (u, d, v), "lack_weiss")
    if casing:
        b.sweep(path, [(-o, d) for o, d in P_CASING], front(0), "lack_weiss")
        b.sweep(path, [(-o, d) for o, d in P_CASING], lambda u, v, d: (u, t + d, v), "lack_weiss")
    return b


def stairs(x0, x1, y0, z0, z1, D1, simple=False):
    """Zweiläufige Treppe mit Podest: Stufen, Wangen, Baluster, Handlauf, Pfosten."""
    b = MeshBuilder()
    n = round((z1 - z0) / 2 / .172)
    r = (z1 - z0) / (2 * n)
    td = .275
    zm = z0 + n * r
    xm = (x0 + x1) / 2
    ye = y0 + (n - 1) * td
    for fl, (xa, xb, zz, sg, ys) in enumerate(((xm + .06, x1, z0, 1, y0), (x0, xm - .06, zm, -1, ye))):
        for i in range(n - 1):
            y, z = ys + sg * i * td, zz + (i + 1) * r
            l, h = sorted((y - sg * .035, y + sg * td))
            b.box(xa, l, z - .04, xb, h, z, "eiche_dunkel")
        for i in range(n):
            y, z = ys + sg * i * td, zz + i * r
            b.box(xa + .02, min(y, y + sg * .018), z, xb - .02, max(y, y + sg * .018), z + r - .02, "lack_weiss")
        inner = xa if fl == 0 else xb
        s2 = -1 if fl == 0 else 1
        k = r / td
        L = (n - 1) * td
        pts = [(ys - sg * .04, zz + (.0 if fl == 0 else -.3)), (ys - sg * .04, zz + r + .03), (ys + sg * L, zz + r + .03 + L * k),
               (ys + sg * L, zz + L * k - .28 + r)]
        if fl == 0:
            pts.append((ys + .5, zz))
        b.prism(pts, [], min(inner, inner + s2 * .045), max(inner, inner + s2 * .045), side(), "lack_weiss")
        b.prism([(ys + sg * (.5 if fl == 0 else 0), zz - (.02 if fl == 0 else .3)), (ys + sg * L, zz + L * k - .28 + r),
                 (ys + sg * L, zz + L * k - .22 + r), (ys + sg * (.4 if fl == 0 else 0), zz - (.02 if fl == 0 else .24))],
                [], xa, xb, side(), "stuck_innen")
        c = inner + s2 * .005
        for i in range(n - 1):
            for q in (.25, .75):
                y = ys + sg * (i + q) * td
                zt = zz + (i + 1) * r
                hh = .86 + (q - .5) * r
                if simple:
                    b.box(c - .011, y - .011, zt, c + .011, y + .011, zt + hh, "schmiedeeisen")
                else:
                    b.lathe([(a, zt + hh / .86 * e) for a, e in BALUSTER], c, y, "lack_weiss", 8)
        a, e = (ys, zz + r + .86 - r * .5), (ys + sg * L, zz + r + .86 - r * .5 + L * k)
        path = [(a[0], a[1]), (e[0], e[1])]
        prof = [(.0, -.024), (.0, .024), (.018, .034), (.04, .03), (.055, .012), (.055, -.012), (.04, -.03), (.018, -.034)]
        if sg < 0:
            prof = [(-o, d) for o, d in prof]
        b.sweep(path, prof, side(c), "eiche_dunkel", smooth=False)
        for (yy, zb, zt) in ((ys - sg * .03, zz if fl == 0 else zz - .3, a[1] + .12), (ys + sg * (L + .03), zz + L * k + r - .3, e[1] + .12)):
            b.box(c - .05, yy - .05, zb, c + .05, yy + .05, zt - .02, "eiche_dunkel")
            b.box(c - .065, yy - .065, zt - .02, c + .065, yy + .065, zt + .01, "eiche_dunkel")
            b.lathe([(.03, zt + .01), (.02, zt + .03), (.048, zt + .065), (.05, zt + .085), (.03, zt + .12), (.0005, zt + .13)], c, yy, "eiche_dunkel", 14)
    b.box(x0, ye, zm - .22, x1, D1, zm - .02, "stuck_innen")
    b.box(x0, ye - .03, zm - .02, x1, D1, zm, "eiche_dunkel")
    return b, ye, zm


def room_trim(b, x0, y0, x1, y1, z, h, doors=(), crown=.16, base=True, wain=None, wm="lack_laden"):
    """Sockelleisten und Deckenstuck; doors: (seite, von, bis) mit seite in 'S N W O'."""
    b.sweep(rect(x0, y0, x1, y1), [(q, p) for p, q in p_crown(crown, crown)], plan(z + h), "stuck_innen", closed=True)
    if not base:
        return
    walls = {"S": ((x0, y0), (x1, y0)), "O": ((x1, y0), (x1, y1)), "N": ((x1, y1), (x0, y1)), "W": ((x0, y1), (x0, y0))}
    for s, (p, q) in walls.items():
        L = math.dist(p, q)
        d = ((q[0] - p[0]) / L, (q[1] - p[1]) / L)
        ax = 0 if s in "SN" else 1
        gaps = sorted(sorted((abs(a - p[ax]), abs(c - p[ax]))) for t, a, c in doors if t == s)
        t = 0
        for a, c in gaps + [[L, L]]:
            if a - t > .03:
                P = [(p[0] + d[0] * t, p[1] + d[1] * t), (p[0] + d[0] * a, p[1] + d[1] * a)]
                b.sweep(P, [(o, k) for k, o in P_BASE], plan(z), "lack_weiss")
                if wain:
                    b.sweep(P, [(.0, -.03), (.02, -.03), (.035, 0), (.035, .015), (0, .03)], plan(z + wain), wm)
                    b.sweep(P, [(.0, .13), (.012, .13), (.012, wain - .02), (0, wain - .02)], plan(z), wm)
                    n = max(1, round((a - t) / .62))
                    for i in range(n):
                        u0, u1 = t + (a - t) * i / n + .06, t + (a - t) * (i + 1) / n - .06
                        if u1 - u0 < .1:
                            continue
                        nx, ny = -d[1], d[0]
                        b.sweep(rect(u0, .24, u1, wain - .12), [(0, .01), (0, .024), (.02, .028), (.035, .014), (.035, .01)],
                                lambda u, v, e: (p[0] + d[0] * u + nx * e, p[1] + d[1] * u + ny * e, z + v), wm, closed=True)
            t = c


# ---- Das Probehaus ---------------------------------------------------------------------------------
W, D = 14.6, 12.0
AXES = [1.55, 3.85, 6.15, 8.45, 10.75, 13.05]
XS = 11.40                                 # Wand zum Treppenhaus

# Wohnungen: Wandfarben (vorn links/Mitte/rechts, Flur, hinten links/rechts) und Böden je Geschoss.
# 1. OG: Lehrerpaar, klassisch. 2. OG: Familie mit Kind, Wohnküche. 3. OG: Malerin, offenes Atelier.
WAND = {1: dict(vl="wand_salon", vm="wand_kueche", vr="wand_schlaf", fl="wand_flur", hl="wand_bad", hr="wand_arbeit"),
        2: dict(vl="wand_familie", vm="wand_familie", vr="wand_kind", fl="wand_innen", hl="wand_bad_gelb", hr="wand_eltern"),
        3: dict(vl="ziegel_weiss", vm="ziegel_weiss", vr="wand_musik", fl="ziegel_weiss", hl="wand_innen", hr="wand_atelier")}
BODEN = {1: dict(vl="parkett", vm="boden_kueche", vr="parkett", fl="parkett", hl="boden_bad", hr="parkett"),
         2: dict(vl="parkett_schraeg", vm="boden_terra", vr="dielen_hell", fl="parkett_schraeg", hl="boden_terrazzo", hr="parkett_schraeg"),
         3: dict(vl="dielen", vm="dielen", vr="dielen", fl="dielen", hl="boden_terrazzo", hr="dielen")}
FENSTER_HINTEN = (2.2, 5.2, 8.6)


def sample_house():
    H = House("probehaus")
    eg = [(1.2, 4.2, 0, 3.3), (5.15, 7.15, 0, 3.3), (8.1, 11.1, 0, 3.3), (12.3, 13.8, 0, 3.15)]
    facade(H, W, AXES, (1, 4), eg, moving=(1, 2, 3))
    roof(H, W, D, (2.7, 7.3, 11.9))

    b = MeshBuilder()                      # Rück- und Seitenwände
    bw = [(x - .6, F[k] + .85, x + .6, F[k] + 2.6) for k in (1, 2, 3) for x in (2.2, 5.2, 8.6)]
    sw = [(12.45, z, 13.65, z + 1.5) for z in (3.1, 6.75, 10.2)]
    b.prism(notched(0, 0, W, TOP, [(6.65, 8.15, 2.75)]), [rect(*q) for q in bw + sw + [(9.4, 1.75, 10.6, 3.25)]], -(D - T), -D, front(),
            "wand_innen", "putz", "wand_innen")
    b.box(-.0, T, 0, T - .1, D - T, TOP, "wand_innen")
    b.box(W - T + .1, T, 0, W, D - T, TOP, "wand_innen")
    # Zwischenwände
    X0, X1, Y1 = T - .1, W - T + .1, D - T
    t = .14
    b.prism(notched(T, 0, Y1, F[1] - SLAB, []), [], XS, XS + t, side(), "wand_laden", "wand_treppe")
    b.prism(notched(X0, 0, XS, F[1] - SLAB, [(9.9, 10.8, 2.1)]), [], -8.2, -8.2 - t, front(), "wand_laden", "wand_innen", "wand_laden")
    for k in (1, 2, 3):
        z = F[k]
        zt = z + 3.4 - SLAB if k < 3 else TOP
        c = WAND[k]
        if k == 3:                         # Atelier: Wand zum Flur bis auf Stützen offen
            b.prism(notched(X0, z, XS, zt, [(.95, 3.55, z + 2.62), (3.72, 6.5, z + 2.62), (8.9, 9.8, z + 2.1)]), [], -5.7, -5.7 - t, front(), c["vl"], c["fl"])
        else:
            b.prism(notched(X0, z, XS, zt, [(3.3, 4.9, z + 2.35), (8.9, 9.8, z + 2.1)]), [], -5.7, -5.7 - t, front(), c["vl"], c["fl"], "lack_weiss")
        gap = [(1.35, 4.85, z + 2.5)] if k == 2 else [(3.6, 4.5, z + 2.1)]
        b.prism(notched(T, z, 5.7, zt, gap), [], 7.3, 7.3 + t, side(), c["vl"], c["vm"], "lack_weiss")
        b.prism(notched(T, z, 5.93, zt, [(3.6, 4.5, z + 2.1)]), [], XS, XS + t, side(), c["vm"], c["vr"], "lack_weiss")
        b.prism(notched(5.93, z, Y1, zt, [(6.3, 7.2, z + 2.1)]), [], XS, XS + t, side(), c["fl"], "wand_treppe", "lack_weiss")
        rear = [(1.5, 2.4, z + 2.1), (6.5, 7.4, z + 2.1)] + ([(9.2, 10.1, z + 2.1)] if k == 3 else [])
        b.prism(notched(X0, z, XS, zt, rear), [], -7.5, -7.5 - t, front(), c["fl"], c["hr"], "lack_weiss")
        b.box(XS + t, 5.86, z, X1, 6.0, zt, "wand_treppe")
        b.box(3.9, 7.5 + t, z, 3.9 + t, Y1, zt, c["hl"])
        if k == 3:                         # Dunkelkammer neben dem Schlafzimmer
            b.box(7.6, 7.5 + t, z, 7.6 + t, Y1, zt, c["hr"])
        tile = {1: ("fliesen", 1.45), 2: ("fliesen_bad", 1.45), 3: ("fliesen_gruen", 2.1)}[k]
        for q in ((X0, 7.64, 1.5, 7.65), (2.4, 7.64, 3.9, 7.65), (X0, 7.65, X0 + .01, Y1), (3.89, 7.65, 3.9, Y1), (X0, Y1 - .01, 1.6, Y1), (2.8, Y1 - .01, 3.9, Y1)):
            b.box(q[0], q[1], z, q[2], q[3], z + tile[1], tile[0])
        b.box(1.6, Y1 - .01, z, 2.8, Y1, z + .84, tile[0])
    b.box(XS + t, 5.86, 3.2, X1, 6.0, F[1] - .02, "wand_treppe")
    H.put(to_mesh(b, "waende_innen"))
    linings(H, eg, bw)

    b = MeshBuilder()                      # Decken und Böden
    b.box(X0, T, -.2, XS, 8.2, 0, "boden_laden")
    b.box(5.15, .1, -.19, 7.15, T, .001, "boden_laden")
    b.box(X0, 8.2, -.2, XS, Y1, 0, "boden_flur")
    b.box(XS, T, -.2, X1, Y1, 0, "boden_flur")
    YL = 7.05                              # Vorderkante des oberen Podests
    for k in (1, 2, 3):
        z = F[k]
        f = BODEN[k]
        for x0, y0, x1, y1, m in ((X0, T, 7.44, 5.7, f["vl"]), (7.44, T, XS, 5.7, f["vm"]), (XS, T, X1, 5.86, f["vr"]), (X0, 5.7, XS, 7.5, f["fl"]),
                                  (X0, 7.5, 3.9, Y1, f["hl"]), (3.9, 7.5, XS, Y1, f["hr"]), (XS, 5.86, X1, YL, "eiche_dunkel")):
            b.box(x0, y0, z - .06, x1, y1, z, m)
            b.box(x0, y0, z - SLAB, x1, y1, z - .06, "decke")
        for x in (3.85, 10.75):            # Schwelle der Balkontüren
            if k < 3:
                b.box(x - .62, -.02, z - .06, x + .62, T, z + .018, "granit")
    b.box(X0, T, TOP - .25, X1, Y1, TOP - .02, "decke")
    H.put(to_mesh(b, "decken"))

    # Treppenhaus
    for k in range(3):
        s, ye, zm = stairs(XS + t + .01, X1 - .01, YL, F[k], F[k + 1], Y1)
        H.put(to_mesh(s, f"treppe_{k}", .003))
    b = MeshBuilder()
    b.add(railing(1.36, .98), Matrix.Translation((XS + t + 1.40, YL - .06, F[3])))
    H.put(to_mesh(b, "podest_gelaender"))
    put_window(H, 1.2, 1.5, False, 13.05, D, 3.1, False, math.pi)
    put_window(H, 1.2, 1.5, False, 10.0, D, 1.75, True, math.pi)
    import hof
    hof.rear_door(H)
    hof.rear_trim(H, W, D, TOP, [(6.5, 8.3)])
    put_window(H, 1.2, 1.5, False, 13.05, D, 6.75, False, math.pi)
    put_window(H, 1.2, 1.5, False, 13.05, D, 10.2, False, math.pi)
    for k in (1, 2, 3):
        for x in (2.2, 5.2, 8.6):
            put_window(H, 1.2, 1.75, False, x, D, F[k] + .85, True, math.pi)

    # Laden
    for x in (2.7, 9.6):
        H.put(piece("ladenfenster", lambda: shop_window(3.0, 3.3), .004), x, 0, 0)
        H.put(piece("markise", lambda: awning(3.1)), x, -.04, 3.34)
    H.put(piece("ladeneingang", lambda: shop_door(2.0, 3.3), .004), 6.15, 0, 0)
    b = MeshBuilder()
    b.box(4.38, -.10, 3.38, 7.92, -.03, 3.86, "lack_laden")
    b.sweep(rect(4.38, 3.38, 7.92, 3.86), [(0, 0), (0, .02), (.025, .028), (.045, .008), (.045, 0)], front(-.10), "messing", closed=True)
    H.put(to_mesh(b, "ladenschild", .003))
    H.put(text_mesh("Café Morgenrot", .34, "messing"), 6.15, -.115, 3.61)
    d = panel_door(1.12, 2.5, "lack_laden", (.30,), glazed=1)
    H.put(to_mesh(d, "ladentuer", .003), 5.59, .15, .01, move=("dreh", 86))

    b = MeshBuilder()
    ch = F[1] - SLAB
    room_trim(b, X0, T, XS, 8.2, 0, ch, [("S", 1.2, 4.2), ("S", 5.15, 7.15), ("S", 8.1, 11.1), ("N", 9.8, 10.9)], .22, True, 1.05)
    room_trim(b, XS + t, T, X1, 5.86, 0, ch, [("S", 12.2, 13.9), ("N", 0, W)], .14)
    H.put(to_mesh(b, "leisten_eg", .002))
    H.put(piece("zarge_09x21", lambda: door_frame(.9, 2.1, t)), 10.35, 8.2, 0)
    leaf = lambda: panel_door(.82, 2.05, "lack_weiss", (.18, .46, .78))
    H.put(piece("innentuer", leaf), 9.94, 8.23, .01, move=("dreh", 88))
    counter(H)

    # Hauseingang: zweiflügelige Eichentür
    H.put(piece("hauseingang", lambda: entrance_frame(1.5, 3.15), .004), 13.05, 0, 0)
    hd = lambda: panel_door(.665, 2.40, "eiche_dunkel", (.22, .52), t=.06, glazed=1)
    H.put(piece("haustuer", hd), 12.38, .22, .01, move=("dreh", 86))
    H.put(piece("haustuer_r", lambda: mirror(hd())), 13.72, .22, .01, move=("dreh", -86))

    # Wohnungen
    ro = piece("rosette", rosette)
    for k in (1, 2, 3):
        z, h = F[k], (3.4 - SLAB if k < 3 else TOP - .25 - F[3])
        b = MeshBuilder()
        cr = 1.0 if k < 3 else .45         # Atelier: nur schmale Leisten
        bal = [("S", 3.2, 4.5)] if k < 3 else []
        room_trim(b, X0, T, 7.3, 5.7, z, h, bal + ([("N", .95, 6.5)] if k == 3 else [("N", 3.2, 5.0)])
                  + ([("O", 1.25, 4.95)] if k == 2 else [("O", 3.5, 4.6)]), .2 * cr)
        bal = [("S", 10.1, 11.4)] if k < 3 else []
        room_trim(b, 7.44, T, XS, 5.7, z, h, bal + [("N", 8.8, 9.9), ("O", 3.5, 4.6)] + ([("W", 1.25, 4.95)] if k == 2 else [("W", 3.5, 4.6)]), .12 * cr)
        room_trim(b, XS + t, T, X1, 5.86, z, h, [("W", 3.5, 4.6)], .16 * cr)
        room_trim(b, X0, 5.84, XS, 7.5, z, h, ([("S", .95, 6.5)] if k == 3 else [("S", 3.2, 5.0)]) + [("S", 8.8, 9.9), ("N", 1.4, 2.5), ("N", 6.4, 7.5), ("O", 6.2, 7.3)]
                  + ([("N", 9.1, 10.2)] if k == 3 else []), .14 * cr)
        H.put(to_mesh(b, f"leisten_{k}", .002))
        mv = lambda a: ("dreh", a)
        if k < 3:
            H.put(piece("zarge_16x235", lambda: door_frame(1.6, 2.35, t)), 4.1, 5.7, z)
            dl = piece("fluegeltuer", lambda: panel_door(.765, 2.30, "lack_weiss", (.2, .45), glazed=1))
            H.put(dl, 3.33, 5.77, z + .01, move=mv(88))
            H.put(piece("fluegeltuer_r", lambda: mirror(panel_door(.765, 2.30, "lack_weiss", (.2, .45), glazed=1))), 4.87, 5.77, z + .01, move=mv(-88))
        else:
            H.put(to_mesh(steel_frame(X0, XS, h), "stahl_atelier", .004), 0, 5.77, z)
        for x, y in ((9.35, 5.7), (1.95, 7.5), (6.95, 7.5)) + (((9.65, 7.5),) if k == 3 else ()):
            H.put(piece("zarge_09x21", None), x, y, z)
            H.put(piece("innentuer", None), x - .41, y + .07, z + .01, move=mv(88))
        if k == 2:
            H.put(piece("zarge_35x25", lambda: door_frame(3.5, 2.5, t)), 7.3 + t, 3.1, z, math.pi / 2)
        for x, y, op in (((7.3, 4.05, 88),) if k != 2 else ()) + ((XS, 4.05, -88), (XS, 6.75, 88)):
            H.put(piece("zarge_09x21", None), x + t, y, z, math.pi / 2)
            H.put(piece("innentuer", None), x + .07, y - .41, z + .01, math.pi / 2, move=mv(op))
        for x, y in ((3.85, 3.0), (9.6, 2.8)) if k < 3 else ():
            H.put(ro, x, y, z + h)
        for i, x in enumerate(AXES):       # Vorhänge und Heizkörper
            door = i in (1, 4) and k < 3
            hh = (2.72 if door else (.78 + (1.95 if k < 3 else 1.75))) + .12
            in_kitchen = i in (3, 4) and k == 1 or i == 4 and k == 2
            mat = {1: ("vorhang", "vorhang_b", "vorhang_c"), 2: ("vorhang_c", "vorhang", "vorhang_b"), 3: ("vorhang_b", "vorhang_c", "vorhang")}[k][0 if i < 3 else 1 if i < 5 else 2]
            L = hh - .03 if not in_kitchen else 1.35
            cs = piece(f"gardine_{mat}_{L:.2f}_{i % 3}_{door}", lambda: curtain_set(1.2, L, mat, i, not door))
            if k < 3 or i == 5:            # Atelier ohne Vorhänge: volles Tageslicht
                H.put(cs, x, T + .13, z + hh, math.pi)
            if not door:
                H.put(piece("heizkoerper", lambda: radiator(1.0)), x, T + .175, z, math.pi)
                H.put(piece("fensterbank", inner_sill), x, T, z + .78)
        b = MeshBuilder()
        for i, x in enumerate(AXES):       # Innenbekleidung der Fenster
            door = i in (1, 4) and k < 3
            w2 = .625 if door else .575
            zb, zt = (z + .02, z + 2.74) if door else (z + .78, z + .78 + (1.95 if k < 3 else 1.75))
            b.sweep([(x + w2, zb), (x + w2, zt), (x - w2, zt), (x - w2, zb)], [(-o, d) for o, d in P_CASING],
                    lambda u, v, d: (u, T + d, v), "lack_weiss")
        H.put(to_mesh(b, f"fensterbekleidung_{k}", .002))
    kitchen(H, 1)
    kitchen(H, 2, "lack_blau", "eiche", "fliesen", True)
    kitchen(H, 3, "lack_schwarz", "eiche", "ziegel_weiss")
    wardrobe(H, F[1], 12.35, 5.86, 0)
    bath(H)
    import wohnen
    wohnen.family(H, F[2])
    wohnen.studio(H, F[3])
    b = MeshBuilder()
    for k in (1, 2, 3):
        h = (3.4 - SLAB if k < 3 else TOP - .25 - F[3])
        room_trim(b, 4.04, 7.64, XS if k < 3 else 7.6, Y1, F[k], h, [("S", 6.4, 7.5)], .14 if k < 3 else .06)
        if k == 3:
            room_trim(b, 7.74, 7.64, XS, Y1, F[k], h, [("S", 9.1, 10.2)], .06)
        room_trim(b, X0, 7.65, 3.89, Y1, F[k], h, crown=.10, base=False)
    H.put(to_mesh(b, "leisten_hinten", .002))
    for k in (1, 2, 3):
        for x in FENSTER_HINTEN[1:]:
            if k == 3 and x > 8:           # Dunkelkammer: dichter Vorhang
                H.put(piece("gardine_dunkel", lambda: blackout(1.5, 2.6)), x, Y1 - .11, F[k] + 2.72)
            else:
                m = {1: "vorhang_c", 2: "vorhang_d", 3: "vorhang_b"}[k]
                H.put(piece("gardine_hof_" + m, lambda: curtain_set(1.2, 2.75, m, 4)), x, Y1 - .13, F[k] + 2.8)
            H.put(piece("heizkoerper", None), x, Y1 - .02, F[k])
            H.put(piece("fensterbank", None), x, Y1, F[k] + .85, math.pi)
        H.put(piece("heizkoerper", None), 2.2, Y1 - .03, F[k])
    return H


def steel_frame(x0, x1, h):
    """Stahlträger und Stützen an der offenen Atelierwand (Ursprung Wandmitte)."""
    b, m = MeshBuilder(), "schmiedeeisen"
    for z0, z1, d in ((2.44, 2.46, .10), (2.46, 2.60, .012), (2.60, 2.62, .10)):
        b.box(.95, -d, z0, 6.5, d, z1, m)
    for x in (1.03, 3.635, 6.42):
        for y0, y1, w in ((-.09, -.075, .08), (-.075, .075, .008), (.075, .09, .08)):
            b.box(x - w, y0, 0, x + w, y1, 2.44, m)
        b.box(x - .12, -.13, 0, x + .12, .13, .014, m)
        for i in (-1, 1):
            for j in (-1, 1):
                b.lathe([(.014, .014), (.014, .026), (.004, .028)], x + i * .1, j * .11, m, 6, False)
    return b


def blackout(w, h):
    b = MeshBuilder()
    b.add(curtain(w + .3, h, 5, 12, "vorhang_dunkel", .03), Matrix.Translation((-w / 2 - .15, 0, 0)))
    b.tube([(-w / 2 - .25, 0, .02), (w / 2 + .25, 0, .02)], .012, "schmiedeeisen", 10)
    return b


def linings(H, eg, back):
    """Raumfarben auf den Außenwänden (dünne Schicht mit Fensterausschnitten)."""
    b, e, X0, X1, Y1, t = MeshBuilder(), .006, T - .1, W - T + .1, D - T, .14
    ops = openings(AXES, (1, 4))

    def south(x0, x1, z, zt, mat):
        holes = [rect(x - w / 2, max(q, z + .002), x + w / 2, q + hh) for k, x, w, q, hh, _ in ops if z <= q < zt and x0 < x < x1]
        b.prism(rect(x0, z, x1, zt), holes, -T, -T - e, front(), mat)

    def north(x0, x1, z, zt, mat):
        b.prism(rect(x0, z, x1, zt), [rect(*q) for q in back if z <= q[1] < zt and x0 < q[0] < x1], -Y1, -Y1 + e, front(), mat)

    for x0, x1, mat in ((X0, XS, "wand_laden"), (XS + t, X1, "wand_treppe")):
        b.prism(notched(x0, 0, x1, F[1] - SLAB, [(a, c, q) for a, c, _, q in eg if x0 < a < x1]), [], -T, -T - e, front(), mat)
    b.box(X0, T, 0, X0 + e, 8.2, F[1] - SLAB, "wand_laden")
    b.box(X1 - e, T, 0, X1, 5.86, F[1] - SLAB, "wand_treppe")
    b.box(X1 - e, 6.0, 0, X1, Y1, TOP - .26, "wand_treppe")
    b.box(XS + t, 6.0, F[1], XS + t + e, 6.29, TOP - .26, "wand_treppe")
    b.prism(rect(XS + t, 0, X1, TOP - .26), [rect(12.45, z, 13.65, z + 1.5) for z in (3.1, 6.75, 10.2)],
            -Y1, -Y1 + e, front(), "wand_treppe")
    for k, c in WAND.items():
        z, zt = F[k], (F[k] + 3.4 - SLAB if k < 3 else TOP - .26)
        south(X0, 7.3, z, zt, c["vl"])
        south(7.44, XS, z, zt, c["vm"])
        south(XS + t, X1, z, zt, c["vr"])
        b.box(X0, T, z, X0 + e, 5.7, zt, c["vl"])
        b.box(X1 - e, T, z, X1, 5.86, zt, c["vr"])
        b.box(XS + t, 5.86 - e, z, X1, 5.86, zt, c["vr"])
        b.box(X0, 5.84, z, X0 + e, 7.5, zt, c["fl"])
        doors = [(1.5, 2.4, z + 2.1), (6.5, 7.4, z + 2.1)] + ([(9.2, 10.1, z + 2.1)] if k == 3 else [])
        b.prism(notched(5.84, z, 7.5, zt, [(6.3, 7.2, z + 2.1)]), [], XS - e, XS, side(), c["fl"])
        # hinten rechts (Arbeitszimmer / Eltern / Schlafzimmer und Dunkelkammer), hinten links Bad
        m = c["hr"]
        for x0, x1 in ((4.04, XS),) if k < 3 else ((4.04, 7.6), (7.74, XS)):
            north(x0, x1, z, zt, m)
            b.prism(notched(x0, z, x1, zt, [d for d in doors if x0 < d[0] < x1]), [], -7.64, -7.64 - e, front(), m)
        b.box(4.04, 7.64, z, 4.04 + e, Y1, zt, m)
        b.box(XS - e, 7.64, z, XS, Y1, zt, m)
        m = c["hl"]
        north(X0, 3.9, z, zt, m)
        b.box(X0, 7.64, z, X0 + e, Y1, zt, m)
        b.prism(notched(X0, z, 3.9, zt, doors[:1]), [], -7.64, -7.64 - e, front(), m)
    H.put(to_mesh(b, "leisten_wandfarbe"))


def inner_sill():
    b = MeshBuilder()
    b.box(-.72, -.19, -.035, .72, .17, .0, "lack_weiss")
    return b


def counter(H):
    """Theke mit Vitrine, Rückbuffet mit Regalen, Fliesenspiegel, Podest der Auslage."""
    b = MeshBuilder()
    x0, x1, y0, y1 = 3.4, 8.9, 5.75, 6.45
    b.box(x0 + .05, y0 + .08, 0, x1 - .05, y1, .10, "schmiedeeisen")
    b.box(x0, y0 + .02, .1, x1, y1, 1.02, "lack_laden")
    n = 8
    p = (x1 - x0) / n
    for i in range(n):
        a = x0 + i * p
        b.sweep(rect(a + .06, .2, a + p - .06, .92), [(0, -.01), (0, .018), (.02, .024), (.045, .004), (.045, -.01)], front(y0 + .02), "lack_laden", closed=True)
        b.box(a + .15, y0 + .005, .29, a + p - .15, y0 + .03, .83, "lack_laden")
    b.sweep([(x1 + .03, y1 + .02), (x0 - .03, y1 + .02), (x0 - .03, y0 - .04), (x1 + .03, y0 - .04)], [(0, 0), (.0, .04), (-.01, .045), (-.02, .04), (-.02, 0)],
            plan(1.02), "marmor", closed=True)
    b.box(x0 - .03, y0 - .04, 1.02, x1 + .03, y1 + .02, 1.062, "marmor")
    b.tube([(x0 + .1, y0 - .10, .22), (x1 - .1, y0 - .10, .22)], .02, "messing", 12)
    for i in range(5):
        a = x0 + .2 + i * (x1 - x0 - .4) / 4
        b.tube([(a, y0 + .03, .22), (a, y0 - .10, .22)], .012, "messing")
    H.put(to_mesh(b, "theke", .003))
    b = MeshBuilder()                      # Glasvitrine auf der Theke
    vx0, vx1, z0, z1 = 3.7, 6.9, 1.062, 1.50
    for z in (z0 + .01, z0 + .22):
        b.box(vx0 + .01, y0 + .05, z, vx1 - .01, y1 - .08, z + .012, "marmor" if z < 1.1 else "glas")
    for x in (vx0, vx1):
        b.box(x - .008, y0 + .03, z0, x + .008, y1 - .06, z1, "glas")
    b.box(vx0, y0 + .03, z0, vx1, y0 + .038, z1, "glas")
    b.box(vx0 - .02, y0 + .015, z1, vx1 + .02, y1 - .05, z1 + .025, "messing")
    for x in (vx0, (vx0 + vx1) / 2, vx1):
        b.box(x - .012, y0 + .018, z0, x + .012, y0 + .042, z1, "messing")
        b.box(x - .012, y1 - .08, z0, x + .012, y1 - .056, z1, "messing")
    b.box(vx0, y1 - .075, z1 - .03, vx1, y1 - .06, z1, "messing")
    H.put(to_mesh(b, "vitrine", .001))
    b = MeshBuilder()                      # Rückbuffet
    bx0, bx1, by = 3.2, 9.2, 8.2
    b.box(bx0 - .02, by - .53, .90, bx1 + .02, by, .94, "marmor")
    n = 10
    p = (bx1 - bx0) / n
    for i in range(n):
        base_unit(H, bx0 + i * p, by - .02, 0, 0, p, .90, .48, "lack_laden", "lade" if i in (4, 5) else ("l" if i % 2 else "r"))
    b.box(bx0, by - .03, .94, bx1, by - .002, 3.0, "fliesen")
    for z in (1.55, 2.0, 2.45):
        b.box(bx0 + .1, by - .30, z, bx1 - .1, by - .03, z + .035, "eiche")
        for i in range(7):
            a = bx0 + .35 + i * (bx1 - bx0 - .7) / 6
            b.tube([(a, by - .035, z - .16), (a, by - .10, z - .06), (a, by - .27, z - .006)], .008, "messing")
            b.box(a - .012, by - .04, z - .18, a + .012, by - .028, z, "messing")
    H.put(to_mesh(b, "rueckbuffet", .002))
    b = MeshBuilder()                      # Siebträgermaschine
    b.box(-.42, -.26, .06, .42, .26, .46, "edelstahl")
    b.box(-.44, -.30, .02, .44, .28, .07, "edelstahl")
    b.box(-.42, -.34, .33, .42, -.24, .46, "lack_laden")
    b.box(-.38, -.36, .035, .38, -.10, .075, "schmiedeeisen")
    for x in (-.2, .2):
        b.lathe([(.042, .24), (.042, .33)], x, -.29, "edelstahl", 18)
        b.lathe([(.036, .20), (.038, .24)], x, -.29, "edelstahl", 18)
        b.tube([(x, -.32, .225), (x, -.46, .205)], .014, "eiche_dunkel", 10)
    for x in (-.37, .37):
        b.tube([(x, -.30, .34), (x * 1.05, -.36, .28), (x * 1.03, -.35, .12)], .006, "edelstahl", 8)
    b.tube([(-.40, -.24, .52), (.40, -.24, .52), (.40, .24, .52), (-.40, .24, .52), (-.40, -.24, .52)], .007, "messing", 8)
    for x in (-.4, .4):
        for y in (-.24, .24):
            b.tube([(x, y, .46), (x, y, .52)], .007, "messing", 8)
    for i in range(7):
        for j in range(3):
            cx, cy = -.3 + i * .1, -.14 + j * .13
            for q in range(1 + (i * 3 + j) % 2):
                zz = .46 + q * .045
                b.lathe([(.018, zz), (.03, zz + .015), (.037, zz + .055), (.034, zz + .055), (.027, zz + .018), (.0005, zz + .008)], cx, cy, "porzellan", 14)
    H.put(to_mesh(b, "siebtraeger", .006), 8.2, 7.93, .94)


def mirror(b):
    """Spiegelt ein Bauteil an x = 0 (Normalen werden in to_mesh neu berechnet)."""
    b.v = [(-p[0], p[1], p[2]) for p in b.v]
    b.f = [f[::-1] for f in b.f]
    return b


def base_unit(H, x, y, z, rot, w, h, d, mat, kind, plinth=.10):
    """Unterschrank mit beweglicher Front. kind: 'l'/'r' (Tür plus Schublade oben) oder 'lade' (drei Schubladen)."""
    M = Matrix.Translation((x, y, z)) @ Matrix.Rotation(rot, 4, "Z")

    def at(me, px, py, pz, move=None):
        H.put(me, *(M @ Matrix.Translation((px, py, pz))).translation, rot, move=move)

    key = f"{mat}_{w:.3f}_{h:.2f}_{d:.2f}"
    at(piece("korpus_" + key, lambda: carcass(w, h, d, mat, plinth=plinth, shelves=(.45,) if kind != "lade" else ()), .001), 0, 0, 0)
    if kind == "lade":
        z0, hs = plinth, ((h - plinth) * .37, (h - plinth) * .37, (h - plinth) * .26)
        for i, a in enumerate(hs):
            at(piece(f"lade_{key}_{a:.3f}", lambda: drawer(w, a, d, mat), .0015), 0, -d, z0, ("zug", 34))
            z0 += a
        return
    a = .17
    at(piece(f"lade_{key}_{a:.3f}", lambda: drawer(w, a, d, mat), .0015), 0, -d, h - a, ("zug", 34))
    hh = h - a - plinth
    at(piece(f"front_{key}_{kind}", lambda: front_panel(w, hh, mat, kind), .0015), 0 if kind == "l" else w, -d, plinth,
       ("dreh", -100 if kind == "l" else 100))


def kitchen(H, k, m="lack_kueche", top="marmor", tiles="fliesen", east=False):
    """Küchenzeile: 1./3. OG an der Westwand, sonst (east) an der Ostwand. Lokal: x entlang der Wand, Front nach -y."""
    z, L, d = F[k], 2.75, .58
    y0, rot = (3.38, -math.pi / 2) if east else (.67, math.pi / 2)
    P = (lambda x, y=0.0: (XS + y, y0 - x)) if east else (lambda x, y=0.0: (7.44 - y, y0 + x))
    units = [(0, .45, "l"), (.45, .45, "r"), (.90, .38, "lade"), (1.82, .45, "l"), (2.27, .45, "r")]
    for x, w, kind in units:
        base_unit(H, *P(x), z, rot, w, .86, d, m, kind)
        key = f"haenge_{m}_{w:.2f}"
        if kind != "lade":
            H.put(piece(key, lambda: carcass(w, .80, .32, m, shelves=(.36, .68)), .001), *P(x), z + 1.5, rot)
            px = x if kind == "l" else x + w
            H.put(piece(f"haengefront_{m}_{w:.2f}_{kind}", lambda: front_panel(w, .80, m, kind), .0015), *P(px, -.32), z + 1.5, rot,
                  move=("dreh", -100 if kind == "l" else 100))
    b = MeshBuilder()
    for a, c in ((-.02, 1.285), (1.815, L)):
        b.box(a, -d - .035, .86, c, 0, .90, top)
    b.box(-.02, -.012, .90, L, 0, 1.5, tiles)
    b.box(.9, -.012, 1.5, 1.82, 0, 2.3, tiles)
    for a, c in ((0, .9), (1.82, 2.72)):
        b.sweep([(c + .02, 2.3), (a - .02, 2.3)], [(0, -.32), (0, .03), (-.03, .05), (-.06, .05), (-.06, -.32)], front(-.32), m)
    b.prism([(1.29, 1.55), (1.81, 1.55), (1.81, 1.62), (1.69, 1.9), (1.41, 1.9), (1.29, 1.62)], [], 0, .46, front(), "edelstahl")
    b.box(1.42, -.28, 1.9, 1.68, 0, 3.09, "edelstahl" if m != "lack_schwarz" else "schmiedeeisen")
    sx = .45                               # Spüle
    b.box(sx - .27, -.50, .895, sx + .27, -.10, .906, "porzellan")
    b.box(sx - .23, -.46, .905, sx + .23, -.14, .908, "schmiedeeisen")
    b.tube([(sx, -.07, .9), (sx, -.07, 1.14)] + [(sx, -.07 - .09 + .09 * math.cos(a), 1.14 + .09 * math.sin(a)) for a in (.5, 1, 1.57, 2.1, 2.6, 3.14)]
           + [(sx, -.25, 1.08)], .011, "messing", 10)
    H.put(to_mesh(b, f"kueche_platten_{k}", .002), *P(0), z, rot)


def wardrobe(H, z, x, y, rot=0.0, m="eiche_dunkel"):
    """Kleiderschrank (Rückwand bei y, Ursprung links hinten), Türen und Schubladen beweglich."""
    w = 1.5
    M = Matrix.Translation((x, y, 0)) @ Matrix.Rotation(rot, 4, "Z")
    at = lambda px, py: tuple((M @ Matrix.Translation((px, py, 0))).translation)[:2]
    H.put(piece("kleiderschrank_" + m, lambda: _wardrobe_body(w, m), .003), x, y, z, rot)
    for i, k in enumerate("lr"):
        H.put(piece(f"schranktuer_{m}_{k}", lambda: front_panel(.72, 1.62, m, k), .002), *at(.03 if k == "l" else w - .03, -.58), z + .40, rot,
              move=("dreh", -105 if k == "l" else 105))
        H.put(piece("schranklade_" + m, lambda: drawer(.72, .28, .55, m), .002), *at(.03 + i * .72, -.58), z + .11, rot, move=("zug", 36))


def _wardrobe_body(w, m="eiche_dunkel"):
    b = carcass(w, 2.05, .58, m, shelves=(.19, .85), plinth=.1)
    b.sweep([(w + .0, .0), (w + .0, -.60), (0, -.60), (0, 0)], [(0, 2.05), (.02, 2.05), (.05, 2.10), (.05, 2.13), (-.05, 2.13), (-.05, 2.05)],
            plan(), m)
    b.box(0, -.6, 2.05, w, 0, 2.10, m)
    b.tube([(.02, -.3, 1.66), (w - .02, -.3, 1.66)], .012, "messing", 10)
    for i in range(6):                     # Kleiderbügel mit Hemden
        x = .2 + i * .17 + (i % 2) * .03
        b.tube([(x, -.3, 1.69), (x, -.3, 1.62), (x, -.10, 1.55), (x, -.50, 1.55), (x, -.3, 1.62)], .006, "eiche", 6)
        m = ("vorhang", "gardine", "vorhang_b", "vorhang_c", "gardine", "vorhang")[i]
        b.prism([(-.51, 1.54), (-.33, 1.61), (-.27, 1.61), (-.09, 1.54), (-.05, 1.05), (-.11, 1.04), (-.13, 1.35), (-.12, .84), (-.48, .84),
                 (-.47, 1.35), (-.49, 1.04), (-.55, 1.05)], [], x - .022, x + .022, side(), m)
    return b


def bath(H):
    z = F[1]
    H.put(piece("wanne", bathtub), 2.9, 11.0, z)
    H.put(piece("waschbecken", washbasin), .335, 9.3, z, math.pi / 2)
    H.put(piece("toilette", toilet), 3.885, 9.0, z, -math.pi / 2)
    b = MeshBuilder()
    for p, q in (((.332, 11.57), (.332, 7.652)), ((3.888, 7.652), (3.888, 11.57)), ((.33, 7.652), (1.4, 7.652)), ((2.5, 7.652), (3.88, 7.652))):
        b.sweep([p, q], [(0, 0), (.02, 0), (.03, .015), (.02, .03), (0, .03)], plan(1.45), "marmor")
    b.tube([(.34, 9.75, 1.0), (.42, 9.75, 1.0), (.42, 10.35, 1.0), (.34, 10.35, 1.0)], .010, "messing", 10)
    H.put(to_mesh(b, "bad_details", .002), 0, 0, z)
    H.put(piece("handtuch", lambda: curtain(.42, .62, 2, 3, "gardine", .010)), .435, 9.84, z + 1.02, math.pi / 2)


# ---- Nachbarhäuser: gleicher Baukasten, andere Maße -------------------------------------------------
def neighbour(name, x, y, rot, W, axes, balc, wall, styles, seed, shops=()):
    H = House(name, (x, y, 0), rot)
    H.fern = True
    n = max(2, int(W // 4.2))
    eg = []
    for i in range(n):
        c = (i + .5) * W / n
        eg.append((c - .75, c + .75, 0, 3.15) if i == n // 2 else (c - 1.5, c + 1.5, 0, 3.3))
    facade(H, W, axes, balc, eg, wall, styles)
    roof(H, W, D, [W * (i + .5) / 3 for i in range(3)], seed)
    r = random.Random(seed)
    for a, c, _, h in eg:
        if c - a > 2:
            H.put(piece("ladenfenster", lambda: shop_window(3.0, 3.3), .004), (a + c) / 2, 0, 0)
            if r.random() < .6:
                H.put(piece("markise", lambda: awning(3.1)), (a + c) / 2, -.04, 3.34)
            elif shops:
                b = MeshBuilder()
                b.box((a + c) / 2 - 1.5, -.10, 3.36, (a + c) / 2 + 1.5, -.03, 3.80, "lack_laden")
                b.sweep(rect((a + c) / 2 - 1.5, 3.36, (a + c) / 2 + 1.5, 3.80), [(0, 0), (0, .02), (.025, .028), (.045, .008), (.045, 0)], front(-.10),
                        "messing", closed=True)
                H.put(to_mesh(b, "schild"))
                txt = shops[int(seed + a) % len(shops)]
                H.put(text_mesh(txt, .28, "messing"), (a + c) / 2, -.115, 3.575)
        else:
            H.put(piece("hauseingang", None), (a + c) / 2, 0, 0)
            H.put(piece("haustuer", None), (a + c) / 2 - .67, .22, .01)
            H.put(piece("haustuer_r", None), (a + c) / 2 + .67, .22, .01)
    b = MeshBuilder()
    import hof
    back = [W * (i + .5) / 4 for i in range(4)]              # Hofseite mit Fenstern
    holes = [(xx, F[k] + .85, 1.75) for k in (1, 2, 3) for xx in back] + [(xx, 1.2, 1.75) for xx in back]
    b.prism(rect(0, 0, W, TOP), [rect(xx - .6, z, xx + .6, z + hh) for xx, z, hh in holes], -(D - T), -D, front(), "wand_innen", wall, "stuck")
    hof.rear_trim(H, W, D, TOP)
    for i, (xx, z, hh) in enumerate(holes):
        put_window(H, 1.2, hh, False, xx, D, z, False, math.pi)
        H.put(piece("sohlbank_hof", lambda: sill(1.2)), xx, D, z, math.pi)
        if r.random() < .85:
            mat = r.choice(["vorhang", "vorhang_b", "vorhang_c", "gardine"])
            H.put(piece(f"gardinehof_{mat}_{i % 3}", lambda: far_curtain(1.2, 2.5, mat, i % 3), 0), xx, D - T - .13, z + 1.9)
    for a in (0, W - .3):
        b.box(a, T, 0, a + .3, D - T, TOP, "ziegel")
    for k in range(4):
        b.box(.3, T, F[k] - .28, W - .3, D - T, F[k], "decke" if k else "boden_laden")
        z1 = F[k + 1] if k < 3 else TOP
        b.box(.3, 5.2, F[k], W - .3, 5.35, z1 - .25, "wand_innen" if k % 2 else "wand_salon")
        for i in range(1, len(axes)):
            if i % 2 == 0:
                xx = (axes[i - 1] + axes[i]) / 2
                b.box(xx - .07, T, F[k] if k else 0, xx + .07, 5.2, z1 - .25, "wand_innen") if k else None
    b.box(.3, T, TOP - .2, W - .3, D - T, TOP - .02, "decke")
    H.put(to_mesh(b, name + "_kern"))
    for k in (1, 2, 3):
        for i, xx in enumerate(axes):
            if r.random() < .12:
                continue
            door = i in balc and k < 3
            hh = (2.72 if door else (.78 + (1.95 if k < 3 else 1.75))) + .12
            mat = r.choice(["vorhang", "vorhang_b", "vorhang_c", "gardine"])
            key = f"gardinefern_{mat}_{hh - .03:.2f}_{i % 3}"
            H.put(piece(key, lambda: far_curtain(1.2, hh - .03, mat, i), 0), xx, T + .13, F[k] + hh, math.pi)
    return H


def far_curtain(w, h, mat, seed):
    """Vereinfachte Vorhänge für Nachbarhäuser."""
    b = MeshBuilder()
    X = w / 2 + .22
    b.add(curtain(.42, h, seed, 4, mat, res=(4, 2)), Matrix.Translation((-X, 0, 0)))
    b.add(curtain(.42, h, seed + 7, 4, mat, res=(4, 2)), Matrix.Translation((X - .42, 0, 0)))
    b.add(curtain(w + .1, h, seed + 3, 10, "gardine", .014, res=(4, 1)), Matrix.Translation((-w / 2 - .05, .07, 0)))
    return b


SHOPS = ("Buchhandlung", "Weinkontor", "Antiquitäten", "Blumen Lenz", "Uhrmacher")


def ax(W, n):
    m = 1.45
    return [m + i * (W - 2 * m) / (n - 1) for i in range(n)]


def export(roots, path):
    bpy.ops.object.select_all(action="DESELECT")
    for r in roots:
        r.select_set(True)
        for o in r.children_recursive:
            o.select_set(True)
    bpy.ops.export_scene.gltf(filepath=path, export_format="GLB", use_selection=True, export_apply=False, export_yup=True,
                              export_materials="EXPORT", export_texcoords=True, export_normals=True, export_tangents=False,
                              export_vertex_color="ACTIVE")
    print(os.path.basename(path), os.path.getsize(path) // 1024, "KB")


def main(out):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    H = sample_house()
    tris = sum(sum(len(p.vertices) - 2 for p in o.data.polygons) for o in H.root.children)
    print("Probehaus Dreiecke:", tris)
    N = [neighbour("nachbar_l", -13.0, 0, 0, 13.0, ax(13.0, 5), (2,), "putz_b", ("gesims", "giebel", "schlicht"), 3, SHOPS),
         neighbour("nachbar_r", W, 0, 0, 12.2, ax(12.2, 5), (1, 3), "ziegel_hell", ("gesims", "gesims", "schlicht"), 5, SHOPS),
         neighbour("nachbar_ll", -27.6, 0, 0, 14.6, ax(14.6, 6), (1, 4), "putz_c", ("giebel", "gesims", "schlicht"), 8, SHOPS),
         neighbour("nachbar_rr", W + 12.2, 0, 0, 14.6, ax(14.6, 6), (2, 3), "putz_d", ("giebel", "gesims", "schlicht"), 9, SHOPS)]
    G = [neighbour(f"gegen_{i}", x + w, -19.0, math.pi, w, ax(w, n), bl, m, st, 20 + i, SHOPS) for i, (x, w, n, bl, m, st) in enumerate((
        (-27.6, 13.0, 5, (1, 3), "putz_d", ("giebel", "gesims", "schlicht")), (-14.6, 14.6, 6, (1, 4), "ziegel_hell", ("gesims", "gesims", "schlicht")),
        (0.0, 13.0, 5, (2,), "putz_c", ("giebel", "gesims", "schlicht")), (13.0, 14.6, 6, (2, 3), "putz_b", ("gesims", "giebel", "schlicht")),
        (27.6, 13.8, 6, (), "putz", ("gesims", "gesims", "schlicht"))))]
    os.makedirs(out, exist_ok=True)
    bpy.context.view_layer.update()
    export([H.root], os.path.join(out, "probehaus.glb"))
    import hof
    export([hof.yard().root], os.path.join(out, "hof.glb"))
    export([n.root for n in N + G], os.path.join(out, "nachbarn.glb"))
    kit = os.path.join(out, "baukasten")
    os.makedirs(kit, exist_ok=True)
    for name in ("fenster_1.15x1.95", "fenster_1.25x2.72t", "fasche_giebel_1.15x1.95", "fasche_gesims_1.15x1.95", "sohlbank_1.15", "balkon",
                 "kragkonsole", "ladenfenster", "ladeneingang", "markise", "hauseingang", "haustuer", "innentuer", "fluegeltuer",
                 "zarge_09x21", "kleiderschrank_eiche_dunkel", "wanne", "waschbecken", "toilette", "heizkoerper", "rosette", "gaubenfenster", "treppe_1"):
        me = CACHE.get(name) or bpy.data.meshes.get(name)
        o = bpy.data.objects.new(name.replace(".", "_"), me)
        bpy.context.scene.collection.objects.link(o)
        export([o], os.path.join(kit, name.replace(".", "_") + ".glb"))
        bpy.data.objects.remove(o)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(os.path.dirname(os.path.abspath(__file__)), "probehaus.blend"), compress=True)


if __name__ == "__main__":
    sys.modules["house"] = sys.modules["__main__"]
    main(sys.argv[1])
