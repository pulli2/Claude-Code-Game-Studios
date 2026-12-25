"""IN ARBEIT, ersetzt nach Fertigstellung strassennetz.py. Das Straßennetz von Sunrock City: Autobahn A 8 mit 2 x 3 Spuren und sechs Ausfahrten, geschlossene Ringstraße durch Berge und Küste,
Stadt- und Landstraßen, Brücken, Unterführungen und ein Tunnel.   python strassennetz.py ../assets/haus   schreibt strassen.glb und strassen.json.
Der Verlauf steht in strassenverlauf.json (Weltmeter). Gerechnet wird in Metern der Szene: x = Welt x - 820, y = 2030 - Welt z."""
import json
import math
import os
import sys
import time
import zlib

import numpy as np
import shapely
from scipy.ndimage import distance_transform_edt, gaussian_filter1d, map_coordinates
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
HIER = os.path.dirname(os.path.abspath(__file__))


def sag(*a):
    print("%6.1fs" % (time.time() - T0), *a, flush=True)


# --- Verlauf und Höhen des Geländes -----------------------------------------------------------------------------
VERLAUF = json.load(open(os.path.join(HIER, "strassenverlauf.json"), encoding="utf-8"))
UX, UZ = VERLAUF["ursprung"]
BERG = np.load(os.path.join(HIER, "berghoehen.npz"))
BERG_H = BERG["h"] / 40.0
WASSER = -1.55  # Fluss und Meer
FLACH = -.12    # Ebene der Stadt


def ort(x, z):
    """Weltmeter in Meter der Szene."""
    return np.array([x - UX, UZ - z], float)


def berghoehe(P):
    x, z = P[:, 0] + UX, UZ - P[:, 1]
    h = map_coordinates(BERG_H, [(z - float(BERG["z0"])) / float(BERG["s"]), (x - float(BERG["x0"])) / float(BERG["s"])], order=1, mode="nearest")
    return h * stufe(2150, 2230, x)


def achse(name, ds=5.0):
    q = VERLAUF["achsen"][name]
    return Achse([ort(*p) for p in q["punkte"]], q["radien"], ds=ds)


A = achse("autobahn", 6)
R = achse("ring")
S, Q, E = achse("stadtstrasse", 4), achse("querstrasse", 4), achse("einbahn", 4)
N4, V, T = achse("tunnelstrasse", 4), achse("verbinder"), achse("talstrasse", 4)
F, W5, X6, VF, V6 = achse("weststrasse"), achse("weststadt"), achse("wohnviertel"), achse("vorfeld", 4), achse("skizubringer")
KO, SF, U = achse("kueste_ost"), achse("strandflughafen", 4), achse("uferstrasse")
fluss = Achse([ort(*p) for p in VERLAUF["fluss"]["punkte"]], VERLAUF["fluss"]["radien"], ds=12)


def kreuzung(a, b, nr=0):
    """Schnittpunkt zweier Achsen: (Station auf a, Station auf b)."""
    x = LineString(a.p[::4]).intersection(LineString(b.p[::4]))
    x = sorted((a.s_bei(*q.coords[0]), b.s_bei(*q.coords[0])) for q in getattr(x, "geoms", [x]))
    return x[nr]


ax = lambda x: A.s_bei(x, 0)            # Station der Autobahn im alten geraden Teil
ly = lambda y: R.s_bei(-180, y)         # Landstraße Ost, Teil des Rings
sy = lambda y: S.s_bei(400, y)
qx = lambda x: Q.s_bei(x, 250)
tx = lambda x: T.s_bei(*ort(x, 1450))
nx_ = lambda x: N4.s_bei(*ort(x, 683))
sA2, sR2 = kreuzung(A, R)
sA3, sQ3 = kreuzung(A, Q)
sA4, sN4 = kreuzung(A, N4)
sA5 = A.s_bei(*ort(1560, -1090))
sAT, sTA = kreuzung(A, T)
sAF, sFA = kreuzung(A, fluss)
sAB = A.s_bei(*ort(*VERLAUF["bahn_unter_autobahn"]))
sR_nf, sR_of = sorted(kreuzung(R, fluss, i)[0] for i in (0, 1))   # Ring über dem Fluss: Nordosten, Oststadt
sS_f = kreuzung(S, fluss)[0]
sK_f = kreuzung(KO, fluss)[0]
A.setze_hoehen([(0, 0), (sA2 + 240, 0), (ax(400), 3.1), (sA3 - 170, 0), (sA3 + 50, 0), (sAT, 3.1), (sAF, 4.2), (sAF + 260, 0), (sA4 - 260, 0), (sA4, 3.3), (sA4 + 260, 0),
                (sAB - 420, 0), (sAB - 20, 7.4), (sA5, 7.0), (sA5 + 300, 0), (A.L, 0)], 150)

# Ringstraße: folgt dem Gelände, höchstens 8 % steil, dazu die Rampen der Brücken
s = np.arange(0, R.L + 9.99, 10.0)
z = gaussian_filter1d(berghoehe(R.xy(s)), 5)
d = np.abs(s[:, None] - s[None, :]) * .072
z = ((z[None, :] + d).min(1) + (z[None, :] - d).max(1)) / 2
z = gaussian_filter1d(z, 3) + .02
buckel = np.interp(s, [sR2 - 195, sR2 - 194, sR2, sR2 + 194, sR2 + 195], [-9, 0, 8.1, 0, -9])
for q in (sR_nf, sR_of):
    buckel = np.maximum(buckel, np.interp(s, [q - 111, q - 110, q - 12, q + 12, q + 110, q + 111], [-9, 0, 2.7, 2.7, 0, -9]))
R.setze_hoehen(list(zip(s, np.maximum(z, buckel))), 60)
sag("Ring %.1f km, Höhe bis %.1f m, steilste Stelle %.1f %%" % (R.L / 1000, R.z(s).max(), 100 * np.abs(np.diff(R.z(np.arange(0, R.L, 5.0))) / 5).max()))

auf_ring = lambda q: float(R.z(R.s_bei(*q.p[0])))
S.setze_hoehen([(0, auf_ring(S)), (60, 0), (sy(-88), 0), (sy(-23), -2.95), (sy(23), -2.95), (sy(88), 0), (sS_f - 95, 0), (sS_f, 3.0), (sS_f + 95, 0), (S.L, 0)], 34)
Q.setze_hoehen([(0, float(R.z(ly(250)))), (60, 0), (sQ3 - 190, 0), (sQ3, 8.2), (sQ3 + 190, 0), (Q.L - 60, 0), (Q.L, float(R.z(R.s_bei(*Q.p[-1]))))], 80)
E.setze_hoehen([(0, 0), (E.L, 0)], 1)
T.setze_hoehen([(0, auf_ring(T)), (70, 0), (sTA - 88, 0), (sTA - 23, -2.95), (sTA + 23, -2.95), (sTA + 88, 0), (T.L, 0)], 34)
N4.setze_hoehen([(0, auf_ring(N4)), (16, auf_ring(N4)), (nx_(2272), -5.4), (nx_(2180), -8.5), (nx_(1710), -8.5), (nx_(1624), -5.5), (nx_(1580), -2.75), (nx_(1480), -2.75), (nx_(1350), 0), (N4.L, 0)], 36)
F.setze_hoehen([(0, auf_ring(F)), (60, 0), (F.L, 0)], 30)
KO.setze_hoehen([(0, 0), (sK_f - 100, 0), (sK_f - 12, 2.7), (sK_f + 12, 2.7), (sK_f + 100, 0), (KO.L, 0)], 50)
ROHR = (nx_(VERLAUF["tunnel"][1]), nx_(VERLAUF["tunnel"][0]))  # Tunnel, Stationen von Nord nach Süd

# --- Rampen der Ausfahrten ----------------------------------------------------------------------------------------
RAMPEN = {}  # Name -> Achse mit .ab, .k, .naht, .nr


def rampe_bauen(nr, art, k, sA, quer, d, u1, u0, spur, keil=45.0, naht=45.0, ende=None):
    """Rampe neben der Autobahn. u ist der Weg bis zur Querstraße: Keil, Spur neben der Autobahn, Ausschwenken von u1 bis u0 auf den Abstand d.
    k = -1: Fahrtrichtung Nord (Bergflughafen), +1: Gegenrichtung. ende: weitere Punkte hinter der Einmündung."""
    ab = art == "ab"
    vor = -1 if ab == (k < 0) else 1  # liegt die Rampe vor (-1) oder hinter der Querstraße?
    u = np.arange(u1 + spur + keil, -.01, -4.0)
    u = np.r_[u[u > 1], 0.0]
    o = np.interp(u, [u1 + spur, u1 + spur + keil], [15.9, 11.6]) + (d - 15.9) * stufe(u1, u0, u)
    p = A.xy(sA + vor * u, k * o)
    if ende is None:
        s_ = np.arange(0, quer.L, .5)
        q_ = quer.xy(s_)
        sa_, o_, e_ = A.lot(q_)
        i = np.argmin(np.abs(o_ - k * d) + 5 * (np.abs(sa_ - sA) > 200) + e_)
        ziel, zq = q_[i], float(quer.z(s_[i]))
        p = p + (ziel - p[-1]) * stufe(170, 0, u)[:, None]
    else:
        p, zq = np.r_[p[u > 34], ende], 0.0
    if not ab:
        p = p[::-1]
    q = Achse(p, 0, ds=4)
    st = np.linspace(0, q.L, int(q.L / 3) + 2)
    sa_, o_, _ = A.lot(q.xy(st))
    uu = np.where(np.abs(o_) < 23, 1e3, 0)
    weg = (q.L - st) if ab else st   # Weg bis zur Querstraße entlang der Rampe
    rest = q.L - q.s_bei(*ende[0]) if ende is not None else 0
    w23 = weg[np.abs(o_) >= 23].max() if ende is None else weg[(np.abs(o_) >= 23) & (weg > rest)].max()
    t = 1 - stufe(rest + 14, w23, weg)
    q.setze_hoehen(list(zip(st, A.z(sa_) * (1 - t) + zq * t)), 20)
    q.naht = q.L - naht - rest if ab else naht + rest
    q.mit(q.naht)
    q.ab, q.k, q.nr, q.vor, q.quer, q.sA, q.rest = ab, k, nr, vor, quer, sA, rest
    q.u = (u0, u1, spur, keil)
    RAMPEN["%s%d_%s" % (art, nr, "nord" if k < 0 else "sued")] = q
    return q


for art, k in (("ab", -1), ("auf", 1), ("auf", -1), ("ab", 1)):
    vor = (art == "ab") == (k < 0)
    rampe_bauen(2, art, k, sA2, R, 95, 230, 85, 60 if vor else 150)
    rampe_bauen(3, art, k, sA3, Q, 80, 240 if vor else 200, 70, 110 if vor else 60)
    rampe_bauen(4, art, k, sA4, N4, 36 if k < 0 else 70, 240, 70, 140)
c5 = ort(1560, -1090)
bogen = [c5 + (40 - 30 + 30 * math.cos(w), -30 + 30 * math.sin(w)) for w in np.linspace(0, math.pi / 2, 12)]
rampe_bauen(5, "ab", -1, sA5, W5, 40, 330, 110, 100, naht=30, ende=np.array(bogen + [c5 + (-20, 0), W5.p[0]]))
rampe_bauen(5, "auf", 1, sA5, W5, 48, 330, 110, 100)
sag("Rampen", {n: (round(q.L), round(100 * np.abs(np.diff(q.z(np.arange(0, q.L, 4.0))) / 4).max(), 1)) for n, q in RAMPEN.items()})

# --- Bauwerke: Stationen ----------------------------------------------------------------------------------------------
UF = (ax(400 - 6.6), ax(400 + 6.6))            # Autobahn über der Stadtstraße
UT = (sAT - 6.6, sAT + 6.6)                    # Autobahn über der Talstraße
LB = (ly(-29.5), ly(29.5))                     # Landstraße über der Autobahn
QB = (sQ3 - 33, sQ3 + 33)                      # Querstraße über der Autobahn, Ausfahrt 3
FB = (sAF - 62, sAF + 62)                      # Autobahn über dem Fluss
NB = (sA4 - 14, sA4 + 14)                      # Autobahn über der Straße zum Tunnel, Ausfahrt 4
SB = (sAB - 14, sAB + 14)                      # Autobahn über der Bahn zum Bergflughafen
WB = (sA5 - 12, sA5 + 12)                      # Autobahn über der Ausfahrt 5
RB1, RB2, KB = [(q - 42, q + 42) for q in (sR_nf, sR_of, sK_f)]  # Ring und Küstenstraße über dem Fluss
BB0 = sS_f - (3 * 15 + 2 * 2.2) / 2            # Steinbogenbrücke der Stadtstraße
BB = (BB0 - 7, BB0 + 3 * 15 + 4.4 + 7)
A_LUFT = [UF, UT, FB, NB, SB, WB]
for q in A_LUFT:
    A.mit(*q, q[0] - .8, q[1] + .8)
for st, qs in ((R, (LB, RB1, RB2)), (Q, (QB,)), (KO, (KB,))):
    for q in qs:
        st.mit(*q, q[0] - .8, q[1] + .8)
S.mit(*BB)
N4.mit(*ROHR)
RAMPE_BAHN = {}  # Rampen der Ausfahrt 5 über der Bahn
for n in ("ab5_nord", "auf5_sued"):
    q = RAMPEN[n]
    st = np.arange(0, q.L, .5)
    m_ = st[np.argmin(np.abs(A.lot(q.xy(st))[0] - sAB))]
    RAMPE_BAHN[n] = (m_ - 14.5, m_ + 14.5)
    q.mit(*RAMPE_BAHN[n])

# --- Querschnitte ------------------------------------------------------------------------------------------------
SPUR = (4.5, 8.125, 11.875)
KV_R, KV_B = 21.5, 4.5                         # Kreisverkehre: Mitte und halbe Breite der Fahrbahn
KV = [A.p[0], A.p[-1]]
NAHT_A = (60.0, A.L - 60.0)                    # hier wechselt die Autobahn in die Gruppe der übrigen Straßen
aussen_a = [(0, 10.2), (75, 10.2), (170, 16.5), (A.L - 170, 16.5), (A.L - 75, 10.2), (A.L, 10.2)]
breite = lambda k, *q: [(s, k * w) for s, w in q]
AO = Strasse("autobahn_nord", A, breite(-1, *aussen_a), -2.0, [-q for q in SPUR], .0, 10, *NAHT_A)
AW = Strasse("autobahn_sued", A, 2.0, breite(1, *aussen_a), SPUR, .0, 10, *NAHT_A)
rampe = lambda n, s0, s1, rang: Strasse(n, RAMPEN[n], -3.0, 3.0, (0,), .15, rang, s0, s1, 7)
oben, unten = [], []
for n, q in RAMPEN.items():
    unten.append(rampe(n, 0, q.naht, 5) if q.ab else rampe(n, q.naht, None, 5))
    oben.append(rampe(n, q.naht, None, 5) if q.ab else rampe(n, 0, q.naht, 5))


def arm(name, st, rang, von=True, bis=False, alter=.4, b=4.0):
    """Landstraße, an den Kreisverkehren aufgeweitet. von/bis: beginnt oder endet im Kreisverkehr."""
    w = [(0, 5.6), (50, 5.6), (85, b)] if von else [(0, b)]
    w += [(st.L - 85, b), (st.L - 50, 5.6), (st.L, 5.6)] if bis else [(st.L, b)]
    w = w if st.L > 180 else [(0, 5.2), (st.L, 5.2)]
    return Strasse(name, st, breite(-1, *w), breite(1, *w), (-1.85, 1.85), alter, rang, 22 if von else 0, st.L - 22 if bis else None, verschliff=9)


LS = Strasse("ring", R, breite(-1, (0, 5.9), (40, 5.9), (90, 4.0), (R.L, 4.0)), breite(1, (0, 5.9), (40, 5.9), (90, 4.0), (R.L, 4.0)), (-1.85, 1.85), .45, 10, verschliff=9)
sb = ((0, 4.0), (sy(-150), 4.0), (sy(-120), 3.5), (sy(150), 3.5), (sy(172), 5.7), (sy(545), 5.7), (sy(568), 4.0), (BB[0] - 30, 4.0), (BB[0] - 4, 3.5), (BB[1] + 4, 3.5), (BB[1] + 30, 4.0), (S.L, 4.0))
SS = Strasse("stadtstrasse", S, breite(-1, *sb), breite(1, *sb), (-1.75, 1.75), .8, 7)
qb = ((0, 4.0), (qx(165), 4.0), (qx(190), 5.7), (qx(530), 5.7), (qx(552), 4.0), (Q.L, 4.0))
QS = Strasse("querstrasse", Q, breite(-1, *qb), breite(1, *qb), (-1.75, 1.75), .75, 6)
ES = Strasse("einbahn", E, -3.7, 2.0, (.1,), .9, 5)
einfach = lambda n, st, rang, alter, b=4.0: Strasse(n, st, -b, b, (-1.85, 1.85), alter, rang, verschliff=9)
tb = ((0, 4.0), (sTA - 125, 4.0), (sTA - 95, 3.5), (sTA + 95, 3.5), (sTA + 125, 4.0), (T.L, 4.0))
TS = Strasse("talstrasse", T, breite(-1, *tb), breite(1, *tb), (-1.8, 1.8), .6, 5.5, verschliff=9)
NS = einfach("tunnelstrasse", N4, 8, .15)
FS_ = einfach("weststrasse", F, 6.5, .5)
WS = einfach("weststadt", W5, 5.6, .35)
VS_ = einfach("verbinder", V, 5.2, .7)
XS, VX, KS = arm("wohnviertel", X6, 6, alter=.5), arm("vorfeld", VF, 5.1, alter=.2), arm("kueste_ost", KO, 6.2, alter=.5)
V6S, SFS = arm("skizubringer", V6, 5.8, alter=.35), arm("strandflughafen", SF, 5.1, alter=.2)
US = Strasse("uferstrasse", U, -5.9, 5.9, (-1.85, 1.85), .5, 5.3, 12, U.L - 12)
KREIS = []
for i, c in enumerate(KV):
    for j in (0, 1):
        w = np.linspace(0, math.pi, 40) + j * math.pi
        q = Achse(c + KV_R * np.c_[np.cos(w), np.sin(w)], 0, ds=3)
        KREIS.append(Strasse("kreis%d%d" % (i, j), q, -KV_B, KV_B, (0,), .3, 12, verschliff=10))
ENDEN = [Strasse("ende%d%s" % (i, k), A, *((breite(-1, *aussen_a), -2.0) if k == "o" else (2.0, breite(1, *aussen_a))), [-q for q in SPUR[:2]] if k == "o" else SPUR[:2], .0, 11, *r_)
         for i, r_ in enumerate(((22, 60), (A.L - 60, A.L - 22))) for k in "ow"]
# Verkehrsinseln: Tropfen vor den Kreisverkehren, Mittelstreifen der Autobahn, Innenring
INSEL, MITTE_AB, ARME = [], [], [(X6, 0), (VF, 0), (V6, 0), (KO, 0), (SF, 0)]
for st, _ in ARME:
    s = np.linspace(29.5, min(46, st.L - 6), 12)
    w = np.interp(s, [29.5, s[-1]], [1.35, .55])
    INSEL.append(Polygon(np.r_[st.xy(s, -w), st.xy(s, w)[::-1]]).buffer(-.3).buffer(.3))
for r_, k in ((np.linspace(28.5, 61, 14), 1), (np.linspace(A.L - 61, A.L - 28.5, 14), -1)):
    MITTE_AB.append(Polygon(np.r_[A.xy(r_, -1.98), A.xy(r_, 1.98)[::-1]]))
RING_INNEN = [Point(c).buffer(KV_R - KV_B, quad_segs=24).difference(Point(c).buffer(14.2, quad_segs=24)) for c in KV]
ohne = unary_union(INSEL + MITTE_AB + [Point(c).buffer(KV_R - KV_B, quad_segs=24) for c in KV])
groesser = [unary_union([q.streifen() for q in KREIS[2 * i:2 * i + 2] + [z for z in ENDEN + [XS, VX, KS, V6S, SFS] if z.streifen().distance(Point(c)) < 30]]).buffer(13).buffer(-13).intersection(Point(c).buffer(46)) for i, c in enumerate(KV)]
GA = Gruppe([AO, AW] + unten, .5)
GB = Gruppe([LS, SS, QS, ES, TS, NS, FS_, WS, VS_, XS, VX, KS, V6S, SFS, US] + KREIS + ENDEN + oben, 7.0, groesser, ohne)
sag("Fahrbahnflächen", round(GA.flaeche.area), round(GB.flaeche.area))

# Gehwege
gw = []
for st, s0, s1, w in ((SS, sy(-118), sy(150), 2.4), (SS, sy(150), sy(566), 3.0), (QS, qx(186), qx(545), 3.0), (SS, BB[0] - 16, BB[1] + 16, 2.0), (ES, 0, E.L, 2.5), (TS, sTA - 98, sTA + 98, 2.4)):
    gw += [st.streifen(s0, s1, lambda s, q=st, w=w: q.a(s) - w, lambda s, q=st, w=w: q.b(s) + w)]
gw = unary_union(gw).buffer(2.5).buffer(-2.5)
GEH = unary_union([gw.difference(GB.flaeche.buffer(.004))] + INSEL + RING_INNEN)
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

# --- Gehwege und Bordsteine ------------------------------------------------------------------------------------------
kante = linemerge(GB.flaeche.boundary.intersection(GEH.buffer(.03)))
kanten = [l for l in (kante.geoms if hasattr(kante, "geoms") else [kante]) if l.length > .8]
stein = unary_union([l.buffer(.17, cap_style="flat") for l in kanten])
teile_ = GEH.geoms if hasattr(GEH, "geoms") else [GEH]
v, f = [], []
for g in teile_:
    x0, y0, x1, y1 = g.bounds
    P = np.stack(np.meshgrid(np.arange(x0 + .7, x1, 1.5), np.arange(y0 + .7, y1, 1.5)), -1).reshape(-1, 2)
    P = P[shapely.contains_xy(g.buffer(-.4), P[:, 0], P[:, 1])]
    v_, f_ = dreiecke(shapely.segmentize(g, 2.5), P)
    f.append(f_ + sum(map(len, v)))
    v.append(v_)
v, f = np.concatenate(v), np.concatenate(f)
v = np.c_[v, zB(v) + bord(v)]
netz["stadt"].add("gehwegplatten", v, f, ecknormalen(v, f), v[:, :2])
for l in kanten:
    q = np.array(l.segmentize(1.0).coords)[:, :2]
    t = unit(np.gradient(q, axis=0))
    m = np.c_[-t[:, 1], t[:, 0]]
    k = 1 if GEH.buffer(.02).contains(Point(q[len(q) // 2] + m[len(q) // 2] * .2)) else -1  # Gehwegseite
    z, h = zB(q), bord(q)
    prof = [(-.0, lambda h: -.25), (.0, lambda h: h - .022), (.022, lambda h: h + .004), (.15, lambda h: h + .006), (.15, lambda h: -.1)]
    ri = np.stack([np.c_[q + m * k * o, z + g(h)] for o, g in prof], 1)
    netz["stadt"].zug(ri if k < 0 else ri[:, ::-1], "bordstein")
    # Rinne aus Kleinpflaster vor dem Bord
    ri = np.stack([np.c_[q - m * k * o, zB(q - m * k * o) + d] for o, d in ((.0, .004), (.30, .006))], 1)
    netz["stadt"].zug(ri if k > 0 else ri[:, ::-1], "rinnenpflaster")
sag("Gehwege")

# --- Markierungen --------------------------------------------------------------------------------------------------------
mk = netz["markierung"]


def luecken(s0, s1, frei):
    a, out = s0, []
    for f0, f1 in sorted(frei):
        if f1 > a and f0 < s1:
            if f0 > a:
                out.append((a, f0))
            a = max(a, f1)
    return out + ([(a, s1)] if a < s1 else [])


def spurstreifen(q):
    """Abschnitt der Autobahn mit Aus- oder Einfädelspur der Rampe q (Stationen)."""
    a, b = q.sA + q.vor * q.u[1], q.sA + q.vor * (q.u[1] + q.u[2] + q.u[3])
    return tuple(sorted((a, b)))


rand_a = lambda s: np.interp(s, [75, 170, A.L - 170, A.L - 75], [9.85, 13.9, 13.9, 9.85])
for k in (-1, 1):
    spuren_ = sorted(spurstreifen(q) for q in RAMPEN.values() if q.k == k)
    for g, s0, s1 in ((GB, 23, NAHT_A[0]), (GA, *NAHT_A), (GB, NAHT_A[1], A.L - 23)):
        linie(mk, g, A, k * 2.65, .15, s0 + 5 * (s0 == 23), s1 - 5 * (g is GB and s0 > 99))
        linie(mk, g, A, k * 6.25, .15, s0, s1, 6, 12)
        for a, b in luecken(s0, s1, spuren_):
            linie(mk, g, A, lambda s, k=k: k * rand_a(s), .30, a, b)
    linie(mk, GA, A, k * 10.0, .15, 165, A.L - 165, 6, 12)
    for a, b in spuren_:
        linie(mk, GA, A, k * 13.9, .30, a, b, 6, 6)
for n, q in RAMPEN.items():
    ab, k = q.ab, q.k
    g0, g1 = (0, q.naht) if ab else (q.naht, q.L)
    h0, h1 = (q.naht, q.L - (5.2 if not q.rest else 9)) if ab else (5.2, q.naht)
    st = np.arange(g0, g1, 1.0)
    neben = np.abs(A.lot(q.xy(st, 1.95))[1])
    nase = st[neben > 14.3]
    s_nase = q.s_nase = min(nase) if ab else max(nase)
    rechts0, rechts1 = (58, g1) if ab else (g0, q.L - 58)
    linie(mk, GA, q, -1.95, .15, rechts0, rechts1)
    linie(mk, GB, q, -1.95, .15, h0, h1)
    linie(mk, GA, q, 1.95, .15, *((s_nase, g1) if ab else (g0, s_nase)))
    linie(mk, GB, q, 1.95, .15, h0, h1)
    # Sperrfläche zwischen Autobahn und Rampe, gerechnet in Station und Versatz der Autobahn
    s = np.linspace(*((s_nase, s_nase + 75) if ab else (s_nase - 75, s_nase)), 60)
    innen = q.xy(s, 2.05)
    si = A.lot(innen)[0]
    keil = Polygon(np.r_[innen, A.xy(si, k * 14.05)[::-1]]).buffer(0).intersection(GA.flaeche.buffer(-.25))
    neig = 1 if ab == (k < 0) else -1
    balken = [Polygon(A.xy(np.array([x, x + .6, x + .6 - neig * 14, x - neig * 14]), k * np.array([12, 12, 40, 40.]))) for x in np.arange(si.min() - 20, si.max() + 20, 3.2)]
    auflegen(mk, GA, unary_union([b.buffer(0) for b in balken]).intersection(keil.buffer(-.05)), "markierung")
    if ab and not q.rest:  # Wartelinie an der Querstraße
        for o in np.arange(-1.8, 1.8, .75):
            auflegen(mk, GB, LineString([q.xy(q.L - 4.35, o), q.xy(q.L - 4.35, o + .5)]).buffer(.25, cap_style="flat"), "markierung")


def wartelinie(st, s, o0, o1, voll=False):
    if voll:
        auflegen(mk, GB, LineString([st.xy(s, o0), st.xy(s, o1)]).buffer(.25, cap_style="flat"), "markierung")
    else:
        for o in np.arange(o0, o1 - .4, .75):
            auflegen(mk, GB, LineString([st.xy(s, o), st.xy(s, o + .5)]).buffer(.25, cap_style="flat"), "markierung")


# Einmündungen: Hauptstraße -> [(Station, Seite)], an der Nebenstraße Wartelinie und durchgezogene Mitte
KNOTEN = {}


def einmuendung(haupt, neben, anfang):
    """neben mündet mit ihrem Anfang (True) oder Ende in haupt."""
    e, t = (neben.p[0], neben.xy(20.0)) if anfang else (neben.p[-1], neben.xy(neben.L - 20.0))
    s = haupt.s_bei(*e)
    KNOTEN.setdefault(id(haupt), []).append((s, float(np.sign(haupt.lot(t)[1]))))
    w = .15 if anfang else -3.6
    wartelinie(neben, 4.5 if anfang else neben.L - 4.5, w, w + 3.45)
    return s


EM = [(R, V6, False), (R, F, True), (R, N4, True), (R, T, True), (R, Q, False), (R, S, True), (R, Q, True), (R, V, True), (S, V, False), (N4, S, False), (S, T, False), (F, X6, False), (F, W5, False)]
for e in EM:
    einmuendung(*e)
for q in RAMPEN.values():
    if not q.rest:
        einmuendung(q.quer, q, not q.ab) if q.ab else KNOTEN.setdefault(id(q.quer), []).append((q.quer.s_bei(*q.p[0]), float(np.sign(q.quer.lot(q.xy(20.0))[1]))))


def land(st, s0, s1, b=lambda s: np.full(np.shape(s), 4.0), eng=()):
    """Leit- und Randlinien einer Landstraße mit Lücken an den Einmündungen. eng: Abschnitte mit durchgezogener Mitte."""
    kn = KNOTEN.get(id(st), [])
    mitte = [(s - 14, s + 14) for s, _ in kn]
    voll = [(s - 60, s + 60) for s, _ in kn] + list(eng)
    for a, b_ in luecken(s0, s1, mitte):
        for c, d_ in luecken(a, b_, voll):
            linie(mk, GB, st, 0, .12, c, d_, 4, 8)
        for v0, v1 in ((max(v0, a), min(v1, b_)) for v0, v1 in _vereint(voll)):
            if v1 - v0 > 1:
                linie(mk, GB, st, 0, .12, v0, v1)
    for a, b_ in _vereint(mitte):
        if b_ > s0 and a < s1:
            linie(mk, GB, st, 0, .12, max(a, s0), min(b_, s1), 3, 3)
    for k in (-1, 1):
        zu = [(s - 13, s + 13) for s, q in kn if q == k]
        rand = lambda s, k=k: k * (b(s) - .3)
        for a, b_ in luecken(s0, s1, zu):
            linie(mk, GB, st, rand, .12, a, b_)
        for a, b_ in _vereint(zu):
            if b_ > s0 and a < s1:
                linie(mk, GB, st, rand, .12, max(a, s0), min(b_, s1), 1.5, 1.5)


def _vereint(q):
    out = []
    for a, b in sorted(q):
        if out and a <= out[-1][1]:
            out[-1][1] = max(out[-1][1], b)
        else:
            out.append([a, b])
    return [tuple(x) for x in out]


kurvig = []  # in engen Kurven und an Kuppen nicht überholen: durchgezogene Mitte
st = np.arange(20, R.L - 20, 10.0)
w = np.abs(np.unwrap(R.winkel(st + 12)) - np.unwrap(R.winkel(st - 12))) / 24
for a in st[w > 1 / 210]:
    kurvig.append((a - 25, a + 25))
land(R, 12, R.L - 1, LS.b, kurvig + [(sR2 - 96, sR2 + 96)] + [(q - 60, q + 60) for q in (sR_nf, sR_of)])
land(T, 14, T.L - 14, TS.b, [(sTA - 100, sTA + 100)])
land(N4, 14, N4.L - 1, eng=[(0, nx_(1420))])
land(F, 14, F.L - 1)
land(V, 14, V.L - 14)
land(W5, 12, W5.L - 14)
land(X6, 48, X6.L - 14, XS.b)
land(V6, 48, V6.L - 14, V6S.b)
land(KO, 48, KO.L - 1, KS.b, [(sK_f - 60, sK_f + 60)])
land(U, 13, U.L - 13, US.b)
land(Q, qx(560), Q.L - 14, eng=[(sQ3 - 190, sQ3 + 190)])
land(Q, 14, qx(163), eng=[(0, 45)])
land(S, 14, sy(-122), SS.b, [(sy(-190), sy(-122))])
land(S, sy(572), S.L - 14, SS.b, [(sS_f - 80, sS_f + 80)])
# Kreisverkehre: Rand, Wartelinien der Zufahrten, Leitlinien neben den Inseln
for st, _ in ARME:
    b_ = 5.6 if st.L > 180 else 5.2
    for o in np.arange(.75, b_ - .75, .75):
        auflegen(mk, GB, LineString([st.xy(27.0, o), st.xy(27.0, o + .5)]).buffer(.25, cap_style="flat"), "markierung")
    if st.L > 180:
        linie(mk, GB, st, 0, .12, 46.5, 48)
        for k in (-1, 1):
            linie(mk, GB, st, k * 5.3, .12, 38, 48)
for s_, k in ((27.0, 1), (A.L - 27.0, -1)):  # Autobahnende: Wartelinie über beide Spuren
    for o in np.arange(2.9, 9.4, .75):
        auflegen(mk, GB, LineString([A.xy(s_, k * o), A.xy(s_, k * (o + .5))]).buffer(.25, cap_style="flat"), "markierung")
# Stadtstraße und Querstraße im Viertel
linie(mk, GB, S, 0, .12, sy(-122), sy(100))
linie(mk, GB, S, 0, .12, sy(100), sy(250) - 31, 3, 6)
linie(mk, GB, S, 0, .12, sy(250) - 31, sy(250) - 17.5)
for a, b in ((sy(250) + 17.5, sy(360) - 9), (sy(360) + 6, sy(566))):
    linie(mk, GB, S, 0, .12, a, b, 3, 6)
for a, b in ((qx(170), qx(220) - 9), (qx(220) + 9, qx(400) - 17.5), (qx(400) + 17.5, qx(552))):
    linie(mk, GB, Q, 0, .12, a, b, 3, 6)
