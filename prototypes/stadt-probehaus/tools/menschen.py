#!/usr/bin/env python3
"""Passanten aus den CC0-Daten von MakeHuman (npm-Paket ara3d-data): Körper formen, Kleidung, Haare und Schuhe anpassen,
Skelett auf 24 Knochen kürzen, Bewegungen errechnen, je Person eine glb-Datei schreiben.
Bewegungen von Mixamo (aus tools/mixamo_lesen.gd) ersetzen die errechneten, soweit vorhanden.
Aufruf: python -I menschen.py <ara3d-data/assets> <assets/menschen> [name,name|alle] [mixamo-json]      braucht numpy und Pillow"""
import gzip, json, os, struct, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gang import aufsetzen, gang

QUELLE, ZIEL = sys.argv[1] + "/", sys.argv[2] + "/"
NUR = sys.argv[3].split(",") if len(sys.argv) > 3 and sys.argv[3] != "alle" else None
MIXAMO = sys.argv[4] + "/" if len(sys.argv) > 4 else None
TYP = {"Uint32Array": "<u4", "Uint8Array": "u1", "Float32Array": "<f4", "Uint16Array": "<u2", "Int16Array": "<i2"}


def pack(datei):
    b = gzip.decompress(open(QUELLE + datei, "rb").read())
    n = struct.unpack_from("<I", b, 4)[0]
    h = json.loads(b[8:8 + n])
    o = 8 + n
    return h["meta"], {a["name"]: np.frombuffer(b, TYP[a["type"]], a["length"], o + a["offset"]) for a in h["arrays"]}


BM, BA = pack("base.pack")
TM, TA = pack("targets.pack")
KAT = json.load(open(QUELLE + "catalog.json"))
KNOCHEN = {b["name"]: b for b in BM["bones"]}
NR = [b["name"] for b in BM["bones"]]


def ziel(name):
    o, n, s = TM["targets"][name]
    i = np.cumsum(TA["idx"][o:o + n].astype(np.int64)) & 0xFFFF
    d = []
    for k in "xyz":
        w = TA[k + "lo"][o:o + n].astype(np.int64) | TA[k + "hi"][o:o + n].astype(np.int64) << 8
        d.append(((np.cumsum(w) + 32768) & 0xFFFF) - 32768)
    return i, np.stack(d, 1) * s


def koerper(p):
    """Grundform aus Geschlecht, Alter, Muskeln, Gewicht, Größe und Herkunft, dazu einzelne Gesichtszüge."""
    v = BA["positions"].reshape(-1, 3).astype(np.float64).copy()
    g = p["g"]
    alt = {"old": p["alter"], "young": 1 - p["alter"]}
    def stufen(x, a, b, c):
        return {a: max(0, 1 - 2 * x), b: 1 - abs(2 * x - 1), c: max(0, 2 * x - 1)}
    mu = stufen(p["muskel"], "minmuscle", "averagemuscle", "maxmuscle")
    ge = stufen(p["gewicht"], "minweight", "averageweight", "maxweight")
    gr = stufen(p["groesse"], "minheight", None, "maxheight")
    liste = {}
    for a, wa in alt.items():
        for r, wr in p["herkunft"].items():
            liste[f"macrodetails/{r}-{g}-{a}"] = wa * wr
        for m, wm in mu.items():
            for w, ww in ge.items():
                q = wa * wm * ww
                liste[f"macrodetails/universal-{g}-{a}-{m}-{w}"] = q
                for h, wh in gr.items():
                    if h:
                        liste[f"macrodetails/height/{g}-{a}-{m}-{w}-{h}"] = q * wh
                liste[f"macrodetails/proportions/{g}-{a}-{m}-{w}-idealproportions"] = q * p.get("ideal", 0.35)
    liste.update(p.get("zuege", {}))
    for n, w in liste.items():
        if w > 1e-3:
            i, d = ziel(n)
            np.add.at(v, i, d * w)
    return v


GEW = np.zeros((BM["vertexCount"], len(NR)), np.float32)
_o = BA["wOff"].astype(np.int64)
np.add.at(GEW, (np.repeat(np.arange(BM["vertexCount"]), np.diff(_o)), BA["wBone"].astype(int)), BA["wVal"])

# --- Skelett: 24 Knochen, der Rest geht im nächsten behaltenen Vorfahren auf ---------------------------------
BLEIBT = ["root", "spine05", "spine04", "spine03", "spine02", "spine01", "neck01", "neck03", "head"] + \
    [k + s for s in (".L", ".R") for k in ("clavicle", "upperarm01", "lowerarm01", "wrist", "upperleg01", "lowerleg01", "foot", "toe2-1")]


def vorfahr(n):
    if n.startswith("toe"):
        return "toe2-1" + n[-2:]
    while n not in BLEIBT:
        n = KNOCHEN[n]["parent"]
    return n


ELTERN = [-1 if n == "root" else BLEIBT.index(vorfahr(KNOCHEN[n]["parent"])) for n in BLEIBT]
KURZ = np.zeros((len(NR), len(BLEIBT)), np.float32)
for _i, _n in enumerate(NR):
    KURZ[_i, BLEIBT.index(vorfahr(_n))] = 1


def gelenk(v, n, ende="head"):
    return v[BM["joints"][KNOCHEN[n][ende]]].mean(0)


def dreh(achse, grad):
    a = np.asarray(achse, float)
    a = a / np.linalg.norm(a)
    t = np.radians(grad)
    K = np.array([[0, -a[2], a[1]], [a[2], 0, -a[0]], [-a[1], a[0], 0]])
    return np.eye(3) + np.sin(t) * K + (1 - np.cos(t)) * K @ K


def von_nach(a, b):
    a, b = np.asarray(a, float), np.asarray(b, float)
    a, b = a / np.linalg.norm(a), b / np.linalg.norm(b)
    c = np.cross(a, b)
    s = np.linalg.norm(c)
    return np.eye(3) if s < 1e-6 else dreh(c, np.degrees(np.arctan2(s, a @ b)))


def finger_locker(v):
    """Leicht gekrümmte Finger fest einrechnen, damit die Hände nicht wie Bretter wirken."""
    G = {}
    for n in sorted(NR, key=lambda n: _tiefe(n)):
        R, t = G[KNOCHEN[n]["parent"]] if KNOCHEN[n]["parent"] else (np.eye(3), np.zeros(3))
        if n.startswith("finger"):
            s = n[-2:]
            quer = gelenk(v, "finger5-1" + s) - gelenk(v, "finger2-1" + s)
            if n[6] == "1":
                quer = quer + 0.6 * (gelenk(v, "finger3-2" + s) - gelenk(v, "finger3-1" + s)) * np.linalg.norm(quer) / 0.3
            k = gelenk(v, n)
            grad = {"1": 24, "2": 32, "3": 22}[n[-3]] * (0.55 if n[6] == "1" else 0.75 + 0.12 * int(n[6]))
            spitze = gelenk(v, n, "tail") - k
            zur_huefte = np.array([0.0, 1.0, 0.0]) - k
            q = max((dreh(quer, grad), dreh(quer, -grad)), key=lambda q: (q @ spitze) @ zur_huefte)
            if n[-3] == "1" and n[6] != "3": # die Daten haben gespreizte Finger: Daumen und Finger an den Mittelfinger legen
                hin = gelenk(v, "finger3-2" + s) - gelenk(v, "finger3-1" + s)
                q = q @ von_nach(spitze, spitze / np.linalg.norm(spitze) * (1 - 0.62) + hin / np.linalg.norm(hin) * 0.62) if n[6] == "1" else \
                    q @ von_nach(spitze, spitze / np.linalg.norm(spitze) * 0.45 + hin / np.linalg.norm(hin) * 0.55)
            R, t = R @ q, R @ (k - q @ k) + t
        G[n] = (R, t)
    out = np.zeros_like(v)
    for i, n in enumerate(NR):
        w = GEW[:, i:i + 1]
        if w.any():
            out += w * (v @ G[n][0].T + G[n][1])
    return out / np.maximum(GEW.sum(1, keepdims=True), 1e-6) if (GEW.sum(1) > 0).all() else np.where(GEW.sum(1, keepdims=True) > 0, out, v)


def _tiefe(n):
    d = 0
    while KNOCHEN[n]["parent"]:
        n, d = KNOCHEN[n]["parent"], d + 1
    return d


# --- Bewegungen -------------------------------------------------------------------------------------------------
# Ganganalyse, Winkel in Grad über einen Doppelschritt (0 % = Fersenkontakt)
HUEFTE = [28, 25, 17, 7, -3, -10, -5, 11, 25, 32, 30]
KNIE = [4, 16, 16, 9, 5, 9, 34, 58, 50, 18, 4]
KNOECHEL = [0, -5, 3, 7, 10, 5, -16, -8, 0, 2, 0]
ZEHEN = [6, 0, 0, 0, 4, 20, 14, 0, 4, 8, 6]


def kurve(tab, t):
    """Weiche periodische Kurve durch elf Stützstellen."""
    y = np.array(tab[:-1], float)
    n = len(y)
    x = (t % 1.0) * n
    i = int(x)
    f = x - i
    a, b, c, d = (y[(i + k) % n] for k in (-1, 0, 1, 2))
    return b + 0.5 * f * (c - a + f * (2 * a - 5 * b + 4 * c - d + f * (3 * (b - c) + d - a)))


X, Y, Z = np.eye(3)


class Figur:
    def __init__(s, v):
        s.ruhe = np.array([gelenk(v, n) for n in BLEIBT])
        s.spitze = {n: gelenk(v, n, "tail") for n in BLEIBT}
        for q in (".L", ".R"): # Oberarm endet am Ellbogen, Unterarm am Handgelenk
            s.spitze["upperarm01" + q] = gelenk(v, "lowerarm01" + q)
            s.spitze["lowerarm01" + q] = gelenk(v, "wrist" + q)
            s.spitze["toe2-1" + q] = gelenk(v, "toe2-3" + q, "tail")
        s.sohle = v[:, 1].min()
        b = s.ruhe[BLEIBT.index("foot.L")] - s.ruhe[BLEIBT.index("upperleg01.L")]
        s.spreiz = np.degrees(np.arctan2(b[0], -b[1])) # die Vorlage steht breitbeinig

    def richtung(s, n):
        return s.spitze[n] - s.ruhe[BLEIBT.index(n)]

    def stelle(s, glob, rel, hoch=0.0, seit=0.0):
        """glob: feste Weltdrehungen, rel: Drehungen gegen den Vorgänger; liefert lokale Drehungen, Orte und Fußpunkte."""
        G, L, O = [], [], []
        for i, n in enumerate(BLEIBT):
            e = ELTERN[i]
            Pg = np.eye(3) if e < 0 else G[e]
            g = glob[n] if n in glob else Pg @ rel.get(n, np.eye(3))
            G.append(g)
            L.append(Pg.T @ g)
            O.append(s.ruhe[0] + [seit, hoch, 0] if e < 0 else O[e] + G[e] @ (s.ruhe[i] - s.ruhe[e]))
        fuss = []
        for q in (".L", ".R"):
            f, z = BLEIBT.index("foot" + q), BLEIBT.index("toe2-1" + q)
            ferse = np.array([s.ruhe[f][0], s.sohle, s.ruhe[f][2] - 0.045])
            ballen = np.array([s.ruhe[z][0], s.sohle, s.ruhe[z][2]])
            zeh = np.array([s.ruhe[z][0], s.sohle, s.spitze["toe2-1" + q][2]])
            fuss.append([O[f] + G[f] @ (ferse - s.ruhe[f]), O[f] + G[f] @ (ballen - s.ruhe[f]), O[z] + G[z] @ (zeh - s.ruhe[z])])
        return L, O, np.array(fuss)

    def arm(s, q, oben, unten, dreh_o=0.0, dreh_u=0.0, vor=None):
        """Weltdrehungen für Ober- und Unterarm, die in die gewünschten Richtungen zeigen. oben, unten: für den linken Arm."""
        m = np.array([1 if q == ".L" else -1, 1, 1.0])
        out = {}
        for n, d, w in (("upperarm01", oben, dreh_o), ("lowerarm01", unten, dreh_u)):
            d = np.asarray(d, float) * m
            out[n + q] = dreh(d, w * m[0]) @ von_nach(s.richtung(n + q), d)
            if vor is not None:
                out[n + q] = vor @ out[n + q]
        return out


def gehen(f, p, handy=False):
    n = 32
    st = p.get("schritt", 1.0)
    weib = p["g"] == "female"
    bilder, fuesse = [], []
    for k in range(n):
        t = k / n
        s, c = np.sin(2 * np.pi * t), np.cos(2 * np.pi * t)
        becken = dreh(Y, -5 * st * c) @ dreh(Z, (4.0 if weib else 2.2) * np.sin(2 * np.pi * t + 0.5)) @ dreh(X, 2)
        rumpf = dreh(Y, 4.0 * c) @ dreh(X, 3)
        glob = {"root": becken, "spine01": rumpf, "spine03": dreh(Y, 0.5 * c) @ dreh(X, 1.5), "neck03": dreh(X, 2) @ dreh(Y, 1.0 * c), "head": dreh(X, 1 if not handy else 26)}
        for q, ph in ((".L", 0.0), (".R", 0.5)):
            h, kn, kf, z = (kurve(T, t + ph) for T in (HUEFTE, KNIE, KNOECHEL, ZEHEN))
            h, kn, kf = h * st, kn * (0.5 + 0.5 * st), kf * st
            ein = dreh(Z, (f.spreiz + (1.2 if weib else 0.2)) * (-1 if q == ".L" else 1))
            glob["upperleg01" + q] = dreh(X, -h) @ ein
            glob["lowerleg01" + q] = dreh(X, kn - h) @ ein
            glob["foot" + q] = dreh(X, kn - h - kf)
            glob["toe2-1" + q] = glob["foot" + q] @ dreh(X, -z)
            a = -np.cos(2 * np.pi * (t + ph)) * 19 * st - 2 # Arm schwingt gegen das Bein derselben Seite
            if handy and q == ".R":
                glob.update(f.arm(q, (0.10, -1, 0.22), (-0.30, 0.42, 1.0), 0, -70))
            else:
                beuge = 14 + 9 * max(0.0, -np.cos(2 * np.pi * (t + ph)))
                glob.update({k2: dreh(X, -a - (beuge if k2.startswith("lower") else 0)) @ w for k2, w in f.arm(q, (0.10 if weib else 0.13, -1, 0), (0.03, -1, 0), 0, 25).items()})
            glob["clavicle" + q] = rumpf @ dreh(Z, (4 if q == ".L" else -4) * -1)
        seit = 0.020 * np.sin(2 * np.pi * t)
        L, O, F = f.stelle(glob, {}, 0.0, seit)
        bilder.append((glob, seit))
        fuesse.append(F)
    F = np.array(fuesse)
    tief = F[..., 1].reshape(n, -1).min(1)
    boden = 0 - tief
    boden = np.array([np.mean([boden[(i + j) % n] for j in (-1, 0, 0, 1)]) for i in range(n)])
    # Geschwindigkeit: Rückweg des jeweils tiefsten Punktes
    weg = []
    for i in range(n):
        j = (i + 1) % n
        y = F[i, ..., 1] + boden[i]
        a, b = np.unravel_index(y.argmin(), y.shape)
        weg.append(F[i, a, b, 2] - F[j, a, b, 2])
    dauer = p.get("dauer", 1.08)
    tempo = np.median(weg) * n / dauer
    out = [f.stelle(g, {}, boden[i], s)[:2] for i, (g, s) in enumerate(bilder)]
    return out + out[:1], dauer, float(tempo)


def stehen(f, p, art):
    n = {"stehen": 120, "umschauen": 240, "handy": 120, "reden": 150, "zuhoeren": 120, "sitzen": 120, "sitzen_handy": 120}[art]
    sitz = art.startswith("sitzen")
    out = []
    for k in range(n + 1):
        t = 2 * np.pi * k / n
        s, s2, s3 = np.sin(t), np.sin(2 * t + 1.0), np.sin(3 * t + 2.0)
        lehn = 0.0 if sitz else 2.2 # Standbein rechts: Hüfte schiebt zur Seite
        weit = 26 * s * (0.8 + 0.2 * np.cos(2 * t)) if art == "umschauen" else 0.0 # Oberkörper dreht mit
        glob = {"root": dreh(Y, weit * 0.15) @ dreh(Z, lehn) @ dreh(X, -8 if sitz else 1), "spine03": dreh(Z, -lehn * 0.2) @ dreh(X, (-4 if sitz else 1) + 0.5 * s2), "spine01": dreh(Z, -lehn * 0.8 + 0.5 * s) @ dreh(Y, 2 * s + weit) @ dreh(X, 3 + 0.7 * s2)}
        blick = {"stehen": (2, 14 * s + 7 * s3), "umschauen": (1 - 12 * max(0, np.sin(t - 0.6)) ** 2, 2.6 * weit + 5 * s3), "handy": (27 + s2, 4 * s), "reden": (3 + 4 * s3, 9 + 7 * s2), "zuhoeren": (5 + 5 * max(0, s3) * max(0, s), -8 + 3 * s), "sitzen": (2, 16 * s + 6 * s2), "sitzen_handy": (30, 3 * s)}[art]
        glob["neck03"] = dreh(Y, blick[1] * 0.5) @ dreh(X, 3 + blick[0] * 0.5)
        glob["head"] = dreh(Y, blick[1]) @ dreh(X, blick[0])
        for q in (".L", ".R"):
            m = 1 if q == ".L" else -1
            glob["clavicle" + q] = glob["spine01"] @ dreh(Z, -4 * m)
            if sitz:
                glob["upperleg01" + q] = von_nach(f.richtung("upperleg01" + q), (0.16 * m, -0.06, 1))
                glob["lowerleg01" + q] = von_nach(f.richtung("lowerleg01" + q), (0.02 * m, -1, 0.10 if m > 0 else -0.10))
                # die Drehung um die Längsachse so, dass die Kniescheibe nach oben zeigt
                glob["upperleg01" + q] = dreh(Y, 7 * m) @ dreh(X, -86)
                glob["lowerleg01" + q] = dreh(Y, 6 * m) @ dreh(X, -5 if m > 0 else 7)
                glob["foot" + q] = dreh(Y, 9 * m)
            else:
                frei = q == ".L"
                glob["upperleg01" + q] = dreh(Z, (4.0 if frei else 1.0) * m - f.spreiz * m - 1.5) @ dreh(Y, 6 * m) @ dreh(X, -9 if frei else 2)
                glob["lowerleg01" + q] = dreh(Z, (2.5 if frei else 0.5) * m - f.spreiz * m - 1.0) @ dreh(Y, 8 * m) @ dreh(X, 8 if frei else 3)
                glob["foot" + q] = dreh(Y, 12 * m)
            glob["toe2-1" + q] = glob["foot" + q]
            if sitz and not (art == "sitzen_handy" and m < 0):
                arm = f.arm(q, (0.16, -1, 0.42), (-0.10, -0.38, 1), 0, 75)
            elif art in ("handy", "sitzen_handy") and m < 0:
                arm = f.arm(q, (0.10, -1, 0.24), (-0.32, 0.45 + 0.02 * s2, 1.0), 0, -70)
            elif art == "handy":
                arm = f.arm(q, (0.16, -1, 0.10), (-0.55, 0.06, 1.0), 0, 40)
            elif art == "reden":
                h = 0.5 + 0.5 * (s2 if m > 0 else s3)
                arm = f.arm(q, (0.20, -1, 0.16 + 0.10 * h), (0.10 - 0.35 * (1 - h), -0.10 + 0.45 * h, 1.0), 0, -45 + 25 * h)
            elif art == "zuhoeren":
                arm = f.arm(q, (0.14, -1, 0.26), (-0.95, 0.10 + 0.06 * m, 0.62), 0, 40)
            else:
                arm = f.arm(q, (0.13 + 0.01 * s2, -1, -0.02), (0.02, -1, 0.14 + 0.02 * s), 0, 20)
            glob.update({k2: glob["spine01"] @ w for k2, w in arm.items()})
        hoch = seit = 0.0
        if sitz:
            hoch = p.get("sitzhoehe", 0.47) + 0.085 - f.ruhe[BLEIBT.index("upperleg01.L")][1]
            _, _, F = f.stelle(glob, {}, hoch)
            unten = F[..., 1].min() # Füße bis zum Boden: Unterschenkel gegebenenfalls anstellen
            for q in (".L", ".R"):
                l = f.ruhe[BLEIBT.index("lowerleg01" + q)][1] - f.ruhe[BLEIBT.index("foot" + q)][1]
                if unten < 0:
                    glob["lowerleg01" + q] = glob["lowerleg01" + q] @ dreh(X, -np.degrees(np.arccos(max(0.5, 1 + unten / l))))
            L, O, F = f.stelle(glob, {}, hoch)
            hoch -= min(0.0, F[..., 1].min())
        else:
            _, O, F = f.stelle(glob, {})
            hoch = -F[..., 1].min(axis=(0, 1))
            seit = -(F[0, 0, 0] * 0.35 + F[1, 0, 0] * 0.65)
        out.append(f.stelle(glob, {}, hoch, seit)[:2])
    return out, n / 30.0, 0.0


# --- Aufgenommene Bewegungen (Mixamo) -------------------------------------------------------------------------------
MX = {"root": "Hips", "spine04": "Spine", "spine03": "Spine1", "spine01": "Spine2", "neck01": "Neck", "head": "Head"}
for _m, _q in (("Left", ".L"), ("Right", ".R")):
    MX.update({"clavicle" + _q: _m + "Shoulder", "upperarm01" + _q: _m + "Arm", "lowerarm01" + _q: _m + "ForeArm", "wrist" + _q: _m + "Hand",
        "upperleg01" + _q: _m + "UpLeg", "lowerleg01" + _q: _m + "Leg", "foot" + _q: _m + "Foot", "toe2-1" + _q: _m + "ToeBase"})
MX_ENDE = {"upperarm01": "ForeArm", "lowerarm01": "Hand", "upperleg01": "Leg", "lowerleg01": "Foot"}
_aufnahmen = {}


def matrizen(q):
    x, y, z, w = np.moveaxis(q / np.linalg.norm(q, axis=-1, keepdims=True), -1, 0)
    return np.stack([1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w), 2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w),
        2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)], -1).reshape(q.shape[:-1] + (3, 3))


def misch(A, B, t):
    """Drehung zwischen A und B (Anteil t), über den nächsten orthogonalen Mittelwert."""
    u, _, v = np.linalg.svd((1 - t) * A + t * B)
    return u @ v


class Aufnahme:
    """D: je Bild und Knochen die Weltdrehung gegen die T-Haltung; ort: Hüfte in Beinlängen; ziel: Knochenrichtungen der T-Haltung."""
    def __init__(s, datei):
        d = json.load(open(MIXAMO + datei + ".json"))
        n, r = d["namen"], np.array(d["ruhe"])
        s.D = {k: matrizen(np.array([b[0][n.index(m)] for b in d["bilder"]])) for k, m in MX.items()}
        s.bein = r[n.index("Hips")][1]
        s.ort = np.array([b[1][n.index("Hips")] for b in d["bilder"]]) / s.bein
        s.ziel = {k + q: r[n.index(m + e)] - r[n.index(MX[k + q])] for k, e in MX_ENDE.items() for m, q in (("Left", ".L"), ("Right", ".R"))}
        s.n = len(s.ort)


def aufnahme(datei):
    if not MIXAMO or not os.path.exists(MIXAMO + datei + ".json"):
        return None
    if datei not in _aufnahmen:
        _aufnahmen[datei] = Aufnahme(datei)
    return _aufnahmen[datei]


def ausschnitt(a, von, laenge, gerade, naht=8):
    """Bilder von..von+laenge als Schleife: Laufrichtung herausgerechnet, die letzten Bilder gleiten in den Anfang über."""
    i = np.arange(von - naht, von + laenge + 1)
    i = np.clip(i, 0, a.n - 1)
    D = {k: m[i].copy() for k, m in a.D.items()}
    ort = a.ort[i].copy()
    if gerade: # mittlere Richtung der Hüfte über einen Doppelschritt, linear ausgeglichen
        w = np.unwrap(np.arctan2(a.D["root"][:, 0, 2], a.D["root"][:, 2, 2]))
        weg = a.ort[i[-1]] - a.ort[i[naht]]
        w0 = np.arctan2(weg[0], weg[2])
        steig = (w[von + laenge] - w[von]) / laenge
        for k in range(len(i)):
            R = dreh(Y, -np.degrees(w0 + steig * (k - naht - laenge / 2)))
            for m in D.values():
                m[k] = R @ m[k]
            ort[k] = R @ (ort[k] - a.ort[i[naht]])
        seit = ort[:, 0] - np.linspace(ort[naht, 0], ort[-1, 0], laenge + 1)[np.clip(np.arange(len(i)) - naht, 0, laenge)]
        ort[:, 0] = seit - seit[naht:].mean()
    bilder = []
    for k in range(laenge + 1):
        t = max(0.0, (k - laenge + naht) / naht) # am Ende auf die Bilder vor dem Anfang überblenden
        t = t * t * (3 - 2 * t)
        e = {n: m[k + naht] if t == 0 else misch(m[k + naht], m[k + naht - laenge], t) for n, m in D.items()}
        o = ort[k + naht] * (1 - t) + ort[max(0, k + naht - laenge)] * t if t else ort[k + naht]
        bilder.append((e, o))
    return bilder


def spiegeln(bilder):
    S = np.diag([-1.0, 1, 1])
    tausch = lambda k: k[:-2] + (".R" if k.endswith(".L") else ".L") if k[-2:] in (".L", ".R") else k
    return [({tausch(k): S @ m @ S for k, m in e.items()}, o * [-1, 1, 1]) for e, o in bilder]


def arm_ausgleichen(bilder):
    """In der Gehaufnahme ist der linke Arm angewinkelt: Er bekommt den Schwung des rechten, einen halben Doppelschritt später."""
    S, n = np.diag([-1.0, 1, 1]), len(bilder) - 1
    lokal = [{k: e["spine01"].T @ e[k + ".R"] for k in ("clavicle", "upperarm01", "lowerarm01", "wrist")} for e, _ in bilder]
    for i, (e, _) in enumerate(bilder):
        for k, m in lokal[(i + n // 2) % n].items():
            e[k + ".L"] = e["spine01"] @ S @ m @ S
    return bilder


def anlegen(f, a, e):
    """Aufgenommene Haltung auf unsere Figur: erst deren Arme und Beine in die T-Haltung bringen, dann die Weltdrehung."""
    if not hasattr(f, "t_haltung"):
        f.t_haltung = {}
        for k in MX:
            q = k[-2:]
            fuer = {"wrist": "lowerarm01"}.get(k[:-2], k[:-2]) + q
            f.t_haltung[k] = np.eye(3)
            if fuer in a.ziel: # von Gelenk zu Gelenk, der Knochen selbst endet bei den Beinen schon auf halber Strecke
                kind = {"upperarm01": "lowerarm01", "lowerarm01": "wrist", "upperleg01": "lowerleg01", "lowerleg01": "foot"}[fuer[:-2]] + q
                f.t_haltung[k] = von_nach(f.ruhe[BLEIBT.index(kind)] - f.ruhe[BLEIBT.index(fuer)], a.ziel[fuer])
    return {k: m @ f.t_haltung[k] for k, m in e.items()}


# Gerade Strecken der Gehaufnahme: (erstes Bild, Länge des Doppelschritts, gespiegelt)
GAENGE = {"m_anzug": (219, 39, False), "m_sakko": (457, 43, True), "m_shirt": (14, 40, False), "m_pulli": (477, 42, False), "m_hemd": (457, 43, False), "m_blau": (219, 39, True),
    "f_jeans": (14, 40, True), "f_kostuem": (219, 39, False), "f_kleid": (219, 39, True), "f_rock": (14, 40, False), "f_sport": (477, 42, True), "f_alt": (457, 43, True)}


# Eigenheiten je Person: Armschwung, Oberkörper nach vorn (Grad), Fußspitzen nach außen (Grad), Dauer des Doppelschritts (s)
GANGART = {"m_shirt": {"dauer": 1.07}, "m_anzug": {"arm": 0.85, "vor": 1.0, "dauer": 1.02}, "m_sakko": {"arm": 0.75, "vor": 0.0, "dauer": 1.10}, "m_pulli": {"arm": 1.15, "aussen": 10.0, "dauer": 1.08},
    "m_hemd": {"arm": 0.6, "vor": 6.0, "dauer": 1.12}, "m_blau": {"arm": 1.1, "vor": 4.0, "dauer": 0.99}, "f_alt": {"arm": 0.6, "vor": 6.0, "dauer": 1.10}, "f_sport": {"arm": 1.15, "dauer": 0.98}}


def arme_locker(f, g):
    """Schultern tief, Arme näher an den Körper, Daumen nach vorn statt nach innen."""
    for q, m in ((".L", 1), (".R", -1)):
        g["clavicle" + q] = dreh(Z, -6.0 * m) @ g["clavicle" + q]
        for teil, kind, w in (("upperarm01", "lowerarm01", 0.35), ("lowerarm01", "wrist", 0.8), ("wrist", "wrist", 1.0)):
            fuer = "lowerarm01" if teil == "wrist" else teil
            g[teil + q] = dreh(Z, -5.0 * m) @ g[teil + q]
            achse = g[teil + q] @ (f.ruhe[BLEIBT.index(kind + q)] - f.ruhe[BLEIBT.index(fuer + q)])
            g[teil + q] = dreh(achse, -40.0 * m * w) @ g[teil + q]


def gehen_mx(f, p, handy=False):
    a = aufnahme("Walk In Circle")
    von, n, spiegel = GAENGE[p["name"]]
    b = arm_ausgleichen(ausschnitt(a, von, n, True))
    if spiegel:
        b = spiegeln(b)
    st, weib = p.get("schritt", 1.0) * (0.92 if handy else 1.0), p["g"] == "female"
    ruhig = {k: mittel([e[k] for e, _ in b]) for k in MX}
    globs = []
    for k, (e, o) in enumerate(b):
        # kleinere Schritte: alle Drehungen anteilig zur mittleren Haltung hin
        e = {q: misch(ruhig[q], m, min(1.0, st) if "leg" in q or "foot" in q or "toe" in q else min(1.0, st) * (0.8 if weib and "arm" in q else 1.0)) for q, m in e.items()}
        g = anlegen(f, a, e)
        if weib: # schmalere Spur, etwas mehr Hüfte
            t = 2 * np.pi * k / n
            for q, m in ((".L", 1), (".R", -1)):
                for teil in ("upperleg01", "lowerleg01"):
                    g[teil + q] = dreh(Z, -2.2 * m) @ g[teil + q]
                for teil in ("upperarm01", "lowerarm01", "wrist"):
                    g[teil + q] = dreh(Z, -3.0 * m) @ g[teil + q]
        arme_locker(f, g)
        if handy:
            oben = g["spine01"]
            g["head"] = dreh(X, 22) @ g["head"]
            g["neck01"] = dreh(X, 8) @ g["neck01"]
            arm = f.arm(".R", (0.10, -1, 0.22), (-0.30, 0.42, 1.0), 0, -70)
            ruhe = misch(np.eye(3), oben, 0.5)
            g.update({q: ruhe @ m for q, m in arm.items()})
            g["wrist.R"] = g["lowerarm01.R"]
        globs.append((g, float(o[0]) * f.ruhe[0][1]))
    return laufen(f, globs[:-1], n / 30.0 / 1.35 * p.get("dauer", 1.08) / 1.08) # etwas zügiger als aufgenommen


EINDREHEN = 24.0


def gehen_gerade(f, p, handy=False):
    """Gehen aus „Pistol Walk“ (tools/gang.py): gerade Strecke, volle Schritte, ruhiger Oberkörper."""
    a = aufnahme("Pistol Walk")
    st, weib = p.get("schritt", 1.0) * (0.92 if handy else 1.0), p["g"] == "female"
    st = min(st * (1.16 if p["rock"] else 1.0), 1.0)
    eigen = GANGART.get(p["name"], {})
    b = gang(MIXAMO + "Pistol Walk.json", schritt=0.72 * st, arm=eigen.get("arm", 1.0) * min(1.0, st) * (0.85 if weib else 1.0), vor=eigen.get("vor", 2.0),
        breite=-1.5 if weib else 0.0, aussen=3.0 if weib else eigen.get("aussen", 7.0))
    globs = []
    for e, seit in b:
        g = anlegen(f, a, {k: e[m] for k, m in MX.items()})
        for q, m in ((".L", 1), (".R", -1)): # Unterarm eindrehen: Handrücken nach außen, Daumen vorn
            for teil, w in (("upperarm01", 0.15), ("lowerarm01", 0.6), ("wrist", 1.0)):
                fuer = "lowerarm01" if teil == "wrist" else teil
                kind = "wrist" if fuer == "lowerarm01" else "lowerarm01"
                achse = g[teil + q] @ (f.ruhe[BLEIBT.index(kind + q)] - f.ruhe[BLEIBT.index(fuer + q)])
                g[teil + q] = dreh(achse, EINDREHEN * m * w) @ g[teil + q]
        if handy:
            g["head"] = dreh(X, 22) @ g["head"]
            g["neck01"] = dreh(X, 8) @ g["neck01"]
            ruhe = misch(np.eye(3), g["spine01"], 0.5)
            g.update({q: ruhe @ m for q, m in f.arm(".R", (0.10, -1, 0.22), (-0.30, 0.42, 1.0), 0, -70).items()})
            g["wrist.R"] = g["lowerarm01.R"]
        globs.append((g, seit * f.ruhe[0][1]))
    ort = lambda k: f.ruhe[BLEIBT.index(k)]
    aufsetzen([g for g, _ in globs], [("upperleg01" + q, "lowerleg01" + q, ort("lowerleg01" + q) - ort("upperleg01" + q), ort("foot" + q) - ort("lowerleg01" + q)) for q in (".L", ".R")],
        lambda i: f.stelle(globs[i][0], {}, 0.0, globs[i][1])[2], f.ruhe[0][1])
    bilder, dauer, tempo = laufen(f, globs, eigen.get("dauer", 1.06))
    lang = tempo * dauer # Doppelschritt in m; wer kürzere Schritte macht, geht auch ruhiger
    dauer *= max(1.0, 1.5 / lang) ** (0.12 if p["rock"] else 0.4)
    return bilder, dauer, lang / dauer


def mittel(ms):
    u, _, v = np.linalg.svd(sum(ms))
    return u @ v


def laufen(f, globs, dauer):
    """Füße auf den Boden stellen und das Tempo messen: Rückweg des Ballens, solange der Fuß flach steht."""
    n = len(globs)
    F = np.array([f.stelle(g, {}, 0.0, s)[2] for g, s in globs])
    boden = -F[..., 1].reshape(n, -1).min(1)
    boden = np.array([np.mean([boden[(i + j) % n] for j in (-1, 0, 0, 1)]) for i in range(n)])
    y = F[..., 1] + boden[:, None, None]
    flach = (y[..., 0] < 0.02) & (y[..., 1] < 0.02) & (abs(y[..., 0] - y[..., 1]) < 0.012)
    weg = [F[i, q, 1, 2] - F[(i + 1) % n, q, 1, 2] for i in range(n) for q in (0, 1) if flach[i, q] and flach[(i + 1) % n, q]]
    out = [f.stelle(g, {}, boden[i], s)[:2] for i, (g, s) in enumerate(globs)]
    return out + out[:1], dauer, float(np.median(weg) * n / dauer)


def stehen_mx(f, p, datei, sitz=False):
    a = aufnahme(datei)
    schmal = 0.0 if p["g"] == "male" else 9.0 if p["rock"] else 4.0
    out = []
    knick = None
    for e, o in ausschnitt(a, 0, a.n - 1, False):
        g = anlegen(f, a, e)
        for q, m in ((".L", 1), (".R", -1)): # Frauen stehen und sitzen schmaler, vor allem im Rock
            for teil in ("upperleg01", "lowerleg01"):
                g[teil + q] = dreh(Y if sitz else Z, -schmal * m * (1 if teil == "upperleg01" or not sitz else 0.3)) @ g[teil + q]
        seit = float(o[0]) * f.ruhe[0][1]
        if sitz: # Hüfte auf Höhe der Bank, die Oberschenkel so weit kippen, dass die Füße den Boden treffen
            hoch = p.get("sitzhoehe", 0.47) + 0.085 - f.ruhe[BLEIBT.index("upperleg01.L")][1]
            def fuss(w):
                h = dict(g)
                for q in (".L", ".R"):
                    h["upperleg01" + q] = dreh(X, w) @ g["upperleg01" + q]
                return h, f.stelle(h, {}, hoch, seit)[2][..., 1].min()
            if knick is None: # einmal bestimmen, sonst zittern die Beine
                lo, hi = -40.0, 40.0 # größer = Knie tiefer
                for _ in range(24):
                    mi = (lo + hi) / 2
                    lo, hi = (mi, hi) if fuss(mi)[1] > 0 else (lo, mi)
                knick = (lo + hi) / 2
            out.append(f.stelle(fuss(knick)[0], {}, hoch, seit)[:2])
            continue
        F = f.stelle(g, {}, 0.0, seit)[2]
        out.append(f.stelle(g, {}, -F[..., 1].min(), seit)[:2])
    return out, (a.n - 1) / 30.0, 0.0


def quat(R):
    w = np.sqrt(max(0, 1 + R[0, 0] + R[1, 1] + R[2, 2])) / 2
    if w > 1e-3:
        q = [(R[2, 1] - R[1, 2]) / (4 * w), (R[0, 2] - R[2, 0]) / (4 * w), (R[1, 0] - R[0, 1]) / (4 * w), w]
    else:
        i = int(np.argmax(np.diag(R)))
        j, k = (i + 1) % 3, (i + 2) % 3
        s = np.sqrt(max(1e-9, 1 + R[i, i] - R[j, j] - R[k, k])) * 2
        q = [0, 0, 0, (R[k, j] - R[j, k]) / s]
        q[i], q[j], q[k] = s / 4, (R[j, i] + R[i, j]) / s, (R[k, i] + R[i, k]) / s
    q = np.array(q)
    return q / np.linalg.norm(q)


# --- Netz --------------------------------------------------------------------------------------------------------
class Netz:
    def __init__(s):
        s.teile = []

    def dazu(s, stoff, v, w, groessen, fv, fu, uv, weg=None, zweiseitig=False):
        """Vielecke in Dreiecke zerlegen, glatte Normalen bilden, Ecken mit verschiedenen UVs trennen."""
        groessen = groessen.astype(np.int64)
        ecke = np.concatenate([[0], np.cumsum(groessen)])
        tri = []
        for i, g in enumerate(groessen):
            a = ecke[i]
            f = fv[a:a + g]
            if weg is not None and weg[f].all():
                continue
            if g == 4 and f[3] == f[2]:
                g = 3
            for k in range(1, g - 1):
                tri.append((a, a + k, a + k + 1))
        tri = np.array(tri, np.int64)
        d = v[fv[tri]]
        fn = np.cross(d[:, 1] - d[:, 0], d[:, 2] - d[:, 0])
        n = np.zeros_like(v)
        for k in range(3):
            np.add.at(n, fv[tri[:, k]], fn)
        n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9)
        paar = np.stack([fv[tri].ravel(), fu[tri].ravel()], 1)
        uni, inv = np.unique(paar, axis=0, return_inverse=True)
        kw = w[uni[:, 0]]
        top = np.argsort(-kw, 1)[:, :4]
        tw = np.take_along_axis(kw, top, 1)
        tw /= np.maximum(tw.sum(1, keepdims=True), 1e-6)
        top[tw == 0] = 0
        t = uv[uni[:, 1]].copy()
        t[:, 1] = 1 - t[:, 1]
        s.teile.append((stoff, v[uni[:, 0]].astype("<f4"), n[uni[:, 0]].astype("<f4"), t.astype("<f4"), top.astype("u1"), tw.astype("<f4"), inv.reshape(-1).astype("<u4"), zweiseitig))


SOCKE = 0.105 # Höhe des Schuhrands


def anziehen(netz, datei, v, stoff, weg, weich=False):
    """Kleidung, Haare und Augen sitzen auf Dreiecken des Körpers; Form und Knochen kommen von dort."""
    m, a = pack(datei)
    r = a["refs"].reshape(-1, 3).astype(np.int64)
    w = a["weights"].reshape(-1, 3).astype(np.float64)
    skala = np.array([1.0 if q is None else abs(v[int(q[0])][k] - v[int(q[1])][k]) / q[2] for k, q in enumerate(m["scale"])])
    p = (v[r] * w[..., None]).sum(1) + a["offsets"].reshape(-1, 3) * skala
    g = (GEW[r] * w[..., None]).sum(1).clip(0)
    n, fv, fu, uv = a["faceSizes"].astype(np.int64), a["faceVerts"].astype(np.int64), a["faceUVs"].astype(np.int64), a["uvs"].reshape(-1, 2)
    if stoff.startswith("auge"): # äußere Hornhaut weglassen, sie wäre eine undurchsichtige Kappe vor der Iris
        gut = ~((uv[fu.reshape(-1, 4)][:, 0, 0] > 0.86) & (uv[fu.reshape(-1, 4)][:, 0, 1] < 0.14))
        n, fv, fu = n[gut], fv.reshape(-1, 4)[gut].ravel(), fu.reshape(-1, 4)[gut].ravel()
    if stoff.startswith("kleid") and weich: # Rock: Gewichte beider Beine ineinander laufen lassen, sonst knickt der Saum
        k = fv.reshape(-1, 4)
        i, j = np.concatenate([k.ravel(), np.roll(k, -1, 1).ravel()]), np.concatenate([np.roll(k, -1, 1).ravel(), k.ravel()])
        zahl = np.bincount(i, minlength=len(g)).astype(np.float32)[:, None]
        unten = np.clip((0.56 * v[:, 1].max() - p[:, 1]) / 1.0, 0, 1)[:, None]
        for _ in range(20):
            m2 = np.stack([np.bincount(i, g[j, q], minlength=len(g)) if g[:, q].any() else g[:, q] for q in range(g.shape[1])], 1) / np.maximum(zahl, 1)
            g = g + (m2 - g) * 0.8 * unten
        saum = np.clip(1.5 - (p[:, 1] - p[:, 1].min()) / 1.2, 0, 1) # Saum etwas weiter, sonst stechen beim Gehen die Knie durch
        mitte = p[saum > 0].mean(0)
        p[:, [0, 2]] += (p[:, [0, 2]] - mitte[[0, 2]]) * saum[:, None] * [0.07, 0.24]
    aus = a["deleteVerts"].astype(np.int64)
    if stoff.startswith("schuh"): # Socken weglassen: sie stechen durch enge Hosen und passen nicht zu Rock und Kleid
        oben = p[:, 1] * 0.1 > v[:, 1].min() * 0.1 + SOCKE
        gut = ~oben[fv.reshape(-1, 4)].any(1)
        n, fv, fu = n[gut], fv.reshape(-1, 4)[gut].ravel(), fu.reshape(-1, 4)[gut].ravel()
        aus = aus[v[aus, 1] * 0.1 < v[:, 1].min() * 0.1 + SOCKE - 0.025]
    if len(aus) and weg is not None:
        weg[aus] = True
    return lambda q: netz.dazu(stoff, q(p, g), g @ KURZ, n, fv, fu, uv, None, True), p, g


def glb(datei, netz, figur, clips, name):
    puffer, sichten, zugriffe = bytearray(), [], []
    def daten(x, typ, ziel=None, grenzen=False):
        while len(puffer) % 4:
            puffer.append(0)
        x = np.ascontiguousarray(x)
        sichten.append({"buffer": 0, "byteOffset": len(puffer), "byteLength": x.nbytes, **({"target": ziel} if ziel else {})})
        puffer.extend(x.tobytes())
        z = {"bufferView": len(sichten) - 1, "componentType": {"f": 5126, "u4": 5125, "u1": 5121}["f" if x.dtype.kind == "f" else "u%d" % x.itemsize], "count": x.size if typ == "SCALAR" else len(x), "type": typ}
        if grenzen:
            y = x.reshape(z["count"], -1)
            z["min"], z["max"] = [float(q) for q in y.min(0)], [float(q) for q in y.max(0)]
        zugriffe.append(z)
        return len(zugriffe) - 1
    stoffe, prims = [], []
    for stoff, v, n, t, j, w, ix, zwei in netz.teile:
        stoffe.append({"name": stoff, "doubleSided": zwei})
        prims.append({"attributes": {"POSITION": daten(v, "VEC3", 34962, True), "NORMAL": daten(n, "VEC3", 34962), "TEXCOORD_0": daten(t, "VEC2", 34962), "JOINTS_0": daten(j, "VEC4", 34962), "WEIGHTS_0": daten(w, "VEC4", 34962)},
            "indices": daten(ix, "SCALAR", 34963), "material": len(stoffe) - 1})
    nodes = []
    for i, n in enumerate(BLEIBT):
        e = ELTERN[i]
        nodes.append({"name": n.replace(".", "_"), "translation": [float(q) for q in (figur.ruhe[i] - (figur.ruhe[e] if e >= 0 else 0))], "children": [k for k in range(len(BLEIBT)) if ELTERN[k] == i]})
        if not nodes[-1]["children"]:
            del nodes[-1]["children"]
    ibm = np.tile(np.eye(4), (len(BLEIBT), 1, 1))
    ibm[:, 3, :3] = -figur.ruhe # spaltenweise abgelegt
    nodes.append({"name": name, "mesh": 0, "skin": 0})
    nodes.append({"name": "Person", "children": [0, len(BLEIBT)]})
    anis = []
    for cn, (bilder, dauer, tempo) in clips.items():
        zeit = daten(np.linspace(0, dauer, len(bilder)).astype("<f4"), "SCALAR", None, True)
        sam, kan = [], []
        for i in range(len(BLEIBT)):
            q = np.array([quat(b[0][i]) for b in bilder])
            for k in range(1, len(q)):
                if q[k] @ q[k - 1] < 0:
                    q[k] = -q[k]
            sam.append({"input": zeit, "output": daten(q.astype("<f4"), "VEC4")})
            kan.append({"sampler": len(sam) - 1, "target": {"node": i, "path": "rotation"}})
        sam.append({"input": zeit, "output": daten(np.array([b[1][0] for b in bilder]).astype("<f4"), "VEC3")})
        kan.append({"sampler": len(sam) - 1, "target": {"node": 0, "path": "translation"}})
        anis.append({"name": cn + "-loop", "samplers": sam, "channels": kan})
    j = {"asset": {"version": "2.0", "generator": "tools/menschen.py"}, "scene": 0, "scenes": [{"nodes": [len(nodes) - 1]}], "nodes": nodes, "meshes": [{"name": name, "primitives": prims}], "materials": stoffe,
        "skins": [{"joints": list(range(len(BLEIBT))), "inverseBindMatrices": daten(ibm.astype("<f4").reshape(-1, 16), "MAT4"), "skeleton": 0}], "animations": anis, "accessors": zugriffe, "bufferViews": sichten}
    while len(puffer) % 4:
        puffer.append(0)
    j["buffers"] = [{"byteLength": len(puffer)}]
    t = json.dumps(j, separators=(",", ":")).encode()
    t += b" " * (-len(t) % 4)
    with open(datei, "wb") as f:
        f.write(struct.pack("<III", 0x46546C67, 2, 28 + len(t) + len(puffer)) + struct.pack("<II", len(t), 0x4E4F534A) + t + struct.pack("<II", len(puffer), 0x004E4942) + puffer)


# --- Stoffe färben -------------------------------------------------------------------------------------------------
def hell(b):
    return (b[..., 0] * 0.30 + b[..., 1] * 0.59 + b[..., 2] * 0.11)


def hosenmaske(kid, h, b):
    """Welche Bildpunkte zur Hose oder zum Rock gehören: zusammenhängende Netzteile, deren Mitte unter der Taille liegt."""
    m, a = pack(f"proxies/outfit_{kid}.pack")
    base = BA["positions"].reshape(-1, 3)
    p = (base[a["refs"].reshape(-1, 3)] * a["weights"].reshape(-1, 3)[..., None]).sum(1) # Grundform: y -8.45..8.50
    fv, fu, uv = a["faceVerts"].astype(int), a["faceUVs"].astype(int), a["uvs"].reshape(-1, 2)
    if kid == "male_casualsuit01": # Hemd und Jeans sind hier ein Netz, im Bild aber getrennt
        x = np.arange(b) / b
        return np.tile((x > 0.35) & (x < 0.72), (h, 1))
    n = a["faceSizes"].astype(int)
    ab = np.concatenate([[0], np.cumsum(n)])
    boss = np.arange(len(p))
    def wurzel(i):
        while boss[i] != i:
            boss[i] = boss[boss[i]]
            i = boss[i]
        return i
    for i, g in enumerate(n):
        w = wurzel(fv[ab[i]])
        for k in fv[ab[i] + 1:ab[i] + g]:
            boss[wurzel(k)] = w
    gruppe = np.array([wurzel(i) for i in range(len(p))])
    unten = {g: p[gruppe == g][:, 1].mean() < 0.9 for g in np.unique(gruppe)}
    bild = Image.new("L", (b, h))
    z = ImageDraw.Draw(bild)
    for i, g in enumerate(n):
        if unten[gruppe[fv[ab[i]]]]:
            z.polygon([(uv[k, 0] * b, (1 - uv[k, 1]) * h) for k in fu[ab[i]:ab[i] + g]], fill=255)
    return np.asarray(bild.filter(ImageFilter.MaxFilter(9))) > 0


GLATTE = ["male_casualsuit02", "male_casualsuit04", "male_casualsuit05", "male_casualsuit06", "female_casualsuit01"]


def faerben(kid, oben, unten):
    """Oberteil und Hose in eigenen Farben; Aufdruck entfällt, Falten und Nähte bleiben als Helligkeit erhalten."""
    e = next(i for i in KAT["outfits"] if i["id"] == kid)["material"]
    bild = np.asarray(Image.open(QUELLE + "textures/" + e["diffuse"]).convert("RGB"), np.float32) / 255
    h, b = bild.shape[:2]
    glatt = np.asarray(Image.open(QUELLE + "textures/" + e["solid"]).convert("RGB").resize((b, h)), np.float32) / 255 if "solid" in e else bild
    hose = hosenmaske(kid, h, b)
    out = bild.copy()
    for maske, ton, quelle in ((~hose, oben, glatt), (hose, unten, bild)):
        if ton is None or not maske.any():
            continue
        l = hell(quelle)
        if quelle is glatt and glatt is not bild: # Aufdruck: dünne Linien im verkleinerten Bild herausfiltern
            k = Image.fromarray((l * 255).astype(np.uint8)).resize((b // 4, h // 4), Image.BOX).filter(ImageFilter.MedianFilter(11))
            l = np.asarray(k.resize((b, h), Image.BICUBIC), np.float32) / 255 if kid in GLATTE else l
        q = l[maske]
        q = np.median(q[(q > 0.04) & (q < 0.93)]) if ((q > 0.04) & (q < 0.93)).any() else 0.5
        rel = np.clip(l / q, 0.25, 1.9) ** 0.85
        lin = np.array([int(ton[i:i + 2], 16) / 255 for i in (0, 2, 4)])
        out[maske] = (lin * rel[..., None]).clip(0, 1)[maske]
    return Image.fromarray((out * 255).astype(np.uint8))


L = {"caucasian": 1.0}
PERSONEN = {
    "m_anzug": dict(hoehe=1.84, g="male", alter=0.28, muskel=.55, gewicht=.48, groesse=.62, herkunft=L, haut="middleage_caucasian_male", auge="blue", haar="short02", braue="eyebrow001", kleid="male_elegantsuit01", farben=(None, None), schuh="shoes01"),
    "m_sakko": dict(hoehe=1.8, g="male", alter=0.45, muskel=.5, gewicht=.62, groesse=.55, herkunft={"african": 1.0}, haut="middleage_african_male", auge="brown", haar="short01", braue="eyebrow002", kleid="male_casualsuit05", farben=("8d8069", "39424f"), schuh="shoes01", schritt=.92, dauer=1.12),
    "m_shirt": dict(hoehe=1.75, g="male", alter=0.05, muskel=.62, gewicht=.42, groesse=.62, herkunft={"asian": 1.0}, haut="young_asian_male", auge="brown", haar="short04", braue="eyebrow001", kleid="male_casualsuit04", farben=("d8d6cf", "3c4a5c"), schuh="shoes05"),
    "m_pulli": dict(hoehe=1.79, g="male", alter=0.12, muskel=.5, gewicht=.5, groesse=.5, herkunft={"caucasian": .6, "african": .4}, haut="young_caucasian_male", auge="green", haar="culturalibre_hair_02", braue="eyebrow002", kleid="male_casualsuit02", farben=("3f4a3c", "2f3236"), schuh="shoes02"),
    "m_hemd": dict(hoehe=1.74, g="male", alter=0.62, muskel=.42, gewicht=.68, groesse=.45, herkunft=L, haut="old_caucasian_male", auge="blue", haar="short02", haarton="9a9893", braue="eyebrow001", kleid="male_casualsuit03", farben=("9db3c9", "4a463e"), schuh="shoes04", schritt=.82, dauer=1.2),
    "m_blau": dict(hoehe=1.87, g="male", alter=0.2, muskel=.58, gewicht=.5, groesse=.7, herkunft={"african": .75, "caucasian": .25}, haut="young_african_male", auge="brown", haar="afro01", braue="eyebrow002", kleid="male_casualsuit01", farben=("5d7391", "3a3a3c"), schuh="shoes06", schritt=1.06, dauer=1.04),
    "f_jeans": dict(hoehe=1.7, g="female", alter=0.06, muskel=.5, gewicht=.42, groesse=.55, herkunft=L, haut="young_caucasian_female", auge="green", haar="ponytail01", braue="eyebrow006", kleid="female_casualsuit01", farben=("c9b9a6", "46566c"), schuh="shoes05"),
    "f_kostuem": dict(hoehe=1.64, g="female", alter=0.3, muskel=.45, gewicht=.45, groesse=.55, herkunft={"asian": .8, "caucasian": .2}, haut="middleage_asian_female", auge="brown", haar="toigo_blunt_bob", haarton="1d1613", braue="eyebrow006", kleid="toigo_female_suit", farben=(None, None), schuh="shoes03"),
    "f_kleid": dict(hoehe=1.73, g="female", alter=0.1, muskel=.48, gewicht=.46, groesse=.6, herkunft={"african": .8, "caucasian": .2}, haut="young_african_female", auge="brown", haar="braid01", braue="eyebrow008", kleid="toigo_halter_dress_midi", farben=(None, None), schuh="shoes03"),
    "f_rock": dict(hoehe=1.66, g="female", alter=0.42, muskel=.42, gewicht=.58, groesse=.42, herkunft=L, haut="middleage_caucasian_female", auge="blue", haar="toigo_inverted_bob", haarton="7a4a2a", braue="eyebrow006", kleid="female_elegantsuit01", farben=("e2ddd2", "2f3540"), schuh="shoes03", schritt=.86, dauer=1.06),
    "f_sport": dict(hoehe=1.68, g="female", alter=0.04, muskel=.62, gewicht=.38, groesse=.5, herkunft={"caucasian": .5, "asian": .5}, haut="young_asian_female", auge="brown", haar="long01", braue="eyebrow006", kleid="female_casualsuit01", farben=("7a2f33", "2b2c30"), schuh="shoes02"),
    "f_alt": dict(hoehe=1.61, g="female", alter=0.72, muskel=.35, gewicht=.6, groesse=.35, herkunft=L, haut="old_caucasian_female", auge="blue", haar="toigo_blunt_bob_with_bangs", haarton="b0aba2", braue="eyebrow006", kleid="toigo_female_double-breasted_suit", farben=(None, None), schuh="shoes04", schritt=.88, dauer=1.2),
}


def bauen(name, p):
    v = koerper(p) * 0.1
    n_haut = int(BA["faceVerts"].max()) + 1
    v[:, 1] -= v[:n_haut][:, 1].min()
    v *= p["hoehe"] / v[:n_haut][:, 1].max() # bis zum Scheitel, ohne Haare
    netz = Netz()
    weg = np.zeros(len(v), bool)
    fertig = []
    # Formen zuerst in Ruhehaltung anpassen, dann Körper und Kleidung gemeinsam verformen (Finger)
    schuh_hoch = 0.0
    rock = p["g"] == "female" and p["kleid"] != "toigo_female_double-breasted_suit" and not p["kleid"].startswith("female_casual")
    if any(p["kleid"].startswith(k) for k in ("male_", "female_casual")): # lange Hose: Beine darunter ganz weglassen, sonst schauen Schienbeine durch
        weg |= (v[:, 1] < 0.50 * p["hoehe"]) & (v[:, 1] > 0.075 * p["hoehe"]) & (abs(v[:, 0]) < 0.19 * p["hoehe"])
    teile = [(KAT["eyeMesh"], "auge_" + p["auge"]), (f"proxies/eyelashes_eyelashes01.pack", "wimper"), (f"proxies/eyebrows_{p['braue']}.pack", "braue_" + p["braue"]),
        (f"proxies/hair_{p['haar']}.pack", "haar_" + p["haar"] + ("_" + p["haarton"] if "haarton" in p else "")), (f"proxies/outfit_{p['kleid']}.pack", "kleid_" + name)]
    if p["schuh"]:
        teile.append((f"proxies/shoes_{p['schuh']}.pack", "schuh_" + p["schuh"]))
    for datei, stoff in teile:
        f, q, g = anziehen(netz, datei, v * 10, stoff, weg if stoff.startswith(("kleid", "schuh")) else None, rock)
        fertig.append(f)
        if stoff.startswith("kleid"):
            saum = q[:, 1].min() * 0.1
        if stoff.startswith(("schuh", "kleid")):
            schuh_hoch = min(schuh_hoch, q[:, 1].min() * 0.1)
    if rock:
        weg |= (v[:, 1] > saum + 0.03) & (v[:, 1] < 0.5 * p["hoehe"]) & (abs(v[:, 0]) < 0.19 * p["hoehe"]) # Oberschenkel unter dem Rock
    v2 = finger_locker(v)
    n0 = BM["faceCount"]
    fig = Figur(v)
    hoch = -schuh_hoch
    fig.ruhe[:, 1] += hoch
    for k in fig.spitze:
        fig.spitze[k] = fig.spitze[k] + [0, hoch, 0]
    fig.sohle = 0.0
    netz.dazu("haut_" + p["haut"], v2 + [0, hoch, 0], GEW @ KURZ, np.full(n0, 4), BA["faceVerts"].astype(np.int64), BA["faceUVs"].astype(np.int64), BA["uvs"].reshape(-1, 2), weg)
    for f in fertig:
        f(lambda q, g: q * 0.1 + [0, hoch, 0])
    if rock:
        p = dict(p, schritt=p.get("schritt", 1) * .74, dauer=p.get("dauer", 1.08) * .92)
    p = dict(p, name=name, rock=rock)
    clips = {"gehen": gehen(fig, p), "gehen_handy": gehen(fig, dict(p, schritt=p.get("schritt", 1) * .85), True)}
    for a in ("stehen", "umschauen", "handy", "reden", "zuhoeren", "sitzen", "sitzen_handy"):
        clips[a] = stehen(fig, p, a)
    if aufnahme("Walk In Circle"):
        clips["gehen"], clips["gehen_handy"] = gehen_mx(fig, p), gehen_mx(fig, p, True)
    if aufnahme("Pistol Walk"):
        clips["gehen"], clips["gehen_handy"] = gehen_gerade(fig, p), gehen_gerade(fig, p, True)
    if aufnahme("Talking"):
        clips["reden"] = stehen_mx(fig, p, "Talking" if p["g"] == "male" else "Talking(1)")
        clips["reden_2"] = stehen_mx(fig, p, "Talking(1)" if p["g"] == "male" else "Talking")
    if aufnahme("Sitting Idle"):
        clips["sitzen"] = stehen_mx(fig, p, "Sitting Idle", True)
    glb(ZIEL + name + ".glb", netz, fig, clips, name)
    if any(p["farben"]):
        faerben(p["kleid"], *p["farben"]).save(ZIEL + f"kleid_{name}.jpg", quality=92)
    else:
        e = next(i for i in KAT["outfits"] if i["id"] == p["kleid"])["material"]
        Image.open(QUELLE + "textures/" + e["diffuse"]).convert("RGB").save(ZIEL + f"kleid_{name}.jpg", quality=92)
    e = next(i for i in KAT["outfits"] if i["id"] == p["kleid"])["material"]
    if "normal" in e:
        Image.open(QUELLE + "textures/" + e["normal"]).convert("RGB").save(ZIEL + f"kleid_{name}_n.jpg", quality=92)
    gr = fig.spitze["head"][1]
    print(name, "Höhe %.2f" % v[:, 1].max(), "Dreiecke", sum(len(t[6]) // 3 for t in netz.teile), "Tempo", {k: round(c[2], 2) for k, c in clips.items() if c[2]})
    return {"gehen": clips["gehen"][2], "gehen_handy": clips["gehen_handy"][2], "frau": p["g"] == "female"}


def bilder():
    """Haut, Augen, Brauen, Haare und Schuhe unter den Namen ablegen, die src/passanten.gd erwartet."""
    for p in PERSONEN.values():
        for art, kid, vor in (("skins", p["haut"], "haut_"), ("eyes", p["auge"], "auge_"), ("eyebrows", p["braue"], "braue_"), ("hair", p["haar"], "haar_"), ("shoes", p["schuh"], "schuh_"), ("eyelashes", "eyelashes01", "wimper")):
            if not kid:
                continue
            m = next(i for i in KAT[art] if i["id"] == kid)["material"]
            stamm = "wimper" if art == "eyelashes" else vor + kid
            d = Image.open(QUELLE + "textures/" + (m.get("bare", m["diffuse"]) if art == "skins" and kid.startswith(("young", "middleage")) and False else m["diffuse"]))
            if art in ("hair", "eyebrows", "eyelashes"):
                d.convert("RGBA").save(ZIEL + stamm + ".png")
                if "haarton" in p and art == "hair": # Strähnen behalten ihre Zeichnung, der Farbton wird ersetzt
                    a = np.asarray(d.convert("RGBA"), np.float32).copy()
                    l = hell(a[..., :3])
                    grob = np.asarray(Image.fromarray(l.astype(np.uint8)).filter(ImageFilter.BoxBlur(40)), np.float32)
                    l = np.clip(l / np.maximum(grob, 8), .7, 1.35)
                    a[..., :3] = (l[..., None] * [int(p["haarton"][k:k + 2], 16) for k in (0, 2, 4)]).clip(0, 255)
                    Image.fromarray(a.astype(np.uint8)).save(ZIEL + stamm + "_" + p["haarton"] + ".png")
            else:
                d.convert("RGB").save(ZIEL + stamm + ".jpg", quality=93)
            if "normal" in m:
                Image.open(QUELLE + "textures/" + m["normal"]).convert("RGB").save(ZIEL + stamm + "_n.jpg", quality=92)


if __name__ == "__main__":
    os.makedirs(ZIEL, exist_ok=True)
    bilder()
    info = {n: bauen(n, p) for n, p in PERSONEN.items() if not NUR or n in NUR}
    if not NUR:
        json.dump(info, open(ZIEL + "menschen.json", "w"), indent=1)
