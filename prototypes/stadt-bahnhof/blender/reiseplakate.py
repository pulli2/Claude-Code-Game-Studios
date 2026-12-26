"""Zeichnet die Reiseplakate des Bahnhofs im Stil der 1930er: Farbflächen, lange Schatten, große Schrift.

Aufruf: python reiseplakate.py ../assets/bilder
"""
import math
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H, S = 1050, 1500, 2
HIER = os.path.dirname(os.path.abspath(__file__))
rnd = np.random.default_rng(7)


def schrift(n, g):
    return ImageFont.truetype(os.path.join(HIER, "schriften", n + ".ttf"), int(g * S))


def verlauf(oben, unten, h=H):
    t = np.linspace(0, 1, h * S)[:, None, None]
    a = (np.array(oben) * (1 - t) + np.array(unten) * t).repeat(W * S, 1)
    return Image.fromarray(a.astype(np.uint8))


class Blatt:
    def __init__(self, oben, unten):
        self.b = verlauf(oben, unten)
        self.d = ImageDraw.Draw(self.b)

    def fl(self, pts, farbe):
        self.d.polygon([(x * S, y * S) for x, y in pts], fill=farbe)

    def kreis(self, x, y, r, farbe):
        self.d.ellipse([(x - r) * S, (y - r) * S, (x + r) * S, (y + r) * S], fill=farbe)

    def welle(self, y, a, l, ph, farbe, unten=H, a2=0, l2=100):
        self.fl([(x, y + a * math.sin(x / l + ph) + a2 * math.sin(x / l2 + ph * 2.3)) for x in range(0, W + 11, 10)] + [(W, unten), (0, unten)], farbe)

    def grat(self, y, h, n, seed, farbe, schnee=None, unten=H):
        r = np.random.default_rng(seed)
        xs = np.linspace(-80, W + 80, n)
        P = [(x, y - (h * r.uniform(.5, 1) if i % 2 else h * r.uniform(.0, .25))) for i, x in enumerate(xs)]
        self.fl(P + [(W + 80, unten), (-80, unten)], farbe)
        for i in range(1, n - 1, 2):
            (x0, y0), (x1, y1), (x2, y2) = P[i - 1], P[i], P[i + 1]
            self.fl([(x1, y1), (x2, y2), (x2 - (x2 - x1) * .4, unten), (x1 - 30, unten), (x1 + 25, (y1 + y2) / 2)], tuple(int(c * .80) for c in farbe))
            if schnee:
                k = .42
                a, c = (x1 + (x0 - x1) * k, y1 + (y0 - y1) * k), (x1 + (x2 - x1) * k, y1 + (y2 - y1) * k)
                self.fl([(x1, y1), c, (x1 + (c[0] - x1) * .55, c[1] - 26), (x1 + 6, c[1] + 24), (x1 - (x1 - a[0]) * .5, a[1] - 30), a], schnee)
                self.fl([(x1, y1), c, (x1 + (c[0] - x1) * .55, c[1] - 26), (x1 + 6, c[1] + 24)], tuple(int(q * .84) for q in schnee))

    def zug(self, x, y, k, farbe, band, fern=False):
        """Schnellzug in Fahrt nach links, perspektivisch."""
        for i in range(6):
            a, c = i / 6, (i + .93) / 6
            g = lambda t: 1 - .74 * t ** .75
            X = lambda t: x + k * 760 * t ** .8
            Yb = lambda t: y - k * 150 * t
            h = k * 190
            self.fl([(X(a), Yb(a)), (X(c), Yb(c)), (X(c), Yb(c) - h * g(c)), (X(a), Yb(a) - h * g(a))], farbe)
            self.fl([(X(a), Yb(a) - h * g(a) * .52), (X(c), Yb(c) - h * g(c) * .52), (X(c), Yb(c) - h * g(c) * .82), (X(a), Yb(a) - h * g(a) * .82)], (38, 52, 66))
            self.fl([(X(a), Yb(a) - h * g(a) * .30), (X(c), Yb(c) - h * g(c) * .30), (X(c), Yb(c) - h * g(c) * .38), (X(a), Yb(a) - h * g(a) * .38)], band)
        h = k * 190
        self.fl([(x, y), (x - k * 150, y + k * 14), (x - k * 205, y - k * 40), (x - k * 170, y - k * 105), (x - k * 60, y - h * 1.0), (x, y - h)], farbe)
        self.fl([(x - k * 168, y - k * 104), (x - k * 62, y - h * .97), (x - k * 30, y - h * .92), (x - k * 120, y - h * .52), (x - k * 186, y - k * 78)], (30, 42, 56))
        self.fl([(x, y - h * .30), (x - k * 196, y - k * 52), (x - k * 204, y - k * 40), (x, y - h * .38 + h * .16)], band)
        self.kreis(x - k * 176, y - k * 30, k * 9, (255, 240, 190))

    def fertig(self, titel, zeile, name, ton=(32, 40, 52), feld=(244, 232, 206), ziel=sys.argv[-1]):
        d, r = self.d, 34
        d.rectangle([0, (H - 268) * S, W * S, H * S], fill=feld)
        d.rectangle([0, (H - 276) * S, W * S, (H - 268) * S], fill=ton)
        g = 190
        while d.textlength(titel, schrift("Limelight", g)) > (W - 130) * S:
            g -= 4
        d.text((W * S / 2, (H - 170) * S), titel, font=schrift("Limelight", g), fill=ton, anchor="mm")
        d.text((W * S / 2, (H - 66) * S), zeile, font=schrift("PoiretOne", 46), fill=ton, anchor="mm", stroke_width=2, stroke_fill=ton)
        for k, w in ((0, r), (r - 8, 4)):
            f = feld if k == 0 else ton
            for q in ([k, k, W - k, k + w], [k, H - k - w, W - k, H - k], [k, k, k + w, H - k], [W - k - w, k, W - k, H - k]):
                d.rectangle([v * S for v in q], fill=f)
        b = self.b.resize((W, H), Image.LANCZOS)
        a = np.asarray(b).astype(np.float32)                              # Papierkorn und leichte Vergilbung
        korn = np.asarray(Image.fromarray((rnd.random((H, W)) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(.8))).astype(np.float32) - 127
        a = a * np.array([1.0, .985, .94]) + korn[..., None] * .10
        Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).save(os.path.join(ziel, f"reise_{name}.jpg"), quality=92)


def baum(p, x, y, h, art, f):
    if art == "zypresse":
        p.fl([(x, y - h), (x + h * .10, y - h * .55), (x + h * .11, y - h * .15), (x + h * .03, y), (x - h * .03, y), (x - h * .11, y - h * .15), (x - h * .10, y - h * .55)], f)
        p.fl([(x, y - h), (x - h * .10, y - h * .55), (x - h * .11, y - h * .15), (x - h * .03, y), (x + h * .01, y - h * .2)], tuple(int(c * 1.35) for c in f))
    elif art == "palme":
        p.fl([(x - h * .03, y), (x + h * .03, y), (x + h * .13, y - h * .8), (x + h * .09, y - h * .8)], (92, 62, 44))
        for i in range(9):
            a = math.radians(-200 + i * 27)
            c, s = math.cos(a), math.sin(a)
            tx, ty = x + h * .11, y - h * .8
            p.fl([(tx, ty), (tx + h * .25 * c - h * .05 * s, ty + h * .18 * s - h * .06), (tx + h * .46 * c, ty + h * .30 * s + h * .10), (tx + h * .25 * c + h * .03 * s, ty + h * .18 * s + h * .02)], f if i % 2 else tuple(int(q * 1.3) for q in f))
    else:
        for k in range(4):
            p.fl([(x, y - h + k * h * .2), (x + h * (.12 + k * .055), y - h * (.68 - k * .2)), (x - h * (.12 + k * .055), y - h * (.68 - k * .2))], f if k % 2 else tuple(int(c * 1.2) for c in f))


def nizza():
    p = Blatt((250, 176, 92), (252, 226, 168))
    p.kreis(720, 330, 130, (255, 244, 206))
    p.grat(640, 260, 7, 3, (196, 122, 104))
    p.fl([(0, 640), (W, 640), (W, H), (0, H)], (24, 120, 150))
    for i in range(26):
        y = 660 + i * 15
        p.fl([(720 - 90 - i * 9 + 30 * math.sin(i * 2.1), y), (720 + 90 + i * 9 + 30 * math.sin(i * 1.7), y), (720 + 70 + i * 8, y + 5), (720 - 70 - i * 8, y + 5)], (252, 214, 150))
    p.fl([(0, 960), (250, 900), (520, 940), (820, 1060), (W, 1100), (W, H), (0, H)], (232, 194, 140))
    for i, (x, w, h, f) in enumerate(((20, 110, 210, (238, 130, 92)), (130, 95, 260, (250, 226, 190)), (225, 120, 190, (240, 168, 110)), (345, 90, 160, (252, 238, 214)))):
        y = 960 + i * 6
        p.fl([(x, y), (x + w, y), (x + w, y - h), (x, y - h)], f)
        p.fl([(x - 8, y - h), (x + w + 8, y - h), (x + w - 12, y - h - 34), (x + 12, y - h - 34)], (170, 74, 56))
        for a in range(2):
            for c in range(int(h / 62)):
                p.fl([(x + 20 + a * (w - 62), y - h + 26 + c * 58), (x + 42 + a * (w - 62), y - h + 26 + c * 58), (x + 42 + a * (w - 62), y - h + 62 + c * 58), (x + 20 + a * (w - 62), y - h + 62 + c * 58)], (44, 92, 104))
    baum(p, 880, 1240, 760, "palme", (22, 84, 70)), baum(p, 120, 1260, 560, "palme", (22, 84, 70))
    p.fertig("NICE", "CÔTE D'AZUR   IN 5 STUNDEN AM MEER", "nizza")


def alpen():
    p = Blatt((58, 132, 178), (214, 232, 226))
    p.grat(760, 520, 7, 11, (108, 132, 164), (250, 250, 246))
    p.grat(900, 330, 9, 5, (62, 92, 124), (232, 240, 244))
    p.welle(930, 40, 210, 1, (74, 122, 88))
    for i in range(20):
        baum(p, 20 + i * 54, 1010 + 36 * math.sin(i * 1.9), 170 + 40 * math.sin(i * 3.1), "tanne", (24, 66, 58))
    for i in range(7):                                                   # Viadukt
        x = -40 + i * 170
        p.fl([(x, 1010), (x + 170, 1010), (x + 170, 1400), (x, 1400)], (206, 186, 150))
        p.fl([(x + 28, 1400), (x + 28, 1140)] + [(x + 85 - 57 * math.cos(t), 1140 - 66 * math.sin(t)) for t in np.linspace(0, math.pi, 20)] + [(x + 142, 1140), (x + 142, 1400)], (52, 92, 96))
        p.fl([(x + 28, 1400), (x + 28, 1140), (x + 44, 1100), (x + 52, 1400)], (150, 128, 100))
    p.fl([(0, 1000), (W, 1000), (W, 1022), (0, 1022)], (120, 100, 82))
    for i in range(6):
        x = 190 + i * 172
        p.fl([(x, 990), (x + 164, 990), (x + 164, 916), (x, 916)], (170, 34, 34))
        p.fl([(x + 8, 962), (x + 156, 962), (x + 156, 930), (x + 8, 930)], (250, 226, 160))
    p.fl([(190, 990), (90, 990), (96, 950), (140, 912), (190, 912)], (170, 34, 34))
    p.fertig("LES ALPES", "WINTERSPORT   DIREKT MIT DEM ÉCLAIR", "alpen", (22, 44, 70))


def bretagne():
    p = Blatt((92, 150, 176), (236, 226, 196))
    p.fl([(0, 690), (W, 690), (W, H), (0, H)], (28, 92, 118))
    for i in range(9):
        p.welle(720 + i * 50, 7 + i, 60 + i * 12, i * 1.7, (28 + i * 5, 92 + i * 7, 118 + i * 5))
    p.fl([(420, 1300), (520, 960), (600, 880), (720, 850), (860, 900), (980, 1010), (W, 1080), (W, 1300)], (96, 78, 72))
    p.fl([(600, 880), (720, 850), (700, 1000), (640, 1300), (420, 1300), (520, 960)], (146, 118, 98))
    p.fl([(668, 860), (772, 860), (748, 330), (692, 330)], (246, 240, 226))
    p.fl([(722, 860), (772, 860), (748, 330), (720, 330)], (206, 200, 192))
    for a, c in ((.22, .42), (.62, .82)):
        y0, y1 = 330 + 530 * a, 330 + 530 * c
        w = lambda y: 28 + 24 * (y - 330) / 530
        p.fl([(720 - w(y0), y0), (720 + w(y0), y0), (720 + w(y1), y1), (720 - w(y1), y1)], (178, 44, 38))
    p.fl([(676, 330), (764, 330), (764, 314), (676, 314)], (40, 48, 58)), p.fl([(694, 314), (746, 314), (746, 254), (694, 254)], (255, 232, 160))
    p.fl([(686, 254), (754, 254), (720, 206)], (178, 44, 38))
    p.fl([(694, 270), (694, 300), (0, 420), (0, 210)], (250, 240, 206))
    p.fl([(150, 1060), (330, 1060), (300, 1110), (180, 1110)], (120, 52, 40)), p.fl([(236, 1050), (236, 780), (110, 1050)], (250, 240, 220)), p.fl([(246, 1050), (246, 820), (340, 1050)], (222, 120, 62))
    for x, y in ((180, 520), (300, 470), (420, 560), (520, 430)):
        p.fl([(x - 34, y - 12), (x, y), (x + 34, y - 14), (x, y + 8)], (250, 250, 246))
    p.fertig("BRETAGNE", "WO DAS LAND ENDET   TÄGLICH AB GLEIS 2", "bretagne")


def provence():
    p = Blatt((240, 186, 110), (250, 228, 186))
    p.kreis(300, 380, 96, (255, 240, 200))
    p.grat(700, 170, 6, 21, (164, 124, 140)), p.welle(720, 26, 170, 0, (196, 160, 104))
    p.fl([(690, 760), (900, 760), (900, 660), (690, 660)], (240, 206, 152)), p.fl([(670, 662), (920, 662), (870, 600), (720, 600)], (184, 88, 60)), p.fl([(760, 760), (800, 760), (800, 700), (760, 700)], (72, 92, 110))
    f = 560
    for i in range(-14, 15):
        x0, x1 = f + i * 14, f + i * 165
        p.fl([(x0, 770), (x0 + 9, 770), (x1 + 104, 1260), (x1, 1260)], (112, 74, 150) if i % 2 else (146, 104, 180))
        p.fl([(x0, 770), (x0 + 3, 770), (x1 + 36, 1260), (x1, 1260)], (84, 54, 122))
    for x, h in ((90, 520), (190, 420), (270, 340), (960, 460)):
        baum(p, x, 800 + (h - 300) * .3, h, "zypresse", (30, 66, 52))
    p.fertig("PROVENCE", "LAVENDELBLÜTE   SONDERZÜGE IM JULI", "provence", (70, 40, 90))


def normandie():
    p = Blatt((150, 190, 200), (240, 232, 210))
    p.fl([(0, 740), (W, 740), (W, H), (0, H)], (60, 130, 140))
    for i in range(8):
        p.welle(780 + i * 58, 6 + i, 70 + i * 10, i * 2.2, (60 + i * 8, 130 + i * 6, 140 + i * 4))
    p.fl([(W, 330), (820, 350), (700, 372), (640, 400), (600, 470), (560, 520), (540, 640), (556, 900), (610, 900), (616, 700), (650, 610), (700, 600), (736, 660), (742, 1000), (W, 1060)], (244, 238, 222))
    for k in range(6):
        p.fl([(760, 450 + k * 88), (W, 430 + k * 88), (W, 446 + k * 88), (760, 462 + k * 88)], (206, 196, 176))
    p.fl([(W, 330), (820, 350), (700, 372), (640, 400), (690, 396), (820, 388), (W, 380)], (92, 140, 82))
    p.fl([(330, 900), (346, 640), (366, 560), (386, 640), (408, 900)], (234, 226, 206)), p.fl([(372, 900), (370, 570), (386, 640), (408, 900)], (196, 186, 164))
    p.fl([(0, 1160), (300, 1110), (700, 1170), (W, 1140), (W, H), (0, H)], (220, 196, 150))
    for i, x in enumerate((130, 330, 540, 800)):
        f = ((196, 52, 44), (248, 238, 216))
        for k in range(6):
            a, c = -80 + k * 27, -80 + (k + 1) * 27
            p.fl([(x, 1010 + i % 2 * 24), (x + a, 1090 + i % 2 * 24 + abs(a) * -.12), (x + c, 1090 + i % 2 * 24 + abs(c) * -.12)], f[k % 2])
        p.fl([(x - 3, 1060), (x + 3, 1060), (x + 3, 1190), (x - 3, 1190)], (90, 60, 44))
    p.fertig("NORMANDIE", "KREIDEFELSEN UND BADESTRAND", "normandie", (24, 70, 84))


def elsass():
    p = Blatt((236, 170, 96), (250, 220, 160))
    p.grat(640, 180, 8, 8, (110, 122, 136)), p.welle(680, 30, 200, 2, (92, 126, 78))
    for i, (x, w, h, f, g) in enumerate(((40, 190, 330, (238, 214, 160), (120, 58, 44)), (220, 170, 400, (196, 88, 60), (92, 48, 40)), (380, 200, 340, (226, 190, 120), (130, 64, 46)), (570, 180, 420, (132, 158, 146), (100, 52, 42)), (740, 230, 350, (240, 224, 190), (124, 60, 44)))):
        y = 1120
        p.fl([(x, y), (x + w, y), (x + w, y - h), (x, y - h)], f)
        p.fl([(x - 14, y - h), (x + w + 14, y - h), (x + w / 2, y - h - w * .75)], g)
        p.fl([(x + w / 2, y - h - w * .75), (x + w + 14, y - h), (x + w * .62, y - h)], tuple(int(c * .75) for c in g))
        b = (84, 52, 38)
        for k in range(int(h / 96) + 1):
            p.fl([(x, y - k * 96), (x + w, y - k * 96), (x + w, y - k * 96 - 9), (x, y - k * 96 - 9)], b)
        for k in range(4):
            xx = x + k * (w - 9) / 3
            p.fl([(xx, y), (xx + 9, y), (xx + 9, y - h), (xx, y - h)], b)
        for k in range(int(h / 96)):
            yy = y - k * 96
            p.fl([(x, yy), (x + 12, yy), (x + w / 3, yy - 90), (x + w / 3 - 12, yy - 90)], b)
            p.fl([(x + w * .42, yy - 24), (x + w * .60, yy - 24), (x + w * .60, yy - 78), (x + w * .42, yy - 78)], (252, 232, 168))
            for q in range(5):
                p.kreis(x + w * .42 + q * w * .045, yy - 20, 7, (200, 48, 44))
    p.fl([(0, 1120), (W, 1120), (W, H), (0, H)], (176, 150, 116))
    p.fertig("ALSACE", "FACHWERK, WEIN UND STÖRCHE", "elsass", (92, 40, 30))


def bordeaux():
    p = Blatt((120, 28, 40), (214, 104, 66))
    p.kreis(540, 560, 230, (246, 190, 110))
    p.welle(760, 30, 240, .6, (92, 40, 46))
    p.fl([(420, 770), (640, 770), (640, 640), (420, 640)], (244, 224, 186))
    for x in (400, 640):
        p.fl([(x, 780), (x + 60, 780), (x + 60, 590), (x, 590)], (232, 208, 166)), p.fl([(x - 10, 592), (x + 70, 592), (x + 30, 500)], (70, 60, 78))
    p.fl([(440, 642), (640, 642), (610, 580), (470, 580)], (70, 60, 78))
    for i in range(3):
        p.fl([(455 + i * 60, 740), (485 + i * 60, 740), (485 + i * 60, 680), (455 + i * 60, 680)], (110, 70, 60))
    for i in range(-9, 10):
        x0, x1 = 540 + i * 34, 540 + i * 200
        p.fl([(x0, 800), (x0 + 16, 800), (x1 + 100, 1260), (x1, 1260)], (52, 84, 52) if i % 2 else (112, 58, 48))
    r = np.random.default_rng(2)
    for i in range(46):
        a, k = r.uniform(0, 6.28), math.sqrt(r.uniform())
        x, y = 850 + 110 * k * math.cos(a), 990 + 170 * k * math.sin(a) + 40 * k * k
        p.kreis(x, y, 27, (74, 24, 66)), p.kreis(x - 6, y - 7, 9, (150, 90, 140))
    p.fl([(850, 850), (720, 790), (760, 880), (700, 930), (810, 930), (850, 900), (900, 940), (1000, 900), (940, 850), (980, 780)], (70, 118, 62))
    p.fertig("BORDEAUX", "WEINREISEN MIT SPEISEWAGEN", "bordeaux", (92, 18, 34))


def paris():
    p = Blatt((24, 40, 78), (120, 110, 150))
    r = np.random.default_rng(3)
    for _ in range(60):
        p.kreis(r.uniform(40, W - 40), r.uniform(40, 560), r.uniform(1, 3.4), (250, 244, 214))
    g = (232, 178, 92)
    def eck(y):
        t = (y - 210) / 850
        return 8 + 190 * t ** 2.3
    P = [(540 - eck(y), y) for y in range(210, 1061, 25)]
    p.fl(P + [(1080 - x, y) for x, y in P[::-1]], g)
    for y in range(250, 1050, 34):
        a, c = eck(y) * .72, eck(y + 26) * .72
        p.fl([(540 - a, y), (540, y + 13), (540 - c, y + 26)], (60, 60, 96)), p.fl([(540 + a, y), (540, y + 13), (540 + c, y + 26)], (60, 60, 96))
    p.fl([(430, 1060)] + [(540 - 110 * math.cos(t), 1060 - 130 * math.sin(t)) for t in np.linspace(0, math.pi, 24)] + [(650, 1060)], (88, 84, 122))
    for y, w in ((560, 62), (800, 122)):
        p.fl([(540 - w, y), (540 + w, y), (540 + w, y + 22), (540 - w, y + 22)], (196, 140, 66))
    p.fl([(0, 1060), (W, 1060), (W, H), (0, H)], (30, 44, 70))
    for i in range(26):
        x, h = i * 42, 40 + 50 * abs(math.sin(i * 2.3))
        if abs(x - 520) > 170:
            p.fl([(x, 1062), (x + 40, 1062), (x + 40, 1062 - h), (x + 30, 1040 - h), (x + 10, 1040 - h), (x, 1062 - h)], (40, 48, 82))
            p.fl([(x + 12, 1050), (x + 22, 1050), (x + 22, 1036), (x + 12, 1036)], (250, 214, 130))
    p.zug(260, 1200, 1.0, (226, 228, 224), (196, 98, 46))
    p.fertig("PARIS", "JEDE STUNDE MIT DEM ÉCLAIR", "paris", (20, 32, 62))


for f in (nizza, alpen, bretagne, provence, normandie, elsass, bordeaux, paris):
    f()
