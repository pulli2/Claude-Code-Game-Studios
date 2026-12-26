"""Kachelbare Gebrauchsspuren für militaer.gdshader (eigene Arbeit, rechnet nur mit numpy).
Rot: große Wolken (gleichverteilt), Grün: feine Platzer (gleichverteilt), Blau: Kratzer.
Aufruf: python3 abnutzung.py <zielordner>"""
import sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

N = 1024
rng = np.random.default_rng(417)


def rauschen(beta, f_min=1, f_max=N):
    """Kachelbares Rauschen mit Spektrum 1/f^beta."""
    fy, fx = np.meshgrid(np.fft.fftfreq(N) * N, np.fft.fftfreq(N) * N, indexing='ij')
    f = np.hypot(fx, fy)
    amp = np.where((f >= f_min) & (f <= f_max), 1 / np.maximum(f, 1) ** beta, 0)
    return np.fft.ifft2(np.fft.fft2(rng.standard_normal((N, N))) * amp).real


def rang(a):
    r = np.empty(a.size)
    r[np.argsort(a, axis=None)] = np.linspace(0, 1, a.size)
    return r.reshape(a.shape)


wolken = rang(rauschen(1.7))
platzer = rang(rang(rauschen(1.5, 6)) + .35 * rang(rauschen(.9, 60, 300)))
im = Image.new('L', (N * 2, N * 2), 0)
z = ImageDraw.Draw(im)
for _ in range(420):
    x, y = rng.uniform(0, N * 2, 2)
    w = rng.normal(0, .5) + (np.pi / 2 if rng.random() < .3 else 0)
    l = rng.gamma(2., 45)
    for dx in (-2 * N, 0, 2 * N):
        for dy in (-2 * N, 0, 2 * N):
            z.line([(x + dx, y + dy), (x + dx + l * np.cos(w), y + dy + l * np.sin(w))], fill=int(rng.uniform(60, 255)), width=int(rng.integers(2, 5)))
kratzer = np.asarray(im.resize((N, N), Image.LANCZOS)) / 255.
Image.fromarray((np.dstack([wolken, platzer, kratzer]) * 255).astype(np.uint8)).save(sys.argv[1] + '/abnutzung.png')
