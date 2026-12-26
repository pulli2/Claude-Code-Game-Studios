"""Bausteine der Orte an der Ringstraße, aufbauend auf stadt-probehaus/blender/ski/kit.py: Häuser mit Zimmern hinter den Fenstern, Dächer, Treppen,
Türen, Kästen mit Blumen. Achsen: x rechts, y nach hinten ins Haus, z hoch; Ursprung Mitte der Vorderfront auf Bodenhöhe; UV in Metern."""
import json, math, os, random, sys

HIER = os.path.dirname(os.path.abspath(__file__))
for p in ("../../stadt-probehaus/blender", "../../stadt-probehaus/blender/ski"):
    sys.path.insert(0, os.path.join(HIER, p))
import bpy
from mathutils import Matrix, Vector
import kit
from kit import Modell, V, aus, bezier, leer, ring
from teil import TEILE

T = lambda *p: Matrix.Translation(p)
RX = lambda g: Matrix.Rotation(math.radians(g), 4, 'X')
RY = lambda g: Matrix.Rotation(math.radians(g), 4, 'Y')
RZ = lambda g: Matrix.Rotation(math.radians(g), 4, 'Z')
DATEN = {}  # Haus -> {"teile", "dinge", "lampen", "raeume", "leute"}
FELD = 3.25  # Breite eines Fensterfelds in raum.gdshader (raum_wohn)


class Bau(Modell):
    def __init__(self, name):
        super().__init__(name)
        self.bm.loops.layers.uv.new("UV2")
        self.uv, self.uv2 = self.bm.loops.layers.uv["UVMap"], self.bm.loops.layers.uv["UV2"]
        self.feld = 0

    def zimmer(self, w, s0, s1, z0, z1, boden, rahmen="farbe_weiss", teile=2, sprossen=1, laden=None, bank=True, kasten=None, tiefe=.13, mat="raum_wohn"):
        """Fenster einer Wohnung: Rahmen in der Laibung, dahinter das Zimmer aus raum.gdshader. boden: Fußbodenhöhe des Geschosses."""
        P, r, n = w
        D = Matrix((r, -n, V((0, 0, 1)))).transposed()
        k = lambda s, z, d, b, t, h, m, f=.004: self.klotz(P(s, z, d), (b, t, h), m, D, f)
        m, b, h = (s0 + s1) / 2, s1 - s0, z1 - z0
        for z in (z0 + .035, z1 - .035):
            k(m, z, tiefe, b, .07, .07, rahmen)
        for s in (s0 + .035, s1 - .035):
            k(s, (z0 + z1) / 2, tiefe, .07, .07, h - .14, rahmen)
        for i in range(1, teile):
            k(s0 + b * i / teile, (z0 + z1) / 2, tiefe, .075, .07, h - .14, rahmen)
        for i in range(sprossen):
            k(m, z0 + h * (i + 1) / (sprossen + 1), tiefe - .005, b - .14, .03, .028, rahmen, .002)
        d = tiefe + .02
        f = self.flaeche([P(s0, z0, d), P(s1, z0, d), P(s1, z1, d), P(s0, z1, d)], mat)
        self.feld += 1
        for l, (s, z) in zip(f.loops, ((s0, z0), (s1, z0), (s1, z1), (s0, z1))):
            l[self.uv2].uv = (self.feld + .5 + (s - m) / FELD, z - boden)
        if bank:
            k(m, z0 - .025, -.045, b + .14, .26, .05, "beton_glatt", .008)
        if laden:
            for s, sg in ((s0 - b * .25 - .02, -1), (s1 + b * .25 + .02, 1)):
                k(s, (z0 + z1) / 2, -.03, b * .5, .03, h + .04, laden)
                for q in range(int(h / .11)):
                    k(s, z0 + .09 + q * .11, -.05, b * .5 - .12, .012, .075, laden, .003)
                k(s - sg * b * .23, z0 + .14, -.055, .035, .02, .16, "gusseisen", .003)
        if kasten:
            self.blumenkasten(P(m, z0 + .02, -.17), D, b * .92, kasten)

    def blumenkasten(self, p, D, b, bluete):
        """Kasten mit hängenden Blumen; p Mitte der Unterkante."""
        M = Matrix.Translation(p) @ D.to_4x4()
        self.klotz(M @ V((0, 0, .08)), (b, .17, .16), "terrakotta", D, .012)
        q = random
        for _ in range(int(b * 95)):
            x, y, z = q.uniform(-b / 2, b / 2), q.gauss(-.03, .07), q.uniform(.13, .34)
            if y < -.05:
                z -= q.random() * .28
            self.blatt(M @ V((x, y, z)), q.uniform(.025, .05), "laub")
        for _ in range(int(b * 60)):
            x, y, z = q.uniform(-b / 2, b / 2), q.gauss(-.05, .075), q.uniform(.20, .40)
            if y < -.05:
                z -= q.random() * .30
            self.bluete(M @ V((x, y, z)), q.uniform(.018, .032), bluete)

    def blatt(self, p, g, mat):
        q = random
        a, k = q.uniform(0, 6.28), q.uniform(-.9, .9)
        u = V((math.cos(a), math.sin(a), k)).normalized() * g
        w = u.cross(V((q.uniform(-.3, .3), q.uniform(-.3, .3), 1))).normalized() * g * .55
        self.flaeche([p - u, p + w * .9, p + u, p - w * .9], mat, None, True)

    def bluete(self, p, g, mat, n=5):
        q = random
        a0 = V((q.uniform(-.7, .7), q.uniform(-1.0, .2), q.uniform(.2, 1))).normalized()
        x = a0.orthogonal().normalized()
        y = a0.cross(x)
        r = [p + (x * math.cos(2 * math.pi * k / n) + y * math.sin(2 * math.pi * k / n)) * g for k in range(n)]
        for k in range(n):
            self.flaeche([p - a0 * g * .35, r[k], r[(k + 1) % n]], mat, None, True)

    def satteldach(self, b, t, z, hoch, ue=.5, vo=.45, mat="dachziegel", dick=.16, unter="fachwerkholz", y0=0.0, giebel=None, innen=None, rinne=True):
        """First entlang x über einem Haus der Breite b und Tiefe t, Traufe auf z. ue Überstand vorn und hinten, vo am Giebel."""
        m, st = t / 2, hoch / (t / 2)
        X = b / 2 + vo
        for s in (-1, 1):
            u, o = V((0, y0 + m + s * (m + ue), z - ue * st)), V((0, y0 + m, z + hoch))
            n = V((0, s * st, 1)).normalized()
            L = (o - u).length
            for d, mm, vz in ((dick, mat, 1), (0, unter, -1)):
                q = [u + n * d + V((-X, 0, 0)), u + n * d + V((X, 0, 0)), o + n * d + V((X, 0, 0)), o + n * d + V((-X, 0, 0))]
                w = [(0, 0), (2 * X, 0), (2 * X, L), (0, L)]
                if s * vz > 0:
                    q, w = q[::-1], w[::-1]
                self.flaeche(q, mm, w)
            for x in (-X, X):  # Ortgang
                self.balken(u + n * (dick / 2) + V((x, 0, 0)), o + n * (dick / 2) + V((x, 0, 0)), .05, dick + .06, "fachwerkholz", V((0, 0, 1)))
            self.balken(u + n * (dick / 2) + V((-X, 0, 0)), u + n * (dick / 2) + V((X, 0, 0)), .04, dick + .02, "fachwerkholz")
            for i in range(int(2 * X / .8)):  # Sparrenköpfe
                x = -X + .4 + i * (2 * X - .8) / max(1, int(2 * X / .8) - 1)
                self.balken(u + V((x, -s * .03, -.07)), u + (o - u).normalized() * (ue * 1.35) + V((x, 0, -.07)), .09, .13, "fachwerkholz")
            if rinne:
                g = u + V((0, s * .07, .02))
                self.zug([g + V((-X + .02, 0, 0)), g + V((X - .02, 0, -.03))], .065, "zink", 10)
                xf = b / 2 - .12
                y1 = y0 + m + s * m
                self.zug([V((xf, g.y, g.z - .05)), V((xf, g.y, g.z - .16)), V((xf, y1 + s * .09, g.z - .45)), V((xf, y1 + s * .09, .25)), V((xf, y1 + s * .22, .10))], .045, "zink", 10)
                for zz in (z * .35, z * .8):
                    self.klotz((xf, y1 + s * .06, zz), (.13, .09, .025), "gusseisen", None, .004)
        f = V((0, y0 + m, z + hoch + dick * math.sqrt(1 + st * st)))
        for i in range(int(2 * X / .38)):  # Firstziegel
            x = -X + i * .38
            self.zug([f + V((x, 0, -.015)), f + V((x + .41, 0, .012))], [.115, .125], mat, 12, flach=.75)
        if giebel:
            for s in (-1, 1):
                q = [V((s * b / 2, y0, z)), V((s * b / 2, y0 + t, z)), V((s * b / 2, y0 + m, z + hoch))]
                self.flaeche(q if s > 0 else [q[1], q[0], q[2]], giebel)
                if innen:
                    e = V((-s * .2, 0, 0))
                    self.flaeche([q[1] + e, q[0] + e, q[2] + e] if s > 0 else [q[0] + e, q[1] + e, q[2] + e], innen)
        return lambda y: z + (m - abs(y - y0 - m)) * st  # Dachhöhe über y

    def schornstein(self, x, y, z0, z1, b=.55, mat="ziegelwand"):
        self.klotz((x, y, (z0 + z1) / 2), (b, b, z1 - z0), mat, None, .01)
        self.klotz((x, y, z1 + .04), (b + .16, b + .16, .09), "beton_glatt", None, .012)
        for d in (-.12, .12):
            self.drehen([(.085, 0), (.075, .28), (.06, .28), (.055, .1)], (x + d, y, z1 + .08), "terrakotta", 12)
        self.klotz((x, y, z0 + .3), (b + .14, b + .14, .5), "zink", None, .01)

    def haustuer(self, w, s0, s1, z0, z1, mat="eiche_dunkel", glas=True, tiefe=.12, offen=0.0, griff=1):
        P, r, n = w
        D = Matrix((r, -n, V((0, 0, 1)))).transposed()
        for s in (s0 + .04, s1 - .04):
            self.klotz(P(s, (z0 + z1) / 2, tiefe), (.08, .12, z1 - z0), "farbe_weiss", D, .005)
        self.klotz(P((s0 + s1) / 2, z1 - .04, tiefe), (s1 - s0, .12, .08), "farbe_weiss", D, .005)
        b, h = s1 - s0 - .16, z1 - z0 - .09
        A = Matrix.Translation(P(s0 + .08, z0 + .01, tiefe)) @ D.to_4x4() @ RZ(offen)
        k = lambda c, g, m, f=.006: self.klotz(A @ V(c), g, m, A.to_3x3(), f)
        k((b / 2, 0, h / 2), (b, .05, h), mat)
        for z, hh in ((h * .2, h * .28), (h * .5, h * .2)):
            for d in (-.028, .028):
                k((b / 2, d, z), (b * .72, .02, hh), mat, .012)
        if glas:
            k((b / 2, 0, h * .79), (b * .62, .056, h * .27), "glas_dunkel", 0)
            for x in (.19, .5, .81):
                k((b * x, 0, h * .79), (.03, .066, h * .29), mat, .004)
            for z in (.65, .93):
                k((b / 2, 0, h * z), (b * .68, .066, .03), mat, .004)
        gx = b - .08 if griff > 0 else .08
        for d in (-.05, .05):
            self.zug([A @ V((gx, d * .5, 1.02)), A @ V((gx, d * 1.6, 1.02)), A @ V((gx - .11 * griff, d * 1.7, 1.02))], .011, "messing", 8)

    def stufen(self, x, b, z, mat="beton_glatt", y=0.0, tritt=.32):
        """Freitreppe vor der Tür, oberste Stufe auf z an der Wand y."""
        n = max(1, round(z / .17))
        for i in range(n):
            h = z * (n - i) / n
            self.klotz((x, y - .55 - i * tritt, h / 2 - .15), (b, 1.1 if i == 0 else tritt * 2, h + .3), mat, None, .015)

    def laterne(self, p, n=(0, -1, 0), g=1.0):
        """Wandlaterne, n zeigt von der Wand weg."""
        p, n = V(p), V(n)
        a = p + n * .22 * g
        self.klotz(p + n * .015, (.09, .09, .2), "gusseisen", None, .01)
        self.zug([p, p + n * .1 * g + V((0, 0, .12 * g)), a + V((0, 0, .10 * g))], .012, "gusseisen", 8)
        self.drehen([(.045 * g, -.16 * g), (.08 * g, .04 * g)], a, "leucht_warm", 6, None, True)
        self.drehen([(.10 * g, .04 * g), (.03 * g, .10 * g), (0, .13 * g)], a, "gusseisen", 6)
        self.drehen([(.05 * g, -.18 * g), (.05 * g, -.16 * g)], a, "gusseisen", 6)


def kasten_innen(i, b0, b1, t0, t1, z0, z1, boden, wand, decke, wandflaechen=True):
    """Fußboden und Decke eines Raums."""
    i.flaeche([(b0, t0, z0), (b1, t0, z0), (b1, t1, z0), (b0, t1, z0)], boden)
    if decke:
        i.flaeche([(b0, t1, z1), (b1, t1, z1), (b1, t0, z1), (b0, t0, z1)], decke)


def daten(n, teile=()):
    DATEN[n] = {"teile": list(teile), "dinge": [], "lampen": [], "raeume": [], "leute": []}
    D = DATEN[n]
    ding = lambda *a: D["dinge"].append(list(a) + [0, 1][len(a) - 4 if len(a) >= 4 else 0:])
    return D, ding


def schreiben(datei):
    aus(datei)
    json.dump(DATEN, open(datei.replace(".glb", ".json"), "w"), ensure_ascii=False)


# --- Einrichtung, die in mehreren Häusern steht --------------------------------------------------------------------------------
def rundtisch(t, x, y, z, r=.42, h=.75, mat="tischplatte", fuss="gusseisen"):
    t.drehen([(r - .01, h - .035), (r, h - .03), (r, h - .005), (r - .01, h)], (x, y, z), mat, 32)
    t.drehen([(.24, 0), (.24, .015), (.05, .05), (.035, .12), (.035, h - .04)], (x, y, z), fuss, 20)


def tischplatte(t, x, y, z, l, b, h=.75, mat="tischplatte", bein="blech_anthrazit", dreh=0.0):
    M = T(x, y, z) @ RZ(dreh)
    D = M.to_3x3()
    t.klotz(M @ V((0, 0, h - .02)), (l, b, .04), mat, D, .008)
    for sx in (-1, 1):
        for sy in (-1, 1):
            t.klotz(M @ V((sx * (l / 2 - .06), sy * (b / 2 - .06), h / 2 - .02)), (.05, .05, h - .04), bein, D, .004)


def stuhl(t, x, y, z, dreh=0.0, sitz="eiche", gestell="blech_anthrazit"):
    """Holzstuhl, Lehne bei +y."""
    M = T(x, y, z) @ RZ(dreh)
    D = M.to_3x3()
    t.klotz(M @ V((0, 0, .45)), (.42, .42, .03), sitz, D, .012)
    for sx in (-1, 1):
        t.zug([M @ V((sx * .19, -.19, 0)), M @ V((sx * .17, -.16, .44))], .012, gestell, 8)
        t.zug([M @ V((sx * .19, .22, 0)), M @ V((sx * .17, .18, .44)), M @ V((sx * .17, .24, .86))], .012, gestell, 8)
    t.netz([[M @ V((x_ * .2, .215 + (.02 if abs(x_) > .6 else .035) + (z_ - .62) * .14, z_)) for x_ in (-1, -.5, 0, .5, 1)] for z_ in (.62, .74, .86)], sitz)
    t.netz([[M @ V((x_ * .2, .235 + (.02 if abs(x_) > .6 else .035) + (z_ - .62) * .14, z_)) for x_ in (1, .5, 0, -.5, -1)] for z_ in (.62, .74, .86)], sitz)
    for z_ in (.62, .86):
        t.klotz(M @ V((0, .24 + (z_ - .62) * .14, z_)), (.41, .035, .02), sitz, D, .005)


def polsterbank(t, x, y, z, l, dreh=0.0, mat="polster_koralle", hoch=1.05):
    """Sitzbank mit Rückenlehne bei +y."""
    M = T(x, y, z) @ RZ(dreh)
    D = M.to_3x3()
    t.klotz(M @ V((0, 0, .17)), (l, .50, .34), "eiche_dunkel", D, .01)
    n = max(1, round(l / .6))
    for i in range(n):
        c = -l / 2 + (i + .5) * l / n
        t.klotz(M @ V((c, -.02, .40)), (l / n - .012, .52, .13), mat, D, .035)
        t.klotz(M @ (V((c, .23, .74))), (l / n - .012, .11, .56), mat, D @ Matrix.Rotation(math.radians(-6), 3, 'X'), .035)
    t.klotz(M @ V((0, .30, hoch / 2)), (l, .05, hoch), "eiche_dunkel", D, .008)


def teller(t, x, y, z, r=.13):
    t.drehen([(r * .45, 0), (r * .8, .010), (r, .024), (r * .97, .026), (r * .72, .014), (0, .012)], (x, y, z), "porzellan", 20)


def glas(t, x, y, z, inhalt="saft_orange", h=.14, r=.034):
    t.drehen([(r * .85, 0), (r, h * .75)], (x, y, z), inhalt, 14)
    t.drehen([(r * 1.02, h * .74), (r * 1.05, h)], (x, y, z), "glas", 14, None, False)


def pendel(t, x, y, z_decke, lang, mat="gusseisen", r=.2):
    z = z_decke - lang
    t.zug([(x, y, z_decke), (x, y, z + .2)], .006, "kunststoff_schwarz", 6)
    t.drehen([(r, 0), (r * .92, .05), (r * .35, .17), (.03, .22), (0, .23)], (x, y, z), mat, 24)
    t.drehen([(r * .9, .02), (r * .3, .15)], (x, y, z), "farbe_weiss", 24, RX(0).to_3x3(), False)
    t.drehen([(0, -.0), (.035, .02), (.045, .06), (.02, .11)], (x, y, z), "leucht_warm", 12, None, False)
