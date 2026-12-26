"""Baukasten für Altbau-Häuser (Blender-Python, Einheit Meter).

Koordinaten: x entlang der Fassade, y ins Haus hinein (Fassade bei y = 0), z nach oben.
Jede Funktion schreibt in einen MeshBuilder; `to_mesh` macht daraus ein Blender-Mesh mit
UVs in Metern (Würfelprojektion), damit Texturen überall denselben Maßstab haben.
"""
import math
import random
import zlib

import bmesh
import bpy
from mathutils import Matrix, Vector
from mathutils.geometry import tessellate_polygon

TAU = math.tau


class MeshBuilder:
    """Sammelt Flächen mit Materialnamen. Jeder Körper ist geschlossen, damit Normalen eindeutig sind."""

    def __init__(self):
        self.v, self.f, self.m, self.s, self.sheets = [], [], [], [], set()
        self.uv2 = {}                                         # Fläche -> [(Feld, Höhe)] für Räume hinter Glas (raum.gdshader)

    def face(self, pts, mat, smooth=False, sheet=False):
        i = len(self.v)
        self.v += [tuple(p) for p in pts]
        if sheet:
            self.sheets.add(len(self.f))
        self.f.append(tuple(range(i, i + len(pts))))
        self.m.append(mat)
        self.s.append(smooth)

    def add(self, other, matrix=None):
        matrix = matrix or Matrix()
        i, k = len(self.v), len(self.f)
        self.v += [tuple(matrix @ Vector(p)) for p in other.v]
        self.f += [tuple(a + i for a in f) for f in other.f]
        self.m += other.m
        self.s += other.s
        self.sheets |= {a + k for a in other.sheets}
        self.uv2.update({a + k: q for a, q in other.uv2.items()})

    def box(self, x0, y0, z0, x1, y1, z1, mat):
        p = [(x, y, z) for z in (z0, z1) for y in (y0, y1) for x in (x0, x1)]
        for q in ((0, 2, 3, 1), (4, 5, 7, 6), (0, 1, 5, 4), (2, 6, 7, 3), (0, 4, 6, 2), (1, 3, 7, 5)):
            self.face([p[a] for a in q], mat)

    def prism(self, outer, holes, d0, d1, to3d, mat, back=None, reveal=None, rand=None):
        """Platte aus einem 2D-Umriss mit Löchern: Vorderseite, Rückseite, Laibungen und Außenrand (rand, sonst wie Laibungen)."""
        loops = [outer] + list(holes)
        flat = [p for l in loops for p in l]
        tris = tessellate_polygon([[Vector((p[0], p[1], 0)) for p in l] for l in loops])
        for t in tris:
            self.face([to3d(*flat[a], d0) for a in t], mat)
            self.face([to3d(*flat[a], d1) for a in reversed(t)], back or mat)
        for n, l in enumerate(loops):
            for a, b in zip(l, l[1:] + l[:1]):
                self.face([to3d(*a, d0), to3d(*b, d0), to3d(*b, d1), to3d(*a, d1)],
                          (reveal or mat) if n else (rand or reveal or mat))

    def sweep(self, path, profile, to3d, mat, closed=False, smooth=False):
        """Zieht ein geschlossenes Profil [(Versatz nach links, Tiefe)] mit Gehrung am Pfad entlang."""
        n = len(path)
        rings = []
        for i, p in enumerate(path):
            p = Vector(p)
            a = Vector(path[i - 1]) if i or closed else None
            b = Vector(path[(i + 1) % n]) if i < n - 1 or closed else None
            d0 = (p - a).normalized() if a is not None else (b - p).normalized()
            d1 = (b - p).normalized() if b is not None else d0
            n0, n1 = Vector((-d0.y, d0.x)), Vector((-d1.y, d1.x))
            mit = (n0 + n1).normalized()
            mit /= max(mit.dot(n0), 0.2)
            rings.append([to3d(p.x + mit.x * o, p.y + mit.y * o, d) for o, d in profile])
        k = len(profile)
        for i in range(n if closed else n - 1):
            r, s = rings[i], rings[(i + 1) % n]
            for j in range(k):
                self.face([r[j], s[j], s[(j + 1) % k], r[(j + 1) % k]], mat, smooth)
        if not closed:
            self.face(rings[0], mat)
            self.face(rings[-1][::-1], mat)

    def tube(self, pts, r, mat, n=8):
        """Rundstab entlang eines 3D-Pfads (Schmiedeeisen, Rohre)."""
        pts = [Vector(p) for p in pts]
        ref = Vector((0, 0, 1))
        rings = []
        for i, p in enumerate(pts):
            d = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized()
            u = d.cross(ref)
            if u.length < 0.1:
                u = d.cross(Vector((0, 1, 0)))
            u.normalize()
            w = d.cross(u).normalized()
            rings.append([p + r * (math.cos(TAU * k / n) * u + math.sin(TAU * k / n) * w) for k in range(n)])
        for a, b in zip(rings, rings[1:]):
            for k in range(n):
                self.face([a[k], b[k], b[(k + 1) % n], a[(k + 1) % n]], mat, True)
        self.face(rings[0], mat)
        self.face(rings[-1][::-1], mat)

    def lathe(self, prof, cx, cy, mat, n=20, smooth=True):
        """Drehkörper aus [(Radius, z)]."""
        rings = [[(cx + r * math.cos(TAU * k / n), cy + r * math.sin(TAU * k / n), z) for k in range(n)]
                 for r, z in prof]
        for a, b in zip(rings, rings[1:]):
            for k in range(n):
                self.face([a[k], a[(k + 1) % n], b[(k + 1) % n], b[k]], mat, smooth)
        self.face(rings[0][::-1], mat)
        self.face(rings[-1], mat)


# Möbel und Spielgeräte: Namen mit Gebrauchsspuren (src/shaders/gebraucht.gdshader); schule.py schaltet es ein
SPUREN = False
GEBRAUCHT = {"kiefer", "eiche", "eiche_dunkel", "rundholz", "lack_weiss", "lack_blau", "lack_rot", "lack_gelb", "lack_gruen", "lack_orange", "lack_grau", "lack_salbei",
             "lack_petrol", "lack_schwarz", "lack_creme", "lack_taube", "lack_ocker", "lack_rosa", "lack_wein", "k_salbei", "k_salbei_dunkel", "k_nebel", "k_taube", "k_nacht",
             "k_senf", "k_ziegel", "k_ziegel_hell", "k_creme", "k_grau"}
DACH = {"dachziegel", "ziegel_ton", "schiefer", "schiefer_grau"}


def to_mesh(b, name, bevel=0.0, two_sided=False):
    """MeshBuilder -> Blender-Mesh: verschweißen, Normalen, Fase, UVs, Materialien."""
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    vs = [bm.verts.new(p) for p in b.v]
    uv = bm.loops.layers.uv.new("UVMap")
    uv2 = bm.loops.layers.uv.new("Raum") if b.uv2 else None
    names = []
    sheet = []
    for i, (f, m, s) in enumerate(zip(b.f, b.m, b.s)):
        if m not in names:
            names.append(m)
        try:
            face = bm.faces.new([vs[a] for a in f])
        except ValueError:
            continue
        face.material_index = names.index(m)
        face.smooth = s
        for l, q in zip(face.loops, b.uv2.get(i, ())):
            l[uv2].uv = q
        if i in b.sheets:
            sheet.append(face)
    solid = [f for f in bm.faces if f not in set(sheet)]
    bmesh.ops.remove_doubles(bm, verts=list({v for f in solid for v in f.verts}), dist=1e-5)
    bmesh.ops.dissolve_degenerate(bm, dist=1e-6, edges=bm.edges[:])
    sheet = {f for f in sheet if f.is_valid}
    bmesh.ops.recalc_face_normals(bm, faces=[f for f in bm.faces if f not in sheet])
    if bevel:
        edges = [e for e in bm.edges if len(e.link_faces) == 2 and not all(f.smooth for f in e.link_faces)
                 and e.calc_face_angle(0) > math.radians(35)]
        bmesh.ops.bevel(bm, geom=edges, offset=bevel, segments=1, affect="EDGES", clamp_overlap=True,
                        profile=0.5, material=-1)
    dach = {i for i, m in enumerate(names) if m in DACH}
    for f in bm.faces:
        n = f.normal
        if f.material_index in dach and .15 < n.z < .985 and abs(n.x * n.y) < .25:   # Dachfläche: Reihen waagerecht, Maß entlang der Schräge
            t = Vector((-n.y, n.x, 0)).normalized()
            r = n.cross(t)
            for l in f.loops:
                l[uv].uv = (l.vert.co.dot(t), l.vert.co.dot(r))
            continue
        ax = max(range(3), key=lambda a: abs(n[a]) - (0.02 if a == 0 else 0))
        for l in f.loops:
            c = l.vert.co
            l[uv].uv = (c.x, c.y) if ax == 2 else (c.x, c.z) if ax == 1 else (c.y, c.z)
    if SPUREN and GEBRAUCHT & set(names):                      # Lage auf der Fläche für abgegriffene Kanten
        far = bm.loops.layers.float_color.new("Color")
        q = lambda s: min(math.sqrt(s / 4), 1)
        for f in bm.faces:
            L = f.loops
            if len(L) == 4 and not f.smooth:
                p = [l.vert.co for l in L]
                w, hh = ((p[1] - p[0]).length + (p[2] - p[3]).length) / 2, ((p[2] - p[1]).length + (p[3] - p[0]).length) / 2
                for l, (a, c) in zip(L, ((0, 0), (1, 0), (1, 1), (0, 1))):
                    l[far] = (a, c, q(w), q(hh))
            else:
                for l in L:
                    l[far] = (1, 1, 1, 1)
        names = [m + "_g" if m in GEBRAUCHT else m for m in names]
    bm.to_mesh(me)
    bm.free()
    for m in names:
        me.materials.append(bpy.data.materials.get(m) or bpy.data.materials.new(m))
    return me


# ---- Abbildungen 2D -> 3D ------------------------------------------------------------------
def front(y=0.0):
    """Fassadenebene: Tiefe d zeigt aus der Wand heraus (nach -y)."""
    return lambda u, v, d: (u, y - d, v)


def plan(z=0.0):
    return lambda u, v, d: (u, v, z + d)


def side(x=0.0):
    return lambda u, v, d: (x + d, u, v)


def rect(x0, z0, x1, z1):
    return [(x0, z0), (x1, z0), (x1, z1), (x0, z1)]


def spur(b, x0, x1, z, l=.8, y=-.005):
    """Wasserspuren vor der Wandfläche y (außen = -y) unter einer Tropfkante bei z, Länge l (src/shaders/laufspur.gdshader)."""
    k = zlib.crc32(f"{x0:.2f}{x1:.2f}{z:.2f}{len(b.f)}".encode()) % 97
    b.uv2[len(b.f)] = [(k + .001, 0), (k + .999, 0), (k + .999, 1), (k + .001, 1)]
    b.face([(x0, y, z - l), (x1, y, z - l), (x1, y, z), (x0, y, z)], "laufspur", sheet=True)


def scheibe(b, x0, z0, x1, z1, y, mat, feld, breite, boden=0.0):
    """Einfache Glasscheibe mit Zimmer dahinter (raum.gdshader); breite = Meter je Feld wie in src/materials.gd, ein Zimmer je Öffnung."""
    m = (x0 + x1) / 2
    q = lambda x, z: (feld + .5 + (x - m) / breite, z - boden)
    b.uv2[len(b.f)] = [q(x0, z0), q(x1, z0), q(x1, z1), q(x0, z1)]
    b.face([(x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1)], mat, sheet=True)


def notched(x0, z0, x1, z1, doors):
    """Wandumriss mit Türöffnungen [(x0, x1, höhe)], die bis zum Boden reichen."""
    p = [(x0, z0)]
    for a, b, h in sorted(doors):
        p += [(a, z0), (a, h), (b, h), (b, z0)]
    return p + [(x1, z0), (x1, z1), (x0, z1)]


# ---- Profile (Versatz, Tiefe) ---------------------------------------------------------------
def arc(cx, cy, r, a0, a1, n=5):
    return [(cx + r * math.cos(math.radians(a0 + (a1 - a0) * i / n)),
             cy + r * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]


def p_cornice(h, d):
    """Gesims: Höhe h, Ausladung d; Wulst, Platte, Kehle."""
    q = [(0, 0), (0, d * .22), (h * .12, d * .22), (h * .12, d * .30)]
    q += [(h * .12 + h * .2 * t, d * (.30 + .28 * math.sin(t * math.pi / 2))) for t in (.25, .5, .75, 1)]
    q += [(h * .36, d * .82), (h * .60, d * .82), (h * .60, d * .87)]
    q += [(h * (.60 + .28 * t), d * (.87 + .13 * (1 - math.cos(t * math.pi / 2)))) for t in (.33, .66, 1)]
    return q + [(h * .94, d), (h, d * .9), (h, 0)]


def p_architrave(w, d):
    """Fensterfaschen: abgetreppt mit äußerem Wulst (Versatz nach außen)."""
    return [(0, -.02), (0, d * .45), (w * .38, d * .45), (w * .38, d * .62), (w * .70, d * .62)] + \
           [(w * .70 + w * .3 * t, d * (.62 + .38 * math.sin(t * math.pi / 2))) for t in (.3, .6, .9)] + \
           [(w, d), (w, -.02)]


def p_crown(h, d):
    """Stuckprofil zwischen Wand und Decke (innen)."""
    return [(0, 0), (0, d), (-h * .12, d), (-h * .12, d * .85)] + \
           [(-h * (.12 + .68 * t), d * (.85 - .62 * math.sin(t * math.pi / 2))) for t in (.2, .4, .6, .8, 1)] + \
           [(-h * .8, d * .12), (-h, d * .12), (-h, 0)]


P_BASE = [(0, 0), (0, .022), (.11, .022), (.118, .017), (.13, .017), (.142, .008), (.145, 0)]
P_CASING = [(0, 0), (0, .02), (.02, .026), (.065, .026), (.075, .034), (.092, .034), (.1, .02), (.1, 0)]


# ---- Fenster, Türen --------------------------------------------------------------------------
def frame_rect(b, x0, z0, x1, z1, w, y0, y1, mat, wb=None):
    """Rechteckrahmen aus vier Hölzern."""
    wb = wb or w
    b.box(x0, y0, z0, x0 + w, y1, z1, mat)
    b.box(x1 - w, y0, z0, x1, y1, z1, mat)
    b.box(x0 + w, y0, z0, x1 - w, y1, z0 + wb, mat)
    b.box(x0 + w, y0, z1 - w, x1 - w, y1, z1, mat)


def sash(b, x0, z0, x1, z1, y, bars=0, mat="lack_weiss"):
    """Fensterflügel mit Kittfalz, Sprossen und Glasscheibe."""
    s = .05
    frame_rect(b, x0, z0, x1, z1, s, y, y + .045, mat, .062)
    frame_rect(b, x0 + s, z0 + .062, x1 - s, z1 - s, .009, y + .012, y + .036, mat)
    for i in range(bars):
        z = z0 + (z1 - z0) * (i + 1) / (bars + 1)
        b.box(x0 + s, y + .008, z - .012, x1 - s, y + .037, z + .012, mat)
    b.box(x0 + s, y + .021, z0 + .06, x1 - s, y + .027, z1 - s, "fensterscheibe")


def window(w, h, door=False, leaves=True):
    """Altbau-Holzfenster mit Kämpfer, zwei Flügeln, Oberlichtern. Ursprung: Mitte unten, Fassadenebene."""
    b = MeshBuilder()
    y, f, x = .15, .055, w / 2
    frame_rect(b, -x, 0, x, h, f, y, y + .08, "lack_weiss", .06)
    kz = h - (.56 if h > 1.9 else .48)
    b.box(-x + f, y - .012, kz - .04, x - f, y + .08, kz + .04, "lack_weiss")
    b.sweep([(x - f, kz + .02), (-x + f, kz + .02)], [(0, 0), (0, .035), (-.02, .035), (-.045, .01), (-.045, 0)],
            front(y - .012), "lack_weiss")
    low = .06
    for s in (-1, 1):
        b.add(window_leaf(w, h, door, s), Matrix.Translation((s * (x - f), y + .012, 0))) if leaves else None
    sash(b, -x + f, kz + .038, -.004, h - f, y + .012, 0)
    sash(b, .004, kz + .038, x - f, h - f, y + .012, 0)
    b.box(-.022, y - .004, kz + .04, .022, y + .014, h - f, "lack_weiss")
    for s in (-1, 1):
        for z in (low + .2, kz - .3):
            b.tube([(s * (x - f + .004), y + .062, z - .04), (s * (x - f + .004), y + .062, z + .04)], .008, "messing")
    return b


def window_leaf(w, h, door, s):
    """Einzelner Fensterflügel. Ursprung: Bandseite, Flügelaußenseite; s = -1 links, 1 rechts."""
    b, x, f = MeshBuilder(), w / 2, .055
    kz = h - (.56 if h > 1.9 else .48)
    o = s * (x - f)
    a, c = sorted((s * .004 - o, 0.0))
    low = .06
    if door:
        frame_rect(b, a, low, c, .66, .085, 0, .045, "lack_weiss", .13)
        b.box(a + .08, .014, low + .12, c - .08, .033, .58, "lack_weiss")
        b.box(a + .12, .006, low + .17, c - .12, .038, .53, "lack_weiss")
        low = .655
    sash(b, a, low, c, kz - .038, 0, 0)
    if not door:                                                           # Wetterschenkel
        b.sweep([(c, .08), (a, .08)], [(0, 0), (.0, .03), (-.035, .012), (-.035, 0)], front(0), "lack_weiss")
    if s < 0:                                                              # Schlagleiste und Olive
        b.box(-o - .028, -.018, .07, -o + .028, .002, kz - .04, "lack_weiss")
        zg = kz * .52 if not door else 1.05
        b.box(-o - .032, .045, zg - .05, -o - .008, .052, zg + .05, "messing")
        b.tube([(-o - .02, .048, zg), (-o - .02, .083, zg)], .007, "messing")
        b.tube([(-o - .02, .083, zg + .012), (-o - .02, .086, zg - .1)], .008, "messing")
    return b


# ---- Fenster, Türen (Fortsetzung) ----------------------------------------------------------------
def panel_door(w, h, mat, layout, y=0.0, t=.045, glazed=0, handle=1):
    """Türblatt mit Füllungen. layout: Höhen der Querhölzer als Anteile; Ursprung an der Bandseite unten."""
    b = MeshBuilder()
    s = .11
    zs = [.0] + [h * a for a in layout] + [h]
    b.box(0, y, 0, s, y + t, h, mat)
    b.box(w - s, y, 0, w, y + t, h, mat)
    for i, z in enumerate(zs):
        r = .2 if i == 0 else s
        a = z if i == 0 else (z - r if i == len(zs) - 1 else z - r / 2)
        b.box(s, y, a, w - s, y + t, a + r, mat)
    for i in range(len(zs) - 1):
        a = zs[i] + (.2 if i == 0 else .055)
        c = zs[i + 1] - (s if i == len(zs) - 2 else .055)
        x0, x1 = s, w - s
        gl = i >= len(zs) - 1 - glazed
        for yy, sg in ((y, 1), (y + t, -1)):
            b.sweep(rect(x0, a, x1, c), [(0, 0), (0, .004), (.012, .004), (.028, -.012), (.028, -.018), (0, -.018)],
                    (lambda u, v, d, yy=yy, sg=sg: (u, yy - sg * d, v)), mat, closed=True)
        if gl:
            b.box(x0, y + t / 2 - .003, a, x1, y + t / 2 + .003, c, "fensterscheibe")
        else:
            b.box(x0, y + .016, a, x1, y + t - .016, c, mat)
            if x1 - x0 > .3 and c - a > .25:
                b.box(x0 + .075, y + .007, a + .075, x1 - .075, y + t - .007, c - .075, mat)
    if handle:
        hx, hz = w - .055, 1.05
        for yy, sg in ((y, -1), (y + t, 1)):
            b.box(hx - .02, min(yy, yy + sg * .006), hz - .15, hx + .02, max(yy, yy + sg * .006), hz + .06, "messing")
            b.tube([(hx, yy, hz), (hx, yy + sg * .05, hz)], .009, "messing")
            b.tube([(hx, yy + sg * .05, hz), (hx - .03, yy + sg * .055, hz + .004), (hx - .12, yy + sg * .05, hz - .004)],
                   .009, "messing")
    return b


# ---- Fassadenschmuck --------------------------------------------------------------------------
def console(w, h, d, mat="stuck"):
    """Volutenkonsole, Oberkante bei z = 0."""
    b = MeshBuilder()
    pts = [(0, 0), (d, 0), (d, -h * .12)]
    pts += [(d * .80 + d * .17 * math.cos(math.radians(a)), -h * .22 + h * .10 * math.sin(math.radians(a)))
            for a in range(60, -121, -30)]
    pts += [(d * (.62 - .34 * t + .06 * math.sin(t * math.pi)), -h * (.30 + .42 * t)) for t in (.2, .4, .6, .8, 1)]
    pts += [(d * .16 + d * .14 * math.cos(math.radians(a)), -h * .84 + h * .10 * math.sin(math.radians(a)))
            for a in range(60, -121, -30)] + [(0, -h * .97)]
    b.prism(pts[::-1], [], -w / 2, w / 2, lambda u, v, e: (e, -u, v), mat)
    for a, r in ((.80, .10), (.16, .08)):
        zz = -h * (.22 if a > .5 else .84)
        for s in (-1, 1):
            b.tube([(s * w * .5, -d * a, zz), (s * (w * .5 + .012), -d * a, zz)], h * r * .7, mat, 10)
    return b


def surround(w, h, style, mat="stuck"):
    """Fenstereinfassung: 'giebel', 'gesims' oder 'schlicht'. Ursprung wie beim Fenster."""
    b = MeshBuilder()
    x, a = w / 2, .16
    b.sweep([(x, 0), (x, h), (-x, h), (-x, 0)], [(-o, d) for o, d in p_architrave(a, .06)], front(), mat)
    if style == "schlicht":
        b.prism([(-.10, h - .0), (.10, h - .0), (.14, h + .27), (-.14, h + .27)], [], -.02, .10, front(), mat)
        b.sweep([(x + a + .04, h + a + .03), (-x - a - .04, h + a + .03)],
                [(-p, q) for p, q in p_cornice(.09, .10)], front(), mat)
        return b
    z = h + a + .16
    b.box(-x - a, -.035, h + a, x + a, .02, z, mat)
    X = x + a + .1
    pc = [(-p, q) for p, q in p_cornice(.15, .24)]
    b.sweep([(X, z), (-X, z)], pc, front(), mat)
    for s in (-1, 1):
        b.add(console(.12, .36, .17, mat), Matrix.Translation((s * (x + a * .5), -.03, z)))
    if style == "giebel":
        zt, hh = z + .15, .42
        b.prism([(-X + .05, zt), (X - .05, zt), (0, zt + hh)], [], -.02, .05, front(), mat)
        b.sweep([(X, zt - .01), (0, zt + hh), (-X, zt - .01)], [(-p, q) for p, q in p_cornice(.12, .25)], front(), mat)
        boss = MeshBuilder()
        boss.lathe([(.11, 0), (.11, .02), (.085, .03), (.07, .03), (.055, .045), (.0002, .06)], 0, 0, mat, 20)
        b.add(boss, Matrix.Translation((0, -.05, zt + .17)) @ Matrix.Rotation(math.pi / 2, 4, "X"))
    return b


def sill(w, mat="stuck"):
    b = MeshBuilder()
    X = w / 2 + .2
    b.sweep([(X, 0), (-X, 0)], [(.0, -.15), (.0, .10), (.012, .125), (.055, .125), (.065, .09), (.10, .07), (.10, -.15)],
            front(), mat)
    for s in (-1, 1):
        b.add(console(.1, .16, .08, mat), Matrix.Translation((s * (w / 2 + .08), 0, -.1)))
    return b


def scroll(cx, cz, r, turns, a0, sgn=1, n=26):
    return [(cx + r * (1 - .82 * t / n) * math.cos(a0 + sgn * TAU * turns * t / n),
             cz + r * (1 - .82 * t / n) * math.sin(a0 + sgn * TAU * turns * t / n)) for t in range(n + 1)]


def railing(L, h=.98, mat="schmiedeeisen", fine=True):
    """Schmiedeeisernes Geländer entlang x von 0 bis L."""
    b = MeshBuilder()
    b.sweep([(0, h), (L, h)], [(-.018, -.026), (-.018, .026), (.006, .026), (.018, .012), (.018, -.012), (.006, -.026)],
            front(), mat)
    for z in (.10, .24, h - .15):
        b.box(0, -.010, z - .008, L, .010, z + .008, mat)
    n = max(1, round(L / .44))
    p = L / n
    for i in range(n + 1):
        x = min(max(i * p, .014), L - .014)
        b.box(x - .012, -.012, 0, x + .012, .012, h, mat)
        b.lathe([(.005, h * .5 - .04), (.024, h * .5 - .012), (.024, h * .5 + .012), (.005, h * .5 + .04)], x, 0, mat, 10)
    z0, z1 = .24, h - .15
    zm = (z0 + z1) / 2
    for i in range(n):
        c = i * p + p / 2
        b.box(c - .007, -.007, .1, c + .007, .007, z1, mat)
        for s in (-1, 1):                                      # Herz-Voluten
            r = p * .19
            top = scroll(c + s * p * .235, z1 - r - .012, r, 1.35, math.pi / 2 - s * 1.2, -s, 20 if fine else 10)
            low = scroll(c + s * p * .235, z0 + r + .012, r, 1.35, -math.pi / 2 + s * 1.2, s, 20 if fine else 10)
            pts = top[::-1] + low
            b.tube([(q[0], 0, q[1]) for q in pts], .0062, mat, 5 if fine else 3)
            b.tube([(c + s * p * .235 + r * .55 * math.cos(TAU * k / 14), 0, .17 + .045 * math.sin(TAU * k / 14))
                    for k in range(15)], .005, mat, 5 if fine else 3)
        for k in (.25, .75):
            x = i * p + p * k
            b.box(x - .005, -.005, z1, x + .005, .005, h - .01, mat)
    return b


def balcony(w, d, fine=True):
    """Balkon: Platte mit Profilkante, Konsolen, Geländer. Ursprung: Mitte, Oberkante, Fassade."""
    b = MeshBuilder()
    x = w / 2
    b.box(-x + .02, -d + .02, -.16, x - .02, .02, -.03, "stuck")
    b.box(-x + .03, -d + .03, -.031, x - .03, 0, -.004, "granit")
    b.sweep([(x, .02), (x, -d), (-x, -d), (-x, .02)], [(-.03, -.17), (0, -.17), (0, -.13), (.04, -.10), (.055, -.06),
                                                    (.055, -.02), (.045, 0), (-.03, 0)], plan(), "stuck")
    for s in (-1, 1):
        b.add(console(.2, .62, d * .82), Matrix.Translation((s * (x - .28), 0, -.16)))
    b.add(railing(w - .08, fine=fine), Matrix.Translation((-x + .04, -d + .06, 0)))
    for s in (-1, 1):
        b.add(railing(d - .07, fine=fine), Matrix.Translation((s * (x - .05), -d + .06, 0)) @ Matrix.Rotation(math.pi / 2, 4, "Z"))
    return b


# ---- Innenausbau --------------------------------------------------------------------------------
def curtain(w, h, seed=0, folds=9, mat="vorhang", amp=.035, res=(8, 14)):
    """Stoffbahn mit unregelmäßigen Falten; Ursprung: linke obere Ecke, hängt nach unten."""
    b, r = MeshBuilder(), random.Random(seed)
    ph, am = r.random() * 6, [r.uniform(.6, 1.3) for _ in range(folds + 2)]
    nx, nz = folds * res[0], res[1]
    g = []
    for j in range(nz + 1):
        t = j / nz
        row = []
        for i in range(nx + 1):
            u = i / nx * folds
            k = am[int(u)] * (1 - u % 1) + am[int(u) + 1] * (u % 1)
            y = amp * k * math.sin(TAU * u + ph + .35 * math.sin(3 * t + u)) * (.55 + .45 * t)
            x = w * i / nx + .012 * math.sin(2 * TAU * u + ph) + .02 * math.sin(2.2 * t + ph) * t
            row.append((x, y, -h * t + (.004 * math.sin(TAU * u) if j == nz else 0)))
        g.append(row)
    base = len(b.v)
    b.v += [p for row in g for p in row]
    for j in range(nz):
        for i in range(nx):
            a = base + j * (nx + 1) + i
            b.sheets.add(len(b.f))
            b.f.append((a, a + nx + 1, a + nx + 2, a + 1))
            b.m.append(mat)
            b.s.append(True)
    return b


def curtain_set(w, h, mat="vorhang", seed=0, sheer=True):
    """Zwei Schals, Gardine und Stange für ein Fenster der Breite w. Ursprung: Mitte, Stangenhöhe."""
    b = MeshBuilder()
    X = w / 2 + .22
    b.tube([(-X - .1, 0, 0), (X + .1, 0, 0)], .012, "messing", 10)
    for s in (-1, 1):
        knob = MeshBuilder()
        knob.lathe([(.012, 0), (.028, .02), (.03, .04), (.018, .06), (.004, .07)], 0, 0, "messing", 12)
        b.add(knob, Matrix.Translation((s * (X + .1), 0, 0)) @ Matrix.Rotation(s * math.pi / 2, 4, "Y"))
        b.box(s * X - .01, -.012, -.03, s * X + .01, .13, -.012, "messing")
    b.add(curtain(.42, h, seed, 5, mat), Matrix.Translation((-X, 0, -.015)))
    b.add(curtain(.42, h, seed + 7, 5, mat), Matrix.Translation((X - .42, 0, -.015)))
    if sheer:
        b.add(curtain(w + .1, h - .02, seed + 3, 16, "gardine", .014), Matrix.Translation((-w / 2 - .05, .07, -.02)))
    return b


def radiator(w, h=.62):
    """Gussheizkörper, Ursprung: Mitte unten, Rückseite bei y = 0 (steht nach -y vor)."""
    b = MeshBuilder()
    n = int(w / .06)
    for i in range(n):
        x = -w / 2 + (i + .5) * w / n
        for y in (-.075, -.135):
            b.lathe([(.012, .09), (.022, .12), (.017, .16), (.017, h - .07), (.022, h - .03), (.012, h)], x, y, "heizkoerper", 8)
        b.box(x - .018, -.15, h - .055, x + .018, -.06, h - .02, "heizkoerper")
        b.box(x - .018, -.15, .10, x + .018, -.06, .14, "heizkoerper")
    for s in (-1, 1):
        b.box(s * (w / 2 - .06) - .015, -.13, 0, s * (w / 2 - .06) + .015, -.08, .1, "heizkoerper")
    x = w / 2 + .05
    b.tube([(w / 2 - .02, -.105, .12), (x, -.105, .12), (x, -.105, .0)], .011, "heizkoerper")
    b.tube([(w / 2, -.105, h - .04), (x + .03, -.105, h - .04)], .018, "messing")
    return b


def rosette(r=.42):
    """Deckenrosette, Oberseite bei z = 0."""
    b = MeshBuilder()
    b.lathe([(r * a, -d) for a, d in ((.0001, .045), (.16, .045), (.2, .03), (.3, .028), (.36, .05), (.42, .05), (.48, .025),
                                      (.74, .02), (.80, .04), (.9, .042), (.97, .02), (1, .0))][::-1], 0, 0, "stuck_innen", 48)
    for k in range(16):
        a = TAU * k / 16
        b.lathe([(.0002, -.05), (.03, -.042), (.05, -.02), (.05, -.01)], r * .61 * math.cos(a), r * .61 * math.sin(a),
                "stuck_innen", 10)
    return b


BALUSTER = [(.022, 0), (.022, .1), (.014, .115), (.026, .14), (.014, .165), (.012, .2), (.026, .32), (.024, .4), (.013, .55),
            (.012, .62), (.022, .64), (.013, .66), (.018, .7), (.018, .86)]


# ---- Möbelmodule mit beweglichen Teilen ----------------------------------------------------------
# Alle Module: Rückseite bei y = 0, Front zeigt nach -y, Ursprung links unten.
def carcass(w, h, d, mat, z=.0, shelves=(.5,), plinth=0.0):
    """Offener Korpus: Seiten, Boden, Deckel, Rückwand, Einlegeböden."""
    b, t = MeshBuilder(), .018
    b.box(0, -d, z + plinth, t, 0, z + h, mat)
    b.box(w - t, -d, z + plinth, w, 0, z + h, mat)
    b.box(t, -d, z + plinth, w - t, 0, z + plinth + t, mat)
    b.box(t, -d, z + h - t, w - t, 0, z + h, mat)
    b.box(t, -.012, z + plinth + t, w - t, 0, z + h - t, mat)
    for s in shelves:
        b.box(t, -d + .03, z + h * s, w - t, -.012, z + h * s + t, "eiche")
    if plinth:
        b.box(.0, -d + .06, z, w, 0, z + plinth, "schmiedeeisen")
    return b


def front_panel(w, h, mat, hinge=None, frame=True):
    """Möbelfront mit Rahmen. hinge: 'l'/'r' Tür (Ursprung am Band), None = Schubladenblende (Ursprung links unten)."""
    b, g = MeshBuilder(), .003
    b.box(g, -.02, g, w - g, 0, h - g, mat)
    if frame and h > .2 and w > .2:
        b.sweep(rect(.06, .06, w - .06, h - .06), [(0, .015), (0, .028), (.014, .028), (.022, .020), (.022, .015)], front(), mat, closed=True)
    if hinge:
        x, z = (w - .035 if hinge == "l" else .035), (h - .09 if h < .75 else h * .5)
        knob = MeshBuilder()
        knob.lathe([(.006, 0), (.006, .014), (.013, .020), (.014, .027), (.008, .032), (.0004, .033)], 0, 0, "messing", 12)
        b.add(knob, Matrix.Translation((x, -.02, z)) @ Matrix.Rotation(math.pi / 2, 4, "X"))
    else:
        c, z = w / 2, h * .5
        b.tube([(c - .055, -.018, z), (c - .055, -.045, z), (c + .055, -.045, z), (c + .055, -.018, z)], .006, "messing")
    if hinge == "r":
        b.v = [(p[0] - w, p[1], p[2]) for p in b.v]
    return b


def drawer(w, h, d, mat):
    """Schublade mit echtem Kasten."""
    b = front_panel(w, h, mat, None, h > .22)
    a, c, t = .024, w - .024, .012
    b.box(a, -.001, .02, a + t, d - .04, h - .03, "eiche")
    b.box(c - t, -.001, .02, c, d - .04, h - .03, "eiche")
    b.box(a + t, d - .04 - t, .02, c - t, d - .04, h - .03, "eiche")
    b.box(a + t, -.001, .02, c - t, d - .04 - t, .03, "eiche")
    return b


# ---- Sanitär -------------------------------------------------------------------------------------
def ellipse_ring(cx, cy, rx, ry, z, e=2.4, n=36):
    out = []
    for i in range(n):
        a = TAU * i / n
        c, s = math.cos(a), math.sin(a)
        out.append((cx + rx * math.copysign(abs(c) ** (2 / e), c), cy + ry * math.copysign(abs(s) ** (2 / e), s), z))
    return out


def loft(b, rings, mat, cap0=True, cap1=True):
    n = len(rings[0])
    for a, c in zip(rings, rings[1:]):
        for k in range(n):
            b.face([a[k], a[(k + 1) % n], c[(k + 1) % n], c[k]], mat, True)
    if cap0:
        b.face(rings[0][::-1], mat, True)
    if cap1:
        b.face(rings[-1], mat, True)


def bathtub():
    """Freistehende Wanne, Ursprung Mitte am Boden, Länge 1,7 m entlang x."""
    b = MeshBuilder()
    R = lambda x, y, z: ellipse_ring(0, 0, x, y, z, 2.7, 44)
    loft(b, [R(.62, .24, .14), R(.72, .31, .18), R(.80, .36, .32), R(.83, .38, .50), R(.85, .395, .575), R(.87, .415, .59), R(.875, .42, .605),
             R(.86, .41, .618), R(.83, .385, .612), R(.80, .36, .59), R(.76, .33, .42), R(.68, .27, .26), R(.55, .19, .215)], "porzellan")
    for x in (-.55, .55):
        for y in (-.2, .2):
            b.lathe([(.03, 0), (.045, .02), (.03, .05), (.022, .1), (.04, .17)], x, y, "messing", 12)
    b.tube([(.93, -.09, 0), (.93, -.09, .80), (.80, -.09, .86)], .012, "messing", 10)
    b.tube([(.93, .09, 0), (.93, .09, .80), (.80, .09, .86)], .012, "messing", 10)
    b.tube([(.86, -.12, .83), (.86, .12, .83)], .017, "messing", 10)
    b.tube([(.86, 0, .83), (.74, 0, .87), (.68, 0, .85), (.67, 0, .79)], .014, "messing", 10)
    return b


def washbasin():
    b = MeshBuilder()
    R = lambda x, y, z, cy=-.25: ellipse_ring(0, cy, x, y, z, 3.0, 40)
    loft(b, [R(.10, .10, .60), R(.18, .15, .66), R(.29, .22, .76), R(.31, .235, .83), R(.312, .237, .85), R(.30, .225, .855), R(.27, .185, .85, -.27),
             R(.24, .16, .79, -.27), R(.12, .08, .735, -.27)], "porzellan")
    loft(b, [ellipse_ring(0, -.17, .12, .10, 0), ellipse_ring(0, -.17, .085, .075, .12), ellipse_ring(0, -.17, .075, .065, .5), ellipse_ring(0, -.17, .1, .085, .66)], "porzellan")
    b.tube([(0, -.06, .85), (0, -.06, .98), (0, -.10, 1.01), (0, -.18, .99), (0, -.19, .95)], .012, "messing", 10)
    for s in (-1, 1):
        b.lathe([(.02, .85), (.013, .87), (.013, .90), (.028, .905), (.028, .92), (.004, .925)], s * .1, -.06, "messing", 12)
    return b


def toilet():
    b = MeshBuilder()
    R = lambda x, y, z, cy=-.40: ellipse_ring(0, cy, x, y, z, 2.3, 36)
    loft(b, [R(.12, .17, 0, -.36), R(.115, .16, .05, -.36), R(.10, .14, .16, -.36), R(.14, .20, .28, -.39), R(.18, .25, .38), R(.185, .255, .40), R(.17, .24, .405)], "porzellan")
    loft(b, [R(.185, .255, .408), R(.19, .26, .415), R(.19, .26, .43), R(.17, .24, .442)], "eiche_dunkel")
    b.box(-.12, -.18, .0, .12, -.0, .40, "porzellan")
    b.box(-.20, -.17, .40, .20, -.005, .76, "porzellan")
    b.box(-.21, -.18, .76, .21, 0, .79, "porzellan")
    b.lathe([(.018, .79), (.018, .80), (.002, .802)], 0, -.09, "messing", 12)
    return b
