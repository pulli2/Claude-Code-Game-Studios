"""Abfertigungsgebäude des Flughafens am Strand: ein Geschoss unter sieben Holztonnen, Palmenhof in der Mitte.

Aufruf: python flughafen_strand.py <zielordner>  ->  terminal_strand.glb, terminal_strand.json
Koordinaten wie flughafen.py: x entlang der Fassade, y vom Vorplatz zum Vorfeld, z nach oben.
"""
import math
import os
import random
import sys

import bpy
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import flughafen as F  # noqa: E402
import flugausbau as A  # noqa: E402
from flughafen import Bau, bench, bin3, cart, checkin, coffee_machine, counter, egate, glass_wall, gondola, kiosk, lane, restroom, shopfront, sign, sliding_door, stanchion, suitcase, duffel, vending, carousel  # noqa: E402
from flugkern import *  # noqa: E402,F403

X, D = 42.0, 34.0
F.D = D
HALF = math.pi / 2
KAEMPFER, STICH, HALB = 5.2, 3.4, 6.0
R = (HALB ** 2 + STICH ** 2) / (2 * STICH)
ZC = KAEMPFER + STICH - R
DICK = .34
VORN, HINTEN = -9.0, 44.0
HOF = (-6.0, 13.0, 6.0, 25.0)
MITTEN = [-36.0 + 12 * k for k in range(7)]
STREIFEN = ["strand_tief", "strand_tuerkis", "strand_creme", "strand_gelb", "strand_orange", "strand_koralle", "strand_wein"]


def tonne(x, r=R):
    """Höhe der Holztonne über x."""
    k = min(6, max(0, int((x + X) // 12)))
    u = min(HALB, max(-HALB, x - MITTEN[k]))
    return ZC + math.sqrt(max(r * r - u * u, 0))


def decke(p):
    return tonne(p[0]) - .06


def flaeche(b, x0, y0, x1, y1, z, m):
    b.flat([(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], m, n=(0, 0, 1))


# ---- Dach ------------------------------------------------------------------------------------------------------------------
def dach(H):
    d, lam, tr, g = H.z("dach"), H.z("lamellen"), H.z("traeger"), H.z("dach_glas")
    for cx in MITTEN:
        hof = cx == 0
        for ya, yb in (((VORN, HOF[1] + .5), (HOF[3] - .5, HINTEN)) if hof else ((VORN, HINTEN),)):
            licht = None if hof else (3.0, 31.0)
            us = np.linspace(-HALB, HALB, 41)
            felder = [(us, ya, yb)] if licht is None else [(np.linspace(-HALB, -.62, 19), ya, yb), (np.linspace(.62, HALB, 19), ya, yb), (np.linspace(-.62, .62, 5), ya, licht[0]), (np.linspace(-.62, .62, 5), licht[1], yb)]
            for u, a, c in felder:
                n = max(2, int((c - a) / 6) + 1)
                oben = np.array([[(cx + v, y, ZC + math.sqrt((R + DICK) ** 2 - v * v)) for v in u] for y in np.linspace(a, c, n)])
                d.grid(oben, "strand_dach", flip=bool(np.concatenate(Netz().grid(oben, "x").N)[0][2] < 0))
                unten = np.array([[(cx + v, y, ZC + math.sqrt((R + .05) ** 2 - v * v)) for v in u] for y in (a, c)])
                lam.grid(unten, "flug_dunkel", flip=bool(np.concatenate(Netz().grid(unten, "x").N)[0][2] > 0))
            for y, s in ((ya, -1), (yb, 1)):                             # Stirnseiten
                for p, q in zip(us[:-1], us[1:]):
                    d.flat([(cx + p, y, ZC + math.sqrt(R * R - p * p)), (cx + q, y, ZC + math.sqrt(R * R - q * q)), (cx + q, y, ZC + math.sqrt((R + DICK) ** 2 - q * q)), (cx + p, y, ZC + math.sqrt((R + DICK) ** 2 - p * p))], "strand_dach", n=(0, s, 0))
                r = R - .03
                d.tube([(cx + v, y + s * .02, ZC + math.sqrt(r * r - v * v)) for v in np.linspace(-5.6, 5.6, 33)], .022, "leucht_linie", 6)
            # Lattung in Längsrichtung
            t1 = math.asin(5.72 / R)
            n = 88
            for i in range(n):
                t = -t1 + (i + .5) * 2 * t1 / n
                c, s = math.cos(t), math.sin(t)
                b2 = .052
                licht_ = licht and abs(R * s) < .72
                for a, e in (((ya, licht[0]), (licht[1], yb)) if licht_ else ((ya, yb),)):
                    p = lambda u, r: (cx + r * s + u * c, ZC + r * c - u * s)
                    q = [p(-b2, R - .05), p(b2, R - .05), p(b2, R + .03), p(-b2, R + .03)]
                    for (m0, m1), nn in (((0, 1), (-s, 0, -c)), ((1, 2), (c, 0, -s)), ((3, 0), (-c, 0, s))):
                        lam.flat([(q[m0][0], a, q[m0][1]), (q[m1][0], a, q[m1][1]), (q[m1][0], e, q[m1][1]), (q[m0][0], e, q[m0][1])], "strand_latte", n=nn)
            # Leimholzbögen
            ys = [y for y in np.arange(-8.0, 44, 3.0) if ya - .1 < y < yb + .1]
            for y in ys:
                th = np.linspace(-math.asin(5.75 / R), math.asin(5.75 / R), 25)
                for (r0, r1, y0, y1, k) in ((R - .36, R - .36, -.09, .09, 0), (R - .36, R - .04, -.09, -.09, 1), (R - .36, R - .04, .09, .09, 2)):
                    P = np.array([[(cx + r0 * math.sin(t), y + y0, ZC + r0 * math.cos(t)) for t in th], [(cx + r1 * math.sin(t), y + y1, ZC + r1 * math.cos(t)) for t in th]])
                    N = np.concatenate(Netz().grid(P, "x").N)[12]
                    tr.grid(P, "holz_leim", flip=bool((N[2] > 0) if k == 0 else (N[1] > 0) if k == 1 else (N[1] < 0)))
                for e in (-1, 1):                                        # Stahlschuh am Balken
                    tr.rbox((cx + e * 5.60, y, KAEMPFER + .10), (.22, .26, .46), "flug_dunkel", .01)
            # Oberlicht im Scheitel
            if licht:
                for e in (-.62, .62):
                    d.rbox((cx + e, sum(licht) / 2, ZC + R + .21), (.07, licht[1] - licht[0], .56), "strand_dach", .01)
                for y in licht:
                    d.rbox((cx, y, ZC + R + .21), (1.31, .07, .56), "strand_dach", .01)
                flaeche(g, cx - .62, licht[0], cx + .62, licht[1], ZC + R + .46, "glas_halle")
                for y in np.arange(licht[0], licht[1] + .1, 2.0):
                    d.rbox((cx, y, ZC + R + .46), (1.36, .06, .07), "flug_dunkel", .01)
    # Solarfelder auf vier Tonnen, dem Bogen folgend
    for cx in (MITTEN[1], MITTEN[2], MITTEN[4], MITTEN[5]):
        for e in (-1, 1):
            for bahn in range(3):
                t = e * math.asin((1.75 + bahn * 1.18) / R)
                r_ = R + DICK + .09
                for y in np.arange(3.0, 31.0, 1.78):
                    T = at(cx + r_ * math.sin(t), y, ZC + r_ * math.cos(t)) @ at(0, 0, 0, 0, 0, t)
                    d.rbox((0, 0, 0), (1.12, 1.72, .035), "flug_metall", .004, 1, T)
                    d.rbox((0, 0, .02), (1.06, 1.66, .006), "strand_solar", .001, 1, T)
    # Rinnenbalken über den Stützen
    for k in range(8):
        x = -X + 12 * k
        teile = [(VORN, HINTEN)]
        for a, c in teile:
            d.rbox((x, (a + c) / 2, KAEMPFER - .10), (.62, c - a, .56), "strand_weiss", .04, 3)
            d.rbox((x, (a + c) / 2, KAEMPFER + .72), (.46, c - a, .10), "zink_dach", .02)
        if k in (0, 7):                                                  # Traufe außen
            s = -1 if k == 0 else 1
            d.rbox((x + s * .22, (VORN + HINTEN) / 2, KAEMPFER + .34), (.30, HINTEN - VORN, .86), "strand_dach", .05, 3)
        for y in (-8.0, 0.0, 13.0, 25.0, 34.0, 43.0):
            stuetze(H, x, y)
    # Rand des Hofs
    x0, y0, x1, y1 = HOF
    for x in (x0, x1):
        d.rbox((x + (.36 if x < 0 else -.36), (y0 + y1) / 2, KAEMPFER + .3), (.12, y1 - y0 - .9, 1.16), "strand_dach", .03)


def stuetze(H, x, y):
    b = H.z("stuetzen")
    b.revolve([(.40, 0), (.40, .05), None, (.40, .05), (.33, .07), None, (.33, .07), (.33, .34), None, (.33, .34), (.25, .36), None, (.25, .36), (.22, 3.7), (.25, 4.2), (.36, 4.65), (.52, 4.86)], "strand_weiss", 30, "z", (x, y, 0))
    b.revolve([(.335, .10), (.335, .31)], "strand_koralle" if (round(x / 12) + round(y)) % 2 else "strand_tuerkis", 30, "z", (x, y, 0))
    b.revolve([(.265, 3.55), (.275, 3.57), (.275, 3.62), (.265, 3.64)], "messing_matt", 30, "z", (x, y, 0))
    H.wand(x - .24, y - .24, 0, x + .24, y + .24, 5)


# ---- Wände ------------------------------------------------------------------------------------------------------------------
def wand(H, x0, y0, x1, y1, z1=3.8, z0=0.0, mat="strand_wand", kappe=True, zone="trennwand", t=.20):
    """Gerade Wand mit Holzabdeckung und Sockel."""
    b = H.z(zone)
    lx, ly = max(abs(x1 - x0), t), max(abs(y1 - y0), t)
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    b.rbox((cx, cy, (z0 + z1) / 2), (lx, ly, z1 - z0), mat, .006, 1)
    if kappe:
        b.rbox((cx, cy, z1 + .03), (lx + .06, ly + .06, .07), "holz_leim", .012)
    if z0 < .01:
        b.rbox((cx, cy, .08), (lx + .03, ly + .03, .16), "strand_tief", .008)
    H.wand(cx - lx / 2, cy - ly / 2, z0, cx + lx / 2, cy + ly / 2, z1)


def welle(H, x0, x1, y, z0, z1, seed, ns=-1, sonne=None, zone="wandbild", senk=False, farben=STREIFEN):
    """Wandbild aus Wellenstreifen in den Farben des Abendhimmels, auf Wunsch mit Sonne. ns: Blickseite entlang der Normalen."""
    b = H.z(zone)
    r = random.Random(seed)
    n = len(farben)
    us = np.linspace(x0, x1, max(12, int(abs(x1 - x0) / .35)))
    f = [(r.uniform(.28, .5), r.uniform(0, 6), r.uniform(.8, 1.3), r.uniform(0, 6)) for _ in range(n + 1)]
    lin = lambda k, u: z0 if k == 0 else z1 if k == n else z0 + (z1 - z0) * (k / n) ** .9 + (z1 - z0) * (.045 * math.sin(u * f[k][0] + f[k][1]) + .018 * math.sin(u * f[k][2] + f[k][3]))
    pt = (lambda u, z, e: (y + ns * e, u, z)) if senk else (lambda u, z, e: (u, y + ns * e, z))
    nn = (ns, 0, 0) if senk else (0, ns, 0)
    for k in range(n):
        lo, hi = [lin(k, u) for u in us], [max(lin(k + 1, u), lin(k, u) + .01) for u in us]
        e = .012 + .010 * (n - k)                                        # untere Streifen liegen vorn: feine Schattenkanten
        P = np.array([[pt(u, a, e) for u, a in zip(us, lo)], [pt(u, c, e) for u, c in zip(us, hi)]])
        N = np.concatenate(Netz().grid(P, "x").N)[3]
        b.grid(P, farben[k], flip=bool(np.dot(N, nn) < 0))
        K = np.array([[pt(u, c, e) for u, c in zip(us, hi)], [pt(u, c, max(e - .012, 0)) for u, c in zip(us, hi)]])
        N = np.concatenate(Netz().grid(K, "x").N)[3]
        b.grid(K, farben[k], flip=bool(N[2] < 0))
    if sonne:
        cx, cz, rr = sonne
        kreis = lambda q: [pt(cx + q * math.cos(a), cz + q * math.sin(a), .10) for a in np.linspace(0, TAU, 49)[:-1]]
        b.loft([kreis(rr), [tuple(np.add(p, np.multiply(nn, .02))) for p in kreis(rr - .01)]], "strand_sonne", False, True)
        b.loft([[tuple(np.subtract(p, np.multiply(nn, .09))) for p in kreis(rr)], kreis(rr)], "strand_sonne", False, False)


def stein_netz():
    """Durchbrochener Betonstein 40 x 40 cm mit Blütenöffnung."""
    a = .197
    b = Netz()
    loch = []
    for k in range(40):
        t = TAU * k / 40
        r = .118 + .050 * abs(math.cos(2 * t)) ** .7
        loch.append((r * math.cos(t), r * math.sin(t)))
    q = rrect(-a, -a, a, a, .008, 1)
    for y, n in ((-.055, -1), (.055, 1)):
        b.flat([(p[0], y, p[1]) for p in q], "strand_beton", [[(p[0], y, p[1]) for p in loch]], n=(0, n, 0))
    P = np.array([[(p[0], y, p[1]) for p in loch] for y in (-.055, .055)])
    N = np.concatenate(Netz().grid(P, "x", cv=True).N)[0]
    b.grid(P, "strand_beton", cv=True, flip=bool(N[0] > 0))
    return b


def gitter(H, x0, x1, y, z0, z1, zone="front_gitter"):
    """Wand aus Blütensteinen im weißen Rahmen."""
    b = H.z(zone)
    n, m = round((x1 - x0) / .4), round((z1 - z0) / .4)
    s = stein_netz()
    for i in range(n):
        for j in range(m):
            b.add(s, at(x0 + (i + .5) * (x1 - x0) / n, y, z0 + (j + .5) * (z1 - z0) / m) @ np.diag([(x1 - x0) / n / .396, 1, (z1 - z0) / m / .396, 1]))
    for x in (x0 - .06, x1 + .06):
        b.rbox((x, y, (z0 + z1) / 2), (.12, .20, z1 - z0 + .24), "strand_weiss", .012)
    for z in (z0 - .06, z1 + .06):
        b.rbox(((x0 + x1) / 2, y, z), (x1 - x0, .20, .12), "strand_weiss", .012)
    H.wand(x0 - .1, y - .1, z0 - .1, x1 + .1, y + .1, z1 + .1)


def korb():
    """Pendelleuchte aus Rattan, Mitte bei 0."""
    b = Netz()
    n = 26
    prof = [(.10, .34), (.27, .28), (.40, .12), (.43, -.04), (.38, -.20), (.27, -.31)]
    for i in range(n):
        a = TAU * i / n
        w = TAU * (i + 5) / n
        for d in (1, -1):                                               # gekreuzte Stäbe
            b.tube([(r * math.cos(a + d * k * .11), r * math.sin(a + d * k * .11), z) for k, (r, z) in enumerate(prof)], .0055, "strand_rattan", 5, False)
    for r, z in prof:
        b.tube([(r * math.cos(a), r * math.sin(a), z) for a in np.linspace(0, TAU, 33)], .010, "strand_rattan", 6, False)
    b.revolve([(.0005, -.13), (.08, -.11), (.115, -.02), (.08, .07), (.03, .11), (.0005, .12)], "kabine_licht", 18, "z")
    b.tube([(0, 0, .12), (0, 0, .36)], .012, "flug_dunkel", 8)
    b.revolve([(.0005, .36), (.10, .345)], "strand_rattan", 18, "z")
    return b


def leuchte(H, x, y, z, e=1.2, r=10.0):
    H.viel("korb", korb, at(x, y, z, x + y, 0, 0, 1.25))
    H.z("leuchten").tube([(x, y, z + .42), (x, y, tonne(x) - .05)], .006, "flug_dunkel", 5, False)
    H.lampe(x, y, z - .3, e, r)


# ---- Möbel und Waren --------------------------------------------------------------------------------------------------------
def brett(farbe, zier, band):
    """Surfbrett 2,1 m, steht auf dem Heck, Oberseite nach -y."""
    b = Netz()
    L, n = 2.1, 30
    def ring(t, k=1.0):
        w = .262 * max(math.sin(math.pi * min(1, t ** .82 * .985 + .02)), .03) ** .52 * k
        h = .034 * max(math.sin(math.pi * (t * .94 + .03)), .02) ** .5 * k
        y0 = -.16 * max(0, t - .55) ** 2 * 2.2 + .02 * (1 - t) ** 3
        return [(w * math.copysign(abs(math.cos(a)) ** .75, math.cos(a)), y0 + h * math.copysign(abs(math.sin(a)) ** .8, math.sin(a)), t * L) for a in np.linspace(0, TAU, 25)[:-1]]
    ts = np.linspace(0, 1, n)
    b.loft([ring(t) for t in ts], farbe, True, True)
    lo, hi = band
    b.loft([ring(t, 1.012) for t in np.linspace(lo, hi, 7)], zier, False, False)
    b.loft([ring(t, 1.012) for t in np.linspace(hi + .025, hi + .05, 3)], zier, False, False)
    P = [(0, min(p[1] for p in ring(t)) - .0015, t * L) for t in np.linspace(.03, .97, 24)]
    b.grid(np.array([[(p[0] + e, p[1], p[2]) for p in P] for e in (-.006, .006)]), "holz_leim", flip=bool(np.concatenate(Netz().grid(np.array([[(p[0] + e, p[1], p[2]) for p in P] for e in (-.006, .006)]), "x").N)[0][1] > 0))
    for x, z in ((-.12, .22), (.12, .22), (0, .10)):                     # Finnen
        P = [(0, 0), (.0, .11), (.09, .02), (.115, -.05), (.06, -.02)]
        for e in (-.003, .003):
            b.flat([(x + e, .03 + p[0], z + p[1]) for p in P], "flug_dunkel", n=(e, 0, 0))
    return b


BRETTER = [("strand_koralle", "strand_creme", (.55, .70)), ("strand_tuerkis", "strand_gelb", (.30, .42)), ("strand_creme", "strand_orange", (.60, .82)), ("strand_gelb", "strand_wein", (.45, .52)), ("strand_weiss_glanz", "strand_tuerkis", (.20, .55)), ("strand_orange", "strand_tief", (.62, .72))]


def brett_an(H, k, T):
    H.viel(f"brett{k}", lambda: brett(*BRETTER[k]), T)


def hemd(mat):
    """T-Shirt auf Bügel; Haken bei z = 0, hängt nach unten, Schulterlinie entlang x."""
    b = Netz()
    n = 20
    rows = []
    for z, w, d in ((-.10, .07, .035), (-.115, .13, .045), (-.16, .225, .050), (-.30, .235, .052), (-.50, .238, .055), (-.76, .250, .060)):
        rows.append([(w * math.cos(a), (d + .010 * math.sin(a * 5 + z * 9) * (1 if z < -.2 else 0)) * math.sin(a), z) for a in np.linspace(0, TAU, n + 1)[:-1]])
    b.loft(rows, mat, False, False)
    for e in (-1, 1):
        b.loft([[(e * (.17 + s * .20) + e * .0, r * math.cos(a), -.17 - s * .17 + r * 1.35 * math.sin(a)) for a in np.linspace(0, TAU, 13)[:-1]] for s, r in ((0, .050), (.5, .056), (1, .060))], mat, False, False)
    b.tube([(-.17, 0, -.135), (0, 0, -.06), (.17, 0, -.135)], .006, "holz_leim", 6)
    b.tube([(0, 0, -.06), (0, 0, -.02), (.018, 0, .008), (0, 0, .024), (-.016, 0, .012)], .003, "flug_metall", 6)
    return b


def staender(H, x, y, rz, w=1.6, farben=("strand_stoff_koralle", "strand_stoff_tuerkis", "strand_stoff_weiss", "strand_stoff_gelb")):
    b = H.z("surfladen")
    T = at(x, y, 0, rz)
    q = Netz().tube([(-w / 2, 0, .06), (-w / 2, 0, 1.52), (w / 2, 0, 1.52), (w / 2, 0, .06)], .018, "messing_matt", 10)
    for e in (-1, 1):
        q.tube([(e * w / 2, -.26, .03), (e * w / 2, .26, .03)], .018, "messing_matt", 10)
    q.rbox((0, 0, .16), (w - .06, .34, .03), "holz_leim", .008)
    b.add(q, T)
    n = int((w - .16) / .085)
    for i in range(n):
        m = farben[(i // 3) % len(farben)]
        H.viel("hemd_" + m, lambda: hemd(m), T @ at(-w / 2 + .10 + i * .085, 0, 1.515, HALF + .12 * math.sin(i * 2.1)))
    P = [T @ np.array([a * w / 2, c * .26, 0, 1]) for a in (-1, 1) for c in (-1, 1)]
    H.wand(min(p[0] for p in P), min(p[1] for p in P), 0, max(p[0] for p in P), max(p[1] for p in P), 1.5)


def hut():
    b = Netz()
    b.revolve([(.0005, .115), (.055, .112), (.082, .095), (.092, .03), None, (.092, .03), (.13, .018), (.19, .010), (.205, .016)], "strand_stroh", 26, "z")
    b.revolve([(.205, .014), (.19, .004), (.09, .012)], "strand_stroh", 26, "z")
    b.revolve([(.094, .030), (.092, .055)], "strand_koralle", 26, "z")
    return b


def drachen(a, c, zier):
    """Lenkdrachen 1,5 m aus vier Stoffbahnen mit Schwanz; Fläche in der x-z-Ebene, Mitte bei 0."""
    b = Netz()
    o, u, l, r_ = (0, 0, .62), (0, 0, -.95), (-.62, 0, .12), (.62, 0, .12)
    m = (0, -.09, .12)
    for (p, q), mat in (((o, l), a), ((l, u), c), ((u, r_), a), ((r_, o), c)):
        k = np.cross(np.subtract(q, p), np.subtract(m, p))
        k = k / np.linalg.norm(k)
        for s in (1, -1):
            b.flat([p, q, m], mat, n=tuple(k * s))
        for t0, t1 in ((.42, .58),):                                     # Zierstreifen parallel zum Rand
            i = lambda x, t: tuple(np.add(np.multiply(x, t), np.multiply(m, 1 - t)))
            for s in (1, -1):
                b.flat([tuple(np.add(v, k * s * .003)) for v in (i(p, t0), i(q, t0), i(q, t1), i(p, t1))], zier, n=tuple(k * s))
    b.tube([o, m, u], .007, "holz_leim", 6)
    b.tube([l, m, r_], .007, "holz_leim", 6)
    w = lambda t: (.16 * math.sin(t * 9), .10 * math.sin(t * 6 + 1), -.95 - 1.5 * t)
    b.tube([w(t) for t in np.linspace(0, 1, 30)], .005, zier, 5, False)
    for i in range(6):
        p = w((i + .6) / 6.3)
        for e in (-1, 1):
            for n in (1, -1):
                b.flat([p, (p[0] + e * .13, p[1], p[2] + .055), (p[0] + e * .13, p[1], p[2] - .055)], (a, c, zier)[i % 3], n=(0, n, 0))
    b.tube([(0, -.09, .12), (0, -.02, .9), (0, 0, 3.0)], .0025, "flug_dunkel", 4, False)
    return b


STOFFE = ["strand_stoff_koralle", "strand_stoff_gelb", "strand_stoff_tuerkis", "strand_stoff_weiss", "strand_stoff_blau"]


def drachen_an(H, k, x, y, z, rz, rx=.25):
    H.viel(f"mobile_drachen{k % 5}", lambda: drachen(STOFFE[k % 5], STOFFE[(k + 1) % 5], STOFFE[(k + 3) % 5]), at(x, y, z, rz, 0, 0, 1.45) @ at(0, 0, 0, 0, rx))


def liegestuhl(mat):
    """Klappstuhl aus Holz mit gestreiftem Tuch, Blick nach +y."""
    b = Netz()
    for e in (-1, 1):
        b.rbox((0, 0, 0), (.032, 1.42, .05), "holz_leim", .008, 2, at(e * .29, -.02, .47, 0, -.62))
        b.rbox((0, 0, 0), (.032, 1.10, .05), "holz_leim", .008, 2, at(e * .25, .03, .29, 0, .55))
        b.rbox((0, 0, 0), (.025, .60, .035), "holz_leim", .006, 2, at(e * .33, -.40, .36, 0, .75))
    for y, z in ((-.60, .88), (.55, .06), (-.44, .03), (.49, .57)):
        b.tube([(-.31, y, z), (.31, y, z)], .016, "holz_leim", 10)
    t = np.linspace(0, 1, 20)
    ps = [(-.60 + 1.09 * v, .89 - .32 * v - .34 * math.sin(math.pi * v ** .8)) for v in t]
    n = 7
    for k in range(n):
        xa, xb = -.24 + .48 * k / n, -.24 + .48 * (k + 1) / n
        for d, up in ((.004, 1), (-.004, -1)):
            P = np.array([[(x, y, z + d) for y, z in ps] for x in (xa, xb)])
            nz = np.concatenate(Netz().grid(P, "x").N)[10][2]
            b.grid(P, mat if k % 2 == 0 else "strand_stoff_weiss", flip=bool(nz * up < 0))
    return b


def sonnenschirm(mat):
    """Strandschirm 2,3 m mit Volant."""
    b = Netz()
    b.tube([(0, 0, 0), (0, 0, 2.42)], .022, "holz_leim", 14)
    n = 8
    R_ = 1.15
    pr = lambda t: (R_ * t, 2.38 - .52 * t ** 1.8)
    for k in range(n):
        m = mat if k % 2 else "strand_stoff_weiss"
        a = np.linspace(TAU * k / n, TAU * (k + 1) / n, 5)
        for d, up in ((0, 1), (-.006, -1)):
            P = np.array([[(pr(t)[0] * math.cos(w) * (1 - .035 * t * math.sin(math.pi * i / 4)), pr(t)[0] * math.sin(w) * (1 - .035 * t * math.sin(math.pi * i / 4)), pr(t)[1] + d) for i, w in enumerate(a)] for t in np.linspace(.01, 1, 8)])
            nz = np.concatenate(Netz().grid(P, "x").N)[12][2]
            b.grid(P, m, flip=bool(nz * up < 0))
        for up in (1, -1):
            Q = np.array([[(R_ * math.cos(w) * (1 - .035 * math.sin(math.pi * i / 4)), R_ * math.sin(w) * (1 - .035 * math.sin(math.pi * i / 4)), 1.86 - h * (.14 + .04 * math.sin(math.pi * i / 4))) for i, w in enumerate(a)] for h in (0, 1)])
            nn = np.concatenate(Netz().grid(Q, "x").N)[4]
            b.grid(Q, m, flip=bool((nn[0] * math.cos(a[2]) + nn[1] * math.sin(a[2])) * up < 0))
        w = a[0]
        b.tube([(.03 * math.cos(w), .03 * math.sin(w), 2.36)] + [(pr(t)[0] * math.cos(w), pr(t)[0] * math.sin(w), pr(t)[1] - .012) for t in (.4, .7, 1)], .005, "flug_metall", 5)
    b.revolve([(.03, 2.38), (.028, 2.44), (.0005, 2.48)], "strand_gelb", 14, "z")
    return b


def strandinsel(H, x, y, rad=1.5):
    """Sandinsel mit Schirm, Liegestühlen und Brett als Blickfang."""
    b = H.z("insel")
    b.revolve([(rad, 0), (rad, .30), (rad - .02, .34), (rad - .16, .34), (rad - .18, .30), (rad - .18, .20)], "strand_tuerkis", 64, "z", (x, y, 0))
    b.revolve([(rad + .005, .10), (rad + .005, .20)], "strand_creme", 64, "z", (x, y, 0))
    P = np.array([[(x + rr * math.cos(a), y + rr * math.sin(a), .25 + .05 * math.sin(rr * 3 + a * 2) * (1 - rr / rad)) for a in np.linspace(0, TAU, 49)] for rr in np.linspace(.001, rad - .17, 9)])
    b.grid(P, "strand_sand", flip=bool(np.concatenate(Netz().grid(P, "x").N)[60][2] < 0))
    H.zyl = getattr(H, "zyl", [])
    H.wand(x - rad * .72, y - rad * .72, 0, x + rad * .72, y + rad * .72, 1.0)
    H.wand(x - rad, y - rad * .35, 0, x + rad, y + rad * .35, .34)
    H.wand(x - rad * .35, y - rad, 0, x + rad * .35, y + rad, .34)
    H.viel("sonnenschirm_k", lambda: sonnenschirm("strand_stoff_koralle"), at(x, y, .2, .3, .05))
    H.viel("liegestuhl_t", lambda: liegestuhl("strand_stoff_tuerkis"), at(x - .62, y + .1, .26, .35))
    H.viel("liegestuhl_g", lambda: liegestuhl("strand_stoff_gelb"), at(x + .62, y + .1, .26, -.35))
    brett_an(H, 0, at(x + .15, y - rad + .42, .20, math.pi + .2, .10))
    H.extra.setdefault("pflanzen", []).extend([["strandhafer_a", x - .9, y - .7, .24, 0, .6], ["strandhafer_b", x + .95, y - .65, .24, 90, .55]])


def band_rund(b, x, y, l, r0, r1, mat, z=.004):
    """Band um eine längliche Fläche: gerade Seiten der Länge l, Enden rund."""
    q = lambda r: [(x + l / 2 + r * math.cos(a), y + r * math.sin(a), z) for a in np.linspace(-HALF, HALF, 25)] + [(x - l / 2 + r * math.cos(a), y + r * math.sin(a), z) for a in np.linspace(HALF, 3 * HALF, 25)]
    P = np.array([[*q(r), q(r)[0]] for r in (r0, r1)])
    b.grid(P, mat, flip=bool(np.concatenate(Netz().grid(P, "x").N)[5][2] < 0))
    for r in (r0, r1):
        b.tube([*[(p[0], p[1], z) for p in q(r)], (*q(r)[0][:2], z)], .006, "messing_matt", 4, False)


def tuecher(H, b, x, y, z, seed):
    r = random.Random(seed)
    for k in range(r.randint(3, 6)):
        b.rbox((x + r.uniform(-.008, .008), y, z + .028 + k * .056), (.36, .27, .052), ("strand_stoff_koralle", "strand_stoff_weiss", "strand_stoff_tuerkis", "strand_stoff_gelb", "strand_stoff_blau")[r.randrange(5)], .022, 3)


def sessel():
    """Rattansessel mit Kissen, Blick nach +y."""
    b = Netz()
    n = 15
    for i in range(n):                                                  # geflochtene Schale aus Stäben
        t = -1.9 + 3.8 * i / (n - 1)
        a = -HALF + t
        k = 1 - .10 * abs(t)
        b.tube([(.30 * math.cos(a), .30 * math.sin(a), .30), (.38 * math.cos(a), .38 * math.sin(a), .42), (.43 * math.cos(a), .43 * math.sin(a), .40 + .42 * k)], .009, "strand_rattan", 6, False)
    for r, z, sp in ((.30, .30, 1.0), (.36, .38, 1.0), (.405, .52, 1.0), (.425, .64, 1.0)):
        b.tube([(r * math.cos(-HALF + t), r * math.sin(-HALF + t), z) for t in np.linspace(-1.9, 1.9, 25)], .008, "strand_rattan", 6, False)
    b.tube([(.43 * math.cos(-HALF + t), .43 * math.sin(-HALF + t), .40 + .42 * (1 - .10 * abs(t))) for t in np.linspace(-1.9, 1.9, 25)], .019, "strand_rattan", 8)
    b.revolve([(.33, .30), (.33, .335), (.0005, .335)], "strand_rattan", 30, "z")
    b.revolve([(.0005, .30), (.33, .30)][::-1], "strand_rattan", 30, "z")
    for x, y in ((-.22, -.20), (.22, -.20), (-.22, .22), (.22, .22)):
        b.tube([(x, y, .30), (x * 1.22, y * 1.22, 0)], [.020, .014], "holz_leim", 8)
    b.revolve([(.0005, .47), (.24, .465), (.30, .43), (.31, .39), (.28, .345), (.0005, .34)], "strand_stoff_weiss", 32, "z", (0, .02, 0))
    b.add(Netz().rbox((0, 0, 0), (.42, .13, .36), "strand_stoff_koralle", .06, 4), at(0, -.25, .64, 0, .22))
    return b


def tisch(b, x, y, r=.38, h=.42):
    b.revolve([(r, h - .035), (r, h), (.0005, h)], "strand_terrazzo_tisch", 36, "z", (x, y, 0))
    b.revolve([(.0005, h - .036), (r, h - .035)][::-1], "strand_terrazzo_tisch", 36, "z", (x, y, 0))
    b.revolve([(.20, 0), (.20, .015), (.045, .04), (.035, h - .06), (.10, h - .036)], "strand_koralle", 24, "z", (x, y, 0))


def bank(H, x, y, rz, L=2.4):
    """Geschwungene Holzbank mit Lattung."""
    def netz():
        b = Netz()
        prof = [(.30, .40), (.24, .435), (.05, .425), (-.10, .415), (-.20, .45), (-.27, .56), (-.32, .72), (-.35, .84)]
        s = np.array(prof)
        w = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(s, axis=0), axis=1))])
        m = 13
        for i in range(m):
            u = (i + .5) * w[-1] / m
            p = np.array([np.interp(u, w, s[:, k]) for k in (0, 1)])
            q = np.array([np.interp(u + .01, w, s[:, k]) for k in (0, 1)])
            a = math.atan2(q[1] - p[1], q[0] - p[0])
            b.add(Netz().rbox((0, 0, 0), (L, .058, .028), "holz_leim", .009), at(0, p[0], p[1], 0, a))
        for e in (-L / 2 + .25, L / 2 - .25):
            for k in range(len(prof) - 1):
                p, q = prof[k], prof[k + 1]
                b.tube([(e, p[0], p[1] - .03), (e, q[0], q[1] - .03)], .017, "strand_weiss_glanz", 8)
            b.tube([(e, .24, .40), (e, .27, 0)], .02, "strand_weiss_glanz", 8)
            b.tube([(e, -.12, .39), (e, -.30, 0)], .02, "strand_weiss_glanz", 8)
        return b
    H.viel("holzbank", netz, at(x, y, 0, rz))
    c, s = abs(math.cos(rz)), abs(math.sin(rz))
    H.wand(x - L / 2 * c - .32 * s, y - L / 2 * s - .32 * c, 0, x + L / 2 * c + .32 * s, y + L / 2 * s + .32 * c, .45)


def kuebel(H, x, y, art, mass=1.0, r=.42, h=.55, mat="strand_koralle", z=0.0):
    """Runder Tontopf; die Pflanze setzt Godot ein."""
    b = H.z("kuebel")
    b.revolve([(.0005, 0), (r * .70, 0), (r * .74, .02), (r * .96, h * .72), (r, h - .06), (r, h), (r - .045, h), (r - .06, h - .07)], mat, 34, "z", (x, y, z))
    b.revolve([(r - .05, h - .06), (.0005, h - .03)], "erde", 28, "z", (x, y, z))
    H.wand(x - r * .85, y - r * .85, z, x + r * .85, y + r * .85, z + h + .5)
    H.extra.setdefault("pflanzen", []).append([art, round(x, 3), round(y, 3), round(z + h - .05, 3), round((x * 57 + y * 31) % 360, 1), mass])


def beet(H, x0, y0, x1, y1, arten, seed, h=.42, mat="strand_wand", dichte=.75):
    """Gemauertes Beet mit Sitzkante aus Holz."""
    b = H.z("kuebel")
    t = .14
    for a in ((x0, y0, x1, y0 + t), (x0, y1 - t, x1, y1), (x0, y0 + t, x0 + t, y1 - t), (x1 - t, y0 + t, x1, y1 - t)):
        b.rbox(((a[0] + a[2]) / 2, (a[1] + a[3]) / 2, h / 2), (a[2] - a[0], a[3] - a[1], h), mat, .01)
        b.rbox(((a[0] + a[2]) / 2, (a[1] + a[3]) / 2, h + .02), (a[2] - a[0] + .05, a[3] - a[1] + .05, .045), "holz_leim", .012)
    flaeche(b, x0 + t, y0 + t, x1 - t, y1 - t, h - .06, "erde")
    H.wand(x0, y0, 0, x1, y1, h)
    r = random.Random(seed)
    nx, ny = max(1, round((x1 - x0 - .3) / dichte)), max(1, round((y1 - y0 - .3) / dichte))
    for i in range(nx):
        for j in range(ny):
            a, m = arten[r.randrange(len(arten))]
            H.extra.setdefault("pflanzen", []).append([a, round(x0 + .2 + (i + .5) * (x1 - x0 - .4) / nx + r.uniform(-.08, .08), 3), round(y0 + .2 + (j + .5) * (y1 - y0 - .4) / ny + r.uniform(-.08, .08), 3), round(h - .08, 3), r.randrange(360), round(m * r.uniform(.85, 1.15), 2)])


# ---- Boden --------------------------------------------------------------------------------------------------------------------
def kurve_band(f, xs, lo, hi, mat, z, messing=True):
    """Einlage zwischen zwei Kurven über x, mit Messingfugen."""
    P = np.array([[(x, a, z) for x, a in zip(xs, lo)], [(x, c, z) for x, c in zip(xs, hi)]])
    f.grid(P, mat, flip=bool(np.concatenate(Netz().grid(P, "x").N)[0][2] < 0))
    if messing:
        for l in (lo, hi):
            f.tube([(x, a, z - .001) for x, a in zip(xs, l)], .006, "messing_matt", 4, False)


def boden(H):
    f, e = H.z("boden"), H.z("einlagen")
    x0, y0, x1, y1 = HOF
    flaeche(f, -X, 0, X, y0, 0, "tz_creme")
    flaeche(f, -X, y0, x0, y1, 0, "tz_creme")
    flaeche(f, x1, y0, X, y1, 0, "tz_creme")
    flaeche(f, -X, y1, X, D, 0, "tz_creme")
    H.wand(-X, 0, -.5, X, D, 0)
    # Wellen quer durch die Halle, im Wartebereich und an der Gepäckausgabe
    def wellen(xa, xb, ym, breit, farben, lang, seed, z=.004):
        xs = np.linspace(xa, xb, int((xb - xa) / .28) + 1)
        n = len(farben)
        s = lambda k: [ym - breit / 2 + breit * k / n + .42 * math.sin(TAU * x / lang + seed) * (1 - .12 * k) for x in xs]
        for k, m in enumerate(farben):
            if m:
                kurve_band(e, xs, s(k), s(k + 1), m, z)
    wellen(-41.4, -4.4, 3.55, 1.9, ["tz_tief", None, "tz_tuerkis", None, "tz_koralle"], 7.4, 0)
    wellen(4.4, 32.6, 3.55, 1.9, ["tz_tief", None, "tz_tuerkis", None, "tz_koralle"], 7.4, 0)
    wellen(-41.4, 5.4, 25.4 + .0, 1.5, ["tz_koralle", None, "tz_orange", None, "tz_gelb"], 6.2, 1)
    wellen(14.6, 41.4, 16.2, 1.7, ["tz_tief", None, "tz_tuerkis", None, "tz_gelb"], 6.6, 2)
    # Sonne im Eingang: Strahlen und Ringe um (0, 6.4)
    cx, cy = 0.0, 6.4
    kreis = lambda r, n=72: [(cx + r * math.cos(a), cy + r * math.sin(a)) for a in np.linspace(0, TAU, n + 1)[:-1]]
    for k in range(24):
        a, c = TAU * k / 24, TAU * (k + 1) / 24
        p = lambda r, t: (cx + r * math.cos(t), cy + r * math.sin(t), .004)
        tt = np.linspace(a, c, 5)
        e.flat([p(1.55, t) for t in tt] + [p(3.7 if k % 2 else 3.2, t) for t in tt[::-1]], ("tz_orange", "tz_gelb", "tz_koralle", "tz_gelb")[k % 4], n=(0, 0, 1))
        e.tube([p(1.55, a), p(3.7, a)], .006, "messing_matt", 4, False)
    e.flat([(*q, .006) for q in kreis(1.5)], "tz_koralle", n=(0, 0, 1))
    e.flat([(*q, .008) for q in kreis(1.12)], "tz_gelb", n=(0, 0, 1))
    for r in (1.12, 1.5, 3.72):
        e.tube([(*q, .006) for q in kreis(r)] + [(*kreis(r)[0], .006)], .008, "messing_matt", 4, False)
    # Veranda, Hof und Vorhalle
    v = H.z("boden_aussen")
    flaeche(v, -X - .2, VORN, X + .2, 0, 0, "tz_aussen")
    flaeche(v, -X - .2, D, X + .2, HINTEN, 0, "tz_aussen")
    for y0_, y1_, m in ((VORN + .5, VORN + 1.0, "tz_tief"), (HINTEN - 1.0, HINTEN - .5, "tz_tief"), (VORN + 1.15, VORN + 1.3, "tz_koralle"), (HINTEN - 1.3, HINTEN - 1.15, "tz_koralle")):
        flaeche(v, -X, y0_, X, y1_, .004, m)


# ---- Hülle ----------------------------------------------------------------------------------------------------------------------
def huelle(H):
    # Vorplatzseite: Glas zwischen den Stützen, davor Blütensteine an den Enden
    glass_wall(H, "front", (-X, 0), (X, 0), 0, decke, 2.0, (2.95, 4.72), [(X + x - 1.68, X + x + 1.68, 2.9) for x in (-24, 0, 24)], "strand_weiss")
    for i, x in enumerate((-24, 0, 24)):
        sliding_door(H, i, x, 0, 0, 0)
        for y in (1.25, -1.2):
            H.z("matten").rbox((x, y, .006), (3.4, 1.9, .014), "fussmatte", .004)
    for xa, xb in ((-41.4, -31.0), (31.0, 41.4)):
        gitter(H, xa, xb, -1.15, .55, 4.55)
        H.z("front_gitter").rbox(((xa + xb) / 2, -1.15, .22), (xb - xa + .24, .5, .44), "strand_wand", .02)
    # Vorfeldseite
    glass_wall(H, "vorfeldseite", (-X, D), (14.0, D), 0, decke, 2.0, (2.95, 4.72), [(X + x - 1.5, X + x + 1.5, 2.9) for x in (-24, -12, 0)], "strand_weiss")
    glass_wall(H, "vorfeldseite", (14.0, D), (X, D), 2.62, decke, 2.0, (2.1,), (), "strand_weiss")
    w = H.z("paneele")
    for xa, xb in ((14.0, 22.3), (25.7, X)):
        w.rbox(((xa + xb) / 2, D, 1.31), (xb - xa, .24, 2.62), "strand_wand", .008)
        H.wand(xa, D - .12, 0, xb, D + .12, 2.62)
    for e in (-1, 1):
        w.rbox((24 + e * 1.66, D, 1.31), (.12, .24, 2.62), "strand_wand", .008)
    for i, x in ((4, -24.0), (5, -12.0), (6, 0.0), (7, 24.0)):
        sliding_door(H, i, x, D, 0, 0, 2.9, 2.6, "auto")
    # Stirnwände mit Fenstern und Wandbild
    for s in (-1, 1):
        x = s * X
        ys = [(0, 4.0), (6.0, 14.4)] if s > 0 else [(0, 4.0), (6.0, 25.6), (32.8, D)]
        ys = ys + ([(16.4, 20.0), (22.0, D)] if s > 0 else [])
        letzte = 0
        for a, c in ys:
            w.rbox((x, (a + c) / 2, 2.52), (.30, c - a, 5.04), "strand_wand", .008)
            H.wand(x - .15, a, 0, x + .15, c, 5)
            if a > letzte:
                for z0, z1 in ((0, .75), (3.6, 5.04)):
                    w.rbox((x, (a + letzte) / 2, (z0 + z1) / 2), (.30, a - letzte, z1 - z0), "strand_wand", .008)
                H.z("vorfeldseite_glas").flat([(x, letzte, .75), (x, a, .75), (x, a, 3.6), (x, letzte, 3.6)], "glas_halle", n=(s, 0, 0))
                for y in np.arange(letzte + 2, a - .5, 2.0):
                    w.rbox((x, y, 2.17), (.12, .07, 2.85), "strand_weiss", .008)
                H.wand(x - .12, letzte, 0, x + .12, a, 5)
            letzte = c
        welle(H, 6.3 if s < 0 else 22.2, 25.3 if s < 0 else 33.8, x + s * .15, .0, 5.0, 7 + s, s, (15.0 if s < 0 else 28.0, 3.4, .95), "front_wandbild", True)
    # Palmenhof
    x0, y0, x1, y1 = HOF
    glass_wall(H, "hof", (x0, y0), (x1, y0), 0, decke, 2.0, (2.95, 4.72), [(1.9, 4.9, 2.7)], "strand_weiss")
    glass_wall(H, "hof", (x0, y1), (x1, y1), 0, decke, 2.0, (2.95, 4.72), [(7.1, 10.1, 2.7)], "strand_weiss")
    sliding_door(H, 9, 2.6, y1, 0, 0, 2.9, 2.4, "auto")
    glas = H.z("hof_glas")
    b = H.z("hof")
    b.rbox((-2.6, y0, 1.35), (.05, .06, 2.7), "strand_weiss", .006)     # feste Scheibe statt Tür zur Halle
    glas.flat([(-4.1, y0, 0), (-1.1, y0, 0), (-1.1, y0, 2.7), (-4.1, y0, 2.7)], "glas_halle", n=(0, -1, 0))
    H.wand(-4.1, y0 - .06, 0, -1.1, y0 + .06, 2.7)
    for s, x in ((1, x0), (-1, x1)):
        wand(H, x, y0 + .1, x, y1 - .1, 4.95, 0, "strand_wand", False, "hofwand", .24)
    hof(H)


def hof(H):
    x0, y0, x1, y1 = HOF
    b = H.z("hof")
    flaeche(b, x0, y0, x1, y1, -.02, "strand_deck")
    welle(H, y0 + .3, y1 - .3, x0 + .12, .16, 4.9, 21, 1, (17.4, 3.1, 1.15), "hofwand", True)
    welle(H, y0 + .3, y1 - .3, x1 - .12, .16, 4.9, 34, -1, None, "hofwand", True, STREIFEN[::-1])
    # Teich mit Mosaikrand
    tx0, ty0, tx1, ty1 = -3.4, 16.2, 1.6, 21.4
    for a in ((tx0, ty0, tx1, ty0 + .32), (tx0, ty1 - .32, tx1, ty1), (tx0, ty0 + .32, tx0 + .32, ty1 - .32), (tx1 - .32, ty0 + .32, tx1, ty1 - .32)):
        b.rbox(((a[0] + a[2]) / 2, (a[1] + a[3]) / 2, .20), (a[2] - a[0], a[3] - a[1], .44), "strand_mosaik", .015)
    flaeche(b, tx0 + .3, ty0 + .3, tx1 - .3, ty1 - .3, .06, "strand_mosaik")
    flaeche(H.z("teich"), tx0 + .3, ty0 + .3, tx1 - .3, ty1 - .3, .33, "strand_wasser")
    H.wand(tx0, ty0, 0, tx1, ty1, .42)
    H.extra["brunnen"] = [[tx0 + 1.2, 18.8, .33], [tx1 - 1.2, 18.8, .33]]
    pf = H.extra.setdefault("pflanzen", [])
    beet(H, -5.7, 13.5, 1.6, 15.2, [("agave_blau", .55), ("agave_bunt", .5), ("farn_a", .8), ("strandhafer_a", .7), ("agave_bunt", .42)], 3)
    beet(H, -5.7, 22.6, .2, 24.4, [("farn_b", .8), ("agave_blau", .6), ("agave_bunt", .45), ("strandhafer_b", .7)], 4)
    beet(H, 4.3, 13.5, 5.7, 21.6, [("farn_a", .8), ("agave_bunt", .5), ("agave_blau", .45), ("farn_c", .8)], 5)
    for a, x, y, m, g in (("kokospalme_a", -4.6, 14.3, .92, 20), ("kokospalme_b", 5.0, 15.6, .86, 140), ("kokospalme_c", -4.2, 23.4, .95, 250), ("faecherpalme_b", 5.0, 19.7, .62, 60), ("zwergpalme", -1.4, 14.2, .75, 90)):
        pf.append([a, x, y, .30, g, m])
        H.wand(x - .2, y - .2, 0, x + .2, y + .2, 3)
    bank(H, 3.1, 18.6, HALF)
    bank(H, -4.75, 18.8, -HALF)
    for x, y in ((3.0, 15.0), (3.0, 22.0)):
        H.lampe(x, y, 3.2, .8, 6)


# ---- Räume -----------------------------------------------------------------------------------------------------------------------
def raeume(H):
    s = H.z("schilder")
    H.extra["dachname"] = [0, VORN - .22, 5.62]
    # Trennwand Land- und Luftseite, darüber Glas
    y = 13.0
    for a, c in ((-X, -14.0), (-10.0, -6.0), (14.0, 15.3), (18.7, X)):
        wand(H, a, y, c, y)
    for a, c, z0 in ((-14.0, -10.0, 2.75), (15.3, 18.7, 2.9)):
        wand(H, a, y, c, y, 3.8, z0)
    glass_wall(H, "trennglas", (-X, y), (-6.0, y), 3.86, decke, 3.0, (), (), "strand_weiss", .10, False, .05)
    glass_wall(H, "trennglas", (6.0, y), (X, y), 3.86, decke, 3.0, (), (), "strand_weiss", .10, False, .05)
    sliding_door(H, 3, 17.0, y, 0, 0, 3.2, 2.6, "ausgang")
    welle(H, -40.6, -19.4, y - .10, .17, 3.78, 11, -1, (-29.6, 2.35, .85))
    welle(H, 19.0, 32.8, y - .10, .17, 3.78, 12, -1, None)
    # ---- Check-in ----
    for i in range(8):
        checkin(H, i, -37.0 + 2 * i, 9.4, "")
    c = H.z("checkin")
    yb = 11.95
    c.rbox((-30, yb, .16), (17.0, .90, .30), "flug_dunkel", .01)
    c.rbox((-30, yb, .33), (17.0, .80, .04), "gummi_band", .01)
    for e in (yb - .47, yb + .47):
        c.rbox((-30, e, .24), (17.2, .05, .42), "flug_metall", .01)
    H.wand(-38.4, yb - .5, 0, -21.6, yb + .5, .40)
    for e, xx in ((0, -39.0), (1, -21.0)):
        c.rbox((xx, yb, .85), (1.1, 1.3, 1.7), "strand_koralle", .04, 3)
        for q in range(9):
            c.rbox((xx + (.56 if e == 0 else -.56), yb - .40 + q * .10, .62), (.006, .095, .56), "flug_dunkel", .002, 1)
        H.wand(xx - .55, yb - .65, 0, xx + .55, yb + .65, 1.7)
    H.extra["sammelband"] = dict(y=yb, z=.355, mitte=-30.0, raender=[[-39.0, -30.0], [-30.0, -21.0]])
    for r in range(3):
        yy = 7.3 - r * 1.05
        stanchion(H.z("absperrung"), [(-37 + a * 2.2, yy) for a in range(6)])
        H.wand(-37, yy - .05, 0, -26, yy + .05, 1.0)
    sign(s, -30, 6.6, 4.05, 0, [("icon", "koffer"), ("text", "Check-in", "schild_gelb"), ("text", "1-8")], h=.5, hang=1.4)
    for i, x in enumerate((-10.2, -8.8, -7.4, 7.4, 8.8, 10.2)):
        kiosk(H, i, x, 5.4, 0)
    # ---- Abflugtafel über der Mitte ----
    s.rbox((0, 9.6, 5.35), (8.6, .30, 2.36), "strand_tief", .05, 3)
    s.rbox((0, 9.6, 4.10), (8.6, .34, .10), "holz_leim", .012)
    for e in (-3.6, 3.6):
        s.tube([(e, 9.6, 6.5), (e, 9.6, tonne(e) - .1)], .025, "messing_matt", 8)
    H.schirm("tafel", 0, 9.44, 5.36, 8.2, 2.1, 0, 0, False)
    H.schirm("tafel_r", 0, 9.76, 5.36, 8.2, 2.1, math.pi, 0, False)
    sign(s, -12, 12.86, 3.28, 0, [("icon", "pfeil"), ("icon", "flug"), ("text", "Gates 1-3", "schild_gelb"), ("text", "Security")], h=.46, double=False)
    sign(s, 17, 12.86, 3.36, 0, [("icon", "koffer"), ("text", "Arrivals  Ankunft", "schild_gelb")], h=.42, double=False)
    sign(s, 30, 3.0, 4.05, 0, [("icon", "mann"), ("icon", "frau"), ("text", "Toiletten", "schild_gelb"), ("icon", "pfeil", -HALF)], hang=2.2)
    # ---- Auskunft: Tresen in Form eines Surfbretts ----
    q = H.z("auskunft")
    ax, ay = 13.6, 7.4
    form = lambda k: [(ax + 2.5 * k * math.cos(t) , ay + .78 * k * abs(math.sin(t)) ** .85 * math.copysign(1, math.sin(t)), 0) for t in np.linspace(0, TAU, 65)[:-1]]
    hoch = lambda P, z: [(p[0], p[1], z) for p in P]
    q.loft([hoch(form(.90), 0), hoch(form(.90), .10)], "flug_dunkel", False, False)
    q.loft([hoch(form(.92), .10), hoch(form(.97), .60), hoch(form(.96), .98)], "strand_tuerkis", False, False)
    for z, m in ((.36, "strand_creme"), (.46, "strand_gelb"), (.56, "strand_koralle")):
        q.loft([hoch(form(.965), z), hoch(form(.975), z + .035), hoch(form(.965), z + .07)], m, False, False)
    q.loft([hoch(form(1.02), .98), hoch(form(1.04), 1.0), hoch(form(1.04), 1.03), hoch(form(1.02), 1.05)], "holz_leim", True, True)
    H.wand(ax - 2.3, ay - .5, 0, ax + 2.3, ay + .5, 1.05)
    q.tube([(ax, ay, 1.0), (ax, ay, 3.3)], .05, "messing_matt", 12)
    q.revolve([(.0005, 3.1), (.52, 3.12), (.56, 3.18), (.56, 3.72), (.52, 3.78), (.0005, 3.80)], "strand_sonne", 40, "z", (ax, ay, 0))
    for a in range(4):
        text(q, "i", "Playfair", .62, "strand_tief", at(ax, ay, 3.24, a * HALF) @ at(0, -.565, 0), 0)
    H.teil("mikrofon", Netz().revolve([(.05, 0), (.055, .01), (.05, .02)], "flug_dunkel", 18, "z").tube([(0, 0, .02), (0, .01, .16), (0, -.05, .27)], .006, "flug_metall", 8), at(ax - .5, ay - .42, 1.052), art="knopf", weg=[0, 0, 0], text="Durchsage", aktion="durchsage", griff=[.25, .25, .40])
    H.ding("classic_laptop", ax + .6, ay + .1, 1.052, 180)
    H.ding("potted_plant_04", ax - 1.7, ay, 1.052, 30, scale=.7)
    H.ding("bar_chair_round_01", ax + .5, ay + 1.35, 0, 190)
    H.ding("bar_chair_round_01", ax - .7, ay + 1.35, 0, 170)
    # ---- Autovermietung in der Nische ----
    a = H.z("vermietung")
    for x in (6.0, 14.0):
        wand(H, x, 13.0 if x > 6 else 13.0, x, 17.0)
    wand(H, 6.0, 17.0, 14.0, 17.0)
    welle(H, 6.15, 13.85, 16.90, .17, 3.78, 40, -1, (10.0, 2.1, .7), farben=["strand_wein", "strand_koralle", "strand_orange", "strand_gelb", "strand_creme"])
    shopfront(H, "vermietung", 6.1, 13.9, 13.0, 0, "SUNROCK CARS", "strand_koralle", 2.95, .75, "BebasNeue", 0, "leuchtweiss")
    counter(H, "vermietung", 10.0, 14.9, 0, 0, 5.4, .75, 1.05, "holz_leim", "strand_terrazzo_tisch")
    for i, x in enumerate((8.3, 10.0, 11.7)):
        H.ding("classic_laptop", x, 14.95, 1.075, 180)
        H.ding("bar_chair_round_01", x, 15.9, 0, 180 + i * 12)
    for i in range(5):                                                   # Schlüsselbrett
        for j in range(3):
            a.rbox((8.2 + i * .9, 16.66, 1.35 + j * .28), (.10, .03, .17), ("strand_gelb", "strand_creme", "strand_tuerkis")[(i + j) % 3], .012)
    kuebel(H, 6.7, 13.6, "zwergpalme", .55, .32, .45, "strand_tuerkis")
    kuebel(H, 13.3, 13.6, "agave_bunt", .8, .32, .45, "strand_gelb")
    surfladen(H)
    restroom(H, "halle", 33.0, 1.2, 0)
    kontrolle(H)
    lounge(H)
    ausgabe(H)
    # ---- Sitzinseln und Pflanzen in der Halle ----
    for x in (-18.0, 18.0):
        bank(H, x, 7.6 if x < 0 else 1.6, math.pi if x < 0 else 0)
    for x, yy, art, m, f in ((-41.0, 1.0, "dattelpalme", .42, "strand_koralle"), (-20.2, 1.0, "faecherpalme_a", .42, "strand_tuerkis"), (-4.0, 1.0, "zwergpalme", .8, "strand_gelb"), (4.0, 1.0, "zwergpalme", .8, "strand_koralle"), (20.2, 1.0, "faecherpalme_b", .42, "strand_tuerkis"), (31.9, 1.0, "orangenbaum", .55, "strand_orange"), (-19.0, 12.2, "agave_blau", .9, "strand_gelb"), (-7.0, 12.2, "zwergpalme", .7, "strand_koralle"), (18.9 + .6, 12.2, "agave_bunt", .9, "strand_tuerkis"), (-16.0, 12.2, "farn_a", 1.0, "strand_orange")):
        kuebel(H, x, yy, art, m, .42, .55, f)
    for x, yy in ((-21.6, 1.0), (21.9, 1.0), (5.6, 1.0)):
        bin3(H.z("muell"), x, yy, 0, math.pi)
        H.wand(x - .57, yy - .22, 0, x + .57, yy + .22, 1.0)
    vending(H, 0, 32.2, 12.2, 0, -HALF)
    for i in range(6):
        H.viel("wagen", cart, at(27.4, 1.6 + i * .30, 0, math.pi))
    H.wand(27.1, 1.1, 0, 27.7, 3.6, 1.0)
    H.extra["wagen"] = [[-20.4, 3.0, 0, 20], [21.8, 3.4, 0, 200], [33.0, 17.5, 0, 90], [20.0, 17.0, 0, 0]]
    A.geldautomat(H.z("kleinteile"), 28.9, 12.62, 0)
    A.geldautomat(H.z("kleinteile"), 30.0, 12.62, 0, "flug_gruen")
    H.wand(28.4, 12.3, 0, 30.5, 12.9, 1.96)
    A.putzwagen(H.z("kleinteile"), 31.5, 11.5, HALF)
    H.ding("WetFloorSign_01", 31.4, 9.6, 0, 25)
    for i, (x, yy, rz) in enumerate(((-15.4, 3.2, .5), (15.2, 3.4, -.5))):
        A.werbetraeger(H, i, x, yy, 0, rz)
    for x, yy, z, rz in ((-15.2, 12.84, 1.25, 0), (15.0, 12.84, 1.25, 0), (-18.16, 18.0, 1.25, -HALF), (14.16, 22.0, 1.25, HALF)):
        A.feuerkasten(H.z("kleinteile"), x, yy, z, rz)
    A.uhr(H.z("kleinteile"), 12.0, 3.2, 4.7, tonne(12.0) - 5.1)
    A.uhr(H.z("kleinteile"), -24.0, 29.0, 4.7, tonne(-24.0) - 5.1)


def surfladen(H):
    """Surfladen in der Halle: Bretterwand, Kleidung, Hüte, Handtücher; offen nach vorn und zur Westseite."""
    b = H.z("surfladen")
    x0, x1, y0, y1 = 20.6, 28.0, 6.0, 12.86
    flaeche(b, x0, y0, x1, y1, .006, "strand_deck")
    for a, c in (((x0, y0), (x1, y0)), ((x0, y0), (x0, y1)), ((x1, y0), (x1, y1))):
        b.rbox(((a[0] + c[0]) / 2, (a[1] + c[1]) / 2, .008), (abs(c[0] - a[0]) + .04, abs(c[1] - a[1]) + .04, .016), "messing_matt", .003, 1)
    # Strandhütte: Holzpfosten, Rückwand aus Brettern, Markise
    for x in (x0 + .1, (x0 + x1) / 2, x1 - .1):
        for y in (y0 + .1, y1 - .1):
            b.rbox((x, y, 1.65), (.14, .14, 3.3), "holz_leim", .015)
            H.wand(x - .07, y - .07, 0, x + .07, y + .07, 3.3)
    farben = ["strand_tuerkis", "strand_creme", "strand_koralle", "strand_creme", "strand_gelb", "strand_creme"]
    for i in range(37):
        b.rbox((x0 + .1 + (i + .5) * (x1 - x0 - .2) / 37, y1 - .06, 1.5), (.192, .03, 3.0), farben[i % 6] + "_brett", .006)
    b.rbox((x1 - .06, (y0 + y1) / 2 + 1.7, 1.5), (.05, 3.2, 3.0), "holz_leim", .01)
    H.wand(x1 - .1, 7.8, 0, x1, y1, 3)
    for y in (y0 + .1, y1 - .1):
        b.rbox(((x0 + x1) / 2, y, 3.36), (x1 - x0 + .3, .16, .18), "holz_leim", .015)
    for x in (x0 + .1, (x0 + x1) / 2, x1 - .1):
        b.rbox((x, (y0 + y1) / 2, 3.36), (.14, y1 - y0, .18), "holz_leim", .015)
    # gestreifte Markise mit Volant
    n = 18
    w = (x1 - x0 + .5) / n
    for i in range(n):
        a = x0 - .25 + i * w
        m = "strand_stoff_koralle" if i % 2 else "strand_stoff_weiss"
        for nn in (1, -1):
            b.flat([(a, y0 + 1.7, 3.95), (a + w, y0 + 1.7, 3.95), (a + w, y0 - .75, 3.18), (a, y0 - .75, 3.18)], m, n=(0, -.3 * nn, nn))
            u = np.linspace(0, 1, 9)
            b.flat([(a, y0 - .75, 3.18)] + [(a + w * t, y0 - .75, 3.18 - .16 - .07 * math.sin(math.pi * t)) for t in u] + [(a + w, y0 - .75, 3.18)], m, n=(0, -nn, 0))
    for x in (x0 + .1, x1 - .1):
        b.tube([(x, y0 + .1, 2.75), (x, y0 - .72, 3.17)], .015, "messing_matt", 8)
    b.rbox(((x0 + x1) / 2, y0 + .02, 2.98), (4.6, .07, .50), "strand_tief", .06, 3)
    text(b, "Sunrock Surf", "Pacifico", .30, "leuchtschrift", at((x0 + x1) / 2, y0 - .02, 2.90), .015)
    # Bretter an der Rückwand und im Ständer
    for i in range(12):
        x = x0 + .55 + i * .56
        brett_an(H, i % 6, at(x, y1 - .32, .10, .06 * math.sin(i * 3), -.05))
    b.rbox(((x0 + x1) / 2, y1 - .34, .05), (x1 - x0 - .5, .34, .10), "holz_leim", .01)
    b.rbox(((x0 + x1) / 2, y1 - .20, 1.52), (x1 - x0 - .5, .10, .06), "holz_leim", .01)
    H.wand(x0 + .2, y1 - .55, 0, x1 - .2, y1 - .1, 2.2)
    for i in range(6):                                                   # liegende Bretter im Seitenregal
        z = .55 + (i % 3) * .62
        brett_an(H, (i * 2 + 1) % 6, at(x1 - .36, 8.1 + (i // 3) * 2.25, z, HALF, 0) @ at(0, 0, 0, 0, 0, HALF) @ at(0, 0, 0, HALF))
        if i < 3:
            for y in (8.2, 9.6, 10.6, 12.0):
                b.rbox((x1 - .32, y, z - .30), (.52, .05, .04), "holz_leim", .008)
    H.wand(x1 - .66, 7.9, 0, x1 - .1, 12.4, 2.0)
    staender(H, 22.2, 8.2, 0)
    staender(H, 24.6, 8.2, 0, 1.6, ("strand_stoff_blau", "strand_stoff_weiss", "strand_stoff_gelb"))
    staender(H, 22.2, 10.4, 0, 1.6, ("strand_stoff_gelb", "strand_stoff_koralle", "strand_stoff_weiss"))
    # Tisch mit Handtüchern und Hüten
    b.rbox((24.8, 10.4, .72), (1.8, .95, .05), "holz_leim", .012)
    b.rbox((24.8, 10.4, .30), (1.7, .85, .04), "holz_leim", .012)
    for ex in (-.82, .82):
        for ey in (-.40, .40):
            b.rbox((24.8 + ex, 10.4 + ey, .36), (.06, .06, .70), "holz_leim", .008)
    H.wand(23.9, 9.92, 0, 25.7, 10.88, .75)
    for i in range(4):
        tuecher(H, b, 24.15 + i * .43, 10.62, .745, i)
        tuecher(H, b, 24.15 + i * .43, 10.4, .32, i + 9)
    for i in range(4):
        H.viel("hut", hut, at(24.15 + i * .44, 10.15, .748, i))
    for i in range(4):
        for j in range(2):
            H.viel("hut", hut, at(x1 - .10, 0, 0) @ at(0, 6.4 + i * .42, 1.55 + j * .55, 0, 0, -HALF))
    for j in range(2):
        b.rbox((x1 - .06, 7.05, 1.62 + j * .55), (.04, 1.7, .09), "holz_leim", .008)
    # Kasse
    counter(H, "surfladen", 21.45, 6.75, 0, 0, 1.3, .6, .98, "strand_tuerkis_brett", "holz_leim")
    H.ding("CashRegister_01", 21.45, 6.75, 1.0, 180)
    H.extra.setdefault("kassen", []).append([21.45, 6.75])
    H.lampe(22.6, 8.6, 3.2, 1.1, 7)
    H.lampe(26.0, 10.2, 3.2, 1.1, 7)
    for x, y in ((22.6, 8.6), (26.0, 10.2)):
        H.viel("korb", korb, at(x, y, 3.0, x, 0, 0, .8))
        b.tube([(x, y, 3.25), (x, y, 3.36)], .006, "flug_dunkel", 5)
        b.rbox((x, y, 3.40), (.10, 6.6, .06), "holz_leim", .01)


def kontrolle(H):
    s = H.z("schilder")
    egate(H, 0, -12.0, 12.35, 0, 3, "schleuse")
    k = H.z("kontrolle")
    for e in (-1, 1):                                                    # Glas neben den Schleusen
        k.rbox((-12 + e * 1.78, 12.35, .55), (.40, .05, 1.1), "glas_halle", .01)
        H.wand(-12 + e * 1.56, 12.3, 0, -12 + e * 2.0, 12.4, 1.1)
        k.rbox((-12 + e * 2.0, 12.68, .55), (.05, .62, 1.1), "glas_halle", .01)
        H.wand(-12 + e * 2.0 - .03, 12.3, 0, -12 + e * 2.0 + .03, 13, 1.1)
    wand(H, -18.0, 13.1, -18.0, 23.4)
    welle(H, 13.3, 23.2, -17.90, .17, 3.78, 60, 1, None, "wandbild", True)
    lane(H, 0, -15.4, 14.4)
    lane(H, 1, -9.6, 14.4)
    for a, c in ((-17.9, -16.95), (-13.25, -11.15), (-7.4, -6.15)):     # Sperren zwischen den Spuren
        k.rbox(((a + c) / 2, 18.3, .55), (c - a, .04, 1.1), "glas_halle", .01)
        k.rbox(((a + c) / 2, 18.3, 1.12), (c - a, .06, .04), "messing_matt", .01)
        H.wand(a, 18.25, 0, c, 18.35, 1.12)
    sign(s, -12.0, 14.0, 3.5, 0, [("text", "Security  Sicherheitskontrolle", "schild_gelb")], hang=2.6)
    for y in (20.6, 22.0):
        k.rbox((-12.2, y, .43), (1.5, .42, .08), "strand_stoff_koralle", .03, 3)
        k.rbox((-12.2, y, .20), (1.3, .30, .38), "holz_leim", .02)
        H.wand(-12.95, y - .21, 0, -11.45, y + .21, .47)
    f = H.z("einlagen")                                                  # Laufwege
    for x in (-13.85, -8.05):
        for i in range(8):
            f.flat([(x - .35, 14.6 + i * 1.05, .004), (x, 14.95 + i * 1.05, .004), (x + .35, 14.6 + i * 1.05, .004), (x + .35, 14.85 + i * 1.05, .004), (x, 15.2 + i * 1.05, .004), (x - .35, 14.85 + i * 1.05, .004)], "tz_tuerkis" if i % 2 else "tz_koralle", n=(0, 0, 1))


def lounge(H):
    s = H.z("schilder")
    for i, (x, n) in enumerate(((-24.0, 1), (-12.0, 2), (0.0, 3))):
        gate(H, x, n, 27.4, 31.4)
    # Strandbar
    b = H.z("bar")
    wand(H, -32.6, 13.1, -32.6, 22.4)
    flaeche(H.z("einlagen"), -32.4, 13.2, -18.2, 22.4, .003, "strand_schach")
    welle(H, -32.4, -18.2, 13.10, .17, 3.78, 71, 1, (-21.6, 2.3, .8))
    bx, by = -26.0, 16.6
    counter(H, "bar", bx, by, 0, math.pi, 7.6, .75, 1.08, "strand_tuerkis_brett", "strand_terrazzo_tisch")
    b.rbox((bx, 13.75, .45), (8.4, .58, .88), "holz_leim", .01)
    b.rbox((bx, 13.75, .91), (8.5, .64, .05), "strand_terrazzo_tisch", .01)
    H.wand(bx - 4.2, 13.2, 0, bx + 4.2, 14.1, .95)
    for k, z in enumerate((1.55, 2.02, 2.49)):
        b.rbox((bx, 13.36, z), (7.8, .30, .035), "holz_leim", .006)
        b.rbox((bx, 13.52, z - .02), (7.8, .012, .012), "leucht_linie", .002, 1)
        for i in range(8):
            H.ding(("wine_bottles_01", "brass_goblets", "ceramic_vase_03")[(i * 2 + k) % 3], bx - 3.5 + i, 13.36, z + .02, i * 40)
    coffee_machine(b, at(bx + 2.6, 13.72, .935, math.pi))
    for i, m in enumerate(("lemon", "food_lime_01", "food_kiwi_01", "food_apple_01", "bananas", "food_pomegranate_01")):
        H.ding("wooden_bowl_01", bx - 3.0 + i * .62, 13.72, .935, i * 40)
        for a in range(3):
            H.ding(m, bx - 3.0 + i * .62 + .05 * math.cos(a * 2.1), 13.72 + .05 * math.sin(a * 2.1), .975, a * 100, solid=False)
    for i, m in enumerate(("croissant", "carrot_cake", "strawberry_chocolate_cake", "croissant")):
        H.ding(m, bx + 1.6 + i * .5, by, 1.105, i * 50, solid=False)
    H.ding("CashRegister_01", bx - 2.9, by, 1.105, 0)
    # Strohdach über dem Tresen auf Holzpfosten
    for x in (bx - 3.7, bx + 3.7):
        b.tube([(x, by - .1, 1.05), (x, by - .1, 3.0)], .055, "holz_leim", 12)
    for i in range(3):
        z0, z1, e0, e1 = 2.78 + i * .20, 3.14 + i * .20, 1.35 - i * .38, .62 - i * .30
        r = random.Random(i)
        for sd in (-1, 1):
            for j in range(118):
                x = bx - 4.3 + j * 8.6 / 118
                w = 8.6 / 118 * 1.25
                dz = r.uniform(-.07, .05)
                b.flat([(x, by - .1 + sd * e1, z1), (x + w, by - .1 + sd * e1, z1), (x + w + r.uniform(-.02, .02), by - .1 + sd * e0, z0 + dz), (x + r.uniform(-.02, .02), by - .1 + sd * e0, z0 + dz)], "strand_stroh", n=(0, sd * .5, 1))
                b.flat([(x, by - .1 + sd * e1, z1 - .02), (x + w, by - .1 + sd * e1, z1 - .02), (x + w, by - .1 + sd * e0, z0 + dz), (x, by - .1 + sd * e0, z0 + dz)], "strand_stroh", n=(0, -sd * .5, -1))
    b.rbox((bx, by - .1, 3.52), (8.7, .16, .10), "strand_stroh", .04, 3)
    b.rbox((bx, by + 1.42, 2.62), (3.6, .06, .52), "strand_tief", .05, 3)
    for e in (-1.5, 1.5):
        b.tube([(bx + e, by + 1.42, 2.87), (bx + e, by + .9, 3.0)], .008, "messing_matt", 6)
    text(b, "Playa Bar", "Pacifico", .32, "leuchtschrift", at(bx, by + 1.455, 2.54, math.pi), .015)
    for i in range(3):
        H.schirm(f"menue_{i}", bx - 1.9 + i * 1.9, by - .55, 2.42, 1.7, .72, math.pi, 0, zone="bar")
    for x in (bx - 2.6, bx + 2.6):
        b.tube([(x, by - .52, 2.78), (x, by - .30, 3.05)], .012, "messing_matt", 6)
    for i in range(8):
        H.ding("bar_chair_round_01", bx - 3.4 + i * .97, by + .95, 0, (i * 23) % 40 - 20)
    for x, y in ((-30.6, 20.0), (-27.4, 20.9), (-24.0, 20.0), (-20.6, 20.9)):
        tisch(b, x, y, .42, .72)
        H.wand(x - .3, y - .3, 0, x + .3, y + .3, .72)
        for a in (30, 150, 270):
            sitz(H, x + .98 * math.cos(math.radians(a)), y + .98 * math.sin(math.radians(a)), math.radians(a) + HALF)
    # Toiletten hinter der Bar
    restroom(H, "luft", -41.85, 13.3, 0, True)
    sign(s, -36.0, 25.0, 4.05, 0, [("icon", "mann"), ("icon", "frau"), ("text", "Toiletten", "schild_gelb"), ("icon", "pfeil")], hang=2.6)
    # Ruhezone im Westen: Rattansessel, Sofas, Pflanzen
    c = H.z("teppiche")
    c.revolve([(2.7, .004), (2.7, .018), (.0005, .018)], "teppich_strand", 60, "z", (-37.6, 29.6, 0))
    c.revolve([(2.3, .004), (2.3, .018), (.0005, .018)], "teppich_strand2", 60, "z", (-31.4, 30.6, 0))
    for (cx, cy), n in (((-37.6, 29.6), 6), ((-31.4, 30.6), 5)):
        tisch(H.z("bar"), cx, cy, .52, .42)
        H.wand(cx - .4, cy - .4, 0, cx + .4, cy + .4, .42)
        for i in range(n):
            a = TAU * i / n + .4
            sitz(H, cx + 1.62 * math.cos(a), cy + 1.62 * math.sin(a), a + HALF)
    for x, y, a_, m, f in ((-41.2, 25.0, "dattelpalme", .45, "strand_tuerkis"), (-41.2, 33.2, "zwergpalme", .9, "strand_koralle"), (-34.6, 33.2, "faecherpalme_a", .42, "strand_gelb"), (-28.9, 33.2, "agave_blau", .9, "strand_orange"), (-19.1, 23.0, "faecherpalme_b", .42, "strand_koralle"), (-32.0, 23.2, "farn_b", 1.0, "strand_gelb"), (5.2, 33.1, "zwergpalme", .8, "strand_orange"), (5.3, 26.0, "farn_a", 1.0, "strand_tuerkis"), (-6.8, 24.2, "zwergpalme", .7, "strand_gelb")):
        kuebel(H, x, y, a_, m, .42, .55, f)
    # Sitzreihen zwischen den Gates
    for x in (-17.4, -5.6):
        for d, r in ((-.46, math.pi), (.46, 0)):
            for y in (28.0, 31.6):
                bench(H, x, y + d, 0, r, 5, "strand_sitz_tuerkis" if y < 30 else "strand_sitz_koralle")
        for y in (28.0, 31.6):
            H.wand(x - 1.5, y - .85, 0, x + 1.5, y + .85, .46)
    vending(H, 1, -18.6 - 1.2, 23.4 - 3, 0, math.pi) if False else None
    bin3(H.z("muell"), -9.2, 25.0, 0, 0)
    H.wand(-9.77, 24.78, 0, -8.63, 25.22, 1.0)
    # Fernrohre an der Scheibe zum Meer
    for i, x in enumerate((-36.0, -7.4)):
        t = Netz().tube([(0, 0, .0), (0, 0, .10)], .05, "messing_matt", 14).rbox((0, 0, .20), (.20, .34, .20), "strand_koralle", .05, 3)
        for e in (-.045, .045):
            t.tube([(e, -.17, .22), (e, -.25, .22)], .026, "flug_dunkel", 14)
            t.tube([(e, .16, .22), (e, .30, .22)], [.034, .042], "flug_dunkel", 16)
        H.z("bar").revolve([(.22, 0), (.22, .03), (.05, .06), (.05, 1.18)], "messing_matt", 22, "z", (x, 33.2, 0))
        H.teil(f"fernrohr_{i}", t, at(x, 33.2, 1.18), art="fernrohr", text="Fernrohr", griff=[.3, .6, .4])
    # Andenkenladen
    d = H.z("andenken")
    wand(H, 14.0, 17.1, 14.0, 33.88)
    wand(H, 6.0, 22.0, 13.9, 22.0)
    wand(H, 6.0, 22.0, 6.0, 25.2)
    flaeche(H.z("einlagen"), 6.1, 22.1, 13.9, 33.9, .003, "strand_schach")
    welle(H, 6.2, 13.85, 22.10, .17, 3.78, 81, 1, (10, 2.4, .7))
    shopfront(H, "andenken", 25.3, 33.7, 0, 0, "SOUVENIRS", "strand_tuerkis", 2.95, .75) if False else None
    d.rbox((6.05, 29.5, 3.32), (.24, 8.4, .74), "strand_tuerkis", .02)
    text(d, "Souvenirs & Presse", "Pacifico", .46, "leuchtschrift", at(5.92, 29.5, 3.18, -HALF), .02)
    d.rbox((5.94, 29.5, 2.96), (.012, 8.3, .02), "leucht_linie", .002, 1)
    for x, y, rz, w, m in ((8.2, 24.9, 0, 2.4, "pluesch"), (11.6, 24.9, 0, 2.6, "schoko"), (8.2, 27.6, 0, 2.4, "presse"), (11.6, 27.6, 0, 2.6, "duft"), (11.6, 30.3, 0, 2.6, "wein")):
        gondola(H, x, y, 0, rz, w, 1.35, m, int(x * 3 + y), zone="andenken")
    for y, m in ((25.6, "presse"), (29.0, "schoko")):
        gondola(H, 13.66, y, 0, -HALF, 3.2, 1.95, m, int(y), False, "andenken")
    counter(H, "andenken", 8.4, 31.6, 0, 0, 2.4, .7, 1.0, "strand_koralle_brett", "holz_leim")
    H.ding("CashRegister_01", 8.4, 31.6, 1.02, 180)
    H.extra.setdefault("kassen", []).append([8.4, 31.6])
    for i in range(5):
        H.viel("hut", hut, at(10.9 + (i % 3) * .5, 33.0 + (i // 3) * .3, .92, i))
    d.rbox((11.4, 33.1, .45), (1.8, .8, .9), "holz_leim", .012)
    H.wand(10.5, 32.7, 0, 12.3, 33.5, .92)
    # Reisegepäck, das neben den Sitzen steht
    r = random.Random(5)
    arten = [("koffer_b", suitcase), ("koffer_r", lambda: suitcase(.42, .25, .58, "koffer_rot")), ("koffer_g", lambda: suitcase(.40, .24, .55, "koffer_gelb")), ("tasche_g", duffel), ("koffer_t", lambda: suitcase(.44, .26, .64, "strand_tuerkis"))]
    for x, y in ((-19.2, 28.9), (-15.7, 32.3), (-7.4, 27.3), (-3.9, 31.0), (-36.0, 28.0), (-30.0, 29.0), (-17.0, 6.6), (19.4, 1.0), (-28.8, 20.4), (20.0, 27.6), (37.6, 20.2)):
        for j in range(r.randint(1, 3)):
            n, fn = arten[r.randrange(5)]
            H.viel(n, fn, at(x + j * .56, y + r.uniform(-.12, .12), 0, r.uniform(-.5, .5)))


def sitz(H, x, y, rz):
    H.viel("sessel", sessel, at(x, y, 0, rz - math.pi + math.pi))
    H.wand(x - .34, y - .34, 0, x + .34, y + .34, .45)


def gate(H, x, n, yd, ye):
    """Flugsteig mit Pult aus Holz, runder Ziffernscheibe und Schleuse."""
    zone = f"gate{n}"
    b = H.z(zone)
    farbe = ("strand_koralle", "strand_tuerkis", "strand_gelb")[n - 1]
    counter(H, zone, x + 3.5, yd + .9, 0, 0, 2.2, .7, 1.06, farbe + "_brett", "holz_leim")
    b.rbox((x + 3.0, yd + 1.05, 1.24), (.44, .04, .28), "flug_dunkel", .01)
    H.ding("bar_chair_round_01", x + 3.5, yd + 1.9, 0, 190)
    egate(H, 10 + n, x, ye, 0, 2, zone)
    for e in (-1, 1):
        b.rbox((x + e * 1.95, ye, .55), (1.9, .04, 1.1), "glas_halle", .01)
        b.rbox((x + e * 1.95, ye, 1.12), (1.9, .06, .04), "messing_matt", .01)
        H.wand(x + e * 1.0, ye - .04, 0, x + e * 2.9, ye + .04, 1.12)
        b.rbox((x + e * 2.9, (ye + D) / 2, .55), (.04, D - ye, 1.1), "glas_halle", .01)
        b.rbox((x + e * 2.9, (ye + D) / 2, 1.12), (.06, D - ye, .04), "messing_matt", .01)
        H.wand(x + e * 2.9 - .04, ye, 0, x + e * 2.9 + .04, D, 1.12)
    px, py = x - 2.4, yd + .6
    b.rbox((px, py, 1.15), (1.36, .14, 1.0), "holz_leim", .02)
    for e in (-.55, .55):
        b.rbox((px + e, py, .35), (.08, .10, .70), "holz_leim", .01)
    H.schirm(f"gate_{n}", px, py - .085, 1.17, 1.2, .72, 0, 0, False)
    b.tube([(px, py, 1.6), (px, py, 2.1)], .05, "messing_matt", 12)
    b.revolve([(.0005, -.07), (.60, -.07), (.64, -.04), (.64, .04), (.60, .07), (.0005, .07)], farbe, 48, "y", (px, py, 2.65))
    for sd in (0, math.pi):
        text(b, str(n), "BebasNeue", .82, "schild_weiss" if n < 3 else "strand_tief", at(px, py, 2.36, sd) @ at(0, -.073, 0), .008)
    H.wand(px - .68, py - .1, 0, px + .68, py + .1, 1.7)
    H.extra.setdefault("gates", {})[str(n)] = [x, ye, 0]


def ausgabe(H):
    s = H.z("schilder")
    carousel(H, 0, 29.0, 24.6, 9.0, 1.6)
    for r0, r1, m in ((2.75, 3.10, "tz_koralle"), (3.35, 3.60, "tz_gelb"), (3.85, 4.20, "tz_tuerkis")):
        band_rund(H.z("einlagen"), 29.0, 24.6, 9.0, r0, r1, m)
    strandinsel(H, 18.6, 21.2)
    sign(s, 29.0, 19.2, 4.05, 0, [("icon", "koffer"), ("text", "Gepäckausgabe  Baggage claim", "schild_gelb")], hang=2.6)
    sign(s, 17.0, 13.16, 3.36, math.pi, [("text", "Ausgang  Exit", "schild_gelb"), ("icon", "pfeil")], h=.42, double=False)
    welle(H, 17.4, 33.7, 14.10, .17, 3.78, 91, 1, (25.0, 2.3, .85), "wandbild", True)
    welle(H, 19.0, 41.7, 13.10, .17, 3.78, 92, 1, (31.0, 2.2, .9))
    for i in range(6):
        H.viel("wagen", cart, at(41.2, 23.0 + i * .30, 0, math.pi))
    H.wand(40.9, 22.5, 0, 41.5, 25.1, 1.0)
    bank(H, 15.0, 27.4, -HALF)
    bank(H, 15.0, 30.6, -HALF)
    bank(H, 40.8, 30.0, HALF)
    counter(H, "kleinteile", 38.6, 15.2, 0, math.pi, 3.2, .75, 1.05, "strand_gelb_brett", "strand_terrazzo_tisch")
    H.ding("classic_laptop", 38.2, 15.2, 1.075, 0)
    H.ding("bar_chair_round_01", 38.6, 14.2, 0, 10)
    k = H.z("kleinteile")
    k.rbox((38.6, 13.17, 2.75), (4.2, .10, .62), "strand_tief", .03)
    text(k, "Gepäckservice", "BebasNeue", .36, "schild_gelb", at(38.6, 13.23, 2.62, math.pi), .006)
    for x, y, a, m, f in ((14.9, 33.1, "zwergpalme", .9, "strand_koralle"), (41.0, 33.0, "dattelpalme", .45, "strand_gelb"), (20.4, 13.9, "farn_a", 1.0, "strand_tuerkis"), (34.6, 13.9, "zwergpalme", .7, "strand_koralle"), (29.0, 33.1, "agave_bunt", .9, "strand_orange"), (41.0, 18.2, "faecherpalme_b", .42, "strand_tuerkis")):
        kuebel(H, x, y, a, m, .42, .55, f)
    for i in range(3):                                                   # Bretter auf dem Sperrgepäcktisch
        brett_an(H, i, at(34.4 + i * .8, 33.62, .05, math.pi + .05 * i, -.09))
    k.rbox((35.3, 33.5, .04), (3.0, .5, .08), "holz_leim", .012)
    H.wand(34.0, 33.3, 0, 36.6, 33.8, 2)
    A.werbetraeger(H, 2, 20.0, 31.4, 0, HALF)
    A.werbetraeger(H, 3, 38.4, 27.4, 0, HALF)
    bin3(H.z("muell"), 18.6, 33.3, 0, 0)
    H.wand(18.0, 33.1, 0, 19.2, 33.6, 1)


def leuchten(H):
    for x in MITTEN:
        for y in (6.6, 18.0, 29.4):
            if x == 0 and y in (18.0,) or (x == 0 and y < 10):
                continue
            leuchte(H, x + (2.2 if x == 0 else 0), y, 5.3 if y < 10 else 5.0)
        for y in (-4.6, 39.2):
            leuchte(H, x, y, 5.6, .9, 9.0)
    for x in (-24.0, 24.0):
        leuchte(H, x, 10.6, 5.2, .9, 9.0)


def schmuck(H):
    """Drachen und Bretter unter der Decke, Bilder und Bretter an sonst kahlen Wänden."""
    for i, (x, y) in enumerate(((-37.5, 4.6), (-34.6, 7.4), (-26.2, 3.8), (-22.0, 6.2), (-13.6, 5.4), (-10.6, 8.6), (10.4, 3.4), (14.6, 9.6), (22.8, 3.2), (26.6, 5.0), (35.2, 3.6), (38.0, 7.4),
                                (-14.4, 21.0), (-10.0, 23.2), (-26.0, 24.2), (-22.6, 29.6), (-37.0, 20.4), (-9.6, 30.2), (3.0, 29.6), (20.0, 27.0), (24.0, 21.2), (34.4, 19.0), (37.6, 25.0), (26.4, 30.4))):
        drachen_an(H, i, x, y, 5.35 + .55 * ((i * 7) % 5) / 4, .7 * math.sin(i * 2.4) + (math.pi if i % 2 else 0), .25 + .1 * (i % 3))
    # Weiße Wandstücke neben den Durchgängen
    for a, c, seed in ((-19.4, -14.1, 11), (-9.9, -6.1, 13), (14.1, 15.2, 14), (18.8, 19.0, 12)):
        welle(H, a, c, 12.9, .17, 3.78, seed)
    welle(H, 13.15, 16.85, 6.10, .17, 3.78, 41, 1, None, "wandbild", True, ["strand_wein", "strand_koralle", "strand_orange", "strand_gelb", "strand_creme"])
    welle(H, 13.15, 16.85, 13.90, .17, 3.78, 42, -1, None, "wandbild", True, ["strand_wein", "strand_koralle", "strand_orange", "strand_gelb", "strand_creme"])
    # Wand hinter den Bartischen: gerahmte Bilder und Bretter
    for i, y in enumerate((15.2, 17.4, 19.6, 21.6)):
        if i % 2:
            brett_an(H, i, at(-32.36, y, .30, HALF, .0))
        else:
            H.schirm(f"plakat_{19 + i // 2}", -32.42, y, 1.95, 1.25, 1.75, HALF, 0)
    for i, y in enumerate((8.4, 11.2)):                                  # Stirnwand am Check-in
        H.schirm(f"plakat_{21 + i}", -41.80, y, 2.35, 1.7, 2.3, HALF, 0)
    for i, x in enumerate((-40.4, -38.0, -35.6)):                        # Toilettenwand zur Ruhezone
        H.schirm(f"plakat_{23 + i}", x, 24.44, 1.80, 1.35, 1.8, math.pi, 0)
    for i in range(5):                                                   # über dem Regal im Andenkenladen
        brett_an(H, i, at(13.80, 24.6 + i * 1.75, 2.72, -HALF) @ at(0, 0, 0, 0, 0, HALF) @ at(0, 0, -1.05))
    for i, x in enumerate((30.2, 32.2)):
        H.schirm(f"plakat_{26 + i}", x, 33.84, 1.65, 1.2, 1.7, 0, 0)
    for i, y in enumerate((17.6, 24.0)):
        H.schirm(f"plakat_{28 + i}", 14.14, y + 1.2, 1.95, 1.25, 1.75, HALF, 0)
    for a, c, seed in ((14.1, 22.2, 95), (25.8, 41.9, 96)):              # Außenwand der Gepäckhalle
        welle(H, a, c, D + .13, .05, 2.60, seed, 1, (36.0, 1.6, .6) if seed == 96 else None, "vorfeldseite_bild")
    H.z("paneele").rbox((29.0, D - .16, 3.32), (10.4, .05, .98), "strand_creme", .02)  # Tafel hinter dem Willkommensgruß
    # Terrasse vor dem Haus zum Vorfeld
    for x, m, k in ((-35.6, "koralle", "tuerkis"), (9.8, "gelb", "koralle"), (36.4, "tuerkis", "gelb")):
        H.viel("sonnenschirm_" + m, lambda m=m: sonnenschirm("strand_stoff_" + m), at(x, D + 4.4, 0, .2))
        H.z("bar").revolve([(.30, 0), (.30, .06), (.05, .10)], "strand_weiss", 24, "z", (x, D + 4.4, 0))
        H.wand(x - .2, D + 4.2, 0, x + .2, D + 4.6, 2)
        for e in (-1, 1):
            H.viel("liegestuhl_" + k, lambda k=k: liegestuhl("strand_stoff_" + k), at(x + e * .95, D + 4.6, 0, -e * .15))
            H.wand(x + e * .95 - .3, D + 4.1, 0, x + e * .95 + .3, D + 5.1, .6)


def veranda(H):
    """Liegen, Bänke und Töpfe unter dem Vordach auf beiden Seiten."""
    for x in (-34.0, -18.0, -6.0, 12.0, 31.0, 38.0):
        bank(H, x, D + 1.0, 0)
    for x, a, m, f in ((-39.8, "zwergpalme", .9, "strand_koralle"), (-29.2, "agave_blau", .9, "strand_gelb"), (6.0, "faecherpalme_a", .5, "strand_tuerkis"), (17.6, "agave_bunt", .9, "strand_koralle"), (34.6, "zwergpalme", .9, "strand_orange")):
        kuebel(H, x, D + 1.0, a, m, .46, .6, f)
    for x, a, m, f in ((-28.6, "zwergpalme", .9, "strand_tuerkis"), (-19.4, "agave_bunt", .9, "strand_koralle"), (-4.6, "faecherpalme_a", .55, "strand_koralle"), (4.6, "faecherpalme_a", .55, "strand_koralle"), (19.4, "agave_blau", .9, "strand_gelb"), (28.6, "zwergpalme", .9, "strand_tuerkis")):
        kuebel(H, x, -1.6, a, m, .46, .6, f)
    for x in (-14.0, -9.8, 9.8, 14.0):
        bank(H, x, -1.2, math.pi)
    beet(H, -41.2, -2.7, -31.0, -1.75, [("agave_blau", .55), ("agave_bunt", .5), ("strandhafer_a", .8), ("zwergpalme", .45)], 8, .35)
    beet(H, 31.0, -2.7, 41.2, -1.75, [("agave_blau", .55), ("agave_bunt", .5), ("strandhafer_b", .8), ("zwergpalme", .45)], 9, .35)


def main(out):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    H = Bau("terminal_strand")
    dach(H)
    boden(H)
    huelle(H)
    raeume(H)
    leuchten(H)
    veranda(H)
    schmuck(H)
    for zone in ("wc_halle", "wc_luft"):
        if zone in H.fest:
            H.fest[zone].mats = ["strand_fliesen" if m == "fliesen_fassade" else m for m in H.fest[zone].mats]
    P = H.B
    for n, m in (("koffer_blau", suitcase(mat="koffer_blau")), ("koffer_rot", suitcase(.42, .25, .58, "koffer_rot")), ("koffer_silber", suitcase(.50, .30, .74, "flug_metall")), ("koffer_gelb", suitcase(.40, .24, .55, "koffer_gelb")), ("tasche", duffel()), ("tasche_blau", duffel("stoff_blau")),
                 ("stufe", F.step_mesh()), ("platte", F.plate()), ("wagen", cart()), ("wanne", F.tray()), ("dose", F.can("dose_rot"))):
        P.put("vorlage_" + n, m, at(0, 0, -50), local=True)
    H.fertig(out, "terminal_strand")


if __name__ == "__main__":
    main(sys.argv[1])
