"""Ölgemälde 7 bis 20 für die Obergeschosse: Ausschnitte aus Poly-Haven-Panoramen (CC0), mit Pinselstrichen nachgemalt.
Aufruf: python3 tools/gemaelde.py <ordner mit den Panoramen *.jpg> <zielordner>
Panoramen: https://dl.polyhaven.org/file/ph-assets/HDRIs/extra/Tonemapped%20JPG/<name>.jpg"""
import sys, math, random
from multiprocessing import Pool
import numpy as np
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter
Image.MAX_IMAGE_PIXELS = None
QUELLE, ZIEL = sys.argv[1:3]

# Nummer: Panorama, Blickrichtung 0…1, Neigung in Grad, Bildwinkel in Grad, Breite, Höhe, Sättigung
MOTIVE = {
    7: ("alps_field", .37, 9, 62, 1800, 1300, 1.25), 8: ("autumn_park", .76, 6, 52, 1800, 1320, 1.25),
    9: ("autumn_forest_04", .60, 7, 50, 1400, 1760, 1.2), 10: ("belfast_sunset", .60, 6, 62, 1800, 1260, 1.35),
    11: ("bell_park_pier", .245, -5, 78, 1800, 1320, 1.25), 12: ("chinese_garden", .385, 7, 50, 1800, 1320, 1.15),
    13: ("chinese_garden", .595, -4, 44, 1400, 1760, 1.15), 14: ("fish_hoek_beach", .475, 3, 58, 1800, 1300, 1.5),
    15: ("flower_road", .67, 2, 66, 1800, 1300, 1.15), 16: ("lake_pier", .62, 10, 56, 1800, 1280, 1.3),
    17: ("venice_sunrise", .165, 14, 50, 1400, 1760, 1.2), 18: ("venice_sunrise", .625, 5, 46, 1800, 1300, 1.15),
    19: ("greenwich_park", .24, 7, 62, 1800, 1320, 1.25), 20: ("bell_park_pier", .66, 5, 60, 1800, 1260, 1.35),
}


def ausschnitt(name, u, neigung, winkel, w, h):
    """Perspektivischer Blick in ein Panorama."""
    im = Image.open(f"{QUELLE}/{name}.jpg")
    im.draft("RGB", (6000, 3000))
    a = np.asarray(im.convert("RGB"))
    H, W = a.shape[:2]
    f = w / 2 / math.tan(math.radians(winkel) / 2)
    x, y = np.meshgrid(np.arange(w, dtype=np.float32) - w / 2, h / 2 - np.arange(h, dtype=np.float32))
    p = math.radians(neigung)
    yy, zz = y * math.cos(p) + f * math.sin(p), f * math.cos(p) - y * math.sin(p)
    lon, lat = np.arctan2(x, zz), np.arctan2(yy, np.hypot(x, zz))
    px = ((u + lon / (2 * math.pi)) % 1 * W).astype(np.int32) % W
    py = ((.5 - lat / math.pi) * H).astype(np.int32).clip(0, H - 1)
    return Image.fromarray(a[py, px])


def malen(nr):
    name, u, neigung, winkel, w, h, satt = MOTIVE[nr]
    im = ausschnitt(name, u, neigung, winkel, w, h)
    im = ImageEnhance.Contrast(ImageEnhance.Color(im).enhance(satt)).enhance(1.08)
    im = Image.blend(im, Image.new("RGB", im.size, (226, 178, 112)), .10)  # warmer Firnis
    grau = np.asarray(im.convert("L").filter(ImageFilter.GaussianBlur(7)), np.float32)
    gy, gx = np.gradient(grau)
    fein = np.asarray(im.convert("L").filter(ImageFilter.GaussianBlur(2)), np.float32)
    detail = np.hypot(*np.gradient(fein))
    r = random.Random(nr)
    c = Image.new("RGB", (w, h), (150, 118, 84))
    d = ImageDraw.Draw(c)
    for laenge, breite, n, weich, ab in ((120, 44, 3500, 12, 0), (64, 20, 14000, 6, 0), (34, 10, 30000, 3, 1.0), (18, 5, 60000, 1, 3.2)):
        a = np.asarray(im.filter(ImageFilter.GaussianBlur(weich)))
        for _ in range(n):
            x, y = r.randrange(w), r.randrange(h)
            if detail[y, x] < ab:
                continue
            stark = abs(gx[y, x]) + abs(gy[y, x])
            t = math.atan2(gx[y, x], -gy[y, x]) + r.gauss(0, .22) if stark > .35 else r.gauss(.15, .35)
            k = r.uniform(-9, 9)
            q = [v + k + r.uniform(-4, 4) for v in a[y, x].tolist()]
            m = laenge * r.uniform(.6, 1.2)
            co, si = math.cos(t), math.sin(t)
            for s in range(-3, 4):  # einzelne Borsten mit hellem und dunklem Rand
                f = s * 2.4 + r.uniform(-4, 4)
                e = tuple(int(max(0, min(255, v + f))) for v in q)
                ox, oy = -si * s * breite / 7, co * s * breite / 7
                v0, v1 = r.uniform(.40, .52) * m, r.uniform(.40, .52) * m
                d.line([x - co * v0 + ox, y - si * v0 + oy, x + co * v1 + ox, y + si * v1 + oy], fill=e, width=max(2, breite // 5))
    b = np.asarray(c, np.int16)
    yy, xx = np.mgrid[0:h, 0:w]
    leinwand = (((xx // 2 + yy // 2) % 2) * 5 - 2).astype(np.int16)[..., None]
    Image.fromarray((b + leinwand).clip(0, 255).astype(np.uint8)).save(f"{ZIEL}/gemaelde_{nr}.jpg", quality=90)


if __name__ == "__main__":
    with Pool(3) as p:
        p.map(malen, MOTIVE, 1)
