#!/usr/bin/env python3
"""Skifahrer und Wintergäste: Körper wie in tools/menschen.py; Skijacke, Skihose, Handschuhe und Mütze werden aus der Körperform geschnitten,
Schuhe, Ski, Stöcke und Helm kommen aus assets/ski/ausruestung.glb (blender/ski/leute.py) und hängen fest an Fuß, Hand und Kopf.
Aufruf: python -I tools/wintergaeste.py <ara3d-data/assets> <assets/menschen> <assets/ski> [name,name]      braucht numpy, scipy und Pillow
Fahrer stehen auf der Lauffläche der Ski (y = 0); beim Clip sessel liegt die Hüfte im Ursprung."""
import json, struct, sys
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter

sys.path.insert(0, __file__.rsplit("/", 1)[0])
QUELLE, ZIEL, SKI = sys.argv[1:4]
NUR = sys.argv[4].split(",") if len(sys.argv) > 4 else None
sys.argv = [sys.argv[0], QUELLE, ZIEL]
import strandleute as S
import menschen as M
from menschen import BLEIBT, X, Y, Z, dreh, von_nach
from strandleute import B, FL, KURZ, L, arme, beine, clip, glaetten, normalen, rumpf, takt

ZIEL += "/"
C = {"caucasian": 1.0}
M1 = dict(g="male", muskel=.58, gewicht=.46, groesse=.6)
F1 = dict(g="female", muskel=.5, gewicht=.42, groesse=.55)
# jacke: Grundfarbe, Schulterfarbe, Akzent; hose; kopf: helm = Farbe, muetze = zwei Farben; ski: fährt Ski; vorbild: Passant mit gleichem Körperbau
LEUTE = {
    "wm_rot": dict(M1, hoehe=1.82, alter=.12, herkunft=C, haut="young_caucasian_male", auge="blue", haar="short04", braue="eyebrow001", jacke=("b3261e", "1b1d22", "f2f2ee"), hose="1d1f24", helm="farbe_schwarz", ski=True, vorbild="m_shirt"),
    "wm_blau": dict(M1, hoehe=1.86, alter=.2, herkunft={"african": .85, "caucasian": .15}, haut="young_african_male", auge="brown", haar="short01", braue="eyebrow002", jacke=("1c4f8f", "12233f", "f0b323"), hose="3a3f47", helm="farbe_weiss", ski=True, vorbild="m_blau"),
    "wm_gelb": dict(M1, hoehe=1.77, alter=.1, herkunft={"asian": 1.0}, haut="young_asian_male", auge="brown", haar="culturalibre_hair_02", braue="eyebrow002", jacke=("e0a11b", "23262b", "ffffff"), hose="17456b", helm="farbe_blau", ski=True, vorbild="m_pulli"),
    "wf_tuerkis": dict(F1, hoehe=1.7, alter=.1, herkunft=C, haut="young_caucasian_female", auge="green", haar="ponytail01", braue="eyebrow006", jacke=("17868a", "e9ecec", "e4572e"), hose="e6e8e9", helm="farbe_weiss", ski=True, vorbild="f_jeans"),
    "wf_pink": dict(F1, hoehe=1.67, alter=.14, herkunft={"asian": .8, "caucasian": .2}, haut="young_asian_female", auge="brown", haar="long01", braue="eyebrow006", jacke=("c2255c", "45152c", "ffd7e4"), hose="22242a", helm="farbe_schwarz", ski=True, vorbild="f_sport"),
    "wf_orange": dict(F1, hoehe=1.72, alter=.2, herkunft={"african": .85, "caucasian": .15}, haut="young_african_female", auge="brown", haar="braid01", braue="eyebrow008", jacke=("e2611b", "2a2d33", "f4f4f0"), hose="4a5a3c", helm="farbe_orange", ski=True, vorbild="f_sport"),
    "wm_gast": dict(M1, hoehe=1.79, alter=.45, gewicht=.62, herkunft=C, haut="middleage_caucasian_male", auge="blue", haar="short02", braue="eyebrow001", jacke=("2f4a3a", "1c2b23", "d9a441"), hose="3b3733", muetze=("7a1f1c", "e9e2d2"), vorbild="m_shirt"),
    "wm_alt": dict(M1, hoehe=1.74, alter=.65, gewicht=.66, muskel=.45, herkunft=C, haut="old_caucasian_male", auge="green", haar="short02", haarton="9a9893", braue="eyebrow001", jacke=("27456e", "27456e", "c9ced6"), hose="4b4a46", muetze=("2b3f5c", "d8dde4"), vorbild="m_hemd"),
    "wm_liftwart": dict(M1, hoehe=1.84, alter=.3, herkunft={"caucasian": .5, "african": .5}, haut="young_caucasian_male", auge="brown", haar="short01", braue="eyebrow002", jacke=("d2140f", "d2140f", "f4f000"), hose="17181b", muetze=("15161a", "d2140f"), vorbild="m_pulli"),
    "wf_gast": dict(F1, hoehe=1.68, alter=.28, herkunft=C, haut="young_caucasian_female", auge="blue", haar="long01", braue="eyebrow006", jacke=("e8e4da", "cdb99a", "8a5a3a"), hose="3c4657", muetze=("e8e2d4", "b0472f"), vorbild="f_jeans"),
    "wf_lila": dict(F1, hoehe=1.65, alter=.12, herkunft={"asian": 1.0}, haut="young_asian_female", auge="brown", haar="toigo_blunt_bob", haarton="1d1613", braue="eyebrow006", jacke=("5d3a8a", "2f1d49", "f0c4e6"), hose="26272c", muetze=("f2efe8", "5d3a8a"), vorbild="f_sport"),
    "wf_alt": dict(F1, hoehe=1.63, alter=.5, gewicht=.58, muskel=.42, herkunft=C, haut="middleage_caucasian_female", auge="green", haar="toigo_inverted_bob", haarton="7a4a2a", braue="eyebrow006", jacke=("8c2f39", "8c2f39", "e8d9c0"), hose="2b2e35", muetze=("8a8f98", "f1f1ee"), vorbild="f_jeans"),
}


def lade(datei):
    """Teile der Ausrüstung: Name -> [(Stoff, Ecken, UV, Dreiecke)]; Blickrichtung +z wie die Körper."""
    b = open(datei, "rb").read()
    n = struct.unpack_from("<I", b, 12)[0]
    j, d = json.loads(b[20:20 + n]), b[28 + n:]
    def lies(i):
        a = j["accessors"][i]
        s = j["bufferViews"][a["bufferView"]]
        k, t = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4}[a["type"]], {5126: "<f4", 5125: "<u4", 5123: "<u2", 5121: "u1"}[a["componentType"]]
        return np.frombuffer(d, t, a["count"] * k, s.get("byteOffset", 0) + a.get("byteOffset", 0)).reshape(-1, k)
    out = {}
    for k in j["nodes"]:
        if "mesh" in k:
            out[k["name"]] = [(j["materials"][p["material"]]["name"], lies(p["attributes"]["POSITION"]) * [-1, 1, -1], lies(p["attributes"]["NORMAL"]) * [-1, 1, -1], lies(p["attributes"]["TEXCOORD_0"]) if "TEXCOORD_0" in p["attributes"] else None, lies(p["indices"]).ravel()) for p in j["meshes"][k["mesh"]]["primitives"]]
    return out


TEIL = lade(SKI + "/ausruestung.glb")


def starr(netz, teil, R, ort, knochen, tausch=None):
    """Hängt ein starres Teil an einen Knochen; die harten Kanten des Teils bleiben erhalten."""
    for stoff, v, n, uv, ix in TEIL[teil]:
        w = np.zeros((len(v), 4), "<f4")
        w[:, 0] = 1
        k = np.zeros((len(v), 4), "u1")
        k[:, 0] = B(knochen)
        netz.teile.append(((tausch or {}).get(stoff, stoff), (v @ R.T + ort).astype("<f4"), (n @ R.T).astype("<f4"), (uv if uv is not None else np.zeros((len(v), 2))).astype("<f4"), k, w, ix.astype("<u4"), False))


def vereint(teile):
    """Fasst Teile mit gleichem Stoff zu einer Fläche zusammen."""
    out = {}
    for t in teile:
        out.setdefault(t[0], []).append(t)
    fertig = []
    for n, g in out.items():
        ab = np.cumsum([0] + [len(t[1]) for t in g])
        fertig.append((n, *(np.concatenate([t[k] for t in g]) for k in range(1, 6)), np.concatenate([t[6] + a for t, a in zip(g, ab)]).astype("<u4"), any(t[7] for t in g)))
    return fertig


def huelle(netz, stoff, v, f, ab, uv, glatt=5, innen=0.006, form=None):
    """Schneidet aus der Körperform das Stück mit f > 0, hebt es um ab von der Haut und schlägt den Saum nach innen um."""
    f = glaetten(f, 2)
    n = glaetten(normalen(v), 14)
    n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9)
    p = glaetten(v, glatt)
    p = p + n * glaetten(np.maximum(((v - p) * n).sum(1), 0), 3)[:, None]
    if form is not None: # lockerer Schnitt: Rumpf überspannen statt nachzeichnen
        p = p + (form[0] - p) * form[1][:, None]
    p = p + n * glaetten(ab, 2)[:, None]
    tri = np.concatenate([FL[:, [0, 1, 2]], FL[:, [0, 2, 3]]])
    tri = tri[(tri[:, 0] != tri[:, 1]) & (tri[:, 1] != tri[:, 2]) & (tri[:, 0] != tri[:, 2]) & (f[tri] > 0).any(1)]
    ecken, gew, tuv, ix, index = [], [], [], [], {}
    def punkt(i, j=None, t=0.0, tief=0.0):
        k = (i, j, tief) if j is None or i < j else (j, i, tief)
        if k not in index:
            index[k] = len(ecken)
            mi = (lambda a: a[i]) if j is None else (lambda a: a[i] + (a[j] - a[i]) * t)
            ecken.append(mi(p) - mi(n) * tief)
            gew.append(mi(KURZ))
            tuv.append(mi(uv))
        return index[k]
    for a, b, c in tri:
        poly, schn = [], []
        for i, j in ((a, b), (b, c), (c, a)):
            if f[i] > 0:
                poly.append((i,))
            if (f[i] > 0) != (f[j] > 0):
                e = (i, j, f[i] / (f[i] - f[j]))
                poly.append(e)
                schn.append(e)
        q = [punkt(*e) for e in poly]
        ix += [(q[0], q[k], q[k + 1]) for k in range(1, len(q) - 1)]
        if len(schn) == 2:
            o, u = [punkt(*e) for e in schn], [punkt(*e, innen) for e in schn]
            r = [(o[0], u[0], u[1]), (o[0], u[1], o[1])]
            k = q.index(o[0])
            ix += r if q[(k + 1) % len(q)] == o[1] else [t[::-1] for t in r]
    ix = np.array(ix).ravel()
    netz.dazu(stoff, np.array(ecken), np.array(gew), np.full(len(ix) // 3, 3), ix, ix, np.array(tuv), None, True)
    return f


def kleiden(netz, v, name, p, weg):
    h, frau = p["hoehe"], p["g"] == "female"
    x, y = abs(v[:, 0]), v[:, 1]
    G = lambda n, **k: M.gelenk(v, n, **k)
    huefte, schulter, hals, kopf = G("upperleg01.L"), G("upperarm01.L"), G("neck01"), G("head")
    summe = lambda *n: KURZ[:, [B(k) for k in n]].sum(1)
    arm = glaetten(summe(*[k + s for k in ("upperarm01", "lowerarm01", "wrist") for s in (".L", ".R")]), 3)
    kopfg = glaetten(summe("head"), 2)
    ell, hand = G("lowerarm01.L"), G("wrist.L")
    q = v * [1, 1, 1]
    q[:, 0] = x # beide Seiten auf die linke gespiegelt
    d1, d2 = (ell - schulter), (hand - ell)
    l1, l2 = np.linalg.norm(d1), np.linalg.norm(d2)
    d1, d2 = d1 / l1, d2 / l2
    a1, a2 = (q - schulter) @ d1, l1 + (q - ell) @ d2
    laengs = np.where((q - ell) @ (d1 + d2) > 0, a2, a1) # Weg den Arm entlang
    def achse(o, d): # Winkel um eine Achse, 0 = vorn, 1 = hinten
        r = q - o - ((q - o) @ d)[:, None] * d
        e = Z - d * d[2]
        s = np.cross(d, e)
        return abs(np.arctan2(r @ s, r @ e)) / np.pi
    aw = np.where((q - ell) @ (d1 + d2) > 0, achse(ell, d2), achse(schulter, d1))
    mitte = G("spine02")
    rw = abs(np.arctan2(v[:, 0], v[:, 2] - mitte[2] + 0.02)) / np.pi
    # Bild der Jacke: rechts von 0,5 die Ärmel; hoch = 1 - Höhe unter der Schulter in m
    t = np.clip(arm * 1.6 - 0.3, 0, 1)
    oben = schulter[1] + 0.02
    uj = np.stack([rw * 0.48 * (1 - t) + (0.52 + 0.46 * aw) * t, 0.90 - (oben - y) * (1 - t) - np.maximum(laengs, 0) * t], 1)
    saum = huefte[1] - (0.035 if frau else 0.030) * h
    kragen = hals[1] + 0.052 * h
    fj = np.where(arm > 0.5, l1 + l2 - 0.005 - laengs, np.minimum(np.minimum(y - saum, kragen - y), (0.45 - kopfg) * 0.12))
    fj = np.minimum(fj, 0.35 - 1.0 * summe("lowerleg01.L", "lowerleg01.R"))
    bausch = 0.024 + 0.006 * np.clip((y - saum) / 0.1, 0, 1) - 0.010 * np.clip((y - hals[1]) / 0.05, 0, 1)
    bausch = np.where(arm > 0.5, 0.019 - 0.008 * np.clip((laengs - l1 - l2 + 0.06) / 0.05, 0, 1), bausch)
    frei = np.arange(len(v)) <= FL.max()
    ziel = S.fall(v, frei & (arm < 0.25) & (y > saum - 0.05) & (y < schulter[1] + 0.02), schulter[1] + 0.02, saum - 0.02)
    anteil = np.clip((schulter[1] - 0.02 - y) / 0.10, 0, 1) * np.clip((0.45 - arm) / 0.35, 0, 1) * np.clip((schulter[0] * 1.05 - x) / 0.04, 0, 1) * 0.85
    fj = huelle(netz, f"kleid_{name}_j", v, fj, bausch, uj, 7, 0.012, (ziel, glaetten(anteil, 4)))
    # Hose
    bund, unten = huefte[1] + 0.04 * h, 0.100
    knie = G("lowerleg01.L")[1]
    uw = abs(np.arctan2(x - np.interp(y, [0, knie, huefte[1]], [G("foot.L")[0], G("lowerleg01.L")[0], huefte[0]]), v[:, 2] - np.interp(y, [0, knie, huefte[1]], [G("foot.L")[2], G("lowerleg01.L")[2], huefte[2]]))) / np.pi
    fh = np.minimum(np.minimum(bund - y, y - unten), (0.4 - arm) * 0.3)
    weit = 0.012 + 0.012 * np.clip((bund - y) / 0.25, 0, 1) + 0.040 * np.clip((knie * 0.95 - y) / (knie * 0.55), 0, 1)
    fh = huelle(netz, f"kleid_{name}_h", v, fh, weit, np.stack([0.02 + 0.96 * uw, 0.98 - (bund - y) / 1.12], 1), 6, 0.014)
    # Handschuhe über den halb geschlossenen Händen
    v3 = M.finger_locker(M.finger_locker(v))
    fg = np.where(summe("wrist.L", "wrist.R", "lowerarm01.L", "lowerarm01.R") > 0.5, laengs - l1 - l2 + 0.035, -0.1)
    huelle(netz, "handschuh", v3, fg, np.full(len(v), 0.0065) + 0.006 * np.clip(1 - (laengs - l1 - l2 + 0.035) / 0.05, 0, 1), np.stack([aw, laengs * 3], 1), 1, 0.008)
    weg |= (fj > 0.016) | (fh > 0.016) | (fg > 0.012)
    augen = M.gelenk(v, "eye.L")
    if p.get("muetze"):
        stirn = augen[1] + 0.034 - 0.045 * np.clip((augen[2] - 0.055 - v[:, 2]) / 0.09, 0, 1)
        fm = np.where(kopfg > 0.4, y - stirn, -0.1)
        scheitel = y[: S.FL.max() + 1].max()
        um = np.stack([0.02 + 0.96 * abs(np.arctan2(v[:, 0], v[:, 2] - kopf[2])) / np.pi, 0.05 + (y - augen[1] + 0.03) * 4.2], 1)
        huelle(netz, f"kleid_{name}_m", v, fm, 0.011 + 0.016 * np.clip((y - stirn - 0.05) / 0.08, 0, 1), um, 10, 0.006)
        starr(netz, "bommel", np.eye(3) * 1.15, [0, scheitel + 0.050, kopf[2] + 0.01], "head", {"polster": f"kleid_{name}_m"})
    else:
        k = v[: FL.max() + 1][(kopfg[: FL.max() + 1] > 0.5) & (y[: FL.max() + 1] > augen[1] + 0.015)]
        vorn, hinten = k[:, 2].max() + 0.016, k[:, 2].min() - 0.016
        mz = (vorn - hinten) / (0.138 + 0.142) # Brille vorn bei 0,138, Schale hinten bei -0,142
        starr(netz, "helm", np.diag([max(1.0, (abs(k[:, 0]).max() + 0.016) / 0.103), (k[:, 1].max() + 0.018 - augen[1]) / 0.168, mz]), [0, augen[1], vorn - 0.138 * mz], "head", {"lack": p["helm"]})
    return augen


# --- Stoffbilder ----------------------------------------------------------------------------------------------------------
def rgb(c):
    return np.array([int(c[i:i + 2], 16) / 255 for i in (0, 2, 4)])


def bild_speichern(name, farbe, hoehe, tiefe=1.0):
    Image.fromarray((farbe.clip(0, 1) * 255).astype(np.uint8)).save(ZIEL + name + ".jpg", quality=90)
    gy, gx = np.gradient(hoehe * tiefe)
    n = np.stack([-gx, gy, np.ones_like(gx)], -1)
    n /= np.linalg.norm(n, axis=-1, keepdims=True)
    Image.fromarray(((n * 0.5 + 0.5) * 255).astype(np.uint8)).save(ZIEL + name + "_n.jpg", quality=92)


def falten(g, keim, stark=1.0):
    r = np.random.default_rng(keim)
    out = np.zeros((g, g), np.float32)
    for (a, b), s in (((10, 5), 5.0), ((26, 12), 2.2), ((60, 40), 0.8)):
        q = np.asarray(Image.fromarray((r.random((a, b)) * 255).astype(np.uint8)).resize((g, g), Image.BICUBIC), np.float32) / 255
        out += (1 - abs(q * 2 - 1)) ** 2 * s
    return out * stark


def stoffe(name, p, keim):
    g = 1024
    y, x = np.mgrid[0:g, 0:g].astype(np.float32) / g
    hoch = 1 - y # 1 m je Bild
    a, b, c = (rgb(q) for q in p["jacke"])
    arm = x > 0.5
    schulter = np.where(arm, hoch > 0.72 + 0.015 * np.sin(x * 40), hoch > 0.735 + 0.06 * np.abs(x / 0.48 - 0.5))
    farbe = np.where(schulter[..., None], b, a)
    linie = np.zeros((g, g), np.float32)
    def naht(maske): # Streifen in Akzentfarbe
        farbe[maske] = c
    naht((abs(hoch - 0.735 - 0.06 * np.abs(x / 0.48 - 0.5)) < 0.006) & ~arm)
    naht(arm & (abs(hoch - 0.72) < 0.006))
    steppe = np.abs(((hoch + 0.004) / 0.085) % 1 - 0.5) # 0,5 an der Naht
    huegel = np.sqrt(np.clip(1 - (steppe * 2) ** 2, 0, 1)) * 16
    tief = steppe > 0.485
    h = huegel + falten(g, keim, 0.8)
    farbe *= (0.80 + 0.20 * np.clip(huegel / 9, 0, 1))[..., None]
    farbe[tief] *= 0.72
    zip_ = ~arm & (x < 0.010)
    farbe[zip_] = np.where((np.floor(hoch[zip_] * 260) % 2)[:, None] > 0, 0.10, 0.03)
    h[zip_] += 5
    farbe[~arm & (abs(x - 0.012) < 0.0025)] = c
    for u0, u1, v0, v1 in ((0.085, 0.155, 0.40, 0.406), (0.05, 0.11, 0.66, 0.665)): # Taschen
        m = ~arm & (x > u0) & (x < u1) & (hoch > v0) & (hoch < v1)
        farbe[m] = 0.05
        h[m] -= 5
    m = ~arm & (x > 0.055) & (x < 0.095) & (hoch > 0.68) & (hoch < 0.70) # kleines Markenzeichen
    farbe[m] = c
    r = np.random.default_rng(keim)
    farbe = farbe * (1 + r.normal(0, 0.015, (g, g)))[..., None]
    if name == "wm_liftwart":
        for k in (0.50, 0.62):
            m = abs(hoch - k) < 0.018
            farbe[m] = 0.93
            farbe[abs(abs(hoch - k) - 0.024) < 0.006] = rgb("e6e800")
    bild_speichern(f"kleid_{name}_j", farbe, gaussian_filter(h, 1.2), 0.55)
    # Hose: Falten, Seitenstreifen, verstärkte Knie und Säume
    q = rgb(p["hose"])
    farbe = np.ones((g, g, 3), np.float32) * q
    h = falten(g, keim + 7, 1.3)
    farbe *= (0.86 + 0.02 * h)[..., None]
    seite = abs(x - 0.5) < 0.012
    farbe[seite] = a if p.get("ski") else q * 0.7
    farbe[(abs(abs(x - 0.5) - 0.017) < 0.002)] *= 0.55
    m = hoch < 0.14
    farbe[m] = farbe[m] * 0.35 + 0.02
    for k in (0.145, 0.44, 0.64):
        m = abs(hoch - k) < 0.0022
        farbe[m] *= 0.55
        h[m] -= 3
    bild_speichern(f"kleid_{name}_h", farbe * (1 + r.normal(0, 0.012, (g, g)))[..., None], gaussian_filter(h, 1.5), 0.8)
    if p.get("muetze"):
        g = 512
        y, x = np.mgrid[0:g, 0:g].astype(np.float32) / g
        hoch = 1 - y
        a, b = (rgb(q) for q in p["muetze"])
        zack = abs((x * 14) % 1 - 0.5) * 2
        muster = ((hoch > 0.40) & (hoch < 0.40 + 0.10 * zack + 0.02)) | (abs(hoch - 0.36) < 0.012) | (abs(hoch - 0.56) < 0.012)
        farbe = np.where(muster[..., None], b, a)
        masche = abs(np.sin(x * np.pi * 90)) * (0.7 + 0.3 * abs(np.sin((hoch * 70 + abs(((x * 90) % 1) - 0.5)) * np.pi)))
        bund = hoch < 0.31
        masche = np.where(bund, abs(np.sin(x * np.pi * 60)) * 1.3, masche)
        bild_speichern(f"kleid_{name}_m", farbe * (0.62 + 0.38 * masche)[..., None], masche * 3.0, 0.8)


# --- Bewegungen -----------------------------------------------------------------------------------------------------------
SOHLE = 0.030 # Dicke der Schuhsohle unter dem Fuß


class Skifahrer(S.Badegast):
    hoehe_fuss = 0.0
    stockachse = {}
    gier = {}


def fuesse(fig, g, neig=(0, 0), gier=(0, 0)):
    """Ski flach in Fahrtrichtung: Fußdrehung hebt die Auswärtsstellung der Vorlage auf."""
    for q, m, n, y in ((".L", 1, neig[0], gier[0]), (".R", -1, neig[1], gier[1])):
        g["foot" + q] = dreh(Y, y) @ dreh(X, n) @ dreh(Y, -fig.gier[q])
        g["toe2-1" + q] = g["foot" + q]


def stoecke(fig, g, links, rechts, hart=55):
    """Dreht Unterarm und Hand so, dass die Stockspitze in die gewünschte Weltrichtung zeigt (x nach außen)."""
    for q, m, ziel in ((".L", 1, links), (".R", -1, rechts)):
        ziel = np.array(ziel, float) * [m, 1, 1]
        ziel /= np.linalg.norm(ziel)
        U = g["lowerarm01" + q]
        d = U @ fig.richtung("lowerarm01" + q)
        w = max(range(-150, 151, 10), key=lambda w: (dreh(d, w) @ U @ fig.stockachse[q]) @ ziel)
        g["lowerarm01" + q] = dreh(d, w * 0.6) @ U # ein Teil der Drehung sitzt im Handgelenk, sonst wringt der Ärmel
        W = dreh(d, w) @ U
        ist = W @ fig.stockachse[q]
        ax = np.cross(ist, ziel)
        s = np.linalg.norm(ax)
        wi = np.degrees(np.arctan2(s, ist @ ziel))
        g["wrist" + q] = (dreh(ax, min(wi, hart)) if s > 1e-6 else np.eye(3)) @ W


def fahrten(fig):
    c = {}
    s2 = lambda t, p=0.0: np.sin(2 * np.pi * (t + p))
    def steh(f):
        def neu(t):
            g = f(t)
            F = fig.stelle(g, {}, 0.0)[2]
            g["hoch"] = -F[..., 1].min() + fig.hoehe_fuss + g.get("hoch", 0.0)
            return g
        return neu
    fertig = lambda n, d, f: clip(fig, n, d, steh(f), fig.ruhe[0][1])

    def haltung(tief, vor, dreh_o, neig, seite, armh, blick=0.0, stock=(0.30, -0.62, -0.72)):
        """Grundstellung: Knie gebeugt, Oberkörper vor, Arme vorn, Stöcke nach hinten."""
        R = dreh(Z, seite * 0.35) @ dreh(X, vor * 0.55)
        o = dreh(Y, dreh_o)
        g = {"root": R, "spine04": o @ dreh(Z, seite * 0.8) @ dreh(X, vor * 0.8), "spine01": o @ dreh(Z, seite) @ dreh(X, vor), "neck03": o @ dreh(Z, seite * 0.4) @ dreh(X, vor * 0.6)}
        g["head"] = dreh(Y, blick) @ dreh(X, 4)
        l, r = tief + neig, tief - neig
        beine(g, np.eye(3), (l, l * 1.62), (r, r * 1.62), (6, 6))
        fuesse(fig, g)
        a = (0.42, -0.60 + armh, 0.52), (-0.02, 0.02 + armh * 0.6, 1.0)
        arme(fig, g, (*a, 0, 0), (*a, 0, 0))
        stoecke(fig, g, stock, stock)
        return g

    def schwung(t): # 0 bis 0,5 Linksschwung, 0,5 bis 1 Rechtsschwung
        k = s2(t)
        g = haltung(40 + 7 * np.cos(4 * np.pi * t + 2.4), 30 + 4 * np.cos(4 * np.pi * t), 20 * np.cos(2 * np.pi * t), 9 * k, 9 * k, 0.05 * np.cos(4 * np.pi * t), 14 * np.cos(2 * np.pi * t))
        for q, m, z in ((".L", 1, max(0.0, s2(t, 0.10)) ** 6), (".R", -1, max(0.0, -s2(t, 0.10)) ** 6)): # Stockeinsatz auf der Innenseite
            if z > 0.02:
                stoecke_q = np.array((0.30, -0.62, -0.72)) * (1 - z) + np.array((0.22, -0.95, 0.22)) * z
                h = dict(g)
                arme(fig, h, ((0.40, -0.55, 0.62), (0.0, -0.10 * z, 1.0), 0, 0), ((0.40, -0.55, 0.62), (0.0, -0.10 * z, 1.0), 0, 0))
                stoecke(fig, h, stoecke_q, stoecke_q)
                for n in ("upperarm01", "lowerarm01", "wrist"):
                    g[n + q] = h[n + q]
        return g
    c["schwung"] = fertig(48, 3.0, schwung)
    c["schuss"] = fertig(40, 2.0, lambda t: haltung(44 + 2 * s2(t * 2 % 1), 42 + s2(t), 0, 1.5 * s2(t), 0, 0.10, 4 * s2(t), (0.12, -0.25, -1.0)))

    def warten(t):
        g = rumpf(dreh(X, 2), ((3 + 0.8 * s2(t * 3 % 1), 0, 0), (4, 5 * s2(t), 0), (4, 8 * s2(t), 0)))
        g["head"] = dreh(Y, 30 * s2(t) + 8 * s2(t * 3 % 1)) @ dreh(X, 2)
        beine(g, np.eye(3), (9 + s2(t), 13 + s2(t)), (9 - s2(t), 13 - s2(t)), (7, 7))
        fuesse(fig, g)
        a = (0.36, -0.86, 0.36), (-0.02, -0.16, 1.0)
        arme(fig, g, (*a, 0, 0), (*a, 0, 0))
        stoecke(fig, g, (0.16, -1.0, 0.10), (0.16, -1.0, 0.10), 80)
        return g
    c["warten"] = fertig(100, 7.0, warten)

    def schieben(t): # Doppelstockschub
        k = takt(t, [(0.0, 0.0), (0.28, 0.15), (0.55, 1.0), (0.80, 0.55)])
        g = rumpf(dreh(X, 6 + 20 * k), ((6 + 8 * k, 0, 0), (8 + 14 * k, 0, 0), (0, 0, 0)))
        g["head"] = dreh(X, 6 + 6 * k)
        beine(g, np.eye(3), (14 + 16 * k, 22 + 22 * k), (14 + 16 * k, 22 + 22 * k), (6, 6))
        fuesse(fig, g)
        o, u = takt(t, [(0.0, ((0.36, -0.35, 0.86), (0.0, 0.10, 1.0))), (0.28, ((0.36, -0.55, 0.75), (0.0, -0.15, 1.0))), (0.55, ((0.34, -0.80, -0.50), (0.05, -0.90, -0.30))), (0.80, ((0.36, -0.75, 0.30), (0.0, -0.20, 1.0)))])
        arme(fig, g, (o, u, 0, 0), (o, u, 0, 0))
        z = takt(t, [(0.0, np.array((0.14, -1.0, -0.30))), (0.28, np.array((0.14, -0.9, -0.62))), (0.55, np.array((0.16, -0.42, -1.0))), (0.80, np.array((0.14, -0.7, -0.8)))])
        stoecke(fig, g, z, z, 70)
        return g
    c["schieben"] = fertig(40, 1.6, schieben)

    def sessel(t):
        g = rumpf(dreh(X, -8), ((-10 + 0.6 * s2(t * 3 % 1), 0, 0), (-6, 4 * s2(t), 0), (0, 0, 0)))
        g["head"] = dreh(Y, 34 * s2(t) + 6 * s2(t * 2 % 1)) @ dreh(X, 4)
        w = 5 * s2(t * 4 % 1)
        beine(g, np.eye(3), (78, 74 + w), (78, 74 - w), (7, 7))
        fuesse(fig, g, (-3, -3))
        a = (0.22, -0.88, 0.42), (-0.24, -0.18, 1.0)
        arme(fig, g, (*a, 0, 0), (*a, 0, 0))
        stoecke(fig, g, (-0.75, -0.22, 0.62), (0.2, -0.35, 0.95), 80)
        return g
    c["sessel"] = clip(fig, 110, 8.0, sessel, 0.0)
    return c


def bauen(name, p, tempo):
    v = M.koerper(p) * 0.1
    nh = int(M.BA["faceVerts"].max()) + 1
    v[:, 1] -= v[:nh][:, 1].min()
    v *= p["hoehe"] / v[:nh][:, 1].max()
    netz, weg = M.Netz(), np.zeros(len(v), bool)
    augen = kleiden(netz, v, name, p, weg)
    lang = p["g"] == "female" 
    teile = [(M.KAT["eyeMesh"], "auge_" + p["auge"]), (f"proxies/eyebrows_{p['braue']}.pack", "braue_" + p["braue"])]
    if p.get("muetze"):
        teile.append(("proxies/eyelashes_eyelashes01.pack", "wimper"))
    fertig = [M.anziehen(netz, d, v * 10, s, None)[0] for d, s in teile]
    for f in fertig:
        f(lambda q, g: q * 0.1)
    if lang:
        def haar(q, g): # unter Helm oder Mütze anliegend, darunter frei
            q = q * 0.1
            m = np.array([0, augen[1] - 0.02, M.gelenk(v, "head")[2] + 0.02])
            t = np.clip((q[:, 1] - augen[1] + 0.05) / 0.06, 0, 1)[:, None]
            return q + (m - q) * t * 0.20
        M.anziehen(netz, f"proxies/hair_{p['haar']}.pack", v * 10, "haar_" + p["haar"] + ("_" + p["haarton"] if "haarton" in p else ""), None)[0](haar)
    fig = Skifahrer(v)
    fig.sohle, fig.haut, fig.nh = 0.0, v[:nh], nh
    G = lambda n, **k: M.gelenk(v, n, **k)
    for q, m in ((".L", 1), (".R", -1)):
        k, z = G("foot" + q), G("toe2-1" + q)
        fig.gier[q] = float(np.degrees(np.arctan2(z[0] - k[0], z[2] - k[2])))
        D = dreh(Y, fig.gier[q])
        knoechel = np.array([k[0], 0, k[2]])
        sohle = knoechel + D @ [0, 0, 0.030] - [0, SOHLE, 0]
        farben = {} if p.get("ski") else {"farbe_schwarz": p.get("schuh_farbe", "polster"), "farbe_weiss": "polster"}
        starr(netz, "schuh", D * [1.02, 1.0, 1.02], sohle, "foot" + q, farben)
        if p.get("ski"):
            fig.hoehe_fuss = 0.046 + SOHLE # Lauffläche, Bindung, Sohle
            starr(netz, "ski", D, sohle - [0, 0.046, 0], "foot" + q)
            hand = G("wrist" + q) - G("lowerarm01" + q)
            hand /= np.linalg.norm(hand)
            vor = Z - hand * hand[2]
            vor /= np.linalg.norm(vor)
            flach = np.cross(hand, vor)
            flach = flach * (-1 if flach[1] > 0 else 1)
            fig.stockachse[q] = -vor # Spitze zeigt zur Kleinfingerseite
            A = np.stack([hand, vor, np.cross(hand, vor)], 1)
            A = A if np.linalg.det(A) > 0 else A * [1, 1, -1]
            starr(netz, "stock", A, G("wrist" + q) + hand * 0.078 + flach * 0.026, "wrist" + q)
    weg |= v[:, 1] < 0.12
    if p.get("ski"):
        clips = fahrten(fig)
    else:
        clips = S.uebernehmen(fig, p["vorbild"], ("gehen", "stehen", "umschauen", "reden", "zuhoeren", "sitzen"), tempo[p["vorbild"]])
        for bilder, *_ in clips.values():
            for b in bilder:
                b[1][0] = b[1][0] + [0, SOHLE, 0]
        def tisch(t): # am Tisch: Unterarme auf der Platte
            s = lambda k: np.sin(2 * np.pi * t * k)
            g = rumpf(dreh(X, 4), ((6 + 0.8 * s(3), 0, 0), (10, 5 * s(1), 0), (4, 0, 0)))
            g["head"] = dreh(Y, 26 * s(1) + 8 * s(2)) @ dreh(X, 4 + 3 * s(3))
            beine(g, np.eye(3), (86, 88), (84, 92), (8, 8))
            fuesse(fig, g)
            z = max(0.0, np.sin(2 * np.pi * (t - 0.15))) ** 8 # Schluck aus der Tasse
            o, u = (0.30, -0.80 + 0.35 * z, 0.52), (-0.30, 0.02 + 1.0 * z, 1.0 - 0.45 * z)
            arme(fig, g, ((0.32, -0.80, 0.50), (-0.45, 0.02, 1.0), 0, 0), (o, u, 0, 0))
            return g
        clips["sitzen_tisch"] = clip(fig, 130, 9.0, tisch, 0.53)
    n0 = M.BM["faceCount"]
    netz.dazu("haut_" + p["haut"], M.finger_locker(v), KURZ, np.full(n0, 4), M.BA["faceVerts"].astype(np.int64), M.BA["faceUVs"].astype(np.int64), M.BA["uvs"].reshape(-1, 2), weg)
    netz.teile = vereint(netz.teile)
    M.glb(ZIEL + name + ".glb", netz, fig, clips, name)
    stoffe(name, p, sum(map(ord, name)))
    print(name, "Dreiecke", sum(len(t[6]) // 3 for t in netz.teile), "Flächen", len(netz.teile), flush=True)
    return {"gehen": clips["gehen"][2] if "gehen" in clips else 0.0, "gehen_handy": 0.0, "frau": p["g"] == "female", "winter": True}


if __name__ == "__main__":
    M.PERSONEN.clear()
    M.PERSONEN.update({n: dict(p, schuh=None) for n, p in LEUTE.items()})
    M.bilder()
    info = json.load(open(ZIEL + "menschen.json"))
    for n, p in LEUTE.items():
        if not NUR or n in NUR:
            neu = bauen(n, p, info)
            info = json.load(open(ZIEL + "menschen.json"))
            info[n] = neu
            json.dump(info, open(ZIEL + "menschen.json", "w"), indent=1)
