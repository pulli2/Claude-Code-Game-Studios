"""Wandbilder für Schule und Kindergarten: Weltkarte, Globus (Natural Earth, gemeinfrei), Tafelbilder, Buchstabentafel, Einmaleins, Kinderbilder.
Aufruf: python tools/bilder_schule.py <ne_110m_admin_0_countries.geojson> assets/bilder/"""
import json
import math
import os
import random
import sys

from PIL import Image, ImageDraw, ImageFilter, ImageFont

GEO, O = sys.argv[1], sys.argv[2]
F = lambda n, s: ImageFont.truetype(os.path.join("blender/schriften", n + ".ttf"), s)
PAL = [(214, 178, 108), (176, 196, 128), (222, 150, 116), (196, 164, 190), (232, 206, 130), (150, 184, 170), (218, 170, 150)]


def world(w, h, sea, line, label=True, pad=0):
    k = 2
    c = Image.new("RGB", (w * k, h * k), sea)
    d = ImageDraw.Draw(c)
    W, H = (w - 2 * pad) * k, (h - 2 * pad) * k
    to = lambda p: (pad * k + (p[0] + 180) / 360 * W, pad * k + (90 - p[1]) / 180 * H)
    grid = tuple(max(0, v - 18) for v in sea)
    for a in range(-180, 181, 30):
        d.line([to((a, -90)), to((a, 90))], fill=grid, width=2)
    for a in range(-90, 91, 30):
        d.line([to((-180, a)), to((180, a))], fill=grid, width=2)
    for i, f in enumerate(json.load(open(GEO))["features"]):
        g = f["geometry"]
        col = (240, 238, 230) if f["properties"].get("NAME") == "Antarctica" else PAL[int(f["properties"].get("MAPCOLOR7", i)) % 7]
        for poly in [g["coordinates"]] if g["type"] == "Polygon" else g["coordinates"]:
            pts = [to(p) for p in poly[0]]
            d.polygon(pts, fill=col)
            d.line(pts + pts[:1], fill=line, width=3)
    return c.resize((w, h), Image.LANCZOS), pad


def aged(im, seed, amount=9):
    r = random.Random(seed)
    n = Image.effect_noise(im.size, amount * 2).filter(ImageFilter.GaussianBlur(1.2)).convert("RGB")
    im = Image.blend(im, n, .06)
    v = Image.new("L", (32, 32), 0)
    for y in range(32):
        for x in range(32):
            v.putpixel((x, y), int(min(255, 46 * max(abs(x - 15.5), abs(y - 15.5)) ** 3 / 15.5 ** 3 + r.random() * 8)))
    return Image.composite(Image.new("RGB", im.size, (150, 118, 72)), im, v.resize(im.size, Image.BICUBIC))


# Schulwandkarte und Globus
im, _ = world(1840, 960, (176, 206, 214), (96, 78, 62), pad=30)
card = Image.new("RGB", (1920, 1160), (236, 226, 200))
card.paste(im, (40, 140))
d = ImageDraw.Draw(card)
d.rectangle([38, 138, 1881, 1101], outline=(70, 56, 44), width=5)
d.text((960, 72), "LE MONDE", font=F("Playfair", 92), fill=(60, 46, 38), anchor="mm")
aged(card, 1).save(O + "karte.jpg", quality=90)
world(2048, 1024, (74, 128, 164), (92, 74, 58))[0].save(O + "globus.jpg", quality=90)


# Tafelbilder
def board(seed):
    r = random.Random(seed)
    c = Image.new("RGB", (1800, 600), (30, 58, 46))
    w = Image.new("L", (1800, 600), 0)
    d = ImageDraw.Draw(w)
    for i in range(46):
        x, y, l = r.randrange(1800), r.randrange(600), r.randrange(180, 620)
        d.line([(x, y), (x + l, y + r.randrange(-60, 60))], fill=r.randrange(8, 22), width=r.randrange(30, 80))
    c.paste((190, 204, 196), (0, 0), w.filter(ImageFilter.GaussianBlur(16)))
    return c, r


def chalk(c, r, draw):
    m = Image.new("L", c.size, 0)
    draw(ImageDraw.Draw(m))
    grain = Image.effect_noise(c.size, 120).point(lambda v: 255 if v > 92 else 90)
    m = Image.composite(m, Image.new("L", c.size, 0), grain).filter(ImageFilter.GaussianBlur(.7))
    return m


def put(c, r, col, draw):
    c.paste(col, (0, 0), chalk(c, r, draw))


WH, YE, RO = (232, 234, 226), (238, 214, 120), (226, 140, 130)
c, r = board(3)
put(c, r, WH, lambda d: [d.text((90, 40), "Mercredi, 23 décembre", font=F("Pacifico", 56), fill=255)] + [
    d.text((110 + 430 * (i % 2), 170 + 96 * (i // 2)), t, font=F("Pacifico", 60), fill=250) for i, t in enumerate(("7 + 5 = 12", "9 + 8 = 17", "14 - 6 = 8", "3 x 4 = 12", "18 - 9 = 9", "5 x 5 =", "6 x 7 =", "20 - 13 ="))])
put(c, r, YE, lambda d: d.line([(90, 128), (760, 124)], fill=240, width=6))
put(c, r, WH, lambda d: [d.line([(1050 + 640 * a, 150 + b * 60), (1050 + 640 * a, 150 + b * 60)], fill=0) for a in (0,) for b in (0,)] + [
    d.arc([1130, 170, 1450, 490], 0, 360, fill=250, width=7), d.line([(1290, 170), (1290, 490)], fill=250, width=6), d.line([(1130, 330), (1450, 330)], fill=250, width=6),
    d.text((1530, 250), "1/4", font=F("Playfair", 84), fill=250), d.text((1530, 370), "1/2", font=F("Playfair", 84), fill=250)])
put(c, r, RO, lambda d: [d.line([(1296 + k * 14, 176 + k * 3), (1296 + k * 14, 324)], fill=220, width=7) for k in range(10)])
c.save(O + "tafel_1.jpg", quality=90)
c, r = board(9)
put(c, r, WH, lambda d: [d.text((90, 40), "Le cycle de l'eau", font=F("Pacifico", 62), fill=255),
    d.line([(120, 500), (520, 260), (700, 380), (860, 300), (1100, 500)], fill=250, width=8), d.line([(1100, 500), (1700, 500)], fill=250, width=6)] + [
    d.arc([1180 + i * 90, 150 + (i % 2) * 20, 1300 + i * 90, 250 + (i % 2) * 20], 170, 370, fill=250, width=7) for i in range(4)] + [
    d.line([(1200 + i * 60, 290), (1180 + i * 60, 350)], fill=230, width=6) for i in range(7)] + [
    d.text((180, 400), "la source", font=F("Pacifico", 40), fill=245), d.text((1370, 420), "la mer", font=F("Pacifico", 44), fill=245), d.text((1240, 90), "le nuage", font=F("Pacifico", 40), fill=245)])
put(c, r, (150, 190, 226), lambda d: [d.line([(420, 330), (520, 420), (800, 470), (1100, 505)], fill=240, width=12)] + [
    d.line([(1120 + 40 * i, 530 + 14 * (i % 2)), (1160 + 40 * i, 530 + 14 * ((i + 1) % 2))], fill=240, width=7) for i in range(14)])
put(c, r, YE, lambda d: [d.ellipse([930, 90, 1030, 190], outline=250, width=9)] + [
    d.line([(980 + 66 * math.cos(a), 140 + 66 * math.sin(a)), (980 + 96 * math.cos(a), 140 + 96 * math.sin(a))], fill=250, width=7) for a in (k * math.tau / 10 for k in range(10))])
c.save(O + "tafel_2.jpg", quality=90)

# Buchstabentafel
COL = [(196, 62, 48), (44, 98, 160), (66, 138, 78), (222, 150, 40), (132, 78, 150)]
c = Image.new("RGB", (1300, 900), (244, 236, 214))
d = ImageDraw.Draw(c)
WORDS = "Avion Ballon Chat Dé Étoile Fleur Gâteau Hibou Île Jouet Kiwi Lune Maison Nuage Oiseau Poisson Quille Robot Soleil Train Usine Vélo Wagon Xylo Yaourt Zèbre".split()
for i, t in enumerate(WORDS):
    x, y = 40 + (i % 7) * 175, 40 + (i // 7) * 208
    d.rounded_rectangle([x, y, x + 160, y + 192], 14, fill=(255, 251, 240), outline=COL[i % 5], width=5)
    d.text((x + 80, y + 78), chr(65 + i) + chr(97 + i), font=F("Playfair", 82), fill=COL[i % 5], anchor="mm")
    d.text((x + 80, y + 160), t, font=F("Pacifico", 26), fill=(60, 54, 50), anchor="mm")
aged(c, 4).save(O + "alphabet.jpg", quality=90)

# Einmaleins
c = Image.new("RGB", (900, 1000), (238, 230, 208))
d = ImageDraw.Draw(c)
d.text((450, 60), "Tables de multiplication", font=F("Playfair", 56), fill=(60, 46, 38), anchor="mm")
for i in range(11):
    for j in range(11):
        x, y = 40 + i * 75, 120 + j * 78
        head = i == 0 or j == 0
        d.rectangle([x, y, x + 73, y + 76], fill=(70, 108, 126) if head else ((252, 246, 230) if (i + j) % 2 else (228, 220, 196)))
        d.text((x + 37, y + 38), "x" if i == j == 0 else str(max(1, i) * max(1, j)), font=F("BebasNeue", 40), fill=(250, 246, 236) if head else (50, 44, 40), anchor="mm")
aged(c, 5).save(O + "einmaleins.jpg", quality=90)

# Kinderbilder in Fingerfarbe
SKY, GRASS = (150, 200, 232), (96, 168, 84)


def paint(name, seed, fn):
    r = random.Random(seed)
    c = Image.new("RGB", (840, 600), (250, 247, 240))
    d = ImageDraw.Draw(c)

    def blob(x0, y0, x1, y1, col, w=22):
        y = y0
        while y <= y1:
            e = tuple(max(0, min(255, v + r.randrange(-16, 17))) for v in col)
            pts = [(x0 + (x1 - x0) * t / 8 + r.gauss(0, 3), y + r.gauss(0, 4)) for t in range(9)]
            d.line(pts, fill=e, width=w, joint="curve")
            y += w * .7

    def disc(x, y, q, col):
        for k in range(int(q / 9), 0, -1):
            e = tuple(max(0, min(255, v + r.randrange(-18, 19))) for v in col)
            d.ellipse([x - k * 9 + r.gauss(0, 2), y - k * 9 + r.gauss(0, 2), x + k * 9, y + k * 9], fill=e)

    def line(pts, col, w=12):
        d.line([(x + r.gauss(0, 2), y + r.gauss(0, 2)) for x, y in pts], fill=col, width=w, joint="curve")
    fn(blob, disc, line, r)
    c.filter(ImageFilter.GaussianBlur(.8)).save(O + name + ".jpg", quality=88)


def rainbow(blob, disc, line, r):
    blob(20, 440, 820, 580, GRASS)
    for i, col in enumerate(((206, 48, 40), (236, 140, 40), (244, 206, 60), (70, 160, 80), (50, 104, 190), (130, 74, 160))):
        q = 330 - i * 28
        line([(420 + q * math.cos(math.pi * t / 24), 440 - q * math.sin(math.pi * t / 24)) for t in range(25)], col, 28)
    disc(110, 100, 56, (246, 200, 50))


def fish(blob, disc, line, r):
    blob(10, 20, 830, 590, (70, 140, 190), 30)
    for x, y, s, col in ((260, 220, 80, (236, 130, 50)), (560, 360, 62, (236, 206, 70)), (620, 150, 44, (214, 70, 90))):
        disc(x, y, s, col)
        line([(x + s * .8, y), (x + s * 1.7, y - s * .7), (x + s * 1.6, y + s * .7), (x + s * .8, y)], col, 20)
        disc(x - s * .45, y - s * .25, 18, (250, 250, 250))
        disc(x - s * .45, y - s * .25, 9, (20, 20, 20))
    for x in (120, 420, 730):
        line([(x + 16 * math.sin(k), 590 - k * 26) for k in range(8)], (50, 130, 80), 16)


def hands(blob, disc, line, r):
    for x, y, col in ((200, 330, (206, 48, 40)), (430, 300, (50, 104, 190)), (650, 340, (244, 180, 40))):
        disc(x, y, 66, col)
        for k, l in ((-2, 74), (-1, 112), (0, 122), (1, 108), (2, 70)):
            a = -math.pi / 2 + k * .36
            line([(x + 40 * math.cos(a), y + 40 * math.sin(a)), (x + (50 + l) * math.cos(a), y + (50 + l) * math.sin(a))], col, 32)


def flower(blob, disc, line, r):
    blob(20, 500, 820, 590, GRASS)
    for x, h_, col in ((180, 260, (214, 70, 110)), (420, 170, (130, 74, 170)), (660, 250, (236, 130, 50))):
        line([(x, 520), (x + 8, h_)], (60, 130, 60), 16)
        for k in range(7):
            disc(x + 58 * math.cos(k * math.tau / 7), h_ + 58 * math.sin(k * math.tau / 7), 36, col)
        disc(x, h_, 36, (246, 206, 60))


for n, s, fn in (("kind_4", 4, rainbow), ("kind_5", 5, fish), ("kind_6", 6, hands), ("kind_7", 7, flower)):
    paint(n, s, fn)
