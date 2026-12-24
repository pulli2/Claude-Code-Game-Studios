"""Bahnhofsvorplatz: Brunnen, Kandelaber, Bänke, Fahrradständer mit Rädern, Kiosk, Raucherplatz, Bushaltestelle, Taxistand, Fahnen, Beete.

Aufruf: python vorplatz.py <zielordner>  ->  bahnhof_vorplatz.glb, bahnhof_vorplatz.json
Platzfläche z = 0 zwischen Straße (y -46) und Fassade (y 0). Pflanzen, Pflaster, Autos und Häuser setzt bahn_umfeld.gd.
"""
from bahnbau import *  # noqa: F401,F403
from gleishalle import kiosk

STRASSE = -.15


# ---- Fahrrad --------------------------------------------------------------------------------------------------------------
def rad(lack, korb=True, sattel="balg_leder"):
    """Stadtrad, fährt nach +y; Radstand 1,10 m, Räder 28 Zoll."""
    q = Netz()
    R, zr = .345, .345
    yh, yv = -.53, .57
    def reifen(y):
        q.revolve([(R - .036, -.017), (R - .012, -.020), (R, 0), (R - .012, .020), (R - .036, .017)][::-1], "reifen", 40, "x", (0, y, zr))
        q.revolve([(R - .034, -.013), (R - .052, -.010), None, (R - .052, -.010), (R - .052, .010), None, (R - .052, .010), (R - .034, .013)][::-1], "zug_chrom", 40, "x", (0, y, zr))
        q.revolve([(.0005, -.045), (.012, -.045), (.012, -.030), (.026, -.028), None, (.026, -.028), (.016, -.020), (.016, .020), (.026, .028), None, (.026, .028), (.012, .030), (.012, .045), (.0005, .045)][::-1], "zug_chrom", 14, "x", (0, y, zr))
        for k in range(28):
            a, d = TAU * k / 28, (.42 if k % 4 < 2 else -.42)
            e = .024 if k % 2 else -.024
            q.tube([(e, y + .022 * math.cos(a + d), zr + .022 * math.sin(a + d)), (0, y + (R - .05) * math.cos(a), zr + (R - .05) * math.sin(a))], .0012, "zug_chrom", 3, False)
    reifen(yh), reifen(yv)
    tl, sr, so, kopf_o, kopf_u = (0, -.08, .29), (0, -.20, .70), (0, -.235, .80), (0, .37, .88), (0, .405, .70)
    r = .015
    q.tube([tl, sr], r, lack, 12), q.tube([kopf_o, kopf_u], .019, lack, 12)
    q.tube([(0, -.185, .645), (0, .10, .72), (0, .375, .84)], r, lack, 12), q.tube([tl, (0, .16, .46), kopf_u], .018, lack, 12)
    for e in (-1, 1):
        q.tube([(e * .010, -.20, .69), (e * .045, -.34, .56), (e * .058, yh, zr)], .008, lack, 8)
        q.tube([(e * .018, -.09, .29), (e * .048, -.28, .30), (e * .058, yh, zr)], .009, lack, 8)
        q.tube([(e * .014, .41, .685), (e * .046, .425, .655), (e * .052, .475, .50), (e * .054, yv, zr)], [.013, .013, .011, .008], lack, 8)
        q.tube([(e * .058, yh, zr), (e * .062, yh - .02, .745)], .005, "zug_schwarz", 6), q.tube([(e * .062, -.23, .745), (e * .062, yh - .22, .745)], .005, "zug_schwarz", 6)
        for y in (yh, yv):                                               # Streben der Schutzbleche
            q.tube([(e * .05, y, zr), (e * .026, y - .28, zr + .24)], .0022, "zug_chrom", 4, False)
    for y in (-.30, -.42, -.54, -.66, -.74):
        q.tube([(-.062, y, .745), (.062, y, .745)], .004, "zug_schwarz", 6)
    def blech(y, a0, a1):
        A = np.linspace(a0, a1, 24)
        for k, fl in ((.026, False), (.0245, True)):
            g = [[(x, y + (R + k - dz) * math.cos(a), zr + (R + k - dz) * math.sin(a)) for x, dz in ((-.026, .014), (-.016, .003), (0, 0), (.016, .003), (.026, .014))] for a in A]
            q.grid(np.array(g), lack, flip=fl)
    blech(yh, math.radians(62), math.radians(205)), blech(yv, math.radians(52), math.radians(172))
    q.tube([sr, (0, -.245, .83)], .0125, "zug_chrom", 10)                # Sattel
    q.loft([[(-w, y, z - .018), (w, y, z - .018), (w * .8, y, z + .012), (0, y, z + .020), (-w * .8, y, z + .012)] for y, w, z in ((-.385, .045, .858), (-.36, .085, .862), (-.29, .088, .856), (-.21, .040, .850), (-.11, .018, .846), (-.095, .006, .840))][::-1], sattel)
    q.tube([kopf_o, (0, .355, .955), (0, .375, .985)], .012, "zug_chrom", 10)   # Lenker
    for e in (-1, 1):
        q.tube([(0, .375, .985), (e * .10, .39, 1.0), (e * .22, .36, 1.04), (e * .28, .24, 1.03), (e * .29, .17, 1.015)], .0105, "zug_chrom", 10)
        q.tube([(e * .284, .22, 1.027), (e * .291, .12, 1.005)], .0155, sattel, 10)
        q.tube([(e * .26, .31, 1.028), (e * .285, .24, .995), (e * .295, .15, .985)], .004, "zug_chrom", 6)
        q.tube([(e * .24, .33, 1.03), (e * .14, .46, .98), (e * .02, .43, .80), (e * .03, .50, .62)], .0025, "zug_schwarz", 5)
    q.revolve([(.0005, .03), (.026, .024), (.030, 0), (.0005, 0)], "zug_chrom", 14, "z", (-.17, .37, 1.035))   # Klingel
    q.revolve([(.115, -.004), (.115, .004)], "zug_chrom", 30, "x", (.052, -.08, .29))   # Kettenblatt und Kette
    q.revolve([(.0005, .003), (.112, .003), None, (.112, -.003), (.0005, -.003)], "zug_dg_hell", 30, "x", (.052, -.08, .29))
    q.tube([(.052, -.08, .29 + .113), (.052, yh, zr + .038)], .004, "zug_schraube", 5, False), q.tube([(.052, -.08, .29 - .113), (.052, yh, zr - .038)], .004, "zug_schraube", 5, False)
    q.revolve([(.0005, .004), (.040, .003), None, (.040, -.003), (.0005, -.004)], "zug_schraube", 16, "x", (.052, yh, zr))
    for e, a in ((1, -.5), (-1, -.5 + math.pi)):
        p = np.array([e * .075, -.08 + .17 * math.cos(a), .29 + .17 * math.sin(a)])
        q.tube([(e * .055, -.08, .29), (e * .068, -.08, .29), tuple(p)], .009, "zug_chrom", 8)
        q.rbox((e * .125, p[1], p[2]), (.095, .075, .022), "zug_gummi", .006, 1)
    q.tube([(-.055, -.07, .27), (-.10, -.04, .15), (-.16, -.02, .012)], .008, "zug_schraube", 8)               # Seitenständer
    q.revolve([(.0005, .055), (.018, .05), (.036, .012), None, (.036, .012), (.034, 0)][::-1], "zug_chrom", 18, "y", (0, .47, .80))
    q.revolve([(.033, .058), (.0005, .064)][::-1], "zug_glaslinse", 18, "y", (0, .47 - .045, .80))
    q.rbox((0, yh - .235, .70), (.07, .03, .035), "zug_hahn_rot", .008, 1)
    if korb:                                                             # Drahtkorb vorn
        def ring(z, a):
            return [(x * a, .56 + y * a, z) for x, y in ((-.17, -.12), (.17, -.12), (.17, .12), (-.17, .12), (-.17, -.12))]
        for z, a in ((.80, .78), (.90, .88), (1.02, 1.0)):
            q.tube(ring(z, a), .0045, "zug_schwarz", 5, False)
        for k in range(20):
            t = k / 20 * 4
            i, f = int(t), t % 1
            u, o = np.array(ring(.80, .78)), np.array(ring(1.02, 1.0))
            q.tube([tuple(u[i] * (1 - f) + u[i + 1] * f), tuple(o[i] * (1 - f) + o[i + 1] * f)], .0022, "zug_schwarz", 4, False)
        for k in range(7):
            x = -.13 + k * .0433
            q.tube([(x, .47, .80), (x, .655, .80)], .0022, "zug_schwarz", 4, False)
    return q


def buegel():
    q = Netz().tube([(0, -.38, 0), (0, -.38, .66), (0, -.34, .78), (0, -.24, .83), (0, .24, .83), (0, .34, .78), (0, .38, .66), (0, .38, 0)], .024, "stahl_gebuerstet", 12)
    for e in (-1, 1):
        q.revolve([(.06, 0), (.06, .008), (.03, .012)][::-1], "stahl_gebuerstet", 16, "z", (0, e * .38, 0))
    q.tube([(0, -.38, .36), (0, .38, .36)], .014, "stahl_gebuerstet", 8)
    return q


def fahrraeder(H, x0, y, n, seed):
    r = np.random.default_rng(seed)
    lacke = ("bahn_gruen", "zug_schwarz", "bahn_petrol", "lok_rot", "bahn_creme", "regio_blau")
    for i in range(n):
        x = x0 + i * .95
        H.viel("buegel", buegel, at(x, y, 0))
        H.wand(x - .03, y - .4, 0, x + .03, y + .4, .84)
        for e in (-1, 1):
            if r.random() < .62:
                k = int(r.integers(6))
                rz = r.uniform(-.05, .05) + (math.pi if r.random() < .4 else 0)
                H.viel(f"rad_{k}", lambda k=k: rad(lacke[k], k % 2 == 0, "balg_leder" if k in (0, 4) else "zug_gummi"), at(x + e * .24, y + r.uniform(-.12, .12), 0, rz) @ at(0, 0, 0, 0, 0, .06))
    H.wand(x0 - .5, y - .8, 0, x0 + (n - 1) * .95 + .5, y + .8, 1.0)


# ---- Brunnen --------------------------------------------------------------------------------------------------------------
def brunnen(H, x, y):
    b, w, s = H.z("springbrunnen"), H.z("wasser_ruhe"), H.z("wasser_strahl")
    c = (x, y, 0)
    n = 96
    b.revolve([(5.9, 0), (5.9, .12), None, (5.9, .12), (5.45, .14), None, (5.45, .14), (5.45, .26)], "platz_granit", n, "z", c)
    b.revolve([(5.12, .14), (5.06, .20), (4.98, .26), (4.95, .36), (5.02, .42), None, (5.02, .42), (5.10, .44), (5.12, .50), (5.08, .55), None, (5.08, .55), (4.52, .56), None, (4.52, .56), (4.47, .52), (4.46, .10)], "platz_granit", n, "z", c)
    b.revolve([(5.45, .14), (5.12, .14)], "platz_granit", n, "z", c)
    b.revolve([(4.47, .11), (.4, .11)], "platz_stein", 64, "z", c)
    w.add(disk(x, y, .42, 4.47, "schirm"))
    # Schaft und zwei Schalen
    b.revolve([(1.30, .10), (1.30, .50), None, (1.30, .50), (1.22, .55), (1.10, .58), (.96, .66), (.70, .74), (.56, .86), (.50, 1.05), (.56, 1.24), (.62, 1.30), (.52, 1.36), (.50, 1.42), (.62, 1.50), (.95, 1.58), (1.45, 1.70), (1.85, 1.86), (2.02, 2.00), (2.06, 2.08), None, (2.06, 2.08), (1.98, 2.12), None, (1.98, 2.12), (1.90, 2.06), (1.4, 1.90), (.5, 1.84)], "stein_hell", 80, "z", c)
    w.add(disk(x, y, 2.075, 1.93, "schirm"))
    b.revolve([(.46, 1.82), (.44, 2.10), (.34, 2.20), (.27, 2.45), (.31, 2.78), (.36, 2.84), (.28, 2.90), (.32, 2.98), (.60, 3.06), (.90, 3.18), (1.02, 3.30), None, (1.02, 3.30), (.97, 3.33), None, (.97, 3.33), (.90, 3.27), (.3, 3.18)], "stein_hell", 64, "z", c)
    w.add(disk(x, y, 3.295, .94, "schirm"))
    b.revolve([(.22, 3.16), (.20, 3.40), (.12, 3.48), (.14, 3.62), (.21, 3.74), (.18, 3.90), (.09, 4.00), (.04, 4.10)], "bronze", 32, "z", c)
    for k in range(8):                                                   # Rippen und Löwenköpfe als Speier
        a = TAU * k / 8
        T = at(x, y, 0, a)
        b.add(Netz().tube([(1.18, 0, .56), (.92, 0, .72), (.66, 0, .92), (.58, 0, 1.10), (.62, 0, 1.28)], [.07, .06, .05, .045, .05], "stein_hell", 10), T)
        M = T @ at(2.03, 0, 1.98)
        b.add(Netz().revolve([(.0005, -.06), (.10, -.05), (.14, 0), (.13, .05), (.08, .10), (.05, .13), (.0005, .13)][::-1], "bronze", 18, "x"), M)
        b.add(Netz().revolve([(.05, 0), (.05, .02), None, (.05, .02), (.03, .02)][::-1], "bronze", 12, "x", (.12, 0, -.02)), M)
        for t in range(9):                                               # Mähne
            u = TAU * t / 9
            b.add(Netz().tube([(.0, .11 * math.cos(u), .11 * math.sin(u)), (.03, .165 * math.cos(u), .165 * math.sin(u)), (.0, .20 * math.cos(u + .2), .20 * math.sin(u + .2))], [.035, .03, .008], "bronze", 6), M)
        P = [(2.16 + v, 0, 1.96 - 4.9 * (v / 1.55) ** 2 * (1.55 / 1.78) ** 2) for v in np.linspace(0, .99, 14)]
        P = [(p[0], 0, max(p[2], .40)) for p in P]
        strahl(s, P, [.018 + .016 * i / 13 for i in range(14)], T)
        u = T @ at(0, 0, 0, TAU / 16)
        P = [(1.0 + v, 0, 3.31 - 4.9 * (v / 1.0) ** 2) for v in np.linspace(0, .50, 11)]
        strahl(s, P, [.012 + .010 * i / 10 for i in range(11)], u)
    P = [(0, 0, 4.08), (0, 0, 4.55), (.05, 0, 4.78), (.14, 0, 4.72), (.24, 0, 4.40), (.34, 0, 3.86), (.42, 0, 3.32)]
    for k in range(10):
        strahl(s, P, [.030, .022, .016, .014, .015, .017, .018], at(x, y, 0, TAU * k / 10 + .2))
    for k in range(16):                                                  # Kollision
        a = TAU * k / 16
        H.extra.setdefault("schraegen", []).append(dict(p=[round(x + 4.8 * math.cos(a - .2), 3), round(y + 4.8 * math.sin(a - .2), 3), 0], q=[round(x + 4.8 * math.cos(a + .2), 3), round(y + 4.8 * math.sin(a + .2), 3), 0], h=.56, b=.6))
    H.wand(x - 5.6, y - 2.2, 0, x + 5.6, y + 2.2, .13), H.wand(x - 2.2, y - 5.6, 0, x + 2.2, y + 5.6, .13), H.wand(x - 4.1, y - 4.1, 0, x + 4.1, y + 4.1, .13)
    H.wand(x - 1.2, y - 1.2, 0, x + 1.2, y + 1.2, 4.0)
    for k in range(24):                                                  # auf dem Rand sitzen
        a = TAU * (k + .5) / 24
        sitz(H, at(x, y, 0, a), 0, -4.86, .56)
    for k in range(6):
        a = TAU * k / 6
        H.lampe(x + 3.2 * math.cos(a), y + 3.2 * math.sin(a), .6, .6, 5, art="rund")


def disk(x, y, z, r, mat):
    a = np.linspace(0, TAU, 65)[:-1]
    P = [(x, y, z)] + [(x + r * math.cos(t), y + r * math.sin(t), z) for t in a]
    q = Netz()
    q.raw(P, [(0, 0, 1)] * 65, [(p[0] * .4, p[1] * .4) for p in P], [(0, i, i % 64 + 1) for i in range(1, 65)], mat)
    return q


def strahl(s, pts, r, T):
    """Wasserstrahl als Schlauch; UV.y läuft mit der Länge, damit das Muster fließt."""
    q = Netz()
    L, g, uv = 0.0, [], []
    pts = np.array(pts, float)
    for i, p in enumerate(pts):
        d = pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]
        d /= np.linalg.norm(d)
        u = np.array([0, 1.0, 0])
        v = np.cross(d, u)
        L += np.linalg.norm(p - pts[i - 1]) if i else 0
        g.append([p + r[i] * (u * math.cos(a) + v * math.sin(a)) for a in np.linspace(0, TAU, 9)])
        uv.append([(k / 8, L * .8) for k in range(9)])
    q.grid(np.array(g), "schirm", uv=np.array(uv))
    s.add(q, T)


# ---- Beete, Fahnen, Haltestellen ----------------------------------------------------------------------------------------------
def beet(H, x0, y0, x1, y1, h=.46):
    """Granitfassung mit Sitzkante; Erde und Pflanzen kommen in Godot dazu."""
    b = H.z("beet")
    t = .30
    for a in ((x0, y0, x1, y0 + t), (x0, y1 - t, x1, y1), (x0, y0 + t, x0 + t, y1 - t), (x1 - t, y0 + t, x1, y1 - t)):
        c, s = ((a[0] + a[2]) / 2, (a[1] + a[3]) / 2), (a[2] - a[0], a[3] - a[1])
        b.rbox((*c, h / 2 - .06), (s[0] - .04, s[1] - .04, h), "platz_granit", .008, 1)
        b.rbox((*c, h - .03), (s[0] + .02, s[1] + .02, .07), "platz_granit", .012, 2)
    H.wand(x0, y0, 0, x1, y1, h)
    H.extra.setdefault("beete", []).append([x0 + t, y0 + t, x1 - t, y1 - t, h])


def fahnenmast(H, x, y, farben, wappen):
    b = H.z("fahnen")
    c = (x, y, 0)
    b.revolve([(.0005, 0), (.24, 0), (.24, .10), None, (.24, .10), (.12, .16), (.10, .40), None, (.075, .40), (.045, 9.2), (.03, 9.25), (.055, 9.30), (.065, 9.36), (.045, 9.42), (.0005, 9.45)], "bahn_stahl", 20, "z", c)
    b.revolve([(.0005, 9.42), (.05, 9.40), (.075, 9.47), (.05, 9.54), (.0005, 9.56)], "schriftgold", 16, "z", c)
    b.tube([(x + .055, y, 9.1), (x + .075, y, 5.0), (x + .078, y, 1.2)], .004, "papier", 5)
    U, V = np.linspace(0, 1, 34), np.linspace(0, 1, 13)
    def P(u, v, o=0.0):
        k = u ** .8
        return (x + .06 + 2.55 * u * (.985 - .05 * v), y + .20 * k * math.sin(u * 8.4 - v * 1.3 + x) + o, 9.05 - 1.7 * v - .34 * u * u - .03 * math.sin(u * 7 + v * 2) * k)
    for i, m in enumerate(farben):
        v = V[i * 4: i * 4 + 5]
        for o, fl in ((.002, True), (-.002, False)):
            b.grid(np.array([[P(u, w, o) for w in v] for u in U]), m, flip=fl)
    H.wand(x - .2, y - .2, 0, x + .2, y + .2, 3)


def halteschild(H, x, y, kopf, zeilen, mat, rz=0.0):
    b = H.z("schilder")
    T = at(x, y, 0, rz)
    b.add(Netz().tube([(0, 0, 0), (0, 0, 3.0)], .035, "bahn_stahl", 14), T)
    b.add(Netz().revolve([(.10, 0), (.10, .012), (.04, .02)][::-1], "bahn_stahl", 18, "z"), T)
    b.add(Netz().rbox((0, 0, 2.70), (.86, .05, .60), mat, .03, 2), T)
    b.add(Netz().rbox((0, 0, 1.55), (.50, .04, .72), "schild_weiss", .012, 1), T)
    for r in (0, math.pi):
        M = T @ at(0, 0, 0, r)
        text(b, kopf, "BebasNeue", .40, "schild_dunkel" if mat == "bahn_gelb" else "schild_weiss", M @ at(0, -.0265, 2.56), 0)
        for i, t in enumerate(zeilen):
            text(b, t, "BebasNeue", .075 if i else .10, "schild_dunkel", M @ at(0, -.0215, 1.80 - i * .115), 0)
    H.wand(x - .06, y - .06, 0, x + .06, y + .06, 3)


def stadtplan(H, x, y, rz):
    b = H.z("schilder")
    T = at(x, y, 0, rz)
    b.add(Netz().rbox((0, 0, 1.10), (1.50, .16, 2.20), "bahn_gruen", .03, 2), T)
    b.add(Netz().rbox((0, 0, 2.24), (1.60, .24, .08), "zink", .02, 1), T)
    for r in (0, math.pi):
        M = T @ at(0, 0, 0, r)
        b.add(Netz().rbox((0, -.083, 1.18), (1.26, .012, 1.36), "schild_weiss", .004, 1), M)
        stadtname(H, "{NAME}", "BebasNeue", .17, "schriftgold", M @ at(-.62, -.084, 1.97), .004, "l", 1.24)
        rr = np.random.default_rng(3)                                    # Plan: Baufelder, Park, Fluss, Gleise
        for i in range(9):
            for j in range(8):
                x0, z0 = -.60 + i * .134, .54 + j * .134
                if j == 6:
                    continue
                w = .134 * (1 if rr.random() > .2 else .5)
                m = "tonne_gruen" if (i, j) in ((2, 3), (3, 3), (7, 1)) else ("kiste" if rr.random() < .8 else "karton_rosa")
                b.add(Netz().rbox((x0 + .06, -.0895, z0 + .06), (w - .022, .002, .112), m, .0005, 1), M)
        b.add(Netz().rbox((0, -.0895, .54 + 6 * .134 + .058), (1.2, .002, .05), "schild_dunkel", .0005, 1), M)
        b.add(Netz().rbox((.0, -.091, .54 + 6 * .134 + .058), (.18, .003, .085), "schild_rot", .001, 1), M)
        text(b, "Sie sind hier", "BebasNeue", .055, "schild_rot", M @ at(.12, -.0905, 1.28), 0, "l")
    H.wand(x - .78, y - .15, 0, x + .78, y + .15, 2.25)


def taxischild():
    q = Netz().rbox((0, 0, .075), (.42, .14, .13), "leucht_linie", .03, 3)
    q.rbox((0, 0, .012), (.46, .17, .024), "zug_schwarz", .008, 1)
    for r in (0, math.pi):
        text(q, "TAXI", "BebasNeue", .115, "schild_dunkel", at(0, 0, 0, r) @ at(0, -.0715, .035), .001)
    return q


def briefkasten(H, x, y, rz):
    b = H.z("schilder")
    T = at(x, y, 0, rz)
    b.add(Netz().revolve([(.0005, 0), (.24, 0), (.24, .08), None, (.24, .08), (.21, .11), (.21, 1.18), None, (.21, 1.18), (.25, 1.20), (.25, 1.26), (.22, 1.33), (.12, 1.40), (.0005, 1.42)], "bahn_gelb", 36, "z"), T)
    b.add(Netz().rbox((0, -.205, 1.06), (.26, .03, .055), "bahn_gelb", .012, 2), T), b.add(Netz().rbox((0, -.222, 1.055), (.22, .004, .018), "zug_dunkel", .001, 1), T)
    b.add(Netz().rbox((0, -.206, .78), (.17, .012, .20), "schild_weiss", .004, 1), T)
    text(b, "POST", "BebasNeue", .06, "schild_dunkel", T @ at(0, -.2125, .82), 0)
    for i in range(3):
        b.add(Netz().rbox((0, -.2125, .79 - i * .025), (.12, .001, .006), "schild_dunkel", .0002, 1), T)
    H.wand(x - .22, y - .22, 0, x + .22, y + .22, 1.4)


def platz(H):
    brunnen(H, 0, -26)
    for e in (-1, 1):
        for y in (-15.5, -36.5):                                         # Bänke am Brunnen
            holzbank(H, at(e * 5.4, y, 0, math.pi if y < -26 else 0), 2.8, True, 4)
        for x in (7.5, 21, 35, 49):                                      # Kandelaber
            for y in (-11.5, -40.5):
                bogenlampe(H, e * x, y, 0, 4.6, 4 if x < 10 else 2)
        for x in (14.2, 28.0, 41.8):                                     # Baumbeete
            for y in (-19.5, -32.5):
                beet(H, e * x - 4.2, y - 1.5, e * x + 4.2, y + 1.5)
                for f in (-1, 1):
                    for k in range(3):
                        sitz(H, at(e * x + (k - 1) * 2.0, y + f * 1.36, 0, 0 if f < 0 else math.pi), 0, 0, .46)
        for y in (-9.4, -7.6) if e < 0 else ():
            fahrraeder(H, -57.5, y - (.8 if y < -9 else -.8), 13, int(-y * 10))
        for k in range(2):
            fahnenmast(H, e * (9.2 + k * 2.9), -43.4, (("bahn_petrol", "schild_weiss", "bahn_gelb"), ("lok_rot", "lok_rot", "schild_weiss"))[(k + (e > 0)) % 2], None)
    x = -63.0
    while x < 63.1:                                                      # Poller an der Straße, Lücke für Lieferwagen
        if abs(x) > 3.2 or abs(x) < .1 or 1.6 < abs(x):
            poller(H, x, -45.3)
        x += 2.1
    kiosk(H, 27.0, -12.4)
    raucherbereich(H, 8, 52.0, -7.0)
    windschutz(H, -27, -43.6)
    halteschild(H, -21.5, -44.4, "BUS", ["Bahnhof", "1  Altstadt", "4  Hafen", "7  Flughafen", "alle 10 min"], "bahn_petrol")
    halteschild(H, 44.5, -44.4, "TAXI", ["Taxistand", "6 Plätze", "Tag und Nacht", "Kurzstrecke", "willkommen"], "bahn_gelb")
    windschutz(H, 38.5, -43.6, w=3.6)
    stadtplan(H, -15.5, -10.0, .5), briefkasten(H, 17.4, -8.4, 0)
    for x, y, rz in ((-10.5, -13.0, 0), (10.5, -13.0, 0), (-20.8, -41.8, 0), (34.5, -41.8, 0), (47.0, -8.0, 0)):
        abfalltrio(H, x, y, 0, rz)


if __name__ == "__main__":
    H = Bau("bahnhof_vorplatz")
    H.B.put("muster_taxischild", taxischild(), at(0, 0, -60), local=True)
    H.muster["taxischild"] = []
    platz(H)
    H.fertig(sys.argv[1], "bahnhof_vorplatz")
