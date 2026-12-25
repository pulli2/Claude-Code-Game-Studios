"""Bilder für Bildschirme, Tafeln, Plakate und Karten der drei Wachen, dazu die Beklebung der Einsatzfahrzeuge.
Aufruf: python bilder.py <lage.json> <ordner mit Spielbildern> <zielordner>. Fotos sind Aufnahmen aus dem Spiel selbst."""
import json
import math
import os
import random
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont

HIER = os.path.dirname(os.path.abspath(__file__))
NACHT, BLAU, HELL, WEISS, GRAU, ROT, GELB, GRUEN = "#0b1626", "#1d6fd8", "#7fb4ef", "#eef3f8", "#8b99a9", "#d8352a", "#f2b632", "#3bb273"
LAGE, FOTOS, ZIEL = {}, "", ""


def schrift(g, n="Barlow-Medium"):
    return ImageFont.truetype(os.path.join(HIER, "schriften", n + ".ttf"), int(g))


F = lambda g: schrift(g, "Barlow-Bold")
H = lambda g: schrift(g, "Barlow-SemiBold")
N = lambda g: schrift(g)


def neu(w, h, c):
    im = Image.new("RGB", (w, h), c)
    return im, ImageDraw.Draw(im)


def sichern(im, name, q=88):
    im.convert("RGB").save(os.path.join(ZIEL, name + ".jpg"), quality=q)


def foto(name, w, h, zoom=1.0, cx=.5, cy=.5):
    im = Image.open(os.path.join(FOTOS, name + ".jpg")).convert("RGB")
    k = max(w / im.width, h / im.height) * zoom
    im = im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS)
    x, y = round((im.width - w) * cx), round((im.height - h) * cy)
    return im.crop((x, y, x + w, y + h))


def koerner(im, s, seed=1):
    a = np.asarray(im).astype(np.int16)
    n = np.random.default_rng(seed).normal(0, s, a.shape[:2])[..., None]
    return Image.fromarray(np.clip(a + n, 0, 255).astype(np.uint8))


# ---- Karte ----------------------------------------------------------------------------------------------------------------
def karte(w, h, mitte, breite_m, dunkel=True, marken=(), route=None):
    """Stadtplan aus lage.json; Norden (+x) oben, Osten (+z) rechts."""
    s = 2
    c = dict(land="#101c2b", block="#1a2a3d", wasser="#0a2f4a", strasse="#33475d", haupt="#5d7690", bahn="#7a4a52", gruen="#14302a") if dunkel else dict(land="#eee9dc", block="#ddd3c1", wasser="#a9d3e2", strasse="#ffffff", haupt="#f3c768", bahn="#a0726a", gruen="#cfe0b4")
    im, d = neu(w * s, h * s, c["land"])
    k = w * s / breite_m
    P = lambda x, z: ((z - mitte[1]) * k + w * s / 2, (mitte[0] - x) * k + h * s / 2)
    def box(x0, z0, x1, z1, f):
        a, b = P(x0, z0), P(x1, z1)
        d.rectangle([min(a[0], b[0]), min(a[1], b[1]), max(a[0], b[0]), max(a[1], b[1])], fill=f)
    kueste = [(-250 - max(0, abs(z) - 480) * .30 + 14 * math.sin(z / 90), z) for z in range(-4000, 4001, 40)]
    d.polygon([P(x, z) for x, z in kueste] + [P(-4000, 4000), P(-4000, -4000)], fill=c["wasser"])
    for i in range(-3, 16):                                      # Häuserblöcke im Raster 80 x 60
        for j in range(-14, 15):
            x, z = 25 + i * 80, 23 + j * 66
            r = math.hypot(x - 330, z)
            if x < -120 or r > 800:
                continue
            f = c["gruen"] if (i * 7 + j * 13) % 17 == 0 else c["block"]
            box(x - 31, z - 25, x + 31, z + 25, f)
    for n, l in LAGE.get("strassen_xz", {}).items():
        pts = [P(*p[:2]) for p in (l if isinstance(l, list) and l and isinstance(l[0], list) else [])]
        if len(pts) > 1:
            b = (26 if "A 8" in n or "utobahn" in n else 16) * k
            d.line(pts, fill=c["haupt"], width=max(3, round(b)), joint="curve")
    for a in ((-181, -584, -181, 568), (-15, -900, -15, 900), (1000, -500, 1000, 500)):
        d.line([P(a[0], a[1]), P(a[2], a[3])], fill=c["haupt"], width=max(3, round(14 * k)))
    d.line([P(-181, 0), P(985, 0)], fill=c["haupt"], width=max(3, round(16 * k)))
    if route:
        d.line([P(*p) for p in route], fill=BLAU, width=max(6, round(12 * k)), joint="curve")
    im = im.resize((w, h), Image.LANCZOS)
    d = ImageDraw.Draw(im)
    for x, z, t, f in marken:
        a, b = P(x, z)
        a, b = a / s, b / s
        r = h / 60
        d.ellipse([a - r * 1.5, b - r * 1.5, a + r * 1.5, b + r * 1.5], outline=f, width=max(2, round(r / 4)))
        d.ellipse([a - r * .8, b - r * .8, a + r * .8, b + r * .8], fill=f)
        if t:
            g = H(h / 26)
            tw = d.textlength(t, g)
            d.rounded_rectangle([a + r * 2, b - h / 34, a + r * 2 + tw + 14, b + h / 34], 5, fill=NACHT if dunkel else "#ffffff")
            d.text((a + r * 2 + 7, b), t, font=g, fill=WEISS if dunkel else "#1b2733", anchor="lm")
    return im


# ---- Bildschirme --------------------------------------------------------------------------------------------------------------
def kopf(d, w, titel, rechts="21:40", farbe=NACHT, h=54):
    d.rectangle([0, 0, w, h], fill=farbe)
    d.text((20, h / 2), titel, font=F(h * .5), fill=WEISS, anchor="lm")
    d.text((w - 20, h / 2), rechts, font=H(h * .42), fill=HELL, anchor="rm")


def person(d, x, y, w, h, f="#9fb0c2", bg="#cfd8e2"):
    d.rectangle([x, y, x + w, y + h], fill=bg)
    d.ellipse([x + w * .32, y + h * .18, x + w * .68, y + h * .58], fill=f)
    d.pieslice([x + w * .12, y + h * .62, x + w * .88, y + h * 1.5], 180, 360, fill=f)


def zeilen(d, x, y, l, g, f="#26323f", ab=1.5):
    for t in l:
        d.text((x, y), t, font=N(g) if not t.startswith("*") else H(g), fill=f)
        d.text((x, y), "", font=N(g))
        y += g * ab
    return y


def mon_akte():
    w, h = 1024, 600
    im, d = neu(w, h, "#e9edf2")
    kopf(d, w, "Vorgang 2612-0417  ·  Einbruch Juwelier")
    d.rectangle([0, 54, 200, h], fill="#d5dde6")
    for i, t in enumerate(("Übersicht", "Beteiligte", "Spuren", "Lichtbilder", "Verlauf", "Druck")):
        if i == 0:
            d.rectangle([0, 70 + i * 44, 200, 110 + i * 44], fill=BLAU)
        d.text((22, 90 + i * 44), t, font=H(21), fill=WEISS if i == 0 else "#33424f", anchor="lm")
    person(d, 230, 84, 130, 160)
    y = 84
    for a, b in (("Tatort", "Uhrengeschäft, Altbaustraße 14"), ("Tatzeit", "24.12., 02:10 bis 02:25 Uhr"), ("Schaden", "38 Uhren, Vitrine, Rückfenster"), ("Zeugen", "1, Bäckerei gegenüber"), ("Sachbearbeitung", "Kripo, Zimmer 2.07")):
        d.text((385, y), a, font=N(18), fill="#6c7a88")
        d.text((545, y), b, font=H(20), fill="#1b2733")
        y += 33
    d.rectangle([230, 268, w - 24, 300], fill="#c7d2de")
    for x, t in ((242, "Zeit"), (350, "Eintrag"), (820, "Von")):
        d.text((x, 284), t, font=H(18), fill="#33424f", anchor="lm")
    for i, (a, b, c) in enumerate((("02:31", "Alarm der Einbruchmeldeanlage, Wagen 11 unterwegs", "Zentrale"), ("02:36", "Wagen 11 am Ort, Rückfenster offen, niemand im Laden", "Wagen 11"), ("03:05", "Spurensicherung: Schuhabdruck Größe 43, Glassplitter", "KTU"), ("08:20", "Zeuge meldet hellen Transporter ohne Kennzeichen", "Wache"), ("11:45", "Kamera Hauptbahnhof angefordert", "Kripo"), ("16:10", "Transporter am Hafen gesehen, Fahndung läuft", "Wagen 17"))):
        yy = 304 + i * 44
        d.rectangle([230, yy, w - 24, yy + 42], fill="#ffffff" if i % 2 else "#f4f7fa")
        d.text((242, yy + 21), a, font=H(18), fill="#1b2733", anchor="lm"), d.text((350, yy + 21), b, font=N(18), fill="#1b2733", anchor="lm"), d.text((820, yy + 21), c, font=N(18), fill="#51606e", anchor="lm")
    sichern(im, "mon_akte")


def mon_einsatz():
    w, h = 1024, 600
    im, d = neu(w, h, "#0e1a29")
    kopf(d, w, "Einsatzliste", "25.12.  21:40")
    E = [("P1", ROT, "Verkehrsunfall, eine Person verletzt", "Küstenstraße Ost, Brücke", "11, 17", "am Ort"), ("P2", GELB, "Ladendieb festgehalten", "Allee, Kaufhaus", "14", "unterwegs"), ("P3", GRUEN, "Lautstärke, Feier im Hof", "Schulviertel", "20", "angenommen"), ("P2", GELB, "Hilflose Person", "Hauptbahnhof, Gleis 4", "", "offen"),
         ("P3", GRUEN, "Fundfahrrad abholen", "Strandbar", "", "offen"), ("P2", GELB, "Fahrzeug blockiert Zufahrt", "Krankenhaus", "23", "am Ort"), ("P3", GRUEN, "Streife zu Fuß", "Sunrock Plaza", "25, 26", "laufend")]
    for i, (p, f, a, b, c, s) in enumerate(E):
        y = 68 + i * 74
        d.rounded_rectangle([14, y, w - 14, y + 66], 6, fill="#17273a")
        d.rounded_rectangle([14, y, 78, y + 66], 6, fill=f)
        d.text((46, y + 33), p, font=F(28), fill=NACHT, anchor="mm")
        d.text((96, y + 12), a, font=H(24), fill=WEISS), d.text((96, y + 41), b, font=N(18), fill=HELL)
        d.text((740, y + 33), c, font=F(26), fill=WEISS, anchor="lm"), d.text((w - 34, y + 33), s, font=H(20), fill=f if s == "am Ort" else GRAU, anchor="rm")
    sichern(im, "mon_einsatz")


def mon_karten():
    M = [(505, 353, "Wache", WEISS), (130, 610, "11", BLAU), (90, 660, "17", BLAU), (330, -20, "14", GELB), (560, 480, "20", GRUEN), (720, -180, "23", GELB), (20, 60, "25", GRUEN)]
    im = karte(1024, 578, (360, 180), 1500, True, M, [(505, 353), (505, 440), (130, 440), (130, 610)])
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, 1024, 44], fill=NACHT), d.text((16, 22), "Lagekarte  ·  8 Fahrzeuge im Dienst", font=H(24), fill=WEISS, anchor="lm")
    sichern(im, "mon_karte")
    im = karte(1024, 578, (900, 300), 4600, True, [(505, 353, "Polizei", BLAU), (265, -309, "Feuerwehr", ROT), (705, -219, "Klinik", WEISS), (1560, -1500, "Flughafen", GELB), (640, 2030, "A 8", GRUEN)])
    sichern(im, "mon_karte_2")


def kameras():
    def feld(im, t, n):
        d = ImageDraw.Draw(im)
        d.text((10, 6), t, font=H(20), fill="#ffffff", stroke_width=2, stroke_fill="#000000"), d.text((im.width - 10, 6), "25.12. 21:40:%02d" % n, font=H(18), fill="#ffffff", anchor="ra", stroke_width=2, stroke_fill="#000000")
        return im
    def ueberwachung(n, w, h, **k):
        im = ImageEnhance.Color(foto(n, w, h, **k)).enhance(.45)
        return koerner(ImageEnhance.Brightness(im).enhance(.8), 6, len(n))
    im = Image.new("RGB", (1024, 578), "#000000")
    for i, (n, t) in enumerate((("strassen_kreuzung", "K 03  Kreuzung Allee"), ("z_platz2", "K 07  Sunrock Plaza"), ("zeile_ost", "K 12  Altbaustraße"), ("strassen_unterfuehrung", "K 15  Unterführung"))):
        im.paste(feld(ueberwachung(n, 509, 286), t, 11 + i), ((i % 2) * 515, (i // 2) * 292))
    sichern(im, "mon_kamera")
    sichern(feld(ueberwachung("strassen_autobahn", 1024, 578), "K 21  Autobahn A 8, Ausfahrt 2", 14), "mon_kamera_2")
    sichern(feld(ueberwachung("strasse", 1024, 578), "K 09  Altbaustraße Süd", 15), "mon_kamera_3")


def mon_login():
    im, d = neu(1024, 600, "#0d2036")
    for i in range(40):
        d.arc([512 - i * 26, 300 - i * 26, 512 + i * 26, 300 + i * 26], 200, 340, fill="#12304f", width=2)
    d.rounded_rectangle([332, 190, 692, 430], 12, fill="#16304c")
    d.text((512, 232), "Polizei Sunrock City", font=F(32), fill=WEISS, anchor="mm")
    for y, t in ((282, "Dienstnummer"), (334, "Kennwort")):
        d.rounded_rectangle([362, y - 20, 662, y + 20], 6, fill="#e9edf2"), d.text((378, y), t, font=N(20), fill="#7a8794", anchor="lm")
    d.rounded_rectangle([362, 366, 662, 406], 6, fill=BLAU), d.text((512, 386), "Anmelden", font=H(22), fill=WEISS, anchor="mm")
    sichern(im, "mon_login")


def fingerabdruck(g, seed):
    """Papillarlinien aus einem Richtungsfeld mit Wirbel."""
    y, x = np.mgrid[-1:1:g * 1j, -1:1:g * 1j]
    r = np.random.default_rng(seed)
    a, b = r.uniform(-.1, .1), r.uniform(-.15, .1)
    q = np.hypot((x - a) * 1.25, (y - b) * (1 + .35 * (y > b)))
    f = q * 46 + 1.6 * np.arctan2(y - b, x - a) + 1.3 * np.sin(x * 5 + seed) + 1.1 * np.sin(y * 6)
    l = (np.sin(f) > -.1).astype(float)
    l *= np.hypot(x * 1.35, y) < .95
    k = r.random((g // 6 + 1, g // 6 + 1))
    k = np.asarray(Image.fromarray((k * 255).astype(np.uint8)).resize((g, g), Image.BICUBIC)) / 255
    return Image.fromarray((255 - l * np.clip(k * 1.6, 0, 1) * 215).astype(np.uint8)).filter(ImageFilter.GaussianBlur(.8))


def mon_finger():
    im, d = neu(1024, 600, "#e9edf2")
    kopf(d, 1024, "Fingerabdruckvergleich")
    for i, t in enumerate(("Spur 04, Vitrine", "Datei 88 213")):
        x = 40 + i * 400
        im.paste(fingerabdruck(360, 3).rotate(i * 7, fillcolor=255), (x, 90))
        d.rectangle([x, 90, x + 360, 450], outline="#8b99a9", width=2)
        d.text((x, 470), t, font=H(24), fill="#1b2733")
        for k in range(9):
            r = random.Random(k)
            a, b = x + 90 + r.random() * 180, 160 + r.random() * 220
            d.ellipse([a - 8, b - 8, a + 8, b + 8], outline=ROT, width=3)
    d.text((840, 110), "9 von 12", font=F(44), fill=GRUEN), d.text((840, 165), "Merkmale", font=N(24), fill="#33424f")
    d.text((840, 240), "Prüfung durch", font=N(20), fill="#6c7a88"), d.text((840, 266), "zweite Person", font=N(20), fill="#6c7a88"), d.text((840, 292), "steht aus", font=H(22), fill=ROT)
    sichern(im, "mon_finger")


def mon_uebrige():
    im = koerner(ImageEnhance.Brightness(ImageEnhance.Color(foto("og_kino1_direktion_0", 800, 480)).enhance(.3)).enhance(.7), 6)
    d = ImageDraw.Draw(im)
    d.text((14, 10), "Vernehmung 1   REC", font=H(26), fill="#ffffff", stroke_width=2, stroke_fill="#000000"), d.ellipse([770, 18, 786, 34], fill=ROT)
    sichern(im, "mon_vernehmung")
    im, d = neu(1280, 720, "#0d2036")                            # Aufruf im Wartebereich
    d.rectangle([0, 0, 1280, 110], fill=BLAU), d.text((50, 55), "Bitte Nummer ziehen", font=F(54), fill=WEISS, anchor="lm"), d.text((1230, 55), "21:40", font=F(54), fill=WEISS, anchor="rm")
    for i, (a, b) in enumerate((("042", "Tresen"), ("041", "Zimmer 1.04"), ("C 07", "Kripo, 2. Stock"))):
        y = 150 + i * 150
        d.rounded_rectangle([50, y, 1230, y + 128], 14, fill="#16304c" if i else "#f2b632")
        d.text((90, y + 64), a, font=F(84), fill=WEISS if i else NACHT, anchor="lm"), d.text((420, y + 64), b, font=H(56), fill=WEISS if i else NACHT, anchor="lm")
    d.text((50, 660), "Bei Gefahr sofort melden, nicht warten.", font=H(36), fill=HELL, anchor="lm")
    sichern(im, "mon_warte")
    im = foto("z_luft", 1280, 720)                               # Stadtfernsehen
    d = ImageDraw.Draw(im)
    d.rectangle([0, 560, 1280, 640], fill="#b3201c"), d.text((40, 600), "Einbruch in der Altbaustraße: Polizei sucht hellen Transporter", font=F(38), fill=WEISS, anchor="lm")
    d.rectangle([0, 640, 1280, 720], fill=NACHT), d.text((40, 680), "Heute Nacht klar, 14 Grad  ·  Ring frei  ·  Badesteg am Wochenende gesperrt", font=H(30), fill=WEISS, anchor="lm")
    d.rounded_rectangle([1080, 36, 1244, 96], 8, fill="#b3201c"), d.text((1162, 66), "SUNROCK 1", font=F(28), fill=WEISS, anchor="mm")
    sichern(im, "mon_nachrichten")


# ---- Tafeln und Plakate -------------------------------------------------------------------------------------------------------------
def handschrift(d, x, y, t, g, f="#1c3f91"):
    d.text((x, y), t, font=schrift(g, "PatrickHand"), fill=f)


def tafeln():
    r = random.Random(3)
    def weisswand(w, h):
        im = koerner(Image.new("RGB", (w, h), "#f5f6f5"), 1.2)
        s = Image.new("L", (w, h), 0)
        q = ImageDraw.Draw(s)
        for _ in range(26):
            x, y = r.randrange(w), r.randrange(h)
            q.line([(x, y), (x + r.randrange(60, 300), y + r.randrange(-30, 30))], fill=r.randrange(8, 20), width=r.randrange(14, 40))
        im.paste("#b9c3cf", (0, 0), s.filter(ImageFilter.GaussianBlur(9)))
        return im, ImageDraw.Draw(im)
    im, d = weisswand(1280, 896)
    handschrift(d, 40, 20, "Dienstplan  KW 52", 64)
    T = ("Mo", "Di", "Mi", "Do", "Fr", "Sa", "So")
    for i in range(8):
        d.line([(210 + i * 148, 120), (210 + i * 148, 720)], fill="#3b4a5a", width=3)
    for j in range(7):
        d.line([(40, 120 + j * 100), (1246, 120 + j * 100)], fill="#3b4a5a", width=3)
    for i, t in enumerate(T):
        handschrift(d, 252 + i * 148, 134, t, 50, "#c22a22")
    for j, n in enumerate(("Wagen 11", "Wagen 14", "Wagen 17", "Wagen 20", "Wache")):
        handschrift(d, 48, 240 + j * 100, n, 40, "#20262c")
        for i in range(7):
            handschrift(d, 226 + i * 148 + r.randrange(-5, 6), 236 + j * 100 + r.randrange(-6, 7), r.choice(("Früh", "Spät", "Nacht", "frei", "Früh", "Spät")), 42, r.choice(("#1c3f91", "#1c3f91", "#197a43")))
    handschrift(d, 50, 750, "Heiligabend: danke an alle, die getauscht haben!", 50, "#197a43"), handschrift(d, 50, 815, "Kaffeekasse: es fehlen 12,40", 46, "#c22a22")
    sichern(im, "tafel_dienst")

    im, d = weisswand(1536, 890)
    handschrift(d, 40, 20, "Lage Hafen, heute 22:30", 74, "#c22a22")
    K = karte(720, 640, (60, 300), 900, False)
    im.paste(K, (780, 180)), d.rectangle([780, 180, 1500, 820], outline="#3b4a5a", width=3)
    for p, t in (((980, 330), "11"), ((1290, 420), "17"), ((1120, 640), "41")):
        d.ellipse([p[0] - 34, p[1] - 34, p[0] + 34, p[1] + 34], outline="#c22a22", width=6), handschrift(d, p[0] - 20, p[1] - 28, t, 46, "#c22a22")
    d.line([(1010, 350), (1100, 420), (1130, 540)], fill="#1c3f91", width=7), d.polygon([(1130, 565), (1114, 530), (1146, 530)], fill="#1c3f91")
    for i, t in enumerate(("1. Zufahrt Nord: Wagen 11", "2. Uferstraße: Wagen 17", "3. Bus 41 wartet verdeckt", "Heller Transporter, 2 Personen", "Funk: Kanal 4", "Zugriff nur auf Ansage!")):
        handschrift(d, 50, 180 + i * 104, t, 58, "#c22a22" if i == 5 else "#1c3f91")
    sichern(im, "tafel_einsatz")

    def kork(w, h):
        a = np.random.default_rng(5).normal(0, 1, (h // 3 + 1, w // 3 + 1))
        g = Image.fromarray(np.clip(150 + a * 26, 0, 255).astype(np.uint8)).resize((w, h), Image.BICUBIC)
        im = Image.merge("RGB", [g.point(lambda v, k=k: int(min(255, v * k))) for k in (1.24, .90, .58)])
        return im, ImageDraw.Draw(im)
    def zettel(im, q, x, y, w=0):
        q = q.convert("RGBA").rotate(w, expand=True, resample=Image.BICUBIC)
        s = Image.new("RGBA", q.size, (0, 0, 0, 0))
        s.putalpha(q.getchannel("A").point(lambda v: v * 90 // 255))
        im.paste("#20140a", (x + 7, y + 9), s.filter(ImageFilter.GaussianBlur(4)).getchannel("A")), im.paste(q, (x, y), q)
    def abzug(n, w, h, t="", **k):
        q = Image.new("RGB", (w, h), "#fbfaf5")
        q.paste(foto(n, w - 20, h - (54 if t else 20), **k), (10, 10))
        if t:
            handschrift(ImageDraw.Draw(q), 14, h - 44, t, 32, "#20262c")
        return q
    def notiz(l, w, h, f="#f7e27c", g=34):
        q = Image.new("RGB", (w, h), f)
        for i, t in enumerate(l):
            handschrift(ImageDraw.Draw(q), 14, 10 + i * g * 1.15, t, g, "#20262c")
        return q
    im, d = kork(1280, 1000)
    O = [(abzug("front_uhren", 330, 270, "Tatort, 24.12."), 60, 50, 3), (abzug("fassade_salon_nah", 300, 240, "Rückfenster"), 480, 40, -4), (abzug("strassen_unterfuehrung", 340, 260, "Transporter?"), 880, 90, 2), (notiz(("Größe 43", "Glas an der Sohle"), 260, 150), 90, 400, -5), (abzug("z_platz2", 320, 250, "02:52 Uhr"), 470, 380, 2),
         (notiz(("Wer kannte", "die Alarmanlage?"), 270, 150, "#f2a7a0"), 910, 440, 4), (abzug("laden_uhren", 330, 260, "38 Uhren fehlen"), 70, 650, -2), (notiz(("Hafen 22:30", "Übergabe?"), 250, 150, "#a9d8b0", 42), 520, 720, 3)]
    p1 = Image.new("RGB", (240, 300), "#fbfaf5")
    person(ImageDraw.Draw(p1), 12, 12, 216, 230, "#4a535c", "#b7bfc7"), handschrift(ImageDraw.Draw(p1), 20, 250, "unbekannt", 36, "#20262c")
    O.append((p1, 920, 660, -3))
    N_ = []
    for q, x, y, wi in O:
        zettel(im, q, x, y, wi), N_.append((x + q.width // 2 + 6, y + 22))
    d = ImageDraw.Draw(im)
    for a, b in ((0, 1), (0, 3), (1, 4), (2, 4), (4, 8), (6, 7), (7, 8), (5, 0)):
        d.line([N_[a], N_[b]], fill="#b81f1a", width=5)
    for x, y in N_:
        d.ellipse([x - 11, y - 11, x + 11, y + 11], fill="#c9241d"), d.ellipse([x - 6, y - 8, x, y - 2], fill="#ee8a84")
    sichern(im, "tafel_fall")

    im, d = kork(1280, 853)
    P = [(notiz(("Sommerfest am Strand", "Wer bringt den Grill?", "Liste liegt am Tresen"), 380, 210, "#f7e27c", 38), 60, 50, -2), (abzug("b_spielplatz2", 330, 250, "Schulbesuch Mai"), 500, 40, 2), (notiz(("Fahrrad zu verkaufen,", "28 Zoll, wenig gefahren", "Zimmer 1.04"), 340, 190, "#ffffff", 36), 890, 60, 3), (abzug("strassen_steinbruecke", 340, 260, "Betriebsausflug"), 80, 420, 3), (notiz(("Erste Hilfe Kurs", "Do 14 Uhr", "Besprechung"), 300, 190, "#a9d8b0", 42), 500, 400, -3), (abzug("garten", 320, 250, "Gartenaktion"), 880, 420, -2), (notiz(("Fundkatze sucht", "Zuhause!"), 260, 140, "#f2a7a0", 40), 520, 640, 2)]
    for q, x, y, wi in P:
        zettel(im, q, x, y, wi)
        ImageDraw.Draw(im).ellipse([x + q.width // 2 - 9, y + 12, x + q.width // 2 + 9, y + 30], fill=r.choice(("#1d6fd8", "#c9241d", "#e0a21a")))
    sichern(im, "tafel_pinnwand")
    K = karte(1200, 1200, (420, 60), 2100, False, [(505, 353, "Polizei", BLAU), (265, -309, "Feuerwehr", ROT), (705, -219, "Krankenhaus", GRUEN), (1010, 22, "Hauptbahnhof", "#333333"), (-222, 40, "Strandbar", "#e0a21a"), (585, 593, "Schulviertel", "#777777"), (505, -489, "Altbaustraße", "#777777")])
    d = ImageDraw.Draw(K)
    d.rectangle([0, 0, 1200, 84], fill="#16304c"), d.text((30, 42), "Sunrock City  ·  Bezirke 1 bis 6", font=F(46), fill=WEISS, anchor="lm")
    for i, (x, y) in enumerate(((330, 330), (640, 300), (900, 380), (300, 760), (620, 800), (900, 760))):
        d.text((x, y), str(i + 1), font=F(90), fill="#b86a3a", anchor="mm")
    d.line([(450, 84), (470, 1010)], fill="#b86a3a", width=4), d.line([(780, 84), (770, 1010)], fill="#b86a3a", width=4), d.line([(0, 560), (1200, 560)], fill="#b86a3a", width=4)
    sichern(K, "karte_stadt")


def plakat(name, foto_name, farbe, titel, zeilen_, fuss, w=840, h=1200, **k):
    im = foto(foto_name, w, h, **k)
    v = Image.linear_gradient("L").resize((w, h))
    im.paste(farbe, (0, 0), v.point(lambda x: min(255, int(max(0, x - 60) * 1.75))))
    d = ImageDraw.Draw(im)
    y = h - 170 - len(zeilen_) * 52 - len(titel) * 104
    for t in titel:
        g = 104
        while d.textlength(t, F(g)) > w - 100:
            g -= 4
        d.text((50, y), t, font=F(g), fill=WEISS)
        y += g * 1.02
    y += 18
    for t in zeilen_:
        d.text((52, y), t, font=H(38), fill="#e3ebf4")
        y += 50
    d.rectangle([50, h - 104, w - 50, h - 100], fill=GELB), d.text((52, h - 66), fuss, font=H(34), fill=WEISS, anchor="lm")
    sichern(im, name)


def plakate():
    plakat("plakat_notruf", "strassen_stadt", "#0d2a4a", ["Im Notfall", "112"], ["Wo ist es passiert?", "Was ist passiert?", "Wie viele Verletzte?", "Warten auf Rückfragen."], "Polizei Sunrock City", zoom=1.1)
    plakat("plakat_schutz", "zeile_west", "#123a34", ["Fenster zu,", "Tür zweimal zu."], ["Kostenlose Beratung zum", "Schutz vor Einbruch.", "Jeden Dienstag, Zimmer 1.04"], "Polizei Sunrock City")
    im, d = neu(840, 1200, "#f3f1ea")
    d.rectangle([0, 0, 840, 150], fill="#16304c"), d.text((50, 75), "Ihre Rechte", font=F(84), fill=WEISS, anchor="lm")
    y = 190
    for i, l in enumerate((("Sie dürfen schweigen.",), ("Sie dürfen jederzeit mit", "einem Anwalt sprechen."), ("Sie dürfen eine Vertrauens-", "person anrufen."), ("Sie bekommen Wasser,", "Essen und eine Decke."), ("Sie bekommen einen Arzt,", "wenn Sie einen brauchen."))):
        d.ellipse([50, y, 122, y + 72], fill=BLAU), d.text((86, y + 36), str(i + 1), font=F(44), fill=WEISS, anchor="mm")
        for t in l:
            d.text((150, y + 8), t, font=H(46), fill="#1b2733")
            y += 58
        y += 78
    sichern(im, "plakat_rechte")
    im, d = neu(700, 900, "#f7f2e4")
    d.rectangle([28, 28, 672, 872], outline="#a98a45", width=6), d.rectangle([42, 42, 658, 858], outline="#a98a45", width=2)
    c = lambda y, t, g, f="#2a2a2a", n="Playfair": d.text((350, y), t, font=schrift(g, n), fill=f, anchor="mm")
    c(150, "Urkunde", 84, "#16304c"), c(270, "Für zwanzig Jahre Dienst", 34), c(320, "in der Stadt am Meer", 34), c(430, "Leitung der Wache", 46, "#16304c"), c(490, "Sunrock City", 38)
    for i in range(24):
        a = math.tau * i / 24
        d.polygon([(350 + 78 * math.cos(a), 680 + 78 * math.sin(a)), (350 + 60 * math.cos(a + .13), 680 + 60 * math.sin(a + .13)), (350 + 60 * math.cos(a - .13), 680 + 60 * math.sin(a - .13))], fill="#c4a04c")
    d.ellipse([286, 616, 414, 744], fill="#c4a04c"), d.ellipse([298, 628, 402, 732], outline="#f7f2e4", width=4)
    sichern(im, "urkunde")
    for i, (n, z) in enumerate((("strassen_steinbruecke", 1.0), ("z_luft", 1.2), ("strasse", 1.0), ("zentrum_von_oben_nah", 1.0))):
        q = ImageEnhance.Contrast(ImageEnhance.Color(foto(n, 1040, 715, zoom=z)).enhance(.0 if i in (0, 2) else .85)).enhance(1.08)
        im = Image.new("RGB", (1040, 715), "#f3f0e8")
        im.paste(q.resize((900, 575)), (70, 70))
        sichern(im, f"foto_wache_{i + 1}")


# ---- Beklebung ------------------------------------------------------------------------------------------------------------------------
class Folie:
    """Beklebung als Tafel mit vier Bahnen von L x L/2 Metern (Aufbau wie in src/shaders/folie.gdshader). Gezeichnet wird in Metern."""

    def __init__(self, L, px=2048):
        self.L, self.k = L, px / L
        self.im = Image.new("RGBA", (px, px * 2), (255, 255, 255, 0))
        self.d = ImageDraw.Draw(self.im)
        self.b = px / 2                                          # Höhe einer Bahn in Bildpunkten

    def seite(self, s, l, z):
        """l: Meter hinter der Front, z: Höhe. Seite 0: Front links im Bild, Seite 1: Front rechts."""
        x = l if s == 0 else self.L - l
        return x * self.k, (s + 1) * self.b - z * self.k

    def oben(self, l, x):
        return l * self.k, 2.5 * self.b + x * self.k

    def stirn(self, heck, x, z):
        return (self.L * (.75 if heck else .25) + x) * self.k, 4 * self.b - z * self.k

    def feld(self, s, P, f):
        self.d.polygon([self.seite(s, *p) for p in P], fill=f)

    def band(self, l0, l1, z0, z1, f, schraeg=0.0):
        for s in (0, 1):
            self.feld(s, [(l0, z0), (l1, z0), (l1 + schraeg, z1), (l0 + schraeg, z1)], f)

    def schrift(self, s, l, z, t, h, f, font="Barlow-Bold"):
        """Text mit Versalhöhe h, Mitte bei (l, z)."""
        self.d.text(self.seite(s, l, z), t, font=schrift(h * self.k / .70, font), fill=f, anchor="mm")

    def stern(self, s, l, z, r):
        stern(self.d, *self.seite(s, l, z), r * self.k)

    def gedreht(self, p, t, h, f, grad, font="Barlow-Bold"):
        g = schrift(h * self.k / .70, font)
        w = int(self.d.textlength(t, g)) + 8
        q = Image.new("RGBA", (w, int(h * self.k * 1.6)), (255, 255, 255, 0))
        ImageDraw.Draw(q).text((w / 2, q.height / 2), t, font=g, fill=f, anchor="mm")
        q = q.rotate(grad, expand=True, resample=Image.BICUBIC)
        self.im.alpha_composite(q, (int(p[0] - q.width / 2), int(p[1] - q.height / 2)))

    def fertig(self, name):
        self.im.save(os.path.join(ZIEL, name + ".png"))


PBLAU, NEON, NROT = "#0b3f9c", "#d6e600", "#e02a14"


def folien():
    # Streifenwagen: blaues Band mit neongelber Kante, hinten Schachbrett
    f = Folie(4.84)
    f.band(.10, 4.84, .40, .74, PBLAU), f.band(.10, 4.84, .75, .785, NEON)
    for s in (0, 1):
        for i in range(4):
            for j in range(2):
                f.feld(s, [(3.92 + i * .23, .40 + j * .17), (4.15 + i * .23, .40 + j * .17), (4.15 + i * .23, .57 + j * .17), (3.92 + i * .23, .57 + j * .17)], NEON if (i + j) % 2 else PBLAU)
        f.schrift(s, 2.40, .565, "POLIZEI", .20, "#ffffff")
        f.stern(s, 1.05, .87, .085) if False else None
        f.schrift(s, 3.62, .86, "112", .085, PBLAU)
        f.stern(s, 3.33, .865, .075)
    f.d.polygon([f.oben(.25, -.62), f.oben(1.30, -.70), f.oben(1.30, -.48), f.oben(.25, -.34)], fill=PBLAU), f.d.polygon([f.oben(.25, .62), f.oben(1.30, .70), f.oben(1.30, .48), f.oben(.25, .34)], fill=PBLAU)
    f.gedreht(f.oben(.78, 0), "POLIZEI", .15, PBLAU, -90)
    f.gedreht(f.oben(2.9, 0), "SR 11", .34, "#10151c", -90)
    f.d.text(f.stirn(1, 0, .985), "POLIZEI", font=schrift(.075 * f.k / .7, "Barlow-Bold"), fill=PBLAU, anchor="mm") if False else None
    f.fertig("folie_polizei")
    # Mannschaftsbus
    f = Folie(6.81)
    f.band(.2, 6.81, .72, 1.12, PBLAU), f.band(.2, 6.81, 1.135, 1.185, NEON)
    for s in (0, 1):
        for i in range(5):
            for j in range(2):
                f.feld(s, [(5.66 + i * .24, .72 + j * .20), (5.90 + i * .24, .72 + j * .20), (5.90 + i * .24, .92 + j * .20), (5.66 + i * .24, .92 + j * .20)], NEON if (i + j) % 2 else PBLAU)
        f.schrift(s, 4.0, .915, "POLIZEI", .25, "#ffffff"), f.stern(s, 5.95, 1.72, .22), f.schrift(s, 4.0, 1.85, "Sunrock City", .16, PBLAU, "Barlow-SemiBold")
    f.gedreht(f.oben(4.0, 0), "SR 41", .55, "#10151c", -90)
    for i in range(6):
        f.d.polygon([f.stirn(1, -.95 + i * .32, .62), f.stirn(1, -.79 + i * .32, .62), f.stirn(1, -.63 + i * .32, .86), f.stirn(1, -.79 + i * .32, .86)], fill=NEON if i % 2 else NROT)
    f.d.text(f.stirn(1, 0, 2.28), "POLIZEI", font=schrift(.13 * f.k / .7, "Barlow-Bold"), fill=PBLAU, anchor="mm"), f.d.text(f.stirn(0, 0, 1.22), "POLIZEI", font=schrift(.10 * f.k / .7, "Barlow-Bold"), fill=PBLAU, anchor="mm")
    f.fertig("folie_polizei_bus")
    # Rettungswagen: Weiß mit neonroten Bändern und Schachbrett
    f = Folie(6.81)
    f.band(.2, 6.81, .70, 1.05, NROT), f.band(.2, 6.81, 1.065, 1.13, NEON), f.band(2.5, 6.81, 2.20, 2.32, NROT)
    for s in (0, 1):
        for i in range(8):
            for j in range(2):
                f.feld(s, [(4.72 + i * .27, .70 + j * .175), (4.99 + i * .27, .70 + j * .175), (4.99 + i * .27, .875 + j * .175), (4.72 + i * .27, .875 + j * .175)], NEON if (i + j) % 2 else NROT)
        f.schrift(s, 3.45, .873, "RETTUNG", .20, "#ffffff"), f.schrift(s, 3.95, 1.92, "Krankenhaus Sunrock City", .115, "#a81a0c", "Barlow-SemiBold")
        x, y = f.seite(s, 5.85, 1.70)                            # weißes Kreuz auf Grün
        r = .27 * f.k
        f.d.rounded_rectangle([x - r, y - r, x + r, y + r], r * .15, fill="#0b8a4a"), f.d.rectangle([x - r * .24, y - r * .72, x + r * .24, y + r * .72], fill="#ffffff"), f.d.rectangle([x - r * .72, y - r * .24, x + r * .72, y + r * .24], fill="#ffffff")
    f.gedreht(f.oben(4.0, 0), "RTW 3", .55, "#a81a0c", -90)
    for i in range(6):
        f.d.polygon([f.stirn(1, -.95 + i * .32, .62), f.stirn(1, -.79 + i * .32, .62), f.stirn(1, -.63 + i * .32, .95), f.stirn(1, -.79 + i * .32, .95)], fill=NEON if i % 2 else NROT)
    f.d.text(f.stirn(1, 0, 2.28), "RETTUNG", font=schrift(.13 * f.k / .7, "Barlow-Bold"), fill=NROT, anchor="mm"), f.d.text(f.stirn(0, 0, 1.22), "RETTUNG", font=schrift(.09 * f.k / .7, "Barlow-Bold"), fill=NROT, anchor="mm")
    f.fertig("folie_rettung")
    for n, a, b, t, d in (("folie_notarzt", NROT, NEON, "NOTARZT", "NEF 1"), ("folie_kommando", "#ffffff", NEON, "FEUERWEHR", "KDO 1")):
        f = Folie(4.84)
        f.band(.10, 4.84, .42, .72, a), f.band(.10, 4.84, .735, .775, b)
        for s in (0, 1):
            f.schrift(s, 2.40, .57, t, .17, "#ffffff" if a == NROT else "#a81208"), f.schrift(s, 3.62, .86, "112", .085, a)
            for i in range(4):
                for j in range(2):
                    f.feld(s, [(3.92 + i * .23, .42 + j * .15), (4.15 + i * .23, .42 + j * .15), (4.15 + i * .23, .57 + j * .15), (3.92 + i * .23, .57 + j * .15)], NEON if (i + j) % 2 else a)
        f.gedreht(f.oben(.78, 0), t, .14, a, -90), f.gedreht(f.oben(2.9, 0), d, .32, a if a == NROT else "#ffffff", -90)
        f.fertig(n)


def stern(d, x, y, r, f="#dfe5ea", innen="#0f3f8c"):
    P = [(x + (r if i % 2 == 0 else r * .76) * math.sin(math.pi * i / 12), y - (r if i % 2 == 0 else r * .76) * math.cos(math.pi * i / 12)) for i in range(24)]
    d.polygon(P, fill=f), d.ellipse([x - r * .62, y - r * .62, x + r * .62, y + r * .62], fill="#c9a24a"), d.ellipse([x - r * .56, y - r * .56, x + r * .56, y + r * .56], fill=innen)
    d.ellipse([x - r * .15, y - r * .28, x + r * .15, y + r * .02], fill="#f2c14e")
    d.polygon([(x - r * .38, y + r * .16), (x - r * .12, y - r * .04), (x + r * .02, y + r * .09), (x + r * .16, y - r * .10), (x + r * .38, y + r * .16)], fill="#ffffff")
    for k in range(2):
        d.rounded_rectangle([x - r * (.32 - k * .08), y + r * (.22 + k * .12), x + r * (.32 - k * .08), y + r * (.28 + k * .12)], 3, fill="#6db3ff")


if __name__ == "__main__":
    LAGE, FOTOS, ZIEL = json.load(open(sys.argv[1])), sys.argv[2], sys.argv[3]
    os.makedirs(ZIEL, exist_ok=True)
    for f in (mon_akte, mon_einsatz, mon_karten, kameras, mon_login, mon_finger, mon_uebrige, tafeln, plakate, folien):
        f()
