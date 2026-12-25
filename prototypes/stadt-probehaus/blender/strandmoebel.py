"""Strandmöbel für src/kueste.gd: Liege mit Polster, Sonnenschirm, Handtuch, Rettungsturm mit Rampe.
python blender/strandmoebel.py <ausgabe.glb> [vorschau.png]      Maße in m, z oben, UV in Metern, Materialnamen aus src/materials.gd
"""
import math, random, sys
from pathlib import Path
import bpy, bmesh
from mathutils import Matrix, Vector

random.seed(4)
bpy.ops.wm.read_factory_settings(use_empty=True)
TEILE = {}


def stoff(n):
    return bpy.data.materials.get(n) or bpy.data.materials.new(n)


class Teil:
    """Sammelt Geometrie eines Modells, je Material eine Fläche."""

    def __init__(self, name):
        self.name, self.bm, self.mats = name, bmesh.new(), []
        self.uv = self.bm.loops.layers.uv.new("UVMap")
        TEILE[name] = self

    def mat(self, n):
        if n not in self.mats:
            self.mats.append(n)
        return self.mats.index(n)

    def klotz(self, mitte, mass, mat, dreh=None, fase=0.004):
        """Gefaster Quader; die Maserung (V der Textur) läuft entlang der längsten Seite, jedes Stück mit eigenem Versatz."""
        b = bmesh.new()
        bmesh.ops.create_cube(b, size=1.0)
        bmesh.ops.scale(b, vec=mass, verts=b.verts)
        f = min(fase, min(mass) * 0.3)
        if f > 0:
            bmesh.ops.bevel(b, geom=list(b.edges), offset=f, segments=2, affect='EDGES', profile=0.6)
        self._rein(b, mat, Matrix.Translation(mitte) @ (dreh.to_4x4() if dreh else Matrix()), mass)

    def balken(self, a, b, breite, dicke, mat, oben=Vector((0, 0, 1)), fase=0.004):
        a, b = Vector(a), Vector(b)
        x = (b - a).normalized()
        y = oben.cross(x)
        y = y.normalized() if y.length > 1e-4 else Vector((0, 1, 0))
        z = x.cross(y)
        self.klotz((a + b) / 2, ((b - a).length, breite, dicke), mat, Matrix((x, y, z)).transposed(), fase)

    def rohr(self, a, b, r0, r1, mat, n=16):
        a, b = Vector(a), Vector(b)
        z = (b - a).normalized()
        t = bmesh.new()
        bmesh.ops.create_cone(t, segments=n, radius1=r0, radius2=r1, depth=(b - a).length, cap_ends=True)
        for f in t.faces:
            f.smooth = len(f.verts) == 4
        self._rein(t, mat, Matrix.Translation((a + b) / 2) @ z.to_track_quat('Z', 'Y').to_matrix().to_4x4(), (r0 * 2, r0 * 2, (b - a).length), glatt=True)

    def _rein(self, b, mat, m, mass, glatt=False):
        lang = max(range(3), key=lambda i: mass[i])
        du, dv = random.random() * 3, random.random() * 3
        i = self.mat(mat)
        b.normal_update()
        neu = {v: self.bm.verts.new(m @ v.co) for v in b.verts}
        for f in b.faces:
            n = f.normal
            ax = max(range(3), key=lambda k: abs(n[k]))
            rest = [k for k in range(3) if k != ax]
            v_ax = lang if lang in rest else rest[1]
            u_ax = rest[0] if v_ax == rest[1] else rest[1]
            q = self.bm.faces.new([neu[v] for v in f.verts])
            q.material_index, q.smooth = i, f.smooth if glatt else False
            for l, alt in zip(q.loops, f.verts):
                l[self.uv].uv = (alt.co[u_ax] + du, alt.co[v_ax] + dv)
        b.free()

    def netz(self, punkte, mat, zu=False, wo=None):
        """Gitter aus Punktreihen; mat ist ein Name oder eine Funktion(i, j)."""
        v = [[self.bm.verts.new(p) for p in reihe] for reihe in punkte]
        for i in range(len(v) - 1):
            w = len(v[i])
            for j in range(w if zu else w - 1):
                e = [v[i][j], v[i][(j + 1) % w], v[i + 1][(j + 1) % w], v[i + 1][j]]
                e = [q for k, q in enumerate(e) if q not in e[:k]]
                f = self.bm.faces.new(e)
                f.smooth = True
                f.material_index = self.mat(mat(i, j) if callable(mat) else mat)
                for l in f.loops:
                    l[self.uv].uv = (l.vert.co.x + l.vert.co.z * 0.6, l.vert.co.y + l.vert.co.z * 0.6)

    def fertig(self):
        me = bpy.data.meshes.new(self.name)
        self.bm.normal_update()
        self.bm.to_mesh(me)
        for n in self.mats:
            me.materials.append(stoff(n))
        o = bpy.data.objects.new(self.name, me)
        bpy.context.scene.collection.objects.link(o)
        return o


def liege():
    t = Teil("liege")
    h, l, b = 0.30, 1.95, 0.66 # Fußende bei y = -l/2, Kopf bei +y
    for s in (-1, 1):
        t.balken((s * b / 2, -l / 2, h), (s * b / 2, l / 2, h), 0.035, 0.075, "laerche")
        for y in (-l / 2 + 0.16, l / 2 - 0.20):
            t.balken((s * (b / 2 - 0.036), y, 0), (s * (b / 2 - 0.036), y, h + 0.02), 0.06, 0.035, "laerche", Vector((1, 0, 0)))
    for y in (-l / 2 + 0.02, l / 2 - 0.02, -l / 2 + 0.16, l / 2 - 0.20):
        t.balken((-b / 2 + 0.02, y, h - 0.01), (b / 2 - 0.02, y, h - 0.01), 0.03, 0.055, "laerche")
    knick = 0.28 # hier klappt die Lehne hoch
    y = -l / 2 + 0.06
    while y < knick:
        t.klotz((0, y, h + 0.030), (b - 0.05, 0.062, 0.018), "laerche_hell")
        y += 0.076
    w = math.radians(38)
    d = Vector((0, math.cos(w), math.sin(w)))
    n = Vector((0, -math.sin(w), math.cos(w)))
    fuss = Vector((0, knick, h + 0.022))
    for s in (-1, 1):
        t.balken(fuss + Vector((s * 0.26, 0, 0)), fuss + d * 0.80 + Vector((s * 0.26, 0, 0)), 0.03, 0.045, "laerche", n)
        t.balken(fuss + d * 0.52 + Vector((s * 0.22, 0, 0)), Vector((s * 0.22, knick + 0.60, h - 0.01)), 0.022, 0.03, "laerche", Vector((1, 0, 0)))
    for i in range(10):
        q = fuss + d * (0.05 + i * 0.078) + n * 0.032
        t.klotz(q, (b - 0.07, 0.062, 0.018), "laerche_hell", Matrix((Vector((1, 0, 0)), d, n)).transposed())
    # Polster: ein Schlauch entlang der Liegefläche mit Steppnähten
    weg, normal = [], []
    for i in range(61):
        s = i / 60 * 1.94
        a = knick + l / 2 - 0.06
        if s < a:
            weg.append(Vector((0, -l / 2 + 0.05 + s, h + 0.041))); normal.append(Vector((0, 0, 1)))
        else:
            weg.append(fuss + d * (s - a + 0.01) + n * 0.043); normal.append(n)
    for i in (range(1, 60)):
        normal[i] = (normal[i - 1] + normal[i] + normal[i + 1]).normalized()
    nq = 28
    ringe = []
    for i, (p, m) in enumerate(zip(weg, normal)):
        s = i / 60
        ende = min(1.0, min(s, 1 - s) / 0.03) ** 0.5
        naht = 1.0 - 0.42 * math.exp(-((((s * 6 + 0.5) % 1) - 0.5) / 0.055) ** 2)
        r = []
        for j in range(nq):
            a = 2 * math.pi * j / nq
            c, z = math.cos(a), math.sin(a)
            x = math.copysign(abs(c) ** 0.28, c) * (0.292 + 0.004 * math.sin(s * 40))
            hoch = 0.058 * ende * naht * (abs(z) ** 0.5) * (1.0 - 0.18 * (x / 0.3) ** 4)
            r.append(p + Vector((x * (0.985 + 0.015 * ende), 0, 0)) + m * (0.002 + (hoch if z > 0 else 0.0)))
        ringe.append(r)
    t.netz(ringe, "stoff_a", zu=True)
    # Nackenrolle
    mitte = fuss + d * 0.66 + n * 0.125
    rolle = []
    for i in range(25):
        u = i / 24 * 2 - 1
        rr = 0.062 * (1 - abs(u) ** 7) ** 0.5 + 0.004
        rolle.append([mitte + Vector((u * 0.225, 0, 0)) + d * math.cos(2 * math.pi * j / 16) * rr * 1.2 + n * math.sin(2 * math.pi * j / 16) * rr for j in range(16)])
    t.netz(rolle, "stoff_b", zu=True)


def schirm():
    t = Teil("sonnenschirm")
    n, r, top, rand = 8, 1.42, 2.50, 2.02
    t.rohr((0, 0, -0.45), (0, 0, 2.44), 0.024, 0.022, "laerche_hell", 20)
    t.rohr((0, 0, 1.56), (0, 0, 1.64), 0.036, 0.036, "messing_alt", 20)
    t.rohr((0, 0, 2.44), (0, 0, 2.60), 0.030, 0.008, "laerche", 16)
    je = 8
    ringe = []
    for i in range(13):
        q = i / 12
        z = top - (top - rand) * (0.72 * q + 0.28 * q ** 2.3)
        ring = []
        for j in range(n * je):
            a = 2 * math.pi * j / (n * je)
            f = abs((j % je) / je - 0.5) * 2 # 1 an der Rippe, 0 mittig im Feld
            sag = (1 - f * f)
            rr = r * q * (1 - 0.055 * sag) + 0.012
            ring.append(Vector((math.cos(a) * rr, math.sin(a) * rr, z - 0.055 * sag * math.sin(math.pi * min(q * 0.9, 1)))))
        ringe.append(ring)
    unten = []
    for k in range(1, 4): # Volant mit Bögen
        ring = []
        for j in range(n * je):
            p = ringe[12][j].copy()
            bogen = abs(math.sin(math.pi * 2 * j / je))
            p.z -= (0.06 + 0.075 * bogen) * k / 3
            p += Vector((p.x, p.y, 0)).normalized() * 0.010 * math.sin(j * 1.7) * k / 3
            ring.append(p)
        unten.append(ring)
    t.netz(ringe + unten, lambda i, j: "stoff_a" if (j // je) % 2 else "stoff_b", zu=True)
    for k in range(n): # Rippen und Streben unter dem Tuch
        a = 2 * math.pi * k / n
        d = Vector((math.cos(a), math.sin(a), 0))
        vor = Vector((0, 0, top - 0.035))
        for i in range(1, 7):
            q = i / 6
            p = d * (r * q) + Vector((0, 0, top - (top - rand) * (0.72 * q + 0.28 * q ** 2.3) - 0.018))
            t.rohr(vor, p, 0.007, 0.006, "laerche_hell", 6)
            vor = p
        t.rohr(d * 0.034 + Vector((0, 0, 1.62)), d * (r * 0.52) + Vector((0, 0, top - (top - rand) * (0.72 * 0.52 + 0.28 * 0.52 ** 2.3) - 0.03)), 0.006, 0.006, "laerche_hell", 6)


def handtuch():
    t = Teil("handtuch")
    p = []
    for i in range(57):
        y = i / 56 * 1.75 - 0.875
        p.append([Vector((x / 26 * 0.95 - 0.475 + 0.012 * math.sin(y * 7), y + 0.01 * math.sin(x * 0.6),
                          0.014 + 0.010 * math.sin(x * 0.55 + y * 3.1) * math.sin(y * 5.3 + 1) + 0.016 * max(0, math.sin(x * 0.31 + y * 9)) ** 6)) for x in range(27)])
    t.netz(p, lambda i, j: "stoff_b" if (i % 14) in (2, 3, 4, 6, 9, 10, 11) else "stoff_a")


def turm():
    """Rettungsturm: Holzbau auf Pfosten, Veranda zum Meer (-y), Rampe zur Seite (+x)."""
    t = Teil("rettungsturm")
    B, L, Z = 2.5, 2.1, 1.35 # Kabine Breite (x), Tiefe (y), Höhe der Plattform
    x0, x1, y0, y1 = -1.65, 1.65, -2.25, 1.25
    for x in (x0 + 0.12, 0, x1 - 0.12):
        for y in (y0 + 0.12, -0.5, y1 - 0.12):
            t.klotz((x, y, Z / 2 - 0.45), (0.14, 0.14, Z + 0.7), "laerche", fase=0.008)
    for y in (y0 + 0.12, -0.5, y1 - 0.12):
        t.klotz((0, y, Z - 0.13), (x1 - x0, 0.07, 0.17), "laerche")
    for x in (x0 + 0.03, x1 - 0.03):
        t.klotz((x, (y0 + y1) / 2, Z - 0.13), (0.06, y1 - y0, 0.17), "laerche")
        t.balken((x, y0 + 0.12, 0.05), (x, -0.5, Z - 0.22), 0.04, 0.11, "laerche", Vector((1, 0, 0)))
        t.balken((x, y1 - 0.12, 0.05), (x, -0.5, Z - 0.22), 0.04, 0.11, "laerche", Vector((1, 0, 0)))
    y = y0 + 0.07
    while y < y1:
        t.klotz((random.uniform(-0.008, 0.008), y, Z), (x1 - x0 + 0.06, 0.132, 0.036), "laerche_hell")
        y += 0.140
    # Kabine: Eckpfosten und waagrechte Bretter, Fenster an drei Seiten, vorn offen mit Brüstung
    H, ky0, ky1 = 2.15, -1.0, 1.1
    for x in (-B / 2, B / 2):
        for y in (ky0, ky1):
            t.klotz((x, y, Z + H / 2), (0.10, 0.10, H), "lack_weiss", fase=0.006)
    F0, F1 = 0.98, 1.72 # Fensterhöhe über Boden
    z = 0.09
    while z < H - 0.03:
        im_fenster = F0 < z < F1
        for y, seite in ((ky1, "hinten"), (ky0, "vorn")):
            if seite == "vorn":
                stuecke = [(-B / 2, -0.42)] # Tür rechts
                if im_fenster:
                    stuecke = [(-B / 2, -B / 2 + 0.16), (-0.56, -0.42)]
                if z > 1.98:
                    stuecke = [(-B / 2, B / 2)]
                elif not im_fenster or True:
                    stuecke = stuecke + [(0.52, B / 2)]
            else:
                stuecke = [(-B / 2, -0.75), (0.75, B / 2)] if im_fenster else [(-B / 2, B / 2)]
            for a, b in stuecke:
                t.klotz(((a + b) / 2, y, Z + z), (b - a, 0.028, 0.1435), "anstrich", fase=0.008)
        for x in (-B / 2, B / 2):
            for a, b in ([(ky0, ky0 + 0.45), (ky1 - 0.45, ky1)] if im_fenster else [(ky0, ky1)]):
                t.klotz((x, (a + b) / 2, Z + z), (0.028, b - a, 0.1435), "anstrich", fase=0.008)
        z += 0.142
    rahmen = [((-0.95 + 0.03, ky0), 0.36 * 2 + 0.02, 0), ((0, ky1), 1.5, 0), ((-B / 2, (ky0 + ky1) / 2), 1.2, 1), ((B / 2, (ky0 + ky1) / 2), 1.2, 1)]
    for (x, y), w, quer in rahmen:
        m = Matrix.Rotation(math.pi / 2 * quer, 3, 'Z')
        for zz in (F0 - 0.02, F1 + 0.0):
            t.klotz((x, y, Z + zz), (w + 0.12, 0.075, 0.055), "lack_weiss", m)
        for s in (-1, 1):
            t.klotz(Vector((x, y, Z + (F0 + F1) / 2)) + m @ Vector((s * (w / 2 + 0.02), 0, 0)), (0.06, 0.07, F1 - F0), "lack_weiss", m)
        # hochgestellte Klappläden aus Brettern
        aus = -1 if y == ky0 else 1
        if quer:
            aus = -math.copysign(1, x)
        kipp = m @ Matrix.Rotation(math.radians(62) * aus, 3, 'X')
        for k in range(5):
            p = Vector((x, y, Z + F1 + 0.03)) + m @ Vector((0, 0.05 * aus, 0)) + kipp @ Vector((0, 0, -(k + 0.5) * 0.142))
            t.klotz(p, (w + 0.04, 0.022, 0.136), "lack_weiss", kipp)
        for s in (-1, 1):
            t.klotz(Vector((x, y, Z + F1 + 0.03)) + m @ Vector((s * w * 0.36, 0.05 * aus, 0)) + kipp @ Vector((0, -0.02 * aus, -0.36)), (0.06, 0.02, 0.66), "lack_weiss", kipp)
            t.rohr(Vector((x, y, Z + F0 + 0.02)) + m @ Vector((s * w * 0.42, 0.04 * aus, 0)), Vector((x, y, Z + F1 + 0.03)) + m @ Vector((s * w * 0.42, 0.05 * aus, 0)) + kipp @ Vector((0, 0, -0.60)), 0.011, 0.011, "lack_weiss", 8)
    # Türrahmen
    for x in (-0.42, 0.52):
        t.klotz((x, ky0, Z + 0.98), (0.07, 0.08, 1.96), "lack_weiss")
    t.klotz((0.05, ky0, Z + 1.96), (1.02, 0.08, 0.07), "lack_weiss")
    # Einrichtung: Bank, Regal, zweite Ringe
    t.klotz((-0.2, ky1 - 0.32, Z + 0.46), (1.8, 0.42, 0.04), "laerche_hell")
    for x in (-1.0, 0.6):
        t.klotz((x, ky1 - 0.32, Z + 0.23), (0.05, 0.36, 0.42), "laerche")
    # Walmdach mit Überstand, Schalung unten, Leisten oben
    U = 0.55
    a = [Vector((sx * (B / 2 + U), (ky0 - U - 0.55) if sy < 0 else (ky1 + U * 0.7), Z + H + 0.02)) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    my = (a[0].y + a[2].y) / 2
    first = [Vector((-0.45, my, Z + H + 0.86)), Vector((0.45, my, Z + H + 0.86))]
    flaechen = [(a[0], a[1], first[1], first[0]), (a[2], a[3], first[0], first[1]), (a[1], a[2], first[1], first[1]), (a[3], a[0], first[0], first[0])]
    for e in flaechen:
        unten, oben = (e[1] - e[0]), (e[2] - e[3])
        nn = (e[1] - e[0]).cross((e[2] + e[3]) / 2 - e[0]).normalized()
        reihen = 9
        for k in range(reihen): # überlappende Bretter
            q0, q1 = k / reihen, (k + 1.12) / reihen
            l0, r0 = e[0].lerp(e[3], q0), e[1].lerp(e[2], q0)
            l1, r1 = e[0].lerp(e[3], min(q1, 1)), e[1].lerp(e[2], min(q1, 1))
            heb0, heb1 = nn * 0.040, nn * 0.014
            ecken = [l0, r0, r1, l1]
            b = [self_v for self_v in (l0 + heb0, r0 + heb0, r1 + heb1, l1 + heb1, l0 + nn * 0.010, r0 + nn * 0.010)]
            v = [t.bm.verts.new(p) for p in b]
            rnd = random.random() * 3
            for idx in ([0, 1, 2, 3], [4, 5, 1, 0]):
                vs = [v[i] for i in idx]
                if (vs[2].co - vs[1].co).length < 1e-4 or (vs[2].co - vs[3].co).length < 1e-4:
                    vs = [vs[0], vs[1], vs[2]]
                f = t.bm.faces.new(vs)
                f.material_index = t.mat("dach")
                laengs = unten.normalized()
                for l in f.loops:
                    l[t.uv].uv = ((l.vert.co - e[0]).dot(nn.cross(laengs)) + rnd, (l.vert.co - e[0]).dot(laengs) + rnd)
        f = t.bm.faces.new([t.bm.verts.new(p) for p in ([e[1], e[0], e[3], e[2]] if (e[2] - e[3]).length > 0.01 else [e[1], e[0], e[3]])]) # Unterseite
        f.material_index = t.mat("lack_weiss")
        for l in f.loops:
            l[t.uv].uv = (l.vert.co.x, l.vert.co.y)
        t.balken(e[0] + nn * 0.03, e[3] + nn * 0.03, 0.10, 0.035, "lack_weiss", nn)
        t.balken(e[0] - Vector((0, 0, 0.02)), e[1] - Vector((0, 0, 0.02)), 0.03, 0.13, "lack_weiss")
    t.balken(first[0] + Vector((-0.05, 0, 0.03)), first[1] + Vector((0.05, 0, 0.03)), 0.12, 0.05, "lack_weiss")
    for x in (-B / 2 + 0.02, B / 2 - 0.02): # Stützen des Vordachs
        t.klotz((x, y0 + 0.12, Z + H / 2), (0.09, 0.09, H), "lack_weiss", fase=0.006)
    t.klotz((0, y0 + 0.12, Z + H - 0.02), (B + 0.1, 0.09, 0.12), "lack_weiss")
    # Geländer: Veranda, Öffnung zur Rampe rechts
    def gelaender(p, q, neigung=0.0):
        p, q = Vector(p), Vector(q)
        n = max(1, round((q - p).length / 1.0))
        for i in range(n + 1):
            s = p.lerp(q, i / n)
            t.klotz(s + Vector((0, 0, 0.50)), (0.07, 0.07, 1.04), "lack_weiss")
        for h, b, d in ((1.02, 0.11, 0.035), (0.68, 0.025, 0.09), (0.36, 0.025, 0.09)):
            t.balken(p + Vector((0, 0, h)), q + Vector((0, 0, h)), b, d, "lack_weiss")
    gelaender((x0 + 0.05, y0 + 0.05, Z), (x1 - 0.05, y0 + 0.05, Z))
    gelaender((x0 + 0.05, y0 + 0.05, Z), (x0 + 0.05, y1 - 0.05, Z))
    gelaender((x1 - 0.05, -0.95, Z), (x1 - 0.05, y1 - 0.05, Z))
    # Rampe nach +x, hinunter in den Sand
    ende = 5.2
    for y in (y0 + 0.10, -1.06):
        t.balken((x1 - 0.05, y, Z - 0.10), (x1 + ende, y, -0.42), 0.06, 0.18, "laerche")
        gelaender((x1 + 0.05, y, Z), (x1 + ende - 0.9, y, Z - (Z + 0.30) * (ende - 0.9) / ende))
    d = Vector((ende, 0, -(Z + 0.30))).normalized()
    laenge = Vector((ende, 0, Z + 0.30)).length
    k = 0.07
    while k < laenge:
        p = Vector((x1, (y0 - 0.96) / 2, Z)) + d * k
        q = Matrix((d, Vector((0, 1, 0)), d.cross(Vector((0, 1, 0))))).transposed()
        t.klotz(p, (0.132, 1.24, 0.034), "laerche_hell", q)
        if round(k / 0.14) % 3 == 0:
            t.klotz(p + q @ Vector((0, 0, 0.026)), (0.035, 1.10, 0.022), "laerche", q)
        k += 0.140
    # Rettungsringe und Fahnenmast
    for p, aus in ((Vector((-1.10, ky0 - 0.07, Z + 0.62)), Vector((0, -1, 0))), (Vector((B / 2 + 0.06, 0.05, Z + 0.55)), Vector((1, 0, 0)))):
        u, v = aus.cross(Vector((0, 0, 1))).normalized(), Vector((0, 0, 1))
        ringe = []
        for i in range(48):
            w = 2 * math.pi * i / 48
            r = u * math.cos(w) + v * math.sin(w)
            ringe.append([p + r * 0.29 + (r * math.cos(2 * math.pi * j / 14) + aus * math.sin(2 * math.pi * j / 14) * 0.85) * 0.062 for j in range(14)])
        ringe.append(ringe[0])
        t.netz(ringe, lambda i, j: "lack_weiss" if (i // 4) % 3 == 0 else "lack_rot", zu=True)
    t.rohr((-B / 2 - 0.02, y0 + 0.12, Z + H), (-B / 2 - 0.02, y0 + 0.12, Z + H + 2.5), 0.024, 0.016, "lack_weiss", 12)
    fl = []
    for i in range(19):
        s = i / 18
        fl.append([Vector((-B / 2 - 0.02 - s * 0.95, y0 + 0.12 + 0.07 * s * math.sin(s * 9 + j * 0.25), Z + H + 1.72 + j / 6 * 0.66 - 0.10 * s * s)) for j in range(7)])
    t.netz(fl, lambda i, j: "stoff_rot" if j > 2 else "stoff_gelb")
    # Schild über der Veranda
    t.klotz((0, y0 + 0.05, Z + H - 0.02), (1.9, 0.035, 0.30), "lack_weiss")
    for text, gross, wo in (("SUNROCK BEACH", 0.27, (0, y0 + 0.028, Z + H - 0.115)), ("3", 0.62, (-0.15, ky1 + 0.018, Z + 0.28))):
        c = bpy.data.curves.new("text", 'FONT')
        c.font = bpy.data.fonts.load(str(SCHRIFT))
        c.body, c.size, c.extrude, c.align_x = text, gross, 0.004, 'CENTER'
        o = bpy.data.objects.new("text", c)
        me = o.to_mesh()
        b = bmesh.new()
        b.from_mesh(me)
        dreh = Matrix.Rotation(math.pi / 2, 4, 'X')
        if text == "3":
            dreh = Matrix.Rotation(math.pi, 4, 'Z') @ dreh
        t._rein(b, "lack_petrol", Matrix.Translation(wo) @ dreh, (1, 1, 1))


SCHRIFT = Path(__file__).parent / "schriften" / "BebasNeue.ttf"
liege(); schirm(); handtuch(); turm()
for i, t in enumerate(TEILE.values()):
    o = t.fertig()
    print(t.name, len(o.data.polygons), t.mats)
bpy.ops.export_scene.gltf(filepath=sys.argv[1], export_format='GLB', export_yup=True, export_apply=True)
