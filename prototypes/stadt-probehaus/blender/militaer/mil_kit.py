"""Baukasten für die Militärfahrzeuge: gefaste Körper, Räder, Ketten, Kleinteile, AO-Karte, Ausgabe als glTF.

Koordinaten in Metern: x nach rechts, y nach vorn, z nach oben (in Godot: vorn = -z).
Vertexfarbe: R = Kante (blanker Lack), G = Stoff-/Teileton, B = 1, wenn die AO-Karte gilt.
"""
import bpy, bmesh, math, random
from mathutils import Vector, Matrix, Euler

TAU = math.tau


def V(*a):
    return Vector(a)


def rot(x=0, y=0, z=0):
    return Euler((math.radians(x), math.radians(y), math.radians(z))).to_matrix().to_4x4()


def at(x=0, y=0, z=0):
    return Matrix.Translation((x, y, z))


class Modell:
    def __init__(self, name):
        bpy.ops.wm.read_factory_settings(use_empty=True)
        self.name = name
        self.gruppen = {}      # Name -> bmesh
        self.dreh = {}         # Name -> Drehpunkt
        self.eltern = {}
        self.mats = []
        self.info = {}
        self.vorlagen = []      # Einzelteile, die Godot vervielfältigt (Rad, Kettenglied)
        self.g = None
        self.rng = random.Random(7)
        self.spiegel = False

    # --- Gruppen (werden Knoten in Godot) -----------------------------------------------------------
    def gruppe(self, name, pivot=(0, 0, 0), eltern=None, vorlage=False):
        if vorlage:
            self.vorlagen.append(name)
        if name not in self.gruppen:
            bm = bmesh.new()
            bm.loops.layers.float_color.new("Farbe")
            bm.loops.layers.uv.new("UVMap")
            bm.faces.layers.int.new("klein")
            self.gruppen[name] = bm
            self.dreh[name] = Vector(pivot)
            self.eltern[name] = eltern
        self.g = name
        return self

    def _mat(self, m):
        if m not in self.mats:
            self.mats.append(m)
        return self.mats.index(m)

    def add(self, bm, mat, fase=0.0, seg=2, m=None, klein=False, ton=0.5, winkel=28, glatt=True):
        """Übernimmt einen Körper in die aktuelle Gruppe, mit Fase an allen scharfen Kanten."""
        if m is not None:
            bmesh.ops.transform(bm, matrix=m, verts=bm.verts)
            if m.determinant() < 0:
                bmesh.ops.reverse_faces(bm, faces=bm.faces)
        kante = set()
        if fase > 0:
            bm.normal_update()
            ed = [e for e in bm.edges if len(e.link_faces) == 2 and e.calc_face_angle(0) > math.radians(winkel)]
            if ed:
                r = bmesh.ops.bevel(bm, geom=ed, offset=fase, segments=seg, profile=0.6, affect='EDGES', clamp_overlap=True)
                kante = set(r['faces'])
        ziel = self.gruppen[self.g]
        lc, uv, kl = ziel.loops.layers.float_color["Farbe"], ziel.loops.layers.uv["UVMap"], ziel.faces.layers.int["klein"]
        mi = self._mat(mat)
        for spiegeln in ([False, True] if self.spiegel else [False]):
            vm = {}
            for v in bm.verts:
                c = v.co.copy()
                if spiegeln:
                    c.x = -c.x
                vm[v] = ziel.verts.new(c)
            for f in bm.faces:
                vs = [vm[v] for v in f.verts]
                if spiegeln:
                    vs.reverse()
                try:
                    n = ziel.faces.new(vs)
                except ValueError:
                    continue
                n.material_index = mi
                n.smooth = glatt
                n[kl] = 1 if klein else 0
                w = 1.0 if f in kante else 0.0
                for l in n.loops:
                    l[lc] = (w, ton, 0.0 if klein else 1.0, 1.0)
                    l[uv].uv = (0.0005, 0.0005)
        bm.free()

    # --- Grundkörper --------------------------------------------------------------------------------
    def box(self, x0, y0, z0, x1, y1, z1, mat, fase=0.008, m=None, **k):
        bm = bmesh.new()
        bmesh.ops.create_cube(bm, size=1.0, matrix=at((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2) @ Matrix.Diagonal((abs(x1 - x0), abs(y1 - y0), abs(z1 - z0), 1)))
        self.add(bm, mat, min(fase, abs(x1 - x0) * .3, abs(y1 - y0) * .3, abs(z1 - z0) * .3), m=m, **k)

    def huelle(self, pts, mat, fase=0.01, m=None, **k):
        """Konvexer Körper aus Eckpunkten (Panzerplatten)."""
        bm = bmesh.new()
        for p in pts:
            bm.verts.new(p)
        r = bmesh.ops.convex_hull(bm, input=bm.verts)
        weg = [v for v in bm.verts if not v.link_faces]
        bmesh.ops.delete(bm, geom=weg, context='VERTS')
        bmesh.ops.dissolve_limit(bm, angle_limit=math.radians(1.0), verts=bm.verts, edges=bm.edges)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        self.add(bm, mat, fase, m=m, **k)

    def profil(self, yz, x0, x1, mat, fase=0.01, m=None, **k):
        """Seitenriss (y, z) über die Breite gezogen; darf einspringende Ecken haben."""
        bm = bmesh.new()
        a = [bm.verts.new((x0, y, z)) for y, z in yz]
        b = [bm.verts.new((x1, y, z)) for y, z in yz]
        n = len(yz)
        bm.faces.new(a)
        bm.faces.new(b[::-1])
        for i in range(n):
            bm.faces.new((a[i], b[i], b[(i + 1) % n], a[(i + 1) % n]))
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        self.add(bm, mat, fase, m=m, **k)

    def platte(self, xy, z0, z1, mat, fase=0.008, m=None, **k):
        """Grundriss (x, y) über die Höhe gezogen."""
        bm = bmesh.new()
        a = [bm.verts.new((x, y, z0)) for x, y in xy]
        b = [bm.verts.new((x, y, z1)) for x, y in xy]
        n = len(xy)
        bm.faces.new(a)
        bm.faces.new(b)
        for i in range(n):
            bm.faces.new((a[i], b[i], b[(i + 1) % n], a[(i + 1) % n]))
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        self.add(bm, mat, fase, m=m, **k)

    def dreh_(self, rz, mat, n=32, m=None, fase=0.0, zu=True, **k):
        """Drehkörper um die z-Achse aus (r, z)."""
        bm = bmesh.new()
        ringe = []
        for r, z in rz:
            if r < 1e-5:
                ringe.append([bm.verts.new((0, 0, z))])
            else:
                ringe.append([bm.verts.new((r * math.cos(TAU * i / n), r * math.sin(TAU * i / n), z)) for i in range(n)])
        for a, b in zip(ringe, ringe[1:]):
            for i in range(n):
                j = (i + 1) % n
                q = [a[i % len(a)], a[j % len(a)], b[j % len(b)], b[i % len(b)]]
                q = list(dict.fromkeys(q))
                if len(q) > 2:
                    bm.faces.new(q)
        if zu:
            for r in (ringe[0], ringe[-1]):
                if len(r) > 2:
                    bm.faces.new(r)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        self.add(bm, mat, fase, m=m, **k)

    def zyl(self, p, r, h, mat, achse='z', n=24, fase=0.006, r2=None, **k):
        """Zylinder ab Punkt p entlang der Achse."""
        r2 = r if r2 is None else r2
        m = at(*p) @ {'z': Matrix(), 'x': rot(0, 90, 0), 'y': rot(-90, 0, 0), '-z': rot(180, 0, 0), '-y': rot(90, 0, 0), '-x': rot(0, -90, 0)}[achse]
        self.dreh_([(r, 0), (r2, h)], mat, n=n, m=m, fase=min(fase, h * .3, r * .3), winkel=40, **k)

    def rohr(self, pts, r, mat, n=8, rund=4, **k):
        """Rohr oder Seil entlang eines Linienzugs, Ecken gerundet."""
        P = [Vector(p) for p in pts]
        if rund and len(P) > 2:
            Q = [P[0]]
            for a, b, c in zip(P, P[1:], P[2:]):
                d = min((a - b).length, (c - b).length) * .35
                p0, p1 = b + (a - b).normalized() * d, b + (c - b).normalized() * d
                for i in range(rund + 1):
                    t = i / rund
                    Q.append(p0.lerp(b, t).lerp(b.lerp(p1, t), t))
            Q.append(P[-1])
            P = Q
        bm = bmesh.new()
        ringe, u = [], None
        for i, p in enumerate(P):
            t = (P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]).normalized()
            if u is None:
                u = t.orthogonal().normalized()
            u = (u - t * u.dot(t)).normalized()
            w = t.cross(u)
            ringe.append([bm.verts.new(p + (u * math.cos(TAU * j / n) + w * math.sin(TAU * j / n)) * r) for j in range(n)])
        for a, b in zip(ringe, ringe[1:]):
            for j in range(n):
                bm.faces.new((a[j], a[(j + 1) % n], b[(j + 1) % n], b[j]))
        bm.faces.new(ringe[0])
        bm.faces.new(ringe[-1])
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        k.setdefault('klein', True)
        self.add(bm, mat, **k)

    # --- Kleinteile ---------------------------------------------------------------------------------
    def bolzen(self, p, n=(0, 0, 1), r=0.012, h=0.008, mat='lack'):
        q = Vector(n).to_track_quat('Z', 'Y').to_matrix().to_4x4()
        self.dreh_([(r, 0), (r, h * .7), (r * .8, h)], mat, n=6, m=at(*p) @ q, klein=True, glatt=False)

    def bolzenreihe(self, a, b, anzahl, n=(0, 0, 1), **k):
        a, b = Vector(a), Vector(b)
        for i in range(anzahl):
            self.bolzen(a.lerp(b, i / max(1, anzahl - 1)), n, **k)

    def griff(self, a, b, hoch, r=0.009, mat='lack', **k):
        a, b, h = Vector(a), Vector(b), Vector(hoch)
        self.rohr([a, a + h, b + h, b], r, mat, n=6, rund=3, **k)

    def scharnier(self, p, achse='x', l=0.12, r=0.018, mat='lack'):
        v = {'x': V(1, 0, 0), 'y': V(0, 1, 0), 'z': V(0, 0, 1)}[achse]
        p = Vector(p) - v * l / 2
        for i in range(3):
            self.zyl(p + v * l * (i / 3 + .01), r, l / 3 - .004, mat, achse, n=10, fase=.002, klein=True)

    def oese(self, p, n=(0, 0, 1), r=0.05, d=0.013, mat='lack', drehung=0):
        """Hebeöse: stehender Bügel."""
        q = at(*p) @ Vector(n).to_track_quat('Z', 'Y').to_matrix().to_4x4() @ rot(0, 0, drehung)
        pts = [q @ V(-r, 0, -.01)] + [q @ V(-r * math.cos(math.pi * i / 8), 0, r * .5 + r * math.sin(math.pi * i / 8)) for i in range(9)] + [q @ V(r, 0, -.01)]
        self.rohr(pts, d, mat, rund=0)

    def gitter(self, x0, y0, x1, y1, z, mat='lack', schritt=0.045, hoch=0.035, laengs=False, rahmen=0.035, neig=35):
        """Lüftungsgitter mit schräg gestellten Lamellen über dunklem Schacht."""
        self.box(x0, y0, z - .02, x1, y1, z + .004, 'dunkel', 0)
        for a in ((x0, y0, x1, y0 + rahmen), (x0, y1 - rahmen, x1, y1), (x0, y0, x0 + rahmen, y1), (x1 - rahmen, y0, x1, y1)):
            self.box(a[0], a[1], z - .02, a[2], a[3], z + hoch, mat, .005)
        if laengs:
            n = int((x1 - x0 - 2 * rahmen) / schritt)
            for i in range(n):
                x = x0 + rahmen + (i + .5) * (x1 - x0 - 2 * rahmen) / n
                self.box(-.003, y0 + rahmen, -.024, .003, y1 - rahmen, .024, mat, 0, m=at(x, 0, z + hoch * .5) @ rot(0, neig, 0), klein=True)
        else:
            n = int((y1 - y0 - 2 * rahmen) / schritt)
            for i in range(n):
                y = y0 + rahmen + (i + .5) * (y1 - y0 - 2 * rahmen) / n
                self.box(x0 + rahmen, -.003, -.024, x1 - rahmen, .003, .024, mat, 0, m=at(0, y, z + hoch * .5) @ rot(neig, 0, 0), klein=True)

    def schrift(self, text, m, h=0.3, mat='schrift', dick=0.0015):
        """Aufgemalte Schrift. m: Lage, Text liegt in der xy-Ebene."""
        c = bpy.data.curves.new("t", 'FONT')
        c.body = text
        c.size = h * 1.4
        c.align_x = 'CENTER'
        c.align_y = 'CENTER'
        c.resolution_u = 3
        o = bpy.data.objects.new("t", c)
        me = bpy.data.meshes.new_from_object(o)
        bm = bmesh.new()
        bm.from_mesh(me)
        bmesh.ops.translate(bm, verts=bm.verts, vec=(0, 0, dick))
        sp, self.spiegel = self.spiegel, False
        self.add(bm, mat, m=m, klein=True, glatt=False)
        self.spiegel = sp

    def winkelspiegel(self, p, dreh=0, b=0.2, mat='lack', h=.085):
        """Periskop mit Glas nach vorn (+y), um z gedreht."""
        m = at(*p) @ rot(0, 0, dreh)
        self.huelle([(sx * b / 2, y, z) for sx in (-1, 1) for y, z in ((-.09, 0), (.055, 0), (.055, h * .85), (.03, h), (-.05, h), (-.09, h * .4))], mat, .006, m=m)
        self.box(-b / 2 + .018, .05, h * .2, b / 2 - .018, .0575, h * .75, 'optik', .002, m=m, klein=True)

    def scheinwerfer(self, p, r=.09, mat='lack', farbe='licht_weiss', gitter=True):
        x, y, z = p
        m = at(x, y, z) @ rot(-90, 0, 0)
        self.dreh_([(0, -.10), (r * .6, -.10), (r * .95, -.05), (r, .02), (r * 1.02, .03), (r * .9, .03), (r * .88, .012)], mat, n=24, m=m, zu=False)
        self.dreh_([(r * .88, .012), (r * .6, .020), (0, .026)], farbe, n=24, m=m, zu=False)
        if gitter:
            for dx in (-.55, 0, .55):
                self.rohr([(x + dx * r, y - .02, z + r * 1.12), (x + dx * r, y + .075, z + r * .9), (x + dx * r, y + .075, z - r * .9), (x + dx * r, y - .02, z - r * 1.12)], .005, mat, n=6)
            self.rohr([(x - r * 1.12, y - .02, z), (x - r * .9, y + .075, z), (x + r * .9, y + .075, z), (x + r * 1.12, y - .02, z)], .005, mat, n=6)

    def ruecklicht(self, x, y, z, b=.16, h=.09, n=-1):
        self.box(x - b / 2, y, z - h / 2, x + b / 2, y + n * .05, z + h / 2, 'dunkel', .006)
        self.box(x - b / 2 + .012, y + n * .045, z - h / 2 + .012, x + .01, y + n * .058, z + h / 2 - .012, 'licht_rot', .004, klein=True)
        self.box(x + .018, y + n * .045, z - h / 2 + .012, x + b / 2 - .012, y + n * .058, z + h / 2 - .012, 'licht_orange', .004, klein=True)

    def kanister(self, m, mat='kanister'):
        """20-Liter-Kanister, steht bei m, 0,35 breit, 0,17 tief, 0,47 hoch."""
        pr = [(-.175, 0), (.175, 0), (.175, .36), (.10, .43), (-.175, .43)]
        bm = bmesh.new()
        a = [bm.verts.new((x, -.082, z)) for x, z in pr]
        b = [bm.verts.new((x, .082, z)) for x, z in pr]
        bm.faces.new(a); bm.faces.new(b)
        for i in range(5):
            bm.faces.new((a[i], b[i], b[(i + 1) % 5], a[(i + 1) % 5]))
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        self.add(bm, mat, .022, seg=3, m=m)
        for s in (-1, 1):
            for q in (30, -30):
                self.box(-.15, s * .084 - .004, -.006, .15, s * .084 + .004, .006, mat, .003, m=m @ at(0, 0, .19) @ rot(0, q, 0), klein=True)
        for dy in (-.045, 0, .045):
            self.rohr([m @ V(-.13, dy, .42), m @ V(-.12, dy, .475), m @ V(.03, dy, .475), m @ V(.04, dy, .42)], .008, mat, n=6)
        self.zyl(m @ V(.13, 0, .39), .028, .045, mat, n=12, klein=True)

    def plane(self, a, b, r, mat='stoff', falten=5):
        """Zusammengerollte Plane mit Gurten zwischen a und b."""
        a, b = Vector(a), Vector(b)
        d = b - a
        l = d.length
        q = at(*a) @ d.to_track_quat('Z', 'Y').to_matrix().to_4x4()
        rz = [(0, 0), (r * .55, .0), (r * .9, .012)]
        n = max(12, int(l / .06))
        for i in range(1, n):
            z = l * i / n
            gurt = min(abs(z - l * t) for t in (.2, .5, .8))
            rz.append((r * (1 - .13 * math.exp(-(gurt / .035) ** 2)) * (1 + .03 * self.rng.uniform(-1, 1)), z))
        rz += [(r * .9, l - .012), (r * .55, l), (0, l)]
        bm = bmesh.new()
        N = 20
        ringe = [[bm.verts.new((0, 0, z))] if rr < 1e-5 else [bm.verts.new((rr * (1 + .035 * math.sin(3 * TAU * j / N + z * 5)) * math.cos(TAU * j / N), rr * (1 + .035 * math.cos(2 * TAU * j / N + z * 9)) * math.sin(TAU * j / N), z)) for j in range(N)] for rr, z in rz]
        for u, w in zip(ringe, ringe[1:]):
            for j in range(N):
                k = (j + 1) % N
                f = list(dict.fromkeys([u[j % len(u)], u[k % len(u)], w[k % len(w)], w[j % len(w)]]))
                if len(f) > 2:
                    bm.faces.new(f)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        self.add(bm, mat, m=q)
        for t in (.2, .5, .8):
            self.dreh_([(r * .9, l * t - .02), (r * .93, l * t - .02), (r * .93, l * t + .02), (r * .9, l * t + .02)], 'gurt', n=20, m=q, zu=False, klein=True)

    def antenne(self, p, h=2.2, name=None):
        x, y, z = p
        self.zyl((x, y, z), .045, .05, 'lack', n=16)
        self.dreh_([(.032, .05), (.036, .09), (.028, .13), (.034, .17), (.022, .22), (.014, .26)], 'gummi', n=12, m=at(x, y, z))
        self.dreh_([(.009, .26), (.007, h * .5), (.003, h), (0, h + .01)], 'dunkel', n=6, m=at(x, y, z), klein=True, ton=1.0)

    # --- Räder --------------------------------------------------------------------------------------
    def reifen(self, r, b, felge, mat_felge='lack', stollen=22):
        """Geländereifen um die x-Achse, Mitte im Ursprung. felge: Felgenradius."""
        m = rot(0, 90, 0)
        h = b / 2
        t = .024
        s = r - felge
        pr = [(felge, -h * .78), (felge + s * .12, -h * .92), (felge + s * .45, -h * 1.0), (r - .07, -h * .96), (r - t - .012, -h * .84), (r - t, -h * .6), (r - t, 0)]
        pr += [(a, -z) for a, z in pr[-2::-1]]
        self.dreh_(pr, 'gummi', n=48, m=m, zu=False)
        for i in range(stollen):
            for s_ in (-1, 1):
                w = 360 * (i + (0 if s_ < 0 else .5)) / stollen
                q = m @ rot(0, 0, w)
                L = math.pi * r / stollen * .60
                bm = bmesh.new()
                o = [(r - t - .004, -L, s_ * .015), (r - t - .004, L * .7, s_ * .015), (r - t - .004, L, s_ * h * .72), (r - t - .004, -L * .6, s_ * h * .72)]
                u = [bm.verts.new(p) for p in o] + [bm.verts.new((r, p[1] * .85, p[2])) for p in o]
                e = [bm.verts.new((r - .075, -L * .6, s_ * h * .985)), bm.verts.new((r - .075, L, s_ * h * .985))]
                e2 = [bm.verts.new((r - .055, -L * .55, s_ * h * 1.03)), bm.verts.new((r - .055, L * .9, s_ * h * 1.03))]
                bm.faces.new((u[4], u[5], u[6], u[7]))
                bm.faces.new((u[0], u[1], u[5], u[4]))
                bm.faces.new((u[1], u[2], u[6], u[5]))
                bm.faces.new((u[3], u[0], u[4], u[7]))
                bm.faces.new((u[7], u[6], e2[1], e2[0]))
                bm.faces.new((e2[0], e2[1], e[1], e[0]))
                bm.faces.new((u[2], e[1], e2[1], u[6]))
                bm.faces.new((e[0], u[3], u[7], e2[0]))
                bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
                if sum((f.normal.x * f.calc_center_median().x) for f in bm.faces) < 0:
                    bmesh.ops.reverse_faces(bm, faces=bm.faces)
                self.add(bm, 'gummi', m=q, klein=True, glatt=False)
        # Felge: Schüssel, Nabe, Radmuttern, Löcher
        # Vorder- und Rückseite sind ein geschlossener Körper, sonst zeigen die Flächen nach innen
        vorn = [(felge + .012, h * .80), (felge + .016, h * .70), (felge - .015, h * .66), (felge - .03, h * .30), (felge * .72, h * .16), (felge * .60, h * .22), (felge * .52, h * .36), (felge * .30, h * .40), (felge * .28, h * .62), (felge * .22, h * .70), (0, h * .72)]
        self.dreh_([(0, -h * .1), (felge - .03, -h * .1), (felge - .02, -h * .6), (felge + .012, -h * .8)] + vorn, mat_felge, n=40, m=m, zu=False)
        for i in range(10):
            a = TAU * i / 10
            self.bolzen(m @ V(felge * .42 * math.cos(a), felge * .42 * math.sin(a), h * .38), (1, 0, 0), .015, .022, mat='stahl')
        for i in range(8):
            a = TAU * (i + .5) / 8
            self.dreh_([(0, 0), (felge * .085, 0)], 'dunkel', n=12, m=m @ at(felge * .80 * math.cos(a), felge * .80 * math.sin(a), h * .245) @ rot(0, 0, 0), zu=False, klein=True)

    def laufrolle(self, r, b, x, mat='lack'):
        """Doppel-Laufrolle um die x-Achse: zwei Scheiben mit Gummibandage, dazwischen Platz für die Führungszähne."""
        m = rot(0, 90, 0)
        h = b / 2
        for s in (-1, 1):
            a, e = s * h * .28, s * h
            self.dreh_([(r - .045, a), (r - .006, a), (r, a + s * .01), (r, e - s * .012), (r - .008, e), (r - .045, e)], 'gummi', n=40, m=m, zu=False)
            self.dreh_([(0, a), (r * .2, a), (r * .55, a + s * .02), (r - .045, a), (r - .045, e), (r - .05, e - s * .004), (r - .062, e - s * .03), (r * .62, e - s * .055), (r * .50, e - s * .045), (r * .40, e - s * .01), (r * .24, e), (r * .22, e + s * .03 * (s > 0)), (0, e + s * .035 * (s > 0))], mat, n=40, m=m, zu=False)
        for i in range(10):
            w = TAU * i / 10
            self.bolzen(m @ V(r * .45 * math.cos(w), r * .45 * math.sin(w), h - .028), (1, 0, 0), .013, .018)
        for i in range(6):
            w = TAU * i / 6
            self.bolzen(m @ V(r * .15 * math.cos(w), r * .15 * math.sin(w), h + .032), (1, 0, 0), .008, .008, mat='stahl')

    def triebrad(self, r, b, zaehne=11, mat='lack'):
        """Triebrad mit zwei Zahnkränzen."""
        m = rot(0, 90, 0)
        h = b / 2
        for s in (-1, 1):
            z0 = s * h * .72
            bm = bmesh.new()
            ring, innen = [], []
            n = zaehne * 6
            for j, zz in enumerate((z0 - .02, z0 + .02)):
                ring.append([]); innen.append([])
                for i in range(n):
                    a = TAU * i / n
                    k = i % 6
                    rr = r + (.0 if k in (0, 1) else (.028 if k in (2, 5) else .062))
                    ring[j].append(bm.verts.new((rr * math.cos(a), rr * math.sin(a), zz)))
                    innen[j].append(bm.verts.new((r * .72 * math.cos(a), r * .72 * math.sin(a), zz)))
            for i in range(n):
                k = (i + 1) % n
                bm.faces.new((ring[0][i], ring[0][k], innen[0][k], innen[0][i]))
                bm.faces.new((ring[1][i], ring[1][k], innen[1][k], innen[1][i]))
                bm.faces.new((ring[0][i], ring[0][k], ring[1][k], ring[1][i]))
                bm.faces.new((innen[0][i], innen[0][k], innen[1][k], innen[1][i]))
            bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
            self.add(bm, 'stahl', .004, seg=1, m=m, winkel=50)
            for i in range(zaehne):
                a = TAU * (i + .1) / zaehne
                self.bolzen(m @ V(r * .84 * math.cos(a), r * .84 * math.sin(a), z0 + s * .02), (s, 0, 0), .014, .016)
        self.dreh_([(0, -h * .7), (r * .5, -h * .7), (r * .74, -h * .7), (r * .74, -h * .55), (r * .45, -h * .4), (r * .45, h * .4), (r * .74, h * .55), (r * .74, h * .70), (r * .55, h * .72), (r * .50, h * .55), (r * .34, h * .52), (r * .30, h * .80), (0, h * .84)], mat, n=36, m=m, zu=False)

    def leitrad(self, r, b, mat='lack', speichen=8):
        m = rot(0, 90, 0)
        h = b / 2
        for s in (-1, 1):
            a, e = s * h * .30, s * h * .9
            self.dreh_([(r - .05, a), (r, a), (r, e), (r - .05, e), (r - .05, a)], 'stahl', n=40, m=m, zu=False)
            for i in range(speichen):
                q = m @ rot(0, 0, 360 * i / speichen)
                self.box(r * .22, -.03, min(a, e) + .03, r - .04, .03, max(a, e) - .03, mat, .008, m=q)
        self.dreh_([(0, -h * .9), (r * .28, -h * .9), (r * .28, h * .95), (r * .2, h * 1.02), (0, h * 1.03)], mat, n=28, m=m, zu=False)

    def kettenglied(self, b, teilung, dick=.05, polster=True):
        """Ein Kettenglied im Ursprung: Laufrichtung y, außen (Boden) -z, Führungszahn +z."""
        p = teilung
        for x0, x1 in ((-b / 2 + .035, -.035), (.035, b / 2 - .035)):
            self.box(x0, -p * .44, -dick * .5, x1, p * .44, dick * .32, 'kette', .008, klein=True)
            if polster:
                self.box(x0 + .02, -p * .32, -dick * 1.05, x1 - .02, p * .32, -dick * .45, 'gummi', .010, klein=True)
        for y in (-p * .46, p * .46):
            self.zyl((-b / 2, y, 0), .017, b, 'kette', 'x', n=8, fase=.003, klein=True)
        for s in (-1, 1): # Endverbinder
            self.box(s * b / 2 - .028, -p * .60, -dick * .55, s * b / 2 + .028, p * .60 * .1, dick * .55, 'kette', .012, klein=True)
        self.huelle([(-.045, -p * .30, 0), (.045, -p * .30, 0), (-.045, p * .30, 0), (.045, p * .30, 0), (-.014, -p * .12, .085), (.014, -p * .12, .085), (-.014, p * .12, .085), (.014, p * .12, .085)], 'kette', .008, klein=True)

    # --- Ausgabe ------------------------------------------------------------------------------------
    def fertig(self, ziel, ao=2048, proben=48, ao_dist=1.2):
        obj = {}
        mats = [bpy.data.materials.new(n) for n in self.mats]
        for m in mats:
            m.use_nodes = True
        for n, bm in self.gruppen.items():
            p = self.dreh[n]
            bmesh.ops.translate(bm, verts=bm.verts, vec=-p)
            bm.normal_update()
            me = bpy.data.meshes.new(n)
            bm.to_mesh(me)
            for m in mats:
                me.materials.append(m)
            o = bpy.data.objects.new(n, me)
            bpy.context.scene.collection.objects.link(o)
            obj[n] = o
        for n, o in obj.items():
            e = self.eltern[n]
            if e:
                o.parent = obj[e]
                o.location = self.dreh[n] - self.dreh[e]
            else:
                o.location = self.dreh[n]
        for i, n in enumerate(self.vorlagen): # beim Backen weit weg vom Fahrzeug
            obj[n].location = (30 + 6 * i, 0, 3)
        bpy.context.view_layer.update()
        for o in obj.values(): # leere Materialplätze entfernen, Normalen nach Flächengröße gewichten
            bpy.context.view_layer.objects.active = o
            for x in obj.values():
                x.select_set(x == o)
            bpy.ops.object.material_slot_remove_unused()
            w = o.modifiers.new("w", 'WEIGHTED_NORMAL')
            w.keep_sharp = False
            w.weight = 80
            bpy.ops.object.modifier_apply(modifier="w")
        dreiecke = 0
        for o in obj.values():
            o.data.calc_loop_triangles()
            dreiecke += len(o.data.loop_triangles)
        print("Dreiecke", dreiecke)
        if ao:
            self._ao(obj, mats, ziel, ao, proben, ao_dist)
        for n in self.vorlagen:
            obj[n].location = (0, 0, 0)
        for o in obj.values():
            o.select_set(True)
            o.data.color_attributes.active_color_index = 0
        bpy.ops.export_scene.gltf(filepath=ziel + ".glb", export_format='GLB', use_selection=True, export_yup=True, export_apply=False,
                                  export_materials='EXPORT', export_image_format='NONE', export_vertex_color="NAME", export_vertex_color_name="Farbe", export_all_vertex_colors=False, export_normals=True, export_tangents=False)
        return obj

    def _ao(self, obj, mats, ziel, gr, proben, dist):
        sc = bpy.context.scene
        for o in obj.values(): # nur große Teile bekommen Platz in der Karte
            o.select_set(True)
            kl = o.data.attributes["klein"].data
            for p in o.data.polygons:
                p.select = kl[p.index].value == 0
            for e in o.data.edges: e.select = False
            for v in o.data.vertices: v.select = False
            for p in o.data.polygons:
                if p.select:
                    for v in p.vertices: o.data.vertices[v].select = True
        bpy.context.view_layer.objects.active = list(obj.values())[0]
        bpy.ops.object.mode_set(mode='EDIT')
        bpy.ops.mesh.select_mode(type='FACE')
        bpy.ops.uv.smart_project(angle_limit=math.radians(60), island_margin=.0015, area_weight=.2, scale_to_bounds=False)
        bpy.ops.object.mode_set(mode='OBJECT')
        img = bpy.data.images.new("ao", gr, gr, alpha=False)
        img.colorspace_settings.name = 'Non-Color'
        for m in mats:
            t = m.node_tree.nodes.new('ShaderNodeTexImage')
            t.image = img
            m.node_tree.nodes.active = t
        w = bpy.data.worlds.new("w")
        sc.world = w
        w.light_settings.distance = dist
        sc.render.engine = 'CYCLES'
        sc.cycles.samples = proben
        sc.cycles.device = 'CPU'
        sc.render.bake.margin = 6
        bpy.ops.object.bake(type='AO', use_clear=True)
        img.filepath_raw = ziel + "_ao.jpg"
        img.file_format = 'JPEG'
        img.save()
        for m in mats:
            m.node_tree.nodes.clear()
