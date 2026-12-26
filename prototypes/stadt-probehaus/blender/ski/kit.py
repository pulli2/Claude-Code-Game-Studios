"""Bausteine der Skigebiet-Modelle, aufbauend auf blender/teil.py. Achsen: x rechts, y vorwärts, z hoch, Meter; UV in Metern."""
import math, os, sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import bpy, bmesh
from mathutils import Matrix, Vector
from teil import Teil, TEILE, stoff

V = Vector


def bezier(p, n=12):
    """Weicher Zug durch alle Punkte (Catmull-Rom)."""
    p = [V(q) for q in p]
    out = []
    for i in range(len(p) - 1):
        a, b, c, d = p[max(i - 1, 0)], p[i], p[i + 1], p[min(i + 2, len(p) - 1)]
        for k in range(n):
            t = k / n
            out.append(b + 0.5 * t * (c - a + t * (2 * a - 5 * b + 4 * c - d + t * (3 * (b - c) + d - a))))
    return out + [p[-1]]


def ring(y, w, zu, zo, e=2.6, xm=0.0, n=28):
    """Querschnitt einer Karosserie: abgerundetes Rechteck bei y, halbe Breite w, unten zu, oben zo, e = Eckigkeit."""
    m, h = (zu + zo) / 2, (zo - zu) / 2
    f = lambda c: math.copysign(abs(c) ** (2 / e), c)
    return [V((xm + w * f(math.cos(2 * math.pi * k / n)), y, m + h * f(math.sin(2 * math.pi * k / n)))) for k in range(n)]


class Modell(Teil):
    def flaeche(self, punkte, mat, uv=None, glatt=False):
        """Vieleck, sichtbar von der Seite, von der die Punkte gegen den Uhrzeiger laufen. uv: Bildecken oder Meter aus der Ebene."""
        p = [V(q) for q in punkte]
        q = self.bm.faces.new([self.bm.verts.new(k) for k in p])
        q.material_index, q.smooth = self.mat(mat), glatt
        q.normal_update()
        n = q.normal
        u = (V((0, 0, 1)).cross(n) if abs(n.z) < 0.9 else V((1, 0, 0))).normalized()
        w = n.cross(u)
        for i, l in enumerate(q.loops):
            l[self.uv].uv = uv[i] if uv else (p[i].dot(u), p[i].dot(w))
        return q

    def bild(self, mitte, b, h, mat, dreh=0.0, kipp=0.0):
        """Tafelbild b x h, Vorderseite nach -y, um z gedreht (Grad), nach hinten gekippt."""
        m = Matrix.Translation(mitte) @ Matrix.Rotation(math.radians(dreh), 4, 'Z') @ Matrix.Rotation(math.radians(-kipp), 4, 'X')
        self.flaeche([m @ V((x * b / 2, 0, z * h / 2)) for x, z in ((-1, -1), (1, -1), (1, 1), (-1, 1))], mat, [(0, 0), (1, 0), (1, 1), (0, 1)])

    def drehen(self, profil, mitte, mat, n=24, m=None, zu=True):
        """Drehkörper aus (Radius, Höhe) um die z-Achse, m kippt ihn. Profil von unten nach oben = Außenseite."""
        m = Matrix.Translation(mitte) @ (m.to_4x4() if m else Matrix())
        reihen = [[m @ V((r * math.cos(2 * math.pi * k / n), r * math.sin(2 * math.pi * k / n), z)) for k in range(n)] for r, z in profil]
        lauf, i0 = 0.0, len(self.bm.faces)
        v = [[self.bm.verts.new(p) for p in r] for r in reihen]
        i = self.mat(mat)
        rm = max(r for r, _ in profil)
        for a in range(len(v) - 1):
            d = math.dist(profil[a], profil[a + 1])
            flach = abs(profil[a][1] - profil[a + 1][1]) < 1e-5
            for k in range(n):
                f = self.bm.faces.new([v[a][k], v[a][(k + 1) % n], v[a + 1][(k + 1) % n], v[a + 1][k]])
                f.material_index, f.smooth = i, True
                for l, (ka, h) in zip(f.loops, ((k, 0), (k + 1, 0), (k + 1, d), (k, d))):
                    if flach:
                        c = m.inverted() @ l.vert.co
                        l[self.uv].uv = (c.x, c.y)
                    else:
                        l[self.uv].uv = (ka / n * 2 * math.pi * rm, lauf + h)
            lauf += d
        if zu:
            for r, um in ((v[0], True), (v[-1], False)):
                if (r[0].co - r[n // 2].co).length > 1e-3:
                    f = self.bm.faces.new(r[::-1] if um else r)
                    f.material_index = i
                    for l in f.loops:
                        c = m.inverted() @ l.vert.co
                        l[self.uv].uv = (c.x, c.y)

    def zug(self, punkte, r, mat, n=10, zu=True, kreis=False, flach=1.0):
        """Rohr entlang eines Zugs; r Zahl oder Liste. flach < 1 drückt es in der zweiten Richtung zusammen."""
        p = [V(q) for q in punkte]
        c = len(p)
        rr = r if isinstance(r, (list, tuple)) else [r] * c
        t = [((p[(i + 1) % c] if kreis or i < c - 1 else p[i]) - (p[i - 1] if kreis or i > 0 else p[i])).normalized() for i in range(c)]
        x = t[0].orthogonal().normalized()
        if abs(t[0].z) < 0.9:
            x = V((0, 0, 1)).cross(t[0]).normalized()
        reihen, s = [], [0.0]
        for i in range(c):
            if i:
                x = (x - t[i] * x.dot(t[i])).normalized()
                s.append(s[-1] + (p[i] - p[i - 1]).length)
            y = t[i].cross(x)
            reihen.append([self.bm.verts.new(p[i] + (x * math.cos(2 * math.pi * k / n) + y * math.sin(2 * math.pi * k / n) * flach) * rr[i]) for k in range(n)])
        m = self.mat(mat)
        for i in range(c if kreis else c - 1):
            j = (i + 1) % c
            for k in range(n):
                f = self.bm.faces.new([reihen[i][k], reihen[i][(k + 1) % n], reihen[j][(k + 1) % n], reihen[j][k]])
                f.material_index, f.smooth = m, True
                for l, (ka, h) in zip(f.loops, ((k, s[i]), (k + 1, s[i]), (k + 1, s[j] if j else s[i] + 0.1), (k, s[j] if j else s[i] + 0.1))):
                    l[self.uv].uv = (ka / n * 2 * math.pi * rr[i], h)
        if zu and not kreis:
            for r0, um in ((reihen[0], True), (reihen[-1], False)):
                f = self.bm.faces.new(r0[::-1] if um else r0)
                f.material_index = m
                for l in f.loops:
                    l[self.uv].uv = (l.vert.co.x, l.vert.co.z)

    def huelle(self, ringe, mat, zu=True, hoch=False):
        """Karosserie aus Querschnitten (ring), Laufrichtung +y. mat: Name oder Funktion(i, k). hoch: Säule, das Bild läuft um den Umfang."""
        um_ = [0.0]
        for k in range(len(ringe[0])):
            um_.append(um_[-1] + (ringe[0][(k + 1) % len(ringe[0])] - ringe[0][k]).length)
        v = [[self.bm.verts.new(p) for p in r] for r in ringe]
        n = len(v[0])
        for i in range(len(v) - 1):
            for k in range(n):
                f = self.bm.faces.new([v[i][(k + 1) % n], v[i][k], v[i + 1][k], v[i + 1][(k + 1) % n]])
                f.smooth, f.material_index = True, self.mat(mat(i, k) if callable(mat) else mat)
                for l, m in zip(f.loops, (k + 1, k, k, k + 1)):
                    c = l.vert.co
                    l[self.uv].uv = (um_[m], c.z) if hoch else (c.y, c.x + c.z)
        if zu:
            for r, um in ((v[0], False), (v[-1], True)):
                f = self.bm.faces.new(r[::-1] if um else r)
                f.smooth, f.material_index = False, self.mat(mat(0 if not um else len(v) - 2, 0) if callable(mat) else mat)
                for l in f.loops:
                    l[self.uv].uv = (l.vert.co.x, l.vert.co.z)

    def platte(self, umriss, dicke, mat, m=None, fase=0.004, rand=None):
        """Ebenes Vieleck (x, y) nach oben um dicke ausgezogen; m stellt es auf."""
        b = bmesh.new()
        f = b.faces.new([b.verts.new((x, y, 0)) for x, y in umriss])
        f.normal_update()
        if f.normal.z < 0:
            f.normal_flip()
        r = bmesh.ops.extrude_face_region(b, geom=[f])
        bmesh.ops.translate(b, vec=(0, 0, dicke), verts=[g for g in r['geom'] if isinstance(g, bmesh.types.BMVert)])
        b.faces.ensure_lookup_table()
        bmesh.ops.recalc_face_normals(b, faces=b.faces)
        if fase:
            bmesh.ops.bevel(b, geom=[e for e in b.edges if e.is_manifold and e.calc_face_angle(0) > 0.6], offset=fase, segments=2, affect='EDGES')
        xs, ys = [p[0] for p in umriss], [p[1] for p in umriss]
        self._rein(b, mat, m.to_4x4() if m else Matrix(), (max(xs) - min(xs), max(ys) - min(ys), dicke))

    def kopie(self, vorlage, m, tausch=None, uv=None):
        """Setzt ein anderes Modell mit Matrix m ein. tausch ersetzt Materialnamen, uv(u, v) verschiebt Bildecken."""
        m = m.to_4x4()
        neu = {v: self.bm.verts.new(m @ v.co) for v in vorlage.bm.verts}
        um = m.determinant() < 0
        for f in vorlage.bm.faces:
            L = list(f.loops)[::-1] if um else list(f.loops)
            q = self.bm.faces.new([neu[l.vert] for l in L])
            n = vorlage.mats[f.material_index]
            q.material_index, q.smooth = self.mat((tausch or {}).get(n, n)), f.smooth
            for a, b in zip(q.loops, L):
                w = b[vorlage.uv].uv
                a[self.uv].uv = uv(n, w.x, w.y) if uv else w

    def wand(self, a, b, z0, z1, dick, oeffn=(), aussen="blockwand", innen="holz_fein", laibung="holz_balken"):
        """Wand im Grundriss von a nach b, außen rechts der Laufrichtung. oeffn: (s0, s1, unten, oben) ab a. UV laufen durch."""
        a, b = V((*a, 0)), V((*b, 0))
        L = (b - a).length
        r = (b - a) / L
        n = V((r.y, -r.x, 0))
        S = sorted({0, L, *[x for o in oeffn for x in o[:2]]})
        Z = sorted({z0, z1, *[z for o in oeffn for z in o[2:]]})
        P = lambda s, z, d: a + r * s - n * d + V((0, 0, z))
        for i in range(len(S) - 1):
            for j in range(len(Z) - 1):
                sm, zm = (S[i] + S[i + 1]) / 2, (Z[j] + Z[j + 1]) / 2
                if any(o[0] < sm < o[1] and o[2] < zm < o[3] for o in oeffn):
                    continue
                q = [(S[i], Z[j]), (S[i + 1], Z[j]), (S[i + 1], Z[j + 1]), (S[i], Z[j + 1])]
                self.flaeche([P(*k, 0) for k in q], aussen, q)
                self.flaeche([P(*k, dick) for k in q[::-1]], innen, q[::-1])
        for s0, s1, u, o in oeffn:
            if u > z0 + 1e-4:
                self.flaeche([P(s0, u, 0), P(s1, u, 0), P(s1, u, dick), P(s0, u, dick)], laibung)
            self.flaeche([P(s0, o, dick), P(s1, o, dick), P(s1, o, 0), P(s0, o, 0)], laibung)
            self.flaeche([P(s0, u, 0), P(s0, u, dick), P(s0, o, dick), P(s0, o, 0)], laibung)
            self.flaeche([P(s1, u, dick), P(s1, u, 0), P(s1, o, 0), P(s1, o, dick)], laibung)
        self.flaeche([P(0, z1, 0), P(L, z1, 0), P(L, z1, dick), P(0, z1, dick)], laibung)
        return lambda s, z, d: P(s, z, d), r, n

    def fenster(self, w, s0, s1, z0, z1, rahmen="holz_balken", teile=2, sprossen=1, laden=None, bank=True):
        """Fenster in einer Öffnung; w aus wand(). laden: Material der Klappläden."""
        P, r, n = w
        D = Matrix((r, -n, V((0, 0, 1)))).transposed()
        k = lambda s, z, d, b, t, h, mat, f=.004: self.klotz(P(s, z, d), (b, t, h), mat, D, f)
        m, b, h = (s0 + s1) / 2, s1 - s0, z1 - z0
        for z in (z0 + .035, z1 - .035):
            k(m, z, .12, b, .08, .07, rahmen)
        for s in (s0 + .035, s1 - .035):
            k(s, (z0 + z1) / 2, .12, .07, .08, h, rahmen)
        for i in range(1, teile):
            k(s0 + b * i / teile, (z0 + z1) / 2, .12, .07, .08, h, rahmen)
        for i in range(sprossen):
            k(m, z0 + h * (i + 1) / (sprossen + 1), .12, b, .03, .03, rahmen, .002)
        k(m, (z0 + z1) / 2, .12, b - .06, .008, h - .06, "glas", 0)
        if bank:
            k(m, z0 - .02, -.05, b + .16, .24, .045, rahmen)
            k(m, z0 - .015, .34, b + .1, .22, .035, rahmen)
        for s in (s0 - .055, s1 + .055):
            k(s, (z0 + z1) / 2, -.012, .11, .03, h + .22, rahmen)
        k(m, z1 + .055, -.012, b + .22, .034, .11, rahmen)
        if laden:
            for s in (s0 - .11 - b * .25, s1 + .11 + b * .25):
                k(s, (z0 + z1) / 2, -.035, b * .48, .035, h, laden)
                for z in (z0 + .18, z1 - .18):
                    k(s, z, -.062, b * .44, .02, .07, laden)

    def schneedach(self, punkte, quer, dicke, keim=1, rand=0.28):
        """Schneedecke auf einer Dachfläche: punkte = Ecken A, B (unten, oben) am linken Rand, quer = Vektor zum rechten Rand."""
        import random
        q = random.Random(keim)
        a, b = V(punkte[0]), V(punkte[1])
        quer = V(quer)
        no = quer.cross(b - a).normalized()
        if no.z < 0:
            no = -no
        nu, nv = max(6, int(quer.length / 0.45)), max(5, int((b - a).length / 0.45))
        w = [[q.random() for _ in range(nu // 3 + 3)] for _ in range(nv // 3 + 3)]
        def welle(i, j):
            x, y = i / 3, j / 3
            i0, j0 = int(x), int(y)
            u, v = x - i0, y - j0
            u, v = u * u * (3 - 2 * u), v * v * (3 - 2 * v)
            return (w[j0][i0] * (1 - u) + w[j0][i0 + 1] * u) * (1 - v) + (w[j0 + 1][i0] * (1 - u) + w[j0 + 1][i0 + 1] * u) * v
        R = []
        for j in range(nv + 1):
            z = []
            for i in range(nu + 1):
                e = min(i / nu * quer.length, (1 - i / nu) * quer.length, j / nv * (b - a).length)
                h = dicke * (0.72 + 0.5 * welle(i, j)) * min(1, (max(e, 0) / rand)) ** 0.42 if e > 0 else 0.0
                aus = 0.07 * math.sin(math.pi * min(1, h / dicke)) if e < rand else 0
                z.append(a + quer * (i / nu) + (b - a) * (j / nv) + no * h - (b - a).normalized() * (0.10 * (j == 1)))
            R.append(z)
        self.netz(R, "schnee_dach") if quer.cross(b - a).z > 0 else self.netz([r[::-1] for r in R], "schnee_dach")

    def zapfen(self, a, b, zahl, keim=1, lang=0.5):
        """Eiszapfen an einer Traufe von a nach b."""
        import random
        q = random.Random(keim)
        a, b = V(a), V(b)
        for _ in range(zahl):
            p = a.lerp(b, q.random())
            l = lang * (0.15 + q.random() ** 2.2)
            r = 0.008 + l * 0.032
            self.drehen([(0.001, -l), (r * .35, -l * .6), (r * .7, -l * .25), (r, 0.02)], p, "eis", 6, None, False)

    def schrauben(self, orte, r, h, mat, achse=(0, 0, 1)):
        q = V(achse).to_track_quat('Z', 'Y').to_matrix()
        for o in orte:
            self.drehen([(r, 0), (r, h * .7), (r * .8, h)], o, mat, 6, q)


def aus(datei, teile=None, glatt=40):
    """Schreibt die Modelle als glb. Kanten flacher als `glatt` Grad werden weich gezeichnet."""
    bpy.ops.object.select_all(action='DESELECT')
    for n, t in TEILE.items():
        if teile and n not in teile:
            continue
        o = t.fertig()
        for v in o.data.edges:
            pass
        o.data.set_sharp_from_angle(angle=math.radians(glatt))
        o.select_set(True)
    bpy.ops.export_scene.gltf(filepath=datei, export_format='GLB', use_selection=True, export_materials='EXPORT', export_yup=True, export_tangents=False)
    print(datei, {n: sum(len(p.vertices) - 2 for p in bpy.data.objects[n].data.polygons) for n in TEILE if n in bpy.data.objects})


def leer():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    TEILE.clear()
