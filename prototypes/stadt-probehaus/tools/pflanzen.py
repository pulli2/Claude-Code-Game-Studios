"""Bäume und Sträucher der Stadt: erzeugt Netze (glb, drei Detailstufen) und Texturen.

Äste wachsen per Raumbesiedlung (space colonization) in eine Kronenform hinein, Astdicken folgen dem Rohrmodell,
an den dünnen Enden sitzen Zweige mit einzelnen, fotografierten Blättern (ambientCG, CC0). Rinde: Poly Haven, CC0.
  LOD0  jedes Blatt ein eigenes, gebogenes Netz   LOD1  ein Zweigbild je Zweig   LOD2  wenige große Zweigbilder
Eckpunktfarben: R Umgebungsverdeckung, G Farbton je Blatt, B Windstärke, A Phase.

Aufruf: python pflanzen.py <ordner mit LeafSets und Rinden> <zielordner> [name ...]
"""
import json
import math
import os
import struct
import sys

import numpy as np
from PIL import Image
from scipy import ndimage
from scipy.spatial import cKDTree

UP = np.array([0.0, 0.0, 1.0])

# Blattsätze: Quelle, Nummern unbrauchbarer Blätter (nach Fläche sortiert), Farbfaktor, Blattlänge mit Stiel in m,
# Blätter je Zweig, Zweiglänge, gegenständig?, Hängen der Blätter
LAUB = {
    "linde": dict(set="004", skip=[], tint=(1.10, 1.10, 1.40), size=0.125, n=9, twig=0.36, opposite=False, droop=0.55),
    "ahorn": dict(set="010", skip=[], tint=(0.62, 0.72, 0.86), size=0.150, n=8, twig=0.34, opposite=True, droop=0.45),
    "buche": dict(set="024", skip=[], tint=(0.60, 0.68, 0.72), size=0.105, n=11, twig=0.38, opposite=False, droop=0.25),
    "hasel": dict(set="009", skip=[], tint=(0.52, 0.66, 0.78), size=0.105, n=8, twig=0.32, opposite=False, droop=0.35),
    "hartriegel": dict(set="018", skip=[], tint=(0.36, 0.50, 0.46), size=0.085, n=10, twig=0.28, opposite=True, droop=0.30),
    "lorbeer": dict(set="022", skip=[], tint=(0.52, 0.62, 0.50), size=0.115, n=10, twig=0.26, opposite=False, droop=-0.25),
    "buchs": dict(set="002", skip=[], tint=(0.55, 0.72, 0.56), size=0.070, n=1, twig=0.05, opposite=False, droop=-0.3),
    "hainbuche": dict(set="014", skip=[], tint=(0.50, 0.64, 0.60), size=0.075, n=8, twig=0.20, opposite=False, droop=0.2),
}

# Baumarten: Höhe, Kronenansatz, Kronenradius, Stammradius, Profil (Höhe 0..1 -> Radius 0..1), Punkte, Zweige
PFLANZEN = {
    "linde_strasse_a": dict(laub="linde", rinde="bark_brown_02", h=9.4, base=2.9, r=2.55, stamm=0.150, form="ei", punkte=1700, zweige=4300, seed=11),
    "linde_strasse_b": dict(laub="linde", rinde="bark_brown_02", h=8.6, base=2.8, r=2.45, stamm=0.135, form="ei", punkte=1600, zweige=3900, seed=29),
    "ahorn_strasse_a": dict(laub="ahorn", rinde="bark_brown_01", h=9.8, base=3.0, r=2.65, stamm=0.155, form="rund", punkte=1700, zweige=3900, seed=5),
    "ahorn_strasse_b": dict(laub="ahorn", rinde="bark_brown_01", h=8.9, base=2.9, r=2.5, stamm=0.140, form="rund", punkte=1600, zweige=3600, seed=41),
    "buche_park_a": dict(laub="buche", rinde="sakura_bark", h=11.5, base=1.9, r=4.1, stamm=0.23, form="breit", punkte=3000, zweige=8200, seed=3),
    "hasel": dict(laub="hasel", rinde="bark_brown_01", h=2.7, base=0.25, r=1.35, stamm=0.022, form="strauch", punkte=900, zweige=1500, seed=7, triebe=9),
    "hartriegel": dict(laub="hartriegel", rinde="sakura_bark", h=1.8, base=0.12, r=1.05, stamm=0.014, form="strauch", punkte=800, zweige=850, seed=8, triebe=11),
    "lorbeer": dict(laub="lorbeer", rinde="bark_brown_01", h=1.55, base=0.05, r=0.85, stamm=0.016, form="dicht", punkte=800, zweige=850, seed=9, triebe=9),
    "buchskugel": dict(laub="buchs", form="kugel", r=0.42, seed=10),
    "hecke": dict(laub="hainbuche", form="hecke", mass=(1.0, 0.6, 1.2), seed=12), # endlos aneinanderzureihen
    "hecke_frei": dict(laub="hainbuche", form="hecke", mass=(2.0, 0.6, 1.2), seed=13, enden=True),
}


def unit(v):
    return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-9)


# --- Texturen ---------------------------------------------------------------------------------------
def load_map(src, kind):
    folder = [d for d in (os.path.join(src, "leaf2k", kind[0]),) if os.path.isdir(d)][0]
    name = [f for f in os.listdir(folder) if f.endswith("_%s.jpg" % kind[1])][0]
    return Image.open(os.path.join(folder, name))


def bleed(rgb, mask):
    """Zieht Randfarben nach außen, damit an den Kanten kein Hintergrund durchscheint."""
    idx = ndimage.distance_transform_edt(~mask, return_distances=False, return_indices=True)
    return rgb[idx[0], idx[1]]


def leaf_atlas(src, dst, kind):
    """Farbe mit Alpha und Normalen speichern; liefert je Blatt Rechteck (u0, v0, u1, v1), Stielfuß und Seitenverhältnis."""
    o = LAUB[kind]
    rgb = np.asarray(load_map(src, (o["set"], "Color")).convert("RGB"))
    mask = np.asarray(load_map(src, (o["set"], "Opacity")).convert("L"))
    nor = np.asarray(load_map(src, (o["set"], "NormalGL")).convert("RGB"))
    solid = mask > 110
    lab, n = ndimage.label(ndimage.binary_dilation(solid, iterations=3))
    boxes = ndimage.find_objects(lab)
    area = ndimage.sum_labels(solid, lab, np.arange(1, n + 1))
    keep = [i for i in np.argsort(-area) if area[i] > 0.2 * area.max()]
    keep = [i for k, i in enumerate(keep) if k not in o["skip"]]
    good = np.isin(lab, np.array(keep) + 1)
    color = np.clip(bleed(rgb, ndimage.binary_erosion(mask > 235, iterations=5) & good).astype(np.float32) * np.array(o["tint"], np.float32), 0, 255).astype(np.uint8)
    alpha = np.where(good, mask, 0).astype(np.uint8)
    leaves = Image.fromarray(np.dstack([color, alpha]), "RGBA")
    leaves.save(os.path.join(dst, "laub_%s.png" % kind))
    Image.fromarray(np.where((ndimage.binary_erosion(solid, iterations=5) & good)[..., None], nor, np.uint8([128, 128, 255]))).save(os.path.join(dst, "laub_%s_n.png" % kind))
    H, W = solid.shape
    out = []
    for i in keep:
        ys, xs = boxes[i]
        foot = np.nonzero(lab[ys.stop - 14:ys.stop - 3, xs] == i + 1)[1]
        out.append(dict(uv=(xs.start / W, ys.start / H, xs.stop / W, ys.stop / H), foot=float(foot.mean()) / (xs.stop - xs.start),
                        aspect=(xs.stop - xs.start) / (ys.stop - ys.start), img=leaves.crop((xs.start, ys.start, xs.stop, ys.stop))))
    big = max(q["uv"][3] - q["uv"][1] for q in out)
    for q in out:
        q["rel"] = (q["uv"][3] - q["uv"][1]) / big
    return out


# --- Zweig ------------------------------------------------------------------------------------------
def twig_leaves(kind, leaves, r):
    """Blätter eines Zweiges in Zweigkoordinaten: x seitlich, y zum Zweigende, z Oberseite. Je Blatt: Fuß, Richtung, Normale, Größe, Bild."""
    o = LAUB[kind]
    n = o["n"]
    out = []
    for i in range(n):
        t = (i // 2 * 2 + 1.5) / (n + 1) if o["opposite"] else (i + 1.0) / n
        side = 1 if i % 2 else -1
        end = i >= n - 1
        a = r.normal(0, 0.22) if end else side * (math.radians(62 - 24 * t) + r.normal(0, 0.16))
        d = np.array([math.sin(a), math.cos(a), -o["droop"] * r.uniform(0.35, 1.25)])
        nor = np.array([-math.sin(a) * 0.1 + r.normal(0, 0.28), r.normal(0.1, 0.28), 1.0])
        s = o["size"] * r.uniform(0.72, 1.08) * (0.80 if end else 1.0) * (0.75 + 0.45 * math.sin(math.pi * min(t, 0.95)))
        out.append((np.array([0.0, t * o["twig"], 0.0]), d, nor, s, r.integers(len(leaves))))
    return out


def twig_cards(dst, kind, leaves, r):
    """Vier Zweigbilder von oben für die fernen Detailstufen (2 x 2 auf 2048 px). Bildbreite = Kartengröße."""
    o = LAUB[kind]
    span = o["twig"] + 1.25 * o["size"]
    px = 1024
    sheet = Image.new("RGBA", (2 * px, 2 * px), (0, 0, 0, 0))
    for c in range(4):
        card = Image.new("RGBA", (px, px), (0, 0, 0, 0))
        k = px / span
        parts = twig_leaves(kind, leaves, r) + (twig_leaves(kind, leaves, r) if o["n"] > 1 else [])
        for p, d, nor, s, i in sorted(parts, key=lambda q: q[1][2]):
            q = leaves[i]
            h = s * q["rel"] * k * (0.72 + 0.28 * math.hypot(d[0], d[1]) / np.linalg.norm(d))
            w = s * q["rel"] * k * q["aspect"] * r.uniform(0.75, 1.0)
            fx, fy = px / 2 + p[0] * k, px - 4 - p[1] * k
            a = math.atan2(d[0], d[1])
            # Zielpunkt -> Quellpunkt; Fuß des Blattes liegt bei (foot*b, H)
            B, H = q["img"].size
            ca, sa = math.cos(a), math.sin(a)
            m = (B / w * ca, B / w * sa, q["foot"] * B - B / w * (ca * fx + sa * fy),
                 -H / h * sa, H / h * ca, H - H / h * (-sa * fx + ca * fy))
            leaf = q["img"].transform((px, px), Image.AFFINE, m, Image.BICUBIC)
            tone = r.uniform(0.78, 1.08)
            leaf = Image.merge("RGBA", [b.point(lambda x: min(255, int(x * tone))) for b in leaf.split()[:3]] + [leaf.split()[3]])
            card.alpha_composite(leaf)
        sheet.paste(card, (c % 2 * px, c // 2 * px))
    a = np.array(sheet)
    a[..., :3] = bleed(a[..., :3], a[..., 3] > 128)
    Image.fromarray(a, "RGBA").save(os.path.join(dst, "zweig_%s.png" % kind))
    return span


# --- Astwerk ----------------------------------------------------------------------------------------
def profile(form, t):
    """Kronenradius (0..1) über der relativen Kronenhöhe."""
    t = np.clip(t, 0, 1)
    if form == "ei":
        return np.sin(np.pi * (0.04 + 0.93 * t ** 0.88)) ** 0.44
    if form == "rund":
        return np.sin(np.pi * t ** 0.78) ** 0.52
    if form == "breit":
        return np.sin(np.pi * (0.05 + 0.92 * t ** 0.80)) ** 0.46
    if form == "dicht":
        return np.minimum(1.0, 1.25 * np.sqrt(np.maximum(0, 1 - t ** 2.4))) * (0.72 + 0.28 * np.minimum(1, t * 3))
    return (0.42 + 0.58 * np.sin(np.pi * np.minimum(1, 0.12 + t * 0.78)) ** 0.9) * np.sqrt(np.maximum(0, 1 - t ** 4))


def lobes(r):
    """Unregelmäßiger Umriss: ein paar Wellen über Winkel und Höhe."""
    w = [(r.integers(2, 5), r.uniform(0.5, 2.6), r.uniform(0, 6.28), r.uniform(0.05, 0.11)) for _ in range(5)]
    return lambda a, t: 1.0 + sum(k * np.sin(m * a + f * t * 5 + p) for m, f, p, k in w)


def skeleton(o, r):
    """Raumbesiedlung: Knoten wachsen auf freie Punkte im Kronenraum zu. Liefert Lage und Elternknoten."""
    span = o["h"] - o["base"]
    bump = lobes(r)
    big = o["r"] / 2.5
    step = 0.17 * big ** 0.6 if "triebe" not in o else 0.075 * o["r"] ** 0.5
    pts = []
    while len(pts) < o["punkte"]:
        t, a, q = r.random(), r.uniform(0, 2 * math.pi), r.random() ** 0.36
        lim = profile(o["form"], t) * bump(a, t)
        if r.random() < profile(o["form"], t) ** 2 and 0 < lim:
            q *= o["r"] * lim
            pts.append([q * math.cos(a), q * math.sin(a), o["base"] + t * span * (0.97 + 0.03 * math.sin(3 * a))])
    pts = np.array(pts)
    pos, par = [], []
    if "triebe" in o:
        for i in range(o["triebe"]):
            a = i * 2.4 + r.uniform(-0.3, 0.3)
            q = 0.05 + 0.13 * o["r"] * math.sqrt((i + 0.5) / o["triebe"])
            lean = r.uniform(0.15, 0.75) * (i + 1) / o["triebe"]
            p = np.array([q * math.cos(a), q * math.sin(a), -0.06])
            last = -1
            for k in range(int(0.30 * o["h"] / step)):
                pos.append(p.copy())
                par.append(last)
                last = len(pos) - 1
                p = p + step * unit(np.array([math.cos(a) * lean, math.sin(a) * lean, 1.0]) + r.normal(0, 0.10, 3))
    else:
        p, d = np.array([0.0, 0.0, -0.12]), UP.copy()
        top = o["base"] + span * 0.72
        while p[2] < top:
            pos.append(p.copy())
            par.append(len(pos) - 2)
            wob = 0.02 if p[2] < o["base"] else 0.13
            d = unit(d + r.normal(0, wob, 3) * [1, 1, 0] + (UP * 0.12) - np.array([p[0], p[1], 0]) * 0.05)
            p = p + d * step
    pos, par = [np.array(q) for q in pos], list(par)
    reach, kill = 7.0 * step, 1.9 * step
    first = 0 if "triebe" in o else int(np.searchsorted([q[2] for q in pos], o["base"] - 0.15))
    for it in range(260):
        if not len(pts):
            break
        tree = cKDTree(np.array(pos[first:]))
        dist, near = tree.query(pts)
        hit = dist < (reach if it > 25 else 40 * step)
        if not hit.any():
            break
        P = np.array(pos)
        near = near + first
        pull = np.zeros((len(pos), 3))
        np.add.at(pull, near[hit], unit(pts[hit] - P[near[hit]]))
        grow = np.nonzero(np.linalg.norm(pull, axis=1) > 1e-6)[0]
        new = 0
        for i in grow:
            back = unit(P[i] - P[par[i]]) if par[i] >= 0 else UP
            d = unit(unit(pull[i]) + 0.35 * back + 0.10 * UP + r.normal(0, 0.12, 3))
            q = P[i] + d * step
            if tree.query(q)[0] > 0.45 * step:
                pos.append(q)
                par.append(int(i))
                new += 1
        if not new:
            break
        pts = pts[cKDTree(np.array(pos)).query(pts)[0] > kill]
    P, par = np.array(pos), np.array(par)
    kids = np.bincount(par[par >= 0], minlength=len(P))
    for _ in range(3): # glätten
        Q = P.copy()
        mean = np.zeros_like(P)
        np.add.at(mean, par[par >= 0], P[par >= 0])
        ok = (par >= 0) & (kids > 0)
        ok[:max(first, 2)] = False
        Q[ok] = 0.5 * P[ok] + 0.25 * P[par[ok]] + 0.25 * mean[ok] / kids[ok][:, None]
        P = Q
    return P, par, step


def thickness(P, par, o):
    n = len(P)
    kids = np.bincount(par[par >= 0], minlength=n)
    tips = (kids == 0).astype(float)
    for i in range(n - 1, 0, -1):
        if par[i] >= 0:
            tips[par[i]] += tips[i]
    thin = 0.0055 if "triebe" not in o else 0.0030
    roots = np.nonzero(par < 0)[0]
    e = math.log(max(tips[roots].max(), 3)) / math.log(o["stamm"] / thin)
    rad = thin * tips ** (1.0 / e)
    # entlang des Astes gleichmäßig verjüngen statt Stufen an jeder Gabel
    for _ in range(4):
        s = rad.copy()
        ok = par >= 0
        s[ok] = np.minimum(0.6 * rad[ok] + 0.4 * rad[par[ok]] * 0.98, rad[par[ok]])
        rad = np.where(tips > 1, s, rad)
    return rad, tips


def chains(par, rad):
    n = len(par)
    kids = [[] for _ in range(n)]
    for i, p in enumerate(par):
        if p >= 0:
            kids[p].append(i)
    todo = [(int(i), -1) for i in np.nonzero(par < 0)[0]]
    out = []
    while todo:
        i, start = todo.pop()
        c = [start] if start >= 0 else []
        while True:
            c.append(i)
            k = sorted(kids[i], key=lambda q: -rad[q])
            todo += [(q, i) for q in k[1:]]
            if not k:
                break
            i = k[0]
        out.append((c, start >= 0))
    return out


class Netz:
    def __init__(self):
        self.v, self.n, self.uv, self.c, self.i, self.count = [], [], [], [], [], 0

    def add(self, v, n, uv, c, i):
        self.v.append(v); self.n.append(n); self.uv.append(uv); self.c.append(c)
        self.i.append(np.asarray(i).reshape(-1, 3) + self.count)
        self.count += len(v)

    def arrays(self):
        return [np.concatenate(q) for q in (self.v, self.n, self.uv, self.c)] + [np.concatenate(self.i).ravel()]


def bark(net, P, rad, par, lod, o, height):
    """Rindenrohre entlang der Astketten, mit Wurzelanlauf am Stamm."""
    tree = "triebe" not in o
    limit = [0.0, 0.0, 0.016][lod] if tree else [0.0, 0.0, 0.006][lod]
    for c, branch in chains(par, rad):
        p, q = P[c].copy(), rad[c].copy()
        if branch:
            q[0] = min(q[0], q[1] * 1.35)
        if q[min(1, len(q) - 1)] < limit or len(c) < 2:
            continue
        if lod:
            pick = np.unique(np.r_[np.arange(0, len(c), 2 if lod == 1 else 4), len(c) - 1])
            p, q = p[pick], q[pick]
        trunk = tree and not branch
        if trunk: # Wurzelanlauf braucht dichte Ringe
            z = np.r_[[-0.12, 0.0, 0.06, 0.13, 0.22, 0.34, 0.5], p[p[:, 2] > 0.62][:, 2]] if lod == 0 else np.r_[[-0.12, 0.0, 0.1, 0.3], p[p[:, 2] > 0.5][:, 2]]
            q = np.interp(z, p[:, 2], q)
            p = np.c_[np.interp(z, p[:, 2], p[:, 0]), np.interp(z, p[:, 2], p[:, 1]), z]
        big = q.max()
        sides = [20 if big > 0.07 else 10 if big > 0.03 else 6 if big > 0.012 else 4, 8 if big > 0.07 else 5 if big > 0.03 else 3, 6 if big > 0.07 else 3][lod]
        t = unit(np.gradient(p, axis=0))
        ref = np.array([1.0, 0, 0]) if abs(t[0][0]) < 0.9 else np.array([0, 1.0, 0])
        frames = []
        for d in t: # verdrehungsarm mitgeführt
            ref = unit(ref - d * (ref @ d))
            frames.append((ref, np.cross(d, ref)))
        a = np.linspace(0, 2 * math.pi, sides + 1)
        A, B = np.array([f[0] for f in frames]), np.array([f[1] for f in frames])
        dirs = np.cos(a)[None, :, None] * A[:, None] + np.sin(a)[None, :, None] * B[:, None]
        R = np.repeat(q[:, None], sides + 1, 1)
        if trunk:
            flare = np.exp(-np.maximum(p[:, 2], 0) / 0.16)[:, None]
            R = R * (1 + flare * (0.55 + 0.30 * np.sin(5 * a + 1.0) + 0.16 * np.sin(3 * a + 2.0)))
            R = R * (1 + 0.035 * np.sin(3 * a + p[:, 2:3] * 0.9) + 0.02 * np.sin(5 * a - p[:, 2:3] * 1.7))
        v = p[:, None] + dirs * R[..., None]
        reps = max(1, round(2 * math.pi * big / 0.9))
        length = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]
        tile = max(2 * math.pi * big / reps, 0.22)
        uv = np.dstack([np.broadcast_to(a / (2 * math.pi) * reps, R.shape), np.repeat((-length / tile)[:, None], sides + 1, 1)])
        # Netznormalen aus der Fläche
        du = np.roll(v[:, :-1], -1, 1) - np.roll(v[:, :-1], 1, 1)
        nor = unit(np.cross(du, np.gradient(v[:, :-1], axis=0)))
        nor = np.concatenate([nor, nor[:, :1]], 1)
        col = np.zeros((len(p), sides + 1, 4))
        inner = np.clip(np.hypot(p[:, 0], p[:, 1]) / o["r"], 0, 1)
        col[..., 0] = np.where(p[:, 2] < o["base"], 0.95, 0.42 + 0.5 * inner)[:, None]
        if trunk:
            col[..., 0] *= np.clip(0.55 + p[:, 2:3] * 1.8, 0, 1)
        col[..., 2] = np.clip((p[:, 2:3] / height) ** 2 * 0.35 + (1 - np.minimum(1, q[:, None] / 0.03)) * 0.12, 0, 1)
        k, m = np.meshgrid(np.arange(len(p) - 1), np.arange(sides), indexing="ij")
        i0 = (k * (sides + 1) + m).ravel()
        s = sides + 1
        net.add(v.reshape(-1, 3), nor.reshape(-1, 3), uv.reshape(-1, 2), col.reshape(-1, 4), np.c_[i0, i0 + 1, i0 + s, i0 + 1, i0 + s + 1, i0 + s])


# --- Laub -------------------------------------------------------------------------------------------
def quads(net, foot, d, nor, size, rects, offs, aspect, shade, colour, bend, fold):
    """Blätter oder Zweigkarten: je 3 Reihen x 2 Ecken (gebogen) oder 2 Reihen x 3 Ecken (gefaltet). Alles vektoriell."""
    d = unit(d)
    nor = unit(nor - d * np.sum(nor * d, 1, keepdims=True))
    x = np.cross(d, nor)
    h, w = size[:, None], (size * aspect)[:, None]
    for sel, rows, cols in ((~fold, (0, 0.5, 1), (0, 1)), (fold, (0, 1), (0, None, 1))):
        if not sel.any():
            continue
        V, U = [], []
        off, rc = offs[sel][:, None], rects[sel]
        for t in rows:
            for u in cols:
                f = off if u is None else np.full_like(off, u)
                lift = -bend[sel][:, None] * t * t * h[sel]
                if len(cols) == 3:
                    lift = lift * 0.5 + np.abs(f - off) * w[sel] * 0.32
                V.append(foot[sel] + x[sel] * (f - off) * w[sel] + d[sel] * t * h[sel] + nor[sel] * lift)
                U.append(np.c_[rc[:, 0] + (rc[:, 2] - rc[:, 0]) * f[:, 0], rc[:, 3] + (rc[:, 1] - rc[:, 3]) * t])
        n = int(sel.sum())
        V, U = np.stack(V, 1), np.stack(U, 1)
        tri = [0, 1, 2, 1, 3, 2, 2, 3, 4, 3, 5, 4] if len(cols) == 2 else [0, 1, 3, 1, 4, 3, 1, 2, 4, 2, 5, 4]
        net.add(V.reshape(-1, 3), np.repeat(shade[sel], 6, 0), U.reshape(-1, 2), np.repeat(colour[sel], 6, 0),
                (np.arange(n)[:, None] * 6 + np.array(tri)).reshape(-1, 3))


def occlusion(at, leaf_area):
    """Wie viel Himmel ein Blatt sieht: Laubdichte in einem Raster, Strahlen nach oben und zur Seite."""
    g = max(0.10, float(np.ptp(at, axis=0).max()) / 40)
    lo = at.min(0) - 2 * g
    shape = tuple(((at.max(0) - lo) / g + 3).astype(int))
    dens = np.zeros(shape)
    np.add.at(dens, tuple(((at - lo) / g).astype(int).T), leaf_area)
    dens = ndimage.gaussian_filter(dens / g ** 3, 0.7)
    total = np.zeros(len(at))
    rays = [(0, 0, 1.0)] + [(math.cos(a), math.sin(a), z) for z in (0.9, 0.15) for a in np.arange(6) * math.pi / 3 + z]
    weight = [1.5] + [1.0] * 6 + [0.6] * 6
    for ray, w in zip(rays, weight):
        ray = unit(np.array(ray))
        depth = np.zeros(len(at))
        for k in range(1, 14):
            q = ((at + ray * g * k - lo) / g).astype(int)
            ok = np.all((q >= 0) & (q < shape), 1)
            depth[ok] += dens[tuple(q[ok].T)] * g
        total += w * np.exp(-0.5 * depth)
    return total / sum(weight)


def spread_twigs(P, par, rad, tips, o, kind, r):
    """Verteilt Zweige auf die dünnen Astenden. Liefert Fuß, Richtung, Oberseite."""
    n = len(P)
    kids = np.bincount(par[par >= 0], minlength=n)
    ok = (tips <= (5 if "triebe" not in o else 6)) & (par >= 0) & (P[:, 2] > (o["base"] if "triebe" not in o else 0.10))
    w = np.where(kids == 0, 3.0, 1.0) * ok
    pick = np.sort(r.choice(n, o["zweige"], p=w / w.sum()))
    back = unit(P[pick] - P[par[pick]])
    mid = np.array([0, 0, o["base"] + 0.35 * (o["h"] - o["base"])])
    out = unit(P[pick] - mid)
    golden = np.arange(len(pick)) * 2.39996
    side = unit(np.cross(back, unit(r.normal(0, 1, back.shape) * 0.4 + [0.2, 0.1, 1.0])))
    other = np.cross(back, side)
    ring = np.cos(golden)[:, None] * side + np.sin(golden)[:, None] * other
    lead = (kids[pick] == 0) & (r.random(len(pick)) < 0.45)
    droop = LAUB[kind]["droop"]
    d = unit(np.where(lead[:, None], back, back * 0.55 + ring * 0.85) + out * 0.55 + UP * (0.18 - 0.35 * droop) + r.normal(0, 0.12, back.shape))
    top = unit(UP * 0.9 + out * 0.55 + r.normal(0, 0.25, d.shape))
    foot = P[pick] + (P[par[pick]] - P[pick]) * r.random((len(pick), 1))
    return foot, d, top


def crown_normals(at, geo, o):
    mid = np.array([0, 0, o["base"] + 0.42 * (o["h"] - o["base"])])
    k = np.array([o["r"], o["r"], 0.55 * (o["h"] - o["base"])])
    out = unit((at - mid) / k ** 2)
    geo = geo * np.where(np.sum(geo * (out + UP * 0.4), 1, keepdims=True) < 0, -1, 1)
    return unit(out * 0.62 + unit(geo) * 0.48 + UP * 0.12)


def foliage(o, kind, leaves, span, foot, d, top, r, height, normal):
    """Baut Blätter (LOD0) und Zweigkarten (LOD1, LOD2) auf dieselben Zweige."""
    L = LAUB[kind]
    d = unit(d)
    top = unit(top - d * np.sum(top * d, 1, keepdims=True))
    x = np.cross(d, top)
    kinds = [twig_leaves(kind, leaves, r) for _ in range(24)]
    which = r.integers(24, size=len(foot))
    scale = r.uniform(0.8, 1.15, len(foot))
    mass = L["n"] * 0.45 * L["size"] ** 2
    ao = occlusion(foot + d * L["twig"] * 0.6, np.full(len(foot), mass))
    ao = np.clip(ao / np.percentile(ao, 97), 0, 1)
    phase = r.random(len(foot))
    F, D, N, S, I, T = [], [], [], [], [], []
    for t, parts in enumerate(kinds):
        at = np.nonzero(which == t)[0]
        for p, e, q, s, i in parts:
            axes = np.stack([x[at], d[at], top[at]], 1)
            sc = scale[at][:, None]
            F.append(foot[at] + np.einsum("j,njk->nk", p, axes) * sc)
            D.append(np.einsum("j,njk->nk", e, axes))
            N.append(np.einsum("j,njk->nk", q, axes))
            S.append(np.full(len(at), s * leaves[i]["rel"]) * scale[at])
            I.append(np.full(len(at), i)); T.append(at)
    F, D, N, S, I, T = (np.concatenate(q) for q in (F, D, N, S, I, T))
    rects = np.array([q["uv"] for q in leaves])
    offs, asp = np.array([q["foot"] for q in leaves]), np.array([q["aspect"] for q in leaves])
    tone = np.clip(0.5 + r.normal(0, 0.16, len(F)) + (phase[T] - 0.5) * 0.4, 0, 1)
    wind = np.clip((foot[:, 2] / height) ** 2 * 0.35 + 0.35, 0, 1)
    col = np.c_[np.clip(ao[T] * r.uniform(0.86, 1.08, len(F)), 0, 1), tone, np.clip(wind[T] + 0.2, 0, 1), phase[T]]
    net0 = Netz()
    quads(net0, F, D, N, S, rects[I], offs[I], asp[I], normal(F, unit(N)), col, r.uniform(0.0, 0.45, len(F)), r.random(len(F)) < 0.5)
    # Zweigstiele
    stem = Netz()
    if L["n"] > 1:
        a = np.arange(3) * 2 * math.pi / 3
        ring = np.cos(a)[None, :, None] * x[:, None] + np.sin(a)[None, :, None] * top[:, None]
        ln = (L["twig"] * 0.95 * scale)[:, None, None]
        v = np.concatenate([foot[:, None] + ring * 0.0032, foot[:, None] + d[:, None] * ln + ring * 0.0010], 1)
        uv = np.tile(np.array([[0, 0], [0.33, 0], [0.66, 0], [0, 1.4], [0.33, 1.4], [0.66, 1.4]]), (len(foot), 1))
        c = np.repeat(np.c_[ao * 0.8, phase, wind, phase], 6, 0)
        c[:, 2] += np.tile([0, 0, 0, .2, .2, .2], len(foot))
        tri = np.array([[0, 1, 3], [1, 4, 3], [1, 2, 4], [2, 5, 4], [2, 0, 5], [0, 3, 5]]).ravel()
        stem.add(v.reshape(-1, 3), np.concatenate([ring, ring], 1).reshape(-1, 3), uv, np.clip(c, 0, 1), (np.arange(len(foot))[:, None] * 6 + tri).reshape(-1, 3))
    far = []
    cell = np.array([[0, 0, .5, .5], [.5, 0, 1, .5], [0, .5, .5, 1], [.5, .5, 1, 1]])
    for keep, grow in ((1.0, 1.0), (0.30, 1.75)):
        at = np.sort(r.permutation(len(foot))[:int(len(foot) * keep)])
        net = Netz()
        c = np.c_[ao, np.clip(0.5 + (phase - 0.5) * 0.7, 0, 1), wind, phase][at]
        c[:, 0] *= 1.0 if keep == 1 else 0.82 # fern fehlt der Schattenwurf im Inneren
        tilt = top[at] + r.normal(0, 0.30, (len(at), 3))
        quads(net, foot[at] - d[at] * span * (grow - 1) * 0.5, d[at] - top[at] * 0.15, tilt, span * scale[at] * grow, cell[r.integers(4, size=len(at))],
              np.full(len(at), 0.5), np.ones(len(at)), normal(foot[at] + d[at] * 0.2, unit(tilt)), c, np.full(len(at), 0.22), np.ones(len(at), bool) if keep == 1 else r.random(len(at)) < 0.5)
        far.append(net)
    return net0, stem, far


# --- Formschnitt ------------------------------------------------------------------------------------
def clipped(o, kind, r):
    """Kugel oder Heckenstück: Triebe dicht auf der Oberfläche, dunkler Kern dahinter."""
    if o["form"] == "kugel":
        n = 13000
        v = unit(r.normal(0, 1, (n, 3)))
        v = v[v[:, 2] > -0.80]
        wave = 1 + 0.03 * np.sin(5 * v[:, 0] + 2) * np.sin(4 * v[:, 1]) + 0.02 * np.sin(9 * v[:, 2] + 6 * v[:, 0])
        at = v * o["r"] * wave[:, None] * r.uniform(0.84, 1.0, (len(v), 1)) + UP * o["r"] * 0.86
        out = v
        lo, hi = None, o["r"] * 1.8
        a, b = np.meshgrid(np.linspace(0, 2 * math.pi, 15), np.linspace(-1.35, 1.57, 9))
        cv = np.dstack([np.cos(a) * np.cos(b), np.sin(a) * np.cos(b), np.sin(b)])
        cp = cv * o["r"] * 0.80 + UP * o["r"] * 0.86
        k, m = np.meshgrid(np.arange(8), np.arange(14), indexing="ij")
        i0 = (k * 15 + m).ravel()
        core = (cp.reshape(-1, 3), cv.reshape(-1, 3), np.c_[i0, i0 + 1, i0 + 15, i0 + 1, i0 + 16, i0 + 15])
    else:
        L, W, H = o["mass"]
        face = [(L * H, 0), (L * H, 1), (L * W, 2)] + ([(W * H, 3), (W * H, 4)] if o.get("enden") else [])
        at, out = [], []
        for area, f in face:
            for _ in range(int(area * 420)):
                u, t = r.uniform(-L / 2, L / 2), r.random()
                w = 0.018 * math.sin(2 * math.pi * u / L * 2 + 5 * t) + 0.014 * math.sin(2 * math.pi * u / L * 3 - 9 * t) - r.uniform(0, 0.055)
                if f > 2: # Stirnseiten eines freistehenden Stücks
                    s = 2 * f - 7
                    at.append((s * (L / 2 + w), r.uniform(-W / 2, W / 2), t ** 0.9 * H)); out.append((s, 0, 0.15))
                elif f == 2:
                    at.append((u, (t - 0.5) * W, H + w)); out.append((0, 0.5 * (t - 0.5), 1))
                else:
                    s = 1 if f else -1
                    at.append((u, s * (W / 2 + w), t ** 0.9 * H)); out.append((0, s, 0.15 + 0.6 * max(0, t - 0.85) / 0.15))
        at, out, hi = np.array(at), unit(np.array(out)), H
        x, y, z = L / 2 - (0.085 if o.get("enden") else 0), W / 2 - 0.085, H - 0.085
        c = np.array([[-x, -y, 0], [x, -y, 0], [x, -y, z], [-x, -y, z], [x, y, 0], [-x, y, 0], [-x, y, z], [x, y, z], [-x, -y, z], [x, -y, z], [x, y, z], [-x, y, z],
                      [-x, y, 0], [-x, -y, 0], [-x, -y, z], [-x, y, z], [x, -y, 0], [x, y, 0], [x, y, z], [x, -y, z]], float)
        core = (c, np.repeat([[0, -1, 0], [0, 1, 0], [0, 0, 1.0], [-1, 0, 0], [1, 0, 0]], 4, 0), np.array([[0, 1, 2], [0, 2, 3], [4, 5, 6], [4, 6, 7], [8, 9, 10], [8, 10, 11], [12, 13, 14], [12, 14, 15], [16, 17, 18], [16, 18, 19]]))
    ring = unit(np.cross(out, r.normal(0, 1, out.shape)))
    d = unit(out * (0.5 if o["form"] == "kugel" else 0.75) + ring * 0.9 + UP * 0.25)
    top = unit(out * (1.1 if o["form"] == "kugel" else 0.7) + UP * 0.5 + r.normal(0, 0.3, out.shape))
    return at - d * LAUB[kind]["twig"] * 0.5, d, top, core, hi, out


# --- glTF -------------------------------------------------------------------------------------------
def save_glb(path, lods):
    """lods: Liste aus (Name, [(Material, Netz), ...]). Höhe wird zur Y-Achse."""
    blob, views, accs, meshes, nodes, mats = bytearray(), [], [], [], [], []

    def put(a, ctype, kind, target, norm=False):
        while len(blob) % 4:
            blob.append(0)
        views.append(dict(buffer=0, byteOffset=len(blob), byteLength=a.nbytes, target=target))
        blob.extend(a.tobytes())
        q = dict(bufferView=len(views) - 1, componentType=ctype, count=len(a), type=kind)
        if norm:
            q["normalized"] = True
        if kind == "VEC3" and ctype == 5126:
            q["min"], q["max"] = a.min(0).tolist(), a.max(0).tolist()
        accs.append(q)
        return len(accs) - 1

    for name, parts in lods:
        prims = []
        for mat, net in parts:
            if not net.count:
                continue
            v, n, uv, c, i = net.arrays()
            flip = lambda q: np.ascontiguousarray(np.c_[q[:, 0], q[:, 2], -q[:, 1]], np.float32)
            if mat not in mats:
                mats.append(mat)
            prims.append(dict(attributes=dict(POSITION=put(flip(v), 5126, "VEC3", 34962), NORMAL=put(flip(unit(n)), 5126, "VEC3", 34962),
                                              TEXCOORD_0=put(uv.astype(np.float32), 5126, "VEC2", 34962),
                                              COLOR_0=put((np.clip(c, 0, 1) * 255).astype(np.uint8), 5121, "VEC4", 34962, True)),
                              indices=put(i.astype(np.uint32), 5125, "SCALAR", 34963), material=mats.index(mat)))
        meshes.append(dict(name=name, primitives=prims))
        nodes.append(dict(name=name, mesh=len(meshes) - 1))
    j = dict(asset=dict(version="2.0", generator="pflanzen.py"), scene=0, scenes=[dict(nodes=list(range(len(nodes))))], nodes=nodes, meshes=meshes,
             materials=[dict(name=m, doubleSided=True) for m in mats], accessors=accs, bufferViews=views, buffers=[dict(byteLength=len(blob))])
    head = json.dumps(j, separators=(",", ":")).encode()
    head += b" " * (-len(head) % 4)
    blob += b"\0" * (-len(blob) % 4)
    with open(path, "wb") as f:
        f.write(struct.pack("<4sII", b"glTF", 2, 28 + len(head) + len(blob)) + struct.pack("<I4s", len(head), b"JSON") + head)
        f.write(struct.pack("<I4s", len(blob), b"BIN\0") + blob)


def plant(name, dst, atlas):
    o = PFLANZEN[name]
    kind = o["laub"]
    leaves, span = atlas[kind]
    r = np.random.default_rng(o["seed"])
    laub, zweig = "laub_" + kind, "zweig_" + kind
    if o["form"] in ("kugel", "hecke"):
        foot, d, top, core, height, out = clipped(o, kind, r)
        near = cKDTree(foot)
        smooth = lambda at, geo: unit(out[near.query(at)[1]] * 0.75 + unit(geo) * np.where(np.sum(geo * out[near.query(at)[1]], 1, keepdims=True) < 0, -1, 1) * 0.4)
        net, stem, far = foliage(o, kind, leaves, span, foot, d, top, r, height * 4, smooth)
        k = Netz()
        k.add(core[0], core[1], core[0][:, :2] * 3, np.tile([0.5, 0.5, 0.0, 0.0], (len(core[0]), 1)), core[2].reshape(-1, 3))
        lods = [("LOD0", [(laub, net), ("kern", k)]), ("LOD1", [(zweig, far[0]), ("kern", k)]), ("LOD2", [(zweig, far[1]), ("kern", k)])]
        if stem.count:
            lods[0][1].append(("rinde_bark_brown_01", stem))
    else:
        P, par, _ = skeleton(o, r)
        rad, tips = thickness(P, par, o)
        foot, d, top = spread_twigs(P, par, rad, tips, o, kind, r)
        net, stem, far = foliage(o, kind, leaves, span, foot, d, top, r, o["h"], lambda at, geo: crown_normals(at, geo, o))
        rinde = "rinde_" + o["rinde"]
        wood = [Netz(), Netz(), Netz()]
        for k in range(3):
            bark(wood[k], P, rad, par, k, o, o["h"])
        if stem.count:
            wood[0].add(*stem.arrays()[:4], stem.arrays()[4].reshape(-1, 3))
        lods = [("LOD0", [(rinde, wood[0]), (laub, net)]), ("LOD1", [(rinde, wood[1]), (zweig, far[0])]), ("LOD2", [(rinde, wood[2]), (zweig, far[1])])]
    save_glb(os.path.join(dst, name + ".glb"), lods)
    print(name, *[sum(len(np.concatenate(n.i)) if n.count else 0 for _, n in parts) for _, parts in lods], "Blätter", net.count // 6, flush=True)


def main(src, dst, *names):
    os.makedirs(dst, exist_ok=True)
    names = names or list(PFLANZEN)
    atlas = {}
    for kind in sorted({PFLANZEN[n]["laub"] for n in names}):
        leaves = leaf_atlas(src, dst, kind)
        atlas[kind] = leaves, twig_cards(dst, kind, leaves, np.random.default_rng(1))
    for n in names:
        plant(n, dst, atlas)


if __name__ == "__main__":
    main(*sys.argv[1:])
