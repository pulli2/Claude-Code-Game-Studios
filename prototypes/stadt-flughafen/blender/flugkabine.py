"""Innenausbau der Flugzeuge: Kabinenschale, Gepäckfächer, Sitze, Bordküche, Toilette, Cockpit.

Bewegliche Teile sind eigene Objekte; ihre Bewegung legt src/flugzeug.gd nach dem Namen fest (tuer_, fach_, blende_, wctuer, cockpittuer,
hebel_, schalter_, steuer_, schirm_).
"""
import math

import numpy as np

from flugkern import *  # noqa: F403

HALF = math.pi / 2


def cloth(b, prof, w, mat, r=.03, cx=0.0, bulge=.012, T=None):
    """Polster: Seitenprofil [(y, z)] als geschlossener Umriss, Breite w, weich gerundete Seiten."""
    p = np.asarray(prof, float)
    c = p.mean(0)
    rows = []
    for t, k in ((-1, .86), (-.985, .94), (-.95, .985), (-.88, 1.0), (-.45, 1.0 + bulge), (0, 1.0 + bulge * 1.6), (.45, 1.0 + bulge), (.88, 1.0), (.95, .985), (.985, .94), (1, .86)):
        q = p + (c - p) * 0
        d = p - c
        l = np.maximum(np.linalg.norm(d, axis=1)[:, None], 1e-6)
        q = c + d * np.maximum((l - r * (1 - k) / .14) / l, .05) if k <= 1 else c + d * (1 + (k - 1) * .06 / l)
        rows.append([(cx + t * w / 2, a[0], a[1]) for a in q])
    q = Netz().loft(rows, mat)
    b.add(q, T)
    return b


def capsule(y0, z0, y1, z1, t0, t1, n=6):
    """Umriss eines Polsters entlang einer Strecke, Dicke t0 -> t1."""
    d = np.array([y1 - y0, z1 - z0])
    a = math.atan2(d[1], d[0])
    out = []
    for i in range(n + 1):
        q = a - HALF + math.pi * i / n
        out.append((y1 + t1 / 2 * math.cos(q), z1 + t1 / 2 * math.sin(q)))
    for i in range(n + 1):
        q = a + HALF + math.pi * i / n
        out.append((y0 + t0 / 2 * math.cos(q), z0 + t0 / 2 * math.sin(q)))
    return out


def seat_eco(stoff="sitz_blau", leder="sitz_leder", w=.48, screen=True, pitch=.80):
    """Economysitz; Ursprung am Boden, Blick nach +y."""
    b = Netz()
    cw = w - .055
    cloth(b, capsule(-.17, .405, .19, .445, .11, .13), cw, stoff, .045)
    lean = .22                                                          # Lehnenneigung
    y0, z0 = -.21, .47
    ln = .60
    y1, z1 = y0 - math.sin(lean) * ln, z0 + math.cos(lean) * ln
    cloth(b, capsule(y0, z0 - .02, y1, z1, .085, .07), cw, stoff, .035)
    cloth(b, capsule(y0 + .035, z0 + .06, y0 - .02, z0 + .24, .05, .035), cw * .62, stoff, .02)          # Lendenwulst
    hy, hz = y1 + .035, z1 - .09
    cloth(b, capsule(hy, hz, hy - math.sin(lean) * .20, hz + math.cos(lean) * .20, .07, .06), cw * .74, leder, .03)
    for sg in (-1, 1):
        T = at(sg * cw * .42, hy + .012, hz + .09, sg * .55, lean)
        b.add(Netz().rbox((0, 0, 0), (.09, .055, .20), leder, .026, 3), T)
    # Rückschale aus Kunststoff mit Bildschirm, Tisch und Tasche (nach hinten)
    Tb = at(0, y0, z0, 0, lean)                                         # z entlang der Lehne, -y nach hinten
    q = Netz()
    q.rbox((0, -.052, .30), (cw + .01, .03, .66), "sitz_schale", .014, 3)
    if screen:
        q.rbox((0, -.072, .49), (.27, .018, .18), "flug_dunkel", .008)
        q.flat([(-.12, -.0815, .41), (-.12, -.0815, .565), (.12, -.0815, .565), (.12, -.0815, .41)], "schirm_sitz", n=(0, -1, 0))
    q.rbox((0, -.075, .27), (cw * .92, .018, .235), "sitz_tisch", .008, 3)
    q.rbox((0, -.090, .375), (.05, .014, .022), "flug_grau", .005)
    P = [[(x, -.070 - .035 * math.sin(math.pi * min(1, t * .9 + .1)) * (1 - .55 * (2 * x / (cw * .9)) ** 4), -.02 + .17 * t) for t in np.linspace(0, 1, 6)] for x in np.linspace(-cw * .45, cw * .45, 9)]
    q.grid(np.array(P), "sitz_netz", flip=True)
    n = np.concatenate(q.N[-1:])
    if n[len(n) // 2][1] > 0:
        q.N[-1] *= -1
        q.F[-1] = q.F[-1][:, ::-1]
    q.rbox((.06, -.092, .07), (.21, .006, .16), "papier_bunt", .002)
    b.add(q, Tb)
    # Armlehnen, Gestell, Gurt
    for sg in (-1, 1):
        x = sg * (w / 2 - .006)
        b.rbox((x, -.03, .625), (.042, .40, .045), "sitz_schale", .016, 3)
        b.tube([(x, -.20, .61), (x, -.21, .50), (x, -.17, .40)], .016, "flug_grau", 8)
    b.rbox((0, 0, .345), (cw, .38, .03), "sitz_schale", .01)
    for y in (-.15, .15):
        b.tube([(-w / 2, y, .325), (w / 2, y, .325)], .021, "felge", 10)
    for x in (-w * .28, w * .28):
        b.tube([(x, .15, .32), (x, .20, .02)], .016, "felge", 8)
        b.tube([(x, -.15, .32), (x, -.24, .02)], .016, "felge", 8)
        b.tube([(x, -.13, .30), (x, .19, .05)], .010, "felge", 7)
        b.rbox((x, -.02, .012), (.045, .56, .022), "felge", .006)
    for sg in (-1, 1):
        P = np.array([[(sg * (cw * .47 - .19 * t), -.17 + .15 * t + e * .021, .512 + .012 * math.sin(math.pi * t) - .01 * abs(e)) for e in (-1, 0, 1)] for t in np.linspace(0, 1, 7)])
        t = Netz().grid(P, "gurt")
        b.grid(P, "gurt", flip=bool(np.concatenate(t.N)[4][2] < 0))
    b.rbox((0, -.02, .518), (.062, .05, .018), "flug_metall", .006)
    return b


def seat_business(w=.78):
    """Businesssitz mit Schale, Konsole und großem Bildschirm in der Rückseite."""
    b = Netz()
    lean = .26
    cw = .52
    x0 = -.08
    cloth(b, capsule(-.20, .42, .24, .46, .13, .15), cw, "sitz_creme", .05, x0)
    cloth(b, capsule(.27, .40, .30, .18, .08, .07), cw * .96, "sitz_creme", .03, x0)
    y0, z0 = -.24, .50
    y1, z1 = y0 - math.sin(lean) * .60, z0 + math.cos(lean) * .60
    for i in range(4):                                                  # Pfeifen quer
        t0, t1 = i / 4, (i + 1) / 4
        cloth(b, capsule(y0 + (y1 - y0) * t0, z0 + (z1 - z0) * t0 + .012, y0 + (y1 - y0) * t1, z0 + (z1 - z0) * t1 - .012, .12 - .01 * i, .12 - .01 * i), cw, "sitz_creme", .035, x0)
    cloth(b, capsule(y1 + .05, z1 - .12, y1 + .01, z1 + .07, .08, .07), cw * .70, "sitz_navy", .03, x0)
    # Schale: hinten und seitlich herumgezogen
    out = []
    for t in np.linspace(0, 1, 25):
        a = math.pi * t
        x = -(w / 2 - .02) * math.copysign(abs(math.cos(a)) ** .35, math.cos(a))
        y = .10 - .62 * math.sin(a) ** .45
        hh = .66 + .60 * min(1, max(0, (.02 - y) / .40)) ** 1.0
        out.append((x, y, hh))
    ring = []
    for x, y, hh in out:
        cx, cy = x * .93, y + .035
        ring.append([(x, y, .04), (x, y, hh - .02), (x * .99, y + .008, hh), (cx, cy, hh), (cx * .99, cy + .006, hh - .02), (cx, cy, .04)])
    P = np.array(ring)
    t = Netz().grid(P, "sitz_schale")
    N = np.concatenate(t.N).reshape(P.shape)
    fl = bool(N[12, 0][1] > 0)
    b.grid(P[:, :2], "sitz_schale", flip=fl)
    b.grid(P[:, 1:5], "eiche_dunkel", flip=fl)
    b.grid(P[:, 4:], "sitz_filz", flip=fl)
    for j in (0, -1):
        b.flat(list(P[j]), "eiche_dunkel", n=(0, 1, 0))
    b.rbox((w / 2 - .115, -.02, .60), (.15, .56, .05), "eiche_dunkel", .015, 3)
    b.rbox((w / 2 - .115, -.02, .31), (.13, .52, .54), "sitz_schale", .01)
    b.rbox((-w / 2 + .055, .0, .60), (.045, .42, .045), "sitz_creme", .018, 3)
    b.rbox((w / 2 - .115, .12, .628), (.07, .11, .012), "flug_dunkel", .004)
    b.rbox((x0, 0, .30), (cw, .46, .10), "sitz_schale", .02)
    b.rbox((x0, 0, .13), (cw * .7, .40, .26), "flug_dunkel", .02)
    b.rbox((0, -.505, .93), (.50, .02, .31), "flug_dunkel", .008)
    b.flat([(-.23, -.516, .80), (-.23, -.516, 1.06), (.23, -.516, 1.06), (.23, -.516, .80)], "schirm_sitz", n=(0, -1, 0))
    b.rbox((x0 + .06, -.14, .60), (.30, .11, .26), "stoff_kissen", .05, 4, at(0, 0, 0))
    return b


def seat_pilot():
    b = Netz()
    lean = .17
    cloth(b, capsule(-.19, .43, .20, .46, .11, .13), .47, "sitz_pilot", .045)
    cloth(b, capsule(.10, .43, .26, .44, .10, .09), .16, "sitz_pilot", .03, -.15)
    y0, z0 = -.24, .50
    y1, z1 = y0 - math.sin(lean) * .56, z0 + math.cos(lean) * .56
    cloth(b, capsule(y0, z0, y1, z1, .10, .08), .46, "sitz_pilot", .04)
    for sg in (-1, 1):
        cloth(b, capsule(y0 + .04, z0 + .02, y1 + .05, z1 - .10, .06, .05), .06, "sitz_pilot", .02, sg * .21)
        b.rbox((sg * .275, -.06, .66), (.055, .36, .05), "sitz_leder", .02, 3)
        b.tube([(sg * .275, -.24, .66), (sg * .25, -.28, .60)], .018, "flug_grau", 8)
        b.tube([(sg * .14, y0 + .07, z0 + .08), (sg * .13, y1 + .06, z1 - .03), (sg * .10, y1 - .05, z1 + .03)], .013, "gurt", 6)
    cloth(b, capsule(y1 + .01, z1 + .06, y1 - .02, z1 + .20, .08, .07), .27, "sitz_pilot", .03)
    b.tube([(0, y1 - .02, z1 - .05), (0, y1 - .02, z1 + .10)], .016, "felge", 8)
    b.rbox((0, 0, .27), (.40, .03, .50), "flug_grau", .012, 2, at(0, y0 - .055, z0, 0, lean))
    b.rbox((0, 0, .34), (.44, .44, .06), "flug_grau", .015)
    b.rbox((0, -.02, .20), (.18, .26, .26), "flug_grau", .02)
    for x in (-.16, .16):
        b.rbox((x, -.02, .02), (.05, .80, .04), "felge", .008)
    b.rbox((0, -.02, .06), (.40, .34, .05), "flug_grau", .01)
    return b


def trolley():
    b = Netz()
    b.rbox((0, 0, .54), (.29, .78, .94), "flug_metall", .012)
    for sg in (-1, 1):
        b.rbox((0, sg * .388, .52), (.26, .012, .84), "kabine_wand", .005)
        b.rbox((0, sg * .40, .93), (.16, .018, .035), "kabine_rot", .006)
        for i in range(7):
            b.rbox((0, sg * .396, .28 + i * .035), (.18, .004, .010), "flug_spalt", .001)
    b.rbox((0, 0, 1.02), (.30, .80, .018), "flug_grau", .006)
    for x in (-.12, .12):
        for y in (-.33, .33):
            b.revolve([(.001, -.014), (.04, -.014), None, (.04, -.014), (.04, .014), None, (.04, .014), (.001, .014)], "reifen", 14, "x", (x, y, .04))
    return b


def teile():
    """Einzelteile, die Godot mehrfach aufstellt."""
    return {"sitz_eco_blau": seat_eco("sitz_blau"), "sitz_eco_koralle": seat_eco("sitz_grau", "sitz_koralle"), "sitz_eco_gruen": seat_eco("sitz_gruen", "sitz_leder", .46, False),
            "sitz_business": seat_business(), "sitz_pilot": seat_pilot(), "sitz_klein": seat_eco("sitz_creme", "sitz_creme", .50, False), "servierwagen": trolley()}


# ---- Kabinenschale --------------------------------------------------------------------------------------------------
def inner(r, d):
    def S(s, v):
        P, N = surface(r.S, np.asarray(s, float).ravel(), np.asarray(v, float).ravel())
        return P - N * d
    return S


def half_width(r, s, z, d):
    """Halbe lichte Breite in der Höhe z (relativ zur Rumpfachse)."""
    v = r.v_at(s, z)
    P, N = surface(r.S, np.array([s]), np.array([v]))
    return float(abs((P - N * d)[0, 0]))


def section(r, s, z0, d, n=40, gap=0.0):
    """Innerer Querschnitt oberhalb von z0 als Punktliste (x, z) von rechts unten über oben nach links unten."""
    v = r.v_at(s, z0)
    vs = np.linspace(v, -v, n)
    P, N = surface(r.S, np.full(n, s), vs)
    P = P - N * (d + gap)
    return [(p[0], p[2]) for p in P]


def bulkhead(b, r, s, th, z0, d, mat, door=None, mat2=None, zc=0.0):
    """Trennwand mit Türausschnitt (x0, x1, Höhe über z0)."""
    p = section(r, s, z0, d)
    y = r.sc - s
    zf = r.zc + z0
    pts = list(p)
    if door:
        pts += [(door[0], zf), (door[0], zf + door[2]), (door[1], zf + door[2]), (door[1], zf)]
    F = [(q[0], y, q[1]) for q in pts]
    b.flat(F, mat, n=(0, 1, 0))
    b.flat([(q[0], y - th, q[2]) for q in F], mat2 or mat, n=(0, -1, 0))
    if door:
        for a, c, n in ((pts[-4], pts[-3], (1, 0, 0)), (pts[-3], pts[-2], (0, 0, -1)), (pts[-2], pts[-1], (-1, 0, 0))):
            b.flat([(a[0], y, a[1]), (c[0], y, c[1]), (c[0], y - th, c[1]), (a[0], y - th, a[1])], "flug_metall", n=n)
    return b


def cabin(B, A, r, wins, panes, info):
    """Verkleidung, Boden, Decke, Fächer. A['kabine']: s0, s1, d (Wandstärke), Fächer."""
    K = A["kabine"]
    d, fl = K["d"], A["boden"]
    HULL[:] = [r, d + .01]
    zf = r.zc + fl
    s0, s1 = K["s0"], K["s1"]
    b = Netz()
    vb = math.radians(K.get("winkel", 132)) * r.R
    holes, out = [], []
    for s, sg, l in wins:
        if s0 < s < s1:
            g = grow(l, .035)
            holes.append(g)
            b.rim(r.S, l, -.028, -d, "kabine_wand", loop2=g)
    for t in A["tueren"]:
        holes.append(t["loop"])
        b.rim(r.S, t["loop"], 0, -d, "flug_metall")
    us = np.arange(s0, s1 + .4, .5)
    us[-1] = s1
    b.skin(r.S, us, np.linspace(-vb, vb, 45), "kabine_wand", holes, flip=True, offset=d)
    # Fensterrahmen als feine Wulst
    for s, sg, l in wins:
        if s0 < s < s1:
            q = grow(l, .035)
            P, N = surface(r.S, np.array([p[0] for p in q]), np.array([p[1] for p in q]))
            Q, M = surface(r.S, np.array([p[0] for p in grow(l, .06)]), np.array([p[1] for p in grow(l, .06)]))
            g = np.stack([P - N * d, P - N * (d + .010), Q - M * (d + .008), Q - M * d])
            t = Netz().grid(g, "kabine_wand", cv=True)
            b.grid(g, "kabine_wand", cv=True, flip=bool((np.concatenate(t.N).reshape(4, -1, 3)[1:3].mean((0, 1)) * N.mean(0)).sum() > 0))
    # Sockelverkleidung und Boden
    ss = np.arange(s0, s1 + .5, .5)
    ss[-1] = s1
    hw = [half_width(r, s, fl + .02, d) + .02 for s in ss]
    G = K["gang"]                                                       # Gänge [(x0, x1)]
    xs = sorted({x for g in G for x in g})
    cols = [-9.0] + xs + [9.0]
    for i in range(len(cols) - 1):
        a, c = cols[i], cols[i + 1]
        m = "kabine_gang" if any(abs(a - g[0]) < 1e-6 for g in G) else "kabine_boden"
        P = np.array([[(max(-w, min(w, x)), r.sc - s, zf) for x in (a, c)] for s, w in zip(ss, hw)])
        b.grid(P, m, flip=bool(np.concatenate(Netz().grid(P, m).N)[0][2] < 0), uv=np.stack([P[..., 0], P[..., 1]], 2))
    for sg in (-1, 1):
        P = np.array([[(sg * (w - .015), r.sc - s, zf + z) for z in (0, .10)] for s, w in zip(ss, hw)])
        t = Netz().grid(P, "sitz_schale")
        b.grid(P, "sitz_schale", flip=bool(np.concatenate(t.N)[0][0] * sg > 0))
    for q in K.get("nass", []):                                         # Küchenboden
        w = min(half_width(r, s, fl + .02, d) for s in q)
        b.flat([(-w, r.sc - q[0], zf + .004), (w, r.sc - q[0], zf + .004), (w, r.sc - q[1], zf + .004), (-w, r.sc - q[1], zf + .004)], "kabine_vinyl", n=(0, 0, 1))
    # Trennwände
    for q in A["waende"]:
        bulkhead(b, r, q["s"], .05, fl, d - .02, q.get("mat", "kabine_wand"), q.get("tuer"), q.get("mat2"))
        if q.get("blatt"):                                              # Cockpittür, schlägt in die Kabine auf
            x0, x1, hh = q["tuer"]
            t = Netz().rbox(((x1 - x0) / 2, 0, hh / 2), (x1 - x0 - .012, .035, hh - .012), "kabine_wand", .008)
            for e in (-1, 1):
                t.rbox((x1 - x0 - .07, e * .025, 1.0), (.05, .016, .14), "flug_metall", .006)
                t.rbox(((x1 - x0) / 2, e * .019, .28), (.40, .005, .18), "flug_grau", .002)
                t.revolve([(.0005, .03), (.009, .028), (.012, .017)] if e > 0 else [(.012, -.017), (.009, -.028), (.0005, -.03)], "flug_dunkel", 12, "y", ((x1 - x0) / 2, 0, 1.55))
            B.put("cockpittuer", t, at(x0, r.sc - q["s"] - .025, zf), local=True)
    B.put("kabine", b)
    # Decke und Gepäckfächer
    c = Netz()
    for z in K["zonen"]:                                                # Decke: Mittelbahn mit Lichtvouten, (s0, s1, halbe Breite, Höhe)
        ys = (r.sc - z["s0"], r.sc - z["s1"])
        for cx, w, hh in z["decke"]:
            P = np.array([[(cx + w * math.sin(a), y, zf + hh - .10 * (1 - math.cos(a * .9)) * w / .5) for y in ys] for a in np.linspace(-1, 1, 13)])
            c.grid(P, "kabine_decke", flip=bool(np.concatenate(Netz().grid(P, "x").N)[12][2] > 0))
            for sg in (-1, 1):                                          # Lichtband an der Kante
                a = P[0] if sg < 0 else P[-1]
                q = [tuple(a[0]), tuple(a[1]), tuple(a[1] + np.array([sg * .06, 0, -.018])), tuple(a[0] + np.array([sg * .06, 0, -.018]))]
                c.flat(q, "kabine_licht", n=(0, 0, -1))
    B.put("kabinendecke", c)
    if K["zonen"] and K.get("fach"):
        _bins(B, A, r, K, zf)
    # Blenden
    for i, (s, sg, l) in enumerate(wins):
        if not s0 + .3 < s < s1 - .3:
            continue
        q = Netz()
        g = grow(l, .022)
        q.skin(r.S, [min(p[0] for p in g), max(p[0] for p in g)], np.linspace(min(p[1] for p in g), max(p[1] for p in g), 6), "kabine_blende", outline=[g], offset=d - .028, flip=True)
        P, N = surface(r.S, np.array([s]), np.array([np.mean([p[1] for p in g]) + (.0) * sg]))
        up = np.array([0, 0, 1.0]) - N[0] * N[0][2]
        up /= np.linalg.norm(up)
        T = np.eye(4)
        T[:3, 0], T[:3, 1], T[:3, 2] = (0, 1, 0), np.cross(up, (0, 1, 0)), up
        T[:3, 3] = P[0] - N[0] * (d - .028)
        h_ = max(p[1] for p in l) - min(p[1] for p in l)
        q.rbox((0, 0, 0), (.10, .012, .016), "kabine_wand", .005, 2, T @ at(0, sg * -.012, -h_ / 2 + .025))
        n = Netz().add(q, np.linalg.inv(T))
        T[:3, 3] += up * (h_ + .012)                                    # Ruhelage: hochgeschoben in der Wand
        B.put(f"blende_{i}", n, T, local=True)
    info["blende"] = round(A["fenster"][1] + .012, 3)


def _bins(B, A, r, K, zf):
    """Gepäckfächer: feste Gehäuse je Zone, Klappen als bewegliche Teile."""
    k = 0
    body = Netz()
    for z in K["zonen"]:
        n = max(1, round((z["s1"] - z["s0"]) / K["fachlaenge"]))
        L = (z["s1"] - z["s0"]) / n
        for f in z["faecher"]:                                          # (x_außen, x_innen, z_unten, z_oben, Seite)
            xo, xi, z0, z1, sg = f[:5]
            xt = f[5] if len(f) > 5 else xo                             # Rückwand oben, folgt der Rumpfwölbung
            X = lambda x: sg * x if sg else x
            ys = (r.sc - z["s0"], r.sc - z["s1"])
            sign = -1 if xi < xo else 1                                 # Richtung zum Gang (vor Spiegelung)
            # Unterseite mit Serviceleiste
            pr = [(xo, z0 + .03), (xo + sign * .10, z0), (xi - sign * .10, z0), (xi - sign * .03, z0 + .012), (xi, z0 + .04)]
            P = np.array([[(X(x), y, zf + q) for y in ys] for x, q in pr])
            body.grid(P, "kabine_wand", flip=bool(np.concatenate(Netz().grid(P, "x").N)[4][2] > 0))
            top = [(xi + -sign * .02, z1), (xi - sign * .10, z1 + .05), (xi - sign * .22, z1 + .07)]
            P = np.array([[(X(x), y, zf + q) for y in ys] for x, q in top])
            t = Netz().grid(P, "x")
            body.grid(P, "kabine_wand", flip=bool(np.concatenate(t.N)[0][0] * (sg or 1) * sign < 0))
            body.flat([(X(xo), ys[0], zf + z0 + .035), (X(xi - sign * .02), ys[0], zf + z0 + .055), (X(xi - sign * .02), ys[1], zf + z0 + .055), (X(xo), ys[1], zf + z0 + .035)], "sitz_filz", n=(0, 0, 1))
            body.flat([(X(xo), ys[0], zf + z0 + .035), (X(xt), ys[0], zf + z1 + .06), (X(xt), ys[1], zf + z1 + .06), (X(xo), ys[1], zf + z0 + .035)], "sitz_filz", n=(sign * (sg or 1), 0, 0))
            for i in range(n + 1):
                y = r.sc - (z["s0"] + i * L)
                q = [(X(xo), y, zf + z0 + .03), (X(xi), y, zf + z0 + .04), (X(xi - sign * .015), y, zf + z1), (X(xi - sign * .15), y, zf + z1 + .06), (X(xt), y, zf + z1 + .06)]
                for e in (-1, 1):
                    body.flat([(p[0], p[1] + e * .008, p[2]) for p in q], "kabine_wand", n=(0, e, 0))
                body.flat([(q[1][0], y - .008, q[1][2]), (q[1][0], y + .008, q[1][2]), (q[2][0], y + .008, q[2][2]), (q[2][0], y - .008, q[2][2])], "kabine_wand", n=(sign * (sg or 1), 0, 0))
            xm = (xo + xi) / 2
            ns = max(1, round((z["s1"] - z["s0"]) / .80))
            for i in range(ns):                                         # Leselampen, Düsen, Hinweise
                y = r.sc - (z["s0"] + (i + .5) * (z["s1"] - z["s0"]) / ns)
                body.rbox((X(xm), y, zf + z0 - .004), (.30, .17, .014), "flug_grau", .005)
                for j in (-1, 0, 1):
                    body.revolve([(.0005, -.016), (.017, -.013), (.021, .0)], "sitz_schale", 12, "z", (X(xm + j * .085), y + .04, zf + z0 - .009))
                    body.revolve([(.0005, -.014), (.015, -.013)], "kabine_licht", 10, "z", (X(xm + j * .085), y - .035, zf + z0 - .006))
            for i in range(n):                                          # Klappen: gewölbt, Band oben
                q = Netz()
                L2 = L - .02
                P = []
                for t in np.linspace(0, 1, 9):
                    zz = -(z1 - z0 - .045) * t
                    xx = sign * (.035 * math.sin(math.pi * t) + .0)
                    P.append([(X(1) * xx if sg else xx, e * L2 / 2, zz) for e in (-1, 1)])
                P = np.array(P)
                sx = sign * (sg or 1)
                q.grid(P, "kabine_wand", flip=bool(np.concatenate(Netz().grid(P, "x").N)[8][0] * sx < 0))
                In = P - np.array([sx * .018, 0, 0])
                q.grid(In, "kabine_wand", flip=bool(np.concatenate(Netz().grid(In, "x").N)[8][0] * sx > 0))
                for e in (0, 1):
                    q.flat([tuple(p) for p in P[:, e]] + [tuple(p) for p in In[::-1, e]], "kabine_wand", n=(0, -1 if e == 0 else 1, 0))
                q.flat([tuple(P[-1, 0]), tuple(P[-1, 1]), tuple(In[-1, 1]), tuple(In[-1, 0])], "kabine_wand", n=(0, 0, -1))
                q.rbox((sx * .022, 0, -(z1 - z0 - .045) * .88), (.012, .16, .035), "flug_metall", .005)
                T = at(X(xi - sign * .012), r.sc - (z["s0"] + (i + .5) * L), zf + z1)
                B.put(f"fach_{'p' if sx > 0 else 'm'}_{k}", q, T, local=True)
                k += 1
    B.put("faecher", body)


HULL = [None, 0.0]                                                      # Rumpf und Wandstärke, an die Einbauten angepasst werden


def fit(b):
    """Schmiegt Einbauten seitlich an die Rumpfwölbung, damit keine Ecke durch die Außenhaut ragt."""
    r, d = HULL
    for V in b.V:
        for p in V:
            s = r.sc - p[1]
            z = p[2] - r.zc
            q = math.sqrt(max(0, s))
            m = float(r.mid(q))
            h = (float(r.top(q)) - m if z > m else m - float(r.bot(q))) - d
            w = (float(r.wid(q)) - d) * math.sqrt(max(0.0, 1 - ((z - m) / h) ** 2))
            p[0] = max(-w, min(w, p[0]))
    return b


def galley(B, name, x0, x1, y, z, h, face=-1, d=.62):
    """Bordküche: Rückseite an y, Front zeigt in Richtung face (y-Achse)."""
    b = Netz()
    w = x1 - x0
    yf = y + face * d
    ym = (y + yf) / 2
    b.rbox(((x0 + x1) / 2, y + face * .02, z + h / 2), (w, .04, h), "kabine_wand", .006)
    for x in (x0 + .012, x1 - .012):
        b.rbox((x, ym, z + h / 2), (.024, d, h), "kabine_wand", .006)
    b.rbox(((x0 + x1) / 2, ym, z + 1.045), (w - .03, d, .035), "flug_metall", .008)
    b.rbox(((x0 + x1) / 2, ym, z + 1.52), (w - .03, d - .06, .022), "flug_metall", .004)
    b.rbox(((x0 + x1) / 2, ym, z + h - .02), (w - .03, d - .02, .03), "kabine_wand", .004)
    n = max(1, int((w - .05) / .31))
    p = (w - .05) / n
    for i in range(n):
        x = x0 + .025 + (i + .5) * p
        b.rbox((x, ym + face * .02, z + .53), (p - .015, d - .06, .96), "flug_metall", .01)                  # Wagenfächer
        b.rbox((x, yf - face * .012, z + .53), (p - .03, .012, .92), "kabine_wand", .004)
        b.rbox((x, yf, z + .93), (.13, .022, .035), "kabine_rot", .007)
        b.rbox((x + p * .38, yf + face * .005, z + 1.02), (.03, .02, .05), "kabine_rot", .006)
        b.rbox((x, ym, z + 1.78), (p - .012, d - .06, .46), "flug_metall", .006)                              # Oberschränke
        b.rbox((x, yf - face * .03, z + 1.78), (p - .03, .014, .43), "kabine_wand", .005)
        b.rbox((x, yf - face * .018, z + 1.63), (.07, .02, .03), "flug_metall", .006)
        if i % 2 == 0:                                                  # Kaffeemaschine
            b.rbox((x, ym - face * .05, z + 1.28), (.24, .40, .40), "flug_metall", .012)
            b.rbox((x, ym + face * .155, z + 1.40), (.21, .012, .12), "flug_dunkel", .004)
            for j in range(3):
                b.rbox((x - .06 + j * .06, ym + face * .163, z + 1.41), (.022, .006, .022), "leucht_gruen_klein" if j == 0 else "flug_grau", .003)
            b.revolve([(.001, .0), (.055, .0), None, (.055, .0), (.062, .06), (.052, .15), (.038, .17)], "flug_metall", 18, "z", (x, ym + face * .20, z + 1.065))
        else:                                                           # Ofen
            b.rbox((x, ym - face * .02, z + 1.29), (.27, .46, .43), "flug_metall", .012)
            b.rbox((x, ym + face * .212, z + 1.27), (.22, .010, .26), "flug_dunkel", .006)
            b.rbox((x, ym + face * .225, z + 1.42), (.18, .02, .022), "flug_metall", .008)
            b.rbox((x, ym + face * .214, z + 1.465), (.10, .008, .03), "leucht_gruen_klein", .002)
    B.put(name, fit(b))


def lavatory(B, i, x0, x1, y0, y1, z, h, door):
    """Toilettenzelle; door: 'x+' oder 'x-' oder 'y+' oder 'y-' (Seite der Tür). y0 < y1."""
    b = Netz()
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    t = .03
    dw, dh = .58, 1.86
    for ax, s in (("x", -1), ("x", 1), ("y", -1), ("y", 1)):
        isd = door == ax + ("+" if s > 0 else "-")
        if ax == "x":
            p, a, c, n = x1 if s > 0 else x0, y0, y1, (s, 0, 0)
            F = lambda u, v, o, p=p, s=s: (p - s * o, u, z + v)
        else:
            p, a, c, n = y1 if s > 0 else y0, x0, x1, (0, s, 0)
            F = lambda u, v, o, p=p, s=s: (u, p - s * o, z + v)
        m = (a + c) / 2
        o = [(a, 0), (m - dw / 2, 0), (m - dw / 2, dh), (m + dw / 2, dh), (m + dw / 2, 0), (c, 0), (c, h), (a, h)] if isd else [(a, 0), (c, 0), (c, h), (a, h)]
        b.flat([F(u, v, 0) for u, v in o], "kabine_wand", n=n)
        b.flat([F(u, v, t) for u, v in o], "kabine_wc", n=tuple(-q for q in n))
        if isd:
            e = [(m - dw / 2, 0), (m - dw / 2, dh), (m + dw / 2, dh), (m + dw / 2, 0)]
            for g, k, nn in ((0, 1, 1), (1, 2, 0), (2, 3, -1)):
                nv = (0, 0, -1) if nn == 0 else ((0, nn, 0) if ax == "x" else (nn, 0, 0))
                b.flat([F(*e[g], 0), F(*e[k], 0), F(*e[k], t), F(*e[g], t)], "flug_metall", n=nv)
            q = Netz()
            q.rbox((dw / 2, 0, dh / 2 - .005), (dw - .012, .028, dh - .02), "kabine_wand", .006)
            for sg in (-1, 1):
                q.rbox((dw - .07, sg * .02, 1.02), (.05, .014, .13), "flug_metall", .006)
                q.rbox((dw / 2, sg * .015, .22), (.34, .006, .14), "flug_grau", .002)
                for k in range(6):
                    q.rbox((dw / 2, sg * .019, .17 + k * .02), (.31, .003, .006), "flug_spalt", .001)
            q.rbox((dw / 2, .017, 1.58), (.13, .006, .13), "tafel_blau", .003)
            text(q, "WC", "BebasNeue", .085, "flug_weiss", at(dw / 2, .0235, 1.548, math.pi), 0)
            rot = {"y+": 0, "y-": math.pi, "x+": -HALF, "x-": HALF}[door]
            org = {"y+": (m - dw / 2, y1 - .015), "y-": (m + dw / 2, y0 + .015), "x+": (x1 - .015, m + dw / 2), "x-": (x0 + .015, m - dw / 2)}[door]
            B.put(f"wctuer_{i}", q, at(org[0], org[1], z, rot), local=True)
    b.flat([(x0, y0, z + h), (x1, y0, z + h), (x1, y1, z + h), (x0, y1, z + h)], "kabine_wand", n=(0, 0, 1))
    b.flat([(x0, y0, z + h - .02), (x1, y0, z + h - .02), (x1, y1, z + h - .02), (x0, y1, z + h - .02)], "kabine_wc", n=(0, 0, -1))
    b.flat([(x0, y0, z + .006), (x1, y0, z + .006), (x1, y1, z + .006), (x0, y1, z + .006)], "kabine_vinyl", n=(0, 0, 1))
    b.rbox((cx, cy, z + h - .035), (.34, .34, .02), "kabine_licht", .01)
    # Schale, Waschtisch und Spiegel an der Wand gegenüber der Tür
    rot = {"y+": 0, "y-": math.pi, "x+": -HALF, "x-": HALF}[door]
    W, D = (x1 - x0, y1 - y0) if door[0] == "y" else (y1 - y0, x1 - x0)
    q = Netz()
    yb = -D / 2 + t
    q.rbox((-W * .20, yb + .10, .60), (.46, .20, .34), "kabine_wc", .03, 3)
    R = lambda a, c, zz, yy: [(-W * .20 + a * math.cos(TAU * i / 28), yb + yy + c * math.sin(TAU * i / 28), zz) for i in range(28)]
    q.loft([R(.10, .12, 0, .30), R(.13, .16, .20, .32), R(.19, .23, .40, .36), R(.195, .235, .43, .36), R(.14, .17, .43, .37), R(.12, .15, .32, .37), R(.05, .06, .24, .37)], "flug_metall", True, True)
    q.rbox((W * .26, yb + .16, .82), (W * .44, .30, .05), "kabine_vinyl", .015, 3)
    q.rbox((W * .26, yb + .12, .42), (W * .42, .22, .74), "kabine_wc", .02)
    R = lambda a, zz: [(W * .26 + a * math.cos(TAU * i / 24), yb + .17 + a * .72 * math.sin(TAU * i / 24), zz) for i in range(24)]
    q.loft([R(.125, .846), R(.13, .85), R(.115, .85), R(.085, .80), R(.02, .785)], "flug_metall", False, True)
    q.tube([(W * .26, yb + .04, .84), (W * .26, yb + .04, .95), (W * .26, yb + .08, .985), (W * .26, yb + .14, .965)], .010, "hydraulik", 10)
    q.rbox((W * .10, yb + .012, 1.45), (W * .72, .012, .70), "spiegel", .004)
    q.rbox((W * .10, yb + .02, 1.83), (W * .6, .04, .035), "kabine_licht", .008)
    q.rbox((W * .42, yb + .05, 1.10), (.12, .08, .20), "flug_metall", .008)
    b.add(q, at(cx, cy, z, rot))
    B.put(f"toilette_{i}", fit(b))


# ---- Cockpit ------------------------------------------------------------------------------------------------------------
def quad(b, c, w, h, T, mat):
    """Bildschirmfläche mit UV von 0 bis 1; T: x rechts, z oben, Betrachter bei -y."""
    P = [(c[0] + e * w / 2, c[1], c[2] + f * h / 2) for e, f in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    q = Netz()
    q.raw(P, [(0, -1, 0)] * 4, [(0, 0), (1, 0), (1, 1), (0, 1)], [(0, 1, 2), (0, 2, 3)], mat)
    b.add(q, T)
    return b


def knobs(b, x0, x1, z0, z1, nx, nz, T, seed=0, kind=None):
    """Tastenfeld aus Druckknöpfen, Kippschaltern und Drehreglern auf einer Platte (Front -y)."""
    r = np.random.default_rng(seed)
    px, pz = (x1 - x0) / nx, (z1 - z0) / nz
    q = Netz()
    for i in range(nx):
        for j in range(nz):
            x, z = x0 + (i + .5) * px, z0 + (j + .5) * pz
            k = kind or r.choice(["taste", "taste", "taste", "kipp", "dreh", "leer"], p=[.3, .15, .15, .15, .15, .10])
            s = min(px, pz)
            if k == "taste":
                q.rbox((x, -.005, z), (px * .70, .012, pz * .62), "cockpit_taste", .002, 1)
                if r.random() < .30:
                    q.rbox((x, -.0115, z + pz * .10), (px * .42, .002, pz * .12), r.choice(["leucht_gruen_klein", "leucht_weiss_klein", "leucht_amber_klein"], p=[.45, .35, .2]), .0005, 1)
            elif k == "kipp":
                q.revolve([(s * .24, 0), (s * .24, -.006), None, (s * .24, -.006), (.0005, -.007)][::-1], "flug_metall", 10, "y", (x, 0, z))
                q.tube([(x, -.005, z), (x, -.026, z + (.008 if r.random() < .5 else -.008))], [.003, .0045], "flug_metall", 7)
            elif k == "dreh":
                q.revolve([(.0005, -.022), (s * .22, -.022), None, (s * .22, -.022), (s * .25, -.004), (s * .33, 0)], "cockpit_schwarz", 14, "y", (x, 0, z))
                q.rbox((x, -.023, z + s * .11), (.003, .003, s * .2), "schalter_weiss", .0005, 1)
            if k != "leer":
                q.rbox((x, -.0008, z - pz * .42), (px * .5, .0015, pz * .035), "schalter_weiss", .0004, 1)
    b.add(q, T)
    return b


def cockpit(B, A, r, panes, info):
    """Cockpit um den Augpunkt herum. A['cockpit']: s_auge, boden (relativ zur Rumpfachse), xp, hw (halbe Pultbreite), art."""
    C = A["cockpit"]
    d = C.get("d", .07)
    zf = r.zc + C["boden"]
    ye = r.sc - C["s_auge"]
    e = C.get("auge", 1.17)
    hw, xp = C["hw"], C["xp"]
    O = at(0, ye, zf)                                                   # Bezug: Boden unter dem Augpunkt
    s0, s1 = C["s0"], C["s1"]
    b = Netz()
    vb = math.radians(C.get("winkel", 140)) * r.R
    us = np.linspace(s0, s1, max(8, int((s1 - s0) / .22)))
    b.skin(r.S, us, np.linspace(-vb, vb, 41), "cockpit_grau", [grow(p, .012) for p in panes], flip=True, offset=d)
    for p in panes:
        b.rim(r.S, p, -.03, -d, "cockpit_schwarz", loop2=grow(p, .012))
    ss = np.linspace(max(s0 + .02, .25), s1 + .02, 10)
    w = []
    for s in ss:
        try:
            w.append(half_width(r, s, C["boden"] + .02, d) + .02)
        except ValueError:
            w.append(.05)
    P = np.array([[(-q, r.sc - s, zf), (q, r.sc - s, zf)] for s, q in zip(ss, w)])
    b.grid(P, "cockpit_boden", flip=bool(np.concatenate(Netz().grid(P, "x").N)[0][2] < 0), uv=P[..., :2])
    B.put("cockpitschale", b)
    # Hauptpult
    p = Netz()
    y0 = C.get("pult", .74)
    zt = e - C.get("sicht", .13)                                        # Oberkante Blendschutz
    tilt = -.24
    Tp = O @ at(0, y0, zt - .06, 0, tilt)                               # Pultfläche: Ursprung Oberkante Mitte, Front -y
    ph = C.get("pulthoehe", .40)
    p.rbox((0, .03, -ph / 2), (hw * 2, .06, ph), "cockpit_grau", .012, 2, Tp)
    # Blendschutz: weich gebogen, folgt der Pultbreite
    dep = C.get("blend", .42)
    P = []
    for t in np.linspace(-1, 1, 25):
        fall = .05 * abs(t) ** 4 + .012 * (1 - abs(t))
        x = t * (hw + .015)
        P.append([(x, -.10, -.050 - fall), (x, -.115, -.028 - fall), (x, -.10, -.006 - fall), (x, .06, .0 - fall * .8), (x, dep * (1 - .22 * t * t), -.035 - fall)])
    P = np.array(P)
    t = Netz().grid(P, "x")
    p.add(Netz().grid(P, "cockpit_schwarz", flip=bool(np.concatenate(t.N)[13 * 5 + 3][2] < 0)), O @ at(0, y0, zt))
    p.rbox((0, -.062, -.052), (hw * 1.96, .085, .085), "cockpit_schwarz", .012, 2, O @ at(0, y0, zt - .022))
    knobs(p, -.30 * min(1, hw), .30 * min(1, hw), -.085, -.018, 9, 1, O @ at(0, y0 - .105, zt - .022), 3)
    # Bildschirme
    sw, sh = C.get("schirm", (.20, .20))
    zs = -.075 - sh / 2
    pos = C.get("schirme") or {"pfd_l": (-xp - sw * .54, zs), "nd_l": (-xp + sw * .54, zs), "motor": (0, zs), "nd_r": (xp - sw * .54, zs), "pfd_r": (xp + sw * .54, zs), "system": (0, None)}
    for n, (x, z) in pos.items():
        if z is None:
            continue
        p.rbox((x, -.004, z), (sw + .022, .02, sh + .022), "cockpit_schwarz", .006, 2, Tp)
        q = quad(Netz(), (0, 0, 0), sw, sh, np.eye(4), "schirm")
        B.put("schirm_" + n, q, Tp @ at(x, -.0155, z), local=True)
        for k in range(6):
            p.rbox((x - sw * .4 + k * sw * .16, -.0155, z - sh / 2 - .0055), (.010, .004, .005), "schalter_weiss", .001, 1, Tp)
    zb = zs - sh / 2 - .015
    for sg in (-1, 1):
        if hw > .7:
            knobs(p, sg * xp - .19, sg * xp + .19, max(-ph + .01, zb - .055), zb, 8, 1, Tp, 5 + sg)
    # Mittelkonsole
    if C.get("konsole", True):
        kw = C.get("konsole_b", .30)
        ky0, ky1 = -.55, y0 - .04
        zc0, zc1 = .56, .68
        prof = [(ky0, 0), (ky0, zc0), (ky1 - .22, zc0 + .04), (ky1 + .02, zt - .06 - ph * .92), (ky1 + .10, .20), (ky1 + .10, 0)]
        q = Netz()
        for sg in (-1, 1):
            q.flat([(sg * kw / 2, a, c) for a, c in prof], "cockpit_grau", n=(sg, 0, 0))
        for a, c in zip(prof[:-1], prof[1:]):
            q.flat([(-kw / 2, *a), (kw / 2, *a), (kw / 2, *c), (-kw / 2, *c)], "cockpit_grau", n=(0, -(c[1] - a[1]), c[0] - a[0]))
        p.add(q, O)
        lay = math.atan2(.04, ky1 - .22 - ky0)
        Tk = O @ at(0, ky0, zc0, 0, -HALF + lay)                         # Konsolenfläche: x rechts, z nach vorn
        knobs(p, -kw / 2 + .012, kw / 2 - .012, .03, .40, 5, 8, Tk, 11)
        q = quad(Netz(), (0, 0, 0), kw * .62, .13, np.eye(4), "schirm")
        B.put("schirm_system", q, O @ at(0, ky1 - .02, zt - .06 - ph * .92 + .0, 0, -.95) @ at(0, -.03, -.06), local=True) if C.get("schirm_unten", True) else None
        n = A["schub"]["n"]
        for i in range(n):
            x = (i - (n - 1) / 2) * min(.05, kw * .72 / max(n, 2))
            q = Netz()
            q.rbox((0, 0, .055), (.012, .022, .12), "flug_metall", .004)
            q.rbox((0, .004, .125), (.036, .032, .036), "cockpit_schwarz", .012, 3)
            B.put(f"hebel_schub_{i}", q, O @ at(x, ky1 - .40, zc0 + .012, 0, 0), local=True)
            p.rbox((x, ky1 - .37, zc0 + .030), (.016, .20, .012), "cockpit_schwarz", .003, 1, O)
        q = Netz()
        q.rbox((0, 0, .04), (.010, .018, .09), "flug_metall", .003)
        q.rbox((0, 0, .09), (.05, .022, .022), "schalter_weiss", .008, 3)
        B.put("hebel_klappen", q, O @ at(kw * .40, ky1 - .42, zc0 + .012), local=True)
        for sg in (-1, 1):                                              # Trimmräder
            p.revolve([(.02, -.008), (.085, -.010), None, (.085, -.010), (.09, 0), (.085, .010), None, (.085, .010), (.02, .008)], "cockpit_schwarz", 30, "x", (O[0, 3] + sg * (kw / 2 + .012), O[1, 3] + ky1 - .36, O[2, 3] + zc0 - .02))
    # Fahrwerkshebel
    q = Netz()
    q.rbox((0, -.03, 0), (.012, .06, .012), "flug_metall", .003)
    q.revolve([(.0005, -.008), (.022, -.008), None, (.022, -.008), (.022, .008), None, (.022, .008), (.0005, .008)], "schalter_weiss", 18, "x", (0, -.065, 0))
    B.put("hebel_fahrwerk", q, Tp @ at(C.get("fw_x", sw * .72), 0, -.10), local=True)
    def starter(i, T):
        q = Netz()
        q.rbox((0, -.004, 0), (.040, .010, .040), "cockpit_schwarz", .002, 1)
        q.revolve([(.0005, -.030), (.015, -.030), None, (.015, -.030), (.017, -.006)], "schalter_rot", 16, "y")
        q.rbox((0, -.032, .006), (.004, .004, .016), "schalter_weiss", .001, 1)
        B.put(f"schalter_start_{i}", q, T, local=True)
    if not C.get("decke"):
        for i in range(A["schub"]["n"]):
            starter(i, Tp @ at(-hw + .07 + i * .06, 0, -.10))
    # Deckenpult
    if C.get("decke"):
        yo, zo, ow, oh, ta = C["decke"]
        for _ in range(40):                                             # so weit nach hinten, bis das Pult unter der Dachhaut liegt
            To = O @ at(0, yo, zo, 0, ta)
            q = [(To @ np.array([sx * ow / 2, sy, sz * oh / 2, 1]))[:3] for sx in (0, 1) for sy in (0, .04) for sz in (-1, 1)]
            if all(r.S(np.array([r.sc - c[1]]), np.array([math.asin(min(1, abs(c[0]) / r.R)) * r.R]))[0, 2] - .07 > c[2] for c in q):
                break
            yo -= .02
            zo -= .003
        p.rbox((0, .02, 0), (ow, .04, oh), "cockpit_grau", .01, 2, To)
        knobs(p, -ow / 2 + .02, ow / 2 - .02, -oh / 2 + .02, oh / 2 - .10, 9, 9, To, 21)
        for i in range(A["schub"]["n"]):
            starter(i, To @ at((i - (A["schub"]["n"] - 1) / 2) * .075, 0, oh / 2 - .05))
    # Steuer
    for sg, n in ((-1, "l"), (1, "r")):
        if C["art"] == "stick":
            q = Netz()
            q.revolve([(.045, 0), (.042, .018), (.022, .045), (.014, .06)], "cockpit_schwarz", 20, "z")
            q.tube([(0, 0, .05), (0, .005, .11), (0, .018, .17), (0, .022, .20)], [.015, .019, .021, .017], "cockpit_schwarz", 14)
            q.rbox((0, .002, .195), (.012, .010, .014), "schalter_rot", .004)
            q.rbox((0, .040, .17), (.012, .012, .03), "flug_grau", .004)
            B.put(f"steuer_{n}", q, O @ at(sg * (xp + .37), .20, .70), local=True)
            p.rbox((sg * (xp + .40), -.02, .35), (.24, .98, .68), "cockpit_grau", .03, 3, O)
            knobs(p, sg * (xp + .37) - .08, sg * (xp + .37) + .08, .30, .52, 4, 5, O @ at(0, -.05, .692, 0, -HALF), 31 + sg)
        else:
            q = Netz()                                                  # Steuersäule mit Hörnern
            q.tube([(0, 0, 0), (0, -.02, .40), (0, -.06, .62)], [.032, .028, .026], "cockpit_schwarz", 14)
            B.put(f"saeule_{n}", q, O @ at(sg * xp, .56, .06), local=True)
            q = Netz()
            q.revolve([(.0005, -.05), (.035, -.045), (.045, -.01), (.038, .02)], "cockpit_schwarz", 20, "y")
            for k in (-1, 1):
                q.tube([(k * .02, -.02, -.01), (k * .10, -.03, -.035), (k * .155, -.045, -.02), (k * .165, -.055, .04), (k * .155, -.06, .115)], [.016, .015, .016, .018, .015], "cockpit_schwarz", 12)
                q.rbox((k * .155, -.075, .10), (.016, .010, .02), "schalter_rot" if k < 0 else "flug_grau", .003)
            B.put(f"steuer_{n}", q, O @ at(sg * xp, .50, .69), local=True)
        for k in (-1, 1):                                               # Pedale
            q = Netz()
            q.rbox((0, 0, .05), (.095, .025, .15), "flug_metall", .01)
            for j in range(4):
                q.rbox((0, -.014, .0 + j * .032), (.08, .006, .008), "cockpit_schwarz", .002, 1)
            q.tube([(0, .02, .05), (0, .10, .02)], .014, "flug_grau", 8)
            p.add(q, O @ at(sg * xp + k * .085, y0 + .02, .10, 0, -.45))
    if C.get("rueckwand_schalter", True) and hw > .8:                   # Sicherungstafeln an der Rückwand
        yb = ye and (r.sc - s1) - ye + .035
        for sg in (-1, 1):
            p.rbox((sg * (hw * .72), yb, 1.45), (.36, .03, .60), "cockpit_grau", .008, 2, O)
            knobs(p, sg * hw * .72 - .16, sg * hw * .72 + .16, 1.18, 1.72, 9, 11, O @ at(0, yb + .017, 0, 0) @ np.diag([-1, -1, 1, 1.0]), 41 + sg, "dreh")
    B.put("pult", p)
    info["auge"] = [[round(sg * xp, 3), round(ye, 3), round(zf + e, 3)] for sg in (-1, 1)]
    info["pilotensitze"] = [[round(sg * xp, 3), round(ye - .10 + .21, 3), round(zf + e - 1.17, 3)] for sg in (-1, 1)]
