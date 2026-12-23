"""Plastische Stuckornamente im Jugendstil, als Höhenfeld modelliert (Blender-Python, Einheit Meter).

Ein `Relief` ist ein Höhenfeld über der Wandebene (x entlang der Wand, z hoch, Höhe ragt nach -y). Blätter, Ranken,
Blüten und Bänder werden wie angetragener Stuck übereinandergelegt; `netz` schneidet die Form aus (keine Fläche
außerhalb), dünnt aus und überträgt die Normalen des feinen Modells. Was das ausgedünnte Netz verliert (Finger,
Adern, Kerben), steht in einem gemeinsamen Atlas: RG = Tangentennormale, B = Verschattung der Tiefen, UV-Ebene "UVOrn"
(in Godot UV2). Texel (0,0) ist neutral: Netze ohne diese Ebene dürfen dasselbe Material tragen. Nach dem letzten
Ornament `atlas_speichern(pfad)` aufrufen. Leichte Verzerrung je Seed: nichts ist
spiegelgleich. Der Rand steckt 3 mm in der Wand, damit an rauem Putz keine Fuge entsteht.
Löwe und Frauenkopf: CC0-Scans von Poly Haven (lion_head, marble_bust_01), Ordner in SCANS.
"""
import json
import math
import os

import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

SCANS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "scans")
FUSS = -.003                                                          # so tief steckt der Rand in der Wand
STEIL = 3.2                                                           # Steigung der Flanken


# ---- Werkzeug ---------------------------------------------------------------------------------------------
def kurve(pts, n=48):
    """Catmull-Rom durch die Punkte, gleichmäßig auf n Punkte verteilt."""
    p = np.asarray(pts, float)
    if len(p) < 3:
        p = np.vstack([p[0], p.mean(0), p[-1]])
    q = np.vstack([2 * p[0] - p[1], p, 2 * p[-1] - p[-2]])
    u = np.linspace(0, 1, 14, endpoint=False)[:, None]
    out = [.5 * (2 * b + (c - a) * u + (2 * a - 5 * b + 4 * c - d) * u ** 2 + (3 * b - a - 3 * c + d) * u ** 3)
           for a, b, c, d in zip(q, q[1:], q[2:], q[3:])]
    c = np.vstack(out + [p[-1:]])
    s = np.r_[0, np.cumsum(np.hypot(*np.diff(c, axis=0).T))]
    t = np.linspace(0, s[-1], n)
    return np.c_[np.interp(t, s, c[:, 0]), np.interp(t, s, c[:, 1])]


def volute(x, z, r, a0, dreh, sinn=1, innen=.16, n=40):
    """Spirale, beginnt außen beim Winkel a0 (Grad) und läuft `dreh` Umdrehungen zur Mitte (x, z)."""
    t = np.linspace(0, 1, n)
    a = math.radians(a0) + sinn * math.tau * dreh * t
    q = r * (1 - (1 - innen) * t ** .85)
    return np.c_[x + q * np.cos(a), z + q * np.sin(a)]


def dreh(v, grad):
    a = math.radians(grad)
    return np.array([v[0] * math.cos(a) - v[1] * math.sin(a), v[0] * math.sin(a) + v[1] * math.cos(a)])


def weich(H, s):
    """Gaußfilter, s in Pixeln."""
    if s <= 0:
        return H
    k = max(1, int(3 * s))
    g = np.exp(-.5 * (np.arange(-k, k + 1) / s) ** 2)
    g /= g.sum()
    for ax in (0, 1):
        P = np.pad(H, [(k, k) if a == ax else (0, 0) for a in (0, 1)], mode="edge")
        H = sum(w * (P[i:i + H.shape[0]] if ax == 0 else P[:, i:i + H.shape[1]]) for i, w in enumerate(g))
    return H


def smin(a, b, k=.0025):
    m = np.minimum(a, b)
    return m - k * np.log(np.exp(-(a - m) / k) + np.exp(-(b - m) / k))


class Relief:
    """Höhenfeld im Rechteck x0..x1, z0..z1 mit Rasterweite dx."""

    def __init__(self, x0, z0, x1, z1, dx=.0025, seed=0, hand=.0025):
        self.dx, self.r = dx, np.random.default_rng(seed)
        self.xs, self.zs = np.arange(x0, x1 + dx, dx), np.arange(z0, z1 + dx, dx)
        X, Z = np.meshgrid(self.xs, self.zs)
        self.X, self.Z = X + hand * self.rausch(X, Z, .16), Z + hand * self.rausch(X, Z, .16)
        self.H = np.full(X.shape, -.03)

    def rausch(self, X, Z, l):
        """Weiches Rauschen (etwa -1..1) mit Wellenlänge l: macht aus Konstruktion Handarbeit."""
        out = 0
        for f, a in ((1, .6), (2.1, .3), (4.3, .16)):
            for _ in range(3):
                w, p = self.r.uniform(0, math.tau, 2)
                out = out + a * .6 * np.sin(math.tau * f / l * (X * math.cos(w) + Z * math.sin(w)) + p)
        return out

    def z(self, s=1.0):
        return float(self.r.uniform(-s, s))

    def fenster(self, p, rand):
        i0, i1 = np.searchsorted(self.zs, [p[:, 1].min() - rand, p[:, 1].max() + rand])
        j0, j1 = np.searchsorted(self.xs, [p[:, 0].min() - rand, p[:, 0].max() + rand])
        return slice(i0, i1), slice(j0, j1)

    def lage(self, P, sl):
        """Je Pixel: Lauf t (0..1) auf dem Linienzug P, Abstand mit Vorzeichen (links +)."""
        X, Z = self.X[sl].ravel(), self.Z[sl].ravel()
        a, e = P[:-1], np.diff(P, axis=0)
        ll = np.maximum((e ** 2).sum(1), 1e-12)
        T, S = np.empty(len(X)), np.empty(len(X))
        for k in range(0, len(X), 20000):
            dx, dz = X[k:k + 20000, None] - a[:, 0], Z[k:k + 20000, None] - a[:, 1]
            u = np.clip((dx * e[:, 0] + dz * e[:, 1]) / ll, 0, 1)
            q = (dx - u * e[:, 0]) ** 2 + (dz - u * e[:, 1]) ** 2
            i = q.argmin(1)
            j = np.arange(len(i))
            T[k:k + 20000] = (i + u[j, i]) / len(e)
            S[k:k + 20000] = np.sqrt(q[j, i]) * np.where(e[i, 0] * dz[j, i] - e[i, 1] * dx[j, i] >= 0, 1, -1)
        return T.reshape(self.X[sl].shape), S.reshape(self.X[sl].shape)

    def lege(self, sl, D, top, kerbe=.35, steil=STEIL):
        """Teil auflegen: D = Abstand nach innen vom Umriss, top = Oberfläche. Kerbe ritzt Darunterliegendes am Rand ein."""
        H = self.H[sl]
        grund = np.clip(weich(H, 1.2), 0, np.maximum(top - .006, 0))   # liegt auf dem auf, was schon da ist
        h = smin(D * steil + grund, top)
        if kerbe:
            nah = np.exp(-np.maximum(-D, 0) / .004) * (D < 0) * (H > 0) * (H < np.max(top))
            H = H * (1 - kerbe * nah)
        self.H[sl] = np.maximum(H, h)

    # ---- Grundformen ----
    def strang(self, pts, w, h, lift=0.0, form="rund", kerbe=.35, n=48, schwalbe=0.0):
        """Wulst, Stängel oder Band. w, h, lift: Zahl oder Stützwerte entlang des Laufs. form: rund, band, kehle."""
        P = kurve(pts, n)
        f = lambda v, t: np.interp(t, np.linspace(0, 1, len(v)), v) if np.ndim(v) else v
        sl = self.fenster(P, np.max(w) + .014)
        t, s = self.lage(P, sl)
        W = f(w, t)
        r = np.clip(np.abs(s) / np.maximum(W, 1e-4), 0, 1)
        if form == "rund":
            q = np.sqrt(np.maximum(1 - r ** 2, 0))
        elif form == "kehle":                                         # hohle Mitte, aufgeworfene Ränder
            q = .55 + .45 * r ** 2
        else:                                                         # Band mit zwei Längsfalten
            q = .72 + .28 * np.cos(r * math.pi * 1.9 + .6 * np.sign(s) + 2.0 * np.sin(5 * t))
        D = W - np.abs(s)
        if schwalbe:                                                   # Bandende eingeschnitten
            e = P[-1] - P[-3]
            e = e / np.hypot(*e)
            vor = (self.X[sl] - P[-1][0]) * e[0] + (self.Z[sl] - P[-1][1]) * e[1]
            quer = np.abs(-(self.X[sl] - P[-1][0]) * e[1] + (self.Z[sl] - P[-1][1]) * e[0])
            D = np.where(t > .8, np.minimum(D, (quer * 1.1 - vor - schwalbe) * .7), D)
        self.lege(sl, D, f(lift, t) + f(h, t) * q, kerbe)
        return P

    def blatt(self, pts, w, h, lift=.004, kerbe=.35, welle=.12, spitz=.06):
        """Schlichtes Blatt: gewölbte Hälften, vertiefte Mittelrippe, leicht welliger Rand."""
        P = kurve(pts, 24)
        sl = self.fenster(P, w + .014)
        t, s = self.lage(P, sl)
        W = w * np.interp(t, [0, .12, .4, .72, .92, 1], [.12, .55, 1, .78, .32, spitz])
        W = W * (1 + welle * np.sin(t * 19 + np.sign(s) * 1.1 + self.z(3)))
        r = np.clip(np.abs(s) / np.maximum(W, 1e-4), 0, 1.2)
        ader = .10 * np.sin((t * 6.5 - r * .9) * math.tau) * r * (1 - r)
        q = .55 + .45 * np.sin(np.clip(r, 0, 1) ** .7 * math.pi * .78) + ader - .22 * np.exp(-(r / .10) ** 2)
        kipp = 1 + .22 * np.sign(s) * r * self.z()
        self.lege(sl, W - np.abs(s), lift + h * np.interp(t, [0, .5, .85, 1], [.55, .9, 1, .6]) * q * kipp, kerbe)

    def akanthus(self, pts, breite, h, lappen=0, lift=.008, finger=3, kerbe=.4, kopf=1.0):
        """Akanthusblatt: gefingerte Lappen links und rechts der Rippe, Spitze rollt nach vorn über. breite = halbe Breite."""
        P = kurve(pts, 60)
        L = np.hypot(*np.diff(P, axis=0).T).sum()
        breite = min(max(breite, L * .29), L * .5)
        lappen = lappen or int(np.clip(round(L * .70 / (breite * .80)) + 1, 2, 5))
        sl = self.fenster(P, breite * 1.35 + .014)
        T, S = self.lage(P, sl)
        env = lambda t: np.interp(t, [0, .12, .34, .7, 1], [.74, .96, 1.0, .78, .46])
        B = breite * env(T)
        D = .55 * B * np.interp(T, [0, .12, 1], [.4, 1, 1]) - np.abs(S)  # Blattfleisch zwischen den Lappen
        R = np.zeros_like(D)
        fh = .37 * h

        def punkt(t):
            i = min(max(t, 0), 1) * (len(P) - 1)
            k = min(int(i), len(P) - 2)
            v = P[k + 1] - P[k]
            return P[k] + v * (i - k), v / max(np.hypot(*v), 1e-9)

        def zunge(Q, w, prof, hh, auf, rille):
            nonlocal D, R
            t, s = self.lage(kurve(Q, 12), sl)
            W = w * np.interp(t, np.linspace(0, 1, len(prof)), prof)
            r = np.clip(np.abs(s) / W, 0, 1)
            D = np.maximum(D, W - np.abs(s))
            q = auf + hh * np.interp(t, [0, .3, .75, 1], [.45, .8, 1.0, .8]) * (1 - .85 * r ** 2) - rille * hh * np.exp(-(r / .24) ** 2)
            q = q * np.interp(t, [0, .3], [0, 1])
            R = np.where(r < 1, np.maximum(R, q), R)

        def lapp(b, d, tang, lang, lw, auf=0.0):
            """Ein Lappen: breite Zunge, vorn in drei bis fünf runde Finger geteilt."""
            v = d * .80 + tang * .42
            v = v / np.hypot(*v)
            m, e = b + d * lang * .5, b + d * lang * .5 + v * lang * .34
            zunge([b, m, e], lw, [.62, .95, 1.0, .72], fh * .48, auf, .30)
            f = b + d * lang * .40
            for g, k, br in ((-58, .46, .36), (58, .46, .36), (-29, .60, .40), (29, .60, .40), (0, .68, .42)) if finger > 3 else \
                    ((-40, .56, .46), (40, .56, .46), (0, .66, .50)):
                u = dreh(v, g + 4 * self.z())
                zunge([f, f + u * lang * k * .5, f + u * lang * k], lw * br, [.8, 1, 1, .80], fh, auf + fh * .12 * (g == 0), .14)

        for i in range(lappen):
            t = .03 + .70 * i / max(1, lappen - 1)
            for sg in (-1, 1):
                b, tang = punkt(t + .012 * self.z())
                lapp(b, dreh(tang, sg * (58 - 22 * t + 5 * self.z())), tang, breite * env(t + .10) * (1.0 + .06 * self.z()),
                     min(breite * .42, L * .50 / lappen) * env(t) ** .5, fh * .5 * (lappen - i) / lappen)
        q = np.clip(np.abs(S) / (.34 * B), 0, 1)                      # Lappen laufen weich zur Rippe aus
        R *= q * q * (3 - 2 * q)
        b, tang = punkt(.70)
        lapp(b, tang, tang, L * .32, breite * .34, fh * .6)
        for i in range(lappen - 1):                                    # Augen: tiefe Bohrungen zwischen den Lappen
            t = .03 + .70 * (i + .62) / max(1, lappen - 1)
            for sg in (-1, 1):
                b, tang = punkt(t + .05)
                d = dreh(tang, sg * 60)
                p = b + d * breite * env(t) * .56
                X, Z = self.X[sl] - p[0], self.Z[sl] - p[1]
                U, V = (X * d[0] + Z * d[1]) / (breite * .15), (-X * d[1] + Z * d[0]) / (breite * .050)
                R = R - h * .38 * np.exp(-(U ** 2 + V ** 2))
        q = np.clip(np.abs(S) / np.maximum(B, 1e-4), 0, 1.3)
        e = np.interp(T, [0, .3, .72, .90, 1], [.38, .58, .82, kopf, kopf * .66]) * (1 - .40 * q ** 2)
        rw = breite * .060 * (1.3 - .8 * T)                            # Mittelrippe mit Kehlen daneben
        R = R + h * .20 * np.exp(-(S / rw) ** 2) - h * .11 * np.exp(-((np.abs(S) - 2.2 * rw) / (.9 * rw)) ** 2)
        self.lege(sl, D, lift + h * e + R, kerbe)

    def scheibe(self, x, z, rx, rz=None, rand=.014):
        rz = rz or rx
        sl = self.fenster(np.array([[x - rx, z - rz], [x + rx, z + rz]]), rand)
        return sl, self.X[sl] - x, self.Z[sl] - z, rz

    def kugel(self, x, z, r, h, lift=0.0, rz=None, a=0.0, kerbe=.4, delle=0.0):
        """Frucht oder Knopf: Ellipsoid, wahlweise gedreht und mit Blütendelle."""
        rz = rz or r
        g = max(r, rz)
        sl, X, Z, _ = self.scheibe(x, z, g)
        c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
        U, V = X * c + Z * s, -X * s + Z * c
        q = np.sqrt((U / r) ** 2 + (V / rz) ** 2)
        top = lift + h * np.sqrt(np.maximum(1 - np.minimum(q, 1) ** 2, 0))
        if delle:
            top = top - delle * h * np.exp(-((U / (r * .22)) ** 2 + ((V + rz * .38) / (rz * .2)) ** 2))
        self.lege(sl, (1 - q) * min(r, rz), top, kerbe, 4.0)

    def rose(self, x, z, r, h, lift=.006):
        """Gefüllte Rose: große Blütenblätter in Ringen, jedes schiebt sich über das nächste, Knospe in der Mitte."""
        a0 = self.r.uniform(0, 360)
        for n, dist, ra, rb, zl, hl, v in ((5, .50, .50, .62, 0, .36, 0), (4, .27, .40, .50, .30, .34, 40), (3, .13, .25, .32, .60, .26, 15)):
            for k in range(n):
                a = math.radians(a0 + v + 360 * (k + .10 * self.z()) / n)
                sl, X, Z, _ = self.scheibe(x + r * dist * math.cos(a), z + r * dist * math.sin(a), r * .68)
                U, V = (X * math.cos(a) + Z * math.sin(a)) / (r * ra), (-X * math.sin(a) + Z * math.cos(a)) / (r * rb)
                q = np.sqrt(np.maximum(U, 0) ** 2 * (1 - .10 * np.cos(V * 3)) + np.minimum(U, 0) ** 2 + V ** 2)
                hohl = np.clip(q, 0, 1) ** 3                           # Rand aufgeworfen, Mitte hohl
                top = lift + h * (zl + hl * (.42 + .30 * np.clip(U, -1, 1) + .34 * hohl + .26 * np.clip(V, -1, 1)))
                self.lege(sl, (1 - q) * r * ra, top, .25)
        sl, X, Z, _ = self.scheibe(x, z, r * .17)
        q = np.hypot(X, Z) / (r * .17)
        self.lege(sl, (1 - q) * r * .17, lift + h * (.84 + .16 * np.sqrt(np.maximum(1 - q ** 2, 0)) - .10 * np.exp(-((X - Z * .6) / (r * .035)) ** 2)), .5)

    def bluete(self, x, z, r, h, n=5, lift=.005, a0=None):
        """Offene Blüte (Heckenrose, Anemone): gekehlte Blätter mit Herzspitze, geperlter Knopf."""
        a0 = self.r.uniform(0, 360) if a0 is None else a0
        for k in range(n):
            a = math.radians(a0 + 360 * k / n + 5 * self.z())
            ra, rb = r * .50, r * (1.95 / n + .07)
            sl, X, Z, _ = self.scheibe(x + r * .54 * math.cos(a), z + r * .54 * math.sin(a), r * .62)
            U, V = (X * math.cos(a) + Z * math.sin(a)) / ra, (-X * math.sin(a) + Z * math.cos(a)) / rb
            q = np.sqrt(U ** 2 + (V / np.interp(U, [-1, 0, .5, 1], [.62, .92, 1.06, 1])) ** 2)
            D = (1 - q - .16 * np.exp(-(V / .22) ** 2) * (U > 0) * U) * min(ra, rb)
            top = lift + h * (.42 + .24 * U + .30 * np.abs(V) ** 1.5 + .14 * V - .07 * np.cos(V * 9) * (U > -.4))
            self.lege(sl, D, np.maximum(top, lift), .25)
        self.kugel(x, z, r * .23, h * .28, lift + h * .42, kerbe=.35)
        for k in range(7):
            a = math.tau * k / 7 + a0
            self.kugel(x + r * .25 * math.cos(a), z + r * .25 * math.sin(a), r * .075, h * .2, lift + h * .45, kerbe=.2)

    def traube(self, x, z, w, l, h, lift=.006, beere=.013):
        """Weintraube, hängt von (x, z) nach unten."""
        n = int(l / (beere * 1.45))
        for i in range(n):
            t = (i + .5) / n
            b = w * math.sin(math.pi * min(1, .22 + .80 * t)) ** .8
            m = max(1, round(2 * b / (beere * 1.8)))
            for j in range(m):
                u = (j + .5) / m * 2 - 1 if m > 1 else 0
                r = beere * (1 + .12 * self.z())
                self.kugel(x + b * u * .85 + .002 * self.z(), z - l * t + .002 * self.z(), r, r * 1.05,
                           lift + h * (1 - .7 * u * u) * math.sin(math.pi * (.2 + .65 * t)), kerbe=.3)

    # ---- Ausgabe ----
    def flaeche(self, glatt=1.0):
        """Fertige Höhe: leicht verschliffen, mit Modellierspuren."""
        F = weich(self.H, glatt)
        X, Z = np.meshgrid(self.xs, self.zs)
        return F + np.clip(F / .02, 0, 1) * .0008 * self.rausch(X, Z, .07)

    def netz(self, name, mat, tris, glatt=1.0, zu3d=None):
        F = self.flaeche(glatt)
        V, T = _schnitt(F, self.xs, self.zs, FUSS)
        N = _nfeld(F, self.dx, .8)
        kol = lambda P: np.c_[(P[:, 2] - self.zs[0]) / self.dx, (P[:, 0] - self.xs[0]) / self.dx]
        ij = kol(V)
        me = _fertig(name, V, T, np.dstack([_bi(N[..., c], *ij.T) for c in range(3)])[0], mat, tris)
        P = np.array([v.co for v in me.vertices])
        _backen(me, kol(P), _nfeld(F, self.dx, .45), _tiefen(np.maximum(F, 0), self.dx), F > FUSS)
        return me


def _nfeld(F, dx, glatt):
    """Normalenfeld eines Höhenfelds."""
    gz, gx = np.gradient(weich(F, glatt), dx)
    N = np.dstack([-gx, -np.ones_like(F), -gz])
    return N / np.linalg.norm(N, axis=2)[..., None]


def _tiefen(F, dx):
    """Verschattung der Tiefen: 1 = offen, kleiner in Fugen und am Fuß steiler Flanken."""
    ao = 1.0
    for s, k in ((.004, 90), (.012, 34)):
        ao = ao * np.clip(1 - k * np.maximum(weich(F, s / dx) - F, 0), .35, 1)
    return np.clip(ao, .22, 1)


# ---- Atlas ----
ATLAS = 4096
_atlas = {"bild": None, "x": 0, "z": 0, "h": 0}


def _platz(h, w):
    """Regalpackung: Platz für h x w Texel samt 4 Texel Rand; gibt Zeile und Spalte zurück (Zeile 0 unten)."""
    A = _atlas
    if A["bild"] is None:
        A["bild"] = np.ones((ATLAS, ATLAS, 3), np.float32) * (.5, .5, 1)
        A.update(x=16, z=0, h=16)
    if A["x"] + w + 8 > ATLAS:
        A.update(x=0, z=A["z"] + A["h"], h=0)
    if A["z"] + h + 8 > ATLAS - 16:                                      # oberste Zeilen bleiben ebenfalls neutral
        raise RuntimeError("Stuckatlas voll: ATLAS vergrößern oder weniger Varianten")
    i, j = A["z"] + 4, A["x"] + 4
    A["x"] += w + 8
    A["h"] = max(A["h"], h + 8)
    return i, j


def _backen(me, ij, N, ao, maske):
    """Feine Normalen N[zeile, spalte] in den Tangentenraum des groben Netzes umrechnen und im Atlas ablegen.
    ij: Rasterplatz jeder Ecke. Tangente = waagerechte Richtung in der Fläche, so wie sie aus UV (x, z) entsteht."""
    h, w = maske.shape
    n = np.zeros((len(me.vertices), 3))
    for l, c in zip(me.loops, me.corner_normals):
        n[l.vertex_index] = c.vector
    tief = np.array([-v.co.y for v in me.vertices])
    L, zb = np.zeros((h, w, 3)), np.full((h, w), -9.0)
    for t in np.array([p.vertices for p in me.polygons]):
        P = ij[t]
        i0, j0 = np.maximum(np.floor(P.min(0)).astype(int), 0)
        i1, j1 = np.minimum(np.ceil(P.max(0)).astype(int) + 1, (h, w))
        if i1 <= i0 or j1 <= j0:
            continue
        I, J = np.mgrid[i0:i1, j0:j1]
        (a, b), (c, d), (e, f) = P
        det = (c - a) * (f - b) - (e - a) * (d - b)
        if abs(det) < 1e-9:
            continue
        u = ((I - a) * (f - b) - (e - a) * (J - b)) / det
        v = ((c - a) * (J - b) - (I - a) * (d - b)) / det
        g = np.minimum(np.minimum(u, v), 1 - u - v) >= -.02
        z = tief[t[0]] * (1 - u - v) + tief[t[1]] * u + tief[t[2]] * v
        g &= z > zb[i0:i1, j0:j1]
        zb[i0:i1, j0:j1][g] = z[g]
        L[i0:i1, j0:j1][g] = ((1 - u - v)[..., None] * n[t[0]] + u[..., None] * n[t[1]] + v[..., None] * n[t[2]])[g]
    da = (zb > -9) & maske
    L[da] /= np.linalg.norm(L[da], axis=1)[:, None]
    t = np.dstack([-L[..., 1], L[..., 0], np.zeros((h, w))])           # senkrecht x Normale
    lt = np.linalg.norm(t, axis=2)
    da &= lt > .15
    t = t / np.maximum(lt, 1e-6)[..., None]
    b = np.cross(L, t)
    x, y, q = (N * t).sum(2), (N * b).sum(2), (N * L).sum(2)
    q = np.maximum(q, .25)
    k = 1 / np.sqrt(x * x + y * y + q * q)
    B = np.dstack([np.clip(x * k, -.93, .93) * .5 + .5, np.clip(y * k, -.93, .93) * .5 + .5, ao])
    B[~da] = 0
    B, da = np.pad(B, ((6, 6), (6, 6), (0, 0))), np.pad(da, 6)          # Luft, damit nichts umläuft
    h, w = da.shape
    m = da.astype(float)
    for _ in range(6):                                                 # Rand nach außen ziehen (Mipmaps)
        S, G = 0, 0
        for a, c in ((0, 1), (0, -1), (1, 1), (1, -1)):
            S, G = S + np.roll(B * m[..., None], c, a), G + np.roll(m, c, a)
        neu = (m == 0) & (G > 0)
        B[neu] = S[neu] / G[neu][:, None]
        m[neu] = 1
    B[m == 0] = (.5, .5, 1)
    i, j = _platz(h, w)
    _atlas["bild"][i:i + h, j:j + w] = B
    uv = np.c_[(ij[:, 1] + j + 6.5), (ij[:, 0] + i + 6.5)] / ATLAS
    idx = np.empty(len(me.loops), np.int32)
    me.loops.foreach_get("vertex_index", idx)
    (me.uv_layers.get("UVOrn") or me.uv_layers.new(name="UVOrn")).data.foreach_set("uv", uv[idx].astype(np.float32).ravel())


def atlas_speichern(pfad):
    """Atlas als PNG schreiben."""
    B = _atlas["bild"]
    im = bpy.data.images.new("stuck_orn", ATLAS, ATLAS, alpha=False)
    im.colorspace_settings.name = "Non-Color"
    im.pixels.foreach_set(np.dstack([B, np.ones((ATLAS, ATLAS), np.float32)]).astype(np.float32).ravel())
    im.filepath_raw, im.file_format = pfad, "PNG"
    im.save()
    bpy.data.images.remove(im)


def _bi(A, i, j):
    i, j = np.clip(i, 0, A.shape[0] - 1.001), np.clip(j, 0, A.shape[1] - 1.001)
    a, b = i.astype(int), j.astype(int)
    u, v = i - a, j - b
    return (A[a, b] * (1 - u) + A[a + 1, b] * u) * (1 - v) + (A[a, b + 1] * (1 - u) + A[a + 1, b + 1] * u) * v


def _schnitt(F, xs, zs, null):
    """Raster in Dreiecke zerlegen und an der Höhe `null` sauber abschneiden (Umriss ohne Treppen)."""
    n, m = F.shape
    X, Z = np.meshgrid(xs, zs)
    V, f = np.c_[X.ravel(), -F.ravel(), Z.ravel()], F.ravel() - null
    f = np.where(np.abs(f) < 1e-6, 1e-6, f)
    a = (np.arange(n - 1)[:, None] * m + np.arange(m - 1)).ravel()
    T = np.vstack([np.c_[a, a + 1, a + m + 1], np.c_[a, a + m + 1, a + m]])
    inn = f[T] > 0
    k = inn.sum(1)
    out, E, neu = [T[k == 3]], {}, []

    def kante(p, q):
        """Schnittpunkte der Kanten p-q (p innen)."""
        u = f[p] / (f[p] - f[q])
        neu.append(V[p] + (V[q] - V[p]) * u[:, None])
        return p * len(V) + q
    keys, tri = [], []
    for c in (1, 2):
        S, I = T[k == c], inn[k == c]
        r = (I if c == 1 else ~I).argmax(1)                            # einzelne Ecke nach vorn drehen
        S = np.take_along_axis(S, (r[:, None] + np.arange(3)) % 3, 1)
        if c == 1:
            keys += [kante(S[:, 0], S[:, 1]), kante(S[:, 0], S[:, 2])]
            tri.append((S,))
        else:
            keys += [kante(S[:, 1], S[:, 0]), kante(S[:, 2], S[:, 0])]
            tri.append((S,))
    alle, P = np.concatenate(keys), np.vstack(neu)
    _, erst, inv = np.unique(alle, return_index=True, return_inverse=True)
    inv = inv.ravel() + len(V)
    g = np.split(inv, np.cumsum([len(q) for q in keys])[:-1])
    S1, S2 = tri[0][0], tri[1][0]
    out += [np.c_[S1[:, 0], g[0], g[1]], np.c_[S2[:, 1], S2[:, 2], g[3]], np.c_[S2[:, 1], g[3], g[2]]]
    V, T = np.vstack([V, P[erst]]), np.vstack(out)
    use, inv = np.unique(T, return_inverse=True)
    return V[use], inv.reshape(T.shape)


def _mesh(name, V, T):
    me = bpy.data.meshes.new(name)
    me.vertices.add(len(V))
    me.vertices.foreach_set("co", np.asarray(V, np.float32).ravel())
    me.loops.add(len(T) * 3)
    me.loops.foreach_set("vertex_index", np.asarray(T, np.int32).ravel())
    me.polygons.add(len(T))
    me.polygons.foreach_set("loop_start", np.arange(len(T), dtype=np.int32) * 3)
    me.update(calc_edges=True)
    me.validate()
    return me


def _duenn(me, tris):
    """Flache Stellen ausdünnen, bis höchstens `tris` Dreiecke bleiben."""
    n = len(me.polygons)
    if n <= tris:
        return me
    o = bpy.data.objects.new("tmp", me)
    bpy.context.scene.collection.objects.link(o)
    d = o.modifiers.new("d", "DECIMATE")
    d.ratio, d.use_collapse_triangulate = tris / n, True
    bpy.context.view_layer.update()
    neu = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    neu.name = me.name
    bpy.data.objects.remove(o)
    bpy.data.meshes.remove(me)
    return neu


def _fertig(name, V, T, N, mat, tris, uv=None):
    """Netz ausdünnen, Normalen des feinen Modells übernehmen, UV in Metern (x/z), Material."""
    fein = BVHTree.FromPolygons(V.tolist(), T.tolist())
    me = _duenn(_mesh(name, V, T), tris)
    me.name = name
    N = N / np.linalg.norm(N, axis=1)[:, None]
    me.shade_smooth()
    nn, uvs = [], []
    for v in me.vertices:
        p, _, i, _ = fein.find_nearest(v.co)
        t = T[i]
        w = 1 / (np.linalg.norm(V[t] - np.array(p), axis=1) + 1e-5)
        n = (N[t] * w[:, None]).sum(0)
        n = n / np.linalg.norm(n)
        g = np.array(v.normal)                                         # nie gegen die grobe Fläche kippen
        if n @ g < .35:
            n = n + g
            n = n / max(np.linalg.norm(n), 1e-6)
        nn.append(n.tolist())
        uvs.append((uv[t] * w[:, None]).sum(0) / w.sum() if uv is not None else (v.co.x, v.co.z))
    lay = me.uv_layers.get("UVMap") or me.uv_layers.new(name="UVMap")
    idx = np.empty(len(me.loops), np.int32)
    me.loops.foreach_get("vertex_index", idx)
    lay.data.foreach_set("uv", np.asarray(uvs, np.float32)[idx].ravel())
    me.normals_split_custom_set_from_vertices(nn)
    me.materials.clear()
    me.materials.append(bpy.data.materials.get(mat) or bpy.data.materials.new(mat))
    return me


# ---- 2 Bogenranke -------------------------------------------------------------------------------------------
def r_bogenranke(w=1.35, rise=.67, seite=1, art=0):
    a, b = w / 2 + .17, rise + .17                                     # Außenkante der Fasche
    R = Relief(.02, -.17, w / 2 + .68, b + .36, .0025, 11 + art * 7 + (seite > 0) * 3)
    E = lambda g, o: ((a + o) * math.cos(math.radians(g)), (b + o) * math.sin(math.radians(g)))
    st = [E(-2, .05), E(12, .035), E(26, .055), E(40, .045), E(54, .06), E(66, .05), E(77, .062), E(87, .068)]
    A = lambda g, o, g2, o2, bu, br, h, lift=.006: R.akanthus([E(g, o), E((g + g2) / 2, (o + o2) / 2 + bu), E(g2, o2)], br, h, lift=lift)
    c = E(45, .185)
    zw2 = [E(52, .05), E(57, .115), E(63, .170), E(70, .180), E(76, .145), E(74, .105)] if art == 0 else \
          [E(50, .05), E(54, .13), E(61, .185), E(69, .20), E(76, .165), E(74, .115)]
    R.strang(zw2, [.012, .010, .008, .007], [.016, .014, .013], .003)
    A(56, .10, 62, .275, .0, .055, .028)                              # Blätter hinter den Ranken
    A(28, .15, 31, .33, .0, .055, .028)
    V = [tuple(q) for q in volute(*c, .092, 50, .95, 1, .35, 8)[1:]]
    R.strang([E(16, .045), E(22, .12), E(30, .22), E(38, .275)] + V, [.013, .012, .010, .009, .008], [.018, .016, .014], .003, n=80)
    R.strang([E(6, .04), E(1, .10), E(3, .165), E(10, .185), E(11, .145)], [.010, .008, .006], .013, .003)
    R.strang(st, [.008, .015, .016, .014, .011, .008], [.018, .026, .024, .016], .003, n=70)
    A(5, .045, 15, .205, .012, .055, .030)
    A(21, .055, 38, .135, .030, .055, .032, .010)
    A(64, .055, 78, .085, .030, .040, .024, .008)
    R.blatt([E(2, .15), E(-4, .185), E(-8, .165)], .020, .017)
    R.blatt([E(9, .17), E(14, .235), E(20, .245)], .020, .017)
    R.blatt([E(71, .18), E(77, .205), E(83, .195)], .019, .016)
    R.blatt([E(47, .06), E(52, .11), E(53, .155)], .020, .017)
    (R.rose if art == 0 else R.bluete)(*c, .076, .048)
    if art == 0:
        R.bluete(*E(72.5, .125), .048, .032, lift=.010)
        R.bluete(*E(-1, .045), .040, .028, lift=.008)
        R.bluete(*E(43, .055), .040, .028, lift=.020)
    else:
        R.rose(*E(72.5, .130), .050, .038, .008)
        R.rose(*E(-1, .045), .042, .034, .008)
        R.rose(*E(43, .055), .042, .030, .020)
    for g, o, k in ((79, .072, .014), (83, .062, .012), (86, .078, .010)):  # Knospen laufen aus
        R.kugel(*E(g, o), k, k * 1.2, .006)
    return R


def bogenranke(w=1.35, rise=.67, mat="stuck", seite=1, art=0, tris=3500):
    """Rankenzweig außen an der Bogenfasche. Ursprung: Bogenmitte auf Kämpferhöhe, Wandebene. seite: 1 rechts, -1 links."""
    R = r_bogenranke(w, rise, seite, art)
    if seite < 0:
        R.H, R.xs = R.H[:, ::-1], -R.xs[::-1]
    return R.netz(f"bogenranke_{w}_{rise}_{seite}_{art}_{mat}", mat, tris)


# ---- 3 Gehänge ------------------------------------------------------------------------------------------------
def _schleife(R, x, z, g, h, lang=(1.0, 1.0), lift=.02):
    """Schleife mit zwei Schlaufen, Knoten und flatternden Bändern; g = Schlaufenlänge."""
    for sg, L in zip((-1, 1), lang):
        if L:
            q = [(x, z), (x + sg * g * .35, z - g * .55), (x + sg * g * .22, z - g * 1.15), (x + sg * g * .62, z - g * 1.7 * L), (x + sg * g * .50, z - g * 2.3 * L)]
            R.strang(q, [g * .12, g * .20, g * .13, g * .21, g * .14, g * .20], [h * .55, h * .5, h * .7, h * .5, h * .65, h * .4], lift * .4, "band", schwalbe=g * .14)
    for sg in (-1, 1):
        q = [(x, z), (x + sg * g * .55, z + g * .46), (x + sg * g * 1.05, z + g * .30), (x + sg * g * .95, z - g * .12), (x + sg * g * .45, z - g * .10), (x, z)]
        R.strang(q[3:], g * .15, h * .55, lift * .5, "kehle")
        R.strang(q[:4], [g * .10, g * .20, g * .24, g * .20, g * .12], [h * .8, h * .9, h * .9, h * .7], lift * .8, "band")
    R.kugel(x, z, g * .20, h * .75, lift + h * .35, rz=g * .24)


def _frucht(R, x, z, k, g, lift):
    a = R.z(40)
    if k == 0:                                                         # Apfel
        R.kugel(x, z, g, g * .95, lift, rz=g * .94, a=a, delle=.25)
    elif k == 1:                                                       # Zitrone
        R.kugel(x, z, g * .72, g * .75, lift, rz=g * 1.12, a=a)
        c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
        R.kugel(x + s * g * 1.05, z - c * g * 1.05, g * .22, g * .3, lift, kerbe=0)
    elif k == 2:                                                       # Birne
        c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
        R.kugel(x - s * g * .75, z + c * g * .75, g * .52, g * .62, lift, rz=g * .8, a=a, kerbe=0)
        R.kugel(x, z, g * .92, g, lift, a=a, delle=.22, kerbe=.2)
    elif k == 3:                                                       # Mohnkapsel
        R.kugel(x, z, g * .8, g * .85, lift, rz=g * .8)
        for j in range(8):
            w = math.tau * j / 8
            R.strang([(x, z), (x + g * .5 * math.cos(w), z + g * .5 * math.sin(w))], g * .09, g * .12, lift + g * .78, kerbe=.0, n=6)
    elif k == 4:
        R.rose(x, z, g * 1.15, g * .95, lift)
    else:
        R.bluete(x, z, g * 1.15, g * .7, lift=lift)


def r_gehaenge(w=1.5, h=.5, art=0):
    R = Relief(-w / 2 - .02, -.02, w / 2 + .02, h + .02, .003, 31 + art)
    X, g = w / 2 - .19, .125
    bog = [(-X, h - .13)] if art == 0 else [(-X, h - .13), (0, h - .13)]
    enden = [(X, h - .13)] if art == 0 else [(0, h - .13), (X, h - .13)]
    for (x0, z0), (x1, z1) in zip(bog, enden):
        L = x1 - x0
        dick = min(.095, L * .12)
        tief = min(h - .13 - dick * 1.35 - .03, L * .42)
        P = np.array([(x0 + L * u, z0 - tief * (1 - (2 * u - 1) ** 2) ** .85) for u in np.linspace(.05, .95, 41)])
        D = lambda u: dick * (.45 + .55 * math.sin(math.pi * u) ** .8)
        R.strang([(x0, z0), tuple(P[3])], [.012, .016], .02, .004, "band")
        R.strang([(x1, z1), tuple(P[-4])], [.012, .016], .02, .004, "band")
        q = lambda u: P[int(round(u * 40))]
        tg = lambda u: (lambda v: v / np.hypot(*v))(P[min(int(u * 40) + 1, 40)] - P[max(int(u * 40) - 1, 0)])
        n = int(L / .055)
        for i in range(n):                                             # Blätterkranz unter den Früchten
            u = (i + .5) / n
            for sg in (-1, 1):
                p, v = q(u), tg(u)
                ri = 1 if u < .5 else -1                               # Blätter weisen zu den Aufhängern
                d = dreh(-v * ri, -sg * ri * (52 + R.z(14)))
                l = D(u) * (1.15 + .15 * R.z())
                b = p + d * D(u) * .25
                m = b + d * l * .55 + dreh(d, 90) * R.z(.008)
                if (i + (sg > 0)) % 3 == 0:
                    R.akanthus([b, m, b + d * l * 1.12], l * .40, .022, 3, .006)
                else:
                    R.blatt([b, m, b + d * l * 1.12 + dreh(d, 90) * R.z(.014)], l * .30, .018, .008)
        R.strang([tuple(p) for p in P], [D(u) * .62 for u in np.linspace(0, 1, 15)], [D(u) * .5 for u in np.linspace(0, 1, 15)], .008, n=80)
        liste, u = [], .0                                              # Früchte dicht gepackt, die in der Mittelbahn oben
        while u < 1:
            f = D(u)
            liste += [(u, sg * f * (.62 + .06 * R.z()), f * (.47 + .11 * R.z()), f * .10 * R.z()) for sg in (-1, 1)]
            liste += [(u + f * .55 / (L * 1.2), f * .12 * R.z(), f * (.62 + .13 * R.z()), f * .36)]
            u += f * 1.10 / (L * 1.2)
        for i in np.argsort([q[3] + .0001 * k for k, q in enumerate(liste)]):
            u, o, r, auf = liste[i]
            p = q(min(u, 1)) + dreh(tg(min(u, 1)), 90) * o
            k = R.r.choice([0, 1, 2, 3, 4, 5], p=[.42, .18, .28, .12, 0, 0] if art == 0 else [0, 0, 0, .06, .54, .40])
            if r < .021:
                k = 0
            _frucht(R, *p, int(k), r * (1.12 if k > 3 else 1), .014 + D(min(u, 1)) * .16 + auf)
        for j in range(int(L / .11)):                                  # einzelne Blätter liegen über den Früchten
            u = (j + .5) / int(L / .11)
            if abs(u - .5) < .09:
                continue
            p, v = q(u), tg(u) * (1 if u < .5 else -1)
            sg = (-1) ** j
            d = dreh(-v, sg * (50 + R.z(18)))
            b = p + dreh(tg(u), 90) * sg * D(u) * .15 * (1 if u < .5 else -1)
            l = D(u) * 1.15
            R.akanthus([b, b + d * l * .55 + v * .006, b + d * l], l * .42, .020, 3, .016 + D(u) * .72, kerbe=.5)
        for sg in (-1, 1):                                             # Mitte: Trauben oder große Rosen
            if art == 0:
                R.traube(*(q(.5) + (sg * dick * 1.5, -dick * .25)), dick * .40, dick * 1.25, .034, .020, .0125)
        (R.rose)(*(q(.5) + (0, dick * .05)), dick * .78, .046, .052)
    for i, (x, z) in enumerate(sorted(set(bog + enden))):
        a, b = (.62, .86) if x < 0 else (.86, .62) if x > 0 else (0, 0)
        _schleife(R, x, z, g * (1 if x else .8), .024, (a * (h / .5), b * (h / .5)))
    return R


def gehaenge(w=1.5, h=.5, mat="stuck", art=0, tris=6000):
    """Frucht- (art 0) oder Blumengehänge (art 1, zwei Bögen) mit Schleifen. Ursprung: Mitte unten, Wandebene."""
    return r_gehaenge(w, h, art).netz(f"gehaenge_{w}x{h}_{art}_{mat}", mat, tris)


# ---- 4 Brüstungsfeld ----------------------------------------------------------------------------------------------
def r_relieffeld(w=1.62, h=.44, art=0):
    R = Relief(-w / 2 - .01, -.01, w / 2 + .01, h + .01, .003 if w > 1 else .0025, 51 + art * 3 + int(w * 100))
    s, m = h / .44, h / 2
    breit = w > 1.0
    X = w / 2 - .03
    for sg in (-1, 1):
        u = lambda x, z: (sg * x, m + (z if art == 0 or sg > 0 else z) * s)
        if breit:
            r = .088 * s
            cx = X - .135 * s                                          # Volute außen
            stamm = [u(.05, -.05), u(.16, -.155), u(.30, -.165), u(.42 * X / .78, -.02), u(cx - .17 * s, .135), (sg * (cx + .0), m + .165 * s)]
            V = volute(cx, m + .045 * s, .12 * s, 90, 1.05, -1, .22, 9)[1:]
            R.strang(stamm + [(sg * q[0], q[1]) for q in V], [.013, .017, .015, .013, .011, .008], [.022, .028, .024, .020], .003, n=110)
            geg = [u(.32, -.165), u(.47, -.175), u(.60 * X / .78, -.13), u(cx - .03, -.165), u(cx + .09, -.135), u(cx + .125, -.075)]
            R.strang(geg, [.013, .011, .009, .005], [.020, .018, .012], .003, n=70)
            ob = [u(.40 * X / .78, -.05), u(.33, .07), u(.23, .155), u(.13, .15), u(.115, .09), u(.16, .075)]
            R.strang(ob, [.012, .010, .008, .006], [.018, .016, .013], .003, n=70)
            R.akanthus([u(.13, -.12), u(.21, -.04), u(.30, -.015)], 0.068 * s, .032, lift=.008)
            R.akanthus([u(.30, -.15), u(.41, -.10), u(.52 * X / .78, -.025)], 0.062 * s, .030, lift=.008)
            R.akanthus([u(.40 * X / .78, -.03), u(.415, .08), u(.36, .15)], 0.054 * s, .028, lift=.008)
            R.blatt([u(.54 * X / .78, .12), u(.50 * X / .78, .175), u(.42 * X / .78, .19)], .016, .016)
            R.akanthus([u(.58 * X / .78, -.13), u(cx - .10, -.085), u(cx - .02, -.075)], 0.046 * s, .026, lift=.008)
            R.blatt([u(cx - .02, -.165), u(cx + .05, -.10), u(cx + .06, -.06)], .016, .016)
            R.blatt([u(.22, .15), u(.27, .185), u(.32, .19)], .015, .015)
            R.blatt([u(.14, .15), u(.09, .175), u(.05, .165)], .014, .015)
            R.bluete(sg * cx, m + .045 * s, .066 * s, .042, 5 + (sg > 0), .006)
            R.rose(*u(.158, .078), .046 * s, .036, .008)
            R.kugel(*u(cx + .128, -.055), .012, .014, .003, rz=.016)
        elif sg > 0:
            stamm = [(-X + .02, m - .13 * s), (-X * .55, m - .175 * s), (-.02, m - .10 * s), (X * .28, m + .06 * s), (X * .62, m + .155 * s)]
            V = volute(X * .60, m + .03 * s, .125 * s, 88, 1.0, -1, .2, 9)[1:]
            R.strang(stamm + [tuple(q) for q in V], [.007, .012, .015, .012, .010, .007], [.014, .024, .024, .018], .003, n=90)
            R.strang([(-.06, m - .125 * s), (-.10, m + .02 * s), (-.19, m + .125 * s), (-X * .86, m + .13 * s), (-X * .93, m + .05 * s), (-X * .74, m + .03 * s)],
                     [.012, .010, .008, .005], [.02, .017, .013], .003, n=70)
            R.strang([(X * .02, m - .09 * s), (X * .36, m - .17 * s), (X * .72, m - .165 * s), (X * .97, m - .10 * s)], [.011, .008, .004], [.016, .010], .003)
            R.akanthus([(-X * .52, m - .165 * s), (-X * .42, m - .07 * s), (-X * .44, m + .0 * s)], 0.046 * s, .026, lift=.008)
            R.akanthus([(-.03, m - .10 * s), (.0, m + .06 * s), (-.05, m + .17 * s)], 0.054 * s, .030, lift=.008)
            R.akanthus([(X * .12, m - .12 * s), (X * .42, m - .115 * s), (X * .70, m - .12 * s)], 0.043 * s, .026, lift=.008)
            R.blatt([(X * .24, m + .05 * s), (X * .27, m + .13 * s), (X * .17, m + .185 * s)], .018, .017)
            R.blatt([(-.16, m + .11 * s), (-.12, m + .16 * s), (-.09, m + .185 * s)], .013, .014)
            R.blatt([(-X * .8, m - .16 * s), (-X * .85, m - .10 * s), (-X * .8, m - .06 * s)], .014, .014)
            R.blatt([(X * .9, m - .125 * s), (X * .96, m - .05 * s), (X * .94, m - .01 * s)], .013, .014)
            R.bluete(X * .60, m + .03 * s, .064 * s, .042, 5, .006)
            R.rose(-X * .72, m + .045 * s, .054 * s, .040, .008)
    if breit:                                                          # Mitte
        if art == 0:
            for a in (90, 52, 128, -90, -48, -132):
                d = dreh((1, 0), a)
                l = (.17 if abs(a) == 90 else .14) * s
                R.akanthus([d * .03 + (0, m), d * l * .6 + (0, m), d * l + (.012 * R.z(), m)], 0.049 * s, .028, lift=.008)
            R.rose(0, m, .088 * s, .058, .016)
        else:
            _muschel(R, 0, m - .10 * s, .17 * s, .05)
    return R


def _muschel(R, x, z, r, h, n=9, lift=.012, auf=78, knopf=True):
    """Jakobsmuschel: Rippen strahlen vom Schloss (x, z) nach oben aus."""
    for i in sorted(range(n), key=lambda i: -abs(i - (n - 1) / 2)):
        a = math.radians(90 + auf * (2 * i / (n - 1) - 1))
        l = r * (1 - .20 * abs(2 * i / (n - 1) - 1) ** 2)
        e = (x + l * math.cos(a), z + l * math.sin(a))
        R.strang([(x, z), (x + l * .55 * math.cos(a), z + l * .55 * math.sin(a)), e], [r * .04, r * .10, r * .17, r * .15],
                 [h * .35, h * .45, h * .35], [lift + h * .5, lift + h * .25, lift + h * .55, lift + h * .2], kerbe=.2)
    if knopf:
        R.kugel(x, z, r * .16, h * .6, lift + h * .5)


def relieffeld(w=1.62, h=.44, mat="stuck", art=0, tris=6000):
    """Peitschenhiebranken mit Blüten für Brüstungsfelder (ohne Rahmen). Ursprung: Mitte unten, Wandebene."""
    return r_relieffeld(w, h, art).netz(f"relieffeld_{w}x{h}_{art}_{mat}", mat, tris if w > 1 else min(tris, 3600))


# ---- 7 Kranz um das Giebelloch ---------------------------------------------------------------------------------------
def r_okuluskranz(rx=.34, rz=.46):
    b = .115
    R = Relief(-rx - b - .06, -rz - b - .20, rx + b + .10, rz + b + .14, .003, 77)
    E = lambda g, o: np.array([(rx + o) * math.cos(math.radians(g)), (rz + o) * math.sin(math.radians(g))])
    ring = lambda o: [tuple(E(g, o)) for g in np.linspace(0, 360, 49)]
    R.strang(ring(.010), .015, .024, .004, n=140)                      # Rundstab am Lochrand
    R.strang(ring(.072), .040, .020, .004, n=140)                      # Kern des Kranzes
    n = 23
    for sg in (-1, 1):                                                 # von unten nach oben wachsend, beide Seiten
        for i in range(n):
            u = (i + .3) / n
            g = -90 + sg * (6 + 166 * u)
            for o, sp, l in ((.036, -1, .070), (.108, 1, .080), (.072, 0, .078)):
                g2 = g + sg * (3.0 if sp == 0 else 0)
                dg = sg * math.degrees(l / (.5 * (rx + rz) + .07))
                p, q = E(g2, .072 + (o - .072) * .45), E(g2 + dg, o + sp * .012 + .005 * R.z())
                R.blatt([p, (p + q) / 2 + (E(g2, 1) - E(g2, 0)) * sp * .006, q], .0185, .017 + (.006 if sp == 0 else 0), .012 + (.012 if sp == 0 else 0), welle=.04, spitz=.02)
            if i % 4 == 2:
                for d, o in ((0, .095), (2.6, .055)):
                    R.kugel(*E(g + d, o), .0125, .016, .026)
    for g in (0, 45, 135, 180, 222, 318):                              # Bandwicklung
        R.strang([E(g - 4, .012), E(g, .075), E(g + 3.5, .112)], .026, .014, [.004, .030, .004], "kehle", n=20)
    R.rose(*E(90, .078), .078, .052, .022)
    for sg in (-1, 1):
        R.akanthus([E(90 - sg * 7, .085), E(90 - sg * 15, .115), E(90 - sg * 25, .105)], .034, .026, 4, .026)
        R.bluete(*E(90 - sg * 11, .066), .036, .026, lift=.034)
    _schleife(R, *E(-90, .070), .115, .026, (.72, .72), .034)
    F = np.hypot(R.X / (rx - .004), R.Z / (rz - .004))                 # Loch frei halten
    R.H = np.minimum(R.H, (F - 1) * min(rx, rz) * STEIL)
    return R


def okuluskranz(rx=.34, rz=.46, mat="stuck", tris=6000):
    """Blattkranz mit Band und Schleife um ein ovales Loch, rund 0,14 m breit. Ursprung: Mitte des Lochs, Wandebene."""
    return r_okuluskranz(rx, rz).netz(f"okuluskranz_{rx}x{rz}_{mat}", mat, tris)


# ---- 1 Schlussstein -------------------------------------------------------------------------------------------------
def r_kartusche(art=0):
    """Körper des Schlusssteins: gewölbter Keil mit Rollwerk und Akanthus."""
    R = Relief(-.20, -.02, .20, .55, .002, 91 + art)
    X, Z = R.X, R.Z
    halb = np.interp(Z, [0, .10, .26, .40, .52], [.088, .102, .138, .160, .130])
    D = np.minimum(halb - np.abs(X), np.minimum(Z - .012 - .25 * np.abs(X) ** 1.5, .485 - Z + .06 * (1 - np.minimum(1, np.abs(X) / .14) ** 2)))
    r = np.clip(np.abs(X) / halb, 0, 1)
    dick = np.interp(Z, [0, .06, .22, .42, .52], [.078, .090, .082, .064, .055])
    ganz = slice(None), slice(None)
    R.lege(ganz, D, dick * (1 - .16 * r ** 2.5) - .010 * np.exp(-((D - .016) / .0045) ** 2) * (D > 0), 0, 5)
    for sg in (-1, 1):                                                 # Rollwerk: oben große, unten kleine Voluten
        V = [tuple(q) for q in volute(sg * .116, .435, .050, 0 if sg > 0 else 180, 1.35, sg, .18, 14)[1:]]
        R.strang([(sg * .090, .10), (sg * .108, .20), (sg * .134, .30), (sg * .160, .385)] + V, [.012, .016, .017, .015, .011, .008],
                 [.028, .034, .040, .040, .034], [.050, .046, .034, .034, .044, .052], n=110)
        R.kugel(sg * .116, .435, .013, .018, .066)
    if art == 0:                                                       # Löwe: Blattkragen ringsum
        for a in (-44, 44, -22, 22, 0):                                # Palmette über dem Haupt
            d = dreh((0, 1), a)
            R.strang([(d[0] * .10, .36 + d[1] * .06), (d[0] * .14, .36 + d[1] * .11), (d[0] * .18, .36 + d[1] * .158)], [.010, .018, .022], [.018, .024, .026],
                     [.062, .060, .056], n=16)
        for sg in (-1, 1):
            for a, l in ((8, .15), (-34, .15), (-68, .13)):
                d = dreh((1, 0), a)
                p = np.array([.04, .27])
                q = [p, p + d * l * .55, p + d * l + (0, .012)]
                R.akanthus([(sg * c[0], c[1]) for c in q], .060, .034, lift=.050)
        R.akanthus([(0, .20), (.002, .09), (-.002, .022)], .070, .040, lift=.070, kopf=1.15)
    elif art in (1, 3):                                                # Muschel mit Blatt; 1: Rosen für den Frauenkopf, 3: Perlen
        for sg in (-1, 1):
            R.akanthus([(sg * .02, .255), (sg * .10, .235), (sg * .165, .285)], .055, .030, lift=.060)
        R.akanthus([(0, .25), (.003, .13), (-.002, .026)], .080, .046, lift=.072, kopf=1.2)
        _muschel(R, 0, .275, .215, .055 if art == 3 else .040, 9, .070 if art == 3 else .062, 80, art == 3)
        for sg in (-1, 1) if art == 1 else ():
            R.rose(sg * .092, .258, .042, .036, .090)
            R.rose(sg * .036, .222, .036, .034, .110)
            R.blatt([(sg * .10, .30), (sg * .135, .335), (sg * .15, .375)], .020, .018, .085)
        for k in range(7) if art == 3 else ():
            u = (k - 3) / 3
            R.kugel(.092 * u, .262 - .030 * (1 - u * u), .012 + .004 * (1 - abs(u)), .016, .098 - .02 * abs(u))
    else:                                                              # großes hängendes Akanthusblatt
        for sg in (-1, 1):
            R.blatt([(sg * .080, .385), (sg * .118, .31), (sg * .112, .185)], .026, .028, .062)
        R.akanthus([(0, .425), (.003, .24), (-.002, .045)], .092, .054, 4, lift=.074, kopf=1.4)
        for a in (-52, 52, -26, 26, 0):                                # Palmette als Krone
            d = dreh((0, 1), a)
            R.strang([(0, .425), (d[0] * .05, .425 + d[1] * .05), (d[0] * .100, .425 + d[1] * .100)], [.006, .013, .017], [.018, .022, .026],
                     [.075, .068, .064], n=16)
        R.rose(0, .430, .042, .034, .088)
    return R


def _scan(name):
    """CC0-Scan laden (glTF + bin): Ecken in Blender-Achsen, Dreiecke, Normalen; doppelte Ecken verschweißt."""
    p = os.path.join(SCANS, name, name)
    g, roh = json.load(open(p + ".gltf")), open(p + ".bin", "rb").read()
    pr = g["meshes"][0]["primitives"][0]

    def acc(i):
        a = g["accessors"][i]
        v = g["bufferViews"][a["bufferView"]]
        k = {"VEC3": 3, "VEC2": 2, "SCALAR": 1}[a["type"]]
        return np.frombuffer(roh, {5126: "<f4", 5123: "<u2", 5125: "<u4"}[a["componentType"]], a["count"] * k,
                             v.get("byteOffset", 0) + a.get("byteOffset", 0)).reshape(-1, k)
    P, N, T = acc(pr["attributes"]["POSITION"]), acc(pr["attributes"]["NORMAL"]), acc(pr["indices"]).reshape(-1, 3).astype(int)
    P, N = P[:, [0, 2, 1]] * (1, -1, 1), N[:, [0, 2, 1]] * (1, -1, 1)
    _, a, inv = np.unique(np.round(P, 5), axis=0, return_index=True, return_inverse=True)
    M = np.zeros((len(a), 3))
    np.add.at(M, inv.ravel(), N)
    T = inv.ravel()[T]
    T = T[(T[:, 0] != T[:, 1]) & (T[:, 1] != T[:, 2]) & (T[:, 0] != T[:, 2])]
    return P[a].astype(float), T, M + 1e-9


def _vereint(name, teile):
    """Netze zusammenlegen (gleiches Material), eigene Normalen bleiben erhalten."""
    V, T, U, O, N, o = [], [], [], [], [], 0
    for me in teile:
        V += [tuple(v.co) for v in me.vertices]
        T += [tuple(i + o for i in p.vertices) for p in me.polygons]
        U += [tuple(d.uv) for d in me.uv_layers["UVMap"].data]
        O += [tuple(d.uv) for d in me.uv_layers["UVOrn"].data]
        N += [tuple(c.vector) for c in me.corner_normals]
        o += len(me.vertices)
    mat = teile[0].materials[0]
    for me in teile:
        bpy.data.meshes.remove(me)
    me = _mesh(name, V, T)
    me.shade_smooth()
    me.uv_layers.new(name="UVMap").data.foreach_set("uv", np.asarray(U, np.float32).ravel())
    me.uv_layers.new(name="UVOrn").data.foreach_set("uv", np.asarray(O, np.float32).ravel())
    me.normals_split_custom_set([list(n) for n in N])
    me.materials.append(mat)
    return me


def _kopf(name, breite, mitte, y, tris, mat, schnitt=0.0, neig=0.0, dreh_z=0.0, zmin=None):
    """Kopf aus dem Scan, auf `breite` skaliert, an der Tiefe `schnitt` abgeschnitten (dahinter unsichtbar)."""
    V, T, N = _scan(name)
    if zmin is not None:
        T = T[(V[T][:, :, 2] > zmin).all(1)]
    for w, (i, j) in ((neig, (1, 2)), (dreh_z, (0, 1))):
        c, s = math.cos(math.radians(w)), math.sin(math.radians(w))
        for A in (V, N):
            A[:, i], A[:, j] = c * A[:, i] - s * A[:, j], s * A[:, i] + c * A[:, j]
    W = V[np.unique(T)]
    lo, hi = W.min(0), W.max(0)
    k = breite / (hi[0] - lo[0])
    V = (V - ((lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2, (lo[2] + hi[2]) / 2)) * k + (mitte[0], y, mitte[1])
    T = T[(V[T][:, :, 1] < schnitt).any(1)]
    use, inv = np.unique(T, return_inverse=True)
    V, T, N = V[use], inv.reshape(-1, 3), N[use] / np.linalg.norm(N[use], axis=1)[:, None]
    me = _fertig(name + "_relief", V, T, N, mat, tris)
    dx = .0014                                                         # von vorn abgetastet wie ein Höhenfeld
    xs, zs = (np.arange(V[:, i].min(), V[:, i].max(), dx) for i in (0, 2))
    baum = BVHTree.FromPolygons(V.tolist(), T.tolist())
    F, G = np.zeros((len(zs), len(xs))), np.zeros((len(zs), len(xs), 3))
    for i, z in enumerate(zs):
        for j, x in enumerate(xs):
            p, _, t, _ = baum.ray_cast((x, -1, z), (0, 1, 0))
            if p is not None:
                w = 1 / (np.linalg.norm(V[T[t]] - np.array(p), axis=1) + 1e-5)
                F[i, j], G[i, j] = -p.y, (N[T[t]] * w[:, None]).sum(0) / w.sum()
    P = np.array([v.co for v in me.vertices])
    _backen(me, np.c_[(P[:, 2] - zs[0]) / dx, (P[:, 0] - xs[0]) / dx], G, _tiefen(F, dx), F > 0)
    return me


def schlussstein(mat="stuck", art=0, tris=5000):
    """Schlussstein rund 0,36 x 0,52 x 0,17 m. art 0: Löwe, 1: Frauenkopf in der Muschel, 2: Akanthus, 3: Muschel mit Perlen.
    Ursprung: Mitte unten, Wandebene; deckt eine bis 0,07 tiefe Fasche ab."""
    if art > 1:
        return r_kartusche(art).netz(f"schlussstein_{art}_{mat}", mat, tris)
    k = _kopf("lion_head", .285, (0, .300), -.070, tris * 3 // 5, mat, -.03, zmin=.036) if art == 0 else \
        _kopf("marble_bust_01", .205, (.008, .335), -.055, tris // 2, mat, -.02, zmin=.175)
    return _vereint(f"schlussstein_{art}_{mat}", [r_kartusche(art).netz("k", mat, tris - len(k.polygons)), k])


# ---- 5 Eierstab --------------------------------------------------------------------------------------------------------
def eierstab(laenge, h=.07, mat="stuck"):
    """Eierstab mit Schale und Pfeil zwischen zwei Leisten, rund 54 Dreiecke je Ei. Ursprung: Mitte unten, Wandebene."""
    n = max(1, round(laenge / (h * .92)))
    p = laenge / n
    V, F, G = [], [], []                                               # G: glatt

    def flaeche(pts, tr, glatt=True):
        o = len(V)
        V.extend(pts)
        F.extend(tuple(i + o for i in t) for t in tr)
        G.extend([glatt] * len(tr))
    X, g, zm = laenge / 2, h * .16, h * .46
    prof = [(0, 0), (.20, 0), (.24, .05), (.20, .10), (.16, .11), (.16, .86), (.42, .90), (.50, .94), (.50, 1), (0, 1)]
    for (d0, z0), (d1, z1) in zip(prof, prof[1:]):                     # Grund mit Leisten oben und unten
        flaeche([(-X, -d0 * h, z0 * h), (X, -d0 * h, z0 * h), (X, -d1 * h, z1 * h), (-X, -d1 * h, z1 * h)], [(0, 1, 2), (0, 2, 3)], False)
    for s in (-1, 1):
        q = [(s * X, -d * h, z * h) for d, z in prof]
        flaeche(q, [(0, i, i + 1)[::s] for i in range(1, len(q) - 1)], False)
    r = np.random.default_rng(int(laenge * 1000))
    for i in range(n):
        cx = -X + (i + .5) * p
        k = 1 + .04 * r.uniform(-1, 1)
        w = [math.tau * (j + .5) / 8 for j in range(8)]
        ei = lambda f, d: [(cx + f * k * p * .27 * math.cos(a) * (1 - .10 * math.sin(a)) ** -1, -d, zm + h * .02 + f * h * .34 * math.sin(a)) for a in w]
        flaeche(ei(1, g * .9) + ei(.72, h * .43) + [(cx, -h * .54 * k, zm + h * .05)],
                [t for j in range(8) for t in ((j, (j + 1) % 8, 8 + (j + 1) % 8), (j, 8 + (j + 1) % 8, 8 + j), (8 + j, 8 + (j + 1) % 8, 16))])
        s = [math.radians(a) for a in (28, -12, -52, -90, -128, -168, -208)]
        ring = lambda f, d: [(cx + p * f * math.cos(a), -d, zm + h * (.02 if f < .44 else .01) + h * .42 * f / .41 * math.sin(a)) for a in s]
        flaeche(ring(.33, g * .9) + ring(.395, h * .36) + ring(.455, g * .9),
                [t for m in (0, 7) for j in range(6) for t in ((m + j + 7, m + j + 1, m + j), (m + j + 7, m + j + 8, m + j + 1))])
        if i:                                                          # Pfeil in der Fuge
            x = cx - p / 2
            flaeche([(x - h * .065, -g * .9, h * .80), (x + h * .065, -g * .9, h * .80), (x, -h * .38, h * .74), (x, -g * .9, h * .13)],
                    [(0, 2, 1), (0, 3, 2), (1, 2, 3)], False)
    me = _mesh(f"eierstab_{laenge}x{h}_{mat}", V, F)
    me.polygons.foreach_set("use_smooth", G)
    me.uv_layers.new(name="UVMap").data.foreach_set("uv", [c for l in me.loops for c in (V[l.vertex_index][0], V[l.vertex_index][2] - V[l.vertex_index][1])])
    me.materials.append(bpy.data.materials.get(mat) or bpy.data.materials.new(mat))
    return me


# ---- 6 Erkerkonsole ------------------------------------------------------------------------------------------------------
def erkerkonsole(P=((-1.45, 0.0), (-.95, -.80), (.95, -.80), (1.45, 0.0)), hoehe=.92, mat="stuck", tris=9000):
    """Geschwungene Konsole unter dem Erker mit Akanthusblättern und Zapfen. P: Grundriss wie in bay().
    Ursprung wie P (Mitte der Wandseite, y = 0), Oberkante z = 0, reicht bis z = -hoehe."""
    P = np.asarray(P, float)
    a, d = np.abs(P[:, 0]).max(), -P[:, 1].min()
    eck = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]
    L, dx = eck[-1], .0055
    w = np.linspace(0, math.pi, 400)
    E = np.c_[-a * np.sign(np.cos(w)) * np.abs(np.cos(w)) ** .85, -d * np.sin(w) ** .85]  # weiche Grundrissform
    es = np.r_[0, np.cumsum(np.hypot(*np.diff(E, axis=0).T))]
    H = hoehe
    zf = .125 / a                                                      # Zapfen: halbe Breite als Anteil
    prof = np.array([(.98, 0), (1.045, 0), (1.05, -.03), (1.03, -.052), (.985, -.058), (.965, -.075), (.975, -.10), (.985, -.13), (.97, -.19),
                     (.915, -.28), (.80, -.38), (.64, -.47), (.47, -.55), (.33, -.62), (.22, -.68), (.15, -.72), (.105, -.745), (zf * .8, -.755),
                     (zf * .75, -.765), (zf * .98, -.80), (zf * .95, -.86), (zf * .66, -.94), (zf * .25, -.99), (.004, -1.0)])
    prof[1:, 1] *= np.where(prof[1:, 1] > -.14, 1 / H, 1)              # Deckprofil in echten Metern
    f, z = prof[:, 0], prof[:, 1] * H
    lauf = np.r_[0, np.cumsum(np.hypot(np.diff(f) * d, np.diff(z)))]
    S = lauf[-1]
    R = Relief(-L / 2, -S, L / 2, 0, dx, 5, .006)
    s, u = np.clip(-R.zs, 0, S), np.clip(R.xs + L / 2, 0, L)
    fs, zs = weich(np.interp(s, lauf, f)[:, None], 1.2)[:, 0], weich(np.interp(s, lauf, z)[:, None], 1.2)[:, 0]
    A = np.c_[np.interp(u, eck, P[:, 0]), np.interp(u, eck, P[:, 1])]
    B = np.c_[np.interp(u / L, es / es[-1], E[:, 0]), np.interp(u / L, es / es[-1], E[:, 1])]
    q = np.clip((s - .06) / (.42 * S), 0, 1)
    q = (q * q * (3 - 2 * q))[:, None]
    # unten wird der flache Grundriss zum Halbkreis: Tiefe schrumpft langsamer als Breite
    fy = fs + (np.minimum(fs * a / d, 1.05) - fs) * np.clip((s / S - .35) / .4, 0, 1)
    X, Y = (A[:, 0] * (1 - q) + B[:, 0] * q) * fs[:, None], (A[:, 1] * (1 - q) + B[:, 1] * q) * fy[:, None] + .01
    Z = np.repeat(zs[:, None], len(u), 1)
    # Blätter im abgewickelten Feld; nach unten laufen sie mit dem Körper zusammen
    zu, zo = -np.interp(-.75 * H, z[::-1], lauf[::-1]), -.115
    R.H[:] = 0
    m = 7
    t = L / m
    ob = zo - (zo - zu) * .56                                          # hier sitzen die Blätter auf, darunter Pfeifen
    for i in range(2 * m):
        x = -L / 2 + (i + .5) * t / 2
        R.strang([(x, zu - .01), (x, (zu + ob) / 2), (x, ob + .05)], [t * .225, t * .235, t * .225], [.035, .045, .045], .006, kerbe=0, n=20)
    for i in range(m + 1):                                             # glatte Zungen hinter den Blättern
        x = -L / 2 + i * t
        R.blatt([(x, ob - .05), (x, (ob + zo) / 2), (x + .006 * R.z(), zo - .035)], t * .30, .050, .012, kerbe=.3, welle=.02, spitz=.03)
    for i in range(m):                                                 # Akanthusblätter, Spitzen rollen nach vorn
        x = -L / 2 + (i + .5) * t
        gr = 1 - .04 * abs(i - (m - 1) / 2)
        R.akanthus([(x, ob - .07), (x + .012 * R.z(), (ob + zo) / 2 - .03), (x + .02 * R.z(), zo - .10 + .05 * (gr - 1))], t * .44 * gr, .058, 4, .030,
                   kerbe=.5, kopf=1.6)
    eng = np.clip(1.5 * fs, 0, 1)[:, None]
    rel = np.maximum(R.flaeche(1.0), 0) * eng
    zapf = np.clip((s - np.interp(.765 * H, -z, lauf)) / .02, 0, 1)[:, None]          # Schuppen des Zapfens
    v = (s[:, None] / .036), (u / L * 11)[None, :]
    rel = rel * (1 - zapf) + zapf * .017 * np.clip(fs / zf * 1.4, 0, 1)[:, None] * np.abs(np.sin(math.pi * (v[1] + v[0]) / 2) * np.sin(math.pi * (v[1] - v[0]) / 2)) ** .7
    V = np.dstack([X, Y, Z])
    n = np.cross(np.gradient(V, axis=1), np.gradient(V, axis=0))
    n = -n / np.maximum(np.linalg.norm(n, axis=2), 1e-12)[..., None]
    n = np.dstack([weich(n[..., i], 4) for i in range(3)])
    if n[len(s) // 3, len(u) // 2, 1] > 0:
        n = -n
    V = V + n * rel[..., None]
    n = np.cross(np.gradient(V, axis=1), np.gradient(V, axis=0))
    if n[len(s) // 3, len(u) // 2, 1] > 0:
        n = -n
    k, l = V.shape[:2]
    e = (np.arange(k - 1)[:, None] * l + np.arange(l - 1)).ravel()
    T = np.vstack([np.c_[e, e + 1, e + l + 1], np.c_[e, e + l + 1, e + l]])
    bog = np.cumsum(np.r_[np.zeros((1, k)), np.hypot(np.diff(X, axis=1), np.diff(Y, axis=1)).T], 0).T
    n = n / np.maximum(np.linalg.norm(n, axis=2), 1e-12)[..., None]
    # Rasterplatz läuft als "UV" mit, danach echte Meter-UV daraus
    I, J = np.mgrid[0:k, 0:l].astype(float)
    me = _fertig(f"erkerkonsole_{L:.2f}x{hoehe}_{mat}", V.reshape(-1, 3), T, n.reshape(-1, 3) + 1e-12, mat, tris, np.c_[I.ravel(), J.ravel()])
    ij = np.zeros((len(me.vertices), 2))
    lay = me.uv_layers["UVMap"].data
    for q, c in zip(me.loops, lay):
        ij[q.vertex_index] = c.uv
    um = np.dstack([bog - bog[:, -1:] / 2, np.repeat(-s[:, None], l, 1)])
    for q, c in zip(me.loops, lay):
        i, j = ij[q.vertex_index]
        c.uv = [float(_bi(um[..., e], np.array([i]), np.array([j]))[0]) for e in (0, 1)]
    _backen(me, ij, n, _tiefen(rel, dx), np.ones((k, l), bool))
    return me
