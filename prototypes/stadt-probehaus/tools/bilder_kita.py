"""Bilder für den Kindergarten: gewebter Straßenteppich (diff/nor/arm) und Einbände der Bilderbücher.
Aufruf im Projektordner: python tools/bilder_kita.py"""
import math
import os
import random

from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont

F = lambda n, s: ImageFont.truetype(os.path.join("blender/schriften", n + ".ttf"), s)
B, T = "assets/bilder/", "assets/textures/"

# ---- Straßenteppich: 2,6 x 1,95 m, liegt in den unteren drei Vierteln einer quadratischen Textur ------------------------
N, K = 4096, 4096 / 2.6                                        # Pixel, Pixel je Meter
GR, GR2, ASPH, LINE = (104, 126, 82), (120, 142, 94), (92, 92, 94), (222, 214, 194)
im = Image.new("RGB", (N, N), GR)
d = ImageDraw.Draw(im)
P = lambda x, y: (x * K, N - y * K)
r = random.Random(4)
for _ in range(260):                                           # Wiesenflecken
    x, y, q = r.uniform(0, 2.6), r.uniform(0, 1.95), r.uniform(.03, .10)
    d.ellipse([*P(x - q, y + q * .7), *P(x + q, y - q * .7)], fill=GR2)
W = .20                                                        # Straßenbreite


def road(pts, w, col):
    q = [P(*p) for p in pts]
    d.line(q, fill=col, width=int(w * K), joint="curve")
    for p in q:
        e = w * K / 2
        d.ellipse([p[0] - e, p[1] - e, p[0] + e, p[1] + e], fill=col)


def curve(cx, cy, q, a0, a1, n=20):
    return [(cx + q * math.cos(math.radians(a0 + (a1 - a0) * i / n)), cy + q * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]


ring = curve(.50, .50, .25, 180, 270) + curve(2.10, .50, .25, 270, 360) + curve(2.10, 1.45, .25, 0, 90) + curve(.50, 1.45, .25, 90, 180)
ring.append(ring[0])
mid = [(1.30, .25), (1.30, 1.70)]
bend = [(.25, .98), (.70, .98)] + curve(.70, .78, .20, 90, 0)[1:] + [(.90, .25)]
east = [(1.30, 1.05), (2.35, 1.05)]
ROADS = (ring, mid, bend, east)
d.ellipse([*P(1.62, .90), *P(2.12, .48)], fill=(96, 138, 150))   # Teich
d.ellipse([*P(1.70, .82), *P(1.98, .58)], fill=(116, 158, 168))
for w, col in ((W + .035, (196, 184, 156)), (W, ASPH)):
    for q in ROADS:
        road(q, w, col)


def dashes(pts, on=.055, off=.05, w=.009):
    run, draw = 0, True
    for a, b in zip(pts, pts[1:]):
        L, t = math.dist(a, b), 0
        while t < L:
            s = min((on if draw else off) - run, L - t)
            if draw:
                u, v = t / L, (t + s) / L
                d.line([P(a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u), P(a[0] + (b[0] - a[0]) * v, a[1] + (b[1] - a[1]) * v)], fill=LINE, width=int(w * K))
            run, t = run + s, t + s
            if run >= (on if draw else off) - 1e-9:
                run, draw = 0, not draw


for q in ROADS:
    dashes(q)
for x, y in ((1.30, .25), (1.30, 1.70), (1.30, 1.05), (.25, .98), (.90, .25), (2.35, 1.05)):   # Kreuzungen ohne Mittelstrich
    d.rectangle([*P(x - .09, y + .09), *P(x + .09, y - .09)], fill=ASPH)
for x, y, along in ((1.30, 1.42, 0), (.52, .98, 1), (1.72, 1.05, 1), (1.05, .25, 1), (1.62, 1.70, 1)):   # Zebrastreifen
    for i in range(5):
        o = -.08 + i * .04
        a = (x - .035, y + o + .011, x + .035, y + o - .011) if along else (x + o - .011, y + .035, x + o + .011, y - .035)
        d.rectangle([*P(a[0], a[1]), *P(a[2], a[3])], fill=LINE)


def house(x, y, w, h, wall, roof):
    d.rectangle([*P(x, y + h), *P(x + w, y)], fill=wall)
    d.polygon([P(x - .02, y + h), P(x + w + .02, y + h), P(x + w / 2, y + h + w * .5)], fill=roof)
    d.rectangle([*P(x + w * .4, y + h * .55), *P(x + w * .6, y)], fill=roof)
    for u in (.12, .68):
        d.rectangle([*P(x + w * u, y + h * .75), *P(x + w * (u + .2), y + h * .35)], fill=(214, 206, 172))


def tree(x, y, q, c=(72, 98, 62)):
    d.rectangle([*P(x - .008, y), *P(x + .008, y - q * 1.3)], fill=(112, 82, 56))
    for a, b, k in ((-.5, 0, .7), (.5, 0, .7), (0, .5, .8)):
        d.ellipse([*P(x + (a - k) * q, y + (b + k) * q), *P(x + (a + k) * q, y + (b - k) * q)], fill=c)


for a in ((.46, 1.16, .20, .16, (212, 178, 116), (156, 78, 56)), (.80, 1.18, .24, .18, (206, 196, 168), (84, 108, 122)), (.44, .48, .24, .19, (196, 138, 104), (110, 66, 52)),
          (1.50, 1.24, .22, .17, (214, 202, 170), (150, 76, 54)), (1.86, 1.22, .28, .20, (212, 172, 100), (88, 104, 86)), (1.02, .50, .18, .20, (206, 196, 168), (156, 78, 56))):
    house(*a)
for x, y, q in ((.74, 1.42, .05), (1.12, 1.50, .06), (.75, .55, .05), (1.52, .58, .05), (2.18, .82, .05), (1.52, .85, .06), (2.12, 1.48, .045), (1.12, .86, .05), (.44, .80, .045), (1.76, 1.52, .045)):
    tree(x, y, q)
for x, y in ((.08, .08), (2.50, .08), (.08, 1.86), (2.50, 1.86)):
    tree(x, y, .035)
e = int(.035 * K)                                              # Einfassung
d.rectangle([0, N - int(1.95 * K), N - 1, N - 1], outline=(66, 84, 92), width=e)
im = im.filter(ImageFilter.GaussianBlur(3)).resize((2048, 2048), Image.LANCZOS)
os.makedirs(T + "strassenteppich", exist_ok=True)
tile = lambda k, m: (lambda s: [m.paste(s, (i * 256, j * 256)) for i in range(8) for j in range(8)] and m)(Image.open(f"{T}poly_wool_herringbone/{k}.jpg").convert("RGB").resize((256, 256), Image.LANCZOS))
pile = tile("diff", Image.new("RGB", (2048, 2048))).convert("L")
mean = sum(i * v for i, v in enumerate(pile.histogram())) / 2048 ** 2
pile = pile.point(lambda v: int(max(0, min(255, 200 * (v / mean) ** .8))))
ImageChops.multiply(im, Image.merge("RGB", [pile] * 3)).point(lambda v: min(255, int(v * 1.22))).save(T + "strassenteppich/diff.jpg", quality=92)
tile("nor", Image.new("RGB", (2048, 2048))).save(T + "strassenteppich/nor.jpg", quality=92)
tile("arm", Image.new("RGB", (2048, 2048))).save(T + "strassenteppich/arm.jpg", quality=90)

# ---- Einbände der Bilderbücher (eigene Titel) ----------------------------------------------------------------------------
BOOKS = [("Le petit\nrenard", (196, 108, 62), "fuchs"), ("Bonne nuit,\nla lune", (44, 62, 96), "mond"), ("La baleine\nbleue", (120, 168, 178), "wal"), ("Dans\nla forêt", (92, 122, 88), "wald"),
         ("Mon grand\nballon", (222, 196, 142), "ballon"), ("Le hibou\nsage", (128, 100, 116), "eule"), ("Au potager", (206, 190, 150), "beet"), ("Vive\nla neige", (164, 190, 204), "schnee")]


def cover(i, title, bg, kind):
    w, h = 1024, 1280
    c = Image.new("RGB", (w, h), bg)
    d = ImageDraw.Draw(c)
    r = random.Random(i)
    L = lambda col, k: tuple(max(0, min(255, int(v * k))) for v in col)
    disc = lambda x, y, q, col, s=1.0: d.ellipse([x - q, y - q * s, x + q, y + q * s], fill=col)
    d.ellipse([-300, 900, 800, 1700], fill=L(bg, .82))
    d.ellipse([300, 980, 1500, 1800], fill=L(bg, .70))
    if kind == "fuchs":
        d.polygon([(330, 620), (430, 470), (500, 610)], fill=(150, 66, 34)); d.polygon([(694, 620), (594, 470), (524, 610)], fill=(150, 66, 34))
        d.polygon([(320, 640), (704, 640), (512, 960)], fill=(222, 132, 70)); d.polygon([(320, 640), (470, 760), (512, 960)], fill=(244, 230, 208)); d.polygon([(704, 640), (554, 760), (512, 960)], fill=(244, 230, 208))
        disc(430, 720, 17, (40, 30, 26)); disc(594, 720, 17, (40, 30, 26)); disc(512, 940, 26, (40, 30, 26))
    elif kind == "mond":
        for _ in range(70):
            disc(r.randrange(w), r.randrange(900), r.uniform(2, 6), (236, 226, 190))
        disc(512, 700, 190, (238, 220, 160)); disc(590, 650, 165, bg)
    elif kind == "wal":
        d.pieslice([200, 560, 800, 1060], 0, 180, fill=(48, 84, 112)); d.polygon([(780, 810), (930, 650), (900, 800), (960, 900)], fill=(48, 84, 112)); d.pieslice([230, 700, 620, 1040], 20, 170, fill=(212, 222, 220))
        disc(330, 850, 14, (240, 240, 232)); [disc(400 + k * 26 * s, 640 - k * 34, 14, (226, 238, 240)) for k in range(5) for s in (-1, 1)]
    elif kind == "wald":
        for x, s in ((200, 1.0), (400, 1.35), (640, 1.15), (850, .9)):
            for k in range(3):
                d.polygon([(x - 120 * s + k * 18, 1000 - k * 110 * s), (x + 120 * s - k * 18, 1000 - k * 110 * s), (x, 800 - k * 120 * s)], fill=L((58, 92, 66), 1 + .12 * k))
            d.rectangle([x - 14, 1000, x + 14, 1060], fill=(98, 70, 50))
    elif kind == "ballon":
        for k, col in enumerate(((176, 80, 56), (236, 214, 170), (84, 120, 130), (236, 214, 170), (176, 80, 56))):
            q = 200 * (1 - k * .22)
            disc(512, 700, 1, col); d.ellipse([512 - q, 490, 512 + q, 930], fill=col)
        d.line([(400, 890), (470, 1010)], fill=(90, 66, 50), width=6); d.line([(624, 890), (554, 1010)], fill=(90, 66, 50), width=6); d.rectangle([462, 1010, 562, 1080], fill=(140, 98, 60))
    elif kind == "eule":
        disc(512, 800, 210, (104, 74, 56), 1.15); disc(512, 860, 140, (214, 184, 142), 1.1)
        for x in (425, 599):
            disc(x, 700, 80, (244, 234, 212)); disc(x, 700, 36, (36, 28, 28))
        d.polygon([(490, 740), (534, 740), (512, 790)], fill=(224, 156, 62)); d.line([(150, 1040), (900, 1010)], fill=(78, 56, 44), width=34)
    elif kind == "beet":
        for x in (220, 420, 620, 820):
            d.polygon([(x - 46, 830), (x + 46, 830), (x, 1080)], fill=(214, 120, 56)); [d.line([(x, 830), (x + a, 690)], fill=(86, 120, 66), width=16) for a in (-50, -20, 20, 50)]
        d.rectangle([0, 1000, w, h], fill=(110, 80, 58))
    else:
        for _ in range(90):
            disc(r.randrange(w), r.randrange(1100), r.uniform(4, 11), (246, 248, 248))
        disc(512, 960, 150, (244, 246, 246)); disc(512, 750, 108, (250, 250, 250)); disc(475, 730, 10, (30, 30, 30)); disc(549, 730, 10, (30, 30, 30)); d.polygon([(512, 755), (512, 785), (610, 775)], fill=(222, 124, 54)); d.rectangle([420, 640, 604, 664], fill=(60, 50, 54)); d.rectangle([452, 540, 572, 650], fill=(60, 50, 54))
    ink = (250, 240, 214) if sum(bg) < 480 else (62, 46, 40)
    d.multiline_text((512, 250), title, font=F("Lobster" if i % 2 else "Playfair", 138), fill=ink, anchor="mm", align="center", spacing=10)
    d.rectangle([0, 0, 34, h], fill=L(bg, .72))
    c.filter(ImageFilter.GaussianBlur(.8)).resize((512, 640), Image.LANCZOS).save(f"{B}buch_{i + 1}.jpg", quality=90)


for i, (a, bg, k) in enumerate(BOOKS):
    cover(i, a, bg, k)
