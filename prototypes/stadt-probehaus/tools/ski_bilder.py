#!/usr/bin/env python3
"""Texturen und Schilder des Skigebiets: python3 -I tools/ski_bilder.py <polyhaven-texturen> <hoehen.raw aus ski_hoehen.gd> <projektordner>
Schreibt assets/ski/tex/<name>_{diff,nor,arm}.jpg (2K, Poly Haven CC0) und assets/ski/tex/bild_*.jpg (eigene Arbeit, Schrift Barlow, OFL)."""
import json, math, os, sys
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

TEX, ROH, P = sys.argv[1:4]
Z = P + "/assets/ski/tex/"
os.makedirs(Z, exist_ok=True)
F = lambda g, fett=True: ImageFont.truetype(P + "/assets/schrift/BarlowSemiCondensed-%s.ttf" % ("SemiBold" if fett else "Medium"), g)
BLAU, ROT, SCHWARZ, GELB, WEISS, DUNKEL = "#1565b5", "#c8201f", "#17181a", "#f2b705", "#f7f7f4", "#20303f"

for n, g in {"wood_trunk_wall": 2048, "weathered_brown_planks": 2048, "brown_planks_03": 2048, "wood_planks_grey": 2048, "stacked_stone_wall": 2048, "plank_flooring_02": 2048, "rubber_tiles": 1024, "wool_boucle": 1024,
        "poly_wool_herringbone": 1024, "fine_grained_wood": 1024, "oak_veneer_01": 1024, "metal_plate": 1024, "fabric_leather_02": 1024, "white_plaster_02": 1024, "slate_floor_02": 2048, "quatrefoil_jacquard_fabric": 1024,
        "box_profile_metal_sheet": 1024, "snow_02": 2048}.items():
    for k in ("diff", "nor", "arm"):
        b = Image.open(f"{TEX}/{n}_{k}.jpg").convert("RGB")
        if n == "metal_plate" and k == "diff": # Riffelblech ohne den gelben Lack der Aufnahme
            b = b.convert("L").convert("RGB")
        if n == "white_plaster_02" and k == "diff": # Flecken der Aufnahme zurücknehmen
            a = np.asarray(b, np.float32)
            b = Image.fromarray((a * .35 + np.array([205, 203, 198]) * .65).astype("u1"))
        b.resize((g, g), Image.LANCZOS).save(f"{Z}{n}_{k}.jpg", quality=88)


def tafel(b, h, grund, rand=0, rfarbe=WEISS):
    i = Image.new("RGB", (b, h), grund)
    d = ImageDraw.Draw(i)
    if rand:
        d.rectangle([rand // 2, rand // 2, b - rand // 2, h - rand // 2], outline=rfarbe, width=rand // 3)
    return i, d


def mitte(d, xy, t, f, farbe):
    x0, y0, x1, y1 = d.textbbox((0, 0), t, font=f)
    d.text((xy[0] - (x1 + x0) / 2, xy[1] - (y1 + y0) / 2), t, font=f, fill=farbe)


def ab(i, name, schmutz=0.10):
    """leichte Witterung: ungleichmäßig, unten matter"""
    a = np.asarray(i, np.float32)
    h, b = a.shape[:2]
    r = np.random.default_rng(len(name))
    w = cv2.resize(r.random((max(3, h // 90), max(3, b // 90))).astype(np.float32), (b, h), interpolation=cv2.INTER_CUBIC)
    s = schmutz * (0.35 + 0.65 * np.linspace(0, 1, h)[:, None] ** 2) * w
    a = a * (1 - s[..., None]) + np.array([150, 148, 142]) * s[..., None]
    Image.fromarray(a.clip(0, 255).astype("u1")).save(f"{Z}bild_{name}.jpg", quality=92)


def pfeil(d, x, y, g, richtung, farbe):
    p = np.array([(-1, -.28), (.1, -.28), (.1, -.75), (1, 0), (.1, .75), (.1, .28), (-1, .28)]) * g
    w = np.radians({"rechts": 0, "links": 180, "hoch": -90, "runter": 90}[richtung])
    R = np.array([[np.cos(w), -np.sin(w)], [np.sin(w), np.cos(w)]])
    d.polygon([tuple(q) for q in p @ R.T + [x, y]], fill=farbe)


i, d = tafel(256, 100, WEISS); mitte(d, (128, 50), "SUNROCK 4", F(56), DUNKEL); ab(i, "sesselnummer")
i, d = tafel(1536, 128, "#eef0ef"); mitte(d, (768, 64), "SUNROCK MOUNTAIN EXPRESS", F(112), "#b01d1b"); ab(i, "lift_schrift", .04)
i, d = tafel(1024, 246, "#b01d1b", 24); mitte(d, (512, 123), "1  GIPFEL-EXPRESS", F(118), WEISS); ab(i, "lift_nummer", .05)
i, d = tafel(760, 104, "#eef0ef"); mitte(d, (380, 52), "LIFTWART  ·  LIFT OPERATOR", F(56), DUNKEL); ab(i, "liftwart", .05)
i, d = tafel(512, 512, GELB, 30, SCHWARZ); mitte(d, (256, 150), "SUNROCK", F(84), SCHWARZ); mitte(d, (256, 330), "LIFT 1", F(170), SCHWARZ); ab(i, "stuetze")
i, d = tafel(512, 340, "#0b1520")
for k in range(5):
    d.rectangle([24, 60 + k * 50, 24 + [300, 220, 410, 180, 340][k], 84 + k * 50], fill=["#29b765", "#29b765", "#2b8fd6", "#29b765", "#e0a21a"][k])
d.text((24, 14), "ANTRIEB 4,5 m/s   WIND 12 km/h", font=F(30), fill="#cfe3ef"); ab(i, "monitor", 0)

# Pistenplan: echtes Gelände als Panorama, darauf Lift und Pisten
h = np.fromfile(ROH, "<f4").reshape(601, 281)
plan = json.load(open(P + "/assets/berge/berge.json"))
B, H = 2048, 1360
karte = Image.new("RGB", (B, H), "#9cc7e6")
himmel = np.linspace(0, 1, H)[:, None, None]
bild = (np.array([92, 158, 214]) * (1 - himmel) + np.array([222, 236, 246]) * himmel) * np.ones((H, B, 1))
def proj(x, y, z): # Blick vom Dorf bergauf, Höhen überhöht
    t = (140 - z) / 1200
    s = 1.0 - 0.34 * t
    return B / 2 + (x - 20) * 3.35 * s, H * 0.94 - (140 - z) * 0.54 - (y - 60) * 1.02 * s
gz, gx = np.gradient(cv2.GaussianBlur(h, (0, 0), 1.2), 2.0)
licht = np.clip(0.78 - 0.55 * gx * 0.8 + 0.25 * gz, 0.62, 1.05)
steil = np.clip((np.hypot(gx, gz) - 0.85) * 2.4, 0, 1)
for j in range(0, 600):
    z = -1060 + j * 2
    for sub in range(2):
        zz = z + sub
        reihe = h[j] * (1 - sub / 2) + h[j + 1] * sub / 2
        xs = np.arange(281) * 2 - 260.0
        u, v = proj(xs, reihe, zz)
        c = np.array([246, 249, 253]) * (1 - steil[j][:, None]) + np.array([124, 122, 126]) * steil[j][:, None]
        c = c * licht[j][:, None]
        ui = np.arange(int(max(u[0], 0)), int(min(u[-1], B - 1)))
        vi = np.interp(ui, u, v)
        cc = np.stack([np.interp(ui, u, c[:, k]) for k in range(3)], 1)
        for k in range(12):
            q = np.clip((vi + k).astype(int), 0, H - 1)
            bild[q, ui] = cc
# Spalten seitlich weiterführen
karte = Image.fromarray(bild.clip(0, 255).astype("u1")).filter(ImageFilter.GaussianBlur(0.8))
d = ImageDraw.Draw(karte)
gelaende = lambda x, z: float(h[int(np.clip(round((z + 1060) / 2), 0, 600)), int(np.clip(round((x + 260) / 2), 0, 280))])
r = np.random.default_rng(3)
for z in np.sort(r.uniform(-900, 100, 2600)): # Tannen, außerhalb der Pisten
    x = r.uniform(-255, 295)
    frei = min(np.hypot(p[0] - x, p[2] - z) - q["halb"] for q in plan["pisten"].values() for p in q["punkte"])
    l0, l1 = plan["lift"]
    t = np.clip((z - l0[2]) / (l1[2] - l0[2]), 0, 1)
    if frei < 6 or abs(x - t * l1[0]) < 14 or (-60 < z and abs(x) < 85) or (z < -735 and 40 < x < 165) or gelaende(x, z) > 420:
        continue
    u, v = proj(x, gelaende(x, z), z)
    g = 15 * (1 - 0.34 * (140 - z) / 1200) * r.uniform(.8, 1.3)
    ton = r.integers(-8, 8)
    d.polygon([(u, v - 2.1 * g), (u - .55 * g, v), (u + .55 * g, v)], fill=(38 + ton, 74 + ton, 58 + ton))
    d.line([(u, v - 2.1 * g), (u - .4 * g, v - .4 * g)], fill=(226, 234, 240), width=3)
marken = []
for n, farbe, nr in (("blau", BLAU, "1"), ("rot", ROT, "2"), ("schwarz", SCHWARZ, "3")):
    p = [proj(q[0], gelaende(q[0], q[2]), q[2]) for q in plan["pisten"][n]["punkte"]]
    d.line(p, fill=WEISS, width=22, joint="curve"); d.line(p, fill=farbe, width=13, joint="curve")
    marken.append((p[len(p) // 2], farbe, nr))
a, b = (proj(q[0], gelaende(q[0], q[2]), q[2]) for q in plan["lift"])
d.line([a, b], fill=WEISS, width=12); d.line([a, b], fill="#111111", width=6)
for q in (a, b):
    d.rectangle([q[0] - 17, q[1] - 17, q[0] + 17, q[1] + 17], fill=GELB, outline="#111111", width=5)
for (x, y), farbe, nr in marken:
    d.ellipse([x - 34, y - 34, x + 34, y + 34], fill=farbe, outline=WEISS, width=6); mitte(d, (x, y), nr, F(48), WEISS)
hx, hy = proj(66, 308, -757)
for x, y, t in ((hx - 150, hy - 46, "Gipfelhütte 308 m"), (B / 2 - 420, H - 330, "Skiverleih  ·  Kasse"), (B / 2 + 330, H - 330, "Bergbahnhof Sunrock 62 m")):
    w = d.textlength(t, font=F(40)); d.rounded_rectangle([x - w / 2 - 16, y - 28, x + w / 2 + 16, y + 28], 10, fill=WEISS, outline=DUNKEL, width=3); mitte(d, (x, y), t, F(40), DUNKEL)
d.rectangle([0, 0, B, 132], fill="#b01d1b"); mitte(d, (B / 2, 66), "SUNROCK MOUNTAIN  ·  PISTENPLAN", F(92), WEISS)
d.rectangle([0, H - 150, B, H], fill=WEISS)
for k, (farbe, t) in enumerate(((BLAU, "1 Panorama, leicht, 1036 m"), (ROT, "2 Talabfahrt, mittel, 819 m"), (SCHWARZ, "3 Felskar, schwer, 292 m"), (GELB, "Sessellift 1, 9 bis 16 Uhr"))):
    x = 60 + k * 500; d.ellipse([x, H - 104, x + 52, H - 52], fill=farbe); d.text((x + 66, H - 104), t, font=F(37), fill=DUNKEL)
ab(karte, "pistenplan", .05)

# Pistenschilder, Wegweiser, Hinweise
for n, farbe, nr, t in (("blau", BLAU, "1", "PANORAMA"), ("rot", ROT, "2", "TALABFAHRT"), ("schwarz", SCHWARZ, "3", "FELSKAR")):
    i, d = tafel(512, 512, farbe); mitte(d, (256, 215), nr, F(330), WEISS); mitte(d, (256, 440), t, F(76), WEISS); ab(i, "piste_" + n, .06)
def weg(name, t, richtung, grund=GELB, farbe=SCHWARZ, unter=""):
    i, d = tafel(1024, 220, grund, 18, farbe)
    pfeil(d, 110 if richtung == "links" else 914, 110, 66, richtung, farbe)
    mitte(d, (560 if richtung == "links" else 460, 92 if unter else 110), t, F(104 if len(t) < 14 else 84), farbe)
    if unter:
        mitte(d, (560 if richtung == "links" else 460, 172), unter, F(46, False), farbe)
    ab(i, name, .08)
weg("weg_lift", "SESSELLIFT", "hoch"); weg("weg_verleih", "SKIVERLEIH", "links"); weg("weg_bahn", "BERGBAHNHOF", "runter", unter="Züge nach Sunrock Central"); weg("weg_huette", "GIPFELHÜTTE", "links", "#5b3a22", WEISS, "warme Küche bis 15:30")
weg("weg_tal", "TAL", "rechts", BLAU, WEISS, "Piste 1 und 2"); weg("weg_parken", "PARKPLATZ", "rechts", "#1b4f9c", WEISS)
i, d = tafel(512, 640, GELB, 24, SCHWARZ); d.polygon([(256, 60), (90, 330), (422, 330)], fill=SCHWARZ); d.polygon([(256, 118), (134, 312), (378, 312)], fill=GELB); mitte(d, (256, 240), "!", F(150), SCHWARZ)
for k, t in enumerate(("LANGSAM", "Liftbereich", "SLOW · RALENTIR")): mitte(d, (256, 400 + k * 80), t, F([92, 66, 54][k]), SCHWARZ)
ab(i, "langsam")
i, d = tafel(512, 640, WEISS, 24, ROT); d.ellipse([116, 50, 396, 330], outline=ROT, width=34); d.line([(156, 90), (356, 290)], fill=ROT, width=30)
for k, t in enumerate(("LAWINENGEFAHR", "Piste nicht", "verlassen")): mitte(d, (256, 404 + k * 78), t, F([58, 56, 56][k]), SCHWARZ)
ab(i, "lawine")
i, d = tafel(512, 700, "#eef0ef", 20, DUNKEL); mitte(d, (256, 80), "EINSTIEG", F(90), DUNKEL)
for k, t in enumerate(("Stöcke in eine Hand", "Rucksack nach vorn", "Bügel schließen", "Kinder innen sitzen", "Nicht schaukeln")):
    d.ellipse([44, 160 + k * 100, 104, 220 + k * 100], fill=BLAU); mitte(d, (74, 190 + k * 100), str(k + 1), F(44), WEISS); d.text((124, 164 + k * 100), t, font=F(42), fill=DUNKEL)
ab(i, "einstieg")
i, d = tafel(1024, 256, "#5b3a22", 22, "#e9d9b8"); mitte(d, (512, 104), "GIPFELHÜTTE", F(142), "#f3e6c8"); mitte(d, (512, 204), "308 m über dem Meer", F(54, False), "#e9d9b8"); ab(i, "huette", .08)
i, d = tafel(1536, 230, "#143d63"); mitte(d, (768, 115), "SKIVERLEIH SUNROCK", F(168), WEISS); d.rectangle([0, 206, 1536, 230], fill=ROT); ab(i, "verleih", .05)
i, d = tafel(1024, 300, "#b01d1b", 22); mitte(d, (512, 110), "SKIPASS", F(150), WEISS); mitte(d, (512, 226), "KASSE  ·  TICKETS", F(70), WEISS); ab(i, "kasse", .05)
i, d = tafel(768, 1024, "#223140", 24, "#dfe6ea"); mitte(d, (384, 90), "PREISE", F(110), WEISS)
for k, (a, b) in enumerate((("Tageskarte", "39"), ("Halber Tag", "28"), ("Kinder bis 12", "19"), ("Einzelfahrt", "9"), ("Ski + Schuhe", "25"), ("Snowboard", "28"), ("Helm", "6"), ("Schlitten", "8"))):
    d.text((60, 190 + k * 98), a, font=F(62, False), fill="#f0e9d5"); w = d.textlength(b + " $", font=F(62)); d.text((708 - w, 190 + k * 98), b + " $", font=F(62), fill=GELB)
ab(i, "preise", .03)
i, d = tafel(768, 1024, "#23201d", 30, "#8b6a44"); mitte(d, (384, 100), "Heute vom Herd", F(92), "#f3e6c8")
for k, (a, b) in enumerate((("Gulaschsuppe", "8,50"), ("Käsespätzle", "12,00"), ("Kaiserschmarrn", "11,00"), ("Bratwurst, Kraut", "9,50"), ("Apfelstrudel", "6,00"), ("Glühwein", "5,00"), ("Heiße Schokolade", "4,50"), ("Bergkräutertee", "3,50"))):
    d.text((60, 200 + k * 96), a, font=F(60, False), fill="#efe8da"); w = d.textlength(b, font=F(60)); d.text((708 - w, 200 + k * 96), b, font=F(60), fill="#e6b45a")
ab(i, "speisen", .10)
i, d = tafel(1024, 220, "#7a1f1c", 16, "#f3e6c8"); mitte(d, (512, 110), "GLÜHWEIN & SUPPE", F(120), "#f3e6c8"); ab(i, "stand", .06)
i, d = tafel(1536, 256, "#1b5e9e"); d.polygon([(0, 256), (180, 60), (300, 180), (420, 40), (640, 256)], fill="#e9f1f7"); mitte(d, (1070, 128), "SUNROCK MOUNTAIN", F(112), WEISS); ab(i, "banner", .05)
i, d = tafel(1536, 300, "#c8201f"); mitte(d, (560, 150), "ZIEL", F(230), WEISS)
for x in range(12):
    for y in range(4): d.rectangle([1050 + x * 40, 70 + y * 40, 1090 + x * 40, 110 + y * 40], fill=WEISS if (x + y) % 2 else SCHWARZ)
ab(i, "ziel", .04)

# Skifahrer-Plakate aus dem Gelände: Panorama mit Schrift
for k, (t, u, f1, f2) in enumerate((("SKI SUNROCK", "Der Winter liegt vor der Stadt", "#1f5d97", "#f4c56a"), ("GIPFELTAG", "Vom Strand auf 308 Meter in einer Stunde", "#7a2f3d", "#f3a35c"), ("FIRST TRACKS", "Samstag ab 7 Uhr, Frühstück in der Hütte", "#123a4a", "#e8e2d0"))):
    w, hh = 768, 1088
    y = np.linspace(0, 1, hh)[:, None, None]
    c1, c2 = (np.array([int(c[q:q + 2], 16) for q in (1, 3, 5)]) for c in (f1, f2))
    a = np.clip(c1 * (1 - y * 1.5) + c2 * y * 1.5, 0, 255) * np.ones((hh, w, 1))
    i = Image.fromarray(a.clip(0, 255).astype("u1")); d = ImageDraw.Draw(i)
    rr = np.random.default_rng(k + 4)
    for s, (basis, amp) in enumerate(((560, 200), (720, 170), (900, 110))):
        x = np.linspace(0, w, 60)
        yk = basis - amp * np.abs(np.interp(x, np.linspace(0, w, 8), rr.uniform(-.2, 1, 8))) - rr.uniform(0, 16, 60)
        d.polygon([(0, hh)] + list(zip(x, yk)) + [(w, hh)], fill=tuple(int(q) for q in (c1 * (.8 - .3 * s) + 255 * (.2 + .3 * s))))
        if s < 2:
            for q in range(0, 58, 2): d.polygon([(x[q], yk[q]), (x[q + 1], yk[q + 1]), (x[q] + rr.uniform(-20, 20), yk[q] + rr.uniform(40, 120))], fill=(244, 248, 252))
    mitte(d, (w / 2, 130), t, F(128 if len(t) < 11 else 112), WEISS); mitte(d, (w / 2, hh - 60), u, F(38), DUNKEL)
    ab(i, f"plakat_{k}", .05)

# Skioberseiten: 8 Muster in einem Bild, je Streifen 128 x 2048
r = np.random.default_rng(11)
i = Image.new("RGB", (1024, 2048)); d = ImageDraw.Draw(i)
paare = [("#c8201f", "#ffffff"), ("#17181a", "#f2b705"), ("#1565b5", "#ffffff"), ("#f4f4f2", "#17181a"), ("#0f7a5c", "#f7e463"), ("#f06a1d", "#17181a"), ("#5b2a86", "#66e0e0"), ("#26303a", "#e0304a")]
marken = ["RIDGE", "NORDKAMM", "FALLLINE", "KAR 88", "ALPEN", "VOLT", "NOVA", "PEAK 76"]
for k, ((a, b), m) in enumerate(zip(paare, marken)):
    x = k * 128
    d.rectangle([x, 0, x + 127, 2047], fill=a)
    for q in range(7):
        y0 = r.integers(0, 2048); l = r.integers(120, 420); s = r.integers(60, 220)
        d.polygon([(x, y0), (x + 127, y0 + s), (x + 127, y0 + s + l // 3), (x, y0 + l // 3)], fill=b if q % 2 else tuple(int(int(a[j:j + 2], 16) * .6) for j in (1, 3, 5)))
    s = Image.new("RGBA", (560, 120), (0, 0, 0, 0)); ImageDraw.Draw(s).text((10, 0), m, font=F(98), fill=b)
    for y in (260, 1320):
        d.rectangle([x, y - 10, x + 127, y + 570], fill=a); q = s.rotate(90, expand=True); i.paste(q, (x + 6, y), q)
i.save(Z + "bild_ski.jpg", quality=92)

# Gewebter Teppich mit Rauten
g = 1024
y, x = np.mgrid[0:g, 0:g].astype(np.float32) / g
gx, gy = np.floor(x * 96) / 96, np.floor(y * 144) / 144 # Knoten
farben = np.array([[122, 28, 24], [226, 208, 172], [28, 42, 58], [188, 112, 38], [82, 24, 26]], np.float32)
rv = np.abs((gx * 3) % 1 - .5) * 2 + np.abs((gy * 4.5) % 1 - .5) * 2
nr = np.select([rv < .28, rv < .45, rv < .72, rv < .84, rv < 1.12, rv < 1.22], [3, 2, 0, 1, 4, 3], 0)
rand = np.minimum(np.minimum(gx, 1 - gx), np.minimum(gy, 1 - gy) * 1.4)
zick = np.abs((gy * 24 if False else np.where(np.minimum(gx, 1 - gx) < np.minimum(gy, 1 - gy) * 1.4, gy * 18, gx * 14)) % 1 - .5) * .08
nr = np.where(rand < .025, 2, np.where(rand < .125, np.where(np.abs(rand - .075 + zick - .02) < .018, 1, 0), np.where(rand < .14, 3, nr)))
r = np.random.default_rng(8)
korn = r.normal(1, .075, (144, 96)).repeat(8, 0)[:g].repeat(11, 1)[:, :g]
faden = .86 + .14 * np.abs(np.sin(x * g * math.pi / 5.3)) * np.abs(np.sin(y * g * math.pi / 3.6))
a = farben[nr] * cv2.resize(korn.astype(np.float32), (g, g))[..., None] * faden[..., None]
Image.fromarray(a.clip(0, 255).astype("u1")).save(Z + "bild_teppich.jpg", quality=93)

# Orange Fangnetz (RGBA) und Schneespuren
g = 512
y, x = np.mgrid[0:g, 0:g] / g
u, w = (x + y) * 8 % 1, (x - y) * 8 % 1
faden = np.minimum(np.minimum(u, 1 - u), np.minimum(w, 1 - w)) < 0.085
a = np.zeros((g, g, 4), "u1"); a[..., :3] = (238, 92, 20); a[..., 3] = faden * 255
Image.fromarray(a).save(Z + "netz.png")
print("fertig", len(os.listdir(Z)))


def tritt():
    """Höhenbild festgetretenen Schnees, 5,3 m Kante, kachelbar: überlagerte Stiefelabdrücke, Skispuren, Krümel."""
    import cv2
    g = 1024
    r = np.random.default_rng(5)
    h = np.zeros((g, g), np.float32)
    for f, a in ((4, .30), (16, .16), (64, .10), (180, .07)):
        q = cv2.resize(np.tile(r.random((f, f)).astype(np.float32), (3, 3)), (3 * g, 3 * g), interpolation=cv2.INTER_CUBIC)[g:2 * g, g:2 * g]
        h += (q - .5) * a
    h += .62
    m = g / 5.3
    def druck(x, y, w, form, tief):
        nonlocal h
        k = int(form.shape[0])
        M = cv2.getRotationMatrix2D((k / 2, k / 2), w, 1)
        b = cv2.warpAffine(form, M, (k, k))
        yy, xx = (np.arange(k) + y - k // 2) % g, (np.arange(k) + x - k // 2) % g
        s = h[np.ix_(yy, xx)]
        innen, rand = np.clip(b, 0, 1), np.clip(-b, 0, 1)
        h[np.ix_(yy, xx)] = s * (1 - innen) + (s * .35 + tief) * innen + rand * .10
    k = 96
    st = np.zeros((k, k), np.float32)
    cv2.ellipse(st, (48, 36), (10, 17), 0, 0, 360, 1, -1); cv2.ellipse(st, (48, 62), (8, 9), 0, 0, 360, 1, -1); cv2.rectangle(st, (41, 40), (55, 62), 1, -1)
    aussen = cv2.dilate(st, np.ones((9, 9)))
    prof = st * (.75 + .25 * (np.arange(k)[:, None] % 7 > 2))
    form = cv2.GaussianBlur(prof - (aussen - st) * .8, (0, 0), 1.6)
    for _ in range(26): # Fährten aus einzelnen Schritten
        x, y, w = r.random() * g, r.random() * g, r.random() * 360
        for s in range(9):
            a = np.radians(w)
            sx = x + np.sin(a) * s * .62 * m + np.cos(a) * (14 if s % 2 else -14)
            sy = y + np.cos(a) * s * .62 * m - np.sin(a) * (14 if s % 2 else -14)
            druck(int(sx) % g, int(sy) % g, w + (8 if s % 2 else -8), form, .10 + .14 * r.random())
    h = cv2.GaussianBlur(np.tile(h, (3, 3)), (0, 0), 1.1)[g:2 * g, g:2 * g]
    Image.fromarray((np.clip(h, 0, 1) * 255).astype(np.uint8)).save(Z + "tritt.png")


tritt()
