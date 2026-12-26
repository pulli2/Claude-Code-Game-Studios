"""Zeichnet nahtlose Tapeten (eigene Arbeit): python tools/tapeten.py <assets/textures>. Kachel 2048 px, Muster hell auf dunkel, Farbe über die Tönung."""
import math
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

N, Q = 2048, 2
R = np.random.default_rng(3)


def leer():
    i = Image.new("L", (N * Q, N * Q), 0)
    return i, ImageDraw.Draw(i)


def versetzt(poly, d, f, cx, cy, sx=1.0, sy=1.0, rot=0.0):
    """Polygon an (cx, cy) in Pixeln, über die Kachelkanten hinweg wiederholt."""
    c, s = math.cos(rot), math.sin(rot)
    p = [(cx + (x * sx * c - y * sy * s), cy + (x * sx * s + y * sy * c)) for x, y in poly]
    for ox in (-N * Q, 0, N * Q):
        for oy in (-N * Q, 0, N * Q):
            d.polygon([(x + ox, y + oy) for x, y in p], fill=f)


def blatt(l, w, n=24, spitz=1.6):
    a = [(l * i / n, w * math.sin(math.pi * (i / n) ** .8) ** spitz) for i in range(n + 1)]
    return a + [(x, -y) for x, y in reversed(a)]


def damast():
    i, d = leer()
    S = N * Q / 2
    P = N * Q
    for m in range(4):                                        # Spitzovale um die Motive, aus zwei gegenläufigen Wellen
        for q in (-1, 1):
            X = lambda y: m * .5 * S + q * .25 * S * math.cos(math.tau * y / P)
            for t in range(0, P, 5):
                r = (7 + 5 * abs(math.sin(math.tau * t / P))) * Q
                for ox in (-P, 0, P):
                    d.ellipse([X(t) - r + ox, t - r, X(t) + r + ox, t + r], fill=215)
            for j in range(28):
                y = (j + .5) * P / 28
                w = math.atan2(1, -q * .25 * S * math.tau / P * math.sin(math.tau * y / P))
                for z in (-1, 1):
                    versetzt([(x * S, yy * S) for x, yy in blatt(.085, .020)], d, 235, X(y), y, rot=w + z * .85)
    for k in range(16):
        cx, cy = (k % 4 * .5 + .25 * (k // 4 % 2)) * S, (k // 4) * S / 2
        for q in (-1, 1):
            for a, l, w, y0 in ((-1.35, .40, .060, .02), (-.95, .36, .066, .02), (-.45, .30, .060, .03), (.25, .26, .050, .06), (.75, .24, .045, .12), (1.2, .22, .040, .18)):
                p = [(x * math.cos(a) - y * math.sin(a) + .10 * (x / l) ** 2 * l, x * math.sin(a) + y * math.cos(a) + y0) for x, y in blatt(l, w)]
                versetzt([(x * S * q * .50, y * S * .66) for x, y in p], d, 255, cx, cy)
                p = [(x * math.cos(a) - y * math.sin(a) + .10 * (x / l) ** 2 * l, x * math.sin(a) + y * math.cos(a) + y0) for x, y in blatt(l * .80, w * .16)]
                versetzt([(x * S * q * .50, y * S * .66) for x, y in p], d, 70, cx, cy)
        versetzt([(x * S, y * S) for x, y in [(-y, -x) for x, y in blatt(.34, .040)]], d, 255, cx, cy + .02 * S)
        versetzt([(x * S, y * S) for x, y in [(-y, x) for x, y in blatt(.28, .030)]], d, 255, cx, cy + .02 * S)
        for a in range(8):
            versetzt([(x * S, y * S) for x, y in blatt(.075, .020)], d, 60, cx, cy + .02 * S, rot=a * math.pi / 4)
    return i


def ranken():
    i, d = leer()
    P = N * Q
    for k in range(4):                                        # Stängel als Sinuslinien, Blätter und Blüten daran
        x0, ph = (k + .5) * P / 4, k * 1.7
        X = lambda y: x0 + .055 * P * math.sin(math.tau * y / P * 2 + ph)
        for y in range(0, P, 6):
            r = 5 * Q
            for ox in (0,):
                d.ellipse([X(y) - r, y - r, X(y) + r, y + r], fill=170)
        for j in range(18):
            y = (j + .3 * (k % 2)) * P / 18
            q = 1 if j % 2 else -1
            a = (-.6 if q > 0 else math.pi + .6) + .3 * math.sin(j * 2.1)
            versetzt([(x * P, yy * P) for x, yy in blatt(.052, .013)], d, 215 if j % 3 else 150, X(y), y, rot=a)
            if j % 3 == 1:
                cx, cy = X(y) + q * .058 * P, y - .035 * P
                for u in range(5):
                    versetzt([(x * P, yy * P) for x, yy in blatt(.026, .011, spitz=.8)], d, 255, cx, cy, rot=u * math.tau / 5 + j)
                r = .0065 * P
                for ox in (-P, 0, P):
                    for oy in (-P, 0, P):
                        d.ellipse([cx - r + ox, cy - r + oy, cx + r + ox, cy + r + oy], fill=90)
                versetzt([(0, -2 * Q), (0, 2 * Q), (1, 2 * Q), (1, -2 * Q)], d, 170, X(y), y, sx=math.hypot(cx - X(y), cy - y) * .6, rot=math.atan2(cy - y, cx - X(y)))
    return i


def deco():
    i, d = leer()
    n, P = 6, N * Q
    r0 = P / n / 1.0
    for z in range(-2, 2 * n + 3):                                # Fächer, von hinten nach vorn
        for s in range(-1, n + 1):
            cx, cy = (s + .5 * (z % 2)) * r0 + r0 / 2, (z + 1) * r0 / 2
            for a, f in ((.5, 255), (.485, 40), (.43, 255), (.42, 40), (.36, 200), (.35, 40), (.29, 255), (.28, 40), (.20, 200), (.19, 40), (.10, 255)):
                r = r0 * a
                d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=f)
            for q in range(1, 12):
                w = math.pi + q * math.pi / 12
                d.line([(cx + r0 * .20 * math.cos(w), cy + r0 * .20 * math.sin(w)), (cx + r0 * .28 * math.cos(w), cy + r0 * .28 * math.sin(w))], fill=170, width=3 * Q)
    return i


def streifen():
    i, d = leer()
    P = N * Q
    for k in range(8):
        x = k * P / 8
        d.rectangle([x, 0, x + P / 16, P], fill=255)
        for o in (.075, .1175):
            d.rectangle([x + P * o - 3 * Q, 0, x + P * o + 3 * Q, P], fill=200)
    return i


def speichern(out, name, maske, dunkel, hell, glanz):
    g = np.asarray(maske.resize((N, N), Image.LANCZOS), np.float32) / 255
    f = np.fft.rfft2(R.standard_normal((N, N)))
    ky, kx = np.fft.fftfreq(N)[:, None] * N, np.fft.rfftfreq(N)[None] * N
    k = np.hypot(kx, ky)
    papier = np.fft.irfft2(f * np.exp(-(k / 420) ** 2), (N, N))
    wolke = np.fft.irfft2(f * np.exp(-(k / 7) ** 2), (N, N))
    papier, wolke = papier / papier.std(), wolke / wolke.std()
    ton = (1 + .018 * papier + .006 * wolke)[..., None]
    diff = (np.array(dunkel) * (1 - g[..., None]) + np.array(hell) * g[..., None]) * ton
    hoch = np.asarray(Image.fromarray((g * 255).astype("uint8")).filter(ImageFilter.GaussianBlur(1.6)), np.float32) / 255 * 2.2 + papier * .28
    gx, gy = (np.roll(hoch, -1, 1) - np.roll(hoch, 1, 1)) / 2, (np.roll(hoch, -1, 0) - np.roll(hoch, 1, 0)) / 2
    v = np.dstack([-gx, gy, np.ones_like(gx)])
    v /= np.linalg.norm(v, axis=2, keepdims=True)
    rau = .86 - g * glanz + .02 * papier
    ziel = os.path.join(out, name)
    os.makedirs(ziel, exist_ok=True)
    s = lambda a, n: Image.fromarray((np.clip(a, 0, 1) * 255).astype("uint8")).save(f"{ziel}/{n}.jpg", quality=93)
    s(diff, "diff")
    s(v * .5 + .5, "nor")
    s(np.dstack([np.ones_like(rau), rau, np.zeros_like(rau)]), "arm")


o = sys.argv[1]
speichern(o, "tapete_damast", damast(), (.52, .52, .52), (.80, .80, .78), .38)
speichern(o, "tapete_ranken", ranken(), (.86, .85, .81), (.42, .50, .44), .05)
speichern(o, "tapete_deco", deco(), (.40, .41, .42), (.92, .84, .66), .45)
speichern(o, "tapete_streifen", streifen(), (.70, .70, .69), (.86, .86, .84), .15)
