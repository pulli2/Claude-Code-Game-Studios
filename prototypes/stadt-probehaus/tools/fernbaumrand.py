"""Zieht die Blattfarbe der Bildtafeln über den Rand hinaus, damit Mipmaps keine dunklen Säume zeigen.  python fernbaumrand.py ordner"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy.ndimage import distance_transform_edt

for d in sorted(Path(sys.argv[1]).glob("*.png")):
    b = np.array(Image.open(d).convert("RGBA")).astype(float)
    a = b[:, :, 3]
    rgb = b[:, :, :3] / np.maximum(a, 1)[:, :, None] * 255 if len(sys.argv) > 2 else b[:, :, :3]
    i = distance_transform_edt(a < 200, return_distances=False, return_indices=True)
    rgb = np.clip(rgb, 0, 255)[tuple(i)]
    Image.fromarray(np.dstack([rgb, a]).round().astype(np.uint8)).save(d)
    print(d.name, rgb[a > 200].mean(0).round(), (a > 128).mean().round(2))
