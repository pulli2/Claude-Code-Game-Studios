"""Ausbau und Einrichtung für Kindergarten und Schule: Wandpaneele, Leisten, Balkendecken, Vorhänge, Kindermöbel, Spielzeug."""
import math
import random

from mathutils import Matrix, Vector

import house as h
import moebel as mo
import wohnhaus as wh
from kit import *  # noqa: F403
from laeden import walls

HALF = math.pi / 2
KF = ("k_ziegel", "k_taube", "k_senf", "k_salbei")             # gedämpfte Farben, passend zum Bistro-Viertel
KS = ("stoff_ziegel", "stoff_taube", "stoff_senf", "stoff_salbei")
T_ = lambda x=0, y=0, z=0, r=0.0: Matrix.Translation((x, y, z)) @ Matrix.Rotation(r, 4, "Z")
piece = h.piece


# ---- Öffnungen merken ------------------------------------------------------------------------------------------------
def wall(H, b, p0, p1, z0, z1, ops=(), out="ziegel_rot", inn="wand_weiss", th=wh.A, trim="stein_hell", top=None):
    """Wie wohnhaus.wall, merkt sich aber jede Öffnung für Leisten, Vorhänge und Fensterlicht."""
    L = math.dist(p0, p1)
    d = ((p1[0] - p0[0]) / L, (p1[1] - p0[1]) / L)
    for o in ops:
        c = (p0[0] + d[0] * o["u"], p0[1] + d[1] * o["u"])
        z = z0 + o["z"]
        H.oeffnungen.append(dict(p=c, q=(c[0] - d[1] * th, c[1] + d[0] * th), d=d, w=o["w"], z=z, h=o["h"], art=o["art"], aussen=not out.startswith("wand_"), th=th))
    wh.wall(H, b, p0, p1, z0, z1, ops, out, inn, th, trim, top)


def openings(H, W, L, z, C):
    """Öffnungen in der Wand des Rahmens W (Länge L) als (Mitte, Breite, z0, z1, Angaben), Höhen über dem Boden."""
    M, r = W.M.inverted(), []
    for o in H.oeffnungen:
        if not z - .3 < o["z"] < C - .1:
            continue
        for p in (o["p"], o["q"]):
            v = M @ Vector((p[0], p[1], z))
            along = abs((M.to_3x3() @ Vector((*o["d"], 0))).y) < .01
            if along and abs(v.y) < .13 and -.1 < v.x < L + .1:
                r.append((v.x, o["w"], o["z"] - z, o["z"] - z + o["h"], o))
                break
    return sorted(r, key=lambda q: q[0])


# ---- Wände und Decken --------------------------------------------------------------------------------------------------
def boards(b, M, a, c, z0, z1, mat, pitch=.092):
    """Nut-und-Feder-Bretter senkrecht zwischen a und c."""
    if c - a < .02 or z1 - z0 < .03:
        return
    q = MeshBuilder()
    q.box(a, -.012, z0, c, 0, z1, mat)
    n = max(1, round((c - a) / pitch))
    p = (c - a) / n
    for i in range(n):
        x0, x1 = a + i * p, a + (i + 1) * p
        q.prism([(x0 + .001, -.010), (x1 - .001, -.010), (x1 - .001, -.017), (x1 - .005, -.021), (x0 + .005, -.021), (x0 + .001, -.017)], [], z0, z1, lambda u, v, d: (u, v, d), mat)
    b.add(q, M)


CAP = [(0, 0), (.034, 0), (.040, .006), (.040, .020), (.030, .026), (.024, .040), (0, .040)]
BASE = [(0, 0), (.030, 0), (.030, .105), (.024, .118), (.018, .125), (0, .130)]


def strip(b, M, a, c, z, prof, mat):
    if c - a < .02:
        return
    q = MeshBuilder()
    q.prism([(-y, zz) for y, zz in prof], [], a, c, lambda u, v, d: (d, u, z + v), mat)
    b.add(q, M)


def ausbau(H, b, r, z, C, wain=None, mat="k_salbei", cap="kiefer", base="lack_weiss", crown=.12, beams=None, beam="kiefer", skip=(), sides="NSWO"):
    """Sockelleiste, Paneel mit Abschlussleiste, Deckenkehle und Balken für das Rechteck r. skip = [(Seite, von, bis)]."""
    W = walls(H, r, z)
    for s in sides:
        L = (r[2] - r[0]) if s in "NS" else (r[3] - r[1])
        M, ops = W[s].M, openings(H, W[s], L, z, C)
        cuts = [(u - w / 2 - .075, u + w / 2 + .075, 0) if z0 < .1 else (u - w / 2, u + w / 2, z0) for u, w, z0, z1, o in ops]
        cuts = sorted(cuts + [(a, c, 0) for t, a, c in skip if t == s])
        doors, t = [q for q in cuts if q[2] < .1], 0
        for a, c, _ in doors + [(L, L, 0)]:
            strip(b, M, t, a, 0, BASE, base)
            t = c
        if wain:
            t = 0
            for a, c, q in [q for q in cuts if q[2] < wain + .04] + [(L, L, 0)]:
                boards(b, M, t, a, .10, wain, mat)
                strip(b, M, t, a, wain, CAP, cap)
                if q > .1:
                    boards(b, M, a, c, .10, q - .006, mat)
                t = c
    if crown:
        h.room_trim(b, r[0], r[1], r[2], r[3], z, C - z, crown=crown, base=False)
    for ax, at in beams or ():
        if ax == "x":
            b.box(at - .055, r[1], C - .15, at + .055, r[3], C, beam)
        else:
            b.box(r[0], at - .055, C - .15, r[2], at + .055, C, beam)


def vorhaenge(H, r, z, C, mat, sides="NSWO", ho=None, unten=None):
    """Je Fenster eine Stange und zwei bewegliche Schals."""
    W = walls(H, r, z)
    for s in sides:
        L = (r[2] - r[0]) if s in "NS" else (r[3] - r[1])
        for i, (u, w, z0, z1, o) in enumerate(openings(H, W[s], L, z, C)):
            if o["art"] != "fenster":
                continue
            top, X = min(z1 + .14, C - z - .20), w / 2 + .20
            low = z0 - .16 if unten is None else unten
            def rod():
                b = MeshBuilder()
                b.tube([(-X - .08, 0, 0), (X + .08, 0, 0)], .013, "messing", 10)
                for q in (-1, 1):
                    k = MeshBuilder()
                    k.lathe([(.013, 0), (.026, .015), (.030, .035), (.020, .055), (.004, .064)], 0, 0, "messing", 14)
                    b.add(k, Matrix.Translation((q * (X + .08), 0, 0)) @ Matrix.Rotation(q * HALF, 4, "Y"))
                    b.box(q * (X + .03) - .008, 0, -.012, q * (X + .03) + .008, .115, .008, "messing")
                    for j in range(6):
                        x = q * (X - .02 - j * .058)
                        b.tube([(x + .017 * math.cos(a), 0, .002 + .019 * math.sin(a)) for a in [math.tau * k_ / 12 for k_ in range(13)]], .003, "messing", 5)
                return b
            W[s].fix(piece(f"stange_{X:.2f}", rod, 0), u, -.115, top, solid=False)
            hh, full = top - low, (X + .01) / .34
            for q in (-1, 1):
                me = piece(f"schal_{mat}_{hh:.2f}_{'l' if q < 0 else 'r'}_{i % 2}", lambda: _schal(hh, mat, 5 + i % 2 + (q > 0) * 3, q), 0)
                W[s].move(me, u + q * X, -.115, top - .018, ("vorhang", round(full * 100)))


def _schal(hh, mat, seed, q):
    b = MeshBuilder()
    c = curtain(.34, hh, seed, 5, mat, .034, (10, 12))
    b.add(c, Matrix.Translation((0 if q < 0 else -.34, 0, 0)))
    return b


# ---- Möbel --------------------------------------------------------------------------------------------------------------
def rrect(x0, y0, x1, y1, r, n=6):
    p = []
    for cx, cy, a in ((x1 - r, y0 + r, -90), (x1 - r, y1 - r, 0), (x0 + r, y1 - r, 90), (x0 + r, y0 + r, 180)):
        p += [(cx + r * math.cos(math.radians(a + 90 * k / n)), cy + r * math.sin(math.radians(a + 90 * k / n))) for k in range(n + 1)]
    return p


def tisch(l=1.2, w=.75, z=.50, edge="kiefer", top="k_creme", rand=None):
    """Kindertisch: gerundete Schichtholzplatte mit Linoleum, konische Beine leicht ausgestellt."""
    b, X, Y = MeshBuilder(), l / 2, w / 2
    b.prism(rrect(-X, -Y, X, Y, .09), [], z - .026, z - .003, plan(), edge)
    b.prism(rrect(-X + .004, -Y + .004, X - .004, Y - .004, .087), [], z - .003, z, plan(), top)
    for s in (-1, 1):
        b.box(-X + .12, s * (Y - .10) - .010, z - .085, X - .12, s * (Y - .10) + .010, z - .026, edge)
        b.box(s * (X - .12) - .010, -Y + .10, z - .085, s * (X - .12) + .010, Y - .10, z - .026, edge)
        for t in (-1, 1):
            leg(b, s * (X - .11), t * (Y - .10), s * (X - .06), t * (Y - .055), z - .026, .024, .016, edge)
            b.lathe([(.017, 0), (.018, .012), (.0165, .016)], s * (X - .06), t * (Y - .055), "gummi", 14)
    if rand:
        b.prism(rrect(-X - .002, -Y - .002, X + .002, Y + .002, .092), [rrect(-X + .0, -Y + .0, X - .0, Y - .0, .09)], z - .024, z - .005, plan(), rand)
    return b


def leg(b, x0, y0, x1, y1, z, r0, r1, mat, n=14):
    """Konisches Bein von (x0, y0, z) oben zu (x1, y1, 0)."""
    rings = [[(x0 + (x1 - x0) * t + (r0 + (r1 - r0) * t) * math.cos(math.tau * k / n), y0 + (y1 - y0) * t + (r0 + (r1 - r0) * t) * math.sin(math.tau * k / n), z * (1 - t)) for k in range(n)] for t in (1, .66, .33, 0)]
    loft(b, rings, mat)


def stuhl(farbe):
    """Stapelbarer Kinderstuhl aus Formholz, Sitzhöhe 30 cm, Lehne nach +y."""
    b = MeshBuilder()
    s = .30
    def seat(u, v):
        x, y = (u - .5) * .33, (v - .5) * .31
        return x * (1 - .06 * v), y, s + .008 * (2 * u - 1) ** 2 - .010 * math.sin(math.pi * v) - (.018 * max(0, .18 - v) / .18) ** 1.0
    slab(b, seat, 12, 12, .011, farbe, "kiefer")
    def back(u, v):
        a = (u - .5) * 1.15
        q = .30
        edge = .020 * (abs(2 * u - 1) ** 4)
        return q * math.sin(a) * .98, .165 + v * .035 - q * (1 - math.cos(a)) * .55 + .0, s + .145 + v * .135 + (edge if v < .5 else -edge)
    slab(b, back, 14, 5, .010, farbe, "kiefer")
    for q in (-1, 1):
        leg(b, q * .125, -.115, q * .150, -.150, s - .012, .0135, .0105, "kiefer", 12)
        pts = [(q * .150, .190, 0), (q * .142, .152, s - .03), (q * .137, .160, s + .10), (q * .130, .197, s + .255)]
        loft(b, [[(p[0] + .0125 * math.cos(math.tau * k / 14), p[1] + .0125 * math.sin(math.tau * k / 14), p[2]) for k in range(14)] for p in smooth(pts, 5)], "kiefer")
        b.box(q * .134 - .008, -.12, s - .045, q * .134 + .008, .135, s - .018, "kiefer")
    b.box(-.128, -.122, s - .045, .128, -.108, s - .018, "kiefer")
    b.box(-.130, .118, s - .045, .130, .132, s - .018, "kiefer")
    return b


def smooth(p, n):
    p = [Vector(q) for q in p]
    r = []
    for i in range(len(p) - 1):
        a, b_, c, d = p[max(i - 1, 0)], p[i], p[i + 1], p[min(i + 2, len(p) - 1)]
        for k in range(n):
            t = k / n
            r.append(.5 * (2 * b_ + (c - a) * t + (2 * a - 5 * b_ + 4 * c - d) * t * t + (3 * b_ - a - 3 * c + d) * t ** 3))
    return r + [p[-1]]


def slab(b, fn, nu, nv, t, mat, edge):
    """Gebogene Platte: Fläche fn(u, v) mit Dicke t entlang der Normalen, Schnittkanten in edge."""
    P = [[Vector(fn(i / nu, j / nv)) for i in range(nu + 1)] for j in range(nv + 1)]
    def nrm(i, j):
        a = P[j][min(i + 1, nu)] - P[j][max(i - 1, 0)]
        c = P[min(j + 1, nv)][i] - P[max(j - 1, 0)][i]
        return a.cross(c).normalized()
    A = [[P[j][i] + nrm(i, j) * t / 2 for i in range(nu + 1)] for j in range(nv + 1)]
    B = [[P[j][i] - nrm(i, j) * t / 2 for i in range(nu + 1)] for j in range(nv + 1)]
    for j in range(nv):
        for i in range(nu):
            b.face([A[j][i], A[j][i + 1], A[j + 1][i + 1], A[j + 1][i]], mat, True)
            b.face([B[j][i], B[j + 1][i], B[j + 1][i + 1], B[j][i + 1]], mat, True)
    rim = [(i, 0) for i in range(nu)] + [(nu, j) for j in range(nv)] + [(i, nv) for i in range(nu, 0, -1)] + [(0, j) for j in range(nv, 0, -1)]
    for (i, j), (k, l) in zip(rim, rim[1:] + rim[:1]):
        b.face([A[j][i], B[j][i], B[l][k], A[l][k]], edge)


def regal(n=3, m=3, w=.36, hh=.245, d=.40):
    """Offenes Schichtholzregal mit n x m Fächern, gerundete Oberkante. Fachraster: fach()."""
    b, t = MeshBuilder(), .020
    W, Z = n * (w + t) + t, .06 + m * (hh + t) + t
    for i in range(n + 1):
        x = i * (w + t)
        b.box(x, -d, .06, x + t, 0, Z - t, "kiefer")
    for k in range(m + 1):
        z = .06 + k * (hh + t)
        b.box(0 if k in (0, m) else t, -d - (.008 if k == m else 0), z, W if k in (0, m) else W - t, 0, z + t, "kiefer")
    b.box(t, -.008, .08, W - t, 0, Z - t, "k_creme")
    b.box(.03, -d + .04, 0, W - .03, -.03, .06, "k_grau")
    return b


def fach(i, k, w=.36, hh=.245):
    return .020 + i * (w + .020), .08 + k * (hh + .020)


def lade(mat, inhalt, seed):
    """Holzkasten mit Griffmulde, gefüllt; Ursprung vorn links unten, reicht nach +y."""
    b, w, d, hh, t = MeshBuilder(), .350, .37, .165, .011
    grip = [(w / 2 - .055, hh - .05), (w / 2 + .055, hh - .05), (w / 2 + .055, hh - .022), (w / 2 - .055, hh - .022)]
    b.prism([(0, 0), (w, 0), (w, hh), (0, hh)], [grip], 0, t, lambda u, v, q: (u, q, v), mat)
    b.box(0, d - t, 0, w, d, hh, mat)
    b.box(0, t, 0, t, d - t, hh, mat)
    b.box(w - t, t, 0, w, d - t, hh, mat)
    b.box(t, t, 0, w - t, d - t, .008, "kiefer")
    r = random.Random(seed)
    for k in range(34):
        x, y, z = r.uniform(.05, w - .05), r.uniform(.05, d - .05), .03 + (k // 12) * .034 + r.uniform(0, .01)
        q = MeshBuilder()
        c = r.choice(KF + ("kiefer", "kiefer"))
        s = r.uniform(.015, .021)
        if inhalt == "klotz":
            f = r.choice((1, 1, 1.8))
            q.box(-s * f, -s, -s, s * f, s, s, c)
        elif inhalt == "ball":
            q.lathe([(s * 1.1 * math.sin(math.pi * j / 8) + .0004, -s * 1.1 * math.cos(math.pi * j / 8)) for j in range(9)], 0, 0, c, 12)
        else:
            q.lathe([(s * .9, -s * 1.4), (s * .9, s * 1.4)], 0, 0, c, 12)
        b.add(q, Matrix.Translation((x, y, z)) @ Matrix.Rotation(r.uniform(0, 3), 4, "Z") @ Matrix.Rotation(r.choice((0, 0, r.uniform(-.5, .5))), 4, "X"))
    return b


INHALT = ("klotz", "ball", "stab")


def set_regal(H, o, x, n=3, m=3, laden=(), seed=0):
    """Regal an der Wand o; laden = Fächer (Spalte, Reihe) mit ausziehbaren Kästen."""
    o.fix(piece(f"kitaregal_{n}x{m}", lambda: regal(n, m), .003), x, -.024)
    for j, (i, k) in enumerate(laden):
        c, u = KF[(j + seed) % 4], INHALT[(j + seed) % 3]
        fx, fz = fach(i, k)
        o.move(piece(f"kitalade_{c}_{u}", lambda: lade(c, u, j), .002), x + fx + .005, -.024 - .395, fz + .001, ("zug", -27))


def buchstaender(n=4, m=3, w=.27):
    """Bilderbuchregal: Bücher stehen mit dem Einband nach vorn. Fachlage: buchlage()."""
    b, W, d, hh = MeshBuilder(), n * w + .06, .34, 1.02
    for x in (0, W - .022):
        b.prism([(-d, 0), (0, 0), (0, hh), (-.10, hh), (-d, .30)], [], x, x + .022, side(), "kiefer")
    b.box(.022, -.012, .05, W - .022, 0, hh - .02, "kiefer")
    for k in range(m):
        y, z = -d + .02 + k * .085, .10 + k * .27
        b.box(.022, y - .0, z, W - .022, y + .10, z + .014, "kiefer")
        b.box(.022, y - .012, z, W - .022, y, z + .055, "k_salbei")
        q = MeshBuilder()
        q.box(.022, 0, 0, W - .022, .010, .25, "kiefer")
        b.add(q, Matrix.Translation((0, y + .055, z + .014)) @ Matrix.Rotation(-.20, 4, "X"))
    b.box(.022, -d + .03, 0, W - .022, -.02, .05, "k_grau")
    return b


def set_buecher(H, o, x, n=4, m=3, seed=0):
    o.fix(piece(f"buchstaender_{n}x{m}", lambda: buchstaender(n, m), .003), x, -.024)
    r = random.Random(seed)
    for k in range(m):
        for i in range(n):
            if r.random() < .10:
                continue
            j = (i * 3 + k * 2 + seed) % 8 + 1
            o.p(f"bild:buch_{j}", x + .03 + (i + .5) * .27, -.024 - .34 + .02 + k * .085 + .052 + .026, .115 + k * .27 + .115, 0, w=.180, h=.225, kippe=-11.5, dick=.012)


def sitzkissen(m, q=.24):
    b = MeshBuilder()
    loft(b, [ellipse_ring(0, 0, q * k, q * k, z, 2.0, 32) for k, z in ((.80, 0), (.96, .012), (1.0, .035), (.96, .058), (.80, .070), (.25, .066), (.03, .060))], m)
    b.tube([(q * 1.0 * math.cos(math.tau * i / 40), q * 1.0 * math.sin(math.tau * i / 40), .035) for i in range(41)], .005, "stoff_weiss", 6)
    b.lathe([(.016, .060), (.016, .066), (.004, .069)], 0, 0, "kiefer", 12)
    return b


def rundteppich(R=1.05, mats=("wolle_creme", "wolle_salbei", "wolle_creme", "wolle_senf", "wolle_creme", "wolle_ziegel")):
    """Runder gewebter Teppich aus Ringen mit weicher Kante."""
    b, n = MeshBuilder(), len(mats)
    for i, m in enumerate(mats):
        a, c = R * i / n, R * (i + 1) / n
        ring = lambda q, z: [(q * math.cos(math.tau * k / 72), q * math.sin(math.tau * k / 72), z) for k in range(72)]
        prof = [(max(a, .001), .011), ((a + c) / 2, .015), (c, .011)] + ([(c + .006, .005), (c + .004, .0)] if i == n - 1 else [])
        rs = [ring(*p) for p in prof]
        for u, v in zip(rs, rs[1:]):
            for k in range(72):
                b.face([u[k], v[k], v[(k + 1) % 72], u[(k + 1) % 72]], m, True, True)
    return b


def spielteppich():
    b = MeshBuilder()
    b.box(0, 0, 0, 2.6, 1.95, .010, "strassenteppich")
    b.tube([(0, 0, .006), (2.6, 0, .006), (2.6, 1.95, .006), (0, 1.95, .006), (0, 0, .006)], .007, "wolle_taube", 6)
    return b


# ---- Spielzeug -----------------------------------------------------------------------------------------------------------
def ball(b, x, y, z, rx, ry, rz, mat, n=20, wob=0.0, seed=0, rot=None):
    q = MeshBuilder()
    m = n // 2
    rings = []
    for j in range(m + 1):
        a = -HALF + math.pi * j / m
        rings.append([])
        for k in range(n):
            v = Vector((math.cos(a) * math.cos(math.tau * k / n), math.cos(a) * math.sin(math.tau * k / n), math.sin(a)))
            e = 1 + wob * (noise.noise(v * 5 + Vector((seed, 0, 0))))
            rings[-1].append((max(rx * abs(v.x), 0) * math.copysign(e, v.x) if j not in (0, m) else .0004 * math.cos(math.tau * k / n), ry * v.y * e if j not in (0, m) else .0004 * math.sin(math.tau * k / n), rz * v.z * e))
    loft(q, rings, mat)
    q.s = [True] * len(q.s)
    b.add(q, Matrix.Translation((x, y, z)) @ (rot or Matrix()))


from mathutils import noise  # noqa: E402


def teddy(schal="stoff_ziegel"):
    """Sitzender Teddybär, 32 cm, blickt nach -y."""
    b, f = MeshBuilder(), "pluesch"
    ball(b, 0, 0, .100, .078, .070, .100, f, 28, .05, 1)
    ball(b, 0, -.004, .235, .070, .062, .064, f, 28, .05, 2)
    ball(b, 0, -.056, .222, .030, .026, .024, "pluesch_hell", 18, .04, 3)
    ball(b, 0, -.080, .231, .011, .008, .008, "schmiedeeisen", 12)
    b.tube([(0, -.082, .224), (0, -.081, .214), (-.010, -.078, .208)], .0014, "schmiedeeisen", 5)
    b.tube([(0, -.081, .214), (.010, -.078, .208)], .0014, "schmiedeeisen", 5)
    for s in (-1, 1):
        ball(b, s * .055, .004, .288, .025, .014, .025, f, 16, .05, 4)
        ball(b, s * .055, -.007, .287, .015, .007, .015, "pluesch_hell", 14)
        ball(b, s * .026, -.057, .247, .0065, .006, .0065, "lack_schwarz", 10)
        ball(b, s * .088, -.022, .135, .026, .028, .066, f, 18, .05, 5, Matrix.Rotation(s * -.55, 4, "Y") @ Matrix.Rotation(.45, 4, "X"))
        ball(b, s * .058, -.088, .036, .034, .080, .034, f, 18, .05, 6, Matrix.Rotation(s * .28, 4, "Z"))
        ball(b, s * .080, -.160, .040, .027, .012, .031, "pluesch_hell", 16, .02, 7, Matrix.Rotation(s * .28, 4, "Z"))
    b.tube([(.060 * math.cos(a), .052 * math.sin(a) - .002, .178 + .004 * math.sin(3 * a)) for a in [math.tau * i / 28 for i in range(29)]], .011, schal, 8)
    q = MeshBuilder()
    q.box(-.014, -.004, -.075, .014, .004, 0, schal)
    b.add(q, Matrix.Translation((.022, -.068, .176)) @ Matrix.Rotation(-.18, 4, "X") @ Matrix.Rotation(.15, 4, "Y"))
    return b


def ringpyramide():
    b = MeshBuilder()
    b.lathe([(.062, 0), (.064, .004), (.064, .014), (.058, .018)], 0, 0, "kiefer", 28)
    b.lathe([(.008, .018), (.008, .178), (.014, .182), (.018, .194), (.013, .206), (.002, .211)], 0, 0, "kiefer", 16)
    z = .018
    for i, (r, m) in enumerate(((.058, "k_ziegel"), (.051, "k_senf"), (.044, "k_salbei"), (.037, "k_taube"), (.030, "k_ziegel"))):
        t = .0145
        b.lathe([(r - t + t * math.cos(a), z + t + t * math.sin(a)) for a in [-HALF + math.pi * k / 8 for k in range(9)]], 0, 0, m, 28)
        z += 2 * t
    return b


def holzauto(m):
    """Holzauto, 20 cm, Fahrtrichtung -y."""
    b = MeshBuilder()
    body = [(-.10, .022), (.10, .022), (.102, .058), (.080, .066), (.055, .098), (-.022, .098), (-.050, .066), (-.092, .060), (-.102, .045)]
    body = [tuple(p)[:2] for p in smooth([(*p, 0) for p in body + body[:1]], 5)][:-1]
    b.prism(body, [[(.045, .068), (.060, .068), (.046, .088), (.022, .088), (.022, .068)], [(.010, .068), (.010, .088), (-.016, .088), (-.034, .068)]], -.036, .036, side(), m)
    b.box(-.026, -.045, .060, .026, .062, .070, "kiefer")
    for s in (-1, 1):                                          # Scheinwerfer, Stoßstangen
        q = MeshBuilder()
        q.lathe([(.008, 0), (.008, .004), (.006, .006)], 0, 0, "k_creme", 14)
        b.add(q, Matrix.Translation((s * .022, -.0985, .050)) @ Matrix.Rotation(HALF, 4, "X"))
        b.box(-.038, s * .104 - .004, .026, .038, s * .104 + .004, .036, "kiefer")
    for y in (-.060, .060):
        b.tube([(-.044, y, .024), (.044, y, .024)], .004, "kiefer", 8)
        for s in (-1, 1):
            q = MeshBuilder()
            q.lathe([(.004, 0), (.022, 0), (.024, .003), (.024, .012), (.020, .015), (.008, .015), (.007, .018), (.002, .018)], 0, 0, "kiefer", 22)
            b.add(q, Matrix.Translation((s * .037, y, .024)) @ Matrix.Rotation(s * HALF, 4, "Y"))
    return b


def abakus():
    b, r = MeshBuilder(), random.Random(3)
    w, hh = .34, .30
    for x in (0, w - .018):
        b.box(x, -.012, .02, x + .018, .012, hh, "kiefer")
        b.box(x - .004, -.06, 0, x + .022, .06, .02, "kiefer")
    b.box(.018, -.010, hh - .022, w - .018, .010, hh - .004, "kiefer")
    b.box(.018, -.010, .03, w - .018, .010, .048, "kiefer")
    for j in range(8):
        z = .070 + j * .027
        b.tube([(.018, 0, z), (w - .018, 0, z)], .0022, "edelstahl", 6)
        k = r.randrange(3, 9)
        for i in range(10):
            x = .031 + i * .0205 + (.080 if i >= k else 0)
            q = MeshBuilder()
            q.lathe([(.003, -.009), (.009, -.007), (.0115, 0), (.009, .007), (.003, .009)], 0, 0, KF[j % 4], 12)
            b.add(q, Matrix.Translation((x, 0, z)) @ Matrix.Rotation(HALF, 4, "Y"))
    return b


def xylophon():
    b = MeshBuilder()
    for s in (-1, 1):
        q = MeshBuilder()
        q.box(-.19, -.010, 0, .19, .010, .022, "kiefer")
        b.add(q, Matrix.Translation((0, s * .038, 0)) @ Matrix.Rotation(s * -.10, 4, "Z"))
    for i in range(8):
        l = .095 - i * .0062
        b.box(-.175 + i * .046, -l, .022, -.175 + i * .046 + .036, l, .031, KF[i % 4])
        for s in (-1, 1):
            b.lathe([(.004, .031), (.004, .034), (.001, .035)], -.157 + i * .046, s * (.038 - (-.157 + i * .046) * .10), "messing", 8)
    b.tube([(-.10, -.02, .041), (.06, .055, .041)], .004, "kiefer", 8)
    ball(b, -.10, -.02, .043, .011, .011, .011, "k_ziegel", 12)
    return b


def farbglaeser(seed=0):
    """Gläser mit Pinseln und Buntstiften."""
    b, r = MeshBuilder(), random.Random(seed)
    for i, x in enumerate((-.085, 0, .085)):
        b.lathe([(.030, 0), (.032, .004), (.032, .085), (.034, .088), (.034, .092), (.029, .092), (.029, .008), (.002, .008)], x, 0, ("k_creme", "k_taube", "k_senf")[i], 20)
        for k in range(8):
            a, q = r.uniform(0, 6.28), r.uniform(.006, .019)
            t = r.uniform(.10, .30)
            c, l = KF[(k + i) % 4], r.uniform(.145, .175)
            p0 = Vector((x + q * math.cos(a), q * math.sin(a), .010))
            p1 = p0 + Vector((t * math.cos(a) * .5, t * math.sin(a) * .5, 1)).normalized() * l
            if i == 1:
                b.tube([p0, p1], .0032, "kiefer", 6)
                b.tube([p1, p1 + (p1 - p0).normalized() * .012], .0042, "messing", 6)
                b.tube([p1 + (p1 - p0).normalized() * .012, p1 + (p1 - p0).normalized() * .036], .0040, "leder", 6)
            else:
                b.tube([p0, p1], .0036, c, 6)
                b.tube([p1, p1 + (p1 - p0).normalized() * .008], .0018, "kiefer", 6)
    return b


def malblatt(k):
    """Angefangenes Bild mit Stiften auf dem Tisch."""
    b, r = MeshBuilder(), random.Random(k)
    for i in range(5):
        a, x, y = r.uniform(0, 3.1), r.uniform(-.20, .20), r.uniform(.14, .19)
        d = Vector((math.cos(a), math.sin(a), 0)) * .07
        b.tube([Vector((x, y, .004)) - d, Vector((x, y, .004)) + d], .0036, KF[i % 4], 6)
    return b


def lampion(m, R=.20):
    """Papierlampion mit Drahtrippen, Ursprung am oberen Ring, hängt nach unten."""
    b, N = MeshBuilder(), 18
    prof = []
    for i in range(N * 3 + 1):
        a = -HALF + math.pi * (.10 + .80 * i / (N * 3))
        q = R * math.cos(a) * (1 - .022 * (1 - math.cos(math.tau * i / 3)) / 2)
        prof.append((q, R * .90 * math.sin(a) - R * .90))
    rings = [[(q * math.cos(math.tau * k / 40), q * math.sin(math.tau * k / 40), z) for k in range(40)] for q, z in prof]
    for u, v in zip(rings, rings[1:]):
        for k in range(40):
            b.face([u[k], u[(k + 1) % 40], v[(k + 1) % 40], v[k]], m, True, True)
    q = prof[-1]
    b.tube([(q[0] * math.cos(a), q[0] * math.sin(a), q[1]) for a in [math.tau * k / 24 for k in range(25)]], .0025, "k_grau", 5)
    b.tube([(-q[0], 0, q[1]), (q[0], 0, q[1])], .0016, "k_grau", 5)
    return b


def set_lampion(H, x, y, C, m, R, drop):
    H.z(piece(f"lampion_{m}_{R}", lambda: lampion(m, R), 0), x, y, C - drop)
    b = MeshBuilder()
    b.tube([(0, 0, 0), (0, 0, drop + .05)], .0012, "stoff_weiss", 4)
    H.z(piece(f"faden_{drop}", lambda: b, 0), x, y, C - drop - .035)


def waldrelief(L=3.4, seed=2):
    """Wandrelief aus gesägtem Schichtholz: Hügel, Bäume, Fuchs, Igel, Eule; Ursprung links unten auf der Paneelleiste."""
    b, r = MeshBuilder(), random.Random(seed)
    U = lambda d0, d1, pts, m, holes=(): b.prism(pts, list(holes), -d0, -d1, lambda u, v, d: (u, d, v), m)
    hill = lambda a, amp, q, z: [(L * i / 60, z + amp * (math.sin(q * i / 60 * 6.28 + a) * .5 + .5)) for i in range(61)]
    U(.002, .010, [(0, 0)] + [(L, 0)] + hill(.6, .26, 1.3, .16)[::-1], "k_nebel")
    U(.010, .018, [(0, 0)] + [(L, 0)] + hill(2.4, .20, 1.0, .06)[::-1], "k_salbei")
    def tanne(x, z, s, m, d):
        U(d, d + .006, [(x - .018 * s, z), (x + .018 * s, z), (x + .014 * s, z + .16 * s), (x - .014 * s, z + .16 * s)], "eiche_dunkel")
        for k in range(3):
            w, z0 = (.20 - k * .05) * s, z + (.12 + k * .15) * s
            U(d + .006 + k * .004, d + .012 + k * .004, [(x - w, z0), (x - w * .5, z0 - .012 * s), (x, z0 + .006 * s), (x + w * .5, z0 - .012 * s), (x + w, z0), (x, z0 + .25 * s)], m)
    def laub(x, z, s, m, d):
        U(d, d + .008, [(x - .022 * s, z), (x + .022 * s, z), (x + .012 * s, z + .30 * s), (x - .012 * s, z + .30 * s)], "eiche_dunkel")
        c = [(x + s * (.17 + .018 * math.sin(7 * a)) * math.cos(a), z + .42 * s + s * (.20 + .018 * math.sin(7 * a)) * math.sin(a)) for a in [math.tau * i / 56 for i in range(56)]]
        U(d + .008, d + .016, c, m)
        for a in (.5, 1.1, 1.9, 2.6):
            U(d + .016, d + .018, [(x - .003, z + .32 * s), (x + .003, z + .32 * s), (x + .11 * s * math.cos(a), z + .42 * s + .11 * s * math.sin(a))], "eiche_dunkel")
    n = int(L / .42)
    for i in range(n):
        x = .24 + i * (L - .48) / max(n - 1, 1) + r.uniform(-.05, .05)
        s = r.uniform(.9, 1.45)
        (tanne if r.random() < .5 else laub)(x, .10 + r.uniform(0, .08), s, r.choice(("k_salbei_dunkel", "k_senf", "k_ziegel", "k_salbei", "k_salbei_dunkel")), .018 + (i % 2) * .010)
    U(.030, .042, [(0, 0), (L, 0)] + hill(4.4, .10, 1.7, .035)[::-1], "k_salbei_dunkel")
    def fuchs(x, z, s):
        U(.042, .054, [(x + s * u, z + s * v) for u, v in ((0, 0), (.02, .10), (.10, .13), (.24, .12), (.30, .17), (.27, .25), (.33, .22), (.37, .26), (.39, .19), (.46, .14), (.38, .11), (.35, .0), (.32, .0), (.31, .07), (.12, .06), (.09, 0), (.06, 0), (.06, .06), (.03, .04), (-.12, .02), (-.24, .09), (-.16, .13), (-.05, .10))][::1], "k_ziegel")
        U(.054, .058, [(x + s * u, z + s * v) for u, v in ((-.24, .09), (-.17, .06), (-.17, .12))], "k_creme")
        U(.054, .057, [(x + s * (.385 + .008 * math.cos(a)), z + s * (.175 + .008 * math.sin(a))) for a in [math.tau * i / 10 for i in range(10)]], "lack_schwarz")
    def igel(x, z, s):
        sp = []
        for i in range(19):
            a = math.radians(5 + i * 10)
            q = .12 if i % 2 else .092
            sp.append((x + s * q * math.cos(a), z + s * q * math.sin(a)))
        U(.042, .054, [(x + s * .13, z - .002)] + sp + [(x - s * .12, z - .002)], "eiche_dunkel")
        U(.054, .062, [(x + s * u, z + s * v) for u, v in ((.05, 0), (.17, .012), (.12, .055), (.06, .07))], "kiefer")
        U(.062, .065, [(x + s * (.11 + .007 * math.cos(a)), z + s * (.038 + .007 * math.sin(a))) for a in [math.tau * i / 10 for i in range(10)]], "lack_schwarz")
    fuchs(L * .30, .055, .85)
    igel(L * .72, .062, .9)
    return b


def messlatte():
    """Giraffe als Messlatte, 60 bis 140 cm."""
    b = MeshBuilder()
    U = lambda d0, d1, pts, m: b.prism(pts, [], -d0, -d1, lambda u, v, d: (u, d, v), m)
    U(.002, .016, [(-.085, 0), (.085, 0), (.085, .92), (-.085, .92)], "k_senf")
    U(.002, .018, [(-.10, .88), (-.02, .90), (.10, .90), (.20, .94), (.23, 1.00), (.20, 1.05), (.10, 1.07), (.06, 1.13), (.035, 1.13), (.03, 1.07), (-.02, 1.07), (-.03, 1.14), (-.055, 1.14), (-.05, 1.05), (-.13, 1.03), (-.15, .98), (-.09, .98)], "k_senf")
    U(.018, .021, [(.088 + .012 * math.cos(a), 1.012 + .012 * math.sin(a)) for a in [math.tau * i / 14 for i in range(14)]], "lack_schwarz")
    r = random.Random(1)
    for i in range(12):
        x, z, q = r.uniform(-.045, .055), .05 + i * .075, r.uniform(.016, .026)
        U(.016, .018, [(x + q * (1 + .2 * math.sin(3 * a + i)) * math.cos(a), z + q * (1 + .2 * math.sin(3 * a + i)) * math.sin(a)) for a in [math.tau * k / 12 for k in range(12)]], "eiche_dunkel")
    for i in range(17):
        U(.016, .019, [(-.085, .04 + i * .05), (-.085 + (.05 if i % 2 == 0 else .028), .04 + i * .05), (-.085 + (.05 if i % 2 == 0 else .028), .045 + i * .05), (-.085, .045 + i * .05)], "eiche_dunkel")
    return b


# ---- Holzeisenbahn ---------------------------------------------------------------------------------------------------------
BAHN = (.42, .24)                                              # halbe Gerade, Bogenradius


def bahn_path(n=16):
    a, q = BAHN
    p = [(a + q * math.cos(math.radians(t)), q * math.sin(math.radians(t))) for t in [-90 + 180 * i / n for i in range(n + 1)]]
    return p + [(-x, -y) for x, y in p]


def bahntisch():
    """Spieltisch 1,5 x 0,95 m mit Rand und Holzschienen-Oval; Fahrbahn auf z = .452."""
    b, X, Y, z = MeshBuilder(), .75, .475, .43
    b.box(-X, -Y, z - .02, X, Y, z, "k_salbei")
    for q in ((-X - .02, -Y - .02, X + .02, -Y), (-X - .02, Y, X + .02, Y + .02), (-X - .02, -Y, -X, Y), (X, -Y, X + .02, Y)):
        b.box(q[0], q[1], z - .07, q[2], q[3], z + .045, "kiefer")
    for s in (-1, 1):
        for t in (-1, 1):
            b.box(s * (X - .03) - .03, t * (Y - .03) - .03, 0, s * (X - .03) + .03, t * (Y - .03) + .03, z - .02, "kiefer")
    b.box(-X + .04, -Y + .04, .12, X - .04, Y - .04, .135, "kiefer")
    path = bahn_path()
    b.sweep(path, [(-.022, z), (.022, z), (.022, z + .012), (.015, z + .012), (.015, z + .009), (.010, z + .009), (.010, z + .012), (-.010, z + .012), (-.010, z + .009), (-.015, z + .009), (-.015, z + .012), (-.022, z + .012)], lambda u, v, d: (u, v, d), "kiefer", closed=True)
    def haus(x, y, w, d, hh, m, dach):
        b.box(x, y, z, x + w, y + d, z + hh, m)
        b.prism([(y - .006, z + hh), (y + d + .006, z + hh), (y + d / 2, z + hh + d * .6)], [], x - .006, x + w + .006, side(), dach)
        b.box(x + w * .4, y - .002, z, x + w * .6, y, z + hh * .55, dach)
    haus(-.30, -.05, .13, .09, .075, "k_creme", "k_ziegel")
    haus(-.10, .02, .10, .08, .095, "k_senf", "k_taube")
    haus(.12, -.09, .12, .09, .070, "k_creme", "k_salbei_dunkel")
    for x, y, s in ((-.42, .02, 1), (.02, -.10, .8), (.30, .04, 1.1), (.40, -.06, .9), (-.20, .10, .9), (-.66, .40, 1.2), (.66, .40, 1.1), (.60, -.40, 1.0), (-.62, -.40, .9)):
        b.lathe([(.006, z), (.006, z + .025 * s)], x, y, "eiche_dunkel", 8)
        b.lathe([(.026 * s, z + .022 * s), (.004, z + .095 * s)], x, y, "k_salbei_dunkel", 14)
    b.prism([(-.10, z), (-.055, z), (-.055, z + .062), (.055, z + .062), (.055, z), (.10, z), (.10, z + .085), (-.10, z + .085)], [], -.032, .032, lambda u, v, d: (d, u - BAHN[1], v), "k_ziegel")   # Tunneltor
    return b


def bahnteil(kind):
    """Lok und Wagen, Fahrtrichtung -y, Ursprung auf der Schiene."""
    b = MeshBuilder()
    b.box(-.013, -.036, .010, .013, .036, .018, "kiefer")
    if kind == "lok":
        q = MeshBuilder()
        q.lathe([(.013, 0), (.0135, .002), (.0135, .042), (.011, .044)], 0, 0, "k_ziegel", 18)
        b.add(q, Matrix.Translation((0, .008, .031)) @ Matrix.Rotation(HALF, 4, "X"))
        b.box(-.014, .008, .018, .014, .034, .054, "k_ziegel")
        b.box(-.017, .004, .054, .017, .038, .058, "lack_schwarz")
        b.lathe([(.005, .043), (.004, .055), (.007, .060), (.006, .062)], 0, -.024, "lack_schwarz", 12)
        b.lathe([(.005, .043), (.005, .047), (.001, .050)], 0, -.005, "messing", 10)
    elif kind == "wagen_a":
        b.box(-.014, -.034, .018, .014, .034, .024, "k_taube")
        for i in range(3):
            q = MeshBuilder()
            q.lathe([(.007, -.030), (.007, .030)], 0, 0, "eiche", 12)
            b.add(q, Matrix.Translation(((-.007, .007, 0)[i], 0, (.031, .031, .043)[i])) @ Matrix.Rotation(HALF, 4, "X"))
    else:
        b.box(-.014, -.034, .018, .014, .034, .044, "k_senf")
        b.prism([(-.017, .044), (.017, .044), (.010, .053), (-.010, .053)], [], -.037, .037, lambda u, v, d: (u, d, v), "k_salbei_dunkel")
    for y in (-.022, .022):
        for s in (-1, 1):
            q = MeshBuilder()
            q.lathe([(.009, 0), (.009, .004), (.003, .005)], 0, 0, "lack_schwarz", 14)
            b.add(q, Matrix.Translation((s * .0112, y, .009)) @ Matrix.Rotation(s * HALF, 4, "Y"))
    for y in (-.038, .038):
        b.lathe([(.003, .012), (.003, .016)], 0, y, "edelstahl", 8)
    return b


# ---- Größere Spielmöbel ------------------------------------------------------------------------------------------------------
def bezug(b, path, secs, mat, n=20, smooth_=True):
    """Schlauch mit elliptischen Querschnitten in der yz-Ebene: path = [(y, z)], secs = [(halbe Breite x, halbe Höhe)]."""
    rings = []
    for i, (y, z) in enumerate(path):
        a, c = path[max(i - 1, 0)], path[min(i + 1, len(path) - 1)]
        d = Vector((c[0] - a[0], c[1] - a[1])).normalized()
        nx, nz = -d.y, d.x
        w, t = secs[i]
        rings.append([(w * math.cos(math.tau * k / n), y + nx * t * math.sin(math.tau * k / n), z + nz * t * math.sin(math.tau * k / n)) for k in range(n)])
    loft(b, rings, mat)


def fein(pts, k=4):
    return [tuple(p) for p in smooth([tuple(q) + (0,) * (3 - len(q)) for q in pts], k)]


def schaukelpferd():
    """Schaukelpferd aus gerundetem Holz mit Wollmähne, Ledersattel und Kufen; Kopf nach -y."""
    b = MeshBuilder()
    for s in (-1, 1):                                          # Kufen, leicht ausgestellt
        pts = [(s * .150, .60 * math.sin(math.radians(a)), .655 - .640 * math.cos(math.radians(a))) for a in range(-52, 53, 4)]
        b.tube(pts, .015, "k_ziegel", 12)
        for y0, y1 in ((-.25, -.165), (.25, .165)):
            z0 = .655 - .640 * math.cos(math.asin(y0 / .60)) if abs(y0) < .6 else .1
            bein = fein([(s * .150, y0, z0), (s * .132, y0 * .93, .20), (s * .100, y1 * 1.05, .36), (s * .070, y1, .46)], 5)
            rings = []
            for i, p in enumerate(bein):
                t = i / (len(bein) - 1)
                r = .018 + .022 * t ** 1.5 + .005 * math.exp(-((t - .33) / .10) ** 2)
                rings.append([(p[0] + r * math.cos(math.tau * k / 14), p[1] + r * 1.15 * math.sin(math.tau * k / 14), p[2]) for k in range(14)])
            loft(b, rings, "kiefer")
            b.lathe([(.027, z0 + .010), (.026, z0 + .045), (.022, z0 + .050)], s * .150, y0, "k_grau", 14)
    for y in (-.36, .36):
        z = .655 - .640 * math.cos(math.asin(y / .60))
        b.tube([(-.150, y, z), (.150, y, z)], .012, "kiefer", 12)
    rumpf = [(.30, .47), (.285, .475), (.24, .485), (.12, .49), (0, .485), (-.12, .49), (-.21, .50), (-.265, .515), (-.285, .52)]
    bezug(b, rumpf, [(.02, .02), (.062, .066), (.104, .110), (.112, .114), (.110, .108), (.113, .118), (.098, .108), (.055, .062), (.015, .015)], "kiefer", 28)
    hals = fein([(-.14, .53), (-.21, .62), (-.275, .72), (-.325, .80), (-.375, .835), (-.435, .795), (-.490, .735), (-.520, .705)], 4)
    ws = fein([(.075, .110), (.060, .095), (.048, .075), (.050, .072), (.052, .070), (.042, .055), (.036, .043), (.022, .026)], 4)
    bezug(b, [(p[0], p[1]) for p in hals], [(w[0], w[1]) for w in ws], "kiefer", 24)
    for s in (-1, 1):
        q = MeshBuilder()                                      # Ohren, Augen, Nüstern
        loft(q, [ellipse_ring(0, 0, .017 * k, .010 * k, z, 2, 12) for k, z in ((.8, 0), (1, .02), (.8, .045), (.15, .070))], "kiefer")
        b.add(q, Matrix.Translation((s * .030, -.335, .872)) @ Matrix.Rotation(s * .30, 4, "Y") @ Matrix.Rotation(.10, 4, "X"))
        ball(b, s * .046, -.398, .826, .006, .010, .010, "lack_schwarz", 12)
        ball(b, s * .026, -.512, .722, .004, .006, .005, "k_grau", 10)
        b.tube(fein([(s * .040, -.488, .735), (s * .050, -.36, .77), (s * .045, -.24, .70)]), .004, "leder", 8)
    halfter = lambda i, e: [(1.06 * ws[i][0] * math.cos(a), hals[i][0] + e * math.sin(a) * -(hals[i + 1][1] - hals[i - 1][1]), hals[i][1] + e * math.sin(a) * (hals[i + 1][0] - hals[i - 1][0])) for a in [math.tau * k / 24 for k in range(25)]]
    i = 23
    d = Vector((hals[i + 1][0] - hals[i - 1][0], hals[i + 1][1] - hals[i - 1][1])).length
    b.tube(halfter(i, 1.06 * ws[i][1] / d), .005, "leder", 8)
    r = random.Random(2)
    for k in range(120):                                       # Mähne: kurze Wollfransen vom Schopf bis zum Widerrist
        t = k / 120 * 18
        j = int(t)
        y, z = hals[j][0] + (hals[j + 1][0] - hals[j][0]) * (t - j), hals[j][1] + (hals[j + 1][1] - hals[j][1]) * (t - j)
        dy, dz = hals[j + 1][0] - hals[j][0], hals[j + 1][1] - hals[j][1]
        L = math.hypot(dy, dz)
        ny, nz, h_ = -dz / L, dy / L, ws[j][1]
        if nz < 0 or (ny < 0 and abs(ny) > .9):
            ny, nz = -ny, -nz
        s = r.choice((-1, 1))
        p0 = Vector((r.uniform(-.008, .008), y + ny * h_ * .96, z + nz * h_ * .96))
        b.tube(fein([p0, p0 + Vector((s * .016, ny * .022, .014)), p0 + Vector((s * r.uniform(.036, .050), ny * .012, -.022)), p0 + Vector((s * r.uniform(.044, .058), -.002, -.062 - r.uniform(0, .02)))], 3), .0055, "wolle_senf", 6)
    for k in range(26):                                        # Schweif
        a = math.tau * k / 26
        o = Vector((.014 * math.cos(a), 0, .014 * math.sin(a))) * (1 if k % 2 else .5)
        b.tube(fein([Vector((0, .285, .50)) + o * .6, Vector((0, .345, .50)) + o * 1.4, Vector((0, .385, .42)) + o * 2, Vector((0, .385 + r.uniform(-.015, .015), .29 + r.uniform(-.02, .02))) + o * 1.2], 3), .006, "wolle_senf", 6)
    def sattel(u, v):                                          # Sattel folgt dem Rücken, vorn und hinten hochgezogen
        a = (u - .5) * 2.5
        y = -.115 + .26 * v
        lift = .050 * (abs(2 * v - 1) ** 3.5) * math.cos(a) ** 2
        return (.119 + .002) * math.sin(a), y, .489 + (.119 + .004) * math.cos(a) + lift
    slab(b, sattel, 16, 14, .016, "leder", "leder")
    b.tube([(.121 * math.sin(a), .02, .489 + .121 * math.cos(a)) for a in [math.tau * k / 36 for k in range(37)]], .006, "leder", 8)
    b.tube([(-.165, -.235, .745), (.165, -.235, .745)], .013, "k_ziegel", 14)
    for s in (-1, 1):
        ball(b, s * .165, -.235, .745, .018, .018, .018, "k_ziegel", 14)
    b.tube([(-.185, -.10, .245), (.185, -.10, .245)], .011, "kiefer", 12)
    return b


def sitzsack(mat, seed=0):
    """Tropfenförmiger Sitzsack aus sechs Stoffbahnen mit Kappnähten, Falten und eingesessener Kuhle."""
    b, n, m = MeshBuilder(), 72, 30
    rings = []
    for j in range(m + 1):
        t = j / m
        a = -HALF + math.pi * t
        rr = max(math.cos(a), 0) ** .72 * (.40 - .10 * max(math.sin(a), 0))
        zz = .235 + (.235 if a < 0 else .33) * math.copysign(abs(math.sin(a)) ** (.75 if a < 0 else 1.15), a)
        ring = []
        for k in range(n):
            f = math.tau * k / n
            p = Vector((math.cos(f), math.sin(f), 0))
            naht = -.014 * math.exp(-((((f * 6 / math.tau + .5) % 1) - .5) / .035) ** 2) * math.cos(a)
            falten = .012 * math.sin(f * 11 + 5 * noise.noise(Vector((p.x * 1.5, p.y * 1.5, zz * 6 + seed)))) * max(0, math.sin(math.pi * min(t * 1.5, 1))) * (.4 + noise.noise(Vector((p.x * 2, p.y * 2, zz * 3 + seed))))
            beule = .030 * noise.noise(Vector((p.x * 1.6 + seed, p.y * 1.6, zz * 4)))
            r = max(rr + naht + falten + beule * min(1, rr / .1), .002)
            x, y, z = r * p.x, r * p.y + .10 * max(0, zz - .25) / .3 * .5, zz
            mul = math.exp(-((x / .20) ** 2 + ((y + .20) / .17) ** 2))
            z -= .16 * mul * max(0, (zz - .22) / .3)
            ring.append((x, y, max(z, 0)))
        rings.append(ring)
    loft(b, rings, mat)
    for q in range(6):                                         # Kappnähte
        k = int((q) * n / 6) % n
        pts = [rings[j][k] for j in range(4, m - 1)]
        c = [Vector(p) + Vector((p[0], p[1], 0)).normalized() * .003 for p in pts]
        b.tube(c, .0035, mat, 6)
    x, y, z = rings[-1][0]
    b.tube(fein([(0, y - .035, z - .012), (0, y - .02, z + .035), (0, y + .02, z + .035), (0, y + .035, z - .012)]), .007, "leder", 8)
    return b


def puppenhaus():
    """Dreigeschossiges Puppenhaus, vorn offen, möbliert; Ursprung links hinten unten, 0,86 m breit."""
    b, w, d, t = MeshBuilder(), .86, .32, .012
    lv = (.0, .285, .560)
    for z in lv:
        b.box(0, -d, z, w, 0, z + t, "kiefer")
    b.box(-.015, -d - .015, 0, w + .015, .0, .004, "k_grau")
    for x in (0, w - t):
        for k in (0, 1):
            z0 = lv[k] + t
            win = rect(-d * .72, z0 + .09, -d * .34, z0 + .21)
            b.prism(rect(-d, z0, 0, lv[k + 1]), [win], x, x + t, side(), "k_creme")
            b.sweep(win, [(-.006, -.004), (.010, -.004), (.010, t + .004), (-.006, t + .004)], lambda u, v, q, x=x: (x + q, u, v), "k_taube", closed=True)
            b.box(x + .003, -d * .53 - .003, z0 + .09, x + .009, -d * .53 + .003, z0 + .21, "k_taube")
    for k, (m0, m1) in enumerate((("papier_salbei", "wand_sonne"), ("papier_taube", "wand_rosa"))):
        z0 = lv[k] + t
        b.box(t, -.006, z0, w * .52, 0, lv[k + 1], m0)
        b.box(w * .52, -.006, z0, w - t, 0, lv[k + 1], m1)
        b.prism(rect(-d, z0, 0, lv[k + 1]), [rect(-d * .75, z0 + .001, -d * .45, z0 + .19)], w * .52 - .005, w * .52 + .005, side(), "k_creme")
    top = lv[2] + t
    b.prism([(t, top), (w - t, top), (w / 2, top + .30)], [], 0, .008, lambda u, v, q: (u, -q, v), "wand_sonne")
    sl = math.hypot(w / 2 + .05, .335)
    a = math.atan2(.335, w / 2 + .05)
    for s in (-1, 1):                                          # Dach mit Schindelreihen
        M = Matrix.Translation((w / 2, 0, top + .325)) @ Matrix.Rotation(s * a, 4, "Y")
        q = MeshBuilder()
        q.box(0 if s > 0 else -sl, -d - .02, -.012, sl if s > 0 else 0, .012, 0, "kiefer")
        for i in range(9):
            u0, u1 = sl * i / 9, sl * (i + 1) / 9 + .012
            for j in range(9):
                y0 = -d - .02 + j * (d + .032) / 9
                x0, x1 = sorted((s * u0, s * u1))
                q.box(x0, y0 + .001, .001 + (.003 if j % 2 else 0), x1, y0 + (d + .032) / 9 - .001, .007 + (.003 if j % 2 else 0), "k_ziegel")
        b.add(q, M)
    b.box(w * .70, -.18, top + .10, w * .70 + .055, -.12, top + .34, "k_ziegel_hell")
    b.box(w * .70 - .006, -.186, top + .34, w * .70 + .061, -.114, top + .352, "k_creme")
    def stuehlchen(x, y, z, r, m):
        q = MeshBuilder()
        for sx in (-1, 1):
            for sy in (-1, 1):
                q.tube([(sx * .018, sy * .018, 0), (sx * .018, sy * .018, .045 if sy < 0 else .10)], .0025, "kiefer", 6)
        q.box(-.022, -.022, .045, .022, .022, .050, m)
        q.box(-.020, .015, .072, .020, .020, .098, m)
        b.add(q, T_(x, y, z, r))
    def tischchen(x, y, z):
        b.lathe([(.002, z + .070), (.060, z + .070), (.062, z + .073), (.060, z + .076), (.002, z + .076)], x, y, "kiefer", 28)
        b.lathe([(.030, z), (.024, z + .006), (.006, z + .012), (.006, z + .070)], x, y, "kiefer", 16)
        b.lathe([(.006, z + .076), (.012, z + .080), (.014, z + .092), (.011, z + .092), (.004, z + .080)], x, y, "k_taube", 14)
    z = t
    tischchen(.24, -.17, z)
    for k in range(3):
        f = k * 2.1 + .4
        stuehlchen(.24 + .078 * math.cos(f), -.17 + .078 * math.sin(f), z, f - HALF, KF[k])
    b.box(.04, -.06, z, .14, -.008, z + .11, "k_salbei"); b.box(.038, -.064, z + .11, .142, -.006, z + .116, "kiefer")
    for x in (.065, .115):
        b.lathe([(.013, z + .116), (.013, z + .119)], x, -.034, "lack_schwarz", 14)
    x0 = .56                                                   # Sofa, Teppich, Stehlampe
    q = MeshBuilder()
    mo.pillow(q, 0, -.040, .032, .20, .085, .045, "stoff_taube"); mo.pillow(q, 0, -.004, .068, .20, .080, .035, "stoff_taube", 1.35)
    for s in (-1, 1):
        mo.pillow(q, s * .100, -.034, .048, .035, .09, .065, "stoff_taube")
        mo.pillow(q, s * .055, -.030, .075, .05, .045, .02, "stoff_senf", 1.0, s * .3)
    b.add(q, T_(.69, -.05, z))
    b.lathe([(.085, z), (.088, z + .002), (.085, z + .004), (.002, z + .004)], .67, -.20, "wolle_ziegel", 32)
    b.lathe([(.022, z), (.020, z + .005), (.003, z + .008), (.003, z + .15)], .53 - .02 + .0, -.05, "messing", 12)
    b.lathe([(.028, z + .145), (.018, z + .185)], .51, -.05, "papier_creme", 18)
    z = lv[1] + t                                              # Schlafzimmer, Bad
    q = MeshBuilder()
    q.box(-.055, -.005, 0, .055, .003, .085, "kiefer"); q.box(-.052, -.19, .015, .052, -.005, .030, "kiefer"); q.box(-.055, -.196, 0, .055, -.190, .050, "kiefer")
    mo.pillow(q, 0, -.10, .040, .10, .185, .028, "stoff_weiss"); mo.pillow(q, 0, -.125, .050, .112, .135, .026, "stoff_ziegel"); mo.pillow(q, 0, -.035, .060, .075, .045, .022, "stoff_weiss")
    b.add(q, T_(.10, -.02, z)); b.add(q, T_(.27, -.02, z))
    b.box(.165, -.05, z, .205, -.012, z + .05, "kiefer"); b.lathe([(.010, z + .05), (.004, z + .055), (.004, z + .070), (.014, z + .070), (.008, z + .090)], .185, -.03, "papier_senf", 14)
    b.box(.375, -.10, z, .435, -.010, z + .19, "k_salbei"); b.box(.3735, -.054, z + .01, .375, -.052, z + .18, "k_grau")
    loft(b, [ellipse_ring(.66, -.09, .085 * k, .042 * k, zz, 2.6, 32) for k, zz in ((.72, z + .004), (.92, z + .03), (1.0, z + .060), (.90, z + .060), (.80, z + .030), (.55, z + .015))], "porzellan")
    b.lathe([(.016, z), (.008, z + .01), (.008, z + .058), (.026, z + .066), (.028, z + .076), (.022, z + .076), (.004, z + .068)], .80, -.05, "porzellan", 18)
    b.lathe([(.050, z), (.052, z + .002), (.002, z + .003)], .66, -.20, "wolle_senf", 28)
    z = top                                                    # Dachboden: Truhe, Bär
    b.box(.34, -.12, z, .46, -.05, z + .055, "eiche_dunkel"); b.box(.336, -.124, z + .055, .464, -.046, z + .064, "kiefer")
    b.add(_klein(teddy("stoff_senf"), .28), T_(.53, -.13, z, .3))
    return b


def _klein(b, k):
    b.v = [(x * k, y * k, z * k) for x, y, z in b.v]
    return b


# ---- Aquarium ----------------------------------------------------------------------------------------------------------------
TANK = (1.00, .40, .50)                                        # Breite, Tiefe, Höhe des Beckens
SCHRANK = .72


def aquarium():
    """Aquarium auf Unterschrank, Rückseite y = 0, mit Kies, Steinen, Wurzel und Pflanzen. Fische kommen aus schule.gd."""
    b, r = MeshBuilder(), random.Random(6)
    w, d, hh = TANK
    z = SCHRANK
    b.box(.04, -d + .03, 0, w - .04, -.02, .07, "k_grau")
    b.box(0, -d - .01, .07, w, 0, z - .025, "kiefer")
    b.box(-.015, -d - .025, z - .025, w + .015, 0, z, "kiefer")
    for x in (.015, w / 2 + .005):
        b.box(x, -d - .028, .085, x + w / 2 - .02, -d - .010, z - .040, "k_senf")
        kx = w / 2 + (-.045 if x < w / 2 else .045)
        ball(b, kx, -d - .040, .46, .013, .013, .013, "messing", 12)
    g = .006
    for q in ((0, -d, w, -d + g), (0, -g, w, 0), (0, -d + g, g, -g), (w - g, -d + g, w, -g)):
        b.box(q[0], q[1], z, q[2], q[3], z + hh, "aquariumglas")
    for x in (0, w):
        for y in (-d, 0):
            b.box(x - .006, y - .006, z, x + .006, y + .006, z + hh, "k_grau")
    for zz in (z, z + hh - .012):
        for q in ((-.008, -d - .008, w + .008, -d + .010), (-.008, -.010, w + .008, .008), (-.008, -d, .010, 0), (w - .010, -d, w + .008, 0)):
            b.box(q[0], q[1], zz, q[2], q[3], zz + .018, "k_grau")
    b.box(-.008, -d - .008, z + hh + .006, w + .008, .008, z + hh + .050, "k_grau")
    b.box(.06, -d + .08, z + hh + .002, w - .06, -.08, z + hh + .006, "leuchtweiss")
    b.box(g, -.012, z + .01, w - g, -.008, z + hh - .02, "k_nacht")
    N, M = 28, 12                                              # Kiesbett mit Wellen
    for i in range(N):
        for j in range(M):
            P = lambda a, c: (g + (w - 2 * g) * a / N, -d + g + (d - 2 * g) * c / M, z + .045 + .030 * c / M + .016 * noise.noise(Vector((a * .35, c * .5, 2))))
            b.face([P(i, j), P(i + 1, j), P(i + 1, j + 1), P(i, j + 1)], "sand_fein", True, True)
    b.face([(g, -d + g + .0005, z + .01), (w - g, -d + g + .0005, z + .01), *[(g + (w - 2 * g) * a / N, -d + g + .0005, z + .045 + .016 * noise.noise(Vector((a * .35, 0, 2)))) for a in range(N, -1, -1)]], "sand_fein", False, True)
    for x, y, s in ((.22, -.17, .055), (.30, -.13, .040), (.17, -.12, .036), (.74, -.15, .062), (.66, -.12, .040)):
        ball(b, x, y, z + .06 + s * .4, s, s * .8, s * .75, "granit", 18, .5, x * 9)
    b.tube(fein([(.44, -.20, z + .06), (.50, -.17, z + .15), (.58, -.18, z + .20), (.68, -.20, z + .24)], 5), .013, "eiche_dunkel", 10)
    b.tube(fein([(.51, -.17, z + .16), (.50, -.13, z + .23), (.46, -.12, z + .30)], 4), .008, "eiche_dunkel", 8)
    for x, y, n, h0, m in ((.10, -.10, 16, .34, "wasserpflanze"), (.36, -.08, 14, .26, "wasserpflanze_hell"), (.88, -.10, 20, .36, "wasserpflanze"), (.60, -.07, 12, .22, "wasserpflanze_hell"), (.80, -.24, 12, .13, "wasserpflanze_hell"), (.28, -.26, 10, .10, "wasserpflanze")):
        for k in range(n):
            a, l = r.uniform(0, math.tau), h0 * r.uniform(.6, 1.1)
            x0, y0 = x + r.uniform(-.045, .045), max(min(y + r.uniform(-.03, .03), -.04), -d + .04)
            ph, br = r.uniform(0, 6), r.uniform(.005, .010)
            lx, ly = math.cos(a) * l * .22, math.sin(a) * l * .12
            pts = [(min(max(x0 + lx * t * t + .012 * math.sin(5 * t + ph), .02), w - .02), min(max(y0 + ly * t * t, -d + .02), -.02), z + .055 + l * t) for t in [q / 9 for q in range(10)]]
            ca, sa = math.cos(ph), math.sin(ph) * .6
            for q in range(9):
                f0, f1 = [br * math.sin(math.pi * min(.12 + .88 * t, .985)) ** .6 for t in (q / 9, (q + 1) / 9)]
                p, s = pts[q], pts[q + 1]
                b.face([(p[0] - ca * f0, p[1] - sa * f0, p[2]), (p[0] + ca * f0, p[1] + sa * f0, p[2]), (s[0] + ca * f1, s[1] + sa * f1, s[2]), (s[0] - ca * f1, s[1] - sa * f1, s[2])], m, True, True)
    b.box(g + .001, -d + g + .001, z + hh - .052, w - g - .001, -.014, z + hh - .050, "aquariumglas")
    return b


def fisch(farbe, streif):
    """Zierfisch, 6 cm, schwimmt nach -y."""
    b = MeshBuilder()
    path = [(-.030 + .052 * i / 10, 0) for i in range(11)]
    secs = [(.0085 * math.sin(math.pi * min(.06 + .92 * i / 10, 1)) ** .7 * (1 - .5 * (i / 10) ** 3) + .0006, .0145 * math.sin(math.pi * min(.05 + .90 * i / 10, 1)) ** .75 + .0008) for i in range(11)]
    for i in range(10):
        q = MeshBuilder()
        bezug(q, path[i:i + 2], secs[i:i + 2], streif if i in (3, 6) else farbe, 18)
        q.f, q.m, q.s = q.f[:-2], q.m[:-2], [True] * (len(q.s) - 2)
        b.add(q)
    ball(b, 0, -.0292, 0, secs[0][0], .0022, secs[0][1], farbe, 18)
    F = lambda pts, m: b.face([(0, y, z) for y, z in pts], m, False, True)
    F([(.019, .002), (.040, .016), (.035, 0), (.040, -.016), (.019, -.002)], streif)
    F([(-.012, .013), (.000, .024), (.014, .018), (.011, .008)], streif)
    F([(-.004, -.013), (.010, -.021), (.013, -.008)], streif)
    for s in (-1, 1):
        b.face([(s * .008, -.012, -.002), (s * .014, -.002, -.008), (s * .013, 0, .001)], streif, False, True)
        ball(b, s * .0058, -.0225, .003, .0016, .0026, .0026, "lack_schwarz", 10)
    return b


# ---- Kaufladen und Kinderbad ----------------------------------------------------------------------------------------------------
def kaufladen(w=1.20):
    """Marktstand für Kinder: Theke mit schrägen Kisten, Regalrückwand, gestreifte Stoffmarkise. Front nach -y, Ursprung links hinten."""
    b = MeshBuilder()
    for x in (0, w - .035):
        b.box(x, -.62, 0, x + .035, -.585, .60, "kiefer")
        b.box(x, -.035, 0, x + .035, 0, 1.52, "kiefer")
        b.box(x, -.585, .10, x + .035, -.035, .14, "kiefer")
        b.box(x, -.585, .555, x + .035, -.035, .60, "kiefer")
        b.tube([(x + .0175, -.60, .60), (x + .0175, -.60, 1.36)], .013, "kiefer", 12)
    M = T_(.035, -.585)
    boards(b, M, 0, w - .07, .08, .56, "k_salbei", .095)
    b.box(-.02, -.66, .60, w + .02, .0, .625, "kiefer")
    b.box(.035, -.56, .14, w - .035, -.035, .155, "kiefer")
    for z in (.92, 1.20):
        b.box(.035, -.19, z, w - .035, -.01, z + .016, "kiefer")
        b.box(.035, -.195, z + .016, w - .035, -.187, z + .045, "k_salbei")
    b.box(.035, -.012, .625, w - .035, 0, 1.50, "k_creme")
    n = 10                                                     # Markise, leicht durchhängend, mit Volant
    for i in range(n):
        m = ("stoff_ziegel", "stoff_weiss")[i % 2]
        x0, x1 = -.05 + (w + .10) * i / n, -.05 + (w + .10) * (i + 1) / n
        f = lambda u, v, x0=x0, x1=x1: (x0 + (x1 - x0) * u, .01 - .72 * v, 1.545 - .20 * v - .022 * math.sin(math.pi * v))
        mo.cloth(b, f, 2, 10, m)
        g = lambda u, v, x0=x0, x1=x1: (x0 + (x1 - x0) * u, -.71 - .006 * v, 1.345 - v * (.055 + .035 * math.sin(math.pi * u)))
        mo.cloth(b, g, 8, 2, m)
    b.tube([(-.05, -.712, 1.345), (w + .05, -.712, 1.345)], .011, "kiefer", 10)
    b.tube([(-.05, .0, 1.540), (w + .05, .0, 1.540)], .011, "kiefer", 10)
    b.box(.90, -.36, .625, 1.12, -.18, .665, "k_taube")        # Waage
    b.box(.985, -.29, .665, 1.035, -.25, .745, "k_taube")
    b.lathe([(.012, .745), (.075, .752), (.100, .775), (.104, .778), (.098, .776), (.070, .757), (.002, .752)], 1.01, -.27, "messing", 28)
    q = MeshBuilder()
    q.lathe([(.036, 0), (.038, .004), (.038, .008), (.002, .008)], 0, 0, "k_creme", 24)
    b.add(q, Matrix.Translation((1.01, -.29, .705)) @ Matrix.Rotation(HALF, 4, "X"))
    b.tube([(1.01, -.2995, .705), (1.028, -.2995, .725)], .0018, "k_ziegel", 6)
    return b


def set_kaufladen(H, x, y, rot):
    from laeden import Ort
    o = Ort(H, x, y, 0, rot)
    o.fix(piece("kaufladen", kaufladen, .002))
    r = random.Random(12)
    for i, (n, sc, st) in enumerate((("food_apple_01", .62, .062), ("lemon", .62, .060), ("food_pears_asian_01", .62, .064))):
        o.fix(piece("ladenkiste", ladenkiste, .001), .04 + i * .285, -.63, .627, solid=False)
        for a in range(4):
            for c in range(3):
                o.p(n, .04 + i * .285 + .036 + a * .062, -.63 + .04 + c * .066, .640 + r.uniform(0, .008), r.uniform(0, 360), scale=sc, solid=False)
    o.p("wicker_basket_02", .22, -.10, .937, 10, scale=.24, solid=False)
    o.p("bananas", .22, -.10, .985, 40, scale=.55, solid=False)
    for i in range(4):
        o.p("croissant", .52 + i * .12, -.10, .937, 60 + i * 9, scale=.62, solid=False)
    o.p("russian_food_cans_01", .35, -.10, 1.217, 0, scale=.62, solid=False)
    o.p("wooden_bowl_01", .95, -.10, 1.217, 0, scale=.5, solid=False)


def ladenkiste():
    b, w, d, hh = MeshBuilder(), .265, .22, .075
    for y in (0, d - .008):
        for z in (.004, .042):
            b.box(0, y, z, w, y + .008, z + .030, "kiefer")
    for x in (0, w - .010):
        b.box(x, .008, 0, x + .010, d - .008, hh, "kiefer")
    b.box(.010, .008, 0, w - .010, d - .008, .008, "kiefer")
    return b


def handtuchleiste(n=8, p=.20, zahn=True):
    """Hakenleiste mit kleinen Handtüchern und Zahnputzbechern."""
    b = MeshBuilder()
    w = n * p
    b.prism(rrect(0, 0, w, .10, .02), [], 0, -.020, lambda u, v, d: (u, d, v), "kiefer")
    b.box(0, -.10, .22, w, 0, .236, "kiefer")
    for x in (.05, w - .07):
        b.prism([(0, .12), (0, .22), (-.09, .22)], [], x, x + .018, side(), "kiefer")
    for i in range(n):
        x, m = (i + .5) * p, KS[i % 4]
        b.tube(fein([(x, -.018, .05), (x, -.055, .045), (x, -.062, .068)], 4), .006, "messing", 8)
        ball(b, x, -.062, .070, .009, .009, .009, "messing", 10)
        def tuch(u, v, x=x, i=i):
            s = (u - .5)
            k = .30 + .70 * min(1, v * 2.2) ** .6
            f = .016 * math.cos(s * 19 + i) * (1.1 - .5 * v) + .010 * math.sin(s * 9 + i * 2)
            return x + s * .155 * k, -.040 - f - .012 * v, .062 - .36 * v - (.018 * abs(s) * 2 if v < .1 else 0)
        mo.cloth(b, tuch, 22, 16, m)
        mo.cloth(b, lambda u, v: tuch(u, .84 + .05 * v)[0:1] + (tuch(u, .84 + .05 * v)[1] - .002,) + tuch(u, .84 + .05 * v)[2:], 22, 2, "stoff_weiss")
        c = KF[(i + 1) % 4]
        b.lathe([(.024, .236), (.026, .240), (.030, .310), (.031, .312), (.028, .312), (.024, .244), (.002, .244)], x, -.050, c, 18)
        if zahn:
            b.tube([(x + .006, -.052, .246), (x + .024, -.046, .372)], .0032, "k_creme", 6)
    return b


def tritthocker():
    b = MeshBuilder()
    b.prism(rrect(-.18, -.12, .18, .12, .035), [rrect(-.045, -.012, .045, .012, .011)], .165, .187, plan(), "kiefer")
    for s in (-1, 1):
        b.prism([(-.105, 0), (-.045, 0), (-.030, .05), (.030, .05), (.045, 0), (.105, 0), (.095, .165), (-.095, .165)], [], s * .135 - .010, s * .135 + .010, side(), "k_senf")
    b.box(-.125, -.010, .08, .125, .010, .165, "kiefer")
    return b


def badematte(mat="wolle_taube"):
    b = MeshBuilder()
    b.prism(rrect(-.35, -.225, .35, .225, .05), [], 0, .012, plan(), mat)
    b.tube([(*p, .008) for p in rrect(-.33, -.205, .33, .205, .04) + rrect(-.33, -.205, .33, .205, .04)[:1]], .006, "wolle_creme", 6)
    return b


def kabinentuer(mat):
    """Niedrige WC-Tür fürs Kinderbad, Bänder links."""
    b = MeshBuilder()
    b.prism(rrect(.006, .16, .764, 1.14, .05), [[(.385 + .055 * math.cos(math.tau * k / 24), .92 + .055 * math.sin(math.tau * k / 24)) for k in range(24)]], 0, .024, lambda u, v, d: (u, d, v), mat)
    for z in (.30, .98):
        b.box(-.004, -.006, z, .05, .030, z + .03, "edelstahl")
    for s in (-.018, .042):
        ball(b, .71, s, .66, .018, .014, .018, "messing", 14)
    return b
