"""Abfertigungsgebäude des Flughafens: Halle, Check-in, Sicherheitskontrolle, Duty-free, Gates, Gepäckausgabe.

Aufruf: python flughafen.py <zielordner>  ->  terminal.glb, terminal.json
Koordinaten: x entlang der Fassade, y vom Vorplatz zum Vorfeld, z nach oben. Erdgeschoss z = 0, Gateebene z = 5.
"""
import json
import math
import os
import random
import sys

import bpy
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from flugkern import *  # noqa: E402,F403

X, D, UP, SLAB = 66.0, 46.0, 5.0, .45
HALF = math.pi / 2


class Bau:
    """Sammelt feste Netze je Bereich, bewegliche Teile, Kollisionen, aufgestellte Modelle, Lampen und Anzeigen."""

    def __init__(self, name):
        self.B = Baum(name)
        self.fest, self.teile, self.kasten, self.dinge, self.lampen, self.extra, self.muster = {}, [], [], [], [], {}, {}

    def z(self, zone):
        return self.fest.setdefault(zone, Netz())

    def teil(self, name, net, T, **kw):
        """Bewegliches Teil; kw: art, achse, grad, weg, text, aktion ..."""
        self.B.put(name, net, T, local=True)
        self.teile.append(dict(n=name, **kw))

    def viel(self, name, net, T):
        """Oft wiederholtes Netz: einmal als Vorlage im Modell, die Lagen stehen in der JSON-Datei (Godot stapelt sie). net: Funktion."""
        if name not in self.muster:
            self.muster[name] = []
            self.B.put("muster_" + name, net(), at(0, 0, -50), local=True)
        M = np.asarray(T, float)
        self.muster[name].append([round(float(v), 4) for v in M[:3, :].T.reshape(-1)])

    def wand(self, x0, y0, z0, x1, y1, z1):
        """Kollisionskasten."""
        self.kasten.append([round(v, 3) for v in (min(x0, x1), min(y0, y1), min(z0, z1), max(x0, x1), max(y0, y1), max(z0, z1))])

    def ding(self, n, x, y, z=0, deg=0, **o):
        self.dinge.append([n, round(x, 3), round(y, 3), round(z, 3), round(deg, 1), o])

    def lampe(self, x, y, z, e=1.0, r=9.0, **o):
        self.lampen.append([round(x, 2), round(y, 2), round(z, 2), e, r, o])

    def schirm(self, name, x, y, z, w, h, rz=0, rx=0, rahmen=True, zone="schirme"):
        """Anzeige: Fläche mit UV 0..1, dazu Gehäuse. Betrachter bei -y (vor Drehung)."""
        T = at(x, y, z, rz, rx)
        if rahmen:
            b = Netz().rbox((0, .035, 0), (w + .05, .06, h + .05), "flug_dunkel", .012)
            self.z(zone).add(b, T)
        q = Netz()
        P = [(e * w / 2, 0, f * h / 2) for e, f in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        q.raw(P, [(0, -1, 0)] * 4, [(0, 0), (1, 0), (1, 1), (0, 1)], [(0, 1, 2), (0, 2, 3)], "schirm")
        self.B.put("anz_" + name, q, T, local=True)

    HUELLE = ("front", "paneele", "vorfeldseite", "lamellen", "dach", "traeger", "giebel", "stuetzen", "mobile")
    SCHATTENLOS = ("glas", "schirm", "leuchten", "schilder", "markierung", "name", "absperrung", "einlagen", "matten", "teppiche", "plakate")

    def schatten(self):
        """Schattennetze: alle festen Teile ohne Material, in Abschnitte von 20 m geteilt. A = Gebäudehülle, B = Einrichtung."""
        zellen = {}
        for k, b in self.fest.items():
            if any(w in k for w in self.SCHATTENLOS):
                continue
            art = "A" if k.startswith(self.HUELLE) else "B"
            for P, F in b.koerper(("glas", "leucht", "teppich", "schirm")):
                d = P[F]
                lang = np.max(np.linalg.norm(d - np.roll(d, 1, axis=1), axis=2), axis=1)
                d = d[lang > .045]
                if not len(d):
                    continue
                c = d.mean(axis=1)
                z = np.where(c[:, 2] > 4.95, 1, 0) if art == "B" else np.zeros(len(c), int)
                key = np.stack([np.floor(c[:, 0] / 20), np.floor(c[:, 1] / 24), z], 1).astype(int)
                for u in np.unique(key, axis=0):
                    zellen.setdefault((art, *u.tolist()), []).append(d[(key == u).all(axis=1)])
        for (art, i, j, z), l in zellen.items():
            d = np.concatenate(l).reshape(-1, 3)
            P, inv = np.unique(np.round(d, 3), axis=0, return_inverse=True)
            F = inv.reshape(-1, 3)
            F = F[(F[:, 0] != F[:, 1]) & (F[:, 1] != F[:, 2]) & (F[:, 0] != F[:, 2])]
            q = Netz()
            q.raw(P, np.tile((0., 0., 1.), (len(P), 1)), np.zeros((len(P), 2)), F, "schattennetz")
            self.B.put(f"schatten{art}_{i + 50}_{j + 50}_{z}", q)

    def fertig(self, out, name):
        self.schatten()
        for k, b in self.fest.items():
            self.B.put("fest_" + k, b)
        tris = sum(len(o.data.polygons) for o in self.B.root.children_recursive if o.data)
        print(name, tris, "Dreiecke", len(self.B.root.children_recursive), "Teile")
        export([self.B.root], os.path.join(out, name + ".glb"))
        json.dump(dict(teile=self.teile, kasten=self.kasten, dinge=self.dinge, lampen=self.lampen, muster=self.muster, **self.extra), open(os.path.join(out, name + ".json"), "w"), ensure_ascii=False, separators=(",", ":"))


# ---- Zeichen und Schilder ----------------------------------------------------------------------------------------------
def picto(kind):
    if kind == "flug":
        return [[(0, .5), (.06, .38), (.06, .14), (.46, -.12), (.46, -.22), (.06, -.09), (.05, -.33), (.16, -.42), (.16, -.49), (0, -.44), (-.16, -.49), (-.16, -.42), (-.05, -.33), (-.06, -.09), (-.46, -.22), (-.46, -.12), (-.06, .14), (-.06, .38)][::-1]]
    if kind == "koffer":
        return [rrect(-.36, -.34, .36, .22, .06, 4), rrect(-.16, .22, -.09, .36, .001, 1), rrect(.09, .22, .16, .36, .001, 1), rrect(-.16, .33, .16, .40, .001, 1)]
    if kind == "tasse":
        return [rrect(-.30, -.20, .16, .22, .08, 4), rrect(.18, -.06, .32, .14, .04, 3), rrect(-.38, -.36, .30, -.28, .02, 2)]
    if kind == "pfeil":
        return [[(0, .44), (.36, .06), (.22, -.06), (.08, .10), (.08, -.44), (-.08, -.44), (-.08, .10), (-.22, -.06), (-.36, .06)][::-1]]
    if kind == "mann":
        return [[(.09 * math.cos(TAU * i / 14), .38 + .09 * math.sin(TAU * i / 14)) for i in range(14)], rrect(-.15, -.10, .15, .26, .04, 3), rrect(-.13, -.48, -.02, -.10, .01, 1), rrect(.02, -.48, .13, -.10, .01, 1)]
    if kind == "frau":
        return [[(.09 * math.cos(TAU * i / 14), .38 + .09 * math.sin(TAU * i / 14)) for i in range(14)], [(-.08, .26), (.08, .26), (.24, -.16), (-.24, -.16)], rrect(-.10, -.48, -.02, -.16, .01, 1), rrect(.02, -.48, .10, -.16, .01, 1)]
    return [[(.42 * math.cos(TAU * i / 24), .42 * math.sin(TAU * i / 24)) for i in range(24)]]


def icon(b, kind, x, z, s, mat, T, rot=0.0):
    c, q = math.cos(rot), math.sin(rot)
    for l in picto(kind):
        p = [(x + s * (a * c - e * q), 0, z + s * (a * q + e * c)) for a, e in l]
        b.add(Netz().flat(p, mat, n=(0, -1, 0)), T)


def sign(b, x, y, z, rz, items, h=.42, double=True, hang=0.0, bg="schild_dunkel", fg="schild_gelb"):
    """Leitschild: items = Folge aus ("icon", Art[, Drehung]) und ("text", Text[, Material])."""
    size = h * .52
    w, parts = h * .25, []
    for it in items:
        if it[0] == "icon":
            parts.append((it, w + h * .34))
            w += h * .82
        else:
            _, tw = glyphs(it[1], "BebasNeue", size, .02)
            parts.append((it, w))
            w += tw + h * .35
    w += h * .02
    T0 = at(x, y, z, rz)
    b.add(Netz().rbox((0, 0, 0), (w, .11, h), bg, .015), T0)
    for sd in ((0, math.pi) if double else (0,)):
        T = T0 @ at(0, 0, 0, sd) @ at(0, -.058, 0)
        for it, px in parts:
            if it[0] == "icon":
                icon(b, it[1], px - w / 2, 0, h * .66, fg, T, it[2] if len(it) > 2 else 0)
            else:
                text(b, it[1], "BebasNeue", size, it[2] if len(it) > 2 else "schild_weiss", T @ at(px - w / 2, 0, -size * .36), 0, "l", .02)
    if hang:
        for e in (-1, 1):
            b.tube([tuple((T0 @ np.array([e * w * .4, 0, h / 2, 1]))[:3]), tuple((T0 @ np.array([e * w * .4, 0, h / 2 + hang, 1]))[:3])], .012, "flug_metall", 8)
    return w


def plaque(b, kind, x, y, z, rz, s=.32, txt=None):
    """Quadratisches Schild an der Wand."""
    T = at(x, y, z, rz)
    b.add(Netz().rbox((0, 0, 0), (s, .02, s), "schild_blau", .02), T)
    if txt:
        text(b, txt, "BebasNeue", s * .55, "schild_weiss", T @ at(0, -.013, -s * .2), 0)
    else:
        icon(b, kind, 0, 0, s * .8, "schild_weiss", T @ at(0, -.013, 0))


# ---- Bauteile ----------------------------------------------------------------------------------------------------------
def roof_z(y):
    """Unterkante des geschwungenen Dachs."""
    return 11.3 + 2.0 * math.sin((y + 12) / 66 * math.pi * 1.12) - .02 * (y + 12)


def glass_wall(H, zone, p0, p1, z0, ztop, step=3.0, rows=(), openings=(), mat="flug_weiss", depth=.18, collide=True, w=.07):
    """Pfosten-Riegel-Fassade von p0 nach p1; ztop: Zahl oder Funktion(Punkt). openings: [(a, b, Höhe)] entlang der Wand."""
    b, g = H.z(zone), H.z(zone + "_glas")
    p0, p1 = np.array(p0, float), np.array(p1, float)
    L = float(np.linalg.norm(p1 - p0))
    d = (p1 - p0) / L
    rz = math.atan2(d[1], d[0])
    n = max(1, round(L / step))
    zt = (lambda a: ztop) if not callable(ztop) else (lambda a: ztop(p0 + d * a))
    cuts = sorted({round(L * i / n, 4) for i in range(n + 1)} | {round(v, 4) for o in openings for v in o[:2]})
    T = at(p0[0], p0[1], 0, rz)
    for c in cuts:
        o = next((o for o in openings if o[0] + .01 < c < o[1] - .01), None)
        lo = z0 if o is None else z0 + o[2]
        b.add(Netz().rbox((c, 0, (lo + zt(c)) / 2), (w, depth, zt(c) - lo), mat, .008), T)
    for a, c in zip(cuts[:-1], cuts[1:]):
        m = (a + c) / 2
        o = next((o for o in openings if o[0] - .01 < m < o[1] + .01), None)
        lo = z0 if o is None else z0 + o[2]
        q = [(a, 0, lo), (c, 0, lo), (c, 0, zt(c)), (a, 0, zt(a))]
        g.add(Netz().flat(q, "glas_halle", n=(0, -1, 0)), T)
        for r in ([z0 + .06] if o is None else [lo + .05]) + [z0 + k for k in rows if k > lo - z0 + .3]:
            b.add(Netz().rbox((m, 0, r), (c - a, depth * .7, .09), mat, .008), T)
        if collide:
            P = [T @ np.array([k, e * .06, 0, 1]) for k in (a, c) for e in (-1, 1)]
            H.wand(min(p[0] for p in P), min(p[1] for p in P), lo, max(p[0] for p in P), max(p[1] for p in P), min(zt(a), zt(c)))


def sliding_door(H, i, x, y, z, rz, w=3.2, h=2.6, kind="auto"):
    """Zweiflügelige Automatiktür mit Laufkasten und Sensor; w lichte Weite."""
    b = H.z("tueren")
    T = at(x, y, z, rz)
    b.add(Netz().rbox((0, .0, h + .14), (w * 2 + .1, .24, .28), "flug_grau", .015), T)
    b.add(Netz().rbox((0, -.14, h + .10), (.26, .06, .09), "flug_dunkel", .015), T)
    b.add(Netz().rbox((0, 0, .004), (w, .20, .008), "flug_metall", .002), T)
    for e in (-1, 1):
        b.add(Netz().rbox((e * (w / 2 + .04), 0, h / 2), (.08, .22, h), "flug_grau", .01), T)
        q = Netz()
        pw = w / 2 - .01
        for a, c, u, v in ((0, 0, pw, .07), (0, h - .10, pw, .07)):
            q.rbox((a, 0, c + .05), (u, .045, v), "flug_metall", .008)
        for a in (-pw / 2 + .025, pw / 2 - .025):
            q.rbox((a, 0, h / 2), (.05, .045, h - .04), "flug_metall", .008)
        q.flat([(-pw / 2, 0, .05), (pw / 2, 0, .05), (pw / 2, 0, h - .05), (-pw / 2, 0, h - .05)], "glas_halle", n=(0, -1, 0))
        for zz in (1.0, 1.45):                                          # Folienpunkte, damit niemand dagegen läuft
            for k in range(7):
                c = -pw / 2 + .15 + (pw - .3) * k / 6
                q.flat([(c + .025 * math.cos(t), -.003, zz + .025 * math.sin(t)) for t in np.linspace(0, TAU, 13)[:-1]], "schild_weiss", n=(0, -1, 0))
        H.teil(f"stuer_{i}_{'l' if e < 0 else 'r'}", q, T @ at(e * w / 4, .03, 0), art="auto", weg=[e * (w / 2 - .06), 0, 0], gruppe=f"tuer{i}", h=h, mitte=[x, y, z], sperre=kind)


def railing(b, p0, p1, z, h=1.1):
    """Glasgeländer mit Edelstahlholm."""
    p0, p1 = np.array(p0, float), np.array(p1, float)
    L = float(np.linalg.norm(p1 - p0))
    T = at(p0[0], p0[1], z, math.atan2(*(p1 - p0)[::-1]))
    b.add(Netz().tube([(0, 0, h), (L, 0, h)], .024, "flug_metall", 12), T)
    n = max(1, round(L / 1.4))
    b.add(Netz().rbox((L / 2, 0, .05), (L, .06, .10), "flug_metall", .008), T)
    for i in range(n):
        a, c = L * i / n + .02, L * (i + 1) / n - .02
        b.add(Netz().rbox(((a + c) / 2, 0, (h + .10) / 2 - .01), (c - a, .016, h - .14), "glas_halle", .004, 1), T)


def tree_column(b, x, y, z0, zt):
    """Stütze, die sich unter dem Dach in vier Äste teilt."""
    zk = zt(y) - 3.9
    b.revolve([(.44, z0), (.44, z0 + .10), None, (.44, z0 + .10), (.30, z0 + .13), None, (.30, z0 + .13), (.27, zk), (.29, zk + .05)], "flug_weiss", 28, "z", (x, y, 0))
    for ax, ay in ((-1, -1), (1, -1), (-1, 1), (1, 1)):
        e = np.array([x + ax * 3.4, y + ay * 3.2, zt(y + ay * 3.2) - .24])
        s = np.array([x, y, zk - .1])
        m = s + (e - s) * .45 + np.array([-ax * .35, -ay * .35, .45])
        b.tube([s, s + (m - s) * .5 + np.array([0, 0, .12]), m, e], [.17, .15, .125, .085], "flug_weiss", 14)
        b.revolve([(.0005, -.03), (.10, -.02), (.10, .02), None, (.055, .02), (.055, .05)], "stahl_gebuerstet", 18, "z", tuple(e))
        b.rbox((e[0], e[1], e[2] + .058), (.42, .22, .02), "stahl_gebuerstet", .004)        # Lagerplatte am Träger
        for u in (-.16, .16):
            for w_ in (-.07, .07):
                b.revolve([(.016, .02), (.016, .055)], "flug_metall", 6, "z", (e[0] + u, e[1] + w_, e[2]))


def bench(H, x, y, z, rz, n=4, mat="sitz_navy", power=True):
    """Sitzreihe am Gate: Aluträger, Schalen aus Kunstleder, Armlehnen, Steckdosen."""
    H.viel(f"bank{n}_{mat}", lambda: bench_mesh(n, mat, power), at(x, y, z, rz))


def bench_mesh(n, mat, power):
    q = Netz()
    w = .60
    L = n * w
    q.rbox((0, -.02, .36), (L + .06, .07, .07), "flug_metall", .012)
    for e in ((-L / 2 + .25, L / 2 - .25) if n < 5 else (-L / 2 + .25, 0, L / 2 - .25)):
        q.tube([(e, -.02, .34), (e, -.02, .05)], .03, "flug_metall", 12)
        q.rbox((e, -.04, .025), (.06, .60, .035), "flug_metall", .014)
    for i in range(n):
        c = -L / 2 + (i + .5) * w
        P = []
        prof = [(.27, .435), (.24, .462), (.10, .452), (-.05, .435), (-.16, .428), (-.215, .455), (-.25, .54), (-.285, .68), (-.32, .82), (-.345, .875)]
        for k, dx in enumerate(np.linspace(-.262, .262, 7)):
            P.append([(c + dx, a, zz + .018 * (abs(dx) / .262) ** 3) for a, zz in prof])
        P = np.array(P)
        t = Netz().grid(P, "x")
        up = np.concatenate(t.N)[3 * len(prof) + 2][2] > 0
        q.grid(P, mat, flip=not up)
        U = P + np.array([0, -.02, -.045])
        q.grid(U, "sitz_schale", flip=up)
        ring = lambda A: list(A[0]) + list(A[1:-1, -1]) + list(A[-1][::-1]) + list(A[1:-1, 0][::-1])
        a, d = np.array(ring(P)), np.array(ring(U))
        g = np.stack([a, d])
        t = Netz().grid(g, "x", cv=True)
        q.grid(g, "sitz_schale", cv=True, flip=bool(((a[3] - a.mean(0)) * np.concatenate(t.N)[3]).sum() < 0))
    for i in range(n + 1):
        c = -L / 2 + i * w
        q.tube([(c, -.10, .38), (c, -.16, .60), (c, -.12, .645), (c, .14, .645), (c, .19, .61), (c, .10, .38)], .012, "flug_metall", 8)
        q.rbox((c, .02, .655), (.045, .28, .022), "flug_dunkel", .009)
    if power:
        q.rbox((0, .055, .36), (.16, .02, .05), "flug_dunkel", .004)
        q.rbox((-.03, .066, .36), (.022, .003, .012), "leucht_gruen_klein", .001, 1)
    return q


def suitcase(w=.46, d=.27, h=.68, mat="koffer_blau"):
    """Hartschalenkoffer mit Rillen, Rollen und Teleskopgriff; steht auf z = 0."""
    b = Netz()
    rows = []
    for t in np.linspace(0, 1, 27):
        zz = .06 + (h - .06) * t
        k = 1 - .10 * abs(2 * t - 1) ** 8 - (.035 if int(t * 26) % 4 == 2 else 0)
        rows.append([(p[0], p[1], zz) for p in rrect(-w / 2 * k, -d / 2 * k, w / 2 * k, d / 2 * k, .06, 5)])
    b.loft(rows, mat, True, True)
    b.rbox((0, 0, .06 + (h - .06) / 2), (w * 1.004, .012, h - .075), "flug_dunkel", .004)
    for x in (-w / 2 + .06, w / 2 - .06):
        for y in (-d / 2 + .06, d / 2 - .06):
            b.revolve([(.0005, -.014), (.028, -.012), (.028, .012), (.0005, .014)], "reifen", 14, "x", (x, y, .028))
            b.rbox((x, y, .06), (.035, .035, .03), "flug_dunkel", .008)
    b.tube([(-.07, 0, h), (-.07, 0, h + .032), (.07, 0, h + .032), (.07, 0, h)], .012, "flug_dunkel", 8)
    for x in (-.11, .11):
        b.tube([(x, -d / 2 + .05, h - .01), (x, -d / 2 + .05, h + .30)], .008, "flug_metall", 8)
    b.rbox((0, -d / 2 + .05, h + .31), (.25, .028, .03), "flug_dunkel", .01)
    return b


def duffel(mat="stoff_gruen"):
    b = Netz()
    b.loft([[(x, .15 * k * math.cos(a), .16 + .15 * k * math.sin(a)) for a in np.linspace(0, TAU, 25)[:-1]] for x, k in ((-.29, .80), (-.27, .96), (-.15, 1.0), (.0, 1.02), (.15, 1.0), (.27, .96), (.29, .80))], mat, True, True)
    for x in (-.13, .13):
        b.tube([(x, -.155, .16), (x, -.12, .29), (x * .8, 0, .40), (x, .12, .29), (x, .155, .16)], .014, "gurt", 8)
    b.tube([(-.26, 0, .318), (.26, 0, .318)], .008, "flug_metall", 6)
    return b


def cart():
    """Gepäckwagen, 1 m lang, Griff bei -y."""
    b = Netz()
    r = .016
    for e in (-1, 1):
        b.tube([(e * .28, -.42, 1.02), (e * .28, -.46, .92), (e * .27, -.40, .30), (e * .25, -.30, .19), (e * .15, .52, .15)], r, "flug_metall", 10)
        b.tube([(e * .27, -.40, .62), (e * .27, -.22, .60), (e * .27, -.17, .72)], .010, "flug_metall", 8)
    b.tube([(-.28, -.42, 1.02), (.28, -.42, 1.02)], .021, "schild_gelb", 12)
    b.rbox((0, -.44, .84), (.50, .03, .22), "schild_gelb", .01)
    for y in np.linspace(-.24, .50, 7):
        w = .25 - (y + .30) / .82 * .10
        b.tube([(-w, y, .175), (w, y, .175)], .008, "flug_metall", 6)
    b.rbox((0, .53, .15), (.34, .03, .07), "flug_dunkel", .01)
    for z in (.36, .48, .72):
        b.tube([(-.27, -.40, z), (.27, -.40, z)], .008, "flug_metall", 6)
    for x, y in ((-.24, -.28), (.24, -.28), (0, .40)):
        b.revolve([(.0005, -.02), (.055, -.018), (.062, 0), (.055, .018), (.0005, .02)], "reifen", 18, "x", (x, y, .062))
        b.rbox((x, y, .13), (.05, .05, .06), "flug_grau", .01)
    return b


def stanchion(b, pts, z=0):
    """Absperrpfosten mit Gurtband entlang der Punkte."""
    for p in pts:
        b.revolve([(.17, 0), (.17, .018), (.15, .03), (.03, .05), None, (.03, .05), (.026, .94), None, (.034, .94), (.034, 1.0), (.0005, 1.005)], "flug_dunkel", 20, "z", (p[0], p[1], z))
    for p, q in zip(pts[:-1], pts[1:]):
        d = np.array([q[0] - p[0], q[1] - p[1], 0.0])
        L = np.linalg.norm(d)
        b.add(Netz().rbox((L / 2, 0, .945), (L - .05, .003, .05), "gurt_blau", .001, 1), at(p[0], p[1], z, math.atan2(d[1], d[0])))


def bin3(b, x, y, z, rz=0):
    """Abfalltrio mit farbigen Einwürfen."""
    T = at(x, y, z, rz)
    q = Netz().rbox((0, 0, .50), (1.14, .42, 1.0), "flug_grau", .03, 3)
    for i, m in enumerate(("schild_gelb", "leucht_gruen_klein", "schild_blau")):
        c = -.36 + i * .36
        q.rbox((c, -.212, .80), (.30, .012, .16), "flug_dunkel", .02)
        q.rbox((c, -.216, .93), (.30, .012, .05), m if i != 1 else "tonne_gruen", .006)
        q.rbox((c, -.212, .38), (.33, .008, .62), "flug_metall", .01)
    b.add(q, T)


def planter(H, zone, x, y, z, w=1.6, d=.6, h=.55, deg=0, model="calathea_orbifolia_01", n=3, scale=1.4):
    H.z(zone).rbox((x, y, z + h / 2), (w, d, h), "flug_weiss", .03, 3)
    H.z(zone).rbox((x, y, z + h - .02), (w - .08, d - .08, .05), "erde", .01)
    H.wand(x - w / 2, y - d / 2, z, x + w / 2, y + d / 2, z + h)
    for i in range(n):
        H.ding(model, x + (i - (n - 1) / 2) * w / n, y, z + h - .02, deg + i * 77, scale=scale)


def palme(H, zone, x, y, z, deg, scale):
    """Glückskastanie im weißen Rundtopf."""
    b = H.z(zone)
    b.revolve([(.0005, 0), (.24, 0), (.27, .03), (.33, .52), (.33, .55), (.30, .55), (.295, .50)], "flug_weiss", 32, "z", (x, y, z))
    b.revolve([(.30, .50), (.0005, .515)], "erde", 32, "z", (x, y, z))
    H.wand(x - .28, y - .28, z, x + .28, y + .28, z + 1.6)
    H.ding("pachira_aquatica_01", x, y, z + .5, deg, scale=scale, only=["_d"], solid=False)


# ---- Check-in ----------------------------------------------------------------------------------------------------------
def checkin(H, i, x, y, name):
    """Schalter mit Waage, Förderband und Bildschirm; Fluggast bei -y. Breite 2,0 m."""
    b = H.z("checkin")
    T = at(x, y, 0)
    q = Netz()
    # Tresen links, Band rechts
    q.rbox((-.48, .38, .53), (1.02, .70, 1.04), "flug_weiss", .03, 3)
    q.rbox((-.48, .30, 1.075), (1.08, .62, .035), "eiche", .01)
    q.rbox((-.48, .02, .55), (.86, .02, .72), "flug_navy", .01)
    q.rbox((-.48, .06, .05), (1.0, .66, .08), "flug_dunkel", .01)
    q.rbox((-.48, .012, .985), (1.0, .012, .012), "leucht_linie", .002, 1)
    q.rbox((-.48, .62, .74), (.96, .55, .03), "sitz_schale", .006)
    q.rbox((-.70, .52, 1.17), (.40, .03, .26), "flug_dunkel", .01)       # Rückseite Monitor
    q.tube([(-.70, .54, .76), (-.70, .54, 1.08)], .018, "flug_dunkel", 10)
    q.rbox((-.70, .72, .765), (.36, .13, .02), "flug_dunkel", .006)
    q.rbox((-.24, .30, 1.13), (.16, .20, .09), "flug_dunkel", .015)      # Drucker für Bordkarten
    q.rbox((-.24, .20, 1.15), (.10, .02, .006), "papier", .001, 1)
    # Waage und Band
    for e in (.09, .93):
        q.rbox((e, 1.05, .22), (.05, 2.5, .44), "flug_metall", .01)
    q.rbox((.51, 1.05, .14), (.80, 2.5, .24), "flug_dunkel", .01)
    q.rbox((.51, .18, .30), (.80, .75, .05), "gummi_band", .02)
    q.rbox((.51, 1.45, .32), (.80, 1.65, .05), "gummi_band", .02)
    q.rbox((.51, -.18, .10), (.90, .06, .18), "flug_metall", .01)
    q.rbox((.02, .10, .62), (.05, .10, 1.0), "flug_grau", .012)
    b.add(q, T)
    H.schirm(f"waage_{i}", x + .02, y + .045, 1.16, .20, .10, 0, .25, zone="checkin")
    H.schirm(f"schalter_{i}", x, y + .75, 2.72, 1.5, .42, 0, 0, zone="checkin")
    b.tube([(x - .98, y + .82, 0), (x - .98, y + .82, 2.95)], .03, "flug_metall", 10)
    H.wand(x - .99, y + .02, 0, x + .02, y + .75, 1.08)
    H.wand(x + .06, y - .2, 0, x + .97, y + 2.3, .33)
    H.teil(f"abgabe_{i}", Netz().revolve([(.032, 0), (.032, .012), None, (.022, .012), (.020, .022), (.0005, .024)], "leucht_gruen_klein", 18, "z"), at(x - .06, y + .12, 1.093), art="knopf", weg=[0, 0, -.006], text="Gepäck aufgeben", aktion=f"gepaeck:{i}", griff=[.14, .14, .12])
    H.extra.setdefault("schalter", []).append([round(x + .51, 3), y, .35])
    H.ding("bar_chair_round_01", x - .5, y + 1.25, 0, 180 + (i * 37) % 40 - 20)


def kiosk(H, i, x, y, rz):
    """Automat für Bordkarten."""
    b = H.z("automaten")
    T = at(x, y, 0, rz)
    q = Netz()
    q.rbox((0, .06, .02), (.52, .46, .04), "flug_metall", .012)
    q.rbox((0, .10, .52), (.40, .22, 1.0), "flug_weiss", .04, 3)
    q.rbox((0, .045, 1.32), (.50, .10, .68), "flug_navy", .03, 3, at(0, 0, 0) @ at(0, 0, 1.32, 0, -.16) @ at(0, 0, -1.32))
    q.rbox((0, -.03, .90), (.30, .05, .12), "flug_dunkel", .012)
    q.rbox((-.05, -.058, .92), (.12, .004, .012), "leucht_gruen_klein", .001, 1)
    q.rbox((.13, -.055, .90), (.05, .012, .07), "flug_metall", .004)
    q.rbox((0, .10, 1.76), (.50, .05, .14), "schild_gelb", .012)
    icon(q, "flug", 0, 1.76, .11, "schild_dunkel", at(0, .072, 0))
    b.add(q, T)
    Q = T @ at(0, .045, 1.32, 0, -.16)
    p = (Q @ np.array([0, -.054, .03, 1]))[:3]
    H.schirm(f"automat_{i}", *p, .42, .52, rz, -.16, False)
    H.wand(x - .27, y - .20, 0, x + .27, y + .30, 1.8)
    H.teil(f"kiosk_{i}", Netz().rbox((0, 0, 0), (.10, .012, .02), "papier", .002, 1), T @ at(-.05, -.05, .905), art="knopf", weg=[0, -.09, -.01], text="Bordkarte drucken", aktion="bordkarte", griff=[.46, .36, 1.0], griff_z=.35)


# ---- Sicherheit -----------------------------------------------------------------------------------------------------------
def tray():
    b = Netz()
    o, i = rrect(-.27, -.19, .27, .19, .05, 4), rrect(-.24, -.16, .24, .16, .04, 4)
    b.loft([[(p[0] * .92, p[1] * .92, 0) for p in o], [(p[0], p[1], .11) for p in o]], "wanne", True, False)
    a, c = [(p[0], p[1], .11) for p in o], [(p[0], p[1], .11) for p in i]
    g = np.array([a, c])
    t = Netz().grid(g, "x", cv=True)
    b.grid(g, "wanne", cv=True, flip=bool(np.concatenate(t.N)[0][2] < 0))
    g = np.array([c, [(p[0] * .92, p[1] * .92, .012) for p in i]])
    t = Netz().grid(g, "x", cv=True)
    n = np.concatenate(t.N)[0]
    b.grid(g, "wanne", cv=True, flip=bool(n[0] * c[0][0] + n[1] * c[0][1] > 0))
    b.flat([(p[0] * .92, p[1] * .92, .012) for p in i], "wanne", n=(0, 0, 1))
    return b


def lane(H, i, x, y0):
    """Kontrollspur: Rollentisch, Röntgengerät, Auslauf; Laufrichtung +y. Torsonde rechts daneben."""
    b = H.z("kontrolle")
    q = Netz()
    zt = .78
    def rollers(a, c):
        for e in (-1, 1):
            q.rbox((e * .36, (a + c) / 2, zt - .05), (.05, c - a, .12), "flug_metall", .01)
        n = int((c - a) / .085)
        for k in range(n):
            y = a + (k + .5) * (c - a) / n
            q.tube([(-.34, y, zt - .03), (.34, y, zt - .03)], .027, "flug_metall", 10)
        for y in (a + .15, c - .15):
            for e in (-1, 1):
                q.rbox((e * .34, y, zt / 2 - .05), (.05, .05, zt - .1), "flug_grau", .01)
        q.rbox((-.36, (a + c) / 2, .25), (.04, c - a, .30), "flug_grau", .01)
    rollers(0, 2.6)
    rollers(5.2, 8.2)
    # Röntgengerät
    q.rbox((0, 3.9, .40), (.98, 2.2, .72), "flug_weiss", .04, 3)
    q.rbox((0, 3.9, 1.44), (.98, 1.55, .36), "flug_weiss", .05, 3)
    for e in (-1, 1):
        q.rbox((e * .46, 3.9, 1.02), (.06, 1.55, .60), "flug_weiss", .02)
        q.rbox((e * .495, 3.9, 1.44), (.008, 1.2, .16), "flug_navy", .004)
    q.rbox((0, 3.9, zt - .012), (.80, 2.6, .03), "gummi_band", .01)
    for y in (3.12, 3.22, 4.58, 4.68):                                   # Bleivorhang
        for k in range(9):
            q.rbox((-.36 + k * .09, y, 1.02), (.084, .006, .46), "flug_dunkel", .002, 1)
    q.rbox((.0, 3.14, 1.70), (.10, .10, .14), "licht_rot", .03)
    text(q, "RX-900", "BebasNeue", .11, "schild_weiss", at(.501, 3.9, 1.40, HALF), 0)
    # Tisch und Regal für Wannen
    q.rbox((-.95, .6, .76), (.55, 1.3, .03), "eiche", .008)
    for a in (.05, 1.15):
        q.rbox((-.95, a, .38), (.50, .04, .74), "flug_grau", .008)
    for k in range(6):
        q.add(tray(), at(-.95, .35, .78 + k * .025, HALF))
    # Bedienplatz
    q.rbox((-1.15, 4.0, .74), (.60, 1.3, .035), "sitz_schale", .008)
    for a in (3.45, 4.55):
        q.rbox((-1.15, a, .37), (.55, .04, .72), "flug_grau", .008)
    q.rbox((-1.05, 4.0, .765), (.16, .40, .02), "flug_dunkel", .006)
    b.add(q, at(x, y0, 0))
    H.schirm(f"roentgen_{i}", x - .78, y0 + 4.0, 1.10, .62, .38, -HALF, zone="kontrolle")
    b.rbox((x - .74, y0 + 4.0, .82), (.12, .22, .12), "flug_dunkel", .02)
    H.ding("metal_stool_02", x - 1.75, y0 + 4.0, 0, 90)
    H.wand(x - .42, y0, 0, x + .42, y0 + 8.2, zt)
    H.wand(x - .5, y0 + 2.8, 0, x + .5, y0 + 5.0, 1.62)
    H.wand(x - 1.23, y0 - .05, 0, x - .67, y0 + 1.25, .95)
    H.wand(x - 1.46, y0 + 3.35, 0, x - .8, y0 + 4.65, .78)
    # Torsonde
    gx, gy = x + 1.55, y0 + 3.9
    g = Netz()
    for e in (-1, 1):
        g.rbox((e * .47, 0, 1.08), (.10, .52, 2.16), "flug_grau", .035, 3)
        g.rbox((e * .47, -.262, 1.35), (.05, .006, 1.2), "flug_dunkel", .002, 1)
    g.rbox((0, 0, 2.22), (1.04, .52, .16), "flug_grau", .035, 3)
    b.add(g, at(gx, gy, 0))
    H.schirm(f"tor_{i}", gx, gy - .27, 2.22, .46, .09, 0, 0, False)
    for e in (-1, 1):
        H.wand(gx + e * .47 - .06, gy - .27, 0, gx + e * .47 + .06, gy + .27, 2.2)
    H.extra.setdefault("spuren", []).append(dict(x=x, y0=y0, z=zt, tor=[gx, gy]))
    for k in range(2):
        H.teil(f"wanne_{i}_{k}", tray(), at(x, y0 + .45 + k * .75, zt), art="wanne", text="Wanne aufs Band schieben", spur=i)
    b.rbox((x + .74, gy, .5), (.40, .06, 1.0), "glas_halle", .01)


def egate(H, i, x, y, z, n=1, zone="gates", need="bordkarte"):
    """Bordkartenschleuse: zwei Säulen, Glasflügel, Leser."""
    b = H.z(zone)
    for k in range(n + 1):
        cx = x + (k - n / 2) * .95
        b.rbox((cx, y, z + .50), (.22, 1.3, 1.0), "flug_metall", .05, 4)
        b.rbox((cx, y, z + 1.01), (.20, 1.26, .025), "flug_dunkel", .01)
        b.rbox((cx, y - .659, z + .62), (.08, .006, .16), "flug_dunkel", .01)
        if k:
            b.rbox((cx, y - .48, z + 1.03), (.13, .16, .03), "leucht_blau", .01)
        H.wand(cx - .11, y - .65, z, cx + .11, y + .65, z + 1.02)
    for k in range(n):
        for e in (-1, 1):
            q = Netz().rbox((-e * .175, 0, .52), (.33, .012, .86), "glas_halle", .05, 3).rbox((-e * .02, 0, .52), (.03, .03, .9), "flug_metall", .008)
            H.teil(f"fluegel_{i}_{k}_{'l' if e < 0 else 'r'}", q, at(x + (k - n / 2 + .5) * .95 + e * .365, y, z), art="schleuse", achse="z", grad=90 * e, gruppe=f"schleuse{i}_{k}", mitte=[x + (k - n / 2 + .5) * .95, y, z], braucht=need)


# ---- Läden ---------------------------------------------------------------------------------------------------------------
def flacon(kind, mat, cap="messing"):
    b = Netz()
    if kind == 0:
        b.rbox((0, 0, .055), (.07, .035, .10), mat, .008, 2)
        b.rbox((0, 0, .125), (.028, .028, .04), cap, .005)
    elif kind == 1:
        b.revolve([(.0005, 0), (.036, .002), (.042, .03), (.034, .075), (.012, .095), (.012, .105)], mat, 20, "z")
        b.revolve([(.016, .103), (.016, .14), (.0005, .145)], cap, 16, "z")
    else:
        b.rbox((0, 0, .075), (.045, .045, .15), mat, .006)
        b.rbox((0, 0, .165), (.03, .03, .03), cap, .006)
    b.rbox((0, -.019 if kind == 0 else -.0235 if kind == 2 else -.041, .055), (.034, .002, .022), "papier", .001, 1)
    return b


def carton(w, d, h, mat, band="schriftgold"):
    b = Netz().rbox((0, 0, h / 2), (w, d, h), mat, .003, 1)
    b.rbox((0, 0, h * .62), (w + .002, d + .002, h * .10), band, .001, 1)
    return b


def gondola(H, x, y, z, rz, w=2.4, h=1.5, wares="duft", seed=1, double=True, zone="dutyfree"):
    """Freistehendes Regal mit beleuchteten Böden und echten Waren."""
    r = random.Random(seed)
    T = at(x, y, z, rz)
    b = H.z(zone)
    q = Netz()
    q.rbox((0, 0, .08), (w, .86 if double else .46, .16), "flug_dunkel", .01)
    q.rbox((0, 0, h / 2 + .08), (w, .05, h - .10), "eiche", .006)
    for e in (-1, 1):
        q.rbox((e * (w / 2 - .02), 0, h / 2 + .08), (.04, .82 if double else .44, h - .10), "eiche", .008)
    lv = [.18 + k * .38 for k in range(int((h - .1) / .38))]
    for sd in ((-1, 1) if double else (-1,)):
        for k, zz in enumerate(lv):
            dd = .36
            q.rbox((0, sd * (.03 + dd / 2), zz), (w - .08, dd, .028), "flug_weiss", .005)
            q.rbox((0, sd * (.03 + dd - .015), zz - .022), (w - .10, .02, .012), "leucht_linie", .002, 1)
            q.rbox((0, sd * (.03 + dd + .004), zz + .004), (w - .10, .006, .034), "schild_weiss", .002, 1)
            xx = -w / 2 + .10
            while xx < w / 2 - .12:
                Q = T @ at(xx, sd * .24, zz + .014, 0 if sd < 0 else math.pi)
                if wares == "duft":
                    kd, m = r.randrange(3), r.choice(["duft_rosa", "duft_gold", "duft_blau", "duft_gruen", "duft_klar"])
                    cap = ("messing", "flug_metall", "flug_dunkel")[kd]
                    km = {"duft_rosa": "karton_rosa", "duft_gold": "karton_schwarz", "duft_blau": "flug_navy", "duft_gruen": "flug_gruen", "duft_klar": "papier"}[m]
                    n = r.randint(2, 4)
                    for a in range(n):
                        if xx < w / 2 - .12:
                            Q = T @ at(xx, sd * .30, zz + .014, 0 if sd < 0 else math.pi)
                            H.viel(f"flakon{kd}_{m}", lambda: flacon(kd, m, cap), Q)
                            if r.random() < .8:
                                H.viel(f"schachtel_{km}", lambda: carton(.085, .05, .15, km), T @ at(xx, sd * .17, zz + .014, 0 if sd < 0 else math.pi))
                            xx += .115
                    xx += .05
                elif wares == "schoko":
                    m, bw = r.choice(["karton_rot", "karton_schwarz", "karton_lila", "schriftgold", "flug_navy", "karton_rosa"]), r.uniform(.16, .28)
                    for a in range(r.randint(1, 2)):
                        if xx + bw > w / 2 - .06:
                            break
                        for s_ in range(r.randint(2, 5)):
                            H.viel(f"praline_{m}", lambda: carton(.22, .20, .045, m, "schriftgold" if m != "schriftgold" else "karton_rot"), T @ at(xx + bw / 2, sd * .22, zz + .014 + s_ * .046, r.uniform(-.04, .04)) @ np.diag([bw / .22, 1, 1, 1]))
                        xx += bw + .03
                    xx += .04
                elif wares == "wein":
                    p = T @ np.array([xx + .20, sd * .20, 0, 1])
                    H.ding("wine_bottles_01", p[0], p[1], z + zz + .014, math.degrees(rz) + (0 if sd < 0 else 180))
                    xx += .62
                elif wares == "pluesch":
                    m = r.choice(["stoff_gelb", "stoff_blau", "stoff_rot", "stoff_weiss", "stoff_ocker"])
                    k_ = r.uniform(.85, 1.1)
                    H.viel(f"baer_{m}", lambda: bear(m), T @ at(xx + .06, sd * .22, zz + .014, (0 if sd < 0 else math.pi) + r.uniform(-.3, .3)) @ np.diag([k_, k_, k_, 1]))
                    xx += .24
                else:                                                  # Zeitschriften und Bücher
                    m = r.choice(["karton_rot", "karton_lila", "flug_navy", "schild_gelb", "karton_rosa", "flug_gruen", "papier"])
                    for s_ in range(r.randint(2, 6)):
                        H.viel(f"heft_{m}", lambda: Netz().rbox((0, 0, .006), (.19, .26, .010), m, .002, 1), T @ at(xx + .11, sd * .22, zz + .014 + s_ * .011, r.uniform(-.05, .05)))
                    xx += .23
    b.add(q, T)
    P = [T @ np.array([a * w / 2, c * (.43 if double else .23), 0, 1]) for a in (-1, 1) for c in (-1, 1)]
    H.wand(min(p[0] for p in P), min(p[1] for p in P), z, max(p[0] for p in P), max(p[1] for p in P), z + h)


def bear(mat, s=1.0):
    """Plüschbär, sitzend."""
    b = Netz()
    def ball(c, r, m=mat, k=(1, 1, 1)):
        q = Netz().revolve([(r * math.sin(a), -r * math.cos(a)) for a in np.linspace(.001, math.pi - .001, 10)], m, 14, "z")
        b.add(q, at(*[v * s for v in c]) @ np.diag([k[0] * s, k[1] * s, k[2] * s, 1]))
    ball((0, 0, .085), .075, k=(1, .9, 1.1))
    ball((0, -.01, .215), .062)
    ball((0, -.066, .20), .026, "stoff_leinen")
    ball((0, -.092, .208), .009, "flug_dunkel")
    for e in (-1, 1):
        ball((e * .048, 0, .272), .022)
        ball((e * .024, -.062, .232), .006, "flug_dunkel")
        ball((e * .075, -.03, .12), .028, k=(.8, .9, 1.7))
        ball((e * .05, -.085, .032), .033, k=(.9, 1.5, .95))
    return b


def shopfront(H, zone, x0, x1, y, z, name, mat, h=3.0, hh=.62, font="BebasNeue", rz=0, col="leuchtweiss"):
    """Blende mit Leuchtschrift über einem offenen Laden; Betrachter bei -y (rz = 0)."""
    b = H.z(zone)
    w = x1 - x0
    T = at((x0 + x1) / 2 if rz in (0, math.pi) else x0, y, z, rz)
    b.add(Netz().rbox((0, .15, h + hh / 2), (w, .30, hh), mat, .012), T)
    b.add(Netz().rbox((0, -.004, h + .02), (w, .012, .02), "leucht_linie", .002, 1), T)
    text(b, name, font, hh * .56, col, T @ at(0, -.005, h + hh * .30), .02)


def counter(H, zone, x, y, z, rz, w, d=.7, h=1.05, front="eiche", top="marmor_dunkel"):
    b = H.z(zone)
    T = at(x, y, z, rz)
    q = Netz().rbox((0, 0, h / 2), (w, d, h - .04), front, .02)
    q.rbox((0, 0, h), (w + .08, d + .08, .045), top, .012)
    q.rbox((0, 0, .05), (w - .06, d - .06, .10), "flug_dunkel", .01)
    n = max(1, round(w / .62))
    for i in range(n):
        q.rbox((-w / 2 + (i + .5) * w / n, -d / 2 - .004, h / 2 + .02), (w / n - .06, .014, h - .32), front, .006)
    q.rbox((0, -d / 2 - .01, .13), (w - .1, .014, .014), "leucht_linie", .002, 1)
    b.add(q, T)
    P = [T @ np.array([a * w / 2, c * d / 2, 0, 1]) for a in (-1, 1) for c in (-1, 1)]
    H.wand(min(p[0] for p in P), min(p[1] for p in P), z, max(p[0] for p in P), max(p[1] for p in P), z + h)


def coffee_machine(b, T):
    q = Netz().rbox((0, 0, .24), (.78, .50, .34), "flug_metall", .03, 3)
    q.rbox((0, .02, .44), (.72, .44, .05), "flug_dunkel", .012)
    q.rbox((0, -.10, .035), (.74, .46, .05), "flug_dunkel", .01)
    for e in (-.20, .20):
        q.revolve([(.035, 0), (.035, .05), (.0005, .05)], "flug_metall", 16, "z", (e, -.27, .17))
        q.tube([(e, -.30, .185), (e, -.46, .175)], [.012, .016], "flug_dunkel", 10)
        for k in (-.02, .02):
            q.tube([(e + k, -.27, .17), (e + k, -.27, .145)], .006, "flug_metall", 6)
    for i in range(9):
        q.revolve([(.026, 0), (.036, .055), None, (.034, .055), (.024, .004), (.0005, .004)], "porzellan", 16, "z", (-.32 + i * .08, .02 + (i % 2) * .10, .466))
    for e in (-.34, .34):
        q.tube([(e, -.24, .30), (e, -.30, .24), (e * 1.02, -.31, .10)], .007, "flug_metall", 8)
    q.rbox((0, -.252, .32), (.30, .006, .06), "flug_dunkel", .004)
    b.add(q, T)


def vending(H, i, x, y, z, rz):
    """Getränkeautomat mit Glasfront und echten Dosen."""
    b = H.z("automaten")
    T = at(x, y, z, rz)
    q = Netz()
    q.rbox((0, .39, .95), (1.0, .04, 1.9), "flug_navy", .02)
    for e in (-1, 1):
        q.rbox((e * .48, 0, .95), (.05, .80, 1.9), "flug_navy", .015)
    q.rbox((0, 0, 1.87), (1.0, .80, .07), "flug_navy", .015)
    q.rbox((0, 0, .30), (.96, .78, .56), "flug_navy", .015)
    q.rbox((.33, -.36, 1.22), (.28, .08, 1.25), "flug_dunkel", .012)
    q.rbox((-.16, -.395, .36), (.52, .02, .22), "flug_dunkel", .012)
    q.rbox((-.16, -.39, 1.22), (.66, .012, 1.24), "glas_halle", .004, 1)
    q.rbox((-.16, -.30, 1.82), (.62, .05, .02), "leucht_linie", .004)
    q.rbox((.33, -.405, 1.30), (.18, .008, .10), "leucht_blau", .004)
    for a in range(3):
        for c in range(4):
            q.rbox((.27 + a * .06, -.405, 1.18 - c * .055), (.04, .01, .038), "schild_weiss", .004, 1)
    q.rbox((.33, -.405, .88), (.10, .01, .14), "flug_metall", .006)
    b.add(q, T)
    for r in range(4):
        zz = .66 + r * .30
        b.add(Netz().rbox((-.16, -.02, zz), (.62, .66, .014), "flug_metall", .003, 1), T)
        for c in range(7):
            m = ("dose_rot", "dose_blau", "dose_gelb", "flug_metall", "dose_gruen", "dose_rot", "dose_blau")[(c + r * 2) % 7]
            for d in range(2):
                H.viel(m, lambda: can(m), T @ at(-.415 + c * .085, -.26 + d * .09, zz + .008))
    H.wand(*(lambda P: (min(p[0] for p in P), min(p[1] for p in P), z, max(p[0] for p in P), max(p[1] for p in P), z + 1.9))([T @ np.array([a * .5, c * .40, 0, 1]) for a in (-1, 1) for c in (-1, 1)]))
    H.teil(f"automat_{i}", Netz().rbox((0, 0, 0), (.16, .012, .05), "schalter_rot", .006), T @ at(.33, -.41, 1.08), art="knopf", weg=[0, .008, 0], text="Getränk ziehen", aktion="getraenk", griff=[.95, .10, 1.5], ausgabe=[round(float(v), 3) for v in (T @ np.array([-.16, -.52, .34, 1]))[:3]])


def can(mat):
    b = Netz()
    b.revolve([(.026, 0), (.033, .008), (.033, .105), (.027, .115)], mat, 18, "z")
    b.revolve([(.027, .115), (.0005, .112)], "flug_metall", 18, "z")
    return b


def restroom(H, name, x0, y0, z, flip=False, w=9.0, d=11.0, door_y=True):
    """Toiletten: zwei Räume mit Vorraum; Eingang an der Seite x0 (oder x1 bei flip). 9 x 11 m, 3 m hoch."""
    zone = "wc_" + name
    b = H.z(zone)
    hh = 3.0
    M = (lambda x: x0 + w - (x - x0)) if flip else (lambda x: x)
    def wall(xa, ya, xb, yb, z1=hh, mat="fliesen_fassade", t=.12):
        a, c = sorted((M(xa), M(xb)))
        b.rbox(((a + c) / 2, (ya + yb) / 2, z + z1 / 2), (max(c - a, t), max(yb - ya, t), z1), mat, .004, 1)
        H.wand(a - (t / 2 if c - a < t else 0), ya - (t / 2 if yb - ya < t else 0), z, c + (t / 2 if c - a < t else 0), yb + (t / 2 if yb - ya < t else 0), z + z1)
    x1, y1, ym = x0 + w, y0 + d, y0 + d / 2
    wall(x0, y0, x1, y0)
    wall(x0, y1, x1, y1)
    wall(x1, y0, x1, y1)
    wall(x0 + 1.6, ym, x1, ym)
    for s, k in ((-1, "mann"), (1, "frau")):                             # Eingänge ohne Tür mit Sichtschutz
        ya, yb = (y0, ym) if s < 0 else (ym, y1)
        c = (ya + yb) / 2
        wall(x0, ya, x0, c - .6)
        wall(x0, c + .6, x0, yb)
        b.rbox((M(x0), c, z + 2.65), (.12, 1.2, .70), "fliesen_fassade", .004, 1)
        wall(x0 + 1.6, ya if s > 0 else ya + 1.5, x0 + 1.6, yb - 1.5 if s > 0 else yb, 2.4)
        plaque(b, k, M(x0) + (.075 if flip else -.075), c - .95 * (1 if not flip else 1), z + 1.75, HALF if flip else -HALF, .42)
        # Waschtische
        wy, sg = (ya + .12, 1) if s < 0 else (yb - .12, -1)
        L = 3.6
        cx = x0 + 1.9 + L / 2 + .1
        b.rbox((M(cx), wy + sg * .27, z + .84), (L, .54, .06), "marmor_dunkel", .01)
        b.rbox((M(cx), wy + sg * .02, z + 1.55), (L, .02, 1.0), "spiegel", .004)
        b.rbox((M(cx), wy + sg * .04, z + 2.10), (L, .06, .04), "kabine_licht", .01)
        b.rbox((M(cx), wy + sg * .24, z + .10), (L - .1, .40, .12), "flug_dunkel", .01)
        for i in range(4):
            px = M(cx - L / 2 + .45 + i * .9)
            R = lambda a, zz: [(px + a * 1.15 * math.cos(TAU * k_ / 28), wy + sg * .28 + a * .8 * math.sin(TAU * k_ / 28), z + zz) for k_ in range(28)]
            b.loft([R(.19, .872), R(.205, .885), R(.19, .885), R(.15, .80), R(.05, .765), R(.02, .764)], "porzellan", False, True)
            b.tube([(px, wy + sg * .07, z + .87), (px, wy + sg * .07, z + 1.02), (px, wy + sg * .10, z + 1.05), (px, wy + sg * .22, z + 1.03)], .013, "hydraulik", 10)
            H.teil(f"hahn_{name}_{0 if s < 0 else 1}_{i}", Netz().rbox((0, 0, .02), (.03, .05, .02), "hydraulik", .006), at(px, wy + sg * .07, z + 1.045), art="hahn", achse="z", grad=60, text="Wasserhahn", griff=[.16, .30, .30], strahl=[round(px, 3), round(wy + sg * .22, 3), round(z + 1.02, 3), .24])
            H.wand(M(cx) - L / 2, min(wy, wy + sg * .54), z + .7, M(cx) + L / 2, max(wy, wy + sg * .54), z + .88)
        n = 4                                                            # Kabinen
        by, bs = (yb - .06, -1) if s < 0 else (ya + .06, 1)
        for i in range(n):
            ca, cb = x0 + 3.0 + i * 1.45, x0 + 3.0 + (i + 1) * 1.45
            a_, c_ = sorted((M(ca), M(cb)))
            for e in (a_, c_):
                b.rbox((e, by + bs * .85, z + 1.08), (.03, 1.68, 1.95), "trennwand", .006)
            H.wand(a_ - .02, min(by, by + bs * 1.7), z, a_ + .02, max(by, by + bs * 1.7), z + 2.05)
            H.wand(c_ - .02, min(by, by + bs * 1.7), z, c_ + .02, max(by, by + bs * 1.7), z + 2.05)
            m = (a_ + c_) / 2
            for e in (-1, 1):
                b.rbox((m + e * .57, by + bs * 1.70, z + 1.08), (.30, .03, 1.95), "trennwand", .006)
            dw = .82
            q = Netz().rbox((dw / 2, 0, 1.06), (dw - .01, .028, 1.88), "trennwand", .006)
            for sd in (-1, 1):
                q.rbox((dw - .07, sd * .025, 1.0), (.03, .035, .12), "flug_metall", .008)
            H.teil(f"wctuer_{name}_{0 if s < 0 else 1}_{i}", q, at(m - .41, by + bs * 1.70, z), art="dreh", achse="z", grad=-85 * (1 if bs > 0 else -1) * -1, text="Kabinentür")
            Q = at(m, by + bs * .02, z, 0 if bs < 0 else math.pi)        # Wand-WC
            t = Netz()
            RR = lambda a, c, zz, yy: [(a * math.cos(TAU * k_ / 28), -yy + c * math.sin(TAU * k_ / 28), zz) for k_ in range(28)]
            t.loft([RR(.12, .16, .12, .24), RR(.16, .22, .25, .28), RR(.185, .27, .38, .30), RR(.19, .275, .41, .30), RR(.14, .20, .41, .31), RR(.11, .16, .30, .31), RR(.05, .07, .22, .30)], "porzellan", True, True)
            t.rbox((0, -.01, .95), (.26, .02, .17), "flug_metall", .006)
            t.revolve([(.0005, -.05), (.055, -.05), (.055, .05), (.0005, .05)], "papier", 18, "x", (.48, -.35, .75))
            b.add(t, Q)
            H.wand(m - .2, min(by, by + bs * .58), z, m + .2, max(by, by + bs * .58), z + .42)
            H.teil(f"spuelung_{name}_{0 if s < 0 else 1}_{i}", Netz().rbox((0, 0, 0), (.10, .012, .07), "flug_metall", .004), Q @ at(0, -.026, .95), art="knopf", weg=[0, .008, 0], text="Spülen", aktion="spuelen", griff=[.24, .05, .16])
        H.lampe((M(x0 + 3.5)), (ya + yb) / 2, z + 2.7, 2.4, 7.0)
        H.lampe((M(x0 + 7.0)), (ya + yb) / 2, z + 2.7, 2.4, 7.0)
        for px in (x0 + 3.5, x0 + 7.0):
            b.rbox((M(px), (ya + yb) / 2, z + hh - .02), (1.2, .22, .03), "kabine_licht", .006)
    b.rbox((x0 + w / 2, y0 + d / 2, z + hh + .06), (w + .12, d + .12, .12), "flug_weiss", .006)
    b.rbox((x0 + w / 2, y0 + d / 2, z + hh - .002), (w - .1, d - .1, .004), "kabine_decke", .001, 1)
    b.flat([(x0, y0, z + .006), (x1, y0, z + .006), (x1, y1, z + .006), (x0, y1, z + .006)], "fliesen_bad", n=(0, 0, 1))


# ---- Rolltreppe -----------------------------------------------------------------------------------------------------------
def escalator(H, i, x, y0, z0, z1, up=True, w=1.0):
    """Rolltreppe nach +y, 30 Grad. Stufen bewegt Godot (stufe_mesh). Liefert die Länge."""
    b = H.z("rolltreppe")
    rise = z1 - z0
    run = rise / math.tan(math.radians(30))
    flat = 1.35
    L = run + 2 * flat
    def path(off, ext=0.0):
        P = [(y0 - ext, z0 + off), (y0 + flat - .25, z0 + off), (y0 + flat + .10, z0 + off + .05)]
        P += [(y0 + flat + run - .10, z1 + off - .05), (y0 + flat + run + .25, z1 + off), (y0 + L + ext, z1 + off)]
        return P
    for e in (-1, 1):
        xx = x + e * (w / 2 + .09)
        # Schürze außen und innen
        for dx, m in ((e * .13, "flug_metall"), (-e * .055, "flug_metall")):
            for p, q in zip(path(.16)[:-1], path(.16)[1:]):
                lo = .62
                b.flat([(xx + dx, p[0], p[1] - lo), (xx + dx, q[0], q[1] - lo), (xx + dx, q[0], q[1]), (xx + dx, p[0], p[1])], m, n=(1 if dx > 0 else -1, 0, 0))
        for p, q in zip(path(.16)[:-1], path(.16)[1:]):
            b.flat([(xx - .13, p[0], p[1]), (xx + .13, p[0], p[1]), (xx + .13, q[0], q[1]), (xx - .13, q[0], q[1])], "flug_metall", n=(0, 0, 1))
            b.flat([(xx, p[0], p[1]), (xx, q[0], q[1]), (xx, q[0], q[1] + .74), (xx, p[0], p[1] + .74)], "glas_halle", n=(-e, 0, 0))
        # Handlauf mit runden Enden
        top = path(.93)
        a, c = top[0], top[-1]
        R = .36
        ring = [(a[0] - R * math.sin(t), a[1] - R + R * math.cos(t)) for t in np.linspace(math.pi, 0, 9)]
        ring2 = [(c[0] + R * math.sin(t), c[1] - R + R * math.cos(t)) for t in np.linspace(0, math.pi, 9)]
        b.tube([(xx, p[0], p[1]) for p in ring + top[1:-1] + ring2], .038, "gummi_band", 10)
        b.tube([(xx, p[0], p[1] - .045) for p in ring + top[1:-1] + ring2], .020, "flug_metall", 8)
        for p, q in zip(path(0, .2)[:-1], path(0, .2)[1:]):              # Wand für die Kollision
            H.extra.setdefault("schraegen", []).append([xx - .10, p[0], p[1] - .3, xx + .10, q[0], q[1] - .3, 1.35])
    for a in (y0 - .28, y0 + L - .35):
        zz = z0 if a < y0 else z1
        b.rbox((x, a + .31, zz + .004), (w, .66, .012), "riffelblech", .003, 1)
        b.rbox((x, a + (.65 if a < y0 else -.03), zz + .008), (w, .05, .014), "lack_gelb", .003, 1)
    p, q = path(-.30)[2], path(-.30)[3]                                  # Untersicht
    b.flat([(x - w / 2 - .22, p[0], p[1] - .16), (x + w / 2 + .22, p[0], p[1] - .16), (x + w / 2 + .22, q[0], q[1] - .16), (x - w / 2 - .22, q[0], q[1] - .16)], "flug_grau", n=(0, .5, -1))
    H.extra.setdefault("rolltreppen", []).append(dict(x=x, y0=y0, flat=flat, run=run, z0=z0, z1=z1, w=w, up=up))
    H.teil(f"nothalt_{i}", Netz().revolve([(.0005, .03), (.024, .028), (.028, .012), (.02, 0)][::-1], "schalter_rot", 18, "z"), at(x + w / 2 + .222, y0 + .15, z0 + .62) @ at(0, 0, 0, 0, 0, HALF), art="knopf", weg=[0, 0, -.012], text="Rolltreppe an/aus", aktion=f"rolltreppe:{i}", griff=[.12, .12, .12])
    return L


def step_mesh(w=1.0):
    b = Netz()
    b.rbox((0, .20, -.012), (w - .02, .40, .024), "stufe", .003, 1)
    for k in range(24):
        b.rbox((-w / 2 + .04 + k * (w - .08) / 23, .20, .004), (.012, .395, .010), "stufe", .001, 1)
    g = [[(e * (w / 2 - .01), .0 + .02 * math.sin(t * math.pi), -.23 * t) for t in np.linspace(0, 1, 5)] for e in (-1, 1)]
    t = Netz().grid(np.array(g), "x")
    b.grid(np.array(g), "stufe", flip=bool(np.concatenate(t.N)[0][1] > 0))
    b.rbox((0, .012, .004), (w - .03, .02, .011), "lack_gelb", .001, 1)
    return b


# ---- Gepäckausgabe --------------------------------------------------------------------------------------------------------
def carousel(H, i, cx, cy, L=9.0, R=1.6):
    """Umlaufband (Rundkurs um eine Insel); Platten bewegt Godot."""
    b = H.z("ausgabe")
    ring = lambda r, z: [(cx + s * L / 2 + r * math.cos(a), cy + r * math.sin(a), z) for s, a0 in ((1, -HALF), (-1, HALF)) for a in np.linspace(a0, a0 + math.pi, 17) ]
    b.loft([ring(R + .62, 0), ring(R + .62, .34), ring(R + .56, .38)], "flug_metall", False, False)
    b.loft([ring(R + .56, .38), ring(R + .50, .38), ring(R + .50, .30)], "flug_dunkel", False, False)
    b.loft([ring(R - .52, .30), ring(R - .52, .62), ring(R - .58, .66), ring(R - .7, .66)], "flug_metall", False, True)
    b.flat(ring(R + .62, .20)[::1], "flug_dunkel", n=(0, 0, 1))
    b.rbox((cx, cy, 1.0), (4.2, 1.1, .70), "flug_navy", .04, 3)
    b.rbox((cx - 1.6, cy, 2.05), (.10, .10, 1.5), "flug_metall", .02)
    b.rbox((cx + 1.6, cy, 2.05), (.10, .10, 1.5), "flug_metall", .02)
    H.schirm(f"band_{i}", cx, cy - .14, 2.55, 3.0, .62, 0)
    H.schirm(f"band_{i}_r", cx, cy + .14, 2.55, 3.0, .62, math.pi)
    H.extra.setdefault("baender", []).append(dict(x=cx, y=cy, L=L, R=R, z=.345))
    H.wand(cx - L / 2, cy - R - .6, 0, cx + L / 2, cy + R + .6, .34)
    for s in (-1, 1):
        H.extra.setdefault("zylinder", []).append([cx + s * L / 2, cy, 0, R + .6, .34])
        H.extra["zylinder"].append([cx + s * L / 2, cy, 0, R - .55, .66])
    H.wand(cx - L / 2, cy - R + .55, 0, cx + L / 2, cy + R - .55, .66)
    H.wand(cx - 2.1, cy - .55, 0, cx + 2.1, cy + .55, 1.35)
    H.teil(f"bandknopf_{i}", Netz().revolve([(.05, 0), (.05, .012), None, (.032, .012), (.03, .03), (.0005, .032)], "leucht_gruen_klein", 20, "z"), at(cx + 1.0, cy - .55, 1.05, 0, HALF), art="knopf", weg=[0, 0, -.012], text="Gepäckband an/aus", aktion=f"band:{i}", griff=[.3, .3, .3])


def plate():
    """Gummiplatte des Gepäckbands (Sichelform)."""
    b = Netz()
    o = [(-.50, -.16), (-.25, -.10), (0, -.08), (.25, -.10), (.50, -.16), (.50, .13), (.25, .19), (0, .21), (-.25, .19), (-.50, .13)]
    b.loft([[(p[0], p[1], 0) for p in o], [(p[0], p[1], .014) for p in o]], "gummi_band", False, True)
    return b


# ---- Gebäude --------------------------------------------------------------------------------------------------------------
def shell(H):
    # Böden
    f = H.z("boden")
    G = lambda x0, y0, x1, y1, z, m: f.flat([(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], m, n=(0, 0, 1))
    G(-X, 0, X, 20, 0, "boden_terrazzo")
    G(-X, 20, X, D, 0, "boden_terrazzo")
    H.wand(-X, 0, -.5, X, D, 0)
    hole = (13.3, 27.6, 21.9, 40.36)                                      # Rolltreppen und Treppe
    y0 = 22.0
    for a in ((-X, y0, hole[0], D), (hole[2], y0, X, D), (hole[0], y0, hole[2], hole[1]), (hole[0], hole[3], hole[2], D)):
        G(*a, UP, "boden_terrazzo")
        f.flat([(a[0], a[1], UP - SLAB), (a[2], a[1], UP - SLAB), (a[2], a[3], UP - SLAB), (a[0], a[3], UP - SLAB)], "decke_metall", n=(0, 0, -1))
        H.wand(a[0], a[1], UP - SLAB, a[2], a[3], UP)
    for a, c, n in (((hole[0], hole[1]), (hole[0], hole[3]), (1, 0, 0)), ((hole[2], hole[1]), (hole[2], hole[3]), (-1, 0, 0)), ((hole[0], hole[1]), (hole[2], hole[1]), (0, 1, 0)), ((hole[0], hole[3]), (hole[2], hole[3]), (0, -1, 0))):
        f.flat([(a[0], a[1], UP - SLAB), (c[0], c[1], UP - SLAB), (c[0], c[1], UP), (a[0], a[1], UP)], "flug_weiss", n=n)
    f.flat([(-X, y0, UP - SLAB), (X, y0, UP - SLAB), (X, y0, UP), (-X, y0, UP)], "flug_weiss", n=(0, -1, 0))
    r = H.z("glasgelaender")
    railing(r, (hole[0], hole[1]), (hole[0], hole[3]), UP)
    railing(r, (hole[2], hole[1]), (hole[2], hole[3]), UP)
    railing(r, (hole[0], hole[1]), (hole[2], hole[1]), UP)
    H.wand(hole[0] - .04, hole[1], UP, hole[0] + .04, hole[3], UP + 1.1)
    H.wand(hole[2] - .04, hole[1], UP, hole[2] + .04, hole[3], UP + 1.1)
    H.wand(hole[0], hole[1] - .04, UP, hole[2], hole[1] + .04, UP + 1.1)
    # Lichtlinien und Fugen in der Decke unter der Gateebene
    for x in np.arange(-63, 64, 6.0):
        for ya, yb in ((23.0, 27.2), (28.0, 34.0), (35.0, 40.6), (41.4, 45.2)):
            if hole[0] - .6 < x < hole[2] + .6 and yb > hole[1] and ya < hole[3]:
                continue
            f.rbox((x, (ya + yb) / 2, UP - SLAB - .012), (.12, yb - ya, .03), "kabine_licht", .004, 1)
    # Dach: Haut oben, Blende, Holzlamellen unten, zwei Oberlichtbänder
    ys = np.linspace(-12, D + 7, 40)
    th = lambda y: .85 - .35 * abs((y - 17) / 32) ** 2
    sky = [(-24.0, -20.0), (20.0, 24.0)]
    spans = [(-X - 5, -24.0), (-20.0, 20.0), (24.0, X + 5)]
    dach = H.z("dach")
    def sheet(x0, x1, ya, yb):
        yy = [ya] + [y for y in ys if ya + .2 < y < yb - .2] + [yb]
        P = np.array([[(x, y, roof_z(y) + th(y)) for y in yy] for x in np.linspace(x0, x1, max(2, int((x1 - x0) / 8) + 1))])
        t = Netz().grid(P, "x")
        dach.grid(P, "zink_dach", flip=bool(np.concatenate(t.N)[0][2] < 0))
        Q = np.array([[(x, y, roof_z(y) + .16) for y in yy] for x in (x0, x1)])
        t = Netz().grid(Q, "x")
        dach.grid(Q, "flug_dunkel", flip=bool(np.concatenate(t.N)[0][2] > 0))
        for x in np.arange(x0 + .55, x1, .6):                            # Stehfalze
            dach.tube([(x, y, roof_z(y) + th(y) + .02) for y in yy[:-1:3] + [yy[-1]]], .022, "zink_dach", 4, False)
    for a in spans:
        sheet(*a, -12, D + 7)
    for a in sky:
        sheet(*a, -12, 4)
        sheet(*a, 42, D + 7)
        yy = np.linspace(4, 42, 15)
        g = H.z("dach_glas")
        for p, q in zip(yy[:-1], yy[1:]):
            g.flat([(a[0], p, roof_z(p) + th(p)), (a[1], p, roof_z(p) + th(p)), (a[1], q, roof_z(q) + th(q)), (a[0], q, roof_z(q) + th(q))], "glas_halle", n=(0, 0, 1))
        for y in yy:
            dach.rbox(((a[0] + a[1]) / 2, y, roof_z(y) + th(y) - .06), (4.0, .09, .16), "flug_weiss", .01)
        for x in (*a, (a[0] + a[1]) / 2):
            P = [(x, y, roof_z(y) + th(y) - .04) for y in yy]
            dach.tube(P, .055, "flug_weiss", 8)
        for x, n in ((a[0], (1, 0, 0)), (a[1], (-1, 0, 0))):             # Laibungen
            for p, q in zip(yy[:-1], yy[1:]):
                dach.flat([(x, p, roof_z(p)), (x, q, roof_z(q)), (x, q, roof_z(q) + th(q)), (x, p, roof_z(p) + th(p))], "flug_weiss", n=n)
        for y, n in ((4, (0, 1, 0)), (42, (0, -1, 0))):
            dach.flat([(a[0], y, roof_z(y)), (a[1], y, roof_z(y)), (a[1], y, roof_z(y) + th(y)), (a[0], y, roof_z(y) + th(y))], "flug_weiss", n=n)
    lam = H.z("lamellen")
    yy = np.linspace(-11.8, D + 6.8, 24)
    for x in np.arange(-X - 4.8, X + 4.9, .42):
        if any(a[0] - .1 < x < a[1] + .1 for a in sky):
            seg = [yy[yy < 4], yy[yy > 42]]
        else:
            seg = [yy]
        for s in seg:
            for dx, n in ((-.045, 0), (.045, 1)):
                P = np.array([[(x + dx, y, roof_z(y) + z) for y in s] for z in (0, .16)])
                t = Netz().grid(P, "x")
                lam.grid(P, "lamelle", flip=bool(np.concatenate(t.N)[0][0] * dx < 0))
            P = np.array([[(x + dx, y, roof_z(y)) for y in s] for dx in (-.045, .045)])
            t = Netz().grid(P, "x")
            lam.grid(P, "lamelle", flip=bool(np.concatenate(t.N)[0][2] > 0))
    for y, n in ((-12, (0, -1, 0)), (D + 7, (0, 1, 0))):                  # Stirnblenden
        dach.flat([(-X - 5, y, roof_z(y) - .02), (X + 5, y, roof_z(y) - .02), (X + 5, y, roof_z(y) + th(y)), (-X - 5, y, roof_z(y) + th(y))], "flug_weiss", n=n)
    for x, n in ((-X - 5, (-1, 0, 0)), (X + 5, (1, 0, 0))):
        for p, q in zip(ys[:-1], ys[1:]):
            dach.flat([(x, p, roof_z(p) - .02), (x, q, roof_z(q) - .02), (x, q, roof_z(q) + th(q)), (x, p, roof_z(p) + th(p))], "flug_weiss", n=n)
    # Stützen
    for xs_ in (-55, -33, -11, 11, 33, 55):
        for y in (10.0, 34.5):
            x = 9.5 if y > 30 and xs_ == 11 else xs_                    # Platz für die Rolltreppen
            tree_column(H.z("stuetzen"), x, y, 0, roof_z)
            H.wand(x - .28, y - .28, 0, x + .28, y + .28, 9)
            if y > 30:
                H.z("stuetzen").revolve([(.42, UP), (.42, UP + .10), (.30, UP + .13)], "flug_weiss", 28, "z", (x, y, 0))
        x = xs_
        tree_column(H.z("stuetzen"), x, -8.2, -.02, roof_z)
        H.wand(x - .28, -8.48, 0, x + .28, -7.92, 9)
    # Fassaden
    rf = lambda p: roof_z(p[1]) + .1
    dr = [(X - 33 - 1.68, X - 33 + 1.68, 2.9), (X - 1.68, X + 1.68, 2.9), (X + 33 - 1.68, X + 33 + 1.68, 2.9)]
    glass_wall(H, "front", (-X, 0), (X, 0), 0, rf, 3.0, (2.95, 6.2, 9.0), dr)
    up = [(X - 2 - 1.1, X - 2 + 1.1, 2.5), (X + 53.5 - 1.1, X + 53.5 + 1.1, 2.5)]
    glass_wall(H, "vorfeldseite", (-X, D), (X, D), UP, rf, 3.0, (2.55, 5.0), up)
    # Erdgeschoss zum Vorfeld: Paneele mit Fensterband, Türen
    doors = [(-58.0, "g4"), (-40.0, "g3"), (31.0, "ank"), (3.0, None)]
    w = H.z("paneele")
    x = -X
    while x < X - .01:
        x1 = min(X, x + 2.0)
        o = next((d for d in doors if d[1] and x - .01 <= d[0] + 1.4 and x1 + .01 >= d[0] - 1.4 and d[0] - 1.61 < (x + x1) / 2 < d[0] + 1.61), None)
        if not o:
            glassy = -62 < x < -26 or 26 < x < 60
            for z0, z1 in (((0, .9), (3.3, UP)) if glassy else ((0, 2.5), (2.5, UP))):
                w.rbox(((x + x1) / 2, D, (z0 + z1) / 2), (x1 - x - .015, .20, z1 - z0 - .015), "paneel", .012)
            if glassy:
                H.z("vorfeldseite_glas").flat([(x, D, .9), (x1, D, .9), (x1, D, 3.3), (x, D, 3.3)], "glas_halle", n=(0, 1, 0))
                w.rbox((x, D, 2.1), (.07, .18, 2.4), "flug_weiss", .008)
            H.wand(x, D - .1, 0, x1, D + .1, UP)
        x = x1
    for cx, k in doors[:3]:
        x0 = math.floor((cx - 1.6) / 2) * 2
        w.rbox((cx, D, 3.95), (4.0, .20, 2.1 - .015), "paneel", .012)
        H.wand(cx - 2, D - .1, 2.9, cx + 2, D + .1, UP)
        for e in (-1, 1):
            w.rbox((cx + e * 1.83, D, 1.45), (.34, .20, 2.9), "paneel", .012)
            H.wand(cx + e * 1.83 - .17, D - .1, 0, cx + e * 1.83 + .17, D + .1, 2.9)
    # Seitenwände
    for sx in (-1, 1):
        for i, y in enumerate(np.arange(0, D, 2.0)):
            zt = roof_z(y + 1) + .2
            for z0, z1 in ((0, 2.5), (2.5, UP), (UP, 7.5), (7.5, zt)):
                if z0 == UP and 2 < y < 44:
                    H.z("vorfeldseite_glas").flat([(sx * X, y, z0), (sx * X, y + 2, z0), (sx * X, y + 2, z1), (sx * X, y, z1)], "glas_halle", n=(sx, 0, 0))
                    w.rbox((sx * X, y, (z0 + z1) / 2), (.18, .07, z1 - z0), "flug_weiss", .008)
                    continue
                w.rbox((sx * X, y + 1, (z0 + z1) / 2), (.20, 1.985, z1 - z0 - .015), "paneel", .012)
        H.wand(sx * X - .1, 0, 0, sx * X + .1, D, 13)
    # Trennwand Land-/Luftseite, darüber Glas
    t = H.z("trennwand")
    gaps = [(-7.2, 7.2), (44.3, 47.7)]
    x = -X
    for a, c in gaps + [(X, X)]:
        t.rbox(((x + a) / 2, 20.0, 2.3), (a - x, .24, 4.6), "wand_airport", .006)
        H.wand(x, 19.88, 0, a, 20.12, 4.6)
        x = c
    for a, c in gaps:
        t.rbox(((a + c) / 2, 20.0, 3.75), (c - a, .24, 1.7), "wand_airport", .006)
        H.wand(a, 19.88, 2.9, c, 20.12, 4.6)
    t.rbox((0, 21.0, 4.60), (2 * X, 2.24, .08), "flug_weiss", .006)
    H.wand(-X, 19.9, 4.5, X, 22.1, 4.64)
    glass_wall(H, "empore", (-X, 22.06), (X, 22.06), UP, 7.6, 3.0, (2.55,), (), "flug_metall", .10)
    for x in np.arange(-X + .2, X, .6):                                  # Holzlamellen an der Trennwand
        if any(a - .05 < x < c + .05 for a, c in gaps):
            continue
        t.rbox((x, 19.84, 3.5), (.05, .08, 2.1), "lamelle", .006, 1)


def furnish(H):
    s = H.z("schilder")
    # Eingangstüren
    for i, x in enumerate((-33, 0, 33)):
        sliding_door(H, i, x, 0, 0, 0)
        H.z("matten").rbox((x, 1.3, .006), (3.4, 2.0, .014), "fussmatte", .004)
        H.z("matten").rbox((x, -1.2, .0), (3.4, 1.6, .014), "fussmatte", .004)
    sliding_door(H, 3, 46.0, 20.0, 0, 0, 3.2, 2.6, "ausgang")
    sliding_door(H, 4, -58.0, D, 0, 0, 2.9, 2.6, "gate4")
    sliding_door(H, 5, -40.0, D, 0, 0, 2.9, 2.6, "gate3")
    sliding_door(H, 6, 31.0, D, 0, 0, 2.9, 2.6, "auto")
    # Der Name über dem Eingang entsteht im Spiel aus src/stadt.json (flughafen.gd, _names)
    H.extra["dachname"] = [0, -11.6, round(float(roof_z(-12)) + .92, 3)]
    # Leitschilder in der Halle
    sign(s, -21, 8.5, 4.3, 0, [("icon", "koffer"), ("text", "Enregistrement  Check-in", "schild_gelb"), ("text", "1-10")], hang=6.2)
    sign(s, 21, 8.5, 4.3, 0, [("icon", "koffer"), ("text", "Enregistrement  Check-in", "schild_gelb"), ("text", "11-20")], hang=6.2)
    sign(s, 0, 17.6, 3.75, 0, [("icon", "pfeil"), ("icon", "flug"), ("text", "Portes  Gates 1-4", "schild_gelb"), ("text", "Sûreté  Security")], hang=.0)
    sign(s, 46, 19.70, 3.4, 0, [("icon", "koffer"), ("text", "Arrivées  Arrivals", "schild_gelb")], double=False)
    sign(s, -52, 9.0, 4.2, 0, [("icon", "tasse"), ("text", "Café", "schild_gelb"), ("text", "Presse")], hang=6.2)
    sign(s, 50, 8.5, 4.2, 0, [("icon", "mann"), ("icon", "frau"), ("text", "Toilettes", "schild_gelb"), ("icon", "pfeil", -HALF)], hang=6.2)
    # Abflugtafel
    for e in (-4.2, 4.2):
        s.tube([(e, 11.2, 8.9), (e, 11.2, roof_z(11.2))], .03, "flug_metall", 10)
    s.rbox((0, 11.2, 7.35), (10.4, .34, 3.3), "flug_dunkel", .04, 3)
    H.schirm("tafel", 0, 11.02, 7.35, 10.0, 2.95, 0, 0, False)
    H.schirm("tafel_r", 0, 11.38, 7.35, 10.0, 2.95, math.pi, 0, False)
    # Check-in
    for k, x0 in enumerate((-31.0, 11.0)):
        for i in range(10):
            checkin(H, k * 10 + i, x0 + 1.0 + i * 2.0, 15.0, "")
        c = H.z("checkin")
        c.rbox((x0 + 10, 17.55, .16), (20.4, .90, .30), "flug_dunkel", .01)         # Sammelband
        c.rbox((x0 + 10, 17.55, .33), (20.4, .80, .04), "gummi_band", .01)
        for e in (17.08, 18.02):
            c.rbox((x0 + 10, e, .24), (20.6, .05, .42), "flug_metall", .01)
        H.wand(x0 - .2, 17.05, 0, x0 + 20.2, 18.05, .40)
        m = "flug_navy" if k == 0 else "flug_koralle"
        c.rbox((x0 + 10, 19.80, 2.45), (20.0, .06, 1.5), m, .01)
        text(c, "LUMIÈRE" if k == 0 else "Corail  ·  Alizé".replace("·", "-"), "Cinzel" if k == 0 else "Pacifico", .8, "schild_weiss", at(x0 + 10, 19.755, 2.15), .02, "c", .12 if k == 0 else 0)
        for e in (0, 1):                                                 # Tunnel, in dem das Gepäck verschwindet
            xx = x0 - .75 + e * 21.5
            c.rbox((xx, 17.55, .85), (1.1, 1.3, 1.7), "flug_metall", .03)
            for q in range(9):
                c.rbox((xx + (.56 if e == 0 else -.56), 17.15 + q * .10, .62), (.006, .095, .56), "flug_dunkel", .002, 1)
            H.wand(xx - .55, 16.9, 0, xx + .55, 18.2, 1.7)
        pts = []
        for r in range(3):
            y = 12.6 - r * 1.15
            stanchion(H.z("absperrung"), [(x0 + 3 + a * 2.4, y) for a in range(7)])
            pts.append(y)
        H.wand(x0 + 3, 12.55, 0, x0 + 17.4, 12.65, 1.0)
        H.wand(x0 + 3, 11.40, 0, x0 + 17.4, 11.50, 1.0)
        H.wand(x0 + 3, 10.25, 0, x0 + 17.4, 10.35, 1.0)
    H.extra["sammelband"] = dict(y=17.55, z=.355, raender=[[-31.75, -10.25], [10.25, 31.75]])
    # Automaten für Bordkarten
    for i in range(6):
        kiosk(H, i, (-8.4, -6.9, -5.4, 5.4, 6.9, 8.4)[i], 7.0, 0)
    # Auskunft
    q = H.z("auskunft")
    cx, cy = 38.0, 9.5
    for r, z0, z1, m in ((1.75, 0, .10, "flug_dunkel"), (1.80, .10, 1.02, "eiche")):
        q.revolve([(r, z0), (r, z1)], m, 48, "z", (cx, cy, 0), -.25, TAU - 1.05)
    a0, a1 = -.25, TAU - 1.05
    q.revolve([(1.25, 1.03), (1.25, 1.075), None, (1.92, 1.02), (1.92, 1.075), None, (1.92, 1.075), (1.25, 1.075), None, (1.25, 1.03), (1.92, 1.02)], "marmor", 48, "z", (cx, cy, 0), a0, a1)
    q.revolve([(1.82, .16), (1.82, .19)], "leucht_linie", 48, "z", (cx, cy, 0), a0, a1)
    q.revolve([(1.72, 1.0), (1.72, 0)], "flug_weiss", 48, "z", (cx, cy, 0), a0, a1)
    for a in np.linspace(a0 + .1, a1 - .1, 12):
        H.wand(cx + 1.6 * math.cos(a) - .30, cy + 1.6 * math.sin(a) - .30, 0, cx + 1.6 * math.cos(a) + .30, cy + 1.6 * math.sin(a) + .30, 1.05)
    q.tube([(cx, cy, 0), (cx, cy, 3.6)], .07, "flug_metall", 14)
    q.revolve([(.0005, 3.55), (.62, 3.55), (.66, 3.60), (.66, 4.20), (.62, 4.25), (.0005, 4.25)], "schild_gelb", 40, "z", (cx, cy, 0))
    for a in range(4):
        text(q, "i", "Playfair", .72, "schild_dunkel", at(cx, cy, 3.66, a * HALF) @ at(0, -.665, 0), 0)
    H.teil("mikrofon", Netz().revolve([(.05, 0), (.055, .01), (.05, .02)], "flug_dunkel", 18, "z").tube([(0, 0, .02), (0, .01, .16), (0, -.05, .27)], .006, "flug_metall", 8).revolve([(.0005, -.0), (.014, .005), (.016, .03), (.0005, .045)], "flug_dunkel", 14, "z", (0, -.06, .26)), at(cx - .4, cy - 1.52, 1.075), art="knopf", weg=[0, 0, 0], text="Durchsage", aktion="durchsage", griff=[.25, .25, .40])
    H.ding("bar_chair_round_01", cx - .3, cy - .7, 0, 10)
    H.ding("classic_laptop", cx + .35, cy - 1.55, 1.075, 175)
    H.ding("potted_plant_04", cx - 1.3, cy + .95, 1.075, 30, scale=.8)
    # Café in der Halle
    x0, y0 = -64.5, 3.0
    c = H.z("cafe")
    c.rbox((x0 + 3.6, 19.80, 2.0), (12.6, .05, 3.6), "eiche_dunkel", .01)
    counter(H, "cafe", -60.0, 16.2, 0, 0, 7.6, .75, 1.05, "eiche", "marmor")
    c.rbox((-60.0, 19.2, .92), (8.4, .62, .05), "marmor", .01)
    c.rbox((-60.0, 19.25, .45), (8.4, .55, .88), "eiche_dunkel", .01)
    H.wand(-64.2, 18.9, 0, -55.8, 19.8, .95)
    for k, z in enumerate((1.65, 2.15, 2.65)):
        c.rbox((-60.0, 19.62, z), (8.0, .30, .04), "eiche", .006)
        for i in range(5):
            H.ding(("wine_bottles_01", "brass_goblets", "tea_set_01", "ceramic_vase_03", "wine_bottles_01")[(i + k) % 5], -63.2 + i * 1.6, 19.60, z + .02, i * 40)
    coffee_machine(c, at(-61.5, 19.25, .945))
    H.ding("CashRegister_01", -57.2, 16.2, 1.075, 180)
    for i, (m, sc) in enumerate((("croissant", 1), ("carrot_cake", 1), ("strawberry_chocolate_cake", 1), ("croissant", 1), ("croissant", 1), ("croissant", 1))):
        H.ding(m, -62.6 + i * .52, 16.2, 1.075, i * 50, scale=sc)
    c.rbox((-61.3, 16.42, 1.30), (3.3, .012, .44), "glas_halle", .004, 1)
    c.rbox((-61.3, 16.0, 1.30), (3.3, .012, .44), "glas_halle", .004, 1)
    c.rbox((-61.3, 16.21, 1.525), (3.3, .44, .012), "glas_halle", .004, 1)
    H.schirm("menue_0", -62.0, 17.9, 2.75, 1.7, .8, 0, .12, zone="cafe")
    H.schirm("menue_1", -60.0, 17.9, 2.75, 1.7, .8, 0, .12, zone="cafe")
    H.schirm("menue_2", -58.0, 17.9, 2.75, 1.7, .8, 0, .12, zone="cafe")
    for x in (-62.9, -57.1):
        c.tube([(x, 17.97, 3.0), (x, 17.97, roof_z(18))], .015, "flug_metall", 8)
    c.tube([(-62.95, 17.97, 3.2), (-57.05, 17.97, 3.2)], .02, "flug_metall", 8)
    for x, y in ((-62.5, 5.0), (-59.0, 6.4), (-62.8, 9.2), (-58.4, 10.6), (-55.4, 4.6), (-62.0, 12.8)):
        H.ding("coffee_table_round_01" if (x + y) % 2 < 1 else "round_wooden_table_02", x, y, 0, x * 7)
        for a in (20, 200):
            H.ding("dining_chair_02", x + .95 * math.cos(math.radians(a)), y + .95 * math.sin(math.radians(a)), 0, a + 90)
    planter(H, "cafe", -53.2, 3.2, 0, 1.8, .6, .6)
    planter(H, "cafe", -53.2, 9.6, 0, 1.8, .6, .6, model="anthurium_botany_01", scale=1.2)
    # Presse und Reisebedarf
    for i in range(4):
        gondola(H, -48.6 + (i % 2) * 3.4, 12.6 + (i // 2) * 2.3, 0, 0, 2.2, 1.45, ("presse", "schoko", "presse", "pluesch")[i], 40 + i, zone="presse")
    counter(H, "presse", -41.8, 13.6, 0, HALF, 2.6, .7, 1.0, "flug_weiss", "eiche")
    H.ding("CashRegister_01", -41.8, 14.2, 1.02, 90)
    H.z("presse").rbox((-45.5, 19.80, 2.0), (11.0, .05, 3.6), "karton_rot", .01)
    text(H.z("presse"), "Presse & Voyage", "Pacifico", .75, "schild_weiss", at(-45.5, 19.77, 2.4), .02)
    gondola(H, -47.5, 19.45, 0, 0, 3.6, 1.45, "presse", 51, False, "presse")
    gondola(H, -43.2, 19.45, 0, 0, 3.6, 1.45, "schoko", 52, False, "presse")
    # Toiletten Landseite
    restroom(H, "halle", 56.7, 3.0, 0)
    # Sitzgruppen, Pflanzen, Müll in der Halle
    for x in (-24, -16, 16, 24):
        bench(H, x, 4.4, 0, math.pi, 4)
        bench(H, x, 5.2, 0, 0, 4)
        H.wand(x - 1.2, 4.1, 0, x + 1.2, 5.5, .46)
    for x in (-42.5, -11, 11, 42.5):
        palme(H, "halle", x, 3.2, 0, x * 5, 1.25)
    for x in (-37.6, 28.6, 50.5):
        bin3(H.z("muell"), x, 1.0, 0, math.pi)
        H.wand(x - .57, .78, 0, x + .57, 1.22, 1.0)
    vending(H, 0, 53.0, 19.2, 0, 0)
    vending(H, 1, 54.2, 19.2, 0, 0)
    for i in range(7):                                                   # Gepäckwagen, ineinander geschoben
        H.viel("wagen", cart, at(27.2 + 0, 2.2 + i * .30, 0, math.pi))
    H.wand(26.9, 1.7, 0, 27.5, 4.5, 1.0)
    H.extra["wagen"] = [[-27.5, 2.5, 0, 20], [36.0, 3.6, 0, 200], [51.0, 25.0, 0, 90], [40.0, 24.0, 0, 0]]
    # Sicherheitskontrolle
    egate(H, 0, 0, 19.2, 0, 4, "schleuse")
    k = H.z("kontrolle")
    for e in (-1, 1):
        k.rbox((e * 4.65, 19.2, .55), (5.0, .05, 1.1), "glas_halle", .01)
        k.rbox((e * 4.65, 19.2, 1.12), (5.0, .06, .04), "flug_metall", .01)
        H.wand(e * 2.05, 19.15, 0, e * 7.2, 19.25, 1.1)
        k.rbox((e * 7.25, 25.2, 2.27), (.16, 10.4, 4.54), "wand_airport", .006)
        H.wand(e * 7.25 - .08, 20, 0, e * 7.25 + .08, 30.4, 4.5)
    lane(H, 0, -3.3, 21.2)
    lane(H, 1, 2.6, 21.2)
    sign(s, -1.6, 21.6, 3.3, 0, [("text", "Contrôle de sûreté  Security control", "schild_gelb")], hang=1.2)
    k.rbox((.35, 28.0, .45), (.05, 3.2, .06), "flug_metall", .01)
    for y in (28.6, 29.6):
        k.rbox((6.6, y, .43), (.9, .42, .08), "sitz_navy", .03, 3)
        k.rbox((6.6, y, .20), (.7, .30, .38), "flug_grau", .02)
        H.wand(6.15, y - .21, 0, 7.05, y + .21, .47)
    # Duty-free
    f = H.z("boden")
    pts = [np.array(p) for p in ((0, 30.4), (0, 32.5), (1.5, 34.4), (4.5, 35.3), (7.5, 35.4))]
    rows = []
    for i, p in enumerate(pts):
        d = pts[min(i + 1, len(pts) - 1)] - pts[max(0, i - 1)]
        d /= np.linalg.norm(d)
        n = np.array([-d[1], d[0]])
        rows.append([(*(p + n * 1.5), .005), (*(p - n * 1.5), .005)])
    t = Netz().grid(np.array(rows), "x")
    f.grid(np.array(rows), "granit_dunkel", flip=bool(np.concatenate(t.N)[0][2] < 0))
    dz = H.z("dutyfree")
    shopfront(H, "dutyfree", -7.1, 7.1, 30.5, 0, "DUTY FREE", "karton_schwarz", 3.0, .6, "PoiretOne", 0, "schriftgold")
    for x0, x1 in ((-14.0, -7.25), (7.25, 11.6)):
        dz.rbox(((x0 + x1) / 2, 30.4, 2.27), (x1 - x0, .16, 4.54), "wand_airport", .006)
        H.wand(x0, 30.3, 0, x1, 30.5, 4.5)
    dz.rbox((-14.0, 33.2, 2.27), (.16, 5.6, 4.54), "wand_airport", .006)
    H.wand(-14.1, 30.4, 0, -13.9, 36.0, 4.5)
    dz.rbox((-14.0, 42.9, 2.27), (.16, 6.2, 4.54), "wand_airport", .006)
    H.wand(-14.1, 39.8, 0, -13.9, D, 4.5)
    dz.rbox((-14.0, 37.9, 3.75), (.16, 3.8, 1.55), "wand_airport", .006)
    H.wand(-14.1, 36, 2.95, -13.9, 39.8, 4.5)
    for i, (x, y, rz, m) in enumerate(((-4.6, 33.4, 0, "duft"), (-8.4, 33.4, 0, "duft"), (-3.6, 37.6, 0, "schoko"), (-7.4, 37.6, 0, "schoko"), (-10.9, 37.6, 0, "pluesch"), (-5.0, 41.6, 0, "wein"), (-9.0, 41.6, 0, "wein"), (3.0, 38.6, 0, "duft"), (6.6, 38.6, 0, "schoko"), (5.2, 32.6, 0, "duft"))):
        gondola(H, x, y, 0, rz, 2.8 if m != "pluesch" else 1.9, 1.35, m, i)
    for x, m in ((-11.4, "wein"), (-7.6, "duft"), (-3.8, "duft")):
        gondola(H, x, 45.55, 0, 0, 3.4, 2.05, m, int(x * 3) + 90, False)
    for x in (2.2, 5.4):
        counter(H, "dutyfree", x, 42.3, 0, 0, 2.4, .75, 1.0, "karton_schwarz", "messing")
        H.ding("CashRegister_01", x + .5, 42.3, 1.02, 180)
        H.extra.setdefault("kassen", []).append([x, 42.3])
    text(dz, "CAISSE", "PoiretOne", .5, "schriftgold", at(3.8, 45.86, 2.6), .02)
    dz.rbox((3.8, 45.88, 2.2), (6.6, .05, 3.0), "karton_schwarz", .01)
    # Kern: Rolltreppen, feste Treppe, Aufzug
    escalator(H, 0, 14.4, 29.0, 0, UP, True)
    escalator(H, 1, 16.4, 29.0, 0, UP, False)
    st = H.z("treppe")
    n = 29
    rise, td = UP / n, .30
    ys0 = 40.36 - n * td
    for i in range(n):
        st.rbox((19.75, ys0 + (i + .5) * td, (i + .5) * rise), (2.4, td + .02, rise), "granit", .006, 1)
        st.rbox((19.75, ys0 + i * td + .03, (i + 1) * rise + .001), (2.3, .04, .006), "lack_gelb" if i in (0, n - 1) else "flug_dunkel", .002, 1)
    H.extra.setdefault("rampen", []).append([18.55, 20.95, ys0 - td * .3, 0, 40.36, UP])
    st.flat([(18.55, ys0, 0), (18.55, 40.36, UP), (18.55, 40.36, 0)], "flug_weiss", n=(-1, 0, 0))
    st.flat([(20.95, ys0, 0), (20.95, 40.36, UP), (20.95, 40.36, 0)], "flug_weiss", n=(1, 0, 0))
    st.flat([(18.55, 40.36, 0), (20.95, 40.36, 0), (20.95, 40.36, UP), (18.55, 40.36, UP)], "flug_weiss", n=(0, 1, 0))
    for x in (18.58, 20.92):
        st.tube([(x, ys0, .95), (x, 40.36, UP + .95), (x, 41.0, UP + 1.0)], .024, "flug_metall", 12)
        for i in range(0, n + 1, 4):
            st.tube([(x, ys0 + i * td, i * rise), (x, ys0 + i * td, i * rise + .95)], .014, "flug_metall", 8)
        H.extra.setdefault("schraegen", []).append([x - .04, ys0, 0, x + .04, 40.36, UP, 1.0])
    H.wand(18.55, 38.0, 0, 20.95, 40.5, 2.8)
    # Wände des Kernbereichs, damit aus dem Kontrollbereich nur Rolltreppe, Duty-free und Gates erreichbar sind
    st.rbox((23.4, 33.0, 2.27), (.16, 26.0, 4.54), "wand_airport", .006)
    H.wand(23.3, 20, 0, 23.5, D, 4.5)
    sign(s, 14.8, 28.2, 3.4, 0, [("icon", "pfeil"), ("icon", "flug"), ("text", "Portes  Gates 1-2", "schild_gelb")], hang=1.1)
    sign(s, -13.86, 37.9, 3.4, HALF, [("icon", "pfeil"), ("icon", "flug"), ("text", "Portes  Gates 3-4", "schild_gelb")], double=False)
    # Ebene 0 West: Bus- und Vorfeldgates 3 und 4
    for gx, g in ((-58.0, 4), (-40.0, 3)):
        gate(H, gx, 0, g, 38.4, 43.6)
    for x in (-60, -52, -44, -36, -28, -20):
        for y in (26.0, 31.0):
            for d, r in ((-.42, math.pi), (.42, 0)):
                bench(H, x, y + d, 0, r, 5, "sitz_koralle_leder")
            H.wand(x - 1.5, y - .8, 0, x + 1.5, y + .8, .46)
    vending(H, 2, -62.5, 21.0, 0, math.pi)
    vending(H, 3, -61.3, 21.0, 0, math.pi)
    bin3(H.z("muell"), -48, 21.0, 0, math.pi)
    H.wand(-48.6, 20.7, 0, -47.4, 21.3, 1.0)
    for x in (-64.0, -32.0, -15.5):
        palme(H, "muell", x, 43.8, 0, x * 3, 1.1)
    # Gepäckausgabe Ost
    for i, y in enumerate((27.0, 36.5)):
        carousel(H, i, 42.0, y)
    H.wand(25.0, 45.9, 0, 26, 46, 1)
    sign(s, 42, 23.0, 3.5, 0, [("icon", "koffer"), ("text", "Retrait des bagages  Baggage claim", "schild_gelb")], hang=.95)
    sign(s, 46, 20.30, 3.4, math.pi, [("text", "Sortie  Exit", "schild_gelb"), ("icon", "pfeil")], double=False)
    for i in range(6):
        H.viel("wagen", cart, at(63.8, 24 + i * .30, 0, math.pi))
    H.wand(63.4, 23.5, 0, 64.2, 26.2, 1.0)
    bench(H, 62.0, 34.0, 0, HALF, 5)
    bench(H, 62.0, 40.0, 0, HALF, 5)
    H.wand(61.6, 32.4, 0, 62.4, 41.6, .46)
    # Gateebene
    gate(H, 53.5, UP, 1, 40.2, 43.4)
    gate(H, -2.0, UP, 2, 40.2, 43.4)
    for x in (30, 37.5, 45, 61.5, -16, -23.5, 4.6, -9.4):
        for y in ((30.0, 35.0, 40.0) if x not in (4.6, -9.4) else (30.5, 36.0)):
            for d, r in ((-.42, math.pi), (.42, 0)):
                bench(H, x, y + d, UP, r, 5 if x != 61.5 else 4, "sitz_navy")
            H.wand(x - 1.5, y - .8, UP, x + 1.5, y + .8, UP + .46)
    for x in (26.0, 49.5, -20.0, -27.2, 9.6):
        planter(H, "oben", x, 44.6, UP, 1.8, .6, .55)
    sign(s, 23.8, 25.0, UP + 2.9, 0, [("icon", "pfeil", HALF), ("text", "2", "schild_gelb"), ("icon", "flug"), ("text", "1", "schild_gelb"), ("icon", "pfeil", -HALF)], h=.5, hang=2.6)
    # Bar auf der Gateebene
    b = H.z("bar")
    counter(H, "bar", -36.0, 26.6, UP, 0, 8.0, .8, 1.10, "flug_navy", "messing")
    b.rbox((-36.0, 22.55, UP + 1.5), (9.0, .06, 2.9), "eiche_dunkel", .01)
    b.rbox((-36.0, 22.95, UP + .45), (8.6, .6, .90), "eiche_dunkel", .01)
    b.rbox((-36.0, 22.95, UP + .92), (8.7, .66, .04), "marmor_dunkel", .008)
    H.wand(-40.4, 22.6, UP, -31.6, 23.3, UP + .95)
    for k, z in enumerate((1.45, 1.95, 2.45)):
        b.rbox((-36.0, 22.75, UP + z), (8.4, .32, .035), "messing", .006)
        b.rbox((-36.0, 22.62, UP + z + .02), (8.4, .02, .012), "leucht_linie", .002, 1)
        for i in range(9):
            H.ding("wine_bottles_01" if (i + k) % 3 else "brass_goblets", -39.6 + i * .9, 22.75, UP + z + .02, i * 31)
    coffee_machine(b, at(-33.4, 22.95, UP + .945))
    text(b, "Le Hublot", "Lobster", .62, "schriftgold", at(-36.0, 22.50 + .02, UP + 2.62), .02)
    for i in range(7):
        H.ding("bar_chair_round_01", -39.2 + i * 1.07, 27.45, UP, 180 + i * 13 % 30)
    for x, y in ((-39, 30.5), (-35, 31.5), (-31, 30.2), (-38, 34.6), (-32, 35.2)):
        H.ding("coffee_table_round_01", x, y, UP, x * 9)
        for a in (0, 180):
            H.ding("modern_arm_chair_01", x + 1.15 * math.cos(math.radians(a)), y, UP, a + 90)
    # Ruhebereich West
    for i, (x, y, r) in enumerate(((-62, 38, 90), (-62, 42, 90), (-57, 43.5, 180), (-52, 43.5, 180), (-47, 43.5, 180))):
        H.ding("mid_century_lounge_chair", x, y, UP, r)
        H.ding("side_table_01", x + (1.0 if r == 180 else 0), y - (0 if r == 180 else 1.2), UP, 0)
    H.z("oben").flat([(-65, 36, UP + .006), (-44, 36, UP + .006), (-44, 45.4, UP + .006), (-65, 45.4, UP + .006)], "teppich_blau", n=(0, 0, 1))
    for x in (-64.6, -45.0):
        palme(H, "oben", x, 44.6, UP, x * 3, 1.2)
    restroom(H, "oben", -64.6, 23.2, UP, True)
    vending(H, 4, -44.5, 23.0, UP, math.pi)
    vending(H, 5, 27.5, 23.0, UP, math.pi)
    bin3(H.z("muell"), 29.4, 22.9, UP, math.pi)
    # Fernrohr an der Glasfront
    for i, x in enumerate((20.0, -46.0)):
        t = Netz().tube([(0, 0, .0), (0, 0, .10)], .05, "flug_metall", 14).rbox((0, 0, .20), (.20, .34, .20), "flug_grau", .05, 3)
        for e in (-.045, .045):
            t.tube([(e, -.17, .22), (e, -.25, .22)], .026, "flug_dunkel", 14)
            t.tube([(e, .16, .22), (e, .30, .22)], [.034, .042], "flug_dunkel", 16)
        H.z("oben").revolve([(.22, 0), (.22, .03), (.05, .06), (.05, 1.18)], "flug_metall", 22, "z", (x, 45.2, UP))
        H.teil(f"fernrohr_{i}", t, at(x, 45.2, UP + 1.18), art="fernrohr", text="Fernrohr", griff=[.3, .6, .4])


def posters(H):
    """Leuchtplakate an den großen Wandflächen, Teppiche unter den Sitzgruppen."""
    W = [(-38.4, 19.70, 2.0, 0), (39.0, 19.70, 2.0, 0), (10.6, 30.25, 2.3, 0), (-20.0, 20.28, 2.3, math.pi), (-34.0, 20.28, 2.3, math.pi), (-55.0, 20.28, 2.3, math.pi), (32.0, 20.28, 2.3, math.pi), (56.0, 20.28, 2.3, math.pi), (23.62, 30.0, 2.3, HALF), (23.62, 38.0, 2.3, HALF), (-7.10, 27.6, 2.2, HALF), (13.0, 19.70, 2.0, 0)]
    for i, (x, y, z, r) in enumerate(W[:11]):
        T = at(x, y, z, r)
        H.z("plakate").add(Netz().rbox((0, .04, 0), (3.10, .10, 2.10), "flug_metall", .02), T)
        H.schirm(f"plakat_{i}", *(T @ np.array([0, -.016, 0, 1]))[:3], 3.0, 2.0, r, 0, False)
    c = H.z("teppiche")
    def rug(x0, y0, x1, y1, z, m):
        c.rbox(((x0 + x1) / 2, (y0 + y1) / 2, z + .004), (x1 - x0, y1 - y0, .012), m, .004, 1)
    rug(27.4, 28.2, 47.6, 41.8, UP, "teppich_blau")
    rug(-26.0, 28.2, -13.4, 41.8, UP, "teppich_koralle")
    rug(-62.4, 24.2, -17.6, 32.8, 0, "teppich_koralle")
    rug(-26.4, 3.4, -13.6, 6.2, 0, "teppich_blau")
    rug(13.6, 3.4, 26.4, 6.2, 0, "teppich_blau")


def gate(H, x, z, n, yd, ye):
    """Flugsteig: Pult, Anzeige, Schleuse, Ziffer. ye: Lage der Bordkartenschleuse."""
    zone = f"gate{n}"
    b = H.z(zone)
    counter(H, zone, x + 3.6, yd + .9, z, 0, 2.6, .75, 1.08, "flug_weiss", "eiche")
    b.rbox((x + 3.0, yd + 1.05, z + 1.26), (.44, .04, .28), "flug_dunkel", .01)
    H.ding("bar_chair_round_01", x + 3.5, yd + 2.0, z, 190)
    egate(H, 10 + n, x, ye, z, 2, zone)
    for e in (-1, 1):
        b.rbox((x + e * 2.15, ye, z + .55), (2.3, .04, 1.1), "glas_halle", .01)
        b.rbox((x + e * 2.15, ye, z + 1.12), (2.3, .06, .04), "flug_metall", .01)
        H.wand(x + e * 1.0, ye - .04, z, x + e * 3.3, ye + .04, z + 1.12)
        b.rbox((x + e * 3.3, (ye + D) / 2, z + .55), (.04, D - ye, 1.1), "glas_halle", .01)
        b.rbox((x + e * 3.3, (ye + D) / 2, z + 1.12), (.06, D - ye, .04), "flug_metall", .01)
        H.wand(x + e * 3.3 - .04, ye, z, x + e * 3.3 + .04, D, z + 1.12)
    # Stele mit Ziffer und Bildschirm
    px = x - 2.6
    b.rbox((px, yd + .6, z + 1.65), (1.5, .22, 3.3), "flug_navy" if n == 1 else "flug_koralle" if n == 2 else "flug_gruen" if n == 3 else "flug_wein", .03, 3)
    text(b, str(n), "BebasNeue", 1.0, "schild_weiss", at(px, yd + .485, z + 2.35), .01)
    text(b, str(n), "BebasNeue", 1.0, "schild_weiss", at(px, yd + .715, z + 2.35, math.pi), .01)
    H.schirm(f"gate_{n}", px, yd + .48, z + 1.55, 1.25, .72, 0, 0, False)
    H.wand(px - .75, yd + .48, z, px + .75, yd + .72, z + 3.3)
    H.extra.setdefault("gates", {})[str(n)] = [x, ye, z]


def lights(H):
    """Leuchten: Deckenfluter in der Halle und Einbaustrahler; gerechnet wird nur nahe der Kamera."""
    for x in np.arange(-60, 61, 12.0):
        for y in (25.0, 32.0, 39.0, 44.0):
            if 12.5 < x < 23 and 27 < y < 42:
                continue
            H.lampe(x, y, UP - SLAB - .35, 1.1, 8.5)
        for y in (28.0, 40.0):
            H.lampe(x, y, UP + 4.6, 1.3, 11.0)
        for y in (6.0, 15.0):
            H.lampe(x, y, 5.6, 1.4, 12.0)
    q = H.z("leuchten")
    for x in np.arange(-60, 61, 12.0):                                   # Ringleuchten unter dem Dach
        for y, z in ((6.0, 5.9), (15.0, 5.9), (28.0, UP + 4.9), (40.0, UP + 4.9)):
            r = .62
            q.revolve([(r - .05, .05), (r - .05, 0), None, (r + .05, 0), (r + .05, .05), None, (r + .05, .05), (r - .05, .05)], "flug_weiss", 36, "z", (x, y, z))
            q.revolve([(r - .045, -.001), (r + .045, -.0012)], "kabine_licht", 36, "z", (x, y, z))
            for a in range(3):
                t = TAU * a / 3
                q.tube([(x + r * math.cos(t), y + r * math.sin(t), z + .05), (x, y, z + 1.1)], .004, "flug_metall", 5, False)
            q.tube([(x, y, z + 1.1), (x, y, roof_z(y))], .006, "flug_metall", 5, False)


def main(out):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    H = Bau("terminal")
    shell(H)
    furnish(H)
    posters(H)
    lights(H)
    from flugausbau import ausbau, laeden
    ausbau(H, X, D, UP, SLAB, roof_z, ((-24.0, -20.0), (20.0, 24.0)), (13.3, 27.6, 21.9, 40.36), bin3, suitcase, duffel)
    laeden(H, sys.modules[__name__], UP, SLAB)
    P = H.B
    for n, m in (("koffer_blau", suitcase(mat="koffer_blau")), ("koffer_rot", suitcase(.42, .25, .58, "koffer_rot")), ("koffer_silber", suitcase(.50, .30, .74, "flug_metall")), ("koffer_gelb", suitcase(.40, .24, .55, "koffer_gelb")), ("tasche", duffel()), ("tasche_blau", duffel("stoff_blau")),
                 ("stufe", step_mesh()), ("platte", plate()), ("wagen", cart()), ("wanne", tray()), ("dose", can("dose_rot"))):
        P.put("vorlage_" + n, m, at(0, 0, -50), local=True)
    H.fertig(out, "terminal")


if __name__ == "__main__":
    main(sys.argv[1])
