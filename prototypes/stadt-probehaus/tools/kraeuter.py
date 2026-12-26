"""Kräuter und Farne: fotogescannte CC0-Pflanzen (Poly Haven) auf drei Detailstufen bringen, Farbe und Alpha zusammenlegen.

Aufruf: python kraeuter.py <ordner mit gltf-Modellen> <zielordner> [name ...] (braucht das Paket bpy)
"""
import os
import sys

import bpy
import numpy as np
from mathutils import Matrix
from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from felsen import mesh_net, reduced  # noqa: E402
from pflanzen import bleed, save_glb  # noqa: E402

# Name -> Modell, Teil, Bildname, Dreiecke je Stufe, Farbfaktor
KRAEUTER = {
    "farn_a": ("fern_02", "fern_02_b", "laub_farn", (2400, 900, 260), (0.78, 0.92, 0.70)),
    "farn_b": ("fern_02", "fern_02_c", "laub_farn", (2300, 900, 260), (0.78, 0.92, 0.70)),
    "farn_c": ("fern_02", "fern_02_a", "laub_farn", (800, 400, 140), (0.78, 0.92, 0.70)),
    "loewenzahn_a": ("dandelion_01", "dandelion_01_a", "laub_loewenzahn", (6000, 1200, 200), (0.80, 0.95, 0.75)),
    "loewenzahn_b": ("dandelion_01", "dandelion_01_c", "laub_loewenzahn", (3000, 900, 160), (0.80, 0.95, 0.75)),
    "scharbockskraut_a": ("celandine_01", "celandine_01_a", "laub_scharbockskraut", (620, 300, 100), (0.95, 0.95, 0.85)),
    "scharbockskraut_b": ("celandine_01", "celandine_01_d", "laub_scharbockskraut", (3000, 700, 140), (0.95, 0.95, 0.85)),
    "ampfer": ("weed_plant_02", "weed_plant_02_a", "laub_ampfer", (2900, 800, 160), (0.80, 0.95, 0.80)),
}


def main(src, dst, *names):
    done = set()
    for name in names or KRAEUTER:
        model, part, look, tris, tint = KRAEUTER[name]
        bpy.ops.wm.read_factory_settings(use_empty=True)
        bpy.ops.import_scene.gltf(filepath=os.path.join(src, model, model + ".gltf"))
        ob = next(o for o in bpy.context.scene.objects if o.type == "MESH" and o.name.startswith(part))
        ob.parent = None
        turn = ob.matrix_world.to_3x3().to_4x4()
        ob.data.transform(turn)
        ob.matrix_world = Matrix()
        co = np.array([v.co[:] for v in ob.data.vertices])
        zero = np.array([0.0, 0.0, np.percentile(co[:, 2], 2)])
        lods = [("LOD%d" % i, [(look, mesh_net(reduced(ob, t), zero))]) for i, t in enumerate(tris)]
        for _, parts in lods: # unten im Gras dunkler, oben beweglich
            for _, net in parts:
                z = np.clip(net.v[0][:, 2] / max(np.ptp(co[:, 2]), 0.05), 0, 1)
                net.c[0] = np.c_[0.45 + 0.55 * z, np.full(len(z), 0.5), 0.5 * z, np.full(len(z), 0.3)]
        save_glb(os.path.join(dst, name + ".glb"), lods)
        print(name, np.ptp(co, axis=0).round(2), [sum(len(np.concatenate(n.i)) for _, n in p) for _, p in lods], flush=True)
        if look not in done:
            done.add(look)
            tex = os.path.join(src, model, "textures", model)
            alpha = np.asarray(Image.open([tex + "_alpha_2k" + e for e in (".png", ".jpg") if os.path.exists(tex + "_alpha_2k" + e)][0]).convert("L"))
            rgb = np.asarray(Image.open(tex + "_diff_2k.jpg").convert("RGB"))
            rgb = np.clip(bleed(rgb, alpha > 200) * np.array(tint), 0, 255).astype(np.uint8)
            Image.fromarray(np.dstack([rgb, alpha]), "RGBA").save(os.path.join(dst, look + ".png"))
            Image.open(tex + "_nor_gl_2k.jpg").convert("RGB").save(os.path.join(dst, look + "_n.png"))


if __name__ == "__main__":
    main(*sys.argv[1:])
