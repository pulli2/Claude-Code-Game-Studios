"""Verblasste Wandreklamen für Brandwände: python tools/werbung.py assets/decals  (eigene Entwürfe, erfundene Marken)

Schreibt reklame_1.png bis reklame_3.png, 4096 x 2731 mit Deckung: die Farbe blättert stein- und schichtweise ab.
"""
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import texturen4k as tx  # noqa: E402

W, H = 4096, 2731
SCHRIFT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "blender", "schriften")


def schrift(name, g):
    return ImageFont.truetype(os.path.join(SCHRIFT, name), g)


def mitte(z, t, y, f, farbe, schatten=None, x=W // 2):
    b = z.textbbox((0, 0), t, font=f)
    p = (x - (b[2] + b[0]) / 2, y - (b[3] + b[1]) / 2)
    if schatten:
        for i in range(1, 26, 2):
            z.text((p[0] + i, p[1] + i), t, font=f, fill=schatten)
    z.text(p, t, font=f, fill=farbe)


def strahlen(z, cx, cy, n, r, farbe):
    for i in range(n):
        a, b = 2 * np.pi * i / n, 2 * np.pi * (i + .5) / n
        z.polygon([(cx, cy), (cx + r * np.cos(a), cy + r * np.sin(a)), (cx + r * np.cos(b), cy + r * np.sin(b))], fill=farbe)


def savon(gross, zier):
    b = Image.new("RGB", (W, H), (38, 70, 104))
    z = ImageDraw.Draw(b)
    strahlen(z, W * .5, H * .62, 28, 3600, (47, 84, 120))
    z.rectangle((70, 70, W - 70, H - 70), outline=(222, 206, 166), width=26)
    z.rectangle((125, 125, W - 125, H - 125), outline=(222, 206, 166), width=8)
    mitte(z, "SAVON", 520, schrift(gross, 560), (228, 212, 172), (20, 40, 64))
    mitte(z, "Dubois", 1240, schrift(zier, 980), (196, 62, 42), (20, 34, 52))
    mitte(z, "BLANC COMME NEIGE", 2010, schrift(gross, 330), (228, 212, 172))
    mitte(z, "USINE RUE DES TILLEULS", 2420, schrift(gross, 190), (206, 188, 148))
    return b


def chocolat(gross, zier):
    b = Image.new("RGB", (W, H), (206, 170, 98))
    z = ImageDraw.Draw(b)
    z.rectangle((0, 0, W, 640), fill=(110, 34, 28))
    z.rectangle((0, H - 420, W, H), fill=(110, 34, 28))
    mitte(z, "CHOCOLAT", 340, schrift(gross, 540), (232, 208, 150), (58, 16, 14))
    mitte(z, "Maréchal", 1330, schrift(zier, 900), (74, 34, 22), (228, 200, 138))
    mitte(z, "LE GOÛTER DES GOURMANDS", H - 205, schrift(gross, 250), (232, 208, 150))
    return b


def liqueur(gross, zier):
    b = Image.new("RGB", (W, H), (222, 208, 176))
    z = ImageDraw.Draw(b)
    z.ellipse((W * .5 - 1180, H * .47 - 1010, W * .5 + 1180, H * .47 + 1010), fill=(40, 84, 62))
    z.ellipse((W * .5 - 1090, H * .47 - 920, W * .5 + 1090, H * .47 + 920), outline=(222, 200, 140), width=20)
    mitte(z, "QUINQUINA", 760, schrift(gross, 380), (226, 204, 142))
    mitte(z, "Soleil", 1260, schrift(zier, 640), (212, 92, 40), (20, 42, 32))
    mitte(z, "TONIQUE", 1800, schrift(gross, 330), (226, 204, 142))
    mitte(z, "SE BOIT FRAIS À TOUTE HEURE", 2520, schrift(gross, 210), (90, 46, 32))
    return b


def main(ziel):
    namen = sorted(os.listdir(SCHRIFT))
    gross = next(n for n in namen if "Bebas" in n)
    zier = next(n for n in namen if any(k in n for k in ("Lobster", "Pacifico", "Abril", "Playfair")))
    for i, f in enumerate((savon, chocolat, liqueur), 1):
        rng = np.random.default_rng(60 + i)
        c = tx.linear(np.asarray(f(gross, zier), np.float32) / 255)
        fein, mittel, wolke = (tx.rauschen(rng, *q)[:H] for q in ((.0005, .004, .5), (.003, .05, 1.1), (.04, .5, 1.3)))
        lauf = tx.rauschen(rng, .002, .10, 1.0, sx=.2, sy=2.4)[:H]
        y, x = np.mgrid[0:H, 0:W].astype(np.float32)
        lage = y / (H / 67.0)                                  # Reklame 5 m hoch, Schichten 7,4 cm
        r = np.floor(lage)
        s = (x / (W / 28.8) + .5 * (r % 2))
        stein = rng.random((68, 60))[r.astype(int), np.floor(s).astype(int)].astype(np.float32)
        fuge = np.minimum(np.minimum(lage % 1, 1 - lage % 1) * 7.4, np.minimum(s % 1, 1 - s % 1) * 26)
        d = .74 + .16 * mittel + .15 * wolke + .10 * fein + .08 * lauf + (stein - .5) * .55
        a = tx.stufe(.30, .75, d) * (.72 + .28 * tx.stufe(.3, 1.0, fuge)) * .86
        g = c.mean(-1, keepdims=True)
        c = (c * .72 + g * .28) * (1 + .10 * wolke + .06 * mittel - .10 * np.maximum(lauf, 0))[..., None] * .92 + .02
        Image.fromarray((np.concatenate([tx.srgb(c), np.clip(a, 0, 1)[..., None]], -1) * 255 + .5).astype(np.uint8)).save(f"{ziel}/reklame_{i}.png")
        print("fertig", i)


if __name__ == "__main__":
    main(sys.argv[1])
