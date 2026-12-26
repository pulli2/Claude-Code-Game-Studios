"""Leichte Fassung der Buchreihe (Poly Haven book_encyclopedia_set_01) für volle Regale: ein Netz, rund ein Zehntel der Dreiecke.

Aufruf: python buecher.py ../assets/models/book_encyclopedia_set_01/book_encyclopedia_set_01.gltf ../assets/haus/buecher.glb
"""
import sys

import bpy

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=sys.argv[1])
books = [o for o in bpy.data.objects if o.type == "MESH"]
for o in books:
    bpy.context.view_layer.objects.active = o
    m = o.modifiers.new("leicht", "DECIMATE")
    m.ratio = .10
    bpy.ops.object.modifier_apply(modifier=m.name)
    o.select_set(True)
bpy.context.view_layer.objects.active = books[0]
bpy.ops.object.join()
books[0].name = books[0].data.name = "buecher"
print("Dreiecke", sum(len(p.vertices) - 2 for p in books[0].data.polygons), [m.name for m in books[0].data.materials])
for m in books[0].data.materials:                             # nur die Namen; Texturen kommen aus dem Originalmodell
    m.use_nodes = False
bpy.ops.export_scene.gltf(filepath=sys.argv[2], export_image_format="NONE", export_tangents=True)
