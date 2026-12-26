"""Unterkunft, Stabsgebäude und Kantine: verputzte Zweckbauten mit echten Räumen, Fluren und Treppen.
Front bei y = 0, Haus nach +y, Mitte x = 0. Einrichtung steht in info['dinge'] und wird in Godot aufgestellt:
[Modell, x, y, z, Drehung in Grad]. Aufruf: python3 haeuser.py <ziel> unterkunft|stab|kantine"""
from bau_kit import *

D = .30      # Außenwand
DECKE = .28  # Geschossdecke
EG = .45     # Fußboden EG über Gelände


def decke(k, x0, y0, x1, y1, z, loecher, oben, unten, dick=DECKE):
    X = sorted({x0, x1, *[v for l in loecher for v in (l[0], l[2])]})
    Y = sorted({y0, y1, *[v for l in loecher for v in (l[1], l[3])]})
    for a, b in zip(X, X[1:]):
        for c, d in zip(Y, Y[1:]):
            if any(l[0] < (a + b) / 2 < l[2] and l[1] < (c + d) / 2 < l[3] for l in loecher):
                continue
            k.flaeche([(a, c, z), (b, c, z), (b, d, z), (a, d, z)], oben)
            if unten:
                k.flaeche([(a, d, z - dick), (b, d, z - dick), (b, c, z - dick), (a, c, z - dick)], unten)
    for l in loecher:
        for p, q in (((l[0], l[1]), (l[0], l[3])), ((l[0], l[3]), (l[2], l[3])), ((l[2], l[3]), (l[2], l[1])), ((l[2], l[1]), (l[0], l[1]))):
            k.flaeche([(*p, z - dick), (*q, z - dick), (*q, z), (*p, z)][::-1], 'b_decke')


class Haus:
    def __init__(s, name, L, T, n, G, putz, h=3.15, flach=False, raeume=None):
        s.k = Bau(name)
        s.k.trennen = True
        s.name, s.L, s.T, s.n, s.G, s.putz, s.h, s.flach = name, L, T, n, G, putz, h, flach
        s.w = L / n                      # Achsmaß eines Raums
        s.fl = (T / 2 - 1.0, T / 2 + 1.0)  # Flur
        s.dinge, s.licht = [], []
        s.k.oelsockel = [(s.z(g), s.z(g) + 1.45) for g in range(G)]
        s.k.gruppe('haus')

    def x(s, i):
        return -s.L / 2 + i * s.w

    def z(s, g):
        return EG + g * (s.h + DECKE)

    def huelle(s, eingang=(), hinten=(), treppe=None, fb=1.35, bh=.92, sh=2.38, tief=.14):
        """Außenwände. eingang/hinten: Raumnummern mit Tür statt Fenstern im EG. treppe: Raumnummer vorn mit Treppenhaus."""
        k, L, T = s.k, s.L, s.T
        z1 = s.z(s.G - 1) + s.h + (.75 if s.flach else .10)
        s.z1 = z1
        # Sockel
        for a, b in (((-L / 2, 0), (L / 2, 0)), ((L / 2, 0), (L / 2, T)), ((L / 2, T), (-L / 2, T)), ((-L / 2, T), (-L / 2, 0))):
            la = (Vector(b) - Vector(a)).length
            o = []
            if a[1] == b[1]:
                for i in (eingang if a[1] == 0 else hinten):
                    c = (i + .5) * s.w if a[1] == 0 else L - (i + .5) * s.w
                    o.append((c - 1.0, c + 1.0, EG - .001, EG + .0))
            m = Matrix(((b[0] - a[0], 0, 0, a[0]), (0, 1, 0, a[1]), (0, 0, 1, 0), (0, 0, 0, 1)))
            k.wand((a[0] + (b[1] - a[1]) / la * .03, a[1] - (b[0] - a[0]) / la * .03), (b[0] + (b[1] - a[1]) / la * .03, b[1] - (b[0] - a[0]) / la * .03), -.4, EG - .06, .05, (), 'b_putz_sockel', 'b_putz_sockel')
        for vorn in (True, False):
            o, fen, tue = [], [], []
            for g in range(s.G):
                for i in range(s.n):
                    c = (i + .5) * s.w
                    if not vorn:
                        c = L - c
                    zz = s.z(g)
                    if g == 0 and i in (eingang if vorn else hinten):
                        o.append((c - 1.0, c + 1.0, zz, zz + 2.6)); tue.append(o[-1]); continue
                    if vorn and i == treppe:
                        if g == 0:
                            o.append((c - .7, c + .7, zz + 2.2, zz + s.h + DECKE + 1.9)); fen.append((o[-1], 2, None))
                        continue
                    for d in (-s.w * .24, s.w * .24):
                        q = (c + d - fb / 2, c + d + fb / 2, zz + bh, zz + sh)
                        o.append(q)
                        fen.append((q, 2, g * 31 + i * 7 + int(d > 0)))
            a, b = ((-L / 2, 0), (L / 2, 0)) if vorn else ((L / 2, T), (-L / 2, T))
            m = k.wand(a, b, EG - .06, z1, D, o, s.putz, 'b_wand')
            for q, t, art in fen:
                vh = None
                if art is not None:
                    r = (art * 7919) % 10
                    vh = [(q[0] - .1, q[0] + .32), (q[1] - .32, q[1] + .1)] if r < 5 else ([(q[0] - .1, q[0] + .75)] if r < 7 else None)
                k.fenster(m, *q, tief, 'b_stahl_weiss', t, True, vh)
                if art is not None: # Heizkörper unter dem Fenster
                    k.box(q[0] + .1, D + .05, q[2] - .72, q[1] - .1, D + .13, q[2] - .14, 'b_stahl_weiss', .012, m=m)
                    for j in range(11):
                        x = q[0] + .15 + j * (q[1] - q[0] - .3) / 10
                        k.box(x - .02, D + .125, q[2] - .70, x + .02, D + .145, q[2] - .16, 'b_stahl_weiss', .006, m=m, klein=True)
            for q in tue:
                c = (q[0] + q[1]) / 2
                k.box(c - .03, .10, q[2], c + .03, .22, q[3], 'b_stahl_dunkel', .005, m=m)
                k.tuer(m, q[0], c, q[2], q[2] + 2.15, .12, 'b_stahl_gruen', 72); k.tuer(m, c, q[1], q[2], q[2] + 2.15, .12, 'b_stahl_gruen', 0)
                k.fenster(m, q[0], q[1], q[2] + 2.17, q[3], .12, 'b_stahl_dunkel', 2, False)
            if vorn:
                s.mv = m
        for r in (True, False):
            a, b = ((L / 2, 0), (L / 2, T)) if r else ((-L / 2, T), (-L / 2, 0))
            o = [(T / 2 - .6, T / 2 + .6, s.z(g) + .9, s.z(g) + 2.4) for g in range(s.G)]
            m = k.wand(a, b, EG - .06, z1, D, o, s.putz, 'b_wand')
            for q in o:
                k.fenster(m, *q, tief, 'b_stahl_weiss', 2)
            k.box(T * .22, -.05, 2.1, T * .22 + .5, 0, 2.7, 'b_stahl', .01, m=m); k.rohr([m @ V(T * .22 + .25, -.03, 2.7), m @ V(T * .22 + .25, -.03, z1 - .2)], .018, 'b_stahl', n=8, rund=0)
        # Gesims- und Geschossband
        for g in range(1, s.G):
            for p in ((-L / 2 - .025, -.025, L / 2 + .025, 0), (-L / 2 - .025, T, L / 2 + .025, T + .025), (-L / 2 - .025, 0, -L / 2, T), (L / 2, 0, L / 2 + .025, T)):
                k.box(p[0], p[1], s.z(g) - .32, p[2], p[3], s.z(g) - .10, 'b_putz_sockel', .006)
        for i in range(0, s.n + 1, max(1, s.n // 3)):
            xx = min(max(s.x(i), -L / 2 + .25), L / 2 - .25)
            k.fallrohr(xx, 0, z1 - (.35 if s.flach else .02), (0, -1)); k.fallrohr(xx, T, z1 - (.35 if s.flach else .02), (0, 1))

    def innen(s, vorn, hinten, treppe=None, aussparung=None):
        """vorn/hinten: Trennwände als Liste der Raumgrenzen (0..n), Türen zum Flur in der Mitte jedes Raums. None: offen zum Flur."""
        k, L, T = s.k, s.L, s.T
        x0, x1, y0, y1 = -L / 2 + D, L / 2 - D, D, T - D
        for g in range(s.G):
            z = s.z(g)
            zo = z + s.h
            l = []
            if treppe is not None and g > 0:
                l = [(s.x(treppe) + .30, 1.2, s.x(treppe) + .30 + 2.5, 1.2 + 5.05 - .35)]
            decke(k, x0, y0, x1, y1, z, l, 'b_linol' if g or s.name != 'kantine' else 'b_fliesen', None)
            lo = [(s.x(treppe) + .30, 1.2, s.x(treppe) + .30 + 2.5, 1.2 + 5.05 - .35)] if treppe is not None and g < s.G - 1 else []
            # Decke von unten
            X = [x0, x1] if not lo else [x0, lo[0][0], lo[0][2], x1]
            Y = [y0, y1] if not lo else [y0, lo[0][1], lo[0][3], y1]
            for a, b in zip(X, X[1:]):
                for c, d in zip(Y, Y[1:]):
                    if not (lo and a == lo[0][0] and c == lo[0][1]):
                        k.flaeche([(a, d, zo), (b, d, zo), (b, c, zo), (a, c, zo)], 'b_decke')
            for liste, yf, ya, vz in ((vorn[g], s.fl[0], D, 1), (hinten[g], s.fl[1], T - D, -1)):
                if liste is None:
                    continue
                o = []
                for a, b in zip(liste, liste[1:]):
                    c = (s.x(a) + s.x(b)) / 2 if b - a < 3 else s.x(a) + s.w * .5
                    if (treppe in range(a, b) and vz == 1) or (a, b, vz) in (aussparung or ()):
                        o.append((s.x(a) + .25 - x0 if a else .25, s.x(b) - .12 - x0 if b < s.n else x1 - x0 - .2, z, z + 2.7))
                    else:
                        o.append((c - .5 - x0, c + .5 - x0, z, z + 2.12))
                m = k.innenwand((x0, yf), (x1, yf), z, zo, o, .14, 'b_wand' if vz == 1 else 'b_wand', None)
                for q in o:
                    if q[3] - q[2] < 2.2:
                        k.tuer(m, *q, .02, 'b_tuerblatt', 78 if (int(q[0] * 10) + g) % 3 else 12, glas=False)
                for i in liste[1:-1]:
                    k.innenwand((s.x(i), ya), (s.x(i), yf), z, zo, (), .12)
            # Ölsockel im Flur und Leuchten
            for i in range(s.n):
                xm = s.x(i) + s.w / 2
                s.leuchte(xm, T / 2, zo)
                if vorn[g] is not None:
                    s.leuchte(xm, (D + s.fl[0]) / 2, zo); s.leuchte(xm, (T - D + s.fl[1]) / 2, zo)
        if treppe is not None:
            xt = s.x(treppe) + .30
            for g in range(s.G - 1):
                z, zz = s.z(g), s.z(g + 1)
                zm = (z + zz) / 2
                n = 10
                # Zwei Läufe mit Zwischenpodest an der Fassade
                k.treppe(xt + 1.30, 1.2 + 5.05 - .35, z, zm, 1.20, .28, -1)
                k.box(xt, 1.2 - .75, zm - .16, xt + 2.5, 1.2 + 5.05 - .35 - n * .28, zm, 'b_beton_glatt', .008)
                k.treppe(xt, 1.2 + 5.05 - .35 - n * .28, zm, zz, 1.20, .28, 1)

    def leuchte(s, x, y, z):
        s.k.box(x - .62, y - .08, z - .085, x + .62, y + .08, z, 'b_stahl_weiss', .01, klein=True)
        s.k.box(x - .58, y - .06, z - .10, x + .58, y + .06, z - .08, 'innenlicht', .008, klein=True)
        s.licht.append([round(x, 2), round(y, 2), round(z - .25, 2)])

    def satteldach(s, ueber=.55, neig=30, gauben=0):
        k, L, T = s.k, s.L, s.T
        z0 = s.z1
        f = math.tan(math.radians(neig))
        zf = z0 + T / 2 * f
        zd = lambda y: zf - abs(y - T / 2) * f
        xa, xe = -L / 2 - .4, L / 2 + .4
        for vz in (-1, 1):
            ye = T / 2 + vz * (T / 2 + ueber)
            P = lambda x, y, d: (x, y, zd(y) + d)
            q = [P(xa, ye, .16), P(xe, ye, .16), P(xe, T / 2, .16), P(xa, T / 2, .16)]
            k.flaeche(q if vz < 0 else q[::-1], 'b_ziegeldach')
            q = [P(xa, ye, .03), P(xe, ye, .03), P(xe, T / 2, .03), P(xa, T / 2, .03)]
            k.flaeche(q[::-1] if vz < 0 else q, 'b_holz')
            k.box(xa, ye - .02, zd(ye) - .12, xe, ye + .02, zd(ye) + .17, 'b_stahl_weiss', .006)
            k.rinne((xa, ye + vz * .09, zd(ye) + .06), (xe, ye + vz * .09, zd(ye) + .06), .075)
            for x in (xa, xe):
                k.huelle([(x + a, y, zd(y) + c) for a in (-.02, .02) for y in (ye, T / 2) for c in (-.12, .19)], 'b_stahl_weiss', .005)
            n = int((xe - xa) / .9)
            for i in range(n + 1): # Sparrenköpfe
                x = xa + .1 + i * (xe - xa - .2) / n
                y0, y1 = sorted((ye - vz * .04, ye - vz * (ueber + .02)))
                k.huelle([(x + a, y, zd(y) + c) for a in (-.045, .045) for y in (y0, y1) for c in (-.13, .03)], 'b_holz', .004, klein=True)
        n = int((xe - xa) / .36)
        for i in range(n): # Firstziegel
            x = xa + i * (xe - xa) / n
            k.dreh_([(.13, 0), (.115, .40)], 'b_ziegeldach', n=12, m=at(x, T / 2, zf + .10) @ rot(0, 90, 0), klein=True)
        for x, d in ((-L / 2, 0), (-L / 2 + D, 1), (L / 2, 1), (L / 2 - D, 0)): # Giebel
            q = [(x, T, z0), (x, 0, z0), (x, T / 2, zf)]
            bm = bmesh.new()
            bm.faces.new([bm.verts.new(p) for p in (q if d == 0 else q[::-1])])
            k.add(bm, s.putz, glatt=False)
        for x, r in ((-L / 2, 90), (L / 2, -90)):
            m = at(x, T / 2, z0 + 1.5) @ rot(0, 0, -r)
            k.box(-.45, -.04, -.45, .45, .02, .45, 'b_stahl_weiss', .01, m=m)
            for i in range(8):
                k.box(-.40, -.012, -.008, .40, .05, .008, 'b_stahl_weiss', .002, m=m @ at(0, -.06, -.36 + i * .10) @ rot(35, 0, 0), klein=True)
        for x in (-L * .3, L * .12):  # Schornsteine
            y = T / 2 + 1.1
            k.box(x - .4, y - .3, zd(y) - .3, x + .4, y + .3, zf + 1.1, 'b_ziegelwand', .01)
            k.box(x - .47, y - .37, zf + 1.1, x + .47, y + .37, zf + 1.2, 'b_beton_glatt', .015)
            for d in (-.18, .18):
                k.dreh_([(.10, 0), (.09, .3), (.075, .3), (.07, 0)], 'b_ziegeldach', n=16, m=at(x + d, y, zf + 1.2), zu=False)
        for i in range(4):
            x = -L / 2 + (i + .5) * L / 4
            y = T / 2 - 2.4
            k.dreh_([(.055, -.1), (.055, .45), (.085, .46), (.085, .52), (0, .56)], 'b_stahl', n=14, m=at(x, y, zd(y) + .1), zu=False)

    def flachdach(s):
        k, L, T = s.k, s.L, s.T
        z = s.z1 - .45
        k.flaeche([(-L / 2 + D, D, z), (L / 2 - D, D, z), (L / 2 - D, T - D, z), (-L / 2 + D, T - D, z)], 'b_bitumen')
        for p in ((-L / 2 - .06, -.06, L / 2 + .06, D + .04), (-L / 2 - .06, T - D - .04, L / 2 + .06, T + .06), (-L / 2 - .06, D, -L / 2 + D + .04, T - D), (L / 2 - D - .04, D, L / 2 + .06, T - D)):
            k.box(p[0], p[1], s.z1 - .01, p[2], p[3], s.z1 + .05, 'b_stahl', .008)
        for x, y, a, b, h in ((-6, T * .6, 2.2, 1.4, 1.3), (5, T * .35, 1.6, 1.1, 1.1), (11, T * .65, 1.2, 1.2, .9)): # Lüftung auf Schwellen
            for d in (-a / 2 + .2, a / 2 - .2):
                k.box(x + d - .08, y - b / 2 - .15, z, x + d + .08, y + b / 2 + .15, z + .14, 'b_beton_glatt', .01)
            k.box(x - a / 2, y - b / 2, z + .14, x + a / 2, y + b / 2, z + .14 + h, 'b_stahl', .015)
            k.gitter(-a / 2 + .12, -.38, a / 2 - .12, .38, 0, 'b_stahl', .07, .03) if False else None
            for i in range(7):
                k.box(x - a / 2 + .1, y - b / 2 - .02, z + .3 + i * h * .1, x + a / 2 - .1, y - b / 2 + .01, z + .3 + i * h * .1 + .05, 'b_stahl_dunkel', .004, klein=True)
            k.dreh_([(.36, 0), (.36, .10), (.33, .10), (.33, .02), (0, .02)], 'b_stahl_dunkel', n=28, m=at(x, y, z + .14 + h), zu=False)
        k.rohr([(-6, T * .6 - .7, z + .8), (-6, 2.5, z + .8), (-6, 2.5, z - .1)], .16, 'b_stahl', n=14, rund=5)

    def eingangsstufen(s, i, vorn=True, dach=True, breit=2.8):
        k = s.k
        xm = s.x(i) + s.w / 2
        y, r = (0, -1) if vorn else (s.T, 1)
        n = 3
        for j in range(n):
            a, b = sorted((y, y + r * (1.5 + (n - 1 - j) * .32)))
            k.box(xm - breit / 2 - (n - 1 - j) * .0, a, -.2 if j == 0 else j * EG / n - .01, xm + breit / 2, b, (j + 1) * EG / n, 'b_beton_glatt', .012)
        k.box(xm - .7, min(y + r * .3, y + r * 1.1), EG, xm + .7, max(y + r * .3, y + r * 1.1), EG + .012, 'b_gummi', .003)
        for sx in (-1, 1):
            x = xm + sx * (breit / 2 - .08)
            k.rohr([(x, y + r * .15, EG + .95), (x, y + r * 1.35, EG + .95), (x, y + r * 2.2, .95), (x, y + r * 2.2, .0)], .021, 'b_stahl_dunkel', n=10, rund=3)
            for yy in (.15, 1.35):
                k.rohr([(x, y + r * yy, EG), (x, y + r * yy, EG + .95)], .018, 'b_stahl_dunkel', n=8, rund=0)
        if dach:
            z = EG + 2.95
            k.box(xm - breit / 2 - .3, min(y, y + r * 1.9), z, xm + breit / 2 + .3, max(y, y + r * 1.9), z + .16, 'b_beton_glatt', .012)
            k.box(xm - breit / 2 - .34, min(y, y + r * 1.94), z + .13, xm + breit / 2 + .34, max(y, y + r * 1.94), z + .19, 'b_stahl', .006)
            for sx in (-1, 1):
                k.rohr([(xm + sx * (breit / 2 + .05), y + r * 1.65, 0), (xm + sx * (breit / 2 + .05), y + r * 1.65, z)], .05, 'b_stahl_dunkel', n=14, rund=0)
            k.box(xm - .3, y + r * .9 - .08, z - .06, xm + .3, y + r * .9 + .08, z + .01, 'innenlicht', .008, klein=True)

    def moebel(s, n, x, y, z, w=0):
        s.dinge.append([n, round(x, 3), round(y, 3), round(z, 3), w])

    def ende(s):
        s.k.info.update(dinge=s.dinge, licht=s.licht, kiste=[-s.L / 2, 0, 0, s.L / 2, s.T, s.z1])
        return s.k


def unterkunft():
    s = Haus('unterkunft', 46, 13, 8, 2, 'b_putz')
    s.huelle(eingang=(3,), hinten=(3,), treppe=2)
    alle = list(range(9))
    v0 = [0, 1, 2, 3, 4, 5, 6, 7, 8]
    s.innen([v0, v0], [v0, alle], treppe=2, aussparung=((3, 4, 1), (3, 4, -1)))
    s.satteldach()
    s.eingangsstufen(3); s.eingangsstufen(3, False)
    r = s.k.rng
    for g in range(2):
        z = s.z(g)
        for i in range(8):
            for vz in (1, -1):
                if (i == 2 and vz == 1) or (i == 3 and g == 0):
                    continue
                xa, xb = s.x(i) + .10, s.x(i + 1) - .10
                xa += .22 if i == 0 else 0
                xb -= .22 if i == 7 else 0
                yw, yf = (D, s.fl[0]) if vz == 1 else (s.T - D, s.fl[1])
                if i == 7 and vz == -1: # Waschraum
                    for j in range(4):
                        s.moebel('waschbecken', xb - .02, yw - vz * -.9 - vz * 0 + vz * (.3 + j * .85) - vz * .9, z, -90)
                    s.moebel('bank', (xa + xb) / 2 - 1.2, (yw + yf) / 2, z, 90)
                    continue
                for x, w in ((xa + .52, 0), (xb - .52, 0)): # zwei Etagenbetten, vier Spinde, Tisch
                    s.moebel('bett', x, yw + vz * 1.55, z, 0 if vz == 1 else 180)
                for x, w in ((xa + .30, 90), (xb - .30, -90)):
                    for j in range(2):
                        s.moebel('spind', x, yf - vz * (.50 + j * .82 + (.55 if False else 0)), z, w)
                s.moebel('tisch', (xa + xb) / 2, yw + vz * 1.25, z, 90)
                s.moebel('hocker', (xa + xb) / 2 + r.uniform(-.2, .2), yw + vz * 2.35, z, r.uniform(0, 360))
                s.moebel('hocker', (xa + xb) / 2 + .75, yw + vz * (1.1 + r.uniform(-.2, .4)), z, r.uniform(0, 360))
                if r.random() < .7:
                    s.moebel('rucksack', (xa if r.random() < .5 else xb - .6) + .3, yw + vz * 2.95, z, r.uniform(0, 360))
                if r.random() < .6:
                    s.moebel('stiefel', xa + .55 + r.uniform(-.1, .1), yw + vz * 2.75, z, r.uniform(-20, 20))
        s.moebel('tafel', s.x(5), s.fl[1] - .08, z + 1.5, 0); s.moebel('loescher', s.x(3) + .4, s.fl[1] - .10, z + .9, 0)
        s.moebel('bank', s.x(6), s.fl[0] + .35, z, 0)
    s.k.schrift("UNTERKUNFT  B 2", at(s.x(3) + s.w / 2, -1.945, EG + 3.05) @ rot(90, 0, 0), .16, 'b_stahl_weiss')
    return s.ende()


def stab():
    s = Haus('stab', 40, 14, 8, 2, 'b_putz_oliv', h=3.3, flach=True)
    s.huelle(eingang=(4,), hinten=(1,), treppe=5, fb=1.7, bh=.88, sh=2.5)
    s.innen([[0, 2, 4, 5, 6, 8], [0, 1, 2, 5, 6, 8]], [[0, 1, 2, 4, 6, 7, 8], [0, 3, 4, 5, 6, 8]], treppe=5, aussparung=((4, 5, 1), (0, 1, -9)))
    s.flachdach()
    s.eingangsstufen(4, breit=4.2); s.eingangsstufen(1, False)
    r = s.k.rng
    k = s.k
    buero = lambda x, y, z, w: (s.moebel('schreibtisch', x, y, z, w), s.moebel('buerostuhl', x - .75 * math.sin(math.radians(w)), y + .75 * math.cos(math.radians(w)), z, w + r.uniform(-30, 30)))
    for g in range(2):
        z = s.z(g)
        for i in range(8):
            xm = s.x(i) + s.w / 2
            if not (g == 0 and i in (4, 5)) and i != 5:
                buero(xm - .4, 2.0, z, 0)
                s.moebel('aktenschrank', s.x(i) + .55, s.fl[0] - .32, z, 180)
            if not (g == 0 and i == 1) and not (g == 1 and i < 3):
                buero(xm + .3, s.T - 2.0, z, 180)
                s.moebel('aktenschrank', s.x(i + 1) - .6, s.fl[1] + .32, z, 0)
        s.moebel('tafel', s.x(3), s.fl[1] - .08, z + 1.5, 0); s.moebel('loescher', s.x(6) + .4, s.fl[1] - .10, z + .9, 0); s.moebel('bank', s.x(7), s.fl[1] - .35, z, 180)
    # Lagezimmer oben: Kartentisch, Karte
    z = s.z(1)
    s.moebel('kartentisch', s.x(1) + 1.6, s.T - 3.0, z, 0)
    for i in range(6):
        s.moebel('hocker', s.x(1) - .2 + (i % 3) * 1.6, s.T - 3.0 + (1.25 if i < 3 else -1.25), z, 0)
    s.moebel('lagekarte', s.x(1) + 1.6, s.T - D - .02, z + 1.55, 180) if False else s.moebel('lagekarte', s.x(3) - .08, s.T - 3.4, z + 1.55, 90)
    # Antennen und Schriftzug
    zz = s.z1
    for x, h in ((-14, 5.5), (-12.6, 4.2), (14, 6.5)):
        k.rohr([(x, 5, zz - .45), (x, 5, zz + h)], .03, 'b_stahl', n=10, rund=0)
        for i in range(5):
            k.rohr([(x - .5 + i * .05, 5, zz + h - .25 - i * .35), (x + .5 - i * .05, 5, zz + h - .25 - i * .35)], .008, 'b_blank', n=6, rund=0)
    k.dreh_([(.02, 0), (.45, .10), (.80, .30), (.82, .30), (.46, .08), (0, -.03)], 'b_stahl_weiss', n=36, m=at(8, 6, zz + .9) @ rot(55, 0, 20), zu=False)
    k.rohr([(8, 6, zz - .45), (8, 6, zz + .85)], .05, 'b_stahl', n=12, rund=0)
    k.schrift("STAB", at(s.x(4) + s.w / 2, -1.945, EG + 3.045) @ rot(90, 0, 0), .16, 'b_stahl_weiss')
    k.schrift("STÜTZPUNKT SUNROCK CITY", at(-9, -.012, s.z(1) - .21) @ rot(90, 0, 0), .22, 'b_stahl_weiss')
    return s.ende()


def kantine():
    s = Haus('kantine', 36, 15, 6, 1, 'b_putz', h=3.7)
    s.huelle(eingang=(1, 4), hinten=(5,), fb=2.0, bh=.85, sh=2.7)
    s.innen([None], [[0, 4, 6]], aussparung=((0, 4, -1),))
    s.satteldach(neig=24)
    s.eingangsstufen(1); s.eingangsstufen(4); s.eingangsstufen(5, False)
    r = s.k.rng
    z = s.z(0)
    for i in range(6):
        for j in range(2):
            if (i in (1, 4)) and j == 0:
                continue
            x, y = s.x(i) + s.w / 2, 2.6 + j * 3.4
            s.moebel('kantinentisch', x, y, z, 0)
            for d in (-.85, .85):
                s.moebel('kantinenbank', x, y + d, z, 0)
    for i in range(3):
        s.moebel('ausgabe', s.x(0) + 3.2 + i * 6.0, s.fl[1] + 1.4, z, 0)
    for i in range(4):
        s.moebel('herd', s.x(0) + 2.4 + i * 4.6, s.T - D - .5, z, 180)
    for i in range(3):
        s.moebel('regal', s.x(4) + 1.2 + i * 2.6, s.fl[1] + .45, z, 0)
    s.moebel('tafel', s.x(5) + .5, s.fl[1] - .08, z + 1.6, 0)
    s.k.schrift("KANTINE", at(s.x(1) + s.w / 2, -1.945, EG + 3.045) @ rot(90, 0, 0), .16, 'b_stahl_weiss')
    # Abluft der Küche
    s.k.rohr([(4, s.T, 2.6), (4, s.T + .45, 2.6), (4, s.T + .45, 6.8)], .19, 'b_stahl', n=16, rund=5)
    s.k.dreh_([(.24, 0), (.32, .06), (.10, .24), (0, .26)], 'b_stahl', n=20, m=at(4, s.T + .45, 6.9), zu=False)
    return s.ende()


if __name__ == '__main__':
    n = sys.argv[2]
    ausgeben(globals()[n](), n)
