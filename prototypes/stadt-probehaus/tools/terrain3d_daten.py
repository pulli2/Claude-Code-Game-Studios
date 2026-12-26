"""Berge für Terrain3D: python tools/terrain3d_daten.py <rohdaten aus berge_gelaende.py> <texturen> <boden> <ausgabe> [strassen_hoehen.npz]

Terrain3D kennt keine gedrehten Knoten. Darum werden beide Höhenfelder hier in Weltkoordinaten der Szene zentrum umgerechnet
(Welt x = 2790 - z, Welt z = -745 + x, y -0,1) und zu einem 2-m-Raster zusammengelegt. Beläge und Mischung folgen src/shaders/berg.gdshader.
Schreibt hoehe.raw (float32), belag.raw (uint32, Control Map), farbe.raw (RGBA8), baeume.raw und gepackte 2K-Texturen.
Mit strassen_hoehen.npz (tools/strassennetz.py) bekommt das Gelände Einschnitte und Dämme der Straßen, unter der Fahrbahn liegt es 1 m tiefer.
tools/terrain3d_backen.gd macht daraus die Gebietsdateien.
"""
import json
import sys

import cv2
import numpy as np
from scipy import ndimage as nd

ROH, TEX, BODEN, AUS = sys.argv[1:5]
STRASSEN = sys.argv[5] if len(sys.argv) > 5 else None
S = 2.0
X0, Z0, NX, NZ = 2048, -6144, 3072, 5632                        # 6 x 11 Gebiete zu 1024 m
TUNNEL = (2272, 683)                                            # Mund der Tunnelstraße, Welt x und z
KANTE = 2170                                                    # davor liegt das flache Land der Stadt
WIESE, STREU, FELS, SCHNEE, TRITT = range(5)
d = json.load(open(ROH + "/berge.json"))
GRENZE = d["grenze"]


def st(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def feld(name, g, art, k=1):
    f = np.fromfile(f"{ROH}/{name}.raw", art)
    return f.reshape(g["nz"], g["nx"], k).astype(np.float32) if k > 1 else f.reshape(g["nz"], g["nx"]).astype(np.float32)


# lokale Koordinaten jedes Weltpunkts: x_lokal = Welt z + 745, z_lokal = 2790 - Welt x
wx = (X0 + S * np.arange(NX)).astype(np.float32)
wz = (Z0 + S * np.arange(NZ)).astype(np.float32)
lz, lx = np.meshgrid(2790 - wx, wz + 745)


def hole(f, g, art):
    return cv2.remap(f, (lx - g["x0"]) / g["s"], (lz - g["z0"]) / g["s"], art, borderMode=cv2.BORDER_REPLICATE)


N, W = d["nah"], d["weit"]
nah_h, weit_h = feld("nah_h", N, "<f4"), feld("weit_h", W, "<f4")
rand = np.minimum.reduce([lx - N["x0"], 1024 - lx, lz - N["z0"], N["z0"] + 2048 - lz])
k = st(2, 40, rand)                                             # beide Felder sind am Rand gleich
weit = cv2.GaussianBlur(hole(weit_h, W, cv2.INTER_CUBIC), (0, 0), 3.5)  # 8-m-Raster glätten, sonst stehen Fels und Schnee in Karos
hoehe = weit * (1 - k) + hole(nah_h, N, cv2.INTER_CUBIC) * k
strasse, unter = np.zeros_like(hoehe), np.zeros(hoehe.shape, bool)
if STRASSEN:
    q = np.load(STRASSEN)
    assert q["raster"] == S and (q["x0"] - X0) % S == 0 and (q["z0"] - Z0) % S == 0
    i, j = int(q["x0"] - X0) // int(S), int(q["z0"] - Z0) // int(S)
    f = np.s_[j:j + q["hoehe"].shape[0], i:i + q["hoehe"].shape[1]]
    strasse[f] = q["maske"]
    hoehe[f] += (q["hoehe"] + 0.1 - hoehe[f]) * q["maske"]       # am Ende wird alles um 0,1 m gesenkt
    # Löcher wachsen in der Ferne mit dem gröberen Netz und reißen neben der Straße auf. Darum liegt das Gelände unter der Fahrbahn
    # nur tiefer; ausgeschnitten wird allein die Stirnwand am Tunnelmund. Über dem Tunnel bleibt es unberührt.
    bahn = q["fahrbahn"] * ~((np.abs(wz[f[0]] - TUNNEL[1]) < 14)[:, None] & (wx[f[1]] < TUNNEL[0])[None])
    unter[f] = bahn.astype(bool) & (cv2.dilate(q["hoehe"], np.ones((3, 3))) - q["hoehe"] > 2.5)
    hoehe[f] -= 1.0 * (cv2.erode(bahn.astype(np.uint8), np.ones((3, 3), np.uint8), borderValue=0) > 0)
maske = hole(feld("weit_m", W, "u1", 4), W, cv2.INTER_LINEAR) * (1 - k[..., None]) + hole(feld("nah_m", N, "u1", 4), N, cv2.INTER_LINEAR) * k[..., None]
maske /= 255
piste, wald, trasse, ao = [maske[..., i] for i in range(4)]

rng = np.random.default_rng(5)


def flecken(laenge):
    """weiches Rauschen 0 bis 1, Fleckgröße in m"""
    q = rng.random((int(NZ * S / laenge) + 4, int(NX * S / laenge) + 4)).astype(np.float32)
    f = cv2.resize(q, (NX, NZ), interpolation=cv2.INTER_CUBIC)
    return np.clip((f - 0.5) * 1.1 + 0.5, 0, 1)


gross, mittel, klein = flecken(160), 0.6 * flecken(34) + 0.4 * flecken(13), flecken(6)
gz, gx = np.gradient(hoehe, S)
ny = 1 / np.sqrt(1 + gx ** 2 + gz ** 2)
del gx, gz
steil = 1 - st(0.62, 0.76, ny + (klein - 0.5) * 0.12)
hoch = st(-14, 20, hoehe - GRENZE + (mittel - 0.5) * 26 + (klein - 0.5) * 16 + (ny - 0.9) * 30)
tief = 0.11 * st(180, 420, hoehe)                               # oben bleibt der Schnee auch an steileren Hängen liegen
halt = np.maximum(st(0.56, 0.74, ny + tief + (klein - 0.5) * 0.04 + (mittel - 0.5) * 0.16 + (gross - 0.5) * 0.10), st(0.80, 0.90, ny))
wd = st(0.25, 0.65, wald + (mittel - 0.5) * 0.6) * (1 - st(0.0, 0.6, strasse))          # Böschungen der Straßen sind Wiese
decke = hoch * halt * (1 - 0.35 * wd * (1 - st(0.35, 0.6, klein + hoch * 0.25)))
decke = np.maximum(decke, st(0.35, 0.65, piste) * hoch)


def platz(cx, cz, bx, bz):
    q = np.maximum(np.abs(lx - cx) - bx, np.abs(lz - cz) - bz)
    return 1 - st(-6, 5, q + (mittel - 0.5) * 14)


tritt = np.maximum(platz(0, 14, 74, 58), platz(104, -770, 42, 30)) * (piste < 0.5)
# je Punkt die zwei stärksten Beläge, der Rest ist Mischung
g = np.stack([(1 - wd) * (1 - steil) * (1 - decke), wd * (1 - steil) * (1 - decke), np.maximum(steil * (1 - decke), trasse * (1 - decke * 0.55)), decke * (1 - tritt), decke * tritt], -1)
ord_ = np.argsort(-g, -1)[..., :2]
grund, ueber = ord_.min(-1), ord_.max(-1)                       # feste Reihenfolge, damit Nachbarn nicht springen
a, b = np.take_along_axis(g, grund[..., None], -1)[..., 0], np.take_along_axis(g, ueber[..., None], -1)[..., 0]
misch = np.round(255 * b / np.maximum(a + b, 1e-5)).astype(np.uint32)
winkel = np.zeros_like(misch)
loch = ((wx < KANTE)[None] | unter).astype(np.uint32)
belag = grund.astype(np.uint32) << 27 | ueber.astype(np.uint32) << 22 | misch << 14 | winkel << 10 | loch << 2
ton = np.clip(np.stack([0.90 + 0.10 * gross + 0 * mittel, 0.91 + 0.09 * gross, 0.93 + 0.07 * gross], -1) * (0.55 + 0.45 * ao)[..., None], 0, 1)
farbe = np.concatenate([ton, np.full(ton.shape[:2] + (1,), 0.5)], -1)
hoehe -= 0.1
hoehe.astype("<f4").tofile(AUS + "/hoehe.raw")
belag.astype("<u4").tofile(AUS + "/belag.raw")
(farbe * 255).astype("u1").tofile(AUS + "/farbe.raw")
print("Höhe", hoehe.min(), hoehe.max(), "Anteile", [round(float(g[..., i].mean()), 3) for i in range(5)])

# Bäume: 16 Werte je Baum, Matrix nach Welt gedreht, dahinter Schnee und Art
bm = np.concatenate([np.fromfile(f"{ROH}/{n}_b.raw", "<f4").reshape(-1, 16) for n in ("nah", "weit")])
M = np.array([[0, 0, -1], [0, 1, 0], [1, 0, 0]], np.float32)
R = np.einsum("ij,njk->nik", M, bm[:, :12].reshape(-1, 3, 4))
R[:, 0, 3] += 2790
R[:, 2, 3] -= 745
x, z = R[:, 0, 3], R[:, 2, 3]
ok = (x > KANTE + 4) & (x < X0 + S * (NX - 1)) & (z > Z0) & (z < Z0 + S * (NZ - 1))
ok &= nd.map_coordinates(strasse, [(z - Z0) / S, (x - X0) / S], order=1, mode="nearest") < 0.02  # Straßenstreifen bleibt frei
R[:, 1, 3] = nd.map_coordinates(hoehe, [(z - Z0) / S, (x - X0) / S], order=1, mode="nearest") - 0.12
np.c_[R.reshape(-1, 12), bm[:, 13], bm[:, 15]][ok].astype("<f4").tofile(AUS + "/baeume.raw")
json.dump(dict(x0=X0, z0=Z0, nx=NX, nz=NZ, s=S, baeume=int(ok.sum())), open(AUS + "/terrain3d.json", "w"))
print("Bäume", int(ok.sum()))


# --- Texturen: Farbe + Höhe und Normale (mit Verschattung in der Länge) + Rauheit -------------------------------------
def lin(b):
    b = b.astype(np.float32) / 255
    return np.where(b <= 0.04045, b / 12.92, ((b + 0.055) / 1.055) ** 2.4)


def srgb(c):
    c = np.clip(c, 0, 1)
    return np.where(c <= 0.0031308, c * 12.92, 1.055 * c ** (1 / 2.4) - 0.055)


lies = lambda p, grau=False: cv2.imread(p, 0 if grau else 1)
hell = lambda c: c @ np.array([0.3, 0.59, 0.11], np.float32)


def packe(name, farbe, h, nor, ao, rau):
    lo, hi = np.percentile(h, [0.5, 99.5])
    h = np.clip((h.astype(np.float32) - lo) / max(hi - lo, 1), 0, 1)
    cv2.imwrite(f"{AUS}/{name}_farbe_hoehe.png", (np.dstack([srgb(farbe)[..., ::-1], h]) * 255 + 0.5).astype("u1"))
    n = nor[..., ::-1].astype(np.float32) / 127.5 - 1
    n /= np.linalg.norm(n, axis=-1, keepdims=True)
    n *= (np.sqrt(ao.astype(np.float32) / 255) * 0.5 + 0.5)[..., None]
    cv2.imwrite(f"{AUS}/{name}_normal_rau.png", np.dstack([((n * 0.5 + 0.5) * 255 + 0.5).astype("u1")[..., ::-1], rau]))


for name, q, art in (("fels", "rock_face_04", 0), ("schnee", "snow_01", 1), ("tritt", "snow_02", 1)):
    c = lin(lies(f"{TEX}/{q}_diff_2k.jpg"))[..., ::-1]
    l = hell(c)
    if art:                                                     # Schnee: Aufnahme ist grau, auf frischen Schnee heben
        c = np.array([0.86, 0.885, 0.92], np.float32) * np.clip(1 + 0.55 * (l / l.mean() - 1), 0.72, 1.06)[..., None]
    else:
        c = (l[..., None] * 0.7 + c * 0.3) * np.array([1.55, 1.58, 1.66], np.float32)
    packe(name, c, lies(f"{TEX}/{q}_disp_2k.jpg", True), lies(f"{TEX}/{q}_nor_gl_2k.jpg"), lies(f"{TEX}/{q}_ao_2k.jpg", True), lies(f"{TEX}/{q}_rough_2k.jpg", True))
for name, satt, t in (("wiese", 0.6, (0.50, 0.56, 0.36)), ("nadelstreu", 0.6, (0.44, 0.40, 0.34))):
    arm = lies(f"{BODEN}/{name}_arm.jpg")                       # OpenCV liest BGR: AO steht in [2], Rauheit in [1]
    c = lin(lies(f"{BODEN}/{name}_diff.jpg"))[..., ::-1]
    c = hell(c)[..., None] * satt + c * (1 - satt)
    h = cv2.GaussianBlur(srgb(hell(c)) * 255, (0, 0), 1.5) * 0.5 + arm[..., 2] * 0.5  # keine Höhenkarte vorhanden: aus Helligkeit und Verschattung
    packe(name, c * np.array(t, np.float32), h, lies(f"{BODEN}/{name}_nor.jpg"), arm[..., 2], arm[..., 1])
