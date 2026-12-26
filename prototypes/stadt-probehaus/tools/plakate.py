"""Plakate der Werbesäulen in Sunrock City. Aufruf: python plakate.py <schriftordner> <zielordner>      braucht Pillow und numpy"""
import sys, os
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
S, Z = sys.argv[1] + "/", sys.argv[2] + "/"
os.makedirs(Z, exist_ok=True)
W, H = 1024, 2048
F = lambda n, g: ImageFont.truetype(S + n, g)
BEBAS, MED, SEMI = "BebasNeue.ttf", "BarlowSemiCondensed-Medium.ttf", "BarlowSemiCondensed-SemiBold.ttf"


def verlauf(*stufen):
    y = np.linspace(0, 1, H)
    a = np.stack([np.interp(y, [s[0] for s in stufen], [s[1][k] for s in stufen]) for k in range(3)], 1)
    return Image.fromarray(np.repeat(a[:, None, :], W, 1).astype(np.uint8))


def text(d, y, t, f, farbe, x=W // 2, anker="mm"):
    d.text((x, y), t, font=f, fill=farbe, anchor=anker)


def skyline(d, y0, farbe, seed, hoch=420):
    r = np.random.default_rng(seed)
    x = -20
    while x < W:
        b, h = int(r.integers(50, 130)), int(r.integers(hoch // 4, hoch))
        d.rectangle([x, y0 - h, x + b, H], fill=farbe)
        if r.random() < .3:
            d.polygon([(x, y0 - h), (x + b // 2, y0 - h - 70), (x + b, y0 - h)], fill=farbe)
        x += b + int(r.integers(-6, 10))


def koernen(b, st=7):
    a = np.asarray(b, np.int16) + np.random.default_rng(1).integers(-st, st + 1, (H, W, 1), np.int16)
    return Image.fromarray(a.clip(0, 255).astype(np.uint8))


# 1 Jazz am Fluss
b = verlauf((0, (16, 20, 52)), (.45, (92, 40, 88)), (.68, (232, 110, 70)), (1, (255, 190, 96)))
d = ImageDraw.Draw(b)
d.ellipse([W // 2 - 260, 900, W // 2 + 260, 1420], fill=(255, 212, 128))
skyline(d, 1420, (36, 18, 44), 4)
for i in range(11):
    y = 1500 + i * 32
    d.rectangle([200 + i * 9, y, W - 200 - i * 9, y + 7], fill=(255, 176, 92))
text(d, 250, "JAZZ", F(BEBAS, 430), (255, 236, 206)); text(d, 545, "AM FLUSS", F(BEBAS, 250), (255, 176, 92))
text(d, 720, "Zwölf Nächte unter freiem Himmel", F(MED, 58), (255, 236, 206))
text(d, 1920, "SUNROCK CITY · UFERBÜHNE", F(SEMI, 62), (255, 236, 206))
koernen(b).save(Z + "plakat_1.jpg", quality=92)
# 2 Museum für Gestaltung
b = Image.new("RGB", (W, H), (232, 224, 208)); d = ImageDraw.Draw(b)
for (x, y, r, f) in ((330, 760, 300, (206, 62, 42)), (700, 1000, 240, (28, 74, 110)), (420, 1240, 190, (238, 172, 52))):
    d.ellipse([x - r, y - r, x + r, y + r], fill=f)
d.rectangle([560, 520, 940, 700], fill=(24, 26, 30)); d.polygon([(90, 1500), (470, 1500), (280, 1160)], fill=(24, 26, 30))
d.line([(120, 480), (900, 1480)], fill=(24, 26, 30), width=10)
text(d, 190, "FORM & LICHT", F(BEBAS, 215), (24, 26, 30)); text(d, 340, "Hundert Jahre Stadtgestaltung", F(MED, 62), (24, 26, 30))
text(d, 1700, "STADTMUSEUM", F(BEBAS, 170), (206, 62, 42)); text(d, 1850, "Täglich 10 bis 20 Uhr, Eintritt frei am Sonntag", F(MED, 46), (24, 26, 30))
koernen(b, 4).save(Z + "plakat_2.jpg", quality=92)
# 3 Kaffee
b = verlauf((0, (18, 84, 82)), (1, (8, 44, 48))); d = ImageDraw.Draw(b)
d.rounded_rectangle([262, 900, 702, 1380], 90, fill=(244, 236, 218)); d.arc([640, 990, 860, 1250], -100, 100, fill=(244, 236, 218), width=44)
d.ellipse([262, 850, 702, 960], fill=(222, 210, 188)); d.ellipse([296, 868, 668, 944], fill=(74, 40, 22)); d.ellipse([190, 1380, 774, 1450], fill=(222, 210, 188))
dampf = Image.new("L", (W, H)); dd = ImageDraw.Draw(dampf)
for k in range(3):
    dd.line([(390 + k * 92 + 34 * np.sin(t / 38 + k), 820 - t) for t in range(0, 250, 5)], fill=150, width=26)
b.paste((244, 236, 218), mask=dampf.filter(ImageFilter.GaussianBlur(11))); d = ImageDraw.Draw(b)
text(d, 220, "GUTEN MORGEN", F(BEBAS, 205), (244, 236, 218)); text(d, 400, "SUNROCK", F(BEBAS, 260), (240, 170, 82))
text(d, 1620, "Rösterei Hafen 9", F(SEMI, 110), (244, 236, 218)); text(d, 1750, "Frisch gebrannt, zwei Straßen vom Platz", F(MED, 52), (200, 214, 204))
koernen(b, 5).save(Z + "plakat_3.jpg", quality=92)
# 4 Nachtlauf
b = verlauf((0, (6, 8, 20)), (.6, (18, 26, 66)), (1, (40, 30, 90))); d = ImageDraw.Draw(b)
skyline(d, 1350, (10, 13, 32), 9, 620); r = np.random.default_rng(2)
for _ in range(420):
    x, y = int(r.integers(0, W)), int(r.integers(900, 1640)); d.rectangle([x, y, x + 7, y + 11], fill=(250, 200, 110) if r.random() < .8 else (120, 210, 255))
schein = Image.new("RGB", (W, H)); sd = ImageDraw.Draw(schein)
for k, f in enumerate(((255, 60, 120), (255, 150, 60), (60, 220, 255))):
    sd.line([(x, 1640 + k * 46 + 70 * np.sin(x / 190 + k * .7)) for x in range(-20, W + 21, 8)], fill=f, width=16)
b = Image.fromarray(np.clip(np.asarray(b, np.int16) + np.asarray(schein.filter(ImageFilter.GaussianBlur(24)), np.int16) + np.asarray(schein, np.int16), 0, 255).astype(np.uint8)); d = ImageDraw.Draw(b)
text(d, 300, "NACHT", F(BEBAS, 440), (255, 255, 255)); text(d, 640, "LAUF", F(BEBAS, 440), (255, 60, 120)); text(d, 840, "10 Kilometer durch die Innenstadt", F(MED, 60), (210, 224, 255))
text(d, 1920, "START: SUNROCK PLAZA, 21 UHR", F(SEMI, 64), (255, 255, 255))
koernen(b, 4).save(Z + "plakat_4.jpg", quality=92)
