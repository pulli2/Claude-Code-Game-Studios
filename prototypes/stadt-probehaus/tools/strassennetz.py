"""Das Straßennetz der Stadt: Autobahn 2 x 3 Spuren mit Anschlussstelle, Landstraße, Stadtstraßen mit zwei und einer Spur,
drei Brücken und eine Unterführung.   python strassennetz.py ../assets/haus   schreibt strassen.glb und strassen.json.
Lage: Autobahn von West nach Ost bei y = 0, Landstraße kreuzt sie bei x = -180 oben, Stadtstraße bei x = 400 unten, Fluss bei x = 695."""
import json
import math
import os
import sys
import time
import zlib

import numpy as np
import shapely
from scipy.ndimage import distance_transform_edt
from scipy.spatial import cKDTree
from shapely.affinity import rotate, translate
from shapely.geometry import LineString, Point, Polygon, box
from shapely.ops import linemerge, unary_union

import strassenbruecken as br
import strassenrueck as rueck
from strassenbau import (HUB, Achse, Gelaende, Gruppe, Netz, Strasse, auflegen, dreiecke, ecknormalen, lage, linie, rauschen, speichern, stufe, unit, zellen)
from strassenbruecken import BETON, ZINK, Muster

T0 = time.time()
rng = np.random.default_rng(11)


def sag(*a):
    print("%6.1fs" % (time.time() - T0), *a, flush=True)


# --- Achsen --------------------------------------------------------------------------------------------------
A = Achse([(-1800, 520), (-1000, 0), (1060, 0), (1850, -430)], [0, 1400, 1400, 0], ds=6)
A.setze_hoehen([(A.s_bei(x, y), z) for x, y, z in ((-1800, 520, 15), (-1150, 95, 4), (-700, 0, 0), (60, 0, 0), (400, 0, 3.1), (560, 0, 4.4), (1000, 0, 4.4), (1400, -185, 8), (1850, -430, 17))], 160)
ax = lambda x: A.s_bei(x, 0)  # Station der Autobahn bei x (gerader Teil)

L = Achse([(40, -1250), (-60, -760), (-180, -470), (-180, 400), (-330, 760), (-620, 1250)], [0, 350, 350, 350, 420, 0])
L.setze_hoehen([(L.s_bei(x, y), z) for x, y, z in ((40, -1250, 20), (-60, -760, 6), (-180, -470, .6), (-180, -330, 0), (-180, -195, 0), (-180, 0, 8.1), (-180, 195, 0), (-180, 330, 0), (-180, 470, 1), (-330, 760, 8), (-620, 1250, 24))], 100)
ly = lambda y: L.s_bei(-180, y)

S = Achse([(-180, -330), (400, -330), (400, 556)], [0, 110, 0], ds=4)
sy = lambda y: S.s_bei(400, y)
S.setze_hoehen([(0, 0), (sy(-88), 0), (sy(-23), -2.95), (sy(23), -2.95), (sy(88), 0), (sy(556), 0)], 34)

Q = Achse([(-180, 250), (640, 250), (760, 250), (1060, 330), (1500, 640)], [0, 0, 420, 420, 0], ds=4)
qx = lambda x: Q.s_bei(x, 250)
Q.setze_hoehen([(0, float(L.z(ly(250)))), (60, 0), (qx(610), 0), (qx(695), 3.1), (qx(780), .4), (qx(1000), 2), (Q.L, 17)], 60)

E = Achse([(400, 360), (220, 360), (220, 250)], [0, 13, 0], ds=4)
E.setze_hoehen([(0, 0), (E.L, 0)], 1)

fluss = Achse([(775, -1350), (705, -260), (695, 250), (780, 1350)], [0, 900, 900, 0], ds=12)

za, zl = lambda x: float(A.z(ax(x))), lambda y: float(L.z(ly(y)))
RAMPEN = {}
for name, p, r in (("ab_sued", [(-690, -11.6), (-640, -15.9), (-430, -15.9), (-310, -95), (-180, -95)], [0, 400, 180, 80, 0]),
                   ("auf_sued", [(-180, -95), (-50, -95), (70, -15.9), (250, -15.9), (300, -11.6)], [0, 80, 180, 400, 0]),
                   ("ab_nord", [(300, 11.6), (250, 15.9), (70, 15.9), (-50, 95), (-180, 95)], [0, 400, 180, 80, 0]),
                   ("auf_nord", [(-180, 95), (-310, 95), (-430, 15.9), (-640, 15.9), (-690, 11.6)], [0, 80, 180, 400, 0])):
    q = Achse(p, r, ds=4)
    ab = name.startswith("ab")
    y = -95 if "sued" in name else 95
    k = [s for s in np.arange(0, q.L, 2.0)]
    xy = q.xy(np.array(k))
    h = []
    for s, (x, yy) in zip(k, xy):
        rest = (q.L - s) if ab else s  # Weg bis zur Landstraße
        frei = abs(yy) - 19.0
        zA = float(A.z(A.s_bei(x, 0)))
        t = stufe(0, 1, (abs(yy) - 17) / 62.0)
        h.append((s, zA * (1 - t) + zl(y) * t))
    q.setze_hoehen(h, 24)
    q.naht = q.s_bei(*xy[np.argmin(np.abs(np.abs(xy[:, 1]) - 58))])
    q.mit(q.naht)
    RAMPEN[name] = q

# Bauwerke: Stationen
UF = (ax(400 - 6.6), ax(400 + 6.6))            # Autobahn über der Stadtstraße
FB = (ax(636), ax(758))                        # Autobahn über dem Fluss
LB = (ly(-29.5), ly(29.5))                     # Landstraße über der Autobahn
BOGEN = dict(weite=15.0, pfeiler=2.2, n=3)
BB0 = qx(695) - (3 * 15 + 2 * 2.2) / 2         # Steinbogenbrücke
BB = (BB0 - 7, BB0 + 3 * 15 + 4.4 + 7)
A.mit(*UF, *FB, UF[0] - .8, UF[1] + .8, FB[0] - .8, FB[1] + .8)
L.mit(*LB, LB[0] - .8, LB[1] + .8)
Q.mit(*BB)

# --- Querschnitte ------------------------------------------------------------------------------------------------
SPUR = (4.5, 8.125, 11.875)
AO = Strasse("autobahn_ost", A, -16.5, -2.0, [-q for q in SPUR], .0, 10)
AW = Strasse("autobahn_west", A, 2.0, 16.5, SPUR, .0, 10)
rampe = lambda n, s0, s1, rang: Strasse(n, RAMPEN[n], -3.0, 3.0, (0,), .15, rang, s0, s1, 7)
oben, unten = [], []
for n, q in RAMPEN.items():
    ab = n.startswith("ab")
    unten.append(rampe(n, 0, q.naht, 5) if ab else rampe(n, q.naht, None, 5))
    oben.append(rampe(n, q.naht, None, 5) if ab else rampe(n, 0, q.naht, 5))
LS = Strasse("landstrasse", L, -4.0, 4.0, (-1.85, 1.85), .45, 10, verschliff=9)
breite = lambda k, *q: [(s, k * w) for s, w in q]
sb = ((0, 4.0), (sy(-150), 4.0), (sy(-120), 3.5), (sy(150), 3.5), (sy(172), 5.7), (S.L, 5.7))
SS = Strasse("stadtstrasse", S, breite(-1, *sb), breite(1, *sb), (-1.75, 1.75), .8, 7)
qb = ((0, 4.0), (qx(165), 4.0), (qx(190), 5.7), (qx(615), 5.7), (qx(640), 3.5), (qx(756), 3.5), (qx(790), 4.0), (Q.L, 4.0))
QS = Strasse("querstrasse", Q, breite(-1, *qb), breite(1, *qb), (-1.75, 1.75), .75, 6)
ES = Strasse("einbahn", E, -3.7, 2.0, (.1,), .9, 5)
GA = Gruppe([AO, AW] + unten, .5)
GB = Gruppe([LS, SS, QS, ES] + oben, 7.0)
sag("Fahrbahnflächen", round(GA.flaeche.area), round(GB.flaeche.area))

# Gehwege: [Straße, links/rechts, Breite, von, bis]
gw = []
for st, seite, w, s0, s1 in ((S, 0, 2.4, sy(-118), sy(150)), (S, 0, 3.0, sy(150), S.L), (Q, 0, 3.0, qx(186), qx(628)), (Q, 0, 2.0, qx(620), qx(764)), (E, 0, 2.5, 0, E.L)):
    q = {id(S): SS, id(Q): QS, id(E): ES}[id(st)]
    gw += [q.streifen(s0, s1, lambda s, q=q, w=w: q.a(s) - w, lambda s, q=q, w=w: q.b(s) + w)]
gw = unary_union(gw).union(box(390, 555, 410, 562)).buffer(2.5).buffer(-2.5)
GEH = gw.difference(GB.flaeche.buffer(.004))
GEH = unary_union([g for g in (GEH.geoms if hasattr(GEH, "geoms") else [GEH]) if g.area > 3])
FB_FL = unary_union([GB.flaeche, GEH.buffer(.02)]).buffer(.03).buffer(-.03)

# Zebrastreifen: (Achse, Station, halbe Breite)
ZEBRA = [(S, sy(232), 5.7), (S, sy(268), 5.7), (Q, qx(382), 5.7), (Q, qx(418), 5.7), (E, 13.5, 3.7), (E, E.L - 13.5, 3.7), (S, sy(150), 3.5)]
furt = np.array([st.xy(s, k * w) for st, s, w in ZEBRA for k in (-1, 1)])


def bord(P):
    d = cKDTree(furt).query(np.asarray(P)[:, :2])[0]
    return .13 - .105 * (1 - stufe(1.7, 3.2, d))


netz = {k: Netz() for k in ("fahrbahn", "markierung", "stadt", "bruecken", "gelaende", "ausstattung")}
for g, n in ((GA, "a"), (GB, "b")):
    g.netz()
    netz["fahrbahn"].add("fahrbahn", g.v, g.f, ecknormalen(g.v, g.f), g.v[:, :2], g.c)
sag("Fahrbahnnetz", len(GA.f), len(GB.f))
zA, zB = GA.z, GB.z

# --- Gehwege und Bordsteine ------------------------------------------------------------------------------------------
kante = linemerge(GB.flaeche.boundary.intersection(GEH.buffer(.03)))
kanten = [l for l in (kante.geoms if hasattr(kante, "geoms") else [kante]) if l.length > .8]
stein = unary_union([l.buffer(.17, cap_style="flat") for l in kanten])
P = np.stack(np.meshgrid(np.arange(180, 780, 1.5), np.arange(-125, 565, 1.5)), -1).reshape(-1, 2)
gi = GEH.buffer(-.4)
P = P[shapely.contains_xy(gi, P[:, 0], P[:, 1])]
v, f = dreiecke(shapely.segmentize(GEH, 2.5), P)
v = np.c_[v, zB(v) + bord(v)]
netz["stadt"].add("gehwegplatten", v, f, ecknormalen(v, f), v[:, :2])
for l in kanten:
    q = np.array(l.segmentize(1.0).coords)[:, :2]
    t = unit(np.gradient(q, axis=0))
    m = np.c_[-t[:, 1], t[:, 0]]
    k = 1 if GEH.buffer(.02).contains(Point(q[len(q) // 2] + m[len(q) // 2] * .2)) else -1  # Gehwegseite
    z, h = zB(q), bord(q)
    prof = [(-.0, lambda h: -.25), (.0, lambda h: h - .022), (.022, lambda h: h + .004), (.15, lambda h: h + .006), (.15, lambda h: -.1)]
    R = np.stack([np.c_[q + m * k * o, z + g(h)] for o, g in prof], 1)
    netz["stadt"].zug(R if k < 0 else R[:, ::-1], "bordstein")
    # Rinne aus Kleinpflaster vor dem Bord
    R = np.stack([np.c_[q - m * k * o, zB(q - m * k * o) + d] for o, d in ((.0, .004), (.30, .006))], 1)
    netz["stadt"].zug(R if k > 0 else R[:, ::-1], "rinnenpflaster")
sag("Gehwege")

# --- Markierungen --------------------------------------------------------------------------------------------------------
mk = netz["markierung"]
nah_rand = lambda g, d: g.flaeche.buffer(-d)
ga = nah_rand(GA, .15)
x_ab, x_auf = (-640, -430), (70, 250)
for k, ab, auf in ((-1, x_ab, x_auf), (1, x_auf, x_ab)):
    linie(mk, GA, A, k * 2.65, .15, 0, A.L)
    for o in (6.25, 10.0):
        linie(mk, GA, A, k * o, .15, 0, A.L, 6, 12)
    r = sorted([ab, auf])
    linie(mk, GA, A, k * 13.9, .30, 0, ax(r[0][0]))
    linie(mk, GA, A, k * 13.9, .30, ax(r[0][0]), ax(r[0][1]), 6, 6)
    linie(mk, GA, A, k * 13.9, .30, ax(r[0][1]), ax(r[1][0]))
    linie(mk, GA, A, k * 13.9, .30, ax(r[1][0]), ax(r[1][1]), 6, 6)
    linie(mk, GA, A, k * 13.9, .30, ax(r[1][1]), A.L)
for n, q in RAMPEN.items():
    ab = n.startswith("ab")
    sud = "sued" in n
    g0, g1 = (0, q.naht) if ab else (q.naht, q.L)
    h0, h1 = (q.naht, q.L - 5.2) if ab else (5.2, q.naht)
    aussen = -1.95  # rechte Kante in Fahrtrichtung
    nase = [s for s in np.arange(0, q.L, 1.0) if abs(q.xy(s, 1.95)[1]) > 14.3]
    s_nase = min(nase) if ab else max(nase)
    rechts0, rechts1 = (62, g1) if ab else (g0, q.L - 62)
    linie(mk, GA, q, aussen, .15, rechts0, rechts1)
    linie(mk, GB, q, aussen, .15, h0, h1)
    if ab:
        linie(mk, GA, q, 1.95, .15, s_nase, g1)
    else:
        linie(mk, GA, q, 1.95, .15, g0, s_nase)
    linie(mk, GB, q, 1.95, .15, h0, h1)
    # Sperrfläche zwischen Autobahn und Rampe
    s = np.linspace(*((s_nase, s_nase + 75) if ab else (s_nase - 75, s_nase)), 60)
    innen = q.xy(s, 2.05)
    k = -1 if sud else 1
    autobahn = np.c_[innen[:, 0], np.full(60, k * 14.05)]
    keil = Polygon(np.r_[innen, autobahn[::-1]]).buffer(0).intersection(GA.flaeche.buffer(-.25))
    balken = []
    cx = innen[:, 0]
    for x in np.arange(cx.min() - 20, cx.max() + 20, 3.2):
        neig = 1 if (ab == sud) else -1
        balken.append(Polygon([(x, k * 12), (x + .6, k * 12), (x + .6 - neig * 14, k * 40), (x - neig * 14, k * 40)]))
    auflegen(mk, GA, unary_union(balken).buffer(0).intersection(keil.buffer(-.05)), "markierung")
    # Wartelinie an der Landstraße
    if ab:
        qx_ = q.L - 4.35
        for o in np.arange(-1.8, -.0 + 1.8, .75):
            auflegen(mk, GB, LineString([q.xy(qx_, o), q.xy(qx_, o + .5)]).buffer(.25, cap_style="flat"), "markierung")

land_frei = [(ly(-95) - 13, ly(-95) + 13), (ly(95) - 13, ly(95) + 13), (ly(-330) - 14, ly(-330) + 14), (ly(250) - 14, ly(250) + 14)]
def luecken(s0, s1, frei):
    a, out = s0, []
    for f0, f1 in sorted(frei):
        if f1 > a and f0 < s1:
            if f0 > a:
                out.append((a, f0))
            a = max(a, f1)
    return out + ([(a, s1)] if a < s1 else [])
gb = nah_rand(GB, .12)
for a, b in luecken(0, L.L, land_frei):
    durch = a > ly(-96) and b < ly(96)
    linie(mk, GB, L, 0, .12, a, b, None if durch else 4, 0 if durch else 8)
    for o in (-3.7, 3.7):
        linie(mk, GB, L, o, .12, a, b)
seite = {-95: 0, 95: 0, -330: -1, 250: -1}
for (a, b), y in zip(land_frei, (-95, 95, -330, 250)):
    linie(mk, GB, L, 0, .12, a, b, 3, 3)
    for o in (-3.7, 3.7):
        if y in (-330, 250) and o > 0:
            linie(mk, GB, L, o, .12, a, b)
        else:
            linie(mk, GB, L, o, .12, a, b, 1.5, 1.5)
# Stadtstraße: außerorts Leit- und Randlinien, in der Unterführung durchgezogen
kreuz = [(sy(250) - 17.5, sy(250) + 17.5), (sy(360) - 9, sy(360) + 6)]
for a, b in luecken(14, S.L - 1, kreuz):
    if a < sy(-110):
        linie(mk, GB, S, 0, .12, a, sy(-100), 4, 8)
        for k in (-1, 1):
            linie(mk, GB, S, lambda s, k=k: k * (np.interp(s, [q[0] for q in sb], [q[1] for q in sb]) - .3), .12, a + 4, sy(-122))
        linie(mk, GB, S, 0, .12, sy(-100), sy(100))
        linie(mk, GB, S, 0, .12, sy(100), b - 14, 3, 6)
        linie(mk, GB, S, 0, .12, b - 14, b)
    else:
        linie(mk, GB, S, 0, .12, a, b, 3, 6)
for a, b in luecken(14, Q.L, [(qx(400) - 17.5, qx(400) + 17.5), (qx(220) - 9, qx(220) + 9)]):
    linie(mk, GB, Q, 0, .12, a, b, 3, 6)
    for k in (-1, 1):
        for q0, q1 in ((16, qx(163)), (qx(792), Q.L)):
            if q0 >= a and q1 <= b + 1:
                linie(mk, GB, Q, k * 3.7, .12, q0, q1)
# Parkstreifen
PARK = []
for st, s0, s1, frei in ((S, sy(176), S.L - 14, [(sy(250) - 21, sy(250) + 21), (sy(360) - 13, sy(360) + 12)]), (Q, qx(194), qx(608), [(qx(400) - 21, qx(400) + 21), (qx(220) - 12, qx(220) + 12)])):
    for a, b in luecken(s0, s1, frei):
        n = int((b - a) / 5.8)
        for k in (-1, 1):
            linie(mk, GB, st, k * 3.55, .10, a, a + n * 5.8, .5, .5)
            for i in range(n + 1):
                q = a + i * 5.8
                auflegen(mk, GB, LineString([st.xy(q, k * 3.6), st.xy(q, k * 5.35)]).buffer(.05, cap_style="flat"), "markierung")
                if i < n:
                    PARK.append((st, q + 2.9, k * 4.55, 0 if k < 0 else math.pi))
n = int((E.L - 50) / 5.8)
for i in range(n + 1):
    q = 24 + i * 5.8
    if abs(q - E.s_bei(220, 360)) < 16:
        continue
    auflegen(mk, GB, LineString([E.xy(q, -1.65), E.xy(q, -3.35)]).buffer(.05, cap_style="flat"), "markierung")
    if i < n and abs(q + 5.8 - E.s_bei(220, 360)) >= 16:
        linie(mk, GB, E, -1.6, .10, q, q + 5.8, .5, .5)
        PARK.append((E, q + 2.9, -2.65, 0))
for st, s, w in ZEBRA:
    rechts = -3.7 if st is E else -w
    links = 2.0 if st is E else w
    for o in np.arange(rechts + .45, links - .6, 1.0):
        auflegen(mk, GB, LineString([st.xy(s - 1.6, o + .25), st.xy(s + 1.6, o + .25)]).buffer(.25, cap_style="flat"), "markierung")
# Halt- und Wartelinien an der Kreuzung und den Einmündungen
def wartelinie(st, s, o0, o1, voll=False):
    if voll:
        auflegen(mk, GB, LineString([st.xy(s, o0), st.xy(s, o1)]).buffer(.25, cap_style="flat"), "markierung")
    else:
        for o in np.arange(o0, o1 - .4, .75):
            auflegen(mk, GB, LineString([st.xy(s, o), st.xy(s, o + .5)]).buffer(.25, cap_style="flat"), "markierung")
wartelinie(Q, qx(400) - 14.3 - 6.4 + .3, -3.4, -.1)
wartelinie(Q, qx(400) + 14.3 + 6.4 - .3, .1, 3.4)
wartelinie(S, 4.5, .15, 3.6)
wartelinie(Q, 4.5, .15, 3.6)
wartelinie(E, E.L - 16.4, -1.5, 1.8)


def pfeil(st, s, off, arten, richtung=1, lang=5.0):
    """Richtungspfeile auf der Fahrbahn: g = geradeaus, r = rechts, l = links."""
    teile = [box(-.08, 0, .08, lang * .62)]
    if "g" in arten:
        teile += [box(-.08, 0, .08, lang * .72), Polygon([(-.38, lang * .68), (.38, lang * .68), (0, lang)])]
    for z, k in (("r", 1), ("l", -1)):
        if z in arten:
            h = lang * (.50 if "g" in arten else .62)
            teile += [LineString([(0, h * .55), (0, h * .8), (k * .16, h * .95), (k * .5, h)]).buffer(.09, cap_style="flat"), Polygon([(k * .48, h - .42), (k * .48, h + .42), (k * 1.0, h + .06)])]
    f = unary_union(teile).buffer(.004)
    w = float(st.winkel(s)) + (0 if richtung > 0 else math.pi) - math.pi / 2
    p = st.xy(s, off)
    auflegen(mk, GB if st is not A else GA, translate(rotate(f, w, origin=(0, 0), use_radians=True), *p), "markierung", feld=.8)


for s in (sy(205), sy(178)):
    pfeil(S, s, -1.75, "gr")
for s in (sy(292), sy(318)):
    pfeil(S, s, 1.75, "gl", -1)
for x in (30, 75):
    pfeil(E, x, .15, "g")
pfeil(E, E.L - 24, .15, "lr")
for x in (-560, -500):
    pfeil(A, ax(x), -15.85, "r", 1, 6)
for x in (190, 130):
    pfeil(A, ax(x), 15.85, "r", -1, 6)
sag("Markierungen")

# --- Gelände --------------------------------------------------------------------------------------------------------------
wege = cKDTree(np.concatenate([q.p[::8] for q in (A, L, S, Q, E, *RAMPEN.values())]))
STADT = box(205, 125, 640, 570)


def flussufer(P):
    s, o, _ = fluss.lot(P)
    d = np.abs(o + 3.0 * (rauschen(np.c_[s / 40, np.sign(o)], 5) - .5) * stufe(20, 60, np.abs(P[:, 1] - 250)) * stufe(20, 60, np.abs(P[:, 1])))
    return d


def grund(P):
    P = np.asarray(P, float)[:, :2]
    d = wege.query(P)[0]
    f = flussufer(P)
    huegel = 34 * rauschen(P / 420, 1) + 12 * rauschen(P / 150, 2) + 3 * rauschen(P / 45, 3)
    weit = np.hypot(P[:, 0] / 1.25, P[:, 1])
    z = -.35 + .5 * rauschen(P / 60, 4) + (huegel * .75 + 6 * stufe(700, 1300, weit)) * stufe(70, 420, d) * stufe(30, 260, f)
    z = z * 1.0 + 8 * stufe(850, 1600, weit) * stufe(30, 200, f)
    stadt = shapely.distance(STADT, shapely.points(P))
    z = z * stufe(0, 60, stadt) + (-.10) * (1 - stufe(0, 60, stadt))
    bett = np.interp(f, [0, 9, 13, 16, 27, 34], [-5.6, -5.2, -4.0, -3.0, -.5, 0])
    return np.where(f < 34, np.minimum(z, bett + .25 * rauschen(P / 3.0, 6)), z)


WASSER = -3.55
G = Gelaende(box(-1700, -1200, 1700, 1200), grund)
br_uf = AO.streifen(*UF, -16.5, 16.5)
br_fb = AO.streifen(*FB, -16.5, 16.5)
br_lb = LS.streifen(*LB)
br_bb = QS.streifen(BB0 - .5, BB0 + 49.9, -5.6, 5.6)
SW = 3.5 + 2.4  # Innenkante der Trogwände
TROG = (sy(-86), sy(86))
trog = SS.streifen(*TROG, -SW - .46, SW + .46)
grund_a = GA.flaeche.difference(unary_union([br_uf, br_fb]).buffer(.01))
grund_b = FB_FL.difference(unary_union([br_lb, br_bb]).buffer(.01))
G.loch(grund_a)
G.loch(grund_b)
G.loch(trog)
frei_b = unary_union([trog.buffer(.6), br_lb.buffer(.3), br_bb.buffer(.6)])
G.rand(grund_a, lambda q: zA(q), unary_union([br_fb.buffer(.3), trog.buffer(.2)]))
geh_b = GEH.buffer(.1)
G.rand(grund_b, lambda q: zB(q) + bord(q) * shapely.intersects_xy(geh_b, q[:, 0], q[:, 1]), frei_b)


def vor_widerlager(achse, s, k, a, b, tief, kappe=1.75):
    """Geländehöhe vor der Widerlagerwand, dazu das Loch für die Wand."""
    p = np.array([achse.bei(s + k * .8, o, -tief) for o in np.arange(a - kappe - 1.6, b + kappe + 1.61, 1.0)])
    G.punkte(p)
    st = achse.zwischen(*sorted((s + k * .75, s - k * .03)))
    w = Polygon(np.r_[achse.xy(st, a - kappe + .3), achse.xy(st, b + kappe - .3)[::-1]])
    return w


for r, k in ((LB[0], 1), (LB[1], -1)):
    vor_widerlager(L, r, k, -4.0, 4.0, 1.15 + .95)
for r, k in ((FB[0], 1), (FB[1], -1)):
    vor_widerlager(A, r, k, -16.5, 16.5, 2.62 + .9)
# Pflasterflächen unter den Brücken
pfl = unary_union([LS.streifen(LB[0] + .8, ly(-18.7), -6.2, 6.2), LS.streifen(ly(18.7), LB[1] - .8, -6.2, 6.2)])
rand_pfl = [np.array(g.exterior.segmentize(2.0).coords)[:, :2] for g in pfl.geoms]
G.netz(linien=rand_pfl)
sag("Gelände", len(G.f), "Höhe", G.v[:, 2].min().round(1), G.v[:, 2].max().round(1))
cv = np.zeros((len(G.v), 4))
strassen_rand = shapely.boundary(unary_union(G.loecher))
d = shapely.distance(strassen_rand, shapely.points(G.v[:, :2]))
d = np.where(shapely.contains_xy(trog.buffer(1.0), G.v[:, 0], G.v[:, 1]), 9, d)
cv[:, 0] = np.clip(d / 8, 0, 1)
cv[:, 1] = np.clip((G.v[:, 2] - WASSER) / 6, 0, 1) * (flussufer(G.v[:, :2]) < 60) + 1.0 * (flussufer(G.v[:, :2]) >= 60)
wald = stufe(.50, .58, rauschen(G.v[:, :2] / 190, 7) * .75 + rauschen(G.v[:, :2] / 60, 8) * .25 + .16 * stufe(500, 1100, np.hypot(G.v[:, 0], G.v[:, 1])))
cv[:, 2] = wald
cv[:, 3] = 1
n = ecknormalen(G.v, G.f)
mitte = G.v[G.f].mean(1)
istp = shapely.contains_xy(pfl, mitte[:, 0], mitte[:, 1])
netz["gelaende"].add("gelaende", G.v, G.f[~istp], n, G.v[:, :2], cv)
netz["gelaende"].add("boeschungspflaster", G.v, G.f[istp], n, G.v[:, :2])
gel_baum = shapely.STRtree(shapely.polygons(G.v[G.f][:, :, :2]))


def boden(P):
    """Höhe des Geländes oder der befestigten Fläche."""
    P = np.asarray(P, float).reshape(-1, np.shape(P)[-1])[:, :2]
    z = G.hoehe(P)
    i, t = gel_baum.query(shapely.points(P), predicate="intersects")
    a, b, c = (G.v[G.f[t, k]] for k in range(3))
    p = P[i]
    d = (b[:, 0] - a[:, 0]) * (c[:, 1] - a[:, 1]) - (c[:, 0] - a[:, 0]) * (b[:, 1] - a[:, 1])
    u = ((p[:, 0] - a[:, 0]) * (c[:, 1] - a[:, 1]) - (c[:, 0] - a[:, 0]) * (p[:, 1] - a[:, 1])) / d
    w = ((b[:, 0] - a[:, 0]) * (p[:, 1] - a[:, 1]) - (p[:, 0] - a[:, 0]) * (b[:, 1] - a[:, 1])) / d
    z[i] = a[:, 2] + u * (b[:, 2] - a[:, 2]) + w * (c[:, 2] - a[:, 2])
    return z


s = np.arange(0, fluss.L, 12.0)
q = [np.c_[fluss.xy(s, o), np.full(len(s), WASSER)] for o in (17.0, -17.0)]
netz["gelaende"].zug(np.stack(q[::-1], 1), "flusswasser")

# --- Brücken ----------------------------------------------------------------------------------------------------------------
m = Muster()
br.vorlagen(m)
bn = netz["bruecken"]
# 1 Landstraße über die Autobahn: vier Felder, Stützen im Mittelstreifen und neben den Fahrbahnen
u = br.balkenbruecke(bn, m, L, *LB, -4.0, 4.0, [ly(-18.6), ly(0), ly(18.6)], boden, 1.15, 2)
for r, k in ((LB[0], 1), (LB[1], -1)):
    br.widerlager(bn, L, r, k, -4.0, 4.0, u, G.hoehe)
for r, k, o in ((LB[0], 1, 6.75), (LB[1], -1, -6.75)):
    a, b = L.xy(r - k * 1.5, o), L.xy(r + k * 10.4, o)
    br.boeschungstreppe(bn, m, (*a, float(boden(a)[0]) + .05), (*b, float(boden(b)[0]) + .05))
# 2 Autobahn über den Fluss: je Richtung ein stählerner Überbau
for a, b in ((-16.5, -2.0), (2.0, 16.5)):
    u = br.balkenbruecke(bn, m, A, *FB, a, b, [ax(667), ax(727)], boden, 1.6, 2, True, "scheibe", kappe=1.6)
for r, k in ((FB[0], 1), (FB[1], -1)):
    br.widerlager(bn, A, r, k, -16.5, 16.5, u, G.hoehe)
    for a, b in ((-2.0, 2.0),):
        br.zug(bn, A, np.sort(np.array([r, r - k * .55])), [(a, .10), (b, .10), (b, -3), (a, -3)], BETON)
# 3 Unterführung: Rahmen je Fahrtrichtung, dazwischen ein Lichtschlitz
for a, b in ((-16.5, -2.0), (2.0, 16.5)):
    br.rahmendecke(bn, m, A, *UF, a, b, .95, 1.1)
zs, za_ = lambda s: S.z(s), lambda P: zA(P)
print("Durchfahrt", min(float(A.z(ax(400))) - .95 - float(S.z(q)) for q in np.linspace(sy(-17), sy(17), 9)))
for k in (-1, 1):
    def krone(s, k=k):
        P = S.xy(s, k * (SW + 1.2))
        z = G.hoehe(P) + .10
        y = S.xy(s)[:, 1]
        decke = np.array([float(A.z(ax(400)))]) - .95
        unter = (np.abs(y) < 17.7)
        return np.where(unter, decke - .14, np.maximum(z, S.z(s) + .16))
    fuss = lambda s: S.z(s) - .5
    grenzen = [TROG[0], sy(-17.7), sy(-.9), sy(.9), sy(17.7), TROG[1]]
    br.trogwand(bn, S, TROG[0], sy(-17.7), k * SW, k, krone, fuss)
    br.trogwand(bn, S, sy(17.7), TROG[1], k * SW, k, krone, fuss)
    s = S.zwischen(sy(-17.7), sy(17.7), 2.0)
    d0 = float(A.z(ax(400))) - .95 - S.z(s)
    br.zug(bn, S, s, [(k * SW, -.5), (k * SW, d0), (k * (SW + .75), d0), (k * (SW + .75), -.5)], BETON)
    # Geländer auf der Trogwand, wo es tief genug hinuntergeht
    for q0, q1 in ((sy(-56), sy(-19.2)), (sy(19.2), sy(56))):
        n = int((q1 - q0) / 2)
        for i in range(n):
            q = q0 + (i + .5) * (q1 - q0) / n
            p = S.xy(q, k * (SW + .23))
            z = krone(np.array([q - 1, q, q + 1]))
            if z[1] - S.z(q) > .9:
                m.setze("gelaender", (*p, z[1] + .16), float(S.winkel(q)), math.atan2(z[2] - z[0], 2))
    for y in np.arange(-14.5, 15, 5.8):
        if abs(y) > 1.5:
            m.setze("tunnelleuchte", (*S.xy(sy(y), k * (SW - .07)), float(A.z(ax(400))) - .95 - .32), float(S.winkel(sy(y))) + (math.pi if k > 0 else 0))
# 4 Steinbogenbrücke der Stadtstraße
b0, b1 = br.bogenbruecke(bn, Q, BB0, 3, 15.0, 2.2, -5.56, 5.56, -2.55, [3.0, 3.6, 3.0], -4.6, 1.05)
sag("Brücken")

# --- Ausstattung ----------------------------------------------------------------------------------------------------------------
au = netz["ausstattung"]
fb_luft = unary_union([LS.streifen(LB[0], LB[1], -6, 6)])
schutz = []
for a, b in luecken(20, A.L - 20, [(UF[0] - .3, UF[1] + .3), (FB[0] - .3, FB[1] + .3), (ax(-181.2), ax(-178.8))]):
    br.schutzwand(au, A, a, b, 0, 0, lambda p: boden(p) + .02)
    m.reihe("wandreflektor", A, a, b, 0, 50, .90, math.pi / 2, hoehe=boden)
for k in (-1, 1):  # Mittelpfeiler der Landstraßenbrücke zusätzlich mit Stahlplanke
    br.leitplanke(au, m, A, ax(-212), ax(-148), k * 1.05, k, 0, boden)
for k in (-1, 1):
    ab, auf = (x_ab, x_auf) if k < 0 else (x_auf, x_ab)
    r = sorted([ab, auf])
    auf_grenze = [(ax(r[0][0] - 62), ax(r[0][1] + 34)), (ax(r[1][0] - 34), ax(r[1][1] + 62)), (UF[0], UF[1]), (FB[0], FB[1])]
    for a, b in luecken(30, A.L - 30, auf_grenze):
        an_bruecke = lambda q: min(abs(q - t) for t in (*UF, *FB)) < 1
        br.leitplanke(au, m, A, a, b, k * 17.15, -k, 0, boden, (not an_bruecke(a), not an_bruecke(b)))
for q in RAMPEN.values():  # Außenseite der Rampen
    ab = q is RAMPEN["ab_sued"] or q is RAMPEN["ab_nord"]
    s0, s1 = (8, q.L - 16) if ab else (16, q.L - 8)
    br.leitplanke(au, m, q, s0, s1, -3.6, 1, 0, boden)
    m.reihe("leitpfosten", q, 70 if ab else 20, q.L - (20 if ab else 70), 3.7, 25, 0, 0, hoehe=boden)
for k in (-1, 1):  # Landstraße: Planke auf dem Damm, sonst Leitpfosten
    for a, b in ((ly(-79), LB[0]), (LB[1], ly(79))):
        br.leitplanke(au, m, L, a, b, k * 4.62, -k, 0, boden, (a != LB[1], b != LB[0]))
    for a, b in luecken(10, L.L - 10, [(ly(-120), ly(120)), (ly(-330) - 14, ly(-330) + 14), (ly(250) - 14, ly(250) + 14)]):
        m.reihe("leitpfosten", L, a, b, k * 4.75, 25, 0, 0 if k < 0 else math.pi, hoehe=boden)
    m.reihe("leitpfosten", S, 20, sy(-125), k * 4.75, 25, 0, 0 if k < 0 else math.pi, hoehe=boden)
    for a, b in ((22, qx(160)), (qx(800), Q.L - 10)):
        m.reihe("leitpfosten", Q, a, b, k * 4.75, 25, 0, 0 if k < 0 else math.pi, hoehe=boden)
for s in np.arange(60, A.L - 60, 50.0):
    for k in (-1, 1):
        p = A.xy(s, k * 17.75)
        if min(r_.lot(p)[2] + max(0, abs(r_.lot(p)[1]) - 3.3) for r_ in RAMPEN.values()) > 1.0 and not (UF[0] - 3 < s < UF[1] + 3 or FB[0] - 3 < s < FB[1] + 3):
            m.setze("leitpfosten", (*p, float(boden(p)[0])), float(A.winkel(s)) + (0 if k < 0 else math.pi))
# Lärmschutz zwischen Autobahn und Stadt, über Brücken durchsichtig
def lsw_boden(p):
    s, o, _ = A.lot(p)
    innen = ((s > UF[0]) & (s < UF[1])) | ((s > FB[0]) & (s < FB[1]))
    return np.where(innen, A.z(s) + .1, boden(p))
br.laermschutz(au, A, ax(310), UF[0] - .15, 19.4, boden, 4.0)
br.laermschutz(au, A, UF[1] + .15, ax(628), 19.4, boden, 4.0)
for x, k in ((-900, -1), (-330, -1), (480, -1), (1000, -1), (-900, 1), (-20 + 380, 1), (900, 1)):
    p = A.xy(ax(x), k * 18.6)
    m.setze("notruf", (*p, float(boden(p)[0])), float(A.winkel(ax(x))) + (math.pi if k < 0 else 0) + math.pi)
for n, q in RAMPEN.items():
    if n.startswith("ab"):
        s = [s for s in np.arange(0, q.L, 1.0) if GA.flaeche.contains(Point(q.xy(s, 3.4))) and abs(q.xy(s, 1.95)[1]) > 14.3][-1] + 2.5
        p = (q.xy(s, 3.6) + A.xy(A.s_bei(*q.xy(s, 3.6)), (-1 if "sued" in n else 1) * 16.9)) / 2
        m.setze("nasenpoller", (*p, float(boden(p)[0])), 0)
        NASE = {**globals().get("NASE", {}), n: (p, float(boden(p)[0]))}
# Straßenabläufe im Rinnenpflaster
for l in kanten:
    for t in np.arange(9, l.length - 4, 22):
        p, p2 = np.array(l.interpolate(t).coords[0][:2]), np.array(l.interpolate(t + .1).coords[0][:2])
        d_ = unit(p2 - p)
        nn_ = np.array([-d_[1], d_[0]])
        if GEH.buffer(.02).contains(Point(p + nn_ * .2)):
            nn_ = -nn_
        q = p + nn_ * .19
        if cKDTree(furt).query(q)[0] > 4 and shapely.distance(br_bb, Point(q)) > 1:
            m.setze("ablauf", (*q, float(zB(q[None])[0]) + .004), math.atan2(d_[1], d_[0]),
                    math.atan2(float(np.diff(zB(np.array([q - d_ * .5, q + d_ * .5])))[0]), 1.0))  # mit der Fahrbahn geneigt

# --- Schilder -------------------------------------------------------------------------------------------------------------------------
sn = netz["ausstattung"]
kreis = lambda r: Point(0, 0).buffer(r, quad_segs=12)
dreieck = Polygon([(-.45, .39), (.45, .39), (0, -.39)]).buffer(-.05).buffer(.05)
gefahr = Polygon([(-.45, -.39), (.45, -.39), (0, .39)]).buffer(-.05).buffer(.05)
raute = Polygon([(0, .42), (.42, 0), (0, -.42), (-.42, 0)]).buffer(-.04).buffer(.04)
K = lambda n: (n, .6, .6, kreis(.3))
VF, VS = ("vorfahrt_achten", .9, .78, dreieck), ("vorfahrtstrasse", .84, .84, raute)


def steh(st, s, off, vor, tafeln, hoehe=2.2, dreh=0.0):
    """Schild neben der Straße. vor = +1: gilt in Laufrichtung, -1: für den Gegenverkehr."""
    p = st.xy(s, off)
    w = float(st.winkel(s)) + (0 if vor > 0 else math.pi) + dreh
    if shapely.intersects_xy(geh_b, *p):
        z = float(zB(p[None])[0]) + .13
    else:
        z = float(boden(p)[0])
    br.schild(sn, p[0], p[1], z, w, tafeln, hoehe)


for k, x_ab_, vor in ((-1, -430, 1), (1, 70, -1)):
    d_ = -vor
    br.schilderbruecke(sn, A, ax(x_ab_ + d_ * 270), k * 1.25, k * 19.0, float(A.winkel(ax(0))) + (0 if vor > 0 else math.pi),
                       [("a_gerade_" + ("o" if k < 0 else "w"), k * 6.3, 6.6, 3.0), ("a_ausfahrt", k * 13.6, 6.2, 3.0)], boden)
    steh(A, ax(x_ab_ + d_ * 640), k * 20.4, vor, [("a_vorweg", 4.2, 3.4, None)], 1.9)
    for w, t in ((300, "bake3"), (200, "bake2"), (100, "bake1")):
        steh(A, ax(x_ab_ + d_ * (210 + w)), k * 18.4, vor, [(t, .32, 1.05, None)], .55)
    n = "ab_sued" if k < 0 else "ab_nord"
    p, z = NASE[n]
    p = p + np.array([vor * 5.0, k * .4])
    br.schild(sn, *p, float(boden(p)[0]), float(A.winkel(ax(0))) + (0 if vor > 0 else math.pi), [("ausfahrt", 2.6, 1.15, None)], 1.5)
    steh(A, ax(330 if k < 0 else -760), k * 18.6, vor, [("tempo130", .9, .9, kreis(.45))], 2.0)
    steh(A, ax(520 if k < 0 else -900), k * 20.4, vor, [("a_entfernung_" + ("o" if k < 0 else "w"), 3.6, 3.0, None)], 1.9)
for n, q in RAMPEN.items():
    if n.startswith("ab"):
        steh(q, q.L - 9, -3.9, 1, [VF])
        steh(q, q.L - 100, -4.6, 1, [K("tempo60")])
    else:
        steh(q, 14, -4.4, 1, [("autobahn", .9, .9, None)], 2.0)
        steh(q, 11, 4.2, -1, [K("einfahrt_verboten")])
for y, vor in ((-95, 1), (95, 1), (-95, -1), (95, -1)):  # gelbe Wegweiser vor den Rampen
    steh(L, ly(y) - vor * 34, -vor * 6.2, vor, [("l_wegweiser_%s_%s" % ("n" if vor > 0 else "s", "r" if y * vor < 0 else "l"), 2.5, 1.9, None)], 1.6)
steh(L, ly(-330) - 40, -6.0, 1, [("l_stadt_rechts", 2.5, 1.3, None)], 1.6)
steh(L, ly(250) + 40, 6.0, -1, [("l_stadt_links", 2.5, 1.3, None)], 1.6)
for y, vor in ((-440, 1), (-240, 1), (340, -1), (180, -1)):
    steh(L, ly(y), -vor * 5.3, vor, [VS])
steh(L, 420, -5.4, 1, [K("tempo80")])
steh(L, L.L - 420, 5.4, -1, [K("tempo80")])
steh(S, 11, 4.9, -1, [VF])
steh(Q, 11, 4.9, -1, [VF])
steh(S, sy(-112), -6.2, 1, [K("hoehe"), K("tempo50")])
steh(S, sy(112), 6.2, -1, [K("hoehe")])
GV = lambda n: (n, .6, .6, None)
for st, s in ((S, sy(150)), (S, sy(232)), (S, sy(268)), (Q, qx(382)), (Q, qx(418))):
    w = 3.5 if s == sy(150) else 5.7
    steh(st, s - 2.4, -w - .5, 1, [GV("fussgaenger")])
    steh(st, s + 2.4, w + .5, -1, [GV("fussgaenger")])
steh(Q, qx(400) - 21.5, -6.3, 1, [VF])
steh(Q, qx(400) + 21.5, 6.3, -1, [VF])
steh(S, sy(222), -6.3, 1, [VS])
steh(S, sy(278), 6.3, -1, [VS])
steh(E, 10.6, -4.2, 1, [("einbahn", .9, .32, None), K("tempo30")])
steh(E, 10.6, 2.5, 1, [("einbahn", .9, .32, None)])
steh(E, E.L - 10.6, 2.5, -1, [K("einfahrt_verboten")])
steh(E, E.L - 10.6, -4.2, -1, [K("einfahrt_verboten")])
steh(E, E.L - 17.5, -4.2, 1, [VF])
steh(E, 40, -4.1, 1, [("parken", .6, .6, None)])
steh(S, sy(182), -6.3, 1, [("parken", .6, .6, None)])
steh(Q, qx(806), 5.2, -1, [K("tempo50")])
steh(S, sy(-118), 6.2, -1, [("l_autobahn", 2.2, .8, None)], 1.7)
for st, s, w, vor in ((S, sy(138), 6.4, 1), (Q, qx(160), 6.4, 1), (Q, qx(646), 6.4, -1)):  # Ortstafel am Stadtrand, gegenüber das Ortsende
    steh(st, s, -vor * w, vor, [("ortstafel", 2.4, 1.0, None)], 1.9)
    steh(st, s, vor * w, -vor, [("ortsende", 2.4, 1.0, None)], 1.9)
sag("Ausstattung")

# --- Daten für Godot: Häuser, Bäume, Autos, Laternen, Fahrwege --------------------------------------------------------------------------
HAUSDATEN = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "../assets/haus/strasse.json")))
haus = {d["name"]: d["W"] for d in HAUSDATEN}
namen = list(haus)
haeuser, belegt = [], []


def zeile(p0, p1, erste=0):
    """Häuserzeile mit der Front auf der Linie p0-p1; Häuser stehen links davon (in Blickrichtung p0 nach p1)."""
    p0, p1 = np.array(p0, float), np.array(p1, float)
    L_, d_ = np.linalg.norm(p1 - p0), unit(p1 - p0)
    r = np.random.default_rng(erste * 17 + 3)
    beste, rest = [], 1e9
    for _ in range(1500):  # die Auswahl nehmen, die die Zeile am besten füllt
        x, reihe = 0.0, []
        while True:
            wahl = [n for n in namen if x + haus[n] <= L_ + .01 and n not in reihe[-5:]]
            if not wahl:
                break
            reihe.append(wahl[r.integers(len(wahl))])
            x += haus[reihe[-1]]
        if L_ - x < rest:
            beste, rest = reihe, L_ - x
    x = 0.0
    for n in beste:
        q = p0 + d_ * x
        haeuser.append([n, *q.round(3).tolist(), 0.0, round(math.atan2(d_[1], d_[0]), 5)])
        nn_ = np.array([-d_[1], d_[0]])
        belegt.append(Polygon([q, q + d_ * haus[n], q + d_ * haus[n] + nn_ * 13, q + nn_ * 13]))
        x += haus[n] + rest / len(beste) * (rest < .4)


FS, FQ = 5.7 + 3.0, 5.7 + 3.0
EN, ES_, EW, EO = 360 + 3.7 + 2.5, 360 - 2.0 - 2.5, 220 - 3.7 - 2.5, 220 + 2.0 + 2.5
AN = 2.95  # an Straßenecken enden beide Zeilen so weit vor der Ecke, dort steht ein Eckbau mit abgeschrägter Ecke
zeile((EO + AN, 250 + FQ), (400 - FS - AN, 250 + FQ), 1)    # Nordseite der Querstraße, westlicher Block
zeile((400 - FS, 250 + FQ + AN), (400 - FS, ES_ - AN), 2)
zeile((400 - FS - AN, ES_), (EO + AN, ES_), 3)
zeile((EO, ES_ - AN), (EO, 250 + FQ + AN), 4)
zeile((400 + FS + AN, 250 + FQ), (606, 250 + FQ), 5)        # östlicher Block
zeile((400 + FS, 552), (400 + FS, 250 + FQ + AN), 6)
zeile((400 - FS - AN, 250 - FQ), (186, 250 - FQ), 7)        # Südseite
zeile((606, 250 - FQ), (400 + FS + AN, 250 - FQ), 8)
zeile((400 + FS, 250 - FQ - AN), (400 + FS, 156), 9)
zeile((400 - FS, 156), (400 - FS, 250 - FQ - AN), 10)
zeile((EW, EN), (400 - FS - AN, EN), 11)                    # Nordseite der Einbahnstraße
zeile((400 - FS, EN + AN), (400 - FS, 552), 12)
zeile((EW, 250 + FQ + AN), (EW, EN - .1), 13)
zeile((186, 250 + FQ), (EW - AN, 250 + FQ), 15)
ECKEN = [((400 - FS, 250 + FQ), (-1, 1)), ((400 - FS, ES_), (-1, -1)), ((EO, ES_), (1, -1)), ((EO, 250 + FQ), (1, 1)), ((400 + FS, 250 + FQ), (1, 1)),
         ((400 - FS, 250 - FQ), (-1, -1)), ((400 + FS, 250 - FQ), (1, -1)), ((400 - FS, EN), (-1, 1)), ((EW, 250 + FQ), (-1, 1))]
zeile((384, 562), (418, 562), 14)
HAUS = unary_union(belegt)
for h_ in haeuser:  # Türschwelle auf Höhe des Gehwegs, Boden hinter den Schaufenstern
    d_ = np.array([math.cos(h_[4]), math.sin(h_[4])])
    h_[3] = round(float(zB(np.array(h_[1:3]) + d_ * np.linspace(0, haus[h_[0]], 4)[:, None]).max()) + .15, 3)
    au.kasten((.15, .12, -.4), (haus[h_[0]] - .15, 11.4, .0), "boden_laden", 0, lage((*h_[1:4],), h_[4]))
for i_, ((ex, ey), (dx, dy)) in enumerate(ECKEN):  # Höhe nach den beiden Nachbarhäusern
    nahe = sorted(haeuser, key=lambda h_: min(math.hypot(h_[1] + k * haus[h_[0]] * math.cos(h_[4]) - ex, h_[2] + k * haus[h_[0]] * math.sin(h_[4]) - ey) for k in (0, 1)))[:2]
    d_ = [next(d for d in HAUSDATEN if d["name"] == h_[0]) for h_ in nahe]
    z_ = float(zB(np.array([[ex, ey]]))[0]) + .15
    au.nimm(rueck.eckbau(AN, d_, i_), np.array([[dx, 0, 0, ex], [0, dy, 0, ey], [0, 0, 1, z_], [0, 0, 0, 1]], float))
    HAUS = HAUS.union(box(min(ex, ex + dx * 4), min(ey, ey + dy * 4), max(ex, ex + dx * 4), max(ey, ey + dy * 4)))
sag("Häuser", len(haeuser), "Höhe", min(h_[3] for h_ in haeuser), max(h_[3] for h_ in haeuser))

# Gärten hinter den Häusern: Ziegelmauer ringsum und zwischen den Grundstücken, Terrasse, Schuppen
BELAG = FB_FL
GARTEN = HAUS.buffer(15, join_style="mitre", cap_style="square").buffer(-6, join_style="mitre").buffer(6, join_style="mitre").difference(unary_union([HAUS.buffer(.02), BELAG.buffer(2.5)])).buffer(-.8).buffer(.8)
GARTEN = unary_union([q for q in (GARTEN.geoms if hasattr(GARTEN, "geoms") else [GARTEN]) if q.area > 60])


def mauer(p0, p1, hoch=1.75):
    """Ziegelmauer mit Abdeckplatte in Stücken von rund 3 m, folgt dem Gelände."""
    L_ = float(np.linalg.norm(np.subtract(p1, p0)))
    n_ = max(1, round(L_ / 3.0))
    if L_ < .8:
        return
    P = np.linspace(p0, p1, n_ + 1)
    z_ = boden(P)
    w_ = math.atan2(p1[1] - p0[1], p1[0] - p0[0])
    for i in range(n_):
        l_ = L_ / n_
        M = lage((*P[i], float(max(z_[i], z_[i + 1]))), w_)
        au.kasten((0, -.12, -.6), (l_, .12, hoch), "ziegel_rot", 0, M)
        au.kasten((-.02, -.17, hoch), (l_ + .02, .17, hoch + .07), "stein_werk", .012, M)
        if i % 2 == 0:
            au.kasten((-.17, -.17, -.6), (.17, .17, hoch + .02), "ziegel_rot", 0, M)
            au.kasten((-.21, -.21, hoch + .02), (.21, .21, hoch + .12), "stein_werk", .02, M)


gartenbaum = []
for g_ in GARTEN.geoms if hasattr(GARTEN, "geoms") else [GARTEN]:
    for ring in [g_.exterior] + list(g_.interiors):
        c_ = np.array(shapely.simplify(ring, .3).coords)
        for a_, b_ in zip(c_[:-1], c_[1:]):
            if HAUS.distance(LineString([a_, b_]).interpolate(.5, normalized=True)) > .5:
                mauer(a_, b_)
gr = np.random.default_rng(77)
for i_, h_ in enumerate(haeuser):
    q, w_, b_ = np.array(h_[1:3]), h_[4], haus[h_[0]]
    d_, nn_ = np.array([math.cos(w_), math.sin(w_)]), np.array([-math.sin(w_), math.cos(w_)])
    ecke, tief = q + nn_ * 13.05, 13.5
    trenn = LineString([ecke - nn_ * 1.4, ecke + nn_ * tief]).intersection(GARTEN)
    if trenn.geom_type == "LineString" and trenn.length > 5:
        c_ = np.array(trenn.coords)
        c_[0] = ecke - nn_ * 1.4
        mauer(c_[0], c_[-1], 1.5)
    feld_ = Polygon([ecke + d_ * .6, ecke + d_ * (b_ - .6), ecke + d_ * (b_ - .6) + nn_ * 9.5, ecke + d_ * .6 + nn_ * 9.5])
    if GARTEN.buffer(.1).contains(feld_):
        z_ = float(boden((ecke + nn_ * 2)[None])[0])
        au.kasten((.5, -1.45, -.4), (b_ - .5, 2.4, .06), "gehwegplatten", .01, lage((*ecke, z_), w_))
        if gr.random() < .4:  # Schuppen
            M = lage((*(ecke + nn_ * 7.4 + d_ * .7), float(boden((ecke + nn_ * 10)[None])[0])), w_)
            au.kasten((0, 0, -.3), (2.6, 2.1, 2.1), "bretter", 0, M)
            au.kasten((-.15, -.2, 2.1), (2.75, 2.3, 2.17), "bitumen", 0, M)
            au.kasten((.85, -.04, .02), (1.75, .02, 1.95), "lack_petrol", .01, M)
        gartenbaum.append((ecke + nn_ * gr.uniform(5.0, 7.0) + d_ * b_ * gr.uniform(.4, .75), gr.uniform(.5, .78)))
        for k_ in range(3):
            gartenbaum.append((ecke + nn_ * gr.uniform(3.6, 9.0) + d_ * (b_ - 1.1 if k_ % 2 else 1.1), -gr.uniform(.45, .75)))

frei = unary_union([GA.flaeche.buffer(5), FB_FL.buffer(2.2), trog.buffer(3), HAUS.buffer(3), br_fb.buffer(6)])
baeume = []  # [Art, x, y, z, Drehung, Größe]


def baum(art, p, groesse, tief=.05):
    baeume.append([art, round(float(p[0]), 2), round(float(p[1]), 2), round(float(boden(np.array(p)[None])[0]) - tief, 2), round(float(rng.random() * 360), 1), round(float(groesse), 3)])


for a, b, off in ((20, ly(-215), 8.5), (ly(215), L.L - 20, 8.5)):  # lockere Allee an der Landstraße
    for s in np.arange(a, b, 17.0):
        for k in (-1, 1):
            p = L.xy(s + rng.uniform(-1.5, 1.5), k * (off + rng.uniform(0, .8)))
            if rng.random() < .8 and not shapely.intersects_xy(frei.buffer(2), *p):
                baum(("linde_strasse_a", "linde_strasse_b", "ahorn_strasse_a")[rng.integers(3)], p, rng.uniform(.95, 1.3))
for s in np.arange(30, qx(160), 14.0):
    for k in (-1, 1):
        baum(("ahorn_strasse_a", "ahorn_strasse_b")[rng.integers(2)], Q.xy(s, k * 8.0), rng.uniform(.9, 1.15))
strassenbaeume = []
for st, s, off in [(S, sy(y), k * 7.4) for y in (186, 204, 298, 322, 392, 416, 440, 464, 488, 512, 536) for k in (-1, 1)] + [(Q, qx(x), k * 7.4) for x in (246, 268, 290, 312, 334, 356, 446, 470, 494, 518, 542, 566, 590) for k in (-1, 1)]:
    p = st.xy(s, off)
    if min(np.linalg.norm(p - f_) for f_ in furt) > 5:
        strassenbaeume.append([("linde_strasse_a", "linde_strasse_b")[rng.integers(2)], *p.round(2).tolist(), round(float(zB(p[None])[0]) + .12, 3), round(float(rng.random() * 360)), round(float(rng.uniform(.82, .98)), 2)])
        au.kasten((p[0] - .75, p[1] - .75, float(zB(p[None])[0]) + .05), (p[0] + .75, p[1] + .75, float(zB(p[None])[0]) + .142), "baumscheibe", .004)
# Wald: dichte Flächen auf den Hügeln, Gehölze an Böschungen und am Ufer
g = np.stack(np.meshgrid(np.arange(-1690, 1690, 10.0), np.arange(-1190, 1190, 10.0)), -1).reshape(-1, 2) + rng.uniform(-4.2, 4.2, (len(np.arange(-1690, 1690, 10.0)) * len(np.arange(-1190, 1190, 10.0)), 2))
dichte = rauschen(g / 190, 7) * .75 + rauschen(g / 60, 8) * .25 + .16 * stufe(500, 1100, np.hypot(g[:, 0], g[:, 1]))
dw = shapely.distance(unary_union([frei, STADT]), shapely.points(g))
ok = (rng.random(len(g)) < stufe(.50, .58, dichte) * .86) & (dw > 14) & (flussufer(g) > 22)
wald_p = g[ok]
z = np.concatenate([boden(q) for q in np.array_split(wald_p, 12)])
WALD = [[int(rng.integers(4)), round(float(x), 1), round(float(y), 1), round(float(h) - .1, 2), round(float(rng.random() * 6.28), 2), round(float(rng.uniform(.8, 1.35)), 2)] for (x, y), h in zip(wald_p, z)]
straeucher = []
for kante_, abst in ((GA.flaeche, (9, 26)), (GB.flaeche.difference(box(180, 120, 640, 600)), (7, 16))):
    for l in [x.exterior for x in (kante_.geoms if hasattr(kante_, "geoms") else [kante_])]:
        for t in np.arange(0, l.length, 7.0):
            p = np.array(l.interpolate(t + rng.uniform(-3, 3)).coords[0][:2]) + rng.uniform(-1, 1, 2) * abst[1]
            if rauschen(p[None] / 45, 12)[0] > .52 and shapely.distance(frei, Point(p)) > abst[0] - 5 and abs(p[0]) < 1000 and flussufer(p[None])[0] > 19:
                straeucher.append([("hasel", "hartriegel", "hasel")[rng.integers(3)], *p.round(2).tolist(), round(float(boden(p[None])[0]) - .08, 2), round(float(rng.random() * 360)), round(float(rng.uniform(.8, 1.5)), 2)])
for s in np.arange(300, fluss.L - 300, 9.0):  # Ufergehölz
    for k in (-1, 1):
        p = fluss.xy(s, k * rng.uniform(21, 32))
        if rauschen(np.array([[s / 50, k * 3.3]]), 9)[0] > .45 and shapely.distance(unary_union([frei, br_fb, br_bb]), Point(p)) > 9:
            straeucher.append([("hasel", "hartriegel")[rng.integers(2)], *p.round(2).tolist(), round(float(boden(p[None])[0]) - .1, 2), round(float(rng.random() * 360)), round(float(rng.uniform(.9, 1.7)), 2)])
for x_ in np.arange(240, 385, 12.0):  # Park im Innenhof des westlichen Blocks
    for y_ in np.arange(275, 345, 12.0):
        p = np.array([x_, y_]) + rng.uniform(-4, 4, 2)
        if rng.random() < .55 and shapely.distance(unary_union([HAUS, GARTEN]), Point(p)) > 3.5:
            gartenbaum.append((p, rng.uniform(.8, 1.15)))
for p, g_ in gartenbaum:
    if g_ > 0:
        baum(("ahorn_strasse_b", "linde_strasse_a", "ahorn_strasse_a")[rng.integers(3)], p, g_)
    else:
        straeucher.append([("hasel", "hartriegel")[rng.integers(2)], *p.round(2).tolist(), round(float(boden(p[None])[0]) - .05, 2), round(float(rng.random() * 360)), round(float(-g_), 2)])
sag("Bäume", len(baeume), "Wald", len(WALD), "Sträucher", len(straeucher))

autos = []
LANG = {"bmw_e30": 4.4, "skoda_octavia": 4.9, "mercedes_sprinter": 6.9}
for st, s, o, dreh in PARK:
    if rng.random() < .62:
        p = st.xy(s, o)
        art = ("bmw_e30", "skoda_octavia", "skoda_octavia", "bmw_e30", "mercedes_sprinter")[rng.integers(5)]
        if all(np.linalg.norm(p - a_[1:3]) > (LANG[art] + LANG[a_[0]]) / 2 + .55 for a_ in autos):
            autos.append([art, *p.round(3).tolist(), round(float(zB(p[None])[0]), 3), round(math.degrees(float(st.winkel(s)) + dreh), 1)])
laternen = []
for st, s0, s1, off, schritt in ((S, sy(118), S.L - 6, 6.5, 26), (Q, qx(200), qx(626), 6.5, 26), (S, sy(-112), sy(-90), 5.4, 22)):
    for i, s in enumerate(np.arange(s0, s1, schritt)):
        k = 1 if i % 2 else -1
        o = 4.3 if s < sy(150) and st is S else off
        p = st.xy(s, k * o)
        if not shapely.intersects_xy(GB.flaeche.buffer(.35), *p) and min(np.linalg.norm(p - f_) for f_ in furt) > 2.5 and min([np.linalg.norm(p - np.array(b_[1:3])) for b_ in strassenbaeume] + [9]) > 2:
            laternen.append([*p.round(2).tolist(), round(float(zB(p[None])[0]) + .13, 3), round(math.degrees(float(st.winkel(s))) + (90 if k < 0 else -90), 1)])
for s in np.arange(30, E.L - 20, 24):
    p = E.xy(s, 2.55)
    laternen.append([*p.round(2).tolist(), round(float(zB(p[None])[0]) + .13, 3), round(math.degrees(float(E.winkel(s))) - 90, 1)])
deckel = [[*p.round(2).tolist(), round(float(zB(p[None])[0]), 3)] for p in [S.xy(sy(y), .9) for y in (165, 215, 285, 340, 395, 450, 505)] + [Q.xy(qx(x), -.9) for x in (260, 330, 460, 530, 590)] + [E.xy(s, .2) for s in (45, 110, 200, 250)]]


def weg(name, punkte, tempo, z, dicht, halt=()):
    p = np.array(LineString(punkte).segmentize(4.0).coords)[:, :2]
    return dict(name=name, tempo=tempo, abstand=dicht, halt=list(halt), punkte=[round(float(q), 3) for r in np.c_[p, z(p)] for q in r])


wege_ = []
for i, (o, t) in enumerate(zip(SPUR, (36.0, 31.0, 25.0))):
    s = np.arange(4, A.L - 4, 6.0)
    wege_.append(weg("a_ost_%d" % i, A.xy(s, -o), t, zA, (300, 190, 150)[i]))
    wege_.append(weg("a_west_%d" % i, A.xy(s[::-1], o), t, zA, (320, 180, 160)[i]))
s = np.arange(4, L.L - 4, 5.0)
wege_.append(weg("l_nord", L.xy(s, -1.85), 20.0, zB, 260))
wege_.append(weg("l_sued", L.xy(s[::-1], 1.85), 20.0, zB, 290))


def bogen_(a, b, ta, tb, n=14):
    """Abbiegen: weiche Kurve von a (Richtung ta) nach b (Richtung tb)."""
    a, b, ta, tb = map(lambda q: np.array(q, float), (a, b, ta, tb))
    k = np.linalg.norm(b - a) * .55
    u_ = np.linspace(0, 1, n)[:, None]
    return (1 - u_) ** 3 * a + 3 * (1 - u_) ** 2 * u_ * (a + ta * k) + 3 * (1 - u_) * u_ ** 2 * (b - tb * k) + u_ ** 3 * b


# Von der Landstraße durch die Unterführung in die Stadt und über die Steinbrücke, dazu der Gegenweg
hin = np.r_[L.xy(np.arange(4, ly(-330) - 12, 5.0), -1.85), bogen_(L.xy(ly(-330) - 11, -1.85), S.xy(14, -1.75), (0, 1), (1, 0)), S.xy(np.arange(17, sy(250) - 13, 4.0), -1.75),
            bogen_(S.xy(sy(250) - 11, -1.75), Q.xy(qx(400) + 12, -1.75), (0, 1), (1, 0)), Q.xy(np.arange(qx(400) + 15, Q.L - 4, 4.0), -1.8)]
her = np.r_[Q.xy(np.arange(Q.L - 4, qx(400) + 13, -4.0), 1.8), bogen_(Q.xy(qx(400) + 12, 1.75), S.xy(sy(250) - 12, 1.75), (-1, 0), (0, -1)), S.xy(np.arange(sy(250) - 15, 14, -4.0), 1.75),
            bogen_(S.xy(13, 1.75), L.xy(ly(-330) - 13, 1.85), (-1, 0), (0, -1)), L.xy(np.arange(ly(-330) - 16, 4, -5.0), 1.85)]
wege_.append(weg("stadt_hin", hin, 13.0, zB, 210))
hs = LineString(her).project(Point(S.xy(8.0, 1.75)))
wege_.append(weg("stadt_her", her, 13.0, zB, 230, [round(hs, 1), "l_"]))

fest_ = unary_union([GA.flaeche, GB.flaeche]).buffer(.25)
m.plaetze["leitpfosten"] = [q for q in m.plaetze["leitpfosten"] if not shapely.intersects_xy(fest_, q[0], q[1])]


def halmkarte(v, f, mass=1.0):
    """Höhe des Geländes und Dichte der Halme im Raster, für die Gräser rund um die Spielfigur (src/strassen_gras.gd)."""
    x0, y0 = np.floor(v[:, :2].min(0))
    nx, ny = np.ceil((v[:, :2].max(0) - (x0, y0)) / mass).astype(int) + 1
    hoch, gras = np.full((ny, nx), np.nan, np.float32), np.zeros((ny, nx), np.float32)
    dicht = stufe(.10, .32, cv[:, 0]) * stufe(.22, .40, cv[:, 1]) * (1 - .8 * cv[:, 2])
    t = (v[f][:, :, :2] - (x0, y0)) / mass
    lo, hi = np.ceil(t.min(1)).astype(int), np.floor(t.max(1)).astype(int)
    masse = hi - lo + 1
    for (w, h) in np.unique(masse[(masse > 0).all(1)], axis=0):
        k = np.nonzero((masse == (w, h)).all(1))[0]
        gx, gy = np.meshgrid(np.arange(w), np.arange(h))
        px, py = lo[k, 0, None] + gx.ravel(), lo[k, 1, None] + gy.ravel()
        a, b, c = t[k, 0], t[k, 1], t[k, 2]
        D = (b[:, 0] - a[:, 0]) * (c[:, 1] - a[:, 1]) - (c[:, 0] - a[:, 0]) * (b[:, 1] - a[:, 1])
        qx_, qy_ = px - a[:, 0, None], py - a[:, 1, None]
        u = (qx_ * (c[:, 1] - a[:, 1])[:, None] - qy_ * (c[:, 0] - a[:, 0])[:, None]) / D[:, None]
        w_ = (qy_ * (b[:, 0] - a[:, 0])[:, None] - qx_ * (b[:, 1] - a[:, 1])[:, None]) / D[:, None]
        drin = (u >= -1e-6) & (w_ >= -1e-6) & (u + w_ <= 1 + 1e-6)
        for ziel, wert in ((hoch, v[:, 2]), (gras, dicht)):
            z_ = wert[f[k, 0], None] * (1 - u - w_) + wert[f[k, 1], None] * u + wert[f[k, 2], None] * w_
            ziel[py[drin], px[drin]] = z_[drin]
    gras[np.isnan(hoch)] = 0
    gx, gy = np.meshgrid(x0 + np.arange(nx) * mass, y0 + np.arange(ny) * mass)
    gras[shapely.contains_xy(HAUS.buffer(1.6), gx, gy)] = 0
    # Lücken (Straßen) mit der Höhe des nächsten Punkts füllen, damit der Rand stimmt
    i_ = distance_transform_edt(np.isnan(hoch), return_distances=False, return_indices=True)
    hoch = hoch[tuple(i_)]
    unten = float(hoch.min())
    h16 = np.clip((hoch - unten) / 64.0 * 65535, 0, 65535).astype(np.uint32)
    aus = np.stack([h16 >> 8, h16 & 255, (gras * 255).astype(np.uint32)], -1).astype(np.uint8)[::-1]  # oben = Norden
    with open(os.path.join(sys.argv[1], "strassen_halme.bin"), "wb") as d:
        d.write(zlib.compress(aus.tobytes(), 6))
    return dict(breite=int(nx), hoehe=int(ny), x0=float(x0), y1=float(y0 + (ny - 1) * mass), mass=mass, unten=round(unten, 4), umfang=64.0)


HALME = halmkarte(G.v, G.f)
sag("Halmkarte")
json.dump(dict(halme=HALME, muster=m.plaetze, haeuser=haeuser, baeume=baeume, strassenbaeume=strassenbaeume, wald=WALD, straeucher=straeucher, autos=autos, laternen=laternen, deckel=deckel, wege=wege_,
               kreuzung=[400, 250], einmuendung=[-180, -330]),
          open(os.path.join(sys.argv[1], "strassen.json"), "w"), separators=(",", ":"))
objekte = []
for k, z in (("fahrbahn", 200), ("markierung", 200), ("stadt", 120), ("bruecken", 400), ("gelaende", 240), ("ausstattung", 120)):
    objekte += zellen(netz[k], k, z)
objekte += [("vorlage_" + k, n) for k, n in m.vorlagen.items()]
objekte += [("vorlage_rueck_" + d["name"], rueck.rueckseite(d["name"], d["W"], d["F"], d["top"])) for d in HAUSDATEN]
speichern(os.path.join(sys.argv[1], "strassen.glb"), objekte)
sag("fertig", os.path.getsize(os.path.join(sys.argv[1], "strassen.glb")) // 1000, "kB", {k: len(v) for k, v in m.plaetze.items()}, "Autos", len(autos), "Häuser", len(haeuser))
for k in netz:
    print(k, sum(len(p[4]) for q in netz[k].teile.values() for p in q))
