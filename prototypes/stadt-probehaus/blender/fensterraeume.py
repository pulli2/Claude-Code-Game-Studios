"""Bilder echter Zimmer für die Fenster, hinter denen es keinen begehbaren Raum gibt (src/shaders/raum.gdshader).

Aufruf: python fensterraeume.py <zielordner> [nummer,nummer] [breite] [proben]
Sechzehn Zimmer (0-7 Wohnungen, 8-15 Büros) werden mit den Möbeln aus assets/models eingerichtet und mit Cycles durch das
offene Fenster gerendert: einmal nur mit Tageslicht, einmal nur mit Lampen. Die Kamera steht D / 1,2 vor der Fensterebene, der
Shader rechnet damit den Einblick aus jeder Richtung zurück. `packen()` setzt die Bilder zu zwei Atlanten zusammen.
Koordinaten: x 0..W nach rechts (von außen gesehen), y 0 Fensterebene .. D Rückwand, z 0..H.
"""
import math
import os
import random
import re
import sys

import bpy
from mathutils import Matrix, Vector

HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HIER)
import moebel as mo  # noqa: E402
from kit import MeshBuilder, to_mesh  # noqa: E402

ASSETS = os.path.join(HIER, "..", "assets")
K = 1.2                                                       # Raumtiefe / Kameraabstand, auch im Shader
_mats, _models = {}, {}


def tabelle():
    """Farben und Texturen aus src/materials.gd, damit die Zimmer zum Rest der Stadt passen."""
    t = {}
    for z in open(os.path.join(HIER, "..", "src", "materials.gd"), encoding="utf-8"):
        m = re.match(r'\s*"(\w+)": \{(.*)\},', z)
        if m:
            c = {}
            for k, v in re.findall(r'"(\w+)": (Color\([^)]*\)|"[^"]*"|[\d.]+)', m[2]):
                c[k] = [float(q) for q in v[6:-1].split(",")] if v.startswith("Color") else v.strip('"') if v[0] == '"' else float(v)
            t[m[1]] = c
    return t


TAB = tabelle()


def bild(pfad, daten=False):
    im = bpy.data.images.load(os.path.abspath(pfad), check_existing=True)
    if daten:
        im.colorspace_settings.name = "Non-Color"
    return im


def mat(n):
    if n in _mats:
        return _mats[n]
    c = TAB[n]
    m = bpy.data.materials.get(n) or bpy.data.materials.new(n)
    m.use_nodes = True
    nt = m.node_tree
    p = nt.nodes["Principled BSDF"]
    p.inputs["Roughness"].default_value = c.get("rough", .6)
    p.inputs["Metallic"].default_value = c.get("metal", 0.0)
    if "tex" in c:
        uv, sk = nt.nodes.new("ShaderNodeUVMap"), nt.nodes.new("ShaderNodeMapping")
        sk.inputs["Scale"].default_value = (1 / c["tile"],) * 3
        nt.links.new(uv.outputs[0], sk.inputs[0])
        def t(art, daten):
            q = nt.nodes.new("ShaderNodeTexImage")
            q.image = bild(f"{ASSETS}/textures/{c['tex']}/{art}.jpg", daten)
            nt.links.new(sk.outputs[0], q.inputs[0])
            return q
        d = t("diff", False)
        mul = nt.nodes.new("ShaderNodeMix")
        mul.data_type, mul.blend_type = "RGBA", "MULTIPLY"
        mul.inputs["Factor"].default_value = 1
        mul.inputs["B"].default_value = (*[q ** 2.2 for q in c.get("tint", c.get("gray", [1, 1, 1]))[:3]], 1)
        nt.links.new(d.outputs[0], mul.inputs["A"])
        nt.links.new(mul.outputs["Result"], p.inputs["Base Color"])
        nm = nt.nodes.new("ShaderNodeNormalMap")
        nt.links.new(t("nor", True).outputs[0], nm.inputs["Color"])
        nt.links.new(nm.outputs[0], p.inputs["Normal"])
    else:
        p.inputs["Base Color"].default_value = (*c.get("color", c.get("glow", [.8] * 3))[:3], 1)
    _mats[n] = m
    return m


class Zimmer:
    def __init__(self, W, H, D, wand, boden, decke="decke", seite=None):
        bpy.ops.wm.read_factory_settings(use_empty=True)
        _mats.clear()
        _models.clear()
        self.W, self.H, self.D, self.lampen = W, H, D, []
        b = MeshBuilder()
        b.box(-.1, -.02, -.1, W + .1, D + .1, 0, boden)
        b.box(-.1, -.02, H, W + .1, D + .1, H + .1, decke)
        b.box(-.1, D, 0, W + .1, D + .1, H, wand)
        b.box(-.1, -.02, 0, 0, D, H, seite or wand)
        b.box(W, -.02, 0, W + .1, D, H, seite or wand)
        for x0, y0, x1, y1 in ((0, D - .018, W, D), (0, 0, .018, D), (W - .018, 0, W, D)):
            b.box(x0, y0, 0, x1, y1, .11, "lack_weiss")
        self.netz(b)

    def netz(self, b, x=0, y=0, z=0, grad=0, fase=0.0):
        me = to_mesh(b, "teil", fase)
        for i, m in enumerate(me.materials):
            me.materials[i] = mat(m.name)
        o = bpy.data.objects.new("teil", me)
        bpy.context.scene.collection.objects.link(o)
        o.matrix_world = Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(grad), 4, "Z")
        return o

    def p(self, n, x, y, z=0, grad=0, scale=1.0, only=None, wand=False):
        """Modell, auf Mitte und Unterkante bezogen (wand: Mitte der Höhe); grad wie im Spiel: 0 blickt zum Fenster."""
        if n not in _models:
            vor = set(bpy.data.objects)
            bpy.ops.import_scene.gltf(filepath=f"{ASSETS}/models/{n}/{n}.gltf")
            neu = [o for o in bpy.data.objects if o not in vor]
            bpy.context.view_layer.update()
            _models[n] = [(o.data, o.matrix_world.copy(), o.name) for o in neu if o.type == "MESH"]
            for o in neu:
                bpy.data.objects.remove(o)
        teile = [q for q in _models[n] if only is None or any(k in q[2] for k in only)]
        pts = [M @ Vector(c) for me, M, _ in teile for c in _ecken(me)]
        lo, hi = [min(q[i] for q in pts) for i in range(3)], [max(q[i] for q in pts) for i in range(3)]
        T = Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(grad), 4, "Z") @ Matrix.Scale(scale, 4) @ \
            Matrix.Translation((-(lo[0] + hi[0]) / 2, -(lo[1] + hi[1]) / 2, -(lo[2] + hi[2]) / 2 if wand else -lo[2]))
        for me, M, _ in teile:
            o = bpy.data.objects.new(n, me)
            bpy.context.scene.collection.objects.link(o)
            o.matrix_world = T @ M

    def bild(self, datei, x, y, z, w, h, grad=0):
        """Gerahmtes Bild; grad 0 hängt an der Rückwand, 90 an der linken, -90 an der rechten Wand."""
        b = MeshBuilder()
        b.box(-w / 2 - .035, -.03, -h / 2 - .035, w / 2 + .035, 0, h / 2 + .035, "eiche_dunkel")
        self.netz(b, x, y, z, grad)
        me = bpy.data.meshes.new("bild")
        me.from_pydata([(-w / 2, -.032, -h / 2), (w / 2, -.032, -h / 2), (w / 2, -.032, h / 2), (-w / 2, -.032, h / 2)], [], [(0, 1, 2, 3)])
        uv = me.uv_layers.new()
        for i, q in enumerate(((0, 0), (1, 0), (1, 1), (0, 1))):
            uv.data[i].uv = q
        m = bpy.data.materials.new(datei)
        m.use_nodes = True
        t = m.node_tree.nodes.new("ShaderNodeTexImage")
        t.image = bild(f"{ASSETS}/bilder/{datei}.jpg")
        m.node_tree.links.new(t.outputs[0], m.node_tree.nodes["Principled BSDF"].inputs["Base Color"])
        me.materials.append(m)
        o = bpy.data.objects.new("bild", me)
        bpy.context.scene.collection.objects.link(o)
        o.matrix_world = Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(grad), 4, "Z")

    def lampe(self, x, y, z=None, kraft=60, modell="modern_ceiling_lamp_01", warm=True, scale=.8, tief=.75):
        z = self.H if z is None else z
        if modell:
            self.p(modell, x, y, z - tief, 0, scale)
        l = bpy.data.lights.new("lampe", "POINT")
        l.energy, l.shadow_soft_size = kraft, .10
        l.color = (1, .74, .48) if warm else (1, .93, .84)
        o = bpy.data.objects.new("lampe", l)
        o.location = (x, y, z - tief - .08)
        bpy.context.scene.collection.objects.link(o)
        self.lampen.append(o)

    def rohr(self, x, y, l=1.3):
        """Langfeldleuchte an der Bürodecke."""
        b = MeshBuilder()
        b.box(-l / 2, -.09, -.07, l / 2, .09, 0, "lack_weiss")
        self.netz(b, x, y, self.H)
        q = bpy.data.lights.new("rohr", "AREA")
        q.shape, q.size, q.size_y, q.energy, q.color = "RECTANGLE", l, .16, 42, (1, .92, .82)
        o = bpy.data.objects.new("rohr", q)
        o.location = (x, y, self.H - .08)
        bpy.context.scene.collection.objects.link(o)
        self.lampen.append(o)

    def tuer(self, x, m="lack_weiss"):
        b = MeshBuilder()
        b.box(x - .52, self.D - .035, 0, x + .52, self.D, 2.16, "lack_weiss")
        b.box(x - .43, self.D - .05, .01, x + .43, self.D - .03, 2.07, m)
        for z0, z1 in ((.22, .88), (1.06, 1.88)):
            b.box(x - .28, self.D - .058, z0, x + .28, self.D - .045, z1, m)
        b.tube([(x + .36, self.D - .10, 1.03), (x + .24, self.D - .10, 1.03)], .011, "messing")
        self.netz(b)

    def teppich(self, x0, y0, x1, y1, m):
        b = MeshBuilder()
        b.box(x0, y0, 0, x1, y1, .012, m)
        self.netz(b)

    def regal(self, x, y, grad=0, w=1.6, h=2.0, m="eiche", seed=0):
        """Offenes Bücherregal."""
        b, r = MeshBuilder(), random.Random(seed)
        for q in (0, w - .03):
            b.box(q, -.30, 0, q + .03, 0, h, m)
        b.box(0, -.02, 0, w, 0, h, m)
        n = round(h / .36)
        for i in range(n + 1):
            z = i * (h - .03) / n
            b.box(0, -.30, z, w, 0, z + .03, m)
            u = .05
            while i < n and u < w - .10:
                if r.random() < .14:
                    u += r.uniform(.1, .3)
                    continue
                d, hh = r.uniform(.018, .05), r.uniform(.19, .29)
                b.box(u, -.27 + r.uniform(0, .03), z + .03, u + d, -.05, z + .03 + hh, r.choice(("lack_wein", "lack_petrol", "lack_creme", "lack_ocker", "lack_grau", "lack_weiss", "lack_blau", "lack_salbei", "k_ziegel")))
                u += d + .002
        T = Matrix.Translation((x, y, 0)) @ Matrix.Rotation(math.radians(grad), 4, "Z")
        o = self.netz(b)
        o.matrix_world = T @ Matrix.Translation((-w / 2, 0, 0))

    def rendern(self, ziel, breite, proben):
        s = bpy.context.scene
        s.render.engine = "CYCLES"
        s.cycles.samples, s.cycles.use_denoising, s.cycles.max_bounces, s.cycles.diffuse_bounces = proben, True, 6, 5
        s.cycles.caustics_reflective = s.cycles.caustics_refractive = False
        s.cycles.sample_clamp_indirect = 6
        s.render.threads_mode = "AUTO"
        W, H, D = self.W, self.H, self.D
        s.render.resolution_x, s.render.resolution_y = breite, round(breite * H / W)
        cam = bpy.data.cameras.new("cam")
        cam.sensor_fit, cam.sensor_width, cam.lens, cam.clip_start = "HORIZONTAL", 36, 36 * (D / K) / W, .05
        o = bpy.data.objects.new("cam", cam)
        o.matrix_world = Matrix.Translation((W / 2, -D / K, H / 2)) @ Matrix.Rotation(math.pi / 2, 4, "X")
        s.collection.objects.link(o)
        s.camera = o
        w = bpy.data.worlds.new("w")
        w.use_nodes = True
        w.node_tree.nodes["Background"].inputs[0].default_value = (0, 0, 0, 1)
        s.world = w
        tag = bpy.data.lights.new("tag", "AREA")
        tag.shape, tag.size, tag.size_y, tag.color = "RECTANGLE", W * .94, H * .74, (.86, .94, 1)
        tag.energy = 26 * W * H
        t = bpy.data.objects.new("tag", tag)
        t.matrix_world = Matrix.Translation((W / 2, -.03, H * .56)) @ Matrix.Rotation(math.pi / 2, 4, "X")
        t.visible_camera = False
        s.collection.objects.link(t)
        s.view_settings.view_transform = "Raw"
        s.render.image_settings.file_format = "OPEN_EXR"
        s.render.image_settings.color_mode = "RGB"
        for art in ("tag", "lampe"):
            t.hide_render = art != "tag"
            for q in self.lampen:
                q.hide_render = art == "tag"
            s.render.filepath = f"{ziel}_{art}.exr"
            bpy.ops.render.render(write_still=True)


def _ecken(me):
    q = [v.co for v in me.vertices]
    lo, hi = [min(p[i] for p in q) for i in range(3)], [max(p[i] for p in q) for i in range(3)]
    return [(x, y, z) for x in (lo[0], hi[0]) for y in (lo[1], hi[1]) for z in (lo[2], hi[2])]


# ---- Wohnungen -----------------------------------------------------------------------------------------------
WB, WH, WD = 4.0, 2.7, 4.6
BB, BH, BD = 5.4, 3.1, 6.2


def wohnen_a():
    R = Zimmer(WB, WH, WD, "wand_familie", "parkett")
    R.teppich(.7, 1.3, 3.2, 3.5, "teppich_blau")
    R.p("sofa_02", 1.75, 4.05, 0, 0, 1.15)
    R.p("coffee_table_round_01", 1.8, 2.5, .012, 0, .75)
    R.p("modern_arm_chair_01", 3.35, 2.2, 0, -100)
    R.regal(.0, 1.7, 90, 1.5, 1.9, "eiche", 3)
    R.p("potted_plant_01", 3.55, 4.1, 0, 20, 1.2)
    R.bild("gemaelde_3", 1.75, WD, 1.75, 1.3, .85)
    R.bild("foto_1", WB, 2.6, 1.6, .5, .4, -90)
    R.lampe(1.9, 2.4)
    return R


def wohnen_b():
    R = Zimmer(WB, WH, WD, "wand_salon", "dielen", seite="wand_weiss")
    R.teppich(.9, 1.0, 3.6, 3.4, "teppich")
    R.p("sofa_03", .62, 2.3, 0, 90, .85)
    R.p("modern_coffee_table_01", 1.9, 2.2, .012, 0)
    R.p("mid_century_lounge_chair", 3.1, 3.3, 0, -35, .85)
    R.p("drawer_cabinet", 1.1, 4.32, 0, 0)
    R.p("Television_01", 3.2, 1.3, .55, -60)
    R.p("side_table_01", 3.2, 1.3, 0, -60)
    R.p("pachira_aquatica_01", 3.5, 4.2, 0, 0, .8, ["_c"])
    R.bild("gemaelde_8", 2.45, WD, 1.6, .9, 1.1)
    R.bild("gemaelde_11", 0, 2.3, 1.75, 1.2, .8, 90)
    R.lampe(2.0, 2.3, modell="Chandelier_03", tief=1.0, scale=.7)
    return R


def kueche():
    R = Zimmer(WB, WH, WD, "wand_kueche", "boden_kueche")
    b = MeshBuilder()
    for i in range(5):                                        # Zeile an der Rückwand
        x = .35 + i * .62
        if i != 3:
            b.box(x, 4.0, .1, x + .60, WD, .86, "lack_kueche")
            b.box(x + .03, 3.985, .13, x + .57, 4.0, .83, "lack_kueche")
            b.box(x + .24, 3.965, .76, x + .36, 3.98, .775, "messing")
        b.box(x, 4.24, 1.5, x + .60, WD, 2.2, "lack_kueche")
        b.box(x + .03, 4.225, 1.53, x + .57, 4.24, 2.17, "lack_kueche")
    b.box(.33, 3.97, .86, 2.21, WD, .90, "eiche")
    b.box(2.83, 3.97, .86, 3.47, WD, .90, "eiche")
    b.box(.33, WD - .012, .90, 3.47, WD - .001, 1.5, "fliesen")
    R.netz(b)
    R.p("electric_stove", 2.52, 4.28, 0, 0, 1.03)
    R.p("brass_pot_01", 2.45, 4.25, .89, 0, .8)
    R.p("dining_table", 1.7, 2.1, 0, 0, .75, None)
    R.p("dining_chair_02", .55, 2.1, 0, 90)
    R.p("dining_chair_02", 2.85, 2.1, 0, -90)
    R.p("painted_wooden_cabinet_02", 3.6, 3.2, 0, -90, .85)
    R.bild("gemaelde_5", 0, 2.2, 1.6, .8, .6, 90)
    R.lampe(1.7, 2.1, modell="hanging_industrial_lamp", tief=1.05, scale=.8)
    return R


def schlafen_a():
    R = Zimmer(WB, WH, WD, "wand_schlaf", "parkett")
    R.teppich(.5, 1.6, 3.4, 3.2, "wolle_creme")
    R.netz(mo.bed(1.6, 2.0, "eiche", "stoff_ocker", "stoff_weiss", .95, 11), 1.9, WD - .03, 0, 0, .003)
    R.p("ClassicNightstand_01", .65, 4.32, 0, 0)
    R.p("ClassicNightstand_01", 3.15, 4.32, 0, 0)
    R.p("painted_wooden_cabinet_02", .33, 1.8, 0, 90, .85)
    R.p("Ottoman_01", 3.3, 1.5, 0, 30, .8)
    R.bild("gemaelde_12", 1.9, WD, 1.85, 1.2, .7)
    R.lampe(1.9, 2.2)
    R.lampe(.65, 4.3, 1.05, 12, None, tief=0)
    return R


def schlafen_b():
    R = Zimmer(WB, WH, WD, "wand_eltern", "dielen_hell")
    R.netz(mo.bed(1.4, 2.0, "eiche_dunkel", "stoff_taube", "stoff_weiss", .95, 5), .03, 2.9, 0, 90, .003)
    R.p("painted_wooden_nightstand", .32, 1.85, 0, 90)
    R.p("vintage_cabinet_01", 2.6, 4.25, 0, 0, .95)
    R.p("ornate_mirror_01", WB - .02, 2.4, 1.6, -90, 1.3, wand=True)
    R.p("drawer_cabinet", 3.72, 2.4, 0, -90, .55)
    R.bild("foto_2", 0, 2.9, 1.7, .9, .6, 90)
    R.teppich(1.9, 1.2, 3.4, 3.4, "teppich_rot")
    R.lampe(2.2, 2.3)
    return R


def kind():
    R = Zimmer(WB, WH, WD, "wand_kind", "dielen_hell", seite="wand_weiss")
    R.teppich(1.0, 1.0, 3.0, 3.1, "wolle_senf")
    R.p("vintage_day_bed", .55, 3.4, 0, 90)
    R.regal(2.3, WD, 0, 1.7, 1.25, "kiefer", 9)
    R.p("wooden_table_02", 3.55, 2.3, 0, -90, .8)
    R.p("painted_wooden_chair_01", 2.95, 2.3, 0, 90, .8)
    R.p("dirty_football", 1.5, 1.6, .012, 0)
    R.p("Ukulele_01", 3.6, 4.3, 0, -20)
    for i, x in enumerate((1.75, 2.45, 3.1)):
        R.bild(f"kind_{i + 1}", x, WD, 1.8, .42, .52)
    R.bild("alphabet", WB, 3.4, 1.7, .9, .6, -90)
    R.lampe(2.0, 2.2)
    return R


def essen():
    R = Zimmer(WB, WH, WD, "wand_gruen", "parkett_eiche", seite="wand_weiss")
    R.teppich(.8, 1.2, 3.2, 3.4, "teppich_rot")
    R.p("round_wooden_table_01", 2.0, 2.3, 0, 0, .8)
    for x, y, g in ((1.0, 2.3, 90), (3.0, 2.3, -90), (2.0, 3.25, 0), (2.0, 1.35, 180)):
        R.p("dining_chair_02", x, y, .012, g)
    R.p("chinese_cabinet", 2.1, 4.35, 0, 0, 1.0)
    R.p("vintage_grandfather_clock_01", .5, 4.33, 0, 0)
    R.p("potted_plant_01", 3.55, 4.1, 0, 60, 1.2)
    R.bild("gemaelde_14", 0, 2.4, 1.65, 1.1, .8, 90)
    R.lampe(2.0, 2.3, modell="hanging_industrial_lamp", tief=1.05, scale=.85)
    return R


def arbeit():
    R = Zimmer(WB, WH, WD, "wand_arbeit", "parkett")
    R.regal(1.05, WD, 0, 1.9, 2.3, "eiche_dunkel", 21)
    R.regal(3.0, WD, 0, 1.8, 2.3, "eiche_dunkel", 22)
    R.p("metal_office_desk", 1.9, 2.5, 0, 0, .85)
    R.p("GreenChair_01", 1.9, 3.3, 0, 0)
    R.p("desk_lamp_arm_01", 1.2, 2.6, .67, 180, .6)
    R.p("classic_laptop", 2.0, 2.55, .67, 0, .7)
    R.p("ArmChair_01", 3.35, 1.6, 0, -120, .9)
    R.teppich(.7, 1.3, 3.1, 3.7, "teppich")
    R.bild("gemaelde_16", 0, 2.2, 1.65, .8, 1.0, 90)
    R.lampe(2.0, 2.5)
    return R


# ---- Büros ---------------------------------------------------------------------------------------------------
def _buero(wand="wand_weiss", boden="linoleum", seite=None, rohre=True):
    R = Zimmer(BB, BH, BD, wand, boden, seite=seite)
    if rohre:
        for x in (1.4, 4.0):
            for y in (1.3, 3.1, 4.9):
                R.rohr(x, y)
    return R


def _platz(R, x, y, g, i):
    s = -1 if g else 1
    R.p("metal_office_desk", x, y, 0, g, .85)
    R.p(("GreenChair_01", "SchoolChair_01")[i % 2], x + .1, y + s * .8, 0, g + 12 * (i % 3 - 1))
    R.p("classic_laptop", x + .15, y, .672, g, .75)
    R.p("desk_lamp_arm_01", x - .6, y, .672, g + 90, .55)
    R.p("office_notepads", x - .25, y + s * .1, .672, 20 * i, only=["_yellow_pad"])


def gross_a():
    R = _buero("wand_weiss", "parkett_eiche")
    for i, (x, y) in enumerate(((1.3, 1.5), (3.9, 1.6), (1.3, 3.8), (3.9, 3.7))):
        _platz(R, x, y, 0, i)
    R.p("steel_frame_shelves_02", 5.05, 5.9, 0, 0)
    R.p("drawer_cabinet", .7, 5.92, 0, 0)
    R.p("potted_plant_01", 2.6, 5.7, 0, 0, 1.4)
    R.p("wall_clock", 3.6, BD - .03, 2.4, 0, 1.2, wand=True)
    return R


def besprechung():
    R = _buero("wand_gruen", "teppich_blau", "wand_weiss", False)
    b = MeshBuilder()
    b.box(-1.7, -.6, .70, 1.7, .6, .745, "eiche")
    for x in (-1.3, 1.3):
        b.box(x - .05, -.4, 0, x + .05, .4, .70, "lack_schwarz")
    R.netz(b, 2.7, 3.0, 0, 0, .004)
    for i in range(3):
        R.p("GreenChair_01", 1.6 + i * 1.1, 3.95, 0, 5 * (i - 1))
        R.p("GreenChair_01", 1.6 + i * 1.1, 2.05, 0, 180 + 6 * (i - 1))
    R.p("tea_set_01", 2.7, 3.0, .746, 0)
    R.p("office_notepads", 1.7, 3.2, .746, 20, only=["_yellow_pad"])
    R.p("standing_chalkboard_01", 4.7, 5.4, 0, -25, 1.1)
    R.p("potted_plant_01", .6, 5.6, 0, 0, 1.5)
    R.bild("gemaelde_9", 2.4, BD, 1.8, 2.0, 1.2)
    for x in (1.7, 3.7):
        R.lampe(x, 3.0, kraft=75, modell="hanging_industrial_lamp", tief=1.0, scale=.8)
    return R


def chef():
    R = _buero("eiche", "parkett", "wand_gruen", False)
    R.teppich(1.0, 1.8, 4.4, 4.7, "teppich")
    R.p("WoodenTable_01", 2.7, 3.7, 0, 0, 1.25)
    R.p("ArmChair_01", 2.7, 4.7, 0, 0)
    R.p("modern_arm_chair_01", 1.9, 2.4, 0, 160)
    R.p("modern_arm_chair_01", 3.6, 2.4, 0, 200)
    R.regal(.95, BD, 0, 1.7, 2.4, "eiche_dunkel", 31)
    R.regal(4.45, BD, 0, 1.7, 2.4, "eiche_dunkel", 32)
    R.bild("gemaelde_2", 2.7, BD, 1.9, 1.4, 1.0)
    R.p("vintage_grandfather_clock_01", .3, 3.6, 0, 90)
    R.p("Sofa_01", 5.0, 3.0, 0, -90, 1.2)
    R.lampe(2.7, 3.2, kraft=110, modell="Chandelier_03", tief=1.05, scale=.9)
    return R


def gross_b():
    R = _buero("wand_blau", "dielen_hell", "wand_weiss")
    for i, (x, y, g) in enumerate(((1.35, 1.5, 180), (1.35, 2.5, 0), (3.95, 2.4, 180), (3.95, 3.4, 0))):
        _platz(R, x, y, g, i)
    for i in range(3):
        R.p("steel_frame_shelves_02", .7 + i * .65, 5.9, 0, 0)
    R.p("cardboard_box_01", 1.2, 5.3, 0, 15)
    R.p("potted_plant_01", 5.0, 5.6, 0, 0, 1.6)
    R.bild("karte", 3.6, BD, 1.8, 1.6, 1.05)
    return R


def archiv():
    R = _buero("wand_treppe", "boden_beton")
    for y in (2.4, 3.8, 5.6):
        for i in range(3):
            R.p("drawer_cabinet" if (i + int(y)) % 2 else "steel_frame_shelves_02", 1.2 + i * 1.25, y, 0, 0)
    R.p("cardboard_box_01", 4.8, 2.0, 0, 20)
    R.p("cardboard_box_01", 4.75, 2.05, .34, -8)
    R.p("cardboard_box_01", 4.9, 2.9, 0, 60)
    R.p("metal_office_desk", 1.5, 1.1, 0, 180, .8)
    R.p("wooden_ladder", 5.1, 4.6, 0, -90, .9)
    return R


def pause():
    R = _buero("wand_sonne", "boden_schach", "wand_weiss", False)
    b = MeshBuilder()
    for i in range(5):
        b.box(.8 + i * .62, 5.6, .1, 1.40 + i * .62, BD, .88, "lack_petrol")
        b.box(.84 + i * .62, 5.585, .14, 1.36 + i * .62, 5.6, .84, "lack_petrol")
    b.box(.78, 5.56, .88, 3.92, BD, .92, "eiche")
    b.box(.8, 5.92, 1.55, 3.9, BD, 1.6, "eiche")
    R.netz(b)
    R.p("vintage_microwave", 1.2, 5.9, .92, 0)
    R.p("vintage_electric_kettle", 2.2, 5.85, .92, 0)
    for i in range(6):
        R.p("ceramic_vase_01", 1.1 + i * .5, 6.05, 1.6, i * 50, .55)
    for x, y in ((1.5, 2.2), (3.9, 3.0)):
        R.p("round_wooden_table_02", x, y, 0, 0)
        for a in range(3):
            q = math.radians(a * 120 + 20 * x)
            R.p("painted_wooden_chair_01", x + .75 * math.cos(q), y + .75 * math.sin(q), 0, math.degrees(q) - 90)
    R.p("potted_plant_01", 4.9, 5.6, 0, 0, 1.5)
    R.bild("gemaelde_18", BB, 3.6, 1.7, 1.3, .9, -90)
    for x, y in ((1.5, 2.2), (3.9, 3.0), (2.3, 5.0)):
        R.lampe(x, y, kraft=55, modell="hanging_industrial_lamp", tief=1.0, scale=.75)
    return R


def atelier():
    R = _buero("ziegel_hell", "dielen", "wand_atelier", False)
    R.p("wooden_table_02", 1.5, 2.0, 0, 0, 1.3)
    R.p("wooden_stool_01", 1.6, 2.9, 0, 0)
    R.p("painted_wooden_shelves", .4, 4.4, 0, 90, 1.4)
    R.p("sofa_02", 3.9, 5.65, 0, 0, 1.1)
    R.p("industrial_coffee_table", 3.9, 4.5, 0, 90, .75)
    R.p("projector_screen", 4.6, 2.2, 0, -70)
    for i, (x, g, w, h) in enumerate(((1.0, "gemaelde_17", .9, 1.2), (2.2, "gemaelde_10", .8, .8), (3.9, "gemaelde_19", 1.5, .9))):
        R.bild(g, x, BD, 1.8, w, h)
    R.teppich(3.0, 3.8, 4.9, 5.3, "teppich_blau")
    for x, y in ((1.5, 2.0), (3.9, 3.9)):
        R.lampe(x, y, kraft=85, modell="caged_hanging_light", tief=.95, scale=.9)
    return R


def empfang():
    R = _buero("marmor", "boden_terrazzo", "wand_weiss", False)
    b = MeshBuilder()
    b.box(-1.4, -.35, 0, 1.4, .35, 1.05, "eiche")
    b.box(-1.5, -.42, 1.05, 1.5, .42, 1.10, "marmor_dunkel")
    R.netz(b, 2.7, 4.7, 0, 0, .004)
    R.p("classic_laptop", 3.1, 4.7, 1.10, 0, .8)
    R.p("brass_vase_01", 1.7, 4.7, 1.10, 0)
    R.p("Sofa_01", .5, 2.6, 0, 90, 1.2)
    R.p("Sofa_01", 4.9, 2.6, 0, -90, 1.2)
    R.p("modern_coffee_table_02", 1.7, 2.6, 0, 0, .8)
    R.p("potted_plant_01", .7, 5.6, 0, 0, 1.6)
    R.p("potted_plant_01", 4.8, 5.6, 0, 90, 1.6)
    R.p("wall_clock", 2.7, BD - .03, 2.3, 0, 1.8, wand=True)
    for x in (1.3, 2.7, 4.1):
        R.lampe(x, 3.8, kraft=55, modell="modern_ceiling_lamp_01", tief=.8)
    return R


def packen(quelle, ziel):
    """Atlanten 4 x 4: tag.jpg mit 1024 x 768 je Zimmer, lampe.jpg halb so groß. Gespeichert wird v / (1 + v), damit helle Stellen passen."""
    import numpy as np
    import OpenEXR
    from PIL import Image
    for art, w, h in (("tag", 1024, 768), ("lampe", 512, 384)):
        blatt = Image.new("RGB", (w * 4, h * 4))
        for i in range(16):
            v = OpenEXR.File(f"{quelle}/{i:02d}_{art}.exr").channels()["RGB"].pixels.astype("float32") * (1 if art == "tag" else 4)
            v = np.clip(v / (1 + v), 0, 1)
            v = np.where(v <= .0031308, v * 12.92, 1.055 * np.maximum(v, 1e-6) ** (1 / 2.4) - .055)
            blatt.paste(Image.fromarray((v * 255 + .5).astype("uint8")).resize((w, h), Image.LANCZOS), (i % 4 * w, i // 4 * h))
        blatt.save(os.path.join(ziel, art + ".jpg"), quality=93)


ZIMMER = [wohnen_a, wohnen_b, kueche, schlafen_a, schlafen_b, kind, essen, arbeit, gross_a, besprechung, chef, gross_b, archiv, pause, atelier, empfang]


def main(out, welche=None, breite=1024, proben=96):
    os.makedirs(out, exist_ok=True)
    for i in welche if welche is not None else range(16):
        R = ZIMMER[i]()
        R.rendern(os.path.join(out, f"{i:02d}"), breite, proben)
        print("fertig", i, ZIMMER[i].__name__, flush=True)


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[0] == "packen":                                      # python fensterraeume.py packen <exr-ordner> ../assets/textures/fensterraeume
        packen(a[1], a[2])
        sys.exit()
    main(a[0], [int(q) for q in a[1].split(",")] if len(a) > 1 and a[1] != "alle" else None, *[int(q) for q in a[2:4]])
