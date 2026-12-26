"""Glattes lackiertes Blech als PBR-Satz (eigene Arbeit, nur numpy): python3 blech.py assets/textures/eigen_blech
Farbe ist neutral grau und wird im Shader gefärbt; das Relief ist die leichte Orangenhaut von Industrielack mit flachen Beulen."""
import os
import sys

import numpy as np
from PIL import Image

N = 1024
rng = np.random.default_rng(23)


def rauschen(beta, f_min=1, f_max=N):
    """Kachelbares Rauschen mit Spektrum 1/f^beta, Streuung 1."""
    fy, fx = np.meshgrid(np.fft.fftfreq(N) * N, np.fft.fftfreq(N) * N, indexing='ij')
    f = np.hypot(fx, fy)
    a = np.fft.ifft2(np.fft.fft2(rng.standard_normal((N, N))) * np.where((f >= f_min) & (f <= f_max), 1 / np.maximum(f, 1) ** beta, 0)).real
    return a / a.std()


ziel = sys.argv[1]
os.makedirs(ziel, exist_ok=True)
wolke, haut = rauschen(1.8), rauschen(.6, 60, 260)
grau = 183 + 3.3 * wolke + 1.2 * haut
hoehe = haut * .55 + rauschen(2.2, 2, 30) * 2.0
nx = (np.roll(hoehe, 1, 1) - np.roll(hoehe, -1, 1)) * .16
ny = (np.roll(hoehe, -1, 0) - np.roll(hoehe, 1, 0)) * .16
n = np.dstack([nx, ny, np.ones_like(nx)])
n /= np.linalg.norm(n, axis=2, keepdims=True)
rauh = 117 + 13 * wolke + 7 * haut
b = lambda a: Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
b(np.dstack([grau] * 3)).save(ziel + '/diff.jpg', quality=93)
b(n * 127.5 + 127.5).save(ziel + '/nor.jpg', quality=95)
b(np.dstack([np.full((N, N), 254.), rauh, np.full((N, N), 254.)])).save(ziel + '/arm.jpg', quality=93)
