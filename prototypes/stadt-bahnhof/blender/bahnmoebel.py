"""Möbel, Schilder und Automaten für den Bahnhof. Koordinaten: x entlang der Gleise, y vom Vorplatz weg, z nach oben.

Ein Teil der Bauteile (Schilder, Waren, Automaten) stammt aus dem Flughafen (blender/flughafen.py) und steht hier als eigene
Fassung, damit beide Orte unabhängig bleiben.
"""
import json
import math
import os
import random
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bahnkern import *  # noqa: E402,F403

HALF = math.pi / 2


class Gruppe(Bau):
    """Baugruppe in eigenen Koordinaten, die sich gedreht und verschoben in einen Bau einsetzen lässt."""

    class _Merker:
        def __init__(self):
            self.liste = []

        def put(self, name, net, T=None, parent=None, local=False):
            self.liste.append((name, net, np.eye(4) if T is None else np.asarray(T, float)))

    def __init__(self):
        super().__init__("")
        self.B, self.mv = Gruppe._Merker(), []

    def viel(self, name, net, T):
        self.mv.append((name, net, np.asarray(T, float)))

    def ein(self, H, T, zone=None):
        T = np.asarray(T, float)
        dreh = math.atan2(T[1, 0], T[0, 0])
        pt = lambda *p: [round(float(v), 4) for v in (T @ np.array([*p, 1.0]))[:3]]
        for k, b in self.fest.items():
            H.z(zone or k).add(b, T)
        for n, net, M in self.B.liste:
            H.B.put(n, net, T @ M, local=True)
        for n, net, M in self.mv:
            H.viel(n, net, T @ M)
        H.teile += self.teile
        for k in self.kasten:
            P = np.array([pt(x, y, z) for x in (k[0], k[3]) for y in (k[1], k[4]) for z in (k[2], k[5])])
            H.wand(*P.min(0), *P.max(0))
        for n, x, y, z, d, o in self.dinge:
            H.ding(n, *pt(x, y, z), d + math.degrees(dreh), **o)
        for x, y, z, e, r, o in self.lampen:
            H.lampe(*pt(x, y, z), e, r, **o)
        for k, l in self.extra.items():
            for q in l:
                q = dict(q)
                if "p" in q:
                    q["p"] = pt(*q["p"])
                if "q" in q:
                    q["q"] = pt(*q["q"])
                if "dreh" in q:
                    q["dreh"] = round(q["dreh"] + math.degrees(dreh), 2)
                H.extra.setdefault(k, []).append(q)


def stadtname(H, vorlage, font, size, mat, T, tief=.0, align="c", breite=9.0, space=0.0):
    """Schriftzug mit dem Stadtnamen. Der Text entsteht erst in Godot aus src/stadt.json, {name} steht für den Namen."""
    M = np.asarray(T, float)
    merke(H, "namen", t=vorlage, font=font, size=size, mat=mat, tief=tief, align=align, breite=breite, space=space, m=[round(float(v), 4) for v in M[:3, :].T.reshape(-1)])


def merke(H, art, **kw):
    """Eintrag für Godot (Sitz, Rampe, Rolltreppe, Uhr …). p/q Punkte, dreh Grad."""
    for k in ("p", "q"):
        if k in kw:
            kw[k] = [round(float(v), 4) for v in kw[k]]
    H.extra.setdefault(art, []).append(kw)


def sitz(H, T, x, y, z, dreh=0.0):
    """Sitzplatz: Punkt auf der Sitzfläche; Blick nach -y (vor Drehung)."""
    T = np.asarray(T, float)
    p = (T @ np.array([x, y, z, 1.0]))[:3]
    merke(H, "sitze", p=p, dreh=round(math.degrees(math.atan2(T[1, 0], T[0, 0])) + dreh, 2))


def wand_T(H, T, x0, y0, z0, x1, y1, z1):
    """Kollisionskasten in der Lage T (Drehung in 90-Grad-Schritten)."""
    P = np.array([(np.asarray(T, float) @ np.array([x, y, z, 1.0]))[:3] for x in (x0, x1) for y in (y0, y1) for z in (z0, z1)])
    H.wand(*P.min(0), *P.max(0))


# ---- Zeichen -----------------------------------------------------------------------------------------------------------
def kreis(x, y, r, n=20):
    return [(x + r * math.cos(TAU * i / n), y + r * math.sin(TAU * i / n)) for i in range(n)]


def strich(x0, y0, x1, y1, w):
    d = np.array([x1 - x0, y1 - y0], float)
    n = np.array([-d[1], d[0]]) / np.linalg.norm(d) * w / 2
    return [(x0 + n[0], y0 + n[1]), (x0 - n[0], y0 - n[1]), (x1 - n[0], y1 - n[1]), (x1 + n[0], y1 + n[1])]


def picto(kind):
    kopf = lambda x, y, r=.09: kreis(x, y, r, 14)
    if kind == "zug":
        return [rrect(-.30, -.26, .30, .44, .10, 4) + [], rrect(-.22, -.40, -.12, -.30, .001, 1), rrect(.12, -.40, .22, -.30, .001, 1)]
    if kind == "koffer":
        return [rrect(-.36, -.34, .36, .22, .06, 4), rrect(-.16, .22, -.09, .36, .001, 1), rrect(.09, .22, .16, .36, .001, 1), rrect(-.16, .33, .16, .40, .001, 1)]
    if kind == "tasse":
        return [rrect(-.30, -.20, .16, .22, .08, 4), rrect(.18, -.06, .32, .14, .04, 3), rrect(-.38, -.36, .30, -.28, .02, 2)]
    if kind == "pfeil":
        return [[(0, .44), (.36, .06), (.22, -.06), (.08, .10), (.08, -.44), (-.08, -.44), (-.08, .10), (-.22, -.06), (-.36, .06)][::-1]]
    if kind == "mann":
        return [kopf(0, .38), rrect(-.15, -.10, .15, .26, .04, 3), rrect(-.13, -.48, -.02, -.10, .01, 1), rrect(.02, -.48, .13, -.10, .01, 1)]
    if kind == "frau":
        return [kopf(0, .38), [(-.08, .26), (.08, .26), (.24, -.16), (-.24, -.16)], rrect(-.10, -.48, -.02, -.16, .01, 1), rrect(.02, -.48, .10, -.16, .01, 1)]
    if kind == "rauch":
        return [rrect(-.42, -.20, .20, -.06, .01, 1), rrect(.23, -.20, .28, -.06, .001, 1), rrect(.31, -.20, .36, -.06, .001, 1), strich(.25, .02, .20, .16, .05), strich(.20, .16, .28, .30, .05), strich(.34, .02, .30, .18, .05), strich(.30, .18, .38, .34, .05)]
    if kind == "warten":
        return [kopf(-.12, .34), strich(-.14, .22, -.14, -.12, .15), strich(-.16, -.08, .18, -.08, .12), strich(.15, -.06, .15, -.44, .10), strich(-.34, .16, -.34, -.44, .05)]
    if kind == "fahrkarte":
        return [rrect(-.42, -.22, .16, .22, .04, 3), rrect(.21, -.22, .42, .22, .04, 3)]
    if kind == "schluessel":
        return [kreis(-.22, 0, .19), strich(-.05, 0, .42, 0, .09), strich(.38, 0, .38, -.17, .08), strich(.24, 0, .24, -.14, .08)]
    if kind == "treppe":
        return [[(-.42, -.40), (.42, -.40), (.42, .32), (.21, .32), (.21, .14), (0, .14), (0, -.04), (-.21, -.04), (-.21, -.22), (-.42, -.22)]]
    if kind == "lift":
        return [[(0, .46), (.2, .24), (-.2, .24)][::-1], [(0, -.46), (.2, -.24), (-.2, -.24)], rrect(-.34, -.18, .34, .18, .03, 3)]
    if kind == "taxi":
        return [rrect(-.44, -.24, .44, .04, .06, 3), [(-.30, .04), (.28, .04), (.16, .26), (-.20, .26)], kreis(-.24, -.26, .10), kreis(.24, -.26, .10)]
    if kind == "herz":
        return [[(0, -.42), (.40, .02), (.40, .24), (.26, .38), (.10, .36), (0, .22), (-.10, .36), (-.26, .38), (-.40, .24), (-.40, .02)]]
    if kind == "wasser":
        return [[(0, .44), (.16, .14), (.24, -.10), (.18, -.32), (0, -.42), (-.18, -.32), (-.24, -.10), (-.16, .14)][::-1]]
    return [kreis(0, 0, .42, 24)]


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
        b.add(Netz().rbox(((a + c) / 2, 0, (h + .10) / 2 - .01), (c - a, .016, h - .14), "glas_klar", .004, 1), T)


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


# ---- Bücher, Hefte und Flaschen mit Titelbild (Bildtafeln aus titelbilder.py) ----------------------------------------
def feld(i, spalten, zeilen, rand=.004):
    """UV-Rechteck (links, unten, rechts, oben) des Feldes i einer Bildtafel."""
    c, r = i % spalten, i // spalten
    return (c + rand) / spalten, 1 - (r + 1 - rand) / zeilen, (c + 1 - rand) / spalten, 1 - (r + rand) / zeilen


def blatt(q, P, n, uv, mat):
    """Rechteck P (unten links gegen den Uhrzeigersinn) mit Ausschnitt einer Bildtafel."""
    u0, v0, u1, v1 = uv
    q.raw(P, [n] * 4, [(u0, v0), (u1, v0), (u1, v1), (u0, v1)], [(0, 1, 2), (0, 2, 3)], mat)


def druck(i, art="heft", d=None):
    """Heft oder Buch, aufrecht, Titel nach -y, Unterkante z = 0."""
    if art == "heft":
        w, h, d, uv, mat = .214, .30, d or .007, feld(i % 24, 8, 3), "titel_hefte"
    else:
        w, h, d, uv, mat = .140, .196, d or .030, feld(i % 16, 8, 2), "titel_buecher"
    q = Netz()
    x, y = w / 2, d / 2
    blatt(q, [(-x, -y, 0), (x, -y, 0), (x, -y, h), (-x, -y, h)], (0, -1, 0), uv, mat)
    e = (uv[0], uv[1], uv[0] + (uv[2] - uv[0]) * .02, uv[1] + (uv[3] - uv[1]) * .02)      # Rücken in der Farbe des Umschlags
    blatt(q, [(x, y, 0), (-x, y, 0), (-x, y, h), (x, y, h)], (0, 1, 0), e, mat)
    blatt(q, [(-x, y, 0), (-x, -y, 0), (-x, -y, h), (-x, y, h)], (-1, 0, 0), e, mat)
    c = .002 if art != "heft" else 0
    q.flat([(x - c, -y, 0), (x - c, y, 0), (x - c, y, h), (x - c, -y, h)], "papier", n=(1, 0, 0))
    q.flat([(-x, -y, h - c), (x, -y, h - c), (x, y, h - c), (-x, y, h - c)], "papier", n=(0, 0, 1))
    return q


def flasche(k):
    """Acht Sorten: Bordeaux, Burgunder, Schaumwein, Cognac, Gin, Pastis, Obstbrand, Aperitif."""
    q = Netz()
    glas = ("flasche_gruen", "flasche_gruen", "flasche_gruen", "flasche_bernstein", "flasche_blau", "flasche_bernstein", "flasche_braun", "flasche_rot")[k]
    kapsel = ("karton_rot", "schriftgold", "schriftgold", "messing", "zug_chrom", "karton_rot", "messing", "karton_schwarz")[k]
    R = (.038, .042, .044, .046, .040, .040, .036, .041)[k]
    P = {0: [(R, .19), (.030, .215), (.0145, .232), (.0135, .30)], 1: [(R, .15), (.032, .195), (.016, .245), (.0135, .30)], 2: [(R, .15), (.034, .20), (.018, .25), (.0145, .31)],
         3: [(R, .13), (.040, .155), (.017, .175), (.016, .235)]}.get(k, [(R, .20), (.036, .222), (.016, .238), (.0145, .285)])
    q.revolve([(.0005, .004), (R - .006, .001), (R, .008), *P], glas, 24, "z")
    zt, r = P[-1][1], P[-1][0]
    q.revolve([(r + .0012, zt - .055), (r + .0016, zt), (r - .002, zt + .003), (.0005, zt + .003)], kapsel, 20, "z")
    u0, v0, u1, v1 = feld(k, 4, 2, .01)
    z0, z1, m, a = .045, min(.045 + .075, P[0][1] - .012), 14, 1.0                              # Etikett um die Vorderseite
    V, N, U, F = [], [], [], []
    for i in range(m + 1):
        t = -a + 2 * a * i / m
        for z, v in ((z0, v0), (z1, v1)):
            V.append(((R + .0008) * math.sin(t), -(R + .0008) * math.cos(t), z)), N.append((math.sin(t), -math.cos(t), 0)), U.append((u0 + (u1 - u0) * i / m, v))
        if i < m:
            j = 2 * i
            F += [(j, j + 2, j + 3), (j, j + 3, j + 1)]
    q.raw(V, N, U, F, "titel_etiketten")
    return q


def flaschenreihe(H, T, L, seed, eng=.098):
    """Flaschen nebeneinander auf einem Boden, in kleinen Gruppen je Sorte. T: Mitte, Blick nach -y."""
    r = random.Random(seed)
    x = -L / 2 + .06
    while x < L / 2 - .05:
        k = r.randrange(8)
        for _ in range(r.randint(2, 5)):
            if x > L / 2 - .05:
                break
            H.viel(f"flasche_{k}", lambda k=k: flasche(k), T @ at(x, r.uniform(-.008, .008), 0, r.uniform(-.12, .12)))
            x += eng
        x += r.choice((0, .03, .09))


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
            q.rbox((0, sd * (.03 + dd / 2), zz), (w - .08, dd, .028), "bahn_creme", .005)
            q.rbox((0, sd * (.03 + dd - .015), zz - .022), (w - .10, .02, .012), "leucht_linie", .002, 1)
            q.rbox((0, sd * (.03 + dd + .004), zz + .004), (w - .10, .006, .034), "schild_weiss", .002, 1)
            xx = -w / 2 + .10
            while xx < w / 2 - .12:
                Q = T @ at(xx, sd * .24, zz + .014, 0 if sd < 0 else math.pi)
                if wares == "duft":
                    kd, m = r.randrange(3), r.choice(["duft_rosa", "duft_gold", "duft_blau", "duft_gruen", "duft_klar"])
                    cap = ("messing", "flug_metall", "flug_dunkel")[kd]
                    km = {"duft_rosa": "karton_rosa", "duft_gold": "karton_schwarz", "duft_blau": "bahn_petrol", "duft_gruen": "flug_gruen", "duft_klar": "papier"}[m]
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
                    m, bw = r.choice(["karton_rot", "karton_schwarz", "karton_lila", "schriftgold", "bahn_petrol", "karton_rosa"]), r.uniform(.16, .28)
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
                else:                                                  # Bücher: vorn aufgestellt, dahinter gestapelt
                    i_ = r.randrange(16)
                    M = at(xx + .07, sd * .27, zz + .016, 0 if sd < 0 else math.pi)
                    q.add(druck(i_, "buch"), M @ at(0, -.055, 0, 0, -.16))
                    for s_ in range(r.randint(3, 6)):
                        q.add(druck(i_, "buch"), M @ at(0, .16, s_ * .0305 + .016, r.uniform(-.05, .05), -HALF) @ at(0, 0, -.098))
                    xx += .185
    if wares in ("heft", "schoko") and zone == "presse":                  # Heftständer an beiden Stirnseiten
        for e in (-1, 1):
            S = at(e * (w / 2 + .002), 0, 0, e * HALF)
            for k in range(3):
                zz = .30 + k * .40
                q.add(Netz().rbox((0, -.035, zz), (.76, .07, .02), "eiche", .004, 1).rbox((0, -.066, zz + .03), (.76, .008, .07), "glas_klar", .002, 1), S)
                for a in range(3):
                    q.add(druck(r.randrange(24)), S @ at(-.25 + a * .25, -.045, zz + .012, 0, -.09))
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
    q.rbox((0, .39, .95), (1.0, .04, 1.9), "bahn_petrol", .02)
    for e in (-1, 1):
        q.rbox((e * .48, 0, .95), (.05, .80, 1.9), "bahn_petrol", .015)
    q.rbox((0, 0, 1.87), (1.0, .80, .07), "bahn_petrol", .015)
    q.rbox((0, 0, .30), (.96, .78, .56), "bahn_petrol", .015)
    q.rbox((.33, -.36, 1.22), (.28, .08, 1.25), "flug_dunkel", .012)
    q.rbox((-.16, -.395, .36), (.52, .02, .22), "flug_dunkel", .012)
    q.rbox((-.16, -.47, .235), (.56, .16, .02), "flug_metall", .005, 1)  # Ausgabeschale
    q.rbox((-.16, -.548, .262), (.56, .014, .06), "flug_metall", .005, 1)
    for e in (-1, 1):
        q.rbox((-.16 + e * .274, -.47, .262), (.014, .16, .06), "flug_metall", .005, 1)
    wand_T(H, T, -.44, -.555, .20, .12, -.38, .245), wand_T(H, T, -.44, -.56, .20, .12, -.54, .30)
    q.rbox((-.16, -.39, 1.22), (.66, .012, 1.24), "glas_klar", .004, 1)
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
    H.teil(f"automat_{i}", Netz().rbox((0, 0, 0), (.16, .012, .05), "schalter_rot", .006), T @ at(.33, -.41, 1.08), art="knopf", weg=[0, .008, 0], text="Getränk ziehen", aktion="getraenk", griff=[.95, .10, 1.5], ausgabe=[round(float(v), 3) for v in (T @ np.array([-.16, -.465, .27, 1]))[:3]])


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
    b.rbox((x0 + w / 2, y0 + d / 2, z + hh + .06), (w + .12, d + .12, .12), "bahn_creme", .006)
    b.rbox((x0 + w / 2, y0 + d / 2, z + hh - .002), (w - .1, d - .1, .004), "kabine_decke", .001, 1)
    b.flat([(x0, y0, z + .006), (x1, y0, z + .006), (x1, y1, z + .006), (x0, y1, z + .006)], "fliesen_bad", n=(0, 0, 1))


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


def geldautomat(b, x, y, rz, mat="bahn_petrol"):
    q = Netz().rbox((0, .05, .98), (.86, .62, 1.96), mat, .03, 3)
    q.rbox((0, -.27, 1.62), (.78, .03, .42), "flug_dunkel", .01)
    text(q, "BANQUE", "BebasNeue", .17, "schild_weiss", at(0, -.288, 1.56), .004)
    q.rbox((0, -.24, 1.22), (.66, .10, .40), "stahl_gebuerstet", .012)
    q.rbox((-.08, -.294, 1.25), (.32, .01, .25), "schirm_sitz", .004)
    q.rbox((.22, -.30, 1.20), (.12, .02, .03), "leucht_gruen_klein", .004)
    q.rbox((0, -.31, .97), (.62, .24, .04), "stahl_gebuerstet", .01)
    for i in range(4):
        for k in range(3):
            q.rbox((-.10 + k * .045, -.36 + i * .036, .995), (.036, .028, .012), "flug_metall", .003, 1)
    q.rbox((.18, -.30, .86), (.24, .02, .05), "flug_dunkel", .004)
    q.rbox((0, -.262, .42), (.70, .012, .62), "flug_dunkel", .01)
    b.add(q, at(x, y, 0, rz))


def putzwagen(b, x, y, rz):
    q = Netz()
    q.rbox((0, 0, .22), (1.10, .50, .05), "flug_dunkel", .02)
    for e in (-.42, .42):
        for f in (-.18, .18):
            q.revolve([(.0005, -.018), (.07, -.016), (.07, .016), (.0005, .018)], "reifen", 16, "y", (e, f, .07))
            q.rbox((e, f, .16), (.05, .05, .08), "flug_metall", .006)
    q.rbox((-.28, 0, .62), (.46, .46, .72), "flug_grau", .04, 3)
    q.rbox((-.28, 0, 1.0), (.48, .48, .05), "schild_blau", .02)
    for z in (.45, .72):
        q.rbox((.22, 0, z), (.44, .44, .03), "flug_grau", .01)
    for i, m in enumerate(("koffer_gelb", "schild_blau", "tonne_gruen", "schild_rot")):
        q.revolve([(.0005, .735), (.04, .735), (.04, .90), (.014, .93), (.014, .97), (.0005, .975)], m, 16, "z", (.08 + i * .10, .08 * (-1) ** i, 0))
    q.rbox((.22, .02, .54), (.36, .30, .12), "papier", .03)
    q.revolve([(.0005, .25), (.13, .25), (.16, .52), (.15, .52), (.12, .28)], "warngelb", 24, "z", (.60, 0, 0))
    q.tube([(.58, 0, .30), (.66, .10, 1.45)], .013, "holz_wand", 8)
    q.tube([(-.52, -.2, .95), (-.60, -.2, 1.05), (-.60, .2, 1.05), (-.52, .2, .95)], .014, "flug_metall", 8)
    b.add(q, at(x, y, 0, rz))


def feuerkasten(b, x, y, z, rz):
    q = Netz().rbox((0, .06, 0), (.72, .16, .80), "schild_rot", .015)
    q.rbox((0, -.024, 0), (.62, .012, .70), "flug_dunkel", .006)
    q.rbox((0, -.032, .22), (.40, .006, .12), "schild_rot", .003)
    q.revolve([(.05, 0), (.20, .004), (.20, .010), (.05, .012)], "feuerrot", 28, "y", (0, -.034, -.10))
    q.rbox((.27, -.036, 0), (.02, .02, .14), "flug_metall", .004)
    b.add(q, at(x, y, z, rz))


def rot_y(a):
    T = np.eye(4)
    T[0, 0] = T[2, 2] = math.cos(a)
    T[0, 2], T[2, 0] = math.sin(a), -math.sin(a)
    return T

# ---- Bahnhof: Sitzen, Warten, Rauchen ---------------------------------------------------------------------------------
def holzbank(H, T, L=2.0, doppelt=False, sitze=3):
    """Klassische Bahnhofsbank: Eichenleisten auf Gusseisen, auf Wunsch beidseitig."""
    def netz():
        q = Netz()
        for sd in ((-1, 1) if doppelt else (-1,)):
            y = (lambda v: sd * (v + .02)) if doppelt else (lambda v: -v)
            prof = [(.44, .425), (.35, .435), (.26, .432), (.17, .425), (.09, .425)]
            for a, z in prof:
                q.rbox((0, y(a), z), (L, .075, .032), "bank_holz", .012, 2)
            for a, z in ((.055, .55), (.035, .645), (.015, .74), (-.005, .835)):
                q.add(Netz().rbox((0, 0, 0), (L, .028, .080), "bank_holz", .011, 2), at(0, y(a), z, 0, .20 * sd))
            for e in (-L / 2 + .16, 0, L / 2 - .16) if L > 1.7 else (-L / 2 + .16, L / 2 - .16):
                q.tube([(e, y(.46), .02), (e, y(.40), .12), (e, y(.43), .28), (e, y(.45), .405)], [.022, .018, .018, .022], "gusseisen", 8)
                q.tube([(e, y(.45), .400), (e, y(.25), .395), (e, y(.09), .395), (e, y(.045), .50), (e, y(-.02), .88)], .018, "gusseisen", 8)
                q.tube([(e, y(.09), .395), (e, y(.13), .20), (e, y(.02), .02)], [.018, .018, .024], "gusseisen", 8)
                q.rbox((e, y(.46), .012), (.07, .10, .024), "gusseisen", .008)
                q.rbox((e, y(.02), .012), (.07, .10, .024), "gusseisen", .008)
                if abs(e) > .1:
                    q.tube([(e, y(.45), .41), (e, y(.47), .56), (e, y(.42), .635), (e, y(.20), .65), (e, y(.045), .62)], .016, "gusseisen", 8)
        return q
    H.viel(f"holzbank{'2' if doppelt else ''}_{round(L * 10)}", netz, T)
    d = .50
    wand_T(H, T, -L / 2, -d, 0, L / 2, d if doppelt else .04, .46)
    wand_T(H, T, -L / 2, -.10 if doppelt else -.07, .46, L / 2, .10 if doppelt else .05, .88)
    for i in range(sitze):
        x = -L / 2 + L * (i + .5) / sitze
        sitz(H, T, x, -.27, .45)
        if doppelt:
            sitz(H, T, x, .27, .45, 180)


def gitterbank(H, T, n=4):
    """Bahnsteigbank: Lochblech-Schalen auf einem Stahlträger."""
    w = .56
    L = n * w
    def netz():
        q = Netz()
        q.rbox((0, .02, .33), (L, .08, .08), "bahn_stahl", .012)
        for e in (-L / 2 + .3, L / 2 - .3):
            q.rbox((e, .02, .17), (.09, .07, .30), "bahn_stahl", .01)
            q.rbox((e, .0, .012), (.14, .44, .024), "bahn_stahl", .008)
            bolts(q, [(e + a, b, .024) for a in (-.045, .045) for b in (-.18, .18)], (0, 0, 1), .009, "flug_metall")
        prof = [(-.27, .405), (-.255, .430), (-.20, .436), (-.05, .422), (.08, .412), (.145, .432), (.18, .50), (.215, .66), (.245, .82), (.262, .845)]
        for i in range(n):
            c = -L / 2 + (i + .5) * w
            for off, fl in ((0, True), (-.012, False)):
                g = np.array([[(c + dx, y + (0 if off == 0 else .004), z + off) for y, z in prof] for dx in np.linspace(-.25, .25, 5)])
                t = Netz().grid(g, "x")
                up = np.concatenate(t.N)[3][2] > 0
                q.grid(g, "lochblech", flip=(not up) if off == 0 else up)
            for dx in (-.25, .25):
                q.tube([(c + dx, y, z - .005) for y, z in prof], .011, "bahn_stahl", 6)
        for i in (0, n // 2, n):
            c = -L / 2 + i * w
            q.tube([(c, .10, .36), (c, -.20, .44), (c, -.22, .60), (c, -.16, .635), (c, .10, .635), (c, .17, .56)], .012, "bahn_stahl", 8)
        return q
    H.viel(f"gitterbank{n}", netz, T)
    wand_T(H, T, -L / 2, -.27, 0, L / 2, .20, .44)
    wand_T(H, T, -L / 2, .16, .44, L / 2, .28, .85)
    for i in range(n):
        sitz(H, T, -L / 2 + (i + .5) * w, -.06, .44)


def aschenbecher(H, i, T):
    """Standascher aus Edelstahl mit Sandschale; E drückt die Zigarette aus."""
    def netz():
        q = Netz()
        q.revolve([(.0005, 0), (.17, 0), None, (.17, 0), (.17, .012), None, (.17, .012), (.10, .02), None, (.10, .02), (.10, .86), None, (.10, .86), (.155, .90), (.16, .93), None, (.16, .93), (.148, .93), (.140, .905), (.0005, .905)], "stahl_gebuerstet", 28, "z")
        q.revolve([(.139, .912), (.06, .916), (.0005, .914)][::-1], "sand_fein", 24, "z")
        for a, r, t in ((.3, .06, .2), (1.6, .09, 1.1), (3.1, .04, -.4), (4.4, .08, .8), (5.4, .10, .1)):
            p = np.array([r * math.cos(a), r * math.sin(a), .925])
            zylinder(q, p, p + np.array([.012 * math.cos(t), .012 * math.sin(t), .022]), .0038, "papier", 6)
        q.rbox((0, -.101, .72), (.09, .004, .09), "schild_dunkel", .002, 1)
        icon(q, "rauch", 0, .72, .075, "schild_weiss", at(0, -.1035, 0))
        return q
    H.viel("ascher", netz, T)
    wand_T(H, T, -.12, -.12, 0, .12, .12, .93)
    merke(H, "ascher", p=(np.asarray(T) @ np.array([0, 0, .93, 1]))[:3])


def raucherbereich(H, i, x, y, w=6.0, d=3.0, z=0):
    """Gelb umrandetes Feld mit Glasblende, Bank, Ascher und Schild. Offen nach -y."""
    b = H.z("raucher")
    t = .10
    for x0, y0, x1, y1 in ((x - w / 2, y - d / 2, x + w / 2, y - d / 2 + t), (x - w / 2, y + d / 2 - t, x + w / 2, y + d / 2), (x - w / 2, y - d / 2 + t, x - w / 2 + t, y + d / 2 - t), (x + w / 2 - t, y - d / 2 + t, x + w / 2, y + d / 2 - t)):
        b.flat([(x0, y0, z + .004), (x1, y0, z + .004), (x1, y1, z + .004), (x0, y1, z + .004)], "bahn_gelb", n=(0, 0, 1))
    
    for l in picto("rauch"):                                             # großes Bodenzeichen
        b.flat([(x + a * 1.2, y - .45 + e * 1.2, z + .005) for a, e in l], "bahn_gelb", n=(0, 0, 1))
    g = H.z("raucher_glas")                                              # Glasblende hinten
    yb = y + d / 2 - .22
    n = round(w / 1.5)
    for k in range(n + 1):
        px = x - w / 2 + .2 + (w - .4) * k / n
        b.rbox((px, yb, z + 1.05), (.06, .06, 2.1), "bahn_stahl", .006, 1)
        b.rbox((px, yb, z + .008), (.16, .16, .016), "bahn_stahl", .004, 1)
    b.rbox((x, yb, z + 2.12), (w - .34, .08, .05), "bahn_stahl", .008, 1)
    for k in range(n):
        a, c = x - w / 2 + .23 + (w - .4) * k / n, x - w / 2 + .17 + (w - .4) * (k + 1) / n
        g.rbox(((a + c) / 2, yb, z + 1.10), (c - a - .03, .012, 1.84), "glas_klar", .003, 1)
        b.rbox(((a + c) / 2, yb - .008, z + 1.42), (c - a - .03, .004, .10), "bahn_gelb", .001, 1)
    H.wand(x - w / 2 + .17, yb - .04, z, x + w / 2 - .17, yb + .04, z + 2.15)
    gitterbank(H, at(x - w / 4 + .1, y + .72, z), 4)
    aschenbecher(H, i * 2, at(x + .55, y + .75, z))
    aschenbecher(H, i * 2 + 1, at(x - w / 2 + .45, y - d / 2 + .5, z))
    b.tube([(x + 1.1, y + .8, z + .0), (x + 1.1, y + .8, z + .92), (x + 1.2, y + .8, z + 1.0), (x + 2.4, y + .8, z + 1.0), (x + 2.5, y + .8, z + .92), (x + 2.5, y + .8, z)], .026, "flug_metall", 10)
    b.rbox((x + 1.8, y + .77, z + 1.02), (1.15, .16, .03), "bank_holz", .012)
    H.wand(x + 1.05, y + .74, z, x + 2.55, y + .86, z + 1.03)
    b.tube([(x + w / 2 - .25, y - d / 2 + .2, z), (x + w / 2 - .25, y - d / 2 + .2, z + 2.75)], .032, "bahn_stahl", 12)
    T = at(x + w / 2 - .25, y - d / 2 + .2, z + 2.55)
    b.add(Netz().rbox((0, 0, 0), (.62, .05, .62), "schild_dunkel", .02), T)
    for r in (0, math.pi):
        icon(b, "rauch", 0, .04, .46, "schild_weiss", T @ at(0, 0, 0, r) @ at(0, -.027, 0))
        text(b, "RAUCHERBEREICH", "BebasNeue", .085, "schild_gelb", T @ at(0, 0, 0, r) @ at(0, -.027, -.26), 0)


def windschutz(H, x, y, z=0, w=5.2, d=1.9):
    """Wartehäuschen aus Stahl und Glas, von beiden Seiten nutzbar: Mittelwand, zwei Bänke, Holzdecke mit Licht."""
    b, g = H.z("windschutz"), H.z("windschutz_glas")
    h = 2.45
    for e in (-1, 1):
        for f in (-1, 1):
            b.rbox((x + e * (w / 2 - .05), y + f * (d / 2 - .05), z + h / 2), (.08, .08, h), "bahn_gruen", .008, 1)
            b.rbox((x + e * (w / 2 - .05), y + f * (d / 2 - .05), z + .01), (.2, .2, .02), "bahn_gruen", .004, 1)
        g.rbox((x + e * (w / 2 - .05), y, z + 1.22), (.012, d - .22, 2.1), "glas_klar", .003, 1)
        b.rbox((x + e * (w / 2 - .05), y, z + .15), (.05, d - .18, .06), "bahn_gruen", .006, 1)
        b.rbox((x + e * (w / 2 - .05), y, z + 1.45), (.02, d - .2, .08), "schild_weiss", .002, 1)
        H.wand(x + e * (w / 2 - .05) - .05, y - d / 2, z, x + e * (w / 2 - .05) + .05, y + d / 2, z + h)
    g.rbox((x, y, z + 1.22), (w - .2, .012, 2.1), "glas_klar", .003, 1)
    for k in range(4):
        b.rbox((x - w / 2 + .05 + (w - .1) * k / 3, y, z + h / 2), (.05, .06, h), "bahn_gruen", .006, 1)
    for zz in (.15, h - .1):
        b.rbox((x, y, z + zz), (w - .1, .05, .06), "bahn_gruen", .006, 1)
    H.wand(x - w / 2, y - .04, z, x + w / 2, y + .04, z + h)
    b.rbox((x, y, z + h + .07), (w + .5, d + .7, .10), "bahn_gruen", .02, 2)
    b.rbox((x, y, z + h + .012), (w + .42, d + .62, .02), "lamelle_holz", .004, 1)
    for f in (-1, 1):
        b.rbox((x, y + f * .55, z + h - .002), (w - .6, .08, .02), "leucht_linie", .004, 1)
        holzbank(H, at(x - .5, y + f * (.06 if f > 0 else -.06), z, 0 if f < 0 else math.pi), 2.8, False, 4)
    plaque(b, "warten", x + 1.75, y - .035, z + 1.75, 0, .34)
    plaque(b, "warten", x + 1.75, y + .035, z + 1.75, math.pi, .34)


def zifferblatt(r=.36, stil="bahn"):
    """Zifferblatt ohne Zeiger, Betrachter bei -y."""
    q = Netz().revolve([(.0005, 0), (r, 0)], "uhr_blatt", 48, "y")
    if np.concatenate(q.N)[0][1] > 0:
        q = Netz().revolve([(r, 0), (.0005, 0)], "uhr_blatt", 48, "y")
    roem = ("XII", "I", "II", "III", "IIII", "V", "VI", "VII", "VIII", "IX", "X", "XI")
    for i in range(60 if stil == "bahn" else 12):
        a = TAU * i / (60 if stil == "bahn" else 12)
        gross = stil != "bahn" or i % 5 == 0
        l, w = (r * .24, r * .075) if stil == "bahn" and gross else (r * .07, r * .028)
        if stil == "bahn":
            q.add(Netz().flat([(-w / 2, 0, r * .95 - l), (w / 2, 0, r * .95 - l), (w / 2, 0, r * .95), (-w / 2, 0, r * .95)], "schild_dunkel", n=(0, -1, 0)), at(0, -.003, 0) @ rot_y(a))
        else:
            text(q, roem[i], "Playfair", r * .24, "schild_dunkel", at(0, -.004, 0) @ rot_y(a) @ at(0, 0, r * .70), 0)
            q.add(Netz().flat([(-r * .012, 0, r * .91), (r * .012, 0, r * .91), (r * .012, 0, r * .97), (-r * .012, 0, r * .97)], "schild_dunkel", n=(0, -1, 0)), at(0, -.003, 0) @ rot_y(a))
    return q


def zeiger(H, name, T, r=.36, sek=True):
    """Stunden-, Minuten- und Sekundenzeiger als eigene Teile; Godot stellt sie nach der Uhrzeit."""
    for k, L, w, dy, m in (("h", .58, .10, -.010, "schild_dunkel"), ("m", .88, .072, -.016, "schild_dunkel"), ("s", .66, .024, -.022, "schild_rot")):
        if k == "s" and not sek:
            continue
        q = Netz().rbox((0, 0, r * (L / 2 - .08)), (r * w, .004, r * (L + .16)), m, .001, 1)
        if k == "s":
            q.revolve([(.0005, -.004), (r * .10, -.004), (r * .10, .002), (.0005, .002)], m, 20, "y", (0, 0, r * L * .92))
        q.revolve([(.0005, -.005), (r * .07, -.005), (r * .07, .003)], m, 16, "y")
        H.B.put(f"uhr_{name}_{k}", q, np.asarray(T, float) @ at(0, dy, 0), local=True)


def bahnhofsuhr(H, name, x, y, z, rz=0, r=.40, hang=.0, doppelt=True):
    """Doppelseitige Hängeuhr."""
    b = H.z("uhren")
    T0 = at(x, y, z, rz)
    q = Netz().revolve([(.0005, -.085), (r + .02, -.085), None, (r + .02, -.085), (r + .05, -.06), (r + .05, .06), (r + .02, .085), None, (r + .02, .085), (.0005, .085)], "bahn_gruen", 48, "y")
    b.add(q, T0)
    for i, s in enumerate((0, math.pi) if doppelt else (0,)):
        T = T0 @ at(0, 0, 0, s) @ at(0, -.088, 0)
        b.add(zifferblatt(r), T)
        zeiger(H, f"{name}{i}", T, r)
    if hang:
        b.tube([(x, y, z + r + .04), (x, y, z + r + hang)], .022, "bahn_gruen", 10)


# ---- Automaten und Einrichtungen ----------------------------------------------------------------------------------------
def fahrkartenautomat(H, i, x, y, rz, z=0):
    """Fahrkartenautomat: Schirm, Kartenleser, Münzeinwurf, Ausgabefach."""
    b = H.z("automaten")
    T = at(x, y, z, rz)
    q = Netz()
    q.rbox((0, .02, .04), (.86, .50, .08), "flug_dunkel", .01)
    q.rbox((0, .02, .95), (.90, .48, 1.80), "bahn_petrol", .035, 3)
    q.rbox((0, -.222, 1.02), (.80, .02, 1.52), "flug_grau", .02)
    q.rbox((0, -.10, 1.94), (.90, .26, .20), "bahn_gelb", .02)
    text(q, "BILLETS   FAHRKARTEN", "BebasNeue", .105, "schild_dunkel", at(0, -.232, 1.905), 0)
    q.rbox((-.10, -.236, 1.40), (.56, .02, .44), "flug_dunkel", .012)
    q.rbox((.30, -.240, 1.36), (.13, .03, .28), "flug_dunkel", .010)
    for a in range(3):
        for c in range(4):
            q.rbox((.262 + a * .038, -.258, 1.45 - c * .042), (.028, .010, .030), "flug_metall", .003, 1)
    q.rbox((.30, -.262, 1.255), (.09, .02, .014), "leucht_gruen_klein", .002, 1)
    q.rbox((.30, -.250, 1.10), (.10, .02, .12), "flug_metall", .006)
    q.rbox((.30, -.262, 1.12), (.035, .004, .004), "flug_dunkel", .001, 1)
    q.rbox((-.10, -.236, .78), (.50, .014, .22), "flug_dunkel", .012)
    q.rbox((-.10, -.252, .87), (.50, .03, .016), "flug_metall", .004)
    q.rbox((0, -.235, .36), (.74, .008, .40), "flug_grau", .006)
    b.add(q, T)
    p = (T @ np.array([-.10, -.249, 1.40, 1]))[:3]
    H.schirm(f"automat_{i}", *p, .50, .375, rz, 0, False)
    wand_T(H, T, -.45, -.24, 0, .45, .26, 2.0)
    H.teil(f"karten_{i}", Netz().rbox((0, 0, 0), (.13, .012, .055), "papier", .002, 1), T @ at(-.10, -.236, .76), art="knopf", weg=[0, -.05, -.02], text="Fahrkarte ziehen", aktion="fahrkarte", griff=[.8, .25, 1.0], griff_z=.5)


def schliessfach(H, i, x, y, rz, n=4, z=0):
    """Schließfachschrank: n Spalten, je drei Fächer mit Türen zum Öffnen, einige mit Koffern."""
    b = H.z("faecher")
    T = at(x, y, z, rz)
    w, hs, d = .52, (.50, .62, .82), .80
    W = n * w + .06
    q = Netz()
    q.rbox((0, 0, .05), (W, d - .06, .10), "flug_dunkel", .008, 1)
    q.rbox((0, 0, 2.09), (W, d, .06), "bahn_petrol", .01, 1)
    q.rbox((0, d / 2 - .015, 1.08), (W, .03, 1.98), "flug_grau", .004, 1)
    for k in range(n + 1):
        q.rbox((-W / 2 + .03 + k * w, 0, 1.08), (.03, d, 1.98), "flug_grau", .004, 1)
    r = random.Random(i)
    for k in range(n):
        zz = .10
        cx = -W / 2 + .03 + (k + .5) * w
        for j, h in enumerate(hs):
            q.rbox((cx, 0, zz + .01), (w - .03, d, .02), "flug_grau", .003, 1)
            dr = Netz()
            pw, ph = w - .036, h - .026
            dr.rbox((pw / 2, 0, 0), (pw, .022, ph), "fach_blau", .006, 1)
            dr.rbox((pw / 2, .013, 0), (pw - .05, .01, ph - .06), "flug_grau", .004, 1)
            dr.rbox((pw - .055, -.022, 0), (.032, .025, .10), "flug_metall", .006)
            dr.rbox((pw - .055, -.036, .012), (.010, .012, .03), "schriftgold", .002, 1)
            text(dr, str(i * 100 + k * 3 + j + 1), "BebasNeue", .075, "schild_weiss", at(.10, -.0125, ph / 2 - .11), 0)
            for s in range(4):
                dr.rbox((pw * .5, -.012, -ph / 2 + .05 + s * .018), (pw * .4, .003, .006), "flug_dunkel", .001, 1)
            H.teil(f"fach_{i}_{k}_{j}", dr, T @ at(cx - pw / 2, -d / 2 + .012, zz + .013 + ph / 2 + .006), art="dreh", grad=-112, text=f"Schließfach {i * 100 + k * 3 + j + 1}")
            if r.random() < .45:
                m = r.choice(("koffer_blau", "koffer_rot", "koffer_gelb"))
                if h > .7:
                    H.viel(f"koffer_{m}", lambda m=m: suitcase(mat=m), T @ at(cx, .05, zz + .025, r.uniform(-.1, .1)) @ np.diag([.88, .88, .88, 1]))
                else:
                    f = r.choice(("stoff_gruen", "stoff_rot", "stoff_blau"))
                    H.viel(f"tasche_{f}", lambda f=f: duffel(f), T @ at(cx, .02, zz + .025, HALF + r.uniform(-.1, .1)) @ np.diag([.9, .9, .9, 1]))
            zz += h
    b.add(q, T)
    wand_T(H, T, -W / 2, -d / 2 + .03, 0, W / 2, d / 2, 2.12)
    return W


def fotokabine(H, x, y, rz, z=0):
    """Fotokabine mit Hocker, Vorhang und Blitz; E macht vier Bilder."""
    b = H.z("automaten")
    T = at(x, y, z, rz)
    q = Netz()
    q.rbox((0, 0, .04), (1.9, .80, .08), "flug_dunkel", .01)
    q.rbox((0, 0, 1.98), (1.9, .80, .10), "bahn_petrol", .02)
    q.rbox((0, .385, 1.0), (1.9, .03, 1.94), "bahn_petrol", .01)
    q.rbox((-.93, 0, 1.0), (.03, .80, 1.94), "bahn_petrol", .01)
    q.rbox((.62, 0, 1.0), (.66, .80, 1.94), "bahn_petrol", .02)
    q.rbox((.285, 0, 1.0), (.012, .72, 1.86), "flug_dunkel", .003, 1)
    q.rbox((.276, 0, 1.28), (.014, .40, .30), "schirm", .006)
    for a in (-.29, .29):
        q.rbox((.274, a, 1.30), (.012, .10, .62), "leucht_linie", .006)
    q.rbox((-.910, 0, 1.0), (.008, .74, 1.86), "stoff_leinen", .002, 1)
    q.rbox((.62, -.405, 1.40), (.54, .012, .66), "schild_weiss", .006)
    for k in range(4):
        q.rbox((.47 + (k % 2) * .30, -.413, 1.55 - (k // 2) * .30), (.22, .006, .26), ("karton_lila", "bahn_gelb", "dose_blau", "karton_rosa")[k], .003, 1)
        for l in ([(.0, .02)],):
            q.revolve([(.0005, -.418), (.055, -.418)], "gebaeck_c", 20, "y", (.47 + (k % 2) * .30, 0, 1.585 - (k // 2) * .30))
            q.add(Netz().flat(rrect3(-.08, -.10, .08, -.02, .035), "schild_dunkel", n=(0, -1, 0)), at(.47 + (k % 2) * .30, -.4185, 1.55 - (k // 2) * .30))
    text(q, "PHOTO", "Limelight", .20, "leuchtweiss", at(-.30, -.402, 1.90 - .06), .01)
    q.rbox((-.30, -.385, 1.90), (1.24, .03, .24), "bahn_petrol", .01)
    q.rbox((.62, -.405, .72), (.20, .02, .30), "flug_dunkel", .008)
    q.revolve([(.0005, .08), (.16, .08), (.16, .10), (.03, .12), None, (.03, .12), (.03, .44), None, (.03, .44), (.17, .45), (.18, .47), (.17, .50), (.0005, .505)], "flug_dunkel", 28, "z", (-.42, 0, 0))
    b.add(q, T)
    v = Netz()
    g = np.array([[(-.55 + 1.10 * u, .02 * math.sin(u * TAU * 9), z_) for z_ in (.0, 1.05)] for u in np.linspace(0, 1, 73)])
    v.grid(g, "vorhang_rot"), v.grid(g + np.array([0, .004, 0]), "vorhang_rot", flip=True)
    v.tube([(-.56, 0, 1.06), (.56, 0, 1.06)], .010, "flug_metall", 6)
    H.teil("fotovorhang", v, T @ at(-.31, -.36, .72), art="schieb", weg=[-.0, 0, 0], falten=[.22, 1, 1], text="Vorhang")
    wand_T(H, T, .28, -.4, 0, .95, .4, 2.0)
    wand_T(H, T, -.95, .36, 0, .95, .4, 2.0)
    wand_T(H, T, -.95, -.4, 0, -.91, .4, 2.0)
    sitz(H, T, -.42, 0, .50, 90)
    H.teil("fotoknopf", Netz().revolve([(.0005, -.03), (.03, -.026), (.034, -.008), (.03, 0)], "taste_gruen", 20, "x"), T @ at(.270, 0, 1.02), art="knopf", weg=[.012, 0, 0], text="Vier Fotos machen", aktion="foto", griff=[.12, .3, .2])


def rrect3(x0, z0, x1, z1, r):
    return [(a, 0, b) for a, b in rrect(x0, z0, x1, z1, r, 3)]


def klavier(H, x, y, rz, z=0):
    """Klavier zum Spielen wie in vielen Bahnhöfen: Tasten lassen sich einzeln drücken."""
    b = H.z("klavier")
    T = at(x, y, z, rz)
    m = "klavierlack"
    q = Netz()
    q.rbox((0, .16, .62), (1.46, .30, 1.24), m, .012)
    q.rbox((0, .15, 1.255), (1.52, .36, .035), m, .012)
    q.rbox((0, -.13, .60), (1.46, .34, .10), m, .014)
    for e in (-1, 1):
        q.rbox((e * .715, -.13, .70), (.05, .36, .20), m, .02)
        q.revolve([(.0005, .04), (.045, .04), (.03, .10), (.028, .40), (.045, .50), (.045, .55)], m, 16, "z", (e * .66, -.25, 0))
        q.rbox((e * .66, -.05, .03), (.09, .52, .05), m, .015)
        q.revolve([(.0005, -.012), (.028, -.01), (.028, .01), (.0005, .012)], "schriftgold", 14, "x", (e * .66, -.25, .022))
    q.rbox((0, -.005, .80), (1.38, .03, .14), m, .008)
    text(q, "Beaumont", "Playfair", .055, "schriftgold", at(0, -.022, .775), 0)
    q.add(Netz().rbox((0, 0, .14), (.80, .016, .26), m, .006), at(0, -.01, .90, 0, -.2))
    q.rbox((0, -.03, .895), (.80, .05, .014), m, .005)
    for k, mm in enumerate(("papier", "papier_creme")):
        q.add(Netz().rbox((0, 0, .14), (.21, .004, .28), mm, .001, 1), at(-.115 + k * .225, -.035, .905, 0, -.2))
        for r in range(6):
            q.add(Netz().rbox((0, -.003, .04 + r * .036), (.17, .001, .012), "schild_dunkel", .0004, 1), at(-.115 + k * .225, -.035, .905, 0, -.2))
    q.rbox((0, -.125, .652), (1.36, .30, .004), "schild_dunkel", .001, 1)
    for k in range(3):
        q.rbox((-.10 + k * .10, -.06, .07), (.035, .16, .014), "schriftgold", .006)
    b.add(q, T)
    whites = 36
    kw = 1.33 / whites
    note = 0
    for k in range(whites):
        cx = -1.33 / 2 + (k + .5) * kw
        t = Netz().rbox((0, .085, .008), (kw - .0015, .17, .020), "taste_elfenbein", .002, 1)
        H.teil(f"taste_{note}", t, T @ at(cx, -.255, .668), art="taste", weg=[0, 0, -.008], text="Klavier spielen", aktion=f"taste:{note}", griff=[kw, .10, .05])
        note += 1
        if k % 7 not in (2, 6) and k < whites - 1:                       # C D E F G A H: nach E und H keine schwarze Taste
            t = Netz().rbox((0, .055, .016), (.0125, .105, .022), "schild_dunkel", .003, 1)
            H.teil(f"taste_{note}", t, T @ at(cx + kw / 2, -.195, .674), art="taste", weg=[0, 0, -.007], text="Klavier spielen", aktion=f"taste:{note}", griff=[.012, .10, .05])
            note += 1
    wand_T(H, T, -.76, -.32, 0, .76, .34, 1.27)
    def hocker():
        h = Netz()
        h.revolve([(.0005, .47), (.16, .47), (.175, .485), (.175, .515), (.15, .535), (.0005, .54)], "polster_leder", 28, "z")
        h.revolve([(.0005, .455), (.165, .455), (.165, .47)], m, 28, "z")
        h.revolve([(.03, .20), (.03, .46)], "flug_metall", 14, "z")
        h.revolve([(.05, .20), (.06, .24), (.05, .28)], m, 16, "z")
        for a in range(3):
            c, s = math.cos(a * TAU / 3 + .5), math.sin(a * TAU / 3 + .5)
            h.tube([(0, 0, .24), (.10 * c, .10 * s, .20), (.20 * c, .20 * s, .02)], [.024, .022, .018], m, 8)
        return h
    H.viel("klavierhocker", hocker, T @ at(0, -.72, 0))
    sitz(H, T, 0, -.72, .54, 180)
    wand_T(H, T, -.17, -.89, 0, .17, -.55, .5)
    merke(H, "klavier", p=(T @ np.array([0, -.1, .9, 1]))[:3])


def trinkbrunnen(H, i, x, y, rz, z=0):
    b = H.z("brunnen")
    T = at(x, y, z, rz)
    q = Netz()
    q.revolve([(.0005, 0), (.20, 0), (.20, .05), (.12, .10), (.10, .60), (.14, .72), (.21, .80), None, (.21, .80), (.215, .86), (.20, .87), None, (.20, .87), (.17, .82), (.06, .785), (.0005, .78)], "gusseisen_blau", 32, "z", (0, -.24, 0))
    q.tube([(.0, -.10, .84), (0, -.10, .96), (0, -.13, .985), (0, -.18, .965)], .012, "hydraulik", 10)
    b.add(q, T)
    p = (T @ np.array([0, -.19, .955, 1]))[:3]
    H.teil(f"hahn_{i}", Netz().revolve([(.0005, -.02), (.022, -.018), (.022, 0)], "hydraulik", 16, "y"), T @ at(0, -.445, .80), art="hahn", weg=[0, .01, 0], text="Trinken", griff=[.42, .42, .3], strahl=[*[round(float(v), 3) for v in p], .16])
    wand_T(H, T, -.18, -.45, 0, .18, 0, .86)
    plaque(b, "wasser", *(T @ np.array([0, -.012, 1.55, 1]))[:3], rz, .26)


def defi(b, x, y, z, rz):
    q = Netz().rbox((0, .05, 0), (.40, .14, .46), "schild_weiss_matt", .03, 3)
    q.rbox((0, -.022, -.03), (.32, .01, .30), "bahn_gruen_hell", .01)
    icon(q, "herz", 0, -.02, .20, "schild_weiss", at(0, -.029, 0))
    text(q, "DEFIBRILLATOR", "BebasNeue", .055, "bahn_gruen_hell", at(0, -.022, .15), 0)
    q.rbox((.17, -.03, -.03), (.02, .02, .12), "flug_metall", .005)
    b.add(q, at(x, y, z, rz))


def glocke(b, x, y, z, rz):
    """Messingglocke am Wandarm."""
    T = at(x, y, z, rz)
    q = Netz()
    q.rbox((0, -.02, .10), (.14, .03, .34), "gusseisen", .01)
    q.tube([(0, -.03, .22), (0, -.22, .27), (0, -.34, .20)], .014, "gusseisen", 8)
    q.tube([(0, -.03, .02), (0, -.12, .08), (0, -.20, .25)], .009, "gusseisen", 6)
    b.add(q, T)


def abfalltrio(H, x, y, z=0, rz=0):
    H.viel("abfalltrio", lambda: _bin(), at(x, y, z, rz))
    wand_T(H, at(x, y, z, rz), -.57, -.21, 0, .57, .21, 1.0)


def _bin():
    q = Netz()
    bin3(q, 0, 0, 0)
    return q


def tafel_steller(H, x, y, z, rz, zeilen, mat="tafel"):
    """Kundenstopper aus Eiche mit Kreideschrift."""
    b = H.z("steller")
    T = at(x, y, z, rz)
    for s in (0, math.pi):
        Q = T @ at(0, 0, 0, s) @ at(0, -.22, 0, 0, -.22)
        q = Netz().rbox((0, 0, .52), (.52, .012, .82), mat, .003, 1)
        for e in (-1, 1):
            q.rbox((e * .275, 0, .50), (.045, .03, 1.0), "eiche", .006)
        for zz in (.10, .95):
            q.rbox((0, 0, zz), (.52, .028, .05), "eiche", .006)
        for k, t in enumerate(zeilen):
            text(q, t, "Lobster" if k == 0 else "Playfair", .10 if k == 0 else .062, "papier_creme" if k else "schild_gelb_matt", at(0, -.008, .80 - k * .125), 0)
        b.add(q, Q)
    wand_T(H, T, -.28, -.25, 0, .28, .25, 1.0)


def bogenlampe(H, x, y, z, h=4.2, arme=2, rz=0):
    """Historischer Kandelaber mit Opalglaskugeln."""
    def netz():
        q = Netz()
        q.revolve([(.0005, 0), (.21, 0), (.21, .10), None, (.21, .10), (.16, .14), (.13, .40), (.15, .46), (.09, .54), (.07, .80), (.085, .84), (.06, .90), (.045, h - .55), (.07, h - .48), (.05, h - .40), (.035, h)], "bahn_gruen", 20, "z")
        for a in range(8):
            c, s = math.cos(a * TAU / 8), math.sin(a * TAU / 8)
            q.tube([(.145 * c, .145 * s, .16), (.125 * c, .125 * s, .40)], .012, "bahn_gruen", 6)
        for a in range(arme):
            c, s = math.cos(a * TAU / arme), math.sin(a * TAU / arme)
            q.tube([(r * c, r * s, h + zz) for r, zz in ((.03, -.45), (.22, -.42), (.42, -.28), (.50, -.10), (.50, .02))], .020, "bahn_gruen", 8)
            q.tube([(r * c, r * s, h + zz) for r, zz in ((.03, -.72), (.16, -.62), (.20, -.50), (.14, -.44), (.10, -.50))], .011, "bahn_gruen", 6)
            q.revolve([(.0005, .02), (.07, .02), (.09, .06), (.06, .08)], "bahn_gruen", 18, "z", (.50 * c, .50 * s, h))
            q.revolve([(.06, .07), (.13, .13), (.165, .22), (.13, .31), (.05, .355), (.0005, .36)], "opalglas", 22, "z", (.50 * c, .50 * s, h))
        q.revolve([(.035, h), (.05, h + .05), (.02, h + .10), (.0005, h + .20)], "bahn_gruen", 14, "z")
        return q
    H.viel(f"kandelaber{arme}_{round(h * 10)}", netz, at(x, y, z, rz))
    H.wand(x - .18, y - .18, z, x + .18, y + .18, z + h)
    H.lampe(x, y, z + h + .2, 1.2, 9, art="rund")


def poller(H, x, y, z=0):
    def netz():
        return Netz().revolve([(.0005, 0), (.10, 0), (.10, .06), (.065, .10), (.06, .78), (.085, .82), (.085, .86), (.05, .92), (.0005, .96)], "bahn_gruen", 18, "z")
    H.viel("poller", netz, at(x, y, z))
    H.wand(x - .08, y - .08, z, x + .08, y + .08, z + .95)


def vitrine(H, zone, x, y, z, rz, w, art="brot"):
    """Verkaufstheke mit gewölbtem Glas, drei Böden und Ware."""
    b, g = H.z(zone), H.z(zone + "_glas")
    T = at(x, y, z, rz)
    q = Netz()
    q.rbox((0, .05, .22), (w, .82, .44), "zug_nussbaum", .015)
    q.rbox((0, -.352, .22), (w - .1, .012, .32), "schriftgold", .004, 1)
    q.rbox((0, -.358, .22), (w - .14, .012, .28), "zug_nussbaum", .004, 1)
    q.rbox((0, .05, .455), (w, .80, .03), "marmor_theke", .006)
    q.rbox((0, .20, 1.21), (w + .04, .52, .04), "marmor_theke", .01)
    q.rbox((0, .43, .82), (w - .04, .02, .74), "zug_nussbaum", .004, 1)
    for e in (-1, 1):
        q.rbox((e * (w / 2 - .012), .05, .84), (.024, .78, .76), "zug_nussbaum", .006, 1)
    q.rbox((0, .12, .84), (w - .06, .40, .012), "glas_klar", .002, 1)
    q.rbox((0, -.03, 1.175), (w - .06, .03, .02), "leucht_linie", .004, 1)
    q.rbox((0, .10, .82), (w - .06, .02, .012), "leucht_linie", .003, 1)
    b.add(q, T)
    P = [(-.06, 1.20), (-.20, 1.17), (-.30, 1.08), (-.345, .92), (-.35, .47)]
    G = np.array([[(e * (w / 2 - .02), y_, z_) for y_, z_ in P] for e in (-1, 1)])
    g.add(Netz().grid(G, "glas_klar"), T)
    r = random.Random(round(x * 10) + round(y))
    wand_T(H, T, -w / 2, -.36, 0, w / 2, .46, 1.24)
    for lvl, (zz, y0) in enumerate(((.472, -.12), (.848, .10))):
        xx = -w / 2 + .10
        while xx < w / 2 - .16:
            k = r.choice(("croissant", "baguette", "torte", "eclair", "toertchen", "brot") if lvl == 0 else ("croissant", "toertchen", "eclair", "torte"))
            n = r.randint(2, 4)
            if k == "torte" and xx > w / 2 - .36:                        # Torte passt nicht mehr ganz hinein
                k = "eclair"
            if k == "croissant":
                for a in range(n):
                    for c in range(2):
                        H.ding("croissant", *(T @ np.array([xx + .08 + a * .13, y0 - .02 + c * .15, zz, 1]))[:3], math.degrees(rz) + 90 + r.uniform(-12, 12), solid=False)
                xx += n * .13 + .08
            elif k == "torte":
                H.ding("strawberry_chocolate_cake" if r.random() < .5 else "carrot_cake", *(T @ np.array([xx + .16, y0 + .04, zz, 1]))[:3], math.degrees(rz), solid=False)
                xx += .34
            elif k in ("baguette", "brot"):
                L = .46 if k == "baguette" else .26
                def brot(L=L, rr=.032 if k == "baguette" else .07):
                    m = Netz()
                    m.loft([[(xq, rr * s_ * math.cos(a_), rr * .8 * s_ * math.sin(a_) + rr * .75) for a_ in np.linspace(0, TAU, 13)[:-1]] for xq, s_ in ((-L / 2, .25), (-L / 2 + .02, .65), (-L / 2 + .07, .95), (0, 1.05), (L / 2 - .07, .95), (L / 2 - .02, .65), (L / 2, .25))], "brot", True, True)
                    for t_ in np.linspace(-L / 2 + .07, L / 2 - .07, 5):
                        m.add(Netz().rbox((0, 0, rr * 1.56), (.05, .012, .008), "gebaeck_c", .003, 1), at(t_, 0, 0, .5))
                    return m
                for a in range(n):
                    H.viel(k + "_laib", brot, T @ at(xx + (.05 if k == "baguette" else .09) + a * (.075 if k == "baguette" else .16), y0, zz, HALF + r.uniform(-.06, .06)))
                xx += n * (.075 if k == "baguette" else .16) + .06
            else:
                c1, c2 = r.choice((("gebaeck_a", "gebaeck_b"), ("gebaeck_c", "karton_rosa"), ("gebaeck_a", "dose_rot")))
                def klein(k=k, c1=c1, c2=c2):
                    m = Netz()
                    if k == "eclair":
                        m.rbox((0, 0, .018), (.045, .13, .034), c1, .016, 3), m.rbox((0, 0, .034), (.036, .115, .010), c2, .004, 2)
                    else:
                        m.revolve([(.0005, 0), (.038, 0), (.046, .022), None, (.044, .022), (.042, .034), (.02, .046), (.0005, .048)], c1, 18, "z"), m.revolve([(.040, .034), (.022, .050), (.0005, .054)], c2, 16, "z")
                    return m
                for a in range(n):
                    for c in range(2):
                        H.viel(f"{k}_{c1}_{c2}", klein, T @ at(xx + .05 + a * .10, y0 - .03 + c * .15, zz))
                xx += n * .10 + .06


def blumenstand(H, zone, x, y, z, rz, w=2.0, stufen=3, seed=1):
    """Treppenregal mit Zinkeimern voller Schnittblumen und Topfpflanzen."""
    r = random.Random(seed)
    T = at(x, y, z, rz)
    q = Netz()
    for k in range(stufen):
        q.rbox((0, k * .32 - .2, .10 + k * .22), (w, .34, .03), "eiche", .006)
        for e in (-w / 2 + .04, 0, w / 2 - .04):
            q.rbox((e, k * .32 - .2, .05 + k * .11), (.04, .30, .10 + k * .22 - .02), "eiche", .005, 1)
        n = int(w / .30)
        for i in range(n):
            c = -w / 2 + (i + .5) * w / n
            a = T @ at(c, k * .32 - .2, .115 + k * .22, r.uniform(0, 6))
            m = r.choice(("bluete_rot", "bluete_gelb", "bluete_weiss", "bluete_rosa", "bluete_lila", "bluete_orange"))
            H.viel(f"strauss_{m}", lambda m=m: strauss(m), a)
    H.z(zone).add(q, T)
    wand_T(H, T, -w / 2, -.38, 0, w / 2, stufen * .32 - .2, .7)


def strauss(m):
    """Zinkeimer mit Strauß: Stiele, Blätter und gefüllte Blüten."""
    r = random.Random(m)
    q = Netz()
    q.revolve([(.0005, .004), (.075, .004), None, (.075, 0), (.105, .22), None, (.110, .22), (.110, .23), (.102, .23), (.095, .16)], "zink", 20, "z")
    q.revolve([(.0975, .17), (.0005, .17)], "zug_wasser", 16, "z")
    for i in range(15):
        a, k = i * 2.4, math.sqrt((i + .5) / 15)
        p = np.array([.125 * k * math.cos(a), .125 * k * math.sin(a), .40 + .05 * (1 - k) + r.uniform(-.02, .02)])
        f = np.array([p[0] * .3, p[1] * .3, .12])
        q.tube([f, (f + p) / 2 + np.array([0, 0, .02]), p], .003, "stiel_gruen", 5, False)
        d = np.array([p[0], p[1], .25])
        d /= np.linalg.norm(d)
        M = frame(p, np.cross([0, 1, 0], d) if abs(d[1]) < .9 else [1, 0, 0], d)
        for ring, (n, L, t) in enumerate(((7, .034, .25), (6, .026, .65), (4, .017, 1.0))):
            for j in range(n):
                b = j * TAU / n + ring * .4
                c, s = math.cos(b), math.sin(b)
                e = np.array([L * math.cos(t) * c, L * math.cos(t) * s, L * math.sin(t)])
                w = np.array([-s, c, 0]) * L * .36
                m_ = e * .55 + np.array([0, 0, -.002])
                q.add(Netz().flat([(0, 0, 0), tuple(m_ - w), tuple(e), tuple(m_ + w)], m, n=(-c * .3, -s * .3, 1)), M)
                q.add(Netz().flat([(0, 0, -.0005), tuple(m_ - w), tuple(e), tuple(m_ + w)], m, n=(c * .3, s * .3, -1)), M)
        q.add(Netz().revolve([(.007, 0), (.005, .008), (.0005, .010)], "bluete_gelb", 8, "z"), M)
        if i % 2:
            b = r.uniform(0, 6)
            c, s = math.cos(b), math.sin(b)
            h = (f + p) / 2
            for n in (1, -1):
                q.flat([tuple(h), tuple(h + np.array([.05 * c - .02 * s, .05 * s + .02 * c, .03])), tuple(h + np.array([.11 * c, .11 * s, .045])), tuple(h + np.array([.05 * c + .02 * s, .05 * s - .02 * c, .03]))], "stiel_gruen", n=(0, 0, n))
    return q


def modellbahn(H, zone, x, y, z, w=2.2, d=1.1):
    """Kleine Modellbahn unter Glas: Schienenoval, Hügel, Häuser; der Zug fährt in Godot."""
    b, g = H.z(zone), H.z(zone + "_glas")
    b.rbox((x, y, z + .40), (w, d, .80), "zug_nussbaum", .02)
    b.rbox((x, y, z + .815), (w - .04, d - .04, .03), "modell_gras", .004, 1)
    a, c = w / 2 - .20, d / 2 - .16
    for off in (-.016, .016):
        L = [(x + (a + off) * math.cos(t), y + (c + off) * math.sin(t), z + .842) for t in np.linspace(0, TAU, 65)]
        b.tube(L, .0022, "flug_metall", 5, False)
    for t in np.linspace(0, TAU, 110)[:-1]:
        b.add(Netz().rbox((0, 0, 0), (.05, .009, .004), "zug_nussbaum", .001, 1), at(x + a * math.cos(t), y + c * math.sin(t), z + .836, math.atan2(math.sin(t) / c, math.cos(t) / a)))
    for hx, hy, hr, hh in ((-.35, .05, .30, .16), (.30, -.05, .22, .09)):
        G = np.array([[(x + hx + hr * k * math.cos(t), y + hy + hr * .7 * k * math.sin(t), z + .828 + hh * math.cos(k * math.pi / 2) ** 1.5 * (1 + .15 * math.sin(3 * t + k * 5))) for t in np.linspace(0, TAU, 25)] for k in np.linspace(0, 1, 9)])
        t = Netz().grid(G, "x")
        b.grid(G, "modell_gras", flip=np.concatenate(t.N)[30][2] < 0)
    r = random.Random(4)
    for i in range(16):
        t, k = r.uniform(0, TAU), r.uniform(.1, .7)
        px, py = x + a * k * math.cos(t), y + c * k * math.sin(t)
        b.revolve([(.004, 0), (.003, .02), None, (.022, .015), (.012, .04), None, (.016, .035), (.0005, .075)], "modell_baum", 8, "z", (px, py, z + .83 + (.05 if k < .4 else 0)))
    for i, (hx, hy, m) in enumerate(((.55, .18, "karton_rot"), (.62, -.05, "gebaeck_c"), (.48, -.20, "papier"), (-.72, -.08, "bahn_petrol"))):
        b.rbox((x + hx, y + hy, z + .855), (.09, .07, .05), m, .002, 1)
        b.add(Netz().loft([[(-.05, -.04, 0), (.05, -.04, 0), (.05, .04, 0), (-.05, .04, 0)], [(-.05, -.002, .035), (.05, -.002, .035), (.05, .002, .035), (-.05, .002, .035)]], "zug_nussbaum"), at(x + hx, y + hy, z + .88))
    g.rbox((x, y, z + 1.06), (w - .02, d - .02, .46), "glas_klar", .004, 1)
    H.wand(x - w / 2, y - d / 2, z, x + w / 2, y + d / 2, z + 1.3)
    merke(H, "modellbahn", p=(x, y, z + .845), a=a, c=c)


# ---- Rolltreppe und Aufzug ------------------------------------------------------------------------------------------------
def rolltreppe(H, i, T, rise, auf=True, w=1.0):
    """Rolltreppe in +y-Richtung, 30 Grad, Fußpunkt bei T. Stufen bewegt Godot (muster stufe). Liefert die Länge."""
    G = Gruppe()
    b = G.z("rolltreppe")
    run = rise / math.tan(math.radians(30))
    flat = 1.35
    L = run + 2 * flat
    def path(off, ext=0.0):
        return [(-ext, off), (flat - .25, off), (flat + .10, off + .05), (flat + run - .10, rise + off - .05), (flat + run + .25, rise + off), (L + ext, rise + off)]
    for e in (-1, 1):
        xx = e * (w / 2 + .09)
        for dx in (e * .13, -e * .055):
            for p, q in zip(path(.16)[:-1], path(.16)[1:]):
                b.flat([(xx + dx, p[0], p[1] - .62), (xx + dx, q[0], q[1] - .62), (xx + dx, q[0], q[1]), (xx + dx, p[0], p[1])], "stahl_gebuerstet", n=(1 if dx > 0 else -1, 0, 0))
        for p, q in zip(path(.16)[:-1], path(.16)[1:]):
            b.flat([(xx - .13, p[0], p[1]), (xx + .13, p[0], p[1]), (xx + .13, q[0], q[1]), (xx - .13, q[0], q[1])], "stahl_gebuerstet", n=(0, 0, 1))
            G.z("rolltreppe_glas").flat([(xx, p[0], p[1]), (xx, q[0], q[1]), (xx, q[0], q[1] + .74), (xx, p[0], p[1] + .74)], "glas_klar", n=(-e, 0, 0))
        for y0, ny in ((0, -1), (L, 1)):                                 # Stirnflächen der Schürze
            z0 = 0 if ny < 0 else rise
            b.flat([(xx - .13, y0, z0 - .46), (xx + .13, y0, z0 - .46), (xx + .13, y0, z0 + .16), (xx - .13, y0, z0 + .16)], "stahl_gebuerstet", n=(0, ny, 0))
        top = path(.93)
        a, c = top[0], top[-1]
        R = .36
        r1 = [(a[0] - R * math.sin(t), a[1] - R + R * math.cos(t)) for t in np.linspace(math.pi, 0, 9)]
        r2 = [(c[0] + R * math.sin(t), c[1] - R + R * math.cos(t)) for t in np.linspace(0, math.pi, 9)]
        b.tube([(xx, *p) for p in r1 + top[1:-1] + r2], .038, "gummi_band", 10)
        b.tube([(xx, p[0], p[1] - .045) for p in r1 + top[1:-1] + r2], .020, "flug_metall", 8)
        P = path(0, .2)
        for p, q in zip(P[:-1], P[1:]):
            merke(G, "schraegen", p=(xx, p[0], p[1] - .3), q=(xx, q[0], q[1] - .3), b=.20, h=1.35)
    for a, zz in ((-.28, 0), (L - .35, rise)):
        b.rbox((0, a + .31, zz + .004), (w, .66, .012), "riffelblech", .003, 1)
        b.rbox((0, a + (.65 if a < 0 else -.03), zz + .008), (w, .05, .014), "bahn_gelb", .003, 1)
    U = path(-.46)
    for p, q in zip(U[:-1], U[1:]):                                      # Untersicht, folgt dem Lauf
        b.flat([(-w / 2 - .22, *p), (w / 2 + .22, *p), (w / 2 + .22, *q), (-w / 2 - .22, *q)], "flug_grau", n=(0, .5, -1))
        b.flat([(-w / 2 - .035, p[0], p[1] + .16), (w / 2 + .035, p[0], p[1] + .16), (w / 2 + .035, q[0], q[1] + .16), (-w / 2 - .035, q[0], q[1] + .16)], "flug_dunkel", n=(0, -.5, 1))
    merke(G, "rolltreppen", p=(0, 0, 0), dreh=0, flat=flat, run=round(run, 4), h=rise, w=w, auf=auf, i=i)
    for a, zz, dz in ((.15, 0, .62), (L - .15, rise, .62)):
        G.teil(f"nothalt_{i}_{0 if zz == 0 else 1}", Netz().revolve([(.0005, .03), (.024, .028), (.028, .012), (.02, 0)][::-1], "schalter_rot", 18, "z"), at(w / 2 + .222, a, zz + .08, 0, 0, HALF), art="knopf", weg=[0, 0, -.012], text="Rolltreppe an/aus", aktion=f"rolltreppe:{i}", griff=[.12, .12, .12])
    G.ein(H, T)
    return L


def aufzug(H, name, x, y, z0, z1, rz=0, w=1.9, d=2.0, schacht_unten=None):
    """Glasaufzug mit Durchgang: Türen vorn (-y); Kabine und Türen bewegt Godot."""
    G = Gruppe()
    b, g = G.z("aufzug"), G.z("aufzug_glas")
    H1 = z1 - z0
    ht = H1 + 3.0
    for e in (-1, 1):
        for f in (-1, 1):
            b.rbox((e * (w / 2 + .10), f * (d / 2 + .10), ht / 2), (.12, .12, ht), "bahn_stahl", .01, 1)
        for zz in list(np.arange(1.2, ht, 1.5)):
            b.rbox((e * (w / 2 + .10), 0, zz), (.06, d + .1, .07), "bahn_stahl", .006, 1)
        g.rbox((e * (w / 2 + .10), 0, ht / 2), (.014, d + .1, ht - .1), "glas_klar", .003, 1)
        G.wand(e * (w / 2 + .10) - .05, -d / 2 - .1, 0, e * (w / 2 + .10) + .05, d / 2 + .1, ht)
    for zz in np.arange(1.2, ht, 1.5):
        b.rbox((0, d / 2 + .10, zz), (w + .1, .06, .07), "bahn_stahl", .006, 1)
    g.rbox((0, d / 2 + .10, ht / 2), (w + .1, .014, ht - .1), "glas_klar", .003, 1)
    G.wand(-w / 2 - .1, d / 2 + .05, 0, w / 2 + .1, d / 2 + .15, ht)
    b.rbox((0, 0, ht + .10), (w + .36, d + .36, .22), "bahn_stahl", .02, 1)
    if H1 > 3.6:                                                         # Glas über der unteren Tür
        g.rbox((0, -d / 2 - .10, (2.35 + H1 - .3) / 2 + .1), (w + .1, .014, H1 - 2.7), "glas_klar", .003, 1)
        G.wand(-w / 2, -d / 2 - .15, 2.35, w / 2, -d / 2 - .05, H1 - .1)
    for lv, zz in enumerate((0, H1)):
        b.rbox((0, -d / 2 - .10, zz + 2.28), (w + .1, .16, .20), "bahn_stahl", .01, 1)
        for e in (-1, 1):
            b.rbox((e * (w / 2 - .20), -d / 2 - .10, zz + 1.09), (.40, .05, 2.18), "stahl_gebuerstet", .008, 1)
            G.wand(e * (w / 2 - .20) - .2, -d / 2 - .15, zz, e * (w / 2 - .20) + .2, -d / 2 - .05, zz + 2.2)
            q = Netz()
            q.rbox((0, 0, 1.09), (.54, .03, 2.16), "glas_klar", .004, 1)
            for zq in (.06, 2.12):
                q.rbox((0, 0, zq), (.55, .036, .10), "stahl_gebuerstet", .006, 1)
            for eq in (-1, 1):
                q.rbox((eq * .255, 0, 1.09), (.04, .036, 2.16), "stahl_gebuerstet", .006, 1)
            G.teil(f"lift_{name}_{lv}_{'l' if e < 0 else 'r'}", q, at(e * .275, -d / 2 - .055 + .0, zz + .005), art="lifttuer", weg=[e * .50, 0, 0])
        k = Netz().revolve([(.0005, -.016), (.022, -.014), (.026, 0)], "taste_gruen", 18, "y")
        b.rbox((w / 2 - .17, -d / 2 - .130, zz + 1.10), (.09, .012, .20), "flug_dunkel", .005, 1)
        G.teil(f"liftruf_{name}_{lv}", k, at(w / 2 - .17, -d / 2 - .137, zz + 1.10), art="knopf", weg=[0, .008, 0], text="Aufzug rufen", aktion=f"lift:{name}:{lv}", griff=[.16, .12, .26])
    c = Netz()
    c.rbox((0, 0, -.05), (w - .06, d - .06, .10), "flug_dunkel", .01, 1)
    c.rbox((0, 0, .004), (w - .10, d - .10, .010), "zug_riffel", .002, 1)
    c.rbox((0, 0, 2.34), (w - .06, d - .06, .08), "stahl_gebuerstet", .01, 1)
    c.rbox((0, 0, 2.295), (w - .5, d - .5, .015), "leucht_linie", .003, 1)
    for e in (-1, 1):
        for f in (-1, 1):
            c.rbox((e * (w / 2 - .06), f * (d / 2 - .06), 1.15), (.05, .05, 2.3), "stahl_gebuerstet", .006, 1)
        c.tube([(e * (w / 2 - .10), -d / 2 + .15, .92), (e * (w / 2 - .10), d / 2 - .15, .92)], .02, "flug_metall", 10)
        c.rbox((e * (w / 2 - .06), 0, .28), (.012, d - .16, .5), "stahl_gebuerstet", .003, 1)
    c.tube([(-w / 2 + .15, d / 2 - .10, .92), (w / 2 - .15, d / 2 - .10, .92)], .02, "flug_metall", 10)
    c.rbox((w / 2 - .10, -d / 2 + .34, 1.12), (.03, .16, .34), "flug_dunkel", .006, 1)
    for lv in (0, 1):
        c.revolve([(.0005, -.014), (.022, -.012), (.026, 0)][::-1], "taste_gelb", 18, "x", (w / 2 - .118, -d / 2 + .34, 1.05 + lv * .14))
    G.teil(f"liftkabine_{name}", c, at(0, 0, 0), art="liftkabine", text="Fahren", aktion=f"liftfahrt:{name}")
    merke(G, "aufzuege", p=(0, 0, 0), dreh=0, name=name, h=round(H1, 4), w=w, d=d)
    G.ein(H, at(x, y, z0, rz))


# ---- Treppe ---------------------------------------------------------------------------------------------------------------
def treppe(H, zone, T, breite, hoehe, podest=1.4, stufe=.163, tritt=.29, mat="granit_hell", gelaender=True, unten="stein_hell", teile=2):
    """Gerade Treppe in +y-Richtung, Fußpunkt bei T, mit Zwischenpodest und Messinghandläufen. Liefert die Länge."""
    G = Gruppe()
    b = G.z(zone)
    n = round(hoehe / stufe)
    s = hoehe / n
    y = 0.0
    prof, lauf = [(0.0, 0.0)], []
    k = 0
    for t in range(teile):
        m = n // teile + (1 if t < n % teile else 0)
        lauf.append((y, k * s, y + m * tritt, (k + m) * s))
        for _ in range(m):
            q = Netz().rbox((0, y + tritt / 2 - .012, (k + 1) * s - .02), (breite, tritt + .024, .04), mat, .010, 2)
            q.rbox((0, y + .008, (k + .5) * s - .01), (breite - .02, .016, s - .03), unten, .002, 1)
            q.rbox((0, y + .035, (k + 1) * s + .001), (breite - .16, .03, .004), "flug_dunkel", .001, 1)
            b.add(q)
            y += tritt
            k += 1
        if t < teile - 1:
            b.rbox((0, y + podest / 2, k * s - .03), (breite, podest, .06), mat, .008, 1)
            lauf.append((y, k * s, y + podest, k * s))
            y += podest
    for y0, z0, y1, z1 in lauf:
        merke(G, "rampen", p=(0, y0 - (.14 if z1 > z0 else 0), z0), q=(0, y1 - (.14 if z1 > z0 else 0), z1), b=breite)
        d = .34
        for e in (-1, 1):                                                # Wange
            a = [(y0, z0 - (0 if z0 < .01 else d)), (y1, z1 - d), (y1, z1 + .02), (y0, z0 + .02 + (s if z1 > z0 else 0))]
            if z0 < .01:
                a = [(y0, 0), (y0 + d * (y1 - y0) / max(z1 - z0, .01), 0), (y1, z1 - d), (y1, z1 + .02), (y0, s + .02)]
            wange(b, a, e * (breite / 2 + .01), e * (breite / 2 + .13), unten, .008)
        if z1 > z0:
            zz = lambda yy: z0 + (yy - y0) / (y1 - y0) * (z1 - z0) - d + .02
            ya = y0 + (d * (y1 - y0) / (z1 - z0) if z0 < .01 else 0)
            b.flat([(-breite / 2, ya, max(zz(ya), 0)), (breite / 2, ya, max(zz(ya), 0)), (breite / 2, y1, zz(y1)), (-breite / 2, y1, zz(y1))], unten, n=(0, .5, -1))
        else:
            b.flat([(-breite / 2, y0, z0 - d + .02), (breite / 2, y0, z0 - d + .02), (breite / 2, y1, z0 - d + .02), (-breite / 2, y1, z0 - d + .02)], unten, n=(0, 0, -1))
    if gelaender:
        P = [(lauf[0][0] - .30, .92)] + [(q[0], q[1] + .92 + (s if q[3] > q[1] else 0)) for q in lauf] + [(lauf[-1][2] + .15, lauf[-1][3] + 1.0)]
        for e in (-1, 1):
            xx = e * (breite / 2 + .07)
            b.tube([(xx, *p) for p in P], .026, "messing", 12)
            for q in lauf:
                m = max(1, round((q[2] - q[0]) / (tritt * 1.0)))
                for j in range(m):
                    yy = q[0] + (j + .5) * (q[2] - q[0]) / m
                    z_ = q[1] + (yy - q[0]) / (q[2] - q[0]) * (q[3] - q[1])
                    b.tube([(xx, yy, z_), (xx, yy, z_ + .92 + (s if q[3] > q[1] else 0) * (1 - (yy - q[0]) / (q[2] - q[0])))], .009, "gusseisen", 6, False)
                merke(G, "schraegen", p=(xx, q[0], q[1]), q=(xx, q[2], q[3]), b=.12, h=1.1)
    G.ein(H, T)
    return y
