"""Gemeinsame Bausteine der Strandmodelle: Quader mit Fase, Balken, Rohre und Gitter, je Modell ein Netz mit UV in Metern."""
import random
import bpy, bmesh
from mathutils import Matrix, Vector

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
