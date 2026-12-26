"""Empfangsgebäude des Bahnhofs: Haupthalle mit Tonnengewölbe, Seitenflügel mit Reisezentrum, Wartesaal, WC, Schließfächern,
Brasserie, Presse, Bäckerei, Blumen und Modellbahn, dazu der Uhrturm.

Aufruf: python bahnhof.py <zielordner>  ->  bahnhof_haus.glb, bahnhof_haus.json
x entlang der Fassade, y vom Vorplatz zu den Gleisen, Fußboden z = 0, Galerie z = 6.
"""
from bahnbau import *  # noqa: F401,F403

XH, X, D, UP, ST = 18.0, 45.0, 20.0, 6.0, .55
SCHEITEL, KAEMPFER = 16.0, 10.6
FLUEGEL = 8.8
FENSTER = [20.25, 24.75, 29.25, 33.75, 38.25, 42.75]


def tonne_z(x, r=XH - ST, k=KAEMPFER, s=SCHEITEL - KAEMPFER):
    R = (r * r + s * s) / (2 * s)
    return k + s - R + math.sqrt(max(R * R - x * x, 0))


def giebel(z0=12.6, s=4.9, extra=.0):
    """Oberkante der Hallenwand als Bogen, von rechts nach links (s ab linker Ecke)."""
    R = (XH * XH + s * s) / (2 * s)
    return [(2 * XH, z0)] + [(XH + x, z0 + s - R + math.sqrt(R * R - x * x) + extra) for x in np.linspace(XH - .8, -XH + .8, 33)] + [(0, z0)]


# ---- Haupthalle ----------------------------------------------------------------------------------------------------------
def halle_huelle(H):
    b = H.z("bau_halle")
    R4 = (11 ** 2 + 4.3 ** 2) / 8.6
    # Straßenseite
    tore = [loch(XH + x, 3.4, 0, 3.7, 0, True, "stein_hell") for x in (-11, -5.5, 0, 5.5, 11)]
    fan = loch(XH, 22, 5.9, 4.3, 4.3, laibung="stein_hell")
    T = mauer(H, "bau_halle", (-XH, 0), (XH, 0), 0, 12.6, ST, "bahn_sandstein", "wand_halle", tore + [fan], giebel(), laibung="stein_hell")
    # Gleisseite
    ture = [loch(XH + x, w, 0, 3.9, 0, True, "stein_hell") for x, w in ((-10.5, 3.6), (0, 7.0), (10.5, 3.6))]
    fan2 = loch(XH, 22, UP + .02, 4.2, 4.3, laibung="stein_hell", ohne=False, offen=True)
    T2 = mauer(H, "bau_halle", (XH, D), (-XH, D), 0, 12.6, ST, "bahn_sandstein", "wand_halle", ture + [fan2], giebel(), laibung="stein_hell")
    H.wand(-11, D - .3, UP, -4.4, D - .2, UP + 7)                        # neben dem Durchgang zur Brücke steht Glas
    H.wand(4.4, D - .3, UP, 11, D - .2, UP + 7)
    for TT, u, h, brk in ((T, 5.9, 4.3, None), (T2, UP + .02, 4.2, (4.4, 3.2))):
        extrude(b, u_form(XH, 22, u, h, 4.3, .55, 32), -.02, .16, "stein_hell", TT, .03)
        extrude(b, u_form(XH, 23.0, u, h, 4.3 * 1.045, .22, 32), .15, .25, "stein_hell", TT, .02)
        for i in range(17):                                             # Keilsteine
            a = math.radians(-40 + 80 * i / 16)
            m = u + h + 4.3 - R4
            if i % 2 == 0:
                b.add(Netz().rbox((0, -.12, R4 + .30), (.42, .30, .74), "stein_hell", .02, 1), TT @ at(XH, 0, m) @ rot_y(a))
        fachwerk_fenster(H, TT, u, h, 4.3, brk)
        L = [(2 * XH, 0)]
        G = giebel()
        for k, (off, br_, hh) in enumerate(((.22, .44, .30), (.30, .60, .16))):   # Gesims folgt dem Giebel
            for (xa, za), (xb, zb) in zip(G[:-1], G[1:]):
                if abs(xa - xb) < .01:
                    continue
                e = np.array([xb - xa, zb - za])
                l = np.linalg.norm(e)
                b.add(Netz().rbox((0, 0, 0), (l + .03, ST + br_, hh), "stein_hell", .03, 1), TT @ at((xa + xb) / 2, ST / 2 - .02, (za + zb) / 2 + off * (1 if k else .3)) @ rot_y(-math.atan2(e[1], e[0]) + math.pi))
        for s in (1.35, 4.15, 2 * XH - 4.15, 2 * XH - 1.35):               # Eckpylone mit Doppelpilastern
            pilaster(b, TT, s, 1.25, .72 if TT is T else 0, 11.4, .34)
        for s in (0, 2 * XH - 5.5):
            gesims(b, (TT @ np.array([s, 0, 0, 1]))[:2], (TT @ np.array([s + 5.5, 0, 0, 1]))[:2], 11.4, [(.40, 0), (.44, .16), (.62, .24), (.68, .50), (.90, .58), (.95, .86)], "stein_hell", .0)
            b.rbox(tuple((TT @ np.array([s + 2.75, ST / 2 - .1, 12.62, 1]))[:3]), (5.4, ST + .9, .74), "stein_hell", .03, 1)
            for e in (1.35, 4.15):
                vase(H, *(TT @ np.array([s + e, ST / 2 - .15, 12.98, 1]))[:3])
    zahnschnitt(H, (-XH, 0), (-XH + 5.5, 0), 11.32), zahnschnitt(H, (XH - 5.5, 0), (XH, 0), 11.32)
    # Schriftband und Uhr
    gesims(b, (-12.5, 0), (12.5, 0), 4.42, [(.10, 0), (.16, .08), (.16, .16), (.10, .20), (.10, 1.10), (.20, 1.18), (.26, 1.32)], "stein_hell")
    text(b, "GARE  CENTRALE", "Cinzel", .72, "schriftgold", at(0, -.105, 4.78), .05, space=.10)
    for z, r, d, m in ((15.2, 1.42, .30, "stein_hell"), (15.2, 1.16, .42, "stein_hell")):
        b.revolve([(.0005, -d), (r - .1, -d), (r, -d + .1), (r, 0)], m, 56, "y", (0, -.02, z))
    b.add(zifferblatt(.98, "rom"), at(0, -.445, 15.2))
    b.revolve([(.98, -.44), (1.0, -.50), (1.05, -.50), (1.07, -.43)], "messing", 56, "y", (0, 0, 15.2))
    zeiger(H, "fassade", at(0, -.45, 15.2), .98, False)
    for e in (-1, 1):                                                    # Voluten und Lorbeer neben der Uhr
        b.tube([(e * (1.35 + 1.25 * t + .32 * math.sin(t * 5) * (1 - t)), -.16, 15.2 - 1.15 * t + .22 * math.cos(t * 6)) for t in np.linspace(0, 1, 20)], [.17 - .11 * t for t in np.linspace(0, 1, 20)], "stein_hell", 12)
        for i in range(9):
            t = i / 8
            c = np.array([e * (1.55 + 1.8 * t), -.10, 14.65 - .75 * t])
            for s in (-1, 1):
                b.add(Netz().loft([[(.16 * u, .05 * w_ * math.cos(a), .05 * w_ * math.sin(a)) for a in np.linspace(0, TAU, 9)[:-1]] for u, w_ in ((0, .3), (.4, 1), (1.1, .9), (1.9, .15))], "stein_hell"), at(*c) @ rot_y(-e * .3 + s * .6 + (math.pi if e < 0 else 0)))
    # Sockel
    for a, c in ((-XH, -12.8), (12.8, XH)):
        gesims(b, (a, 0), (c, 0), 0, SOCKEL, "granit")
    for x in (-11, -5.5, 0, 5.5, 11):
        rahmung(H, T, XH + x, 3.4, 0, 3.7, 0, .30, .10, bank=False, stein=False)
    # Schiebetüren vorn, offen gehaltene Portale zu den Gleisen mit Pendeltüren aus Eiche
    for i, x in enumerate((-11, -5.5, 0, 5.5, 11)):
        schiebetuer(H, i, x, .30, 0, 0, 3.4, 3.7)
    for i, (x, w) in enumerate(((-10.5, 3.6), (0, 7.0), (10.5, 3.6))):
        rahmung(H, T2, XH - x, w, 0, 3.9, 0, .30, .10, bank=False, stein=False)
        schiebetuer(H, 5 + i, x, D - .28, 0, math.pi, w, 3.9)


def fachwerk_fenster(H, T, u, h, r, durchgang=None):
    """Großes Fächerfenster aus Stahlprofilen; durchgang (halbe Breite, Höhe) bleibt offen."""
    b, g = H.z("bau_fan"), H.z("bau_fan_glas")
    a = 11.0
    zt = lambda x: bogen_z(x, 0, 2 * a, u, h, r) - .06
    M = T @ at(XH, .28, 0)
    m = "bahn_gruen"
    xs = np.linspace(-a, a, 21)
    dw, dh = durchgang or (0, 0)
    for i, x in enumerate(xs):
        x = float(np.clip(x, -a + .05, a - .05))
        dick = i % 4 == 2
        z0 = u + dh if durchgang and abs(x) < dw - .01 else u
        b.add(Netz().rbox((x, 0, (z0 + zt(x)) / 2), (.16 if dick else .06, .30 if dick else .12, zt(x) - z0), m, .012, 1), M)
    zs = [u + .06] + [u + k * 1.42 for k in range(1, 7)]
    for z in zs:
        half = a - .05 if z < u + h else math.sqrt(max(((a * a + r * r) / (2 * r)) ** 2 - (z - (u + h + r - (a * a + r * r) / (2 * r))) ** 2, 0)) - .08
        if half < .5 or half != half:
            continue
        S = [(-half, half)] if not durchgang or z > u + dh else [(-half, -dw), (dw, half)]
        for s0, s1 in S:
            b.add(Netz().rbox(((s0 + s1) / 2, 0, z), (s1 - s0, .10, .06), m, .01, 1), M)
    if durchgang:
        b.add(Netz().rbox((0, 0, u + dh), (dw * 2 + .2, .34, .24), m, .02, 1), M)
        for e in (-1, 1):
            b.add(Netz().rbox((e * dw, 0, u + dh / 2), (.18, .34, dh), m, .02, 1), M)
    L = bogen(0, 2 * a, u, h, r, 32)
    hole = [[(-dw, 0, u), (dw, 0, u), (dw, 0, u + dh), (-dw, 0, u + dh)]] if durchgang else []
    g.add(Netz().flat([(x, 0, z) for x, z in L], "glas_klar", hole, n=(0, -1, 0)), M)


def vase(H, x, y, z):
    H.viel("bau_vase", lambda: Netz().revolve([(.0005, 0), (.34, 0), (.34, .12), None, (.34, .12), (.20, .18), (.15, .30), (.22, .38), (.42, .62), (.50, .92), (.46, 1.16), (.36, 1.24), (.44, 1.34), (.46, 1.42), (.30, 1.48), (.18, 1.62), (.24, 1.74), (.12, 1.92), (.0005, 2.02)], "stein_hell", 28, "z"), at(x, y, z))


def schiebetuer(H, i, x, y, z, rz, w, h):
    """Zweiflügelige Automatiktür aus Bronze und Glas, mit Oberlicht."""
    b, g = H.z("tueren"), H.z("tueren_glas")
    T = at(x, y, z, rz)
    dh = 2.55
    w2 = min(w, 4.4)
    b.add(Netz().rbox((0, 0, dh + .12), (w - .04, .22, .24), "bronze", .015), T)
    b.add(Netz().rbox((0, -.13, dh + .10), (.26, .06, .09), "flug_dunkel", .015), T)
    b.add(Netz().rbox((0, 0, .004), (w, .30, .010), "flug_metall", .002), T)
    for e in (-1, 1):
        b.add(Netz().rbox((e * (w / 2 - .04), 0, h / 2), (.08, .16, h), "bronze", .01), T)
        if w2 < w:
            b.add(Netz().rbox((e * w2 / 2, 0, dh / 2), (.08, .16, dh), "bronze", .01), T)
            g.add(Netz().rbox((e * (w2 + w) / 4, .02, dh / 2), ((w - w2) / 2 - .08, .012, dh - .1), "glas_klar", .003, 1), T)
            wand_T(H, T, e * w2 / 2, -.04, 0, e * w / 2, .04, dh)
    n = round(w / .9)
    for k in range(1, n):
        b.add(Netz().rbox((-w / 2 + w * k / n, 0, (dh + .24 + h) / 2), (.05, .08, h - dh - .24), "bronze", .008, 1), T)
    b.add(Netz().rbox((0, 0, h - .04), (w - .1, .12, .08), "bronze", .01, 1), T)
    g.add(Netz().rbox((0, .02, (dh + .24 + h) / 2), (w - .16, .012, h - dh - .26), "glas_klar", .003, 1), T)
    wand_T(H, T, -w / 2, -.06, dh, w / 2, .06, h)
    p = (T @ np.array([0, 0, 0, 1]))[:3]
    for e in (-1, 1):
        q = Netz()
        pw = (w2 - .08) / 2 - .005
        for zz, hh in ((.13, .26), (1.05, .06), (dh - .06, .10)):
            q.rbox((0, 0, zz), (pw, .045, hh), "bronze", .008, 1)
        for a in (-pw / 2 + .035, pw / 2 - .035):
            q.rbox((a, 0, dh / 2), (.07, .045, dh - .02), "bronze", .008, 1)
        q.rbox((0, 0, dh / 2 + .1), (pw - .1, .010, dh - .4), "glas_klar", .002, 1)
        q.tube([(-e * (pw / 2 - .10), -.04, .85), (-e * (pw / 2 - .10), -.075, .88), (-e * (pw / 2 - .10), -.075, 1.35), (-e * (pw / 2 - .10), -.04, 1.38)], .013, "messing", 8)
        for k in range(6):
            q.flat([(-pw / 2 + pw * (k + .5) / 6 + .028 * math.cos(t), -.007, 1.50 + .028 * math.sin(t)) for t in np.linspace(0, TAU, 13)[:-1]], "schild_weiss", n=(0, -1, 0))
        H.teil(f"stuer_{i}_{'l' if e < 0 else 'r'}", q, T @ at(e * (pw / 2 + .005), .055, .01), art="auto", weg=[e * (pw - .10), 0, 0], gruppe=f"tuer{i}", mitte=[round(float(v), 3) for v in p])


def halle_innen(H):
    b = H.z("bau_halle_innen")
    # Boden mit Kompassrose und Friesen
    stern = lambda r1, r2, n, a0=0: [((r1 if i % 2 == 0 else r2) * math.cos(a0 + math.pi * i / n), 7.0 + (r1 if i % 2 == 0 else r2) * math.sin(a0 + math.pi * i / n)) for i in range(2 * n)]
    ring = kreis(0, 7.0, 4.3, 64)
    innen = XH - ST
    fries = []
    f0, f1 = 1.0, 1.55
    for r in (rechteck(-innen + f0, ST + f0, innen - f0, ST + f1), rechteck(-innen + f0, D - ST - f1, innen - f0, D - ST - f0),
              rechteck(-innen + f0, ST + f1, -innen + f1, D - ST - f1), rechteck(innen - f1, ST + f1, innen - f0, D - ST - f1)):
        fries.append((r, "marmor_dunkel"))
    boden(b, -XH, -.02, XH, D + .02, 0, "boden_bahnhof", fries, [ring])
    s8, s4 = stern(3.35, 1.15, 8, 0), stern(3.9, .95, 4)
    b.flat([(x, y, 0) for x, y in ring], "marmor_dunkel", [[(x, y, 0) for x, y in kreis(0, 7, 4.0, 64)]], n=(0, 0, 1))
    b.flat([(x, y, 0) for x, y in kreis(0, 7, 4.0, 64)], "boden_bahnhof_hell", [[(x, y, 0) for x, y in s8]], n=(0, 0, 1))
    for i in range(16):                                                 # Strahlen in zwei Farben
        a, c = s8[i], s8[(i + 1) % 16]
        b.flat([(0, 7, 0), (*a, 0), (*c, 0)], ("marmor_rot", "marmor_dunkel")[i % 2] if (i // 2 + i) % 2 == 0 else ("messing_matt", "marmor_rot")[i % 2], n=(0, 0, 1))
    H.wand(-X, 0, -.6, X, D, 0)
    # Seitenwände
    for s in (-1, 1):
        oeff = [loch(c, 2.3, 0, 2.7, 1.15, True, "stein_hell") for c in (2.4, 5.3, 8.2)] + [loch(11.75, 2.8, 0, 2.9, 1.0, True, "stein_hell")]
        ma = ("wand_halle", "wand_creme")
        if s < 0:                                                       # außen = Hallenseite, rechts der Laufrichtung
            T = mauer(H, "bau_halle_innen", (-XH + .3, ST), (-XH + .3, D - ST), 0, KAEMPFER + .3, .3, *ma, [dict(q, c=q["c"] - ST) for q in oeff])
            xx = lambda y: y - ST
        else:
            T = mauer(H, "bau_halle_innen", (XH - .3, D - ST), (XH - .3, ST), 0, KAEMPFER + .3, .3, *ma, [dict(q, c=D - ST - q["c"]) for q in oeff])
            xx = lambda y: D - ST - y
        for q in oeff:
            rahmung(H, T, xx(q["c"]), q["w"], 0, q["h"], q["r"], .20, .05, bank=False)
        for y in (.95, 3.85, 6.75, 9.75, 13.75, 16.6, 19.1):                 # Pilaster und Vertäfelung
            pilaster(b, T, xx(y), .42, 0, 4.7, .10)
        # Sockelplatten zwischen den Öffnungen
        gesims(b, T[:2, 3], (T @ np.array([D - 2 * ST, 0, 0, 1]))[:2], 4.7, [(.10, 0), (.14, .06), (.14, .20), (.24, .28), (.28, .42)], "stein_hell")
        gesims(b, T[:2, 3], (T @ np.array([D - 2 * ST, 0, 0, 1]))[:2], KAEMPFER - .55, [(.12, 0), (.16, .08), (.34, .16), (.38, .34), (.56, .42), (.62, .62)], "stein_hell")
        for k, (y, d) in enumerate(((3.55, "gemaelde_7" if s < 0 else "gemaelde_16"), (9.9, "gemaelde_18" if s < 0 else "gemaelde_10"), (16.4, "gemaelde_15" if s < 0 else "gemaelde_8"))):
            p = T @ np.array([xx(y), -.005, 7.45, 1])
            bild(H, f"halle_{s + 1}_{k}", d, *p[:3], HALF if s < 0 else -HALF, 4.6, 3.35, "schriftgold", .14)
            for e in (-1, 1):
                lampe_wand(H, *(T @ np.array([xx(y) + e * 2.85, 0, 6.6, 1]))[:3], math.atan2(T[1, 0], T[0, 0]), .5, 5)
    # Sockel und Vertäfelung an Vorder- und Rückwand
    for y0, rz in ((ST, math.pi), (D - ST, 0)):
        for x0, x1 in ((-XH + .3, -13.0), (13.0, XH - .3)):
            T = at(x0 if rz == 0 else x1, y0, 0, rz)
            gesims(b, T[:2, 3], (T @ np.array([x1 - x0, 0, 0, 1]))[:2], 0, [(.10, 0), (.10, .40), (.05, .48)], "granit")
    # Tonnengewölbe: Kassetten, Gurtbögen, Oberlicht
    gw = Netz()
    xs = lambda n, a, c: np.linspace(a, c, n)
    y0, y1 = ST, D - ST
    joche = [y0, 5.30, 10.0, 14.70, y1]
    rx = XH - .3
    R = lambda x: tonne_z(x, rx, KAEMPFER, SCHEITEL - KAEMPFER)
    nrm = lambda x: (lambda d: np.array([-d[1], d[0]]) / np.linalg.norm(d))(np.array([.02, R(min(x + .01, rx - 1e-4)) - R(max(x - .01, -rx + 1e-4))]))
    pt = lambda x, y, d=0.0: (lambda n: (x + n[0] * d, y, R(x) + n[1] * d))(nrm(x) if abs(x) < rx - .02 else np.array([0, 0]))
    teilungen = [-rx, -15.4, -12.8, -10.1, -7.3, -4.5, 4.5, 7.3, 10.1, 12.8, 15.4, rx]
    for ja, jc in zip(joche[:-1], joche[1:]):
        for a, c in zip(teilungen[:-1], teilungen[1:]):
            if (a, c) == (-4.5, 4.5):
                continue
            f = .26                                                      # Steg, Kehle, vertieftes Feld mit Rosette
            X4 = lambda x0, x1, n=5: np.linspace(x0, x1, n)
            felder = [(a, a + f, ja, jc), (c - f, c, ja, jc), (a + f, c - f, ja, ja + .30), (a + f, c - f, jc - .30, jc)]
            m = (jc + ja) / 2
            felder.append((a + f, c - f, m - .14, m + .14))
            for x0, x1, ya, yc in felder:
                G = np.array([[pt(x, y) for y in (ya, yc)] for x in X4(x0, x1)])
                gitter_unten(gw, G, "stuck_halle")
            for ya, yc in ((ja + .30, m - .14), (m + .14, jc - .30)):
                x0, x1 = a + f, c - f
                e = .14
                T_ = .24
                G = np.array([[pt(x, y, T_) for y in (ya + e, yc - e)] for x in X4(x0 + e, x1 - e)])
                gitter_unten(gw, G, "stuck_halle_ton")
                rand = [((x0, ya), (x0, yc), (x0 + e, yc - e), (x0 + e, ya + e)), ((x1, ya), (x1, yc), (x1 - e, yc - e), (x1 - e, ya + e))]
                for A, B, C, E in rand:
                    gw.flat([pt(*A), pt(*B), pt(*C, T_), pt(*E, T_)], "stuck_gold", n=(0, 0, -1))
                for yy, yi in ((ya, ya + e), (yc, yc - e)):
                    G = np.array([[pt(x, yy) for x in X4(x0, x1)], [pt(x0 + e + (x1 - x0 - 2 * e) * i / 4, yi, T_) for i in range(5)]])
                    gitter_unten(gw, G, "stuck_gold")
                xm, ym = (x0 + x1) / 2, (ya + yc) / 2
                n = nrm(xm)
                M = frame(pt(xm, ym, T_ - .005), (0, 1, 0), (-n[0], 0, -n[1]))
                H.viel("bau_rosette", rosette, M)
        # Oberlicht: verglaster Rost
        for k in range(10):
            x = -4.5 + k
            b.rbox((x, (ja + jc) / 2, R(x) + .02), (.07, jc - ja, .14), "bahn_gruen", .01, 1)
        for y in np.linspace(ja, jc, 5)[1:-1]:
            for k in range(9):
                p, q = pt(-4.5 + k, y, .02), pt(-3.5 + k, y, .02)
                balken(b, p, q, .05, .10, "bahn_gruen", (0, 0, 1))
        G = np.array([[pt(x, y, .06) for y in (ja, jc)] for x in np.linspace(-4.5, 4.5, 13)])
        H.z("bau_oberlicht_glas").grid(G, "glas_milch")
    H.z("bau_gewoelbe").add(gw)
    for y in joche:                                                      # Gurtbögen
        w = .62 if y in joche[1:-1] else .40
        yy = min(max(y, y0 + w / 2), y1 - w / 2)
        A = np.linspace(-rx, rx, 41)
        ob = [(x, R(x) + .05) for x in A]
        un = [(x - nrm(np.clip(x, -rx + .03, rx - .03))[0] * .22, R(x) - nrm(np.clip(x, -rx + .03, rx - .03))[1] * .22) for x in A]
        extrude(b, un + ob[::-1], -w / 2, w / 2, "stein_hell", at(0, yy, 0), .02)
        for e in (-1, 1):
            b.rbox((e * (rx - .18), yy, KAEMPFER - .75), (.42, w + .1, .60), "stein_hell", .05, 2)
    kronleuchter(H, 0, 7.6, SCHEITEL - .25, 4.4, 12, 1.25, 2.6, 17)
    for e in (-1, 1):
        kronleuchter(H, e * 9.5, 7.6, R(9.5) - .05, 3.6, 10, .95, 1.8, 14)


def gitter_unten(b, G, mat):
    """Fläche so gedreht, dass ihre Vorderseite nach unten (in den Raum) zeigt."""
    G = np.asarray(G, float)
    t = Netz().grid(G, "x")
    b.grid(G, mat, flip=bool(np.concatenate(t.N)[:, 2].mean() > 0))


def rosette():
    q = Netz()
    for ring, (n, r, h) in enumerate(((8, .30, .05), (8, .19, .09))):
        for i in range(n):
            a = TAU * (i + .5 * ring) / n
            c, s = math.cos(a), math.sin(a)
            q.add(Netz().loft([[(u, .5 * r * .55 * w * math.cos(t), h * .6 * w * math.sin(t) + h * u / r * .8) for t in np.linspace(0, TAU, 9)[:-1]] for u, w in ((.02, .3), (r * .45, 1), (r * .8, .9), (r, .3))], "stuck_gold"), at(0, 0, 0, a))
    q.revolve([(.07, 0), (.075, .06), (.04, .11), (.0005, .12)], "stuck_gold", 14, "z")
    return q


def galerie(H):
    """Umgang auf z = 6 vor der Gleiswand, mit vorgezogenem Mittelteil, Treppe, Rolltreppen und Aufzug."""
    b = H.z("bau_galerie")
    innen = XH - .3
    yv, yh, d = 15.6, D - ST, .42
    lx, ly, lw, ld = 14.4, 18.25, 1.9, 2.0                                 # Aufzug
    L = rechteck(lx - lw / 2 - .16, ly - ld / 2 - .16, lx + lw / 2 + .16, ly + ld / 2 + .16)
    vor = [(-innen, yh), (-innen, yv), (-2.5, yv), (-2.5, 12.2), (2.5, 12.2), (2.5, yv), (innen, yv), (innen, yh)][::-1]
    b.flat([(x, y, UP) for x, y in vor], "boden_bahnhof", [[(x, y, UP) for x, y in L]], n=(0, 0, 1))
    b.flat([(x, y, UP - d) for x, y in vor], "stuck_halle", [[(x, y, UP - d) for x, y in L]], n=(0, 0, -1))
    b.rbox((0, D - .27, UP - .2), (8.8, .6, .4), "stein_hell", .01, 1)
    b.flat([(-4.4, yh, UP + .008), (4.4, yh, UP + .008), (4.4, D + .02, UP + .008), (-4.4, D + .02, UP + .008)], "marmor_dunkel", n=(0, 0, 1))
    for (xa, ya), (xb, yb) in zip(vor[1:-2], vor[2:-1]):
        n = (yb - ya, xa - xb)
        p, q = ((xa, ya), (xb, yb))
        l = math.dist(p, q)
        nn = np.array(n) / np.linalg.norm(n)
        b.rbox(((xa + xb) / 2, (ya + yb) / 2, UP - d / 2 + .01), (max(abs(xb - xa), .14) + .12, max(abs(yb - ya), .14) + .12, d + .05), "stein_hell", .03, 2)
    for x0, y0, x1, y1 in ((-innen, yv, lx - lw / 2 - .16, yh), (lx + lw / 2 + .16, yv, innen, yh), (lx - 1.2, yv, lx + 1.2, ly - ld / 2 - .16), (-2.5, 12.2, 2.5, yv), (-4.4, yh, 4.4, D)):
        H.wand(x0, y0, UP - d, x1, y1, UP)
    # Säulen
    def saeule():
        q = Netz()
        q.rbox((0, 0, .10), (.62, .62, .20), "granit", .02, 1)
        q.revolve([(.27, .20), (.27, .28), (.22, .34), (.235, .40), (.19, .46), None, (.19, .46), (.165, 4.9), None, (.165, 4.9), (.20, 4.95), (.17, 5.0), (.22, 5.14), (.30, 5.38)], "marmor_rot", 28, "z")
        q.revolve([(.195, 4.9), (.23, 4.95), (.20, 5.0), (.25, 5.14), (.33, 5.38)], "schriftgold", 28, "z")
        q.revolve([(.275, .20), (.285, .28), (.235, .34), (.25, .40), (.20, .46)], "messing", 28, "z")
        q.rbox((0, 0, 5.46), (.70, .70, .16), "stein_hell", .02, 1)
        return q
    for x, y in ((-6.6, 16.0), (6.6, 16.0), (-12.2, 16.0), (11.6, 16.0), (-2.15, 12.6), (2.15, 12.6), (-2.15, 16.0), (2.15, 16.0)):
        H.viel("bau_saeule", saeule, at(x, y, 0))
        H.wand(x - .22, y - .22, 0, x + .22, y + .22, UP - d)
        H.wand(x - .31, y - .31, 0, x + .31, y + .31, .2)
    # Geländer; frei bleiben die Ankunft der Treppen
    for p, q in (((-innen, yv), (-2.55, yv)), ((2.55, yv), (innen, yv)), ((-2.5, 12.2), (2.5, 12.2)), ((2.5, 12.2), (2.5, 12.42)), ((-2.5, 12.2), (-2.5, 12.42)), ((-2.5, 13.78), (-2.5, 14.02)), ((-2.5, 15.35), (-2.5, yv)), ((2.5, 15.42), (2.5, yv))):
        eisengelaender(H, p, q, UP)
    # rechts feste Treppe, links Rolltreppen, beide steigen zur Mitte
    TL = 1.4 + 37 * .29
    treppe(H, "treppe", at(2.5 + TL, 13.92, 0, HALF), 2.7, UP, 1.4)
    T = at(2.5 + TL, 13.92, 0, HALF)
    run = UP / math.tan(math.radians(30)) + 2.7
    for i, y in enumerate((13.10, 14.68)):
        rolltreppe(H, i, at(-2.5 - run, y, 0, -HALF), UP, auf=i == 1)
    aufzug(H, "halle", lx, ly, 0, UP, 0, lw, ld)
    # Raum unter den schrägen Läufen schließen (sonst läuft man mit dem Kopf dagegen)
    H.wand(2.5 + TL - 5.5, 12.45, 0, 2.5 + TL - 1.9, 15.4, .9)
    b2 = H.z("treppenbeet")
    for x0, x1 in ((2.5 + TL - 5.6, 2.5 + TL - .6), (-2.5 - run + .8, -2.5 - run + 5.4)):
        s = 1 if x0 > 0 else -1
    for k in range(7):
        kugelleuchte(H, -15 + k * 5, 17.7, UP - d, .55, .7, 6.0, .85)
    # Uhr und Anzeigetafel über der Galerie
    H.schirm("abfahrt", 0, 11.95, 9.35, 8.4, 2.35, 0, 0, False)
    q = H.z("anzeigetafel")
    q.rbox((0, 12.15, 9.35), (8.8, .36, 2.75), "bahn_gruen", .04, 2)
    q.rbox((0, 11.965, 9.35), (8.5, .02, 2.45), "flug_dunkel", .006, 1)
    for z in (10.62, 8.08):
        q.rbox((0, 11.95, z), (8.8, .10, .14), "messing", .02, 2)
    for x in (-3.6, 3.6):
        q.tube([(x, 12.15, 10.7), (x, 12.15, R_halle(x))], .03, "gusseisen", 10)
    bahnhofsuhr(H, "halle", 0, 12.15, 11.35, 0, .52, R_halle(0) - 11.9)
    H.schirm("abfahrt2", 0, 12.35, 9.35, 6.2, 1.75, math.pi, 0, False)


def R_halle(x):
    return tonne_z(x, XH - .3, KAEMPFER, SCHEITEL - KAEMPFER)


def halle_einrichtung(H):
    b = H.z("halle_moebel")
    # Fahrkartenautomaten an der Straßenwand zwischen den Portalen
    for i, x in enumerate((-15.6, -14.6, 14.6, 15.6)):
        fahrkartenautomat(H, i, x, ST + .29, math.pi)
    for x in (-8.25, 8.25):
        fahrkartenautomat(H, 4 if x < 0 else 5, x, ST + .29, math.pi)
    for x in (-2.75, 2.75):
        plakat(H, x, ST + .02, 1.75, math.pi, "nizza" if x < 0 else "alpen")
    # Infostand mit Uhr in der Mitte der Kompassrose
    x, y = 0, 7.0
    n = 40
    for r0, r1, z0, z1, m in ((1.55, 1.62, .0, .98, "zug_nussbaum"), (1.20, 1.72, 1.02, 1.07, "marmor_dunkel"), (1.52, 1.64, 0, .12, "messing"), (1.55, 1.66, .92, .98, "messing")):
        A = np.linspace(-HALF + .42 + math.pi, -HALF - .42 + TAU + math.pi, n)
        for a, c in zip(A[:-1], A[1:]):
            P = [(r0 * math.cos(a), r0 * math.sin(a)), (r1 * math.cos(a), r1 * math.sin(a)), (r1 * math.cos(c), r1 * math.sin(c)), (r0 * math.cos(c), r0 * math.sin(c))]
            for i in range(4):
                p, q = P[i], P[(i + 1) % 4]
                if i in (0, 2) and not (a == A[0] and i == 0) and not (c == A[-1] and i == 2):
                    continue
                e = np.array([q[1] - p[1], p[0] - q[0], 0])
                b.flat([(x + p[0], y + p[1], z0), (x + q[0], y + q[1], z0), (x + q[0], y + q[1], z1), (x + p[0], y + p[1], z1)], m, n=e)
            for z, s in ((z1, 1), (z0, -1)):
                b.flat([(x + p[0], y + p[1], z) for p in P], m, n=(0, 0, s))
    for a in np.linspace(0, TAU, 17)[:-1]:
        if abs((a - HALF + math.pi) % TAU - math.pi) > .5:
            H.wand(x + 1.45 * math.cos(a) - .25, y + 1.45 * math.sin(a) - .25, 0, x + 1.45 * math.cos(a) + .25, y + 1.45 * math.sin(a) + .25, 1.07)
    for a in (-HALF, math.radians(20), math.radians(160)):
        p = (x + 1.32 * math.cos(a), y + 1.32 * math.sin(a))
        H.schirm(f"info_{round(math.degrees(a))}", p[0], p[1], 1.30, .44, .28, a - HALF, -.12)
        b.rbox((p[0], p[1], 1.10), (.16, .16, .05), "flug_dunkel", .01)
    b.tube([(x, y, 0), (x, y, 2.7)], .07, "messing", 16)
    b.revolve([(.0005, 0), (.20, 0), (.20, .06), (.09, .16)], "messing", 24, "z", (x, y, 0))
    b.revolve([(.07, 2.62), (.55, 2.70), (.58, 2.76), (.55, 2.82), (.0005, 2.84)], "bahn_gruen", 36, "z", (x, y, 0))
    H.wand(x - .1, y - .1, 0, x + .1, y + .1, 2.8)
    for k in range(4):
        a = k * HALF
        T = at(x + .40 * math.sin(a), y - .40 * math.cos(a), 3.28, a)
        b.add(Netz().rbox((0, .20, 0), (.84, .40, .84), "bahn_gruen", .03, 2), T) if k % 2 == 0 else None
        b.add(zifferblatt(.34, "rom"), T @ at(0, -.022 if k % 2 == 0 else -.042, 0))
        zeiger(H, f"info{k}", T @ at(0, -.026 if k % 2 == 0 else -.046, 0), .34, False)
    b.revolve([(.42, 3.70), (.30, 3.82), (.10, 3.92), (.05, 4.05), (.0005, 4.15)], "messing", 28, "z", (x, y, 0))
    text(b, "INFORMATION", "Cinzel", .17, "schriftgold", at(x, y - 1.622, .52), .006)
    stuhl(H, x, y + .55, 0, 0)
    # Bänke rund um die Mitte
    for sx in (-1, 1):
        for yy in (4.6, 9.4):
            holzbank(H, at(sx * 8.6, yy, 0, 0), 2.6, True, 4)
        for yy in (3.0, 7.0, 11.0):
            kuebel(H, sx * 8.6, yy)
        abfalltrio(H, sx * 5.7, 12.0 - .2, 0, 0)
    klavier(H, -14.0, 10.6, math.radians(0))
    trinkbrunnen(H, 0, XH - .32, 14.5, -HALF)
    defi(b, XH - .31, 16.0, 1.35, -HALF)
    feuerkasten(b, -XH + .30, 14.7, 1.35, HALF)
    fotokabine(H, -15.9, 18.75, 0)
    for i, x in enumerate((4.7, 6.1)):
        vending(H, i, x, D - ST - .42, 0, 0)
    geldautomat(b, -5.0, D - ST - .40, 0)
    H.wand(-5.45, D - ST - .75, 0, -4.55, D - ST, 2.0)
    plakat(H, -6.6, D - ST - .02, 1.75, 0, "bretagne")
    plakat(H, 7.9, D - ST - .02, 1.75, 0, "provence")
    # Leitschilder
    sign(b, 0, 12.0, 4.75, 0, [("icon", "pfeil"), ("text", "GLEIS 1", "schild_gelb"), ("icon", "treppe"), ("text", "GLEIS 2 - 5")], .46, True, .72)
    sign(b, -10.6, 11.9, 4.75 - .6, 0, [("icon", "pfeil", HALF), ("icon", "schluessel"), ("text", "SCHLIESSFÄCHER"), ("icon", "mann"), ("icon", "frau"), ("text", "WC")], .40, True, 0)
    sign(b, 10.6, 11.9, 4.75 - .6, 0, [("icon", "tasse"), ("text", "BÄCKEREI   BLUMEN   PRESSE"), ("icon", "pfeil", -HALF)], .40, True, 0)
    for x in (-10.6, 10.6):                                             # Ständer der äußeren Schilder
        for e in (-1.2, 1.2):
            b.tube([(x + e, 11.9, 0), (x + e, 11.9, 3.96)], .03, "gusseisen", 10)
            b.revolve([(.0005, 0), (.16, 0), (.16, .03), (.04, .08)], "gusseisen", 20, "z", (x + e, 11.9, 0))
            H.wand(x + e - .05, 11.85, 0, x + e + .05, 11.95, 3.9)
    for i in range(5):
        H.viel("kofferkuli", cart, at(-17.35, 15.6 + i * .30, 0, 0))
    H.wand(-17.7, 15.1, 0, -17.0, 17.4, 1.0)
    for x, y, m, r in ((-7.0, 4.0, "koffer_rot", .3), (-6.8, 9.0, "koffer_blau", -.5), (10.4, 4.1, "koffer_gelb", .2)):
        H.viel(f"koffer_{m}", lambda m=m: suitcase(mat=m), at(x, y, 0, r))
        H.wand(x - .22, y - .18, 0, x + .22, y + .18, .7)


def stuhl(H, x, y, z, deg, modell="dining_chair_02"):
    """Stuhl zum Hinsetzen; Blick nach -y bei 0 Grad."""
    H.ding(modell, x, y, z, deg)
    a = math.radians(deg)
    sitz(H, at(x, y, z, a), 0, 0, .47)


def stuehle(H, x, y, r, winkel):
    """Stühle um einen Tisch, Blick zur Mitte."""
    for a in winkel:
        t = math.radians(a)
        stuhl(H, x + r * math.sin(t), y + r * math.cos(t), 0, -a)


def kuebel(H, x, y, z=0, s=1.0, modell="pachira_aquatica_01"):
    b = H.z("kuebel")
    b.revolve([(.0005, 0), (.26, 0), (.28, .04), (.27, .10), (.36, .54), (.39, .56), (.39, .62), (.35, .62), (.34, .56)], "terrakotta_glasiert", 32, "z", (x, y, z))
    b.revolve([(.345, .57), (.0005, .59)], "erde", 28, "z", (x, y, z))
    H.wand(x - .32, y - .32, z, x + .32, y + .32, z + 1.8)
    H.ding(modell, x, y, z + .56, (x * 57 + y * 31) % 360, scale=1.05 * s, only=["_d"], solid=False)


TOPF = {"anthurium_botany_01": "_c", "fern_02": "_b", "calathea_orbifolia_01": "_b", "periwinkle_plant": "_02_LOD0", "flower_gazania": "_c_LOD0", "flower_ursinia": "_a_LOD0"}


def topfpflanze(H, x, y, z, modell, r=.10, s=1.0, ton="terrakotta_glasiert"):
    """Einzelne Pflanze im Topf mit Untersetzer."""
    def netz():
        q = Netz()
        q.revolve([(.0005, 0), (r * 1.05, 0), (r * 1.18, .018), (r * 1.12, .02), (r * .70, .012)], ton, 28, "z")
        q.revolve([(r * .68, .012), (r * .98, r * 1.55), (r * 1.08, r * 1.58), (r * 1.08, r * 1.85), (r * .98, r * 1.86), (r * .94, r * 1.5)], ton, 28, "z")
        q.revolve([(r * .95, r * 1.68), (.0005, r * 1.72)], "erde", 20, "z")
        return q
    H.viel(f"topf_{round(r * 100)}_{ton}", netz, at(x, y, z))
    H.ding(modell, x, y, z + r * 1.68, (x * 97 + y * 53) % 360, scale=s, only=[TOPF[modell]], solid=False)


def tafelwand(H, x, y, z, rz, w, h, zeilen, kopf):
    """Schiefertafel an der Wand mit Holzrahmen und Kreideschrift."""
    T = at(x, y, z, rz)
    q = Netz().rbox((0, -.015, 0), (w, .02, h), "karton_schwarz", .003, 1)
    extrude(q, rrect(-w / 2 - .05, -h / 2 - .05, w / 2 + .05, h / 2 + .05, .01, 3), 0, .045, "eiche", None, .01, holes=[rrect(-w / 2, -h / 2, w / 2, h / 2, .004, 2)])
    text(q, kopf, "Lobster", .17, "schild_gelb_matt", at(0, -.027, h / 2 - .20))
    n = len(zeilen)
    for i, (a, p) in enumerate(zeilen):
        zz = h / 2 - .36 - i * (h - .44) / n
        text(q, a, "Playfair", .085, "papier", at(-w / 2 + .10, -.027, zz), align="l")
        text(q, p, "Playfair", .085, "papier", at(w / 2 - .10, -.027, zz), align="r")
    H.z("tafeln").add(q, T)


def wandbrett(b, x, y, z, rz, w, t=.24):
    T = at(x, y, z, rz)
    b.add(Netz().rbox((0, -t / 2, 0), (w, t, .035), "eiche", .006, 1), T)
    for e in np.linspace(-w / 2 + .14, w / 2 - .14, max(2, round(w / 1.1) + 1)):
        b.add(Netz().tube([(e, -.012, -.20), (e, -.03, -.14), (e, -t * .8, -.03), (e, -t * .86, -.018)], .010, "bahn_gruen", 8), T)


def plakat(H, x, y, z, rz, datei, w=1.05, h=1.5):
    """Schaukasten mit Reiseplakat."""
    T = at(x, y, z, rz)
    q = Netz()
    extrude(q, [(-w / 2 - .08, -h / 2 - .08), (w / 2 + .08, -h / 2 - .08), (w / 2 + .08, h / 2 + .08), (-w / 2 - .08, h / 2 + .08)], 0, .09, "bahn_gruen", None, .015, holes=[[(-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2)]])
    H.z("bilder").add(q, T)
    H.z("bilder_glas").add(Netz().flat([(-w / 2, -.07, -h / 2), (w / 2, -.07, -h / 2), (w / 2, -.07, h / 2), (-w / 2, -.07, h / 2)], "glas_klar", n=(0, -1, 0)), T)
    n = f"{datei}_{len(H.B.root.children) if hasattr(H.B, 'root') else len(H.B.liste)}"
    bild(H, n, "reise_" + datei, x, y, z, rz, w, h, None)


# ---- Seitenflügel ----------------------------------------------------------------------------------------------------------
def fluegel(H, s):
    """s = -1 links, 1 rechts."""
    X0, X1 = (-X, -XH) if s < 0 else (XH, X)
    b = H.z("bau_fluegel")
    fx = [s * f for f in FENSTER]
    eg = [loch(x - X0, 2.5, .95, 2.35, .9, laibung="stein_hell") for x in fx]
    og = [loch(x - X0 + e, 1.15, 5.65, 2.15, 0, laibung="stein_hell") for x in fx for e in (-.85, .85)]
    T = mauer(H, "bau_fluegel", (X0, 0), (X1, 0), 0, FLUEGEL, ST, "bahn_sandstein", "wand_creme", eg + og, enden=(s < 0, s > 0))
    for x in fx:
        fenster(H, T, x - X0, 2.5, .95, 2.35, .9, .22, "lack_laden", (2, 2))
        rahmung(H, T, x - X0, 2.5, .95, 2.35, .9, .30, .09)
        for e in (-.85, .85):
            fenster(H, T, x - X0 + e, 1.15, 5.65, 2.15, 0, .20, "lack_weiss", (2, 3))
            rahmung(H, T, x - X0 + e, 1.15, 5.65, 2.15, 0, .20, .07)
    L = X1 - X0
    for i in range(7):                                                   # Lisenen zwischen den Achsen
        px = i * L / 6
        w = .62 if 0 < i < 6 else .5
        px = min(max(px, w / 2), L - w / 2)
        b.add(Netz().rbox((px, -.05, 2.62), (w, .16, 3.9), "stein_hell", .02, 1), T)
        for k in range(8):
            b.add(Netz().rbox((px, -.075, .92 + k * .46), (w + .02, .17, .40), "stein_hell", .03, 2), T)
        b.add(Netz().rbox((px, -.04, 6.75), (w - .16, .12, 3.0), "stein_hell", .02, 1), T)
    gesims(b, (X0, 0), (X1, 0), 0, SOCKEL, "granit", 0)
    gesims(b, (X0, 0), (X1, 0), 4.62, [(.10, 0), (.14, .06), (.14, .26), (.24, .34), (.28, .50)], "stein_hell")
    gesims(b, (X0, 0), (X1, 0), FLUEGEL - .78, KRANZ, "stein_hell")
    zahnschnitt(H, (X0, 0), (X1, 0), FLUEGEL - .60)
    # Giebelseite außen
    tuer = [loch(11.75, 1.9, 0, 2.6, .5, True, "stein_hell")] if s > 0 else []
    seite = [loch(y, 1.15, 5.65, 2.15, 0, laibung="stein_hell") for y in ((3.0, 12.0, 17.0) if s < 0 else (11.75, 17.0))]
    if s > 0:
        T3 = mauer(H, "bau_fluegel", (X, 0), (X, D), 0, FLUEGEL, ST, "bahn_sandstein", "wand_creme", tuer + seite)
    else:
        T3 = mauer(H, "bau_fluegel", (-X, D), (-X, 0), 0, FLUEGEL, ST, "bahn_sandstein", "wand_creme", [dict(q, c=D - q["c"]) for q in seite])
    for q in seite:
        c = q["c"] if s > 0 else D - q["c"]
        fenster(H, T3, c, 1.15, 5.65, 2.15, 0, .20, "lack_weiss", (2, 3))
        rahmung(H, T3, c, 1.15, 5.65, 2.15, 0, .20, .07)
    e0, e1 = (T3 @ np.array([0, 0, 0, 1]))[:2], (T3 @ np.array([D, 0, 0, 1]))[:2]
    gesims(b, e0, e1, FLUEGEL - .78, KRANZ, "stein_hell", 0)
    gesims(b, e0, e1, 4.62, [(.10, 0), (.14, .06), (.14, .26), (.24, .34), (.28, .50)], "stein_hell")
    if s < 0:
        gesims(b, e0, e1, 0, SOCKEL, "granit", 0)
    else:
        rahmung(H, T3, 11.75, 1.9, 0, 2.6, .5, .28, .09, bank=False)
        for a, c in ((0, 10.6), (12.9, D)):
            gesims(b, (X, a), (X, c), 0, SOCKEL, "granit", 0)
        tuerblatt(H, "seite", at(X + .25, 11.75, 0, HALF), 1.8, 2.55)
    # Gleisseite
    if s < 0:
        hin = [loch(x - X0, 1.6, 1.0, 2.0, .5, laibung="stein_hell") for x in (-30.8, -20.4)] + [loch(-25.6 - X0, 2.4, 0, 2.7, .6, True, "stein_hell")]
    else:
        hin = [loch(22.5 - X0, 3.2, 1.0, 2.2, 0, laibung="stein_hell"), loch(31.5 - X0, 3.2, .8, 2.4, 0, laibung="stein_hell"), loch(40.5 - X0, 3.2, .8, 2.4, 0, laibung="stein_hell")]
    ho = [loch(x - X0 + e, 1.15, 5.65, 2.15, 0, laibung="stein_hell") for x in fx for e in (-.85, .85)]
    T4 = mauer(H, "bau_fluegel", (X1, D), (X0, D), 0, FLUEGEL, ST, "bahn_sandstein", "wand_creme", [dict(q, c=L - q["c"]) for q in hin + ho], enden=(False, False))
    for q in hin + ho:
        c = L - q["c"]
        if q["offen"]:
            rahmung(H, T4, c, q["w"], 0, q["h"], q["r"], .26, .07, bank=False)
            tuerblatt(H, "faecher", T4 @ at(c, .3, 0), 2.3, 2.65)
            continue
        fenster(H, T4, c, q["w"], q["u"], q["h"], q["r"], .20, "lack_laden" if q["u"] < 2 else "lack_weiss", (2 if q["w"] < 3 else 3, 2 if q["u"] < 2 else 3))
        rahmung(H, T4, c, q["w"], q["u"], q["h"], q["r"], .20, .07)
    gesims(b, (X1, D), (X0, D), 4.62, [(.10, 0), (.14, .06), (.14, .26), (.24, .34), (.28, .50)], "stein_hell")
    gesims(b, (X1, D), (X0, D), FLUEGEL - .5, [(.10, 0), (.14, .10), (.30, .18), (.34, .46)], "stein_hell")
    # Dach: Mansarde aus Schiefer, Blechdach, Gauben
    z0, zm, ein = FLUEGEL - .02, FLUEGEL + 3.1, 1.35
    xa, xb = X0 + (0 if s > 0 else -.45), X1 + (.45 if s > 0 else 0)
    ia, ib = xa + (0 if s > 0 else ein), xb - (ein if s > 0 else 0)
    d = H.z("bau_dach")
    A = [(xa, -.45, z0), (xb, -.45, z0), (xb, D + .10, z0), (xa, D + .10, z0)]
    B = [(ia, -.45 + ein, zm), (ib, -.45 + ein, zm), (ib, D - .9, zm), (ia, D - .9, zm)]
    for i in range(4):
        if (s > 0 and i == 3) or (s < 0 and i == 1):
            continue
        j = (i + 1) % 4
        m = np.array(A[i]) + np.array(A[j])
        d.flat([A[i], A[j], B[j], B[i]], "schiefer_grau", n=((0, -1, .4), (1, 0, .4), (0, 1, .4), (-1, 0, .4))[i])
        balken(d, B[i], B[j], .22, .18, "zink")
    d.flat(B, "zink", n=(0, 0, 1))
    for k in range(int((ib - ia) / .62)):                                # Stehfalze
        d.rbox((ia + .31 + k * .62, D / 2, zm + .02), (.025, D - 2.2, .05), "zink", .004, 1)
    d.flat([(X0, 0, z0 - .005), (X1, 0, z0 - .005), (X1, D, z0 - .005), (X0, D, z0 - .005)], "stein_hell", n=(0, 0, 1))
    for x in fx:
        gaube(H, x, -.45 + ein * .30, z0 + .55)
    for x in (X0 + 9 if s < 0 else X0 + 7, X0 + 19 if s < 0 else X0 + 20):
        d.rbox((x, 13.0, zm + .9), (1.7, .8, 1.9), "ziegel_rot", .02, 1)
        d.rbox((x, 13.0, zm + 1.9), (1.9, 1.0, .14), "stein_hell", .02, 1)
        for e in (-.5, 0, .5):
            d.revolve([(.13, 0), (.15, .1), (.12, .5), (.14, .55), None, (.14, .55), (.10, .55), (.09, .1)], "terrakotta", 16, "z", (x + e, 13.0, zm + 1.95))
    # Obergeschoss: Büros hinter den Fenstern
    o = H.z("bau_og")
    for y0, y1, ny in ((ST, 4.6, 1), (D - 4.6, D - ST, -1)):
        o.flat([(X0 + .3, y0, 5.0), (X1 - .3, y0, 5.0), (X1 - .3, y1, 5.0), (X0 + .3, y1, 5.0)], "parkett", n=(0, 0, 1))
        o.flat([(X0 + .3, y0, 8.4), (X1 - .3, y0, 8.4), (X1 - .3, y1, 8.4), (X0 + .3, y1, 8.4)], "decke", n=(0, 0, -1))
        yw = y1 if ny > 0 else y0
        o.flat([(X0 + .3, yw, 5.0), (X1 - .3, yw, 5.0), (X1 - .3, yw, 8.4), (X0 + .3, yw, 8.4)], "wand_salon", n=(0, -ny, 0))
        for k in range(1, 6):
            xw = X0 + k * L / 6
            for e in (-.06, .06):
                o.flat([(xw + e, y0, 5.0), (xw + e, y1, 5.0), (xw + e, y1, 8.4), (xw + e, y0, 8.4)], "wand_creme", n=(e, 0, 0))
        for e in (X0 + .3, X1 - .3):
            o.flat([(e, y0, 5.0), (e, y1, 5.0), (e, y1, 8.4), (e, y0, 8.4)], "wand_creme", n=(1 if e == X0 + .3 else -1, 0, 0))
        r = random.Random(3 + s + ny)
        for k, x in enumerate(sorted(fx)):
            for e in (-.85, .85):
                vorhang(H, x + e, (y0 + .10) if ny > 0 else (y1 - .10), 5.55, 1.15, 2.4, 0 if ny > 0 else math.pi)
            yy = lambda d_: (y0 + d_) if ny > 0 else (y1 - d_)
            H.ding("metal_office_desk", x + .6, yy(2.2), 5.0, 0 if ny > 0 else 180, solid=False)
            H.ding("drawer_cabinet", x - 1.2, yy(3.75), 5.0, 0 if ny > 0 else 180, solid=False)
            if k % 2:
                H.ding("potted_plant_01", x - 1.4, yy(.9), 5.0, 40 * k, solid=False)
            H.lampe(x, yy(2.0), 8.0, .8, 5.0, art="rund", oben=True)
            o.rbox((x, yy(2.0), 8.36), (1.4, .3, .06), "leucht_linie", .01, 1)


def vorhang(H, x, y, z, w, h, rz):
    def netz():
        q = Netz()
        for e in (-1, 1):
            P = [[(e * (w / 2 + .1 - u * w * .34), .035 * math.sin(u * 30), zz) for u in np.linspace(0, 1, 28)] for zz in (0, h)]
            q.grid(P, "vorhang_b"), q.grid(np.array(P) + np.array([0, .003, 0]), "vorhang_b", flip=True)
        return q
    H.viel(f"bau_vorhang_{round(w * 100)}", netz, at(x, y, z, rz))


def gaube(H, x, y, z):
    def netz():
        q = Netz()
        w, h = 1.3, 1.35
        for e in (-1, 1):
            q.rbox((e * (w / 2 + .10), .35, h / 2), (.22, 1.0, h), "zink", .02, 1)
        q.rbox((0, .45, -.04), (w + .5, 1.2, .10), "stein_hell", .02, 1)
        L = [(-w / 2 - .22, h - .02), (w / 2 + .22, h - .02)] + [((w / 2 + .22) * math.cos(t), h + .62 * math.sin(t)) for t in np.linspace(.15, math.pi - .15, 13)]
        loop = [(-w / 2, .55), (w / 2, .55), (w / 2, h - .15)] + [(w / 2 * math.cos(t), h - .15 + .45 * math.sin(t)) for t in np.linspace(.3, math.pi - .3, 9)] + [(-w / 2, h - .15)]
        extrude(q, L, -1.0, .24, "zink", None, .02)
        q.flat([(-w / 2, .10, .02), (w / 2, .10, .02), (w / 2, .10, h), (-w / 2, .10, h)], "fensterglas", n=(0, -1, 0))
        for e in (-w / 2 + .04, 0, w / 2 - .04):
            q.rbox((e, .08, h / 2), (.07, .06, h), "lack_weiss", .008, 1)
        for zz in (.05, h * .55, h - .04):
            q.rbox((0, .08, zz), (w, .05, .06), "lack_weiss", .008, 1)
        extrude(q, [(-w / 2 - .3, h - .06), (w / 2 + .3, h - .06), (w / 2 + .26, h + .06), (-w / 2 - .26, h + .06)], -.02, .32, "stein_hell", None, .02)
        return q
    H.viel("bau_gaube", netz, at(x, y, z))


def tuerblatt(H, name, T, w, h):
    """Zweiflügelige Holztür mit Glas, von Hand zu öffnen."""
    for e in (-1, 1):
        q = Netz()
        pw = w / 2 - .01
        a = -e * pw / 2                                                  # Band außen
        q.rbox((a, 0, .30), (pw, .05, .60), "eiche_dunkel", .008, 1)
        q.rbox((a, 0, h - .08), (pw, .05, .16), "eiche_dunkel", .008, 1)
        for k in (-pw / 2 + .055, pw / 2 - .055):
            q.rbox((a + k, 0, h / 2), (.11, .05, h), "eiche_dunkel", .008, 1)
        q.rbox((a, 0, 1.32), (pw - .2, .04, .05), "eiche_dunkel", .006, 1)
        q.rbox((a, 0, h / 2 + .22), (pw - .2, .010, h - .75), "glas_klar", .002, 1)
        for sd in (-1, 1):
            q.tube([(-e * (pw - .06), sd * .03, .95), (-e * (pw - .06), sd * .07, .97), (-e * (pw - .06), sd * .07, 1.25), (-e * (pw - .06), sd * .03, 1.27)], .012, "messing", 8)
        H.teil(f"tuer_{name}_{'l' if e < 0 else 'r'}", q, np.asarray(T) @ at(e * w / 2, 0, .01), art="dreh", grad=e * 88, text="Tür")


def innenwand(H, p0, p1, h, ma, mi, loecher=(), t=.2):
    return mauer(H, "bau_innen", p0, p1, 0, h, t, ma, mi, loecher, enden=(True, True))


def raum(H, x0, y0, x1, y1, h, bo, de="decke", lampen=(), sockel=None):
    b = H.z("bau_innen")
    b.flat([(x0, y0, 0), (x1, y0, 0), (x1, y1, 0), (x0, y1, 0)], bo, n=(0, 0, 1))
    b.flat([(x0, y0, h), (x1, y0, h), (x1, y1, h), (x0, y1, h)], de, n=(0, 0, -1))
    for e in (("x", y0 + .06), ("x", y1 - .06)):                          # Deckenkehle
        b.rbox(((x0 + x1) / 2, e[1], h - .07), (x1 - x0, .14, .14), "stuck_innen", .05, 2)
    for xx in (x0 + .06, x1 - .06):
        b.rbox((xx, (y0 + y1) / 2, h - .07), (.14, y1 - y0, .14), "stuck_innen", .05, 2)
    for l in lampen:
        kugelleuchte(H, l[0], l[1], h, *(l[2:] or (.9, 1.0, 6.5)))


def ladenfront(H, x0, x1, y, rz, name, mat, h=3.3, hh=.62, font="Playfair"):
    """Holzblende mit Leuchtschrift über einer Ladenöffnung."""
    b = H.z("ladenfront")
    w = x1 - x0
    T = at((x0 + x1) / 2, y, 0, rz)
    b.add(Netz().rbox((0, -.04, h + hh / 2 + .02), (w + .30, .12, hh), mat, .02), T)
    b.add(Netz().rbox((0, -.10, h + hh + .04), (w + .42, .22, .08), mat, .02), T)
    for z in (h + .08, h + hh - .04):
        b.add(Netz().rbox((0, -.103, z), (w + .16, .010, .014), "schriftgold", .003, 1), T)
    for e in (-1, 1):
        b.add(Netz().rbox((e * (w / 2 + .07), -.04, h / 2), (.16, .12, h), mat, .015), T)
        b.add(Netz().rbox((e * (w / 2 + .07), -.05, .16), (.20, .15, .32), mat, .02), T)
    text(b, name, font, hh * .50, "leuchtweiss", T @ at(0, -.105, h + hh * .36), .012)


def innen_links(H):
    h = 4.55
    g = H.z("innen_links_glas")
    b = H.z("innen_links")
    ix = -XH + 0
    # Zwischenwände: Laufrichtung so, dass "außen" im jeweils ersten Raum liegt
    innenwand(H, (-31, 10), (-18, 10), h, "wand_creme", "wand_creme", [loch(6.5, 7.0, 0, 3.3, 0, True, "eiche_dunkel")])   # Reisezentrum | Flur
    innenwand(H, (-31, ST), (-31, 10.2), h, "wand_creme", "wand_gruen", ())       # Wartesaal liegt links (innen)
    innenwand(H, (-X + ST, 8.4), (-31, 8.4), h, "wand_gruen", "wand_creme", [loch(11.0, 1.8, 0, 2.5, .5, True, "eiche_dunkel")])
    innenwand(H, (-33.4, 13.5), (-18, 13.5), h, "wand_creme", "wand_creme", [loch(7.7, 9.0, 0, 3.3, 0, True, "stein_hell")])
    innenwand(H, (-33.4, D - ST), (-33.4, 13.5), h, "wand_creme", "wand_creme", ())
    raum(H, -31 + .1, ST, -18, 10.1, h, "boden_schach", lampen=[(-28.4, 3.2), (-28.4, 7.4), (-24.4, 3.2), (-24.4, 7.4), (-20.6, 3.2), (-20.6, 7.4)])
    raum(H, -X + ST, ST, -31 + .1, 8.5, h, "parkett", "decke", [(-42.2, 4.4), (-33.8, 4.4)])
    fl = H.z("bau_innen")                                                 # Nische zum Wartesaal, ohne Überdeckung mit dem Reisezentrum
    fl.flat([(-36, 8.5, 0), (-30.9, 8.5, 0), (-30.9, 10.1, 0), (-36, 10.1, 0)], "boden_bahnhof", n=(0, 0, 1))
    fl.flat([(-36, 8.5, h), (-30.9, 8.5, h), (-30.9, 10.1, h), (-36, 10.1, h)], "decke", n=(0, 0, -1))
    raum(H, -36, 10.1, -18, 13.6, h, "boden_bahnhof", lampen=[(-34.6, 11.0), (-30, 11.8), (-25.6, 11.8), (-21.2, 11.8)])
    raum(H, -36, 13.6, -18, D - ST + .02, h, "boden_bahnhof", lampen=[(-34.6, 16.6), (-30.5, 16.6), (-25.6, 16.6), (-20.6, 16.6)])
    # --- Reisezentrum
    r = H.z("reisezentrum")
    ladenfront(H, -28, -21, 10.2, math.pi, "Reisezentrum", "eiche_dunkel")
    r.rbox((-29.0, 5.4, .53), (.75, 7.6, 1.02), "zug_nussbaum", .02)
    r.rbox((-28.95, 5.4, 1.06), (.95, 7.8, .05), "marmor_dunkel", .012)
    r.rbox((-28.61, 5.4, .55), (.02, 7.3, .84), "eiche_dunkel", .006, 1)
    r.rbox((-28.60, 5.4, .12), (.03, 7.5, .03), "messing", .006, 1)
    H.wand(-29.45, 1.5, 0, -28.5, 9.3, 1.09)
    for k in range(4):
        y = 2.5 + k * 1.93
        g.rbox((-28.72, y, 1.55), (.012, 1.5, .90), "glas_klar", .003, 1)
        for e in (-.76, .76):
            r.rbox((-28.72, y + e, 1.55), (.03, .03, .94), "messing", .004, 1)
        r.rbox((-28.72, y, 2.02), (.05, 1.6, .05), "messing", .008, 1)
        H.schirm(f"schalter_{k}", -28.70, y, 2.32, .90, .36, HALF)
        r.tube([(-28.72, y, 2.04), (-28.72, y, 2.12)], .02, "messing", 8)
        H.ding("classic_laptop", -29.15, y, 1.085, 90, scale=.8, solid=False)
        H.ding("modern_arm_chair_01", -29.95, y, 0, 90, solid=False)
        r.rbox((-28.62, y + .55, 1.12), (.20, .24, .09), "flug_metall", .01)
    r.rbox((-30.72, 5.4, 1.1), (.40, 8.2, 2.2), "zug_nussbaum", .015)
    rr = random.Random(5)
    for k in range(8):
        for z in (.45, .95, 1.45, 1.92):
            r.rbox((-30.50, 1.8 + k * 1.03, z), (.03, .94, .42), "eiche", .006, 1)
            for j in range(9):
                r.rbox((-30.47, 1.42 + k * 1.03 + j * .095, z + rr.uniform(-.02, .02)), (.035, rr.uniform(.05, .08), rr.uniform(.26, .34)), rr.choice(("karton_rot", "karton_lila", "bahn_petrol", "gebaeck_c", "papier_creme", "bahn_gruen_hell")), .004, 1)
    H.wand(-31, 1.3, 0, -30.5, 9.5, 2.2)
    H.schirm("netz", -30.86, 5.4, 3.25, 3.0, 1.5, HALF)
    stanchion(r, [(-26.6, 2.0), (-26.6, 4.6)]), stanchion(r, [(-25.2, 3.0), (-25.2, 5.6)])
    H.wand(-26.7, 1.9, 0, -26.5, 4.7, 1), H.wand(-25.3, 2.9, 0, -25.1, 5.7, 1)
    gitterbank(H, at(-20.6, .55 + .55, 0, math.pi), 5)
    kuebel(H, -23.0, 1.1)
    # Beratungstisch
    H.ding("round_wooden_table_02", -21.2, 7.4, 0, 0)
    stuehle(H, -21.2, 7.4, .85, (90, 210, 330))
    # --- Wartesaal
    w = H.z("wartesaal")
    for x0, y0, x1, y1, rz in ((-X + ST, 8.4, -34.42, 8.4, 0), (-32.48, 8.4, -31.0, 8.4, 0), (-31.0, 8.4, -31.0, ST, -HALF), (-X + ST, ST, -X + ST, 8.4, HALF)):
        taefer(w, (x0, y0), (x1, y1), 1.35)
    H.ding("scandinavian_masonry_heater", -X + ST + .75, 4.5, 0, 90)
    H.ding("vintage_grandfather_clock_01", -39.8, 8.12, .12, 0)
    for x in (-41.0, -37.4):
        holzbank(H, at(x, 4.4, 0, HALF), 3.0, True, 4)
    for x, y, dr in ((-32.0, 2.2, 90 - 180), (-32.0, 4.0, -90), (-32.0, 5.8, -90)):
        H.ding("mid_century_lounge_chair", x, y, 0, dr)
        sitz(H, at(x, y, 0, math.radians(dr)), 0, .05, .42)
    H.ding("coffee_table_round_01", -33.9, 3.4, 0, 10, scale=.8)
    for k, (d_, x) in enumerate((("gemaelde_17", -42.6), ("gemaelde_12", -38.4))):
        bild(H, f"warte_{k}", d_, x, 8.4 - .01, 2.75, 0, 1.6 if k else 1.25, 1.17 if k else 1.57)
    bild(H, "warte_3", "gemaelde_19", -31.01, 4.4, 2.75, -HALF, 2.2, 1.6)
    kuebel(H, -44.0, 1.2, 0, .9), kuebel(H, -44.0, 7.7, 0, .9)
    w.flat([(x, y, .006) for x, y in rechteck(-41.6, 1.7, -36.8, 7.1)], "teppich", n=(0, 0, 1))
    for i, (x, y) in enumerate(((-34.0, 3.2), (-33.7, 3.6))):
        for k in range(3):
            w.add(druck(i * 9 + k * 5), at(x, y, .398 + k * .0085, i + k * .35, -HALF) @ at(0, 0, -.15))
    w.flat([(x, y, .006) for x, y in rechteck(-35.0, 1.5, -31.35, 6.6)], "teppich", n=(0, 0, 1))
    for x in (-37.0, -35.5):                                              # Sessel an der grünen Wand, dazwischen Beistelltisch
        H.ding("ArmChair_01", x, 7.75, 0, 0)
        sitz(H, at(x, 7.75, 0, 0), 0, .05, .44)
    H.ding("side_table_01", -36.25, 7.95, 0, 0)
    H.ding("vintage_oil_lamp", -36.32, 7.95, .55, 20, solid=False)
    w.add(druck(12), at(-36.12, 7.85, .558, .4, -HALF) @ at(0, 0, -.15))
    bild(H, "warte_4", "gemaelde_10", -36.25, 8.39, 2.75, 0, 1.3, 1.4)
    for x in (-43.7, -40.6, -37.4, -35.0):
        lampe_wand(H, x, 8.39, 2.5, 0, .4, 3.5)
    for y in (1.6, 7.0):
        lampe_wand(H, -31.01, y, 2.5, -HALF, .4, 3.5)
        lampe_wand(H, -X + ST + .01, y, 2.5, HALF, .4, 3.5)
    magazinwand(H, w, at(-31.02, 7.25, 0, -HALF) @ at(0, 0, 0), 1.2, 3)
    sign(b, -33.45, 8.63, 3.35, math.pi, [("icon", "warten"), ("text", "WARTESAAL")], .34, False)
    # --- Schließfächer und Gepäckaufbewahrung
    schliessfach(H, 1, -32.0, D - ST - .42, 0, 5)
    schliessfach(H, 2, -22.6, D - ST - .42, 0, 6)
    for k, x in enumerate((-29.6, -21.6)):
        schliessfach(H, 5 + k, x, 16.2, 0, 4)
        schliessfach(H, 7 + k, x, 16.2 + .82, math.pi, 4)
    plaque(b, "schluessel", -25.7 - 4.9, 13.48, 1.9, 0, .34)
    gitterbank(H, at(-25.6, 15.9, 0, HALF), 3)
    H.ding("vintage_telephone_wall_clock", -33.18, 14.6, 1.5, 90, solid=False)
    # --- WC
    restroom(H, "links", -X + ST, 8.55, 0, True, 9.0 - ST, D - ST - 8.55)
    sign(b, -34.55, 13.45, 3.2, 0, [("icon", "mann"), ("icon", "frau"), ("text", "TOILETTES")], .36, True, 1.1)
    # Flur
    for x, d_ in ((-19.6, "normandie"), (-32.3, "elsass")):
        plakat(H, x, 13.48, 1.75, 0, d_)
    abfalltrio(H, -35.35, 8.85, 0, math.pi)


def taefer(b, p0, p1, h, mat="eiche_dunkel"):
    """Holzvertäfelung vor einer Wand; Betrachter rechts der Laufrichtung."""
    p0, p1 = np.array(p0, float), np.array(p1, float)
    L = float(np.linalg.norm(p1 - p0))
    T = at(p0[0], p0[1], 0, math.atan2(*(p1 - p0)[::-1]))
    b.add(Netz().rbox((L / 2, -.02, h / 2), (L, .03, h), mat, .004, 1), T)
    b.add(Netz().rbox((L / 2, -.045, h), (L, .08, .06), mat, .02, 2), T)
    b.add(Netz().rbox((L / 2, -.04, .09), (L, .05, .18), mat, .012, 1), T)
    n = max(1, round(L / .7))
    for i in range(n):
        w = L / n
        b.add(Netz().rbox(((i + .5) * w, -.04, h * .54), (w - .20, .02, h - .48), mat, .009, 2), T)
        b.add(Netz().rbox((i * w + .02 * (i == 0), -.036, h * .54), (.07, .02, h - .28), mat, .006, 1), T)


def innen_rechts(H):
    h = 4.55
    b = H.z("innen_rechts")
    g = H.z("innen_rechts_glas")
    innenwand(H, (18, 10), (X - ST, 10), h, "wand_laden", "wand_creme", [loch(6.8, 5.0, 0, 3.3, 0, True, "eiche_dunkel"), loch(20.2, 7.0, 0, 3.3, 0, True, "eiche_dunkel")])
    innenwand(H, (31.5, ST), (31.5, 10.1), h, "wand_creme", "wand_rot", ())
    innenwand(H, (18, 13.5), (X - ST, 13.5), h, "wand_creme", "wand_laden", [loch(4.5, 6.6, 0, 3.3, 0, True, "eiche_dunkel"), loch(13.5, 6.4, 0, 3.3, 0, True, "eiche_dunkel"), loch(22.3, 6.2, 0, 3.3, 0, True, "eiche_dunkel")])
    innenwand(H, (27, 13.6), (27, D - ST), h, "wand_gruen", "wand_sonne", ())
    innenwand(H, (36, 13.6), (36, D - ST), h, "wand_blau", "wand_gruen", ())
    raum(H, 18, ST, 31.6, 10.1, h, "boden_schach", "decke", [(21, 3.3), (21, 7.3), (24.8, 3.3), (24.8, 7.3), (28.2, 5.3)])
    raum(H, 31.6, ST, X - ST, 10.1, h, "parkett_eiche", "decke", [(34.6, 3.2), (34.6, 7.6), (38.4, 3.2), (38.4, 7.6), (42.2, 3.2), (42.2, 7.6)])
    raum(H, 18, 10.1, X - ST, 13.6, h, "boden_bahnhof", "decke", [(21.5, 11.8), (26, 11.8), (30.5, 11.8), (35, 11.8), (39.5, 11.8), (43, 11.8)])
    raum(H, 18, 13.6, 27.1, D - ST + .02, h, "boden_terra", "decke", [(20.2, 16.4), (23.2, 16.4), (26, 16.4)])
    raum(H, 27.1, 13.6, 36.1, D - ST + .02, h, "boden_beton", "decke", [(29.2, 16.6), (32.0, 16.6), (34.6, 16.6)])
    raum(H, 36.1, 13.6, X - ST, D - ST + .02, h, "parkett", "decke", [(38, 16.6), (40.6, 16.6), (43, 16.6)])
    # --- Brasserie
    c = H.z("brasserie")
    ladenfront(H, 22.3, 27.3, 10.2, math.pi, "Brasserie du Quai", "lack_wein")
    taefer(c, (18.3, ST), (18.3, .9), 1.2), taefer(c, (31.29, 9.98), (31.29, ST), 1.2)
    counter(H, "brasserie", 29.6, 6.6, 0, -HALF, 5.2, .7, 1.08, "zug_nussbaum", "marmor_dunkel")
    vitrine(H, "brasserie", 29.65, 2.6, 0, -HALF, 2.0)
    coffee_machine(c, at(29.7, 8.3, 1.10, -HALF))
    H.ding("CashRegister_01", 29.7, 4.6, 1.10, -90, scale=.75, solid=False)
    c.rbox((31.06, 6.6, .45), (.44, 5.2, .90), "zug_nussbaum", .015)
    c.rbox((31.06, 6.6, .92), (.48, 5.3, .04), "marmor_dunkel", .01)
    c.rbox((31.285, 6.6, 2.1), (.02, 5.0, 2.2), "spiegel", .004, 1)
    for k, z in enumerate((1.45, 1.90, 2.35, 2.80)):
        c.rbox((31.13, 6.6, z), (.28, 5.0, .03), "glas_klar" if k % 2 else "zug_nussbaum", .004, 1)
        c.rbox((31.25, 6.6, z - .02), (.02, 4.9, .012), "leucht_linie", .002, 1)
        flaschenreihe(H, at(31.13, 6.6, z + .016, -HALF), 4.8, 40 + k)
    H.wand(30.82, 3.9, 0, 31.5, 9.3, 3)
    for x, y in ((20.2, 1.9), (23.2, 1.9), (26.2, 1.9), (20.2, 4.9), (23.2, 4.9), (26.2, 4.9), (20.2, 7.9)):
        H.ding("round_wooden_table_02", x, y, 0, x * 40)
        stuehle(H, x, y, .72, (0, 180) if y > 2 else (90, 270, 180))
        H.ding("tea_set_01", x + .05, y, .75, x * 77 % 360, scale=.7, solid=False)
    for y in (4.9, 6.1, 7.3):
        H.ding("bar_chair_round_01", 28.75, y, 0, 0)
        sitz(H, at(28.75, y, 0, HALF), 0, 0, .75)
    for x, d_ in ((20.4, "gemaelde_3"), (28.9 + .6, "gemaelde_6")):
        bild(H, "brass_" + d_, d_, x, 9.99, 2.5, 0, 1.0, 1.08 if d_.endswith("3") else 1.22)
    kuebel(H, 18.9, 9.3, 0, .9), kuebel(H, 27.4, 9.35, 0, .8)
    # Wandgestaltung: Vertäfelung unter den Fenstern, Vorhänge, Spiegel, Bilder und Leuchten
    taefer(c, (31.5, ST), (18.3, ST), .90)
    for x in (20.25, 24.75, 29.25):
        vorhang(H, x, ST + .10, .95, 2.5, 2.55, 0)
        c.tube([(x - 1.6, ST + .12, 3.52), (x + 1.6, ST + .12, 3.52)], .016, "messing", 12)
        for e in (-1.6, 1.6):
            c.revolve([(.0005, -.03), (.026, -.018), (.030, 0), (.026, .018), (.0005, .03)], "messing", 16, "z", (x + e, ST + .12, 3.52))
    for x, d_ in ((22.5, "gemaelde_10"), (27.0, "gemaelde_15")):
        bild(H, "brass_" + d_, d_, x, ST + .01, 2.35, math.pi, .74, .80)
    for y, w_ in ((2.6, 1.3), (5.3, 1.9), (8.0, 1.3)):
        c.add(Netz().rbox((0, -.012, 0), (w_, .012, 1.25), "spiegel", .004, 1), at(18.32, y, 2.15, HALF))
        q = Netz()
        extrude(q, rrect(-w_ / 2 - .07, -.70, w_ / 2 + .07, .70, .05, 5), 0, .05, "schriftgold", None, .015, holes=[rrect(-w_ / 2, -.63, w_ / 2, .63, .03, 5)])
        c.add(q, at(18.33, y, 2.15, HALF))
    for y in (1.35, 3.85, 6.75, 9.2):
        lampe_wand(H, 18.32, y, 2.25, HALF, .4, 3.5)
    for x, y in ((20.2, 1.9), (23.2, 4.9), (26.2, 1.9), (20.2, 7.9)):
        H.viel("flasche_0", lambda: flasche(0), at(x - .16, y + .14, .752, x))
    tafel_steller(H, 21.4, 10.95, 0, math.pi - .25, ["Plat du jour", "Soupe à l'oignon  7", "Croque Monsieur  9", "Tarte Tatin  6", "Café  2,50"])
    # --- Presse
    ladenfront(H, 34.7, 41.7, 10.2, math.pi, "Presse & Livres", "lack_petrol")
    for i, (x, y, w) in enumerate(((35.0, 3.6, "heft"), (38.2, 3.6, "schoko"), (41.4, 3.6, "heft"), (35.0, 6.6, "schoko"), (38.2, 6.6, "heft"))):
        gondola(H, x, y, 0, HALF, 2.4, 1.5, w, 20 + i, True, "presse")
    counter(H, "presse", 42.6, 7.4, 0, -HALF, 3.4, .7, 1.05, "zug_nussbaum", "marmor_dunkel")
    H.ding("CashRegister_01", 42.6, 7.9, 1.075, -90, scale=.75, solid=False)
    pr = H.z("presse")
    magazinwand(H, pr, at(31.72, 5.0, 0, HALF), 8.0, 7)
    magazinwand(H, pr, at(X - ST - .02, 5.0, 0, -HALF), 8.0, 8)
    for y in (2.3, 5.0, 7.7):                                             # große Reiseplakate über den Heften
        for x, rz, n in ((31.62, HALF, ("alpen", "nizza", "paris")), (X - ST - .01, -HALF, ("bretagne", "provence", "elsass"))):
            d_ = n[int(y / 2.7)]
            bild(H, f"presse_{d_}", "reise_" + d_, x, y, 3.38, rz, 1.0, 1.4, "eiche_dunkel", .05)
    for x, y in ((34.7, 9.4), (32.3, 1.1)):
        kuebel(H, x, y, 0, .75)
    # --- Bäckerei
    ladenfront(H, 19.2, 25.8, 13.5, 0, "Boulangerie", "lack_ocker", font="Lobster")
    vitrine(H, "baeckerei", 23.6, 16.9, 0, 0, 3.0)
    vitrine(H, "baeckerei", 20.6, 16.9, 0, 0, 2.4)
    ba = H.z("baeckerei")
    counter(H, "baeckerei", 26.0, 16.95, 0, 0, 1.5, .7, 1.05, "zug_nussbaum", "marmor_theke")
    H.ding("CashRegister_01", 25.9, 17.0, 1.075, 0, scale=.75, solid=False)
    for z in (1.0, 1.45, 1.90, 2.35):
        for x0, x1 in ((18.3, 20.7), (24.4, 26.8)):
            ba.rbox(((x0 + x1) / 2, D - ST - .22, z), (x1 - x0, .40, .035), "eiche", .006)
            for j in range(int((x1 - x0 - .2) / .3)):
                def laib():
                    m = Netz()
                    m.loft([[(xq, .085 * s_ * math.cos(a_), .06 * s_ * math.sin(a_) + .055) for a_ in np.linspace(0, TAU, 15)[:-1]] for xq, s_ in ((-.14, .25), (-.12, .65), (-.07, .95), (0, 1.05), (.07, .95), (.12, .65), (.14, .25))], "brot", True, True)
                    for t_ in (-.06, 0, .06):
                        m.add(Netz().rbox((0, 0, .118), (.09, .012, .008), "gebaeck_c", .003, 1), at(t_, 0, 0, .6))
                    return m
                H.viel("brotlaib", laib, at(x0 + .25 + j * .3, D - ST - .24, z + .018, HALF + j * .13 + z))
    for x0, x1 in ((18.3, 20.7), (24.4, 26.8)):
        ba.rbox(((x0 + x1) / 2, D - ST - .02, 1.45), (x1 - x0 + .06, .03, 2.3), "eiche_dunkel", .006)
        ba.rbox(((x0 + x1) / 2, D - ST - .22, .45), (x1 - x0 + .06, .44, .9), "zug_nussbaum", .01)
    H.wand(18.3, D - ST - .45, 0, 20.75, D - ST, 2.6), H.wand(24.4, D - ST - .45, 0, 26.9, D - ST, 2.6)
    for x0, x1 in ((18.3, 20.7), (24.4, 26.8)):                          # Regalwangen und Kranz
        for e in (x0 - .015, x1 + .015):
            ba.rbox((e, D - ST - .22, 1.32), (.035, .44, 2.64), "eiche_dunkel", .006, 1)
        ba.rbox(((x0 + x1) / 2, D - ST - .23, 2.66), (x1 - x0 + .12, .50, .07), "eiche_dunkel", .02, 2)
    taefer(ba, (18.12, 13.7), (18.12, D - ST), 1.15), taefer(ba, (26.79, D - ST), (26.79, 13.7), 1.15)
    text(ba, "Boulangerie", "Lobster", .46, "schriftgold", at(22.55, D - ST - .01, 3.55), .03)
    ba.rbox((22.55, D - ST - .02, 3.42), (3.3, .03, .03), "schriftgold", .004, 1)
    tafelwand(H, 18.14, 16.0, 2.15, HALF, 1.7, 1.25, [("Baguette", "1,20"), ("Pain de campagne", "3,40"), ("Croissant", "1,40"), ("Éclair au café", "3,20"), ("Tarte aux fraises", "4,10")], "Pain du jour")
    tafelwand(H, 26.78, 15.3, 2.15, -HALF, 1.3, 1.1, [("Café", "2,50"), ("Chocolat", "3,20"), ("Thé", "2,20"), ("Citron pressé", "3,50")], "À emporter")
    wandbrett(ba, 18.13, 18.2, 1.75, HALF, 1.6)
    for k in range(3):
        H.ding(("wicker_basket_01", "jug_01", "wooden_bowl_01")[k], 18.27, 17.7 + k * .5, 1.77, 90 + k * 20, solid=False)
    for y in (14.9, 17.3):
        lampe_wand(H, 26.79, y + 1.6, 2.45, -HALF, .35, 3.0)
    tafel_steller(H, 18.9 + .1, 13.0, 0, .2, ["Pain du jour", "Baguette  1,20", "Croissant  1,40", "Éclair  3,20", "Tartelette  3,80"])
    # --- Blumen
    ladenfront(H, 28.3, 34.7, 13.5, 0, "Fleurs", "lack_salbei", font="Lobster")
    blumenstand(H, "blumen", 28.2, 16.6, 0, HALF, 4.2, 3, 1)
    blumenstand(H, "blumen", 32.0, D - ST - .75, 0, 0, 3.4, 3, 2)
    blumenstand(H, "blumen", 34.95, 14.9, 0, -HALF, 2.0, 2, 3)
    counter(H, "blumen", 34.7, 17.6, 0, -HALF, 2.0, .7, 1.0, "eiche", "eiche")
    bl = H.z("blumen")
    H.ding("potted_plant_01", 29.8, 18.8, 0, 30, solid=False)
    H.ding("wooden_bucket_01", 33.0, 14.4, 0, 20)
    H.ding("watering_can_metal_01", 33.6, 15.0, 0, 70, solid=False)
    bl.rbox((31.4, 16.0, .36), (1.9, .95, .04), "eiche", .01), bl.rbox((31.4, 16.0, .70), (1.2, .50, .04), "eiche", .01)     # Pflanzentisch
    for e in (-1, 1):
        for f in (-1, 1):
            bl.rbox((31.4 + e * .88, 16.0 + f * .40, .17), (.06, .06, .34), "eiche", .006, 1), bl.rbox((31.4 + e * .54, 16.0 + f * .19, .53), (.05, .05, .32), "eiche", .006, 1)
    H.wand(30.4, 15.5, 0, 32.4, 16.5, .75)
    for i, (dx, dy, z, m, r_, s_) in enumerate(((-.72, -.30, .38, "fern_02", .09, .55), (-.72, .28, .38, "calathea_orbifolia_01", .10, .55), (.74, -.28, .38, "flower_gazania", .08, 1.0), (.74, .30, .38, "anthurium_botany_01", .10, .60),
                                               (-.24, -.36, .38, "flower_ursinia", .07, 1.0), (.24, -.36, .38, "periwinkle_plant", .07, 1.1), (-.36, 0, .72, "anthurium_botany_01", .11, .8), (.04, .02, .72, "flower_gazania", .08, 1.1), (.40, 0, .72, "fern_02", .10, .6))):
        topfpflanze(H, 31.4 + dx, 16.0 + dy, z, m, r_, s_, ("terrakotta_glasiert", "porzellan")[i % 2])
    for k, z in enumerate((1.75, 2.35)):                                 # Wandbretter über dem Stufenregal
        wandbrett(bl, 27.13, 16.6, z, HALF, 4.0)
        for i in range(7):
            if (i + k) % 4 == 3:
                H.ding(("ceramic_vase_01", "ceramic_vase_03")[k], 27.27, 14.9 + i * .56, z + .018, i * 40, solid=False)
            else:
                topfpflanze(H, 27.26, 14.9 + i * .56, z + .018, ("fern_02", "calathea_orbifolia_01", "flower_ursinia", "periwinkle_plant")[(i * 3 + k) % 4], .08, .5 if (i * 3 + k) % 4 < 2 else 1.0, ("porzellan", "terrakotta_glasiert")[(i + k) % 2])
    wandbrett(bl, 35.79, 17.6, 1.55, -HALF, 2.4)
    for i in range(5):
        H.ding(("ceramic_vase_02", "antique_ceramic_vase_01", "ceramic_vase_04", "planter_pot_clay", "ceramic_vase_01")[i], 35.66, 16.65 + i * .48, 1.568, i * 50, solid=False)
    text(bl, "Fleurs", "Lobster", .52, "schriftgold", at(35.79, 17.6, 2.55, -HALF), .03)
    for x, m in ((34.55, "papier_creme"), (34.68, "karton_rosa"), (34.80, "bahn_gruen_hell")):     # Papierrollen auf der Theke
        zylinder(bl, (x, 16.95, 1.065), (x, 17.45, 1.065), .045, m, 20)
    for x, y in ((29.6, 14.6), (34.2, 18.9)):
        kuebel(H, x, y, 0, .7)
    # --- Modellbahnladen
    ladenfront(H, 37.2, 43.4, 13.5, 0, "Trains Miniatures", "lack_blau")
    modellbahn(H, "modellladen", 40.4, 16.5, 0, 2.6, 1.3)
    mo = H.z("modellladen")
    for k, z in enumerate((.35, .85, 1.35, 1.85, 2.35)):
        for x in (36.42, X - ST - .22):
            mo.rbox((x, 16.6, z), (.42, 4.6, .035), "eiche", .006)
            for j in range(11):
                rz = HALF if x < 40 else -HALF
                if (j + k) % 3 == 0:
                    H.viel("spielzug", spielzug, at(x + (.03 if x < 40 else -.03), 14.6 + j * .4, z + .018, 0))
                else:
                    i_ = (j * 5 + k * 7 + (x > 40) * 3) % 12
                    for t in range(1 if (j + k) % 2 else 2):
                        mo.add(schachtel(i_), at(x + (.05 if x < 40 else -.05), 14.6 + j * .4, z + .018 + t * .222, rz + .04 * (j % 3 - 1)))
    for x, e in ((36.22, 1), (X - ST - .02, -1)):
        mo.rbox((x, 16.6, 1.3), (.03, 4.7, 2.6), "eiche_dunkel", .006)
        for yy in (14.28, 16.6, 18.92):
            mo.rbox((x + e * .21, yy, 1.3), (.42, .035, 2.6), "eiche_dunkel", .006)
        H.wand(x, 14.2, 0, x + e * .44, 19.0, 2.6)
    for i, (x, d_) in enumerate(((37.6, "normandie"), (43.2, "alpen"))):
        bild(H, "modell_" + d_, "reise_" + d_, x, D - ST - .01, 2.4, 0, .86, 1.2, "eiche_dunkel", .05)
    text(mo, "Trains Miniatures", "Lobster", .42, "schriftgold", at(40.4, D - ST - .01, 3.5), .03)
    taefer(mo, (36.7, D - ST), (X - ST - .5, D - ST), .95, "lack_blau")
    for y0 in (14.7, 17.0):                             # Großmodelle auf dem Kranz
        for x in (36.42, X - ST - .22):
            for t in range(3):
                H.viel("spielzug", spielzug, at(x, y0 + t * .75, 2.62, HALF) @ np.diag([1.6, 1.6, 1.6, 1]))
            mo.rbox((x, 16.6, 2.60), (.46, 4.7, .035), "eiche_dunkel", .006)
    counter(H, "modellladen", 40.6, 18.9, 0, 0, 2.2, .6, 1.0, "zug_nussbaum", "eiche")
    # Flur
    geldautomat(b, 32.9, 10.58, math.pi)
    H.wand(32.4, 10.2, 0, 33.4, 11.0, 2.0)
    kuebel(H, 28.4, 10.7, 0, .8)
    kuebel(H, 43.4 - .2, 10.75, 0, .8)
    plakat(H, 30.2, 10.22, 1.75, math.pi, "bordeaux")
    abfalltrio(H, 26.9, 13.2, 0, 0)
    putzwagen(b, 35.9, 13.05, 0)
    H.wand(35.3, 12.8, 0, 36.6, 13.35, 1.1)


def schachtel(i, w=.33, h=.22, d=.12):
    """Modellbahnkarton mit Bild auf der Vorderseite, Blick nach -y."""
    uv = feld(i, 4, 3)
    q = Netz()
    x, y = w / 2, d / 2
    e = (uv[0], uv[3] - .04, uv[0] + .02, uv[3] - .01)                    # Seiten in der Grundfarbe
    blatt(q, [(-x, -y, 0), (x, -y, 0), (x, -y, h), (-x, -y, h)], (0, -1, 0), uv, "titel_kartons")
    blatt(q, [(-x, y, 0), (-x, -y, 0), (-x, -y, h), (-x, y, h)], (-1, 0, 0), e, "titel_kartons")
    blatt(q, [(x, -y, 0), (x, y, 0), (x, y, h), (x, -y, h)], (1, 0, 0), e, "titel_kartons")
    blatt(q, [(-x, -y, h), (x, -y, h), (x, y, h), (-x, y, h)], (0, 0, 1), e, "titel_kartons")
    return q


def magazinwand(H, b, T, L, seed):
    """Zeitschriftenwand mit fünf schrägen Ebenen."""
    r = random.Random(seed)
    q = Netz()
    q.rbox((0, -.02, 1.25), (L, .04, 2.4), "zug_nussbaum", .006, 1)
    q.rbox((0, -.20, .16), (L, .40, .32), "zug_nussbaum", .01, 1)
    for k in range(5):
        z = .42 + k * .42
        y = -.36 + k * .06
        q.rbox((0, y, z), (L, .05, .10), "eiche", .006, 1)
        n = int(L / .235)
        for i in range(n):
            q.add(druck((i * 5 + k * 7 + seed + r.randrange(3)) % 24), at(-L / 2 + (i + .5) * L / n, y + .055, z + .03, r.uniform(-.02, .02), -.20))
            for t in (1, 2):                                             # weitere Hefte dahinter
                q.add(Netz().rbox((0, 0, .15), (.21, .006, .296), "papier", .001, 1), at(-L / 2 + (i + .5) * L / n + .003 * t, y + .055 + .008 * t, z + .031, 0, -.20))
    b.add(q, T)
    wand_T(H, T, -L / 2, -.42, 0, L / 2, 0, 2.45)


def spielzug():
    """Kleine Holzlok für das Regal; Länge entlang y."""
    q = Netz()
    q.rbox((0, 0, .035), (.07, .24, .02), "eiche", .006)
    zylinder(q, (0, -.11, .078), (0, .03, .078), .031, "karton_rot", 16, .004)
    q.rbox((0, .075, .085), (.07, .085, .085), "bahn_petrol", .006)
    q.rbox((0, .075, .134), (.085, .10, .014), "schild_gelb_matt", .005)
    q.revolve([(.011, .10), (.010, .135), (.018, .15), (.0005, .15)], "flug_dunkel", 12, "z", (0, -.075, 0))
    for y in (-.08, 0, .08):
        for e in (-1, 1):
            q.revolve([(.0005, -.006), (.024, -.005), (.024, .005), (.0005, .006)], "schild_gelb_matt", 14, "x", (e * .040, y, .024))
    return q


# ---- Vordach, Uhrturm --------------------------------------------------------------------------------------------------------
def vordach(H):
    b, g = H.z("vordach"), H.z("vordach_glas")
    x0, x1, y0, z0, z1 = -14.0, 14.0, -4.8, 4.02, 4.36
    m = "bahn_gruen"
    n = 14
    for i in range(n + 1):
        x = x0 + (x1 - x0) * i / n
        balken(b, (x, -.1, z0), (x, y0, z1), .07, .16 if i % 2 == 0 else .10, m)
        if i % 2 == 0:                                                   # Konsole mit Ringen und Zugstange
            b.rbox((x, -.10, z0 - .55), (.12, .14, 1.0), m, .015)
            b.tube([(x, -.12, z0 - 1.0), (x, -.75, z0 - .82), (x, -1.45, z0 - .38), (x, -1.9, z0 + .06)], .028, m, 8)
            for k, (yy, zz, r) in enumerate(((-.42, -.42, .26), (-.86, -.30, .16), (-1.18, -.17, .09))):
                b.tube([(x, yy + r * math.cos(t), z0 + zz + r * math.sin(t)) for t in np.linspace(0, TAU, 25)], .014, m, 6, False)
    for k in range(6):
        y = -.1 + (y0 + .1) * k / 5
        z = z0 + (z1 - z0) * k / 5
        b.rbox(((x0 + x1) / 2, y, z + .06), (x1 - x0 + .1, .05, .06), m, .01, 1)
    b.rbox((0, y0 - .02, z1), (x1 - x0 + .16, .07, .26), m, .02, 2)
    b.rbox((0, y0, z1 + .27), (14.2, .10, .05), m, .01, 1)                # Schiene mit frei stehenden Buchstaben: Name der Stadt
    for i in range(15):
        b.rbox((-7 + i, y0, z1 + .19), (.05, .06, .16), m, .008, 1)
    stadtname(H, "{NAME}", "Cinzel", 1.25, "schriftgold", at(0, y0 - .05, z1 + .295), .10, breite=13.8, space=.12)
    for i in range(56):                                                  # Zierkante
        b.rbox((x0 + .25 + i * .5, y0 - .02, z1 - .20), (.22, .02, .20), m, .02, 2)
    for i in range(n):
        xa, xb = x0 + (x1 - x0) * i / n + .04, x0 + (x1 - x0) * (i + 1) / n - .04
        g.flat([(xa, -.1, z0 + .10), (xb, -.1, z0 + .10), (xb, y0, z1 + .10), (xa, y0, z1 + .10)], "glas_milch", n=(0, 0, 1))
    for x in (-11, -5.5, 0, 5.5, 11):
        kugelleuchte(H, x, -2.4, z0 + .16, .42, .8, 6, .9)


def turm(H):
    b = H.z("bau_turm")
    cx, cy, a = 49.6, 4.6, 3.9
    zt = 26.0
    ecken = [(cx - a, cy - a), (cx + a, cy - a), (cx + a, cy + a), (cx - a, cy + a)]
    for i in range(4):
        p, q = ecken[i], ecken[(i + 1) % 4]
        lo = [loch(a, 1.0, 9.6 + k * 3.7, 1.7, .5, laibung="stein_hell") for k in range(3)]
        if i == 0:
            lo += [loch(a, 1.7, 0, 2.7, .6, laibung="stein_hell")]
        T = mauer(H, "bau_turm", p, q, 0, zt, .5, "bahn_sandstein", "bahn_sandstein", lo)
        for l in lo[:3]:
            fenster(H, T, a, 1.0, l["u"], 1.7, .5, .25, "lack_weiss", (2, 2), glas="fensterglas")
            rahmung(H, T, a, 1.0, l["u"], 1.7, .5, .22, .08)
        if i == 0:
            rahmung(H, T, a, 1.7, 0, 2.7, .6, .30, .10, bank=False)
            for e in (-1, 1):
                b.add(Netz().rbox((a + e * .42, .24, 1.6), (.83, .06, 3.2), "eiche_dunkel", .01), T)
                for z in (.7, 1.9):
                    b.add(Netz().rbox((a + e * .42, .20, z), (.56, .03, .9), "eiche_dunkel", .012, 2), T)
        for s in (.42, 2 * a - .42):
            for k in range(26):                                          # Eckquader
                b.add(Netz().rbox((s, -.04, .9 + k * .98), (.84 if k % 2 else .66, .16, .90), "stein_hell", .035, 2), T)
        gesims(b, p, q, 0, SOCKEL, "granit", .0)
        for z, pr in ((8.02, GURT), (19.6, GURT), (zt - .6, KRANZ)):
            gesims(b, p, q, z, pr, "stein_hell", pr[-1][0] * .9)
        zahnschnitt(H, p, q, zt - .42)
        # Zifferblatt
        M = T @ at(a, 0, 22.6)
        q_ = Netz()
        q_.revolve([(.0005, -.16), (2.05, -.16), (2.2, -.04), (2.2, 0)], "stein_hell", 64, "y")
        q_.revolve([(1.72, -.16), (1.76, -.26), (1.88, -.26), (1.92, -.16)], "messing", 64, "y")
        b.add(q_, M)
        b.add(zifferblatt(1.74, "rom"), M @ at(0, -.175, 0))
        zeiger(H, f"turm{i}", M @ at(0, -.19, 0), 1.74, False)
    b.flat([(x, y, zt + .03) for x, y in ecken], "zink", n=(0, 0, 1))
    # Glockenstube mit Säulen, Dach und Laterne
    z = zt + .14
    r = a - .55
    b.rbox((cx, cy, z + .30), (2 * r + .7, 2 * r + .7, .60), "stein_hell", .03, 1)
    for ex in (-1, 1):
        for ey in (-1, 1):
            b.rbox((cx + ex * (r - .25), cy + ey * (r - .25), z + 2.2), (1.0, 1.0, 3.4), "stein_hell", .04, 1)
            vase(H, cx + ex * (a - .35), cy + ey * (a - .35), zt)
    for i in range(4):
        M = at(cx, cy, 0, i * HALF)
        extrude(b, u_form(0, 2.6, z + .6, 1.9, 1.3, .55), r - .15, r + .10, "stein_hell", M, .03)
        for e in (-1, 1):
            zylinder(b, (M @ np.array([e * 1.45, -r + .05, z + .6, 1]))[:3], (M @ np.array([e * 1.45, -r + .05, z + 2.5, 1]))[:3], .17, "stein_hell", 18)
        b.add(Netz().rbox((0, -r + .02, z + .95), (2.6, .10, .10), "stein_hell", .02, 1), M)
        for k in range(8):
            b.add(Netz().revolve([(.05, 0), (.08, .06), (.04, .16), (.05, .30)], "stein_hell", 10, "z", (-1.15 + k * .33, -r + .02, z + .62)), M)
        b.add(Netz().rbox((0, -r + .1, z + 4.1), (2 * r + .1, .7, .5), "stein_hell", .03, 1), M)
        p, q = (M @ np.array([-r - .05, -r - .05, 0, 1]))[:2], (M @ np.array([r + .05, -r - .05, 0, 1]))[:2]
        gesims(b, p, q, z + 4.0, KRANZ, "stein_hell", .5)
    b.revolve([(.02, 2.6), (.05, 2.55), (.30, 2.45), (.42, 2.1), (.50, 1.5), (.72, 1.15), (.74, 1.08), (.66, 1.08), (.45, 1.4)], "messing", 32, "z", (cx, cy, z + .7))
    b.tube([(cx - r, cy, z + 3.35), (cx + r, cy, z + 3.35)], .09, "eiche_dunkel", 10)
    dach = H.z("bau_dach")
    P = [(r + .55, 0), (r + .35, .5), (r - .35, 1.6), (r - 1.0, 3.2), (r - 1.75, 5.2), (.95, 6.8)]
    zz = z + 4.74
    for (ra, ha), (rb, hb) in zip(P[:-1], P[1:]):
        for i in range(4):
            c0, c1 = [(-1, -1), (1, -1), (1, 1), (-1, 1)][i], [(1, -1), (1, 1), (-1, 1), (-1, -1)][i]
            dach.flat([(cx + ra * c0[0], cy + ra * c0[1], zz + ha), (cx + ra * c1[0], cy + ra * c1[1], zz + ha), (cx + rb * c1[0], cy + rb * c1[1], zz + hb), (cx + rb * c0[0], cy + rb * c0[1], zz + hb)], "schiefer_grau", n=(c0[0] + c1[0], c0[1] + c1[1], .8))
            balken(dach, (cx + ra * c0[0], cy + ra * c0[1], zz + ha), (cx + rb * c0[0], cy + rb * c0[1], zz + hb), .16, .12, "zink")
    dach.flat([(cx + e * (r + .55), cy + f * (r + .55), zz) for e, f in ((-1, -1), (1, -1), (1, 1), (-1, 1))], "stein_hell", n=(0, 0, -1))
    dach.rbox((cx, cy, zz + 6.85), (2.1, 2.1, .16), "zink", .03, 1)
    for i in range(8):
        t = TAU * i / 8
        zylinder(dach, (cx + .72 * math.cos(t), cy + .72 * math.sin(t), zz + 6.9), (cx + .72 * math.cos(t), cy + .72 * math.sin(t), zz + 8.3), .06, "zink", 10)
    dach.revolve([(.95, 8.3), (.98, 8.42), (.80, 8.7), (.42, 9.1), (.16, 9.6), (.06, 10.4), None, (.06, 10.4), (.14, 10.5), (.14, 10.62), (.03, 10.75), (.015, 12.0), (.0005, 12.05)], "zink", 24, "z", (cx, cy, zz))
    for i in range(4):                                                   # Dachgauben
        M = at(cx, cy, zz + 1.0, i * HALF)
        dach.add(Netz().rbox((0, -r - .05, .55), (1.0, .9, 1.1), "zink", .02, 1), M)
        dach.add(Netz().rbox((0, -r - .51, .55), (.66, .02, .8), "fensterglas", .004, 1), M)
        dach.add(Netz().revolve([(.0005, -.5), (.62, -.5), (.62, .4), (.0005, .4)], "zink", 24, "y", (0, -r - .05, 1.02)), M)


def dachhaut(H):
    """Zinkdach über der Halle, mit Oberlicht."""
    d = H.z("bau_dach")
    rx = XH
    R = lambda x: tonne_z(x, rx, KAEMPFER + .9, SCHEITEL - KAEMPFER)
    xs = np.linspace(-rx, rx, 49)
    for a, c in ((-rx, -4.5), (4.5, rx)):
        G = np.array([[(x, y, R(x)) for y in (.3, D - .3)] for x in np.linspace(a, c, 21)])
        t = Netz().grid(G, "x")
        d.grid(G, "zink", flip=np.concatenate(t.N)[0][2] < 0)
    for x in np.linspace(-rx + .5, rx - .5, 45):
        if abs(x) > 4.6:
            d.rbox((x, D / 2, R(x) + .02), (.03, D - .7, .06), "zink", .005, 1)
    g = H.z("bau_oberlicht_glas")
    for y0, y1 in ((.4, D - .4),):
        for e in (-1, 1):
            g.flat([(0, y0, R(0) + .9), (0, y1, R(0) + .9), (e * 4.6, y1, R(4.5) + .15), (e * 4.6, y0, R(4.5) + .15)], "glas_klar", n=(e * .2, 0, 1))
        for k in range(20):
            y = y0 + (y1 - y0) * k / 19
            for e in (-1, 1):
                balken(d, (0, y, R(0) + .92), (e * 4.6, y, R(4.5) + .17), .05, .10, "bahn_gruen")
        d.rbox((0, D / 2, R(0) + .95), (.2, y1 - y0, .12), "zink", .02, 1)
        for e in (-1, 1):
            d.rbox((e * 4.65, D / 2, R(4.5) + .10), (.18, y1 - y0, .24), "zink", .02, 1)


if __name__ == "__main__":
    H = Bau("bahnhof_haus")
    halle_huelle(H), halle_innen(H), galerie(H), halle_einrichtung(H)
    for s_ in (-1, 1):
        fluegel(H, s_)
    innen_links(H), innen_rechts(H)
    vordach(H), turm(H), dachhaut(H)
    H.fertig(sys.argv[1], "bahnhof_haus")
