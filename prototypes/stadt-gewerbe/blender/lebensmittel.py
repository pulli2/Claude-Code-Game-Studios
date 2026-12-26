"""Freigestellte Bilder von Lebensmitteln für die Verpackungen (tools/etiketten.py).

Aufruf: python lebensmittel.py <modellordner> <zielordner> [name,name]   (braucht das Paket bpy, zeichnet mit Cycles auf der CPU)
Obst und Gebäck sind die CC0-Modelle von Poly Haven aus assets/models, alles Übrige entsteht hier.
"""
import math
import os
import random
import sys

import bpy
from mathutils import Matrix, Vector

TAU = math.tau
SCANS = {"apfel": ("food_apple_01", 3), "avocado": ("food_avocado_01", 2), "kiwi": ("food_kiwi_01", 3), "limette": ("food_lime_01", 3), "birne": ("food_pears_asian_01", 2),
         "granatapfel": ("food_pomegranate_01", 1), "zitrone": ("lemon", 3), "banane": ("bananas", 1), "croissant": ("croissant", 2), "moehrenkuchen": ("carrot_cake", 1),
         "erdbeerkuchen": ("strawberry_chocolate_cake", 1), "suesskartoffel": ("sweet_potato", 2), "zwiebel": ("yellow_onion", 3), "broetchen": ("hamburger_buns", 1),
         "ingwer": ("food_ginger_01", 1), "litschi": ("food_lychee_01", 4)}


def stoff(name, farbe, rau=.4, sub=0.0, korn=0.0, farbe2=None, skala=20):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    n, p = m.node_tree, m.node_tree.nodes["Principled BSDF"]
    p.inputs["Base Color"].default_value = (*farbe, 1)
    p.inputs["Roughness"].default_value = rau
    if sub:
        p.inputs["Subsurface Weight"].default_value = sub
        p.inputs["Subsurface Scale"].default_value = .02
    if korn or farbe2:
        t = n.nodes.new("ShaderNodeTexNoise")
        t.inputs["Scale"].default_value = skala
        t.inputs["Detail"].default_value = 6
        c = n.nodes.new("ShaderNodeTexCoord")
        n.links.new(c.outputs["Object"], t.inputs["Vector"])
        if farbe2:
            r = n.nodes.new("ShaderNodeValToRGB")
            r.color_ramp.elements[0].position, r.color_ramp.elements[1].position = .38, .62
            r.color_ramp.elements[0].color, r.color_ramp.elements[1].color = (*farbe, 1), (*farbe2, 1)
            n.links.new(t.outputs[0], r.inputs[0])
            n.links.new(r.outputs[0], p.inputs["Base Color"])
        if korn:
            b = n.nodes.new("ShaderNodeBump")
            b.inputs["Strength"].default_value = korn
            b.inputs["Distance"].default_value = .02
            n.links.new(t.outputs[0], b.inputs["Height"])
            n.links.new(b.outputs[0], p.inputs["Normal"])
    return m


def netz(name, v, f, m, unter=2, dick=0.0):
    me = bpy.data.meshes.new(name)
    me.from_pydata(v, [], f)
    me.materials.append(m)
    for p in me.polygons:
        p.use_smooth = True
    o = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(o)
    if dick:
        s = o.modifiers.new("d", "SOLIDIFY")
        s.thickness = dick
    if unter:
        s = o.modifiers.new("u", "SUBSURF")
        s.levels = s.render_levels = unter
    return o


def dreh(prof, n=28):
    v = [(r * math.cos(TAU * k / n), r * math.sin(TAU * k / n), z) for r, z in prof for k in range(n)]
    f = [(i * n + k, i * n + (k + 1) % n, (i + 1) * n + (k + 1) % n, (i + 1) * n + k) for i in range(len(prof) - 1) for k in range(n)]
    return v, f + [tuple(range(n))[::-1], tuple(range((len(prof) - 1) * n, len(prof) * n))]


def kugel(r, m, form=lambda p: p, name="k"):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=48, ring_count=24, radius=r)
    o = bpy.context.object
    for q in o.data.vertices:
        q.co = Vector(form(q.co.copy()))
    for p in o.data.polygons:
        p.use_smooth = True
    o.data.materials.append(m)
    return o


def kopien(o, orte):
    for M in orte:
        c = bpy.data.objects.new("c", o.data)
        for m in o.modifiers:
            q = c.modifiers.new(m.name, m.type)
            for a in ("thickness", "levels", "render_levels"):
                if hasattr(m, a):
                    setattr(q, a, getattr(m, a))
        bpy.context.scene.collection.objects.link(c)
        c.matrix_world = M
    bpy.data.objects.remove(o)


def haufen(n, R, r, seed=1, kipp=1.0, hoch=.8):
    """Lagen eines lockeren Haufens."""
    z = random.Random(seed)
    out = []
    while len(out) < n:
        a, q = z.random() * TAU, math.sqrt(z.random()) * R
        h = max(0, (1 - (q / R) ** 1.6)) * R * hoch * z.random() ** .45
        out.append(Matrix.Translation((q * math.cos(a), q * math.sin(a), h + r)) @ Matrix.Rotation(z.random() * TAU, 4, "Z") @ Matrix.Rotation((z.random() - .5) * TAU * .5 * kipp, 4, "X"))
    return out


def tomate():
    m, g = stoff("t", (.62, .022, .012), .16, .15), stoff("g", (.10, .22, .03), .6)
    def form(p):
        a = math.atan2(p.y, p.x)
        q = math.hypot(p.x, p.y)
        z = p.z * .82 - .16 * math.exp(-(q / .16) ** 2) * (1 if p.z > 0 else -.3)
        k = 1 + .02 * math.cos(5 * a)
        return p.x * k, p.y * k, z
    for x, y, s in ((-.42, .1, 1), (.45, .2, .92), (.02, -.45, .85)):
        o = kugel(.5 * s, m, lambda p: tuple(c * s for c in form(p / s)))
        o.location = (x, y, .41 * s)
        for i in range(6):
            a = TAU * i / 6 + x
            b = netz("b", [(0, -.03, .0), (.14, -.035, .035), (.27, 0, .0), (.14, .035, .035), (0, .03, .0)], [(0, 1, 2, 3, 4)], g, 2, .012)
            b.matrix_world = Matrix.Translation((x, y, .41 * s * 1.72)) @ Matrix.Rotation(a, 4, "Z")
        netz("s", *dreh([(.022, 0), (.02, .06), (.026, .12)], 8), g, 1).matrix_world = Matrix.Translation((x, y, .41 * s * 1.70)) @ Matrix.Rotation(.3, 4, "X")


def chips():
    m = stoff("c", (.80, .48, .10), .42, .1, .25, (.88, .62, .20), 9)
    N = 14
    v, f = [], []
    for i in range(N + 1):
        for k in range(24):
            r, a = .5 * i / N, TAU * k / 24
            x, y = r * math.cos(a) * 1.15, r * math.sin(a) * .85
            v.append((x, y, .55 * x * x - .38 * y * y + .012 * math.sin(9 * a) * i / N))
    f = [(i * 24 + k, i * 24 + (k + 1) % 24, (i + 1) * 24 + (k + 1) % 24, (i + 1) * 24 + k) for i in range(N) for k in range(24)]
    o = netz("chip", v, f, m, 1, .022)
    kopien(o, haufen(34, 1.15, .05, 4, .8, .75))


def bohnen():
    m = stoff("b", (.055, .022, .010), .28, 0, .1)
    o = kugel(.17, m, lambda p: (p.x * 1.35, p.y, p.z * .72 - (.05 * math.exp(-(p.y / .022) ** 2) if p.z > 0 else 0)))
    kopien(o, haufen(190, 1.1, .08, 2, 1, .6))


def schokolade():
    m = stoff("s", (.085, .030, .013), .24, .05)
    def tafel(nx, ny):
        for i in range(nx):
            for j in range(ny):
                bpy.ops.mesh.primitive_cube_add(size=1)
                o = bpy.context.object
                o.scale = (.40, .28, .13)
                bpy.ops.object.transform_apply(scale=True)
                for q in o.data.vertices:
                    if q.co.z > 0:
                        q.co.x *= .82
                        q.co.y *= .78
                w = o.modifiers.new("b", "BEVEL")
                w.width, w.segments = .018, 3
                o.data.materials.append(m)
                yield o, Matrix.Translation(((i - (nx - 1) / 2) * .41, (j - (ny - 1) / 2) * .29, 0))
    for (n, M) in (((4, 3), Matrix.Translation((0, .1, .1))), ((2, 2), Matrix.Translation((.5, -.3, .28)) @ Matrix.Rotation(.5, 4, "Z") @ Matrix.Rotation(.12, 4, "Y")), ((1, 2), Matrix.Translation((-.55, -.42, .29)) @ Matrix.Rotation(-.7, 4, "Z"))):
        for o, L in tafel(*n):
            o.matrix_world = M @ L


def kaese():
    m, r = stoff("k", (.86, .55, .12), .42, .25, .04), stoff("r", (.62, .20, .03), .5)
    v, f = [], []
    N = 14
    w = .62
    pts = [(0, 0)] + [(1.7 * math.cos(-w / 2 + w * i / N), 1.7 * math.sin(-w / 2 + w * i / N)) for i in range(N + 1)]
    n = len(pts)
    v = [(x - .95, y, z) for z in (0, .62) for x, y in pts]
    me = bpy.data.meshes.new("k")
    me.from_pydata(v, [], [tuple(range(n))[::-1], tuple(range(n, 2 * n))] + [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)])
    for q in (m, r):
        me.materials.append(q)
    for p in me.polygons:
        p.material_index = 1 if 1 < p.index and 1 <= p.index - 2 < N + 1 else 0
    o = bpy.data.objects.new("k", me)
    bpy.context.scene.collection.objects.link(o)
    z = random.Random(5)
    for i in range(26):                                        # Löcher
        s = -1 if i % 3 else 1
        t = z.uniform(.35, 1.55)
        a = s * w / 2
        k = kugel(z.uniform(.05, .13), m)
        k.location = (t * math.cos(a) - .95, t * math.sin(a), z.uniform(.1, .54)) if i % 4 else (t - .95, z.uniform(-.2, .2) * t, .62)
        q = o.modifiers.new("l", "BOOLEAN")
        q.object, q.operation = k, "DIFFERENCE"
        k.hide_render = True
    o.rotation_euler = (0, 0, 1.0)


def nudeln():
    m = stoff("n", (.86, .56, .16), .45, .2)
    v, f = [], []
    N, K = 60, 9
    for i in range(N + 1):
        t = i / N
        for arm in range(3):
            for k in range(K):
                u = k / (K - 1)
                a = TAU * (arm / 3 + t * 1.6)
                r = .16 * u
                v.append((t * 1.1 - .55, r * math.cos(a + u * .5), r * math.sin(a + u * .5)))
    for i in range(N):
        for arm in range(3):
            for k in range(K - 1):
                q = lambda i_, k_: (i_ * 3 + arm) * K + k_
                f.append((q(i, k), q(i, k + 1), q(i + 1, k + 1), q(i + 1, k)))
    o = netz("fusilli", v, f, m, 0, .035)
    kopien(o, haufen(60, 1.15, .14, 3, .35, .7))


def kekse():
    m, s = stoff("k", (.55, .30, .10), .75, .1, .5, (.66, .40, .16), 7), stoff("s", (.05, .018, .008), .3)
    z = random.Random(2)
    for i, (x, y, h, rx) in enumerate(((0, .25, 0, 0), (.06, .22, .17, .05), (-.05, .28, .34, -.06), (.0, .24, .51, .05), (.35, -.62, .32, 1.02), (-.95, -.3, .0, 0))):
        M = Matrix.Translation((x, y, h + .08)) @ Matrix.Rotation(rx, 4, "X")
        o = kugel(.62, m, lambda p: (p.x * (1 + .03 * math.sin(7 * p.y)), p.y, p.z * .17 + .015 * math.sin(p.x * 13) * math.cos(p.y * 11)))
        o.matrix_world = M
        for j in range(15):
            a, q = z.random() * TAU, math.sqrt(z.random()) * .52
            c = kugel(z.uniform(.045, .075), s, lambda p: (p.x, p.y, p.z * .8))
            c.matrix_world = M @ Matrix.Translation((q * math.cos(a), q * math.sin(a), .10 * math.sqrt(1 - (q / .62) ** 2) + .005))


def muesli():
    w = stoff("w", (.86, .85, .82), .15)
    netz("schale", *dreh([(.35, 0), (.42, .02), (.40, .08), (.85, .38), (1.12, .74), (1.15, .76), (1.12, .77), (.82, .42), (.36, .13), (.02, .12)], 56), w, 1)
    ringe = [stoff("r1", (.74, .42, .10), .6, .1, .4), stoff("r2", (.62, .30, .06), .6, .1, .4)]
    z = random.Random(6)
    for q in range(2):
        bpy.ops.mesh.primitive_torus_add(major_radius=.105, minor_radius=.05, major_segments=24, minor_segments=12)
        o = bpy.context.object
        o.data.materials.append(ringe[q])
        for p in o.data.polygons:
            p.use_smooth = True
        L = []
        for i in range(75):
            a, r = z.random() * TAU, math.sqrt(z.random()) * .93
            L.append(Matrix.Translation((r * math.cos(a), r * math.sin(a), .64 + .16 * (1 - r) + z.random() * .08)) @ Matrix.Rotation(z.random() * 6, 4, "Z") @ Matrix.Rotation(z.uniform(-.7, .7), 4, "X"))
        kopien(o, L)
    e = stoff("e", (.60, .02, .02), .25, .2, .25, None, 40)
    for x, y in ((.2, -.35), (-.35, .05), (.45, .25)):
        erdbeere_(e, x, y, .84, .26)


def erdbeere_(m, x, y, z, s):
    g = stoff("eg", (.10, .28, .04), .6)
    o = kugel(1, m, lambda p: tuple(c * s for c in (p.x * (.85 + .22 * p.z), p.y * (.85 + .22 * p.z), p.z * 1.12)))
    M = Matrix.Translation((x, y, z)) @ Matrix.Rotation(x * .9, 4, "Z") @ Matrix.Rotation(-1.05, 4, "X")
    o.matrix_world = M
    n = stoff("en", (.85, .55, .12), .4)
    for i in range(90):                                        # Nüsschen in Spiralen auf der Haut
        h = -.93 + 1.75 * i / 90
        a, q = i * 2.39996, math.sqrt(1 - h * h) * (.85 + .22 * h)
        k = kugel(.032 * s, n, lambda p: (p.x * .6, p.y * .5, p.z * 1.3))
        k.matrix_world = M @ Matrix.Translation((q * s * math.cos(a), q * s * math.sin(a), h * 1.12 * s))
    for i in range(7):
        b = netz("b", [(0, -.12, 0), (.3, -.13, .08), (.62, 0, -.06), (.3, .13, .08), (0, .12, 0)], [(0, 1, 2, 3, 4)], g, 2, .03)
        b.matrix_world = M @ Matrix.Translation((0, 0, s * 1.08)) @ Matrix.Rotation(TAU * i / 7, 4, "Z") @ Matrix.Scale(s, 4)


def erdbeere():
    e = stoff("e", (.62, .016, .02), .22, .2, .3, None, 30)
    for x, y, s in ((-.5, .2, .56), (.55, .25, .52), (.05, -.45, .5)):
        erdbeere_(e, x, y, s * .9, s)


def heidelbeere():
    m = stoff("h", (.030, .045, .14), .5, 0, .05, (.09, .12, .26), 5)
    def form(p):
        q = math.hypot(p.x, p.y)
        return p.x, p.y, p.z * .88 - (.05 * math.exp(-(q / .05) ** 2) - .02 * math.exp(-((q - .085) / .02) ** 2) if p.z > 0 else 0)
    kopien(kugel(.21, m, form), haufen(75, 1.0, .19, 8, .7, .65))


def erbsen():
    kopien(kugel(.15, stoff("e", (.20, .42, .05), .28, .25)), haufen(190, 1.1, .15, 3, 1, .6))


def mais():
    kopien(kugel(.15, stoff("m", (.90, .56, .03), .22, .3), lambda p: (p.x * (1 + .3 * (p.z > 0)), p.y * .8, p.z * 1.2)), haufen(170, 1.1, .15, 5, 1, .6))


def orange():
    m = stoff("o", (.85, .27, .012), .35, .1, .12, None, 60)
    for x, y, s in ((-.45, .2, .52), (.5, .25, .5)):
        o = kugel(s, m)
        o.location = (x, y, s)
    f, w = stoff("f", (.93, .40, .03), .22, .35, .25, None, 25), stoff("w", (.93, .82, .60), .6, .3)
    M = Matrix.Translation((.02, -.62, .47)) @ Matrix.Rotation(1.15, 4, "X")
    h = kugel(.48, m, lambda p: (p.x, p.y, min(p.z, 0)))
    h.matrix_world = M
    d = netz("d", *dreh([(.478, 0), (.478, .006)], 48), w, 0)
    d.matrix_world = M
    for i in range(10):
        a = [TAU * (i + t) / 10 for t in (.06, .28, .5, .72, .94)]
        p = [(.04 * math.cos(a[2]), .04 * math.sin(a[2]))] + [(.425 * math.cos(q), .425 * math.sin(q)) for q in a]
        s = netz("s", [(x, y, .008) for x, y in p], [tuple(range(6))], f, 0, -.014)
        s.matrix_world = M


def eis():
    farben = [((.86, .70, .42), "v"), ((.80, .26, .30), "e"), ((.13, .05, .022), "s")]
    for i, (f, n) in enumerate(farben):
        m = stoff(n, f, .55, .3, .55, None, 7)
        o = kugel(.52, m, lambda p: (p.x, p.y, p.z if p.z > -.25 else -.25 + .1 * math.sin(9 * math.atan2(p.y, p.x))))
        o.location = (((-.5, .1, .42), (.5, .1, .42), (0, -.05, 1.0))[i])
    w = stoff("w", (.70, .42, .15), .6, .1, .3)
    netz("w", [(-.05, 0, 0), (.05, 0, 0), (.4, 0, 1.2), (-.4, 0, 1.2)], [(0, 1, 2, 3)], w, 0, .04).matrix_world = Matrix.Translation((.35, .35, .9)) @ Matrix.Rotation(.4, 4, "Y")


def milch():
    g = bpy.data.materials.new("g")
    g.use_nodes = True
    p = g.node_tree.nodes["Principled BSDF"]
    p.inputs["Alpha"].default_value, p.inputs["Roughness"].default_value = .22, .03
    p.inputs["Base Color"].default_value = (.75, .85, .90, 1)
    w = stoff("m", (.90, .89, .85), .2, .3)
    netz("glas", *dreh([(.40, 0), (.42, .03), (.50, 1.5), (.485, 1.5), (.405, .1), (.01, .09)], 48), g, 0)
    netz("milch", *dreh([(.01, .10), (.40, .11), (.468, 1.22), (.44, 1.235), (.01, 1.225)], 48), w, 0)


def rollen():
    m, p = stoff("p", (.88, .87, .85), .9, .1, .12, None, 50), stoff("pp", (.46, .33, .20), .8)
    for x, y, z in ((-.52, .2, 0), (.52, .2, 0), (0, .15, 1.02)):
        v, f = dreh([(.5, .02), (.5, .98), (.48, 1), (.17, 1), (.17, .0), (.48, 0)], 56)
        n = 56
        f = f[:-2] + [(5 * n + k, 5 * n + (k + 1) % n, (k + 1) % n, k) for k in range(n)]
        netz("r", v, f, m, 0).location = (x, y, z)
        netz("k", *dreh([(.172, .01), (.172, .99)], 32), p, 0, .01).location = (x, y, z)


def reis():
    o = kugel(.055, stoff("r", (.88, .84, .74), .35, .4), lambda p: (p.x * 2.6, p.y, p.z))
    kopien(o, haufen(1100, 1.1, .05, 4, .5, .5))


def lachs():
    m = stoff("l", (.86, .25, .10), .3, .35)
    w = stoff("lw", (.94, .60, .42), .35, .3)
    N = 40
    for s in range(3):
        for i in range(N):
            a, b = -1 + 2 * i / N, -1 + 2 * (i + .8) / N
            t = lambda q: .38 * (1 - q * q) ** .5
            h = lambda q: .16 * (1 - q ** 4) ** .5 + .02
            q = [(a, -t(a), 0), (b, -t(b), 0), (b - .08, t(b), 0), (a - .08, t(a), 0)]
            v = [(x, y, z * 1.0) for x, y, z in q] + [(x, y * .92, h(x if abs(x) < 1 else .99 * math.copysign(1, x))) for x, y, z in q]
            netz("l", v, [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], w if i % 5 == 0 else m, 0).matrix_world = \
                Matrix.Translation((s * .12 - .1, .45 - s * .45, .05 + s * .10)) @ Matrix.Rotation(.15, 4, "X")


BAU = dict(tomate=tomate, chips=chips, bohnen=bohnen, schokolade=schokolade, kaese=kaese, nudeln=nudeln, kekse=kekse, muesli=muesli, erdbeere=erdbeere, heidelbeere=heidelbeere,
           erbsen=erbsen, mais=mais, orange=orange, eis=eis, milch=milch, rollen=rollen, reis=reis, lachs=lachs)


def scan(modelle, name, n):
    bpy.ops.import_scene.gltf(filepath=os.path.join(modelle, name, name + ".gltf"))
    obs = [o for o in bpy.context.scene.objects if o.type == "MESH"][:n]
    for o in [o for o in bpy.context.scene.objects if o.type == "MESH"][n:]:
        bpy.data.objects.remove(o)


def licht():
    w = bpy.data.worlds.new("w")
    bpy.context.scene.world = w
    w.use_nodes = True
    w.node_tree.nodes["Background"].inputs[0].default_value = (.9, .95, 1, 1)
    w.node_tree.nodes["Background"].inputs[1].default_value = .55
    for ort, watt, gr in (((-3, -3, 5), 420, 2.2), ((4, -2, 2.5), 130, 3), ((0, 4, 3), 220, 2)):
        l = bpy.data.lights.new("l", "AREA")
        l.energy, l.size = watt, gr
        o = bpy.data.objects.new("l", l)
        bpy.context.scene.collection.objects.link(o)
        o.location = ort
        o.rotation_euler = (-Vector(ort)).to_track_quat("-Z", "Y").to_euler()


def main(modelle, ziel, nur):
    for name in nur or [*SCANS, *BAU]:
        bpy.ops.wm.read_factory_settings(use_empty=True)
        s = bpy.context.scene
        if name in SCANS:
            scan(modelle, *SCANS[name])
        else:
            BAU[name]()
        bpy.context.view_layer.update()
        dg = bpy.context.evaluated_depsgraph_get()
        P = []
        for o in s.objects:
            if o.type == "MESH" and not o.hide_render:
                e = o.evaluated_get(dg)
                P += [e.matrix_world @ Vector(c) for c in e.bound_box]
        lo, hi = Vector([min(p[i] for p in P) for i in range(3)]), Vector([max(p[i] for p in P) for i in range(3)])
        k = 2 / max(hi - lo)
        G = Matrix.Scale(k, 4) @ Matrix.Translation(-(lo + hi) / 2)
        for o in [o for o in s.objects if o.parent is None]:
            o.matrix_world = G @ o.matrix_world
        licht()
        c = bpy.data.cameras.new("c")
        c.lens = 85
        co = bpy.data.objects.new("c", c)
        s.collection.objects.link(co)
        s.camera = co
        d = Vector((0, -math.cos(.55), math.sin(.55)))
        co.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler()
        co.location = d * 6.6
        s.render.engine = "CYCLES"
        s.cycles.samples = 32
        s.cycles.use_denoising = True
        s.cycles.max_bounces = 6
        s.render.resolution_x = s.render.resolution_y = 560
        s.render.film_transparent = True
        s.view_settings.view_transform = "Standard"
        s.view_settings.exposure = -1.0
        s.render.filepath = os.path.join(ziel, name + ".png")
        bpy.ops.render.render(write_still=True)
        print("fertig", name, flush=True)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], sys.argv[3].split(",") if len(sys.argv) > 3 else None)
