"""Netzbaukasten für Flugzeuge (Blender-Python, Einheit Meter).

Anders als `kit.py` arbeitet dieses Modul mit gekrümmten Außenhäuten: Eine Haut ist eine Funktion (u, v) -> Raumpunkt.
`skin` schneidet Fenster, Türen und Lackkanten exakt hinein und legt die Normalen aus der Funktion selbst fest, damit die
Oberfläche trotz der Ausschnitte ohne Dellen spiegelt.
"""
import math
import os

import bpy
import numpy as np
from mathutils import Matrix, Vector
from mathutils.geometry import delaunay_2d_cdt

TAU = math.tau
HERE = os.path.dirname(os.path.abspath(__file__))


def pchip(xs, ys):
    """Glatte Kurve durch Stützpunkte ohne Überschwingen."""
    x, y = np.asarray(xs, float), np.asarray(ys, float)
    h, d = np.diff(x), np.diff(y) / np.diff(x)
    m = np.zeros_like(x)
    for i in range(1, len(x) - 1):
        if d[i - 1] * d[i] > 0:
            a, b = 2 * h[i] + h[i - 1], h[i] + 2 * h[i - 1]
            m[i] = (a + b) / (a / d[i - 1] + b / d[i])
    m[0], m[-1] = d[0], d[-1]

    def f(q):
        q = np.clip(np.asarray(q, float), x[0], x[-1])
        i = np.clip(np.searchsorted(x, q) - 1, 0, len(h) - 1)
        t = (q - x[i]) / h[i]
        return ((1 + 2 * t) * (1 - t) ** 2 * y[i] + t * (1 - t) ** 2 * h[i] * m[i] + t * t * (3 - 2 * t) * y[i + 1] + t * t * (t - 1) * h[i] * m[i + 1])
    return f


def inside(p, loops, wind=False):
    """Gerade-ungerade-Test für viele Punkte gegen einen oder mehrere Umrisse; wind: Umlaufzahl (Schrift mit Überlappungen)."""
    r = np.zeros(len(p), int if wind else bool)
    for l in loops:
        a = np.asarray(l, float)
        b = np.roll(a, -1, 0)
        for (x0, y0), (x1, y1) in zip(a, b):
            if y0 == y1:
                continue
            c = (p[:, 1] > min(y0, y1)) & (p[:, 1] <= max(y0, y1))
            c &= p[:, 0] < x0 + (p[:, 1] - y0) * (x1 - x0) / (y1 - y0)
            if wind:
                r += np.where(c, 1 if y1 > y0 else -1, 0)
            else:
                r ^= c
    return r != 0


def rrect(u0, v0, u1, v1, r, n=5):
    """Rechteck mit runden Ecken."""
    out = []
    for cx, cy, a in ((u1 - r, v1 - r, 0), (u0 + r, v1 - r, 90), (u0 + r, v0 + r, 180), (u1 - r, v0 + r, 270)):
        out += [(cx + r * math.cos(math.radians(a + 90 * i / n)), cy + r * math.sin(math.radians(a + 90 * i / n))) for i in range(n + 1)]
    return out


def rounded(poly, r, n=4):
    """Rundet die Ecken eines beliebigen Vielecks."""
    out = []
    P = [np.asarray(p, float) for p in poly]
    for i, p in enumerate(P):
        a, b = P[i - 1] - p, P[(i + 1) % len(P)] - p
        la, lb = np.linalg.norm(a), np.linalg.norm(b)
        q = min(r, la * .45, lb * .45)
        s, e = p + a / la * q, p + b / lb * q
        for k in range(n + 1):
            t = k / n
            out.append(tuple((1 - t) ** 2 * s + 2 * t * (1 - t) * p + t * t * e))
    return out


def grow(loop, d):
    """Versetzt einen konvexen Umriss um d nach außen."""
    a = np.asarray(loop, float)
    c = a.mean(0)
    e = np.roll(a, -1, 0) - np.roll(a, 1, 0)
    n = np.stack([e[:, 1], -e[:, 0]], 1)
    n /= np.maximum(np.linalg.norm(n, axis=1)[:, None], 1e-9)
    n *= np.sign((n * (a - c)).sum(1))[:, None]
    return [tuple(p) for p in a + n * d]


def dense(loop, step):
    """Zerteilt lange Kanten, damit der Umriss der Wölbung folgt."""
    out = []
    for a, b in zip(loop, list(loop[1:]) + [loop[0]]):
        k = max(1, math.ceil(math.dist(a, b) / step))
        out += [(a[0] + (b[0] - a[0]) * i / k, a[1] + (b[1] - a[1]) * i / k) for i in range(k)]
    return out


class Netz:
    """Sammelt Punkte, Normalen, UVs und Flächen mit Materialnamen."""

    def __init__(self):
        self.V, self.N, self.T, self.F, self.K, self.mats, self.n = [], [], [], [], [], [], 0

    def mat(self, m):
        if m not in self.mats:
            self.mats.append(m)
        return self.mats.index(m)

    def raw(self, P, N, uv, F, mat):
        """F: Dreiecke (n,3); mat: Name oder Liste von Namen je Fläche."""
        P, N, F = np.asarray(P, float).reshape(-1, 3), np.asarray(N, float).reshape(-1, 3), np.asarray(F, int).reshape(-1, 3)
        if not len(F):
            return
        a, b, c = P[F[:, 0]], P[F[:, 1]], P[F[:, 2]]                     # Umlaufsinn an die Normalen anpassen
        g = np.cross(b - a, c - a)
        keep = np.linalg.norm(g, axis=1) > 1e-10
        flip = (g * (N[F[:, 0]] + N[F[:, 1]] + N[F[:, 2]])).sum(1) < 0
        F = F.copy()
        F[flip] = F[flip][:, ::-1]
        self.V.append(P)
        self.N.append(N)
        self.T.append(np.asarray(uv, float).reshape(-1, 2))
        self.F.append(F[keep] + self.n)
        k = np.full(len(F), self.mat(mat)) if isinstance(mat, str) else np.array([self.mat(m) for m in mat])
        self.K.append(k[keep])
        self.n += len(P)

    def add(self, o, T=None):
        T = np.eye(4) if T is None else np.asarray(T, float)
        if not o.V:
            return self
        P, N = np.concatenate(o.V), np.concatenate(o.N)
        R = T[:3, :3]
        q = N @ np.linalg.inv(R)
        q /= np.maximum(np.linalg.norm(q, axis=1)[:, None], 1e-12)
        F, K = np.concatenate(o.F), np.concatenate(o.K)
        self.raw(P @ R.T + T[:3, 3], q, np.concatenate(o.T), F, [o.mats[k] for k in K])
        return self

    def grid(self, P, mat, cu=False, cv=False, flip=False, uv=None):
        """Glattes Punktgitter P[i, j]. cu/cv: in dieser Richtung geschlossen (Endpunkt nicht doppelt angeben)."""
        P = np.asarray(P, float)
        if cu:
            P = np.concatenate([P, P[:1]], 0)
        if cv:
            P = np.concatenate([P, P[:, :1]], 1)
        a, b = P.shape[:2]
        g = np.zeros_like(P)
        f = np.cross(P[1:, 1:] - P[:-1, :-1], P[:-1, 1:] - P[1:, :-1])
        for di, dj in ((0, 0), (1, 0), (0, 1), (1, 1)):
            g[di:a - 1 + di, dj:b - 1 + dj] += f
        if cu:
            g[0] = g[-1] = g[0] + g[-1]
        if cv:
            g[:, 0] = g[:, -1] = g[:, 0] + g[:, -1]
        g /= np.maximum(np.linalg.norm(g, axis=2)[..., None], 1e-12)
        if flip:
            g = -g
        if uv is None:
            du = np.linalg.norm(np.diff(P, axis=0), axis=2).mean(1)
            dv = np.linalg.norm(np.diff(P, axis=1), axis=2).max(0)
            u, v = np.concatenate([[0], np.cumsum(du)]), np.concatenate([[0], np.cumsum(dv)])
            uv = np.stack(np.meshgrid(u, v, indexing="ij"), 2)
        q = np.arange(a * b).reshape(a, b)
        F = np.concatenate([np.stack([q[:-1, :-1], q[1:, :-1], q[1:, 1:]], 2).reshape(-1, 3), np.stack([q[:-1, :-1], q[1:, 1:], q[:-1, 1:]], 2).reshape(-1, 3)])
        if isinstance(mat, (list, np.ndarray)):                         # Material je Reihe in i-Richtung
            m = [mat[i] for i in range(a - 1) for _ in range(b - 1)]
            mat = m + m
        self.raw(P, g, uv, F, mat)
        return self

    def flat(self, poly, mat, holes=(), n=None):
        """Ebenes Vieleck im Raum."""
        P = [np.asarray(p, float) for l in [poly, *holes] for p in l]
        o = P[0]
        m = sum(np.cross(np.asarray(a, float) - o, np.asarray(b, float) - o) for a, b in zip(poly, list(poly[1:]) + [poly[0]]))
        n = m if n is None or not np.linalg.norm(m) > 1e-9 else m * (1 if m @ np.asarray(n, float) >= 0 else -1)   # n gibt nur die Seite vor
        n = np.asarray(n, float) / np.linalg.norm(n)
        e = np.cross(n, [0, 0, 1]) if abs(n[2]) < .9 else np.array([1.0, 0, 0])
        e = e - n * e.dot(n)
        e /= np.linalg.norm(e)
        f = np.cross(n, e)
        q = np.array([[(p - o) @ e, (p - o) @ f] for p in P])
        if len(poly) == 4 and not holes:
            F = [(0, 1, 2), (0, 2, 3)]
        else:
            loops, k = [], 0
            for l in [poly, *holes]:
                loops.append(list(range(k, k + len(l))))
                k += len(l)
            ed = [(l[i], l[(i + 1) % len(l)]) for l in loops for i in range(len(l))]
            v2, _, fs, *_ = delaunay_2d_cdt([Vector(p) for p in q], ed, [], 0, 1e-7, False)
            v2 = np.array(v2)
            fs = np.array(fs)
            ok = inside(v2[fs].mean(1), [q[l] for l in loops])
            F, P = fs[ok], [o + e * a + f * b for a, b in v2]
            q = v2
        self.raw(P, np.tile(n, (len(P), 1)), q, F, mat)
        return self

    def rbox(self, c, s, mat, r=.01, n=2, T=None):
        """Quader mit gerundeten Kanten; c Mitte, s Kantenlängen."""
        h = np.asarray(s, float) / 2
        r = min(r, *(h * .98))
        k = h - r
        b = Netz()
        for ax in range(3):
            u, w = (ax + 1) % 3, (ax + 2) % 3
            line = lambda a: np.concatenate([[-(k[a] + r * math.tan(math.radians(45 - 45 * i / n))) for i in range(n + 1)], [k[a] + r * math.tan(math.radians(45 * i / n)) for i in range(n + 1)]])
            A, B = np.meshgrid(line(u), line(w), indexing="ij")
            for sg in (-1, 1):
                p = np.zeros(A.shape + (3,))
                p[..., u], p[..., w], p[..., ax] = A, B, sg * h[ax]
                q = np.clip(p, -k, k)
                d = p - q
                d /= np.linalg.norm(d, axis=2)[..., None]
                p = q + d * r
                m, l = A.shape
                g = np.arange(m * l).reshape(m, l)
                F = np.concatenate([np.stack([g[:-1, :-1], g[1:, :-1], g[1:, 1:]], 2).reshape(-1, 3), np.stack([g[:-1, :-1], g[1:, 1:], g[:-1, 1:]], 2).reshape(-1, 3)])
                b.raw(p, d, np.stack([A, B], 2) if ax != 0 else np.stack([A, B], 2), F, mat)
        M = np.eye(4)
        M[:3, 3] = c
        self.add(b, M if T is None else np.asarray(T, float) @ M)
        return self

    def revolve(self, prof, mat, n=32, axis="y", o=(0, 0, 0), a0=0.0, a1=TAU):
        """Drehkörper aus [(Radius, Achslage)]; None im Profil trennt glatte Abschnitte (scharfe Kante)."""
        parts, cur = [], []
        for p in list(prof) + [None]:
            if p is None:
                if len(cur) > 1:
                    parts.append(cur)
                cur = cur[-1:]
            else:
                cur.append(p)
        full = abs(a1 - a0 - TAU) < 1e-6
        A = np.linspace(a0, a1, n + 1)[: n if full else None]
        for q in parts:
            q = np.asarray(q, float)
            R, H = q[:, 0][:, None], np.repeat(q[:, 1][:, None], len(A), 1)
            c, s = R * np.cos(A), R * np.sin(A)
            P = {"y": (c, H, s), "z": (c, s, H), "x": (H, c, s)}[axis]
            P = np.stack(P, 2) + np.asarray(o, float)
            b = Netz()
            b.grid(P, mat, cv=full)
            # Normale nach außen: beim ersten Ring mit Radius prüfen, Drehrichtung des Profils entscheidet
            d = q[-1] - q[0]
            N = np.concatenate(b.N)
            i = len(q) // 2
            t = q[min(i + 1, len(q) - 1)] - q[max(i - 1, 0)]
            want = np.array([t[1], -t[0]])                              # rechts vom Profilweg ist außen
            v = N[i * (len(A) + (1 if full else 0))]
            got = {"y": (v[0] * math.cos(A[0]) + v[2] * math.sin(A[0]), v[1]), "z": (v[0] * math.cos(A[0]) + v[1] * math.sin(A[0]), v[2]), "x": (v[1] * math.cos(A[0]) + v[2] * math.sin(A[0]), v[0])}[axis]
            if got[0] * want[0] + got[1] * want[1] < 0:
                b = Netz()
                b.grid(P, mat, cv=full, flip=True)
            self.add(b)
        return self

    def tube(self, pts, r, mat, n=10, cap=True):
        """Rohr entlang eines Pfads; r Zahl oder Liste."""
        P = [np.asarray(p, float) for p in pts]
        rs = r if isinstance(r, (list, tuple)) else [r] * len(P)
        u, rings = None, []
        for i, p in enumerate(P):                                       # Querschnitt verdrehungsfrei mitführen
            d = P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]
            d /= np.linalg.norm(d)
            u = np.cross(d, np.eye(3)[np.argmin(np.abs(d))]) if u is None else u - d * u.dot(d)
            u /= np.linalg.norm(u)
            w = np.cross(d, u)
            a = np.arange(n) * TAU / n
            rings.append(p + rs[i] * (np.cos(a)[:, None] * u + np.sin(a)[:, None] * w))
        g = np.array(rings)
        c = Netz().grid(g, mat, cv=True)
        out = (np.concatenate(c.N)[0] * (g[0, 0] - P[0])).sum() < 0
        self.grid(g, mat, cv=True, flip=bool(out))
        if cap:
            self.flat(list(g[0]), mat, n=P[0] - P[1])
            self.flat(list(g[-1]), mat, n=P[-1] - P[-2])
        return self

    def loft(self, rings, mat, cap0=True, cap1=True, capmat=None):
        """Körper aus gleich langen geschlossenen Ringen."""
        g = np.asarray(rings, float)
        b = Netz().grid(g, mat, cv=True)
        mid = g.mean(1)[len(g) // 2]
        i = len(g) // 2
        N = np.concatenate(b.N).reshape(len(g), -1, 3)
        out = ((g[i] - mid) * N[i, :-1]).sum() < 0
        self.grid(g, mat, cv=True, flip=bool(out))
        if cap0:
            self.flat(list(g[0]), capmat or mat, n=g[0].mean(0) - g[1].mean(0))
        if cap1:
            self.flat(list(g[-1]), capmat or mat, n=g[-1].mean(0) - g[-2].mean(0))
        return self

    def skin(self, S, us, vs, mat, holes=(), regions=(), outline=None, offset=0.0, flip=False, thick=0.0, scale=1.0, near=.02, wind=False):
        """Haut über dem Gitter us x vs. holes: Umrisse; regions: [(Umrisse, Material)], spätere gewinnen; outline: nur innerhalb.

        S nimmt Arrays (u, v) und liefert Punkte (n, 3). offset verschiebt entlang der Normalen."""
        U, V = np.meshgrid(us, vs, indexing="ij")
        pts = np.stack([U.ravel(), V.ravel()], 1)
        lo, hi = np.array([min(us[0], us[-1]), min(vs[0], vs[-1])]), np.array([max(us[0], us[-1]), max(vs[0], vs[-1])])
        cut = [np.asarray(h, float) for h in holes] + [np.asarray(l, float) for r in regions for l in r[0]] + ([np.asarray(l, float) for l in outline] if outline else [])
        cut = [np.clip(l, lo, hi) for l in cut if (l.max(0) >= lo).all() and (l.min(0) <= hi).all()]   # am Rand abschneiden
        if holes:
            pts = pts[~inside(pts, holes)]
        if outline:
            pts = pts[inside(pts, outline, wind)]
        edges, k, loops = [], 0, []
        for l in cut:
            edges += [(k + i, k + (i + 1) % len(l)) for i in range(len(l))]
            k += len(l)
            loops.append(l)
        if loops:
            C = np.concatenate(loops)
            keep = np.ones(len(pts), bool)                               # Gitterpunkte dicht an Kanten fallen weg
            for i in range(0, len(C), 400):
                keep &= (np.abs(pts[:, None] - C[None, i:i + 400]).max(2) > near).all(1)
            pts = np.concatenate([C, pts[keep]])
        v2, _, F, *_ = delaunay_2d_cdt([Vector(p) for p in pts], edges, [], 0, 1e-6, False)
        q, F = np.array(v2), np.array(F)
        c = q[F].mean(1)
        ok = (c[:, 0] > lo[0]) & (c[:, 0] < hi[0]) & (c[:, 1] > lo[1]) & (c[:, 1] < hi[1])
        for h in holes:
            ok &= ~inside(c, [h])
        if outline:
            ok &= inside(c, outline, wind)
        F, c = F[ok], c[ok]
        m = np.array([mat] * len(F), object)
        for ls, name in regions:
            m[inside(c, ls)] = name
        P, N = surface(S, q[:, 0], q[:, 1], flip)
        self.raw(P + N * offset, N, q * scale, F, list(m))
        if thick:
            self.raw(P + N * (offset - thick), -N, q * scale, F, list(m))
        return self

    def rim(self, S, loop, d0, d1, mat, S2=None, loop2=None, flip=False, out=False):
        """Laibung eines Ausschnitts von Tiefe d0 bis d1 entlang der Normalen."""
        a = np.asarray(loop, float)
        b = np.asarray(loop2, float) if loop2 is not None else a
        P, N = surface(S, a[:, 0], a[:, 1], flip)
        Q, K = surface(S2 or S, b[:, 0], b[:, 1], flip)
        g = np.stack([P + N * d0, Q + K * d1])
        t = Netz().grid(g, mat, cv=True)
        c = (P + N * d0).mean(0)
        n0 = np.concatenate(t.N)[: len(a)]
        inward = (n0 * (c - g[0])).sum() > 0
        self.grid(g, mat, cv=True, flip=bool(inward == out))
        return self

    def mesh(self, name):
        me = bpy.data.meshes.new(name)
        if self.V:
            V, N, T, F, K = (np.concatenate(a) for a in (self.V, self.N, self.T, self.F, self.K))
            me.vertices.add(len(V))
            me.vertices.foreach_set("co", V.astype("f").ravel())
            me.loops.add(len(F) * 3)
            me.loops.foreach_set("vertex_index", F.astype("i").ravel())
            me.polygons.add(len(F))
            me.polygons.foreach_set("loop_start", np.arange(0, len(F) * 3, 3, dtype="i"))
            for m in self.mats:
                me.materials.append(bpy.data.materials.get(m) or bpy.data.materials.new(m))
            me.polygons.foreach_set("material_index", K.astype("i"))
            uv = me.uv_layers.new(name="UVMap")
            uv.data.foreach_set("uv", T[F.ravel()].astype("f").ravel())
            me.update(calc_edges=True)
            me.polygons.foreach_set("use_smooth", np.ones(len(F), bool))
            me.normals_split_custom_set_from_vertices([tuple(n) for n in N])
        return me

    def koerper(self, ohne=()):
        """Punkte und Dreiecke, ohne die Materialien, deren Name eines der Wörter enthält."""
        if not self.V:
            return []
        F, K = np.concatenate(self.F), np.concatenate(self.K)
        gut = np.array([not any(w in m for w in ohne) for m in self.mats])
        return [(np.concatenate(self.V), F[gut[K]])]

    def tris(self):
        return sum(len(f) for f in self.F)


def surface(S, u, v, flip=False, e=1e-3):
    """Punkt und Außennormale einer Haut."""
    P = S(u, v)
    n = np.cross(S(u + e, v) - S(u - e, v), S(u, v + e) - S(u, v - e))
    n /= np.maximum(np.linalg.norm(n, axis=1)[:, None], 1e-15)
    return P, -n if flip else n


# ---- Schrift ---------------------------------------------------------------------------------------------------
def glyphs(txt, font, size, space=0.0):
    """Umrisse eines Textes in der Ebene, Ursprung links auf der Grundlinie. Liefert (Umrisse, Breite)."""
    from fontTools.pens.recordingPen import DecomposingRecordingPen
    from fontTools.ttLib import TTFont
    f = TTFont(os.path.join(HERE, "schriften", font + ".ttf"))
    gs, cmap, k = f.getGlyphSet(), f.getBestCmap(), size / f["head"].unitsPerEm
    out, x = [], 0.0
    for ch in txt:
        g = cmap.get(ord(ch), ".notdef")
        pen = DecomposingRecordingPen(gs)
        gs[g].draw(pen)
        cur, at = [], None
        for op, a in pen.value:
            if op == "moveTo":
                cur, at = [a[0]], a[0]
            elif op == "lineTo":
                cur.append(a[0])
                at = a[0]
            elif op == "qCurveTo":
                q = list(a)
                on = []
                for i in range(len(q) - 1):
                    e = q[i + 1] if i == len(q) - 2 else ((q[i][0] + q[i + 1][0]) / 2, (q[i][1] + q[i + 1][1]) / 2)
                    on.append((q[i], e))
                for c, e in on:
                    cur += [tuple((1 - t) ** 2 * at[j] + 2 * t * (1 - t) * c[j] + t * t * e[j] for j in (0, 1)) for t in (.25, .5, .75, 1)]
                    at = e
            elif op == "curveTo":
                c1, c2, e = a
                cur += [tuple((1 - t) ** 3 * at[j] + 3 * t * (1 - t) ** 2 * c1[j] + 3 * t * t * (1 - t) * c2[j] + t ** 3 * e[j] for j in (0, 1)) for t in (.2, .4, .6, .8, 1)]
                at = e
            elif op in ("closePath", "endPath"):
                q = []
                for p in cur:
                    if not q or math.dist(p, q[-1]) > 1:
                        q.append(p)
                if len(q) > 2 and math.dist(q[0], q[-1]) < 1:
                    q.pop()
                if len(q) > 2:
                    out.append([(x + p[0] * k, p[1] * k) for p in q])
        x += gs[g].width * k + space
    return out, x - space


def text(b, txt, font, size, mat, T, depth=.0, align="c", space=0.0):
    """Flache oder erhabene Schrift in der xz-Ebene von T, lesbar von -y."""
    ls, w = glyphs(txt, font, size, space)
    dx = {"c": -w / 2, "l": 0, "r": -w}[align]
    S = lambda u, v: np.stack([u, np.zeros_like(u), v], 1)
    ls = [[(p[0] + dx, p[1]) for p in l] for l in ls]
    q = Netz()
    if not ls:
        return b
    a = np.concatenate([np.asarray(l) for l in ls])
    q.skin(S, [a[:, 0].min() - .01, a[:, 0].max() + .01], [a[:, 1].min() - .01, a[:, 1].max() + .01], mat, outline=ls, offset=depth, near=0, wind=True)
    if depth:
        for l in ls:
            p = np.asarray(l)
            g = np.stack([np.stack([p[:, 0], np.full(len(p), -depth), p[:, 1]], 1), np.stack([p[:, 0], np.zeros(len(p)), p[:, 1]], 1)])
            area = (p[:, 0] * np.roll(p[:, 1], -1) - np.roll(p[:, 0], -1) * p[:, 1]).sum()
            for i in range(len(p)):
                j = (i + 1) % len(p)
                e = p[j] - p[i]
                n = np.array([e[1], 0, -e[0]])                          # TrueType: außen im Uhrzeigersinn
                q.flat([g[0, i], g[0, j], g[1, j], g[1, i]], mat, n=-n)
    b.add(q, T)
    return b


# ---- Lage und Ausgabe --------------------------------------------------------------------------------------------
def at(x=0, y=0, z=0, rz=0.0, rx=0.0, ry=0.0, s=1.0):
    return np.array(Matrix.Translation((x, y, z)) @ Matrix.Rotation(rz, 4, "Z") @ Matrix.Rotation(ry, 4, "Y") @ Matrix.Rotation(rx, 4, "X") @ (Matrix.Scale(s, 4) if np.isscalar(s) else Matrix.Diagonal((*s, 1))))


def frame(o, x, z):
    """Rechtssystem mit Ursprung o, x-Achse x, ungefährer z-Achse z."""
    x = np.asarray(x, float) / np.linalg.norm(x)
    y = np.cross(z, x)
    y /= np.linalg.norm(y)
    T = np.eye(4)
    T[:3, 0], T[:3, 1], T[:3, 2], T[:3, 3] = x, y, np.cross(x, y), o
    return T


class Baum:
    """Objektbaum für den Export: ein leerer Wurzelknoten je Flugzeug, darunter benannte Teile."""

    def __init__(self, name):
        self.name = name
        self.root = bpy.data.objects.new(name, None)
        bpy.context.scene.collection.objects.link(self.root)

    def put(self, name, net, T=None, parent=None, local=False):
        """Hängt ein Teil ein. T: Lage; net ist in Weltkoordinaten gebaut, außer local=True."""
        T = np.eye(4) if T is None else np.asarray(T, float)
        if isinstance(net, Netz):
            if not local:
                net = Netz().add(net, np.linalg.inv(T))
            net = net.mesh(name)
        o = bpy.data.objects.new(name, net)
        bpy.context.scene.collection.objects.link(o)
        o.parent = parent or self.root
        base = np.eye(4) if parent is None else np.array(parent.matrix_world)
        o.matrix_local = Matrix(np.linalg.inv(base) @ T)
        bpy.context.view_layer.update()
        return o


def export(roots, path):
    bpy.ops.object.select_all(action="DESELECT")
    for r in roots:
        r.select_set(True)
        for o in r.children_recursive:
            o.select_set(True)
    bpy.ops.export_scene.gltf(filepath=path, export_format="GLB", use_selection=True, export_apply=False, export_yup=True, export_materials="EXPORT",
                              export_texcoords=True, export_normals=True, export_tangents=False)
    print(os.path.basename(path), os.path.getsize(path) // 1024, "KB")
