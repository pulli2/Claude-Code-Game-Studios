"""Baukasten für Straßen, Brücken und Unterführungen (numpy, scipy, shapely; Dreiecke über Blenders mathutils).

Maße in Metern, x nach Osten, y nach Norden, z nach oben; Versatz quer zur Straße: positiv = links in Laufrichtung.
Eine Straße ist eine `Achse` (Geraden und Bögen, Höhen mit Ausrundung) und ein Streifen [rechts, links] darum.
`Gruppe` verschmilzt alle Straßen einer Ebene zu einer lückenlosen Fläche mit ausgerundeten Ecken, `Gelaende` schließt daran an.
"""
import json
import math
import struct

import bpy  # noqa: F401  stellt mathutils bereit
import numpy as np
import shapely
from mathutils.geometry import delaunay_2d_cdt
from scipy.spatial import cKDTree
from shapely.geometry import LineString, MultiPolygon, Polygon
from shapely.ops import linemerge, unary_union


def unit(v):
    return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-9)


def stufe(a, b, x):
    t = np.clip((np.asarray(x, float) - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def rauschen(p, seed=0):
    """Weiches Wertrauschen, 0..1, Wellenlänge 1."""
    p = np.asarray(p, float)
    i = np.floor(p).astype(np.int64)
    f = p - i
    f = f * f * (3 - 2 * f)

    def h(a, b):
        n = (a * 374761393 + b * 668265263 + seed * 1442695041) & 0xFFFFFFFF
        n = ((n ^ (n >> 13)) * 1274126177) & 0xFFFFFFFF
        return ((n ^ (n >> 16)) & 0xFFFF) / 65535.0
    x, y = i[..., 0], i[..., 1]
    u, w = f[..., 0], f[..., 1]
    return (h(x, y) * (1 - u) + h(x + 1, y) * u) * (1 - w) + (h(x, y + 1) * (1 - u) + h(x + 1, y + 1) * u) * w


# --- Netze ------------------------------------------------------------------------------------------
class Netz:
    """Dreiecke je Material. UVs in Metern; Farbe als Zusatzwerte für die Shader."""

    def __init__(self):
        self.teile = {}

    def add(self, mat, v, f, n=None, uv=None, c=None):
        v, f = np.asarray(v, float).reshape(-1, 3), np.asarray(f, int).reshape(-1, 3)
        if not len(f):
            return
        if n is None:  # flach: jede Fläche eigene Ecken
            v = v[f].reshape(-1, 3)
            uv = uv[f].reshape(-1, 2) if uv is not None else None
            c = c[f].reshape(-1, 4) if c is not None else None
            t = v.reshape(-1, 3, 3)
            n = np.repeat(unit(np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0])), 3, 0)
            f = np.arange(len(v)).reshape(-1, 3)
        if uv is None:
            uv = wuerfel_uv(v, n)
        if c is None:
            c = np.ones((len(v), 4))
        self.teile.setdefault(mat, []).append((v, np.asarray(n, float), np.asarray(uv, float), np.asarray(c, float), f))

    def nimm(self, other, M=None):
        for mat, ps in other.teile.items():
            for v, n, uv, c, f in ps:
                if M is not None:
                    v = v @ M[:3, :3].T + M[:3, 3]
                    n = unit(n @ M[:3, :3].T)
                    if np.linalg.det(M[:3, :3]) < 0:  # gespiegelt: Umlaufsinn mitdrehen, sonst zeigt Godot die Rückseite
                        f = f[:, ::-1]
                self.teile.setdefault(mat, []).append((v, n, uv, c, f))

    def daten(self, mat):
        ps, o, out = self.teile[mat], 0, [[], [], [], [], []]
        for v, n, uv, c, f in ps:
            for a, b in zip(out, (v, n, uv, c, f + o)):
                a.append(b)
            o += len(v)
        return [np.concatenate(a) for a in out]

    # Grundformen ---------------------------------------------------------------------------------
    def kasten(self, a, b, mat, fase=0.0, M=None):
        """Quader von a bis b, auf Wunsch mit gebrochenen Kanten."""
        a, b = np.minimum(a, b).astype(float), np.maximum(a, b).astype(float)
        m, h = (a + b) / 2, (b - a) / 2
        fase = min(fase, h.min() * 0.9)
        v, f, i = [], [], 0
        for ax in range(3):
            u, w = (ax + 1) % 3, (ax + 2) % 3
            for s in (1, -1):
                q = []
                for p, r in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
                    e = np.zeros(3)
                    e[ax], e[u], e[w] = s * h[ax], p * (h[u] - fase), r * (h[w] - fase)
                    q.append(e)
                v += q if s > 0 else q[::-1]
                f += [(i, i + 1, i + 2), (i, i + 2, i + 3)]
                i += 4
        if fase > 0:
            for ax in range(3):  # Kanten längs ax
                u, w = (ax + 1) % 3, (ax + 2) % 3
                for p in (1, -1):
                    for r in (1, -1):
                        q = []
                        for z, k in ((-1, 0), (1, 0), (1, 1), (-1, 1)):
                            e = np.zeros(3)
                            e[ax] = z * (h[ax] - fase)
                            e[u] = p * (h[u] - (fase if k else 0))
                            e[w] = r * (h[w] - (0 if k else fase))
                            q.append(e)
                        if np.dot(np.cross(q[1] - q[0], q[2] - q[0]), q[0] + q[2]) < 0:
                            q = q[::-1]
                        v += q
                        f += [(i, i + 1, i + 2), (i, i + 2, i + 3)]
                        i += 4
            for sx in (1, -1):
                for sy in (1, -1):
                    for sz in (1, -1):
                        s = np.array([sx, sy, sz])
                        q = [s * (h - fase + fase * np.eye(3)[k]) for k in range(3)]
                        if sx * sy * sz < 0:
                            q = q[::-1]
                        v += q
                        f += [(i, i + 1, i + 2)]
                        i += 3
        v = np.array(v) + m
        if M is not None:
            t = Netz()
            t.add(mat, v, f)
            self.nimm(t, M)
        else:
            self.add(mat, v, f)

    def zug(self, ringe, mat, zu=False, glatt=False, deckel=False, u0=0.0, c=None, mats=None):
        """Zieht ein Profil durch die Ringe (n, k, 3). Außen liegt links der Profilrichtung (Versatz nach rechts, z nach oben gezeichnet).
        Längs weiche, quer harte Normalen (glatt=True: auch quer weich). c: Farben (n, k, 4) oder (4,)."""
        R = np.asarray(ringe, float)
        if zu:
            R = np.concatenate([R, R[:, :1]], 1)
        n, k = R.shape[:2]
        if n < 2:
            return
        lang = u0 + np.r_[0, np.cumsum(np.linalg.norm(np.diff(R.mean(1), axis=0), axis=1))]
        quer = np.r_[0, np.cumsum(np.linalg.norm(np.diff(R, axis=1), axis=2).mean(0))]
        al = np.gradient(R, axis=0) if n > 2 else np.repeat(np.diff(R, axis=0), 2, 0)
        seg = np.diff(R, axis=1)
        nn = unit(np.cross((al[:, :-1] + al[:, 1:]) / 2, seg))  # (n, k-1, 3)
        if glatt:
            e = np.zeros((n, k, 3))
            e[:, :-1] += nn
            e[:, 1:] += nn
            if zu:
                e[:, 0] = e[:, -1] = e[:, 0] + e[:, -1]
            e = unit(e)
        idx = np.arange(n - 1)[:, None] * 2
        tri = np.concatenate([np.c_[idx, idx + 2, idx + 3], np.c_[idx, idx + 3, idx + 1]])
        for j in range(k - 1):
            if quer[j + 1] - quer[j] < 1e-6:
                continue
            v = R[:, j:j + 2].reshape(-1, 3)
            N = e[:, j:j + 2].reshape(-1, 3) if glatt else np.repeat(nn[:, j], 2, 0)
            uv = np.stack([np.repeat(lang, 2), -np.tile(quer[j:j + 2], n)], 1)
            cc = None
            if c is not None:
                q = np.asarray(c, float)
                if q.ndim == 1:
                    cc = np.tile(q, (2 * n, 1))
                else:
                    q = np.concatenate([q, q[:, :1]], 1) if zu else q
                    cc = q[:, j:j + 2].reshape(-1, 4)
            self.add(mats[j] if mats else mat, v, tri, N, uv, cc)
        if deckel:
            for r, s in ((R[0], -1), (R[-1], 1)):
                self.vieleck(r[:-1] if zu else r, mat, unit((R[-1] - R[-2] if s > 0 else R[0] - R[1]).mean(0)))

    def vieleck(self, p, mat, n):
        """Ebenes Vieleck im Raum mit gewünschter Normalenrichtung."""
        p = np.asarray(p, float)
        n = unit(np.asarray(n, float))
        u = unit(np.cross(n, [0, 0, 1]) if abs(n[2]) < 0.9 else np.array([1.0, 0, 0]))
        w = np.cross(n, u)
        q = np.c_[p @ u, p @ w]
        g = Polygon(q)
        if not g.is_valid or g.area < 1e-7:
            return
        v2, tr = dreiecke(g)
        o = p[0] - u * q[0, 0] - w * q[0, 1]
        v = o + v2[:, :1] * u + v2[:, 1:2] * w
        self.add(mat, v, tr, np.tile(n, (len(v), 1)))

    def platte(self, poly, d0, d1, mat, M, rand=None):
        """Platte aus einem ebenen Umriss (shapely), Dicke von d0 bis d1 entlang der lokalen z-Achse, danach mit M in den Raum."""
        t = Netz()
        for g in (poly.geoms if hasattr(poly, "geoms") else [poly]):
            v2, tr = dreiecke(g)
            for d, s in ((d1, 1), (d0, -1)):
                v = np.c_[v2, np.full(len(v2), d)]
                t.add(mat, v, tr if s > 0 else tr[:, ::-1], np.tile([0, 0, s], (len(v), 1)), v2)
            for ring in [g.exterior] + list(g.interiors):
                q = np.array(ring.coords)
                if ring.is_ccw != (ring is g.exterior):
                    q = q[::-1]
                a = np.stack([np.c_[q, np.full(len(q), d0)], np.c_[q, np.full(len(q), d1)]], 1)
                t.add(rand or mat, a.reshape(-1, 3), np.concatenate([np.c_[i, i + 2, i + 3] for i in [np.arange(len(q) - 1) * 2]] + [np.c_[i, i + 3, i + 1] for i in [np.arange(len(q) - 1) * 2]]))
        self.nimm(t, M)

    def rohr(self, pfad, r, mat, n=12, deckel=True, r1=None):
        """Rundrohr entlang eines Punktzugs, Radius r (bis r1)."""
        P = np.asarray(pfad, float)
        T = unit(np.gradient(P, axis=0) if len(P) > 2 else np.repeat(np.diff(P, axis=0), 2, 0))
        ref = np.array([0, 0, 1.0]) if abs(T[0, 2]) < 0.9 else np.array([1.0, 0, 0])
        U = unit(np.cross(ref, T))
        W = np.cross(T, U)
        rr = np.linspace(r, r if r1 is None else r1, len(P))[:, None, None]
        a = -np.arange(n) * 2 * np.pi / n
        ring = P[:, None] + rr * (np.cos(a)[None, :, None] * U[:, None] + np.sin(a)[None, :, None] * W[:, None])
        self.zug(ring, mat, zu=True, glatt=True, deckel=deckel)


def wuerfel_uv(v, n):
    a = np.abs(n)
    ax = np.where(a[:, 2] > 0.7, 2, np.where(a[:, 0] > a[:, 1], 0, 1))
    return np.where(ax[:, None] == 2, v[:, :2], np.where(ax[:, None] == 0, np.c_[v[:, 1], -v[:, 2]], np.c_[v[:, 0], -v[:, 2]]))


def dreiecke(poly, innen=None, linien=(), eps=1e-5):
    """Delaunay-Dreiecke einer Fläche mit festen Rändern und zusätzlichen Innenpunkten. Gibt (Punkte, Dreiecke) zurück."""
    pts, kanten = [], []
    for g in (poly.geoms if hasattr(poly, "geoms") else [poly]):
        for ring in [g.exterior] + list(g.interiors):
            q = np.array(ring.coords)[:-1, :2]
            o = len(pts)
            pts += q.tolist()
            kanten += [(o + i, o + (i + 1) % len(q)) for i in range(len(q))]
    for l in linien:
        q = np.array(l)
        o = len(pts)
        pts += q.tolist()
        kanten += [(o + i, o + i + 1) for i in range(len(q) - 1)]
    if innen is not None and len(innen):
        pts += np.asarray(innen)[:, :2].tolist()
    v, _, f = delaunay_2d_cdt(pts, kanten, [], 0, eps)[:3]
    v, f = np.array([tuple(p) for p in v]), np.array(f)
    c = v[f].mean(1)
    f = f[shapely.contains_xy(poly, c[:, 0], c[:, 1])]
    a = v[f]
    e, g = a[:, 1] - a[:, 0], a[:, 2] - a[:, 0]
    w = e[:, 0] * g[:, 1] - e[:, 1] * g[:, 0]
    f = f[np.abs(w) > 1e-7]
    w = w[np.abs(w) > 1e-7]
    f[w < 0] = f[w < 0][:, ::-1]
    return v, f


def ecknormalen(v, f):
    n = np.zeros_like(v)
    t = v[f]
    fn = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0])
    for k in range(3):
        np.add.at(n, f[:, k], fn)
    return unit(n)


def lage(p, winkel=0.0, kipp=0.0, roll=0.0, skala=1.0):
    """4x4-Matrix: lokal x nach rechts, y nach vorn, z nach oben; winkel um z im Bogenmaß."""
    c, s = math.cos(winkel), math.sin(winkel)
    A = np.array([[c, -s, 0], [s, c, 0], [0, 0, 1.0]])
    c, s = math.cos(kipp), math.sin(kipp)
    A = A @ np.array([[1.0, 0, 0], [0, c, -s], [0, s, c]])
    c, s = math.cos(roll), math.sin(roll)
    A = A @ np.array([[c, 0, s], [0, 1.0, 0], [-s, 0, c]])
    M = np.eye(4)
    M[:3, :3] = A * skala
    M[:3, 3] = p
    return M


# --- Achse --------------------------------------------------------------------------------------------
class Achse:
    """Linienführung aus Eckpunkten mit Bogenradien. hoehen: [(Station, z)], Knicke über `rund` Meter ausgerundet."""

    def __init__(self, punkte, radien=0, hoehen=((0, 0),), rund=60.0, ds=5.0):
        P = [np.array(p, float) for p in punkte]
        R = [radien] * len(P) if np.isscalar(radien) else list(radien)
        pts = [P[0]]
        for i in range(1, len(P) - 1):
            a, b = unit(P[i] - P[i - 1]), unit(P[i + 1] - P[i])
            w = math.atan2(a[0] * b[1] - a[1] * b[0], a @ b)
            if R[i] <= 0 or abs(w) < 1e-4:
                pts.append(P[i])
                continue
            t = R[i] * math.tan(abs(w) / 2)
            assert t < np.linalg.norm(P[i] - P[i - 1]) and t < np.linalg.norm(P[i + 1] - P[i]), ("Bogen zu lang", i, t)
            m = P[i] - a * t + np.array([-a[1], a[0]]) * math.copysign(R[i], w)
            r0 = P[i] - a * t - m
            for q in np.linspace(0, w, max(int(abs(w) * R[i] / 2), 4)):
                pts.append(m + np.array([r0[0] * math.cos(q) - r0[1] * math.sin(q), r0[0] * math.sin(q) + r0[1] * math.cos(q)]))
        pts = np.array(pts + [P[-1]])
        d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(pts, axis=0), axis=1))]
        k = np.r_[True, np.diff(d) > 1e-6]
        pts, d = pts[k], d[k]
        self.L = d[-1]
        self.s = np.linspace(0, self.L, int(self.L / 0.5) + 2)
        self.p = np.c_[np.interp(self.s, d, pts[:, 0]), np.interp(self.s, d, pts[:, 1])]
        T = np.gradient(self.p, axis=0)
        for _ in range(3):
            T[1:-1] = (T[:-2] + T[1:-1] + T[2:]) / 3
        self.t = unit(T)
        self.baum = cKDTree(self.p)
        self.ds = ds
        self.reihen = np.linspace(0, self.L, max(int(self.L / ds), 1) + 1)
        self.setze_hoehen(hoehen, rund)

    def setze_hoehen(self, hoehen, rund=60.0):
        h = sorted(hoehen)
        s = np.arange(-rund, self.L + rund + 1, 1.0)
        z = np.interp(s, [q[0] for q in h], [q[1] for q in h])
        if rund > 1:
            n = int(rund) | 1
            z = np.convolve(np.pad(z, n // 2, "edge"), np.ones(n) / n, "valid")
        self._hs, self._hz = s, z
        return self

    def mit(self, *stationen):
        """Zusätzliche Querreihen, zum Beispiel an Brückenenden; Nachbarn dichter als 1,2 m entfallen."""
        r = self.reihen
        for s in stationen:
            r = r[(np.abs(r - s) > 1.2) | (r < 0.01) | (r > self.L - 0.01)]
            r = np.sort(np.r_[r, s])
        self.reihen = r
        return self

    def z(self, s):
        r = self.reihen  # linear zwischen den Querreihen, damit Fahrbahnnetz und Aufbauten genau passen
        return np.interp(s, r, np.interp(r, self._hs, self._hz))

    def xy(self, s, off=0.0):
        s = np.asarray(s, float)
        p = np.stack([np.interp(s, self.s, self.p[:, k]) for k in (0, 1)], -1)
        t = self.richtung(s)
        return p + np.stack([-t[..., 1], t[..., 0]], -1) * np.asarray(off, float)[..., None]

    def richtung(self, s):
        return unit(np.stack([np.interp(s, self.s, self.t[:, k]) for k in (0, 1)], -1))

    def bei(self, s, off=0.0, dz=0.0):
        s = np.asarray(s, float)
        q = self.xy(s, off)
        return np.concatenate([q, np.broadcast_to(self.z(s) + dz, q.shape[:-1])[..., None]], -1)

    def winkel(self, s):
        t = self.richtung(s)
        return np.arctan2(t[..., 1], t[..., 0])

    def lot(self, P):
        """Station und Versatz der Punkte zur Achse, dazu der Abstand über die Enden hinaus."""
        P = np.asarray(P, float)[..., :2]
        i = self.baum.query(P)[1]
        d, t = P - self.p[i], self.t[i]
        along = (d * t).sum(-1)
        s = self.s[i] + along
        return np.clip(s, 0, self.L), t[..., 0] * d[..., 1] - t[..., 1] * d[..., 0], np.maximum(0, np.maximum(-s, s - self.L))

    def s_bei(self, x, y):
        return float(self.lot(np.array([x, y]))[0])

    def zwischen(self, s0, s1, schritt=None):
        """Stationen von s0 bis s1 mit allen Querreihen dazwischen."""
        r = self.reihen[(self.reihen > s0 + 0.05) & (self.reihen < s1 - 0.05)]
        s = np.r_[s0, r, s1]
        if schritt:
            s = np.concatenate([np.linspace(a, b, max(int(np.ceil((b - a) / schritt)), 1) + 1)[:-1] for a, b in zip(s[:-1], s[1:])] + [[s1]])
        return s

    def ringe(self, s, profil):
        """Querschnitt [(Versatz, dz), …] an allen Stationen; Werte dürfen je Station verschieden sein."""
        s = np.asarray(s, float)
        return np.stack([self.bei(s, np.broadcast_to(o, s.shape), np.broadcast_to(d, s.shape)) for o, d in profil], 1)


class Strasse:
    """Streifen [rechts(s), links(s)] einer Achse. spuren: Versatz der Spurmitten (für Fahrspuren), alter 0 neu … 1 alt."""

    def __init__(self, name, achse, rechts, links, spuren=(), alter=0.0, rang=0, s0=0.0, s1=None, verschliff=6.0):
        self.name, self.achse, self.spuren, self.alter, self.rang, self.verschliff = name, achse, spuren, alter, rang, verschliff
        self.s0, self.s1 = s0, achse.L if s1 is None else s1
        f = lambda q: (lambda s: np.full(np.shape(s), float(q))) if np.isscalar(q) else (lambda s: np.interp(s, [a for a, _ in q], [b for _, b in q]))
        self.a, self.b = f(rechts), f(links)

    def streifen(self, s0=None, s1=None, a=None, b=None):
        s = self.achse.zwischen(self.s0 if s0 is None else s0, self.s1 if s1 is None else s1)
        a = self.a(s) if a is None else a(s) if callable(a) else np.full(len(s), a)
        b = self.b(s) if b is None else b(s) if callable(b) else np.full(len(s), b)
        return Polygon(np.r_[self.achse.xy(s, a), self.achse.xy(s, b)[::-1]]).buffer(0)

    def aussen(self, P):
        """Station, Versatz und Abstand außerhalb des Streifens."""
        s, o, e = self.achse.lot(P)
        e = e + np.maximum(0, np.maximum(self.s0 - s, s - self.s1))
        d = np.maximum(0, np.maximum(self.a(s) - o, o - self.b(s)))
        return s, o, np.hypot(d, e)


# --- Fahrbahnfläche ---------------------------------------------------------------------------------------
class Gruppe:
    """Alle Straßen einer Ebene als eine Fläche. ecke: Radius der Ausrundung an Einmündungen, ohne: ausgesparte Inseln."""

    def __init__(self, strassen, ecke=0.5, zusatz=(), ohne=None):
        self.strassen = sorted(strassen, key=lambda q: q.rang)
        p = unary_union([q.streifen() for q in strassen] + list(zusatz))
        p = p.buffer(ecke, quad_segs=10).buffer(-ecke, quad_segs=10) if ecke else p
        p = p.difference(ohne) if ohne is not None else p
        self.flaeche = shapely.segmentize(shapely.simplify(p, 0.004), 4.0)  # Randpunkte, damit die Kante der Höhe folgt
        self.v = None

    def hoehe(self, P):
        """Höhe aus den Achsen; höherer Rang bestimmt, daneben wird über `verschliff` Meter übergeblendet."""
        P = np.asarray(P, float)
        z, naechst = np.zeros(len(P)), np.full(len(P), 1e9)
        for q in self.strassen:
            s, _, d = q.aussen(P)
            zz = q.achse.z(s)
            w = 1 - stufe(0, q.verschliff, d)
            frei = naechst > 1e8
            besser = d < naechst  # noch keine Straße in der Nähe: nächste bestimmt
            w = np.where((naechst > q.verschliff) & besser, 1.0, w)
            w[frei] = 1.0
            z = z * (1 - w) + zz * w
            naechst = np.minimum(naechst, d)
        return z

    def netz(self):
        innen, werte = [], []
        rand = self.flaeche.boundary
        for i, q in enumerate(self.strassen):
            s = q.achse.zwischen(q.s0, q.s1)
            quer = [(-99.0, 0.0), (99.0, 0.0)]
            for c in q.spuren:
                quer += [(c - 1.55, 0.0), (c - 0.92, 1.0), (c, 0.18), (c + 0.92, 1.0), (c + 1.55, 0.0)]
            for o, w in quer:
                oo = np.clip(np.full(len(s), o), q.a(s) + 0.45, q.b(s) - 0.45)
                if abs(o) < 90:
                    ok = (o > q.a(s) + 0.5) & (o < q.b(s) - 0.5)
                else:
                    ok = np.ones(len(s), bool)
                p = q.achse.xy(s, oo)
                for hoch in self.strassen[i + 1:]:
                    ok &= hoch.aussen(p)[2] > 0.6
                innen.append(p[ok])
                werte.append(np.full(ok.sum(), w))
        P, W = np.concatenate(innen), np.concatenate(werte)
        # Einmündungen: wo mehr als eine Straße in der Nähe ist, feines Raster
        nah = [q.streifen().buffer(q.verschliff) for q in self.strassen]
        for i in range(len(nah)):
            for j in range(i):
                k = nah[i].intersection(nah[j]).intersection(self.flaeche)
                if k.area < 1:
                    continue
                x0, y0, x1, y1 = k.bounds
                g = np.stack(np.meshgrid(np.arange(x0, x1, 1.5), np.arange(y0, y1, 1.5)), -1).reshape(-1, 2)
                g = g[shapely.contains_xy(k, g[:, 0], g[:, 1])]
                if len(g) and len(P):
                    g = g[cKDTree(P).query(g)[0] > 0.8]
                P, W = np.r_[P, g], np.r_[W, np.full(len(g), 0.3)]
        d = shapely.distance(shapely.points(P), rand)
        k = (d > 0.3) & shapely.contains_xy(self.flaeche, P[:, 0], P[:, 1])
        P, W = P[k], W[k]
        v, f = dreiecke(self.flaeche, P)
        self.v = np.c_[v, self.hoehe(v)]
        self.f = f
        c = np.zeros((len(v), 4))
        dd, ii = cKDTree(P).query(v)
        c[:, 0] = np.where(dd < 0.01, W[ii], 0)
        alt, best = np.zeros(len(v)), np.full(len(v), 1e9)
        for q in self.strassen:
            e = q.aussen(v)[2]
            t = 1 - stufe(0, 1.0, e)
            alt = np.where(best > 1e8, q.alter, alt * (1 - t) + q.alter * t)
            best = np.minimum(best, e)
        c[:, 1] = alt
        c[:, 2] = 1 - stufe(0.0, 0.42, shapely.distance(shapely.points(v), rand))
        c[:, 3] = 1
        self.c = c
        self.baum = shapely.STRtree(shapely.polygons(v[f]))
        return self

    def z(self, P):
        """Genaue Höhe auf dem Fahrbahnnetz; außerhalb über die Achsen."""
        P = np.asarray(P, float).reshape(-1, np.shape(P)[-1])[:, :2]
        z = self.hoehe(P)
        i, t = self.baum.query(shapely.points(P), predicate="intersects")
        a, b, c = (self.v[self.f[t, k]] for k in range(3))
        p = P[i]
        d = (b[:, 0] - a[:, 0]) * (c[:, 1] - a[:, 1]) - (c[:, 0] - a[:, 0]) * (b[:, 1] - a[:, 1])
        u = ((p[:, 0] - a[:, 0]) * (c[:, 1] - a[:, 1]) - (c[:, 0] - a[:, 0]) * (p[:, 1] - a[:, 1])) / d
        w = ((b[:, 0] - a[:, 0]) * (p[:, 1] - a[:, 1]) - (p[:, 0] - a[:, 0]) * (b[:, 1] - a[:, 1])) / d
        z[i] = a[:, 2] + u * (b[:, 2] - a[:, 2]) + w * (c[:, 2] - a[:, 2])
        return z


HUB = 0.006  # Markierungen liegen so weit über dem Asphalt


def auflegen(netz, gruppe, poly, mat, hub=HUB, feld=1.2, c=None):
    """Legt eine ebene Form auf die Fahrbahn (Pfeile, Sperrflächen, Furten)."""
    for g in (poly.geoms if hasattr(poly, "geoms") else [poly]):
        if g.is_empty or g.area < 1e-4:
            continue
        g = g.segmentize(feld)
        x0, y0, x1, y1 = g.bounds
        r = np.stack(np.meshgrid(np.arange(x0, x1, feld), np.arange(y0, y1, feld)), -1).reshape(-1, 2)
        r = r[shapely.contains_xy(g.buffer(-0.2), r[:, 0], r[:, 1])]
        v, f = dreiecke(g, r)
        z = gruppe.z(v) + hub
        netz.add(mat, np.c_[v, z], f, np.tile([0, 0, 1.0], (len(v), 1)), v, None if c is None else np.tile(c, (len(v), 1)))


def linie(netz, gruppe, achse, off, breite, s0, s1, strich=None, luecke=0.0, mat="markierung", nur=None, hub=HUB, start=0.0):
    """Längsmarkierung, durchgezogen oder gestrichelt. nur: Fläche, auf der sie liegen darf."""
    a = s0 + start
    stuecke = []
    while a < s1 - 0.05:
        b = s1 if strich is None else min(a + strich, s1)
        stuecke.append((a, b))
        a = b + luecke
        if strich is None:
            break
    fo = off if callable(off) else (lambda s: np.full(np.shape(s), float(off)))
    for a, b in stuecke:
        s = achse.zwischen(a, b, 1.6)
        L, R = achse.xy(s, fo(s) + breite / 2), achse.xy(s, fo(s) - breite / 2)
        if nur is not None:
            ok = shapely.contains_xy(nur, L[:, 0], L[:, 1]) & shapely.contains_xy(nur, R[:, 0], R[:, 1])
        else:
            ok = np.ones(len(s), bool)
        P = np.stack([np.c_[R, gruppe.z(R) + hub], np.c_[L, gruppe.z(L) + hub]], 1)
        i0 = 0
        while i0 < len(s):  # zusammenhängende Abschnitte
            if not ok[i0]:
                i0 += 1
                continue
            i1 = i0
            while i1 + 1 < len(s) and ok[i1 + 1]:
                i1 += 1
            if i1 > i0:
                netz.zug(P[i0:i1 + 1], mat, u0=s[i0])
            i0 = i1 + 1


# --- Gelände ------------------------------------------------------------------------------------------------
class Gelaende:
    """Gelände mit Böschungen, das genau an die Ränder der Straßen anschließt."""

    def __init__(self, umriss, grund):
        self.umriss, self.grund = umriss, grund
        self.loecher, self.halt = [], []
        self.ueber = None  # Fläche über einem Tunnel: hier zählt nur der Grund, nicht die Straße darunter

    def loch(self, poly):
        self.loecher.append(poly)

    def rand(self, poly, hoehe, ohne=None, schritt=2.0):
        """Rand einer befestigten Fläche: Böschungen gehen von hier aus. ohne: Bereiche ohne Bindung (Brücken, Tröge)."""
        for g in (poly.geoms if hasattr(poly, "geoms") else [poly]):
            for ring in [g.exterior] + list(g.interiors):
                q = np.array(ring.segmentize(schritt).coords)[:, :2]
                if ohne is not None:
                    q = q[~shapely.intersects_xy(ohne, q[:, 0], q[:, 1])]
                if len(q):
                    self.halt.append(np.c_[q, hoehe(q)])

    def punkte(self, p):
        self.halt.append(np.asarray(p, float))

    def fertig(self):
        self.H = np.concatenate(self.halt)
        self.baum = cKDTree(self.H[:, :2])

    def hoehe(self, P, neigung=0.60, bankett=1.5):
        P = np.asarray(P, float)[:, :2]
        z = self.grund(P)
        d0 = self.baum.query(P)[0]
        nah = np.nonzero(d0 < 45)[0]
        feld = np.floor(P[nah] / 24).astype(int)
        _, k = np.unique(feld, axis=0, return_inverse=True)
        for i0 in np.split(nah[np.argsort(k.reshape(-1), kind="stable")], np.cumsum(np.bincount(k.reshape(-1)))[:-1]) if len(nah) else []:
            p = P[i0]
            h = self.H[self.baum.query_ball_point((p.min(0) + p.max(0)) / 2, 75)]
            d = np.linalg.norm(p[:, None] - h[None, :, :2], axis=2)
            fl = 0.02 + 0.05 * np.minimum(d, bankett)
            lo = (h[None, :, 2] - fl - neigung * np.maximum(0, d - bankett)).max(1)
            hi = (h[None, :, 2] - fl + neigung * np.maximum(0, d - bankett - 0.9)).min(1)
            t = np.exp(-np.abs(z[i0] - lo) / 0.35) * 0.18  # Kronen und Füße der Böschungen ausrunden
            z[i0] = np.minimum(np.maximum(z[i0], lo) + t * stufe(2, 6, d.min(1)), hi)
        if self.ueber is not None:
            k = shapely.intersects_xy(self.ueber, P[:, 0], P[:, 1])
            z[k] = self.grund(P[k])
        return z

    def netz(self, stufen=((14, 2.0), (38, 4.0), (140, 10.0), (1e9, 30.0)), linien=(), seed=3, fein=()):
        self.fertig()
        H = unary_union(self.loecher)
        F = self.umriss.difference(H)
        F = shapely.segmentize(shapely.simplify(F, 0.003), 4.0)
        r = np.random.default_rng(seed)
        x0, y0, x1, y1 = F.bounds
        pts, innen_d = [], 0.0
        for d1, k in stufen:
            g = np.stack(np.meshgrid(np.arange(x0, x1, k), np.arange(y0, y1, k)), -1).reshape(-1, 2)
            g = g + (r.random(g.shape) - 0.5) * k * 0.45
            d = self.baum.query(g)[0]
            d = np.minimum(d, 1e8)
            pts.append(g[(d >= innen_d) & (d < d1)])
            innen_d = d1
        for f_, k in fein:  # Flächen mit eigener Maschenweite
            shapely.prepare(f_)
            x0, y0, x1, y1 = f_.bounds
            g = np.stack(np.meshgrid(np.arange(x0, x1, k), np.arange(y0, y1, k)), -1).reshape(-1, 2)
            g = g + (r.random(g.shape) - 0.5) * k * 0.3
            pts.append(g[shapely.contains_xy(f_, g[:, 0], g[:, 1])])
        for o in (0.75, 1.55, 3.0):  # Bankett und Böschungskante
            b = H.buffer(o, quad_segs=4).boundary
            for l in (b.geoms if hasattr(b, "geoms") else [b]):
                pts.append(np.array(l.segmentize(2.0).coords)[:, :2])
        P = np.concatenate(pts)
        P = P[shapely.contains_xy(F, P[:, 0], P[:, 1])]
        P = P[shapely.distance(shapely.points(P), F.boundary) > 0.5]
        P = P[_ausduennen(P, 0.7 if len(fein) else 0.55)]
        v, f = dreiecke(F, P, linien)
        self.F, self.v, self.f = F, np.c_[v, self.hoehe(v)], f
        return self


def _ausduennen(P, d):
    k = np.ones(len(P), bool)
    for a, b in cKDTree(P).query_pairs(d, output_type="ndarray"):
        if k[a] and k[b]:
            k[b] = False
    return k


# --- glTF -----------------------------------------------------------------------------------------------------
def zellen(netz, name, k):
    """Teilt ein Netz in Kacheln der Kantenlänge k: [(Name, Netz)]."""
    out = {}
    for mat in netz.teile:
        v, n, uv, c, f = netz.daten(mat)
        m = np.floor(v[f].mean(1)[:, :2] / k).astype(int)
        for key in np.unique(m, axis=0):
            g = f[(m == key).all(1)]
            i, inv = np.unique(g, return_inverse=True)
            t = out.setdefault(tuple(key), Netz())
            t.teile.setdefault(mat, []).append((v[i], n[i], uv[i], c[i], inv.reshape(-1, 3)))
    return [("%s_%d_%d" % (name, a, b), t) for (a, b), t in sorted(out.items())]


def speichern(pfad, objekte):
    """objekte: [(Name, Netz)]. Höhe wird zur Y-Achse. Ecken werden zusammengefasst, damit Godot Detailstufen rechnen kann."""
    blob, views, accs, meshes, nodes, mats = bytearray(), [], [], [], [], []

    def put(a, ctype, kind, target, norm=False):
        blob.extend(b"\0" * (-len(blob) % 4))
        views.append(dict(buffer=0, byteOffset=len(blob), byteLength=a.nbytes, target=target))
        blob.extend(a.tobytes())
        q = dict(bufferView=len(views) - 1, componentType=ctype, count=len(a), type=kind)
        if norm:
            q["normalized"] = True
        if kind == "VEC3":
            q["min"], q["max"] = a.min(0).tolist(), a.max(0).tolist()
        accs.append(q)
        return len(accs) - 1

    flip = lambda q: np.ascontiguousarray(np.c_[q[:, 0], q[:, 2], -q[:, 1]], np.float32)
    for name, net in objekte:
        prims, ur = [], None
        for mat in net.teile:
            v, n, uv, c, f = net.daten(mat)
            if ur is None:
                ur = np.zeros(3) if name.startswith("vorlage_") else np.r_[np.round((v[:, :2].min(0) + v[:, :2].max(0)) / 2), 0.0]
            v = v - ur
            key = np.round(np.c_[v * 1000, n * 100, uv * 500, c * 100]).astype(np.int64)
            _, i, inv = np.unique(key, axis=0, return_index=True, return_inverse=True)
            v, n, uv, c, f = v[i], unit(n[i]), uv[i], c[i], inv.reshape(-1)[f]
            f = f[(f[:, 0] != f[:, 1]) & (f[:, 1] != f[:, 2]) & (f[:, 0] != f[:, 2])]
            if not len(f):
                continue
            if mat not in mats:
                mats.append(mat)
            prims.append(dict(attributes=dict(POSITION=put(flip(v), 5126, "VEC3", 34962), NORMAL=put(flip(n), 5126, "VEC3", 34962),
                                              TEXCOORD_0=put(uv.astype(np.float32), 5126, "VEC2", 34962),
                                              COLOR_0=put((np.clip(c, 0, 1) * 255).round().astype(np.uint8), 5121, "VEC4", 34962, True)),
                              indices=put(f.astype(np.uint32).reshape(-1), 5125, "SCALAR", 34963), material=mats.index(mat)))
        if prims:
            meshes.append(dict(name=name, primitives=prims))
            nodes.append(dict(name=name, mesh=len(meshes) - 1, translation=[float(ur[0]), float(ur[2]), float(-ur[1])]))
    j = dict(asset=dict(version="2.0", generator="strassenbau.py"), scene=0, scenes=[dict(nodes=list(range(len(nodes))))], nodes=nodes, meshes=meshes,
             materials=[dict(name=m) for m in mats], accessors=accs, bufferViews=views, buffers=[dict(byteLength=len(blob))])
    head = json.dumps(j, separators=(",", ":")).encode()
    head += b" " * (-len(head) % 4)
    blob += b"\0" * (-len(blob) % 4)
    with open(pfad, "wb") as f:
        f.write(struct.pack("<4sII", b"glTF", 2, 28 + len(head) + len(blob)) + struct.pack("<I4s", len(head), b"JSON") + head)
        f.write(struct.pack("<I4s", len(blob), b"BIN\0") + blob)
