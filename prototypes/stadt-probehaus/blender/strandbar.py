"""Strandbar für src/kueste.gd: Holzdeck mit Rampe, Theke, Rückwand mit Regalen, Palmdach, Hocker, Tische, Lichterkette.
python blender/strandbar.py <ausgabe.glb>      Maße in m, z oben, z = 0 ist die Oberkante des Decks, Front zum Meer bei -y
"""
import math, os, random, sys
import bpy, bmesh
from mathutils import Matrix, Vector
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from teil import TEILE, Teil, stoff

random.seed(11)
R = random.uniform
bpy.ops.wm.read_factory_settings(use_empty=True)
t = Teil("strandbar")
DX, Y0, Y1 = 5.3, -3.3, 2.9
quer = Vector((1, 0, 0))


def drehkoerper(ort, profil, mat, n=14):
    """Profil aus (Radius, Höhe) um die senkrechte Achse."""
    o = Vector(ort)
    t.netz([[o + Vector((r * math.cos(a), r * math.sin(a), z)) for a in (k / n * 2 * math.pi for k in range(n))] for r, z in reversed(profil)], mat, zu=True)


def schrift(text, hoehe, m, mat, tief=0.006):
    c = bpy.data.curves.new("s", 'FONT')
    c.body, c.size, c.extrude, c.align_x, c.align_y = text, hoehe, tief, 'CENTER', 'CENTER'
    if len(sys.argv) > 2:
        c.font = bpy.data.fonts.load(sys.argv[2])
    c.resolution_u = 3
    o = bpy.data.objects.new("s", c)
    bpy.context.scene.collection.objects.link(o)
    bpy.context.view_layer.update()
    me = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh()
    b = bmesh.new()
    b.from_mesh(me)
    t._rein(b, mat, m, (1, 1, 1))
    bpy.data.objects.remove(o)


# Deck: Dielen auf Balken und Pfosten, Schürze rundum, Rampe zum Strand
y = Y0 + 0.07
while y < Y1:
    n = random.choice((2, 3))
    s = [-DX] + sorted(R(-DX + 1.5, DX - 1.5) for _ in range(n - 1)) + [DX]
    for a, b in zip(s, s[1:]):
        if b - a > 0.02:
            t.klotz(((a + b) / 2, y, -0.016), (b - a - 0.006, 0.136, 0.032), "strandholz_hell" if random.random() < 0.5 else "strandholz")
    y += 0.143
for x in (-DX + 0.05, -2.6, 0, 2.6, DX - 0.05):
    t.klotz((x, (Y0 + Y1) / 2, -0.12), (0.08, Y1 - Y0 - 0.06, 0.17), "laerche_dunkel")
    for y in (Y0 + 0.12, -0.4, Y1 - 0.12):
        t.klotz((x, y, -0.75), (0.15, 0.15, 1.2), "laerche_dunkel", fase=0.01)
for y in (Y0 - 0.012, Y1 + 0.012):
    t.klotz((0, y, -0.12), (2 * DX, 0.03, 0.20), "strandholz")
for x in (-DX - 0.012, DX + 0.012):
    t.klotz((x, (Y0 + Y1) / 2, -0.12), (0.03, Y1 - Y0, 0.20), "strandholz")
for q in range(20): # Rampe, läuft in den Sand
    a = q / 20
    t.klotz((0, Y0 - 0.08 - a * 2.75, -0.02 - a * 0.52), (2.0, 0.134, 0.032), "strandholz", Matrix.Rotation(math.atan2(0.52, 2.75), 3, 'X'))
for x in (-0.95, 0.95):
    t.balken((x, Y0, -0.10), (x, Y0 - 2.78, -0.62), 0.05, 0.12, "laerche_dunkel")
for x0, x1 in ((-DX, -1.15), (1.15, DX)): # Seilgeländer vorn
    n = 4
    for k in range(n + 1):
        x = x0 + 0.08 + (x1 - x0 - 0.16) * k / n
        t.rohr((x, Y0 + 0.08, -0.1), (x, Y0 + 0.08, 0.92), 0.045, 0.040, "laerche", 12)
        if k:
            for z in (0.80, 0.42):
                weg = [Vector((vx + (x - vx) * i / 10, Y0 + 0.08, z - 0.09 * math.sin(math.pi * i / 10))) for i in range(11)]
                for a, b in zip(weg, weg[1:]):
                    t.rohr(a, b, 0.014, 0.014, "seil", 8)
        vx = x

# Tragwerk aus Rundholz
PX, PY0, PY1, TR = 3.25, -1.95, 2.45, 2.55
for x in (-PX, PX):
    for y in (PY0, PY1):
        t.rohr((x, y, -0.5), (x + R(-.02, .02), y, TR), 0.085, 0.070, "laerche", 14)
        for d in ((-math.copysign(0.7, x), 0), (0, -math.copysign(0.7, y - 0.3))):
            t.rohr((x, y, TR - 0.75), (x + d[0], y + d[1], TR - 0.04), 0.035, 0.032, "laerche", 10)
for y in (PY0, PY1):
    t.rohr((-PX - 0.35, y, TR), (PX + 0.35, y, TR), 0.075, 0.068, "laerche", 14)
for x in (-PX, PX):
    t.rohr((x, PY0 - 0.35, TR + 0.08), (x, PY1 + 0.35, TR + 0.08), 0.072, 0.066, "laerche", 14)

# Palmdach: Walmdach aus Sparren, dunkler Unterlage und überlappenden Büscheln
A = [Vector(q) for q in ((-3.95, -2.65, 2.50), (3.95, -2.65, 2.50), (3.95, 3.15, 2.50), (-3.95, 3.15, 2.50))]
F = [Vector((-1.25, 0.25, 4.45)), Vector((1.25, 0.25, 4.45))]
for e in ((A[0], A[1], F[1], F[0]), (A[2], A[3], F[0], F[1]), (A[1], A[2], F[1], F[1]), (A[3], A[0], F[0], F[0])):
    nn = (e[1] - e[0]).cross((e[2] + e[3]) / 2 - e[0]).normalized()
    hoch = ((e[2] + e[3]) / 2 - (e[0] + e[1]) / 2)
    lang = hoch.length
    hoch.normalize()
    lang_u = (e[1] - e[0]).length
    u = (e[1] - e[0]).normalized()
    for s in range(int(lang_u / 0.75) + 1): # Sparren von unten sichtbar
        f = (s + 0.25) / (lang_u / 0.75 + 0.2)
        a, b = e[0].lerp(e[1], min(f, 1)), e[3].lerp(e[2], min(f, 1))
        t.rohr(a - nn * 0.05, b - nn * 0.05, 0.032, 0.028, "laerche", 8)
    v = [t.bm.verts.new(p + nn * 0.02) for p in (e if e[2] != e[3] else e[:3])]
    q = t.bm.faces.new(v)
    q.material_index = t.mat("palmdach_dunkel")
    for l in q.loops:
        l[t.uv].uv = ((l.vert.co - e[0]).dot(u), (l.vert.co - e[0]).dot(hoch))
    reihen = int(lang / 0.19)
    for k in range(reihen + 1):
        w = k / reihen
        l, r = e[0].lerp(e[3], w), e[1].lerp(e[2], w)
        n = int((r - l).length / 0.034) + 2
        for i in range(n):
            p = l.lerp(r, (i + R(-.4, .4)) / max(n - 1, 1)) + hoch * R(-0.05, 0.05)
            schraeg = R(-0.16, 0.16)
            ab = (-hoch + u * schraeg).normalized()
            m, br = R(0.45, 0.75) * (1.12 if k == 0 else 1), R(0.018, 0.036)
            hub = R(0.035, 0.085)
            weg = []
            for j, (s, h, bb) in enumerate(((-0.12, 0.0, 0.6), (0.35, hub * 0.8, 1.0), (0.72, hub, 0.70), (1.0, hub * 0.9 if k else 0.0, 0.06))):
                q = p + ab * (m * s) + nn * (0.03 + h) + (Vector((0, 0, -0.10 * s * s)) if k == 0 else Vector())
                weg.append([q - u * br * bb, q + u * br * bb])
            mat = "palmdach_dunkel" if random.random() < 0.28 else ("palmdach_hell" if random.random() < 0.3 else "palmdach")
            i0 = len(t.bm.faces)
            t.netz(weg, mat)
            t.bm.faces.ensure_lookup_table()
            du, dv = R(0, 3), R(0, 3)
            for j in range(3):
                for lo in t.bm.faces[i0 + j].loops:
                    d = lo.vert.co - p
                    lo[t.uv].uv = (d.dot(u) + du, d.dot(ab) + dv)
grate = [(F[0], F[1])] + [(F[0], A[0]), (F[1], A[1]), (F[1], A[2]), (F[0], A[3])]
for a, b in grate: # First und Grate mit gebundenen Büscheln
    d = (b - a).normalized()
    s = d.cross(Vector((0, 0, 1))).normalized()
    n = int((b - a).length / 0.05)
    for i in range(n):
        for m in (-1, 1):
            p = a.lerp(b, (i + R(0, 1)) / n) + Vector((0, 0, 0.09))
            ab = (s * m - Vector((0, 0, R(0.55, 0.85))) + d * R(-0.1, 0.35)).normalized()
            br, l = R(0.03, 0.055), R(0.28, 0.42)
            t.netz([[p - s * m * 0.05 - d * br, p - s * m * 0.05 + d * br], [p + ab * l * 0.5 + Vector((0, 0, 0.05)) - d * br, p + ab * l * 0.5 + Vector((0, 0, 0.05)) + d * br], [p + ab * l - d * br * 0.3, p + ab * l + d * br * 0.3]],
                   "palmdach_dunkel" if random.random() < 0.3 else "palmdach")
    t.rohr(a + Vector((0, 0, 0.11)), b + Vector((0, 0, 0.07)), 0.022, 0.022, "seil", 8)

# Theke in U-Form, Verkleidung aus senkrechten Brettern in drei Tönen
def front(a, b):
    a, b = Vector(a), Vector(b)
    d = (b - a).normalized()
    m = Matrix((d, Vector((0, 0, 1)).cross(d), Vector((0, 0, 1)))).transposed()
    n = round((b - a).length / 0.125)
    for i in range(n):
        p = a.lerp(b, (i + 0.5) / n)
        t.klotz(p + Vector((0, 0, 0.53)), ((b - a).length / n - 0.005, 0.024, 1.04), random.choice(("anstrich", "lack_creme", "anstrich", "lack_salbei")), m, 0.006)
    t.klotz((a + b) / 2 + Vector((0, 0, 0.05)), ((b - a).length + 0.03, 0.045, 0.10), "laerche_dunkel", m)
TX, TY0, TY1 = 2.55, -0.75, 1.25
front((-TX, TY0, 0), (TX, TY0, 0)); front((TX, TY0, 0), (TX, TY1, 0)); front((-TX, TY1, 0), (-TX, TY0, 0))
for k in range(4): # Platte aus vier Bohlen
    t.klotz((0, TY0 - 0.17 + k * 0.156, 1.085), (2 * TX + 0.40, 0.150, 0.055), "laerche_hell", fase=0.008)
    for m in (-1, 1):
        t.klotz((m * (TX + 0.17 - k * 0.156), (TY0 + 0.38 + TY1) / 2, 1.085), (0.150, TY1 - TY0 - 0.36, 0.055), "laerche_hell", fase=0.008)
t.rohr((-TX - 0.1, TY0 - 0.14, 0.24), (TX + 0.1, TY0 - 0.14, 0.24), 0.022, 0.022, "messing_alt", 12) # Fußstange
for x in (-2.4, -0.8, 0.8, 2.4):
    t.rohr((x, TY0, 0.24), (x, TY0 - 0.14, 0.24), 0.014, 0.014, "messing_alt", 8)
t.klotz((0, TY0 + 0.40, 0.92), (2 * TX - 0.3, 0.42, 0.03), "edelstahl") # Arbeitsfläche innen
t.klotz((0, TY0 + 0.40, 0.46), (2 * TX - 0.4, 0.38, 0.88), "laerche_dunkel")

# Rückwand: liegende Bretter, Regale mit Flaschen, Kühlschrank
z = 0.08
while z < 2.42:
    for a, b in ((-3.2, R(-1, 0)), (None, 3.2)):
        a = a if a is not None else mitte
        mitte = b
        t.klotz(((a + b) / 2, PY1, z), (b - a - 0.004, 0.026, 0.146), "laerche" if random.random() < 0.6 else "laerche_hell", fase=0.006)
    z += 0.15
for x in (-3.15, -1.05, 1.05, 3.15):
    t.klotz((x, PY1 - 0.04, 1.2), (0.07, 0.06, 2.4), "laerche_dunkel")
    t.klotz((x, PY1 + 0.04, 1.2), (0.07, 0.06, 2.4), "laerche_dunkel")
t.klotz((-0.2, PY1 - 0.33, 0.88), (4.6, 0.56, 0.05), "laerche_hell", fase=0.008)
for k in range(5): # Unterschränke
    t.klotz((-2.05 + k * 0.92, PY1 - 0.33, 0.44), (0.90, 0.50, 0.80), "anstrich", fase=0.008)
    t.klotz((-2.05 + k * 0.92, PY1 - 0.59, 0.46), (0.80, 0.022, 0.68), "lack_creme", fase=0.008)
    t.rohr((-1.72 + k * 0.92, PY1 - 0.615, 0.60), (-1.72 + k * 0.92, PY1 - 0.615, 0.72), 0.008, 0.008, "messing_alt", 8)
GLAESER = ("flasche_gruen", "flasche_braun", "flasche_klar", "flasche_bernstein", "flasche_rot")
def flasche(x, y, z):
    h, r = R(0.25, 0.32), R(0.034, 0.043)
    g = random.choice(GLAESER)
    drehkoerper((x, y, z), [(0.0, 0.0), (r, 0.004), (r, h * 0.60), (r * 0.8, h * 0.68), (0.014, h * 0.78), (0.013, h * 0.97), (0.0, h * 0.97)], g, 10)
    drehkoerper((x, y, z), [(r + 0.0008, h * 0.18), (r + 0.0008, h * 0.48)], random.choice(("papier_creme", "papier_senf", "papier_ziegel", "papier_salbei", "papier_taube")), 10)
    drehkoerper((x, y, z), [(0.015, h * 0.88), (0.015, h), (0.0, h)], random.choice(("lack_schwarz", "messing", "kork", "lack_rot")), 8)
for z in (1.32, 1.68, 2.02):
    t.klotz((-0.2, PY1 - 0.16, z), (4.5, 0.24, 0.032), "laerche_hell")
    x = -2.35
    while x < 1.95:
        if random.random() < 0.88:
            flasche(x, PY1 - 0.15 + R(-.02, .02), z + 0.016)
        x += R(0.095, 0.15)
t.klotz((2.62, PY1 - 0.38, 0.95), (0.72, 0.64, 1.90), "lack_rot", fase=0.03) # Kühlschrank mit Glastür
t.klotz((2.62, PY1 - 0.708, 1.0), (0.58, 0.012, 1.56), "lack_schwarz")
for z in (0.36, 0.72, 1.08, 1.44):
    t.klotz((2.62, PY1 - 0.72, z - 0.012), (0.56, 0.02, 0.012), "edelstahl")
    for k in range(7):
        drehkoerper((2.62 - 0.234 + k * 0.078, PY1 - 0.735, z), [(0.0, 0.0), (0.028, 0.002), (0.028, 0.15), (0.011, 0.20), (0.011, 0.24), (0.0, 0.24)], GLAESER[(k // 2 + int(z * 3)) % 5], 8)
t.rohr((2.32, PY1 - 0.75, 0.8), (2.32, PY1 - 0.75, 1.3), 0.012, 0.012, "edelstahl", 8)

# Auf der Theke: Zapfanlage, Gläser, Zitronen, Karten
t.klotz((0.9, TY0 + 0.12, 1.30), (0.44, 0.13, 0.10), "messing", fase=0.03)
for x in (0.78, 1.02):
    t.rohr((x, TY0 + 0.12, 1.11), (x, TY0 + 0.12, 1.27), 0.028, 0.024, "messing", 14)
for x in (0.76, 0.90, 1.04):
    t.rohr((x, TY0 + 0.05, 1.30), (x, TY0 + 0.01, 1.22), 0.010, 0.008, "edelstahl", 8)
    t.rohr((x, TY0 + 0.10, 1.35), (x, TY0 + 0.07, 1.52), 0.010, 0.016, "lack_schwarz", 8)
def glas(x, y, z, farbe, h=0.13):
    drehkoerper((x, y, z), [(0.0, 0.0), (0.030, 0.0), (0.037, h), (0.034, h), (0.028, 0.008), (0.0, 0.008)], "glas", 12)
    drehkoerper((x, y, z + 0.009), [(0.0, 0.0), (0.027, 0.0), (0.032, h * 0.68), (0.0, h * 0.68)], farbe, 12)
    t.rohr((x + 0.005, y, z + 0.02), (x + 0.035, y + 0.01, z + h + 0.07), 0.003, 0.003, "lack_creme", 6)
    t.rohr((x - 0.033, y - 0.012, z + h - 0.006), (x - 0.033, y - 0.004, z + h - 0.006), 0.022, 0.022, "lack_orange", 12)
for x, y, f in ((-1.75, -0.80, "saft_orange"), (-1.55, -0.72, "saft_rot"), (0.12, -0.82, "saft_gruen"), (1.95, -0.78, "saft_orange"), (-2.62, 0.25, "saft_rot"), (2.60, 0.5, "saft_gruen")):
    glas(x, y, 1.113, f)
drehkoerper((-0.65, -0.55, 1.113), [(0.0, 0.0), (0.07, 0.0), (0.15, 0.075), (0.145, 0.08), (0.06, 0.012), (0.0, 0.012)], "laerche", 20)
for k in range(11):
    a = k * 2.4
    r = 0.030 * math.sqrt(k)
    drehkoerper((-0.65 + r * math.cos(a), -0.55 + r * math.sin(a), 1.13 + 0.045 * max(0, 1 - k / 9)), [(0.0, 0.0), (0.02, 0.006), (0.033, 0.03), (0.02, 0.056), (0.0, 0.062)], "lack_gelb" if k % 3 else "lack_gruen", 10)
for k in range(5): # Glasreihe auf der Rückablage
    drehkoerper((-1.9 + k * 0.10, PY1 - 0.45, 0.906), [(0.0, 0.0), (0.028, 0.0), (0.034, 0.12), (0.032, 0.12), (0.026, 0.006), (0.0, 0.006)], "glas", 12)
drehkoerper((-1.1, PY1 - 0.42, 0.906), [(0.0, 0.0), (0.085, 0.0), (0.075, 0.13), (0.055, 0.15), (0.075, 0.18), (0.085, 0.36), (0.06, 0.37), (0.0, 0.37)], "edelstahl", 16) # Mixer

# Hocker, Tische, Stühle
def hocker(x, y, z=0.0):
    w = R(0, 1)
    for k in range(4):
        a = w + k * math.pi / 2
        d = Vector((math.cos(a), math.sin(a), 0))
        t.rohr(Vector((x, y, z)) + d * 0.20, Vector((x, y, z + 0.73)) + d * 0.12, 0.016, 0.018, "laerche_dunkel", 8)
        e = Vector((math.cos(a + math.pi / 2), math.sin(a + math.pi / 2), 0))
        t.rohr(Vector((x, y, z + 0.27)) + d * 0.172, Vector((x, y, z + 0.27)) + e * 0.172, 0.011, 0.011, "messing_alt", 8)
    drehkoerper((x, y, z + 0.725), [(0.0, 0.0), (0.165, 0.0), (0.178, 0.012), (0.178, 0.030), (0.16, 0.042), (0.0, 0.036)], "laerche_hell", 22)
HOCKER = [(-2.05, -1.30), (-1.35, -1.24), (-0.42, -1.32), (0.38, -1.26), (1.22, -1.30), (2.02, -1.25), (3.12, -0.1), (3.10, 0.7), (-3.12, 0.05), (-3.08, 0.8)]
for x, y in HOCKER:
    hocker(x, y)
def stuhl(x, y, grad):
    m = Matrix.Translation((x, y, 0)) @ Matrix.Rotation(math.radians(grad), 4, 'Z') # Lehne bei +y
    p = lambda *q: m @ Vector(q)
    r = m.to_3x3()
    for s in (-0.20, 0.20):
        t.balken(p(s, -0.20, 0), p(s, -0.17, 0.44), 0.035, 0.03, "laerche", r @ quer)
        t.balken(p(s, 0.24, 0), p(s, 0.20, 0.44), 0.035, 0.03, "laerche", r @ quer)
        t.balken(p(s, 0.20, 0.44), p(s, 0.30, 0.88), 0.035, 0.03, "laerche", r @ quer)
        t.balken(p(s, -0.20, 0.42), p(s, 0.22, 0.42), 0.025, 0.05, "laerche")
    for k in range(6):
        t.klotz(p(0, -0.19 + k * 0.075, 0.455), (0.46, 0.066, 0.018), "laerche_hell", r)
    for k in range(4):
        z = 0.56 + k * 0.10
        t.klotz(p(0, 0.212 + (z - 0.44) * 0.227, z), (0.40, 0.018, 0.075), "anstrich", r @ Matrix.Rotation(-0.22, 3, 'X'))
for x in (-4.25, 4.25):
    for y in (-1.75, 0.75):
        drehkoerper((x, y, 0.70), [(0.0, 0.0), (0.38, 0.0), (0.40, 0.012), (0.40, 0.030), (0.39, 0.038), (0.0, 0.038)], "laerche_hell", 32)
        t.rohr((x, y, 0.03), (x, y, 0.70), 0.035, 0.030, "schmiedeeisen", 14)
        drehkoerper((x, y, 0.0), [(0.0, 0.0), (0.22, 0.0), (0.21, 0.02), (0.05, 0.05), (0.0, 0.05)], "schmiedeeisen", 24)
        for k in range(3):
            a = R(0, 40) + k * 120
            stuhl(x + 0.66 * math.sin(math.radians(-a)), y + 0.66 * math.cos(math.radians(-a)), a)
        if y < 0 or x > 0:
            glas(x + 0.12, y - 0.1, 0.738, "saft_orange" if x > 0 else "saft_rot"); glas(x - 0.16, y + 0.08, 0.738, "saft_gruen")

# Schild, Kreidetafel, Surfbretter, Lichterkette
for x in (-1.12, 1.12): # Tor über der Rampe
    t.rohr((x, Y0 + 0.08, -0.1), (x, Y0 + 0.08, 2.98), 0.062, 0.052, "laerche", 14)
t.rohr((-1.75, Y0 + 0.08, 2.86), (1.75, Y0 + 0.08, 2.90), 0.045, 0.040, "laerche", 12)
for k in range(2):
    t.klotz((R(-.02, .02), Y0 + 0.0, 2.42 + k * 0.196), (3.3 + R(-.05, .05), 0.032, 0.188), "laerche_dunkel", fase=0.008)
for s in (-1.4, 1.4):
    t.rohr((s, Y0 + 0.02, 2.70), (s, Y0 + 0.08, 2.90), 0.010, 0.010, "seil", 8)
schrift("SUNROCK STRANDBAR", 0.265, Matrix.Translation((0, Y0 - 0.020, 2.515)) @ Matrix.Rotation(math.pi / 2, 4, 'X'), "lack_creme", 0.008)
kippe = Matrix.Translation((2.0, Y0 + 0.75, 0.58)) @ Matrix.Rotation(math.radians(12), 4, 'Z') @ Matrix.Rotation(math.radians(-12), 4, 'X')
t.klotz(kippe @ Vector((0, 0, 0)), (0.62, 0.02, 0.98), "tafel", kippe.to_3x3())
for s in (-0.32, 0.32):
    t.klotz(kippe @ Vector((s, 0, -0.03)), (0.04, 0.035, 1.12), "laerche", kippe.to_3x3())
for z in (-0.5, 0.5):
    t.klotz(kippe @ Vector((0, 0, z)), (0.62, 0.035, 0.04), "laerche", kippe.to_3x3())
for s in (-0.30, 0.30):
    t.balken(kippe @ Vector((s, 0.02, 0.45)), Vector((2.0 + s, Y0 + 1.18, 0.0)), 0.025, 0.025, "laerche")
for k, (z, h, w) in enumerate(((0.38, 0.085, "HEUTE"), (0.23, 0.055, "Limonade  4,50"), (0.12, 0.055, "Eistee  3,90"), (0.01, 0.055, "Cocktail  9,50"), (-0.10, 0.055, "Pommes  5,00"), (-0.21, 0.055, "Fischbrot  7,50"), (-0.36, 0.05, "Danke!"))):
    schrift(w, h, kippe @ Matrix.Translation((0, -0.0105, z)) @ Matrix.Rotation(math.pi / 2, 4, 'X'), "lack_gelb" if k == 0 else "papier_creme", 0.0006)
def surfbrett(m, a, b):
    lang, reihen = 2.15, []
    for i in range(29):
        s = i / 28
        w = 0.275 * (max(0.0, math.sin(math.pi * min(1, s * 0.94 + 0.02))) ** 0.55) * (1 - 0.18 * s)
        z = 0.10 * max(0, s - 0.72) ** 2 * 9
        reihen.append([m @ Vector((w * math.cos(q), 0.030 * math.sin(q) + z, s * lang)) for q in (k / 20 * 2 * math.pi for k in range(20))])
    t.netz(reihen, lambda i, j: b if j in (4, 5, 14, 15) or 8 <= i <= 10 else a, zu=True)
surfbrett(Matrix.Translation((-2.5, PY1 + 0.40, -0.02)) @ Matrix.Rotation(0.10, 4, 'X') @ Matrix.Rotation(0.05, 4, 'Y'), "lack_creme", "lack_petrol")
surfbrett(Matrix.Translation((-1.75, PY1 + 0.42, -0.02)) @ Matrix.Rotation(0.11, 4, 'X') @ Matrix.Rotation(-0.04, 4, 'Y'), "lack_ocker", "lack_creme")
ecken = [(-PX, PY0, 2.36), (PX, PY0, 2.36), (PX, PY1, 2.36)]
masten = [(-DX + 0.08, Y0 + 0.08, 2.55), (DX - 0.08, Y0 + 0.08, 2.55)]
for x, y, z in masten:
    t.rohr((x, y, -0.1), (x, y, z + 0.08), 0.05, 0.04, "laerche", 12)
for a, b in ((masten[0], ecken[0]), (masten[0], (-0.0, Y0 + 0.9, 2.62)), ((0.0, Y0 + 0.9, 2.62), masten[1]), (masten[1], ecken[1]), (masten[0], (-DX + 0.1, Y1 - 0.1, 2.5)), (masten[1], (DX - 0.1, Y1 - 0.1, 2.5))):
    a, b = Vector(a), Vector(b)
    n = max(6, int((b - a).length / 0.18))
    weg = [a.lerp(b, i / n) - Vector((0, 0, 0.30 * math.sin(math.pi * i / n))) for i in range(n + 1)]
    for i, (p, q) in enumerate(zip(weg, weg[1:])):
        t.rohr(p, q, 0.005, 0.005, "lack_schwarz", 5)
        if i % 3 == 1:
            t.rohr(p - Vector((0, 0, 0.05)), p, 0.014, 0.014, "lack_schwarz", 8)
            drehkoerper(p - Vector((0, 0, 0.115)), [(0.0, 0.0), (0.022, 0.012), (0.030, 0.034), (0.022, 0.056), (0.012, 0.068)], "leuchtwarm", 10)
for y in (Y1 - 0.1,):
    for x in (-DX + 0.1, DX - 0.1):
        t.rohr((x, y, -0.1), (x, y, 2.58), 0.05, 0.04, "laerche", 12)
for x in (-1.6, 1.6): # Korblampen über der Theke
    t.rohr((x, -0.55, 2.28), (x, -0.55, 3.35), 0.005, 0.005, "lack_schwarz", 6)
    drehkoerper((x, -0.55, 2.02), [(0.19, 0.0), (0.20, 0.04), (0.15, 0.17), (0.05, 0.27), (0.02, 0.28)], "palmdach", 20)
    drehkoerper((x, -0.55, 2.06), [(0.0, 0.0), (0.045, 0.03), (0.05, 0.07), (0.02, 0.12)], "leuchtwarm", 12)

o = t.fertig()
print(o.name, len(o.data.polygons), sum(len(p.vertices) - 2 for p in o.data.polygons), t.mats)
bpy.ops.export_scene.gltf(filepath=sys.argv[1], export_format='GLB', export_yup=True, export_apply=True)
