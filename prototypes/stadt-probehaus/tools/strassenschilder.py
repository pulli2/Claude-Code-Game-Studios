"""Bilder der Verkehrszeichen und Wegweiser (Pillow): python strassenschilder.py ../assets. Schrift: Barlow Semi Condensed (OFL)."""
import json
import math
import os
import sys

from PIL import Image, ImageDraw, ImageFont

ASSETS = sys.argv[1]
ZIEL = os.path.join(ASSETS, "bilder/strassen")
with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "../src/stadt.json"), encoding="utf-8") as datei:
    STADT = json.load(datei)["name"]  # einzige Stelle für den Stadtnamen
with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "strassenverlauf.json"), encoding="utf-8") as datei:
    TEXTE = json.load(datei)["schilder"]  # Ziele aller Wegweiser
BLAU, GELB, ROT, WEISS, SCHWARZ, GRUEN = (0, 72, 148), (250, 196, 0), (190, 16, 26), (244, 244, 240), (16, 16, 18), (0, 110, 70)
SS = 2


class Bild:
    """Zeichenfläche in Schildmaßen (Meter), Ursprung oben links."""

    def __init__(self, name, w, h, grund, px=1024):
        self.k = px * SS / max(w, h)
        self.name, self.w, self.h = name, w, h
        self.im = Image.new("RGB", (round(w * self.k), round(h * self.k)), grund)
        self.d = ImageDraw.Draw(self.im)

    def _(self, *p):
        return [q * self.k for q in p]

    def rahmen(self, farbe, rand, dick, ecke, innen=None):
        k = self.k
        self.d.rounded_rectangle(self._(rand, rand, self.w - rand, self.h - rand), ecke * k, fill=innen, outline=farbe, width=max(round(dick * k), 1))

    def feld(self, x0, y0, x1, y1, farbe, ecke=.05, rand=None, dick=.02):
        self.d.rounded_rectangle(self._(x0, y0, x1, y1), ecke * self.k, fill=farbe, outline=rand, width=max(round(dick * self.k), 1))

    def text(self, x, y, t, hoehe, farbe, anker="lm", fett=False, breit=None):
        """breit: Platz in Metern; längere Namen werden kleiner gesetzt."""
        f = ImageFont.truetype(os.path.join(ASSETS, "schrift/BarlowSemiCondensed-%s.ttf" % ("SemiBold" if fett else "Medium")), round(hoehe * self.k / .70))
        if breit and f.getlength(t) > breit * self.k:
            f = f.font_variant(size=int(f.size * breit * self.k / f.getlength(t)))
        x0, y0, x1, y1 = self.d.textbbox((0, 0), "H", font=f, anchor="ls")
        self.d.text((x * self.k, y * self.k + (y1 - y0) / 2), t, font=f, fill=farbe, anchor=anker[0] + "s")

    def poly(self, pts, farbe):
        self.d.polygon([q * self.k for p in pts for q in p], fill=farbe)

    def linie(self, pts, farbe, dick):
        k = self.k
        self.d.line([(x * k, y * k) for x, y in pts], fill=farbe, width=round(dick * k), joint="curve")

    def kreis(self, x, y, r, farbe):
        self.d.ellipse(self._(x - r, y - r, x + r, y + r), fill=farbe)

    def pfeil(self, x, y, l, winkel, farbe, dick=None):
        """Wegweiserpfeil, Spitze bei (x, y) + l/2 in Richtung winkel (0 = oben, im Uhrzeigersinn)."""
        c, s = math.cos(math.radians(winkel)), math.sin(math.radians(winkel))
        w = (dick or l * .15) / 2
        p = [(-w, l * .5), (w, l * .5), (w, -l * .22), (l * .24, l * .03), (l * .24 + w * .4, -l * .14), (0, -l * .5), (-l * .24 - w * .4, -l * .14), (-l * .24, l * .03), (-w, -l * .22)]
        self.poly([(x + a * c - b * s, y + a * s + b * c) for a, b in p], farbe)

    def flugzeug(self, x, y, g, farbe, winkel=45):
        c, s = math.cos(math.radians(winkel)), math.sin(math.radians(winkel))
        h = [(0, -.5), (.05, -.42), (.055, -.16), (.5, .10), (.5, .19), (.055, .06), (.045, .33), (.17, .43), (.17, .50), (0, .45)]
        p = h + [(-a, b) for a, b in h[::-1]]
        self.poly([(x + g * (a * c - b * s), y + g * (a * s + b * c)) for a, b in p], farbe)

    def zug(self, x, y, g, farbe, grund):
        self.d.rounded_rectangle(self._(x - .30 * g, y - .5 * g, x + .30 * g, y + .28 * g), .12 * g * self.k, fill=farbe)
        self.d.rounded_rectangle(self._(x - .21 * g, y - .33 * g, x + .21 * g, y - .06 * g), .04 * g * self.k, fill=grund)
        for q in (-1, 1):
            self.kreis(x + q * .17 * g, y + .13 * g, .055 * g, grund)
            self.linie([(x + q * .16 * g, y + .30 * g), (x + q * .32 * g, y + .5 * g)], farbe, .07 * g)

    def autobahn(self, x, y, g, farbe):
        """Autobahnzeichen: zwei Fahrbahnen mit Brücke."""
        for q in (-1, 1):
            self.poly([(x + q * .035 * g, y - .5 * g), (x + q * .13 * g, y - .5 * g), (x + q * .40 * g, y + .5 * g), (x + q * .07 * g, y + .5 * g)], farbe)
        self.poly([(x - .5 * g, y - .16 * g), (x + .5 * g, y - .16 * g), (x + .5 * g, y - .05 * g), (x + .36 * g, y - .05 * g), (x + .30 * g, y + .02 * g), (x - .30 * g, y + .02 * g), (x - .36 * g, y - .05 * g), (x - .5 * g, y - .05 * g)], farbe)

    def nummer(self, x, y, t, h, grund=BLAU, schrift=WEISS):
        b = h * (.75 + .5 * len(t))
        self.feld(x, y - h / 2, x + b, y + h / 2, grund, h * .2, schrift, h * .06)
        self.text(x + b / 2, y, t, h * .58, schrift, "mm", True)
        return b

    def fertig(self):
        im = self.im.resize((self.im.width // SS, self.im.height // SS), Image.LANCZOS)
        im.save(os.path.join(ZIEL, self.name + ".png"))


def tafel(name, w, h, grund, rand):
    b = Bild(name, w, h, grund, 1536 if w > 3 else 1024)
    b.rahmen(rand, .05 if w > 3 else .03, .045 if w > 3 else .025, .12 if w > 3 else .06)
    return b


def main():
    os.makedirs(ZIEL, exist_ok=True)
    for k, (o1, o2) in TEXTE["autobahn"].items():
        b = tafel("a_gerade_" + k, 6.6, 3.0, BLAU, WEISS)
        b.nummer(.35, .55, "A 8", .55)
        b.flugzeug(.72, 1.45, .55, WEISS)
        b.text(1.2, 1.45, o1, .38, WEISS, breit=2.75)
        b.text(1.2, 2.25, o2, .38, WEISS, breit=2.75)
        for x in (4.45, 5.22, 5.99):
            b.pfeil(x, 1.55, 1.0, 0, WEISS)
        b.fertig()
    for nr, (o1, o2) in TEXTE["ausfahrten"].items():
        o1, o2 = o1.format(stadt=STADT), o2.format(stadt=STADT)
        b = tafel("a_ausfahrt_" + nr, 6.2, 3.0, BLAU, WEISS)
        b.nummer(.35, .55, nr, .5)
        zug = o1 == "Hauptbahnhof"
        if zug:
            b.zug(.75, 1.42, .55, WEISS, BLAU)
        b.text(1.3 if zug else .4, 1.40, o1, .40, WEISS, breit=2.8 if zug else 3.7)
        b.text(1.3 if zug else .4, 2.22, o2, .40, WEISS, breit=2.8 if zug else 3.7)
        b.pfeil(5.0, 1.6, 2.0, 45, WEISS)
        b.fertig()
        for weit in (1000, 500):
            b = tafel("a_vorweg_%s_%d" % (nr, weit), 4.2, 3.4, BLAU, WEISS)
            b.autobahn(.65, .62, .62, WEISS)
            b.text(1.15, .62, nr, .36, WEISS, fett=True)
            b.text(.38, 1.40, o1, .34, WEISS, breit=2.35)
            b.text(.38, 1.95, o2, .30, WEISS, breit=2.35)
            b.linie([(3.0, 3.0), (3.0, .5)], WEISS, .16)
            b.linie([(3.0, 2.35), (3.62, 1.55)], WEISS, .12)
            b.text(.38, 2.85, "%d m" % weit, .32, WEISS)
            b.fertig()
    for n, ziel in TEXTE["autobahn"].items():  # blaue Wegweiser zu den Auffahrten
        for r, x, w in (("r", 2.18, 90), ("l", .32, -90)):
            b = tafel("w_a8_%s_%s" % (n, r), 2.5, 1.1, BLAU, WEISS)
            x0 = .16 if r == "r" else .66
            b.nummer(x0, .34, "A 8", .30)
            b.text(x0, .78, ziel[0], .20, WEISS, breit=1.68)
            b.pfeil(x, .55, .46, w, WEISS)
            b.fertig()
    for n, t in TEXTE["knoten"].items():
        for r in "rl":
            for k in ("plus", "minus"):  # auf der Hauptstraße: geradeaus und Abzweig
                b = tafel("w_%s_%s_%s" % (n, k, r), 2.5, 1.5, GELB, SCHWARZ)
                b.pfeil(.32, .42, .42, 0, SCHWARZ)
                b.text(.66, .42, t[k], .22, SCHWARZ, breit=1.66)
                b.linie([(.06, .76), (2.44, .76)], SCHWARZ, .02)
                b.pfeil(2.18 if r == "r" else .32, 1.10, .42, 90 if r == "r" else -90, SCHWARZ)
                b.text(.16 if r == "r" else .66, 1.10, t["ab"], .22, SCHWARZ, breit=1.70)
                b.fertig()
            b = tafel("w_%s_ende_%s" % (n, r), 2.5, 1.5, GELB, SCHWARZ)  # r: "plus" liegt rechts
            for y, ziel, rechts in ((.42, t["plus"], r == "r"), (1.10, t["minus"], r != "r")):
                b.pfeil(2.18 if rechts else .32, y, .42, 90 if rechts else -90, SCHWARZ)
                b.text(.16 if rechts else .66, y, ziel, .22, SCHWARZ, breit=1.70)
            b.linie([(.06, .76), (2.44, .76)], SCHWARZ, .02)
            b.fertig()
    for n, t in TEXTE["kreisel"].items():
        blau = t.startswith("A ")
        b = tafel("z_" + n, 1.9, .5, BLAU if blau else GELB, WEISS if blau else SCHWARZ)
        b.text(.10, .25, t, .19, WEISS if blau else SCHWARZ, breit=1.30)
        b.pfeil(1.66, .25, .32, 45, WEISS if blau else SCHWARZ)
        b.fertig()
    b = Bild("kreisverkehr", .6, .6, WEISS, 512)
    b.kreis(.3, .3, .292, BLAU)
    for i in range(3):
        a0 = math.radians(i * 120 - 80)
        pts = [(.3 + .165 * math.cos(a0 - q), .3 + .165 * math.sin(a0 - q)) for q in [j * math.radians(78) / 12 for j in range(13)]]
        b.linie(pts, WEISS, .055)
        x, y = pts[-1]
        dx, dy = math.sin(a0 - math.radians(78)), -math.cos(a0 - math.radians(78))
        b.poly([(x + dx * .10, y + dy * .10), (x - dy * .065, y + dx * .065), (x + dy * .065, y - dx * .065)], WEISS)
    b.fertig()
    for r in "rl":  # Richtungstafel in Kurven
        b = Bild("kurve_" + r, .5, .5, WEISS, 256)
        k = 1 if r == "r" else -1
        b.poly([(.25 + k * q, y) for q, y in ((-.17, .03), (.03, .03), (.20, .25), (.03, .47), (-.17, .47), (0, .25))], ROT)
        b.fertig()
    b = tafel("ausfahrt", 2.6, 1.15, BLAU, WEISS)
    b.text(.18, .58, "Ausfahrt", .30, WEISS)
    b.pfeil(2.18, .58, .72, 45, WEISS)
    b.fertig()
    for n in (1, 2, 3):
        b = Bild("bake%d" % n, .32, 1.05, BLAU)
        for i in range(n):
            y = .80 - i * .27
            b.poly([(.03, y), (.29, y - .17), (.29, y - .06), (.03, y + .11)], WEISS)
        b.fertig()
    for n in ("ortstafel", "ortsende"):
        b = tafel(n, 2.4, 1.0, GELB, SCHWARZ)
        b.text(1.2, .5, STADT, .30, SCHWARZ, "mm", breit=2.05)
        if n == "ortsende":
            b.linie([(.14, .86), (2.26, .14)], ROT, .07)
        b.fertig()
    b = tafel("l_autobahn", 2.2, .8, BLAU, WEISS)
    b.nummer(.62, .40, "A 8", .34)
    b.pfeil(.32, .40, .46, 0, WEISS)
    b.autobahn(1.80, .40, .42, WEISS)
    b.fertig()

    def rund(n, w=.6, innen=WEISS, ring=.13):
        b = Bild(n, w, w, WEISS, 512)
        b.kreis(w / 2, w / 2, w / 2 - .008, ROT)
        b.kreis(w / 2, w / 2, w / 2 - w * ring, innen)
        return b
    for t in (30, 50, 60, 70, 80, 100):
        b = rund("tempo%d" % t)
        b.text(.3, .3, str(t), .215, SCHWARZ, "mm", True)
        b.fertig()
    b = rund("tempo130", .9)
    b.text(.45, .45, "130", .29, SCHWARZ, "mm", True)
    b.fertig()
    b = rund("hoehe")
    b.text(.3, .3, "4,5 m", .115, SCHWARZ, "mm", True)
    b.poly([(.3, .175), (.245, .10), (.355, .10)], SCHWARZ)
    b.poly([(.3, .425), (.245, .50), (.355, .50)], SCHWARZ)
    b.fertig()
    b = Bild("einfahrt_verboten", .6, .6, WEISS, 512)
    b.kreis(.3, .3, .292, ROT)
    b.feld(.09, .245, .51, .355, WEISS, .004)
    b.fertig()

    def formen(n, w, h, pts, farben):
        b = Bild(n, w, h, farben[0], 512)
        cx, cy = sum(p[0] for p in pts) / len(pts), sum(p[1] for p in pts) / len(pts)
        for f, k in farben[1:]:
            b.poly([(cx + (x - cx) * k, cy + (y - cy) * k) for x, y in pts], f)
        return b
    formen("vorfahrt_achten", .9, .78, [(0, 0), (.9, 0), (.45, .78)], [ROT, (WEISS, .64)]).fertig()
    formen("vorfahrtstrasse", .84, .84, [(.42, 0), (.84, .42), (.42, .84), (0, .42)], [WEISS, (SCHWARZ, .955), (WEISS, .925), (SCHWARZ, .67), (GELB, .64)]).fertig()
    b = Bild("fussgaenger", .6, .6, BLAU, 512)
    b.poly([(.3, .06), (.55, .53), (.05, .53)], WEISS)
    b.kreis(.315, .175, .028, SCHWARZ)
    b.linie([(.31, .21), (.295, .33)], SCHWARZ, .055)
    b.linie([(.295, .33), (.345, .39), (.36, .47)], SCHWARZ, .030)
    b.linie([(.295, .33), (.265, .40), (.215, .46)], SCHWARZ, .030)
    b.linie([(.31, .23), (.36, .275), (.385, .31)], SCHWARZ, .022)
    b.linie([(.305, .23), (.262, .28), (.255, .325)], SCHWARZ, .022)
    for i in range(5):
        x = .115 + i * .085
        b.poly([(x, .485), (x + .045, .485), (x + .035, .515), (x - .012, .515)], SCHWARZ)
    b.fertig()
    b = Bild("einbahn", .9, .32, BLAU, 512)
    b.rahmen(WEISS, .015, .012, .03)
    b.poly([(.06, .09), (.68, .09), (.68, .045), (.85, .16), (.68, .275), (.68, .23), (.06, .23)], WEISS)
    b.text(.37, .16, "Einbahnstraße", .062, SCHWARZ, "mm", True)
    b.fertig()
    b = Bild("autobahn", .9, .9, BLAU, 512)
    b.rahmen(WEISS, .02, .018, .05)
    b.autobahn(.45, .45, .66, WEISS)
    b.fertig()
    b = Bild("parken", .6, .6, BLAU, 512)
    b.rahmen(WEISS, .015, .012, .04)
    b.text(.3, .3, "P", .34, WEISS, "mm", True)
    b.fertig()


main()
