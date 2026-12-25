"""Bergstation: Endbahnhof im Alpenstil. Mittelbahnsteig mit Holzdach, dahinter das Empfangshaus aus Bruchstein und Lärche mit
Kamin, Wartehalle bis unter den First, Stube, Fahrkartenschalter und Skiständern. Gelände z = -0,86, Ausgang zum Lift bei +y."""
from haltbau import *  # noqa: F401,F403

X0, X1, HY, ZW, ZF, G = 33.0, 47.0, 10.0, 3.4, 9.0, -.86
XM, ST = 40.0, .36
_r = random.Random(4)


def dach(x):
    return ZF - (ZF - ZW) * abs(x - XM) / 7.0


def bohlen(H, T, L, z0, z1, loecher, giebel=False, h=.185, mat="halt_laerche"):
    """Waagrechte, gefaste Bohlen vor der Wand, um Öffnungen herum geschnitten."""
    b = H.z("bau_haus")
    q = Netz()
    z, k = z0, 0
    while z < z1 - .03:
        zm = z + h / 2
        a, c = 0.0, L
        if giebel and zm > ZW:
            d = 7.0 * (zm - ZW) / (ZF - ZW)
            a, c = d, L - d
        teile = [(a, c)]
        for l in loecher:
            if l["u"] - .02 < zm < l["u"] + l["h"] + l["r"] + .02:
                hw = l["w"] / 2
                if l["r"] and zm > l["u"] + l["h"]:
                    hw *= math.sqrt(max(0, 1 - ((zm - l["u"] - l["h"]) / l["r"]) ** 2))
                neu = []
                for p, r in teile:
                    for u, v in ((p, min(r, l["c"] - hw)), (max(p, l["c"] + hw), r)):
                        if v - u > .05:
                            neu.append((u, v))
                teile = neu
        for p, r in teile:
            s = p
            while s < r - .01:                                          # Stöße versetzt
                e = min(r, s + 2.4 + 1.6 * ((k * 7) % 5) / 5)
                e = r if r - e < .5 else e
                q.rbox(((s + e) / 2, -.03 - .004 * ((k * 3) % 3), zm), (e - s - .006, .07, h - .006), mat, .022, 2)
                s, k = e, k + 1
        z += h
        k += 1
    b.add(q, T)


def bruch(b, x0, y0, x1, y1, z0, z1, mat="halt_bruchstein"):
    b.rbox(((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), (abs(x1 - x0), abs(y1 - y0), z1 - z0), mat, .03, 2)


def fensterlaeden(H, T, l):
    def laden():
        q = Netz().rbox((0, 0, l["h"] / 2), (.52, .035, l["h"]), "halt_akzent", .008, 1)
        for z in (.16, l["h"] - .16):
            q.rbox((0, -.03, z), (.48, .03, .09), "halt_akzent", .008, 1)
        balken(q, (-.18, -.03, .24), (.18, -.03, l["h"] - .24), .03, .08, "halt_akzent", (0, 1, 0))
        return q
    for e in (-1, 1):
        H.viel(f"bau_laden_{round(l['h'] * 100)}", laden, np.asarray(T) @ at(l["c"] + e * (l["w"] / 2 + .33), -.10, l["u"]))
    b = H.z("bau_haus")
    b.add(Netz().rbox((l["c"], -.24, l["u"] - .15), (l["w"] + .1, .24, .22), "halt_laerche", .015, 2), T)
    b.add(Netz().rbox((l["c"], -.24, l["u"] - .02), (l["w"] + .06, .26, .10), "halt_schnee", .045, 3), T)


def schneedecke(b, P, dicke, nu, nv, seed, rand=.25, unten=False):
    """Schneeauflage über dem Viereck P (4 Punkte, u entlang P0-P1, v entlang P0-P3), rund an den Rändern."""
    P = np.asarray(P, float)
    r = np.random.default_rng(seed)
    Lu, Lv = np.linalg.norm(P[1] - P[0]), np.linalg.norm(P[3] - P[0])
    rs = np.concatenate([[0, .03, .09, .2], np.linspace(.4, Lu - .4, nu), [Lu - .2, Lu - .09, Lu - .03, Lu]]) / Lu
    ss = np.concatenate([[0, .03, .09, .2], np.linspace(.4, Lv - .4, nv), [Lv - .2, Lv - .09, Lv - .03, Lv]]) / Lv
    ph = r.uniform(0, TAU, 8)
    G_ = np.zeros((len(rs), len(ss), 3))
    for i, u in enumerate(rs):
        for j, v in enumerate(ss):
            e = min(u * Lu, (1 - u) * Lu, v * Lv, (1 - v) * Lv)
            k = math.sqrt(max(0, 1 - max(0, 1 - e / rand) ** 2))
            w = .5 + .5 * math.sin(u * Lu * .9 + ph[0] + 1.3 * math.sin(v * Lv * .5 + ph[1])) * math.sin(v * Lv * .8 + ph[2])
            p = (1 - u) * (1 - v) * P[0] + u * (1 - v) * P[1] + u * v * P[2] + (1 - u) * v * P[3]
            G_[i, j] = p + (0, 0, dicke * k * (.72 + .45 * w))
    t = Netz().grid(G_, "x")
    b.grid(G_, "halt_schnee", flip=bool(np.concatenate(t.N)[len(ss) * (len(rs) // 2) + len(ss) // 2][2] < 0))


def eiszapfen():
    q = Netz()
    for i in range(9):
        l = (.10, .22, .15, .34, .12, .27, .18, .09, .24)[i]
        q.revolve([(.0005, -l), (.006, -l * .8), (.017, -l * .3), (.024, 0), (.0005, .01)], "halt_eis", 8, "z", ((i - 4) * .105 + .02 * (i % 3), 0, 0))
    return q


def huelle(H):
    b = H.z("bau_haus")
    f = lambda c, w=1.5, u=1.15, h=1.45: loch(c, w, u, h, laibung="halt_laerche")
    west = [f(2.6), f(6.0), loch(10.0, 2.5, 0, 2.6, offen=True, laibung="halt_laerche"), f(14.0), f(17.4)]
    ost = [f(2.6), f(6.3), f(10.0), f(13.7), f(17.4)]
    nord = [f(2.3), loch(7.0, 2.5, 0, 2.6, offen=True, laibung="halt_laerche"), f(11.7), loch(7.0, 4.4, 4.15, 1.3, 1.7, laibung="halt_laerche")]
    sued = [f(2.3), f(11.7), loch(7.0, 1.6, 6.05, .9, .5, laibung="halt_laerche")]
    g = [(14.0, ZW), (7.0, ZF), (0.0, ZW)]
    for name, p0, p1, lo, gi in (("west", (X0, HY), (X0, -HY), west, None), ("ost", (X1, -HY), (X1, HY), ost, None), ("nord", (X1, HY), (X0, HY), nord, g), ("sued", (X0, -HY), (X1, -HY), sued, g)):
        T = mauer(H, "bau_haus", p0, p1, 0, ZW, ST, "halt_bruchstein", "wand_creme", lo, oben=gi, koll=True)
        L = math.dist(p0, p1)
        # Bruchsteinsockel vor der Wand, um die Türen unterbrochen
        cut = sorted([(q["c"] - q["w"] / 2 - .18, q["c"] + q["w"] / 2 + .18) for q in lo if q["offen"]])
        s = -.16
        for a, c in cut + [(L + .16, L + .16)]:
            b.add(Netz().rbox(((s + a) / 2, -.07, .35 + G / 2), (a - s, .26, .70 - G), "halt_bruchstein", .04, 3), T)
            b.add(Netz().rbox(((s + a) / 2, -.09, .73), (a - s, .32, .08), "granit", .02, 2), T)
            s = c
        bohlen(H, T, L, .77, ZF if gi else ZW, lo, bool(gi))
        for e in (0, L):                                                # Eckbohlen
            b.add(Netz().rbox((e, -.05, (.77 + ZW) / 2), (.24, .20, ZW - .77), "halt_laerche_dunkel", .02, 2), T)
        for q in lo:
            if q["offen"]:
                for e in (-1, 1):
                    b.add(Netz().rbox((q["c"] + e * (q["w"] / 2 + .11), -.08, 1.36), (.22, .24, 2.72), "halt_laerche_dunkel", .02, 2), T)
                b.add(Netz().rbox((q["c"], -.10, 2.76), (q["w"] + .70, .28, .30), "halt_laerche_dunkel", .03, 2), T)
                continue
            fenster(H, T, q["c"], q["w"], q["u"], q["h"], q["r"], .10, "halt_fensterholz", (4, 1) if q["w"] > 3 else (2, 2))
            if q["u"] < 2:
                fensterlaeden(H, T, q)
            else:
                extrude(b, u_form(q["c"], q["w"], q["u"], q["h"], q["r"], .20), .0, .13, "halt_laerche_dunkel", T, .015)
    schiebetuer(H, 0, X0 + .16, 0, 0, -HALF, 2.46, 2.58)
    schiebetuer(H, 1, XM, HY - .16, 0, math.pi, 2.46, 2.58)
    # Dach
    d = H.z("bau_dachhaus")
    ue, ug = 1.35, 1.35
    k = (ZF - ZW) / 7.0
    for s in (-1, 1):
        xe = XM + s * (7.0 + ue)
        z_ = lambda x, o: dach(x) + o
        for o, m, up in ((.16, "decke_bretter", -1), (.30, "schiefer", 1)):
            d.flat([(XM, -HY - ug, ZF + o), (xe, -HY - ug, z_(xe, o)), (xe, HY + ug, z_(xe, o)), (XM, HY + ug, ZF + o)], m, n=(s * k * up, 0, up))
        d.rbox((xe + s * .02, 0, z_(xe, .20)), (.05, 2 * (HY + ug), .22), "halt_laerche_dunkel", .01, 1)
        for i in range(24):                                              # Sparren
            y = -HY - ug + .12 + i * (2 * (HY + ug) - .24) / 23
            balken(d, (XM, y, ZF + .06), (xe, y, z_(xe, .06)), .12, .20, "halt_laerche_dunkel")
        for e in (-1, 1):                                                # Ortgang, geschnitzt
            y = e * (HY + ug)
            balken(d, (XM, y, ZF + .14), (xe, y, z_(xe, .14)), .05, .36, "halt_akzent")
            for u in np.linspace(.06, .97, 26):
                x = XM + (xe - XM) * u
                d.revolve([(.0005, -.03), (.07, -.03), (.07, .03), (.0005, .03)], "halt_akzent", 12, "y", (x, y, z_(x, -.05)))
        schneedecke(d, [(XM, -HY - ug - .06, ZF + .30), (xe + s * .10, -HY - ug - .06, z_(xe, .27)), (xe + s * .10, HY + ug + .06, z_(xe, .27)), (XM, HY + ug + .06, ZF + .30)], .40, 16, 34, 3 + s)
        for i in range(24):
            if (i * 5) % 7 != 3:
                H.viel("eiszapfen", eiszapfen, at(xe + s * .03, -HY - ug + .6 + i * .96, z_(xe, .10), HALF))
        H.extra.setdefault("schraegen", [])
    d.rbox((XM, 0, ZF + .52), (.9, 2 * (HY + ug) + .1, .34), "halt_schnee", .16, 4)
    for e in (-1, 1):                                                    # Firstspieß
        d.tube([(XM, e * (HY + ug), ZF - .4), (XM, e * (HY + ug), ZF + .9)], .05, "halt_akzent", 10)
        d.revolve([(.0005, .20), (.06, .12), (.10, 0), (.05, -.08), (.0005, -.10)], "schriftgold", 16, "z", (XM, e * (HY + ug), ZF + .95))
    H.wand(X0, -HY, ZW + .1, X1, HY, ZW + .12) if False else None
    # Schornstein
    s = H.z("bau_schornstein")
    s.rbox((XM, -HY + .75, 8.6), (1.5, 1.1, 5.4), "halt_bruchstein", .04, 3)
    s.rbox((XM, -HY + .75, 11.35), (1.75, 1.35, .16), "granit", .03, 2)
    s.rbox((XM, -HY + .75, 11.55), (1.6, 1.2, .26), "halt_schnee", .11, 4)
    for e in (-.35, .35):
        s.revolve([(.14, 11.6), (.16, 12.1), (.19, 12.15), (.19, 12.2), (.12, 12.2), (.12, 11.6)], "terrakotta", 20, "z", (XM + e, -HY + .75, 0))
    merke(H, "rauch", p=(XM - .35, -HY + .75, 12.2))


def terrasse(H):
    """Granitplateau um das Haus, Stufen und Rampe zum Lift."""
    b = H.z("bau_steig")
    x0, x1, y1 = LP, 50.0, 13.4
    for q in ((x0, -y1, X0 + .1, y1), (X1 - .1, -y1, x1, y1), (X0 + .1, HY - .1, X1 - .1, y1), (X0 + .1, -y1, X1 - .1, -HY + .1)):
        b.flat([(q[0], q[1], 0), (q[2], q[1], 0), (q[2], q[3], 0), (q[0], q[3], 0)], "halt_plattenschnee", n=(0, 0, 1))
    for p, q, n in (((x0, -y1), (x1, -y1), (0, -1, 0)), ((x1, -y1), (x1, y1), (1, 0, 0)), ((x1, y1), (x0, y1), (0, 1, 0)), ((x0, y1), (x0, BP), (-1, 0, 0)), ((x0, -BP), (x0, -y1), (-1, 0, 0))):
        b.flat([(*p, G - .3), (*q, G - .3), (*q, -.10), (*p, -.10)], "halt_bruchstein", n=n)
        L = math.dist(p, q)
        T = at(p[0], p[1], 0, math.atan2(q[1] - p[1], q[0] - p[0]))
        b.add(Netz().rbox((L / 2, .19, -.055), (L, .46, .13), "granit_hell", .02, 2), T)
    H.wand(x0, -y1, -1.6, x1, y1, 0)
    t = H.z("treppe")
    for i in range(5):                                                   # fünf Stufen, 5 m breit
        z = -(i + 1) * .143
        t.rbox((XM, y1 + .17 + i * .34, z - .09), (5.0, .36, .18), "granit_hell", .015, 2)
        t.rbox((XM, y1 + .17 + i * .34, z - .35), (4.96, .34, .42), "halt_bruchstein", .01, 1)
    merke(H, "rampen", p=(XM, y1 - .1, 0), q=(XM, y1 + 1.78, G), b=5.0)
    for e in (-1, 1):
        x = XM + e * 2.62
        t.rbox((x, y1 + .92, -.32), (.30, 1.9, 1.1), "halt_bruchstein", .04, 3), t.rbox((x, y1 + .92, .26), (.36, 1.96, .10), "granit_hell", .02, 2)
        t.rbox((x, y1 + .92, .34), (.34, 1.9, .14), "halt_schnee", .06, 3)
        H.wand(x - .15, y1, G, x + .15, y1 + 1.87, .95)
    # Rampe für Räder und Kinderwagen
    r0, r1 = XM + 3.2, 49.8
    b.flat([(r0 + .3, y1, 0), (r0 + .3, y1 + 1.9, 0), (r1 + 6.5, y1 + 1.9, G + .01), (r1 + 6.5, y1, G + .01)], "halt_plattenschnee", n=(0, 0, 1))
    b.flat([(r0 + .3, y1 + 1.9, 0), (r1 + 6.5, y1 + 1.9, G + .01), (r1 + 6.5, y1 + 1.9, G - .2), (r0 + .3, y1 + 1.9, G - .2)], "halt_bruchstein", n=(0, 1, 0))
    b.flat([(r1 + .2, y1, 0), (r1 + 6.5, y1, G + .01), (r1 + 6.5, y1, G - .2), (r1 + .2, y1, G - .2)], "halt_bruchstein", n=(0, -1, 0))
    merke(H, "rampen", p=(r0 + .3, y1 + .95, 0), q=(r1 + 6.5, y1 + .95, G), b=1.9)
    holzgelaender(H, (r0 + .3, y1 + 1.85), (r1 + 6.4, y1 + 1.85), 0, G)
    holzgelaender(H, (X1 + 3.0 - .1, -y1 + .1), (X1 + 2.9, y1 - .1), 0)
    holzgelaender(H, (x0 + .1, -y1 + .1), (X1 + 2.8, -y1 + .1), 0)
    holzgelaender(H, (x0 + .1, y1 - .1), (XM - 2.9, y1 - .1), 0)
    for s in (-1, 1):
        holzgelaender(H, (x0 + .1, s * (BP + .3)), (x0 + .1, s * (y1 - .2)), 0)
    for i, q in enumerate(((x0 + .5, -y1 + .4, X0 - .4, -HY - .6), (X1 + 1.0, -y1 + .5, x1 - .4, HY), (X0 + .3, -y1 + .3, X1, -HY - .5), (x0 + .5, HY - .8, X0 - .3, y1 - .4))):
        schneedecke(b, [(q[0], q[1], .005), (q[2], q[1], .005), (q[2], q[3], .005), (q[0], q[3], .005)], .22, 10, 14, 20 + i, .8)


def holzgelaender(H, p0, p1, z, ze=None):
    ze = z if ze is None else ze
    b = H.z("gelaender")
    p0, p1 = np.array([*p0, z]), np.array([*p1, ze])
    L = np.linalg.norm(p1 - p0)
    n = max(1, round(L / 1.7))
    for i in range(n + 1):
        p = p0 + (p1 - p0) * i / n
        b.rbox((p[0], p[1], p[2] + .52), (.12, .12, 1.06), "halt_laerche_dunkel", .015, 2)
        b.rbox((p[0], p[1], p[2] + 1.10), (.15, .15, .10), "halt_schnee", .045, 3)
        if i < n:
            q = p0 + (p1 - p0) * (i + 1) / n
            for h, w in ((.32, .05), (.66, .05), (1.0, .10)):
                balken(b, p + (0, 0, h), q + (0, 0, h), w, .10, "halt_laerche")
            balken(b, p + (0, 0, .30), q + (0, 0, .66), .035, .07, "halt_laerche"), balken(b, p + (0, 0, .66), q + (0, 0, .30), .035, .07, "halt_laerche")
    H.wand(min(p0[0], p1[0]) - .05, min(p0[1], p1[1]) - .05, min(z, ze) - .1, max(p0[0], p1[0]) + .05, max(p0[1], p1[1]) + .05, max(z, ze) + 1.15)


def steigdach(H):
    """Satteldach auf Holzstützen über dem Bahnsteig."""
    d = H.z("bau_dachsteig")
    a, zt, zf, w = 26.0, 3.05, 4.65, 3.75
    zz = lambda y, o=0: zf - (zf - zt) * abs(y) / w + o
    def bock():
        q = Netz()
        for s in (-1, 1):
            q.rbox((0, s * 1.55, .20), (.34, .34, .40), "halt_bruchstein", .03, 2)
            q.rbox((0, s * 1.55, 1.95), (.20, .20, 3.2), "halt_laerche_dunkel", .015, 2)
            balken(q, (0, 0, zf - .14), (0, s * w, zt - .14), .14, .20, "halt_laerche_dunkel")
            balken(q, (0, s * 1.55, 2.3), (0, s * 2.7, zz(2.7, -.20)), .10, .12, "halt_laerche_dunkel")
            for e in (-1, 1):
                P = [(e * 1.05 * u, s * 1.55, 2.45 + (zz(1.55, -.30) - 2.45) * math.sin(u * HALF)) for u in np.linspace(0, 1, 6)]
                for p, r in zip(P[:-1], P[1:]):
                    balken(q, p, r, .10, .11, "halt_laerche_dunkel", (0, 1, 0))
        balken(q, (0, -1.8, 3.12), (0, 1.8, 3.12), .16, .20, "halt_laerche_dunkel")
        balken(q, (0, 0, 3.2), (0, 0, zf - .2), .13, .13, "halt_laerche_dunkel", (0, 1, 0))
        return q
    for x in np.arange(-24, 24.1, 6):
        H.viel("bau_bock", bock, at(x, 0, 0))
        for s in (-1, 1):
            H.wand(x - .17, s * 1.55 - .17, 0, x + .17, s * 1.55 + .17, 3.0)
    for s in (-1, 1):
        for y in (1.55, 3.45):
            balken(d, (-a + .3, s * y, zz(y, -.10)), (a - .3, s * y, zz(y, -.10)), .12, .16, "halt_laerche_dunkel")
        for o, m, up in ((.02, "decke_bretter", -1), (.12, "schiefer", 1)):
            d.flat([(-a, 0, zf + o), (a, 0, zf + o), (a, s * w, zt + o), (-a, s * w, zt + o)], m, n=(0, s * .4 * up, up))
        d.rbox((0, s * (w + .02), zt + .05), (2 * a, .05, .20), "halt_akzent", .01, 1)
        schneedecke(d, [(-a - .05, 0, zf + .13), (a + .05, 0, zf + .13), (a + .05, s * (w + .10), zt + .09), (-a - .05, s * (w + .10), zt + .09)], .30, 60, 8, 40 + s)
        for i in range(44):
            if (i * 3) % 5 != 2:
                H.viel("eiszapfen", eiszapfen, at(-a + 1 + i * 1.18, s * (w + .03), zt - .04))
        for e in (-1, 1):
            balken(d, (e * a, 0, zf + .02), (e * a, s * w, zt + .02), .05, .28, "halt_akzent")
    d.rbox((0, 0, zf + .33), (2 * a + .05, .7, .26), "halt_schnee", .12, 4)
    for x in np.arange(-21, 21.1, 6):
        for s in (-1, 1):
            hofleuchte(H, x, s * 2.35, zz(2.35, 0))
    return lambda y: zz(y, -.02)


def hofleuchte(H, x, y, decke, lang=.42, e=.85, r=7.0):
    """Emailleschirm an der Kette."""
    def netz():
        q = Netz().tube([(0, 0, 0), (0, 0, -lang)], .010, "gusseisen", 6)
        q.revolve([(.0005, -lang + .04), (.05, -lang + .03), (.06, -lang - .03), (.23, -lang - .13), (.24, -lang - .15)], "halt_gruen", 28, "z")
        q.revolve([(.235, -lang - .148), (.06, -lang - .045), (.0005, -lang - .04)], "schild_weiss_matt", 28, "z")
        q.revolve([(.0005, -lang - .17), (.045, -lang - .13), (.04, -lang - .06)], "opalglas", 14, "z")
        return q
    H.viel(f"hofleuchte_{round(lang * 100)}", netz, at(x, y, decke))
    H.lampe(x, y, decke - lang - .2, e, r)


def innen(H):
    b = H.z("innen")
    x0, x1, y = X0 + ST, X1 - ST, HY - ST
    b.flat([(x0 - ST, -y, .004), (x1, -y, .004), (x1, y + ST, .004), (x0 - ST, y + ST, .004)], "dielen", n=(0, 0, 1))
    for s in (-1, 1):                                                    # Untersicht zwischen den Sparren ist die Bretterlage des Dachs
        xe = XM + s * 7.0
    for yy in (-6.2, -2.1, 2.1, 6.2):                                    # Dachbinder
        q = Netz()
        for s in (-1, 1):
            balken(q, (XM, yy, ZF - .20), (XM + s * 6.9, yy, ZW - .02), .22, .30, "halt_laerche_dunkel")
            balken(q, (XM, yy, 4.0), (XM + s * 3.1, yy, dach(XM + 3.1) - .32), .16, .18, "halt_laerche_dunkel", (0, 1, 0))
            q.rbox((XM + s * 6.52, yy, 1.68), (.24, .26, 3.36), "halt_laerche_dunkel", .02, 2)
            balken(q, (XM + s * 6.45, yy, 2.3), (XM + s * 5.3, yy, 3.42), .14, .16, "halt_laerche_dunkel", (0, 1, 0))
            H.wand(XM + s * 6.52 - .12, yy - .13, 0, XM + s * 6.52 + .12, yy + .13, 3.4)
        balken(q, (XM - 6.6, yy, 3.55), (XM + 6.6, yy, 3.55), .22, .28, "halt_laerche_dunkel")
        balken(q, (XM, yy, 3.6), (XM, yy, ZF - .3), .20, .20, "halt_laerche_dunkel", (0, 1, 0))
        for p in ((XM, 3.55), (XM, ZF - .55), (XM - 6.2, 3.55), (XM + 6.2, 3.55)):
            q.rbox((p[0], yy, p[1]), (.34, .25, .34), "gusseisen", .01, 1)
        b.add(q)
        for s in (-1, 1):
            hofleuchte(H, XM + s * 3.4, yy, 3.41, .55, .9, 7.5)
    # Vertäfelung ringsum
    for p, q in (((x0, y), (x0, 1.45)), ((x0, -1.45), (x0, -y)), ((x1, -y), (x1, y)), ((x1, y), (XM + 1.45, y)), ((XM - 1.45, y), (x0, y)), ((x0, -y), (XM - 1.75, -y)), ((XM + 1.75, -y), (x1, -y))):
        L = math.dist(p, q)
        taefer(b, q, p, 1.08, "halt_laerche") if False else taefer(b, p, q, 1.08, "halt_laerche")
    # Kamin an der Südwand
    k = H.z("kamin")
    ky = -y
    for e in (-1, 1):
        bruch(k, XM + e * 1.65, ky, XM + e * .75, ky + 1.0, 0, 1.25)
    bruch(k, XM - 1.65, ky, XM + 1.65, ky + 1.0, 1.25, 2.0)
    k.rbox((XM, ky + .52, 2.05), (3.6, 1.16, .16), "halt_laerche_dunkel", .02, 2)
    k.loft([[(XM + a * w, ky + (d if c > 0 else 0), z) for a, c in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for z, w, d in ((2.12, 1.35, .95), (3.4, .98, .92), (4.6, .78, .90), (9.0, .74, .88))], "halt_bruchstein", False, False)
    k.flat([(XM - .75, ky + .06, 0), (XM + .75, ky + .06, 0), (XM + .75, ky + .06, 1.25), (XM - .75, ky + .06, 1.25)], "kohle", n=(0, 1, 0))
    for e in (-1, 1):
        k.flat([(XM + e * .748, ky, 0), (XM + e * .748, ky + 1.0, 0), (XM + e * .748, ky + 1.0, 1.25), (XM + e * .748, ky, 1.25)], "kohle", n=(-e, 0, 0))
    k.rbox((XM, ky + .95, .05), (3.5, 1.5, .10), "granit", .02, 2)
    k.rbox((XM, ky + .55, .13), (1.1, .55, .05), "gusseisen", .01, 1)
    for i, (dx, dz, r) in enumerate(((-.12, .24, .1), (.14, .24, -.15), (0, .37, .5))):
        k.add(Netz().revolve([(.0005, -.42), (.07, -.42), None, (.075, -.42), (.07, .42), None, (.07, .42), (.0005, .42)], "holz_rinde", 14, "x"), at(XM + dx * .3, ky + .55 + dx, dz, r))
    k.rbox((XM, ky + .55, .185), (.8, .36, .05), "feuer_glut", .02, 3)
    merke(H, "feuer", p=(XM, ky + .55, .30))
    H.wand(XM - 1.7, ky, 0, XM + 1.7, ky + 1.0, 2.2), H.wand(XM - 1.75, ky, 0, XM + 1.75, ky + 1.7, .10)
    bahnhofsuhr(H, "kamin", XM, ky + 1.0, 2.95, math.pi, .30, 0, False)
    holzstoss(H, XM + 2.65, ky + .32, 0, 1.4, 1.1)
    H.ding("carved_wooden_elephant", XM - .9, ky + .7, 2.13, 200, solid=False), H.ding("brass_candleholders", XM + .95, ky + .65, 2.13, 170, solid=False)
    # Sitzgruppe am Kamin, Bänke in der Halle
    for x, yy, r in ((XM - 2.3, -6.0, HALF + .25), (XM + 2.3, -6.0, -HALF - .25)):
        H.ding("ArmChair_01", x, yy, 0, math.degrees(r) + 180)
        merke(H, "sitze", p=(x, yy, .42), dreh=round(math.degrees(r), 1))
    H.ding("CoffeeTable_01", XM, -5.6, 0, 90)
    q = H.z("teppich")
    q.rbox((XM, -5.8, .010), (3.6, 2.7, .012), "zug_teppich_rot", .004, 1)
    for yy, r in ((-1.0, 0), (-.82, math.pi)):
        for x in (38.4, 41.2):
            holzbank(H, at(x, yy, 0, r), 2.4, False, 4)
    # Fahrkarten und Auskunft: Theke links vom Nordausgang
    counter(H, "schalter", 36.0, 7.0, 0, 0, 3.6, .75, 1.08, "halt_laerche", "eiche")
    s = H.z("schalter")
    s.rbox((36.0, 6.75, 2.72), (3.8, .10, .44), "halt_akzent", .015, 2)
    text(s, "FAHRKARTEN  &  SKIPÄSSE", "BebasNeue", .27, "schrift_weiss", at(36.0, 6.695, 2.63), 0, space=.02)
    for x in (34.2, 37.8):
        s.tube([(x, 6.78, 1.1), (x, 6.78, 2.9)], .03, "halt_laerche_dunkel", 10)
    H.ding("CashRegister_01", 36.9, 7.0, 1.105, 0, scale=.7, solid=False)
    wandbrett(b, 36.0, y - .01, 1.7, 0, 3.4), wandbrett(b, 36.0, y - .01, 2.15, 0, 3.4)
    for i in range(26):
        b.add(druck((i * 7) % 24, "buch"), at(34.45 + i * .115, y - .13, 1.72))
    for i in range(5):
        b.add(schachtel(i + 3), at(34.7 + i * .62, y - .14, 2.17))
    fahrkartenautomat(H, 0, x0 + .30, 3.2, HALF), fahrkartenautomat(H, 1, x0 + .30, 4.3, HALF)
    schliessfach(H, 0, x0 + .32, -4.6, HALF, 5)
    # Stube an der Ostwand
    vitrine(H, "stube", 45.0, 4.6, 0, -HALF, 2.6)
    counter(H, "stube", 45.0, 1.95, 0, -HALF, 2.1, .7, 1.08, "halt_laerche", "eiche")
    c = H.z("stube")
    coffee_machine(c, at(46.25, 4.6, .98, -HALF)), counter(H, "stube", 46.3, 3.4, 0, -HALF, 4.6, .55, .95, "halt_laerche", "eiche")
    tafelwand(H, x1 - .01, 5.45 - .3, 2.35, -HALF, 1.7, 1.2, [("Heiße Schokolade", "3,80"), ("Gulaschsuppe", "8,50"), ("Käsespätzle", "11,90"), ("Apfelstrudel", "5,40"), ("Tagesskipass", "49,00")], "Bergstube")
    for i, yy in enumerate((1.15, 1.75, 2.35)):
        for j in range(3):
            H.viel("krug", krug, at(46.32, yy + j * .17, .98, i + j))
    for x, yy in ((43.2, -2.4), (43.2, -5.4)):
        tisch_stube(H, c, x, yy)
    # Sachen, die Skifahrer stehen lassen
    skistaender(H, x0 + .35, 7.9, 0, HALF, 4, 5)
    for x, yy, n in ((x0 + .01, -2.35, "alpen"),):
        bild(H, "berg_" + n, "reise_" + n, x, yy, 2.25, HALF, .86, 1.2, "eiche_dunkel", .05)
    bild(H, "berg_alpen2", "reise_alpen", 38.1 - 4.0 + .3, -y + .01, 2.35, math.pi, .86, 1.2, "eiche_dunkel", .05) if False else None
    q = H.z("wandschmuck")
    for e in (-1, 1):                                                    # gekreuzte alte Holzski über der Tür zum Bahnsteig
        q.add(ski("halt_leimholz", False), at(x0 + .07, e * .62, 2.75, HALF) @ rot_y(-e * .85) @ at(0, 0, 0, 0, 0, 0, .9))
    s = H.z("schilder")
    sign(s, x0 + .06, 0, 2.86 + .45, HALF, [("icon", "zug"), ("text", "GLEIS 1 + 2", "schild_gelb")], .32, False)
    sign(s, XM, y - .06, 2.98, 0, [("icon", "pfeil", 0), ("text", "LIFT & PISTEN", "schild_gelb")], .34, False)
    zz = H.z("anzeiger")
    zz.rbox((37.0, 0 - 2.1 + .14, 2.9 + .2), (1.7, .10, .62), "flug_dunkel", .02, 2) if False else None
    merke(H, "raeume", p=(x0, -y, 0), q=(x1, y, 7.5))


def krug():
    q = Netz().revolve([(.0005, 0), (.045, 0), (.05, .01), (.047, .11), (.05, .12), (.044, .12), (.042, .012), (.0005, .012)], "porzellan", 20, "z")
    q.tube([(.047, 0, .095), (.08, 0, .09), (.085, 0, .055), (.075, 0, .03), (.048, 0, .025)], .006, "porzellan", 8)
    return q


def tisch_stube(H, b, x, y):
    b.rbox((x, y, .745), (1.3, .80, .05), "eiche", .012, 2)
    for e in (-1, 1):
        balken(b, (x + e * .5, y - .3, .02), (x + e * .5, y + .3, .72), .06, .08, "halt_laerche_dunkel", (1, 0, 0)), balken(b, (x + e * .5, y + .3, .02), (x + e * .5, y - .3, .72), .06, .08, "halt_laerche_dunkel", (1, 0, 0))
    b.rbox((x, y, .37), (1.05, .05, .08), "halt_laerche_dunkel", .008, 1)
    H.wand(x - .65, y - .4, 0, x + .65, y + .4, .77)
    for s in (-1, 1):                                                    # Bänke beiderseits
        yy = y + s * .72
        b.rbox((x, yy, .435), (1.3, .32, .045), "eiche", .010, 2)
        for e in (-1, 1):
            b.rbox((x + e * .5, yy, .21), (.06, .28, .42), "halt_laerche_dunkel", .01, 1)
        b.rbox((x, yy, .20), (1.0, .04, .07), "halt_laerche_dunkel", .006, 1)
        H.wand(x - .65, yy - .16, 0, x + .65, yy + .16, .45)
        for e in (-.32, .32):
            sitz(H, at(x + e, yy, 0, 0 if s > 0 else math.pi), 0, 0, .46)
    H.viel("krug", krug, at(x - .3, y - .15, .77, 1)), H.viel("krug", krug, at(x + .35, y + .12, .77, 3))


def holzstoss(H, x, y, z, w, h, d=.42):
    """Gestapeltes Kaminholz."""
    b = H.z("holzstoss")
    r = random.Random(int(x * 10))
    for j in range(int(h / .125)):
        for i in range(int(w / .14)):
            px = x - w / 2 + .07 + i * .14 + (.07 if j % 2 else 0)
            if px > x + w / 2 - .05:
                continue
            rr = r.uniform(.056, .068)
            b.revolve([(.0005, -d / 2), (rr, -d / 2), None], "holz_schnitt", 9, "y", (px, y, z + .068 + j * .118), r.random(), r.random() + TAU) if False else None
            zylinder(b, (px, y - d / 2 + r.uniform(-.02, .02), z + .068 + j * .118), (px, y + d / 2 + r.uniform(-.02, .02), z + .068 + j * .118), rr, "holz_rinde", 9)
            for e in (-1, 1):
                b.flat([(px + rr * .93 * math.cos(a), y + e * (d / 2 + .022), z + .068 + j * .118 + rr * .93 * math.sin(a)) for a in np.linspace(0, TAU, 10)[:-1]], "holz_schnitt", n=(0, e, 0))
    H.wand(x - w / 2, y - d / 2, z, x + w / 2, y + d / 2, z + h)


def skistaender(H, x, y, z, rz, n=6, seed=1):
    """Holzgestell mit Ski, Stöcken und Snowboards."""
    T = at(x, y, z, rz)
    b = H.z("skistaender")
    w = n * .42 + .2
    for e in (-1, 1):
        b.add(Netz().rbox((e * w / 2, .06, .62), (.08, .10, 1.24), "halt_laerche_dunkel", .012, 2), T)
        b.add(Netz().rbox((e * w / 2, -.02, .05), (.08, .56, .10), "halt_laerche_dunkel", .012, 2), T)
    for zz, yy in ((1.15, .06), (.10, .06), (.10, -.20)):
        b.add(Netz().rbox((0, yy, zz), (w, .07, .09), "halt_laerche", .012, 2), T)
    for i in range(n):
        q = (i * 3 + seed) % 7
        M = T @ at(-w / 2 + .31 + i * .42, -.07, .03, 0, -.09)
        if q == 5:
            H.viel("snowboard_a", lambda: snowboard("halt_akzent"), M)
        elif q == 2:
            H.viel("snowboard_b", lambda: snowboard("dose_gelb"), M)
        elif q != 6:
            m = ("dose_rot", "lack_blau", "schild_weiss_matt", "flug_dunkel")[i % 4]
            H.viel("ski_" + m, lambda m=m: ski(m), M)
    wand_T(H, T, -w / 2, -.25, 0, w / 2, .15, 1.6)


def aussen(H, haengt):
    # Bahnsteig
    for x, r in ((-9.0, 0), (-9.0, math.pi), (9.0, 0), (9.0, math.pi), (-21.0, 0), (-21.0, math.pi)):
        holzbank(H, at(x, -.10 if r == 0 else .10, 0, r), 2.4, False, 4)
    for x in (-9.0, 9.0, -21.0):
        namensschild(H, x, 0, 1.95, w=3.0, grund="halt_akzent")
    zugzeiger(H, 0, -3.0, haengt), zugzeiger(H, 1, 21.0, haengt)
    bahnhofsuhr(H, "steig", 3.0, 0, 2.62, -HALF, .32, .20)
    fahrkartenautomat(H, 2, -14.9, 0, HALF)
    vending(H, 1, 15.2, 0, 0, HALF)
    abfalltrio(H, 12.6, 0, 0, HALF), abfalltrio(H, -5.6, 0, 0, HALF)
    raucherbereich(H, 0, 27.0 - .4, .2, 5.0, 3.0)
    skistaender(H, 5.6, .0, 0, 0, 4, 2)
    # vor dem Haus, Seite zum Lift
    for e, x in ((-1, XM - 4.2), (1, XM + 4.2)):
        skistaender(H, x, HY + .55, 0, 0, 6, 3 + e)
    for x in (34.0, 46.2):
        holzbank(H, at(x, HY + .9, 0, math.pi), 1.8, False, 3)
    stele(H, XM + 6.6, 12.4, 0, .0, "SKIGEBIET")
    holzstoss(H, X1 + .45, 5.0, 0, 3.2, 1.3) if False else None
    b = H.z("schilder")
    T = at(XM, HY + .12, 3.42, math.pi)
    b.add(Netz().rbox((0, 0, 0), (5.6, .10, .62), "halt_laerche_dunkel", .02, 2), T)
    stadtname(H, "{HALT}", "Cinzel", .40, "schriftgold", T @ at(0, -.055, -.15), .03, breite=5.2, space=.03)
    T = at(X0 - .12, 0, 3.12 + .12, -HALF)
    b.add(Netz().rbox((0, 0, -.02), (4.6, .10, .50), "halt_laerche_dunkel", .02, 2), T)
    stadtname(H, "{HALT}", "Cinzel", .32, "schriftgold", T @ at(0, -.055, -.13), .03, breite=4.2, space=.03)
    bahnhofsuhr(H, "giebel", XM, HY + .20, 7.75, math.pi, .48, 0, False)
    for i in range(3):
        H.viel("schlitten", schlitten, at(X0 + .5 + 13.9 + .35, -2.0 + i * 1.5, 0, 0) @ rot_y(-1.35) @ at(-.52, 0, 0)) if False else None
    H.viel("schlitten", schlitten, at(35.6, HY + 1.9, 0, .4)), H.viel("schlitten", schlitten, at(36.6, HY + 2.3, 0, .15))
    for x, y in ((31.6, 6.6), (31.6, -6.6), (48.4, 11.6), (31.6, 11.4)):
        merke(H, "pflanzen", p=(x, y, .56), sorte="tanne")
        def topf():
            q = Netz()
            for k in range(12):
                a = TAU * k / 12
                q.add(Netz().rbox((0, 0, .29), (.17, .035, .58), "halt_laerche", .006, 1), at(.31 * math.cos(a), .31 * math.sin(a), 0, a + HALF))
            for zz in (.10, .48):
                q.revolve([(.332, zz - .025), (.345, zz - .02), (.345, zz + .02), (.332, zz + .025)], "gusseisen", 28, "z")
            q.revolve([(.30, .55), (.18, .60), (.0005, .62)], "halt_schnee", 24, "z")
            return q
        H.viel("holzkuebel", topf, at(x, y, 0))
        H.wand(x - .34, y - .34, 0, x + .34, y + .34, 1.4)
    for x, y, rz in ((XM - 1.75, HY + .10, math.pi), (XM + 1.75, HY + .10, math.pi), (X0 - .10, 1.75, -HALF), (X0 - .10, -1.75, -HALF)):
        lampe_wand(H, x, y, 2.35, rz, .7, 6.0)


def berg(H):
    farben({"bahn_gruen": "halt_gruen", "bronze": "gusseisen", "eiche_dunkel": "halt_laerche_dunkel"})
    bahnsteig(H, "halt_plattenschnee", "granit_hell", [], None)
    b = H.z("bau_steig")
    for s in (-1, 1):
        b.flat([(-LP, s * (BP - .02), G - .3), (LP, s * (BP - .02), G - .3), (LP, s * (BP - .02), -.12), (-LP, s * (BP - .02), -.12)], "halt_bruchstein", n=(0, s, 0))
    b.flat([(-LP, -BP, G - .3), (-LP, BP, G - .3), (-LP, BP, -.05), (-LP, -BP, -.05)], "halt_bruchstein", n=(-1, 0, 0))
    b.flat([(-LP, -BP + .4, 0), (-LP, BP - .4, 0), (-LP, BP - .4, -.05), (-LP, -BP + .4, -.05)], "granit_hell", n=(-1, 0, 0))
    holzgelaender(H, (-LP + .1, -BP + .3), (-LP + .1, BP - .3), 0)
    h = steigdach(H)
    huelle(H), terrasse(H), innen(H), aussen(H, h)
