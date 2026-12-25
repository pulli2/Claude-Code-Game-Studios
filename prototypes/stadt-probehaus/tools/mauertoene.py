"""Mittlerer Farbton je Stein: python tools/mauertoene.py assets/textures scan_ziegel_rot [weitere …]

Liest diff.jpg, form.png und stein.png (tools/mauerkarten.py) und schreibt ton.png (1K, ohne Zwischenwerte lesen).
A = 0 kennzeichnet auffällige Steine (verbrannt, stark fleckig), die nur selten so stehen bleiben dürfen.
mauer.gdshader tauscht damit die Töne der Steine von Kachel zu Kachel, sonst kehren dunkle Steine im Kachelmaß wieder.
"""
import sys

import numpy as np
from PIL import Image

from mauerkarten import IMPORT

N = 1024


def lade(p, art):
    return np.asarray(Image.open(p).convert("RGB").resize((N, N), art))


for name in sys.argv[2:]:
    o = f"{sys.argv[1]}/{name}"
    d = (lade(o + "/diff.jpg", Image.BOX) / 255.0) ** 2.2
    kopf = 1 - lade(o + "/form.png", Image.BOX)[..., 2] / 255.0
    s = lade(o + "/stein.png", Image.NEAREST).astype(np.int64)
    werte, stein = np.unique(s[..., 0] * 256 + s[..., 1], return_inverse=True)
    stein = stein.reshape(N, N)
    g = np.bincount(stein.ravel(), (kopf ** 4).ravel()) + 1e-6
    ton = np.stack([np.bincount(stein.ravel(), (d[..., k] * kopf ** 4).ravel()) / g for k in range(3)], -1)
    grau = d @ [0.3, 0.55, 0.15]
    m = ton @ [0.3, 0.55, 0.15]
    streuung = np.sqrt(np.bincount(stein.ravel(), ((grau - m[stein]) ** 2 * kopf ** 4).ravel()) / g) / np.maximum(m, 1e-3)
    auffaellig = streuung > np.median(streuung) * 2.0
    ton[m < np.median(m) * 0.1] = np.median(ton, 0)             # Reststücke ohne eigene Fläche
    bild = np.column_stack([np.clip(ton, 0, 1) ** (1 / 2.2), ~auffaellig])
    Image.fromarray((bild * 255 + 0.5).astype(np.uint8)[stein], "RGBA").save(o + "/ton.png")
    open(o + "/ton.png.import", "w").write(IMPORT.format(mode=0, mip="false"))
    print(name, len(werte), "Steine, auffällig", int(auffaellig.sum()), "Helligkeit", (np.percentile(m, [5, 50, 95]) / np.median(m)).round(2))
