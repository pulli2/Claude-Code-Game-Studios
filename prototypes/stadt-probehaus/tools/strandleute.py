#!/usr/bin/env python3
"""Badegäste für den Strand: Körper wie in tools/menschen.py, dazu Badeanzug und Badeshorts, die aus der Körperform geschnitten werden,
und Bewegungen zum Liegen, Sitzen, Schwimmen und Ballspielen. Gehen, Stehen und Reden kommen aus den fertigen Passanten.
Aufruf: python tools/strandleute.py <ara3d-data/assets> <assets/menschen> [name,name]      braucht numpy und Pillow"""
import json, struct, sys
import numpy as np
from PIL import Image

sys.path.insert(0, __file__.rsplit("/", 1)[0])
QUELLE, ZIEL = sys.argv[1], sys.argv[2]
NUR = sys.argv[3].split(",") if len(sys.argv) > 3 else None
sys.argv = [sys.argv[0], QUELLE, ZIEL]
import menschen as M
from menschen import BLEIBT, ELTERN, X, Y, Z, dreh, von_nach

ZIEL += "/"
B = BLEIBT.index
KURZ = M.GEW @ M.KURZ
KURZ = KURZ / np.maximum(KURZ.sum(1, keepdims=True), 1e-6)
L = {"caucasian": 1.0}
# kleid: anzug = Badeanzug, shorts = Badeshorts; muster: Grundfarbe, zweite Farbe, Art; vorbild: Passant mit gleichem Körperbau
LEUTE = {
    "sm_blau": dict(hoehe=1.83, g="male", alter=0.10, muskel=.66, gewicht=.42, groesse=.62, ideal=.6, herkunft=L, haut="young_caucasian_male", auge="blue", haar="short04", braue="eyebrow001", kleid=["shorts"], muster=("1f4f7c", "e9e2d0", "streifen"), vorbild="m_shirt"),
    "sm_rot": dict(hoehe=1.86, g="male", alter=0.14, muskel=.70, gewicht=.44, groesse=.68, ideal=.6, herkunft={"african": .85, "caucasian": .15}, haut="young_african_male", auge="brown", haar="short01", braue="eyebrow002", kleid=["shorts"], muster=("b8402f", "f0d9a8", "blatt"), vorbild="m_blau"),
    "sm_alt": dict(hoehe=1.75, g="male", alter=0.60, muskel=.45, gewicht=.70, groesse=.48, herkunft=L, haut="old_caucasian_male", auge="green", haar="short02", haarton="9a9893", braue="eyebrow001", kleid=["shorts"], muster=("3b5a4a", "c9d6b0", "blatt"), vorbild="m_hemd", hut=True),
    "sm_gelb": dict(hoehe=1.76, g="male", alter=0.12, muskel=.60, gewicht=.46, groesse=.55, ideal=.5, herkunft={"asian": 1.0}, haut="young_asian_male", auge="brown", haar="culturalibre_hair_02", braue="eyebrow002", kleid=["shorts"], muster=("d9a53a", "24474f", "bund"), vorbild="m_pulli"),
    "sf_marine": dict(hoehe=1.71, g="female", alter=0.12, muskel=.56, gewicht=.44, groesse=.55, herkunft=L, haut="young_caucasian_female", auge="green", haar="ponytail01", braue="eyebrow006", kleid=["anzug"], muster=("1d2f4d", "e8e4da", "streifen"), vorbild="f_jeans"),
    "sf_koralle": dict(hoehe=1.74, g="female", alter=0.14, muskel=.56, gewicht=.46, groesse=.6, herkunft={"african": .85, "caucasian": .15}, haut="young_african_female", auge="brown", haar="braid01", braue="eyebrow008", kleid=["anzug"], muster=("d2604a", "d2604a", "uni"), vorbild="f_sport"),
    "sf_gruen": dict(hoehe=1.66, g="female", alter=0.16, muskel=.52, gewicht=.44, groesse=.5, herkunft={"asian": .9, "caucasian": .1}, haut="young_asian_female", auge="brown", haar="toigo_blunt_bob", haarton="1d1613", braue="eyebrow006", kleid=["anzug", "shorts"], muster=("2d6b5e", "efe3c4", "blatt"), vorbild="f_sport"),
    "sf_alt": dict(hoehe=1.65, g="female", alter=0.50, muskel=.42, gewicht=.60, groesse=.42, herkunft=L, haut="middleage_caucasian_female", auge="blue", haar="toigo_inverted_bob", haarton="7a4a2a", braue="eyebrow006", kleid=["anzug"], muster=("23262b", "7d8a96", "bund"), vorbild="f_jeans", hut=True),
}


# --- Badekleidung -------------------------------------------------------------------------------------------------------
def nachbarn():
    f = M.BA["faceVerts"].reshape(-1, 4).astype(np.int64)
    a = np.concatenate([f.ravel(), np.roll(f, -1, 1).ravel()])
    return f, a, np.concatenate([np.roll(f, -1, 1).ravel(), f.ravel()])


FL, KA, KB = nachbarn()


def glaetten(w, mal):
    zahl = np.maximum(np.bincount(KA, minlength=len(w)), 1)
    w = w.astype(float).copy()
    for _ in range(mal):
        if w.ndim == 1:
            w = 0.5 * w + 0.5 * np.bincount(KA, w[KB], minlength=len(w)) / zahl
        else:
            w = 0.5 * w + 0.5 * np.stack([np.bincount(KA, w[KB, k], minlength=len(w)) for k in range(w.shape[1])], 1) / zahl[:, None]
    return w


def normalen(v):
    t = np.concatenate([FL[:, [0, 1, 2]], FL[:, [0, 2, 3]]])
    d = v[t]
    n = np.zeros_like(v)
    fn = np.cross(d[:, 1] - d[:, 0], d[:, 2] - d[:, 0])
    for k in range(3):
        np.add.at(n, t[:, k], fn)
    return n / np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9)


def schnitt(v, art, h, frau):
    """Zugehörigkeit zum Kleidungsstück in m (positiv = bedeckt) und Abstand des Stoffs von der Haut."""
    x, y, z = abs(v[:, 0]), v[:, 1], v[:, 2]
    huefte = M.gelenk(v, "upperleg01.L")
    schulter = M.gelenk(v, "upperarm01.L")
    hals = M.gelenk(v, "neck01")
    arm = KURZ[:, [B(k + s) for k in ("upperarm01", "lowerarm01", "wrist") for s in (".L", ".R")]].sum(1)
    arm = glaetten(arm, 3)
    schritt = huefte[1] - 0.048 * h # Höhe des Schritts
    if art == "shorts":
        bund = huefte[1] + (0.052 if frau else 0.044) * h + 0.010 * np.sin(np.clip(z / 0.1, -1, 1) * -1.2) # hinten etwas höher
        saum = huefte[1] - 0.158 * h
        f = np.minimum(bund - y, y - saum)
        t = np.clip((bund - y) / (bund - saum), 0, 1)
        return np.minimum(f, 0.3 - 1.2 * arm), 0.006 + 0.022 * t ** 0.8
    brust = 0.5 * (schulter[1] + huefte[1]) + 0.150 * h # unterster Punkt des Ausschnitts
    traeger = schulter[0] * 0.52
    vorn = z > M.gelenk(v, "spine01")[2] - 0.01
    aus = np.where(vorn, brust, brust - 0.02 * h) + (np.minimum(x, traeger) / traeger) ** 2.4 * (hals[1] - brust + 0.10 * h)
    f = aus - y
    f = np.minimum(f, schulter[0] * 0.95 - x + np.clip((hals[1] - 0.14 * h) - y, 0, 1) * 1.4) # Armausschnitt
    f = np.minimum(f, (0.45 - arm) * 0.25)
    bein = y - (schritt - 0.050 * h) # kurzes Bein wie beim Schwimmanzug für Sportler
    f = np.minimum(f, hals[1] + 0.02 * h - y)
    return np.minimum(f, bein), np.full(len(v), 0.0042)


def fall(v, mit, oben, unten):
    """Hülle für locker sitzenden Badestoff: überspannt den Rumpf waagerecht und fällt von der weitesten Stelle glatt nach unten.
    Liefert die Punkte auf der Hülle (nur zwischen unten und oben gültig)."""
    from scipy.ndimage import gaussian_filter, maximum_filter
    nw, dy = 72, 0.01
    achse = np.array([0.0, 0.5 * (v[mit][:, 2].min() + v[mit][:, 2].max())])
    q = v[:, [0, 2]] - achse
    winkel, radius = np.arctan2(q[:, 1], q[:, 0]), np.hypot(q[:, 0], q[:, 1])
    zeilen = int((oben - unten) / dy) + 1
    phi = np.arange(nw) * 2 * np.pi / nw
    huelle = np.zeros((zeilen, nw))
    rel = np.cos(phi[:, None] - phi[None])
    for k in range(zeilen):
        nah = mit & (abs(v[:, 1] - unten - k * dy) < 0.016)
        if nah.sum() < 8:
            huelle[k] = huelle[k - 1]
            continue
        stuetz = (radius[nah] * np.cos(phi[:, None] - winkel[nah])).max(1) # Stützfunktion der konvexen Hülle
        huelle[k] = np.where(rel > 0.05, stuetz[None] / np.maximum(rel, 0.05), 9.0).min(1)
    for k in range(zeilen - 2, -1, -1):
        huelle[k] = np.maximum(huelle[k], huelle[k + 1] - 0.22 * dy)
    huelle = gaussian_filter(maximum_filter(huelle, (5, 3), mode=("nearest", "wrap")), (2.5, 2.0), mode=("nearest", "wrap"))
    v = glaetten(v, 14) # die Hülle wird an geglätteten Punkten abgelesen, sonst zeichnet sich das Netz der Haut ab
    q = v[:, [0, 2]] - achse
    winkel, radius = np.arctan2(q[:, 1], q[:, 0]), np.hypot(q[:, 0], q[:, 1])
    y = np.clip((v[:, 1] - unten) / dy, 0, zeilen - 1.001)
    w = (winkel / (2 * np.pi) * nw) % nw
    a, b = y.astype(int), w.astype(int) % nw
    s, t = y - a, w - np.floor(w)
    d = lambda i, j: huelle[i, j % nw]
    weit = (d(a, b) * (1 - s) + d(a + 1, b) * s) * (1 - t) + (d(a, b + 1) * (1 - s) + d(a + 1, b + 1) * s) * t
    v[:, [0, 2]] = achse + q * (np.maximum(weit, radius) / np.maximum(radius, 0.02))[:, None]
    return v


def kleidung(netz, v, art, name, h, frau, hoch, weg):
    f, ab = schnitt(v, art, h, frau)
    f = glaetten(f, 2)
    n = glaetten(normalen(v), 14)
    n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9)
    if art == "shorts":
        p = glaetten(v, 5)
        innen = ((v - p) * n).sum(1)
        p = p + n * glaetten(np.maximum(innen, 0), 3)[:, None]
    else:
        p = v + n * glaetten(np.maximum(((glaetten(v, 40) - v) * n).sum(1), 0), 6)[:, None]
        schulter, huefte = M.gelenk(v, "upperarm01.L"), M.gelenk(v, "upperleg01.L")
        unten, oben = huefte[1] - 0.03 * h, schulter[1] + 0.01
        ziel = fall(v, (f > 0.004) & (np.arange(len(v)) <= M.BA["faceVerts"].max()), oben, unten)
        anteil = np.clip((v[:, 1] - unten) / 0.07, 0, 1) * np.clip((oben - v[:, 1]) / 0.07, 0, 1) * np.clip((schulter[0] * 1.02 - abs(v[:, 0])) / 0.03, 0, 1)
        anteil = glaetten(anteil, 3)[:, None]
        p = p * (1 - anteil) + ziel * anteil
    p = p + n * ab[:, None]
    if art == "shorts": # an der Innenseite der Beine nicht über die Körpermitte
        links = v[:, 0] >= 0
        p[:, 0] = np.where(links, np.maximum(p[:, 0], np.minimum(v[:, 0], 0.004)), np.minimum(p[:, 0], np.maximum(v[:, 0], -0.004)))
    w = KURZ
    ecken, gew, tri, rand, index = [], [], [], [], {}
    def punkt(i, j=None, t=0.0, innen=False):
        k = (i, j, innen) if j is None or i < j else (j, i, innen)
        if k not in index:
            index[k] = len(ecken)
            q = p[i] if j is None else p[i] + (p[j] - p[i]) * t
            if innen: # Saum schlägt nach innen um
                m = n[i] if j is None else n[i] + (n[j] - n[i]) * t
                q = q - m * (0.010 if art == "shorts" else 0.0028)
            ecken.append(q)
            gew.append(w[i] if j is None else w[i] + (w[j] - w[i]) * t)
        return index[k]
    for a, b, c in np.concatenate([FL[:, [0, 1, 2]], FL[:, [0, 2, 3]]]):
        drin = [f[q] > 0 for q in (a, b, c)]
        if not any(drin) or a == b or b == c or a == c:
            continue
        poly, schn = [], []
        for i, j in ((a, b), (b, c), (c, a)):
            if f[i] > 0:
                poly.append((i, None, 0.0))
            if (f[i] > 0) != (f[j] > 0):
                t = f[i] / (f[i] - f[j])
                poly.append((i, j, t))
                schn.append((i, j, t))
        q = [punkt(*e) for e in poly]
        for k in range(1, len(q) - 1):
            tri.append((q[0], q[k], q[k + 1]))
        if len(schn) == 2:
            o = [punkt(*e) for e in schn]
            u = [punkt(*e, True) for e in schn]
            r = [(o[0], u[0], u[1]), (o[0], u[1], o[1])]
            # Reihenfolge wie im Vieleck: Außenkante gegenläufig
            k = q.index(o[0])
            tri += r if q[(k + 1) % len(q)] == o[1] else [(x3, x2, x1) for x1, x2, x3 in r]
    ecken, gew, tri = np.array(ecken), np.array(gew), np.array(tri)
    if art == "shorts":
        u = ecken[:, 0] + 0.8 * ecken[:, 2] * np.sign(ecken[:, 0])
    else: # um den Rumpf herum, vorn und hinten ohne Naht
        u = np.arctan2(ecken[:, 0], abs(ecken[:, 2] - M.gelenk(v, "spine01")[2]) + 0.02) * 0.17
    hoehe = ecken[:, 1] - ecken[:, 1].min()
    uv = np.stack([0.5 + u / 0.95, 0.04 + hoehe / 0.95], 1) # das Bild deckt 0,95 m und wird nicht wiederholt
    netz.dazu("kleid_" + name + ("_s" if art == "shorts" else ""), ecken + [0, hoch, 0], gew, np.full(len(tri), 3), tri.ravel(), tri.ravel(), uv, None, True)
    weg |= f > 0.016


def stoffbild(muster, art, keim):
    """Badestoff 1024 px auf 0,95 m: feines Gewebe, dazu Streifen, Blätter oder ein Bund."""
    r = np.random.default_rng(keim)
    a, b = (np.array([int(c[i:i + 2], 16) / 255 for i in (0, 2, 4)]) for c in muster[:2])
    g = 1024
    y, x = np.mgrid[0:g, 0:g].astype(np.float32)
    m = np.zeros((g, g), np.float32)
    if muster[2] == "streifen":
        m = np.clip((np.abs((y / g * 24) % 1 - 0.5) - 0.32) * 30, 0, 1)
    elif muster[2] == "bund":
        m = np.clip((np.abs((x / g * 6) % 1 - 0.5) - 0.44) * 60, 0, 1)
    elif muster[2] == "blatt": # Palmwedel aus schmalen Blättchen
        for _ in range(46):
            cx, cy, w, s = r.random() * g, r.random() * g, r.random() * 6.283, 60 + r.random() * 45
            dx, dy = (x - cx + g / 2) % g - g / 2, (y - cy + g / 2) % g - g / 2
            u, q = dx * np.cos(w) + dy * np.sin(w), -dx * np.sin(w) + dy * np.cos(w)
            q = q + u * u / s * 0.25
            l = np.clip(1 - (u / s) ** 2, 0, 1)
            zacken = 0.55 + 0.45 * np.cos((u + np.abs(q) * 0.9) * 0.55)
            m = np.maximum(m, np.clip((l * s * 0.42 * zacken - np.abs(q)) * 0.6, 0, 1) * (np.abs(u) < s))
    web = 1 + 0.035 * (np.sin(x * 1.57) * np.sin(y * 1.57)) + r.normal(0, 0.012, (g, g))
    gross = np.asarray(Image.fromarray((r.random((16, 16)) * 255).astype(np.uint8)).resize((g, g), Image.BICUBIC), np.float32) / 255
    c = (a + (b - a) * m[..., None]) * (web * (0.93 + 0.12 * gross))[..., None]
    return Image.fromarray((c.clip(0, 1) * 255).astype(np.uint8))


# --- Haltungen ------------------------------------------------------------------------------------------------------------
class Badegast(M.Figur):
    def welt(s, glob):
        """Weltdrehungen und Orte aller Knochen, die Hüfte in Ruhelage."""
        G, O = [], []
        for i, n in enumerate(BLEIBT):
            e = ELTERN[i]
            G.append(glob[n] if n in glob else (np.eye(3) if e < 0 else G[e]))
            O.append(s.ruhe[0].copy() if e < 0 else O[e] + G[e] @ (s.ruhe[i] - s.ruhe[e]))
        return G, O

    def tief(s, glob, knochen=None):
        """Tiefster Hautpunkt in dieser Haltung, wahlweise nur an bestimmten Knochen."""
        G, O = s.welt(glob)
        p = sum(KURZ[:s.nh, i:i + 1] * ((s.haut - s.ruhe[i]) @ G[i].T + O[i]) for i in range(len(BLEIBT)))
        if knochen:
            p = p[KURZ[:s.nh, [B(k) for k in knochen]].sum(1) > 0.6]
        return p[:, 1].min()


def rumpf(R, wirbel=((0, 0, 0),) * 3):
    g = {"root": R}
    for n, (a, b, c) in zip(("spine04", "spine01", "neck03"), wirbel):
        g[n] = R @ dreh(Y, b) @ dreh(X, a) @ dreh(Z, c)
    return g


def beine(g, R, links, rechts, spreiz=(4, 4), fuss=(20, 20)):
    """links, rechts: Hüftbeugung und Kniebeugung in Grad, gemessen im Körper."""
    for q, m, (h, k), s, f in ((".L", 1, links, spreiz[0], fuss[0]), (".R", -1, rechts, spreiz[1], fuss[1])):
        ein = dreh(Z, (s - 5) * m) @ dreh(Y, 6 * m)
        g["upperleg01" + q] = R @ dreh(Z, (s - 5) * m) @ dreh(X, -h) @ dreh(Y, 6 * m)
        g["lowerleg01" + q] = R @ dreh(Z, (s - 5) * m) @ dreh(X, k - h) @ dreh(Y, 6 * m)
        g["foot" + q] = g["lowerleg01" + q] @ dreh(X, f)
        g["toe2-1" + q] = g["foot" + q]


def arme(fig, g, links, rechts):
    """Je Arm: Richtung Oberarm, Richtung Unterarm (Weltachsen, x nach außen), Drehung oben und unten."""
    for q, a in ((".L", links), (".R", rechts)):
        g["clavicle" + q] = g["spine01"]
        g.update(fig.arm(q, *a))


def misch(a, b, t):
    return tuple(np.asarray(p, float) * (1 - t) + np.asarray(q, float) * t for p, q in zip(a, b))


def takt(t, tab):
    """Weiche Mischung zwischen Schlüsselbildern [(Zeit, Werte)], periodisch."""
    n = len(tab)
    for i in range(n):
        a, b = tab[i][0], tab[(i + 1) % n][0] + (1 if i == n - 1 else 0)
        for u in (t, t + 1):
            if a <= u < b:
                k = (u - a) / (b - a)
                k = k * k * (3 - 2 * k)
                x, y = tab[i][1], tab[(i + 1) % n][1]
                return misch(x, y, k) if isinstance(x, tuple) else x + (y - x) * k
    return tab[0][1]


def clip(fig, n, dauer, haltung, hoch=None, boden=None):
    """haltung(t) -> Weltdrehungen. hoch: feste Hüfthöhe über Null oder None = auf den Boden legen (tiefster Punkt der ersten Haltung)."""
    out = []
    for k in range(n + 1):
        g = haltung(k / n % 1.0)
        if k == 0:
            h0 = -fig.tief(g, boden) if hoch is None else hoch - fig.ruhe[0][1]
        dazu = g.pop("hoch", 0.0)
        out.append(fig.stelle(g, {}, h0 + dazu)[:2])
    return out, dauer, 0.0


def bewegungen(fig, frau):
    c = {}
    s2 = lambda t, p=0.0: np.sin(2 * np.pi * (t + p))

    def ruecken(t):
        a = 0.7 * s2(t * 2 % 1)
        R = dreh(X, -90)
        g = rumpf(R, ((a, 0, 0), (-a, 0, 0), (-4, 10 * s2(t), 0)))
        g["head"] = R @ dreh(Y, 14 * s2(t)) @ dreh(X, 6)
        beine(g, R, (46 + s2(t, .2), 88 + 2 * s2(t, .2)), (2, 4), (3, 6), (-38, 26))
        arme(fig, g, ((0.62, 0.12, -0.70), (-0.72, 0.10, -0.42), 0, 0), ((0.36, -0.06, 1.0), (0.14, 0.02, 1.0), 0, 40))
        return g
    c["liegen_ruecken"] = clip(fig, 120, 8.0, ruecken)

    def liege(t):
        a = 0.6 * s2(t * 2 % 1)
        R = dreh(X, -56)
        g = rumpf(dreh(X, -70), ((0, 0, 0), (0, 0, 0), (0, 0, 0)))
        g["spine04"], g["spine01"] = dreh(X, -60 + a), dreh(X, -53 - a)
        g["neck03"] = dreh(X, -42) @ dreh(Y, 5 * s2(t))
        g["head"] = dreh(Y, 16 * s2(t)) @ dreh(X, -26)
        beine(g, dreh(X, -88), (1, 5), (2, 9), (3, 5), (24, 18))
        arme(fig, g, ((0.32, -0.62, 0.62), (0.02, -0.12, 1.0), 0, 60), ((0.34, -0.60, 0.60), (-0.30, 0.02, 1.0), 0, 50))
        return g
    c["liegen_liege"] = clip(fig, 150, 10.0, liege, None, ("root", "spine05"))

    def bauch(t):
        R = dreh(Y, 180) @ dreh(X, 90)
        g = rumpf(R, ((-14, 0, 0), (-30, 0, 0), (-44, 0, 0)))
        g["root"] = R @ dreh(X, -3)
        g["head"] = dreh(Y, 180 + 10 * s2(t)) @ dreh(X, 18 + 3 * s2(t, .3))
        k = 58 + 34 * s2(t * 2 % 1)
        beine(g, R, (-2, max(6, k)), (-2, 14), (3, 5), (30, 30))
        for q, m in ((".L", 1), (".R", -1)): # Kopf liegt bei -z, die Arme stützen vor der Brust
            g["clavicle" + q] = g["spine01"]
            g.update({n: w for n, w in fig.arm(q, (-0.10, -1.0, -0.22), (0.42, -0.10, -1.0), 0, 0).items()})
        return g
    c["liegen_bauch"] = clip(fig, 120, 7.0, bauch, None, ("root", "upperleg01.L", "upperleg01.R"))

    def sand(t):
        a = 0.8 * s2(t * 2 % 1)
        R = dreh(X, -22)
        g = rumpf(R, ((3 + a, 0, 0), (8 - a, 6 * s2(t), 0), (12, 10 * s2(t), 0)))
        g["head"] = dreh(Y, 26 * s2(t) + 6 * s2(t * 3 % 1)) @ dreh(X, 2)
        beine(g, dreh(X, 0), (124, 112), (112, 84), (9, 12), (-10, -24))
        arme(fig, g, ((0.34, -0.84, -0.46), (0.10, -0.92, -0.38), 0, 60), ((0.34, -0.84, -0.46), (0.10, -0.92, -0.38), 0, 60))
        return g
    c["sitzen_sand"] = clip(fig, 150, 9.0, sand, None, ("root", "upperleg01.L", "upperleg01.R"))

    def brust(t): # Brustschwimmen in Richtung +z, Hüfte 0,16 m unter der Wasserfläche
        hoch = takt(t, [(0.0, 0.0), (0.42, 0.0), (0.62, 1.0), (0.80, 0.2)])
        R = dreh(X, 80 - 10 * hoch)
        g = rumpf(R, ((-4 - 6 * hoch, 0, 0), (-8 - 16 * hoch, 0, 0), (-26 - 14 * hoch, 0, 0)))
        g["head"] = dreh(X, 34 - 26 * hoch)
        h, k, s = takt(t, [(0.0, (4., 6., 3.)), (0.45, (4., 8., 3.)), (0.68, (52., 118., 14.)), (0.80, (34., 70., 40.)), (0.92, (8., 10., 14.))])
        beine(g, R, (h, k), (h, k), (s, s), (30, 30))
        o, u = takt(t, [(0.0, ((0.24, 0.02, 1.0), (0.0, -0.04, 1.0))), (0.30, ((0.26, 0.02, 1.0), (0.05, -0.06, 1.0))), (0.50, ((1.0, -0.22, 0.42), (0.55, -0.62, 0.65))), (0.64, ((0.75, -0.62, 0.10), (-0.60, -0.25, 0.85))), (0.80, ((0.32, -0.30, 0.90), (-0.14, 0.05, 1.0)))])
        arme(fig, g, (o, u, 0, 0), (o, u, 0, 0))
        g["hoch"] = 0.05 * hoch
        return g
    c["schwimmen"] = clip(fig, 60, 2.3, brust, -0.15)

    def kraul(t):
        roll = 34 * s2(t)
        R = dreh(Z, roll) @ dreh(X, 86)
        g = rumpf(R, ((-2, 0, 0), (-3, 0, 0), (-8, 0, 0)))
        atem = max(0.0, s2(t, 0.10)) ** 2
        g["head"] = dreh(Z, roll * 0.3 + 62 * atem) @ dreh(X, 74)
        a, b = 15 * s2(t * 3 % 1), -15 * s2(t * 3 % 1)
        beine(g, dreh(Z, roll * 0.4) @ dreh(X, 88), (a, 9 + 9 * np.cos(6 * np.pi * t)), (b, 9 - 9 * np.cos(6 * np.pi * t)), (3, 3), (36, 36))
        zug = [(0.0, ((0.20, 0.10, 1.0), (0.05, -0.04, 1.0))), (0.22, ((0.30, -0.72, 0.62), (-0.10, -1.0, 0.15))), (0.42, ((0.30, -0.80, -0.62), (0.0, -0.75, -0.65))), (0.56, ((0.42, 0.18, -1.0), (0.10, -0.35, -0.95))),
               (0.74, ((0.72, 0.72, -0.10), (0.10, -0.72, 0.62))), (0.88, ((0.40, 0.52, 0.85), (0.0, -0.25, 1.0)))]
        arme(fig, g, (*takt(t, zug), 0, 0), (*takt((t + 0.5) % 1, zug), 0, 0))
        return g
    c["kraulen"] = clip(fig, 60, 1.7, kraul, -0.10)

    def bereit(t):
        w = 3 * s2(t * 2 % 1)
        g = rumpf(dreh(X, 10), ((4, 0, 0), (6, 4 * s2(t), 0), (2, 0, 0)))
        g["head"] = dreh(Y, 8 * s2(t)) @ dreh(X, -6)
        beine(g, np.eye(3), (28 + w, 46 + 2 * w), (24 + w, 42 + 2 * w), (15, 15), (-18, -18))
        for q, (h, k) in ((".L", (28 + w, 46 + 2 * w)), (".R", (24 + w, 42 + 2 * w))):
            g["foot" + q] = dreh(Y, 14 if q == ".L" else -14)
            g["toe2-1" + q] = g["foot" + q]
        arme(fig, g, ((0.38, -0.72, 0.62), (-0.10, 0.42, 1.0), 0, -30), ((0.38, -0.72, 0.62), (-0.10, 0.42, 1.0), 0, -30))
        g["hoch"] = 0.0
        return g

    def steh(f):
        """Füße auf den Boden: Hüfte je Bild nach der tiefsten Sohle."""
        def neu(t):
            g = f(t)
            F = fig.stelle(g, {}, 0.0)[2]
            g["hoch"] = -F[..., 1].min() + g.get("hoch", 0.0)
            return g
        return neu
    c["ball_bereit"] = clip(fig, 60, 2.4, steh(bereit), fig.ruhe[0][1])

    def schlag(t): # oberes Zuspiel, Ballberührung bei 0,5
        beuge = takt(t, [(0.0, 28.), (0.34, 40.), (0.52, 4.), (0.66, 8.), (0.86, 26.)])
        g = rumpf(dreh(X, 4), ((2, 0, 0), (0, 0, 0), (-4, 0, 0)))
        g["head"] = dreh(X, takt(t, [(0.0, -8.), (0.30, -34.), (0.60, -36.), (0.85, -10.)]))
        beine(g, np.eye(3), (beuge, beuge * 1.7), (beuge * 0.8, beuge * 1.5), (13, 13), (0, 0))
        for q, m in ((".L", 1), (".R", -1)):
            g["foot" + q] = dreh(Y, 12 * m) @ dreh(X, takt(t, [(0.0, 0.), (0.40, 0.), (0.54, 24.), (0.70, 0.)]))
            g["toe2-1" + q] = dreh(Y, 12 * m)
        o, u = takt(t, [(0.0, ((0.38, -0.72, 0.62), (-0.10, 0.42, 1.0))), (0.32, ((0.62, 0.30, 0.72), (-0.42, 0.85, 0.05))), (0.42, ((0.60, 0.36, 0.70), (-0.42, 0.88, 0.02))), (0.54, ((0.24, 0.92, 0.42), (-0.06, 1.0, 0.24))), (0.68, ((0.28, 0.72, 0.62), (0.0, 0.9, 0.5))), (0.88, ((0.38, -0.60, 0.66), (-0.10, 0.42, 1.0)))])
        arme(fig, g, (o, u, 0, -40), (o, u, 0, -40))
        return g
    c["ball_schlag"] = clip(fig, 48, 1.1, steh(schlag), fig.ruhe[0][1])
    return c


# --- Bewegungen fertiger Passanten übernehmen -------------------------------------------------------------------------------
def vorbild(name):
    b = open(ZIEL + name + ".glb", "rb").read()
    n = struct.unpack_from("<I", b, 12)[0]
    j = json.loads(b[20:20 + n])
    daten = b[20 + n + 8:]
    def lies(i):
        a = j["accessors"][i]
        s = j["bufferViews"][a["bufferView"]]
        k = {"SCALAR": 1, "VEC3": 3, "VEC4": 4}[a["type"]]
        return np.frombuffer(daten, "<f4", a["count"] * k, s["byteOffset"]).reshape(-1, k)
    clips = {}
    for a in j["animations"]:
        rot, ort, zeit = {}, None, None
        for c in a["channels"]:
            s = a["samplers"][c["sampler"]]
            zeit = lies(s["input"])
            if c["target"]["path"] == "rotation":
                rot[c["target"]["node"]] = lies(s["output"])
            else:
                ort = lies(s["output"])
        clips[a["name"].removesuffix("-loop")] = (rot, ort, float(zeit[-1, 0]))
    return clips, np.array(j["nodes"][0]["translation"])


def uebernehmen(fig, name, welche, tempo):
    clips, ruhe = vorbild(name)
    m = fig.ruhe[0][1] / (ruhe[1] - 0.012) # die Sohle der Schuhe trägt nicht mit
    out = {}
    for c in welche:
        rot, ort, dauer = clips[c]
        q = [M.matrizen(rot[i]) for i in range(len(BLEIBT))]
        bilder = []
        for k in range(len(ort)):
            R = [q[i][k] for i in range(len(BLEIBT))]
            bilder.append([R, [fig.ruhe[0] + (ort[k] - ruhe) * m]])
        out[c] = (bilder, dauer, tempo.get(c, 0.0) * m)
        G = lambda R: {n: None for n in ()}
        # Fersen auf den Boden: tiefster Fußpunkt über den ganzen Ablauf
        tief = []
        for R, O in bilder[::4]:
            W = []
            P = []
            for i in range(len(BLEIBT)):
                e = ELTERN[i]
                W.append(R[i] if e < 0 else W[e] @ R[i])
                P.append(O[0] if e < 0 else P[e] + W[e] @ (fig.ruhe[i] - fig.ruhe[e]))
            for s in (".L", ".R"):
                f, z = B("foot" + s), B("toe2-1" + s)
                tief.append(min((P[f] + W[f] @ ([fig.ruhe[f][0], 0, fig.ruhe[f][2] - 0.045] - fig.ruhe[f]))[1], (P[f] + W[f] @ ([fig.ruhe[z][0], 0, fig.ruhe[z][2]] - fig.ruhe[f]))[1]))
        t = np.percentile(tief, 12)
        for b in bilder:
            b[1][0] = b[1][0] - [0, t, 0]
    return out


def bauen(name, p, tempo):
    v = M.koerper(p) * 0.1
    nh = int(M.BA["faceVerts"].max()) + 1
    v[:, 1] -= v[:nh][:, 1].min()
    v *= p["hoehe"] / v[:nh][:, 1].max()
    frau = p["g"] == "female"
    netz = M.Netz()
    weg = np.zeros(len(v), bool)
    teile = [(M.KAT["eyeMesh"], "auge_" + p["auge"]), ("proxies/eyelashes_eyelashes01.pack", "wimper"), (f"proxies/eyebrows_{p['braue']}.pack", "braue_" + p["braue"]),
        (f"proxies/hair_{p['haar']}.pack", "haar_" + p["haar"] + ("_" + p["haarton"] if "haarton" in p else ""))]
    if p.get("hut"):
        teile.append(("proxies/hat_fedora01.pack", "kleid_strohhut"))
    fertig = [M.anziehen(netz, d, v * 10, s, None)[0] for d, s in teile]
    for art in p["kleid"]:
        kleidung(netz, v, art, name, p["hoehe"], frau, 0.0, weg)
    v2 = M.finger_locker(v)
    fig = Badegast(v)
    fig.sohle = 0.0
    fig.haut, fig.nh = v[:nh], nh
    n0 = M.BM["faceCount"]
    netz.dazu("haut_" + p["haut"], v2, KURZ, np.full(n0, 4), M.BA["faceVerts"].astype(np.int64), M.BA["faceUVs"].astype(np.int64), M.BA["uvs"].reshape(-1, 2), weg)
    krempe = [0.0]
    def hut(q, g): # etwas größer, damit er auf dem Haar sitzt
        q = q * 0.1
        m = np.array([q[:, 0].mean(), q[:, 1].min(), q[:, 2].mean()])
        krempe[0] = m[1] + 0.02
        return m + (q - m) * [1.09, 1.06, 1.09]
    def haar(q, g): # unter dem Hut anliegend
        q = q * 0.1
        m = np.median(q, 0)
        t = np.clip((q[:, 1] - krempe[0]) / 0.03, 0, 1)[:, None]
        return q + (np.array([m[0], krempe[0], v[:nh][v[:nh][:, 1] > krempe[0]][:, 2].mean()]) - q) * t * 0.09
    if p.get("hut"):
        fertig.pop()(hut)
        fertig.pop()(haar)
    for f in fertig:
        f(lambda q, g: q * 0.1)
    clips = bewegungen(fig, frau)
    clips.update(uebernehmen(fig, p["vorbild"], ("gehen", "stehen", "umschauen", "reden", "zuhoeren"), tempo[p["vorbild"]]))
    M.glb(ZIEL + name + ".glb", netz, fig, clips, name)
    keim = sum(map(ord, name))
    stoffbild(p["muster"] if "shorts" not in p["kleid"] or len(p["kleid"]) == 1 else (p["muster"][0], p["muster"][0], "uni"), "anzug", keim).save(ZIEL + f"kleid_{name}.jpg", quality=92)
    if "shorts" in p["kleid"]:
        stoffbild(p["muster"], "shorts", keim).save(ZIEL + f"kleid_{name}_s.jpg", quality=92)
    print(name, "Dreiecke", sum(len(t[6]) // 3 for t in netz.teile), "Tempo %.2f" % clips["gehen"][2])
    return {"gehen": clips["gehen"][2], "gehen_handy": clips["gehen"][2] * 0.85, "frau": frau, "strand": True}


def strohhut():
    b = np.asarray(Image.open(QUELLE + "/textures/outfit_fedora01.jpg").convert("L"), np.float32)
    rel = (b / max(np.median(b), 1.0)).clip(0.45, 1.5)
    y, x = np.mgrid[0:b.shape[0], 0:b.shape[1]]
    geflecht = 1 + 0.10 * np.sin(x * 0.9) * np.sin(y * 0.9) + 0.05 * np.sin((x + y) * 0.23)
    c = np.array([0.80, 0.66, 0.42]) * (rel * geflecht)[..., None]
    Image.fromarray((c.clip(0, 1) * 255).astype(np.uint8)).save(ZIEL + "kleid_strohhut.jpg", quality=92)


if __name__ == "__main__":
    strohhut()
    alle = M.PERSONEN
    alle.clear()
    alle.update({n: dict(p, schuh=None) for n, p in LEUTE.items()})
    M.bilder()
    info = json.load(open(ZIEL + "menschen.json"))
    for n, p in LEUTE.items():
        if not NUR or n in NUR:
            info[n] = bauen(n, p, info)
    json.dump(info, open(ZIEL + "menschen.json", "w"), indent=1)
