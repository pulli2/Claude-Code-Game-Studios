"""Zerlegt Mauertexturen in einzelne Steine: python tools/mauerkarten.py <ordner mit Höhenkarten> assets/textures

Quelle sind die Displacement-Karten derselben Poly-Haven-Texturen (<name>.png, 2K). Je Textur entstehen
  form.png   R Höhe (0,5 = mittlere Steinfläche), G Abstand zur Steinkante (0,5 = Kante, +-24 Bildpunkte), B Fuge
  stein.png  R, G Zufallszahlen je Stein; reicht unter die Fugen, ohne Zwischenwerte lesen (nearest)
             B Stein beginnt in der Nachbarkachel: +128 links, +64 darüber
Der Shader src/shaders/mauer.gdshader altert damit jeden Stein für sich. Braucht numpy, scipy, Pillow.
"""
import sys

import numpy as np
from PIL import Image
from scipy import ndimage as nd

# Name: (Lagen je Textur, halbe Fuge in Bildpunkten, kürzester Stein, Deutlichkeit der Stoßfugen, Gewicht der Farbe)
WERTE = {"red_brick": (0, 9, 150, .95, 0), "yellow_brick": (0, 7, 90, .8, .7), "red_brick_03": (0, 13, 170, .95, 0),
         "mixed_brick_wall": (0, 8, 110, .8, .8), "sandstone_blocks_08": (5, 4, 180, 1.2, 0)}
IMPORT = """[remap]

importer="texture"
type="CompressedTexture2D"

[params]

compress/mode={mode}
compress/high_quality=true
mipmaps/generate={mip}
process/fix_alpha_border=false
detect_3d/compress_to=0
"""


def pfad(K, mitte, spiel=16):
    """Waagerechter Weg höchster Fugigkeit um Zeile mitte, an den Seiten nahtlos (dynamische Programmierung)."""
    n = K.shape[1]
    z = (np.arange(mitte - spiel, mitte + spiel + 1)) % K.shape[0]
    B = np.concatenate([K[z]] * 2, axis=1)                    # zwei Umläufe, der zweite schließt an den ersten an
    C, V = np.empty_like(B), np.zeros(B.shape, np.int8)
    C[:, 0] = B[:, 0]
    for x in range(1, 2 * n):
        c = np.pad(C[:, x - 1], 1, constant_values=-1e9)
        w = np.stack([c[:-2] - .15, c[1:-1], c[2:] - .15])
        V[:, x] = w.argmax(0) - 1
        C[:, x] = B[:, x] + w.max(0)
    j, out = int(C[:, -1].argmax()), np.empty(2 * n)
    for x in range(2 * n - 1, -1, -1):
        out[x] = j
        j += V[j, x]
    g = out[n // 2:n // 2 + n]
    g = np.roll(g, n // 2) - spiel + mitte
    return nd.gaussian_filter1d(g, 3, mode="wrap")


def gipfel(p, abstand, hoehe):
    """Höchste Stellen eines Ringprofils mit Mindestabstand."""
    aus, q = [], p.copy()
    x = np.arange(len(p))
    while q.max() > hoehe:
        i = int(q.argmax())
        aus.append(i)
        d = np.abs(x - i)
        q[np.minimum(d, len(p) - d) < abstand] = -9
    return sorted(aus)


def karten(name, quelle, ziel, bild=None):
    lagen, halb, kurz, deutlich, farbe = WERTE[name]
    h = np.asarray(Image.open(f"{quelle}/{name}.png")).astype(np.float32)
    h = h[..., 0] if h.ndim == 3 else h
    N = h.shape[0]
    h = nd.gaussian_filter(h, 1.2, mode="wrap")
    fern = h - nd.gaussian_filter(h, 60, mode="wrap")
    fern /= fern.std()
    M = nd.gaussian_filter(h, halb * 4, mode="wrap") - nd.gaussian_filter(h, halb * .5, mode="wrap")
    M /= M.std()
    if farbe:                                                 # Fugenmörtel ist auch an seiner Farbe zu erkennen
        d = np.asarray(Image.open(f"{bild or ziel}/{name}/diff.jpg").convert("RGB").resize((N, N))).astype(np.float32) / 255
        d = np.dstack([nd.gaussian_filter(d[..., k], halb * .4, mode="wrap") for k in range(3)])
        ref = np.median(d[M > 1.2], axis=0)
        a = np.linalg.norm(d - ref, axis=2)
        F = nd.gaussian_filter(a, halb * 4, mode="wrap") - a
        M = M * (1 - farbe) + F / F.std() * farbe
    M = np.clip(M, -2, 2.5)
    # Lagerfugen: Lagenhöhe aus der Autokorrelation des Zeilenprofils
    z = nd.gaussian_filter1d(M.mean(1), halb * .6, mode="wrap")
    f = np.abs(np.fft.rfft(z - z.mean()))
    f[:4] = 0
    lagen = lagen or int(f[:60].argmax())
    zeilen = gipfel(z, N / lagen * .62, z.mean() + z.std() * .2)
    wege = sorted((pfad(M, j) for j in zeilen), key=lambda w: w.mean())
    Y, X = np.mgrid[0:N, 0:N].astype(np.float32)
    ident, dist, naht, nr = np.zeros((N, N), np.int32), np.zeros((N, N), np.float32), np.zeros((N, N), np.uint8), 0
    for a, w0 in enumerate(wege):
        w1 = wege[(a + 1) % len(wege)] + (N if a == len(wege) - 1 else 0)
        t = np.linspace(.22, .78, 24)[:, None]
        yy = (w0 * (1 - t) + w1 * t)
        band = nd.map_coordinates(M, [yy % N, np.broadcast_to(np.arange(N), yy.shape)], order=1, mode="wrap")
        sp = nd.gaussian_filter1d(band, halb * .5, axis=1, mode="wrap").mean(0)
        st = gipfel(sp, kurz * .8, sp.mean() + sp.std() * deutlich) or [0]
        for y0 in (0, -N):                                    # die letzte Lage läuft über den Bildrand
            drin = (Y >= w0 + y0) & (Y < w1 + y0)
            if not drin.any():
                continue
            ys, xs = np.nonzero(drin)
            lo, hi = np.minimum(ys - w0[xs] - y0, w1[xs] + y0 - ys), np.array(st)
            i = np.searchsorted(hi, xs, side="right") - 1
            links = np.where(i < 0, xs - hi[-1] + N, xs - hi[i])
            j = i + 1
            rechts = np.where(j >= len(hi), hi[0] + N - xs, hi[np.minimum(j, len(hi) - 1)] - xs)
            quer = np.minimum(links, rechts)
            r = halb * 1.6                                    # gerundete Ecken
            d = np.where((lo < halb + r) & (quer < halb + r), r - np.hypot(halb + r - lo, halb + r - quer), np.minimum(lo, quer) - halb)
            dist[ys, xs] = d
            ident[ys, xs] = nr + 1 + i % len(hi)
            naht[ys, xs] = 128 * (i < 0) + 64 * (y0 < 0)
        nr += len(st)
    dist += np.clip(nd.gaussian_filter(fern, 2, mode="wrap") - np.median(fern), -1.2, .6) * halb * .35 # wahre Kante aus der Höhe
    r = np.random.default_rng(7).integers(0, 256, (nr + 1, 2), dtype=np.uint8)
    R = np.clip(.5 + (fern - np.median(fern)) / 8, 0, 1)
    form = np.dstack([R, np.clip(.5 + dist / 48, 0, 1), np.clip(.5 - dist / (halb * .8), 0, 1)])
    Image.fromarray((form * 255 + .5).astype(np.uint8)).save(f"{ziel}/{name}/form.png")
    Image.fromarray(np.dstack([r[ident], naht])).save(f"{ziel}/{name}/stein.png")
    open(f"{ziel}/{name}/form.png.import", "w").write(IMPORT.format(mode=2, mip="true"))
    open(f"{ziel}/{name}/stein.png.import", "w").write(IMPORT.format(mode=0, mip="false"))
    print(name, len(wege), "Lagen,", nr, "Steine, Fugenanteil", round(float((dist < 0).mean()), 2))


if __name__ == "__main__":
    for t in sys.argv[3:] or WERTE:
        karten(t, sys.argv[1], sys.argv[2])
