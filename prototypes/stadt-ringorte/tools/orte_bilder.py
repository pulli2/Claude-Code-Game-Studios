#!/usr/bin/env python3
"""Schilder, Tafeln und Aufdrucke der Orte an der Ringstraße: python3 tools/orte_bilder.py <projektordner>
Schreibt assets/orte/tex/bild_*.png. Eigene Arbeit; Schriften Barlow, Bebas Neue, Cinzel, Patrick Hand, Lobster, Playfair (alle OFL)."""
import math, os, random, sys
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

P = sys.argv[1]
Z = P + "/assets/orte/tex/"
HIER = os.path.dirname(os.path.abspath(__file__))
os.makedirs(Z, exist_ok=True)
S1, S2 = P + "/assets/schrift/", os.path.join(HIER, "../../stadt-probehaus/blender/schriften/")
SCHRIFT = {"fett": S1 + "Barlow-Bold.ttf", "halb": S1 + "BarlowSemiCondensed-SemiBold.ttf", "mager": S1 + "BarlowSemiCondensed-Medium.ttf", "bebas": S1 + "BebasNeue.ttf", "cinzel": S1 + "Cinzel.ttf",
           "lobster": S2 + "Lobster.ttf", "playfair": S2 + "Playfair.ttf", "abril": S2 + "AbrilFatface.ttf", "pacifico": S2 + "Pacifico.ttf"}
F = lambda art, g: ImageFont.truetype(SCHRIFT[art], int(g))
WEISS, SCHWARZ, CREME, ROT, GRUEN, BLAU, GOLD, HOLZ = "#f6f4ee", "#191a1c", "#f3e8cf", "#b3261e", "#1f5a3a", "#1d4f8c", "#d9a441", "#3a2417"


def tafel(b, h, grund):
    i = Image.new("RGB", (b, h), grund)
    return i, ImageDraw.Draw(i)


def mitte(d, xy, t, f, farbe, breit=None):
    x0, y0, x1, y1 = d.textbbox((0, 0), t, font=f)
    if breit and x1 - x0 > breit:
        f = f.font_variant(size=int(f.size * breit / (x1 - x0)))
        x0, y0, x1, y1 = d.textbbox((0, 0), t, font=f)
    d.text((xy[0] - (x1 + x0) / 2, xy[1] - (y1 + y0) / 2), t, font=f, fill=farbe)


def ab(i, name, schmutz=.10, korn=2.0):
    a = np.asarray(i.convert("RGB"), np.float32)
    h, b = a.shape[:2]
    r = np.random.default_rng(sum(map(ord, name)))
    w = cv2.resize(r.random((max(3, h // 70), max(3, b // 70))).astype(np.float32), (b, h), interpolation=cv2.INTER_CUBIC)
    s = schmutz * (.35 + .65 * np.linspace(0, 1, h, dtype=np.float32)[:, None] ** 2) * w
    a = a * (1 - s[..., None]) + np.array([132, 124, 110], np.float32) * s[..., None] + r.normal(0, korn, (h, b, 1)).astype(np.float32)
    Image.fromarray(a.clip(0, 255).astype("u1")).save(f"{Z}bild_{name}.png")


def holz(b, h, ton=(84, 54, 34)):
    r = np.random.default_rng(b + h)
    a = cv2.resize(r.random((h // 3 + 2, b // 160 + 3)).astype(np.float32), (b, h), interpolation=cv2.INTER_CUBIC)
    a = .62 + .6 * a[..., None] * np.ones(3, np.float32)
    i = Image.fromarray((a * np.array(ton)).clip(0, 255).astype("u1"))
    return i, ImageDraw.Draw(i)


def berge(d, b, h, y0, farbe, keim, hoch, fein=7):
    r = random.Random(keim)
    ph = [(r.uniform(0, 6.28), r.uniform(.6, 1.4)) for _ in range(fein)]
    p = [(x, y0 - hoch * (.5 + sum(math.sin(x / b * 6.28 * (k + 1) * f * .8 + q) / (k + 1.6) for k, (q, f) in enumerate(ph)) * .42)) for x in range(0, b + 8, 6)]
    d.polygon(p + [(b, h), (0, h)], fill=farbe)
    return p


# --- Dorf -----------------------------------------------------------------------------------------------------------
i, d = holz(2600, 260)
d.rectangle([14, 14, 2585, 245], outline=GOLD, width=6)
mitte(d, (1300, 130), "Gasthof zum Goldenen Hirsch", F("playfair", 170), "#e9bd62", 2380); ab(i, "gasthof", .06)

i, d = tafel(1024, 1024, "#1d4630")
d.ellipse([40, 40, 984, 984], outline=GOLD, width=22)
def spiegel(p, **k):
    d.polygon(p, **k); d.polygon([(1024 - x, y) for x, y in p], **k)
for z in ([(470, 420), (380, 330), (300, 170), (330, 165), (400, 290), (495, 390)], [(372, 318), (250, 280), (190, 170), (215, 155), (275, 245), (385, 285)], [(330, 235), (370, 130), (395, 140), (360, 262)], [(262, 268), (180, 300), (165, 280), (250, 240)], [(430, 360), (420, 210), (445, 205), (468, 385)]):
    spiegel(z, fill="#e9bd62")
spiegel([(512, 400), (440, 420), (330, 380), (300, 420), (400, 480), (440, 560), (460, 720), (480, 800), (512, 820)], fill="#d9a441")
spiegel([(400, 450), (330, 405), (325, 425), (400, 475)], fill="#8a6120")
d.ellipse([432, 520, 468, 556], fill=HOLZ); d.ellipse([556, 520, 592, 556], fill=HOLZ)
d.ellipse([462, 740, 562, 806], fill=HOLZ)
mitte(d, (512, 900), "SEIT 1874", F("cinzel", 62), "#e9bd62"); ab(i, "hirsch", .05)

i, d = tafel(728, 1036, CREME)
d.rectangle([26, 26, 702, 1010], outline=HOLZ, width=4)
mitte(d, (364, 100), "Heute im Hirsch", F("lobster", 84), "#7a2a18")
y = 200
for a, p in (("Rinderbrühe mit Einlage", "5,80"), ("Käsespätzle, Röstzwiebeln", "13,50"), ("Schweinebraten, Knödel", "16,90"), ("Forelle vom Bergsee", "19,80"), ("Hirschgulasch, Rotkohl", "21,50"), ("Wiener Schnitzel", "22,00"), ("Kaiserschmarrn", "9,80"), ("Apfelstrudel, Vanille", "7,20")):
    d.text((66, y), a, font=F("mager", 42), fill=HOLZ); d.text((592, y), p, font=F("halb", 42), fill=HOLZ); d.line([66, y + 62, 660, y + 62], fill="#cbb48c", width=2); y += 84
mitte(d, (364, 940), "Dienstag Ruhetag", F("halb", 46), "#7a2a18"); ab(i, "speisekarte", .10)
i, d = holz(500, 160); mitte(d, (250, 80), "WC", F("cinzel", 110), "#ecd9ac"); ab(i, "wc", .03)
i, d = tafel(2400, 200, "#17402b"); mitte(d, (1200, 98), "Alma Kern  ·  Backstube & Dorfladen", F("playfair", 140), "#f0dcae", 2280); ab(i, "laden", .06)
i, d = holz(1920, 360, (70, 46, 30)); mitte(d, (960, 170), "Frisch aus dem Ofen", F("lobster", 230), CREME, 1700); ab(i, "backstube", .03)
i, d = tafel(1024, 512, ROT)
for k, (c, t) in enumerate((("#b3261e", "Tomaten"), ("#2c6e3f", "Erbsen"), ("#d18a1c", "Mais"), ("#6b3a1e", "Bohnen"))):
    d.rectangle([k * 256, 0, k * 256 + 256, 512], fill=c); d.ellipse([k * 256 + 38, 200, k * 256 + 218, 380], fill=CREME); mitte(d, (k * 256 + 128, 290), t, F("halb", 54), c); mitte(d, (k * 256 + 128, 100), "BERGGUT", F("bebas", 76), CREME)
    d.rectangle([k * 256, 0, k * 256 + 256, 22], fill="#c9c9c6"); d.rectangle([k * 256, 490, k * 256 + 256, 512], fill="#c9c9c6")
ab(i, "dosen", .02)
for n, c, t, u in (("a", "#d8a01e", "Nudeln", "Hartweizen 500 g"), ("b", "#2c5f8f", "Mehl", "Type 550 · 1 kg"), ("c", "#8a3323", "Kaffee", "Röstung Nr. 4")):
    i, d = tafel(572, 1000, c); d.rounded_rectangle([50, 180, 522, 640], 40, fill=CREME); mitte(d, (286, 330), t, F("abril", 150), c, 420); mitte(d, (286, 520), u, F("halb", 50), SCHWARZ, 420); mitte(d, (286, 100), "MÜHLE SUNROCK", F("bebas", 78), CREME); d.ellipse([170, 700, 402, 932], fill="#e9c98a"); ab(i, "packung_" + n, .02)
for k, (n, j, u) in enumerate((("Familie Brandner", "1902 – 1987", "Ruhet in Frieden"), ("Josef Anger", "1931 – 2014", "Bergmann"), ("Maria & Karl Huber", "1919 – 1996", "Unvergessen"))):
    i, d = tafel(800, 500, ("#3b3b3d", "#c9c5bd", "#a99c86")[k]); c = (GOLD, "#3a3a3c", "#2c2620")[k]; mitte(d, (400, 150), n, F("cinzel", 84), c, 700); mitte(d, (400, 280), j, F("cinzel", 64), c); mitte(d, (400, 400), u, F("cinzel", 50), c); ab(i, "grab_%d" % k, .15, 5)
for k, (c, t) in enumerate(((ROT, "brot"), (GRUEN, "baum"), (BLAU, "hammer"), ("#8a5a16", "rad"))):
    i, d = tafel(512, 512, CREME); d.rectangle([18, 18, 494, 494], outline=c, width=20)
    if t == "brot":
        d.ellipse([110, 170, 402, 350], fill="#a8642a"); [d.line([170 + q * 60, 200, 210 + q * 60, 320], fill="#e7c38b", width=16) for q in range(3)]
    elif t == "baum":
        [d.polygon([(256, 90 + q * 80), (130 - q * 12, 250 + q * 80), (382 + q * 12, 250 + q * 80)], fill=c) for q in range(3)]; d.rectangle([236, 410, 276, 460], fill="#6b4423")
    elif t == "hammer":
        d.rotate = None; d.polygon([(160, 400), (190, 430), (380, 200), (350, 170)], fill="#7a4d22"); d.polygon([(270, 130), (330, 80), (440, 200), (390, 250)], fill="#50545a")
    else:
        d.ellipse([110, 110, 402, 402], outline=c, width=30); [d.line([256, 256, 256 + 140 * math.cos(q * math.pi / 4), 256 + 140 * math.sin(q * math.pi / 4)], fill=c, width=18) for q in range(8)]; d.ellipse([222, 222, 290, 290], fill=c)
    ab(i, "zunft_%d" % k, .08)


def glasfenster():
    b, h = 760, 2090
    r = np.random.default_rng(3)
    pk = np.c_[r.random(420) * b, r.random(420) * h].astype(np.float32)
    Y, X = np.mgrid[0:h, 0:b].astype(np.float32)
    best, zwei, ix = np.full((h, b), 1e9, np.float32), np.full((h, b), 1e9, np.float32), np.zeros((h, b), int)
    for k, (x, y) in enumerate(pk):
        q = np.hypot(X - x, Y - y)
        neu = q < best
        zwei = np.where(neu, best, np.minimum(zwei, q)); best = np.where(neu, q, best); ix[neu] = k
    farbe = np.zeros((len(pk), 3), np.float32)
    for k, (x, y) in enumerate(pk):
        rr = math.hypot(x - b / 2, y - 560) / 360
        if rr < 1:
            c = [(236, 190, 70), (205, 70, 40), (232, 226, 200)][int(rr * 9 + math.atan2(y - 560, x - b / 2) * 1.3) % 3]
        elif y > 1450 + 90 * math.sin(x / 120):
            c = [(40, 116, 70), (86, 140, 60), (30, 90, 84)][k % 3]
        elif abs(x - b / 2) > b / 2 - 70:
            c = [(190, 60, 40), (226, 176, 60)][int(y / 130) % 2]
        else:
            c = [(40, 86, 166), (66, 130, 196), (34, 64, 130), (120, 170, 210)][k % 4]
        farbe[k] = np.array(c) * r.uniform(.8, 1.12)
    a = farbe[ix] * (1.05 - .25 * (best / 60).clip(0, 1))[..., None]
    a[zwei - best < 7] = 22
    for rad in (120, 360):
        a[np.abs(np.hypot(X - b / 2, Y - 560) - rad) < 6] = 22
    Image.fromarray(a.clip(0, 255).astype("u1")).save(Z + "bild_glasfenster.png")


glasfenster()

# --- Raststätte -------------------------------------------------------------------------------------------------------
i, d = tafel(2700, 360, "#8f1d18"); mitte(d, (1350, 180), "RASTHOF BERGBLICK", F("bebas", 330), "#fff3d6", 2560); ab(i, "rast_schrift", .02)
i, d = tafel(1000, 1800, "#8f1d18")
d.rectangle([0, 0, 1000, 620], fill="#e9a43a"); berge(d, 1000, 560, 540, "#7a4a34", 4, 260); berge(d, 1000, 620, 600, "#4b2c22", 9, 150); d.rectangle([0, 600, 1000, 1800], fill="#8f1d18")
for k, t in enumerate(("RESTAURANT", "TANKSTELLE", "WC · DUSCHE", "LKW-STELLPLATZ", "SPIELPLATZ")):
    mitte(d, (500, 720 + k * 170), t, F("bebas", 170), "#fff3d6", 900); d.line([80, 806 + k * 170, 920, 806 + k * 170], fill="#c4574c", width=5)
mitte(d, (500, 1660), "24 h", F("bebas", 260), "#f4c04e"); ab(i, "rast_pylon", .03)
karte = ((("Burger", [("Bergblick Burger", "9,90"), ("Käse Burger", "10,50"), ("Doppel-Trucker", "13,90"), ("Gemüse Burger", "9,50")]), ("Vom Grill", [("Currywurst Pommes", "7,90"), ("Halbes Hähnchen", "9,80"), ("Schnitzel, Salat", "13,50"), ("Rippchen", "15,90")]), ("Dazu", [("Pommes groß", "4,20"), ("Zwiebelringe", "4,50"), ("Beilagensalat", "3,90"), ("Maiskolben", "3,50")]), ("Heiß & kalt", [("Kaffee", "2,90"), ("Cappuccino", "3,80"), ("Limonade 0,5", "3,90"), ("Milchshake", "5,20")])))
for k, (t, z) in enumerate(karte):
    i, d = tafel(960, 640, "#1c1a18"); d.rectangle([0, 0, 960, 120], fill="#8f1d18"); mitte(d, (480, 62), t, F("bebas", 120), "#fff3d6")
    for q, (a, p) in enumerate(z):
        d.text((50, 165 + q * 112), a, font=F("halb", 66), fill="#f4ead2"); d.text((770, 165 + q * 112), p, font=F("halb", 66), fill="#f4c04e")
    ab(i, "menue_%d" % k, 0, 1)
for k, (t, u, c, e) in enumerate((("NORDKÜHL", "Frische auf Achse", "#f4f6f7", "#1d5fa8"), ("HOLZ BRANDNER", "Sägewerk · Transporte", "#1f5a3a", "#f1e3bb"), ("SUNFRUIT", "Obst & Gemüse", "#e9a43a", "#8f1d18"), ("BERGMANN SPEDITION", "Tag und Nacht unterwegs", "#8d1f22", "#f6f4ee"))):
    i, d = tafel(2680, 520, c)
    if k == 0:
        d.polygon([(1900, 520), (2220, 0), (2680, 0), (2680, 520)], fill="#1d5fa8"); d.polygon([(1800, 520), (2120, 0), (2190, 0), (1870, 520)], fill="#7fb4e0")
    if k == 1:
        [d.polygon([(2050 + q * 95, 90 + (q % 3) * 40), (1985 + q * 95, 430), (2115 + q * 95, 430)], fill="#2f7a4e") for q in range(7)]
    if k == 2:
        [d.ellipse([2020 + (q % 4) * 150, 60 + (q // 4) * 200, 2180 + (q % 4) * 150, 220 + (q // 4) * 200], fill=("#d2551c", "#f4c04e", "#7da63a")[q % 3]) for q in range(8)]
    if k == 3:
        berge(d, 2680, 520, 520, "#6f1517", 5, 260); d.rectangle([0, 470, 2680, 520], fill="#f6f4ee")
    mitte(d, (960, 215), t, F("bebas", 330), e, 1700); mitte(d, (960, 425), u, F("halb", 96), e, 1500); ab(i, "lkw_%d" % k, .16)
i, d = tafel(700, 1200, "#a81e1e"); d.rectangle([50, 170, 470, 1100], fill="#0f1114")
for y in range(6):
    for x in range(5):
        c = random.Random(y * 7 + x).choice(["#e9b33a", "#c23a2b", "#3c7fb8", "#5b9a48", "#e9e4d4", "#7b4b8d"]); d.rounded_rectangle([64 + x * 81, 190 + y * 150, 130 + x * 81, 300 + y * 150], 10, fill=c); d.rectangle([64 + x * 81, 225 + y * 150, 130 + x * 81, 262 + y * 150], fill="#f4efe0")
    d.rectangle([50, 310 + y * 150, 470, 322 + y * 150], fill="#8d9196")
mitte(d, (350, 85), "SNACKS", F("bebas", 150), "#fff3d6"); d.rectangle([520, 330, 650, 560], fill="#22262a"); d.rectangle([535, 345, 635, 400], fill="#69c08a")
for q in range(9):
    d.rounded_rectangle([535 + q % 3 * 36, 420 + q // 3 * 40, 563 + q % 3 * 36, 450 + q // 3 * 40], 5, fill="#cfd3d6")
d.rectangle([80, 1110, 440, 1170], fill="#0a0b0c"); ab(i, "automat_a", .02)
i, d = tafel(700, 1200, "#1d4f8c"); d.ellipse([-200, 400, 700, 1500], fill="#2f7fc0"); d.ellipse([-100, 620, 560, 1500], fill="#69b4e4")
for q in range(60):
    r_ = random.Random(q); x, y, g = r_.uniform(0, 560), r_.uniform(300, 1180), r_.uniform(5, 24); d.ellipse([x, y, x + g, y + g], outline="#d8effb", width=3)
mitte(d, (290, 190), "KALT", F("bebas", 260), "#ffffff"); d.rectangle([570, 260, 680, 900], fill="#15181b"); [d.rounded_rectangle([585, 280 + q * 74, 665, 336 + q * 74], 8, fill=["#c23a2b", "#e9b33a", "#5b9a48", "#e9e4d4"][q % 4]) for q in range(8)]; ab(i, "automat_b", .02)
for n, c, t in (("wc_d", ROT, "Damen"), ("wc_h", BLAU, "Herren")):
    i, d = tafel(400, 520, WEISS); d.ellipse([165, 40, 235, 110], fill=c)
    d.polygon([(200, 120), (120, 330), (280, 330)] if n == "wc_d" else [(130, 125), (270, 125), (262, 300), (138, 300)], fill=c); d.rectangle([165, 320, 192, 410], fill=c); d.rectangle([208, 320, 235, 410], fill=c); mitte(d, (200, 465), t, F("halb", 66), c); ab(i, n, .04)
i, d = tafel(1600, 1000, "#eef0ea"); d.rectangle([0, 0, 1600, 130], fill="#8f1d18"); mitte(d, (800, 66), "SUNROCK COUNTY", F("bebas", 120), "#fff3d6")
d.polygon([(0, 1000), (0, 760), (300, 700), (620, 780), (980, 700), (1300, 790), (1600, 720), (1600, 1000)], fill="#a9d3e6"); d.polygon([(200, 130), (520, 300), (760, 180), (1050, 320), (1330, 170), (1600, 260), (1600, 130)], fill="#b8b3a4")
d.ellipse([260, 250, 1340, 720], outline="#d18a1c", width=16); d.line([(800, 250), (800, 720)], fill="#3f78b5", width=18); d.line([(400, 480), (1250, 480)], fill="#8b8b86", width=8)
for x, y, t in ((800, 250, "Skidorf"), (1230, 330, "Aussichtspunkt"), (1330, 520, "Dorf"), (1080, 690, "Steinbruch"), (560, 700, "Bauernhof"), (420, 620, "Sie sind hier")):
    d.ellipse([x - 16, y - 16, x + 16, y + 16], fill=ROT if t == "Sie sind hier" else "#2c2c2e"); d.text((x + 24, y - 30), t, font=F("halb", 48), fill="#2c2c2e")
ab(i, "karte", .06)

# --- Bauernhof ----------------------------------------------------------------------------------------------------------
i, d = holz(2400, 400, (120, 86, 54)); mitte(d, (1200, 190), "Sonnenhof  ·  Familie Anger", F("lobster", 240), "#fbeecb", 2200); ab(i, "hof", .05)
i, d = tafel(1000, 1000, "#2a3a30"); mitte(d, (500, 130), "Hofladen", F("lobster", 170), "#f4e6bb")
for k, (a, p) in enumerate((("Eier 10 Stück", "3,80"), ("Rohmilch 1 l", "1,60"), ("Kartoffeln 5 kg", "6,50"), ("Honig", "7,00"), ("Kürbis", "3,00"), ("Äpfel 1 kg", "2,40"))):
    d.text((90, 270 + k * 108), a, font=F("mager", 74), fill="#efe9d8"); d.text((760, 270 + k * 108), p, font=F("mager", 74), fill="#f0c766")
mitte(d, (500, 945), "Geld bitte in die Kasse", F("mager", 56), "#c9d3c4"); ab(i, "hofladen", .10)
for k, t in enumerate(("Weizen", "Mais", "Sonnenblumen zum Selberschneiden")):
    i, d = tafel(1200, 400, "#e8d9a8"); d.rectangle([14, 14, 1186, 386], outline=GRUEN, width=10); mitte(d, (600, 190), t, F("lobster", 170), GRUEN, 1080); ab(i, "feld_%d" % k, .12)

# --- Steinbruch ------------------------------------------------------------------------------------------------------------
i, d = tafel(2400, 1200, "#ece8dc"); d.rectangle([0, 0, 2400, 330], fill="#33363a"); d.rectangle([0, 330, 2400, 360], fill="#f0b41c"); mitte(d, (1200, 165), "GRANITWERK KELLER", F("bebas", 290), "#f7f3e6", 2200)
for k, t in enumerate(("Betreten des Bruchs auf eigene Gefahr", "Helm und Weste tragen", "Baufahrzeuge haben Vorfahrt", "Sprengung: Dienstag und Freitag 11 Uhr")):
    d.polygon([(110, 545 + k * 155), (170, 440 + k * 155), (230, 545 + k * 155)], fill="#f0b41c", outline=SCHWARZ); mitte(d, (170, 512 + k * 155), "!", F("fett", 80), SCHWARZ); d.text((290, 440 + k * 155), t, font=F("halb", 104), fill="#26282b")
ab(i, "bruch_tafel", .22)
i, d = tafel(900, 500, "#f0b41c"); [d.polygon([(q * 150 - 100, 500), (q * 150 - 20, 420), (q * 150 + 60, 420), (q * 150 - 20, 500)], fill=SCHWARZ) for q in range(8)]; mitte(d, (450, 120), "WAAGE", F("bebas", 190), SCHWARZ); mitte(d, (450, 300), "max. 60 t · Schritt fahren", F("halb", 76), SCHWARZ, 840); ab(i, "waage", .25)
i, d = tafel(600, 200, "#101512"); mitte(d, (300, 100), "38 420 kg", F("halb", 120), "#ff5a2a"); ab(i, "waage_zahl", 0, 1)
i, d = tafel(800, 400, "#33363a"); mitte(d, (400, 120), "KELLER", F("bebas", 200), "#f0b41c"); mitte(d, (400, 290), "Büro · Anmeldung", F("halb", 84), "#f7f3e6"); ab(i, "bruch_buero", .12)

# --- Aussichtspunkt -----------------------------------------------------------------------------------------------------------
for k, (t, orte) in enumerate((("Blick auf Sunrock City", ("Hafen", "Wolkenkratzer", "Altstadt", "Strand", "Flughafen")), ("Die Berge im Norden", ("Skidorf", "Gipfelhütte", "Hohe Zinne", "Bergflughafen", "Tunnel")), ("Pflanzen und Tiere am Hügel", ("Kiefer", "Bussard", "Eidechse", "Wacholder", "Steinhuhn")))):
    i, d = tafel(1600, 800, "#dfe9ec")
    for y in range(560):
        q = y / 560; d.line([0, y, 1600, y], fill=tuple(int(a * (1 - q) + b * q) for a, b in zip((126, 170, 200), (244, 226, 190))))
    if k == 0:
        d.rectangle([0, 430, 1600, 560], fill="#5d93a8"); r_ = random.Random(3)
        [d.rectangle([x, 470 - h_, x + 34, 520], fill=c_) for x, h_, c_ in ((q * 36 + 100, r_.uniform(20, 60) + 210 * math.exp(-((q - 18) / 5) ** 2) * r_.uniform(.5, 1), r_.choice(["#8a8f96", "#a59b8c", "#767c86", "#b9ad9a"])) for q in range(38))]
        d.polygon([(0, 560), (0, 500), (500, 520), (1100, 505), (1600, 530), (1600, 560)], fill="#6f8455")
    else:
        berge(d, 1600, 560, 420, "#8fa3b4", 11 + k, 300); p = berge(d, 1600, 560, 500, "#66798a" if k == 1 else "#7c9160", 21 + k, 220); berge(d, 1600, 560, 555, "#4f6a48", 31 + k, 90)
    d.rectangle([0, 560, 1600, 800], fill="#f4efe0"); mitte(d, (800, 80), t, F("playfair", 96), "#26352c")
    for q, o in enumerate(orte):
        x = 160 + q * 320; d.line([x, 700, x, 380 + (q % 2) * 60], fill="#8f1d18", width=4); d.ellipse([x - 9, 371 + (q % 2) * 60, x + 9, 389 + (q % 2) * 60], fill="#8f1d18"); mitte(d, (x, 735), o, F("halb", 54), "#26352c", 300)
    ab(i, "info_%d" % k, .10)
i, d = holz(2000, 320, (96, 66, 42)); mitte(d, (1000, 155), "Kiosk am Falkenblick", F("lobster", 230), "#fbeecb", 1850); ab(i, "kiosk", .05)
i, d = tafel(800, 1200, "#fdf3e0"); mitte(d, (400, 110), "Eis & Getränke", F("lobster", 120), "#b3261e", 740)
for k, (a, p) in enumerate((("Kugel Eis", "1,80"), ("Kaffee", "2,90"), ("Limonade", "3,20"), ("Wasser", "2,50"), ("Brezel", "2,20"), ("Bockwurst", "4,50"), ("Postkarte", "1,50"))):
    d.text((70, 240 + k * 130), a, font=F("halb", 84), fill="#3a2417"); d.text((590, 240 + k * 130), p, font=F("halb", 84), fill="#b3261e")
ab(i, "eiskarte", .08)

# --- Skidorf ------------------------------------------------------------------------------------------------------------------
i, d = tafel(2000, 1000, "#1d4f8c"); berge(d, 2000, 1000, 760, "#9fc3e2", 7, 420); berge(d, 2000, 1000, 900, "#f3f7fa", 17, 260); d.rectangle([0, 880, 2000, 1000], fill="#0f2f57")
mitte(d, (1000, 170), "Willkommen im Skidorf", F("lobster", 230), WEISS, 1850); mitte(d, (1000, 940), "Lift  ·  Verleih  ·  Gipfelhütte  ·  Bergbahnhof", F("halb", 84), WEISS, 1800); ab(i, "skidorf", .08)
i, d = tafel(500, 800, "#1d4f8c"); d.rounded_rectangle([140, 60, 360, 280], 24, outline=WEISS, width=12); mitte(d, (250, 170), "P", F("fett", 210), WEISS); d.rectangle([70, 330, 430, 480], fill="#9fc79a"); mitte(d, (250, 405), "Parkschein", F("halb", 66), "#17241a")
[d.rounded_rectangle([110 + q % 3 * 100, 520 + q // 3 * 70, 185 + q % 3 * 100, 575 + q // 3 * 70], 8, fill="#cfd6dc") for q in range(9)]; ab(i, "parkschein", .08)
i, d = tafel(500, 500, "#f0c31c"); d.ellipse([20, 20, 480, 480], fill="#1f7a3f"); d.ellipse([58, 58, 442, 442], fill="#f0c31c"); mitte(d, (250, 250), "H", F("fett", 330), "#1f7a3f"); ab(i, "haltestelle", .06)
print(len([f for f in os.listdir(Z) if f.endswith(".png")]), "Bilder")
