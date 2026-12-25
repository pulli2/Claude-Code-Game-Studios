"""Vier Passagierflugzeuge, eigene Entwürfe: Langstrecke (vierstrahlig), Mittelstrecke, Regionalflugzeug, Neunsitzer.

Aufruf: python flugzeuge.py <zielordner> [name ...]  ->  flug_<name>.glb, flugteile.glb und flugzeuge.json
Koordinaten: x rechts, y nach vorn, z nach oben; Ursprung am Boden unter dem Schwerpunkt. Station s = Abstand von der
Nasenspitze nach hinten. Rumpfhaut: (s, v) mit v = Winkel von oben mal Rumpfradius, rechts positiv.
"""
import json
import math
import os
import sys

import bpy
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from flugkern import *  # noqa: E402,F403
import flugkabine as fk  # noqa: E402

HALF = math.pi / 2


class Rumpf:
    """Rumpfform aus vier Kurven über s: Oberkante, Unterkante, halbe Breite, Mittellinie (Höhen relativ zur Rumpfachse)."""

    def __init__(self, L, R, zc, sc, top, bot, wid, mid):
        self.L, self.R, self.zc, self.sc = L, R, zc, sc
        w = lambda pts: [math.sqrt(p[0]) for p in pts]
        self.top, self.bot, self.wid, self.mid = (pchip(w(c), [p[1] for p in c]) for c in (top, bot, wid, mid))

    def S(self, s, v):
        s, v = np.broadcast_arrays(np.asarray(s, float), np.asarray(v, float))
        t = np.sqrt(np.clip(s, 0, self.L))
        a = v / self.R
        c, m = np.cos(a), self.mid(t)
        z = np.where(c > 0, m + (self.top(t) - m) * c, m + (m - self.bot(t)) * c)
        return np.stack([self.wid(t) * np.sin(a), self.sc - s, self.zc + z], -1)

    def v_at(self, s, z):
        """v der rechten Seite in der Höhe z (relativ zur Rumpfachse)."""
        t = math.sqrt(s)
        m = float(self.mid(t))
        k = (z - m) / ((float(self.top(t)) - m) if z > m else (m - float(self.bot(t))))
        return math.acos(max(-1, min(1, k))) * self.R

    def s_at(self, deg, z):
        """Station, an der die Haut unter dem Winkel deg die Höhe z erreicht (nur Bug)."""
        lo, hi = 0.0, self.L * .4
        c = math.cos(math.radians(deg))
        for _ in range(50):
            q = (lo + hi) / 2
            m = float(self.mid(math.sqrt(q)))
            if m + (float(self.top(math.sqrt(q))) - m) * c < z:
                lo = q
            else:
                hi = q
        return lo

    def stations(self, step):
        """Dichte Stationen am runden Bug, gleichmäßige am Rumpf."""
        a = [self.L * .1 * (i / 26) ** 2 for i in range(27)]
        a[0] = .0004
        n = round(self.L * .9 / step)
        return np.array(a + [self.L * .1 + self.L * .9 * (i + 1) / n for i in range(n)])


def side_loop(r, s0, s1, z0, z1, rad, sgn):
    """Abgerundetes Rechteck auf der Rumpfseite zwischen Stationen und Höhen."""
    sm = (s0 + s1) / 2
    a, b = r.v_at(sm, z1), r.v_at(sm, z0)
    l = dense(rrect(s0, a, s1, b, rad), .14)
    return l if sgn > 0 else [(p[0], -p[1]) for p in l]


def mirror(l):
    return [(p[0], -p[1]) for p in l]


# ---- Tragflächen -------------------------------------------------------------------------------------------------
def foil(x, up, t, camber=.018):
    y = 5 * t * (.2969 * math.sqrt(x) - .1260 * x - .3516 * x * x + .2843 * x ** 3 - .1036 * x ** 4)
    c = camber / .16 * (.8 * x - x * x) if x < .4 else camber / .36 * (.2 + .8 * x - x * x)
    return c + (y if up else -y)


class Flaeche:
    """Tragfläche aus Stationen (x, s_Vorderkante, z, Tiefe, Dicke, Neigungswinkel, Schränkung)."""

    def __init__(self, sc, sts, camber=.018, side=1):
        self.sc, self.camber, self.side = sc, camber, side
        a = np.array(sts, float)
        d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(a[:, [0, 2]], axis=0), axis=1))])
        self.h, self.a = d / d[-1], a
        self.span = d[-1]

    def st(self, h):
        return np.array([np.interp(h, self.h, self.a[:, i]) for i in range(7)])

    def at_x(self, x):
        return float(np.interp(x, self.a[:, 0], self.h))

    def p(self, h, x, up, off=0.0):
        """Punkt der Oberfläche: Spannweitenanteil h, Tiefenanteil x."""
        q = self.st(h)
        y = foil(x, up, q[4], self.camber) * q[3] + (off if up else -off)
        tw = math.radians(q[6])
        s = (x - .25) * q[3]
        s, y = s * math.cos(tw) + y * math.sin(tw), y * math.cos(tw) - s * math.sin(tw)
        ph = math.radians(q[5])
        X = q[0] - y * math.sin(ph)
        return np.array([X * self.side, self.sc - (q[1] + .25 * q[3] + s), q[2] + y * math.cos(ph)])

    def spans(self, h0, h1, step=.7):
        k = max(1, math.ceil((h1 - h0) * self.span / step))
        hs = set(np.linspace(h0, h1, k + 1).tolist()) | {float(h) for h in self.h if h0 + 1e-6 < h < h1 - 1e-6}
        return sorted(hs)

    def main(self, b, h0, h1, cut=1.0, mat="flug_fluegel", nose="flug_metall", cut_lo=None, n=18, cap=(True, True), le=.055):
        """Hauptkörper zwischen zwei Spannweiten; ab cut fehlt das Profil für eine Klappe."""
        cl = cut_lo or cut
        xs = lambda c: [c * ((1 - math.cos(math.pi * i / n)) / 2) for i in range(n + 1)]
        per = [(x, True) for x in reversed(xs(cut))] + [(x, False) for x in xs(cl)[1:]]
        hs = self.spans(h0, h1)
        P = np.array([[self.p(h, x, u) for h in hs] for x, u in per])
        m = [nose if max(per[i][0], per[i + 1][0]) < le * 1.6 else mat for i in range(len(per) - 1)]
        mid = P[n]
        b.grid(P, m, flip=self._flip(P))
        if cut < 1:
            b.grid(np.array([P[-1], P[0]]), "flug_spalt", flip=self._flip(P))
        for j, c in ((0, cap[0]), (-1, cap[1])):
            if c:
                b.flat(list(P[:, j]), mat, n=(P[n, j] - P[n, -1 - j if j else -1]) if len(hs) > 1 else None)

    def _flip(self, P):
        t = Netz().grid(P, "x")
        N = np.concatenate(t.N).reshape(P.shape)
        i = P.shape[0] // 4                                            # Oberseite
        q = P.shape[0] - 1 - i
        return bool(((P[i, 0] - P[q, 0]) * N[i, 0]).sum() < 0)

    def flap(self, h0, h1, cut, mat="flug_fluegel", gap=.012, trim=.012, n=9, grow_=1.0):
        """Klappe hinter cut. Liefert (Netz, Lagematrix): x-Achse des Gelenks nach außen."""
        d = trim / self.span
        hs = self.spans(h0 + d, h1 - d)
        rows = []
        for h in hs:
            c = self.st(h)[3]
            g = gap / c
            xs = [cut + g + (1 - cut - g) * (i / n) ** 1.0 for i in range(n + 1)]
            u, l = self.p(h, xs[0], True), self.p(h, xs[0], False)
            m, r = (u + l) / 2, (u - l) / 2
            fwd = np.array([0, 1.0, 0]) * np.linalg.norm(r) * .75
            nose = [m + r * math.cos(math.pi * i / 6) + fwd * math.sin(math.pi * i / 6) - np.array([0, np.linalg.norm(r) * .75, 0]) for i in range(7)]
            up = [self.p(h, x, True) - np.array([0, 0, 0]) for x in xs]
            lo = [self.p(h, x, False) for x in xs]
            rows.append(list(reversed(up[1:])) + nose + lo[1:])
        P = np.array(rows).transpose(1, 0, 2)
        b = Netz()
        b.grid(P, mat, flip=self._flip(P))
        for j in (0, -1):
            b.flat(list(P[:, j]), mat, n=P[n, j] - P[n, -1 - j if j else -1])
        i = n + 2
        a, e = P[i + 1, 0], P[i + 1, -1]
        x = (e - a) * (1 if self.side > 0 else -1)                      # x-Achse zeigt immer nach rechts
        o = a if self.side > 0 else e
        up = self.p(h0, .5, True) - self.p(h0, .5, False)
        return b, frame(o, x, up)


# ---- Triebwerke ----------------------------------------------------------------------------------------------------
def blades(n, r0, r1, c0, c1, b0, b1, thick=.02, bow=.0, sweep=.0, mat="schaufel", m=7, k=6, tip=None):
    """Schaufelkranz um die y-Achse. b0/b1: Anstellung gegen die Drehebene (Grad) an Nabe und Spitze."""
    b = Netz()
    one = Netz()
    for sg in (-1, 1):
        P = []
        for i in range(m + 1):
            t = i / m
            r, c, a = r0 + (r1 - r0) * t, c0 + (c1 - c0) * t, math.radians(b0 + (b1 - b0) * t ** .8)
            if tip:
                c *= tip(t)
            row = []
            for j in range(k + 1):
                u = j / k - .5
                e = 4 * (.25 - u * u)
                w = c * .06 * e + sg * thick * c * math.sqrt(max(0, e)) * .5
                ax = c * u * math.sin(a) + w * math.cos(a) + sweep * t * t
                tg = c * u * math.cos(a) - w * math.sin(a) + bow * math.sin(math.pi * t)
                row.append((r * math.cos(tg / r), -ax, r * math.sin(tg / r)))
            P.append(row)
        q = Netz().grid(np.array(P), mat)
        N = np.concatenate(q.N)
        a = math.radians(b0)
        want = np.array([0, -math.cos(a), -math.sin(a)]) * sg
        one.grid(np.array(P), mat, flip=bool((N[len(N) // 2] * want).sum() < 0))
    for i in range(n):
        b.add(one, at(ry=TAU * i / n))
    return b


def nacelle(R, paint, core=True):
    """Gondel eines Mantelstromtriebwerks; Ursprung Lippenmitte, y nach vorn. Liefert (fest, drehend)."""
    y = lambda q: [None if p is None else (p[0] * R, -p[1] * R) for p in reversed(q)]   # von hinten nach vorn: rechts vom Weg ist außen
    b = Netz()
    b.revolve(y([(.815, .16), (.80, .09), (.805, .035), (.825, .006), (.85, -.012), (.875, -.008), (.90, .02), (.925, .07), (.945, .14)]), "flug_chrom", 72)
    b.revolve(y([(.945, .14), (.972, .32), (.992, .60), (1.0, .95), (1.0, 1.35)]), paint, 72)
    b.revolve(y([(1.0, 1.36), (.985, 1.75), (.945, 2.15), (.885, 2.52), (.83, 2.76)]), paint, 72)
    b.revolve(y([(1.0, 1.35), (.985, 1.352), (.985, 1.358), (1.0, 1.36)]), "flug_spalt", 72)
    b.revolve(y([(.83, 2.76), (.815, 2.76), None, (.815, 2.76), (.845, 2.4), (.86, 1.9), (.86, 1.25)]), "flug_metall", 72)
    b.revolve(y([(.86, .80), (.852, .62), (.835, .38), (.815, .16)]), "flug_akustik", 72)
    b.revolve(y([(.86, 1.25), (.86, .80)]), "flug_spalt", 72)
    # Leitschaufeln und Kern
    b.add(blades(44, .42 * R, .86 * R, .20 * R, .20 * R, 78, 84, .05, mat="flug_metall", m=2, k=3), at(0, -1.15 * R, 0))
    b.revolve(y([(.42, .86), (.43, 1.2), (.52, 1.7), (.56, 2.2), (.53, 2.7), (.44, 3.15), (.375, 3.36)]), "flug_metall", 56)
    b.revolve(y([(.375, 3.36), (.36, 3.36), None, (.36, 3.36), (.36, 2.9)]), "flug_heiss", 56)
    b.revolve(y([(.36, 2.9), (.22, 2.95), None, (.24, 2.95), (.25, 3.15), (.21, 3.5), (.12, 3.82), (.0005, 3.98)]), "flug_heiss", 40)
    for sg in (-1, 1):                                                  # Hebenasen der Verkleidung
        T = at(0, 0, 0, 0, 0, sg * .95)
        q = Netz()
        P = [[(e * .004 * R, -(.42 + .62 * t) * R, (.985 + .13 * math.sin(math.pi * min(1, t * 1.15)) ** 1.0 * (.4 + .6 * t)) * R) for t in np.linspace(0, .87, 9)] for e in (-1, 1)]
        Q = [[(e * .004 * R, -(.42 + .62 * t) * R, .95 * R) for t in np.linspace(0, .87, 9)] for e in (-1, 1)]
        q.grid(np.array([Q[0], P[0]]), "flug_grau", flip=False)
        q.grid(np.array([P[0], P[1]]), "flug_grau")
        q.grid(np.array([P[1], Q[1]]), "flug_grau")
        b.add(q, T)
    f = Netz()
    f.add(blades(24, .27 * R, .848 * R, .26 * R, .40 * R, 62, 27, .035, bow=.05 * R, mat="schaufel", m=9, k=7), at(0, -.72 * R, 0))
    f.revolve(y([(.0005, .20), (.045, .235), (.10, .31), (.17, .42), (.235, .54), (.27, .64), (.28, .86)]), "flug_dunkel", 40)
    f.revolve(y([(.28, .86), (.42, .86)]), "flug_dunkel", 40)
    pr = pchip([.0, .045, .10, .17, .235, .27], [.20, .235, .31, .42, .54, .64])
    P = []                                                               # weiße Spirale, damit man die Drehung sieht
    for t in np.linspace(0, 1, 40):
        r, a = .03 + .205 * t, 1.5 * TAU * t
        w = .008 + .014 * math.sin(math.pi * t)
        P.append([((r + e * w) * math.cos(a) * R, -(float(pr(r + e * w)) - .004) * R, (r + e * w) * math.sin(a) * R) for e in (-1, 0, 1)])
    P = np.array(P)
    t = Netz().grid(P, "flug_weiss")
    f.grid(P, "flug_weiss", flip=bool(np.concatenate(t.N)[60][1] < 0))
    return b, f


def pylon(F, x, hs, y_front, y_back, z_low, w, mat, side):
    """Triebwerksträger: linsenförmige Schnitte von der Gondel bis in den Flügel."""
    b = Netz()
    n = 14
    rows = []
    for i in range(7):
        t = i / 6
        z = z_low + (F(0, x)[2] + .06 - z_low) * t
        yf, yb = y_front[0] + (y_front[1] - y_front[0]) * t ** 1.3, y_back[0] + (y_back[1] - y_back[0]) * t
        ring = []
        for k in range(2 * n):
            u = (1 - math.cos(math.pi * (k % n) / n)) / 2
            u = u if k < n else 1 - u
            e = (4 * u * (1 - u)) ** .5
            ring.append((x * side + (1 if k < n else -1) * w / 2 * e, yf + (yb - yf) * u, z))
        rows.append(ring)
    b.loft(rows, mat, False, False)
    return b


def propeller(R, n=6, hub=.17, mat="flug_dunkel", spin="flug_navy"):
    f = Netz()
    f.add(blades(n, hub * .9, R, .20, .16, 66, 24, .055, sweep=R * .05, mat=mat, m=26, k=8, tip=lambda t: (.55 + 1.05 * math.sin(math.pi * min(1, .22 + .60 * t))) * (1 if t < .93 else math.sqrt(max(.02, 1 - ((t - .93) / .075) ** 2)))))
    f.revolve([(hub * 1.08, -.16), (hub * 1.05, .0), (hub * .93, .18), (hub * .68, .40), (hub * .35, .56), (.0005, .62)], spin, 40)
    f.revolve([(.01, -.17), (hub * 1.08, -.16)], "flug_spalt", 40)
    return f


# ---- Fahrwerk ------------------------------------------------------------------------------------------------------
def wheel(r, w, bolts=10):
    """Rad um die x-Achse."""
    b = Netz()
    h = w / 2
    prof = [(r * .56, -h * .78), (r * .70, -h * .97), (r * .84, -h), (r * .94, -h * .88), (r * .985, -h * .68), (r * 1.0, -h * .52)]
    for g in (-.36, 0.0, .36):                                          # Rillen
        prof += [None, (r * 1.0, h * (g - .05)), (r * .972, h * (g - .04)), (r * .972, h * (g + .04)), (r * 1.0, h * (g + .05)), None] if g > -.4 else []
    b.revolve(prof[:6] + [(r, h * -.41), None], "reifen", 48, "x")
    for g in (-.36, 0.0, .36):
        b.revolve([(r, h * (g - .05)), None, (r, h * (g - .05)), (r * .97, h * (g - .04)), (r * .97, h * (g + .04)), (r, h * (g + .05))], "reifen", 48, "x")
    for a, c in ((-.31, -.05), (.05, .31)):
        b.revolve([(r, h * a), (r, h * c)], "reifen", 48, "x")
    b.revolve([(r, h * .41), (r * 1.0, h * .52), (r * .985, h * .68), (r * .94, h * .88), (r * .84, h), (r * .70, h * .97), (r * .56, h * .78)], "reifen", 48, "x")
    for sg in (-1, 1):
        p = [(r * .56, h * .78), (r * .575, h * .86), (r * .54, h * .88), None, (r * .54, h * .88), (r * .50, h * .62), (r * .40, h * .50), (r * .27, h * .55), None, (r * .27, h * .55), (r * .25, h * .80), (r * .18, h * .92), (r * .001, h * .93)]
        q = Netz().revolve(p, "felge", 40, "x")
        b.add(q, np.diag([sg, 1, 1, 1.0]))
        for i in range(bolts):
            a = TAU * i / bolts
            b.revolve([(r * .035, sg * h * .50), (r * .035, sg * h * .62), None, (r * .035, sg * h * .62), (.0005, sg * h * .63)], "hydraulik", 8, "x", (0, r * .36 * math.cos(a), r * .36 * math.sin(a)))
            c = a + math.pi / bolts
            b.revolve([(r * .055, sg * h * .56), (.0005, sg * h * .561)], "flug_spalt", 10, "x", (0, r * .46 * math.cos(c), r * .46 * math.sin(c)))
    return b


def gear(x, y, zt, r, w, cols, rows, tilt=(0, 0), k=1.0, scissor=1, brace=None, lamps=False, gap=None):
    """Fahrwerksbein: Drehpunkt (x, y, zt), Räder rows x cols. Liefert (Bein, [(Rad, Mitte)])."""
    b = Netz()
    d = gap or w * 1.75
    ax = [(-(cols - 1) / 2 + i) * d for i in range(cols)]
    foot = np.array([x + tilt[0], y + tilt[1], r])
    top = np.array([x, y, zt])
    u = foot - top
    P = lambda t: top + u * t
    b.tube([P(-.04), P(.08), P(.56)], .115 * k, "fahrwerk", 20)
    b.tube([P(.555), P(.60)], .135 * k, "fahrwerk", 20)
    b.tube([P(.60), P(.96)], .078 * k, "hydraulik", 20)
    b.tube([P(.90), P(1.0)], .12 * k, "fahrwerk", 16)
    b.tube([P(0) - np.array([.28 * k, 0, 0]), P(0) + np.array([.28 * k, 0, 0])], .09 * k, "fahrwerk", 14)
    sg = 1 if scissor > 0 else -1                                       # Federbeinschere
    knee = P(.75) + np.array([0, sg * .42 * k, 0])
    for a in (P(.58) + np.array([0, sg * .10 * k, 0]), P(.93) + np.array([0, sg * .10 * k, 0])):
        for e in (-1, 1):
            b.tube([a + np.array([e * .07 * k, 0, 0]), knee + np.array([e * .02 * k, 0, 0])], .022 * k, "fahrwerk", 8)
    b.tube([knee - np.array([.05 * k, 0, 0]), knee + np.array([.05 * k, 0, 0])], .03 * k, "hydraulik", 10)
    if brace is not None:                                               # Seitenstrebe
        e = np.asarray(brace, float)
        b.tube([P(.42), (P(.42) + e) / 2 + np.array([0, 0, .03]), e], .05 * k, "fahrwerk", 12)
        b.tube([P(.25) + np.array([0, .1 * k, 0]), (P(.42) + e) / 2 + np.array([0, .05 * k, 0])], .028 * k, "hydraulik", 10)
    for e, c in ((-1, "schlauch"), (1, "schlauch")):                    # Hydraulikleitungen
        b.tube([P(.05) + np.array([e * .10 * k, -.09 * k, 0]), P(.5) + np.array([e * .11 * k, -.10 * k, 0]), P(.72) + np.array([e * .16 * k, -.16 * k, 0]), P(.95) + np.array([e * .10 * k, -.10 * k, 0])], .011 * k, c, 7)
    if lamps:
        for e in (-1, 1):
            o = P(.40) + np.array([e * .17 * k, .10 * k, 0])
            b.revolve([(.0005, -.05), (.07, -.035), (.085, .03), None, (.085, .03), (.078, .03)], "flug_grau", 20, "y", o)
            b.revolve([(.078, .028), (.0005, .034)], "lampe_klar", 20, "y", o)
        b.tube([P(.40) + np.array([-.2 * k, .05 * k, 0]), P(.40) + np.array([.2 * k, .05 * k, 0])], .02 * k, "fahrwerk", 8)
    wheels = []
    rowy = [(-(rows - 1) / 2 + i) * r * 2.18 for i in range(rows)]
    if rows > 1:
        b.tube([foot + np.array([0, rowy[0] - r * .1, 0]), foot + np.array([0, rowy[-1] + r * .1, 0])], .10 * k, "fahrwerk", 16)
    for ry in rowy:
        c = foot + np.array([0, ry, 0])
        b.tube([c + np.array([ax[0] - w * .5, 0, 0]), c + np.array([ax[-1] + w * .5, 0, 0])], .055 * k, "hydraulik", 14)
        for a in ax:
            for e in (-1, 1):
                if cols > 1 and (e * a < 0):                             # Bremspaket innen
                    b.revolve([(r * .24, a + e * w * .42), (r * .43, a + e * w * .42), None, (r * .43, a + e * w * .42), (r * .43, a + e * w * .60), None, (r * .43, a + e * w * .60), (r * .1, a + e * w * .62)] if e > 0 else
                              [(r * .1, a + e * w * .62), (r * .43, a + e * w * .60), None, (r * .43, a + e * w * .60), (r * .43, a + e * w * .42), None, (r * .43, a + e * w * .42), (r * .24, a + e * w * .42)], "flug_spalt", 28, "x", (c[0], c[1], c[2]))
            wheels.append(tuple(c + np.array([a, 0, 0])))
    return b, wheels


# ---- Anbauteile ------------------------------------------------------------------------------------------------------
def fin_antenna(h=.30, c=.32, mat="flug_grau"):
    """Klingenantenne, Fuß bei z = 0."""
    rows = []
    for t in np.linspace(0, 1, 5):
        l, o = c * (1 - .5 * t), -.18 * t * c * 2
        rows.append([((1 if k < 6 else -1) * .018 * (1 - .4 * t) * math.sin(math.pi * u), l / 2 - l * u + o, h * t) for k in range(12) for u in [((k % 6) + .0) / 6 if k < 6 else 1 - (k % 6) / 6]])
    return Netz().loft(rows, mat, False, True)


def pitot(l=.34):
    b = Netz()
    b.tube([(0, 0, 0), (.11, 0, 0)], .022, "flug_grau", 10)
    b.tube([(.11, -.05, 0), (.11, l * .6, 0), (.11, l, 0)], [.018, .016, .009], "flug_metall", 10)
    return b


def on_skin(r, s, v, flip=False):
    """Lage auf der Rumpfhaut: z zeigt nach außen, y nach vorn."""
    P, N = surface(r.S, np.array([s]), np.array([v]))
    n = N[0]
    f = np.array([0, 1.0, 0]) - n * n[1]
    f /= np.linalg.norm(f)
    T = np.eye(4)
    T[:3, 0], T[:3, 1], T[:3, 2], T[:3, 3] = np.cross(f, n), f, n, P[0]
    return T


def star(r0, r1, n=16, a0=0.0):
    """Strahlenkranz als Emblem: Liste von Umrissen."""
    out = [[(r0 * math.cos(TAU * i / 40), r0 * math.sin(TAU * i / 40)) for i in range(40)]]
    for i in range(n):
        a = a0 + TAU * i / n
        l = r1 if i % 2 == 0 else r1 * .80
        w = TAU / n * .27
        out.append([(r0 * 1.16 * math.cos(a - w), r0 * 1.16 * math.sin(a - w)), (l * math.cos(a), l * math.sin(a)), (r0 * 1.16 * math.cos(a + w), r0 * 1.16 * math.sin(a + w))])
    return out


def fuselage(B, A, r, C):
    """Rumpf mit Fenstern, Türen, Lackierung und Kabinenschale. A: Angaben des Flugzeugs, C: Lackfarben."""
    R, L = r.R, r.L
    vmax = math.pi * R
    us, vs = r.stations(A.get("step", .5)), np.linspace(-vmax, vmax, A.get("seg", 88) + 1)
    holes, regions, frames = [], [], []
    # Lack: Bauch, Heckschwung mit Zierstreifen
    be = math.radians(C.get("bauch_winkel", 118)) * R
    if C.get("bauch"):
        for sg in (1, -1):
            a = [(s, sg * (be + (vmax - be) * max(0, 1 - s / (R * 1.6)) ** 2)) for s in np.linspace(.01, L, 60)]
            regions.append(([a + [(L + 1, sg * (vmax + 1)), (.0, sg * (vmax + 1))]], C["bauch"]))
    for s_top, s_bot, bend, m in C["schwung"]:
        q = []
        for a in np.linspace(-math.pi, math.pi, 73):
            t = abs(a) / math.pi
            q.append((s_top + (s_bot - s_top) * (t ** bend), a * R * 1.0001 * (1.01 if abs(a) > 3.1 else 1)))
        regions.append(([q + [(L + 1, vmax * 1.01), (L + 1, -vmax * 1.01)]], m))
    for k in C.get("linien", []):                                        # durchgehende Streifen: (z0, z1, s0, s1, Material)
        for sg in (1, -1):
            up = [(s, sg * r.v_at(s, k[1])) for s in np.linspace(k[2], k[3], 80)]
            lo = [(s, sg * r.v_at(s, k[0])) for s in np.linspace(k[3], k[2], 80)]
            regions.append(([up + lo], k[4]))
    # Cockpitfenster
    panes = [rounded(p, .05) for p in A["scheiben"]]
    panes += [mirror(p) for p in panes]
    panes = [dense(p, .10) for p in panes]
    if C.get("maske"):
        m = rounded([(p[0], p[1]) for p in A["maske"]], .16)
        regions.append(([dense(m + [(q[0], -q[1]) for q in reversed(m)], .2)], C["maske"]))
    for p in panes:
        regions.append(([grow(p, .028)], "flug_metall" if not C.get("maske") else "flug_spalt"))
        holes.append(p)
    # Kabinenfenster
    w, hh, zf = A["fenster"]
    fl = A["boden"]
    wins = []
    for sg in (1, -1):
        for s in A["fenster_s"]:
            if any(d["seite"] == sg and d["s0"] - .30 < s < d["s1"] + .30 for d in A["tueren"]):
                continue
            wins.append((s, sg, side_loop(r, s - w / 2, s + w / 2, fl + zf - hh / 2, fl + zf + hh / 2, min(w, hh) * .42, sg)))
    for s, sg, l in wins:
        regions.append(([grow(l, .014)], "flug_rahmen"))
        holes.append(l)
    # Türen und Frachtklappen
    for d in A["tueren"]:
        d["loop"] = side_loop(r, d["s0"], d["s1"], fl + d.get("z0", 0), fl + d["h"], d.get("r", .16), d["seite"])
        regions.append(([grow(d["loop"], .05), grow(d["loop"], .012)], C.get("tuerrand", "flug_navy")))
        holes.append(d["loop"])
    for s0, s1, z0, z1, sg in A.get("klappen", []):
        l = side_loop(r, s0, s1, z0, z1, .08, sg)
        regions.append(([l, grow(l, -.012)], "flug_spalt"))
    for l in A.get("bauchloch", []):
        holes.append(dense(l, .2))
    b = Netz()
    # `skin` zerlegt den Rumpf in Abschnitte, damit die Zerlegung schnell bleibt
    b.skin(r.S, us, vs, C["grund"], holes, regions)
    P, N = surface(r.S, np.full(len(vs), us[0]), vs)
    b.flat([tuple(p) for p in P[:-1]], C["grund"], n=(0, 1, 0))
    P, _ = surface(r.S, np.full(len(vs), us[-1] - .002), vs)
    b.flat([tuple(p) for p in P[:-1]], "flug_spalt", n=(0, -1, 0))
    # Beschriftung
    for t in C["schrift"]:
        for sg in (1, -1):
            ls, wd = glyphs(t["txt"], t["font"], t["h"], t.get("sp", 0))
            s0 = t["s"] if sg < 0 else t["s"] + wd
            v0 = r.v_at(t["s"] + wd / 2, t["z"])
            q = [[((s0 + p[0]) if sg < 0 else (s0 - p[0]), (-v0 + p[1]) if sg < 0 else (v0 - p[1])) for p in l] for l in ls]
            q = [dense(grow(l, t["fett"]) if t.get("fett") else l, .10) for l in q]
            a = np.concatenate([np.asarray(l) for l in q])
            b.skin(r.S, np.linspace(a[:, 0].min() - .01, a[:, 0].max() + .01, max(3, int(wd / .2))), np.linspace(a[:, 1].min() - .01, a[:, 1].max() + .01, 13), t["mat"], outline=q, offset=.012, near=.01, wind=True)
    B.put("rumpf", b)
    # Scheiben
    g = Netz()
    for s, sg, l in wins:
        g.skin(r.S, [min(p[0] for p in l), max(p[0] for p in l)], sorted([min(p[1] for p in l), max(p[1] for p in l)]), "glas_kabine", outline=[l], offset=-.014, near=0)
        g.rim(r.S, l, 0, -.03, "flug_metall")
    B.put("scheiben_kabine", g)
    g = Netz()
    for p in panes:
        a = np.asarray(p)
        g.skin(r.S, np.linspace(a[:, 0].min() - .01, a[:, 0].max() + .01, 8), np.linspace(a[:, 1].min() - .01, a[:, 1].max() + .01, 8), "glas_cockpit", outline=[p], offset=-.012)
        g.rim(r.S, p, 0, -.035, "flug_spalt")
    B.put("scheiben_cockpit", g)
    return wins, panes


def door(B, r, d, i, C, regions):
    """Türblatt: Außenhaut im Lack des Rumpfs, Innenverkleidung mit Griff, kleines Fenster. Eigenes bewegliches Teil."""
    b = Netz()
    l = grow(d["loop"], -.008)
    a = np.asarray(l)
    s0, s1, v0, v1 = a[:, 0].min(), a[:, 0].max(), a[:, 1].min(), a[:, 1].max()
    us, vs = np.linspace(s0, s1, 6), np.linspace(v0, v1, 14)
    th = d.get("dicke", .13)
    sm, sg = (s0 + s1) / 2, d["seite"]
    win = [] if d.get("art") == "treppe" else [dense(rrect(sm - .075, 0, sm + .075, .21, .07), .1)]
    vt = v0 if sg > 0 else v1                                           # Oberkante
    win = [[(p[0], vt + sg * (.36 + p[1])) for p in w] for w in win]
    b.skin(r.S, us, vs, C["grund"], outline=[l], holes=win, regions=regions, near=.01)
    b.skin(r.S, us, vs, "kabine_wand", outline=[l], holes=win, offset=-th, flip=False, near=.01)
    b.K[-1][:] = b.mat("kabine_wand")
    b.N[-1] *= -1
    b.F[-1] = b.F[-1][:, ::-1]
    b.rim(r.S, l, 0, -th, "flug_metall", out=True)
    for w in win:
        b.rim(r.S, w, 0, -th, "kabine_wand")
        b.skin(r.S, [w[0][0] - .5, w[0][0] + .5], [w[0][1] - .5, w[0][1] + .5], "glas_kabine", outline=[w], offset=-.03, near=0)
    # Griffmulde außen, Hebel innen
    vm = v0 + (v1 - v0) * (.52 if sg > 0 else .48)
    T = on_skin(r, s1 - .20, vm)
    b.add(Netz().rbox((0, 0, .002), (.075, .20, .012), "flug_spalt", .01).rbox((0, 0, .012), (.022, .17, .012), "flug_metall", .005), T)
    stairs = d.get("art") == "treppe"
    if not stairs:
        b.add(Netz().rbox((0, 0, -th - .035), (.05, .44, .035), "flug_grau", .015).rbox((0, .16, -th - .06), (.07, .07, .05), "kabine_rot", .02), T)
    T = on_skin(r, sm, v0 + (v1 - v0) * (.80 if sg > 0 else .20))
    if not stairs:
        b.add(Netz().rbox((0, 0, -th - .09), (.42, (s1 - s0) * .78, .18), "kabine_wand", .05, 3), T)      # Rutschenkasten
    if stairs:                                                          # klappt um die Unterkante nach außen, Stufen innen
        P = r.S(np.array([sm]), np.array([v0 if sg < 0 else v1]))[0]
        w = math.radians(abs(d["grad"]))
        L = float(np.linalg.norm(r.S(np.array([sm]), np.array([v1 if sg < 0 else v0]))[0] - P))
        t = Netz()                                                      # erst in offener Lage bauen: x nach außen, z oben
        fall = w - HALF
        n = d.get("stufen", 6)
        off = d.get("abstand", .17)
        q = lambda k, h: (math.cos(fall) * L * k + math.sin(fall) * h, 0, -math.sin(fall) * L * k + math.cos(fall) * h)
        wd = (s1 - s0) * .82
        for k in range(n):
            c = q((k + .55) / n, off)
            t.rbox(c, (L / n * .92, wd, .028), "flug_metall", .006)
            t.rbox((c[0], 0, c[2] + .016), (L / n * .70, wd * .9, .006), "flug_dunkel", .002, 1)
            t.rbox((c[0] + L / n * .44, 0, c[2] + .017), (.02, wd * .96, .006), "lack_gelb", .002, 1)
        for e in (-1, 1):
            a, c = q(.02, off - .02), q(.98, off - .02)
            t.tube([(a[0], e * wd / 2, a[2]), (c[0], e * wd / 2, c[2])], .022, "flug_metall", 10)
        T = np.eye(4)                                                   # zurück in die geschlossene Lage
        cs, sn = math.cos(w), math.sin(w)
        T[:3, :3] = np.array([[cs, 0, sn], [0, 1, 0], [-sn, 0, cs]])
        M = np.diag([-1.0 if sg > 0 else 1.0, 1, 1, 1])
        O = np.diag([-1.0, -1, 1, 1])                                   # offene Lage zeigt links nach -x
        b.add(t, at(*P) @ M @ T @ O)
        d["rampe"] = [round(v, 3) for v in (L, fall, off, wd)]
        B.put(f"tuer_{i}", b, at(*P))
        return
    B.put(f"tuer_{i}", b)


def main(out, names):
    import flugtypen as ft
    bpy.ops.wm.read_factory_settings(use_empty=True)
    path = os.path.join(out, "flugzeuge.json")
    data = json.load(open(path)) if os.path.exists(path) else {}
    for n in names or list(ft.TYPEN):
        B, d = ft.TYPEN[n]()
        ob = B.root.children_recursive
        print(n, sum(len(o.data.polygons) for o in ob if o.data), "Dreiecke", len(ob), "Teile")
        data[n] = d
        export([B.root], os.path.join(out, f"flug_{n}.glb"))
    P = Baum("teile")
    for n, b in fk.teile().items():
        P.put(n, b)
    export([P.root], os.path.join(out, "flugteile.glb"))
    json.dump(data, open(path, "w"), ensure_ascii=False, separators=(",", ":"))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2:])
