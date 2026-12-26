"""Macht aus den Rohbildern von tools/fernbacken.gd die Texturen der Fernhäuser: python fernfassaden.py <rohordner> <assets/textures>
Je Haus und Seite: farbe_NN.jpg (Farbe mit Verschattung, 1K) und form_NN.png (RG Normale, B Glas, A gestrichene Wand), dazu
dach_0..6.jpg für Biberschwanz, Schiefer, Bitumen, Brandwand, Stein, Zink, Pfanne. Reihenfolge wie HAUS in src/fernhaus.gd."""
import json
import os
import re
import sys

import numpy as np
from PIL import Image
from scipy import ndimage as nd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from texturen4k import importdatei

N = 1024
GAUBEN = {"wein": (2.0, 5.0, 8.0), "hotel": (1.8, 4.6, 7.4, 10.2), "brasserie": (2.2, 6.0, 9.8)}
F = np.float32


def lies(p):
    b = open(p, "rb").read()
    w, h = np.frombuffer(b[:8], "<u4")
    return np.frombuffer(b[8:], "<f2").reshape(h, w, 4).astype(F)


def srgb(c):
    c = np.clip(c, 0, 1)
    return np.where(c < .0031308, c * 12.92, 1.055 * np.power(c, 1 / 2.4) - .055)


def klein(a):
    """flächenrichtig auf N x N"""
    return np.stack([np.asarray(Image.fromarray(a[..., i]).resize((N, N), Image.BOX)) for i in range(a.shape[-1])], -1)


def rueckseite(roh, i, W, F_, top, hoch):
    """Die Häuser der Straße haben nur eine Vorderseite. Hofseite deshalb geschossweise aus einer der Nachbarhäuser."""
    n = ("gegen_0", "gegen_1", "gegen_2", "gegen_3", "gegen_4")[i % 5]
    a, b = lies(f"{roh}/{n}_1_0.raw"), lies(f"{roh}/{n}_1_1.raw")
    H, B = a.shape[:2]
    z = hoch * (1 - (np.arange(H) + .5) / H)
    zq = np.interp(z, list(F_) + [top, top + 3.05], [(0, 4.2, 7.6, 11.0)[min(k, 3)] for k in range(len(F_))] + [(4.2, 7.6, 11.0, 14.35)[min(len(F_) - 1, 3)], 17.4])
    zq = np.where(z >= top, 14.35 + (z - top), zq)
    for k in range(4, len(F_)):                                  # mehr als vier Geschosse: das oberste wiederholen
        m = (z >= F_[k - 1]) & (z < F_[k])
        zq[m] = 7.6 + (z[m] - F_[k - 1]) / (F_[k] - F_[k - 1]) * 3.4
    y = np.clip(((1 - zq / 17.4) * H).astype(int), 0, H - 1)
    teil = .5 if W < 8.2 else (.75 if W < 10.6 else 1.0)         # zwei, drei oder vier Fensterachsen
    x = (np.arange(B) * teil).astype(int)
    return a[y][:, x], b[y][:, x]


def main(roh, tex):
    ziel = os.path.join(tex, "fernhaus")
    os.makedirs(ziel, exist_ok=True)
    quelle = open(os.path.join(os.path.dirname(__file__), "../src/fernhaus.gd")).read()
    haus = re.findall(r'^\t"(\w+)": \{"W": ([\d.]+), "top": ([\d.]+), "hoch": ([\d.]+)', quelle, re.M)
    stock = {d["name"]: d for d in json.load(open(os.path.join(tex, "../haus/strasse.json")))}
    for i, (n, W, top, hoch) in enumerate(haus):
        for s in (0, 1):
            if s and n in stock:
                a, b = rueckseite(roh, i, float(W), stock[n]["F"], float(top), float(hoch))
            else:
                a, b = lies(f"{roh}/{n}_{s}_0.raw"), lies(f"{roh}/{n}_{s}_1.raw")
            if not s and n in stock:                               # Gauben der Straße haben im leichten Modell keine Scheiben
                a, b = a.copy(), b.copy()
                for g in GAUBEN.get(n, ()):
                    k, t = a.shape[1] / float(W), a.shape[0] / float(hoch)
                    for x0, x1 in ((g - .44, g - .03), (g + .03, g + .44)):
                        w_ = np.s_[int((float(hoch) - float(top) - 1.76) * t):int((float(hoch) - float(top) - .48) * t), int(x0 * k):int(x1 * k)]
                        a[w_][..., :3], b[w_][..., 1] = .35, 1.0
            da = b[..., 3] > .5
            h = (b[..., 0] / np.maximum(b[..., 3], 1e-3) - .5) / .02
            h = h if s == 0 else -12 - h                       # nach außen positiv, Fassadenebene 0
            glas, wand = np.clip(b[..., 1], 0, 1) * da, np.clip(b[..., 2], 0, 1) * da
            leer = nd.distance_transform_edt(~da, return_distances=False, return_indices=True)
            h = np.clip(h[tuple(leer)], -1.5, 8)
            alpha = a[..., 3:4]
            c = a[..., :3] / np.maximum(alpha, .02) * (alpha > .5)
            c = np.where((~da & (glas < .5))[..., None], c[tuple(leer)], c)
            raum = np.minimum(c, .8) * .20 + np.array([.006, .008, .010], F)  # Blick ins Zimmer: dunkler als die Fassade
            c = c * (1 - glas[..., None]) + raum * glas[..., None]
            px = float(hoch) / a.shape[0]
            ao = np.ones_like(h)
            for r, k in ((.10, .42), (.30, .40), (.9, .30)):
                ao -= k * np.clip((nd.gaussian_filter(h, r / px) - h) / r * 1.1, 0, 1)
            # Himmelslicht kommt von oben: Vorsprünge darüber dunkeln nach unten ab
            oben = np.maximum.reduce([np.roll(h, int(d / px), 0) - h - d * .9 for d in (.12, .25, .45, .8)])
            ao *= 1 - .38 * nd.gaussian_filter(np.clip(oben * 4, 0, 1), .04 / px)
            c = c * np.clip(ao, .16, 1)[..., None]
            glatt = nd.gaussian_filter(np.clip(h, -.5, 1.2), .012 / px)
            glatt -= nd.gaussian_filter(glatt, 1.2 / px)            # die Neigung des Mansarddachs steckt schon in der Geometrie
            gx = np.clip(np.gradient(glatt, px, axis=1), -1.6, 1.6)
            gy = np.clip(np.gradient(glatt, px, axis=0), -1.6, 1.6)
            l = 1 / np.sqrt(gx * gx + gy * gy + 1)
            form = np.stack([-gx * l * .5 + .5, gy * l * .5 + .5, glas, wand], -1)
            form[..., :2] = form[..., :2] * (1 - glas[..., None]) + .5 * glas[..., None]
            nr = i * 2 + s
            Image.fromarray((srgb(klein(c)) * 255 + .5).astype(np.uint8)).save(f"{ziel}/farbe_{nr:02d}.jpg", quality=94, subsampling=0)
            Image.fromarray((np.clip(klein(form.astype(F)), 0, 1) * 255 + .5).astype(np.uint8)).save(f"{ziel}/form_{nr:02d}.png")
            importdatei(f"{ziel}/farbe_{nr:02d}.jpg")
            importdatei(f"{ziel}/form_{nr:02d}.png")
        print("fertig", n, flush=True)
    for i, d in enumerate(("scan_dachziegel", "scan_schiefer", "bitumen", "scan_ziegel_brand", "scan_putz", "zink", "scan_dachziegel")):
        p = f"{tex}/{d}/diff.jpg"
        if os.path.exists(p):
            im = Image.open(p).convert("RGB").resize((N, N), Image.BOX)
        else:                                                      # Zinkblech mit Stehfalzen
            r = np.random.default_rng(i)
            q = sum(nd.gaussian_filter(r.standard_normal((N, N)), g, mode="wrap") * g * k for g, k in ((1, .5), (6, .8), (40, 1.2)))
            v = .36 * (1 + .16 * q)
            naht = np.zeros((N, N))
            naht[:, ::N // 4] = 1
            v = v * (1 - .45 * np.clip(nd.gaussian_filter(naht, 1.6, mode="wrap") * 4, 0, 1))
            im = Image.fromarray((srgb(np.stack([v, v * 1.0, v * 1.06], -1)) * 255).astype(np.uint8))
        im.save(f"{ziel}/dach_{i}.jpg", quality=94, subsampling=0)
        importdatei(f"{ziel}/dach_{i}.jpg")


if __name__ == "__main__":
    main(*sys.argv[1:3])
