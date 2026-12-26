"""Felsen: fotogescannte CC0-Modelle (Poly Haven) auf drei Detailstufen bringen, Fuß in den Ursprung, 2K-Texturen kopieren.

Aufruf: python felsen.py <ordner mit gltf-Modellen> <zielordner> (braucht das Paket bpy)
"""
import os
import sys

import bpy
import numpy as np
from mathutils import Matrix
from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pflanzen import Netz, save_glb  # noqa: E402

# Name -> Modell, größte Ausdehnung in m, Anteil der Höhe im Boden, Dreiecke je Stufe
FELSEN = {
    "fels_findling_a": ("boulder_01", 2.4, 0.33, (14000, 2600, 500)),
    "fels_findling_b": ("namaqualand_boulder_02", 3.2, 0.14, (14000, 2600, 500)),
    "fels_findling_c": ("namaqualand_boulder_03", 1.6, 0.22, (10000, 2000, 400)),
    "fels_block_a": ("namaqualand_boulder_05", 4.2, 0.30, (14000, 2600, 500)),
    "fels_block_b": ("namaqualand_boulder_06", 2.8, 0.30, (14000, 2600, 500)),
    "fels_wand": ("namaqualand_cliff_02", 9.0, 0.05, (26000, 5000, 900)),
    "fels_kueste": ("coast_rocks_05", 5.0, 0.24, (26000, 5000, 900)),
    # Moosfelsen für den Wald: vier Stücke eines Satzes, gemeinsame Texturen
    "fels_moos_a": ("rock_moss_set_01", 3.0, 0.30, (11000, 2400, 450), "rock01", "fels_moos"),
    "fels_moos_b": ("rock_moss_set_01", 2.6, 0.22, (11000, 2400, 450), "rock02", "fels_moos"),
    "fels_moos_c": ("rock_moss_set_01", 1.9, 0.16, (11000, 2400, 450), "rock04", "fels_moos"),
    "fels_moos_d": ("rock_moss_set_01", 2.8, 0.30, (16000, 2600, 450), "rock05", "fels_moos"),
    # Kleinzeug am Boden: Totholz, Rinde, Kiesel, Muschel
    "klein_ast_a": ("dry_branches_medium_01", 1.30, 0.06, (3000, 700, 120), "medium_01_a", "totholz"),
    "klein_ast_b": ("dry_branches_medium_01", 1.05, 0.10, (2600, 600, 110), "medium_01_b", "totholz"),
    "klein_ast_c": ("dry_branches_medium_01", 0.80, 0.10, (2600, 600, 110), "medium_01_c", "totholz"),
    "klein_rinde_a": ("bark_debris_01", 0.42, 0.15, (1500, 350, 80), "debris_01_a", "rindenstueck"),
    "klein_rinde_b": ("bark_debris_01", 0.48, 0.15, (1500, 350, 80), "debris_01_b", "rindenstueck"),
    "klein_kiesel_a": ("namaqualand_stones_01", 0.09, 0.25, (600, 160, 40), "stones_01_a", "kiesel"),
    "klein_kiesel_b": ("namaqualand_stones_01", 0.16, 0.25, (700, 180, 40), "stones_01_b", "kiesel"),
    "klein_kiesel_c": ("namaqualand_stones_01", 0.12, 0.25, (600, 160, 40), "stones_01_d", "kiesel"),
    "klein_muschel": ("lambis_shell", 0.14, 0.18, (2500, 600, 100), "", "muschel"),
    "fels_stumpf": ("tree_stump_01", 1.35, 0.06, (12000, 2400, 450), "", "baumstumpf"),
    "fels_treibholz": ("dead_quiver_branch_01", 2.6, 0.12, (9000, 2000, 350), "", "treibholz"),
    "fels_laterne": ("street_lamp_01", 0.72, 0.0, (16000, 5000, 900), "", "laterne"),
}


def mesh_net(ob, zero):
    me = ob.data
    me.calc_loop_triangles()
    loops = np.array([t.loops[:] for t in me.loop_triangles]).ravel()
    n = len(me.loops)
    vi = np.empty(n, int); me.loops.foreach_get("vertex_index", vi)
    co = np.empty(len(me.vertices) * 3); me.vertices.foreach_get("co", co)
    nor = np.empty(n * 3); me.corner_normals.foreach_get("vector", nor)
    uv = np.empty(n * 2); me.uv_layers[0].data.foreach_get("uv", uv)
    full = np.c_[co.reshape(-1, 3)[vi] - zero, nor.reshape(-1, 3), uv.reshape(-1, 2) * [1, -1] + [0, 1]]
    uniq, inv = np.unique(full.round(5), axis=0, return_inverse=True)
    net = Netz()
    net.add(uniq[:, :3], uniq[:, 3:6], uniq[:, 6:], np.tile([1, 0.5, 0, 0], (len(uniq), 1)), inv.ravel()[loops])
    return net


def reduced(ob, t):
    """Kopie des Netzes mit höchstens t Dreiecken."""
    now = sum(len(p.vertices) - 2 for p in ob.data.polygons)
    dup = ob.copy(); dup.data = ob.data.copy(); bpy.context.collection.objects.link(dup)
    if now > t:
        m = dup.modifiers.new("d", "DECIMATE"); m.ratio = t / now; m.use_collapse_triangulate = True
        bpy.context.view_layer.objects.active = dup
        bpy.ops.object.select_all(action="DESELECT"); dup.select_set(True)
        bpy.ops.object.modifier_apply(modifier="d")
    for p in dup.data.polygons:
        p.use_smooth = True
    return dup


def main(src, dst, *names):
    for name in names or FELSEN:
        model, size, sink, tris = FELSEN[name][:4]
        part, look = FELSEN[name][4:] or ("", name)
        bpy.ops.wm.read_factory_settings(use_empty=True)
        bpy.ops.import_scene.gltf(filepath=os.path.join(src, model, model + ".gltf"))
        obs = [o for o in bpy.context.scene.objects if o.type == "MESH" and part in o.name]
        print(name, [(o.name, len(o.data.polygons), [round(x, 2) for x in o.dimensions]) for o in obs][:12], flush=True)
        obs = sorted(obs, key=lambda o: -max(o.dimensions))[:1] if len(obs) > 1 else obs
        ob = obs[0]
        ob.data.transform(ob.matrix_world)
        ob.parent = None
        ob.matrix_world = Matrix()
        bpy.context.view_layer.objects.active = ob
        ob.select_set(True)
        bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.select_all(action="SELECT"); bpy.ops.mesh.remove_doubles(threshold=0.0002); bpy.ops.object.mode_set(mode="OBJECT")
        co = np.array([v.co[:] for v in ob.data.vertices])
        k = size / np.ptp(co, axis=0)[:2].max()
        ob.data.transform(Matrix.Scale(k, 4))
        co *= k
        lo, hi = co.min(0), co.max(0)
        zero = np.array([(lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2, lo[2] + sink * (hi[2] - lo[2])])
        lods = []
        for i, t in enumerate(tris):
            lods.append(("LOD%d" % i, [("fels_" + look, mesh_net(reduced(ob, t), zero))]))
        save_glb(os.path.join(dst, name + ".glb"), lods)
        tex = os.path.join(src, model, "textures")
        for a, b in (("diff", "diff"), ("nor_gl", "nor"), ("arm", "arm")):
            f = [q for q in os.listdir(tex) if "_%s_2k" % a in q]
            if f:
                im = Image.open(os.path.join(tex, f[0])).convert("RGB")
            else: # nur Rauheit vorhanden: ohne Verdeckung in das ARM-Bild legen
                g = Image.open(os.path.join(tex, [q for q in os.listdir(tex) if "_rough_2k" in q][0])).convert("L")
                im = Image.merge("RGB", [g.point(lambda v: 255), g, g.point(lambda v: 0)])
            im.save(os.path.join(dst, "%s_%s.jpg" % (look, b)), quality=88)
        print("  ->", [round(float(x), 2) for x in hi - lo], [sum(len(np.concatenate(n.i)) for _, n in p) for _, p in lods], flush=True)


if __name__ == "__main__":
    main(*sys.argv[1:])
