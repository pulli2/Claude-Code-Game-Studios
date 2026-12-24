"""Häuser der Altbaustraße: jedes Haus hat eigene Breite, Höhe, Fassade, Dachform, Farbe und Nutzung.

Aufruf: python strasse.py <zielordner>
Schreibt strasse.glb (ein Objektbaum je Haus) und strasse.json (Grundriss, Treppen, Räume für src/haeuser.gd).
Hauskoordinaten wie beim Probehaus: x an der Fassade, y ins Haus, z hoch. Tiefe überall 12 m.
"""
import copy
import json
import math
import os
import random
import sys
import zlib

import bpy
from mathutils import Matrix, Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import house as h  # noqa: E402
import moebel as mo  # noqa: E402
import putz  # noqa: E402
from kit import *  # noqa: E402,F403

T, D, SLAB, t = .42, 12.0, .30, .14
piece = h.piece


def dye(b, colors):
    """Materialien eines Bauteils umfärben."""
    b.m = [colors.get(m, m) for m in b.m]
    return b


def local(x, y, z, rot=0.0):
    return Matrix.Translation((x, y, z)) @ Matrix.Rotation(rot, 4, "Z")


# ---- Fenster und Fassadenteile ----------------------------------------------------------------------
def arch(x, z, w, hh, rise, n=28):
    """Öffnung mit Bogen: Rechteck bis hh - rise, darüber Ellipsenbogen."""
    a = w / 2
    s = z + hh - rise
    return [(x - a, z), (x + a, z)] + [(x + a * math.cos(math.pi * i / n), s + rise * math.sin(math.pi * i / n)) for i in range(n + 1)]


def arch_window(w, hh, rise, frame="lack_weiss", bars=2, door=False):
    b, y = MeshBuilder(), .15
    o = arch(0, 0, w, hh, rise)[1:]
    o = arch(0, 0, w, hh, rise)
    b.sweep(o, [(0, -y - .08), (0, -y), (.055, -y), (.055, -y - .08)], front(), frame, closed=True)
    s = hh - rise
    b.box(-w / 2 + .05, y - .01, s - .035, w / 2 - .05, y + .07, s + .035, frame)
    b.box(-.035, y, 0, .035, y + .07, hh - .03, frame)
    for i in range(1, bars + 1):
        z = .06 + (s - .1) * i / (bars + 1)
        b.box(-w / 2 + .05, y + .02, z - .011, w / 2 - .05, y + .055, z + .011, frame)
    for q in (-1, 1):
        a = math.pi / 2 + q * math.pi / 4
        b.tube([(0, y + .035, s), (w / 2 * .93 * math.cos(a), y + .035, s + rise * .93 * math.sin(a))], .012, frame, 4)
        b.box(q * (w / 2 - .07) - .02, y + .012, .05, q * (w / 2 - .07) + .02, y + .06, s, frame)
        b.box(q * .055 - .02, y + .012, .05, q * .055 + .02, y + .06, s, frame)
    if door:
        for q in (-1, 1):
            b.box(min(q * .07, q * (w / 2 - .08)), y + .02, .05, max(q * .07, q * (w / 2 - .08)), y + .055, .62, frame)
    b.prism(arch(0, .03, w - .06, hh - .06, rise - .02), [], -y - .035, -y - .041, front(), "fensterscheibe")
    return b


def arch_surround(w, hh, rise, mat="stuck", key=True, d=.07, a=.17):
    b = MeshBuilder()
    p = arch(0, 0, w, hh, rise)
    b.sweep(p[1:] + [p[0]], [(-o, q) for o, q in p_architrave(a, d)], front(), mat)
    if key:
        b.prism([(-.09, hh - .02), (.09, hh - .02), (.14, hh + a + .10), (-.14, hh + a + .10)], [], 0, d + .06, front(), mat)
    return b


def steel_window(w, hh, nx, nz, frame="lack_schwarz"):
    """Fabrikfenster mit schlanken Sprossen und Kippflügel."""
    b, y = MeshBuilder(), .16
    frame_rect(b, -w / 2, 0, w / 2, hh, .045, y, y + .06, frame)
    for i in range(1, nx):
        x = -w / 2 + w * i / nx
        b.box(x - .012, y + .005, .04, x + .012, y + .05, hh - .04, frame)
    for i in range(1, nz):
        z = hh * i / nz
        b.box(-w / 2 + .04, y + .01, z - .012, w / 2 - .04, y + .045, z + .012, frame)
    x0, x1 = -w / 2 + w / nx, w / 2 - w / nx
    z0, z1 = hh * (nz - 2) / nz, hh * (nz - 1) / nz
    frame_rect(b, x0, z0, x1, z1, .03, y - .012, y + .01, frame)
    b.box(-w / 2 + .04, y + .026, .04, w / 2 - .04, y + .032, hh - .04, "fensterscheibe")
    return b


def modern_window(w, hh, frame="lack_anthrazit", split=.38):
    b, y = MeshBuilder(), .10
    frame_rect(b, -w / 2, 0, w / 2, hh, .06, y, y + .09, frame)
    x = -w / 2 + w * split
    b.box(x - .035, y + .005, .05, x + .035, y + .085, hh - .05, frame)
    b.box(-w / 2 + .05, y + .04, .05, w / 2 - .05, y + .05, hh - .05, "fensterscheibe")
    return b


def shutter(w, hh, mat, slats=True):
    """Klappladen, Ursprung an der Bandseite unten, Dicke nach vorn (-y)."""
    b, f, y0, y1 = MeshBuilder(), .07, -.045, -.010
    for z0, z1 in ((0, f + .03), (hh * .42 - f / 2, hh * .42 + f / 2), (hh - f, hh)):
        b.box(f, y0, z0, w - f, y1, z1, mat)
    b.box(0, y0, 0, f, y1, hh, mat)
    b.box(w - f, y0, 0, w, y1, hh, mat)
    for z0, z1 in ((f + .03, hh * .42 - f / 2), (hh * .42 + f / 2, hh - f)):
        n = max(3, int((z1 - z0) / .062))
        for i in range(n):
            z = z0 + (z1 - z0) * (i + .5) / n
            b.prism([(y1 - .004, z + .022), (y1 - .004, z + .028), (y0 + .004, z - .020), (y0 + .004, z - .026)], [], f - .004, w - f + .004, side(), mat)
    for z in (.16, hh - .16):
        b.box(-.02, y0 - .006, z - .015, w * .45, y0, z + .015, "schmiedeeisen")
    return b


def flowerbox(w):
    b = MeshBuilder()
    b.box(-w / 2, -.30, .02, w / 2, -.10, .20, "terrakotta")
    b.box(-w / 2 + .02, -.28, .185, w / 2 - .02, -.12, .205, "erde")
    b.tube([(-w / 2 - .02, -.05, .12), (-w / 2 - .02, -.32, .12), (w / 2 + .02, -.32, .12), (w / 2 + .02, -.05, .12)], .008, "schmiedeeisen", 6)
    return b


def french_rail(w):
    """Französischer Balkon."""
    b = MeshBuilder()
    b.add(railing(w, .92, fine=False), Matrix.Translation((-w / 2, -.05, .02)))
    return b


def long_balcony(w, d=.85):
    b, x = MeshBuilder(), w / 2
    b.box(-x, -d, -.17, x, .02, -.02, "stuck")
    b.sweep([(x, .02), (x, -d), (-x, -d), (-x, .02)], [(-.03, -.17), (0, -.17), (.045, -.10), (.055, -.03), (.045, 0), (-.03, 0)], plan(), "stuck")
    n = round(w / 1.6)
    for i in range(n + 1):
        b.add(console(.18, .5, d * .8), Matrix.Translation((-x + .2 + i * (w - .4) / n, 0, -.17)))
    b.add(railing(w - .06, fine=False), Matrix.Translation((-x + .03, -d + .05, 0)))
    for s in (-1, 1):
        b.add(railing(d - .06, fine=False), Matrix.Translation((s * (x - .04), -d + .05, 0)) @ Matrix.Rotation(math.pi / 2, 4, "Z"))
    return b


def hanging_sign(draw, mat="lack_schwarz"):
    """Nasenschild am Ausleger, Ursprung an der Wand; Platte steht quer zur Straße (Ebene y-z)."""
    b = MeshBuilder()
    b.box(-.05, -.02, -.22, .05, .0, .14, "schmiedeeisen")
    b.tube([(0, 0, .06), (0, -1.0, .06)], .013, "schmiedeeisen", 8)
    b.tube([(0, -q[0], q[1]) for q in scroll(.32, -.10, .15, 1.2, math.pi / 2, 1, 20)], .008, "schmiedeeisen", 5)
    b.tube([(0, 0, -.18), (0, -.30, .0), (0, -.62, .06)], .010, "schmiedeeisen", 6)
    for y in (-.45, -.92):
        b.tube([(0, y, .06), (0, y, -.04)], .005, "schmiedeeisen", 5)
    S = lambda u, v, d: (d, -.685 + u, v)
    if draw == "oval":
        p = [(.30 * math.cos(TAU * i / 28), -.27 + .23 * math.sin(TAU * i / 28)) for i in range(28)]
    elif draw == "rund":
        p = [(.24 * math.cos(TAU * i / 28), -.27 + .24 * math.sin(TAU * i / 28)) for i in range(28)]
    else:
        p = rect(-.30, -.48, .30, -.04)
    b.prism(p, [], -.018, .018, S, mat)
    b.sweep(p, [(-.012, -.026), (-.012, .026), (.014, .026), (.014, -.026)], S, "messing", closed=True)
    return b


def shopsign(w, hh, mat, rim="messing"):
    b = MeshBuilder()
    b.box(-w / 2, -.10, 0, w / 2, -.0, hh, mat)
    e = .002                                                  # nicht an die Tafelkante schweißen, sonst kippen deren Normalen
    b.sweep(rect(-w / 2 - e, -e, w / 2 + e, hh + e), [(0, -.004), (0, .02), (.025, .028), (.045, .008), (.045, -.004)], front(-.10), rim, closed=True)
    return b


def modern_front(w, hh, frame="lack_anthrazit"):
    b, y = MeshBuilder(), .12
    frame_rect(b, -w / 2, 0, w / 2, hh, .06, y, y + .10, frame, .12)
    n = max(1, round(w / 1.6))
    for i in range(1, n):
        x = -w / 2 + w * i / n
        b.box(x - .025, y, .1, x + .025, y + .10, hh - .05, frame)
    b.box(-w / 2 + .05, y + .045, .1, w / 2 - .05, y + .055, hh - .05, "fensterscheibe")
    return b


def modern_door_frame(w, hh, dw, frame="lack_anthrazit"):
    b, y = MeshBuilder(), .12
    frame_rect(b, -w / 2, 0, w / 2, hh, .06, y, y + .10, frame, .001)
    b.box(-w / 2 + .05, y, 2.42, w / 2 - .05, y + .10, 2.48, frame)
    b.box(-w / 2 + .05, y + .045, 2.48, w / 2 - .05, y + .055, hh - .05, "fensterscheibe")
    for s in (-1, 1):
        x = s * dw / 2
        if w / 2 - abs(x) > .1:
            b.box(min(x, x + s * .05), y, 0, max(x, x + s * .05), y + .10, 2.42, frame)
            b.box(min(x + s * .05, s * (w / 2 - .05)), y + .045, .05, max(x + s * .05, s * (w / 2 - .05)), y + .055, 2.42, "fensterscheibe")
    b.box(-w / 2, -.05, -.16, w / 2, T, 0, "granit")
    return b


def glass_door(w, frame="lack_anthrazit"):
    b = MeshBuilder()
    frame_rect(b, 0, 0, w, 2.40, .07, 0, .05, frame, .16)
    b.box(.06, .02, .15, w - .06, .03, 2.34, "fensterscheibe")
    b.tube([(w - .13, 0, .8), (w - .13, -.05, .8), (w - .13, -.05, 1.5), (w - .13, 0, 1.5)], .012, "edelstahl", 8)
    b.tube([(w - .13, .05, .8), (w - .13, .10, .8), (w - .13, .10, 1.5), (w - .13, .05, 1.5)], .012, "edelstahl", 8)
    return b


# ---- Haus zusammensetzen --------------------------------------------------------------------------------
class Bau(h.House):
    """Haus mit Sammelnetzen: 'zier' (Schmuck, ohne Kollision) und 'wand' (fest)."""

    def __init__(self, S):
        super().__init__(S["name"])
        self.S, self.deco, self.solid = S, [], []

    fern = False                                              # Fernfassade ohne Innenräume, alles in einem Netz
    alt = False                                               # Stuck und Werkstein altern (nur Altbaustraße)

    def put(self, me, x=0, y=0, z=0, rot=0.0, **k):
        if self.fern:
            return self.z(me, x, y, z, rot)
        return super().put(me, x, y, z, rot, **k)

    def z(self, me, x=0, y=0, z=0, rot=0.0):
        self.deco.append((me, local(x, y, z, rot)))

    def w(self, me, x=0, y=0, z=0, rot=0.0):
        self.solid.append((me, local(x, y, z, rot)))

    def finish(self):
        netze = []
        for name, parts in (("zier", self.deco), ("wand", self.solid)):
            obs = []
            for me, M in parts:
                o = bpy.data.objects.new("x", me)
                bpy.context.scene.collection.objects.link(o)
                o.matrix_world = M
                obs.append(o)
            if not obs:
                continue
            obs[0].data = obs[0].data.copy()
            bpy.context.view_layer.update()
            base = bpy.data.objects.new(f"{self.name}_{name}", bpy.data.meshes.new(f"{self.name}_{name}"))
            bpy.context.scene.collection.objects.link(base)
            base.data.uv_layers.new(name="UVMap")
            with bpy.context.temp_override(active_object=base, selected_editable_objects=[base] + obs, object=base):
                bpy.ops.object.join()
            base.parent = self.root
            netze.append(base)
        if self.alt:
            import abnutzung
            bpy.context.view_layer.update()
            bvh = None if self.fern else abnutzung.umgebung(netze)
            for o in netze:
                abnutzung.altern(o, o.name, bvh=bvh, geometrie=not self.fern)


def spread(W, n, m=1.45):
    return [W / 2] if n == 1 else [m + i * (W - 2 * m) / (n - 1) for i in range(n)]


def upper_openings(S):
    """[(Geschoss, x, z, Dict)] für alle Fenster der Obergeschosse."""
    out = []
    for k, f in enumerate(S["og"], 1):
        for i, x in enumerate(f.get("x") or S["ax"]):
            if S.get("erker") and abs(x - S["erker"]["x"]) < 1.3 and k in S["erker"]["k"]:
                continue
            q = dict(f)
            if i in f.get("tuer", ()):
                q.update(door=True, s=.02, h=f.get("ht", 2.55))
            out.append((k, i, x, S["F"][k] + q.get("s", .8), q))
    return out


def hole(q, x, z):
    if q.get("t") == "arch":
        return arch(x, z, q["w"], q["h"], q.get("rise", q["w"] / 2))
    return rect(x - q["w"] / 2, z, x + q["w"] / 2, z + q["h"])


def put_upper(H, k, i, x, z, q, y=0.0, rot=0.0):
    """Fenster samt Einfassung. Im 1. OG begehbar, deshalb dort mit feinen Kanten."""
    S, w, hh, ty = H.S, q["w"], q["h"], q.get("t", "std")
    col = S.get("fenster", "lack_weiss")
    trim = S.get("stein", "stuck")
    door = q.get("door", False)
    bev = .002 if k == 1 else 0
    key = f"{ty}_{w}x{hh}_{col}_{'t' if door else ''}{'f' if bev else ''}"
    if ty == "arch":
        rise = q.get("rise", w / 2)
        me = piece(f"bogenfenster_{key}_{rise}", lambda: arch_window(w, hh, rise, col, 2, door), 0)
    elif ty == "steel":
        me = piece("stahlfenster_" + key, lambda: steel_window(w, hh, q.get("nx", 4), q.get("nz", 5), col), 0)
    elif ty == "modern":
        me = piece(f"modernfenster_{key}_{i % 2}", lambda: modern_window(w, hh, col, .38 if i % 2 else .62), 0)
    else:
        me = piece("altfenster_" + key, lambda: dye(window(w, hh, door), {"lack_weiss": col}), bev)
    H.z(me, x, y, z, rot)
    st = q.get("st")
    if st in ("giebel", "gesims", "schlicht"):
        H.z(piece(f"fasche_{st}_{w}x{hh}_{trim}", lambda: surround(w, hh, st, trim), 0), x, y, z, rot)
    elif st == "bogen":
        rise = q.get("rise", w / 2)
        H.z(piece(f"bogenfasche_{w}x{hh}_{rise}_{trim}_{S.get('schmuck')}", lambda: arch_surround(w, hh, rise, trim, key=not S.get("schmuck")), 0), x, y, z, rot)
    elif st == "sturz":                                       # Steinsturz und Eckblöcke im Mauerwerk
        def lintel():
            b = MeshBuilder()
            b.prism([(-w / 2 - .16, hh), (w / 2 + .16, hh), (w / 2 + .24, hh + .30), (-w / 2 - .24, hh + .30)], [], 0, .03, front(), trim)
            b.prism([(-.09, hh - .02), (.09, hh - .02), (.13, hh + .36), (-.13, hh + .36)], [], 0, .06, front(), trim)
            for s in (-1, 1):
                for j in range(max(1, int(hh / .62))):
                    a = .20 if j % 2 else .13
                    b.box(min(s * w / 2, s * (w / 2 + a)), -.03, j * .62 + .02, max(s * w / 2, s * (w / 2 + a)), .01, j * .62 + .33, trim)
            return b
        H.z(piece(f"sturz_{w}x{hh}_{trim}", lintel, 0), x, y, z, rot)
    elif st == "rahmen":
        def fr():
            b = MeshBuilder()
            b.sweep(rect(-w / 2, 0, w / 2, hh), [(0, -.02), (0, .035), (-.11, .035), (-.11, -.02)], front(), trim, closed=True)
            return b
        H.z(piece(f"putzrahmen_{w}x{hh}_{trim}", fr, 0), x, y, z, rot)
    if door:
        if q.get("gitter", True):
            H.z(piece(f"franz_{w}", lambda: french_rail(w + .16), 0), x, y, z, rot)
    elif ty != "modern":
        def far_sill():
            b, X = MeshBuilder(), w / 2 + .16
            b.sweep([(X, 0), (-X, 0)], [(.0, -.15), (.0, .10), (.055, .12), (.10, .07), (.10, -.15)], front(), trim)
            spur(b, -X, X, -.10, .85)
            return b
        H.z(piece(f"sohlbank_{w}_{trim}", far_sill, 0), x, y, z, rot)
    if q.get("laden"):
        lw = w / 2
        me = piece(f"laden_{lw}_{hh}_{q['laden']}", lambda: shutter(lw, hh, q["laden"]), 0)
        for s in (-1, 1):                                     # offen an der Wand; im 1. OG beweglich
            if k == 1 and rot == 0:
                if s < 0:
                    H.put(me, x - w / 2, y - .005, z, -math.pi, move=("dreh", 172))
                else:
                    m2 = piece(f"ladenr_{lw}_{hh}_{q['laden']}", lambda: h.mirror(shutter(lw, hh, q["laden"])), 0)
                    H.put(m2, x + w / 2, y - .005, z, math.pi, move=("dreh", -172))
            else:
                H.z(me, x + (w / 2 if s > 0 else -w), y, z, rot)
    if q.get("kasten") and i % 2 == 0:
        H.z(piece(f"blumenkasten_{w}", lambda: flowerbox(w), 0), x, y, z + .06, rot)


def attika_schwung(S, x):
    """Oberkante des Jugendstilgiebels an der Stelle x (auch für Felder)."""
    c, e = S.get("mitte", S["W"] / 2), putz.np.exp
    return S["top"] + .8 + 1.55 * e(-((x - c) / 1.7) ** 2) + .22 * e(-((x - c) / .5) ** 2)


def wand_oben(S):
    """Oberkante der Putzfläche als Funktion von x (samt Attika) für die Alterungsmaske."""
    c, top = S["W"] / 2, S["top"]
    if S["dach"] != "flach":
        return None
    if S.get("attika_form") == "schwung":
        return lambda x: attika_schwung(S, x)
    if S.get("attika_form") == "treppen":
        return lambda x: top + putz.np.select([abs(x - c) < w for w in (1.1, 1.9, 2.7)], [3.0, 2.4, 1.7], .9)
    return lambda x: x * 0 + top + S.get("attika", .9)


def wand_material(S):
    """Straßenputz: bei Häusern mit S["alt"] das Material mit Alterungsmaske."""
    return "fassade_" + S["name"].removeprefix("fern_") if S.get("alt") is not None else S["wand"]


def shell(H):
    """Außenwände mit allen Öffnungen, Sockel, Gesimse."""
    S = H.S
    W, F, top, trim = S["W"], S["F"], S["top"], S.get("stein", "stuck")
    dy = S.get("kragt", 0.0)
    ups = upper_openings(S)
    b = MeshBuilder()
    eg = S["eg"]
    if S.get("rohr") and S.get("alt") is not None:
        S["alt"].setdefault("sperr", []).append((S["rohr"] - .07, F[1], S["rohr"] + .07, top + 1))
    if S.get("schmuck"):
        for art, a, x, z, sperr in schmuck_plan(S):
            H.z(ornament(H, art, **a), x, 0, z)
            if S.get("alt") is not None:
                S["alt"].setdefault("sperr", []).append(sperr)
        g = S.get("schild", {})
        for z, hh, d in S.get("gesimse", ())[:1] if g.get("z", 0) + g.get("h", .46) < S["gesimse"][0][0] - .06 else ():   # Eierstab unter dem Gurtgesims
            H.z(ornament(H, "eierstab", round(W, 2), .07, trim), W / 2, 0, z - .07)
    holes, notches = [], []
    for q in eg:
        a, c = q["x"] - q["w"] / 2, q["x"] + q["w"] / 2
        if q.get("rise"):
            notches.append((a, c, q["h"], q["rise"]))
        elif q.get("s", 0) > .02:
            holes.append(rect(a, q["s"], c, q["h"]))
        else:
            notches.append((a, c, q["h"], 0))
    out = [(0, 0)]                                            # Umriss mit Türöffnungen, auch mit Bogen
    for a, c, hh, rise in sorted(notches):
        p = arch((a + c) / 2, 0, c - a, hh, rise) if rise else rect(a, 0, c, hh)
        out += [p[0]] + (p[:1:-1] if rise else [p[3], p[2]]) + [p[1]]
    out += [(W, 0), (W, F[1]), (0, F[1])]
    b.prism(out, holes, 0, -T, front(), S["wand_eg"], "wand_innen", S["wand_eg"])
    H.putz = None
    if S.get("alt") is not None:                              # Schadensplan; malt auch die Maske
        if dy:                                                # Fachwerk: jedes Geschoss für sich, nichts über die Schwellen
            S["alt"].setdefault("sperr", []).extend((-.1, z - .28, W + .1, z + .24) for z in F[2:])
        H.putz = putz.plan(S, ups, wand_oben(S))
    if H.putz and S["wand"].startswith("putz") and not dy:    # Putzhaut mit Bruchstellen, ein Stück über alle Obergeschosse
        hs, e = [hole(q, x, z) for _, _, x, z, q in ups], S.get("erker")
        if e:
            hs += [rect(e["x"] - 1.0, F[k] + .02, e["x"] + 1.0, F[k] + erker_h(S, k)) for k in e["k"]]
        putz.haut(b, H.putz, hs, wand_material(S), T, trim)
    for k in range(1, len(F)) if not H.putz or dy or not S["wand"].startswith("putz") else ():
        z0, z1 = F[k], F[k + 1] if k + 1 < len(F) else top
        yo = -dy * k
        hs = [hole(q, x, z) for kk, _, x, z, q in ups if kk == k]
        e = S.get("erker")
        if e and k in e["k"]:
            hs.append(rect(e["x"] - 1.0, z0 + .02, e["x"] + 1.0, z0 + erker_h(S, k)))
        if H.putz and dy:                                     # Gefache mit Putzhaut wie oben, um den Überstand versetzt
            t = copy.copy(H.putz)
            t.z0, t.top, t.stellen = z0, z1, [q for q in t.stellen if z0 < q["box"][1] and q["box"][3] < z1]
            g = MeshBuilder()
            putz.haut(g, t, hs, wand_material(S), T - yo, trim)
            b.add(g, Matrix.Translation((0, yo, 0)))
        else:
            b.prism(rect(0, z0, W, z1), hs, -yo, -T, front(), wand_material(S), "wand_innen", S["wand"] if S["wand"].startswith("zieg") else trim)
        if dy:
            b.box(0, yo, z0 - .02, W, .05 - dy * (k - 1), z0 + .002, "fachwerk")
    side_m = S.get("seite", "ziegel")
    b.box(0, T - dy * 0, 0, T - .1, D - T, top, side_m)
    b.box(W - T + .1, T, 0, W, D - T, top, side_m)
    H.w(to_mesh(b, "w"), 0, 0, 0)
    for k, i, x, z, q in ups:
        put_upper(H, k, i, x, z, q, -dy * k)
    # Sockel und Gesimse
    b, x = MeshBuilder(), 0
    if S.get("sockel", True):
        for a, c in sorted((q["x"] - q["w"] / 2 - .008, q["x"] + q["w"] / 2 + .008) for q in eg if q.get("s", 0) <= .7) + [(W, W)]:
            if a - x > .04:
                b.box(x, -.06, -.2, a, .01, .52, S.get("sockelstein", "granit"))
                b.sweep([(a, .52), (x, .52)], [(0, -.01), (0, .06), (-.03, .04), (-.03, -.01)], front(), S.get("sockelstein", "granit"))
            x = c
    for z, hh, d in S.get("gesimse", ()):
        b.sweep([(W, z), (0, z)], [(-p, q) for p, q in p_cornice(hh, d)], front(), trim)
        if S.get("alt") is not None:                          # Zinkabdeckung mit Gefälle und Tropfkante, deckt die Fuge zur Wand
            v = max(q for _, q in p_cornice(hh, d)) + .014
            b.sweep([(W, z), (0, z)], [(.03 - hh, -.012), (.03 - hh, v), (-hh - .006, v), (-hh - .05, -.012)], front(), "zink")
    if S.get("baender"):                                      # Steinbänder im Ziegelmauerwerk
        z = F[1] + .35
        busy = [(x - q["w"] / 2 - .26, x + q["w"] / 2 + .26, zz - .16, zz + q["h"] + .38) for _, _, x, zz, q in ups]
        while z < top - 1.0:
            cuts = sorted((a, c) for a, c, za, zc in busy if za < z + .16 and zc > z)
            x = 0
            for a, c in cuts + [(W, W)]:
                if a - x > .06:
                    b.box(x, -.012, z, a, .01, z + .16, trim)
                x = max(x, c)
            z += S["baender"]
    if S.get("quader"):
        z, i = F[1] + .5, 0
        while z < top - 1.0:
            w = .58 if i % 2 else .38
            for a, c in ((0, w), (W - w, W)):
                b.box(a, -.035, z + .01, c, .01, z + .34, trim)
            z, i = z + .35, i + 1
    if S.get("rustika"):
        z, i = .62, 0
        while z < F[1] - .5:
            zz, x, xs = min(z + .42, F[1] - .32), 0, []
            for q in sorted(eg, key=lambda q: q["x"]):
                if q["h"] > z + .02:
                    xs.append((x, q["x"] - q["w"] / 2 - (.2 if q.get("rise") else 0)))
                    x = q["x"] + q["w"] / 2 + (.2 if q.get("rise") else 0)
            xs.append((x, W))
            for a, c in xs:
                n = max(1, round((c - a) / .95))
                if c - a < .06:
                    continue
                p = (c - a) / n
                st = [a] + [a + p * (j + (.5 if i % 2 and n > 1 else 0)) for j in range(0 if i % 2 and n > 1 else 1, n)] + [c]
                for u, v in zip(st, st[1:]):
                    b.box(u + (.011 if u > a else 0), -.03, z + .011, v - (.011 if v < c else 0), .01, zz - .011, S["wand_eg"])
            z, i = zz, i + 1
    if b.f:
        H.z(to_mesh(b, "g", .004))
    if S.get("kranz"):
        crown(H, S["kranz"])


def crown(H, kind):
    S = H.S
    W, top, trim = S["W"], S["top"], S.get("stein", "stuck")
    b = MeshBuilder()
    P = lambda z, hh, d: b.sweep([(W, z), (0, z)], [(-p, q) for p, q in p_cornice(hh, d)], front(), trim)
    if kind in ("konsolen", "zahn"):
        b.box(0, -.04, top - .95, W, .01, top - .38, trim)
        P(top - 1.0, .10, .10)
        P(top - .38, .38, .55 if kind == "konsolen" else .40)
        if kind == "zahn":
            n = int(W / .22)
            for i in range(n):
                x = (i + .5) * W / n
                b.box(x - .065, -.12, top - .54, x + .065, 0, top - .38, trim)
    elif kind == "ziegel":                                    # gemauertes Traufgesims
        for j, d in enumerate((.04, .08, .13)):
            b.box(0, -d, top - .42 + j * .14, W, .01, top - .28 + j * .14, S["wand"])
        n = int(W / .34)
        for i in range(n):
            x = (i + .5) * W / n
            b.box(x - .07, -.075, top - .66, x + .07, .01, top - .42, S["wand"])
    else:
        P(top - .26, .26, .34)
    H.z(to_mesh(b, "k", 0))
    if kind == "konsolen":
        kc = piece("kragkonsole_" + trim, lambda: console(.15, .40, .36, trim), 0)
        n = round(W / .9)
        for i in range(n + 1):
            H.z(kc, .18 + i * (W - .36) / n, -.03, top - .39)


def timber(H):
    """Fachwerk: Schwellen, Rähme, Stiele, Streben auf den Putzfeldern."""
    S, m = H.S, "fachwerk"
    W, F, top, dy = S["W"], S["F"], S["top"], S.get("kragt", 0)
    ups = upper_openings(S)
    b = MeshBuilder()

    def beam(p, q, w, y):
        d = Vector((q[0] - p[0], q[1] - p[1])).normalized()
        n = Vector((-d.y, d.x)) * w / 2
        b.prism([(p[0] - n.x, p[1] - n.y), (q[0] - n.x, q[1] - n.y), (q[0] + n.x, q[1] + n.y), (p[0] + n.x, p[1] + n.y)], [], -y - .02, -y + .035, front(), m)

    for k in range(1, len(F)):
        z0, z1, y = F[k], F[k + 1] if k + 1 < len(F) else top, -dy * k
        beam((0, z0 + .10), (W, z0 + .10), .22, y)
        beam((0, z1 - .11), (W, z1 - .11), .20, y)
        win = sorted((x, z, q) for kk, _, x, z, q in ups if kk == k)
        posts = [.09, W - .09]
        for x, z, q in win:
            for s in (-1, 1):
                px = x + s * (q["w"] / 2 + .09)
                posts.append(px)
            beam((x - q["w"] / 2, z - .08), (x + q["w"] / 2, z - .08), .14, y)
            beam((x - q["w"] / 2, z + q["h"] + .07), (x + q["w"] / 2, z + q["h"] + .07), .12, y)
            beam((x - q["w"] / 2, z0 + .22), (x, z - .16), .11, y + .004)          # Brüstungskreuz
            beam((x + q["w"] / 2, z0 + .22), (x, z - .16), .11, y + .008)
        posts = sorted(posts)
        for px in posts:
            beam((px, z0 + .2), (px, z1 - .2), .16, y + .002)
        for a, c in zip(posts, posts[1:]):
            if any(a < x < c for x, _, _ in win) or c - a < .35:
                continue
            zm = z0 + (z1 - z0) * .52
            beam((a + .08, zm), (c - .08, zm), .12, y + .004)
            f = (posts.index(a) + k) % 2
            beam((a + .1, z0 + .22) if f else (c - .1, z0 + .22), (c - .1, zm - .06) if f else (a + .1, zm - .06), .12, y + .006)
        for i in range(int(W / .55) + 1):                                          # Balkenköpfe
            x = .12 + i * (W - .24) / int(W / .55)
            b.box(x - .07, y - .04, z0 - .19, x + .07, -dy * (k - 1) + .02, z0 - .02, m)
    H.z(to_mesh(b, "fw", .006))


def bay(H):
    """Erker auf Konsole, Vorderseite 1,9 m, schräge Flanken; vom Zimmer aus offen."""
    S, e = H.S, H.S["erker"]
    x0, F, trim, wall = e["x"], S["F"], S.get("stein", "stuck"), e.get("wand", S["wand"])
    P = [(-1.45, 0.0), (-.95, -.80), (.95, -.80), (1.45, 0.0)]
    I = [(-1.0, T), (-1.0, .02), (-.78, -.56), (.78, -.56), (1.0, .02), (1.0, T)]
    ks = e["k"]
    zb = F[ks[0]] - .25
    zt = F[ks[-1] + 1] - .1 if ks[-1] + 1 < len(F) else S["top"] - .45
    b = MeshBuilder()
    for (ax, ay), (cx, cy) in zip(P, P[1:]):
        L = math.dist((ax, ay), (cx, cy))
        d = ((cx - ax) / L, (cy - ay) / L)
        n = (d[1], -d[0])                                                          # nach außen
        to = lambda u, v, q, ax=ax, ay=ay, d=d, n=n: (ax + d[0] * u + n[0] * q, ay + d[1] * u + n[1] * q, v)
        w = 1.35 if L > 1.5 else .52
        hs = []
        rot = math.atan2(d[1], d[0])
        for k in ks:
            z = F[k] + .7
            hh = round(min(1.85, zt - .12 - z), 2)            # im obersten Geschoss niedriger, sonst ragt es über den Erker
            hs.append(rect(L / 2 - w / 2, z, L / 2 + w / 2, z + hh))
            c = to(L / 2, 0, -.0)
            H.z(piece(f"erkerfenster_{w}x{hh}_{S.get('fenster', 'lack_weiss')}", lambda: _bay_window(w, hh, S.get("fenster", "lack_weiss")), 0), c[0] + x0, c[1], z, rot)
            b.add(_panel(L, F[k] + .12, z - .14, to, trim))
            if S.get("schmuck"):                              # Fasche und Sohlbank am Erkerfenster
                a0, a1 = L / 2 - w / 2, L / 2 + w / 2
                b.sweep([(a1, z), (a1, z + hh), (a0, z + hh), (a0, z)], [(-o, q) for o, q in p_architrave(.10, .045)], to, trim)
                b.sweep([(a1 + .13, z), (a0 - .13, z)], [(0, -.10), (0, .075), (.045, .085), (.075, .05), (.075, -.10)], to, trim)
            if S.get("schmuck"):
                bw, a = round(L - .46, 2), (k + 1) % 2
                H.z(ornament(H, "relieffeld", bw, .32, trim, a, tris=3200 if L > 1 else 1500), c[0] + x0, c[1], F[k] + .18, rot)
        b.prism(rect(0, zb, L, zt), hs, 0, -.20, to, wall, "wand_innen", trim)
    rev = lambda p: [(q[0], q[1]) for q in p]
    PL = lambda u, v, d: (u, v, d)
    for k in ks:
        b.prism([(q[0] * .985, q[1] * .97 + (.02 if q[1] == 0 else 0)) for q in P], [], F[k] - .22, F[k], PL, S.get("boden_og", "parkett"))
    b.prism([(q[0] * .985, q[1] * .97 + (.02 if q[1] == 0 else 0)) for q in P], [], zt - .06, zt, PL, "decke")
    if S.get("schmuck"):
        H.z(ornament(H, "erkerkonsole", tuple(P), .92, trim, tris=7000), x0, 0, zb)
    rings = []                                                                      # Konsole unter dem Erker
    for f, z in () if S.get("schmuck") else ((1.0, zb), (1.04, zb - .08), (.92, zb - .16), (.62, zb - .48), (.30, zb - .78), (.12, zb - .92)):
        rings.append([(p[0] * (f if f < 1 else f), p[1] * f + .01, z) for p in P] + [(P[-1][0] * f, .05, z), (P[0][0] * f, .05, z)])
    for r, s in zip(rings, rings[1:]):
        for j in range(len(r)):
            b.face([r[j], r[(j + 1) % len(r)], s[(j + 1) % len(r)], s[j]], trim)
    if rings:
        b.face(rings[0], trim)
        b.face(rings[-1][::-1], trim)
    path = [(p[0], p[1]) for p in P]
    for k in list(ks[1:]) + [None]:
        z = F[k] - .16 if k else zt
        b.sweep(path[::-1], [(q, p) for p, q in p_cornice(.18, .13)], plan(z), trim)
    M = Matrix.Translation((x0, 0, 0))
    m2 = MeshBuilder()
    m2.add(b, M)
    H.w(to_mesh(m2, "erker", 0))
    r = MeshBuilder()                                                               # Haube
    if e.get("dach", "haube") == "haube":
        prev, hz, n = None, .86, 14                                                 # Glockenform mit Stehfalzen
        plan_ = [P[0]]
        for (ax, ay), (cx, cy) in zip(P, P[1:]):
            m = 2 if cx - ax < 1 else 5
            plan_ += [(ax + (cx - ax) * j / m, ay + (cy - ay) * j / m) for j in range(1, m + 1)]
        glocke = lambda t: ((1.05 * math.cos(t * math.pi / 2) ** .62 if t < .93 else .02 + .34 * ((1 - t) / .07) ** .8), hz * math.sin(t * math.pi / 2) ** 1.05)
        ring = lambda t, o=0.0: [(q[0] * (glocke(t)[0] + o) + x0, q[1] * (glocke(t)[0] + o) * 1.02, zt + .17 + glocke(t)[1] + o * .5) for q in plan_]
        for i in range(n + 1):
            cur = ring(i / n)
            if prev:
                for j in range(len(cur) - 1):
                    r.face([prev[j], prev[j + 1], cur[j + 1], cur[j]], "kupfer", True, sheet=True)
            prev = cur
        for j in range(1, len(plan_) - 1):
            r.tube([ring(i / n, .008)[j] for i in range(n)], .011, "kupfer", 5)
        r.lathe([(.05, zt + hz + .12), (.10, zt + hz + .19), (.085, zt + hz + .24), (.03, zt + hz + .29), (.012, zt + hz + .42), (.0005, zt + hz + .46)], x0, -.03, "kupfer", 14)
        H.z(to_mesh(r, "haube", 0))
    else:
        r.add(railing(1.85, .8, fine=False), Matrix.Translation((x0 - .925, -.76, zt + .16)))
        H.z(to_mesh(r, "erkergitter", 0))


def ornament(H, form, *a, mass=1.0, **k):
    """Stuckornament aus stuck.py, `mass` skaliert; Fernhäuser bekommen dieselbe Form stark ausgedünnt."""
    import stuck
    key = f"orn_{form}_{a}_{k}_{mass}"
    if key not in h.CACHE:
        h.CACHE[key] = getattr(stuck, form)(*a, **k)
        h.CACHE[key].transform(Matrix.Scale(mass, 4))
    if not H.fern:
        return h.CACHE[key]
    if key + "_fern" not in h.CACHE:
        ob = bpy.data.objects.new("x", h.CACHE[key].copy())
        bpy.context.scene.collection.objects.link(ob)
        ob.modifiers.new("d", "DECIMATE").ratio = .22
        h.CACHE[key + "_fern"] = bpy.data.meshes.new_from_object(ob.evaluated_get(bpy.context.evaluated_depsgraph_get()))
        bpy.data.objects.remove(ob)
    return h.CACHE[key + "_fern"]


def _darunter(S, k, x):
    """Höchste belegte Kante der Wand unter dem Fenster bei x im Geschoss k: Einfassung darunter oder Gesims."""
    f, F = S["og"][k - 2] if k > 1 else {}, S["F"]
    z = F[1]
    if k > 1:
        tuer = any(abs(S["ax"][i] - x) < .1 for i in f.get("tuer", ()))
        z = F[k - 1] + (.02 + f.get("ht", 2.55) if tuer else f.get("s", .8) + f["h"]) + {"bogen": .49, "sturz": .38, "giebel": .98, "gesims": .50, "schlicht": .30, "rahmen": .12}.get(f.get("st"), .02)
    return max([z] + [g[0] + g[1] + .05 for g in S.get("gesimse", ()) if g[0] < F[k] + .5])


def schmuck_plan(S):
    """[(art, Argumente, x, z, Sperrfläche)] für die Wand: unten reich, nach oben schlichter."""
    trim, out = S.get("stein", "stuck"), []
    for k, i, x, z, q in upper_openings(S):
        frei = z - .10 - _darunter(S, k, x)                   # Platz unter der Sohlbank
        if k in (2, 3) and not q.get("door") and frei > .60 and not S.get("baender") and not q.get("laden"):
            w = q["w"]
            out.append(("gehaenge", dict(w=round(w + .1, 2), h=.44, mat=trim, art=1 if q.get("st") == "bogen" else 0, tris=3200 if q.get("st") == "bogen" else 2000), x, z - .66, (x - w / 2 - .12, z - .70, x + w / 2 + .12, z)))
        if q.get("st") != "bogen":
            continue
        w, hh, rise = q["w"], q["h"], q.get("rise", q["w"] / 2)
        out.append(("schlussstein", dict(mat=trim, art={1: 0, 2: 2}.get(k, 3), tris=4500 if k == 1 else 2400), x, z + hh - .03, (x - .24, z + hh, x + .24, z + hh + .55)))
        if k == 1 and S["schmuck"] == "reich":
            for s in (-1, 1):
                out.append(("bogenranke", dict(w=w, rise=rise, mat=trim, seite=s, art=(i + (s > 0)) % 2, tris=3000), x, z + hh - rise,
                            (min(x, x + s * (w / 2 + .72)), z + hh - rise - .22, max(x, x + s * (w / 2 + .72)), z + hh + .55)))
    if S.get("attika_form") == "schwung":
        c, zz = S.get("mitte", S["W"] / 2), S["top"] + 1.35
        out.append(("okuluskranz", dict(rx=.34, rz=.46, mat=trim, tris=2800), c, zz, (c - .55, zz - .85, c + .55, zz + .7)))
    return out


def _panel(L, z0, z1, to, mat):
    b = MeshBuilder()
    if L > .6 and z1 - z0 > .2:
        b.sweep(rect(.14, z0, L - .14, z1), [(0, -.01), (0, .02), (.03, .03), (.05, .005), (.05, -.01)], to, mat, closed=True)
    return b


def _bay_window(w, hh, col):
    b, y = MeshBuilder(), .06
    frame_rect(b, -w / 2, 0, w / 2, hh, .05, y, y + .07, col)
    b.box(-w / 2 + .04, y - .01, hh - .52, w / 2 - .04, y + .07, hh - .46, col)
    if w > 1:
        b.box(-.03, y - .005, .04, .03, y + .07, hh - .04, col)
        for s in (-1, 1):
            b.box(s * w / 4 - .01, y + .01, hh - .47, s * w / 4 + .01, y + .05, hh - .04, col)
    b.box(-w / 2 + .04, y + .03, .04, w / 2 - .04, y + .037, hh - .04, "fensterscheibe")
    return b


# ---- Dächer ---------------------------------------------------------------------------------------------
def chimney(b, x, y, z0, z1, mat="ziegel", pots=2):
    b.box(x - .42, y - .28, z0, x + .42, y + .28, z1, mat)
    b.box(x - .48, y - .34, z1, x + .48, y + .34, z1 + .10, "stuck")
    for i in range(pots):
        b.lathe([(.09, z1 + .1), (.11, z1 + .15), (.085, z1 + .2), (.08, z1 + .5), (.10, z1 + .53), (.06, z1 + .53)], x + (i - (pots - 1) / 2) * .38, y, "terrakotta", 10)


def gutter(b, W, z, y0=-.40):
    pr = [(.07 * math.cos(math.radians(a)), .07 * math.sin(math.radians(a))) for a in range(180, 361, 30)]
    pr += [(.063 * math.cos(math.radians(a)), .063 * math.sin(math.radians(a))) for a in range(360, 179, -30)]
    b.prism([(y0 + p[0], z + p[1]) for p in pr], [], 0, W, side(), "zink")


def downpipe(b, x, z, y0, F1):
    b.tube([(x, y0, z), (x, y0, z - .1), (x, -.14, z - .5), (x, -.14, .22), (x, -.2, .08), (x, -.3, .04)], .048, "zink", 10)
    for q in range(1, int(z / 2.2)):
        b.lathe([(.05, q * 2.2 - .02), (.058, q * 2.2 - .02), (.058, q * 2.2 + .02), (.05, q * 2.2 + .02)], x, -.14, "zink", 10)


def rohr_attika(b, S, x):
    """Regenrohr einer Attika: Speier mit Kasten, Rohr mit Muffen und Schellen, durch das Gurtgesims geführt."""
    z = S["top"] + .30
    b.box(x - .06, -.06, z - .05, x + .06, .02, z + .05, "zink")
    b.prism([(x - .15, z + .12), (x + .15, z + .12), (x + .15, z - .10), (x + .06, z - .26), (x - .06, z - .26), (x - .15, z - .10)][::-1], [], .03, .24, front(), "zink")
    b.box(x - .17, -.26, z + .12, x + .17, -.01, z + .15, "zink")
    b.tube([(x, -.135, z - .24), (x, -.135, .30), (x, -.16, .16), (x, -.24, .07)], .046, "zink", 12)
    n = int((z - 1) / 1.9)
    for i in range(n + 1):
        q = 1.0 + i * (z - 1.6) / n
        b.lathe([(.046, q - .05), (.054, q - .05), (.056, q + .03), (.051, q + .05), (.046, q + .05)], x, -.135, "zink", 12)
        b.lathe([(.046, q - .30), (.058, q - .30), (.058, q - .265), (.046, q - .265)], x, -.135, "schmiedeeisen", 12)
        b.box(x - .012, -.09, q - .30, x + .012, .02, q - .265, "schmiedeeisen")


def roof(H):
    S = H.S
    W, top, kind = S["W"], S["top"], S["dach"]
    mat = S.get("ziegel", "dachziegel")
    b = MeshBuilder()
    r = random.Random(S["name"])
    if kind == "mansarde":
        old = h.F, h.TOP
        h.F, h.TOP = (S["F"] + [top] * 4)[:4], top
        g = h.House("tmp")
        h.roof(g, W, D, S.get("gauben", ()), r.random())
        for o in g.root.children:
            H.z(o.data, *o.matrix_local.translation)
        for o in list(g.root.children) + [g.root]:
            bpy.data.objects.remove(o)
        h.F, h.TOP = old
        return
    if kind == "trauf":                                       # First parallel zur Straße
        a, o = S.get("neigung", .95), .35
        y0, ym = -o, D / 2
        zr = top + (ym - y0) * a
        for s in (0, 1):
            Y = (lambda y: y) if s == 0 else (lambda y: D - y)
            b.prism([(Y(y0), top - .02), (Y(ym), zr), (Y(ym), zr - .16), (Y(y0 + .05), top - .16)], [], 0, W, side(), mat)
        for x0, x1 in ((0, .30), (W - .30, W)):
            b.prism([(.0, top - .1), (D, top - .1), (ym, zr - .12)], [], x0, x1, side(), S.get("seite", "ziegel"))
        b.tube([(0, ym, zr + .02), (W, ym, zr + .02)], .10, mat, 8)
        for x in S.get("gauben", ()):                         # Schleppgauben
            z0 = top + .55
            yg = (z0 - top) / a + y0 + .25
            w2, hh = .62, 1.15
            b.prism(rect(x - w2, z0 - .3, x + w2, z0 + hh), [rect(x - .42, z0 + .1, x + .42, z0 + hh - .12)], -yg, -yg - .12, front(), "lack_weiss")
            zt = z0 + hh
            ye = (zt + .35 - top) / a + y0 + .8
            for q in (-1, 1):
                b.prism([(yg, z0 - .3), (yg, zt), (ye, zt + .3)], [], x + q * w2 - .05, x + q * w2 + .05, side(), "schiefer")
            b.prism([(yg - .22, zt - .02), (ye, zt + .36), (ye, zt + .44), (yg - .22, zt + .06)], [], x - w2 - .14, x + w2 + .14, side(), mat)
            frame_rect(b, x - .42, z0 + .1, x + .42, z0 + hh - .12, .05, yg + .04, yg + .09, "lack_weiss")
            b.box(x - .015, yg + .04, z0 + .1, x + .015, yg + .09, z0 + hh - .12, "lack_weiss")
            b.box(x - .4, yg + .06, z0 + .12, x + .4, yg + .066, z0 + hh - .14, "fensterscheibe")
            b.box(x - .55, yg + .5, z0 - .1, x + .55, yg + .52, zt - .05, "wand_dunkel")
        gutter(b, W, top - .06)
        downpipe(b, W - .14, top - .1, -.40, S["F"][1])
        chimney(b, W * .28, D * .42, zr - 1.4, zr + .8)
        if W > 8:
            chimney(b, W * .78, D * .58, zr - 1.4, zr + .8)
    elif kind in ("giebel", "stufen"):                        # First senkrecht zur Straße
        a = S.get("neigung", 1.15)
        yf = -S.get("kragt", 0) * (len(S["F"]) - 1)
        zr = top + W / 2 * a
        if kind == "stufen":
            n = S.get("stufen", 5)
            p, sx, sz = [(0, top)], W / 2 / (n + .6), (zr + .9 - top) / n
            for i in range(n):
                p += [(i * sx, top + (i + 1) * sz), ((i + 1) * sx, top + (i + 1) * sz)]
            p += [(W - q[0], q[1]) for q in reversed(p[1:])]
            p.append((W, top))
            p = [q for i, q in enumerate(p) if i == 0 or math.dist(q, p[i - 1]) > 1e-4]
            hs = [arch(W / 2, top + .7, 1.1, 1.75, .55), rect(W / 2 - 2.35, top + .7, W / 2 - 1.45, top + 1.9), rect(W / 2 + 1.45, top + .7, W / 2 + 2.35, top + 1.9),
                  [(W / 2 + .36 * math.cos(TAU * i / 20), zr - 1.0 + .36 * math.sin(TAU * i / 20)) for i in range(20)]]
            b.prism(p, hs, 0, -.36, front(), S["wand"], S["wand"], S.get("stein", "stuck"))
            for i in range(n):
                for q in (1, -1):
                    c0, c1 = i * sx - .05, (i + 1) * sx + .04
                    c0, c1 = (c0, c1) if q > 0 else (W - c1, W - c0)
                    b.box(c0, -.07, top + (i + 1) * sz, c1, .43, top + (i + 1) * sz + .10, S.get("stein", "stuck"))
            H.z(piece("giebelbogen", lambda: arch_window(1.1, 1.75, .55, S.get("fenster", "lack_weiss")), 0), W / 2, 0, top + .7)
            H.z(piece("giebelbogenfasche_" + S.get("stein", "stuck"), lambda: arch_surround(1.1, 1.75, .55, S.get("stein", "stuck"), d=.04, a=.14), 0), W / 2, 0, top + .7)
            for q in (-1.9, 1.9):
                H.z(piece("giebelfenster", lambda: _bay_window(.9, 1.2, S.get("fenster", "lack_weiss")), 0), W / 2 + q, .06, top + .7)
            y0 = .3
        else:
            b.prism([(0, top - .02), (W, top - .02), (W / 2, zr - .1)], [rect(W / 2 - .5, top + .6, W / 2 + .5, top + 1.75)], -yf, -yf - .3, front(), S["wand"], "wand_innen", "fachwerk")
            H.z(piece("giebelfenster_fw", lambda: _bay_window(1.0, 1.15, S.get("fenster", "lack_weiss")), 0), W / 2, yf + .02, top + .6)
            y0 = yf - .45
            F_ = "fachwerk"
            for s in (-1, 1):                                  # Ortgangbretter und Kehlbalken
                b.prism([(W / 2 + s * (W / 2 + .30), top - .32), (W / 2 + s * (W / 2 + .30), top - .10), (W / 2, zr + .02), (W / 2, zr - .22)], [], -y0 - .0, -y0 + .05, front(), F_)
            if S.get("fachwerk"):
                b.box(.9, yf - .035, top + .30, W - .9, yf + .02, top + .46, F_)
                b.box(1.75, yf - .035, top + 1.85, W - 1.75, yf + .02, top + 2.0, F_)
                for x in (W / 2 - .6, W / 2 + .6):
                    b.box(x - .08, yf - .033, top, x + .08, yf + .02, top + 1.9, F_)
                b.box(W / 2 - .08, yf - .033, top + 2.0, W / 2 + .08, yf + .02, zr - .5, F_)
        for s in (-1, 1):
            q = [(W / 2, zr + .10), (W / 2, zr - .08), (W / 2 + s * (W / 2 + .30), top - .42 + .02), (W / 2 + s * (W / 2 + .30), top - .24)]
            if kind == "stufen":
                q = [(W / 2, zr - .2), (W / 2, zr - .36), (W / 2 + s * W / 2, top - .3), (W / 2 + s * W / 2, top - .14)]
            b.prism(q, [], -y0, -(D + .25), front(), mat)
        b.prism([(0, top - .1), (W, top - .1), (W / 2, zr - .3)], [], -D + .3, -D, front(), S.get("seite", "ziegel"))
        chimney(b, W * .70, D * .6, top + 1.2, zr + .7)
    else:                                                     # flach hinter Attika
        A = S.get("attika", .9)
        b.box(0, 0, top, W, .30, top + A, wand_material(S)) if not S.get("attika_form") else None
        if S.get("attika_form") == "schwung":                 # Jugendstilgiebel
            p = [(0, top), (W, top), (W, top + .8)]
            c = S.get("mitte", W / 2)
            n = 28
            p += [(x, float(attika_schwung(S, x))) for x in [W - i * W / n for i in range(1, n)]]
            p += [(0, top + .8)]
            b.prism(p, [[(c + .34 * math.cos(TAU * i / 20), top + 1.35 + .46 * math.sin(TAU * i / 20)) for i in range(20)]], 0, -.30, front(), wand_material(S))
            b.sweep(p[2:], [(.02, -.34), (.02, .07), (-.09, .10), (-.12, -.34)], front(), S.get("stein", "stuck"))
        elif S.get("attika_form") == "treppen":               # Art déco
            c = W / 2
            for w2, zz in ((W / 2, .9), (2.7, 1.7), (1.9, 2.4), (1.1, 3.0)):
                b.box(max(0, c - w2), -.02 * (4 - w2 / 2), top, min(W, c + w2), .30, top + zz, wand_material(S))
                b.box(max(0, c - w2) - (0 if w2 > 4 else .04), -.12, top + zz, min(W, c + w2) + (0 if w2 > 4 else .04), .34, top + zz + .08, S.get("stein", "stuck"))
        else:
            b.box(0, -.07, top + A, W, .36, top + A + .08, S.get("stein", "stuck"))
        if S.get("rohr"):
            rohr_attika(b, S, S["rohr"])
        b.box(0, .3, top - .05, W, D, top + .06, "bitumen")
        b.box(0, D - .25, top, W, D, top + .45, S.get("seite", "ziegel"))
        for x0, x1 in ((0, .25), (W - .25, W)):
            b.box(x0, .3, top, x1, D - .25, top + .45, S.get("seite", "ziegel"))
            b.box(x0 - .02, .3, top + .45, x1 + .02, D - .25, top + .49, "zink")
        b.box(W * .55, D * .5, top, W * .55 + 2.4, D * .5 + 2.6, top + 2.3, S.get("seite", "ziegel"))
        b.box(W * .55 - .1, D * .5 - .1, top + 2.3, W * .55 + 2.5, D * .5 + 2.7, top + 2.4, "bitumen")
        chimney(b, W * .25, D * .55, top, top + 1.6)
        import detail as de
        n, z = zlib.crc32(S["name"].replace("fern_", "").encode()), top + .06
        de.box_tuer(b, W * .55 + .5, D * .5, z)
        for i, (x, y) in enumerate(((.12, .16), (.42, .20), (.80, .28), (.12, .86), (.46, .88), (.30, .72))):
            (de.rohr if (n >> i) & 1 or i == 0 else de.pilz)(b, W * x, D * y, z)
        de.oberlicht(b, W * .30, D * .34, z, 1.2, 1.7) if n % 3 else de.geraet(b, W * .30, D * .34, z, 1.9, .95, 1.0, 2)
        de.luke(b, W * .62, D * .26, z)
        de.antenne(b, W * .55 + 1.9, D * .5 + 2.0, top + 2.4, 2.8, n)
        de.schuessel(b, W * .55 + .7, D * .5 + 1.2, top + 2.4, n % 7 * .3)
        de.laufsteg(b, W * .55 + .3, D * .5 - .8, W * .28, D * .5 - .8, z)
        for x in (.5, W - .5):
            de.gully(b, x, D - .7, z)
        de.gelaender(b, [(.45, D - .4), (W - .45, D - .4)], z, 1.15, False)
    H.z(to_mesh(b, "dach", 0))


# ---- Grundriss und Innenausbau ----------------------------------------------------------------------------
def layout(S):
    """Räume: Laden, Lager, Flur mit Treppe; 1. OG Wohnen, Schlafen, Bad, Kammer."""
    W, right = S["W"], S.get("flur", "r") == "r"
    X0, X1, Y1 = T - .1, W - T + .1, D - T
    if S.get("kino"):
        return dict(kino=True, shop=[X0, T, X1, Y1])
    sw = 2.66 if W >= 8.4 else 2.34
    if right:
        hx, sx = (X1 - sw, X1), (X0, X1 - sw - t)
    else:
        hx, sx = (X0, X0 + sw), (X0 + sw + t, X1)
    wide = sx[1] - sx[0] >= 4.6
    bw = 2.1
    P = dict(right=right, hall=[hx[0], T, hx[1], Y1], shop=[sx[0], T, sx[1], 8.2], store=[sx[0], 8.34, sx[1], Y1], wide=wide,
             living=[sx[0], T, sx[1], 7.3], small=[hx[0], T, hx[1], 5.86])
    if wide:
        P["bath"] = [sx[1] - bw, 7.44, sx[1], Y1] if right else [sx[0], 7.44, sx[0] + bw, Y1]
        P["bed"] = [sx[0], 7.44, sx[1] - bw - .12, Y1] if right else [sx[0] + bw + .12, 7.44, sx[1], Y1]
    else:
        P["bed"] = [sx[0], 7.44, sx[1], Y1]
        P["bath"] = P["small"]
    # Türen: (x, y, Wandrichtung 'x' = Wand läuft entlang x, Öffnungsgrad)
    P["door_store"] = (sx[1] - .75) if right else (sx[0] + .75)
    P["door_bath"] = sum(P["bath"][::2]) / 2 if wide else None
    P["door_bed"] = (P["bed"][2] - .8 if right else P["bed"][0] + .8) if wide else (sx[1] - .8 if right else sx[0] + .8)
    P["party"] = hx[0] - t if right else hx[1]                # Trennwand Laden/Flur, Unterkante in x
    return P


def erker_h(S, k):
    """Lichte Höhe der Öffnung zum Erker in Etage k."""
    F = S["F"]
    return round(min(2.65, (F[k + 1] - SLAB if k + 1 < len(F) else S["top"] - .25) - F[k] - .10), 2)


def rear_windows(S, P):
    """Hoffenster [(x Mitte, z, Breite, Höhe)]: Treppe auf halber Höhe, Schlafzimmer, Bad, Lager; auch für stockwerke.py."""
    F, out = S["F"], []
    if P.get("kino"):                                         # über dem Saal: Büro und Wohnung mit Fenstern zum Hof
        return [(x, F[k] + .85, 1.2, 1.7) for k in range(1, len(F)) for x in (2.2, S["W"] / 2, S["W"] - 2.2)]
    for k in range(len(F) - 1):
        out.append(((P["hall"][0] + P["hall"][2]) / 2, (F[k] + F[k + 1]) / 2 + 1.0, 1.1, 1.35))
    for k in range(1, len(F)):
        hoch = round((F[k + 1] - SLAB if k + 1 < len(F) else S["top"] - .25) - F[k] - .20, 2)      # Sturz unter der Decke, auch in niedrigen Etagen
        out.append(((P["bed"][0] + P["bed"][2]) / 2, F[k] + .85, 1.2, round(min(1.7, hoch - .85), 2)))
        if P["wide"]:
            out.append(((P["bath"][0] + P["bath"][2]) / 2, F[k] + 1.3, .8, round(min(1.2, hoch - 1.3), 2)))
    out.append(((P["store"][0] + P["store"][2]) / 2, 1.8, 1.1, 1.2))
    return out


# Wendeltreppe des Kinos: Mitte und Radius im Foyer, führt durch alle Decken bis ins oberste Geschoss
WENDEL = (1.52, 1.66, 1.02)


def leaf(H, x, y, z, rot, deg, live=True, m=None):
    """Innentür mit Zarge; Zargenursprung Mitte, Türblatt am linken Band."""
    H.w(piece("zarge_09x21", lambda: h.door_frame(.9, 2.1, t), .003), x, y, z, rot)
    M = local(x, y, z, rot) @ Matrix.Translation((-.41, .07, .01))
    me = piece("innentuer", lambda: panel_door(.82, 2.05, "lack_weiss", (.18, .46, .78)), .003)
    if live:
        H.put(me, *M.translation, rot, move=("dreh", deg))
    else:
        H.w(me, *M.translation, rot)


def interior(H):
    S, P, F, top = H.S, H.P, H.S["F"], H.S["top"]
    W = S["W"]
    X0, X1, Y1 = T - .1, W - T + .1, D - T
    c = dict(dict(laden="wand_laden", flur="wand_treppe", wohn="wand_kueche", bett="wand_schlaf", bad="wand_bad", klein="wand_flur",
                  boden="boden_laden", boden_og="parkett", boden_bad="boden_bad", fliese="fliesen"), **S.get("innen", {}))
    b = MeshBuilder()
    nf = len(F)
    ceil = [F[k + 1] - SLAB if k + 1 < nf else top - .25 for k in range(nf)]
    R = lambda q, *r: [q[0], q[1], *r, q[2], q[3]]
    if P.get("kino"):
        rear = H.rear = rear_windows(S, P)
        b.prism(rect(0, 0, W, top), [rect(x - w / 2, z, x + w / 2, z + hh) for x, z, w, hh in rear], -(D - T), -D, front(), "wand_innen", S.get("seite", "ziegel"), "stuck")
        zc = ceil[0]
        wx, wy, wr = WENDEL
        auge = [(wx + wr * math.cos(math.tau * i / 40), wy + wr * math.sin(math.tau * i / 40)) for i in range(40)]
        slab = lambda z0, z1, m: b.prism(rect(X0, T, X1, 3.7 if z0 == zc else Y1), [auge], z0, z1, plan(), m, m, "lack_weiss")
        b.box(X0, T, -.2, X1, 3.6, 0, "boden_laden")
        b.box(X0, 3.6, -.2, X1, Y1, 0, "teppich_kino")
        b.prism(notched(X0, 0, X1, zc, [(1.0, 2.3, 2.3), (W - 2.3, W - 1.0, 2.3)]), [], -3.6, -3.75, front(), "wand_kino", "wand_kinosaal")
        for q in ((X0, 3.75, X0 + .01, Y1), (X1 - .01, 3.75, X1, Y1), (X0, Y1 - .01, X1, Y1)):
            b.box(q[0], q[1], 0, q[2], q[3], zc, "wand_kinosaal")
        for q in ((X0, T, X0 + .01, 3.6), (X1 - .01, T, X1, 3.6)):
            b.box(q[0], q[1], 0, q[2], q[3], zc, "wand_kino")
        slab(zc, F[1], "decke")
        b.box(X0, 3.7, zc, X1, Y1, F[1], "wand_kinosaal")
        for k in range(1, nf - 1):
            slab(ceil[k], F[k + 1], "decke")
        b.box(X0, T, ceil[-1], X1, Y1, ceil[-1] + .2, "decke")
        H.w(to_mesh(b, "kern"))
        for x, zz, w, hh_ in rear:
            H.z(piece(f"hoffenster_{w}x{hh_}", lambda: window(w, hh_), 0), x, D, zz, math.pi)
            H.z(piece(f"hofsohlbank_{w}", lambda: _plain_sill(w), 0), x, D, zz, math.pi)
        return
    hx0, hx1 = P["hall"][0], P["hall"][2]
    sx0, sx1 = P["shop"][0], P["shop"][2]
    pw = P["party"]
    # Rückwand mit Fenstern: Treppe auf halber Höhe, Schlafzimmer, Bad, Lager
    rear = H.rear = rear_windows(S, P)
    b.prism(rect(0, 0, W, top), [rect(x - w / 2, z, x + w / 2, z + hh) for x, z, w, hh in rear], -(D - T), -D, front(), "wand_innen", S.get("hinten", "putz_d"), "stuck")
    # Erdgeschoss
    b.box(pw, T, 0, pw + t, Y1, ceil[0], "wand_treppe")
    b.prism(notched(sx0, 0, sx1, ceil[0], [(P["door_store"] - .45, P["door_store"] + .45, 2.1)]), [], -8.2, -8.34, front(), c["laden"], "wand_innen", "lack_weiss")
    e = .008
    inner = pw if P["right"] else pw + t
    a0, a1 = (inner - e, inner) if P["right"] else (inner, inner + e)
    b.box(a0, T, 0, a1, 8.2, ceil[0], c["laden"])
    o0, o1 = (sx0, sx0 + e) if P["right"] else (sx1 - e, sx1)
    b.box(o0, T, 0, o1, 8.2, ceil[0], c["laden"])
    g = [(q["x"] - q["w"] / 2, q["x"] + q["w"] / 2, q["h"]) for q in S["eg"] if q.get("s", 0) < .02 and not q.get("rise")]
    if not any(q.get("rise") or q.get("s", 0) > .02 for q in S["eg"]):
        for x0, x1, m in ((sx0, sx1, c["laden"]), (hx0, hx1, c["flur"])):
            b.prism(notched(x0, 0, x1, ceil[0], sorted(q for q in g if q[0] > x0 - .05 and q[1] < x1 + .05)), [], -T, -T - e, front(), m)
    b.box(sx0, T, -.2, sx1, 8.27, 0, c["boden"])
    b.box(sx0, 8.27, -.2, sx1, Y1, 0, "boden_flur")
    b.box(min(pw, hx0), T, -.2, max(pw + t, hx1), Y1, 0, "boden_flur")
    for q in S["eg"]:                                         # Schwellenbereich in der Wandstärke
        if q.get("s", 0) < .02:
            b.box(q["x"] - q["w"] / 2, .0, -.19, q["x"] + q["w"] / 2, T, -.001, "granit")
    # Obergeschosse
    YL = 7.05
    for k in range(1, nf):
        z, zt = F[k], ceil[k]
        fl = c["boden_og"] if k == 1 else "parkett"
        b.box(sx0 - (0 if P["right"] else t), T, z - .06, sx1 + (t if P["right"] else 0), 7.37, z, fl)
        b.box(sx0, 7.37, z - .06, sx1, Y1, z, fl)
        b.box(hx0, T, z - .06, hx1, 5.93, z, fl if P["wide"] else c["boden_bad"])
        b.box(hx0, 5.93, z - .06, hx1, YL, z, "eiche_dunkel")
        b.box(sx0 - t, T, ceil[k - 1], sx1 + t, Y1, z - .06, "decke")
        b.box(hx0, T, ceil[k - 1], hx1, YL, z - .06, "decke")
        if k > 1:                                             # Wände, Türen und Einrichtung ab dem 2. OG: stockwerke.py
            continue
        dr = (6.15, 7.05, z + 2.1)
        d2 = (3.05, 3.95, z + 2.1)
        w1, w2 = (c["wohn"], c["flur"]) if P["right"] else (c["flur"], c["wohn"])
        b.prism(notched(T, z, Y1, zt, [d2, dr]), [], pw, pw + t, side(), w1, w2, "lack_weiss")
        b.box(hx0, 5.86, z, hx1, 6.0, zt, c["flur"])
        leaf(H, pw + t if P["right"] else pw + t, 6.6, z, math.pi / 2, 88 if P["right"] else -88)
        leaf(H, pw + t, 3.5, z, math.pi / 2, -88 if P["right"] else 88)
        db = [(P["door_bed"] - .45, P["door_bed"] + .45, z + 2.1)]
        if P["wide"]:
            db.append((P["door_bath"] - .45, P["door_bath"] + .45, z + 2.1))
        b.prism(notched(sx0, z, sx1, zt, sorted(db)), [], -7.3, -7.44, front(), c["wohn"], c["bett"], "lack_weiss")
        for d in db:
            leaf(H, (d[0] + d[1]) / 2, 7.3, z, 0, 88)
        if P["wide"]:
            xb = P["bath"][0] - .12 if P["right"] else P["bath"][2]
            b.box(xb, 7.44, z, xb + .12, Y1, zt, c["bett"])
        # Farbschichten
        south = lambda x0, x1, m: b.prism(rect(x0, z, x1, zt), [_clip(hole(q, x, zz), x0, x1, z, zt) for kk, _, x, zz, q in upper_openings(S) if kk == 1 and x0 < x < x1]
                                          + ([rect(S["erker"]["x"] - 1.0, z + .02, S["erker"]["x"] + 1.0, z + erker_h(S, 1))] if S.get("erker") and x0 < S["erker"]["x"] < x1 else []),
                                          -T, -T - e, front(), m)
        north = lambda x0, x1, m: b.prism(rect(x0, z, x1, zt), [rect(x - w / 2, zz, x + w / 2, zz + hh) for x, zz, w, hh in rear if x0 < x < x1 and z < zz < zt], -Y1, -Y1 + e, front(), m)
        south(sx0, sx1, c["wohn"])
        south(hx0, hx1, c["klein"] if P["wide"] else c["bad"])
        out_x = (sx0, sx0 + e) if P["right"] else (sx1 - e, sx1)
        b.box(out_x[0], T, z, out_x[1], 7.3, zt, c["wohn"])
        q = P["bed"]
        north(q[0], q[2], c["bett"])
        b.box(out_x[0], 7.44, z, out_x[1], Y1, zt, c["bett"])
        q = P["bath"]
        if P["wide"]:
            north(q[0], q[2], c["bad"])
        for x0, x1 in ((q[0], q[0] + .012), (q[2] - .012, q[2])):   # Fliesensockel im Bad
            if P["wide"]:
                b.box(x0, q[1], z, x1, q[3], z + 1.4, c["fliese"])
        b.box(q[0], q[1], z, q[2], q[3], z + .004, c["boden_bad"])
    b.box(X0, T, ceil[-1], X1, Y1, ceil[-1] + .2, "decke")
    H.w(to_mesh(b, "kern"))
    for k in range(nf - 1):                                   # Treppen
        s, ye, zm = h.stairs(hx0 + .01, hx1 - .01, YL, F[k], F[k + 1], Y1, True)
        H.z(to_mesh(s, "treppe"))
        H.stairs.append(dict(x0=hx0, x1=hx1, y0=YL, z0=F[k], z1=F[k + 1], ye=ye, zm=zm, D1=Y1))
    b = MeshBuilder()
    b.add(railing((hx1 - hx0) / 2, .95, fine=False), Matrix.Translation(((hx0 + hx1) / 2, YL - .05, F[-1])))
    H.w(to_mesh(b, "podest"))
    leaf(H, P["door_store"], 8.2, 0, 0, 88)
    # Leisten, Fensterbekleidung, Heizkörper, Vorhänge
    b = MeshBuilder()
    z, hh = F[1], ceil[1] - F[1]
    q = P["living"]
    s_in, s_out = ("O", "W") if P["right"] else ("W", "O")
    gaps = [("N", d[0] - .1, d[1] + .1) for d in db]
    room_doors = [(s_in, 6.05, 7.15), (s_in, 2.95, 4.05)]
    bay_gap = [("S", S["erker"]["x"] - 1.05, S["erker"]["x"] + 1.05)] if S.get("erker") else []
    bay_gap += [("S", x - q_["w"] / 2 - .1, x + q_["w"] / 2 + .1) for kk, _, x, _, q_ in upper_openings(S) if kk == 1 and q_.get("s", 1) < .1]
    f_l = [g for g in bay_gap if q[0] < g[1] and g[2] < q[2]]
    h.room_trim(b, q[0], q[1], q[2], q[3], z, hh, gaps + room_doors + f_l, S.get("stuckhoehe", .16))
    q = P["bed"]
    h.room_trim(b, q[0], q[1], q[2], q[3], z, hh, [("S", P["door_bed"] - .55, P["door_bed"] + .55)], .10)
    q = P["small"]
    h.room_trim(b, q[0], q[1], q[2], q[3], z, hh, [("W" if P["right"] else "O", 2.95, 4.05)] + [g for g in bay_gap if q[0] < g[1] and g[2] < q[2]], .10)
    q = P["shop"]
    dg = [("S", g_["x"] - g_["w"] / 2, g_["x"] + g_["w"] / 2) for g_ in S["eg"] if g_.get("s", 0) < .7 and q[0] < g_["x"] < q[2]]
    h.room_trim(b, q[0], q[1], q[2], q[3], 0, ceil[0], dg + [("N", P["door_store"] - .55, P["door_store"] + .55)], .18, True, S.get("paneel"), S.get("farbe", "lack_laden"))
    q = P["hall"]
    h.room_trim(b, q[0], q[1], q[2], 7.0, 0, ceil[0], [("S", q[0], q[2]), ("N", q[0], q[2])], .10)
    H.z(to_mesh(b, "leisten", .0))
    for x, zz, w, hh_ in rear:
        H.z(piece(f"hoffenster_{w}x{hh_}", lambda: window(w, hh_), 0), x, D, zz, math.pi)
        H.z(piece(f"hofsohlbank_{w}", lambda: _plain_sill(w), 0), x, D, zz, math.pi)
    curtains(H)
    x = (P["bed"][0] + P["bed"][2]) / 2
    hof = S.get("vorhaenge", ("vorhang", "vorhang_b"))[1]
    H.put(piece(f"gardine_hof_{hof}", lambda: curtain_set(1.2, 2.62, hof, 4)), x, Y1 - .13, F[1] + 2.68)


def curtains(H):
    S, F = H.S, H.S["F"]
    r = random.Random(S["name"] + "v")
    cols = S.get("vorhaenge", ("vorhang", "vorhang_b", "vorhang_c", "gardine"))
    for k, i, x, zz, o in upper_openings(S):
        w = o["w"]
        if k > 1 and not H.fern:                              # begehbare Stockwerke bringen ihre Vorhänge selbst mit
            continue
        if o.get("t") == "steel" or w > 1.9:
            continue
        hh_ = zz - F[k] + o["h"] + .10
        yo = T + .13
        if k == 1 and not H.fern:
            m = cols[0]
            H.put(piece(f"gardine_{m}_{w}_{hh_:.2f}", lambda: curtain_set(w, hh_ - .03, m, 2, not o.get("door"))), x, yo, F[1] + hh_, math.pi)
            if not o.get("door") and o.get("s", .8) > .6:
                H.w(piece(f"heizkoerper_{w:.1f}", lambda: radiator(max(.8, round((w - .1) / .1) * .1), .55), 0), x, T + .175, F[1], math.pi)
        elif r.random() < .9:
            m = r.choice(cols)
            H.z(piece(f"gardinefern_{m}_{w}_{hh_:.2f}_{i % 2}", lambda: h.far_curtain(w, hh_ - .03, m, i % 2), 0), x, yo, F[k] + hh_, math.pi)


def _plain_sill(w):
    b, X = MeshBuilder(), w / 2 + .12
    b.box(-X, -.10, -.06, X, .15, 0, "stuck")
    spur(b, -X, X, -.06, .8)
    return b


def _clip(p, x0, x1, z0, z1):
    return [(min(max(a, x0 + .001), x1 - .001), min(max(c, z0 + .002), z1 - .002)) for a, c in p]


def ground(H):
    """Ladenfronten, Haustür, Schilder, Markisen."""
    S, col = H.S, H.S.get("farbe", "lack_laden")
    F1 = S["F"][1]
    for q in S["eg"]:
        x, w, hh, art = q["x"], q["w"], q["h"], q["a"]
        if art == "fenster":
            H.w(piece(f"ladenfenster_{w}x{hh}_{col}", lambda: h.shop_window(w, hh, col), .003), x)
        elif art == "tuer":
            H.w(piece(f"ladeneingang_{w}x{hh}_{col}", lambda: h.shop_door(w, hh, col), .003), x)
            H.put(piece("ladentuer_" + col, lambda: panel_door(1.12, 2.5, col, (.30,), glazed=1), .003), x - .56, .15, .01, move=("dreh", 86))
        elif art == "modern":
            H.w(piece(f"glasfront_{w}x{hh}_{col}", lambda: modern_front(w, hh, col), .002), x)
        elif art == "moderntuer":
            H.w(piece(f"glaseingang_{w}x{hh}_{col}", lambda: modern_door_frame(w, hh, 1.1, col), .002), x)
            H.put(piece("ladentuer_glas_" + col, lambda: glass_door(1.1, col), .002), x - .55, .14, .01, move=("dreh", 88))
        elif art == "bogen":                                  # Bogenfenster bis fast zum Boden
            H.w(piece(f"bogenladen_{w}x{hh}_{col}", lambda: arch_window(w, hh, q["rise"], col, 1, True), .003), x)
            H.z(piece(f"bogenladenfasche_{w}x{hh}", lambda: arch_surround(w, hh, q["rise"], S.get("stein", "stuck")), 0), x)
        elif art == "bogentuer":
            H.w(piece(f"bogeneingang_{w}x{hh}_{col}", lambda: _arch_entry(w, hh, q["rise"], col), .003), x)
            H.z(piece(f"bogenladenfasche_{w}x{hh}", lambda: arch_surround(w, hh, q["rise"], S.get("stein", "stuck")), 0), x)
            H.put(piece("ladentuer_" + col, lambda: panel_door(1.12, 2.5, col, (.30,), glazed=1), .003), x - .56, .15, .01, move=("dreh", 86))
        elif art == "haus":
            dm = S.get("haustuer", "eiche_dunkel")
            zier = S.get("alt") is not None
            H.w(piece(f"hauseingang_{w}x{hh}_{dm}_{zier}", lambda: dye(h.entrance_frame(w, hh, not zier), {"eiche_dunkel": dm}), .003), x)
            if zier:                                          # Kopf oder Muschel über der Haustür
                H.z(ornament(H, "schlussstein", "stuck", S.get("tuerkopf", 1), 3500, mass=.70), x, 0, hh - .06)
            hd = lambda: panel_door(w / 2 - .085, 2.40, dm, (.22, .52), t=.06, glazed=1)
            H.put(piece(f"haustuer_{w}_{dm}", hd, .003), x - w / 2 + .08, .22, .01, move=("dreh", 86))
            H.put(piece(f"haustuer_r_{w}_{dm}", lambda: h.mirror(hd()), .003), x + w / 2 - .08, .22, .01, move=("dreh", -86))
    for m in S.get("markisen", ()):
        st = S.get("streifen", "markise_b")
        H.put(piece(f"markise_{m[1]}_{st}_{col}", lambda: h.awning(m[1], 1.2, .5, st, col), 0), m[0], -.04, m[2])
    g = S.get("schild")
    if g:
        w, hh = g.get("w", 3.0), g.get("h", .46)
        if g.get("brett", True):
            H.z(piece(f"schildbrett_{w}x{hh}_{col}", lambda: shopsign(w, hh, g.get("m", col)), .002), g["x"], -.0, g["z"])
        H.z(h.text_mesh(g["t"], g.get("gr", hh * .72), g.get("tm", "schriftgold"), .016, g.get("f")), g["x"], -.115 if g.get("brett", True) else -.05, g["z"] + hh / 2)
        if g.get("u"):
            H.z(h.text_mesh(g["u"], .13, g.get("tm", "schriftgold"), .008, g.get("fu")), g["x"], -.115 if g.get("brett", True) else -.04, g["z"] - .16 if not g.get("brett", True) else g["z"] + .09)
    n = S.get("nase")
    if n:
        H.z(piece("nasenschild_" + n["form"] + n.get("m", col), lambda: hanging_sign(n["form"], n.get("m", col)), .002), n["x"], 0, n["z"])
        for s in (-1, 1):
            H.z(h.text_mesh(n["t"], n.get("gr", .15), "schriftgold", .006, n.get("f")), n["x"] + s * .024, -.685, n["z"] - .27, s * math.pi / 2)


def _arch_entry(w, hh, rise, col):
    b, y = MeshBuilder(), .15
    k, s = 2.52, hh - rise
    b.sweep(arch(0, 0, w, hh, rise)[1:] + [(-w / 2, 0)], [(0, -y - .08), (0, -y), (.055, -y), (.055, -y - .08)], front(), col)
    b.box(-w / 2 + .04, y - .01, k, w / 2 - .04, y + .08, k + .09, col)
    b.prism(_clip(arch(0, .03, w - .06, hh - .06, rise - .02), -9, 9, k + .05, 99), [], -y - .035, -y - .041, front(), "fensterscheibe")
    b.box(-.02, y, k, .02, y + .06, hh - .05, col)
    for q in (-1, 1):
        a, c = sorted((q * .56, q * (w / 2 - .05)))
        if c - a > .05:
            b.box(a, y, 0, c, y + .08, .6, col)
            b.box(a, y + .035, .6, c, y + .041, k, "fensterscheibe")
        b.box(min(q * .56, q * .61), y - .005, 0, max(q * .56, q * .61), y + .08, k, col)
    b.box(-w / 2 - .02, -.12, -.16, w / 2 + .02, T, 0, "granit")
    return b


def backdrop(H):
    """Schlichter Raum hinter den Fernfassaden, damit man durch die Fenster nicht ins Leere sieht."""
    S, b = H.S, MeshBuilder()
    W, F, c = S["W"], S["F"], S.get("innen", {})
    for k, z in enumerate(F):
        zt = F[k + 1] if k + 1 < len(F) else S["top"]
        b.box(.3, 4.0, z, W - .3, 4.1, zt - .2, c.get("laden", "wand_kino") if k == 0 else c.get("wohn", "wand_innen"))
        b.box(.3, T, z - .02, W - .3, 4.0, z, c.get("boden", "dielen"))
        b.box(.3, T, zt - .22, W - .3, 4.0, zt - .2, "decke")
    x = 1.2
    while x < W - 1.8:
        b.box(x, 3.6, 0, x + 1.1, 4.0, 2.1, S.get("farbe", "eiche"))
        for i in range(4):
            b.box(x + .05, 3.58, .15 + i * .48, x + 1.05, 3.62, .45 + i * .48, ("lack_rot", "kiefer", "lack_blau", "wand_dunkel")[i])
        x += 1.7
    H.z(to_mesh(b, "kulisse"))


def build(S, fern=False):
    if S.get("alt") is not None:                              # Straßenseite mit gealterten Fassungen der Wandmaterialien
        neu = lambda m: m + "_a" if m.startswith(("putz_", "ziegel_", "sandstein")) else m
        S = dict(S, alt=copy.deepcopy(S["alt"]), wand=neu(S["wand"]), wand_eg=neu(S["wand_eg"]))
    H = Bau(S)
    H.fern, H.alt = fern, True
    H.P, H.stairs, H.rear = layout(S), [], []
    shell(H)
    if S.get("fachwerk"):
        timber(H)
    if S.get("erker"):
        bay(H)
    ground(H)
    if fern:
        backdrop(H)
        curtains(H)
    else:
        interior(H)
    roof(H)
    for f in S.get("extra", ()):
        f(H)
    if fern:
        H.finish()
        return H
    import laeden
    laeden.fit(H)
    H.finish()
    return H


# ---- Besonderheiten ---------------------------------------------------------------------------------------
def marquee(H):
    """Kinovordach mit Glühlampen, Titeltafel und senkrechter Leuchtschrift."""
    W, z = H.S["W"], 3.55
    b = MeshBuilder()
    x0, x1, d = W / 2 - 3.3, W / 2 + 3.3, 1.7
    b.box(x0, -d, z, x1, 0, z + .16, "lack_wein")
    b.box(x0 + .15, -d - .02, z + .16, x1 - .15, -.3, z + .95, "lack_creme")
    b.box(x0 - .05, -d - .05, z - .04, x1 + .05, 0, z + .03, "messing")
    for s in (x0 + .5, x1 - .5):
        b.tube([(s, -d + .3, z + .9), (s, 0, z + 2.3)], .018, "schmiedeeisen", 8)
    H.z(to_mesh(b, "vordach", .006))
    bulbs = MeshBuilder()
    n = 26
    for i in range(n + 1):
        bulbs.lathe([(.001, -.035), (.022, -.02), (.028, .0), (.018, .025)], x0 + .1 + i * (x1 - x0 - .2) / n, -d - .06, "leuchtschrift", 8)
    bulbs.v = [(p[0], p[1], p[2] + z + .08) for p in bulbs.v]
    for j in range(4):
        for i in range(12):
            m = MeshBuilder()
            m.lathe([(.001, z - .085), (.025, z - .07), (.03, z - .05), (.02, z - .035)], x0 + .4 + i * (x1 - x0 - .8) / 11, -.3 - j * .38, "leuchtschrift", 8)
            bulbs.add(m)
    H.z(to_mesh(bulbs, "lampen"))
    H.z(h.text_mesh("HEUTE:  NACHT ÜBER PARIS", .30, "lack_schwarz", .006, "BebasNeue"), W / 2, -d - .03, z + .69)
    H.z(h.text_mesh("20 UHR   ·   EINTRITT 5", .20, "lack_wein", .006, "BebasNeue"), W / 2, -d - .03, z + .35)
    b = MeshBuilder()                                         # Turmschild
    zt = H.S["top"] + 3.2
    b.box(W / 2 - .55, -1.02, 5.7, W / 2 + .55, -.10, zt, "lack_wein")
    for s in (-1, 1):
        b.box(W / 2 + s * .55 - .04, -1.07, 5.6, W / 2 + s * .55 + .04, -.05, zt + .1, "messing")
    H.z(to_mesh(b, "turm", .006))
    word = "LUMIÈRE"
    st = (zt - 6.3) / len(word)
    for i, ch in enumerate(word):
        H.z(h.text_mesh(ch, .95, "leuchtschrift", .03, "Limelight"), W / 2, -1.04, zt - .55 - i * st)
    piers = MeshBuilder()
    for x in (0.35, 2.55, 3.7, W - 3.7, W - 2.55, W - .35):
        piers.box(x - .16, -.14, 5.2, x + .16, .01, H.S["top"] + .9, "stein_hell")
    H.z(to_mesh(piers, "lisenen", .01))
    b = MeshBuilder()                                         # Verdunkelungsrollos im Bildwerferraum
    for k, i, x, zz, q in upper_openings(H.S):
        b.box(x - q["w"] / 2 - .1, T + .02, zz - .1, x + q["w"] / 2 + .1, T + .04, zz + q["h"] + .1, "stoff_leinen" if k == 1 else "wand_kino")
    H.z(to_mesh(b, "rollos"))


def hotel_sign(H):
    F, top = H.S["F"], H.S["top"]
    x, z1, z0 = H.S["W"] - .75, top - 1.6, F[1] + 1.2
    b = MeshBuilder()
    b.box(x - .10, -1.15, z0, x + .10, -.25, z1, "lack_petrol")
    for z in (z0 + .4, z1 - .4):
        b.box(x - .03, -.25, z - .03, x + .03, 0, z + .03, "schmiedeeisen")
    H.z(to_mesh(b, "schildkasten", .01))
    for s in (-1, 1):
        for i, ch in enumerate("HOTEL"):
            H.z(h.text_mesh(ch, .82, "leuchtrot", .02, "BebasNeue"), x + s * .115, -.70, z1 - .75 - i * (z1 - z0 - 1.2) / 4.4, s * math.pi / 2)


def balconies(*ks):
    def f(H):
        W = H.S["W"]
        for k in ks:
            H.z(piece(f"langbalkon_{W}", lambda: long_balcony(W - .7), 0), W / 2, 0, H.S["F"][k])
    return f


def pharmacy_cross(H):
    b = MeshBuilder()
    x, z = H.S["W"] - 3.3, 3.75
    b.box(x - .03, -1.0, z + .3, x + .03, 0, z + .36, "schmiedeeisen")
    for a, c, d, e in ((-.38, -.13, .38, .13), (-.13, -.38, .13, .38)):
        b.box(x - .06, -.75 + a, z - .1 + c, x + .06, -.75 + d, z - .1 + e, "leuchtgruen")
    H.z(to_mesh(b, "kreuz", .008))


def door_lamps(H):
    b = MeshBuilder()
    for q in H.S["eg"]:
        if q["a"] in ("haus", "bogentuer", "moderntuer"):
            for s in (-1, 1):
                x, z = q["x"] + s * (q["w"] / 2 + .42), 2.5
                if x < .2 or x > H.S["W"] - .2:
                    continue
                b.box(x - .05, -.03, z - .12, x + .05, 0, z + .12, "schmiedeeisen")
                b.tube([(x, -.02, z), (x, -.16, z + .10), (x, -.20, z + .02)], .010, "schmiedeeisen", 6)
                b.lathe([(.02, z + .04), (.075, z - .0), (.07, z - .02)], x, -.20, "schmiedeeisen", 12)
                b.lathe([(.055, z - .02), (.065, z - .10), (.04, z - .19), (.001, z - .20)], x, -.20, "leuchtweiss", 12)
    if b.f:
        H.z(to_mesh(b, "tuerlampen"))


# ---- Die Straße --------------------------------------------------------------------------------------------
R_, L_ = 1.65, 1.49                                           # Abstand Haustürmitte zur Hauskante (breites / schmales Treppenhaus)


def fw(x, w=2.8, hh=3.2):
    return dict(x=x, w=w, h=hh, a="fenster")


def ft(x, w=1.7, hh=3.2, a="tuer", **k):
    return dict(x=x, w=w, h=hh, a=a, **k)


NORD = [
    dict(name="kino", alt=dict(stellen=6, flicken=3, sperr=[(4.7, 5.4, 6.7, 14)]), rohr=.24, tuerkopf=3, W=11.4, F=[0, 5.4, 9.0], top=12.4, kino=True, laden="kino", wand="putz_weiss", wand_eg="fliesen_fassade", stein="stein_hell", farbe="lack_wein", fenster="lack_schwarz", dach="flach", attika_form="treppen",
         eg=[ft(1.8, 2.0, 3.0, "modern"), ft(4.35, 2.3, 3.0, "moderntuer"), ft(7.05, 2.3, 3.0, "moderntuer"), ft(9.6, 2.0, 3.0, "modern")], ax=[1.45, 9.95],
         og=[dict(t="steel", w=1.5, h=2.4, s=.7, nx=3, nz=6, st="rahmen"), dict(t="steel", w=1.5, h=2.1, s=.7, nx=3, nz=5, st="rahmen")], gesimse=[(5.2, .16, .10)], extra=[marquee], seite="ziegel_gelb"),
    dict(name="baeckerei", alt=dict(stellen=6, flicken=0, anteil=.03), tuerkopf=3, W=7.5, F=[0, 3.5, 6.3], top=9.0, laden="baeckerei", wand="putz_weiss", wand_eg="putz_weiss", stein="stuck", farbe="lack_ocker", fachwerk=True, kragt=.20, dach="giebel", neigung=1.25, ziegel="dachziegel", flur="r",
         eg=[fw(1.62, 1.9, 2.95), ft(3.72, 1.7, 2.95), ft(7.5 - L_, 1.3, 2.95, "haus")], ax=[1.15, 2.85, 4.65, 6.35], og=[dict(w=.95, h=1.35, s=.85), dict(w=.95, h=1.25, s=.85)],
         schild=dict(t="Boulangerie Moreau", x=2.65, z=2.98, w=3.9, h=.36, f="Lobster", gr=.27, tm="schriftgold"), nase=dict(form="rund", t="Pain", x=4.95, z=3.05, f="Lobster", gr=.17), haustuer="eiche_dunkel", stil=1, vorhaenge=("gardine", "vorhang_b"),
         innen=dict(laden="wand_kueche", boden="boden_terra", wohn="wand_familie", bett="wand_eltern", bad="wand_bad_gelb", boden_og="dielen", boden_bad="boden_terrazzo")),
    dict(name="buch", alt=dict(stellen=7, flicken=3), schmuck="schlicht", tuerkopf=0, W=8.7, F=[0, 4.2, 7.6, 10.8, 13.8], top=16.6, laden="buch", wand="ziegel_rot", wand_eg="stein_grau", stein="stein_hell", baender=.92, farbe="lack_petrol", dach="trauf", ziegel="schiefer_grau", neigung=1.1, gauben=[1.7, 4.35, 7.0], flur="l",
         eg=[ft(R_, 1.45, 3.15, "haus"), ft(4.25, 1.7, 3.3), fw(6.85, 2.9, 3.3)], ax=[1.5, 3.4, 5.3, 7.2], og=[dict(w=1.1, h=1.95, st="sturz"), dict(w=1.1, h=1.8, st="sturz"), dict(w=1.1, h=1.7, st="sturz"), dict(w=1.1, h=1.5, st="sturz")],
         gesimse=[(3.86, .30, .20), (16.0, .12, .10)], kranz="zahn", schild=dict(t="Librairie des Quais", x=5.8, z=3.36, w=4.9, h=.44, f="Playfair", gr=.28), nase=dict(form="eckig", t="Livres", x=8.3, z=3.4, f="Playfair", gr=.16), stil=2,
         innen=dict(laden="wand_gruen", boden="dielen", wohn="wand_blau", bett="wand_schlaf", bad="wand_bad", boden_og="parkett")),
    None,                                                     # hier steht das Probehaus (14,6 m)
    dict(name="wein", alt=dict(stellen=6, flicken=2), schmuck="schlicht", tuerkopf=2, W=10.0, F=[0, 4.5, 8.1, 11.5, 14.7], top=17.5, laden="wein", wand="sandstein", wand_eg="sandstein", stein="stein_hell", rustika=True, farbe="lack_wein", dach="mansarde", gauben=[2.0, 5.0, 8.0], flur="r",
         eg=[ft(1.85, 2.1, 3.6, "bogen", rise=1.05), ft(4.95, 2.1, 3.6, "bogentuer", rise=1.05), ft(10 - R_, 1.45, 3.15, "haus")], ax=[1.35, 3.8, 6.2, 8.65],
         og=[dict(w=1.2, h=2.0, st="gesims", tuer=(0, 1, 2, 3), ht=2.75, gitter=False), dict(w=1.2, h=2.0, st="schlicht", tuer=(1, 2), ht=2.6), dict(w=1.2, h=1.85, st="schlicht"), dict(w=1.2, h=1.7, tuer=(0, 1, 2, 3), ht=2.4, gitter=False)],
         gesimse=[(4.18, .32, .24), (7.9, .14, .10), (11.3, .14, .10), (14.4, .18, .14)], kranz="konsolen", extra=[balconies(1, 4), door_lamps], schild=dict(t="Caves Saint-Martin", x=3.4, z=3.70, w=5.6, h=.40, f="Cinzel", m="lack_wein", gr=.28),
         nase=dict(form="oval", t="Vins", x=6.35, z=3.5, m="lack_wein", f="Lobster", gr=.2), stil=1, vorhaenge=("vorhang_b", "gardine"), innen=dict(laden="wand_rot", boden="boden_flur", wohn="wand_familie", bett="wand_rot", bad="wand_bad", boden_og="parkett")),
    dict(name="blumen", alt=dict(stellen=5, flicken=1), tuerkopf=3, W=6.5, F=[0, 3.4], top=6.2, laden="blumen", wand="putz_rosa", wand_eg="putz_rosa", stein="stuck", farbe="lack_salbei", dach="trauf", ziegel="ziegel_ton", neigung=.85, gauben=[3.25], flur="r",
         eg=[ft(1.95, 2.7, 2.85), ft(6.5 - L_, 1.25, 2.85, "haus")], ax=[1.4, 3.3, 5.1], og=[dict(w=1.0, h=1.45, s=.8, st="rahmen", laden="lack_salbei", kasten=True)], gesimse=[(3.15, .14, .10)], kranz="einfach", haustuer="lack_salbei",
         schild=dict(t="Fleurs de Lucie", x=1.95, z=2.90, w=2.7, h=.34, f="Pacifico", gr=.22), markisen=(), stil=3, vorhaenge=("gardine", "vorhang_b"), innen=dict(laden="wand_weiss", boden="boden_terra", wohn="wand_rosa", bett="wand_schlaf", bad="wand_weiss", boden_og="dielen_hell"), hinten="putz_rosa"),
    dict(name="friseur", W=9.9, F=[0, 4.0, 7.4, 10.6], top=13.4, laden="friseur", wand="putz_gruen", wand_eg="fliesen_fassade", stein="stein_hell", farbe="lack_petrol", dach="flach", attika_form="schwung", mitte=4.95, alt=dict(stellen=8, flicken=3, seed=9), schmuck="reich", rohr=.24, flur="l", fenster="lack_creme",
         eg=[ft(R_, 1.45, 3.1, "haus"), ft(4.3, 1.7, 3.1), fw(7.25, 3.6, 3.1)], ax=[1.55, 4.95, 8.35], og=[dict(t="arch", w=1.35, h=2.15, rise=.67, st="bogen", s=.7), dict(t="arch", w=1.35, h=2.1, rise=.67, st="bogen", s=.7), dict(t="arch", w=1.35, h=1.8, rise=.67, st="bogen", s=.7)],
         erker=dict(x=4.95, k=(1, 2, 3)), gesimse=[(3.72, .26, .16)], schild=dict(t="Salon Colette", x=7.75, z=3.16, w=3.5, h=.42, f="PoiretOne", gr=.34), nase=dict(form="oval", t="Coiffeur", x=9.55, z=3.3, f="PoiretOne", gr=.15), haustuer="lack_petrol", stil=0,
         vorhaenge=("vorhang_d", "vorhang_b"), innen=dict(laden="wand_rosa", boden="boden_schach", wohn="wand_gruen", bett="wand_eltern", bad="wand_bad", boden_og="parkett_schraeg")),
]
SUED = [
    dict(name="hotel", alt=dict(stellen=7, flicken=3, anteil=.02), schmuck="schlicht", W=12.0, F=[0, 4.6, 8.0, 11.2, 14.4, 17.4], top=20.2, laden="hotel", wand="putz_weiss", wand_eg="stein_hell", stein="stuck", rustika=True, quader=True, farbe="lack_petrol", dach="mansarde", gauben=[1.8, 4.6, 7.4, 10.2], flur="l",
         eg=[ft(R_, 1.45, 3.2, "haus"), fw(4.75, 2.6, 3.4), ft(7.45, 1.9, 3.4), fw(10.15, 2.6, 3.4)], ax=[1.5, 3.75, 6.0, 8.25, 10.5],
         og=[dict(w=1.15, h=1.95, st="giebel", tuer=(2,), ht=2.7), dict(w=1.15, h=1.9, st="gesims", tuer=(1, 3)), dict(w=1.15, h=1.8, st="gesims"), dict(w=1.15, h=1.7, st="schlicht"), dict(w=1.15, h=1.6)],
         gesimse=[(4.3, .30, .22), (14.1, .16, .12)], kranz="konsolen", extra=[hotel_sign, door_lamps], markisen=[(4.75, 2.7, 3.45), (7.45, 2.0, 3.45), (10.15, 2.7, 3.45)], streifen="markise_rot", schild=dict(t="Hôtel du Pont Neuf", x=7.45, z=3.98, brett=False, h=.4, gr=.40, f="Cinzel", tm="schriftgold"),
         stil=1, vorhaenge=("vorhang", "vorhang_b"), innen=dict(laden="wand_salon", boden="boden_schach", wohn="wand_salon", bett="wand_rot", bad="wand_bad", boden_og="parkett"), paneel=1.05),
    dict(name="gemuese", alt=dict(stellen=7, flicken=2), tuerkopf=3, W=8.6, F=[0, 3.9, 7.0, 10.0], top=12.7, laden="gemuese", wand="ziegel_gelb", wand_eg="ziegel_gelb", stein="stein_hell", farbe="lack_taube", dach="trauf", ziegel="ziegel_ton", neigung=.8, flur="r",
         eg=[fw(1.75, 2.4, 3.0), ft(4.25, 1.8, 3.0), ft(8.6 - R_, 1.35, 3.0, "haus")], ax=[1.5, 4.3, 7.1], og=[dict(w=1.1, h=1.75, st="sturz", laden="lack_taube", kasten=True), dict(w=1.1, h=1.65, st="sturz", laden="lack_taube"), dict(w=1.1, h=1.4, st="sturz", laden="lack_taube")],
         gesimse=[(3.62, .16, .12)], kranz="ziegel", markisen=[(3.0, 5.0, 3.05)], streifen="markise_blau", schild=dict(t="Primeur Dubois", x=3.0, z=3.16, w=4.6, h=.40, f="AbrilFatface", gr=.28), haustuer="lack_taube", stil=3,
         innen=dict(laden="wand_weiss", boden="boden_flur", wohn="wand_kueche", bett="wand_kind", bad="wand_bad", boden_og="dielen")),
    dict(name="schreiner", alt=dict(stellen=8, flicken=4), rohr=.22, tuerkopf=0, W=9.5, F=[0, 4.6, 8.4, 12.0], top=15.4, laden="schreiner", wand="ziegel_dunkel", wand_eg="ziegel_dunkel", stein="stein_grau", farbe="lack_anthrazit", fenster="lack_schwarz", dach="flach", flur="l", attika=1.0,
         eg=[ft(R_, 1.45, 3.1, "haus"), ft(4.4, 1.9, 3.5, "moderntuer"), ft(7.35, 3.3, 3.5, "modern")], ax=[1.7, 4.75, 7.8], og=[dict(t="steel", w=2.3, h=2.5, s=.55, nx=5, nz=5, st="rahmen"), dict(t="steel", w=2.3, h=2.4, s=.55, nx=5, nz=5, st="rahmen"), dict(t="steel", w=2.3, h=2.2, s=.55, nx=5, nz=5, st="rahmen")],
         gesimse=[(4.3, .16, .10)], kranz="ziegel", schild=dict(t="ATELIER DU BOIS", x=6.4, z=3.66, brett=False, h=.5, gr=.55, f="BebasNeue", tm="lack_schwarz"), haustuer="lack_anthrazit", stil=2, vorhaenge=("vorhang_b", "vorhang_c"),
         innen=dict(laden="ziegel_weiss", boden="boden_beton", wohn="ziegel_weiss", bett="wand_innen", bad="wand_innen", klein="ziegel_weiss", boden_og="dielen", fliese="fliesen_gruen")),
    dict(name="brasserie", alt=dict(stellen=7, flicken=2, anteil=.026), schmuck="schlicht", tuerkopf=2, W=12.0, F=[0, 4.3, 8.0, 11.3], top=14.1, laden="brasserie", wand="putz_ocker", wand_eg="putz_ocker", stein="stuck", quader=True, farbe="lack_wein", dach="mansarde", gauben=[2.2, 6.0, 9.8], flur="r",
         eg=[fw(1.95, 2.9, 3.3), ft(4.55, 1.8, 3.3), fw(7.15, 2.9, 3.3), ft(12 - R_, 1.45, 3.15, "haus")], ax=[1.6, 4.55, 7.45, 10.4],
         og=[dict(t="arch", w=1.5, h=2.55, s=.45, rise=.75, st="bogen"), dict(w=1.25, h=1.9, st="gesims", tuer=(1, 2)), dict(w=1.25, h=1.65, st="schlicht")], gesimse=[(4.02, .28, .18), (7.75, .18, .14)], kranz="zahn", extra=[door_lamps],
         markisen=[(1.95, 3.0, 3.35), (4.55, 1.9, 3.35), (7.15, 3.0, 3.35)], streifen="markise_rot", schild=dict(t="Brasserie Le Coq Rouge", x=4.55, z=3.42, w=7.6, h=.44, f="Limelight", gr=.32), nase=dict(form="rund", t="Bar", x=8.95, z=3.5, f="Limelight", gr=.19), stil=0,
         vorhaenge=("vorhang", "vorhang_d"), innen=dict(laden="wand_rot", boden="boden_schach", wohn="wand_kueche", bett="wand_gruen", bad="wand_bad", boden_og="parkett"), paneel=1.1),
    dict(name="uhren", alt=dict(stellen=6, flicken=2, seed=4), schmuck="schlicht", tuerkopf=0, W=7.0, F=[0, 3.7, 6.7, 9.7], top=12.3, laden="uhren", wand="putz_blau", wand_eg="stein_grau", stein="stuck", farbe="lack_schwarz", dach="trauf", ziegel="schiefer_grau", neigung=1.0, gauben=[2.2, 4.8], flur="l",
         eg=[ft(L_, 1.3, 2.95, "haus"), ft(3.75, 1.6, 3.0), fw(5.7, 2.0, 3.0)], ax=[1.4, 3.5, 5.6], og=[dict(w=1.0, h=1.7, st="rahmen", laden="lack_weiss"), dict(w=1.0, h=1.6, st="rahmen", laden="lack_weiss"), dict(w=1.0, h=1.35, st="rahmen")],
         gesimse=[(3.42, .20, .14)], kranz="einfach", schild=dict(t="Horloger Petit", x=4.75, z=3.05, w=3.7, h=.36, f="Playfair", gr=.25), nase=dict(form="rund", t="XII", x=2.55, z=3.15, f="Cinzel", gr=.17), haustuer="lack_schwarz", stil=1,
         innen=dict(laden="wand_blau", boden="parkett", wohn="wand_salon", bett="wand_schlaf", bad="wand_bad", boden_og="parkett")),
    dict(name="apotheke", alt=dict(stellen=2, flicken=2, anteil=.006), W=10.5, F=[0, 3.9, 6.9, 9.9, 12.9], top=15.7, laden="apotheke", wand="putz_grau", wand_eg="stein_hell", stein="stein_hell", farbe="lack_weiss", fenster="lack_anthrazit", dach="flach", flur="r", sockel=False, attika=.6,
         eg=[ft(1.85, 2.6, 3.1, "modern"), ft(4.6, 2.2, 3.1, "moderntuer"), ft(6.75, 1.4, 3.1, "modern"), ft(10.5 - R_, 1.5, 3.1, "haus")], ax=[1.95, 5.2, 8.5],
         og=[dict(t="modern", w=2.5, h=1.7, s=.8, st="rahmen"), dict(t="modern", w=2.5, h=1.7, s=.8, st="rahmen"), dict(t="modern", w=2.5, h=1.7, s=.8, st="rahmen"), dict(t="modern", w=2.5, h=1.6, s=.8, st="rahmen")], gesimse=[], extra=[pharmacy_cross],
         schild=dict(t="PHARMACIE", x=4.2, z=3.28, brett=False, h=.4, gr=.46, f="BebasNeue", tm="leuchtgruen"), stil=0, vorhaenge=("vorhang_c", "gardine"), innen=dict(laden="wand_weiss", boden="boden_terrazzo", wohn="wand_weiss", bett="wand_schlaf", bad="wand_bad", boden_og="parkett_schraeg", fliese="fliesen_bad")),
    dict(name="spielzeug", alt=dict(stellen=6, flicken=2), schmuck="schlicht", tuerkopf=2, W=9.0, F=[0, 4.0, 7.3], top=10.3, laden="spielzeug", wand="ziegel_bunt", wand_eg="ziegel_bunt", stein="stein_hell", farbe="lack_rot", dach="stufen", ziegel="dachziegel", neigung=1.1, stufen=5, flur="l",
         eg=[ft(R_, 1.45, 3.1, "haus"), ft(4.35, 1.7, 3.2), fw(7.0, 2.8, 3.2)], ax=[1.7, 4.5, 7.3], og=[dict(t="arch", w=1.3, h=2.0, rise=.35, st="bogen"), dict(t="arch", w=1.3, h=1.8, rise=.35, st="bogen")], gesimse=[(3.72, .20, .14), (10.1, .18, .12)],
         schild=dict(t="Jouets Pinocchio", x=5.7, z=3.26, w=5.0, h=.42, f="Lobster", gr=.32, tm="lack_creme"), nase=dict(form="eckig", t="Jouets", x=8.7, z=3.4, m="lack_blau", f="Lobster", gr=.17), haustuer="lack_blau", stil=3,
         innen=dict(laden="wand_kind", boden="dielen_hell", wohn="wand_familie", bett="wand_kind", bad="wand_bad", boden_og="dielen_hell")),
]


def ferne(out):
    """Alle Häuser noch einmal ohne Innenräume für die Straßenabschnitte links und rechts."""
    roots = []
    for S in NORD + SUED:
        if S:
            H = build(dict(S, name="fern_" + S["name"]), True)
            roots.append(H.root)
            print(H.name, sum(sum(len(p.vertices) - 2 for p in o.data.polygons) for o in H.root.children))
    h.export(roots, os.path.join(out, "fern.glb"))


def main(out):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    only = set(sys.argv[2].split(",")) if len(sys.argv) > 2 else None
    houses, data = [], []
    x = -27.6
    for S in NORD:
        if S is None:
            x += 14.6
            continue
        houses.append((S, x, 0, 0.0))
        x += S["W"]
    x = -27.6
    for S in SUED:
        houses.append((S, x + S["W"], -19.0, math.pi))
        x += S["W"]
    roots = []
    for S, x, y, rot in houses:
        if only and S["name"] not in only:
            continue
        H = build(S)
        if H.putz:                                            # Maske fürs Material, Zeile gehört in src/materials.gd
            print(putz.bericht(H.putz), "\n   ", putz.maske(H.putz, os.path.join(out, "masken")))
        H.root.matrix_world = Matrix.Translation((x, y, 0)) @ Matrix.Rotation(rot, 4, "Z")
        roots.append(H.root)
        tris = sum(sum(len(p.vertices) - 2 for p in o.data.polygons) for o in H.root.children)
        print(f"{S['name']:12s} {tris:7d} Dreiecke, {len(H.root.children)} Objekte, {len(H.props)} Gegenstände, {len(H.fruit)} Früchte")
        data.append(dict(name=S["name"], x=x, y=y, rot=rot, W=S["W"], F=S["F"], top=S["top"], laden=S["laden"], raeume={k: v for k, v in H.P.items() if isinstance(v, list)},
                         treppen=H.stairs, dinge=H.props, lampen=H.lamps, teppiche=H.rugs, obst=H.fruit, lichter=H.lights,
                         tueren=[dict(x=q["x"], w=q["w"], a=q["a"]) for q in S["eg"]]))
    bpy.context.view_layer.update()
    os.makedirs(out, exist_ok=True)
    h.export(roots, os.path.join(out, "strasse.glb"))
    if "stuck" in sys.modules:
        sys.modules["stuck"].atlas_speichern(os.path.join(out, "..", "textures", "stuck_orn", "stuck_orn.png"))
    if not only:
        ferne(out)
    json.dump(data, open(os.path.join(out, "strasse.json"), "w"), ensure_ascii=False, separators=(",", ":"))


if __name__ == "__main__":
    sys.modules["strasse"] = sys.modules["__main__"]
    main(sys.argv[1])
