"""Höhen des Landes unter dem Straßennetz: python landhoehen.py <land.raw> <grundhoehen_2m.npz> <ausgabe von berge_gelaende.py>
land.raw: Stadt, Küste und Randhügel aus src/kueste.gd, 5-m-Raster ab Welt (-760, -3400), 593 x 1361 Werte (float32).
grundhoehen_2m.npz: fertige Höhen des Terrain3D-Geländes (tools/terrain3d_daten.py). Weit dahinter reicht weit_h.raw mit 8 m.
Schreibt landhoehen.npz mit den drei Feldern in Weltmetern, Zeilen entlang z, Spalten entlang x."""
import json
import os
import sys

import numpy as np
from scipy.ndimage import map_coordinates

ganz = lambda h: np.round((h + 20) * 40).astype(np.uint16)
land = np.fromfile(sys.argv[1], "<f4").reshape(1361, 593)
b = np.load(sys.argv[2])
g = json.load(open(os.path.join(sys.argv[3], "berge.json")))["weit"]
a = np.fromfile(os.path.join(sys.argv[3], "weit_h.raw"), "<f4").reshape(-1, round(-2 * g["x0"] / g["s"]) + 1)
z, x = np.meshgrid(np.arange(-3400, 3401, 16), np.arange(2560, 4601, 16), indexing="ij")
fern = map_coordinates(a, [(2790.0 - x - g["z0"]) / g["s"], (z + 745.0 - g["x0"]) / g["s"]], order=1, mode="nearest") - .1
np.savez_compressed(os.path.join(os.path.dirname(os.path.abspath(__file__)), "landhoehen.npz"),
                    stadt=ganz(land), stadt_lage=[-760, -3400, 5], berg=ganz(b["hoehe"]), berg_lage=[float(b["x0"]), float(b["z0"]), float(b["raster"])], fern=ganz(np.clip(fern, -5, 1600)), fern_lage=[2560, -3400, 16])
