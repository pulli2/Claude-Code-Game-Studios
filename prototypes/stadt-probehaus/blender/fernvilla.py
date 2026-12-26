"""Fernmodelle der Einfamilienhäuser für den Stadtrand (src/stadtrand.gd).

Nimmt aus assets/haus/wohnhaus.glb nur, was man von außen sieht, vereinfacht es und schreibt die Rolle jeder Fläche in die
Vertexfarbe: UV2.x = Rolle (0 fest, 1 Wand, 2 Dach, 3 Holz, 4 Glas), Farbe = fester Ton.
Aufruf: python blender/fernvilla.py <wohnhaus.glb> <fernvilla.glb>
"""
import math
import sys
from collections import defaultdict

import bpy  # zuerst, bringt bmesh und mathutils mit
import bmesh
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ROLLE = {"ziegel_dunkel_a": 1, "putz_neu_weiss": 1, "ziegel_ton": 2, "kiefer": 3, "laerche": 3, "laerche_hell": 3, "laerche_dunkel": 3, "fensterscheibe": 4, "glas": 4}
TON = {"lack_weiss": (0.71, 0.68, 0.59), "stein_grau": (0.34, 0.33, 0.33), "stein_hell": (0.45, 0.42, 0.36), "klinker_a": (0.06, 0.010, 0.005), "klinker_b": (0.03, 0.006, 0.004), "klinker_c": (0.05, 0.010, 0.005),
       "lack_anthrazit": (0.006, 0.006, 0.007), "zink": (0.147, 0.171, 0.187), "terrakotta": (0.163, 0.03, 0.012), "terrakotta_dunkel": (0.089, 0.02, 0.01), "schmiedeeisen": (0.004, 0.004, 0.004),
       "sockelputz": (0.27, 0.27, 0.26), "stuck": (0.55, 0.52, 0.46), "bretter_boden": (0.114, 0.084, 0.052), "kies": (0.174, 0.132, 0.077), "eiche_dunkel": (0.049, 0.013, 0.003), "lack_petrol": (0.004, 0.015, 0.025),
       "putz_neu_grau": (0.30, 0.31, 0.31), "marmor": (0.6, 0.55, 0.5), "edelstahl": (0.4, 0.4, 0.4)}
WEG = ("innentuer", "front_lack", "lade", "korpus", "kuehl", "pendel")
ZIEL = {"klinker": 1500, "flachdach": 1300}


def richtungen():
    r = [Vector((0, 0, 1))]
    for h in (8, 35, 62):
        for i in range(16):
            a, b = math.radians(h), i * math.tau / 16
            r.append(Vector((math.cos(a) * math.cos(b), math.cos(a) * math.sin(b), math.sin(a))))
    return r


def haus(name):
    wurzel = bpy.data.objects[name]
    bm = bmesh.new()
    namen = []
    for o in wurzel.children_recursive:
        if o.type != "MESH" or any(w in o.name for w in WEG):
            continue
        n0 = len(bm.faces)
        nach = wurzel.matrix_world.inverted() @ o.matrix_world
        teil = bmesh.new()
        teil.from_mesh(o.data)
        teil.transform(nach)
        lager = bpy.data.meshes.new("t")
        teil.to_mesh(lager)
        teil.free()
        bm.from_mesh(lager)
        bm.faces.ensure_lookup_table()
        for f in bm.faces[n0:]:
            m = o.data.materials[f.material_index].name.split(".")[0]
            if m not in namen:
                namen.append(m)
            f.material_index = namen.index(m)
    bmesh.ops.triangulate(bm, faces=bm.faces)
    bm.faces.ensure_lookup_table()
    # Sichtbar von außen? Glas zählt als undurchsichtig, damit der Innenraum wegfällt.
    baum = BVHTree.FromBMesh(bm)
    r = richtungen()
    weg = []
    for f in bm.faces:
        m = namen[f.material_index]
        if m not in ROLLE and m not in TON:
            weg.append(f)
            continue
        c = f.calc_center_median()
        n = f.normal
        punkte = [c] + ([(c * 0.3 + v.co * 0.7) for v in f.verts] if f.calc_area() > 0.05 else [])
        frei = False
        for p in punkte:
            for d in r:
                if n.dot(d) > 0.05 and baum.ray_cast(p + n * 0.004, d, 60.0)[0] is None:
                    frei = True
                    break
            if frei:
                break
        if not frei:
            weg.append(f)
    bmesh.ops.delete(bm, geom=weg, context="FACES")
    # Kleinteile unter 25 cm fallen weg, sie sind aus der Ferne kleiner als ein Bildpunkt
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=0.0005)
    gesehen = set()
    klein = []
    for f in bm.faces:
        if f in gesehen:
            continue
        insel, rand = [], [f]
        gesehen.add(f)
        while rand:
            g = rand.pop()
            insel.append(g)
            for e in g.edges:
                for h in e.link_faces:
                    if h not in gesehen:
                        gesehen.add(h)
                        rand.append(h)
        ecken = [v.co for g in insel for v in g.verts]
        mass = max(max(c[i] for c in ecken) - min(c[i] for c in ecken) for i in range(3))
        flaeche = sum(g.calc_area() for g in insel)
        if mass < 0.30 or flaeche < 0.02:
            klein += insel
    bmesh.ops.delete(bm, geom=klein, context="FACES")
    # je Material vereinfachen, Wände und Dach zuerst flächig
    out = bpy.data.meshes.new("fern_" + name)
    bm.to_mesh(out)
    bm.free()
    for m in namen:
        out.materials.append(bpy.data.materials.get(m) or bpy.data.materials.new(m))
    o = bpy.data.objects.new("fern_" + name, out)
    bpy.context.scene.collection.objects.link(o)
    bpy.context.view_layer.objects.active = o
    print(name, "sichtbar", len(out.polygons))
    p = o.modifiers.new("plan", "DECIMATE")
    p.decimate_type = "DISSOLVE"
    p.angle_limit = math.radians(4)
    p.delimit = {"MATERIAL"}
    t = o.modifiers.new("drei", "TRIANGULATE")
    bpy.ops.object.modifier_apply(modifier="plan")
    bpy.ops.object.modifier_apply(modifier="drei")
    zahl = len(out.polygons)
    print(name, "flach", zahl)
    if zahl > ZIEL[name]:
        c = o.modifiers.new("zusammen", "DECIMATE")
        c.ratio = ZIEL[name] / zahl
        bpy.ops.object.modifier_apply(modifier="zusammen")
    print(name, "fertig", len(out.polygons))
    summe = defaultdict(int)
    for q in out.polygons:
        summe[namen[q.material_index]] += 1
    print(dict(summe))
    for q in out.polygons:
        q.use_smooth = False
    # Rolle und Ton in die Ecken
    while out.uv_layers:
        out.uv_layers.remove(out.uv_layers[0])
    uv = out.uv_layers.new(name="UVMap")
    farbe = out.color_attributes.new("Color", "FLOAT_COLOR", "CORNER")
    for q in out.polygons:
        m = namen[q.material_index]
        for l in q.loop_indices:
            uv.data[l].uv = (ROLLE.get(m, 0) / 8.0 + 0.05, 0.5)
            farbe.data[l].color = (*TON.get(m, (1, 1, 1)), 1)
    stoff = bpy.data.materials.get("fernvilla") or bpy.data.materials.new("fernvilla")
    out.materials.clear()
    out.materials.append(stoff)
    for q in out.polygons:
        q.material_index = 0
    return o


def main():
    quelle, ziel = sys.argv[-2:]
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=quelle)
    fertig = [haus(n) for n in ("klinker", "flachdach")]
    bpy.ops.object.select_all(action="DESELECT")
    for o in fertig:
        o.select_set(True)
    bpy.ops.export_scene.gltf(filepath=ziel, use_selection=True, export_format="GLB", export_vertex_color="ACTIVE", export_all_vertex_colors=True)


main()
