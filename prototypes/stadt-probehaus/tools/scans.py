"""Bereitet CC0-Fotoscans als 4K-Materialsätze auf: python -I tools/scans.py <ordner mit Downloads> assets/textures [name ...]

Quellen (alle CC0): ambientCG als entpackter Ordner x_<Id>, Poly Haven als <id>_Diffuse.jpg, _nor_gl.jpg, _arm.jpg, _DispPNG.png.
Je Satz entstehen diff.jpg, nor.jpg, arm.jpg (R Verdeckung, G Rauheit, B Metall); Mauern bekommen dazu form.png und stein.png
aus tools/mauerkarten.py. Scans im Format 2:1 werden zweimal übereinandergesetzt, damit jede Kachel quadratisch ist.
"""
import os
import sys

import numpy as np
from PIL import Image
from scipy import ndimage as nd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mauerkarten as mk  # noqa: E402

N = 4096
# Ziel: (Quelle, Ausgleich großer Flecken 0..1, Mauer (Lagen, halbe Fuge, kürzester Stein, Deutlichkeit, Gewicht der Farbe) oder None)
SAETZE = {
    "scan_ziegel_rot": ("Bricks101", .7, (0, 6, 85, .8, .5)),
    "scan_ziegel_gelb": ("Bricks105", .7, (0, 5, 75, .8, .4)),
    "scan_klinker": ("Bricks085", .7, (0, 6, 75, .8, .5)),
    "scan_ziegel_bunt": ("Bricks059", .6, (0, 8, 110, .8, .5)),
    "scan_ziegel_brand": ("Bricks094", .6, (0, 6, 75, .8, .4)),
    "scan_quader": ("Tiles143", .5, (6, 3, 200, 1.6, .9)),
    "scan_quader_hell": ("Tiles139", .5, (6, 3, 200, 1.2, .9)),
    "scan_kratzputz": ("plastered_wall_05", .9, None),
    "scan_putz": ("Plaster001", .8, None),
    "scan_beton": ("Concrete034", .5, None),
    "scan_marmor": ("Marble004", 0, None),
    "scan_marmor_dunkel": ("Marble006", 0, None),
    "scan_dachziegel": ("clay_roof_tiles_03", .5, None),
    "scan_schiefer": ("roof_slates_03", .6, None),
}
ENTFAERBEN = {"scan_quader_hell": .7}                        # heller Kalkstein statt Travertin
IMPORT = mk.IMPORT


def bild(pfad, art="RGB"):
    im = Image.open(pfad)
    if art == "I":                                            # 16-Bit-Höhen
        a = np.asarray(im).astype(np.float32)
        a = a[..., 0] if a.ndim == 3 else a
        im = Image.fromarray(a / max(a.max(), 1) * 255)
    else:
        im = im.convert(art)
    b, h = im.size
    if b == 2 * h:                                            # 2:1 -> quadratisch
        q = Image.new(im.mode, (b, b))
        q.paste(im, (0, 0))
        q.paste(im, (0, h))
        im = q
    return im


def quellen(ordner, q):
    if os.path.isdir(f"{ordner}/x_{q}"):
        p = f"{ordner}/x_{q}/{q}_4K-JPG_"
        ao = p + "AmbientOcclusion.jpg"
        return p + "Color.jpg", p + "NormalGL.jpg", (ao if os.path.exists(ao) else None, p + "Roughness.jpg"), p + "Displacement.jpg"
    return f"{ordner}/{q}_Diffuse.jpg", f"{ordner}/{q}_nor_gl.jpg", f"{ordner}/{q}_arm.jpg", f"{ordner}/{q}_DispPNG.png"


def ausgleichen(im, staerke):
    """Nimmt Flecken heraus, die größer als ein Achtel der Kachel sind; sie verraten sonst jede Wiederholung."""
    klein = np.asarray(im.resize((256, 256), Image.BOX)).astype(np.float32)
    weich = np.dstack([nd.gaussian_filter(klein[..., k], 22, mode="wrap") for k in range(3)])
    f = (weich.mean((0, 1)) / np.maximum(weich, 1)) ** staerke
    f = np.dstack([np.asarray(Image.fromarray(f[..., k]).resize(im.size, Image.BICUBIC)) for k in range(3)])
    return Image.fromarray(np.clip(np.asarray(im) * f, 0, 255).astype(np.uint8))


def satz(name, ordner, ziel):
    q, eben, mauer = SAETZE[name]
    farbe, normal, arm, hoehe = quellen(ordner, q)
    os.makedirs(f"{ziel}/{name}", exist_ok=True)
    gross = lambda im: im if im.size == (N, N) else im.resize((N, N), Image.LANCZOS)
    d = gross(bild(farbe))
    if eben:
        d = ausgleichen(d, eben)
    if name in ENTFAERBEN:
        d = Image.blend(d, d.convert("L").convert("RGB"), ENTFAERBEN[name])
    d.save(f"{ziel}/{name}/diff.jpg", quality=91)
    gross(bild(normal)).save(f"{ziel}/{name}/nor.jpg", quality=90, subsampling=0)
    if isinstance(arm, tuple):
        r = gross(bild(arm[1], "L"))
        a = gross(bild(arm[0], "L")) if arm[0] else Image.new("L", (N, N), 255)
        Image.merge("RGB", (a, r, Image.new("L", (N, N)))).save(f"{ziel}/{name}/arm.jpg", quality=88)
    else:
        gross(bild(arm)).save(f"{ziel}/{name}/arm.jpg", quality=88)
    for k in ("diff", "nor", "arm"):
        p = f"{ziel}/{name}/{k}.jpg.import"
        if not os.path.exists(p):
            open(p, "w").write(IMPORT.format(mode=2, mip="true"))
    if mauer:
        roh = f"{ordner}/hoehe"
        os.makedirs(roh, exist_ok=True)
        bild(hoehe, "I").resize((2048, 2048), Image.BOX).convert("L").save(f"{roh}/{name}.png")
        mk.WERTE[name] = mauer
        mk.karten(name, roh, ziel)
    print(name, [round(x) for x in np.asarray(d.resize((64, 64), Image.BOX)).mean((0, 1))])


if __name__ == "__main__":
    for n in sys.argv[3:] or SAETZE:
        satz(n, sys.argv[1], sys.argv[2])
