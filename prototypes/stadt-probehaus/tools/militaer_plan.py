#!/usr/bin/env python3
"""Lageplan des Militärstützpunkts: python3 militaer_plan.py <assets/militaer> <src/militaer>
Eine Quelle für alles: schreibt die Bodenkarten (boden_a: Asphalt, Beton, Schotter, Matsch; boden_b: Reifenspuren, Öl, Flicken, Rasenhöhe),
die Höhen (boden_h.raw, float32, 1 m) und plan.json mit Gebäuden, Fahrzeugen, Ausrüstung, Laternen, Wegen der Soldaten.
Koordinaten: Meter der Szene, x nach Norden (Tor bei x = 160), z nach Osten. Weltlage: (410, 0, -1770)."""
import json
import math
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

X0, X1, Z0, Z1, R = -176, 372, -256, 256, 4     # Ausdehnung, Bildpunkte je m
B, H = (X1 - X0) * R, (Z1 - Z0) * R
rng = np.random.default_rng(11)
plan = dict(feld=[X0, Z0, X1, Z1], gebaeude=[], fahrzeuge=[], dinge=[], leuchten=[], striche=[], zaun=[], baeume=[], wege=[], leute=[], flecken=[], schilder=[])
P = lambda x, z: ((x - X0) * R, (z - Z0) * R)


def ebene():
    im = Image.new("L", (B, H), 0)
    return im, ImageDraw.Draw(im)


def rauschen(f, seed):
    g = np.random.default_rng(seed).random((max(2, int((Z1 - Z0) * f)), max(2, int((X1 - X0) * f)))).astype(np.float32)
    return np.asarray(Image.fromarray((g * 255).astype(np.uint8)).resize((B, H), Image.BICUBIC), np.float32) / 255


asphalt, da = ebene(); beton, db = ebene(); schotter, ds = ebene(); matsch, dm = ebene()
spur, dr = ebene(); oel, do = ebene(); flick, df = ebene()
kasten = lambda d, x0, z0, x1, z1, w=255: d.rectangle([P(x0, z0), P(x1, z1)], fill=int(w))


def zug(d, pts, breit, w=255):
    q = [P(*p) for p in pts]
    d.line(q, fill=w, width=int(breit * R), joint="curve")
    for p in q:
        d.ellipse([p[0] - breit * R / 2, p[1] - breit * R / 2, p[0] + breit * R / 2, p[1] + breit * R / 2], fill=w)


# --- Flächen ---------------------------------------------------------------------------------------
HAUPT = [(X1, 0), (-14, 0)]
zug(da, HAUPT, 8.0)                                   # Zufahrt und Hauptstraße
zug(da, [(70, -214), (70, 214)], 6.5)                 # Querstraße
zug(da, [(70, 60), (112, 60), (132, 60), (132, 0)], 6.5)  # Schleife durch die Tankstelle
for r in (14,):                                       # Ausrundungen der Kreuzungen
    for cx, cz in ((70, 0),):
        da.polygon([P(cx - r, cz), P(cx, cz - r), P(cx + r, cz), P(cx, cz + r)], fill=255)
da.polygon([P(X1 - 14, 0), P(X1, -15), P(X1, 15)], fill=255)  # Trichter an der Weststraße
kasten(db, -98, -152, -12, 132)                       # großes Vorfeld
kasten(db, 4, -78, 60, -20)                           # Antreteplatz
kasten(db, 134, -16, 157, 16)                         # Torbereich
kasten(db, 78, -30, 146, -20); kasten(db, 100, -20, 116, -4)  # Vorplatz Stab
for z in (-92, -127, -162):                           # Wege vor den Unterkünften
    kasten(db, 73, z + 12, 144, z + 14.4); kasten(db, 92, z + 9, 96, z + 12)
kasten(db, 74, -186, 144, -183)
kasten(db, 92, 48, 134, 72)                           # Tankplatz
do_pads = [(28, 172)]
for x, z in do_pads:
    db.ellipse([P(x - 17, z - 17), P(x + 17, z + 17)], fill=255)
    zug(da, [(x + 14, z), (70, z)], 5)
kasten(ds, 80, 112, 150, 216)                         # Munitionslager
zug(ds, [(-150, -226), (150, -226), (150, 226), (-150, 226), (-150, -226)], 4.2)  # Streifenweg am Zaun
kasten(ds, 6, 22, 62, 84)                             # Zeltlager
kasten(ds, 4, -214, 60, -190)                         # Funk und Wasser
kasten(ds, -146, 134, -100, 150)
zug(dm, [(33, -100), (33, -184)], 26)                 # Hindernisbahn
FAHR = [(-60, 132), (-58, 152), (-96, 166), (-126, 186), (-104, 212), (-60, 214), (-22, 206), (-8, 180), (-30, 160), (-58, 152)]
zug(dm, FAHR, 9)                                      # Übungsgelände für Panzer
dm.ellipse([P(-92, 178), P(-46, 202)], fill=200)
# Schotter als Bankett entlang der Straßen
bankett = Image.new("L", (B, H), 0)
bankett.paste(asphalt)
bankett = bankett.filter(ImageFilter.MaxFilter(9))

# --- Spuren, Öl, Flicken ------------------------------------------------------------------------------


def spurpaar(pts, breit, dicke, kraft):
    """Zwei parallele Reifen- oder Kettenspuren entlang eines gerundeten Zugs."""
    q = np.array(pts, float)
    for _ in range(3):                                # Chaikin
        a, b = q[:-1] * .75 + q[1:] * .25, q[:-1] * .25 + q[1:] * .75
        q = np.vstack([q[:1], np.stack([a, b], 1).reshape(-1, 2), q[-1:]])
    t = np.gradient(q, axis=0); t /= np.linalg.norm(t, axis=1, keepdims=True) + 1e-9
    n = np.c_[-t[:, 1], t[:, 0]]
    lage, d = ebene()
    for s in (-1, 1):
        d.line([P(*p) for p in q + n * s * breit / 2], fill=int(kraft), width=max(1, int(dicke * R)), joint="curve")
    global spur
    spur = Image.fromarray(np.maximum(np.asarray(spur), np.asarray(lage)) if kraft > 150 else np.clip(np.asarray(spur).astype(int) + np.asarray(lage) // 2, 0, 255).astype(np.uint8))


tore = [-124, -86, -48, -10]                          # Hallenmitten in z
for i, z in enumerate(tore):
    for k in (-5.2, 5.2):
        spurpaar([(-140, z + k), (-96, z + k), (-70, z + k * .8), (-50, z + 18), (-30, 0 + k), (0, k * .4), (60, 2)], 2.7, .55, 170 + 20 * (i % 2))
        spurpaar([(-140, z + k), (-92, z + k), (-60, z + k + 6), (-44, z + 40), (-55, 110), (-60, 140)], 2.8, .6, 150)
for k in range(26):
    z = rng.uniform(-145, 125); a = rng.uniform(-20, 20)
    spurpaar([(-96, z), (-70, z + a * .3), (-45, z + a), (-16, z + a * 1.6 + rng.uniform(-10, 10))], 2.1 + rng.random() * .8, .35 + .2 * rng.random(), rng.uniform(60, 140))
for s in (-2, 2):
    spurpaar([(X1, s), (160, s), (70, s), (0, s)], 1.9, .6, 120); spurpaar([(70 + s * .8, -210), (70 + s * .8, 210)], 1.8, .5, 110)
spurpaar(FAHR + FAHR[1:4], 2.8, .7, 255); spurpaar([(p[0] + rng.uniform(-2, 2), p[1] + rng.uniform(-2, 2)) for p in FAHR], 2.7, .7, 230)
for k in range(5):
    spurpaar([(rng.uniform(-90, -50), rng.uniform(176, 204)) for _ in range(5)], 2.8, .7, 220)
dr = ImageDraw.Draw(spur)
for k in range(7):                                    # Drehspuren von Kettenfahrzeugen
    x, z, r = rng.uniform(-85, -25), rng.uniform(-140, 120), rng.uniform(3, 6)
    w = rng.uniform(0, 360)
    for q in (r, r + 2.7):
        dr.arc([P(x - q, z - q), P(x + q, z + q)], w, w + rng.uniform(90, 230), fill=210, width=3)


def klecks(d, x, z, r, w):
    for _ in range(7):
        a, b, q = rng.normal(0, r * .5), rng.normal(0, r * .5), r * rng.uniform(.25, .8)
        d.ellipse([P(x + a - q, z + b - q * rng.uniform(.6, 1.2)), P(x + a + q, z + b + q)], fill=int(w))


for _ in range(150):
    klecks(do, rng.uniform(-96, -14), rng.uniform(-150, 130), rng.uniform(.15, .7), rng.uniform(120, 255))
for z in np.arange(-146, 128, 6.0):                   # Stellplätze tropfen besonders
    klecks(do, -28 + rng.normal(0, 1), z, rng.uniform(.4, .9), 230)
for _ in range(25):
    klecks(do, rng.uniform(94, 130), rng.uniform(50, 70), rng.uniform(.2, .8), rng.uniform(150, 255))
for _ in range(70):
    klecks(do, rng.uniform(-10, 370), rng.uniform(-3, 3), rng.uniform(.1, .4), rng.uniform(80, 200))
for x0, x1, z0, z1, n in ((-96, -16, -150, 128, 42), (6, 58, -76, -22, 9), (0, 370, -3.4, 3.4, 26), (67, 73, -210, 210, 24)):
    for _ in range(n):                                # ausgebesserte Stellen
        a, b = rng.uniform(1, 5), rng.uniform(.8, 3)
        x, z = rng.uniform(x0, x1), rng.uniform(z0, z1)
        kasten(df, x, z, min(x + a, x1), min(z + b, z1), rng.uniform(150, 255))
for _ in range(5):                                    # Leitungsgräben quer durch die Straße
    x = rng.uniform(170, 360); kasten(df, x, -4, x + .8, 4, 255)

# --- Zusammensetzen --------------------------------------------------------------------------------------
n1, n2 = rauschen(.25, 1), rauschen(1.3, 2)
weich = lambda im, r: np.asarray(im.filter(ImageFilter.GaussianBlur(r)), np.float32) / 255
A, C = weich(asphalt, .7), weich(beton, .6)
S = np.clip(np.maximum(weich(schotter, 5) * (0.75 + .7 * n2) - .12, weich(bankett, 4) * (.6 + .8 * n2) - .15), 0, 1)
M = np.clip(weich(matsch, 7) * (.65 + .9 * n2) - .12, 0, 1)
fest = np.maximum(A, C)
M = np.maximum(M, np.clip((weich(beton.filter(ImageFilter.MaxFilter(21)), 6) - .2) * (n1 * 1.6 - .55), 0, .8))   # ausgefahrene Ränder am Vorfeld
S *= 1 - fest; M *= 1 - fest
gras = np.clip(1 - np.maximum.reduce([A, C, S * 1.3, M * 1.3]), 0, 1)
# Rasenhöhe: gemäht um die Gebäude, hoch am Zaun
hoch = np.zeros((H, B), np.float32) + .38
zz, xx = np.mgrid[0:H, 0:B]
xx, zz = xx / R + X0, zz / R + Z0
rand = np.minimum.reduce([160 - xx, xx + 160, 240 - zz, zz + 240])
hoch += .5 * np.clip(1 - np.abs(rand) / 7, 0, 1) + .35 * (xx > 162) + .25 * ((xx < 0) & (zz > 135))
hoch = np.clip(hoch * (.7 + .6 * n1), 0, 1) * gras

# --- Höhen (1 m) -------------------------------------------------------------------------------------------
hz, hx = np.mgrid[Z0:Z1 + 1, X0:X1 + 1].astype(np.float32)
h = np.zeros_like(hx)
kern = np.maximum.reduce([np.abs(hx) - 166, np.abs(hz) - 246, np.zeros_like(hx)])
weg = np.where(hx > 150, np.maximum(np.abs(hz) - 6.0 - 11 * np.clip((hx - 356) / 14, 0, 1), 0), 1e3)
ab = np.minimum(kern / 7, weg / 4)
h -= .26 * np.clip(ab, 0, 1) ** 1.5
gr1 = lambda a: np.asarray(Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)).resize((X1 - X0 + 1, Z1 - Z0 + 1), Image.BOX), np.float32) / 255
frei = gr1(gras) ** 2
r1 = np.asarray(Image.fromarray((np.random.default_rng(5).random((60, 64)) * 255).astype(np.uint8)).resize((X1 - X0 + 1, Z1 - Z0 + 1), Image.BICUBIC), np.float32) / 255
h += frei * (r1 - .5) * .22 * (ab <= 0)
huegel = lambda x, z, rx, rz, a: a * np.exp(-(((hx - x) / rx) ** 2 + ((hz - z) / rz) ** 2) ** 1.6)
ueb = huegel(-104, 208, 11, 8, 3.2) + huegel(-24, 192, 9, 12, 2.4) + huegel(-126, 170, 7, 9, 2.8) + huegel(-69, 190, 9, 7, 1.8) + 0
h += ueb
wall = 4.2 * np.exp(-((hz - 221) / 4.6) ** 4) * 0  # Kugelfang liegt an der Schießbahn, siehe unten
SB = (-140, -215)                                       # Schießbahn westlich der Hallen: entlang z = -215..-160
h += 4.0 * np.exp(-((hz + 214) / 3.6) ** 4) * (1 / (1 + np.exp((np.abs(hx + 60) - 30) * 1.6)))
h += 2.2 * (np.exp(-((hx + 92) / 2.4) ** 4) + np.exp(-((hx + 28) / 2.4) ** 4)) * (1 / (1 + np.exp((np.abs(hz + 188) - 25) * 1.5)))

# --- Gebäude: [Modell, x, z, Drehung in Grad (0 = Front nach +z)] ---------------------------------------------
G = plan["gebaeude"]
for i, z in enumerate(tore):
    G.append(["halle", -98, z, 90, dict(tor=[1.0, .55, 1.0, .0][i])])
G.append(["carport", -101, 48, 90]); G.append(["carport", -101, 96, 90])
G += [["stab", 108, -30, 0], ["unterkunft", 108, -80, 0], ["unterkunft", 108, -115, 0], ["unterkunft", 108, -150, 0], ["kantine", 108, -186, 0]]
G += [["wache", 146, 8.6, 180], ["tanklager", 112, 39, 180], ["funkmast", 24, -203, 0], ["wasserturm", 48, -202, 0]]
for x in (98, 132):
    G.append(["bunker", x, 134, 0]); G.append(["bunker", x, 192, 0])
for x, z, w in ((-146, -224, 215), (146, -224, 145), (146, 224, 35), (-146, 224, -35), (150, -34, 90)):
    G.append(["turm", x, z, w])
G += [["schranke", 153, -.6, 90], ["schranke", 139, .6, -90], ["schiebetor", 160, 0, 90, dict(offen=1)]]
for i in range(5):
    G.append(["zelt", 12 + i * 11.5, 40, 0])
for i in range(4):
    G.append(["zelt", 12 + i * 11.5, 68, 0])
for i, x in enumerate((88, 91.5, 95)):
    G.append(["fahnenmast", x + 8, -13, 0, dict(flagge=i)])

# --- Zaun: Feldmitten alle 3 m, Draht nach außen ---------------------------------------------------------------
Zf = plan["zaun"]
for i in range(107):
    x = -160 + 1.5 + i * 3
    if x < 160:
        Zf += [[x, -240, 0], [x, 240, 180]] if False else [[x, -240, 180], [x, 240, 0]]
for i in range(160):
    z = -240 + 1.5 + i * 3
    Zf.append([-160, z, -90])
    if abs(z) > 5.5 :
        Zf.append([160, z, 90])
for i in range(24):                                     # innerer Zaun am Munitionslager
    Zf.append([79 + 1.5 + i * 3, 110, 180])
for i in range(36):
    z = 110 + 1.5 + i * 3
    if abs(z - 160) > 6:
        Zf.append([79, z, -90])

# --- Fahrzeuge: [Modell, x, z, Blickrichtung in Grad (0 = -z), Zustand] ------------------------------------------
F = plan["fahrzeuge"]
for i in range(4):
    F.append(["kampfpanzer", -28, -142 + i * 7.5, -90, {}])
for i in range(3):
    F.append(["schuetzenpanzer", -28, -105 + i * 7, -90, dict(auf=["rampe"] if i == 1 else [])])
for i in range(4):
    F.append(["leichtpanzer", -27, -78 + i * 5.5, -90, {}])
for i in range(3):
    F.append(["radpanzer", -28, 24 + i * 6.5, -90, dict(auf=["rampe"] if i == 2 else [])])
for i in range(3):
    F.append(["gelaendewagen", -26, 50 + i * 5, -90, {}])
F += [["lkw", -28, 72, -90, {}], ["lkw", -28, 79, -90, {}]]
for i, z in enumerate((30.8, 35.7, 40.6, 50.3, 60.2)):
    F.append(["lkw", -106.5, z, -90, {}])
for i, z in enumerate((79.2, 84.0, 93.6, 98.4)):
    F.append([["gelaendewagen", "gelaendewagen", "radpanzer", "lkw"][i], -106.0, z, -90, {}])
F += [["kampfpanzer", -112, -129.2, -90, dict(turm=35)], ["kampfpanzer", -126, -118.8, -90, dict(auf=["luke_fahrer"])], ["schuetzenpanzer", -113, -91.2, -90, dict(auf=["luke_fahrer"])], ["leichtpanzer", -112, -42.8, -90, {}], ["leichtpanzer", -121, -42.8, -90, {}], ["radpanzer", -114, -53.2, -90, dict(auf=["rampe"])]]
F += [["kampfpanzer", -84, 172, 60, dict(hang=1)], ["gelaendewagen", 124, -9, 90, {}], ["lkw", 113.5, 54.4, 90, {}], ["gelaendewagen", 62.5, 26, 0, {}], ["lkw", 90, 160, 90, {}], ["schuetzenpanzer", 199, -8.2, -90, {}]]

# fährt seine Runden auf dem Übungsgelände
F.append(["schuetzenpanzer", -58, 152, 60, dict(runde=[list(p) for p in FAHR[1:9]], tempo=6.5)])
# Kolonne beim Beladen mitten auf dem Vorfeld, zweite Reihe Panzer Rücken an Rücken
for i, n in enumerate(("gelaendewagen", "lkw", "lkw", "radpanzer", "lkw", "gelaendewagen")):
    F.append([n, -58 + (i % 2) * .3, 24 + i * 12.5, 0, {}])
for i, n in enumerate(("kampfpanzer", "kampfpanzer", "schuetzenpanzer", "schuetzenpanzer", "leichtpanzer", "leichtpanzer")):
    F.append([n, -60, -142 + i * 7.5, 90, dict(auf=["luke_fahrer"]) if i in (1, 3) else {}])
F += [["schuetzenpanzer", -72, -20, 25, dict(auf=["rampe"])], ["lkw", -76, 96, 180, {}]]

# --- Ausrüstung: [Gegenstand, x, y, z, Grad] -------------------------------------------------------------------------
D = plan["dinge"]
ding = lambda n, x, z, w=0.0, y=0.0: D.append([n, round(float(x), 2), y, round(float(z), 2), round(float(w), 1)])
u = lambda a, b: float(rng.uniform(a, b))
for i, z in enumerate(tore):                            # in den Hallen (Halle: Front x = -98, Rückwand x = -140)
    for k in range(3):
        ding("werkbank", -110 - k * 7.5, z - 13.9, 180, .02)
        ding("wagen", -112.5 - k * 7.5 + u(-.6, .6), z - 11.7 + u(-.4, .4), u(0, 360), .02)
    for k in range(3):
        ding("regal", -118 - k * 2.2, z + 14.0, 0, .02)
    ding("motor", -132, z - 8 + u(-1, 1), u(0, 40), .02); ding("oelwanne", -128.5, z - 3, u(0, 90), .02); ding("raeder", -137.5, z - 13.2, 0, .02); ding("raeder", -136, z - 13.3, 0, .02)
    for k in range(4):
        ding("fass" if k % 3 else "fass_rot", -138.6, z - 10.6 + k * .68, u(0, 360), .02)
    for k in range(3):
        ding("munkiste", -103 - k * 1.3, z + 13.8, u(-5, 5), .02)
    ding("munkiste", -103.5, z + 13.8, 3, .32); ding("trommel", -105.5, z - 13.4, 90, .02); ding("loescher", -104, z + 14.4, 0, 1.2); ding("bock", -118, z + 2.4, 0, .02); ding("bock", -118, z + 3.6, 0, .02)
    for k in range(5):
        ding("kegel", -99.5 + u(-1, 3), z + (-1) ** k * (12.4 + u(0, 1.5)), u(0, 360))
    ding("granaten", -125, z + 13.6, 0, .02); ding("generator", -134, z + 1.5, u(-20, 20), .02)
for z in np.arange(-150, 126, 14.0):                    # Vorfeld: Kegel, Kanister, Fässer zwischen den Fahrzeugen
    if rng.random() < .75:
        ding("kegel", -36 + u(-1, 1), z + u(-3, 3), u(0, 360))
for x, z, w in ((-15.5, -112, 90), (-15.5, -114.2, 90), (-15.6, -116.4, 85), (-15.5, 14, 90), (-15.5, 16.3, 94), (-16, 90, 90), (-16, 92.2, 88), (-16, 94.5, 92), (-18.6, 92, 90)):
    ding("munstapel", x, z, w)
for x, z in ((-16, -60), (-16, -57.5), (-17, 100), (-15.8, 103), (-62, 126), (-66, 127)):
    ding("palette", x, z, u(-10, 10)); ding("fass", x - .3, z - .2, 0, .144); ding("fass", x + .32, z - .1, 40, .144); ding("fass_rot", x, z + .30, 80, .144) if rng.random() < .6 else None
for x, z, w in ((-20, -152.8, 0), (-27, -152.9, 0), (-34, -153, 0), (-90, 137.5, 0), (-83, 137.4, 0), (40, -192, 0), (3, -196, 90)):
    ding("seecontainer", x, z, w)
ding("seecontainer", -27, -152.9, 180, 2.6)
for x, z, w in ((-48, 126, 0), (-44, 126.4, 8), (-40, 125.8, -4), (-20, 118, 90), (-20, 113, 88)):
    ding("planenstapel", x, z, w)
for x, z in ((-52, 128.5), (-53.4, 128.6), (-54.8, 128.4)):
    ding("raeder", x, z, u(0, 360))
for x, z, w in ((76, -96, 90), (76, -98, 90), (76, -131, 90), (76, -196, 90), (76, -198, 90), (76, -200, 90), (138, -38, 0)):
    ding("container", x, z, w)
for x, z in ((86, -26), (92, -26), (124, -26), (130, -26), (80, -79), (80, -114), (80, -149), (136, -79), (136, -114), (136, -149)):
    ding("bank", x, z + 2.2, 0)
for z in (39, 51.5, 89):                                # Ladung neben den Lkw der Kolonne
    for k in range(5):
        ding("munkiste", -61.6 - u(0, 1.6), z + u(-2, 5), u(-20, 20))
    ding("munstapel", -62.4, z + 6, 90); ding("palette", -54.6, z + u(0, 4), u(-8, 8)); ding("granaten", -54.6, z + 5.2, 0)
    ding("rucksack", -54.8, z - 1, u(0, 360)); ding("rucksack", -54.2, z - 1.6, u(0, 360)); ding("trommel", -63.5, z + 1, u(0, 90))
for k in range(7):                                      # Wartung im Freien am Schützenpanzer
    ding("kegel", -72 + 8 * math.cos(k * .9), -20 + 8 * math.sin(k * .9), u(0, 360))
ding("werkbank", -66.4, -24, 60); ding("wagen", -67, -21.8, 30); ding("oelwanne", -76.4, -17.6, 20); ding("motor", -66.8, -15.2, 80); ding("raeder", -77.4, -24, 45); ding("generator", -79, -14, 20)
for k, (x, z) in enumerate(((-47, -58), (-47, -59), (-46.4, -58.5), (-78, 100), (-79, 101))):
    ding("fass_rot" if k % 2 else "fass", x, z, 0)
# Tor: Sperren, Sandsäcke
for i, (x, z) in enumerate(((176, 2.4), (178.1, 2.4), (190, -2.4), (192.1, -2.4), (204, 2.4), (206.1, 2.4), (168, -6.5), (170.1, -6.5), (172.2, -6.5))):
    ding("jersey", x, z, 0)
for x, z, w in ((164, 8.5, 90), (164, 11.6, 90), (164, -8.2, 90), (150, 14.8, 180), (147, 14.8, 180)):
    ding("sandsack", x, z, w)
ding("sandbogen", 166, -13, -90); ding("sandbogen", 151, -12.5, -90)
for x, z in ((184, 7), (187, 8), (190, 7.2), (184, -8), (187.5, -8.6)):
    ding("igel", x, z, u(0, 90))
for i in range(6):
    ding("hesco", 168 + (i % 3) * 1.12, 14 + (i // 3) * 1.12, 0)
for z in (4.6, -4.6):
    for x in (141, 145, 150):
        ding("poller", x, z, 0)
# Zeltlager
for i in range(5):
    for s in (-1, 1):
        for k in range(3):
            ding("feldbett", 12 + i * 11.5 + s * 1.75, 38.6 - k * 2.4, 0, .06)
    ding("rucksack", 12 + i * 11.5 + u(-.5, .5), 33.0, u(0, 360), .06)
for i in range(4):
    for s in (-1, 1):
        for k in range(3 if i else 0):
            ding("feldbett", 12 + i * 11.5 + s * 1.75, 66.6 - k * 2.4, 0, .06)
for k in range(3):
    ding("feldtisch", 11 + (k % 2) * 2.2, 66 - k * 2.3, 0 if k % 2 else 180, .06)
for x, z, w in ((18, 48, 0), (20, 51, 20), (36, 49, 0), (42, 52, 90)):
    ding("feldtisch", x, z, w)
for k in range(10):
    ding("munkiste", u(12, 55), u(46.5, 54), u(0, 360)); ding("rucksack", u(10, 58), u(44.5, 47), u(0, 360))
ding("generator", 58, 62, 90); ding("generator", 58, 58, 90); ding("kanister4", 56.6, 60, 0); ding("kanister4", 56.7, 56.4, 30); ding("trommel", 57, 66, 20)
for z in (45, 75):
    ding("planenstapel", 61 - 3, z + 3, 90)
for i in range(9):
    ding("sandsack", 7 + i * 3.1, 84.5, 180)
# Munitionslager
for x in (98, 132):
    for zz in (134, 192):
        for k in range(8):
            ding("munstapel", x + (-2.5 if k % 2 else 2.5), zz - 3 - (k // 2) * 2.6, 90, .02)
        for k in range(3):
            ding("granaten", x - 1.2 + k * .0, zz - 12 - k * 1.0, 0, .02)
for x, z, w in ((92, 152, 0), (94.4, 152.2, 4), (92, 154.4, 0), (110, 146, 12), (118, 168, 90), (118, 170.2, 90)):
    ding("munstapel", x, z, w)
ding("palette", 104, 150, 10); ding("palette", 104, 150, 14, .144); ding("palette", 104.1, 150, 8, .288)
# Hindernisbahn auf der Mattenfläche, von Süden nach Norden
for n, z, w in (("huerden", -108, 0), ("wand", -122, 0), ("kriech", -127, 0), ("leiter", -141, 0), ("balance", -146, 0), ("hangel", -156, 0), ("reifen", -166, 0), ("wand", -176, 0)):
    ding(n, 28, z, w); ding(n, 38, z, w)
# Schießbahn: Stand bei z = -160, Scheiben vor dem Wall bei z = -214
ding("stand", -60, -160, 180)
for i in range(4):
    for j, z in enumerate((-180, -192, -206)):
        ding("scheibe", -60 - 5.1 + i * 3.4 + j * .5, z, 0)
for i in range(4):
    ding("munkiste", -65 + i * 3.4, -159, u(-8, 8), .06)
ding("windsack", 46, 158, 0)
for i in range(4):
    ding("sandsack", -91.5, -166 - i * 3.1, 90) if False else None

# --- Leuchten: [Art, x, z, Grad]; Ausleger zeigt bei 0 nach +z -----------------------------------------------------------
L = plan["leuchten"]
for x in range(20, 356, 28):
    L.append(["laterne", x, -6.2 if abs(x - 70) > 9 and not 130 < x < 160 else -9, 0])
for z in list(range(-200, -20, 30)) + list(range(30, 210, 30)):
    L.append(["laterne", 74.6, z, -90])
for z in (-150, -105, -67, -29, 22, 75, 130):
    L.append(["mast", -13, z, -90])
for x, z, w in ((62, -80, -45), (2, -18, 135), (8, 88, 90), (60, 20, -90), (28, 193, 180), (82, 164, 90), (150, 20, 200)):
    L.append(["mast", x, z, w])

# --- Markierungen: [x0, z0, x1, z1, Breite, Farbe (0 weiß, 1 gelb)] ---------------------------------------------------------
M_ = plan["striche"]
for x in np.arange(14, 356, 9.0):
    if abs(x - 70) > 9 and not 134 < x < 158:
        M_.append([float(x), 0, float(x) + 3, 0, .14, 0])
for s in (-1, 1):
    M_ += [[166, s * 3.75, 356, s * 3.75, .14, 0], [-10, s * 3.75, 60, s * 3.75, .14, 0], [80, s * 3.75, 128, s * 3.75, .14, 0]]
for z in np.arange(-14, 14, 3.0):                       # unterbrochene Randlinie der Weststraße in der Einmündung
    M_.append([371.6, float(z), 371.6, float(z) + 1.5, .14, 0])
M_.append([364.5, -3.7, 364.5, -.2, .4, 0])
for z in np.arange(-208, 208, 9.0):
    if abs(z) > 9:
        M_.append([70, float(z), 70, float(z) + 3, .12, 0])
M_ += [[136.5, -3.8, 136.5, -.2, .4, 0], [155.5, .2, 155.5, 3.8, .4, 0]]
for z in list(np.arange(-146, -48, 7.5)) + list(np.arange(20, 84, 6.5)):  # Stellplätze der Fahrzeuge
    M_.append([-34, float(z), -21, float(z), .12, 1])
M_ += [[-21, -146, -21, -48, .12, 1], [-21, 20, -21, 84, .12, 1], [-45, -148, -45, 128, .16, 1], [-91, -148, -91, 128, .16, 1]]
for i in range(6):                                      # Aufstellpunkte auf dem Antreteplatz
    for j in range(4):
        M_.append([14 + i * 7.0, -66 + j * 9.0, 14.5 + i * 7.0, -66 + j * 9.0, .5, 0])
M_ += [[6, -76, 58, -76, .12, 0], [6, -22, 58, -22, .12, 0], [6, -76, 6, -22, .12, 0], [58, -76, 58, -22, .12, 0]]
cx, cz = do_pads[0]
for i in range(48):
    a, b = math.tau * i / 48, math.tau * (i + .92) / 48
    M_.append([cx + 13 * math.cos(a), cz + 13 * math.sin(a), cx + 13 * math.cos(b), cz + 13 * math.sin(b), .45, 1])
M_ += [[cx - 3, cz - 2, cx + 3, cz - 2, .8, 0], [cx - 3, cz + 2, cx + 3, cz + 2, .8, 0], [cx, cz - 2, cx, cz + 2, .8, 0]]

# --- Bäume -----------------------------------------------------------------------------------------------------------------------
for x in (82, 96, 120, 134):
    for z in (-61, -100.5, -135.5, -171):
        plan["baeume"].append([("linde_strasse_b", "ahorn_strasse_a", "buche_park_a")[int(x + z) % 3], x + u(-2, 2), z + u(-1.5, 1.5) - 3, u(0, 360), u(.75, 1.05)])
for x, z in ((66, -14), (64, 14), (78, 84), (78, 98), (64, 100), (52, 104), (40, 108), (22, 102), (10, 112), (0, 60), (0, 74), (-2, 96), (66, 128), (56, 212), (40, 214), (8, 214), (128, 88), (140, 92), (146, 78), (64, -92), (64, -110), (63, -130)):
    plan["baeume"].append([("linde_strasse_b", "ahorn_strasse_a", "buche_park_a")[int(x * 3 + z) % 3], x + u(-1, 1), z + u(-1, 1), u(0, 360), u(.6, 1.0)])
for x in np.arange(180, 350, 17.0):
    for s in (-1, 1):
        plan["baeume"].append(["linde_strasse_b" if s > 0 else "ahorn_strasse_a", float(x) + u(-2, 2), s * u(11, 13), u(0, 360), u(.8, 1.1)])

# --- Menschen: stehende [Bewegung, x, z, Grad (0 = +z), Ausrüstung] und Wege --------------------------------------------------------
P_ = plan["leute"]
W = ["helm", "weste", "gewehr"]
for x, z, w, b in ((152.0, -4.9, 90, "umschauen"), (142.5, 4.9, 60, "stehen"), (164.8, -12.6, 90, "umschauen"), (150, 3.0, 80, "reden")):
    P_.append([b, x, z, w, W])
for i in range(6):                                      # angetretener Zug
    for j in range(3):
        P_.append(["stehen", 14.25 + i * 7.0 * .28 + 10, -58 + j * 1.6, 0, ["helm"]])
P_.append(["reden", 28.8, -48, 180, []]); P_.append(["zuhoeren", 31, -48.4, 180, []])
for x, z, w, b, a in ((-23, -120, 90, "reden", []), (-22, -121.4, 0, "zuhoeren", []), (-34.5, -68, 120, "umschauen", ["helm"]), (-111.5, -136.2, 0, "stehen", []), (-119, -126, 60, "reden", []), (-117.8, -125.2, 240, "zuhoeren", []), (-105, -97, 0, "handy", []), (-110, -61, 180, "umschauen", []),
                      (-19.5, 38.5, 180, "zuhoeren", ["helm", "weste"]), (-20.5, 36.8, 20, "reden", ["helm", "weste"]), (110.2, 51.0, 0, "stehen", []), (106, 63, 200, "reden", []), (105, 61.6, 20, "zuhoeren", []),
                      (19, 47, 0, "zuhoeren", []), (17, 49.2, 180, "reden", []), (37, 47.8, 0, "umschauen", ["helm"]), (44, 51.5, -90, "handy", []), (28, 56, 30, "reden", []), (29.2, 57, 210, "zuhoeren", []),
                      (92, 157.5, 90, "umschauen", W), (108, 148, 200, "reden", []), (106.8, 146.8, 30, "zuhoeren", []), (-62, -158.2, 180, "stehen", ["helm", "weste"]), (-55, -158.2, 180, "umschauen", ["helm", "weste"]), (-58, -155, 180, "reden", ["helm"]),
                      (-61, 40.5, 90, "zuhoeren", ["helm"]), (-60.8, 42, 200, "reden", ["helm"]), (-54.5, 53, -90, "umschauen", ["helm", "weste"]), (-61.2, 91, 90, "reden", []), (-54.9, 90.2, -80, "zuhoeren", ["helm", "weste"]), (-55, 27, -60, "reden", W), (-54, 28.2, 200, "zuhoeren", W), (-66, -26, -30, "umschauen", []), (-68, -19.8, -90, "reden", []), (-69, -21, 60, "zuhoeren", []), (-52, -128, -90, "reden", ["helm"]), (-52.6, -126.6, 160, "zuhoeren", ["helm"]), (-52, -96, -90, "handy", []),
                      (24, -104, 180, "umschauen", ["helm"]), (44, -124, -90, "reden", ["helm"]), (106, -26.5, 0, "reden", []), (107.4, -26, -100, "zuhoeren", []), (88, -181, 90, "handy", []), (104, -182, 180, "reden", []), (105.5, -183, 330, "zuhoeren", []),
                      (-74, 176, 30, "umschauen", ["helm", "weste"]), (24, 160, 0, "zuhoeren", ["helm"])):
    P_.append([b, x, z, w, a])
# in der Kantine (Fußboden 0,45 m, Bänke 0,46 m hoch) und in den Fluren
for bx, by, w in ((-15, 1.75, 180), (-15, 3.45, 0), (-9, 5.15, 180), (-9, 6.85, 0), (3, 5.15, 180), (3, 6.85, 0), (9, 5.15, 180)):
    for k in range(2):
        P_.append(["sitzen", 108 + bx + (-.9, .5)[k] + u(-.2, .2), -186 - by, w, [], .45])
P_ += [["stehen", 104, -193.4, 180, [], .45], ["stehen", 105, -193.5, 180, [], .45], ["umschauen", 88.5, -84.6, 20, [], .45], ["reden", 98, -35.6, 0, [], .45], ["zuhoeren", 98.9, -34.6, 220, [], .45]]
plan["wege"] = [
    dict(punkte=[[-150, -226], [150, -226], [150, -40], [150, -20]], art=W, n=2), dict(punkte=[[-150, 0], [-150, 226], [0, 226], [150, 226], [150, 30]], art=W, n=2), dict(punkte=[[-150, -226], [-150, 0]], art=W, n=1),
    dict(punkte=[[66, -180], [66, -100], [66, -16]], art=[], n=3), dict(punkte=[[74.8, -18], [74.8, -78], [90, -79]], art=[], n=2), dict(punkte=[[-38, -145], [-38, -60], [-38, 10], [-38, 80]], art=[], n=4), dict(punkte=[[-94, -120], [-94, -20], [-94, 60]], art=[], n=3),
    dict(punkte=[[66, 12], [66, 60], [66, 150]], art=["helm", "weste"], n=2), dict(punkte=[[10, 53], [56, 53]], art=[], n=3), dict(punkte=[[80, -24], [140, -24]], art=[], n=3), dict(punkte=[[80, -79.4], [140, -79.4]], art=[], n=2), dict(punkte=[[80, -184.4], [140, -184.4]], art=[], n=3),
    dict(punkte=[[84, 162], [140, 162]], art=W, n=1), dict(punkte=[[22, -100], [22, -182], [44, -182], [44, -100]], art=["helm"], n=4, kreis=1, eile=1.45)]

for x, z in ((-60, -170), (-60, -186)):
    pass
# Boden unter Gebäuden frei von Halmen
sperr, dq = ebene()
gr = dict(halle=(15.6, 42.6), carport=(20.4, 11.4), stab=(20.2, 14.2), unterkunft=(23.4, 13.4), kantine=(18.4, 15.4), zelt=(2.7, 8.1), wache=(3.8, 4.9), tanklager=(11.2, 13.2), bunker=(9.5, 18))
for g in G:
    if g[0] in gr:
        b, t = gr[g[0]]
        w = math.radians(g[3])
        dq.polygon([P(g[1] + a * math.cos(w) - c * math.sin(w), g[2] - a * math.sin(w) - c * math.cos(w)) for a, c in ((-b, -.4), (b, -.4), (b, t), (-b, t))], fill=255)
hoch *= 1 - np.asarray(sperr, np.float32) / 255
unter = np.asarray(sperr.filter(ImageFilter.MinFilter(3)).resize((X1 - X0 + 1, Z1 - Z0 + 1), Image.BOX), np.float32) / 255
unter[np.abs(hz - 34) < 40] *= hx[np.abs(hz - 34) < 40] < 0   # Zelte stehen auf dem Schotter
h = np.where(unter > .5, np.minimum(h, 0) * 0 - .04, h)          # unter den Bodenplatten liegt das Gelände tiefer
z8 = lambda a: (np.clip(a, 0, 1) * 255).astype(np.uint8)
ziel, quelle = sys.argv[1], sys.argv[2]
Image.fromarray(np.dstack([z8(A), z8(C), z8(S), z8(M)]), "RGBA").save(ziel + "/boden_a.png")
sp = np.minimum(weich(spur, .9) * 1.7, 1) * (.55 + .8 * n2)
Image.fromarray(np.dstack([z8(sp), z8(weich(oel, .9) * 1.6 * (.5 + n2)), z8(weich(flick, .4)), z8(hoch)]), "RGBA").save(ziel + "/boden_b.png")
h += .014 * np.clip((hx - 366) / 4, 0, 1) * (np.abs(hz) < 22)      # überdeckt den Rand der Weststraße
h.astype("<f4").tofile(ziel + "/boden_h.raw")
json.dump(plan, open(quelle + "/plan.json", "w"), separators=(",", ":"), ensure_ascii=False)
Image.fromarray(np.dstack([z8(A * .5 + C + S * .6 + sp * -.4), z8(C + S * .5 + gras * .6), z8(C + M * .5 + np.asarray(sperr) / 255)])).resize((B // 2, H // 2)).save("/tmp/plan.jpg")
print({k: len(v) for k, v in plan.items()})
