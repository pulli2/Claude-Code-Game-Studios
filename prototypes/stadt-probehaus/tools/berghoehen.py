"""Höhen des Berggeländes für das Straßennetz: python berghoehen.py <ausgabe von berge_gelaende.py>
Liest nah_h.raw und weit_h.raw (Branch der Schneeberge) und schreibt berghoehen.npz im 8-m-Raster in Weltmetern."""
import json
import os
import sys

import numpy as np
from scipy.ndimage import gaussian_filter, map_coordinates

X0, Z0, X1, Z1, S = 2130, -3000, 4600, 3500, 8


def lies(ordner, name, glatt):
    g = json.load(open(os.path.join(ordner, "berge.json")))[name]
    a = np.fromfile(os.path.join(ordner, name + "_h.raw"), "<f4").reshape(-1, round(-2 * g["x0"] / g["s"]) + 1)
    return g, gaussian_filter(a, glatt) if glatt else a


def main(ordner):
    z, x = np.meshgrid(np.arange(Z0, Z1 + 1, S), np.arange(X0, X1 + 1, S), indexing="ij")
    quer, tief = z + 745.0, 2790.0 - x  # Achsen des Berggeländes: x läuft entlang Welt z, z zeigt zur Stadt
    hoch = np.zeros(x.shape)
    for name, glatt, rand in (("weit", 0, 0), ("nah", 1.5, 24)):
        g, a = lies(ordner, name, glatt)
        i, k = (tief - g["z0"]) / g["s"], (quer - g["x0"]) / g["s"]
        h = map_coordinates(a, [i, k], order=1, mode="nearest")
        innen = np.minimum.reduce([i, a.shape[0] - 1 - i, k, a.shape[1] - 1 - k]) * g["s"]
        w = np.clip(innen / rand, 0, 1) if rand else 1.0
        hoch = hoch * (1 - w) + h * w
    np.savez_compressed(os.path.join(os.path.dirname(os.path.abspath(__file__)), "berghoehen.npz"), h=np.round(np.clip(hoch, 0, 1600) * 40).astype(np.uint16), x0=X0, z0=Z0, s=S)


main(sys.argv[1])
