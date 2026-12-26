#!/usr/bin/env python3
"""Lagepläne und Bodenkarten der Orte an der Ringstraße: python3 tools/orte_plan.py <projektordner>
Liest assets/orte/orte.json, <ort>_h.raw, <ort>_fest.raw und die glb-Maße, schreibt assets/orte/<ort>_a.png, <ort>_b.png und src/orte/plan.json.
Alles in Weltmetern: x zu den Bergen, z nach Osten. Grad: 0 schaut nach +z, 90 nach +x."""
import json, math, os, random, struct, sys
import cv2
import numpy as np
from shapely.geometry import LineString, Point, Polygon, box
from shapely.affinity import rotate, translate
from shapely.strtree import STRtree

P = sys.argv[1] + "/"
INFO = json.load(open(P + "assets/orte/orte.json"))
WX, WZ = 820.0, 2030.0  # Ursprung der Straßenszene
UE = 4  # Überabtastung der Karten


def glb_masse(datei):
    b = open(datei, "rb").read()
    j = json.loads(b[20:20 + struct.unpack("<I", b[12:16])[0]])
    aus = {}
    for k in j["nodes"]:
        if "mesh" in k:
            a = [j["accessors"][p["attributes"]["POSITION"]] for p in j["meshes"][k["mesh"]]["primitives"]]
            aus[k["name"]] = [min(q["min"][i] for q in a) for i in (0, 1, 2)] + [max(q["max"][i] for q in a) for i in (0, 1, 2)]
    return aus


MASS = {d + "/" + n: m for d in ("dorf", "maschinen", "rast", "hof", "aussicht", "markt") for n, m in glb_masse(P + "assets/orte/" + d + ".glb").items()}
_s = json.load(open(P + "assets/haus/strassen.json"))
WALD = [(b[1] + WX, WZ - b[2]) for b in _s["baeume"] + _s["straeucher"]] + [(b[1] + WX, WZ - b[2]) for b in _s["wald"]]  # was schon vom Straßennetz steht
LATERNEN = [(b[0] + WX, WZ - b[1]) for b in _s["laternen"]]


def grund(m, x, z, deg, s=1.0):
    """Grundriss eines Teils mit den Maßen m, um deg gedreht."""
    w = math.radians(deg)
    c, d = math.cos(w), math.sin(w)
    return Polygon([(x + s * (a * c + b * d), z + s * (-a * d + b * c)) for a, b in ((m[0], m[2]), (m[3], m[2]), (m[3], m[5]), (m[0], m[5]))])


class Ort:
    def __init__(s, n, keim):
        s.n, s.i = n, INFO[n]
        s.nx, s.nz, s.x0, s.z0 = s.i["nx"], s.i["nz"], s.i["x0"], s.i["z0"]
        s.k = {j: np.zeros((s.nz, s.nx), np.float32) for j in range(1, 9)}  # 8 = Spuren
        s.fest = np.fromfile(P + f"assets/orte/{n}_fest.raw", np.uint8).reshape(s.nz, s.nx)
        s.h = np.fromfile(P + f"assets/orte/{n}_h.raw", "<f4").reshape(s.nz, s.nx)
        s.weg = cv2.distanceTransform((s.fest == 0).astype(np.uint8), cv2.DIST_L2, 5) * .5  # Abstand zur Fahrbahn
        s.p = {k: [] for k in ("haeuser", "teile", "dinge", "autos", "pflanzen", "baeume", "lampen", "leute", "wege")}
        s.belegt, s.hart, s.q = [], [], random.Random(keim)
        for x, z in WALD:
            if s.innen(x, z):
                s.belegt.append(Point(x, z).buffer(1.6))
        s.meldung = []

    def innen(s, x, z):
        return s.x0 < x < s.x0 + (s.nx - 1) * .5 and s.z0 < z < s.z0 + (s.nz - 1) * .5

    def hoehe(s, x, z):
        u, w = np.clip((x - s.x0) * 2, 0, s.nx - 1.001), np.clip((z - s.z0) * 2, 0, s.nz - 1.001)
        a, b = int(u), int(w)
        u, w = u - a, w - b
        return float((s.h[b, a] * (1 - u) + s.h[b, a + 1] * u) * (1 - w) + (s.h[b + 1, a] * (1 - u) + s.h[b + 1, a + 1] * u) * w)

    def strasse(s, x, z):
        return float(s.weg[int(np.clip(round((z - s.z0) * 2), 0, s.nz - 1)), int(np.clip(round((x - s.x0) * 2), 0, s.nx - 1))])

    def pflaster(s, x, z, r=2):
        """Wie stark ist der Boden ringsum befestigt oder Weg? Dort wächst nichts von selbst."""
        a, b = int(round((x - s.x0) * 2)), int(round((z - s.z0) * 2))
        q = slice(max(b - r, 0), b + r + 1), slice(max(a - r, 0), a + r + 1)
        return max(float(s.k[j][q].max(initial=0)) for j in ((1, 2) if s.n == "steinbruch" else (1, 2, 3)))

    # --- Bodenkarten
    def bild(s, f, weich=0.0):
        m = np.zeros((s.nz * UE, s.nx * UE), np.uint8)
        for g in (getattr(f, "geoms", None) or [f]):
            if g.is_empty:
                continue
            um = lambda r: np.round((np.array(r.coords) - (s.x0 - .25, s.z0 - .25)) * 2 * UE * 16).astype(np.int32)
            cv2.fillPoly(m, [um(g.exterior)] + [um(r) for r in g.interiors], 255, cv2.LINE_8, 4)
        a = cv2.resize(m, (s.nx, s.nz), interpolation=cv2.INTER_AREA).astype(np.float32) / 255
        return cv2.GaussianBlur(a, (0, 0), weich * 2) if weich else a

    def belag(s, k, f, weich=0.0, stark=1.0):
        s.k[k] = np.maximum(s.k[k], s.bild(f, weich) * stark)

    def ohne(s, ks, f):
        a = 1 - s.bild(f)
        for k in ks:
            s.k[k] *= a

    def linie(s, k, pts, breit, weich=0.0, stark=1.0):
        s.belag(k, LineString(pts).buffer(breit / 2), weich, stark)

    def spur(s, pts, b=1.9, stark=.6):  # zwei Reifenspuren
        l = LineString(pts)
        for d in (-b / 2, b / 2):
            g = l.offset_curve(d)
            s.k[8] = np.maximum(s.k[8], s.bild(g.buffer(.28), .22) * stark)

    # --- Dinge
    def frei(s, f, rand=0.0, strasse=.4):
        x, z = f.centroid.coords[0]
        if not s.innen(x, z) or min(s.strasse(*c) for c in [(x, z)] + list(f.exterior.coords)) < strasse:
            return False
        g = f.buffer(rand) if rand else f
        return not any(g.intersects(b) for b in s.belegt)

    def nimm(s, f, was, strasse=.3):
        for w, b in s.hart:
            if f.intersection(b).area > .05:
                s.meldung.append(f"{was} in {w}")
        d = min(s.strasse(*c) for c in f.exterior.coords)
        if d < strasse:
            s.meldung.append(f"{was} auf der Straße ({d:.1f} m)")
        s.belegt.append(f)
        s.hart.append((was, f))

    def haus(s, datei, n, x, z, deg, dy=0.0, rand=.6):
        m = MASS[f"{datei}/{n}"]
        s.p["haeuser"].append([datei, n, x, z, deg, dy])
        s.nimm(grund([m[0] + .5, 0, m[2] + .5, m[3] - .5, 0, max(m[5] - .9, .1)], x, z, deg), f"{n}@{x:.0f},{z:.0f}")
        s.belegt.append(grund(m, x, z, deg).buffer(rand))

    def teil(s, q, x, z, deg=0.0, g=1.0, dy=0.0, hang=None, fest=True):
        e = [q, round(x, 3), round(z, 3), round(deg, 2), round(g, 3), round(dy, 3)]
        if hang is not None:
            e.append(round(hang, 4))
        s.p["teile"].append(e)
        if fest:
            f = grund(MASS[q], x, z, deg, g * .94)
            s.nimm(f, f"{q}@{x:.0f},{z:.0f}", -1)

    def ding(s, n, x, z, deg=0.0, g=1.0, dy=0.0, r=.35):
        s.p["dinge"].append([n, round(x, 3), round(z, 3), round(deg, 1), g, dy])
        s.belegt.append(Point(x, z).buffer(r))

    def auto(s, x, z, deg, modell=None, farbe=None):
        m = modell or s.q.choice(["bmw_e30", "skoda_octavia", "skoda_octavia", "bmw_e30", "mercedes_sprinter"])
        s.p["autos"].append([m, s.q.randrange(9) if farbe is None else farbe, round(x, 2), round(z, 2), deg])
        l, b = (5.9, 2.1) if m == "mercedes_sprinter" else (4.6, 1.8)
        s.nimm(grund([-b / 2, 0, -l / 2, b / 2, 0, l / 2], x, z, deg), f"{m}@{x:.0f},{z:.0f}", -1)

    def pflanze(s, art, x, z, g=1.0, dy=0.0, deg=None, r=None, pruefen=True):
        f = Point(x, z).buffer(r if r is not None else .5 * g)
        if pruefen and not s.frei(f):
            return False
        s.p["pflanzen"].append([art, round(x, 2), round(z, 2), round(s.q.uniform(0, 360) if deg is None else deg, 1), round(g, 3), dy])
        s.belegt.append(f)
        return True

    def baum(s, art, x, z, g=None, r=2.0):
        f = Point(x, z).buffer(r)
        if not s.frei(f, 0, .8):
            return False
        s.p["baeume"].append([art, round(x, 2), round(z, 2), round(s.q.uniform(0, 360)), round(g or s.q.uniform(.85, 1.15), 3)])
        s.belegt.append(f)
        return True

    def reihe(s, q, pts, l, zu=False, dy=0.0, luecke=(), g=1.0):
        """Zaun, Mauer oder Geländer in Stücken der Länge l entlang eines Zugs; folgt der Neigung. luecke: [(x, z, r)]."""
        if zu:
            pts = pts + [pts[0]]
        for a, b in zip(pts[:-1], pts[1:]):
            L = math.dist(a, b)
            m = max(1, round(L / l))
            deg = math.degrees(math.atan2(-(b[1] - a[1]), b[0] - a[0]))
            for k in range(m):
                t0, t1 = k / m, (k + 1) / m
                p0, p1 = ([a[j] + (b[j] - a[j]) * t for j in (0, 1)] for t in (t0, t1))
                c = [(p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2]
                if any(math.dist(c, w[:2]) < w[2] for w in luecke) or s.strasse(*c) < .5:
                    continue
                h0, h1, hm = s.hoehe(*p0), s.hoehe(*p1), s.hoehe(*c)
                s.teil(q, c[0], c[1], deg, g * L / m / l, dy + (h0 + h1) / 2 - hm, (h1 - h0) / (L / m), False)
                s.belegt.append(LineString([p0, p1]).buffer(.3))

    def hecke(s, pts, art="hecke", g=1.0, l=1.0, zu=False, luecke=()):
        if zu:
            pts = pts + [pts[0]]
        for a, b in zip(pts[:-1], pts[1:]):
            L = math.dist(a, b)
            m = max(1, round(L / (l * g)))
            for k in range(m):
                x, z = (a[j] + (b[j] - a[j]) * (k + .5) / m for j in (0, 1))
                if any(math.dist((x, z), w[:2]) < w[2] for w in luecke) or s.strasse(x, z) < 1.0:
                    continue
                s.pflanze(art, x, z, g, -.05, math.degrees(math.atan2(-(b[1] - a[1]), b[0] - a[0])), .4, False)

    def streu(s, flaeche, zahl, arten, g=(.8, 1.2), r=1.0, baum=False, dy=0.0, strasse=1.0):
        """Verteilt Pflanzen zufällig in einer Fläche mit Mindestabstand."""
        x0, z0, x1, z1 = flaeche.bounds
        da = 0
        for _ in range(zahl * 25):
            if da >= zahl:
                break
            x, z = s.q.uniform(x0, x1), s.q.uniform(z0, z1)
            f = Point(x, z)
            if not flaeche.contains(f) or s.pflaster(x, z) > .25 or not s.frei(f.buffer(r), 0, strasse):
                continue
            w = s.q.uniform(*g)
            da += s.baum(s.q.choice(arten), x, z, w, r) if baum else s.pflanze(s.q.choice(arten), x, z, w, dy, None, r)
        return da

    def lampe(s, x, z, h, weit=9.0, kraft=1.6):
        s.p["lampen"].append([round(x, 2), round(z, 2), h, weit, kraft])

    def person(s, art, bewegung, x, z, deg, dy=0.0):
        s.p["leute"].append([art if isinstance(art, list) else [art], bewegung, round(x, 2), round(z, 2), deg, dy])

    def weg_(s, art, pts, rund=False, seite=0.0, handy=False):
        s.p["wege"].append([art if isinstance(art, list) else [art], [[round(a, 2), round(b, 2)] for a, b in pts], rund, seite, handy])

    def flecken(s, k, f, gross, anteil, stark, keim, weich=.12):
        """Unregelmäßige Flecken eines Belags in einer Fläche; gross = Fleckengröße in m, anteil 0 bis 1."""
        r = cv2.GaussianBlur(np.random.default_rng(keim).random((s.nz, s.nx)).astype(np.float32), (0, 0), gross * 2) + .35 * cv2.GaussianBlur(np.random.default_rng(keim + 1).random((s.nz, s.nx)).astype(np.float32), (0, 0), gross * .6) * .3
        g = np.quantile(r, 1 - anteil); b = r.std() * weich * 4
        s.k[k] = np.maximum(s.k[k], np.clip((r - g) / b, 0, 1) * s.bild(f, 1.0) * stark)

    def spiegel(s, x, z, b, t, h=14):
        s.p.setdefault("spiegel", []).append([x, z, b, t, h])

    def fertig(s, extra=None):
        dreck = cv2.GaussianBlur(np.random.default_rng(3).random((s.nz, s.nx)).astype(np.float32), (0, 0), 3)
        dreck = (dreck - dreck.min()) / (dreck.max() - dreck.min())
        s.k[8] = np.maximum(s.k[8], .28 * dreck * np.maximum(s.k[1], s.k[2]))
        a = np.dstack([s.k[j] for j in (1, 2, 3, 4)])
        b = np.dstack([s.k[j] for j in (5, 6, 7, 8)])
        b[..., 3] = np.maximum(b[..., 3], .004)
        from PIL import Image
        for q, e in ((a, "a"), (b, "b")):
            q = (q.clip(0, 1) * 255).round().astype(np.uint8)
            if e == "a":
                q[..., 3] = np.maximum(q[..., 3], 1)  # sonst verwirft der Import die Farben unter Alpha 0
            Image.fromarray(q, "RGBA").save(P + f"assets/orte/{s.n}_{e}.png")
        print(s.n, {k: len(v) for k, v in s.p.items() if v}, "HINWEISE" if s.meldung else "", *s.meldung[:14], sep="\n   " if s.meldung else " ")
        return s.p | (extra or {})


STADT = ["m_anzug", "f_jeans", "m_shirt", "f_kostuem", "m_pulli", "f_kleid", "m_sakko", "f_rock", "m_blau", "f_sport", "m_hemd", "f_alt"]
STEINE = ["klein_kiesel_a", "klein_kiesel_b", "klein_kiesel_c"]
KRAUT = ["ampfer", "loewenzahn_a", "loewenzahn_b", "scharbockskraut_a", "scharbockskraut_b"]


def leute_reihum(k):
    return STADT[k % 12:] + STADT[:k % 12]


# =========================================================================================================== Raststätte
def raststaette():
    o = Ort("raststaette", 5)
    o.spiegel(1062, 2630, 60, 60); o.spiegel(1080, 2700, 100, 50)
    # Beläge: Fahrgasse, Stellplätze, Lkw-Platz, Wirtschaftshof
    o.belag(1, Polygon([(1033, 2606.8), (1167, 2606.8), (1167, 2620), (1033, 2620)]))
    o.belag(1, box(1040, 2619, 1086, 2626)); o.belag(1, box(1034, 2686, 1123, 2713)); o.belag(1, box(1048, 2661, 1084, 2682))
    o.belag(2, box(1042, 2626, 1087.5, 2662)); o.belag(2, box(1030, 2684, 1033, 2713)); o.belag(2, box(1126, 2687, 1190, 2690)); o.belag(2, box(1127, 2700, 1143, 2719))
    s_ = [250, 1125.0, 2645.0]
    station = box(1089, 2619.6, 1161, 2670.2)
    o.belegt.append(station.buffer(.3)); o.hart.append(("KORALL", station.buffer(-.4)))
    for x in (1033.5, 1166.5):
        o.spur([(x, 2604), (x, 2640)], 1.8, .25)
    o.spur([(1036, 2613.5), (1164, 2613.5)], 1.8, .4); o.spur([(1040, 2609.6), (1160, 2609.6)], 1.8, .25)
    # Rasthaus mit Vorplatz und Terrasse
    X, Z = 1062, 2645
    o.haus("rast", "restaurant", X, Z, 180)
    for k in range(4):  # Beete zwischen Stellplätzen und Vorplatz
        x = 1046 + k * 9.6
        for q in range(4):
            o.teil("dorf/beet", x + q * 2.02, 2628.2, 0 if q % 2 else 180, 1.0, 0, None, False)
        o.belegt.append(box(x - 1.2, 2627.5, x + 7.4, 2628.9))
    for k, x in enumerate((1045, 1052.5, 1071.5, 1079, 1085)):
        o.baum(("ahorn_strasse_b", "linde_strasse_b")[k % 2], x, 2632.5 if k % 2 else 2631.5, .72 + .05 * (k % 3), 1.0)
        o.teil("rast/sandkasten", x, 2632.5 if k % 2 else 2631.5, 0, .5, 0, None, False)
    for k in range(6):  # Terrassentische am Rasthaus
        x, z = (1044.5, 1048.5, 1053)[k % 3] + (18.5 if k > 2 else 0) + 4, 2636.5 + (k % 2) * 1.6
        o.teil("rast/picknick", x, z, 90 * (k % 2) + 8, .95)
    for k, (x, z, d) in enumerate(((1055.4, 2630.3, 200), (1067.5, 2630.6, 165), (1075, 2636, 90))):
        o.teil("dorf/bank", x, z, d); o.teil("rast/muell", x + 1.6, z + .2, d)
    for k in range(3):
        o.teil("rast/wippe" if False else "rast/poller", 1059 + k * 3, 2626.8, 0)
    # Stellplätze: beide Seiten der Gasse
    belegt = {0, 1, 3, 4, 6, 8, 9, 10, 12, 14, 15}
    for k in range(17):
        x = 1042.2 + k * 2.6
        o.teil("rast/lose_strich", x, 2623.2, 0, 1, .012, None, False)
        if k < 16:
            o.teil("rast/parkstein", x + 1.3, 2625.6, 0)
            if k in belegt:
                o.auto(x + 1.3 + o.q.uniform(-.12, .12), 2622.9 + o.q.uniform(-.2, .2), o.q.choice((0, 180, 180)) + o.q.uniform(-1.5, 1.5), ("bmw_e30", "skoda_octavia")[k % 3 == 1])
    for k in range(22):
        o.teil("rast/bord", 1043.5 + k * 2, 2626.15, 0, 1, 0, None, False)
    for x in (1080, 1052):
        o.teil("rast/lose_pfeil", x, 2610.0, 90, 1.5, .012, None, False); o.teil("rast/lose_pfeil", x + 30, 2615.6, 270, 1.5, .012, None, False)
    # Lkw-Platz
    zug, auf = ["zug_rot", "zug_blau", "zug_weiss", "zug_gruen"], ["auflieger_0", "auflieger_2", "auflieger_3", "auflieger_holz"]
    for k in range(18):
        x = 1041.5 + k * 4.5
        o.teil("rast/lose_strich_lang", x, 2700.4, 0, 1, .012, None, False)
        if k < 17 and k in (0, 1, 3, 4, 5, 8, 10, 11, 14, 16):
            z = 2706.2 + o.q.uniform(-.5, .5)
            o.teil("maschinen/" + zug[(k * 3 + 1) % 4], x + 2.25, z, 0); 
            if k != 14:
                p = "maschinen/" + auf[(k * 5 + 2) % 4]; o.p["teile"].append([p, round(x + 2.25, 3), round(z - 2.1, 3), 0, 1, 0]); o.belegt.append(grund(MASS[p], x + 2.25, z - 2.1, 0))
            o.spur([(x + 2.25, 2690), (x + 2.25, 2711)], 2.0, .5)
    o.reihe("rast/bord", [(1036, 2713.2), (1123, 2713.2)], 2.0)
    for x in (1036, 1066, 1096, 1122):
        o.teil("rast/mast", x + .1, 2714.6, 0); o.lampe(x, 2712.8, 8.4, 17, 2.4)
    for x, z in ((1040, 2627.3), (1064, 2627.4), (1086.6, 2627.3)):
        o.teil("rast/mast", x, z, 0, .72); o.lampe(x, z - 1, 6, 12, 1.8)
    # Hof hinter der Küche
    o.ding("trashbag", 1072.5, 2663.3, 20); o.ding("trashbag", 1073.3, 2663.6, 130); o.ding("cardboard_box_01", 1069.5, 2663, 15); o.ding("wooden_crate_01", 1068.6, 2663.2, 60)
    for k in range(3):
        o.teil("rast/muell", 1075 + k * .9, 2663.2, 180, 1.25)
    o.auto(1061, 2667.5, 92, "mercedes_sprinter", 0); o.auto(1078.5, 2673, 0, "bmw_e30", 7)
    # Rastplatz: Kieswege, Pavillon, Spielplatz, WC
    o.haus("rast", "wc_haus", 1135, 2708, 180)
    o.linie(3, [(1127, 2692), (1145, 2694), (1158, 2700), (1172, 2701), (1186, 2694)], 1.7, .15); o.linie(3, [(1158, 2700), (1155, 2712), (1163, 2720)], 1.5, .15); o.linie(3, [(1135, 2701), (1138, 2693.5)], 1.8, .1)
    spiel = Polygon([(1163, 2705), (1184, 2704), (1187, 2716), (1178, 2723), (1165, 2719)]).buffer(1.2); o.belag(7, spiel, .2); o.belag(5, Point(1168.6, 2709).buffer(2.4))
    o.teil("rast/spielturm", 1177, 2712.5, 200); o.teil("rast/schaukel", 1181, 2719, 25) if False else o.teil("rast/schaukel", 1183, 2706.6, 80); o.teil("rast/wippe", 1171, 2717, 30); o.teil("rast/sandkasten", 1168.6, 2709, 10)
    o.teil("rast/pavillon", 1152, 2718, 180); o.belag(2, Point(1152, 2718).buffer(4), .05); o.teil("rast/picknick", 1152, 2718, 10)
    for k, (x, z) in enumerate(((1148, 2701), (1152, 2707.5), (1166, 2694.5), (1176, 2696.5), (1184, 2700), (1143, 2690.8 + 7))):
        o.teil("rast/picknick", x, z, k * 37); o.belag(4, Point(x, z).buffer(1.6), .5, .75)
        if k % 2:
            o.teil("rast/muell", x + 2.1, z + .6, 30)
    for x, z, d in ((1162.5, 2712.6, 90), (1174, 2702.4, 0)):
        o.teil("dorf/bank", x, z, d)
    for x, z in ((1147, 2697.4), (1160, 2703), (1176, 2700.2)):
        o.ding("street_lamp_01", x, z, 0, 1); o.lampe(x, z, 3.4, 9, 1.5)
    # Säule, Hecken, Bäume
    o.teil("rast/pylon", 1024.5, 2609.5, 90)
    o.hecke([(1040, 2605.8), (1160, 2605.8)], "hecke", .62, luecke=((1099, 2605.8, 0),)); o.hecke([(1037, 2715.6), (1123, 2715.6)], "hecke_frei", 1.0, 1.1)
    o.hecke([(1087.8, 2664), (1087.8, 2678)], "hecke", 1.0)
    o.belag(4, box(1039.5, 2605.2, 1160.5, 2606.4), .2, .8)
    o.streu(box(1020, 2716.5, 1125, 2729), 16, ["linde_strasse_a", "ahorn_strasse_a", "buche_park_a", "fichte_b"], (.8, 1.15), 2.6, True)
    o.streu(box(1125, 2690, 1190, 2729), 15, ["linde_strasse_b", "ahorn_strasse_b", "buche_park_a", "kiefer_b"], (.75, 1.05), 2.2, True)
    o.streu(box(1014, 2620, 1031, 2712), 10, ["linde_strasse_b", "ahorn_strasse_a", "fichte_b"], (.8, 1.1), 2.4, True); o.streu(box(1169, 2608, 1184, 2686), 10, ["linde_strasse_b", "ahorn_strasse_b", "kiefer_b"], (.8, 1.1), 2.4, True)
    for f, n in ((box(1014, 2606, 1032, 2714), 26), (box(1168, 2606, 1190, 2690), 26), (box(1126, 2690, 1190, 2729), 40), (box(1090, 2671, 1160, 2680), 22), (box(1040, 2664, 1047, 2680), 8)):
        o.streu(f, n, ["hartriegel", "hasel", "lorbeer", "buchskugel"], (.6, 1.0), 1.1)
        o.streu(f, n, KRAUT, (.8, 1.4), .3)
    # Menschen
    for k, (a, b, x, z, d) in enumerate((("reden", "m_blau", 1050.4, 2629.6, 90), ("zuhoeren", "m_hemd", 1051.6, 2629.6, 270), ("handy", "f_sport", 1063.5, 2627.9, 180), ("umschauen", "f_kleid", 1069, 2638, 200), ("stehen", "m_shirt", 1046.9, 2620.3, 300),
                                         ("umschauen", "m_pulli", 1057.6, 2689.5, 170), ("reden", "m_blau", 1066.5, 2689.2, 90), ("zuhoeren", "m_shirt", 1067.7, 2689.2, 270), ("handy", "m_hemd", 1092.0, 2689.4, 200),
                                         ("umschauen", "f_jeans", 1174, 2708.4, 40), ("stehen", "f_rock", 1170.8, 2705.4, 190), ("handy", "m_sakko", 1139.6, 2700.2, 180), ("reden", "f_alt", 1149.9, 2699.4, 60), ("zuhoeren", "m_pulli", 1151, 2700.1, 240))):
        o.person([b] + leute_reihum(k), a, x, z, d)
    o.weg_("m_anzug", [(1053, 2624.5), (1053, 2630), (1058.5, 2632.5), (1061, 2640.3)]) if False else None
    o.weg_("f_jeans", [(1043.5, 2634), (1060, 2633.8), (1086, 2634.2)], False, .3); o.weg_("m_shirt", [(1086, 2628.9 + 1.5), (1070, 2633.4), (1044, 2638.8)], False, .3); o.weg_("f_sport", [(1128, 2692.2), (1145, 2694), (1158, 2700), (1172, 2701), (1185, 2694.6)], False, .3)
    o.weg_("m_hemd", [(1124.5, 2688.6), (1100, 2689.4), (1070, 2689.4), (1040, 2689.2)], False, .2, True)
    return o.fertig({"station": [1125.0, 2645.0, 180.0, .15]})


# ================================================================================================================= Dorf
def dorf():
    o = Ort("dorf", 11)
    o.spiegel(2055, 1668, 60, 76, 18); o.spiegel(2078, 1602, 40, 56)
    r = (.9966, .0835)  # Richtung des zweiten Straßenstücks
    quer = lambda x, d: (x, 1681.0 + (x - 2140) * r[1] / r[0] + d)  # Punkt neben der Straße: Achse bei (2140, 1681)
    HAUSER = [("haus_a", 2069.4, 1586, 90), ("haus_d", 2069.4, 1605, 90), ("haus_f", 2069.4, 1623, 90), ("haus_b", 2090.6, 1585.5, 270), ("haus_e", 2090.6, 1602.5, 270), ("haus_c", 2090.6, 1621, 270)]
    sued, nord = 180 + 180 - 4.8, 180 - 4.8
    for k, (n, x) in enumerate((("haus_c", 2142), ("haus_a", 2162), ("haus_f", 2182), ("haus_b", 2201))):
        HAUSER.append((n, *quer(x, -10.2), sued))
    for k, (n, x) in enumerate((("haus_e", 2124), ("haus_d", 2144.5), ("haus_b", 2164), ("haus_a", 2184), ("haus_c", 2205))):
        HAUSER.append((n, *quer(x, 10.2), nord))
    for n, x, z, d in HAUSER:
        o.haus("dorf", n, x, z, d)
        w = math.radians(d); v = (math.sin(w), math.cos(w)); s = (math.cos(w), -math.sin(w)); P_ = lambda a, b: (x + s[0] * a + v[0] * b, z + s[1] * a + v[1] * b)
        o.belag(2, Polygon([P_(-1.1, -.2), P_(1.1, -.2), P_(1.1, 4.6), P_(-1.1, 4.6)]))  # Weg zur Haustür
        o.belag(2, Polygon([P_(-6.6, -9.4), P_(6.6, -9.4), P_(6.6, .7), P_(-6.6, .7)]), .1, .9) if False else o.belag(3, Polygon([P_(-7.2, -9.6), P_(7.2, -9.6), P_(7.2, .9), P_(-7.2, .9)]), .15)
        L = -26 if x < 2110 else -24
        G = [P_(-8.2, 2.9), P_(-8.2, L), P_(8.2, L), P_(8.2, 2.9)]  # Garten mit Zaun
        o.reihe("dorf/zaun", [P_(-1.5, 2.9), G[0], G[1], G[2], G[3], P_(1.5, 2.9)], 2.0)
        for a in range(3):  # Gemüsebeete hinten
            b0 = P_(-5.6 + a * 2.4, -13); b1 = P_(-5.6 + a * 2.4, -18.5); o.linie(5, [b0, b1], 1.3)
            for q in range(5):
                p = P_(-5.6 + a * 2.4, -13.4 - q * 1.15); o.pflanze(("ampfer", "hartriegel", "ampfer")[a], *p, (.8, .32, .7)[a], 0, None, .3)
        o.linie(2, [P_(3.2, -9.8), P_(3.2, -13), P_(3.4, -21)], 1.0)
        p = P_(4.2, -20); o.baum(o.q.choice(["ahorn_strasse_b", "linde_strasse_b"]), *p, .62, 1.6); o.pflanze(o.q.choice(["apfelbaum", "kirschbaum"]), *P_(-4.5, -21.5), 1, 0, None, 1.5)
        t_ = P_(5.7, -13.5); o.teil("dorf/brunnentrog", *t_, d + 90, .7) if o.q.random() < .5 else o.ding("outdoor_table_chair_set_01", *t_, d + 30, 1, 0, 1.2)
        for a, art, g in ((-6.8, "hartriegel", .55), (-5.2, "buchskugel", .7), (-3.4, "lorbeer", .55), (3.2, "buchskugel", .75), (4.9, "hartriegel", .5), (6.8, "lorbeer", .6)):
            o.pflanze(art, *P_(a, 1.95), g, 0, None, .3)
        for a, m, g in ((-1.7, "planter_pot_clay", 1), (1.75, "potted_plant_01", 1), (2.6, "watering_can_metal_01", 1)):
            o.ding(m, *P_(a, 1.55 if m != "watering_can_metal_01" else 1.2), o.q.uniform(0, 360), g, 0, .2)
        o.streu(Polygon(G).buffer(-1), 8, KRAUT, (.8, 1.5), .3)
    # Marktplatz mit Pflaster
    platz = Polygon([(2028, 1633), (2075.4, 1633), (2075.4, 1652), (2080, 1664), (2088, 1676), (2099, 1683), (2098, 1690), (2061, 1704.6), (2039, 1704.6), (2036, 1698), (2030, 1690)])
    o.belag(1, platz); o.belag(2, Point(2052, 1668).buffer(5.4)); o.belag(2, LineString([(2028, 1640), (2075, 1640)]).buffer(1.6)); o.belag(2, LineString([(2052, 1668), (2050, 1704)]).buffer(1.4)); o.belag(2, LineString([(2036, 1668), (2052, 1668)]).buffer(1.4))
    o.teil("dorf/brunnen", 2052, 1668); o.teil("dorf/maibaum", 2062, 1651)
    o.haus("dorf", "gasthof", 2050, 1707, 180); o.haus("dorf", "laden", 2033.5, 1669, 90)
    for a in range(4):
        w = math.radians(45 + a * 90); o.teil("dorf/bank", 2052 + 4.6 * math.sin(w), 1668 + 4.6 * math.cos(w), 45 + a * 90)
    for k in range(6):  # Biergarten vor dem Gasthof
        x, z = 2053.4 + (k % 3) * 4.0, 1698.4 - (k // 3) * 3.8
        o.teil("rast/picknick", x, z, 4 * (-1) ** k); o.teil("markt/schirm_" + ("rot", "gruen")[k % 2], x + 1.45, z + .9, k * 20)
    for x, z in ((2067.6, 1688.4), (2047, 1688.6)):
        o.baum("linde_strasse_a", x, z, .9, 1.0); o.teil("rast/sandkasten", x, z, 0, .55, 0, None, False)
    o.baum("linde_strasse_a", 2068.5, 1660, 1.0, 1.0); o.teil("rast/sandkasten", 2068.5, 1660, 0, .7, 0, None, False)
    for k, (x, z, d) in enumerate(((2039.2, 1663.5, 90), (2039.2, 1675, 90), (2070, 1643.5, 200))):
        o.teil("dorf/bank", x, z, d)
    # Markttag: zwei Standreihen, dazwischen eine Gasse mit Lichterketten und Wimpeln
    def stand(k, x, z, d, kunden=2):
        o.teil(f"markt/stand_{k}", x, z, d); w = math.radians(d); v, q = (math.sin(w), math.cos(w)), (math.cos(w), -math.sin(w)); P_ = lambda a, b: (x + q[0] * a + v[0] * b, z + q[1] * a + v[1] * b)
        i = len(o.p["leute"]); o.person(leute_reihum(i * 5 + 1), "stehen", *P_(-.3, -.32), d)
        for e in range(kunden):
            o.person(leute_reihum(i * 7 + e * 3 + 2), ("umschauen", "reden", "zuhoeren", "handy")[(i + e) % 4], *P_(-.9 + e * 1.3, 1.55 + .3 * (e % 2)), d + 180 + (-12, 14)[e % 2])
    for k, (x, z, d, n) in enumerate(((2047.4, 1639.6, 0, 2), (2051.6, 1639.6, 0, 1), (2055.8, 1639.6, 0, 2), (2067.2, 1640.4, 330, 1), (2047.6, 1650.6, 180, 2), (2051.8, 1650.6, 180, 1), (2056.0, 1650.6, 180, 2), (2069.6, 1652.6, 270, 2), (2070.6, 1657.2, 285, 1))):
        stand((k * 3 + k // 4) % 4, x, z, d, n)
    for k, (x, z, d) in enumerate(((2042.4, 1645.2, 0), (2050.4, 1645.2, 0), (2058.4, 1645.2, 0))):
        o.teil("markt/kette", x + 4, z, d, 1, 0, None, False); o.p["lampen"].append([round(x + 4, 2), round(z, 2), 3.3, 7.0, .8, 1])
    for x in (2042.4, 2050.4, 2058.4, 2066.4):
        o.teil("markt/kettenmast", x, 1645.2)
    for a, b in (((2050.4, 1691), (2058.4, 1691)), ((2058.4, 1691), (2066.4, 1691)), ((2050.4, 1701.9), (2058.4, 1701.9)), ((2058.4, 1701.9), (2066.4, 1701.9))):
        o.teil("markt/kette", (a[0] + b[0]) / 2, a[1], 0, 1, 0, None, False); o.p["lampen"].append([round((a[0] + b[0]) / 2, 2), round(a[1], 2), 3.3, 7.0, .8, 1])
    for x in (2050.4, 2058.4, 2066.4):
        for z in (1691, 1701.9):
            o.teil("markt/kettenmast", x, z)
    for x, z in ((2054.4, 1645), (2062, 1646.6)):
        o.lampe(x, z, 3.2, 9, 1.1)
    for x, z in ((2054.4, 1695.6), (2062.4, 1695.6)):
        o.lampe(x, z, 3.2, 9, 1.1)
    for k, (x, z) in enumerate(((2046.0, 1662.4), (2058, 1662.4), (2046, 1673.6), (2058, 1673.6), (2036.4, 1660.4), (2036.4, 1677.6), (2071.6, 1666.8), (2074.8, 1672.6), (2080, 1678.4), (2042.6, 1704), (2057.6, 1704), (2061.6, 1684.4))):
        o.teil(f"markt/kuebel_{k % 3}", x, z, k * 40)
    o.teil("markt/fahrradstaender", 2039.6, 1690.6, 90)
    for k in range(4):
        o.teil("markt/fahrrad_" + "ab"[k % 2], 2039.4, 1691.5 - k * .6, 2, 1, 0, None, False)
    for k, (x, z, d) in enumerate(((2033.6, 1638 + 4.6, 90), (2064, 1664.6, 200))):
        o.teil("dorf/bank", x, z, d) if o.frei(Point(x, z).buffer(.9)) else None
    for x, z in ((2046.6, 1654.9), (2047.6, 1655.3), (2049.3, 1636.6)):
        o.ding("wooden_crate_01", x, z, o.q.uniform(0, 90), 1)
    for x, z in ((2076.8, 1645), (2031.4, 1648.6), (2031.4, 1633.9 + .8), (2040.6, 1681.2)):
        o.baum("linde_strasse_b", x, z, .8, 1.0) and o.teil("rast/sandkasten", x, z, 0, .55, 0, None, False)
    for x, z in ((2044, 1660), (2060, 1674), (2057, 1645), (2070, 1672), (2036.5, 1645), (2042, 1692.5)):
        o.ding("street_lamp_01", x, z, o.q.choice((0, 90)), 1); o.lampe(x, z, 3.4, 10, 1.7)
    for z in (1580, 1597, 1613.5):
        for x in (2073.6, 2086.4):
            o.ding("street_lamp_01", x, z + (4 if x > 2080 else 0), 90 if x < 2080 else 270, 1, 0, .3); o.lampe(x, z + (4 if x > 2080 else 0), 3.4, 9, 1.3)
    for x in (2130, 2153, 2175, 2196):
        a = quer(x + 2, -6.9); o.ding("street_lamp_01", *a, 0, 1, 0, .3); o.lampe(*a, 3.4, 9, 1.3)
    for k, (x, z) in enumerate(((2074.6, 1636), (2074.6, 1639), (2074.6, 1642), (2075, 1645.5), (2075.2, 1649), (2076, 1653), (2078, 1658), (2080.6, 1663))):
        o.teil("rast/poller", x - .4, z, 0)
    # Kirche mit Friedhof
    o.haus("dorf", "kirche", 2016, 1640, 90); o.linie(3, [(2017.5, 1640), (2029, 1640)], 2.6, .1); o.linie(3, [(2022, 1640), (2022, 1652), (1990, 1652), (1986, 1640), (1987, 1628), (2022, 1628), (2022, 1640)], 1.5, .15)
    o.reihe("dorf/mauer", [(2027, 1643), (2027, 1660), (1979, 1660), (1979, 1620.5), (2027, 1620.5), (2027, 1637)], 2.0)
    for z in (1637, 1643):
        o.teil("dorf/mauer", 2027, z, 90, 1, .35, None, False)
    k = 0
    for z in (1622.4, 1631.6, 1654.2):
        for x in np.arange(1983, 2021, 2.5):
            if o.q.random() < .82 and (z != 1631.6 or x < 1992 or x > 2017) :
                f = grund(MASS["dorf/grab_0"], x, z, 0)
                if o.frei(f, .1):
                    o.teil(f"dorf/grab_{k % 3}", x + o.q.uniform(-.1, .1), z, o.q.uniform(-2, 2)); k += 1
                    if o.q.random() < .5:
                        o.teil(f"markt/kuebel_{k % 3}", x, z + .75, k * 50, .42, 0, None, False)
    for x, z, a in ((1983.5, 1657, "linde_strasse_a"), (2023.8, 1656.6, "ahorn_strasse_a"), (1982.6, 1638, "buche_park_a"), (2024, 1624, "linde_strasse_b")):
        o.baum(a, x, z, .95, 1.2)
    o.teil("dorf/bank", 2020.4, 1651, 180); o.teil("dorf/bank", 2003, 1650.6, 0) if False else None
    # Streuobstwiese mit Bienenstand, Zaun, Heuballen
    o.reihe("dorf/weidezaun", [(1966, 1680), (2019, 1676), (2028, 1700), (2030, 1745), (2008, 1778), (1972, 1778)], 3.0, True, luecke=((2024, 1690, 2.2),)); o.linie(4, [(2036, 1689), (2023, 1690), (2006, 1702), (2000, 1730)], 1.5, .5, .8); o.linie(7, [(2000, 1730), (1988, 1760)], 2, .8, .6)
    for a in range(5):
        for b in range(8):
            o.pflanze(("apfelbaum", "apfelbaum", "kirschbaum")[(a + b) % 3], 1975 + a * 10.5 + o.q.uniform(-1, 1) + (b % 2) * 3, 1688 + b * 11.5 + o.q.uniform(-1, 1), o.q.uniform(.85, 1.2), 0, None, 1.4)
    for k in range(5):
        o.teil("hof/rundballen", 1980 + k * 6 + o.q.uniform(-2, 2), 1746 + (k * 7) % 19, o.q.uniform(0, 180))
    # Bäuerliche Ecke hinter dem Gasthof, Schafe gibt es keine: Kühe weiden
    o.linie(4, [(2066, 1706), (2067, 1722), (2052, 1732)], 2.4, .5, .9); o.spur([(2066, 1706), (2067, 1722), (2052, 1732)], 1.6, .6)
    o.teil("maschinen/traktor", 2064.8, 1725, 200); o.teil("maschinen/kippanhaenger", 2057.6, 1729.4, 130)
    for k in range(4):
        o.ding("wine_barrel_01", 2042.6 + k * .95, 1720.6, k * 50, 1, 0, .5)
    for k in range(14):
        o.ding("wooden_crate_02", 2046.8 + (k % 5) * .8, 1721.4, k * 7 % 12, 1, .0 if k < 5 else .33 if k < 10 else .66, .5) if k < 5 else None
    for k, (x, z) in enumerate(((2044, 1752), (2054, 1760), (2066, 1748), (2076, 1766), (2090, 1752), (2062, 1772), (2101, 1764))):
        o.teil("hof/" + ("kuh_grasend", "kuh_a", "kuh_grasend_b", "kuh_liegend", "kuh_grasend", "kuh_c", "kuh_grasend_b")[k], x, z, o.q.uniform(0, 360))
    o.reihe("dorf/weidezaun", [(2036, 1742), (2110, 1738), (2114, 1778), (2036, 1782)], 3.0, True); o.teil("hof/traenke", 2070, 1743, 5)
    # Autos im Dorf, Spielplatz
    for x, z, d in ((2075.2 - 1.2, 1571, 0), (2086.6, 1571, 180), (2098.4, 1694.8 - 3.6 + 2, 250)):
        pass
    o.belag(3, box(2060, 1561, 2073.5, 1574), .1); o.belag(3, box(2086.5, 1561, 2100, 1573), .1)
    for x, z, d, m in ((2063, 1568, 0, "bmw_e30"), (2066.2, 1568.4, 180, "skoda_octavia"), (2069.6, 1568, 0, "mercedes_sprinter"), (2090, 1567.6, 0, "skoda_octavia"), (2097, 1567.6, 180, "bmw_e30")):
        o.auto(x, z, d, m)
    sp = box(2112, 1715, 2134, 1732); 
    o.belag(7, Polygon([(2110, 1722), (2132, 1722), (2134, 1736), (2112, 1737)]).buffer(1), .2); o.teil("rast/schaukel", 2116, 1732, 0); o.teil("rast/spielturm", 2124, 1728, 160); o.teil("rast/wippe", 2131, 1733, 60); o.teil("dorf/bank", 2121, 1737.6, 180); o.linie(3, [(2112, 1730), (2106, 1716), (2107, 1693)], 1.6, .2)
    # Grün rundum
    o.hecke([(1968, 1674), (2026, 1671)], "hecke_frei", 1.0, 1.1); o.hecke([(2060, 1636.4 - 4.6), (2036, 1631.8)], "hecke", .8)
    o.streu(Polygon([(1966, 1550), (2055, 1550), (2040, 1615), (1966, 1615)]), 26, ["linde_strasse_a", "ahorn_strasse_a", "buche_park_a", "fichte_a", "fichte_b"], (.8, 1.2), 3.2, True)
    o.streu(Polygon([(2120, 1550), (2208, 1550), (2215, 1640), (2130, 1640)]), 30, ["linde_strasse_a", "ahorn_strasse_a", "buche_park_a", "fichte_a", "fichte_b"], (.8, 1.2), 3.4, True)
    o.streu(Polygon([(2120, 1742), (2218, 1735), (2218, 1770), (2150, 1786), (2120, 1786)]), 26, ["fichte_a", "fichte_b", "buche_park_a", "ahorn_strasse_a"], (.85, 1.25), 3.2, True)
    o.streu(Polygon([(1966, 1550), (2215, 1550), (2215, 1780), (1970, 1786)]), 70, ["hasel", "hartriegel"], (.7, 1.2), 1.6); o.streu(Polygon([(1966, 1550), (2215, 1550), (2215, 1780), (1970, 1786)]), 130, KRAUT, (.8, 1.7), .4)
    o.streu(Polygon([(1966, 1550), (2215, 1550), (2215, 1780), (1970, 1786)]), 14, ["fels_findling_a", "fels_findling_b", "fels_findling_c"], (.35, .8), 1.4, False, -.12)
    # Menschen
    for k, (b, x, z, d) in enumerate((("reden", 2056.4, 1662, 90), ("zuhoeren", 2057.6, 1662.2, 270), ("lachen" if False else "reden", 2047.2, 1677.6, 40), ("zuhoeren", 2048, 1678.5, 220), ("umschauen", 2060, 1640.6, 270), ("handy", 2040.6, 1670.4, 90), ("stehen", 2029.6, 1642.3, 100), ("umschauen", 2020.6, 1649.5, 200),
                                      ("stehen", 2063.3, 1723.3, 110), ("umschauen", 2119.5, 1734.6, 190), ("handy", 2122.4, 1735.8, 180), ("reden", 2084.6 + 2.2, 1611.7, 0), ("zuhoeren", 2086.8, 1612.9, 180))):
        o.person(leute_reihum(k * 7 + 2), b, x, z, d)
    for k in range(4):
        w = 45 + k * 90
        if k != 2:
            o.person(leute_reihum(k * 3), "sitzen", 2052 + 4.62 * math.sin(math.radians(w)), 1668 + 4.62 * math.cos(math.radians(w)), w)
    o.weg_("f_kleid", [(2076.0, 1575), (2076.0, 1632), (2070, 1640), (2050, 1640), (2032, 1640)], False, .2); o.weg_("m_sakko", [(2072, 1634), (2061, 1657), (2058, 1676), (2052, 1689), (2050.5, 1701)], False, .3); o.weg_("f_alt", [(2039, 1645), (2041, 1664), (2045, 1679), (2060, 1686), (2084, 1684)], False, .3); o.weg_("m_pulli", [(2022, 1640), (2022, 1652), (1990, 1652), (1986, 1640), (1987, 1628), (2022, 1628)], True, 0)
    o.weg_("f_jeans", [quer(2125, 4.1), quer(2204, 4.1)], False, .2, True); o.weg_("m_blau", [(2084.0, 1636), (2084.0, 1575)], False, .1)
    return o.fertig()


# ============================================================================================================ Bauernhof
def hof():
    o = Ort("hof", 21)
    o.spiegel(966, 2470, 74, 66)
    # Hofplatz: Kopfsteinpflaster, betonierte Fahrspuren, Matsch am Stall
    o.belag(1, Polygon([(934.5, 2456), (944, 2450), (1000, 2449), (1000, 2491), (960, 2491), (952, 2488), (934.5, 2480)]).difference(Point(953.5, 2479).buffer(5.2)).difference(Point(979, 2464).buffer(4.2))); o.belag(2, Polygon([(932, 2464), (985, 2464), (985, 2476), (932, 2476)])); o.belag(2, box(960, 2476, 976, 2500)); o.belag(2, box(954, 2440, 982, 2449.5)); o.belag(1, box(980, 2418, 998, 2449.5)); o.belag(2, Point(990, 2430).buffer(3.4)); o.belag(2, Point(990, 2422).buffer(3.0))
    o.spur([(932, 2467), (962, 2468), (968, 2499)], 1.7, .8); o.spur([(932, 2472), (988, 2471), (990, 2436)], 1.7, .7); o.spur([(935, 2456), (955, 2453), (980, 2453)], 1.6, .8)
    o.belag(4, Polygon([(938, 2446), (985, 2450), (985, 2455), (940, 2457)]), 1.2, .55)
    o.haus("hof", "scheune", 968, 2500, 180); o.haus("hof", "stall", 968, 2440, 0); o.haus("dorf", "bauernhaus", 1003, 2470, 270)
    o.belag(2, Polygon([(996, 2468.6), (1003, 2468.6), (1003, 2471.4), (996, 2471.4)]))
    o.teil("hof/silo", 990, 2430, 0); o.teil("hof/silo_b", 990, 2423.6, 0) 
    o.teil("hof/misthaufen", 947, 2438, 0); o.belag(4, Point(947, 2441).buffer(4.5), 1.2)
    # Bauerngarten hinter und neben dem Haus
    o.reihe("dorf/zaun", [(1000.4, 2461.4), (1000.4, 2450.4), (1024, 2450.4), (1024, 2490), (1000.4, 2490), (1000.4, 2478.6)], 2.0)
    for a in range(6):
        o.linie(5, [(1015.6, 2453.5 + a * 2.3), (1022.5, 2453.5 + a * 2.3)], 1.4)
        for q in range(8):
            if a % 3 == 2:
                o.teil("hof/kuerbis", 1016 + q * .85, 2453.5 + a * 2.3, q * 50, o.q.uniform(.7, 1.2), 0, None, False) if q % 2 else o.pflanze("ampfer", 1016 + q * .85, 2453.5 + a * 2.3, .8, 0, None, .25)
            else:
                o.pflanze(("ampfer", "scharbockskraut_a")[a % 2], 1016 + q * .85, 2453.5 + a * 2.3, (.9, 1.6)[a % 2], 0, None, .25)
    o.linie(3, [(1001, 2470), (1000.8, 2482), (1014, 2484), (1014, 2452.5), (1002, 2452.5)], 1.1, .1)
    for x, z in ((1019, 2472), (1018.5, 2480.5), (1006, 2486.6)):
        o.pflanze("apfelbaum", x, z, 1.05, 0, None, 1.5)
    for z, a, g in ((2463.6, "hartriegel", .55), (2465.6, "buchskugel", .8), (2467.2, "lorbeer", .5), (2473, "lorbeer", .5), (2474.6, "buchskugel", .8), (2476.8, "hartriegel", .55)):
        o.pflanze(a, 1001.4, z, g, 0, None, .3)
    o.teil("dorf/bank", 1000.8, 2475.6, 270, 1, 0, None, False) if False else None
    # Hofladen und Parkplatz am Hofweg
    o.belag(3, Polygon([(934, 2492), (956, 2492), (956, 2507), (934, 2507)]), .15); o.teil("hof/hofladen", 953, 2496.5, 270); o.teil("hof/tafel_hofladen", 936.4, 2494.4, 290); o.person("f_alt", "stehen", 954.6, 2496.2, 270, .08); o.person("f_kleid", "umschauen", 950.4, 2496, 90); o.person("m_sakko", "reden", 950.6, 2497.4, 80)
    o.auto(938.6, 2503.4, 90, "skoda_octavia"); o.auto(938.8, 2500, 270, "bmw_e30"); o.auto(948.6, 2504.8, 180, "mercedes_sprinter", 3)
    for k in range(18):
        o.teil("hof/kuerbis", 951.2 + (k % 6) * .5, 2500.4 + (k // 6) * .5, k * 47, o.q.uniform(.8, 1.5), 0, None, False)
    o.belegt.append(box(950.6, 2499.8, 955, 2502.2))
    # Mitte des Hofs: Brunnen im Rasenrund, Linde mit Bänken, Holzstapel, Heuwagen, Blumen
    o.teil("dorf/brunnen", 979, 2464, 20, .82); o.reihe("rast/bord", [(979 + 4.3 * math.cos(a), 2464 + 4.3 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 15)], 2.0); o.reihe("rast/bord", [(953.5 + 5.3 * math.cos(a), 2479 + 5.3 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 18)], 2.0)
    for k, w in enumerate((30, 150, 270)):
        a = math.radians(w); o.teil("dorf/bank", 953.5 + 2.2 * math.sin(a), 2479 + 2.2 * math.cos(a), w)
    for k in range(8):
        a = k * math.pi / 4 + .2; o.pflanze(("hartriegel", "buchskugel", "lorbeer")[k % 3], 979 + 3.4 * math.sin(a), 2464 + 3.4 * math.cos(a), .45, 0, None, .3)
    for k, (x, z) in enumerate(((999.3, 2467.4), (999.3, 2472.8), (959.4, 2497.6 + 1), (976.4, 2498.6), (974.4, 2464), (956.2, 2470.5))):
        o.teil(f"markt/kuebel_{k % 3}", x, z, k * 60, .9)
    for r_ in range(4):  # Strohballen als Treppe
        for k in range(6 - r_):
            o.teil("hof/strohballen", 944.2 + k * 1.05 + r_ * .52, 2487.4, o.q.uniform(-2, 2), 1, r_ * .37, None, False)
    o.belegt.append(box(943.4, 2486.8, 950.4, 2488)); o.hart.append(("Strohtreppe", box(943.8, 2487, 950, 2487.8)))
    o.teil("maschinen/kippanhaenger", 945.6, 2462.5, 75); o.teil("markt/fahrradstaender", 996.6, 2480, 90); o.teil("markt/fahrrad_b", 996.4, 2479.6, 2, 1, 0, None, False)
    for k, (x, z) in enumerate(((964, 2454.6), (965, 2454.8), (964.5, 2455.7), (988, 2476.4), (989.2, 2476.2))):
        o.ding("wine_barrel_01", x, z, k * 50, 1, 0, .4)
    o.person("m_pulli", "umschauen", 981.6, 2460.4 - .6, 190); o.person("f_kleid", "reden", 951.6, 2484.6 + .8, 60); o.person("m_shirt", "zuhoeren", 952.9, 2486.2, 240)
    # Hühner mit Auslauf
    o.reihe("hof/maschendraht", [(940, 2512), (956, 2512), (956, 2528), (940, 2528)], 2.0, True); o.belag(4, box(941, 2513, 955, 2527), 1.0, .8); o.belag(7, box(941, 2513, 955, 2527), 1.0, .4); o.teil("hof/huehnerhaus", 951, 2524, 180); o.pflanze("apfelbaum", 944.5, 2523, .9, 0, None, .6)
    huhn = ["lose_huhn_weiss", "lose_huhn_braun", "lose_huhn_pickt", "lose_huhn_pickt_w"]
    for k in range(16):
        o.teil("hof/" + huhn[k * 7 % 4], o.q.uniform(941.5, 954), o.q.uniform(2513.4, 2520), o.q.uniform(0, 360), o.q.uniform(.92, 1.1), 0, None, False)
    for x, z in ((960.5, 2459), (961.3, 2460.1), (958, 2486), (957.2, 2487.4), (976.8, 2491.6), (984, 2457.3), (983.2, 2458.6), (995.8, 2461)):
        o.teil("hof/" + huhn[int(x) % 4], x, z, o.q.uniform(0, 360), 1, 0, None, False)
    # Maschinen und Kram auf dem Hof
    o.teil("maschinen/traktor", 982, 2482, 200); o.teil("maschinen/kippanhaenger", 987.6, 2486.6, 150); o.teil("maschinen/pflug", 989, 2457, 80); o.teil("dorf/brunnentrog", 957.5, 2461.4, 0, 1.2); o.teil("dorf/brunnen", 978.5, 2466 - 5.2, 0) if False else None
    for k in range(5):
        o.teil("hof/milchkanne", 953.4 + k * .48, 2443.3 + (k % 2) * .3 + 1.4, k * 40)
    for k in range(9):
        r_, q_ = divmod(k, 5) if k < 5 else (1, k - 5)
        o.teil("hof/rundballen", 985.6 + q_ * 1.38 + r_ * .69, 2505.5, 90, 1, r_ * 1.17, None, False)
    o.belegt.append(box(984, 2504, 994, 2507)); o.hart.append(("Ballen", box(984.6, 2504.6, 992.4, 2506.4)))
    for k in range(7):
        o.teil("hof/strohballen", 955.6 + (k % 3) * 1.05, 2482 + (k // 3) * .02 + 0, 90 if False else 0, 1, (k // 3) * .37, None, False)
    o.belegt.append(box(955, 2481.4, 959, 2482.6))
    for m, x, z, d in (("wooden_bucket_01", 958.9, 2461.2, 0), ("wooden_bucket_01", 955.4, 2445.9, 50), ("wine_barrel_01", 977.8, 2489.8, 0), ("wine_barrel_01", 978.8, 2490.1, 70), ("wooden_crate_01", 977.4, 2487.6, 25), ("metal_jerrycan", 984.4, 2484, 130), ("rubber_boots", 1000.0, 2466.9, 270), ("watering_can_metal_01", 1000.3, 2473.4, 40)):
        o.ding(m, x, z, d)
    o.teil("aussicht/steinbank", 958.8, 2491.4, 180) if False else None
    for x, z in ((953.5, 2479), (998.4, 2459)):
        o.baum("linde_strasse_a", x, z, 1.05, 1.0)
    for x, z in ((958, 2478.4), (986.6, 2461), (946, 2491), (978, 2447.6 + 1)):
        o.ding("street_lamp_01", x, z, 0, 1, 0, .3); o.lampe(x, z, 3.4, 10, 1.6)
    # Weide mit Kühen
    W = [(702, 2372), (922, 2372), (922, 2474), (700, 2474)]
    o.reihe("dorf/weidezaun", W, 3.0, True, luecke=((922, 2468, 2.2),)); o.teil("hof/gatter", 922, 2468, 90); o.linie(4, [(927.5, 2468), (918, 2468), (900, 2455), (880, 2442)], 2.4, .8, .95); o.spur([(927.5, 2468), (918, 2468), (900, 2455)], 1.6, .8)
    o.teil("hof/traenke", 876, 2438, 25); o.belag(4, Point(876, 2438).buffer(4.5), 1.6); o.belag(7, Polygon([(740, 2380), (820, 2384), (830, 2430), (760, 2440)]), 9, .5)
    for k in range(24):
        x, z = o.q.uniform(712, 912), o.q.uniform(2380, 2466)
        f = Point(x, z).buffer(2.2)
        if o.frei(f):
            o.teil("hof/" + ("kuh_grasend", "kuh_grasend_b", "kuh_a", "kuh_liegend", "kuh_grasend", "kuh_b", "kuh_c")[k % 7], x, z, o.q.uniform(0, 360)); o.belegt.append(f)
    o.streu(box(706, 2376, 916, 2470), 12, ["linde_strasse_a", "ahorn_strasse_a", "buche_park_a"], (.95, 1.25), 5, True); o.streu(box(706, 2376, 916, 2470), 9, ["fels_findling_a", "fels_findling_b", "fels_moos_c"], (.4, .9), 1.6, False, -.12); o.streu(box(706, 2376, 918, 2470), 90, KRAUT, (.9, 1.8), .4)
    # Felder
    def feld(art, x0, z0, x1, z1, dx, dz, rand, fein, grob, erde=True):
        F_ = box(x0, z0, x1, z1); o.belag(5, F_.buffer(.7), .3)
        nx, nz = int((x1 - x0) / dx), int((z1 - z0) / dz)
        for a in range(nx):
            for b in range(nz):
                x, z = x0 + (a + .5) * dx, z0 + (b + .5) * dz
                if any(math.hypot(x - q[0], z - q[1]) < q[2] for q in LOCH) or o.strasse(x, z) < 2.6:
                    continue
                am = min(x - x0, x1 - x, z - z0, z1 - z) < rand
                n = o.q.choice(fein) if am else grob
                o.teil("hof/" + n, x + o.q.uniform(-.06, .06), z + o.q.uniform(-.04, .04), o.q.choice((0, 90, 180, 270)) if art == "weizen" else o.q.choice((0, 180)), o.q.uniform(.92, 1.08), -.02, None, False)
        e = rand - .6
        for a in range(int((x1 - x0 - 2 * e) / 4)):
            for b in range(int((z1 - z0 - 2 * e) / 4)):
                x, z = x0 + e + 2 + a * 4, z0 + e + 2 + b * 4
                if any(math.hypot(x - q[0], z - q[1]) < q[2] + 3 for q in LOCH) or o.strasse(x, z) < 5:
                    continue
                o.teil("hof/lose_decke_" + art, x, z, 0, 1.003, 0, (o.hoehe(x + 2, z) - o.hoehe(x - 2, z)) / 4, False)
        o.belegt.append(F_.buffer(.6))
    LOCH = []
    feld("weizen", 1032, 2374, 1200, 2482, 1.0, 1.0, 4.0, ["feld_weizen_0", "feld_weizen_1"], "feld_weizen_oben")
    LOCH = [(1112, 2536, 5.5)]
    feld("sonnenblume", 1034, 2492, 1198, 2584, 1.5, .8, 3.2, ["feld_sonnenblume"], "feld_sonnenblume_grob")
    LOCH = [(820, 2532, 4.5)]
    feld("mais", 744, 2482, 920, 2583, 1.5, .8, 3.2, ["feld_mais"], "feld_mais_grob")
    # Im Sonnenblumenfeld eine Lichtung mit Bank und Vogelscheuchenplatz, Feldweg dazwischen
    o.belegt = [b for b in o.belegt if not (b.contains(Point(1112, 2536)) or b.contains(Point(820, 2532)))]
    o.teil("dorf/bank", 1112, 2538.4, 180); o.teil("hof/rundballen", 820, 2532, 30); o.belag(7, Point(1112, 2536).buffer(5), .6)
    o.linie(4, [(1026, 2487), (1202, 2487)], 3.0, .6, .9); o.spur([(1001, 2496), (1026, 2487), (1202, 2487)], 1.7, .9); o.linie(4, [(976, 2497), (1001, 2496), (1026, 2487)], 3.0, .5, .9)
    o.linie(4, [(926.6, 2477.6), (742, 2477.6)], 2.6, .6, .85); o.spur([(926.6, 2477.6), (742, 2477.6)], 1.7, .8)
    for k, (x, z, d) in enumerate(((1031, 2485.2, 0), (924.6, 2481, 90), (1031.6, 2489.2, 180))):
        o.teil(f"hof/feldschild_{(0, 2, 1)[k]}", x, z, d)
    o.teil("maschinen/traktor", 1064, 2487.2, 90); o.teil("maschinen/kippanhaenger", 1058.4, 2487.2, 90); 
    for k in range(6):
        o.teil("hof/rundballen", 1008 + (k % 3) * 5.5 + o.q.uniform(-1, 1), 2420 + (k // 3) * 9, o.q.uniform(0, 180))
    # Grün
    o.streu(box(1004, 2368, 1027, 2446), 7, ["linde_strasse_a", "ahorn_strasse_a", "buche_park_a"], (.85, 1.15), 3.4, True); o.streu(box(938, 2534, 1026, 2590), 20, ["linde_strasse_a", "ahorn_strasse_a", "buche_park_a", "ahorn_strasse_b"], (.85, 1.2), 3.6, True); o.streu(box(936, 2368, 1000, 2416), 12, ["linde_strasse_b", "ahorn_strasse_a", "buche_park_a"], (.85, 1.1), 3.4, True)
    for f in (box(936, 2366, 1028, 2436), box(936, 2508, 1030, 2590)):
        o.streu(f, 24, ["hasel", "hartriegel"], (.7, 1.2), 1.5); o.streu(f, 70, KRAUT, (.9, 1.8), .4)
    o.hecke([(1028, 2372), (1028, 2446)], "hecke_frei", 1.1, 1.1)
    # Menschen
    for k, (a, b, x, z, d) in enumerate((("m_hemd", "umschauen", 979.6, 2479.6, 60), ("m_blau", "reden", 957.4, 2455.6, 90), ("m_shirt", "zuhoeren", 958.7, 2455.6, 270), ("f_jeans", "handy", 940.6, 2498, 100), ("f_rock", "umschauen", 948.5, 2510.8, 0), ("m_pulli", "stehen", 1064.0 - 2.6, 2489.6, 120))):
        o.person([a] + leute_reihum(k), b, x, z, d)
    o.weg_("m_blau", [(968, 2492), (966, 2472), (962, 2453.5), (975, 2453)], False, 0); o.weg_("f_alt", [(998.5, 2470), (980, 2470), (957, 2489)], False, .2); o.weg_("m_shirt", [(945, 2477.4), (925, 2477.6), (850, 2477.6)], False, 0)
    return o.fertig()


# ============================================================================================================ Steinbruch
def steinbruch():
    o = Ort("steinbruch", 31)
    o.spiegel(1788, 2846, 40, 40, 12); o.spiegel(1885, 2722, 50, 36)
    import orte_form
    platz = orte_form.SOHLE
    innen = platz.buffer(-1); o.belag(3, innen, 3.0, .8); o.flecken(5, innen, 5, .42, .95, 7); o.flecken(4, innen, 7, .20, .8, 17); o.flecken(8, innen, 3, .22, .75, 27, .3); o.flecken(2, innen, 9, .25, .7, 37)
    kreis = [(1850 + 13 * math.sin(a), 2740 + 13 * math.cos(a)) for a in np.linspace(math.pi, 3 * math.pi, 40)]
    fahr = [(1850, 2700), (1850, 2727)]; bagger = [(1850, 2753), (1862, 2790), (1874, 2830), (1872, 2846)]; brech = [(1838, 2742), (1816, 2752), (1804, 2756)]; rampe = [(1862, 2738), (1900, 2722), (1935, 2712)] + [p for p, _ in orte_form.RAMPE]
    for l, b in ((fahr, 9), (kreis, 8), (bagger, 9), (brech, 8), (rampe, 7.5), ([(1838, 2748), (1836, 2765), (1826, 2790), (1800, 2800)], 8)):
        o.linie(2, l, b, .8); o.spur(l, 2.5, .8); o.spur([(x + 1.2, z + .7) for x, z in l], 2.3, .6); o.linie(4, l, 2, 1.5, .5)
    o.belag(1, box(1868, 2706, 1902, 2732)); o.belag(1, box(1846, 2702, 1870, 2712))
    o.teil("maschinen/waage", 1876, 2719, 0); o.teil("maschinen/buerocontainer", 1890, 2711, 270) if False else o.teil("maschinen/buerocontainer", 1890, 2714, 0); o.teil("maschinen/buerocontainer", 1897.4, 2714, 0)
    o.teil("maschinen/bruchtafel", 1838.6, 2703, 180); o.teil("maschinen/absperrung", 1842.6, 2701.5, 180); o.teil("maschinen/absperrung", 1857.4, 2701.5, 180)
    # Brecher mit Bändern und Halden
    o.teil("maschinen/brecher", 1800, 2768, 0); o.teil("maschinen/foerderband", 1810, 2768, 270) if False else None
    o.teil("maschinen/foerderband", 1788.0, 2768.5, 90 + 0, 1.0); o.teil("maschinen/haufen_fein", 1777.5, 2768.5, 40, 1.15)
    o.teil("maschinen/foerderband", 1800, 2752.4 - 1.6, 0); o.teil("maschinen/haufen_kies", 1800, 2739.8, 10, 1.2)
    for x, z, n, g in ((1779, 2748, "haufen_grob", 1.1), (1783, 2730, "haufen_fein", 1.0), (1799, 2723, "haufen_grob", 1.0), (1816, 2727.5, "haufen_kies", .95), (1820, 2706, "haufen_grob", .8), (1782, 2712, "haufen_kies", .9)):
        o.teil("maschinen/" + n, x, z, o.q.uniform(0, 360), g)
    for k in range(16):  # Trennblöcke der Halden
        o.teil("maschinen/betonblock", 1791.5, 2722 + (k % 8) * 1.62, 90, 1, (k // 8) * .8, None, False)
    o.belegt.append(box(1791, 2721, 1792, 2734))
    o.teil("maschinen/radlader", 1833, 2760, 285); o.teil("maschinen/bagger", 1870, 2857, 20); o.teil("maschinen/muldenkipper", 1881, 2849, 145); o.teil("maschinen/muldenkipper", 1862, 2776, 195); o.teil("maschinen/bagger", 1826, 2800, 300, .95)
    for k in range(9):  # Sprengschutt vor der Wand, Steinplatten zum Abtransport
        o.teil("maschinen/haufen_grob", 1838 + k * 8.5 + o.q.uniform(-2, 2), 2866 + 5 * math.sin(k * 1.9) + (4 if k > 5 else 0), o.q.uniform(0, 360), o.q.uniform(.5, .9), -.3, None, False)
    for k in range(6):
        o.teil("maschinen/steinplatten", 1886 + (k % 3) * 5.4, 2739 + (k // 3) * 3.6, 0)
    o.teil("maschinen/zug_gruen", 1908, 2728, 0); o.p["teile"].append(["maschinen/auflieger_mulde", 1908, 2725.9, 0, 1, 0]); o.belegt.append(box(1906, 2712, 1910, 2732))
    for x, z, d in ((1884, 2722.5, 90), (1888.5, 2722.6, 270), (1901, 2722.8, 90)):
        o.auto(x, z + 1.5, d if False else 0, None if x != 1901 else "mercedes_sprinter")
    # Blöcke an der Absturzkante der Rampe
    for (a, _), (b, _) in zip(orte_form.RAMPE[:-1], orte_form.RAMPE[1:]):
        L = math.dist(a, b); r = ((b[0] - a[0]) / L, (b[1] - a[1]) / L); n = (-r[1], r[0]); s_ = 1
        m = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
        if o.hoehe(m[0] + n[0] * 7, m[1] + n[1] * 7) > o.hoehe(m[0] - n[0] * 7, m[1] - n[1] * 7):
            s_ = -1
        for k in range(int(L / 2.4)):
            p = (a[0] + r[0] * (k + .5) * 2.4 + n[0] * 4.3 * s_, a[1] + r[1] * (k + .5) * 2.4 + n[1] * 4.3 * s_); o.teil("maschinen/betonblock", *p, math.degrees(math.atan2(-r[1], r[0])), 1, -.04, None, False); o.belegt.append(Point(p).buffer(.9))
    # Vorratshalden, Blockreihen und wartende Maschinen auf der Sohle
    for x, z, n, g in ((1930, 2742, "haufen_kies", 1.25), (1918, 2752, "haufen_grob", 1.1), (1938, 2762, "haufen_fein", 1.3), (1928, 2782, "haufen_grob", 1.2), (1940, 2800, "haufen_kies", 1.0), (1778, 2808, "haufen_grob", 1.2), (1790, 2818, "haufen_kies", .9), (1908, 2856, "haufen_grob", 1.3), (1920, 2846, "haufen_grob", .9), (1896, 2866, "haufen_grob", 1.0)):
        o.teil("maschinen/" + n, x, z, o.q.uniform(0, 360), g, -.05)
    o.teil("maschinen/radlader", 1914, 2768, 60); o.teil("maschinen/muldenkipper", 1904, 2786, 230); o.teil("maschinen/zug_weiss", 1918, 2733, 285); o.belegt.append(box(1906, 2728, 1930, 2740))
    for k in range(18):
        o.teil("maschinen/betonblock", 1908.5 + (k % 9) * 1.66, 2772.5 + 6 * 0, 0, 1, (k // 9) * .8, None, False)
    o.belegt.append(box(1907, 2771.6, 1923, 2773.4))
    for k in range(5):
        o.teil("maschinen/steinplatten", 1846 + k * 5.0, 2801 + (k % 2) * .6, 8 * (-1) ** k)
    # Kram, Felsbrocken, Licht
    for m, x, z, d in (("wooden_crate_02", 1894, 2716.6, 10), ("metal_jerrycan", 1885.8, 2716.4, 40), ("cement_bag", 1900.6, 2717, 0), ("metal_tool_chest", 1886.2, 2713.4 + 1.6, 0)):
        o.ding(m, x, z, d)
    for x, z in ((1868, 2708), (1904, 2712), (1838, 2726), (1812, 2760), (1856, 2838)):
        o.teil("rast/mast", x, z, 0); o.lampe(x, z, 8.4, 18, 2.4)
    sohle = platz.buffer(-3)
    o.streu(sohle, 70, ["fels_block_a", "fels_block_b", "fels_findling_a", "fels_findling_c"], (.25, .8), 1.3, False, -.1, 2.0); o.streu(sohle.difference(platz.buffer(-14)), 40, ["fels_block_a", "fels_block_b"], (.6, 1.3), 1.8, False, -.2, 2.0); o.streu(sohle, 160, STEINE, (1.0, 2.6), .5, False, 0, 1.5)
    aus = Polygon([(1752, 2678), (1970, 2678), (1994, 2762), (2002, 2880), (1982, 2948), (1938, 2972), (1802, 2974), (1750, 2938), (1734, 2860), (1736, 2762)])
    oben = aus.difference(platz.buffer(72)).buffer(0)
    o.belag(7, aus.difference(platz.buffer(4)), 3, .5)
    o.streu(aus.difference(platz.buffer(6)), 90, ["hasel", "hartriegel", "fichte_jung"], (.6, 1.1), 1.4); o.streu(aus.difference(platz.buffer(3)), 60, ["fels_block_a", "fels_block_b", "fels_findling_b"], (.4, 1.2), 1.8, False, -.2); o.streu(aus.difference(platz.buffer(3)), 150, KRAUT, (.9, 1.9), .4)
    for x, z in ((1770, 2690), (1955, 2690)):
        o.streu(Point(x, z).buffer(22).difference(platz.buffer(-4)), 7, ["kiefer_b", "fichte_b", "ahorn_strasse_b"], (.8, 1.1), 2.6, True)
    o.streu(Point(1788, 2846).buffer(19).difference(Point(1788, 2846).buffer(12)), 26, ["farn_a", "ampfer", "strandhafer_a"], (.9, 1.7), .5); o.streu(Point(1788, 2846).buffer(24).difference(Point(1788, 2846).buffer(17)), 8, ["hasel", "hartriegel"], (.7, 1.0), 1.2)
    for k, (a, b, x, z, d) in enumerate((("m_blau", "reden", 1889.2, 2717.4, 90), ("m_hemd", "zuhoeren", 1890.4, 2717.4, 270), ("m_shirt", "umschauen", 1872.8, 2710.4, 20), ("m_blau", "handy", 1884.4, 2737.2, 200), ("m_hemd", "umschauen", 1859.6, 2846, 40), ("m_pulli", "stehen", 1812.4, 2757, 240))):
        o.person([a] + leute_reihum(k), b, x, z, d)
    o.weg_("m_blau", [(1886, 2719.5), (1872, 2726.5), (1880, 2738), (1898, 2736)], False, 0); o.weg_("m_shirt", [(1808, 2760.5), (1822, 2763), (1828, 2778)], False, 0)
    return o.fertig({"teich": [1788.0, 2846.0, 14.6, -.35]})


# ========================================================================================================== Aussichtspunkt
def aussicht():
    o = Ort("aussicht", 41)
    o.spiegel(2496, 730, 60, 70)
    C = (2505.0, 735.0)
    kreis = lambda r, a0, a1, n=30, c=C: [(c[0] + r * math.cos(math.radians(a0 + (a1 - a0) * k / n)), c[1] + r * math.sin(math.radians(a0 + (a1 - a0) * k / n))) for k in range(n + 1)]
    # Winkel: 0 = +x (Berge), 90 = +z, 180 = -x (Stadt und Meer), 270 = -z
    o.belag(2, Point(2497, 709).buffer(12.5)); o.belag(2, Polygon([(2484, 700), (2512, 696), (2524, 697), (2522, 712), (2512, 724), (2484, 722)]).buffer(1.5)); o.spur(kreis(8.0, 0, 360, 40, (2497, 709)), 1.7, .5)
    terr = Polygon(kreis(37.5, 128, 232) + [(2487, 722.5), (2487, 758)]); o.belag(1, terr); o.linie(3, [(2487, 726), (2500, 730), (2510, 742), (2508, 755), (2492, 762), (2482, 757)], 2.0, .15); o.linie(3, [(2500, 727), (2502, 733)], 2.4, .1); o.linie(3, [(2510, 742), (2524, 744), (2533, 738)], 1.6, .15); o.belag(2, Point(2534, 737).buffer(3.4)); o.belag(3, Point(2505, 746).buffer(5), .2)
    o.haus("aussicht", "kiosk", 2507, 748, 180); o.teil("aussicht/turm", 2481, 747, 90)
    # Mauer rund um das Plateau, vorne Geländer
    o.reihe("aussicht/gelaender", kreis(38.4, 126, 236, 34), 2.0); o.reihe("dorf/mauer", kreis(38.8, 122, -40, 48), 2.0)
    for k, a in enumerate((150, 163, 176, 189, 202, 215)):
        x, z = kreis(36.3, a, a, 1)[0]; d = math.degrees(math.atan2(math.cos(math.radians(a)), math.sin(math.radians(a))))
        if k in (0, 2, 5):
            o.teil("aussicht/fernrohr", x, z, d)
        else:
            o.teil(f"aussicht/infotafel_{(1, 3, 4).index(k)}", x, z, d + 180)
    for a in (157, 170, 183, 196, 209):
        x, z = kreis(31.6, a, a, 1)[0]; o.teil("dorf/bank", x, z, math.degrees(math.atan2(math.cos(math.radians(a)), math.sin(math.radians(a)))))
    o.teil("aussicht/windrose", 2478.5, 734, 0)
    for k, (x, z) in enumerate(((2499.5, 742.5), (2513.6, 744), (2501, 738.6), (2512.5, 739.4))):
        o.teil("rast/picknick", x, z, 30 * k)
    for x, z, d in ((2503.2, 741.6, 180), (2486.5, 753, 90), (2489, 724.6, 0)):
        o.teil("rast/muell", x, z, d)
    o.teil("aussicht/feuerkorb", 2534, 737, 0)
    for k in range(4):
        w = math.radians(k * 90 + 20); o.teil("aussicht/steinbank", 2534 + 2.6 * math.sin(w), 737 + 2.6 * math.cos(w), k * 90 + 20)
    # Parkplätze am Wendekreis
    for k in range(6):
        x = 2485.6 + k * 2.7; o.teil("rast/lose_strich", x, 720.6, 0, .9, .012, None, False)
        if k in (0, 1, 3, 4):
            o.auto(x + 1.35, 720.4, o.q.choice((0, 180)) + o.q.uniform(-2, 2), ("bmw_e30", "skoda_octavia", "mercedes_sprinter", "bmw_e30", "skoda_octavia")[k])
    for k in range(7):
        o.teil("rast/parkstein", 2486.9 + k * 2.7, 723.0, 0) if k < 5 else None
    o.teil("aussicht/tafel" if False else "hof/tafel_hofladen", 2510.6, 744.4, 160) if False else None
    for x, z in ((2486.4, 731), (2497.6, 732.4), (2514.4, 748.6), (2494, 757.5), (2529.4, 741)):
        o.ding("street_lamp_01", x, z, 0); o.lampe(x, z, 3.4, 10, 1.6)
    # Bewuchs: am Hang Kiefern, oben einzelne; zur Stadt hin frei
    alles = Point(C).buffer(49)
    frei_ = alles.difference(Polygon([C] + kreis(80, 128, 236)).buffer(3))
    o.streu(frei_.difference(Point(C).buffer(40)), 44, ["kiefer_a", "kiefer_b", "fichte_b", "kiefer_b"], (.75, 1.1), 2.4, True); o.streu(frei_.intersection(Point(C).buffer(37)), 10, ["kiefer_b", "kiefer_a", "linde_strasse_b"], (.75, .95), 3.0, True)
    o.belag(6, alles.difference(Point(C).buffer(42)), 2.5, .45); o.belag(5, Point(C).buffer(43).difference(Point(C).buffer(39.5)), 1.0, .5)
    o.streu(alles.difference(Point(C).buffer(40.5)), 50, ["fels_block_a", "fels_block_b", "fels_findling_a", "fels_moos_a", "fels_wand"], (.5, 1.4), 1.7, False, -.25); o.streu(frei_, 55, ["hartriegel", "hasel", "farn_a", "farn_b"], (.6, 1.1), 1.1); o.streu(Point(C).buffer(38), 60, KRAUT + STEINE, (.9, 1.7), .4); o.streu(Point(C).buffer(37), 7, ["fels_findling_b", "fels_moos_b"], (.5, 1.0), 1.4, False, -.12)
    for k, (a, b, x, z, d) in enumerate((("f_kleid", "umschauen", 2468.9, 731.6, 265), ("m_sakko", "handy", 2470.0, 743.6, 275), ("m_shirt", "reden", 2482.6, 733.2, 90), ("f_sport", "zuhoeren", 2483.8, 733.2, 270), ("f_jeans", "umschauen", 2506.6, 744.9, 0), ("m_pulli", "stehen", 2505.2, 744.6, 20), ("m_hemd", "reden", 2531.6, 734.6, 50))):
        o.person([a] + leute_reihum(k), b, x, z, d)
    x, z = kreis(31.62, 183, 183, 1)[0]; o.person("f_alt", "sitzen", x, z, math.degrees(math.atan2(math.cos(math.radians(183)), math.sin(math.radians(183)))))
    o.weg_("f_sport", [(2487, 726), (2500, 730), (2510, 741), (2508.8, 744), (2494, 744), (2484, 736)], True, 0); o.weg_("m_anzug", [(2474.6, 712.6 + 4), (2472.4, 730), (2473.4, 752), (2480, 760.5)], False, .2)
    return o.fertig()


# ================================================================================================================ Skidorf
def skidorf():
    o = Ort("skidorf", 51)
    o.spiegel(2792, -852, 58, 76)
    pl = box(2764, -888, 2820, -818)
    o.belag(1, pl.difference(box(2764, -888, 2768, -818)).difference(box(2816, -888, 2820, -818)).buffer(1.5), .25); o.belag(5, box(2758, -894, 2826, -812).difference(pl.buffer(-1)), 1.2)
    o.belag(2, box(2766, -826, 2820, -818)); kreis = [(2790 + 11 * math.sin(a), -858 + 11 * math.cos(a)) for a in np.linspace(math.pi, 3 * math.pi, 40)]
    for l in (kreis, [(2790, -892), (2790, -869)], [(2779, -856), (2774, -832), (2806, -832), (2801, -856)]):
        o.spur(l, 1.8, .8); o.linie(4, l, 2.2, .7, .35)
    insel = Point(2790, -858).buffer(6.2); o.ohne((1, 4, 8), insel); o.belag(5, insel)
    for k in range(13):
        w = k * 2 * math.pi / 13; o.teil("aussicht/schneewall", 2790 + 5.7 * math.sin(w), -858 + 5.7 * math.cos(w), math.degrees(w), .92, -.05, None, False)
    o.baum("fichte_a", 2790, -858, .95, 1.0)
    for k in range(3):
        w = math.radians(60 + 120 * k); o.baum("fichte_b", 2790 + 3.4 * math.sin(w), -858 + 3.4 * math.cos(w), .5, .8)
    o.teil("aussicht/steinbank", 2790, -851.4 - .4, 0) if False else None
    # Stellplätze links und rechts, Reihe am Gehweg
    for s_, x in ((1, 2769.5), (-1, 2814.5)):
        for k in range(19):
            z = -884 + k * 2.75; o.teil("rast/lose_strich", x, z, 90, 1, .02, None, False)
            if k < 18 and (k * 5 + s_) % 7 not in (0, 3) and k not in (0,):
                o.auto(x + o.q.uniform(-.2, .2), z + 1.37, 90 if o.q.random() < .75 else 270)
        o.belegt.append(box(x - 2.8, -885, x + 2.8, -834))
    for k in range(12):
        x = 2773.5 + k * 2.75
        if k in (0, 1, 3, 4, 7, 8, 10):
            o.auto(x + 1.3, -829.2, o.q.choice((0, 180)))
        o.teil("rast/lose_strich", x, -829.2, 0, .95, .02, None, False)
    # Schneewälle, Willkommensschild, Automat, Haltestelle
    for s_, x in ((1, 2763.6), (-1, 2820.6)):
        for k in range(22):
            o.teil("aussicht/schneewall", x + o.q.uniform(-.2, .2), -887 + k * 2.9, 90 + o.q.uniform(-5, 5), o.q.uniform(.85, 1.25), -.05, None, False)
        o.belegt.append(box(x - 1.3, -889, x + 1.3, -820))
    for k in range(8):
        for x in (2766 + k * 2.6, 2796.5 + k * 2.9):
            if abs(x - 2790) > 6:
                o.teil("aussicht/schneewall", x, -889.6, o.q.uniform(-6, 6), o.q.uniform(.9, 1.3), -.05, None, False)
    o.teil("aussicht/willkommen", 2799.8, -884.5, 180); o.teil("aussicht/parkautomat", 2771.5, -824.8, 180); o.teil("aussicht/parkautomat", 2812, -824.8, 180)
    o.teil("aussicht/wartehaus", 2802, -823.6, 180); o.teil("aussicht/haltestelle", 2799, -825.3, 180)
    for x, z in ((2768.4, -824.4), (2784, -824.6), (2809.4, -824.4)):
        o.ding("street_lamp_01", x, z, 0); o.lampe(x, z, 3.4, 10, 1.8)
    for x, z in ((2766.4, -860), (2817.8, -860), (2766.4, -884), (2817.8, -838)):
        o.teil("rast/mast", x, z, 90); o.lampe(x, z, 8.2, 18, 2.4)
    for x, z in ((2776.4, -824.2), (2796, -824.4)):
        o.teil("rast/muell", x, z, 180); o.teil("dorf/bank", x + 1.8, z + .6, 180)
    o.streu(box(2759, -893, 2763, -815), 9, ["fichte_b", "fichte_a"], (.6, 1.0), 1.4, True); o.streu(box(2821.5, -893, 2825.5, -815), 9, ["fichte_b", "fichte_a"], (.6, 1.0), 1.4, True)
    W = ["wf_lila", "wm_alt", "wf_gast", "wm_gast", "wf_alt"]  # Winterkleidung ohne Ski
    for k, (b, x, z, d) in enumerate((("reden", 2775.6, -837, 90), ("zuhoeren", 2776.8, -837, 270), ("umschauen", 2771.6, -826, 0), ("stehen", 2801.4, -825.0, 180), ("stehen", 2803.6, -825.6, 180), ("umschauen", 2809, -845, 250), ("reden", 2788.6, -822.6, 120), ("zuhoeren", 2789.7, -823.3, 300))):
        o.person(W[k:] + W[:k], b, x, z, d)
    o.person(["wm_rot"], "warten", 2786.2, -819.6, 20); o.person(["wf_tuerkis"], "warten", 2793.4, -819.4, 340)
    o.weg_(["wm_gast"], [(2768, -821.5), (2790, -821), (2818, -821.5)], False, .3); o.weg_(["wf_lila"], [(2790, -818), (2789, -824), (2774, -834), (2774, -868)], False, 0)
    return o.fertig()


if __name__ == "__main__":
    plan = {f.__name__: f() for f in (raststaette, dorf, hof, steinbruch, aussicht, skidorf)}
    json.dump(plan, open(P + "src/orte/plan.json", "w"), separators=(",", ":"), ensure_ascii=False)
    print("plan.json %.1f MB" % (os.path.getsize(P + "src/orte/plan.json") / 1e6))
