"""Felder von oben als Kachel (4 x 4 m) für das Feldinnere, aus den genauen Pflanzen in hof.glb: python3 blender/felder_oben.py assets/orte/hof.glb assets/orte/tex"""
import math, random, sys
import bpy

FARBE = {"halm": (.62, .44, .17), "aehre": (.70, .48, .17), "maisblatt": (.11, .24, .04), "maisstiel": (.20, .30, .08), "maiskolben": (.36, .42, .12), "laub": (.10, .21, .045), "bluete_gelb": (.92, .52, .02), "kernscheibe": (.09, .045, .02)}
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=sys.argv[1])
alle = {o.name: o for o in bpy.data.objects}
for m in bpy.data.materials:
    m.use_nodes = True
    b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    b.inputs["Base Color"].default_value = (*FARBE.get(m.name, (.3, .3, .3)), 1); b.inputs["Roughness"].default_value = .9
s = bpy.context.scene
for o in alle.values():
    o.hide_render = True
w = bpy.data.worlds.new("w"); s.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (1, 1, 1, 1); w.node_tree.nodes["Background"].inputs[1].default_value = 1.0
k = bpy.data.cameras.new("k"); k.type = "ORTHO"; k.ortho_scale = 4; ko = bpy.data.objects.new("k", k); ko.location = (0, 0, 12); s.collection.objects.link(ko); s.camera = ko
s.render.engine = "CYCLES"; s.cycles.samples = 24; s.cycles.use_denoising = False; s.render.resolution_x = s.render.resolution_y = 1024; s.view_settings.view_transform = "Standard"
boden = bpy.data.meshes.new("b"); boden.from_pydata([(-9, -9, 0), (9, -9, 0), (9, 9, 0), (-9, 9, 0)], [], [(0, 1, 2, 3)]); m = bpy.data.materials.new("erde"); m.use_nodes = True; m.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (.10, .07, .045, 1); boden.materials.append(m); s.collection.objects.link(bpy.data.objects.new("b", boden))
q = random.Random(1)
for name, teile, dx, dy in (("weizen", ["feld_weizen_0", "feld_weizen_1"], .5, .5), ("mais", ["feld_mais"], 4 / 3, .8), ("sonnenblume", ["feld_sonnenblume"], 4 / 3, .8)):
    da = []
    m.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (.46, .32, .12, 1) if name == "weizen" else (.045, .085, .02, 1)  # Lücken zeigen Halme und Blätter darunter
    for i in range(round(4 / dx)):
        for j in range(round(4 / dy)):
            t, g = q.choice(teile), (q.choice((0, 90, 180, 270)) if name == "weizen" else q.choice((0, 180)) if name == "mais" else q.uniform(-14, 14))
            x, y, z = -2 + (i + .5) * dx + q.uniform(-.05, .05), -2 + (j + .5) * dy, q.uniform(.92, 1.06)
            for u in (-4, 0, 4):  # rundum fortgesetzt, damit die Kachel nahtlos ist
                for v in (-4, 0, 4):
                    if abs(x + u) < 3.4 and abs(y + v) < 3.4:
                        o = bpy.data.objects.new("p", alle[t].data); o.location = (x + u, y + v, 0); o.rotation_euler = (alle[t].rotation_euler.x if alle[t].rotation_mode != "QUATERNION" else 0, 0, math.radians(g)); o.scale = (z, z, z); s.collection.objects.link(o); da.append(o)
    s.render.filepath = f"{sys.argv[2]}/feld_{name}.png"
    bpy.ops.render.render(write_still=True)
    for o in da:
        bpy.data.objects.remove(o)
