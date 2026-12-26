"""Das Straßennetz von Sunrock City: Autobahn A 8 mit 2 x 3 Spuren und sechs Ausfahrten, geschlossene Ringstraße durch Berge und Küste,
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

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../stadt-ringorte/tools"))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import orte_form

T0 = time.time()
rng = np.random.default_rng(11)
HIER = os.path.dirname(os.path.abspath(__file__))


def sag(*a):
    print("%6.1fs" % (time.time() - T0), *a, flush=True)


# --- Verlauf und Höhen des Geländes -----------------------------------------------------------------------------
VERLAUF = json.load(open(os.path.join(HIER, "strassenverlauf.json"), encoding="utf-8"))
UX, UZ = VERLAUF["ursprung"]
LAND = np.load(os.path.join(HIER, "landhoehen.npz"))
WASSER = -1.55  # Fluss und Meer
FLACH = -.12    # Ebene der Stadt


def ort(x, z):
    """Weltmeter in Meter der Szene."""
    return np.array([x - UX, UZ - z], float)


def _feld(name, x, z):
    h, (x0, z0, m) = LAND[name], LAND[name + "_lage"]
    return map_coordinates(h.astype(np.float32), [(z - z0) / m, (x - x0) / m], order=1, mode="nearest") / 40.0 - 20.0


def landhoehe(P):
    """Gelände ohne Straßen: Stadt, Küste und Randhügel bis Welt x 2170, dahinter die Berge."""
    x, z = P[:, 0] + UX, UZ - P[:, 1]
    t = stufe(2160, 2190, x)
    fern = np.maximum.reduce([stufe(2620, 2690, x), stufe(2900, 2990, z), stufe(2500, 2590, -z)])
    berg = _feld("berg", x, z) * (1 - fern) + np.where(x < 2560, _feld("stadt", x, z), _feld("fern", x, z)) * fern
    ski = stufe(2562, 2600, x) * stufe(-1300, -1275, z) * (1 - stufe(-745, -715, z)) * (x < 2898)  # Höhen am Skidorf aus dem Bergland
    berg = berg * (1 - ski) + _feld("ski", x, z) * ski
    return orte_form.formen(x, z, _feld("stadt", x, z) * (1 - t) + berg * t)


def achse(name, ds=5.0):
    q = VERLAUF["achsen"][name]
    return Achse([ort(*p) for p in q["punkte"]], q["radien"], ds=ds)


A = achse("autobahn", 6)
R = achse("ring")
S, Q, E = achse("stadtstrasse", 4), achse("querstrasse", 4), achse("einbahn", 4)
N4, V, T = achse("tunnelstrasse", 4), achse("verbinder"), achse("talstrasse", 4)
F, W5, X6, VF, V6 = achse("weststrasse"), achse("weststadt"), achse("wohnviertel"), achse("vorfeld", 4), achse("skizubringer")
KO, SF, U = achse("kueste_ost"), achse("strandflughafen", 4), achse("uferstrasse")
SK, AP, DO = achse("skidorf", 4), achse("aussicht", 4), achse("dorfstrasse", 4)  # Zufahrten der Orte an der Ringstraße
ST, RA, HW = achse("steinbruch", 4), achse("raststaette", 4), achse("hofweg", 4)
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



def gelaende_folgen(z, s, fest=(), steil=.072):
    """Höhenverlauf einer Straße: weich über das Gelände z an den Stationen s, höchstens so steil. fest: [(Station, z)]."""
    z = gaussian_filter1d(np.where(np.abs(z) < .4, 0, z), 5)
    d = np.abs(s[:, None] - s[None, :]) * steil
    z = ((z[None, :] + d).min(1) + (z[None, :] - d).max(1)) / 2
    for s0, z0 in fest:
        z = np.clip(z, z0 - np.maximum(np.abs(s - s0) - 40, 0) * steil, z0 + np.maximum(np.abs(s - s0) - 40, 0) * steil)
    z = gaussian_filter1d(z, 3) + .02
    for s0, z0 in fest:  # am Anschluss genau auf der Höhe der anderen Straße
        z = z0 + (z - z0) * stufe(25, 110, np.abs(s - s0))
    return z


# Ringstraße: folgt dem Gelände, dazu die Rampen der Brücken
s = np.arange(0, R.L + 9.99, 10.0)
z = gelaende_folgen(landhoehe(R.xy(s)), s, [(0, 0)])
buckel = np.interp(s, [sR2 - 195, sR2 - 194, sR2, sR2 + 194, sR2 + 195], [-9, 0, 8.1, 0, -9])
for q in (sR_nf, sR_of):
    buckel = np.maximum(buckel, np.interp(s, [q - 111, q - 110, q - 12, q + 12, q + 110, q + 111], [-9, 0, 2.7, 2.7, 0, -9]))
R.setze_hoehen(list(zip(s, np.maximum(z, buckel))), 60)
sag("Ring %.1f km, Höhe bis %.1f m, steilste Stelle %.1f %%" % (R.L / 1000, R.z(s).max(), 100 * np.abs(np.diff(R.z(np.arange(0, R.L, 5.0))) / 5).max()))

auf_ring = lambda q: float(R.z(R.s_bei(*q.p[0])))
auf_ring2 = lambda q: float(R.z(R.s_bei(*q.p[-1])))  # Nebenstraße endet am Ring
S.setze_hoehen([(0, auf_ring(S)), (60, 0), (sy(-88), 0), (sy(-23), -2.95), (sy(23), -2.95), (sy(88), 0), (sS_f - 95, 0), (sS_f, 3.0), (sS_f + 95, 0), (S.L, 0)], 34)
Q.setze_hoehen([(0, float(R.z(ly(250)))), (60, 0), (sQ3 - 190, 0), (sQ3, 8.2), (sQ3 + 190, 0), (Q.L - 60, 0), (Q.L, float(R.z(R.s_bei(*Q.p[-1]))))], 80)
E.setze_hoehen([(0, 0), (E.L, 0)], 1)
T.setze_hoehen([(0, auf_ring(T)), (70, 0), (sTA - 88, 0), (sTA - 23, -2.95), (sTA + 23, -2.95), (sTA + 88, 0), (T.L, 0)], 34)
N4.setze_hoehen([(0, auf_ring(N4)), (16, auf_ring(N4)), (nx_(2272), -5.4), (nx_(2180), -8.5), (nx_(1710), -8.5), (nx_(1624), -5.5), (nx_(1580), -2.75), (nx_(1480), -2.75), (nx_(1350), 0), (N4.L, 0)], 36)
F.setze_hoehen([(0, auf_ring(F)), (60, 0), (F.L, 0)], 30)
s = np.arange(0, KO.L + 9.99, 10.0)
KO.setze_hoehen(list(zip(s, np.maximum(gelaende_folgen(landhoehe(KO.xy(s)), s, [(KO.L, 0)]), np.interp(s, [sK_f - 100, sK_f - 12, sK_f + 12, sK_f + 100], [0, 2.7, 2.7, 0])))), 50)
DO.setze_hoehen([(0, float(T.z(T.s_bei(*DO.p[0])))), (40, 0), (DO.L - 60, 0), (DO.L, auf_ring2(DO))], 20)
ST.setze_hoehen([(0, auf_ring(ST)), (40, 0), (ST.L - 26, .35), (ST.L, orte_form.BRUCH_Y)], 20)
RA.setze_hoehen([(0, auf_ring(RA)), (20, orte_form.RAST_Y), (RA.L - 20, orte_form.RAST_Y), (RA.L, auf_ring2(RA))], 8)
HW.setze_hoehen([(0, 0), (30, -.12), (HW.L - 30, -.12), (HW.L, auf_ring2(HW))], 10)
s = np.linspace(0, AP.L, 80)
AP.setze_hoehen(list(zip(s, auf_ring(AP) + (orte_form.HUEGEL[2] + .02 - auf_ring(AP)) * np.interp(s, [0, 28, AP.L - 16, AP.L], [0, 0, 1, 1]))), 26)
# Skidorf: steigt so gleichmäßig wie möglich, über dem Bahntunnel mindestens auf 62 m, damit die Röhre bedeckt bleibt
s = np.arange(0, SK.L + 4.99, 5.0)
natur_ = landhoehe(SK.xy(s))
tunnel_ = s[np.argmin(np.hypot(*(SK.xy(s) - ort(2742, -1158)).T))]
p_ = np.array([(0, auf_ring(SK)), (26, auf_ring(SK) + .6), (tunnel_ - 16, 62.3), (tunnel_ + 24, 62.9), (SK.L - 60, 62.0), (SK.L, orte_form.SKI_Y)])
SK.setze_hoehen([tuple(q) for q in p_], 36)
sag("Skidorf %.0f m, höchstens %.1f %% steil, Tunnel bei %.0f, Gelände minus Straße %.1f bis %.1f" % (SK.L, 100 * np.abs(np.diff(SK.z(s)) / 5).max(), tunnel_, (natur_ - SK.z(s)).min(), (natur_ - SK.z(s)).max()))
sag("Aussicht %.0f m, höchstens %.1f %% steil" % (AP.L, 100 * np.abs(np.diff(AP.z(np.arange(0, AP.L, 5.0))) / 5).max()))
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
SKS, APS = einfach("skidorf", SK, 6.7, .3), einfach("aussicht", AP, 6.6, .35, 3.6)
DOS, STS = einfach("dorfstrasse", DO, 5.4, .6, 3.6), einfach("steinbruch", ST, 6.4, .95)
RAS, HWS = einfach("raststaette", RA, 6.3, .25, 3.8), einfach("hofweg", HW, 5.05, 1.0, 2.75)
NEU = [SKS, APS, DOS, STS, RAS, HWS]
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
GB = Gruppe([LS, SS, QS, ES, TS, NS, FS_, WS, VS_, XS, VX, KS, V6S, SFS, US] + NEU + KREIS + ENDEN + oben, 7.0, groesser, ohne)
sag("Fahrbahnflächen", round(GA.flaeche.area), round(GB.flaeche.area))

# Gehwege
gw = []
for st, s0, s1, w in ((SS, sy(-118), sy(150), 2.4), (SS, sy(150), sy(566), 3.0), (QS, qx(186), qx(545), 3.0), (SS, BB[0] - 16, BB[1] + 16, 2.0), (ES, 0, E.L, 2.5), (TS, sTA - 98, sTA + 98, 2.4), (DOS, 14, DO.s_bei(*ort(2206, 1689)), 2.0)):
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

zA, zB = GA.z, GB.z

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


EM = [(R, V6, False), (R, F, True), (R, N4, True), (R, T, True), (R, Q, False), (R, S, True), (R, Q, True), (R, V, True), (S, V, False), (N4, S, False), (S, T, False), (F, X6, False), (F, W5, False),
      (R, SK, True), (R, AP, True), (T, DO, True), (R, DO, False), (R, ST, True), (R, RA, True), (R, RA, False), (V, HW, True), (R, HW, False)]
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
land(SK, 14, SK.L - 1, SKS.b, [(0, SK.L)])
land(AP, 14, AP.L - 1, APS.b, [(0, AP.L)])
land(DO, 14, DO.L - 14, DOS.b)
land(ST, 14, ST.L - 1)
land(RA, 14, RA.L - 14, RAS.b)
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
# Parkstreifen
PARK = []
for st, s0, s1, frei in ((S, sy(176), sy(542), [(sy(250) - 21, sy(250) + 21), (sy(360) - 13, sy(360) + 12)]), (Q, qx(194), qx(530), [(qx(400) - 21, qx(400) + 21), (qx(220) - 12, qx(220) + 12)])):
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
# Wartelinien an der Kreuzung
wartelinie(Q, qx(400) - 14.3 - 6.4 + .3, -3.4, -.1)
wartelinie(Q, qx(400) + 14.3 + 6.4 - .3, .1, 3.4)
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
for q in RAMPEN.values():
    if q.ab:
        for u in (q.u[1] + 25, q.u[1] + 70):
            if u < q.u[1] + q.u[2]:
                pfeil(A, q.sA + q.vor * u, q.k * 15.85, "r", -q.k, 6)
sag("Markierungen")
# --- Gelände --------------------------------------------------------------------------------------------------------------
STADT = box(205, 125, 560, 575)
FLUSS_QUER = [fluss.s_bei(*q) for q in (A.xy(sAF), S.xy(sS_f), R.xy(sR_nf), R.xy(sR_of), KO.xy(sK_f))]


def flussufer(P):
    """Abstand zur Flussmitte; die Ufer schwingen leicht, nur an den Brücken nicht."""
    s, o, _ = fluss.lot(P)
    frei_ = np.min([stufe(30, 90, np.abs(s - q)) for q in FLUSS_QUER], axis=0)
    return np.abs(o + 3.0 * (rauschen(np.c_[s / 40, np.sign(o)], 5) - .5) * frei_)


def grund(P):
    P = np.asarray(P, float)[:, :2]
    z = landhoehe(P)
    f = flussufer(P)
    bett = np.interp(f, [0, 9, 13, 16, 27, 36], [-3.7, -3.3, -2.3, -1.2, -.30, FLACH])
    tal = FLACH + .33 * np.maximum(f - 36, 0) + .25 * np.maximum(f - 160, 0)  # wo Hügel an den Fluss reichen, bleibt ein Tal
    return np.where(f < 36, np.minimum(z, bett + .15 * rauschen(P / 3.0, 6)), np.minimum(z, tal))


UMRISS = box(*(ort(-750, 3380)), *(ort(4560, -3380)))
G = Gelaende(UMRISS, grund)
ORTE = {n: shapely.affinity.affine_transform(f_, [1, 0, 0, -1, -UX, UZ]) for n, (f_, _) in orte_form.FLAECHEN.items()}  # Flächen in Metern der Szene
br_a = [AO.streifen(*q, -16.5, 16.5) for q in A_LUFT] + [Strasse("", RAMPEN[n], -3, 3).streifen(*q) for n, q in RAMPE_BAHN.items()]
br_b = [LS.streifen(*LB), LS.streifen(*RB1), LS.streifen(*RB2), QS.streifen(*QB), KS.streifen(*KB)]
br_bb = SS.streifen(BB0 - .5, BB0 + 49.9, -5.6, 5.6)
SW = 3.5 + 2.4  # Innenkante der Trogwände
TROEGE = [(S, SS, sy(-86), sy(86), *UF), (T, TS, sTA - 86, sTA + 86, *UT)]
trog = unary_union([q.streifen(s0, s1, -SW - .46, SW + .46) for _, q, s0, s1, *_ in TROEGE])
PORTAL = 15.0  # halbe Breite der Portalwände
rohr = NS.streifen(*ROHR, -6.5, 6.5)
portale = [NS.streifen(ROHR[0], ROHR[0] + .9, -PORTAL, PORTAL), NS.streifen(ROHR[1] - .9, ROHR[1], -PORTAL, PORTAL)]
G.ueber = NS.streifen(ROHR[0] + .45, ROHR[1] - .45, -PORTAL - 1, PORTAL + 1)
grund_a = GA.flaeche.difference(unary_union(br_a).buffer(.01))
grund_b = FB_FL.difference(unary_union(br_b + [br_bb, rohr]).buffer(.01))
for q in [grund_a, grund_b, trog] + portale:
    G.loch(q)
frei_b = unary_union([trog.buffer(.6), rohr.buffer(.05), br_bb.buffer(.6)] + [q.buffer(.3) for q in br_b])
G.rand(grund_a, lambda q: zA(q), unary_union([trog.buffer(.2)] + [q.buffer(.3) for q in br_a[1:]]))
geh_b = GEH.buffer(.1)
G.rand(grund_b, lambda q: zB(q) + bord(q) * shapely.intersects_xy(geh_b, q[:, 0], q[:, 1]), frei_b)
# Balkenbrücken: Achse, Stationen, [Überbauten (rechts, links)], Pfeiler, Höhe, Stahl, Pfeilerform, Kappe
BALKEN = [
    (R, LB, [(-4.0, 4.0)], [ly(-18.6), ly(0), ly(18.6)], 1.15, False, "stuetzen", 1.75),
    (Q, QB, [(-4.0, 4.0)], [sQ3 - 20.5, sQ3, sQ3 + 20.5], 1.2, False, "stuetzen", 1.75),
    (A, FB, [(-16.5, -2.0), (2.0, 16.5)], [sAF - 30, sAF + 30], 1.6, True, "scheibe", 1.6),
    (A, NB, [(-16.5, -2.0), (2.0, 16.5)], [], 1.25, False, "stuetzen", 1.6),
    (A, SB, [(-16.5, -2.0), (2.0, 16.5)], [], 1.25, False, "stuetzen", 1.6),
    (A, WB, [(-16.5, -2.0), (2.0, 16.5)], [], 1.15, False, "stuetzen", 1.6),
    (R, RB1, [(-4.0, 4.0)], [sR_nf - 14, sR_nf + 14], 1.25, False, "scheibe", 1.75),
    (R, RB2, [(-4.0, 4.0)], [sR_of - 14, sR_of + 14], 1.25, False, "scheibe", 1.75),
    (KO, KB, [(-4.0, 4.0)], [sK_f - 14, sK_f + 14], 1.25, False, "scheibe", 1.75),
] + [(RAMPEN[n], q, [(-3.0, 3.0)], [], 1.25, False, "stuetzen", 1.6) for n, q in RAMPE_BAHN.items()]


def vor_widerlager(st, s, k, a, b, tief, kappe=1.75):
    """Geländehöhe vor der Widerlagerwand."""
    G.punkte(np.array([st.bei(s + k * .8, o, -tief) for o in np.arange(a - kappe - 1.6, b + kappe + 1.61, 1.0)]))


for st, (r0, r1), decks, pf, h, stahl, form, kappe in BALKEN:
    tief = h + (.95 if not stahl else 1.92)
    for r, k in ((r0, 1), (r1, -1)):
        vor_widerlager(st, r, k, decks[0][0], decks[-1][1], tief)
# Pflasterflächen unter den Brücken über der Autobahn
pfl = unary_union([LS.streifen(LB[0] + .8, ly(-18.7), -6.2, 6.2), LS.streifen(ly(18.7), LB[1] - .8, -6.2, 6.2), QS.streifen(QB[0] + .8, sQ3 - 20.8, -6.2, 6.2), QS.streifen(sQ3 + 20.8, QB[1] - .8, -6.2, 6.2)])
pfl = pfl.difference(unary_union(G.loecher).buffer(.3))
rand_pfl = [np.array(g.exterior.segmentize(2.0).coords)[:, :2] for g in pfl.geoms]
G.netz(((12, 2.0), (36, 4.5), (120, 11.0), (420, 24.0), (1e9, 46.0)), linien=rand_pfl, fein=[(ORTE[n], k_) for n, (_, k_) in orte_form.FLAECHEN.items()] + [(Point(ort(*orte_form.HUEGEL[:2])).buffer(118), 3.5), (Polygon([ort(*q) for q in ((1700, 2660), (2040, 2660), (2050, 3015), (1700, 3015))]), 3.0)])
sag("Gelände", len(G.f), "Höhe", G.v[:, 2].min().round(1), G.v[:, 2].max().round(1))


def walddichte(P, z):
    """0 bis 1: im Osten und Westen und an den Hängen dichter Wald, in der Ebene einzelne Gehölze, in der Stadt nichts."""
    x, y = P[:, 0] + UX, P[:, 1] - UZ
    d = rauschen(P / 190, 7) * .75 + rauschen(P / 60, 8) * .25 + .22 * stufe(3, 24, z) - .4 * stufe(230, 420, z)
    d = d - .5 * (1 - stufe(1150, 1400, np.hypot(x - 330, y)))
    for a, b, c, e in ((930, -400, 1200, 360), (490, 1270, 710, 1400), (230, 1510, 590, 2030), (1600, -1360, 2190, 2160), (-420, -3180, 150, -1310)):
        d = d - .5 * ((x > a - 15) & (x < c + 15) & (y > b - 15) & (y < e + 15))
    return stufe(.50, .58, d) * stufe(-185, -150, x)


cv = np.zeros((len(G.v), 4))
strassen_rand = shapely.boundary(unary_union(G.loecher))
d = shapely.distance(strassen_rand, shapely.points(G.v[:, :2]))
for n_, f_ in ORTE.items():  # im Bergland behält UmlandNaht den Boden der Orte
    if n_ in ("aussicht", "skidorf"):
        d = np.where(shapely.contains_xy(f_.buffer(2.5), G.v[:, 0], G.v[:, 1]), np.minimum(d, 7.2), d)
d = np.where(shapely.contains_xy(unary_union([trog.buffer(1.0)] + [q.buffer(1.0) for q in portale]), G.v[:, 0], G.v[:, 1]), 9, d)
cv[:, 0] = np.clip(d / 8, 0, 1)
nass = (flussufer(G.v[:, :2]) < 60) | (G.v[:, 0] + UX < -195)
cv[:, 1] = np.where(nass, np.clip((G.v[:, 2] - WASSER) / 6, 0, 1), 1.0)
cv[:, 2] = walddichte(G.v[:, :2], G.v[:, 2])
cv[:, 3] = 1
n = ecknormalen(G.v, G.f)
mitte = G.v[G.f].mean(1)
istp = shapely.contains_xy(pfl, mitte[:, 0], mitte[:, 1])
ort_f = np.full(len(G.f), -1)
for i_, f_ in enumerate(ORTE.values()):
    ort_f[shapely.contains_xy(f_, mitte[:, 0], mitte[:, 1])] = i_
netz["gelaende"].add("gelaende", G.v, G.f[~istp & (ort_f < 0)], n, G.v[:, :2], cv)
for i_, n_ in enumerate(ORTE):  # eigener Belag aus tools/orte_boden.py
    netz["gelaende"].add("ort_" + n_, G.v, G.f[~istp & (ort_f == i_)], n, G.v[:, :2], cv)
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


s = np.arange(0, fluss.s_bei(*ort(-100, 1225)) + 1, 12.0)
q = [np.c_[fluss.xy(s, o), np.full(len(s), WASSER)] for o in (19.0, -19.0)]
netz["gelaende"].zug(np.stack(q[::-1], 1), "flusswasser")
s = np.arange(-5000, 5001, 250.0)  # Meer
q = [np.stack([np.full(len(s), x - UX), UZ + s, np.full(len(s), WASSER)], 1) for x in (-104, -350, -700, -1200, -2500, -6000)]
for a, b in zip(q[:-1], q[1:]):
    netz["gelaende"].zug(np.stack([a, b], 1), "flusswasser")
_, _n, *_r = netz["gelaende"].daten("flusswasser")
assert (_n[:, 2] > .9).all(), "Wasser zeigt nach unten"

# --- Brücken ----------------------------------------------------------------------------------------------------------------
m = Muster()
br.vorlagen(m)
bn = netz["bruecken"]
for st, (r0, r1), decks, pf, h, stahl, form, kappe in BALKEN:
    for a, b in decks:
        u = br.balkenbruecke(bn, m, st, r0, r1, a, b, pf, boden, h, 2 if b - a > 7 else 1, stahl, form, kappe=kappe)
    for r, k in ((r0, 1), (r1, -1)):
        br.widerlager(bn, st, r, k, decks[0][0], decks[-1][1], u, G.hoehe)
        if len(decks) > 1:
            br.zug(bn, st, np.sort(np.array([r, r - k * .55])), [(-2.0, .10), (2.0, .10), (2.0, -3), (-2.0, -3)], BETON)
for r, k, o in ((LB[0], 1, 6.75), (LB[1], -1, -6.75)):
    a, b = R.xy(r - k * 1.5, o), R.xy(r + k * 10.4, o)
    br.boeschungstreppe(bn, m, (*a, float(boden(a)[0]) + .05), (*b, float(boden(b)[0]) + .05))
# Unterführungen: Rahmen je Fahrtrichtung, dazwischen ein Lichtschlitz, davor Trogwände
KRONEN = []
for st, _, t0, t1, u0, u1 in TROEGE:
    for a, b in ((-16.5, -2.0), (2.0, 16.5)):
        br.rahmendecke(bn, m, A, u0, u1, a, b, .95, 1.1)
    c_ = kreuzung(A, st)[1]
    zd = float(A.z((u0 + u1) / 2)) - .95
    print("Durchfahrt", round(min(zd - float(st.z(q)) for q in np.linspace(c_ - 17, c_ + 17, 9)), 2))
    for k in (-1, 1):
        def krone(s, k=k, st=st, c_=c_, zd=zd):
            z = G.hoehe(st.xy(s, k * (SW + 1.2))) + .10
            return np.where(np.abs(np.asarray(s) - c_) < 17.7, zd - .14, np.maximum(z, st.z(s) + .16))
        fuss = lambda s, st=st: st.z(s) - .5
        br.trogwand(bn, st, t0, c_ - 17.7, k * SW, k, krone, fuss)
        br.trogwand(bn, st, c_ + 17.7, t1, k * SW, k, krone, fuss)
        s = st.zwischen(c_ - 17.7, c_ + 17.7, 2.0)
        d0 = zd - st.z(s)
        br.zug(bn, st, s, [(k * SW, -.5), (k * SW, d0), (k * (SW + .75), d0), (k * (SW + .75), -.5)], BETON)
        for q0, q1 in ((c_ - 56, c_ - 19.2), (c_ + 19.2, c_ + 56)):  # Geländer, wo es tief genug hinuntergeht
            n = int((q1 - q0) / 2)
            for i in range(n):
                q = q0 + (i + .5) * (q1 - q0) / n
                p = st.xy(q, k * (SW + .23))
                z = krone(np.array([q - 1, q, q + 1]))
                if z[1] - st.z(q) > .9:
                    m.setze("gelaender", (*p, z[1] + .16), float(st.winkel(q)), math.atan2(z[2] - z[0], 2))
        for y in np.arange(-14.5, 15, 5.8):
            if abs(y) > 1.5:
                m.setze("tunnelleuchte", (*st.xy(c_ + y, k * (SW - .07)), zd - .32), float(st.winkel(c_ + y)) + (math.pi if k > 0 else 0))
# Steinbogenbrücke der Stadtstraße
br.bogenbruecke(bn, S, BB0, 3, 15.0, 2.2, -5.56, 5.56, -1.35, [2.35, 2.85, 2.35], -2.6, 1.05)
sag("Brücken")

# --- Tunnel zum Hauptbahnhof ------------------------------------------------------------------------------------------------
tn = netz["tunnel"] = Netz()
TB, TH = 5.2, 4.95  # halbe lichte Breite, lichte Höhe über der Fahrbahn
s = N4.zwischen(ROHR[0] + .4, ROHR[1] - .4, 4.0)
quer = [(-4.02, -.05), (-4.02, .12), (-4.06, .15), (-TB, .17), (-TB, 3.0), (-TB, TH - .7), (-TB + .7, TH), (TB - .7, TH), (TB, TH - .7), (TB, 3.0), (TB, .17), (4.06, .15), (4.02, .12), (4.02, -.05)]
stoffe = ["bordstein", "bordstein", "gehwegplatten", "fliesen", BETON, BETON, BETON, BETON, BETON, "fliesen", "gehwegplatten", "bordstein", "bordstein"]
ringe = N4.ringe(s, quer)
tn.zug(ringe[:, ::-1], BETON, mats=stoffe[::-1])
probe = [q for q in tn.teile["fliesen"]][0]
if ((N4.xy(N4.lot(probe[0])[0]) - probe[0][:, :2]) * probe[1][:, :2]).sum() < 0:  # Flächen zeigen nach innen
    tn.teile.clear()
    tn.zug(ringe, BETON, mats=stoffe)
for q in np.arange(ROHR[0] + 9, ROHR[1] - 8, 8.0):
    for k in (-1, 1):
        x = N4.bei(q, k * (TB - .42), TH - .55)
        m.setze("tunnelleuchte", x, float(N4.winkel(q)) + (math.pi if k > 0 else 0))
for q in np.arange(ROHR[0] + 60, ROHR[1] - 40, 120.0):
    x = N4.bei(q, TB - .22, .17)
    m.setze("notruf", x, float(N4.winkel(q)) + math.pi)
for r, k in ((ROHR[0], 1), (ROHR[1], -1)):  # Portale: Quaderwand mit Betonrahmen
    c = N4.bei(r + k * .45, 0)
    M = lage((c[0], c[1], 0), float(N4.winkel(r)) + math.pi / 2)  # lokal x quer zur Straße
    z0, z1 = float(N4.z(r)), FLACH + 1.0
    for a, b in ((-PORTAL, -TB - .5), (TB + .5, PORTAL)):
        bn.kasten((a, -.45, z0 - 1.5), (b, .45, z1), "sandstein_quader", 0, M)
        bn.kasten((a, -.62, z0 - 1.5), (b, .62, z0 + .5), "stein_werk", .03, M)
    bn.kasten((-TB - .5, -.45, z0 + TH), (TB + .5, .45, z1), "sandstein_quader", 0, M)
    bn.kasten((-PORTAL - .1, -.62, z1), (PORTAL + .1, .62, z1 + .22), "stein_werk", .04, M)
    for a in (-TB - .5, TB):
        bn.kasten((a, -.6, z0 - .5), (a + .5, .6, z0 + TH), BETON, .02, M)
    bn.kasten((-TB - .5, -.6, z0 + TH), (TB + .5, .6, z0 + TH + .5), BETON, .02, M)
    p = lambda a: M[:3, :3] @ np.array([a, k * .3, 0]) + M[:3, 3]
    for a in np.arange(-PORTAL + 1, PORTAL, 2.0):
        m.setze("gelaender", (*p(a)[:2], z1 + .22), float(N4.winkel(r)) + math.pi / 2)
TUNNEL = NS.streifen(ROHR[0] - .5, ROHR[1] + .5, -6, 6)


def in_tunnel(ziel, quelle):
    """Fahrbahn und Markierung im Tunnel kommen in ein eigenes Netz: dort scheint keine Sonne."""
    for mat, ps in list(quelle.teile.items()):
        neu = []
        for v, n, uv, c, f in ps:
            q = v[f].mean(1)
            k = shapely.contains_xy(TUNNEL, q[:, 0], q[:, 1])
            if k.any():
                ziel.teile.setdefault(mat, []).append((v, n, uv, c, f[k]))
                f = f[~k]
            neu.append((v, n, uv, c, f))
        quelle.teile[mat] = neu


netz["tunnelmarke"] = Netz()
in_tunnel(tn, netz["fahrbahn"])
in_tunnel(netz["tunnelmarke"], netz["markierung"])
sag("Tunnel")

# --- Ausstattung ----------------------------------------------------------------------------------------------------------------
au = netz["ausstattung"]
A_ZU = [(q[0] - .3, q[1] + .3) for q in A_LUFT]
for a, b in luecken(62, A.L - 62, A_ZU + [(sA2 - 1.2, sA2 + 1.2), (sA3 - 1.4, sA3 + 1.4)]):
    br.schutzwand(au, A, a, b, 0, 0, lambda p: boden(p) + .02)
    m.reihe("wandreflektor", A, a, b, 0, 50, .90, math.pi / 2, hoehe=boden)


def abschnitte(st, off, ok, schritt=2.0, von=0.0, bis=None):
    """Zusammenhängende Stationen, an denen ok(Stationen, Punkte) gilt."""
    s = np.arange(von, (st.L if bis is None else bis), schritt)
    k = ok(s, st.xy(s, off))
    r = np.flatnonzero(np.diff(np.r_[0, k.astype(int), 0]))
    return [(s[a], s[b - 1]) for a, b in zip(r[::2], r[1::2]) if s[b - 1] - s[a] > 12]


alle_zu = unary_union([GA.flaeche, FB_FL, trog]).buffer(.45)
frei_von = lambda s, p: ~shapely.intersects_xy(alle_zu, p[:, 0], p[:, 1])
an_bruecke = lambda st, q, bs: min([abs(q - t) for b in bs for t in b] + [99]) < 4
for k in (-1, 1):  # Mittelpfeiler der Brücken zusätzlich mit Stahlplanke
    for q in (sA2, sA3):
        br.leitplanke(au, m, A, q - 32, q + 32, k * 1.05, k, 0, boden)
    for a, b in abschnitte(A, k * 17.15, frei_von, von=64, bis=A.L - 64):
        for a, b in luecken(a, b, A_ZU):
            if b - a > 12:
                br.leitplanke(au, m, A, a, b, k * 17.15, -k, 0, boden, (not an_bruecke(A, a, A_LUFT), not an_bruecke(A, b, A_LUFT)))
for n, q in RAMPEN.items():  # Außenseite der Rampen
    zu = [RAMPE_BAHN[n]] if n in RAMPE_BAHN else []
    s0, s1 = (14, q.L - 16 - (q.rest and q.rest + 8)) if q.ab else (16, q.L - 14)
    for a, b in luecken(s0, s1, [(x - .3, y + .3) for x, y in zu]):
        br.leitplanke(au, m, q, a, b, -3.6, 1, 0, boden, (not an_bruecke(q, a, zu), not an_bruecke(q, b, zu)))
    for a, b in luecken(70 if q.ab else 20, q.L - (20 + q.rest if q.ab else 70), [(x - 12, y + 12) for x, y in zu]):
        m.reihe("leitpfosten", q, a, b, 3.7, 25, 0, 0, hoehe=boden)
LAND_ST = [(R, 92, R.L, (LB, RB1, RB2)), (Q, qx(560), Q.L, (QB,)), (Q, 0, qx(160), ()), (S, 0, sy(-125), ()), (S, sy(575), S.L, (BB,)), (T, 0, T.L, ()), (N4, 0, ROHR[0] - 1, ()), (N4, ROHR[1] + 1, N4.L, ()),
           (F, 0, F.L, ()), (V, 0, V.L, ()), (W5, 0, W5.L, ()), (X6, 88, X6.L, ()), (V6, 88, V6.L, ()), (KO, 88, KO.L, (KB,)),
           (SK, 0, SK.L, ()), (AP, 0, AP.L - 4, ()), (ST, 0, ST.L - 24, ())]
for st, s0, s1, bs in LAND_ST:
    for k in (-1, 1):
        def steil(s, p, st=st, k=k):  # Planke, wo es neben der Straße tief hinuntergeht
            g = np.maximum(st.z(s) - G.hoehe(st.xy(s, k * 9.0)), .8 * (st.z(s) - G.hoehe(st.xy(s, k * 13.0)))) > 1.7
            g = np.convolve(g, np.ones(9), "same") > 0
            return g & frei_von(s, p)
        zu = [(b[0] - .3, b[1] + .3) for b in bs]
        planken = [(a, b) for x, y in abschnitte(st, k * 4.62, steil, von=s0, bis=s1) for a, b in luecken(x, y, zu) if b - a > 14]
        for a, b in planken:
            br.leitplanke(au, m, st, a, b, k * 4.62, -k, 0, boden, (not an_bruecke(st, a, bs), not an_bruecke(st, b, bs)))
        for a, b in luecken(s0 + 8, s1 - 8, zu + planken):
            if b - a > 12:
                m.reihe("leitpfosten", st, a, b, k * 4.85, 25, 0, 0 if k < 0 else math.pi, hoehe=boden)
        for a, b in planken:
            m.reihe("wandreflektor", st, a, b, k * 4.62, 25, .76, math.pi / 2, hoehe=boden)
for s in np.arange(70, A.L - 70, 50.0):
    for k in (-1, 1):
        p = A.xy(s, k * 17.85)
        if not shapely.intersects_xy(alle_zu, *p) and not any(a - 3 < s < b + 3 for a, b in A_LUFT):
            m.setze("leitpfosten", (*p, float(boden(p)[0])), float(A.winkel(s)) + (0 if k < 0 else math.pi))
# Lärmschutz zwischen Autobahn und Stadt
br.laermschutz(au, A, ax(310), UF[0] - .15, 19.4, boden, 4.0)
br.laermschutz(au, A, UF[1] + .15, ax(452), 19.4, boden, 4.0)
for s, k in [(q, k) for q in np.arange(260, A.L - 200, 780.0) for k in (-1, 1)]:
    p = A.xy(s, k * 18.6)
    if not shapely.intersects_xy(alle_zu.buffer(1.5), *p) and not any(a - 25 < s < b + 25 for a, b in A_LUFT):
        m.setze("notruf", (*p, float(boden(p)[0])), float(A.winkel(s)) + (math.pi if k < 0 else 0) + math.pi)
NASE = {}
for n, q in RAMPEN.items():
    if q.ab:
        st = np.arange(0, q.naht, 1.0)
        p_ = q.xy(st, 3.4)
        drin = shapely.contains_xy(GA.flaeche, p_[:, 0], p_[:, 1]) & (np.abs(A.lot(q.xy(st, 1.95))[1]) > 14.3)
        s = st[drin][-1] + 2.5
        p = (q.xy(s, 3.6) + A.xy(A.s_bei(*q.xy(s, 3.6)), q.k * 16.9)) / 2
        m.setze("nasenpoller", (*p, float(boden(p)[0])), 0)
        NASE[n] = (p, float(boden(p)[0]))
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
GVF, VS = ("vorfahrt_achten", .9, .78, dreieck), ("vorfahrtstrasse", .84, .84, raute)


def steh(st, s, off, vor, tafeln, hoehe=2.2, dreh=0.0):
    """Schild neben der Straße. vor = +1: gilt in Laufrichtung, -1: für den Gegenverkehr."""
    p = st.xy(s, off)
    w = float(st.winkel(s)) + (0 if vor > 0 else math.pi) + dreh
    if shapely.intersects_xy(geh_b, *p):
        z = float(zB(p[None])[0]) + .13
    else:
        z = float(boden(p)[0])
    br.schild(sn, p[0], p[1], z, w, tafeln, hoehe)
STUFEN = []  # Wegweiser stehen vor der Kreuzung rechts der Fahrbahn
belegt_schild = []
sperre = unary_union([GA.flaeche, GB.flaeche]).buffer(.35)
BR = {id(A): A_LUFT, id(R): (LB, RB1, RB2), id(Q): (QB,), id(KO): (KB,), id(S): (BB,)}


def frei_an(st, s, off, weit=0):
    """Platz neben der Straße: nicht auf Fahrbahn, Brücke oder im Einschnitt."""
    p = st.xy(s, off)
    if any(a - 4 < s < b + 4 for a, b in BR.get(id(st), ())) or not 1 < s < st.L - 1:
        return False
    return not shapely.intersects_xy(unary_union([sperre, trog]) if weit == 0 else unary_union([sperre, trog]).buffer(weit), *p) and min([np.linalg.norm(p - q) for q in belegt_schild] + [9]) > 1.6


def stell(st, s, off, vor, tafeln, hoehe=2.2, weit=0, zurueck=0, spiel=40):
    """Wie steh, sucht aber entgegen der Fahrtrichtung den nächsten freien Platz."""
    for d in np.arange(zurueck, spiel, 2.0):
        for o in (0, 1.2):
            if frei_an(st, s - vor * d, off + np.sign(off) * o, weit):
                belegt_schild.append(st.xy(s - vor * d, off + np.sign(off) * o))
                return steh(st, s - vor * d, off + np.sign(off) * o, vor, tafeln, hoehe)
    print("kein Platz:", tafeln[0][0], round(s), off)


namen_ = dict(ring=R, stadtstrasse=S, tunnelstrasse=N4, weststrasse=F, talstrasse=T, querstrasse=Q, verbinder=V, wohnviertel=X6, weststadt=W5, skizubringer=V6,
              skidorf=SK, aussicht=AP, dorfstrasse=DO, steinbruch=ST, raststaette=RA, hofweg=HW)
halb = {id(R): LS, id(S): SS, id(N4): NS, id(F): FS_, id(T): TS, id(Q): QS, id(V): VS_, id(X6): XS, id(W5): WS, id(V6): V6S, id(KO): KS,
        id(SK): SKS, id(AP): APS, id(DO): DOS, id(ST): STS, id(RA): RAS, id(HW): HWS}
am_rand = lambda st, s, vor, d=1.9: -vor * (float(np.abs((halb[id(st)].a if vor > 0 else halb[id(st)].b)(np.array([s])))[0]) + d)
MUENDUNG = {k: [] for k in halb}
for n, t in VERLAUF["schilder"]["knoten"].items():
    h_, q_ = namen_[t["haupt"]], namen_[t["neben"]]
    anfang = not (t.get("ende") or t["neben"] == "skizubringer")
    s = h_.s_bei(*(q_.p[0] if anfang else q_.p[-1]))
    k = float(np.sign(h_.lot(q_.xy(20.0 if anfang else q_.L - 20.0))[1]))
    MUENDUNG[id(h_)].append(s)
    for vor, r in ((1, "plus"), (-1, "minus")):
        o = am_rand(h_, s - vor * 60, vor, 2.3)
        stell(h_, s - vor * 60, o, vor, [("w_%s_%s_%s" % (n, r, "l" if k * vor > 0 else "r"), 2.5, 1.5, None)], 1.7, .9)
        stell(h_, s - vor * 26, am_rand(h_, s - vor * 26, vor, 1.3), vor, [VS])
    e, vor = (0, -1) if anfang else (q_.L, 1)
    stell(q_, e - vor * 42, am_rand(q_, e - vor * 42, vor, 2.3), vor, [("w_%s_ende_%s" % (n, "l" if k > 0 else "r"), 2.5, 1.5, None)], 1.7, .9)
    stell(q_, e - vor * 8, am_rand(q_, e - vor * 8, vor, 1.3), vor, [GVF])
# Autobahn
kopf = {-1: "nord", 1: "sued"}
for n, q in RAMPEN.items():
    k, d_ = q.k, -q.k  # Fahrtrichtung entlang der Stationen
    if not q.ab:
        steh(q, 14, -4.4, 1, [("autobahn", .9, .9, None)], 2.0)
        steh(q, 11, 4.4, -1, [K("einfahrt_verboten")])
        for vor in (1, -1):  # blauer Wegweiser an der Querstraße
            s = q.quer.s_bei(*q.p[0])
            seite = float(np.sign(q.quer.lot(q.xy(20.0))[1]))
            if q.quer is W5 and vor > 0:
                continue
            stell(q.quer, s - vor * 32, am_rand(q.quer, s - vor * 32, vor, 2.3), vor, [("w_a8_%s_%s" % (kopf[k], "l" if seite * vor > 0 else "r"), 2.5, 1.1, None)], 1.8, .9)
            stell(q.quer, s - vor * 24, am_rand(q.quer, s - vor * 24, vor, 1.3), vor, [VS])
        continue
    keil = q.sA + q.vor * (q.u[1] + q.u[2] + q.u[3])  # hier beginnt der Ausfädelungsstreifen
    s = keil + d_ * 12
    while any(a - 8 < s < b + 8 for a, b in A_LUFT):
        s += d_ * 4
    br.schilderbruecke(sn, A, s, k * 1.25, k * 21.5, float(A.winkel(s)) + (0 if d_ > 0 else math.pi), [("a_gerade_" + kopf[k], k * 7.6, 6.6, 3.0), ("a_ausfahrt_%d" % q.nr, k * 15.4, 6.2, 3.0)], boden)
    for weit in (1000, 500):  # Vorwegweiser, bei dicht folgenden Ausfahrten erst 500 m vorher
        gut = [o for o in (20.6, 22.5, 24.5) if 40 < keil - d_ * weit < A.L - 40 and frei_an(A, keil - d_ * weit, k * o, 1.9)]
        if gut:
            steh(A, keil - d_ * weit, k * gut[0], d_, [("a_vorweg_%d_%d" % (q.nr, weit), 4.2, 3.4, None)], 1.9)
            break
    else:
        print("kein Platz: Vorwegweiser", n)
    for w, t in ((100, "bake1"), (200, "bake2"), (300, "bake3")):
        if frei_an(A, keil - d_ * w, k * 18.5, .2):
            steh(A, keil - d_ * w, k * 18.5, d_, [(t, .32, 1.05, None)], .55)
    p, z = NASE[n]
    p = q.xy(q.lot(p)[0] + 7, 0)
    p = NASE[n][0] + unit(p - q.xy(q.lot(NASE[n][0])[0], 0)) * 6
    br.schild(sn, *p, float(boden(p)[0]), float(A.winkel(A.s_bei(*p))) + (0 if d_ > 0 else math.pi), [("ausfahrt", 2.6, 1.15, None)], 1.5)
    steh(q, q.L - q.rest - 9, -4.1, 1, [GVF])
    steh(q, q.L - q.rest - 100, -4.6, 1, [K("tempo60")])
for k in (-1, 1):
    d_ = -k
    anf = 0 if d_ > 0 else A.L
    ende = A.L - anf
    stell(A, anf + d_ * 130, k * 18.6, d_, [("autobahn", .9, .9, None)], 2.0)
    for s, t in ((anf + d_ * 330, "tempo130"), (sA3 + d_ * 520, "tempo130"), (sA4 + d_ * 560, "tempo130"), (ende - d_ * 620, "tempo100"), (ende - d_ * 420, "tempo80"), (ende - d_ * 230, "tempo60")):
        stell(A, s, k * 18.6, d_, [(t, .9, .9, kreis(.45))], 2.0)
# Kreisverkehre
for i, c in enumerate(KV):
    for st, name in [(q, n) for q, n in ((X6, "wohnviertel"), (VF, "vorfeld"), (V6, "skizubringer"), (KO, "kueste_ost"), (SF, "strandflughafen")) if np.linalg.norm(q.p[0] - c) < 30]:
        b_ = 5.6 if st.L > 180 else 5.2
        steh(st, 31.5, b_ + 1.4, -1, [GVF, K("kreisverkehr")])
        steh(st, 33.5, 0, 1, [("z_" + name, 1.9, .5, None)], .9)
    s, vor = (31.5, 1) if i == 0 else (A.L - 31.5, -1)
    steh(A, s, 0, vor, [("z_autobahn", 1.9, .5, None)], .9)
    steh(A, s, vor * 11.8, -vor, [GVF, K("kreisverkehr")])
# Richtungstafeln in engen Kurven, davor Tempo 70
for st, s0, s1, bs in LAND_ST:
    s = np.arange(s0 + 14, s1 - 14, 4.0)
    if len(s) < 8:
        continue
    w = (np.unwrap(st.winkel(s + 10)) - np.unwrap(st.winkel(s - 10))) / 20
    r = np.flatnonzero(np.diff(np.r_[0, (np.abs(w) > 1 / 115).astype(int), 0]))
    for a, b in zip(r[::2], r[1::2]):
        if (b - a) * 4 < 32:
            continue
        k = -np.sign(w[(a + b) // 2])  # Außenseite
        for q in np.linspace(s[a] + 4, s[b - 1] - 4, max(3, int((b - a) * 4 / 16))):
            if frei_an(st, q, k * 6.2, .5) and min([abs(q - x) for x in MUENDUNG[id(st)]] + [99]) > 16:
                belegt_schild.append(st.xy(q, k * 6.2))
                for vor in (1, -1):
                    steh(st, q + vor * .06, k * 6.2, vor, [("kurve_" + ("l" if -k * vor > 0 else "r"), .5, .5, None)], .75, vor * .25 * k)
        for vor, q in ((1, s[a] - 60), (-1, s[b - 1] + 60)):
            if s0 + 30 < q < s1 - 30:
                stell(st, q, am_rand(st, q, vor, 1.3), vor, [K("tempo70")])
# Ortstafeln, Stadt
for st, s, vor in ((S, sy(138), 1), (S, sy(572), -1), (Q, qx(166), 1), (Q, qx(556), -1)):
    w = am_rand(st, s, vor, 2.3)
    stell(st, s, w, vor, [("ortstafel", 2.4, 1.0, None)], 1.9, .6)
    stell(st, s, -w, -vor, [("ortsende", 2.4, 1.0, None)], 1.9, .6)
steh(S, sy(-112), -6.2, 1, [K("hoehe"), K("tempo50")])
steh(S, sy(112), 6.2, -1, [K("hoehe")])
for vor in (1, -1):
    steh(T, sTA - vor * 100, -vor * 6.2, vor, [K("hoehe"), K("tempo50")])
GV = lambda n: (n, .6, .6, None)
for st, s, w in ZEBRA:
    if st is not E:
        steh(st, s - 2.4, -w - .5, 1, [GV("fussgaenger")])
        steh(st, s + 2.4, w + .5, -1, [GV("fussgaenger")])
steh(Q, qx(400) - 21.5, -6.3, 1, [GVF])
steh(Q, qx(400) + 21.5, 6.3, -1, [GVF])
steh(S, sy(222), -6.3, 1, [VS])
steh(S, sy(278), 6.3, -1, [VS])
steh(E, 10.6, -4.2, 1, [("einbahn", .9, .32, None), K("tempo30")])
steh(E, 10.6, 2.5, 1, [("einbahn", .9, .32, None)])
steh(E, E.L - 10.6, 2.5, -1, [K("einfahrt_verboten")])
steh(E, E.L - 10.6, -4.2, -1, [K("einfahrt_verboten")])
steh(E, E.L - 17.5, -4.2, 1, [GVF])
steh(E, 40, -4.1, 1, [("parken", .6, .6, None)])
steh(S, sy(182), -6.3, 1, [("parken", .6, .6, None)])
sag("Ausstattung", {k: len(v) for k, v in m.plaetze.items()})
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
zeile((400 + FS + AN, 250 + FQ), (524, 250 + FQ), 5)        # östlicher Block
zeile((400 + FS, 552), (400 + FS, 250 + FQ + AN), 6)
zeile((400 - FS - AN, 250 - FQ), (186, 250 - FQ), 7)        # Südseite
zeile((524, 250 - FQ), (400 + FS + AN, 250 - FQ), 8)
zeile((400 + FS, 250 - FQ - AN), (400 + FS, 156), 9)
zeile((400 - FS, 156), (400 - FS, 250 - FQ - AN), 10)
zeile((EW, EN), (400 - FS - AN, EN), 11)                    # Nordseite der Einbahnstraße
zeile((400 - FS, EN + AN), (400 - FS, 552), 12)
zeile((EW, 250 + FQ + AN), (EW, EN - .1), 13)
zeile((186, 250 + FQ), (EW - AN, 250 + FQ), 15)
ECKEN = [((400 - FS, 250 + FQ), (-1, 1)), ((400 - FS, ES_), (-1, -1)), ((EO, ES_), (1, -1)), ((EO, 250 + FQ), (1, 1)), ((400 + FS, 250 + FQ), (1, 1)),
         ((400 - FS, 250 - FQ), (-1, -1)), ((400 + FS, 250 - FQ), (1, -1)), ((400 - FS, EN), (-1, 1)), ((EW, 250 + FQ), (-1, 1))]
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

frei = unary_union([GA.flaeche.buffer(5), FB_FL.buffer(2.2), trog.buffer(3), HAUS.buffer(3), unary_union(br_a).buffer(6), unary_union(br_b).buffer(6)] + [q.buffer(2) for q in portale]
                   + [q.buffer(1.5) for q in ORTE.values()] + [Point(ort(*orte_form.HUEGEL[:2])).buffer(116)])  # Bäume der Orte setzt tools/orte_plan.py
shapely.prepare(frei)
baeume = []  # [Art, x, y, z, Drehung, Größe]


def baum(art, p, groesse, tief=.05):
    baeume.append([art, round(float(p[0]), 2), round(float(p[1]), 2), round(float(boden(np.array(p)[None])[0]) - tief, 2), round(float(rng.random() * 360), 1), round(float(groesse), 3)])


frei2 = frei.buffer(2)
shapely.prepare(frei2)
LAUB = ("linde_strasse_a", "linde_strasse_b", "ahorn_strasse_a", "ahorn_strasse_b")
sicht = [(id(h), s) for h, l in ((R, MUENDUNG[id(R)]), (F, MUENDUNG[id(F)]), (N4, MUENDUNG[id(N4)]), (S, MUENDUNG[id(S)]), (T, MUENDUNG[id(T)]), (V, MUENDUNG[id(V)])) for s in l]  # Sichtfelder der Kreuzungen
for st, s0, s1, off, schritt, voll in ((R, 60, R.L, 8.8, 17.0, .72), (Q, 30, qx(160), 8.2, 14.0, 1), (Q, qx(575), Q.L - 30, 8.6, 15.0, .8), (S, 30, sy(-130), 8.6, 16.0, .8), (S, sy(590), S.L - 30, 8.6, 16.0, .8),
                                       (T, 40, T.L - 30, 8.4, 16.0, .7), (F, 30, F.L - 20, 8.4, 15.0, .85), (V, 30, V.L - 30, 8.4, 16.0, .7), (N4, 40, N4.L - 40, 8.6, 17.0, .7), (KO, 90, KO.L - 30, 9.0, 24.0, .5)):
    s = np.arange(s0, s1, schritt)
    for k in (-1, 1):  # lockere Alleen, in den Bergen und an den Kreuzungen keine
        p = st.xy(s + rng.uniform(-1.5, 1.5, len(s)), k * (off + rng.uniform(0, .8, len(s))))
        h = G.hoehe(p)
        gut = (rng.random(len(s)) < voll) & (np.abs(h - st.z(s)) < 2.5) & (h < 14) & ~shapely.intersects_xy(frei2, p[:, 0], p[:, 1]) & (flussufer(p) > 20)
        for i in np.flatnonzero(gut):
            if min([abs(s[i] - q) for j, q in sicht if j == id(st)] + [99]) > 32:
                baum(LAUB[rng.integers(4 if off < 8.5 else 3)], p[i], rng.uniform(.92, 1.25))
strassenbaeume = []
for st, s, off in [(S, sy(y), k * 7.4) for y in (186, 204, 298, 322, 392, 416, 440, 464, 488, 512, 536) for k in (-1, 1)] + [(Q, qx(x), k * 7.4) for x in (246, 268, 290, 312, 334, 356, 446, 470, 494, 518) for k in (-1, 1)]:
    p = st.xy(s, off)
    if min(np.linalg.norm(p - f_) for f_ in furt) > 5:
        strassenbaeume.append([LAUB[rng.integers(2)], *p.round(2).tolist(), round(float(zB(p[None])[0]) + .12, 3), round(float(rng.random() * 360)), round(float(rng.uniform(.82, .98)), 2)])
        au.kasten((p[0] - .75, p[1] - .75, float(zB(p[None])[0]) + .05), (p[0] + .75, p[1] + .75, float(zB(p[None])[0]) + .142), "baumscheibe", .004)
# Wald nach walddichte; weit weg von den Straßen in weiterem Raster
u_ = UMRISS.bounds if hasattr(UMRISS, "bounds") else Polygon(UMRISS).bounds
strassen_ = shapely.simplify(unary_union([GA.flaeche, FB_FL]), 1.0)
shapely.prepare(strassen_)
WALD = []
for a, lo, hi in ((10.0, 0, 170), (15.0, 170, 420), (24.0, 420, 1e9)):
    gx, gy = np.meshgrid(np.arange(u_[0] + 12, u_[2] - 12, a), np.arange(u_[1] + 12, u_[3] - 12, a))
    g = np.c_[gx.ravel(), gy.ravel()] + rng.uniform(-.42 * a, .42 * a, (gx.size, 2))
    dw = shapely.distance(strassen_, shapely.points(g))
    g = g[(dw >= lo) & (dw < hi) & (flussufer(g) > 22)]
    g = g[~shapely.intersects_xy(frei.buffer(9), g[:, 0], g[:, 1])]
    z = np.concatenate([boden(q) for q in np.array_split(g, 24)])
    ok = (rng.random(len(g)) < walddichte(g, z) * .86) & (z > .6)
    if a > 20:
        ok &= rng.random(len(g)) < .9
    WALD += [[int(rng.integers(4)), round(float(x), 1), round(float(y), 1), round(float(h) - .1, 2), round(float(rng.random() * 6.28), 2), round(float(rng.uniform(.8, 1.35)), 2)] for (x, y), h in zip(g[ok], z[ok])]
sag("Wald", len(WALD))
straeucher = []


def strauch(art, p, tief, g):
    straeucher.append([art, *np.round(p, 2).tolist(), round(float(boden(np.array(p)[None])[0]) - tief, 2), round(float(rng.random() * 360)), round(float(g), 2)])


stadt_ = box(180, 120, 560, 600)
for kante_, abst in ((GA.flaeche, (9, 26)), (GB.flaeche.difference(stadt_), (7, 16))):
    for l in [x.exterior for x in (kante_.geoms if hasattr(kante_, "geoms") else [kante_])]:
        t = np.arange(0, l.length, 7.0)
        p = shapely.get_coordinates(shapely.line_interpolate_point(l, t + rng.uniform(-3, 3, len(t)))) + rng.uniform(-1, 1, (len(t), 2)) * abst[1]
        ok = (rauschen(p / 45, 12) > .52) & (shapely.distance(frei, shapely.points(p)) > abst[0] - 5) & (flussufer(p) > 19) & (p[:, 0] + UX > -170)
        for q in p[ok]:
            strauch(("hasel", "hartriegel", "hasel")[rng.integers(3)], q, .08, rng.uniform(.8, 1.5))
for s in np.arange(30, fluss.L - 30, 9.0):  # Ufergehölz
    for k in (-1, 1):
        p = fluss.xy(s, k * rng.uniform(21, 32))
        if p[0] + UX > -120 and rauschen(np.array([[s / 50, k * 3.3]]), 9)[0] > .45 and shapely.distance(frei, Point(p)) > 3:
            strauch(("hasel", "hartriegel")[rng.integers(2)], p, .1, rng.uniform(.9, 1.7))
for x_ in np.arange(240, 385, 12.0):  # Park im Innenhof des westlichen Blocks
    for y_ in np.arange(275, 345, 12.0):
        p = np.array([x_, y_]) + rng.uniform(-4, 4, 2)
        if rng.random() < .55 and shapely.distance(unary_union([HAUS, GARTEN]), Point(p)) > 3.5:
            gartenbaum.append((p, rng.uniform(.8, 1.15)))
for p, g_ in gartenbaum:
    if g_ > 0:
        baum(LAUB[(3, 0, 2)[rng.integers(3)]], p, g_)
    else:
        strauch(("hasel", "hartriegel")[rng.integers(2)], p, .05, -g_)
for c in KV:  # Bepflanzung der Kreisverkehre: ein großer Baum, darum niedrige Sträucher
    baum("linde_strasse_a", c, 1.2)
    for w in np.linspace(0, 2 * math.pi, 9)[:-1]:
        strauch("hartriegel", c + 7.5 * np.array([math.cos(w), math.sin(w)]) + rng.uniform(-.8, .8, 2), .05, rng.uniform(.4, .6))
sag("Bäume", len(baeume), "Sträucher", len(straeucher))

autos = []
LANG = {"bmw_e30": 4.4, "skoda_octavia": 4.9, "mercedes_sprinter": 6.9}
for st, s, o, dreh in PARK:
    if rng.random() < .62:
        p = st.xy(s, o)
        art = ("bmw_e30", "skoda_octavia", "skoda_octavia", "bmw_e30", "mercedes_sprinter")[rng.integers(5)]
        if all(np.linalg.norm(p - a_[1:3]) > (LANG[art] + LANG[a_[0]]) / 2 + .55 for a_ in autos):
            autos.append([art, *p.round(3).tolist(), round(float(zB(p[None])[0]), 3), round(math.degrees(float(st.winkel(s)) + dreh), 1)])
laternen = []
fest_b = GB.flaeche.buffer(.35)
for st, s0, s1, off, schritt in ((S, sy(118), sy(560), 6.5, 26), (Q, qx(200), qx(540), 6.5, 26), (S, sy(-112), sy(-90), 5.4, 22), (T, sTA - 92, sTA - 60, 4.9, 26), (T, sTA + 62, sTA + 96, 4.9, 26), (S, BB[0] - 14, BB[1] + 18, 5.1, 26),
                                 (R, 30, 90, 7.0, 28), (X6, 48, 90, 7.0, 28), (V6, 48, 90, 7.0, 28), (KO, 48, 90, 7.0, 28), (N4, ROHR[0] - 60, ROHR[0] - 12, 5.6, 24), (N4, ROHR[1] + 12, ROHR[1] + 60, 5.6, 24)):
    for i, s in enumerate(np.arange(s0, s1, schritt)):
        k = 1 if i % 2 else -1
        p = st.xy(s, k * (4.3 if s < sy(150) and st is S else off))
        if st is S and BB[0] - 1 < s < BB[1] + 1:
            continue
        if not shapely.intersects_xy(fest_b, *p) and min(np.linalg.norm(p - f_) for f_ in furt) > 2.5 and min([np.linalg.norm(p - np.array(b_[1:3])) for b_ in strassenbaeume] + [9]) > 2:
            h = float(zB(p[None])[0]) + .13 if shapely.intersects_xy(geh_b, *p) else float(boden(p)[0])
            laternen.append([*p.round(2).tolist(), round(h, 3), round(math.degrees(float(st.winkel(s))) + (90 if k < 0 else -90), 1)])
for c in KV:
    for w in np.linspace(0, 2 * math.pi, 7)[:-1] + .35:
        p = c + 28.2 * np.array([math.cos(w), math.sin(w)])
        if not shapely.intersects_xy(fest_b, *p):
            laternen.append([*p.round(2).tolist(), round(float(boden(p)[0]), 3), round(math.degrees(w) + 180, 1)])
for s in np.arange(30, E.L - 20, 24):
    p = E.xy(s, 2.55)
    laternen.append([*p.round(2).tolist(), round(float(zB(p[None])[0]) + .13, 3), round(math.degrees(float(E.winkel(s))) - 90, 1)])
deckel = [[*p.round(2).tolist(), round(float(zB(p[None])[0]), 3)] for p in [S.xy(sy(y), .9) for y in (165, 215, 285, 340, 395, 450, 505)] + [Q.xy(qx(x), -.9) for x in (260, 330, 460, 530)] + [E.xy(s, .2) for s in (45, 110, 200, 250)]]
sag("Ausgestattet: Autos", len(autos), "Laternen", len(laternen))
# --- Verkehr: geschlossene Rundkurse über das ganze Netz ---------------------------------------------------------------------
def bogen_(a, b, ta, tb, n=14):
    """Abbiegen: weiche Kurve von a (Richtung ta) nach b (Richtung tb)."""
    a, b = np.array(a, float), np.array(b, float)
    ta, tb = np.r_[ta, 0], np.r_[tb, 0]  # die Höhe läuft nur zwischen beiden Enden
    k = np.linalg.norm(b - a) * .5
    n = max(n, int(np.linalg.norm(b - a) / 2.5))
    u = np.linspace(0, 1, n)[1:-1, None]
    return (1 - u) ** 3 * a + 3 * (1 - u) ** 2 * u * (a + ta * k) + 3 * (1 - u) * u ** 2 * (b - tb * k) + u ** 3 * b


SPURLAGE = {id(S): 1.75, id(Q): 1.75, id(T): 1.8, id(HW): 1.35, id(AP): 1.75, id(DO): 1.75}
HALT = {"vor": 2, "links": 1, "kreis": 3, "auf": 1}  # wer Vorfahrt gewähren muss; die höhere Stufe wartet auf die niedrigere


def stueck(st, s0, s1, off=None):
    """Fahrspur auf einer Straße von Station s0 nach s1, rechts der Mitte."""
    d = 1 if s1 > s0 else -1
    s = np.linspace(s0, s1, max(3, int(abs(s1 - s0) / 4) + 1))
    if off is None:
        off = 0 if any(st is q for q in RAMPEN.values()) else E is st and .15 or -d * SPURLAGE.get(id(st), 1.85)
    return np.c_[st.xy(s, off), st.z(s)]


def rundkurs(name, teile, tempo, abstand):
    """teile: Fahrspuren (Punktlisten), Kreisverkehre ("kv", i) und Wartepunkte ("vor" ...) in Fahrtrichtung."""
    P, halte = [], []
    teile = teile + [teile[0]]
    kreis_ = wart = None
    for t in teile:
        if isinstance(t, str):
            wart = t
            continue
        if isinstance(t, tuple):
            kreis_ = KV[t[1]]
            continue
        if P:
            a, b = P[-1][-1], t[0]
            ta, tb = unit((a - P[-1][-2])[:2]), unit((t[1] - b)[:2])
            if wart or kreis_ is not None:
                halte.append((sum(map(len, P)) - 1, wart or "kreis"))
            if kreis_ is not None:
                w0 = math.atan2(*(a[:2] - kreis_)[::-1]) + .42
                w1 = math.atan2(*(b[:2] - kreis_)[::-1]) - .42
                w1 += 2 * math.pi * math.ceil((w0 - w1 + .02) / (2 * math.pi))
                w = np.linspace(w0, w1, max(3, int((w1 - w0) * KV_R / 2.5)))
                q = np.c_[kreis_ + KV_R * np.c_[np.cos(w), np.sin(w)], np.zeros(len(w))]
                tq = lambda x: np.array([-math.sin(x), math.cos(x)])
                P += [bogen_(a, q[0], ta, tq(w0)), q, bogen_(q[-1], b, tq(w1), tb)]
            else:
                P.append(bogen_(a, b, ta, tb))
        P.append(t)
        kreis_ = wart = None
    erster = len(P[0])
    p = np.concatenate(P[:-1] + [P[-1][:1]])
    p, soll = p[:, :2], p[:, 2]
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]
    assert np.linalg.norm(np.diff(p, axis=0), axis=1).max() < 7, (name, np.linalg.norm(np.diff(p, axis=0), axis=1).max(), p[np.linalg.norm(np.diff(p, axis=0), axis=1).argmax()])
    # unter und über Brücken liegen zwei Fahrbahnen: es gilt die, deren Höhe zur Straßenachse passt
    ga, gb = (shapely.contains_xy(g.flaeche.buffer(.05), p[:, 0], p[:, 1]) for g in (GA, GB))
    ha, hb = zA(p), zB(p)
    hb = np.where(ga | gb, hb, boden(p) + .02)  # Wendeplätze der Orte
    z = np.where(ga & (~gb | (np.abs(ha - soll) < np.abs(hb - soll))), ha, hb)
    return dict(name=name, tempo=tempo, abstand=abstand, p=p, z=z, s=s, halte=[(float(s[min(i, len(s) - 1)]), HALT[a]) for i, a in halte])


def auto_spur(i, k):
    """Autobahnspur i in Fahrtrichtung k (-1 Nord, 1 Süd) von Kreisverkehr zu Kreisverkehr."""
    return (30.5, A.L - 30.5, SPUR[i] * k) if k < 0 else (A.L - 30.5, 30.5, SPUR[i] * k)


r_ = {n: (stueck(q, 10.5, q.L - 1) if not q.ab else stueck(q, 1, q.L - q.rest - 10.5)) for n, q in RAMPEN.items()}
r_["ab5_nord"] = stueck(RAMPEN["ab5_nord"], 1, RAMPEN["ab5_nord"].L - 12)
a_an = lambda n: float(A.s_bei(*RAMPEN[n].p[0 if RAMPEN[n].ab else -1]))
rF, rV6, rN4, rT, rQe, rS, rV, rQa = (R.s_bei(*q) for q in (F.p[0], V6.p[-1], N4.p[0], T.p[0], Q.p[-1], S.p[0], V.p[0], Q.p[0]))
r2n, r2s = R.s_bei(*RAMPEN["auf2_nord"].p[0]), R.s_bei(*RAMPEN["ab2_sued"].p[-1])
fX, fW = F.s_bei(*X6.p[-1]), F.s_bei(*W5.p[-1])
sV, sT, nS = S.s_bei(*V.p[-1]), S.s_bei(*T.p[-1]), N4.s_bei(*S.p[-1])
q3n, q3s = Q.s_bei(*RAMPEN["auf3_nord"].p[0]), Q.s_bei(*RAMPEN["ab3_sued"].p[-1])
n4n, n4s = N4.s_bei(*RAMPEN["ab4_nord"].p[-1]), N4.s_bei(*RAMPEN["auf4_sued"].p[0])
sX, qX = sy(250), qx(400)
sEa, qEe = S.s_bei(*E.p[0]), Q.s_bei(*E.p[-1])
H, L_, J = 9.5, 13.0, 11.0  # Haltepunkt in der Nebenstraße, Punkt vor dem Linksabbiegen, Punkt hinter der Kreuzung
W0, W1 = 1.0, 26.5  # Straßen am Kreisverkehr beginnen hier
K_ = 31.0
c = stueck
rSK, rAP, rDO, rST, rRa, rRb, rHW = (R.s_bei(*q) for q in (SK.p[0], AP.p[0], DO.p[-1], ST.p[0], RA.p[0], RA.p[-1], HW.p[-1]))
tDO, vHW = T.s_bei(*DO.p[0]), V.s_bei(*HW.p[0])


def wende(st, tief, r):
    """Wendeschleife auf dem Platz am Ende einer Zufahrt, gegen den Uhrzeigersinn."""
    m_ = st.xy(st.L - .01) + st.richtung(st.L - .01) * tief
    w0 = float(st.winkel(st.L - .01))
    w = np.linspace(w0 - 2.0, w0 + 2.0, 26)
    p = m_ + r * np.c_[np.cos(w), np.sin(w)]
    return np.c_[p, np.full(len(p), float(st.z(st.L)))]


kurse = []
for i in (0, 1):
    kurse.append(rundkurs("a_%d" % i, [c(A, *auto_spur(i, -1)), ("kv", 1), c(A, *auto_spur(i, 1)), ("kv", 0)], (36.0, 31.0)[i], (420, 380)[i]))
rechts = 11.875
kurse += [
    rundkurs("ring_nord", [c(R, rF + J, r2n - L_), "links", r_["auf2_nord"], "auf", c(A, a_an("auf2_nord") + 25, a_an("ab5_nord") - 6, -rechts), r_["ab5_nord"], c(W5, 14, W5.L - H), "vor", c(F, fW - J, H), "vor"], 23.0, 430),
    rundkurs("ring_sued", [c(R, r2s - J, rF + L_), "links", c(F, H, fW - L_), "links", c(W5, W5.L - J, J), r_["auf5_sued"], "auf", c(A, a_an("auf5_sued") - 25, a_an("ab2_sued") + 6, rechts), r_["ab2_sued"], "vor"], 23.0, 430),
    rundkurs("kueste_a", [c(KO, K_, KO.L - 1), c(U, 1, U.L - 1), c(R, 1, rV6 - J), c(V6, V6.L - J, K_), ("kv", 1), c(A, *auto_spur(1, 1)), ("kv", 0)], 22.0, 640),
    rundkurs("kueste_b", [c(A, *auto_spur(1, -1)), ("kv", 1), c(V6, K_, V6.L - H), "vor", c(R, rV6 - J, 1), c(U, U.L - 1, 1), c(KO, KO.L - 1, K_), ("kv", 0)], 22.0, 640),
    rundkurs("west_a", [c(X6, K_, X6.L - H), "vor", c(F, fX - J, H), "vor", c(R, rF + J, rV6 - J), c(V6, V6.L - J, K_), ("kv", 1)], 20.0, 420),
    rundkurs("west_b", [c(V6, K_, V6.L - H), "vor", c(R, rV6 - J, rF + L_), "links", c(F, H, fX - L_), "links", c(X6, X6.L - J, K_), ("kv", 1)], 20.0, 420),
    rundkurs("tunnel_a", [c(N4, H, nS - L_), "links", c(S, S.L - J, H), "vor", c(R, rS - J, rN4 + L_), "links"], 17.0, 520),
    rundkurs("tunnel_b", [c(S, H, S.L - H), "vor", c(N4, nS - J, H), "vor", c(R, rN4 + J, rS - J)], 17.0, 520),
    rundkurs("stadt_a", [c(Q, qX + J + 1, q3n - L_), "links", r_["auf3_nord"], "auf", c(A, a_an("auf3_nord") + 25, a_an("ab4_nord") - 6, -rechts), r_["ab4_nord"], "vor", c(N4, n4n + J, nS - L_), "links", c(S, S.L - J, sX + L_ + 1), "links"], 15.0, 380),
    rundkurs("stadt_b", [c(Q, q3s - J, qX + L_ + 6), "vor", c(S, sX + L_, S.L - H), "vor", c(N4, nS - J, n4s + L_), "links", r_["auf4_sued"], "auf", c(A, a_an("auf4_sued") - 25, a_an("ab3_sued") + 6, rechts), r_["ab3_sued"], "vor"], 15.0, 380),
    rundkurs("tal_a", [c(T, H, T.L - H), "vor", c(S, sT - J, H), "vor", c(R, rS - J, rT + L_), "links"], 18.0, 420),
    rundkurs("tal_b", [c(S, H, sT - L_), "links", c(T, T.L - J, H), "vor", c(R, rT + J, rS - J)], 18.0, 420),
    rundkurs("quer_a", [c(Q, H, qX - 21), "vor", c(Q, qX + 13, Q.L - H), "vor", c(R, rQe + J, rQa - J)], 16.0, 460),
    rundkurs("quer_b", [c(Q, Q.L - H, qX + 21), "vor", c(Q, qX - 13, H), "vor", c(R, rQa - J, rQe + L_), "links"], 16.0, 460),
    rundkurs("neu_a", [c(V, H, V.L - H), "vor", c(S, sV - J, H), "vor", c(R, rS + J, rV - J)], 15.0, 460),
    rundkurs("skidorf", [c(V6, K_, V6.L - H), "vor", c(R, rV6 + J, rSK - L_), "links", c(SK, J, SK.L - 1), wende(SK, 26, 11), c(SK, SK.L - 1, H), "vor", c(R, rSK - J, rV6 + L_), "links", c(V6, V6.L - J, K_), ("kv", 1)], 17.0, 560),
    rundkurs("aussicht", [c(S, H, S.L - H), "vor", c(N4, nS - J, H), "vor", c(R, rN4 + J, rAP - L_), "links", c(AP, J, AP.L - 1), wende(AP, 24, 8), c(AP, AP.L - 1, H), "vor", c(R, rAP + J, rS - J)], 14.0, 620),
    rundkurs("dorf_a", [c(T, H, tDO - L_), "links", c(DO, J, DO.L - H), "vor", c(R, rDO - J, rT + L_), "links"], 11.0, 300),
    rundkurs("dorf_b", [c(DO, DO.L - J, H), "vor", c(T, tDO - J, H), "vor", c(R, rT + J, rDO - J)], 11.0, 300),
    rundkurs("hof_a", [c(V, H, vHW - J), c(HW, J, HW.L - H), "vor", c(R, rHW + J, rV - J)], 11.0, 420),
    rundkurs("hof_b", [c(V, vHW - J, H), "vor", c(R, rV - J, rHW + L_), "links", c(HW, HW.L - J, H), "vor"], 11.0, 420),
    rundkurs("rast_a", [c(V, H, V.L - H), "vor", c(S, sV - J, H), "vor", c(R, rS + J, rRb - L_), "links", c(RA, RA.L - J, H), "vor", c(R, rRa + J, rV - J)], 13.0, 420),
    rundkurs("rast_b", [c(S, H, sV - L_), "links", c(V, V.L - J, H), "vor", c(R, rV - J, rRa + J), c(RA, J, RA.L - H), "vor", c(R, rRb - J, rS + L_), "links"], 13.0, 420),
    rundkurs("bruch", [c(ST, ST.L - 1, H), "vor", c(R, rST + J, rQe - J), c(Q, Q.L - J, qX + 21), "vor", c(Q, qX - 13, H), "vor", c(R, rQa - J, rST + J), c(ST, J, ST.L - 1), wende(ST, 34, 13)], 13.0, 560),
    rundkurs("block", [c(E, 9, E.L - 18.5), "vor", c(Q, qEe + J, qX - 21), "vor", c(S, sX + 13, sEa - L_), "links"], 9.0, 300),
]
# Wer wartet auf wen: Wege, die den Bogen hinter dem Haltepunkt berühren
baumk = [cKDTree(k["p"]) for k in kurse]
halt_daten = []
for i, k in enumerate(kurse):
    neu = []
    for sh, stufe_ in k["halte"]:
        drin = ((k["s"] - sh) % k["s"][-1] > 3) & ((k["s"] - sh) % k["s"][-1] < (60 if stufe_ == 1 and k["name"] and shapely.intersects_xy(GA.flaeche, *k["p"][min(np.searchsorted(k["s"], sh), len(k["p"]) - 1)]) else 34))
        hp = k["p"][min(np.searchsorted(k["s"], sh), len(k["p"]) - 1)]
        t0 = unit(hp - k["p"][max(np.searchsorted(k["s"], sh) - 1, 0)])
        auf = []
        for j, o in enumerate(kurse):
            nah = np.unique([x for l in baumk[j].query_ball_point(k["p"][drin], 1.9) for x in l]).astype(int)
            nah = nah[np.abs(o["z"][nah] - np.median(k["z"][drin])) < 2.5] if len(nah) else nah
            if j == i:
                nah = nah[~(((o["s"][nah] - sh) % o["s"][-1] < 80) | ((sh - o["s"][nah]) % o["s"][-1] < 80))]
            if not len(nah):
                continue
            for g in np.split(nah, np.flatnonzero(np.diff(nah) > 12) + 1):
                s0, s1 = float(o["s"][g[0]]), float(o["s"][g[-1]])
                # gleiche Zufahrt: hinter mir oder vor mir in derselben Spur, zählt nicht
                q = baumk[j].query_ball_point(hp, 2.2)
                if any((s0 - o["s"][x]) % o["s"][-1] < 40 and (unit(o["p"][min(x + 1, len(o["p"]) - 1)] - o["p"][max(x - 1, 0)]) @ t0) > .7 for x in q):
                    continue
                davor = [((s0 - h_) % o["s"][-1], st_) for h_, st_ in o["halte"] if (s0 - h_) % o["s"][-1] < 32]
                weit, mindest = 9999.0, 7.0
                if davor:
                    weg_h, rang = min(davor)
                    hq = o["p"][min(np.searchsorted(o["s"], (s0 - weg_h) % o["s"][-1]), len(o["p"]) - 1)]
                    if rang > stufe_ or (rang == stufe_ and j > i):
                        weit = max(weg_h - 1.5, 0)  # er wartet auf mich, außer er ist schon über seine Haltlinie hinaus
                    elif stufe_ < 3 or np.linalg.norm(hq - hp) < 8:
                        mindest = weg_h + 4  # er steht vielleicht noch, fährt aber vor mir
                # so lange brauche ich aus dem Stand bis hinter die Berührung
                nah_ich = np.flatnonzero(drin)[[bool(x) for x in cKDTree(o["p"][g]).query_ball_point(k["p"][drin], 1.9)]]
                raus = float(((k["s"][nah_ich] - sh) % k["s"][-1]).max()) + 4
                gleich = unit(o["p"][min(g[-1] + 1, len(o["p"]) - 1)] - o["p"][g[-1] - 1]) @ unit(k["p"][min(nah_ich[-1] + 1, len(k["p"]) - 1)] - k["p"][nah_ich[-1] - 1]) > .8
                zeit = 4.0 if gleich else min(max(math.sqrt(2 * raus / 1.6), 3.5), 6.5)
                auf.append([j, round(s0, 1), round(s1, 1), round(mindest, 1), round(weit, 1), round(zeit, 1)])
        neu.append([round(sh, 1), auf])
    halt_daten.append(neu)
wege_ = [dict(name=k["name"], tempo=k["tempo"], abstand=k["abstand"], rund=True, halt=h_, punkte=[round(float(q), 2) for r in np.c_[k["p"][:-1], k["z"][:-1]] for q in r]) for k, h_ in zip(kurse, halt_daten)]
sag("Verkehr", round(sum(k["s"][-1] for k in kurse) / 1000, 1), "km,", round(sum(k["s"][-1] / k["abstand"] for k in kurse)), "Wagen, Haltepunkte", [(k["name"], [len(x[1]) for x in h_]) for k, h_ in zip(kurse, halt_daten)])
# Sonden: dämpfen das Himmelslicht unter den Überführungen und im Tunnel. [Mitte, Maße, Drehung, Überblendung, Himmelsanteil]
SONDEN = []
for st, c_, lang in ((S, kreuzung(A, S)[1], 34), (T, sTA, 34)):
    SONDEN.append([[*st.xy(c_), float(st.z(c_)) + 2.6], [lang, 16, 6.2], .5, .42, st, c_])
for st, c_, lang, breit in ((A, sA2, 15, 50), (A, sA3, 15, 50), (N4, sN4, 34, 15), (W5, W5.s_bei(*A.xy(sA5)), 34, 15)):
    SONDEN.append([[*st.xy(c_), float(st.z(c_)) + 2.9], [lang, breit, 6.2], 2.5, .75, st, c_])
for q in np.arange(ROHR[0] + 14, ROHR[1], 28.0):
    q = min(q, ROHR[1] - 14)
    SONDEN.append([[*N4.xy(q), float(N4.z(q)) + 2.4], [28.6, 10.6, 5.6], .3, .16, N4, q])
SONDEN = [[[round(float(x), 2) for x in m_], g_, round(float(st.winkel(c_)), 4), u_, h_] for m_, g_, u_, h_, st, c_ in SONDEN]
fest_ = unary_union([GA.flaeche, GB.flaeche, trog.buffer(1.4), GEH] + [q.buffer(1) for q in portale]).buffer(.25)
m.plaetze["leitpfosten"] = [q for q in m.plaetze["leitpfosten"] if not shapely.intersects_xy(fest_, q[0], q[1])]


def halmkarte(v, f, mass=2.0):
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
    dicht_ = distance_transform_edt(gras == 0) * mass > 40  # ohne Gras in der Nähe genügt eine grobe Höhe
    hoch = np.where(dicht_, np.round(hoch * 2) / 2, np.round(hoch * 64) / 64)
    h16 = np.clip((hoch - unten) / 1024.0 * 65535, 0, 65535).astype(np.uint32)
    aus = np.stack([h16 >> 8, h16 & 255, (gras * 255).astype(np.uint32)], -1).astype(np.uint8)[::-1]  # oben = Norden
    with open(os.path.join(sys.argv[1], "strassen_halme.bin"), "wb") as d:
        d.write(zlib.compress(aus.tobytes(), 6))
    return dict(breite=int(nx), hoehe=int(ny), x0=float(x0), y1=float(y0 + (ny - 1) * mass), mass=mass, unten=round(unten, 4), umfang=1024.0)


HALME = halmkarte(G.v, G.f)
sag("Halmkarte")
json.dump(dict(halme=HALME, sonden=SONDEN, muster=m.plaetze, haeuser=haeuser, baeume=baeume, strassenbaeume=strassenbaeume, wald=WALD, straeucher=straeucher, autos=autos, laternen=laternen, deckel=deckel, wege=wege_,
               kreuzung=[400, 250], einmuendung=R.xy(rS).round(2).tolist(), kreisel=[c_.round(2).tolist() for c_ in KV], tunnel=[N4.bei(q).round(2).tolist() for q in ROHR]),
          open(os.path.join(sys.argv[1], "strassen.json"), "w"), separators=(",", ":"))
objekte = []
for k, z in (("fahrbahn", 200), ("markierung", 200), ("stadt", 120), ("bruecken", 400), ("gelaende", 240), ("ausstattung", 120), ("tunnel", 120), ("tunnelmarke", 120)):
    objekte += zellen(netz[k], k, z)
objekte += [("vorlage_" + k, n) for k, n in m.vorlagen.items()]
objekte += [("vorlage_rueck_" + d["name"], rueck.rueckseite(d["name"], d["W"], d["F"], d["top"])) for d in HAUSDATEN]
speichern(os.path.join(sys.argv[1], "strassen.glb"), objekte)
sag("fertig", os.path.getsize(os.path.join(sys.argv[1], "strassen.glb")) // 1000, "kB", {k: len(v) for k, v in m.plaetze.items()}, "Autos", len(autos), "Häuser", len(haeuser))
for k in netz:
    print(k, sum(len(p[4]) for q in netz[k].teile.values() for p in q))


def hoehen_fuer_bergland(pfad, x0=2048.0, x1=2700.0, z0=-2600.0, z1=3000.0, a=2.0):
    """Höhen für das Terrain3D-Gelände der Berge: Weltmeter, Raster 2 m. maske 0 bis 1: so stark gilt meine Höhe,
    fahrbahn: der Punkt liegt ganz unter der Straße, dort wird das Berggelände ausgeschnitten."""
    x, z = np.arange(x0, x1 + .1, a), np.arange(z0, z1 + .1, a)
    X, Z = np.meshgrid(x, z)
    P = np.c_[X.ravel() - UX, UZ - Z.ravel()]
    alles = unary_union([GA.flaeche, FB_FL, trog] + list(portale))
    d = shapely.distance(alles, shapely.points(P))
    nah = (d < 90) | (flussufer(P) < 700)
    natur = landhoehe(P)
    h, g = np.zeros(len(P)), np.zeros(len(P))
    g[nah] = grund(P[nah])
    h[nah] = G.hoehe(P[nah])
    eigen = nah & ((np.abs(h - g) > .06) | (d < 5) | (np.abs(g - natur) > .3))  # hier haben Straße oder Flusstal das Gelände verändert
    weit = distance_transform_edt(~eigen.reshape(X.shape)) * a
    maske = np.where(nah, 1 - stufe(2, 14, weit.ravel()), 0)
    fahrbahn = shapely.contains_xy(alles.buffer(-.9), P[:, 0], P[:, 1])
    np.savez_compressed(pfad, hoehe=h.reshape(X.shape).astype(np.float32), maske=maske.reshape(X.shape).astype(np.float32), fahrbahn=fahrbahn.reshape(X.shape).astype(np.uint8), x0=x0, z0=z0, raster=a)
    sag("Bergland", X.shape, "Punkte mit Straße", int((maske > 0).sum()), "Fahrbahn", int(fahrbahn.sum()), "Höhe", h[maske > 0].min().round(2), h[maske > 0].max().round(2))




def orte_schreiben(pfad):
    """Höhenraster 0,5 m je Ort für src/orte/ring_ort.gd und die Punkte, an denen das Bergland neu geformt wird."""
    os.makedirs(pfad, exist_ok=True)
    info = {}
    for n_, (f_, _) in orte_form.FLAECHEN.items():
        x0, z0, x1, z1 = (int(q) for q in (*np.floor(np.array(f_.bounds[:2]) - 4), *np.ceil(np.array(f_.bounds[2:]) + 4)))
        X, Z = np.meshgrid(np.arange(x0, x1 + .01, .5), np.arange(z0, z1 + .01, .5))
        P = np.c_[X.ravel() - UX, UZ - Z.ravel()]
        h = np.concatenate([boden(q) for q in np.array_split(P, 40)])
        k_ = shapely.contains_xy(GB.flaeche, P[:, 0], P[:, 1])
        h[k_] = zB(P[k_])
        g_ = shapely.contains_xy(GEH, P[:, 0], P[:, 1])
        h[g_] = zB(P[g_]) + bord(P[g_])
        h.astype("<f4").tofile(os.path.join(pfad, n_ + "_h.raw"))
        (k_ * 1 + g_ * 2).astype("u1").tofile(os.path.join(pfad, n_ + "_fest.raw"))  # 1 Fahrbahn, 2 Gehweg
        info[n_] = dict(x0=x0, z0=z0, nx=X.shape[1], nz=X.shape[0], mass=.5)
    json.dump(info, open(os.path.join(pfad, "orte.json"), "w"))
    aus, weg = [], []
    for (x0, z0, x1, z1), st, natur in (((2384, 600, 2650, 880), AP, "berg"), ((2440, -1262, 2880, -780), SK, "ski")):
        X, Z = np.meshgrid(np.arange(x0, x1 + .1, 2.0), np.arange(z0, z1 + .1, 2.0))
        x, z = X.ravel(), Z.ravel()
        P = np.c_[x - UX, UZ - z]
        h = G.hoehe(P)
        alt = _feld("berg", x, z)
        if natur == "ski":
            t = stufe(2562, 2600, x)
            alt = alt * (1 - t) + _feld("ski", x, z) * t
        ab = shapely.distance(LineString(st.p[::4]), shapely.points(P))
        gut = (np.abs(h - alt) > .03) & (np.abs(R.lot(P)[1]) + R.lot(P)[2] > 9) & ((ab < 60) | (natur == "berg") | shapely.contains_xy(ORTE["skidorf"].buffer(18), P[:, 0], P[:, 1]))
        aus.append(np.c_[x, h, z][gut])
        k_ = (ab < 9) | (gut & (np.abs(h - alt) > .35)) | np.any([shapely.contains_xy(q.buffer(3), P[:, 0], P[:, 1]) for q in ORTE.values()], axis=0)
        weg.append(np.c_[x, z][k_])
    np.concatenate(aus).astype("<f4").tofile(os.path.join(HIER, "orte_bergland.raw"))
    np.concatenate(weg).astype("<f4").tofile(os.path.join(HIER, "orte_baumfrei.raw"))
    sag("Orte", list(info), "Bergland neu geformt", sum(map(len, aus)), "baumfrei", sum(map(len, weg)))


orte_schreiben(os.path.join(sys.argv[1], "../orte"))
hoehen_fuer_bergland(os.path.join(os.path.dirname(os.path.abspath(__file__)), "strassen_hoehen.npz"))
