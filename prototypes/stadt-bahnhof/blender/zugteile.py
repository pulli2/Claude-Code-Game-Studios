"""Gemeinsame Bauteile aller Schienenfahrzeuge: Wagenkasten, Fenster, Türen, Drehgestelle, Puffer, Kupplung, Stromabnehmer, Sitze.

Koordinaten: x rechts, y nach vorn, z nach oben; Ursprung auf Schienenoberkante in Wagenmitte. Spurweite 1,435 m.
"""
import math

import numpy as np

from bahnkern import *  # noqa: F403

SPUR = .7525                                                            # Mitte Schienenkopf


class Kasten:
    """Wagenkasten aus einem Querschnitt mit gerundeten Enden.

    ende: je Seite dict(r=Eckradius, dom=Wölbung, neig=[(z, Rücksprung), ...], cz=Mittelpunkt der Stirnfläche)."""

    def __init__(self, sch, y0, y1, vorn=None, hinten=None):
        self.s, self.Y = sch, {1: y1, -1: -y0}
        std = dict(r=.06, dom=.0, neig=None, cz=None, t=None)          # t: Tiefe der Eckrundung in Längsrichtung
        self.e = {1: {**std, **(vorn or {})}, -1: {**std, **(hinten or {})}}
        for g in self.e.values():
            q = g["neig"]
            g["f"] = pchip([a[0] for a in q], [a[1] for a in q]) if q else (lambda z: np.zeros_like(np.asarray(z, float)))
            g["t"] = g["r"] if g["t"] is None else g["t"]
            g["cz"] = g["cz"] if g["cz"] is not None else sch.cz
        z = np.linspace(sch.zb, sch.zt, 200)
        self.k = {}
        for e in (1, -1):
            k = self.kante(e, z)
            self.k[e] = (float(k.min()) - .25, float(k.max()))

    def kante(self, e, z):
        """Abstand von der Wagenmitte, an dem die Seitenwand in die Stirnrundung übergeht."""
        g = self.e[e]
        return self.Y[e] - g["dom"] - g["t"] - g["f"](z)

    def S(self, u, v):
        u, v = np.broadcast_arrays(np.asarray(u, float), np.asarray(v, float))
        x, z = self.s.xz(v)
        y = u.copy()
        for e in (1, -1):
            a, c = self.k[e]
            t = (u * e - a) / (c - a)
            y = np.where(t > 0, e * (a + t * (self.kante(e, z) - a)), y)
        return np.stack([x, y, z], -1)

    def stirn(self, e):
        """Stirnhaut (p, v): p 0..1 Fläche, 1..2 Eckrundung."""
        g = self.e[e]
        q0 = 1 - g["r"] / self.s.w

        def S(p, v):
            p, v = np.broadcast_arrays(np.asarray(p, float), np.asarray(v, float))
            X, Z = self.s.xz(v)
            a = np.clip(p - 1, 0, 1.2) * HALF
            q = np.where(p < 1, p * q0, q0 + (1 - q0) * np.sin(a))
            z = g["cz"] + q * (Z - g["cz"])
            y = self.Y[e] - g["dom"] * q * q - g["t"] * (1 - np.cos(a)) - g["f"](z)
            return np.stack([q * X, e * y, z], -1)
        return S

    def auf_stirn(self, e, pts, step=.08):
        """Umriss (x, z) der Vorderansicht -> Hautkoordinaten der Stirn."""
        g = self.e[e]
        P = np.array(dense(pts, step))
        v = np.linspace(0, self.s.V, 1500)
        X, Z = self.s.xz(v)
        w = np.arctan2(X, Z - g["cz"])
        a = np.arctan2(np.abs(P[:, 0]), P[:, 1] - g["cz"])
        vv = np.interp(a, w, v)
        X, Z = self.s.xz(vv)
        q = np.hypot(P[:, 0], P[:, 1] - g["cz"]) / np.hypot(X, Z - g["cz"])
        q0 = 1 - g["r"] / self.s.w
        p = np.where(q < q0, q / q0, 1 + np.arcsin(np.clip((q - q0) / (1 - q0), 0, 1)) / HALF)
        return [(float(a), float(c)) for a, c in zip(p, vv * np.where(P[:, 0] < 0, -1, 1))]

    def stirn_flaeche(self, e, pts, step=.1):
        """Wie auf_stirn, für Flächen unterhalb des Mittelpunkts: an der unteren Naht (x = 0) in zwei Hälften geteilt."""
        if min(p[1] for p in pts) >= self.e[e]["cz"] or not (min(p[0] for p in pts) < 0 < max(p[0] for p in pts)):
            return [self.auf_stirn(e, pts, step)]
        r = []
        for sg in (1, -1):
            q, n = [], len(pts)
            for i in range(n):
                (x0, z0), (x1, z1) = pts[i], pts[(i + 1) % n]
                a, b = x0 * sg >= 0, x1 * sg >= 0
                if a:
                    q.append((x0 if x0 else sg * 1e-5, z0))
                if a != b and x0 and x1:
                    q.append((sg * 1e-5, z0 + (z1 - z0) * x0 / (x0 - x1)))
            r.append(self.auf_stirn(e, q, step))
        return r

    def seite(self, y0, z0, y1, z1, r, sd, n=5):
        """Gerundetes Rechteck auf der Seitenwand sd (1 rechts, -1 links)."""
        a, b = self.s.v_z(z1), self.s.v_z(z0)
        l = dense(rrect(y0, a, y1, b, r, n), .5)
        return l if sd > 0 else [(p[0], -p[1]) for p in l]

    def seite_poly(self, pts, sd, r=0.0):
        """Vieleck (y, z) auf der Seitenwand."""
        l = [(y, self.s.v_z(z)) for y, z in (rounded(pts, r) if r else pts)]
        l = dense(l, .3)
        return l if sd > 0 else [(p[0], -p[1]) for p in l]

    def band(self, z0, z1, y0=None, y1=None):
        """Farbband an beiden Seiten."""
        y0 = -self.k[-1][1] if y0 is None else y0
        y1 = self.k[1][1] if y1 is None else y1
        a, b = self.s.v_z(z1), self.s.v_z(z0)
        return [[(y0, s * a), (y1, s * a), (y1, s * b), (y0, s * b)] for s in (1, -1)]

    def haut(self, b, mat, holes=(), regions=(), thick=0.0, innen="zug_innen", step=2.0, enden=(True, True), stirn_loch=((), ()), stirn_reg=((), ()), stirn_mat=None):
        n = max(2, round((self.k[1][1] + self.k[-1][1]) / step))
        us = np.linspace(-self.k[-1][1], self.k[1][1], n + 1)
        us = sorted(set(us.tolist()) | {self.k[1][0], -self.k[-1][0]})
        vs = self.s.grid()
        b.skin(self.S, us, vs, mat, holes=holes, regions=regions, flip=True, near=.012)
        if thick:
            vi = self.s.v_z(1.0)
            b.skin(self.S, us, [v for v in vs if abs(v) < vi], innen, holes=holes, offset=-thick, flip=True, near=.012)
            q = Netz()
            q.add(b)
        ps = [.004, .25, .5, .75, 1.0] + [1 + i / 6 for i in range(1, 7)]
        for i, e in enumerate((1, -1)):
            if enden[i]:
                b.skin(self.stirn(e), ps, vs, stirn_mat or mat, holes=stirn_loch[i], regions=stirn_reg[i], flip=e < 0, near=.012)


def innenhaut(b, K, mat, d, z0, y0, y1, holes=(), step=2.0, flip=False):
    """Innenverkleidung im Abstand d hinter der Außenhaut, von der Höhe z0 aufwärts."""
    vm = K.s.v_z(z0)
    vs = np.array(K.s.grid())
    vs = np.concatenate([[-vm], vs[np.abs(vs) < vm - .01], [vm]])
    us = np.linspace(y0, y1, max(2, round((y1 - y0) / step)) + 1)
    b.skin(K.S, us, vs, mat, holes=holes, offset=-d, flip=True, near=.012)
    # Blick von innen: Normalen umkehren
    b.N[-1] = -b.N[-1]
    b.F[-1] = b.F[-1][:, ::-1]


def innenstirn(b, K, e, mat, d, holes=(), z0=1.2):
    """Verkleidung hinter der Stirnwand, von innen sichtbar."""
    vm = K.s.v_z(z0)
    q = Netz().skin(K.stirn(e), [.004, .25, .5, .75, 1.0] + [1 + i / 6 for i in range(1, 7)], [v for v in K.s.grid() if abs(v) <= vm + .15], mat, holes=holes, offset=-d, flip=e < 0, near=.012)
    q.N, q.F = [-n for n in q.N], [f[:, ::-1] for f in q.F]
    b.add(q)


def scheibe(b, S, loop, flip, tief=.022, dick=.07, glas="glas_zug", rand="zug_gummi", breite=.022, uv=1.0, innen=True):
    """Fenster in einem Ausschnitt: Gummiprofil, Laibung, Scheibe."""
    g = grow(loop, breite)
    us = np.array(loop)
    lo, hi = us.min(0) - .1, us.max(0) + .1
    U, V = np.linspace(lo[0], hi[0], 5), np.linspace(lo[1], hi[1], 7)
    b.skin(S, U, V, rand, holes=[loop], outline=[g], offset=.003, flip=flip, near=.004)
    b.rim(S, g, .003, -.002, rand, flip=flip, out=True)
    b.rim(S, loop, .003, -dick, rand, flip=flip)
    b.skin(S, U, V, glas, outline=[loop], offset=-tief, flip=flip, near=.004)
    if innen:                                                           # Rahmen von innen
        k = Netz().skin(S, U, V, rand, holes=[loop], outline=[g], offset=-dick - .001, flip=flip, near=.004)
        k.N = [-n for n in k.N]
        k.F = [f[:, ::-1] for f in k.F]
        b.add(k)


# ---- Räder und Drehgestelle ------------------------------------------------------------------------------------------
def radsatz(r, scheiben=2, mat="zug_radscheibe", speichen=0):
    """Radsatz mit Welle, Laufkränzen, Spurkranz und Bremsscheiben; Ursprung in Achsmitte, Achse entlang x."""
    b = Netz()
    b.revolve([(1e-4, -.98), (.075, -.98), None, (.075, -.80), None, (.095, -.80), (.095, -.60), None, (.082, -.58), (.080, 0), (.082, .58), None, (.095, .60), (.095, .80), None, (.075, .80), None, (.075, .98), None, (1e-4, .98)], "zug_welle", 18, "x")
    for sg in (-1, 1):
        q = Netz()
        q.revolve([(r - .075, .815), None, (r - .010, .815)], mat, 56, "x")
        q.revolve([(r - .010, .815), (r, .806), None, (r + .004, .725), (r + .012, .712), (r + .028, .700)], "zug_lauf", 56, "x")
        q.revolve([(r + .028, .700), (r + .028, .688), (r + .018, .681), None, (r - .075, .680)], mat, 56, "x")
        if not speichen:
            q.revolve([(r - .075, .680), None, (r - .085, .700), (r - .12, .735), (r * .55, .755), (.16, .73), None, (.15, .66), None, (.095, .66)], mat, 40, "x")
            q.revolve([(.095, .835), None, (.145, .835), (.15, .80), (.17, .775), (r * .55, .785), (r - .12, .770), (r - .085, .80), (r - .075, .815)][::1], mat, 40, "x")
        q2 = Netz()
        q2.add(q, np.diag([sg, 1, 1, 1.0]))
        b.add(q2)
    for i in range(scheiben):
        x = (i - (scheiben - 1) / 2) * .50
        b.revolve([(.10, x - .055), None, (.31, x - .055), None, (.31, x - .035), None, (.13, x - .035)], "zug_bremse", 32, "x")
        b.revolve([(.13, x + .035), None, (.31, x + .035), None, (.31, x + .055), None, (.10, x + .055)], "zug_bremse", 32, "x")
        for k in range(18):
            a = TAU * k / 18
            b.rbox((x, .22 * math.cos(a), .22 * math.sin(a)), (.072, .15, .014), "zug_bremse", .002, 1, None) if False else b.add(Netz().rbox((0, .22, 0), (.072, .15, .014), "zug_bremse", .002, 1), at(x, 0, 0, 0, a))
    return b


def achslager(b, x, y, z, sg, mat="zug_dg"):
    """Achslagergehäuse mit Deckel, x = Außenkante innen."""
    T = at(x, y, z, HALF * sg)
    b.add(Netz().rbox((0, 0, 0), (.30, .20, .28), mat, .03, 3), T)
    q = Netz().revolve([(1e-4, .165), (.07, .162), (.095, .15), None, (.095, .10), None, (.125, .10), None, (.125, .06)], "zug_dg_hell", 24, "y")
    b.add(q, at(x, y, z, -HALF * sg))
    for i in range(6):
        a = TAU * i / 6
        zylinder(b, (x + sg * .10, y + .11 * math.cos(a), z + .11 * math.sin(a)), (x + sg * .115, y + .11 * math.cos(a), z + .11 * math.sin(a)), .011, "zug_schraube", 6)


def drehgestell(basis=2.5, r=.46, motor=False, h=.55, luft=True, mat="zug_dg"):
    """Modernes Drehgestell mit innenliegendem H-Rahmen, Schraubenfedern, Luftfedern, Dämpfern. Ursprung Mitte auf Schienenhöhe."""
    b = Netz()
    a = basis / 2
    E = a + .42
    for sg in (-1, 1):
        x0, x1 = sg * .93, sg * 1.09
        P = [(-E, h + .17), (-E, h + .29), (-a + .48, h + .29), (-.62, h + .10), (.62, h + .10), (a - .48, h + .29), (E, h + .29), (E, h + .17), (a - .42, h + .11), (.66, h - .10), (-.66, h - .10), (-a + .42, h + .11)]
        wange(b, rounded(P, .07, 5), x0, x1, mat, .010, glatt=40)
        for s2 in (-1, 1):
            y = s2 * a
            achslager(b, sg * 1.0, y, r, sg, mat)
            for k in (-1, 1):                                          # Primärfedern auf Tellern
                yy = y + k * .235
                feder(b, sg * 1.01, yy, r - .10, h + .18, .068, .024, 4.2, "zug_feder")
                zylinder(b, (sg * 1.01, yy, r - .13), (sg * 1.01, yy, r - .10), .092, mat, 20, .006)
                zylinder(b, (sg * 1.01, yy, r - .05), (sg * 1.01, yy, h + .12), .030, "zug_dg_hell", 12)
            b.rbox((sg * 1.01, y, r - .125), (.12, .62, .05), mat, .015, 2)
            # Dämpfer
            yy = y + s2 * .33
            zylinder(b, (sg * 1.14, yy, r - .06), (sg * 1.14, yy, h + .08), .035, "zug_daempfer", 14, .004)
            zylinder(b, (sg * 1.14, yy, h + .02), (sg * 1.14, yy, h + .24), .043, "zug_dg_hell", 14, .004)
            for zz in (r - .06, h + .25):
                zylinder(b, (sg * 1.06, yy, zz), (sg * 1.18, yy, zz), .022, "zug_schraube", 10)
            # Sandrohr, Kabel zum Lager, Schienenräumer
            b.tube([(sg * .80, y + s2 * .50, h + .15), (sg * .78, y + s2 * .56, .30), (sg * .765, y + s2 * .52, .09)], .017, "zug_dg_hell", 8)
            b.tube([(sg * 1.06, y - s2 * .10, h + .26), (sg * 1.17, y - s2 * .05, h + .12), (sg * 1.17, y, r + .10)], .009, "schlauch_zug", 6)
        # Luftfeder oder Schraubenfeder in der Mitte
        if luft:
            b.revolve([(.16, h + .10), (.21, h + .11), (.262, h + .15), (.275, h + .20), (.262, h + .25), (.21, h + .29), None, (.23, h + .29), (.23, h + .315), None, (.02, h + .315)], "zug_balg", 32, "z", (sg * 1.0, 0, 0))
        else:
            for k in (-.19, .19):
                feder(b, sg * 1.0, k, h + .08, h + .34, .095, .034, 3.6, "zug_feder", 12)
        # Drehdämpfer waagerecht
        zylinder(b, (sg * 1.18, -.62, h + .20), (sg * 1.18, -.05, h + .20), .036, "zug_daempfer", 14, .004)
        zylinder(b, (sg * 1.18, -.12, h + .20), (sg * 1.18, .32, h + .20), .024, "zug_dg_hell", 12)
        b.rbox((sg * 1.13, -.64, h + .16), (.12, .10, .18), mat, .015)
        b.rbox((sg * 1.14, .34, h + .26), (.12, .10, .20), mat, .015)
        b.tube([(sg * 1.10, -.30, h - .02), (sg * 1.11, .10, h - .05), (sg * 1.10, .55, h + .04), (sg * 1.10, a - .3, h + .24)], .013, "schlauch_zug", 6)
        b.rbox((sg * 1.105, 0, h + .0), (.03, .34, .11), "zug_schild", .004)
    for y in (-.30, .30):
        b.rbox((0, y, h + .02), (1.92, .20, .22), mat, .03, 3)
    for y in (-E + .06, E - .06):
        zylinder(b, (-.95, y, h + .23), (.95, y, h + .23), .05, mat, 14)
    for s2 in (-1, 1):                                                  # Bremszangen
        for x in (-.25, .25):
            b.rbox((x, s2 * (a - .37), r + .03), (.17, .16, .20), "zug_dg_hell", .02)
            for k in (-1, 1):
                b.rbox((x + k * .070, s2 * (a - .22), r + .02), (.022, .20, .15), "zug_bremse", .006)
        if motor:
            zylinder(b, (-.42, s2 * (a - .58), r + .08), (.34, s2 * (a - .58), r + .08), .245, "zug_dg_hell", 24, .02)
            b.rbox((.46, s2 * (a - .28), r + .03), (.20, .78, .42), mat, .08, 3)
            for i in range(9):
                b.revolve([(.245, 0), (.262, .004), (.262, .012), (.245, .016)], mat, 24, "x", (-.36 + i * .075, s2 * (a - .58), r + .08))
    b.rbox((0, 0, h - .04), (.24, .60, .16), mat, .03)
    return b


def y25(r=.46, basis=1.8, mat="zug_dg_rost"):
    """Güterwagen-Drehgestell der Bauart Y25: gegossene Wangen, Doppelfedern, Klotzbremse."""
    b = Netz()
    a = basis / 2
    for sg in (-1, 1):
        x0, x1 = sg * .92, sg * 1.06
        P = [(-a - .36, .60), (-a - .36, .72), (-a - .15, .80), (-.45, .80), (-.30, .70), (.30, .70), (.45, .80), (a + .15, .80), (a + .36, .72), (a + .36, .60), (a + .20, .56), (a + .20, .42), (a - .20, .42), (a - .22, .58), (.40, .44), (-.40, .44), (-a + .22, .58), (-a + .20, .42), (-a - .20, .42), (-a - .20, .56)]
        wange(b, rounded(P, .045, 4), x0, x1, mat, .012, holes=[rounded([(-.24, .50), (.24, .50), (.18, .62), (-.18, .62)], .04)], glatt=40)
        for s2 in (-1, 1):
            y = s2 * a
            achslager(b, sg * 1.0, y, r, sg, mat)
            b.rbox((sg * 1.0, y, r - .04), (.17, .60, .07), mat, .02)
            for k in (-1, 1):
                feder(b, sg * 1.0, y + k * .235, r, .70, .062, .028, 3.4, "zug_feder_rost")
                feder(b, sg * 1.0, y + k * .235, r + .01, .64, .036, .016, 5, "zug_feder_rost", 8, 5)
            for k in (-1, 1):                                          # Bremsklötze
                w = np.linspace(-.35, .35, 7)
                Q = [(y + k * (r + .005) * math.cos(t), r + (r + .005) * math.sin(t)) for t in w] + [(y + k * (r + .065) * math.cos(t), r + (r + .065) * math.sin(t)) for t in w[::-1]]
                wange(b, Q, sg * .715, sg * .795, "zug_bremse", .004)
                b.tube([(sg * .755, y + k * (r + .07), r), (sg * .755, y + k * (r + .09), .80)], .018, mat, 8)
        b.rbox((sg * 1.02, 0, .735), (.10, .20, .06), "zug_dg_hell", .012)
    P = [(-1.0, .60), (1.0, .60), (1.0, .72), (.35, .80), (-.35, .80), (-1.0, .72)]
    extrude(b, P, -.16, .16, mat, None, .012)
    zylinder(b, (0, 0, .78), (0, 0, .90), .17, mat, 24, .01)
    for y in (-a - .32, a + .32):
        b.rbox((0, y, .66), (1.90, .08, .12), mat, .015)
    for y in (-a - r - .06, -a + r + .06, a - r - .06, a + r + .06):
        zylinder(b, (-.76, y, r - .02), (.76, y, r - .02), .028, mat, 10)
    return b


# ---- Zug- und Stoßeinrichtung ------------------------------------------------------------------------------------------
def puffer(b, x, y, z, e, teller=(.45, .34), mat="zug_schwarz", l=.62):
    """Hülsenpuffer; y = Kopfstück, e Richtung."""
    T = at(x, y, z, 0 if e > 0 else math.pi)
    q = Netz()
    q.rbox((0, .015, 0), (.36, .03, .36), mat, .008)
    bolts(q, [(i * .135, .03, k * .135) for i in (-1, 1) for k in (-1, 1)], (0, 1, 0), .017, "zug_schraube")
    q.revolve([(.150, .03), (.135, .06), None, (.135, l * .58), None, (.115, l * .58)], mat, 28, "y")
    q.revolve([(.098, l * .5), None, (.098, l - .06), (.12, l - .035)], "zug_blank", 24, "y")
    w, h = teller[0] / 2, teller[1] / 2
    lp = [(w * math.copysign(abs(math.cos(t)) ** .62, math.cos(t)), h * math.copysign(abs(math.sin(t)) ** .62, math.sin(t))) for t in np.linspace(0, TAU, 40, endpoint=False)]
    ring = lambda k, yy, dome: [(px * k, yy - dome * ((px * k) ** 2 + (pz * k) ** 2) / (w * w), pz * k) for px, pz in lp]
    q.loft([ring(1, l - .038, 0), ring(1.0, l - .030, .006), ring(.985, l - .018, .012)], mat, cap0=True, cap1=False)
    q.loft([ring(.985, l - .018, .012), ring(.7, l - .004, .012), ring(.35, l, .012), ring(.02, l + .001, .012)], "zug_teller", cap0=False, cap1=True)
    b.add(q, T)


def haken(b, y, z, e, mat="zug_schwarz"):
    """Zughaken mit Schraubenkupplung, Bremsschläuche mit Hähnen."""
    T = at(0, y, z, 0 if e > 0 else math.pi)
    q = Netz()
    q.rbox((0, .02, 0), (.34, .04, .26), mat, .01)
    P = [(0, -.045), (.24, -.05), (.33, -.03), (.365, .03), (.35, .10), (.31, .12), (.285, .10), (.295, .05), (.26, .025), (.20, .045), (0, .045)]
    wange(q, rounded(P, .02, 4), -.03, .03, "zug_blank", .008)
    for sg in (-1, 1):                                                  # Bügel, hängend
        q.tube([(sg * .055, .17, -.0), (sg * .062, .19, -.14), (sg * .066, .185, -.27)], .013, "zug_blank", 8)
    zylinder(q, (-.11, .185, -.27), (.11, .185, -.27), .022, "zug_blank", 12)
    zylinder(q, (0, .185, -.27), (.0, .185, -.27 - .16), .018, "zug_blank", 10)
    zylinder(q, (-.09, .185, -.43), (.09, .185, -.43), .020, "zug_blank", 12)
    q.tube([(-.07, .185, -.43), (-.075, .20, -.55), (-.04, .21, -.62), (.04, .21, -.62), (.075, .20, -.55), (.07, .185, -.43)], .014, "zug_blank", 8)
    for sg, m in ((-1, "zug_hahn_rot"), (1, "zug_hahn_rot"), (-1.55, "zug_hahn_gelb"), (1.55, "zug_hahn_gelb")):
        x = sg * .30
        zylinder(q, (x, 0, -.10), (x, .08, -.10), .024, "zug_schwarz", 12)
        q.rbox((x, .06, -.06), (.018, .02, .10), m, .005)
        q.tube([(x, .07, -.10), (x, .15, -.12), (x * .98, .17, -.24), (x * .95, .15, -.40), (x * .9, .07, -.50), (x * .86, .035, -.45)], .019, "schlauch_zug", 10)
        zylinder(q, (x * .86, .035, -.46), (x * .86, .035, -.38), .028, "zug_dg_hell", 10)
    b.add(q, T)


def mittelkupplung(b, y, z, e, r=.17):
    """Automatische Mittelpufferkupplung (Bauart mit Kegel und Trichter)."""
    q = Netz()
    zylinder(q, (0, -.35, 0), (0, .10, 0), .075, "zug_schwarz", 20)
    q.rbox((0, .16, 0), (.40, .14, .36), "zug_dg_hell", .03, 3)
    q.rbox((0, .24, 0), (.37, .04, .33), "zug_blank", .012, 2)
    q.revolve([(.075, .255), (.062, .30), (.03, .345), (1e-4, .352)], "zug_blank", 24, "y", (-.095, 0, 0))
    q.revolve([(1e-4, .20), (.05, .20), (.078, .262)], "zug_schwarz", 24, "y", (.095, 0, 0))
    q.rbox((0, .16, .24), (.30, .18, .10), "zug_dg_hell", .02)
    for i in range(6):
        zylinder(q, (-.11 + .044 * i, .25, .25), (-.11 + .044 * i, .265, .25), .012, "messing", 8)
    b.add(q, at(0, y, z, 0 if e > 0 else math.pi))


def stromabnehmer():
    """Einarmstromabnehmer: Grundrahmen, Unterarm, Oberarm, Wippe. Ursprung am Drehpunkt des Unterarms auf Isolatorhöhe; y nach vorn."""
    g, u, o, w = Netz(), Netz(), Netz(), Netz()
    for x in (-.55, .55):
        g.tube([(x, -.25, 0), (x, 1.05, 0)], .028, "zug_strom", 10)
        for y in (-.2, 1.0):
            isolator(g, x, y, -.30, .30)
    for y in (-.25, .0, 1.05):
        g.tube([(-.55, y, 0), (.55, y, 0)], .028, "zug_strom", 10)
    zylinder(g, (.0, .12, .02), (.0, .72, .05), .075, "zug_strom", 16, .01)
    for x in (-.18, .18):
        feder_quer = [(x + .035 * math.cos(TAU * i / 8), .15 + i * .0062, .06 + .035 * math.sin(TAU * i / 8)) for i in range(90)]
        g.tube(feder_quer, .006, "zug_feder", 5)
    zylinder(u, (-.40, 0, 0), (.40, 0, 0), .040, "zug_strom", 14)       # Unterarm: Länge 1,45 entlang +y
    u.tube([(0, 0, 0), (0, .7, .015), (0, 1.45, 0)], [.062, .055, .045], "zug_strom", 16)
    u.tube([(.12, -.05, -.02), (.05, 1.35, -.05)], .012, "zug_strom", 6)
    zylinder(o, (-.14, 0, 0), (.14, 0, 0), .045, "zug_strom", 14)       # Oberarm: Länge 1,75 entlang -y
    for sg in (-1, 1):
        o.tube([(sg * .09, 0, 0), (sg * .12, -.35, 0), (sg * .34, -1.55, 0), (sg * .36, -1.75, 0)], .021, "zug_strom", 10)
    o.tube([(-.36, -1.75, 0), (.36, -1.75, 0)], .021, "zug_strom", 10)
    o.tube([(-.19, -.75, 0), (.27, -1.15, 0)], .010, "zug_strom", 6)
    o.tube([(.19, -.75, 0), (-.27, -1.15, 0)], .010, "zug_strom", 6)
    for y in (-.17, .17):                                               # Wippe mit Schleifleisten und Hörnern
        w.rbox((0, y, .10), (1.10, .042, .028), "zug_kohle", .006)
        w.rbox((0, y, .075), (1.12, .05, .024), "zug_strom", .006)
        for sg in (-1, 1):
            w.tube([(sg * .55, y, .085), (sg * .70, y, .06), (sg * .84, y, -.03), (sg * .93, y, -.16)], .012, "zug_blank", 8)
    for x in (-.36, .36):
        w.tube([(x, -.17, .07), (x, 0, .0), (x, .17, .07)], .014, "zug_strom", 8)
    return g, u, o, w


def isolator(b, x, y, z, h, r=.06, n=5, mat="zug_isolator"):
    prof = [(r * .5, 0)]
    for i in range(n):
        a = h * (i + .15) / n
        prof += [(r * .55, a), (r, a + h * .25 / n), (r * .98, a + h * .33 / n), (r * .55, a + h * .55 / n)]
    b.revolve(prof + [(r * .5, h)], mat, 18, "z", (x, y, z))


# ---- Anbauteile ----------------------------------------------------------------------------------------------------------
def griff(b, p, q, n, r=.014, ab=.055, mat="zug_griff"):
    """Haltestange auf Abstand zur Wand (Normale n)."""
    p, q, n = (np.asarray(a, float) for a in (p, q, n))
    d = (q - p) / np.linalg.norm(q - p)
    b.tube([p, p + n * ab * .7, p + n * ab + d * ab * .3, q + n * ab - d * ab * .3, q + n * ab * .7, q], r, mat, 10)
    for a in (p, q):
        zylinder(b, a, a + n * .008, r * 2.1, mat, 14)


def gitter(b, S, y0, z0, y1, z1, sd, flip, n, K, mat="zug_gitter", tief=.05):
    """Lüftungsgitter: Kasten hinter der Haut mit schrägen Lamellen."""
    x = K.s.x_z((z0 + z1) / 2) * sd
    b.rbox((x - sd * .06, (y0 + y1) / 2, (z0 + z1) / 2), (.02, y1 - y0 + .02, z1 - z0 + .02), "zug_dunkel", .002, 1)
    for i in range(n):
        z = z0 + (z1 - z0) * (i + .5) / n
        q = Netz().rbox((0, 0, 0), (.004, y1 - y0, (z1 - z0) / n * 1.18), mat, .001, 1)
        b.add(q, at(x - sd * .018, (y0 + y1) / 2, z, 0, 0, sd * .7))
    t = .025
    xo = x + sd * .004
    for a, c in (((y0 - t, z0 - t), (y1 + t, z0)), ((y0 - t, z1), (y1 + t, z1 + t)), ((y0 - t, z0), (y0, z1)), ((y1, z0), (y1 + t, z1))):
        b.rbox((xo - sd * .01, (a[0] + c[0]) / 2, (a[1] + c[1]) / 2), (.034, c[0] - a[0], c[1] - a[1]), mat, .006, 2)


def lampe_rund(b, p, r, e, licht="zug_licht", ring="zug_chrom", n=28):
    """Scheinwerfer mit Reflektor und Glas; e = Blickrichtung +-1 in y."""
    q = Netz()
    q.revolve([(r * 1.18, -.03), (r * 1.18, .012), (r * 1.1, .022), None, (r, .018), None, (r, .0)], ring, n, "y")
    q.revolve([(r, .0), (r * .8, -.03), (r * .45, -.055), (.02, -.062)][::-1], ring, n, "y")
    q.revolve([(r * .32, -.052), (r * .30, -.02), (1e-4, -.012)], licht, 16, "y")
    q.revolve([(r, .008), (r * .6, .014), (1e-4, .017)][::1], "zug_glaslinse", n, "y")
    b.add(q, at(*p, 0 if e > 0 else math.pi))


def wischer(b, S, p0, p1, l=.55):
    """Scheibenwischer auf der Haut: Achse p0, Blattmitte p1 (Raumpunkte)."""
    p0, p1 = np.asarray(p0, float), np.asarray(p1, float)
    zylinder(b, p0 - (0, .02, 0), p0 + (0, .035, 0), .022, "zug_schwarz", 12)
    b.tube([p0 + (0, .03, 0), p0 * .5 + p1 * .5 + (0, .045, 0), p1 + (0, .025, 0)], .008, "zug_schwarz", 6)
    d = (p1 - p0) / np.linalg.norm(p1 - p0)
    b.tube([p1 - d * l / 2 + (0, .012, 0), p1 + d * l / 2 + (0, .012, 0)], .009, "zug_gummi", 6)


def trittstufen(b, x, y, zs, sd, w=.46, d=.20):
    """Tritte unter einer Tür."""
    for i, z in enumerate(zs):
        b.rbox((x - sd * d / 2, y, z), (d, w, .025), "zug_riffel", .004)
        b.rbox((x + sd * .002, y, z), (.012, w, .035), "zug_warngelb", .003)
    for s in (-1, 1):
        wange(b, [(y + s * w / 2 - .008, min(zs) - .02), (y + s * w / 2 + .008, min(zs) - .02), (y + s * w / 2 + .008, max(zs) + .25), (y + s * w / 2 - .008, max(zs) + .25)], x - sd * d, x, "zug_schwarz", .002)


def kasten_unten(b, y0, y1, z0, z1, x0, x1, mat="zug_unterflur", klappen=2):
    """Gerätekasten unter dem Wagen mit Klappen, Griffen und Lüftungsschlitzen."""
    b.rbox(((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), (abs(x1 - x0), y1 - y0, z1 - z0), mat, .025, 3)
    sg = 1 if abs(x1) > abs(x0) and x1 > 0 else -1
    x = x1 if sg > 0 else min(x0, x1)
    w = (y1 - y0) / klappen
    for i in range(klappen):
        c = y0 + w * (i + .5)
        b.rbox((x + sg * .006, c, (z0 + z1) / 2), (.014, w - .06, z1 - z0 - .07), mat, .006)
        for k in (-1, 1):
            b.rbox((x + sg * .018, c + k * w * .36, z1 - .07), (.014, .05, .03), "zug_dg_hell", .004)
            zylinder(b, (x, c + k * w * .3, z0 + .07), (x + sg * .024, c + k * w * .3, z0 + .07), .018, "zug_dg_hell", 10)
        if i % 2:
            for k in range(5):
                b.rbox((x + sg * .016, c, z0 + .12 + k * .035), (.012, w * .5, .014), "zug_dunkel", .003)


def behaelter(b, y0, y1, x, z, r, mat="zug_unterflur"):
    """Druckluftbehälter quer aufgehängt, längs liegend."""
    b.revolve([(1e-4, y0), (r * .6, y0 + .03), (r * .92, y0 + .09), (r, y0 + .16), (r, y1 - .16), (r * .92, y1 - .09), (r * .6, y1 - .03), (1e-4, y1)], mat, 28, "y", (x, 0, z))
    for y in (y0 + .3, y1 - .3):
        b.revolve([(r + .001, y - .025), None, (r + .008, y - .025), (r + .008, y + .025), None, (r + .001, y + .025)], "zug_dg_hell", 28, "y", (x, 0, z))
        b.rbox((x, y, z + r + .08), (.05, .05, .2), "zug_dg_hell", .005)


def schrift(b, K, txt, font, size, mat, y, z, sd, space=0.0, align="c"):
    """Beschriftung auf der Seitenwand, von außen lesbar."""
    ls, w = glyphs(txt, font, size, space)
    dx = {"c": -w / 2, "l": 0, "r": -w}[align]
    q = []
    for l in ls:
        q.append(dense([(y + sd * (p[0] + dx), sd * K.s.v_z(z + p[1])) for p in l], .3))
    a = np.concatenate([np.asarray(l) for l in q])
    lo, hi = a.min(0) - .01, a.max(0) + .01
    b.skin(K.S, [lo[0], hi[0]], [lo[1], hi[1]], mat, outline=q, offset=.0035, flip=True, near=0, wind=True)
    return w


# ---- Sitze ---------------------------------------------------------------------------------------------------------------
def sitz_fern(stoff="polster_petrol", kopf="polster_leder", w=.50):
    """Fernzugsitz mit Ohrenkopfstütze, Armlehnen und Fußraste; Ursprung am Boden, Blick +y."""
    b = Netz()
    c = w - .05
    cloth(b, capsule(-.18, .41, .22, .45, .12, .14), c, stoff, .05)
    lean = .24
    y0, z0 = -.23, .47
    ax = lambda t, o=0: (y0 - math.sin(lean) * t + math.cos(lean) * o, z0 + math.cos(lean) * t + math.sin(lean) * o)
    cloth(b, capsule(*ax(0), *ax(.56), .10, .085), c, stoff, .04)
    for sg in (-1, 1):
        for t0, t1 in ((.02, .52),):
            q = Netz()
            cloth(q, capsule(*ax(t0, .045), *ax(t1, .035), .05, .04), .07, stoff, .02)
            b.add(q, at(sg * (c / 2 - .045), 0, 0))
    cloth(b, capsule(*ax(.60, .02), *ax(.80, .015), .085, .07), c * .82, kopf, .035)
    for sg in (-1, 1):
        p = ax(.70, .065)
        b.add(Netz().rbox((0, 0, 0), (.085, .06, .22), kopf, .028, 3), at(sg * c * .40, p[0], p[1], sg * .6, lean))
    p = ax(.34, -.062)
    b.add(Netz().rbox((0, 0, 0), (c + .01, .03, .86), "zug_schale", .014, 3), at(0, p[0], p[1], 0, lean))
    p = ax(.30, -.085)
    b.add(Netz().rbox((0, 0, 0), (c * .88, .018, .26), "zug_schale_hell", .008, 3), at(0, p[0], p[1], 0, lean))
    p = ax(.05, -.10)
    b.add(Netz().rbox((0, 0, 0), (c * .8, .03, .17), "zug_netz", .012), at(0, p[0], p[1], 0, lean))
    for sg in (-1, 1):
        x = sg * (w / 2 - .005)
        b.rbox((x, -.04, .635), (.05, .40, .042), "zug_schale", .018, 3)
        b.tube([(x, -.22, .62), (x, -.23, .50), (x, -.17, .40)], .017, "zug_dg_hell", 8)
    b.rbox((0, .0, .335), (c, .40, .04), "zug_schale", .012)
    b.rbox((0, -.02, .17), (.09, .20, .30), "zug_schale_hell", .02)
    b.rbox((0, -.02, .012), (.30, .42, .024), "zug_schale_hell", .008)
    return b


def sitz_regio(stoff="polster_gelb", w=.47):
    """Regionalzugsitz: schlanke Schale, Polsterauflagen, Haltegriff am Gang; Ursprung am Boden, Blick +y."""
    b = Netz()
    c = w - .03
    lean = .20
    cloth(b, capsule(-.17, .425, .20, .45, .075, .085), c, stoff, .035)
    y0, z0 = -.215, .47
    cloth(b, capsule(y0, z0, y0 - math.sin(lean) * .72, z0 + math.cos(lean) * .72, .065, .05), c, stoff, .03)
    p = (y0 - math.sin(lean) * .37 - .045, z0 + math.cos(lean) * .37)
    b.add(Netz().rbox((0, 0, 0), (w, .022, .86), "zug_schale", .011, 3), at(0, p[0], p[1], 0, lean))
    b.rbox((0, .0, .375), (w, .44, .03), "zug_schale", .013, 3)
    top = (y0 - math.sin(lean) * .80, z0 + math.cos(lean) * .80)
    b.tube([(-w * .42, top[0], top[1] - .06), (-w * .38, top[0], top[1]), (w * .38, top[0], top[1]), (w * .42, top[0], top[1] - .06)], .015, "zug_gelbgriff", 10)
    b.tube([(-w * .3, .0, .36), (-w * .3, -.02, .20), (-w * .1, -.02, .16)], .02, "zug_dg_hell", 8)
    b.tube([(w * .3, .0, .36), (w * .3, -.02, .20), (w * .1, -.02, .16)], .02, "zug_dg_hell", 8)
    b.rbox((0, -.02, .10), (.10, .16, .20), "zug_dg_hell", .02)
    return b


def bank_alt(w=1.05, stoff="polster_rot", holz="zug_mahagoni"):
    """Gepolsterte Sitzbank des Schnellzugwagens der 1930er: Holzgestell, Knopfheftung, Wangen, Messing."""
    b = Netz()
    c = w - .10
    cloth(b, capsule(-.19, .40, .20, .43, .15, .15), c, stoff, .055)
    lean = .16
    y0, z0 = -.25, .47
    n = 5
    for i in range(n):                                                  # Pfeifen
        q = Netz()
        cloth(q, capsule(y0, z0, y0 - math.sin(lean) * .60, z0 + math.cos(lean) * .60, .11, .09), c / n + .006, stoff, .04)
        b.add(q, at((i - (n - 1) / 2) * c / n))
    cloth(b, capsule(y0 - .09, z0 + .66, y0 - .105, z0 + .76, .10, .08), c, stoff, .04)
    for i in range(1, n):
        for t in (.18, .40):
            x, y, z = (i - n / 2) * c / n, y0 - math.sin(lean) * t + .036, z0 + math.cos(lean) * t
            b.revolve([(.012, 0), (.009, .005), (1e-4, .007)], "messing", 10, "y", (x, y, z))
    P = [(-.42, .02), (-.34, .02), (-.30, .20), (.18, .20), (.20, .02), (.27, .02), (.25, .30), (.27, .60), (.22, .66), (.12, .665), (-.15, .67), (-.27, .78), (-.33, 1.24), (-.40, 1.30), (-.45, 1.26), (-.40, .75)]
    for sg in (-1, 1):
        wange(b, rounded(P, .05, 5), sg * (w / 2 - .045), sg * w / 2, holz, .008, glatt=40)
        cloth(b, capsule(-.12, .675, .16, .665, .05, .045), .055, stoff, .02, sg * (w / 2 - .022))
    b.rbox((0, -.02, .30), (c, .46, .06), holz, .01)
    b.rbox((0, .19, .27), (c, .025, .16), holz, .006)
    b.rbox((0, y0 - .125, .86), (c, .022, .86), holz, .006)
    return b


def fuehrersitz():
    """Führersitz auf Säule."""
    b = Netz()
    cloth(b, capsule(-.17, .50, .20, .53, .12, .13), .48, "polster_grau", .05)
    cloth(b, capsule(-.22, .57, -.34, 1.08, .10, .08), .46, "polster_grau", .045)
    cloth(b, capsule(-.36, 1.16, -.39, 1.30, .08, .07), .28, "polster_grau", .035)
    for sg in (-1, 1):
        b.rbox((sg * .28, -.05, .72), (.05, .34, .04), "zug_schwarz", .016, 3)
        b.tube([(sg * .28, -.18, .71), (sg * .27, -.24, .60)], .014, "zug_schwarz", 8)
    b.rbox((0, 0, .42), (.38, .38, .06), "zug_schwarz", .02)
    zylinder(b, (0, 0, .05), (0, 0, .40), .055, "zug_dg_hell", 18)
    b.revolve([(.21, 0), (.21, .02), (.07, .06)], "zug_schwarz", 28, "z")
    return b


# ---- Reisezugwagen: gemeinsame Bausteine -----------------------------------------------------------------------------------
def ring(K, y, d=0.0, z0=None):
    """Umriss des Wagenquerschnitts als Raumpunkte, um d nach innen versetzt; z0 schneidet unten ab."""
    vs = np.array(K.s.grid())
    P, N = surface(K.S, np.full(len(vs), float(y)), vs, True)
    P = P - N * d
    pts = [(float(a[0]), float(y), float(a[2])) for a in P]
    if z0 is not None:
        pts = [p for p in pts if p[2] > z0 + .01]
        x = K.s.x_z(z0) - d
        pts = [(-x, float(y), z0)] + pts + [(x, float(y), z0)]
    return pts


def querwand(b, K, y, dicke, mat, zf, loch=None, d=.07, rahmen="zug_dg_hell", glas=None):
    """Trennwand quer im Wagen; loch: (x0, z0, x1, z1, r) als Durchgang, glas: Liste von Glasfeldern gleicher Form."""
    hs = [rrect(l[0], l[1], l[2], l[3], l[4]) for l in ([loch] if loch else []) + (glas or [])]
    for sg in (-1, 1):
        yy = y + sg * dicke / 2
        b.flat([(p[0], yy, p[2]) for p in ring(K, y, d, zf)], mat, holes=[[(x, yy, z) for x, z in h] for h in hs], n=(0, sg, 0))
    for k, h in enumerate(hs):
        q = Netz().grid([[(x, y - dicke / 2 - .004, z) for x, z in h], [(x, y + dicke / 2 + .004, z) for x, z in h]], rahmen, cv=True)
        c = np.mean(h, 0)
        N, P = np.concatenate(q.N), np.concatenate(q.V)
        if (N[0] * (np.array([c[0], y, c[1]]) - P[0])).sum() < 0:
            q.N, q.F = [-n for n in q.N], [f[:, ::-1] for f in q.F]
        b.add(q)
        g = grow(h, .025)
        for sg in (-1, 1):
            yy = y + sg * (dicke / 2 + .004)
            b.flat([(x, yy, z) for x, z in g], rahmen, holes=[[(x, yy, z) for x, z in h]], n=(0, sg, 0))
        if k >= (1 if loch else 0):
            for sg in (-1, 1):
                b.flat([(x, y + sg * .004, z) for x, z in h], "glas_klar", n=(0, sg, 0))


def tuerblatt(F, K, name, y, sd, w, z0, z1, mat, regionen=(), fenster=(.22, 2.0, 3.0), r=.06, art="dreh", raus=.075, weg=0.0, grad=80, text="Tür öffnen", r0=None, griff_mat="zug_chrom", innen="zug_innen", knopf=False, glas="glas_zug", spalt=.012, fr=.07):
    """Türblatt passend zum Ausschnitt K.seite(y-w/2, z0, y+w/2, z1). Dreh: Band auf der Seite von sign(grad)."""
    s = K.s
    t = K.seite(y - w / 2, z0, y + w / 2, z1, r, sd)
    g = grow(t, -spalt)
    q = Netz()
    lo, hi = np.min(g, 0) - .05, np.max(g, 0) + .05
    fw, fz0, fz1 = fenster
    win = K.seite(y - fw, fz0, y + fw, fz1, fr, sd)
    q.skin(K.S, [lo[0], hi[0]], np.linspace(lo[1], hi[1], 16), mat, outline=[g], holes=[win], regions=regionen, offset=-.004, flip=True, thick=.045, near=.004, hinten=innen)
    q.rim(K.S, g, -.004, -.049, "zug_gummi", flip=True, out=True)
    scheibe(q, K.S, win, True, tief=.025, dick=.05, glas=glas)
    if art == "dreh":
        k = 1 if grad * sd > 0 else -1
        x = s.x_z(2.1) * sd
        for dx in (.012, -.075):
            q.rbox((x + sd * dx, y - k * (w / 2 - .10), 2.08), (.018, .12, .035), griff_mat, .008)
        yb = y + k * w / 2
        F.teil(name, Netz().add(q, at(-x, -yb, 0)), at(x, yb, 0), art="dreh", grad=grad, text=text)
    else:
        if knopf:
            x = s.x_z(2.1) * sd
            zylinder(q, (x - sd * .002, y - math.copysign(w / 2 - .07, weg), 2.05), (x + sd * .012, y - math.copysign(w / 2 - .07, weg), 2.05), .035, "taste_gruen", 18, .003)
        F.teil(name, q, np.eye(4), art="schieb", raus=round(raus * sd, 3), weg=weg, text=text)


def boden(F, K, b, y0, y1, zf, mat, tueren=(), tritt=.98, d=.07, streifen=None, innen=True):
    """Wagenboden mit Einstiegsmulden an den Türen [(y, Breite, Seite)] und passender Kollision."""
    x1 = K.s.x_z(zf + .05) - d + .01
    xt = x1 - .32
    for sd in (-1, 1):
        cuts = sorted([(t[0] - t[1] / 2, t[0] + t[1] / 2) for t in tueren if t[2] == sd])
        y = y0
        for a, c in cuts + [(y1, y1)]:
            if a > y:
                b.flat([(sd * xt, y, zf), (sd * x1, y, zf), (sd * x1, a, zf), (sd * xt, a, zf)], mat, n=(0, 0, 1))
                F.wand(sd * xt, y, zf - .22, sd * (x1 + .06), a, zf)
            if c > a:                                                   # Mulde mit Trittkante
                b.rbox((sd * (xt + x1 + .06) / 2, (a + c) / 2, tritt - .02), (x1 - xt + .06, c - a, .04), "zug_riffel", .003)
                b.flat([(sd * xt, a, tritt), (sd * xt, c, tritt), (sd * xt, c, zf), (sd * xt, a, zf)], "zug_schale", n=(sd, 0, 0))
                b.rbox((sd * (xt - .015), (a + c) / 2, zf + .002), (.05, c - a, .006), "zug_warngelb", .002)
                b.rbox((sd * (x1 + .045), (a + c) / 2, tritt + .002), (.03, c - a, .006), "zug_warngelb", .002)
                for yy, n in ((a, 1), (c, -1)):
                    b.flat([(sd * xt, yy, tritt), (sd * (x1 + .06), yy, tritt), (sd * (x1 + .06), yy, zf), (sd * xt, yy, zf)], "zug_schale", n=(0, n, 0))
                F.wand(sd * xt, a, tritt - .15, sd * (x1 + .07), c, tritt)
            y = max(y, c)
    if streifen:
        b.flat([(-xt, y0, zf), (-streifen[0], y0, zf), (-streifen[0], y1, zf), (-xt, y1, zf)], mat, n=(0, 0, 1))
        b.flat([(streifen[0], y0, zf), (xt, y0, zf), (xt, y1, zf), (streifen[0], y1, zf)], mat, n=(0, 0, 1))
        b.flat([(-streifen[0], y0, zf + .001), (streifen[0], y0, zf + .001), (streifen[0], y1, zf + .001), (-streifen[0], y1, zf + .001)], streifen[1], n=(0, 0, 1))
    else:
        b.flat([(-xt, y0, zf), (xt, y0, zf), (xt, y1, zf), (-xt, y1, zf)], mat, n=(0, 0, 1))
    F.wand(-xt, y0, zf - .22, xt, y1, zf)


def seitenwaende(F, K, y0, y1, zf, tueren=(), zt=3.3, d=.07):
    """Kollision der Seitenwände zwischen den Türen."""
    x = K.s.x_z(2.0)
    for sd in (-1, 1):
        y = y0
        for a, c in sorted([(t[0] - t[1] / 2, t[0] + t[1] / 2) for t in tueren if t[2] == sd]) + [(y1, y1)]:
            if a > y:
                F.wand(sd * (x - d), y, .9, sd * (x + .01), a, zt)
            if c > a:
                F.wand(sd * (x - d), a, 3.06, sd * (x + .01), c, zt)
            y = max(y, c)


def endwand(F, K, a, i, e, zf, mat, innen="zug_innen", loch=(-.46, 1.02, 2.06), balg=True, y=None, zoben=None):
    """Flache Wagenstirn mit Übergang: Wandblech, Faltenbalg, Übergangsblech. loch: x halb, y-Tiefe des Balgs, Höhe über Boden."""
    y = e * K.Y[e] if y is None else y
    hw = abs(loch[0])
    zt = zf + loch[2]
    r = rrect(-hw, zf + .002, hw, zt, .06)
    a.flat(ring(K, y), mat, holes=[[(x, y, z) for x, z in r]], n=(0, e, 0))
    yi = y - e * .07
    i.flat([(p[0], yi, p[2]) for p in ring(K, y - e * .5, .06, zf)], innen, holes=[[(x, yi, z) for x, z in r]], n=(0, -e, 0))
    q = Netz().grid([[(x, yi - e * .004, z) for x, z in r], [(x, y + e * .02, z) for x, z in r]], "zug_dg_hell", cv=True)
    N, P = np.concatenate(q.N), np.concatenate(q.V)
    if N[0] @ (np.array([0, y, zf + 1.0]) - P[0]) < 0:
        q.N, q.F = [-n for n in q.N], [f[:, ::-1] for f in q.F]
    i.add(q)
    l = .40
    if balg:                                                            # Gummiwulst außen und innen
        n = 7
        for tag, g0 in ((1, .15), (-1, .06)):
            rings = []
            for k in range(n * 2 + 1):
                yy = y + e * (.0 + l * k / (n * 2))
                g1 = g0 + (.035 if k % 2 else 0) * tag
                rings.append([(x, yy, z) for x, z in rrect(-hw - g1, zf - .05 - g1 * .3, hw + g1, zt + g1, .10)])
            w = Netz().grid(rings, "zug_balg", cv=True)
            N, P = np.concatenate(w.N), np.concatenate(w.V)
            if (N[0] @ (P[0] - np.array([0, P[0][1], zf + 1.0])) < 0) == (tag > 0):
                w.N, w.F = [-n_ for n_ in w.N], [f[:, ::-1] for f in w.F]
            a.add(w)
        yk = y + e * l
        a.flat([(x, yk, z) for x, z in rrect(-hw - .16, zf - .10, hw + .16, zt + .16, .10)], "zug_balg", holes=[[(x, yk, z) for x, z in rrect(-hw - .06, zf - .05, hw + .06, zt + .06, .08)]], n=(0, e, 0))
    i.rbox((0, y + e * .22, zf - .012), (hw * 2, .60, .02), "zug_riffel", .003)
    F.wand(-hw - .1, y - e * .1, zf - .15, hw + .1, y + e * .47, zf)
    t2 = Netz()                                                         # Schiebetür zum Nachbarwagen
    h = rrect(-.26, .95, .26, 1.85, .06)
    t2 = extrude(t2, rrect(-hw - .05, .005, hw + .05, 2.05, .03), -.018, .018, "zug_schale_hell", None, .004, holes=[h])
    for k in (-1, 1):
        t2.flat([(xx, k * .004, z) for xx, z in h], "glas_klar", n=(0, k, 0))
        t2.rbox((hw - .06, k * .035, 1.02), (.035, .03, .28), "zug_chrom", .012)
    n_ = "gang_v" if e > 0 else "gang_h"
    F.teil(n_, t2, at(0, yi - e * .030, zf), art="schieb_x", weg=-(hw * 2 - .02), text="Durchgang öffnen")
    F.A.setdefault("gang", []).append([e, n_, round(yi - e * .03, 3), hw, zf])
    x = K.s.x_z(2.0)
    for sg in (-1, 1):
        F.wand(sg * hw, yi, zf, sg * x, y, zf + 2.2)
        F.wand(sg * hw, y, zf, sg * (hw + .15), y + e * .42, zf + 2.2)
    F.wand(-x, yi, zt, x, y, zf + 2.4)


def ablage(b, x0, y0, y1, z, sd, d=.42, mat="zug_dg_hell", glas="glas_klar"):
    """Gepäckablage an der Seitenwand: Träger, Glasböden, vordere Stange."""
    n = max(2, round((y1 - y0) / 1.5) + 1)
    for y in np.linspace(y0 + .08, y1 - .08, n):
        b.add(Netz().rbox((0, 0, 0), (d, .025, .05), mat, .008), at(x0 - sd * d / 2, y, z))
        b.rbox((x0 - sd * .01, y, z + .04), (.02, .04, .16), mat, .006)
    b.rbox((x0 - sd * (d / 2 - .01), (y0 + y1) / 2, z + .034), (d - .05, y1 - y0, .010), glas, .003)
    b.tube([(x0 - sd * d, y0, z + .02), (x0 - sd * d, y1, z + .02)], .017, mat, 10)
    b.tube([(x0 - sd * d, y0, z + .08), (x0 - sd * d, y1, z + .08)], .010, mat, 8)


def tisch(b, x, y, w, t, h, mat, sd, fuss=True):
    """Klapptisch am Fenster, x Mitte."""
    b.rbox((x, y, h), (w, t, .030), mat, .012, 3)
    b.rbox((x, y, h - .022), (w - .06, t - .06, .016), "zug_dg_hell", .004)
    if fuss:
        b.tube([(x + sd * (w / 2 - .10), y, h - .02), (x + sd * (w / 2 - .02), y, h - .34)], .022, "zug_dg_hell", 12)


def muelleimer(b, x, y, z, sd):
    b.rbox((x, y, z), (.10, .22, .24), "zug_dg_hell", .02, 3)
    b.rbox((x - sd * .008, y, z + .125), (.095, .21, .014), "zug_schwarz", .005)


def feuerloescher(b, x, y, z):
    b.revolve([(1e-4, 0), (.05, .004), (.058, .02), (.058, .34), (.045, .385), (.02, .41), (.02, .44)], "taste_rot", 20, "z", (x, y, z))
    b.rbox((x, y, z + .46), (.03, .12, .03), "zug_schwarz", .006)
    b.tube([(x, y + .03, z + .44), (x, y + .09, z + .38), (x, y + .075, z + .16)], .010, "zug_schwarz", 8)


def haltestange(b, x, y, z0, z1, mat="zug_gelbgriff"):
    zylinder(b, (x, y, z0), (x, y, z1), .017, mat, 14)
    for z in (z0, z1 - .015):
        zylinder(b, (x, y, z), (x, y, z + .015), .036, "zug_dg_hell", 16)


def koffer(b, x, y, z, s=(.42, .24, .62), mat="polster_leder", dreh=0.0):
    q = Netz().rbox((0, 0, s[2] / 2 + .04), s, mat, .045, 4)
    for k in (-1, 0, 1):
        q.rbox((k * s[0] * .28, 0, s[2] / 2 + .04), (.02, s[1] + .012, s[2] * .84), mat, .008)
    q.tube([(-.09, 0, s[2] + .03), (-.09, 0, s[2] + .10), (.09, 0, s[2] + .10), (.09, 0, s[2] + .03)], .010, "zug_schwarz", 8)
    for a in (-1, 1):
        for c in (-1, 1):
            zylinder(q, (a * s[0] * .4 - .012, c * s[1] * .36, .03), (a * s[0] * .4 + .012, c * s[1] * .36, .03), .03, "zug_schwarz", 12)
    b.add(q, at(x, y, z, dreh))
