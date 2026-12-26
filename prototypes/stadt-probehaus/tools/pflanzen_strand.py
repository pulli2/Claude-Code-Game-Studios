"""Pflanzen der Küste: Palmen, Dünengras und Agaven als Netze (glb, drei Detailstufen) mit eigenen Texturen.

Jedes Fiederblatt und jeder Halm ist ein eigenes, gebogenes Netz; erst die fernste Stufe nutzt gemalte Wedelbilder.
Alle Blätter teilen sich ein Bild (laub_palme) mit einer Spalte je Blattart, siehe SPALTEN.

Aufruf: python pflanzen_strand.py <ordner mit Rinden> <zielordner> [name ...]
"""
import math
import os
import sys

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage

from pflanzen import FRUCHT, UP, Netz, ball, fruit_atlas, occlusion, save_glb, unit

# Spalten des Blattbildes (16 nebeneinander), Fuß unten, Spitze oben
SPALTEN = dict(kokos=(0, 1, 2), dattel=(3, 4, 5), welk=(6,), tot=(7,), stiel=(8,), stiel_tot=(9,), bast=(10,), halm=(11, 12), stroh=(13,), aehre=(14,), faecher=(15,))

PALMEN = {
    # h Stammhöhe, r0/r1 Stammradius unten/oben, neigung seitlicher Versatz der Krone, wedel Anzahl, l Wedellänge
    "kokospalme_a": dict(art="kokos", h=8.2, r0=0.20, r1=0.115, neigung=1.5, wedel=27, l=4.3, seed=1),
    "kokospalme_b": dict(art="kokos", h=6.4, r0=0.19, r1=0.115, neigung=3.3, wedel=25, l=4.0, seed=2),
    "kokospalme_c": dict(art="kokos", h=11.0, r0=0.22, r1=0.110, neigung=2.2, wedel=28, l=4.4, seed=3),
    "dattelpalme": dict(art="dattel", h=5.6, r0=0.40, r1=0.36, neigung=0.12, wedel=70, l=3.8, seed=4),
    "faecherpalme_a": dict(art="faecher", h=13.5, r0=0.30, r1=0.17, neigung=0.55, wedel=40, l=1.38, rock=52, seed=5),
    "faecherpalme_b": dict(art="faecher", h=9.5, r0=0.29, r1=0.18, neigung=0.35, wedel=40, l=1.38, rock=34, seed=6),
    "zwergpalme": dict(art="zwerg", h=0.55, r0=0.11, r1=0.10, neigung=0.12, wedel=22, l=0.62, seed=7),
}
ANDERE = ["strandhafer_a", "strandhafer_b", "strandhafer_c", "agave_blau", "agave_bunt"]


# --- Texturen ---------------------------------------------------------------------------------------
def leaf_sheet(dst):
    """16 Spalten zu 128 x 2048: Blattfarbe mit Mittelrippe, feinen Längsadern, Flecken und trockener Spitze."""
    r = np.random.default_rng(8)
    W, H = 128, 2048
    y = np.linspace(1, 0, H)[:, None] # 0 Fuß, 1 Spitze
    x = np.linspace(-1, 1, W)[None]
    def field(sx, sy):
        q = ndimage.gaussian_filter(r.normal(0, 1, (H, W)), (sy, sx), mode="wrap")
        return q / q.std()
    kinds = [((60, 78, 30), 0.03), ((70, 84, 34), 0.05), ((52, 72, 31), 0.02), # Kokos
             ((66, 80, 44), 0.02), ((74, 86, 50), 0.04), ((60, 76, 42), 0.02), # Dattel, graugrün
             ((142, 128, 44), 0.30), ((116, 96, 68), 0.0), # welk, tot
             ((112, 116, 46), 0.0), ((104, 78, 48), 0.0), ((92, 66, 40), 0.0), # Stiele, Bast
             ((98, 112, 70), 0.22), ((112, 122, 86), 0.26), ((168, 146, 92), 0.0), # Halme
             ((176, 152, 100), 0.0), ((66, 84, 40), 0.05)]
    cols, nors, alps = [], [], []
    for i, (base, dry) in enumerate(kinds):
        vein = np.sin(x * math.pi * 7) * 0.5 + field(0.7, 260) * 0.55
        tone = 1 + 0.07 * vein + 0.05 * field(25, 90) + 0.035 * field(1.5, 3)
        c = np.array(base, float) * tone[..., None]
        if i < 8 or i == 15:
            rib = np.exp(-(x / 0.07) ** 2)
            c = c * (1 - 0.40 * rib[..., None]) + np.array(base, float) * [1.55, 1.45, 1.35] * 0.40 * rib[..., None]
        tip = np.clip((y - (1 - dry) + 0.05 * field(4, 60)) / 0.05, 0, 1) if dry else np.zeros((H, W))
        c = c * (1 - tip[..., None]) + np.array([150, 122, 74]) * tone[..., None] * tip[..., None]
        if i in (11, 12): # Halme unten strohig
            low = np.clip(1 - y / 0.16, 0, 1) * np.ones_like(x)
            c = c * (1 - low[..., None]) + np.array([156, 138, 88]) * low[..., None]
        if i in (0, 1, 2, 3, 4, 5, 15): # kleine Alterungsflecken
            spot = np.clip((field(1.3, 3.0) - 3.1) * 1.2, 0, 1)
            c = c * (1 - 0.55 * spot[..., None]) + np.array([104, 78, 40]) * 0.55 * spot[..., None]
        if i in (7, 9, 10):
            c *= (1 + 0.16 * field(1.0, 60))[..., None]
        a = np.full((H, W), 255.0)
        h = 0.5 * vein + (1.2 * np.abs(x) if i < 8 or i == 15 else 0)
        if i == 14: # Ähre: Ährchen seitlich versetzt
            k = (y * 34) % 1.0
            grain = np.maximum(1 - np.abs((np.abs(x) - 0.10 - k * 0.42) / 0.30), 0) * (1 - k * 0.6)
            a = np.where((grain > 0.30) | (np.abs(x) < 0.09), 255.0, 0.0)
            c *= (0.72 + 0.5 * grain)[..., None]
        dx = ndimage.sobel(h * np.ones((H, W)), 1) / 8
        n = unit(np.dstack([-dx * 2.4, np.zeros((H, W)), np.ones((H, W))]))
        cols.append(c); nors.append(n); alps.append(a)
    rgb = np.concatenate(cols, 1).clip(0, 255).astype(np.uint8)
    alpha = ndimage.gaussian_filter(np.concatenate(alps, 1), 0.7).clip(0, 255).astype(np.uint8)
    Image.fromarray(np.dstack([rgb, alpha]), "RGBA").save(os.path.join(dst, "laub_palme.png"))
    Image.fromarray(((np.concatenate(nors, 1) + 1) * 127.5).astype(np.uint8)).save(os.path.join(dst, "laub_palme_n.png"))
    return [np.array(k[0], float) for k in kinds]


def frond_sheet(dst, tones):
    """Wedelbilder für die ferne Stufe: Kokos, Dattel, Fächer, toter Fächer (2 x 2 auf 2048)."""
    r = np.random.default_rng(3)
    px, ss = 1024, 2
    sheet = Image.new("RGBA", (2 * px, 2 * px))
    for c, kind in enumerate(("kokos", "dattel", "faecher", "tot")):
        im = Image.new("RGBA", (px * ss, px * ss))
        g = ImageDraw.Draw(im)
        S = px * ss
        def blade(p, a, ln, w, col):
            d, n = np.array([math.sin(a), -math.cos(a)]), np.array([math.cos(a), math.sin(a)])
            pts = [p + n * w * 0.4, p + d * ln * 0.45 + n * w * 0.5, p + d * ln, p + d * ln * 0.45 - n * w * 0.5, p - n * w * 0.4]
            g.polygon([tuple(q) for q in pts], fill=tuple(int(v) for v in np.clip(col, 0, 255)) + (255,))
            g.line([tuple(p), tuple(p + d * ln * 0.9)], fill=tuple(int(v) for v in np.clip(col * 1.25, 0, 255)) + (255,), width=2)
        if c < 2:
            n = 74
            for i in range(n):
                t = i / (n - 1)
                for s in (-1, 1):
                    a = s * math.radians((72 if c == 0 else 58) - 46 * t) + r.normal(0, 0.05)
                    ln = S * (0.44 if c == 0 else 0.38) * math.sin(math.pi * (0.12 + 0.80 * t)) ** 0.6 * r.uniform(0.92, 1.05)
                    blade(np.array([S / 2, S * (0.985 - 0.80 * t)]), a, ln, S * (0.016 if c == 0 else 0.011), tones[SPALTEN[kind][r.integers(3)]] * r.uniform(0.75, 1.12))
            g.line([(S / 2, S), (S / 2, S * 0.17)], fill=(118, 120, 52, 255), width=int(S * 0.010))
        else:
            n = 46
            col = tones[15] if c == 2 else tones[7]
            for i in range(n):
                a = math.radians(-128 + 256 * i / (n - 1))
                blade(np.array([S / 2, S * 0.60]), a, S * 0.50 * r.uniform(0.88, 1.0) * (1 - 0.18 * abs(a) / 2.2), S * 0.055, col * (0.80 + 0.32 * (i % 2)) * r.uniform(0.9, 1.08))
            g.line([(S / 2, S), (S / 2, S * 0.60)], fill=(110, 104, 50, 255), width=int(S * 0.012))
        im = im.resize((px, px), Image.LANCZOS)
        a = np.array(im)
        idx = ndimage.distance_transform_edt(a[..., 3] < 128, return_distances=False, return_indices=True)
        a[..., :3] = a[idx[0], idx[1], :3]
        sheet.paste(Image.fromarray(a, "RGBA"), (c % 2 * px, c // 2 * px))
    sheet.save(os.path.join(dst, "zweig_palme.png"))


def agave_sheet(dst):
    """Zwei Blätter zu 1024 x 2048: blaugrün mit Abdrücken der Nachbarblätter, grün mit gelbem Rand. Links/rechts Blattrand."""
    r = np.random.default_rng(5)
    W, H = 512, 2048
    y, x = np.linspace(1, 0, H)[:, None], np.linspace(-1, 1, W)[None]
    field = lambda sx, sy: (lambda q: q / q.std())(ndimage.gaussian_filter(r.normal(0, 1, (H, W)), (sy, sx), mode="wrap"))
    out, nor = [], []
    for k in range(2):
        base = np.array([[104, 126, 116], [66, 92, 56]][k], float)
        c = base * (1 + 0.05 * field(3, 200) + 0.05 * field(60, 120) + 0.02 * field(1, 1))[..., None]
        if k == 0: # helle Abdrücke der Knospenlage
            for f in (0.30, 0.52, 0.72):
                line = np.exp(-(((y - f) - 0.16 * (1 - np.abs(x)) ** 0.8) / 0.006) ** 2)
                c = c * (1 + 0.16 * line[..., None])
                c = c * (1 - 0.05 * (((y - f) - 0.16 * (1 - np.abs(x)) ** 0.8) > 0))[..., None]
        else:
            edge = np.clip((np.abs(x) - 0.66 + 0.05 * field(4, 300)) / 0.05, 0, 1)[..., None]
            c = c * (1 - edge) + np.array([184, 170, 88]) * (1 + 0.04 * field(2, 200))[..., None] * edge
        rim = np.clip((np.abs(x) - 0.975) / 0.02, 0, 1)[..., None]
        c = c * (1 - rim) + np.array([92, 58, 34]) * rim
        spot = np.clip(field(4, 6) - 2.9, 0, 1)[..., None]
        c = c * (1 - 0.5 * spot) + np.array([120, 104, 70]) * 0.5 * spot
        end = np.clip((y - 0.972) / 0.012, 0, 1)[..., None]
        c = c * (1 - end) + np.array([48, 32, 24]) * end
        low = np.clip(1 - y / 0.12, 0, 1)[..., None]
        c = c * (1 - 0.7 * low) + np.array([176, 176, 138]) * 0.7 * low
        out.append(c)
        h = 0.35 * field(3, 200)
        nor.append(unit(np.dstack([-ndimage.sobel(h, 1) / 8 * 1.2, np.zeros((H, W)), np.ones((H, W))])))
    rgb = np.concatenate(out, 1).clip(0, 255).astype(np.uint8)
    Image.fromarray(np.dstack([rgb, np.full(rgb.shape[:2], 255, np.uint8)]), "RGBA").save(os.path.join(dst, "laub_agave.png"))
    Image.fromarray(((np.concatenate(nor, 1) + 1) * 127.5).astype(np.uint8)).save(os.path.join(dst, "laub_agave_n.png"))


# --- Bausteine --------------------------------------------------------------------------------------
def strips(net, foot, d, up, length, width, prof, droop, fold, column, colour, normal_mix, out, twist=None):
    """Schmale Blätter: N Streifen mit len(prof) Reihen; fold hebt die Ränder (Rinne) oder senkt sie. Spaltennummer wählt die Farbe."""
    n, rows = len(foot), len(prof)
    d, up = unit(d), unit(up - unit(d) * np.sum(up * unit(d), 1, keepdims=True))
    side = np.cross(d, up)
    t = np.array([p[0] for p in prof])[None, :, None]
    w = np.array([p[1] for p in prof])[None, :, None] * width[:, None, None]
    mid = foot[:, None] + d[:, None] * t * length[:, None, None] - UP * (droop * length)[:, None, None] * t ** 2.2
    tang = unit(np.gradient(mid, axis=1))
    nn = unit(up[:, None] - tang * np.sum(up[:, None] * tang, 2, keepdims=True))
    ss = np.cross(tang, nn)
    cols = 3 if fold is not None else 2
    V, N, U = [], [], []
    for k, f in enumerate((-0.5, 0.0, 0.5) if cols == 3 else (-0.5, 0.5)):
        lift = w * (abs(f) * 2) * (fold if fold is not None else 0.0)
        V.append(mid + ss * w * f + nn * lift)
        geo = unit(nn - ss * np.sign(f) * (fold or 0) * 1.6)
        N.append(unit(geo * (1 - normal_mix) + out[:, None] * normal_mix))
        U.append(np.dstack([np.repeat(((column + 0.5 + f * 0.80) / 16)[:, None], rows, 1), np.repeat(1 - (0.012 + 0.976 * t[..., 0]), n, 0)]))
    V, N, U = np.stack(V, 2), np.stack(N, 2), np.stack(U, 2)
    C = np.repeat(np.repeat(colour[:, None, None], rows, 1), cols, 2).copy()
    C[..., 2] = np.clip(C[..., 2] + 0.35 * t, 0, 1)
    k, m = np.meshgrid(np.arange(rows - 1), np.arange(cols - 1), indexing="ij")
    i0 = (k * cols + m).ravel()
    tri = np.c_[i0, i0 + 1, i0 + cols, i0 + 1, i0 + cols + 1, i0 + cols].reshape(-1)
    net.add(V.reshape(-1, 3), N.reshape(-1, 3), U.reshape(-1, 2), C.reshape(-1, 4), (np.arange(n)[:, None] * rows * cols + tri).reshape(-1, 3))


def tube(net, p, q, sides, uv, colour, bumps=None):
    """Rohr entlang p mit Radien q. uv = (Wiederholungen um den Umfang, Meter je Kachel) oder Spaltennummer im Blattbild."""
    p, q = np.asarray(p, float), np.asarray(q, float)
    t = unit(np.gradient(p, axis=0))
    ref = np.array([1.0, 0, 0]) if abs(t[0][0]) < 0.9 else np.array([0, 1.0, 0])
    A = []
    for d in t:
        ref = unit(ref - d * (ref @ d))
        A.append(ref)
    A = np.array(A)
    B = np.cross(t, A)
    a = np.linspace(0, 2 * math.pi, sides + 1)
    dirs = np.cos(a)[None, :, None] * A[:, None] + np.sin(a)[None, :, None] * B[:, None]
    length = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]
    R = np.repeat(q[:, None], sides + 1, 1)
    shade = np.ones_like(R)
    if bumps:
        add, shade = bumps(a, length)
        R = R + add
    v = p[:, None] + dirs * R[..., None]
    if isinstance(uv, tuple):
        U = np.dstack([np.broadcast_to(a / (2 * math.pi) * uv[0], R.shape), np.repeat((-length / uv[1])[:, None], sides + 1, 1)])
    else:
        U = np.dstack([np.broadcast_to((uv + 0.1 + 0.8 * np.abs(a / math.pi - 1)) / 16, R.shape), np.repeat((1 - (0.02 + 0.96 * length / max(length[-1], 1e-6)))[:, None], sides + 1, 1)])
    du = np.roll(v[:, :-1], -1, 1) - np.roll(v[:, :-1], 1, 1)
    nor = unit(np.cross(du, np.gradient(v[:, :-1], axis=0)))
    nor = np.concatenate([nor, nor[:, :1]], 1)
    c = np.repeat(np.repeat(np.asarray(colour, float).reshape(-1, 1, 4) if np.ndim(colour) == 2 else np.tile(colour, (len(p), 1, 1)), sides + 1, 1), 1, 0).copy()
    c[..., 0] *= shade
    k, m = np.meshgrid(np.arange(len(p) - 1), np.arange(sides), indexing="ij")
    i0, s = (k * (sides + 1) + m).ravel(), sides + 1
    net.add(v.reshape(-1, 3), nor.reshape(-1, 3), U.reshape(-1, 2), c.reshape(-1, 4), np.c_[i0, i0 + 1, i0 + s, i0 + 1, i0 + s + 1, i0 + s])


def rachis(base, azimuth, elevation, bend, length, n, r, sway=0.0):
    """Gebogene Mittelrippe: Punkte, Seitenrichtung, Oberseite."""
    s = np.linspace(0, 1, n)
    e = elevation - bend * s ** 1.35
    az = azimuth + sway * s ** 1.5
    d = np.c_[np.cos(az) * np.cos(e), np.sin(az) * np.cos(e), np.sin(e)]
    p = base + np.r_[[[0, 0, 0]], np.cumsum((d[1:] + d[:-1]) / 2 * length / (n - 1), 0)]
    side = np.c_[np.sin(az), -np.cos(az), np.zeros(n)]
    return p, d, side, np.cross(side, d)


def along(q, s, n):
    x = np.linspace(0, 1, n)
    return np.stack([np.interp(s, x, q[:, k]) for k in range(3)], 1)


# --- Palmen -----------------------------------------------------------------------------------------
def pinnate(nets, wood, o, base, az, el, bend, kind, r, shade_top, col):
    """Gefiederter Wedel in drei Detailstufen."""
    date = o["art"] == "dattel"
    L = o["l"] * r.uniform(0.9, 1.06) * (0.55 if kind == "jung" else 1.0)
    p, d, side, up = rachis(base, az, el, bend, L, 26, r, r.normal(0, 0.16))
    dead = kind == "tot"
    phase = r.random()
    roll = r.normal(0, 0.25) # Wedel dreht sich leicht um die eigene Achse
    side, up = side * math.cos(roll) + up * math.sin(roll), up * math.cos(roll) - side * math.sin(roll)
    rad = np.interp(np.linspace(0, 1, 26), [0, 0.03, 0.12, 0.5, 1], np.array([0.050, 0.034, 0.021, 0.013, 0.003]) * (1.0 if not date else 0.85))
    wind = np.linspace(0.05, 0.75, 26)
    c = np.c_[np.full(26, 0.85), np.full(26, 0.5), wind, np.full(26, phase)]
    for lod, (step, sides) in enumerate(((1, 6), (3, 4))):
        idx = np.unique(np.r_[np.arange(0, 26, step), 25])
        tube(nets[lod], p[idx], rad[idx], sides, SPALTEN["stiel_tot" if dead else "stiel"][0], c[idx])
    for lod, count in enumerate((92 if not date else 100, 46 if not date else 50)):
        s0 = 0.16 if not date else 0.10
        t = np.repeat((np.arange(count) + 0.5) / count, 2)
        s = s0 + (1 - s0) * t ** 0.94 + r.normal(0, 0.002, len(t))
        s = np.clip(s, 0, 0.997)
        sg = np.tile([-1.0, 1.0], count)
        F, D, S, Q = along(p, s, 26), unit(along(d, s, 26)), unit(along(side, s, 26)), unit(along(up, s, 26))
        a = np.radians((74 if not date else 52) - (50 if not date else 32) * t) + r.normal(0, 0.05, len(t))
        plane = (0.10 if not date else 0.42) + r.normal(0, 0.10 if not date else 0.24, len(t)) # Dattel: Fiedern in mehreren Ebenen
        q = D * np.cos(a)[:, None] + (S * sg[:, None] * np.cos(plane)[:, None] + Q * np.sin(plane)[:, None]) * np.sin(a)[:, None]
        ln = (0.86 if not date else 0.50) * np.sin(math.pi * (0.13 + 0.78 * t)) ** 0.62 * r.uniform(0.9, 1.06, len(t)) * o["l"] / 4.2 * (0.6 if kind == "jung" else 1)
        w = np.full(len(t), 0.048 if not date else 0.030) * (0.7 + 0.45 * np.sin(math.pi * np.clip(t, 0.05, 0.95))) * (1 if lod == 0 else 1.75)
        droop = np.clip((0.34 if not date else 0.05) + r.normal(0, 0.08, len(t)) + (0.35 if dead else 0) + (0.15 if kind == "alt" else 0), 0, 1)
        if kind == "jung":
            droop *= 0.3
        pool = {"alt": SPALTEN[o["art"]] * 3 + SPALTEN["welk"], "tot": SPALTEN["tot"]}.get(kind, SPALTEN[o["art"]])
        cl = np.full(len(t), pool[r.integers(len(pool))]) if r.random() < 0.75 else np.array(pool)[r.integers(len(pool), size=len(t))]
        color = np.c_[np.ones(len(t)), np.clip(0.5 + r.normal(0, 0.14, len(t)) + (phase - 0.5) * 0.3, 0, 1), 0.15 + 0.5 * s, np.full(len(t), phase)]
        prof = ((0, 0.55), (0.30, 1.0), (0.68, 0.72), (1.0, 0.10)) if lod == 0 else ((0, 0.6), (0.5, 1.0), (1.0, 0.12))
        nup = np.where(np.sum(Q * UP, 1, keepdims=True) < -0.2, -Q, Q)
        strips(nets[lod], F, q, nup, ln, w, prof, droop, (-0.30 if not date else 0.32) if lod == 0 else None, cl, color, 0.22, unit(nup + UP * 0.4))
    # ferne Stufe: zwei Halbflächen mit Wedelbild
    cards(nets[2], p, d, side, up, 0.50 * L * (0.72 if not date else 0.60), 0 if not date else 1, phase, -0.25 if not date else 0.30, 0.58 if not dead else 0.4)


def cards(net, p, d, side, up, half, cell, phase, lift, shade):
    idx = np.linspace(0, len(p) - 1, 6).astype(int)
    x0, y0 = cell % 2 * 0.5, cell // 2 * 0.5
    P, S, Q = p[idx], side[idx], up[idx]
    V, N, U = [], [], []
    for f in (-1.0, 0.0, 1.0):
        V.append(P + S * half * f + Q * abs(f) * half * lift)
        N.append(unit(np.where(np.sum(Q * UP, 1, keepdims=True) < -0.2, -Q, Q) + UP * 0.4 + S * f * 0.2))
        U.append(np.c_[np.full(6, x0 + 0.25 + 0.245 * f), y0 + 0.495 - 0.49 * np.linspace(0, 1, 6)])
    V, N, U = np.stack(V, 1), np.stack(N, 1), np.stack(U, 1)
    C = np.tile([shade, phase, 0.4, phase], (18, 1))
    k, m = np.meshgrid(np.arange(5), np.arange(2), indexing="ij")
    i0 = (k * 3 + m).ravel()
    net.add(V.reshape(-1, 3), N.reshape(-1, 3), U.reshape(-1, 2), C, np.c_[i0, i0 + 1, i0 + 3, i0 + 1, i0 + 4, i0 + 3])


def fan(nets, o, base, az, el, bend, kind, r):
    """Fächerblatt: Stiel und strahlenförmige, bis zur Hälfte verwachsene Segmente mit hängenden Spitzen."""
    dead = kind == "tot"
    L = o["l"] * r.uniform(0.9, 1.08)
    stalk = L * r.uniform(0.85, 1.15)
    p, d, side, up = rachis(base, az, el, bend, stalk, 10, r)
    phase = r.random()
    c = np.c_[np.full(10, 0.75), np.full(10, 0.5), np.linspace(0.05, 0.5, 10), np.full(10, phase)]
    rad = np.interp(np.linspace(0, 1, 10), [0, 0.15, 1], [0.030, 0.016, 0.008]) * (o["l"] / 1.15) ** 0.5
    stem = SPALTEN["stiel_tot" if dead else "stiel"][0]
    tube(nets[0], p, rad, 5, stem, c)
    tube(nets[1], p[::3], rad[::3], 3, stem, c[::3])
    hub, D, S = p[-1], d[-1], side[-1]
    tilt = 0.35 if not dead else 0.1 # Blattfläche knickt am Stielende nach unten
    D = unit(D - UP * tilt)
    Q = np.cross(S, D)
    for lod, n in enumerate((44 if o["art"] != "zwerg" else 26, 22 if o["art"] != "zwerg" else 14)):
        reach = math.radians(136 if not dead else 95)
        a = np.linspace(-reach, reach, n)
        cup = 0.22 * (1 - np.cos(a)) + (0.10 if not dead else -0.35) * np.abs(np.sin(a)) # leicht gewölbt
        q = unit(D * np.cos(a)[:, None] + S * np.sin(a)[:, None] + Q * cup[:, None])
        ln = L * (1 - 0.22 * (np.abs(a) / reach) ** 2) * r.uniform(0.93, 1.05, n) * (0.85 if dead else 1)
        join = 2 * math.tan(reach / (n - 1)) * 0.50
        w = ln * join * (1.12 if not dead else 0.75)
        droop = np.clip((0.16 if not dead else 0.30) + r.normal(0, 0.05, n) + (0.12 if kind == "alt" else 0), 0, 1)
        pool = SPALTEN["tot"] if dead else SPALTEN["faecher"] * 5 + (SPALTEN["welk"] if kind == "alt" else ())
        cl = np.full(n, pool[r.integers(len(pool))])
        color = np.c_[np.ones(n), np.clip(0.5 + r.normal(0, 0.10, n) + (phase - 0.5) * 0.4, 0, 1), np.full(n, 0.35 if not dead else 0.15), np.full(n, phase)]
        prof = ((0.03, 0.07), (0.50, 1.0), (0.78, 0.55), (1.0, 0.06)) if lod == 0 else ((0.03, 0.08), (0.55, 1.0), (1.0, 0.08))
        nup = np.tile(Q if Q[2] > -0.2 else -Q, (n, 1))
        strips(nets[lod], np.tile(hub, (n, 1)), q, nup, ln, w, prof, droop, (0.20 if not dead else 0.35) if lod == 0 else None, cl, color, 0.18, unit(nup + UP * 0.3))
    e = np.linspace(0, 1, 26)[:, None]
    line = np.concatenate([p, hub + D * L * np.linspace(0.12, 1.0, 8)[:, None] - UP * 0.15 * L * np.linspace(0, 1, 8)[:, None] ** 2])
    lin = np.stack([np.interp(e[:, 0], np.linspace(0, 1, len(line)), line[:, k]) for k in range(3)], 1)
    ds = unit(np.gradient(lin, axis=0))
    ss = np.tile(S, (26, 1))
    cards(nets[2], lin, ds, ss, np.cross(ss, ds), L * 0.95, 3 if dead else 2, phase, 0.05, 0.34 if dead else 0.62)


def trunk_line(o, n):
    """Stammachse: Kokospalmen steigen schräg an und richten sich auf."""
    t = np.linspace(0, 1, n)
    lean = o["neigung"] * (1.35 * t - 0.35 * t ** 3 if o["art"] == "kokos" else t ** 1.4)
    wave = 0.03 * o["h"] * np.sin(t * math.pi * 1.7) * (0.6 if o["art"] == "kokos" else 0.25)
    return np.c_[lean, wave, -0.15 + t * (o["h"] + 0.15)], t


def palm(name, dst):
    o = PALMEN[name]
    r = np.random.default_rng(o["seed"])
    nets, wood = [Netz(), Netz(), Netz()], [Netz(), Netz(), Netz()]
    kokos, dattel = o["art"] == "kokos", o["art"] == "dattel"
    for lod in range(3):
        n = [int(o["h"] / (0.05 if not dattel else 0.035)), 24 if not dattel else 40, 7][lod]
        n = max(n, 6)
        p, t = trunk_line(o, n)
        q = o["r0"] + (o["r1"] - o["r0"]) * t ** 0.8
        if kokos:
            q = q + 0.13 * np.exp(-t * o["h"] / 0.35) + 0.04 * np.exp(-t * o["h"] / 1.3) # Wurzelfuß
        elif not dattel:
            q = q + 0.10 * np.exp(-t * o["h"] / 0.4) * (o["r0"] / 0.3)
        def bumps(a, length):
            if dattel: # Rautenmuster der Blattnarben
                u, v = a / (2 * math.pi) * 9, length[:, None] / 0.20
                g = np.abs(np.sin(math.pi * (u + v))) * np.abs(np.sin(math.pi * (u - v)))
                up = np.clip(((v * 2 + 2 * u) % 2) / 2, 0, 1)
                return 0.045 * g ** 0.55 * (0.8 + 0.3 * up), 0.40 + 0.60 * g ** 0.45
            k = 0.115 if kokos else 0.075 # Ringnarben, unregelmäßig
            f = (length[:, None] / k + 0.35 * np.sin(length[:, None] * 2.1) + 0.12 * np.sin(a * 2 + 1)) % 1.0
            g = np.exp(-((f - 0.5) / 0.12) ** 2)
            wob = 0.006 * np.sin(3 * a + length[:, None] * 0.8) + 0.004 * np.sin(5 * a - length[:, None] * 1.9)
            return (0.007 if kokos else 0.005) * g - 0.005 * np.exp(-((f - 0.75) / 0.1) ** 2) + wob, 1 - 0.28 * np.exp(-((f - 0.78) / 0.10) ** 2)
        c = np.c_[np.clip(0.6 + t * o["h"] * 1.2, 0, 1) * np.where(t > 0.93, 0.6, 0.95), np.full(n, 0.5), 0.25 * t ** 2, np.full(n, 0.5)]
        reps = 2 if not dattel else 3
        tube(wood[lod], p, q, [36 if dattel else 26, 14, 7][lod], (reps, 2 * math.pi * o["r1"] / reps * (1.0 if not dattel else 1.3)), c, bumps if lod < (1 if dattel else 2) else None)
    top = trunk_line(o, 50)[0][-1]
    axis = unit(trunk_line(o, 50)[0][-1] - trunk_line(o, 50)[0][-4])
    # Blattfüße und Bast unter der Krone
    boots = {"kokos": 16, "dattel": 90, "faecher": 26, "zwerg": 14}[o["art"]]
    depth = {"kokos": 0.35, "dattel": 1.0, "faecher": 0.7, "zwerg": 0.4}[o["art"]]
    for i in range(boots):
        f = i / boots
        a = i * 2.39996
        z = -depth * (1 - f)
        out = np.array([math.cos(a), math.sin(a), 0])
        b = top + axis * z + out * o["r1"] * 0.85
        ln = (0.24 if dattel else 0.30) * r.uniform(0.7, 1.15) * (0.7 if o["art"] == "zwerg" else 1)
        e = unit(out * (0.75 - 0.35 * f) + UP * (0.8 + 0.6 * f))
        s = np.linspace(0, 1, 5)[:, None]
        pp = b + e * ln * s + out * 0.05 * s ** 2
        w = np.array([1.0, 1.0, 0.85, 0.66, 0.50]) * (0.062 if not dattel else 0.058) * (0.7 if o["art"] == "zwerg" else 1)
        cc = np.tile([0.6 + 0.3 * f, r.random(), 0.05, r.random()], (5, 1))
        col = SPALTEN["bast"][0] if f < 0.75 else SPALTEN["stiel"][0]
        tube(nets[0], pp, w, 6, col, cc)
        cap = pp[-1]
        if i % 2 == 0:
            tube(nets[1], pp[::2], w[::2], 4, col, cc[::2])
    # Kronenherz
    s = np.linspace(0, 1, 8)
    heart = top + axis * (s[:, None] * (0.75 if kokos else 0.5)) * (0.4 if o["art"] == "zwerg" else 1)
    wide = o["r1"] * np.array([1.0, 1.05, 0.95, 0.75, 0.5, 0.3, 0.14, 0.01])
    for lod, k in enumerate((10, 6, 5)):
        tube(nets[min(lod, 1)] if lod < 2 else wood[2], heart, wide, k, SPALTEN["stiel"][0] if lod < 2 else (1, 1.0), np.tile([0.55, 0.5, 0.05, 0.5], (8, 1)))
    # Wedel: jung und steil in der Mitte, alt und hängend außen
    m = o["wedel"]
    for i in range(m):
        f = (i + 0.5) / m # 0 jung, 1 alt
        a = i * 2.39996 + r.normal(0, 0.12)
        out = np.array([math.cos(a), math.sin(a), 0])
        kind = "jung" if f < 0.08 else "alt" if f > 0.86 else "gruen"
        b = top + axis * (0.45 * (1 - f) if o["art"] != "zwerg" else 0.18 * (1 - f)) + out * o["r1"] * (0.25 + 0.6 * f)
        if o["art"] in ("faecher", "zwerg"):
            el = math.radians(82 - 98 * f ** 1.1 if o["art"] == "faecher" else 84 - 74 * f) + r.normal(0, 0.10)
            fan(nets, o, b, a, el, 0.35 + 0.4 * f, kind, r)
        elif dattel:
            pinnate(nets, wood, o, b, a, math.radians(84 - 92 * f ** 1.05) + r.normal(0, 0.08), 0.35 + 0.75 * math.sin(math.pi * min(1, f * 1.1)), kind, r, 1, None)
        else:
            pinnate(nets, wood, o, b, a, math.radians(80 - 88 * f ** 1.1) + r.normal(0, 0.10), 0.55 + 0.75 * math.sin(math.pi * (0.15 + 0.65 * f)), kind, r, 1, None)
    for i in range(o.get("rock", 0)): # Rock aus toten Blättern
        f = i / o["rock"]
        a = i * 2.39996 + r.normal(0, 0.2)
        out = np.array([math.cos(a), math.sin(a), 0])
        b = top + axis * (0.12 - 0.045 * i) + out * o["r1"] * 0.8
        fan(nets, dict(o, l=o["l"] * r.uniform(0.62, 0.90)), b, a, math.radians(-26 - 40 * min(1, f * 1.6)) + r.normal(0, 0.16), 0.55, "tot", r)
    fruit = None
    if kokos:
        at = []
        for k in range(3):
            a = r.uniform(0, 6.28)
            c0 = top + axis * 0.02 + np.array([math.cos(a), math.sin(a), 0]) * 0.26
            for j in range(4):
                at.append(c0 + np.array([math.cos(a + j * 1.7), math.sin(a + j * 1.7), 0]) * 0.13 - UP * (0.02 + 0.085 * j))
        fruit = [Netz(), Netz(), Netz()]
        for k, (rows, cols) in enumerate(((9, 12), (5, 7), (3, 4))):
            ball(fruit[k], np.array(at), "kokos", np.random.default_rng(1), rows, cols, 0.75, 0.3)
    # Himmelslicht an den Blättern
    for lod in range(2):
        v = np.concatenate(nets[lod].v)
        pick = np.random.default_rng(0).choice(len(v), min(len(v), 9000), replace=False)
        ao = occlusion(v[pick], np.full(len(pick), 0.00045 * len(v) / len(pick) * (1.0 if lod == 0 else 2.6)))
        from scipy.spatial import cKDTree
        near = cKDTree(v[pick]).query(v)[1]
        ao = np.clip(ao[near] / np.percentile(ao, 92), 0.25, 1) ** 0.8
        at = 0
        for c in nets[lod].c:
            c[:, 0] *= ao[at:at + len(c)]
            at += len(c)
    rinde = "rinde_palm_tree_bark" if not dattel else "rinde_japanese_cedar_bark"
    lods = [("LOD%d" % k, [(rinde, wood[k]), ("laub_palme" if k < 2 else "zweig_palme", nets[k])] + ([("frucht", fruit[k])] if fruit else [])) for k in range(3)]
    finish(name, dst, lods)


def finish(name, dst, lods):
    save_glb(os.path.join(dst, name + ".glb"), lods)
    print(name, *[sum(len(np.concatenate(n.i)) if n.count else 0 for _, n in parts) for _, parts in lods], flush=True)


# --- Dünengras --------------------------------------------------------------------------------------
def grass(name, dst):
    which = name[-1]
    blades, h, spread, ears, seed = dict(a=(330, 0.95, 0.24, 9, 1), b=(190, 0.70, 0.16, 4, 2), c=(620, 1.05, 0.46, 16, 3))[which]
    lods = []
    for lod, (part, wide, prof) in enumerate(((1.0, 1.0, ((0, 0.75), (0.25, 1.0), (0.5, 0.9), (0.75, 0.6), (1.0, 0.06))), (0.42, 1.9, ((0, 0.8), (0.35, 1.0), (0.7, 0.65), (1.0, 0.08))), (0.14, 4.2, ((0, 0.8), (0.5, 1.0), (1.0, 0.15))))):
        r = np.random.default_rng(seed)
        net, n = Netz(), blades
        a, q = r.uniform(0, 2 * math.pi, n), np.sqrt(r.random(n)) * spread
        foot = np.c_[q * np.cos(a), q * np.sin(a), np.full(n, -0.03)]
        dirs = a + r.normal(0, 0.9, n)
        lean = 0.10 + 0.55 * (q / spread) * r.uniform(0.4, 1.2, n) + np.abs(r.normal(0, 0.10, n))
        d = np.c_[np.cos(dirs) * lean, np.sin(dirs) * lean, np.ones(n)]
        ln = h * r.uniform(0.55, 1.12, n) * (1 - 0.25 * q / spread)
        up = np.c_[-np.cos(dirs), -np.sin(dirs), lean] + r.normal(0, 0.3, (n, 3))
        col = np.where(r.random(n) < 0.22, SPALTEN["stroh"][0], np.array(SPALTEN["halm"])[r.integers(2, size=n)])
        c = np.c_[np.clip(0.55 + 0.45 * q / spread, 0, 1) * r.uniform(0.85, 1, n), r.random(n), np.full(n, 0.35), r.random(n)]
        keep = np.arange(n) < n * part
        droop = r.uniform(0.05, 0.62, n) * (0.5 + 0.5 * ln / h)
        w = r.uniform(0.005, 0.0085, n) * wide
        out = unit(np.c_[np.cos(a) * 0.5, np.sin(a) * 0.5, np.ones(n)])
        strips(net, foot[keep], d[keep], up[keep], ln[keep], w[keep], prof, droop[keep], 0.30 if lod == 0 else None, col[keep], c[keep], 0.55, out[keep])
        m = ears if lod < 2 else ears // 2
        k = np.arange(ears)[:m]
        a2, q2 = r.uniform(0, 6.28, ears)[:m], r.uniform(0, 0.6, ears)[:m] * spread
        f2 = np.c_[q2 * np.cos(a2), q2 * np.sin(a2), np.zeros(m)]
        lean2 = r.uniform(0.05, 0.42, ears)[:m]
        d2 = np.c_[np.cos(a2) * lean2, np.sin(a2) * lean2, np.ones(m)]
        l2 = h * r.uniform(0.80, 1.18, ears)[:m]
        cc = np.c_[np.ones(m), r.random(ears)[:m], np.full(m, 0.4), r.random(ears)[:m]]
        up2 = np.c_[-np.cos(a2), -np.sin(a2), np.full(m, 0.1)]
        strips(net, f2, d2, up2, l2, np.full(m, 0.0045 * wide), ((0, 1), (0.5, 1), (1, 0.7)), np.full(m, 0.06), None, np.full(m, SPALTEN["stroh"][0]), cc, 0.5, unit(d2))
        tip = f2 + unit(d2) * l2[:, None] - UP * (0.06 * l2)[:, None]
        for turn in ((0, 1) if lod < 2 else (0,)): # Ähre als gekreuzte Streifen
            u3 = up2 if turn == 0 else np.cross(unit(d2), up2)
            strips(net, tip - unit(d2) * 0.03, d2, u3, r.uniform(0.13, 0.20, ears)[:m], np.full(m, 0.026 * (1 if lod < 2 else 1.4)), ((0, 0.35), (0.22, 0.9), (0.5, 1), (0.8, 0.7), (1, 0.12)), np.full(m, 0.30), None, np.full(m, SPALTEN["aehre"][0]), cc, 0.5, unit(d2 + up2 * 0.5))
        lods.append(("LOD%d" % lod, [("laub_palme", net)]))
    finish(name, dst, lods)


# --- Agave ------------------------------------------------------------------------------------------
def agave(name, dst):
    big = name == "agave_blau"
    n, L, W, cell = (50, 1.15, 0.20, 0) if big else (42, 0.62, 0.095, 1)
    lods = []
    for lod, (rows, sides, share) in enumerate(((16, 10, 1.0), (8, 6, 1.0), (5, 4, 0.75))):
        r = np.random.default_rng(6 if big else 7)
        net = Netz()
        for i in range(n):
            f = (i + 0.5) / n # 0 Herz, 1 außen
            a = i * 2.39996 + r.normal(0, 0.06)
            ln = L * (0.62 + 0.38 * min(1, f * 2.2)) * r.uniform(0.92, 1.05)
            el = math.radians(88 - 78 * f ** 1.05) + r.normal(0, 0.05)
            bend = r.normal(-0.10 + 0.40 * f, 0.10) # innen gerade, außen zurückgebogen
            wd = W * (0.62 + 0.38 * min(1, f * 1.8)) * r.uniform(0.92, 1.06)
            tone = r.random()
            if i % 4 == 3 and lod == 2:
                continue
            out = np.array([math.cos(a), math.sin(a), 0])
            p, d, side, up = rachis(out * 0.085 * L * (0.15 + f) + UP * (-0.045 * L + 0.13 * L * (1 - f)), a, el, bend, ln, 40, r)
            t = np.linspace(0, 1, rows) ** 0.92
            if lod == 0:
                t = np.r_[t[:-1], 0.975, 1.0]
            P, S, Q = along(p, t, 40), unit(along(side, t, 40)), unit(along(up, t, 40))
            w = wd / 2 * np.interp(t, [0, 0.10, 0.30, 0.55, 0.80, 0.95, 1], [0.80, 0.72, 0.80, 1.0, 0.66, 0.16, 0.008])
            thick = wd * np.interp(t, [0, 0.2, 0.7, 1], [0.42, 0.22, 0.10, 0.015])
            half = sides // 2
            x = np.linspace(-1, 1, half + 1)
            gutter = 0.34 # Rinne
            topz = gutter * x ** 2
            botz = gutter * x ** 2
            V, U, C = [], [], []
            for face in (0, 1):
                xs = x if face == 0 else x[::-1]
                g = gutter * xs ** 2
                off = -(1 - xs ** 2) ** 0.7 * face
                pt = P[:, None] + S[:, None] * (xs[None, :, None] * w[:, None, None]) + Q[:, None] * ((g[None] * w[:, None])[..., None] + (off[None] * thick[:, None])[..., None])
                V.append(pt)
                U.append(np.dstack([np.repeat(((cell + 0.5 + 0.492 * xs) / 2)[None], len(t), 0), np.repeat((1 - (0.003 + 0.994 * t))[:, None], half + 1, 1)]))
                ao = np.clip(0.35 + 0.65 * t * (0.6 + 0.4 * f) + 0.25 * f * t, 0, 1) * (1.0 if face == 0 else 0.72)
                C.append(np.dstack([np.repeat(ao[:, None], half + 1, 1), np.full((len(t), half + 1), tone), np.zeros((len(t), half + 1)), np.full((len(t), half + 1), tone)]))
            for face in (0, 1):
                v = V[face]
                nn = unit(np.cross(np.gradient(v, axis=1), np.gradient(v, axis=0)))
                want = Q[:, None] * (1 if face == 0 else -1)
                nn = np.where(np.sum(nn * want, 2, keepdims=True) < 0, -nn, nn)
                k, m = np.meshgrid(np.arange(len(t) - 1), np.arange(half), indexing="ij")
                s = half + 1
                i0 = (k * s + m).ravel()
                net.add(v.reshape(-1, 3), nn.reshape(-1, 3), U[face].reshape(-1, 2), C[face].reshape(-1, 4), np.c_[i0, i0 + 1, i0 + s, i0 + 1, i0 + s + 1, i0 + s])
            if lod == 0: # Randzähne
                tt = np.arange(0.12, 0.93, 0.042 if big else 0.06)
                e, sd, q = along(p, tt, 40), unit(along(side, tt, 40)), unit(along(up, tt, 40))
                dd = unit(along(d, tt, 40))
                ww = np.interp(tt, t, w)[:, None]
                size = (0.011 if big else 0.006)
                for sg in (-1, 1):
                    root = e + sd * sg * ww * 0.985 + q * gutter * ww * 0.97
                    v = np.stack([root - dd * size * 0.55, root + dd * size * 0.55, root + sd * sg * size * 1.25 + dd * size * 0.5 * sg * 0.6 + q * size * 0.3], 1)
                    uv = np.tile([[(cell + 0.998) / 2, 0.02]], (len(tt) * 3, 1))
                    net.add(v.reshape(-1, 3), np.repeat(unit(q + sd * sg * 0.5), 3, 0), uv, np.tile([0.9, 0.5, 0, 0.5], (len(tt) * 3, 1)), np.arange(len(tt) * 3))
        lods.append(("LOD%d" % lod, [("laub_agave", net)]))
    finish(name, dst, lods)


def palm_bark(src, dst):
    """Palmenrinde ohne die auffällige Narbe links: rechte Hälfte gespiegelt, bleibt in beiden Richtungen nahtlos."""
    for k in ("diff", "nor_gl", "arm"):
        a = np.asarray(Image.open(os.path.join(src, "bark", "palm_tree_bark_%s_2k.jpg" % k)).convert("RGB"))
        half = a[:, 1000:2024]
        flip = half[:, ::-1].copy()
        if k == "nor_gl":
            flip[..., 0] = 255 - flip[..., 0]
        Image.fromarray(np.concatenate([half, flip], 1)).save(os.path.join(dst, "palm_tree_bark_%s_2k.jpg" % k), quality=93)


def main(src, dst, *names):
    os.makedirs(dst, exist_ok=True)
    palm_bark(src, dst)
    names = names or list(PALMEN) + ANDERE
    tones = leaf_sheet(dst)
    frond_sheet(dst, tones)
    agave_sheet(dst)
    fruit_atlas(dst)
    for n in names:
        palm(n, dst) if n in PALMEN else grass(n, dst) if n.startswith("strand") else agave(n, dst)


if __name__ == "__main__":
    main(*sys.argv[1:])
