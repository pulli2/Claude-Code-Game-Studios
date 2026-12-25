"""Texturen für Flugzeughaut: Blechstöße, Nietreihen, leichte Verwerfungen und Laufspuren. Eine Kachel = 4 x 4 m.
Aufruf: python tools/flughaut.py"""
import os

import numpy as np
from PIL import Image, ImageFilter

N = 4096
rng = np.random.default_rng(7)


def noise(cells, seed):
    """Nahtloses weiches Rauschen 0..1."""
    a = np.random.default_rng(seed).random((cells, cells)).astype("f")
    a = np.tile(a, (3, 3))
    im = Image.fromarray((a * 255).astype("u1")).resize((N * 3 // 2, N * 3 // 2), Image.BICUBIC)
    k = N // 2
    im = im.crop((k, k, k + k, k + k)).resize((N, N), Image.BICUBIC)
    return np.asarray(im, "f") / 255


h = np.zeros((N, N), "f")                                               # Höhe in Pixeln Relief
px = N / 4.0
S = N / 2048                                                            # Strichbreiten je Auflösung
yy, xx = np.mgrid[0:N, 0:N].astype("f")


TAU_ = 2 * np.pi


def seam(d, w):
    return np.exp(-(d / w) ** 2)


rows = [0, 1.0, 2.0, 3.0]
for i, r in enumerate(rows):
    y = r * px
    d = np.minimum(np.abs(yy - y), N - np.abs(yy - y))
    h -= 1.5 * seam(d, 1.25 * S)
    for off in (9 * S, 17 * S):                                                 # Nietreihen am Längsstoß
        for s in (-1, 1):
            u = (xx % (13 * S)) - 6.5 * S
            v = ((yy - y - s * off + N / 2) % N) - N / 2
            h += .55 * np.exp(-(u * u + v * v) / (2.6 * S * S))
    for x in (0.0, 2.0):
        x = (x + (1.0 if i % 2 else 0.0)) * px
        inb = ((yy - y) % N) < px
        d = np.minimum(np.abs(xx - x), N - np.abs(xx - x))
        h -= 1.5 * seam(d, 1.25 * S) * inb
        for s in (-1, 1):
            u = ((xx - x - s * 9 * S + N / 2) % N) - N / 2
            v = (yy % (13 * S)) - 6.5 * S
            h += .55 * np.exp(-(u * u + v * v) / (2.6 * S * S)) * inb
# Wartungsklappen mit Schnellverschlüssen, Verstärkungsbleche und Nietfelder der Spanten
stain = np.zeros((N, N), "f")
tone = np.ones((N, N), "f")
def box(cx, cy, w, k, r=.03):
    X = np.abs((xx / px - cx + 2) % 4 - 2) - w / 2 + r
    Y = np.abs((yy / px - cy + 2) % 4 - 2) - k / 2 + r
    return (np.hypot(np.maximum(X, 0), np.maximum(Y, 0)) + np.minimum(np.maximum(X, Y), 0) - r) * px
for cx, cy, w, k, kind in ((.45, .52, .42, .30, 0), (1.52, 1.45, .26, .26, 0), (2.7, .42, .20, .34, 0), (3.35, 2.46, .52, .24, 0), (.9, 2.55, .16, .16, 0), (2.25, 3.5, .34, .34, 0), (3.6, 1.2, .14, .22, 0), (1.2, 3.42, .60, .20, 0), (2.9, 1.62, .55, .42, 1), (.35, 1.6, .38, .5, 1), (1.75, 2.45, .3, .42, 1)):
    d = box(cx, cy, w, k)
    if kind == 0:
        h -= 1.9 * seam(d, 1.4 * S)
        tone *= 1 + .035 * (d < 0)
        for a in (-1, 1):
            for b_ in (-1, 0, 1):
                u = ((xx / px - cx - a * (w / 2 - .025) + 2) % 4 - 2) * px
                v = ((yy / px - cy - b_ * (k / 2 - .03) + 2) % 4 - 2) * px
                q = np.hypot(u, v)
                h += .9 * (np.exp(-((q - 5 * S) / (1.1 * S)) ** 2) - np.exp(-(np.minimum(np.abs(u), 99) / S) ** 2) * (q < 4 * S))
        below = ((yy / px - cy - k / 2) % 4)
        near = np.abs((xx / px - cx + 2) % 4 - 2) < w / 2
        stain += near * np.exp(-below * 2.6) * (below < 1.6)
    else:
        h += .8 / (1 + np.exp(np.clip(d / (.7 * S), -30, 30)))
        ring = np.abs(d + 8 * S) < 1.6 * S
        h += .6 * ring * (np.sin(xx * TAU_ / (11 * S)) > .2) * (np.sin(yy * TAU_ / (11 * S)) > -2)
for c_ in np.arange(0, 4, .5):                                          # Spantnieten alle 50 cm
    u = ((xx - c_ * px + N / 2) % N) - N / 2
    v = (yy % (17 * S)) - 8.5 * S
    h += .32 * np.exp(-(u * u + v * v) / (2.4 * S * S))
sheet = np.random.default_rng(12).random((4, 4))
band = (yy // px).astype(int) % 4
tone *= .965 + .055 * sheet[band, (((xx / px + (band % 2)) // 2) % 2).astype(int)]
wav = noise(9, 1) * 6.4 + noise(17, 2) * 2.4                            # Verwerfungen der Blechfelder
H = h + wav
gx = (np.roll(H, -1, 1) - np.roll(H, 1, 1)) / 2
gy = (np.roll(H, -1, 0) - np.roll(H, 1, 0)) / 2
n = np.stack([-gx * .62, gy * .62, np.ones_like(H)], 2)
n /= np.linalg.norm(n, axis=2)[..., None]
out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../assets/textures/flug_haut")
os.makedirs(out, exist_ok=True)
Image.fromarray(((n * .5 + .5) * 255).round().astype("u1")).save(f"{out}/nor.jpg", quality=95)
line = np.clip(-h, 0, 1)
dirt = np.asarray(Image.fromarray((line * 255).astype("u1")).filter(ImageFilter.GaussianBlur(5 * S)), "f") / 255
streak = np.asarray(Image.fromarray((np.random.default_rng(9).random((8, N // 8)) * 255).astype('u1')).resize((N, N), Image.BICUBIC), 'f') / 255
c = (1 - .40 * line - .30 * dirt - .05 * noise(23, 3) - .03 * noise(64, 4) - .10 * np.clip(stain, 0, 1) * streak) * tone
Image.fromarray((np.repeat(np.clip(c, 0, 1)[..., None], 3, 2) * 255).astype("u1")).save(f"{out}/diff.jpg", quality=93)
ro = np.clip(.72 + .28 * noise(13, 5) * .7 + .10 * noise(90, 6) + .3 * line, 0, 1)
arm = np.stack([1 - .35 * line, ro, np.zeros_like(ro)], 2)
Image.fromarray((arm * 255).astype("u1")).save(f"{out}/arm.jpg", quality=92)
