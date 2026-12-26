"""Gleishalle: Stahl-Glas-Dach über fünf Gleisen, drei Bahnsteige mit Ausstattung, Brücke mit Treppen, Rolltreppen, Aufzügen.

Aufruf: python gleishalle.py <zielordner>  ->  bahnhof_gleise.glb, bahnhof_gleise.json
Bahnsteige z = 0, Schienenoberkante z = -0,76, Brücke z = 6. Bahnsteig 1 liegt am Empfangsgebäude (y = 20).
"""
from bahnbau import *  # noqa: F401,F403
from bahnhof import kuebel, plakat, vase  # noqa: F401

GLEIS = [28.65, 33.15, 46.45, 50.95, 64.25]
STEIG = [(20.0, 27.0), (34.8, 44.8), (52.6, 62.6)]
LS, SOK, GRUND, UP = 75.0, -.76, -1.02, 6.0
YC, A, Z0, HD = 43.75, 23.15, 7.2, 11.6
BINDER = [e * (6 + 12 * k) for k in range(5) for e in (-1, 1)]


def dach(t, d=0.0):
    """Punkt der Dachlinie, t von 0 (Gleis 1) bis pi; d Versatz nach innen."""
    n = np.array([-math.cos(t) * HD, math.sin(t) * A])
    n /= np.linalg.norm(n)
    return np.array([YC - A * math.cos(t), Z0 + HD * math.sin(t)]) - n * d


# ---- Dach ---------------------------------------------------------------------------------------------------------------
def binder():
    """Fachwerkbogen in der yz-Ebene."""
    q = Netz()
    n = 30
    t = np.linspace(0, math.pi, n + 1)
    P = lambda a, d: (0, *dach(a, d))
    for d, h in ((.12, .20), (1.25, .16)):
        for a, c in zip(t[:-1], t[1:]):
            balken(q, P(a, d), P(c, d), .30, h, "bahn_gruen", (0, 0, 1) if abs(math.cos((a + c) / 2)) < .9 else (0, 1, 0), "I", .025)
    for i in range(n + 1):
        balken(q, P(t[i], .14), P(t[i], 1.22), .10, .10, "bahn_gruen", (1, 0, 0), "I", .015)
        if i < n:
            a, c = (.14, 1.22) if i % 2 else (1.22, .14)
            balken(q, P(t[i], a), P(t[i + 1], c), .08, .08, "bahn_gruen", (1, 0, 0), "I", .014)
    for i in range(0, n + 1, 2):                                         # Knotenbleche mit Nieten
        for d in (.20, 1.16):
            p = np.array(P(t[i], d))
            q.rbox(tuple(p), (.05, .34, .34), "bahn_gruen", .01, 1)
            bolts(q, [p + np.array([e * .025, a, c]) for e in (-1,) for a in (-.1, .1) for c in (-.1, .1)], (-1, 0, 0), .018, "bahn_gruen")
            bolts(q, [p + np.array([.025, a, c]) for a in (-.1, .1) for c in (-.1, .1)], (1, 0, 0), .018, "bahn_gruen")
    return q


def saeule_g(fuss):
    """Gusseiserne Stütze mit Kapitell; reicht von fuss bis zum Dachansatz."""
    q = Netz()
    q.rbox((0, 0, fuss + .30), (.80, .80, .60), "granit", .03, 2)
    z = fuss + .60
    prof = [(.33, z), (.33, z + .10), (.27, z + .16), (.30, z + .24), (.235, z + .34), None, (.235, z + .34), (.225, z + 1.3), None, (.225, z + 1.3), (.255, z + 1.36), (.225, z + 1.44), None, (.215, z + 1.44), (.185, Z0 - 1.15), None, (.185, Z0 - 1.15), (.24, Z0 - 1.08), (.20, Z0 - .98), (.28, Z0 - .74), (.36, Z0 - .56), (.36, Z0 - .50)]
    q.revolve(prof, "bahn_gruen", 24, "z")
    for i in range(12):                                                  # Kannelüren als Stäbe
        a = TAU * i / 12
        q.tube([(.222 * math.cos(a), .222 * math.sin(a), z + 1.5), (.192 * math.cos(a), .192 * math.sin(a), Z0 - 1.2)], .018, "bahn_gruen", 5, False)
    for i in range(8):                                                   # Blattkranz
        a = TAU * i / 8
        c, s = math.cos(a), math.sin(a)
        q.tube([(.21 * c, .21 * s, Z0 - .98), (.29 * c, .29 * s, Z0 - .82), (.38 * c, .38 * s, Z0 - .64), (.36 * c, .36 * s, Z0 - .56)], [.03, .04, .032, .02], "bahn_gruen", 7)
    q.rbox((0, 0, Z0 - .25), (.62, .62, .50), "bahn_gruen", .02, 1)
    for e in (-1, 1):                                                    # Bogenkonsolen in Längsrichtung
        P = [(e * (.25 + 2.1 * u), 0, Z0 - 2.0 + 1.72 * math.sin(u * HALF)) for u in np.linspace(0, 1, 13)]
        for a, c in zip(P[:-1], P[1:]):
            balken(q, a, c, .12, .10, "bahn_gruen", (0, 1, 0))
        for u, r in ((.18, .20), (.38, .15), (.58, .10)):
            x, zz = .25 + 2.1 * u, Z0 - 2.0 + 1.72 * math.sin(u * HALF)
            q.tube([(e * (x - r * .2 + r * math.cos(w) - r * .5), 0, zz + r * 1.05 + r * math.sin(w)) for w in np.linspace(0, TAU, 21)], .018, "bahn_gruen", 6, False)
    return q


def hallendach(H):
    b, g = H.z("bau_halle"), H.z("bau_halle_glas")
    for x in BINDER:
        H.viel("bau_binder", binder, at(x, 0, 0))
        H.viel("bau_stuetze_a", lambda: saeule_g(0), at(x, 20.6 + .02, 0))
        H.viel("bau_stuetze_b", lambda: saeule_g(GRUND), at(x, 2 * YC - 20.6, 0))
        H.wand(x - .40, 20.2, 0, x + .40, 21.02, .6), H.wand(x - .24, 20.36, 0, x + .24, 20.86, Z0)
        H.wand(x - .40, 66.5, GRUND, x + .40, 67.3, 1), H.wand(x - .24, 66.66, 0, x + .24, 67.14, Z0)
    x0, x1 = -57.0, 57.0
    L = x1 - x0
    for y in (20.6, 66.9):                                               # Längsträger
        for z, h in ((Z0 - .05, .16), (Z0 - .72, .12)):
            b.rbox((0, y, z), (L, .26, h), "bahn_gruen", .01, 1)
        for k in range(int(L / .6)):
            x = x0 + .3 + k * .6
            balken(b, (x - .3, y, Z0 - .68), (x + .3, y, Z0 - .10), .05, .05, "bahn_gruen", (0, 1, 0))
            balken(b, (x - .3, y, Z0 - .10), (x + .3, y, Z0 - .68), .05, .05, "bahn_gruen", (0, 1, 0))
        b.rbox((0, y + (-.42 if y < 40 else .42), Z0 - .02), (L + .6, .42, .10), "zink", .02, 1)      # Rinne
        for e in (-1, 1):
            b.rbox((0, y + (-.42 if y < 40 else .42) + e * .19, Z0 + .10), (L + .6, .04, .24), "zink", .01, 1)
    ts = np.linspace(0, math.pi, 31)
    for t in ts[1:-1:2]:                                                 # Pfetten
        p = dach(t, -.02)
        T = frame((x0, *p), (1, 0, 0), (0, -math.cos(t) * HD, math.sin(t) * A) / np.linalg.norm([math.cos(t) * HD, math.sin(t) * A]))
        b.add(Netz().rbox((L / 2, 0, 0), (L, .10, .18), "bahn_gruen", .01, 1), T)
    ga, gb = ts[9], ts[21]
    for a, c in ((0, ga), (gb, math.pi)):                                # geschlossene Felder: außen Zink, innen Holz
        n = 14
        tt = np.linspace(a, c, n)
        for off, mat, up in ((-.24, "zink", 1), (-.12, "decke_bretter", -1)):
            G = np.array([[(x, *dach(t, off)) for t in tt] for x in (x0 - .3, x1 + .3)])
            m = Netz().grid(G, "x")
            N = np.concatenate(m.N)[n // 2]
            b.grid(G, mat, flip=bool((N[2] > 0) != (up > 0)))
        for t in (a, c):
            p, q = dach(t, -.12), dach(t, -.24)
            b.rbox((0, (p[0] + q[0]) / 2, (p[1] + q[1]) / 2), (L + .6, .10, .16), "zink", .01, 1)
    def falz():
        q = Netz()
        for a, c in ((0, ga), (gb, math.pi)):
            q.tube([(0, *dach(t, -.26)) for t in np.linspace(a, c, 12)], .022, "zink", 5, False)
        return q
    for x in np.arange(x0, x1 + .1, .95):
        H.viel("bau_falz", falz, at(float(x), 0, 0))
    m = 25
    tt = np.linspace(ga, gb, m)
    G = np.array([[(x, *dach(t, -.16)) for t in tt] for x in (x0, x1)])
    k = Netz().grid(G, "x")
    g.grid(G, "glas_dach", flip=bool(np.concatenate(k.N)[3][2] < 0))
    def sprosse():
        q = Netz()
        for a, c in zip(tt[:-1:2], tt[2::2]):
            balken(q, (0, *dach(a, -.14)), (0, *dach(c, -.14)), .045, .09, "bahn_gruen", (0, 0, 1), "kasten")
        return q
    for i in range(int(L) + 1):
        H.viel("bau_sprosse", sprosse, at(x0 + i, 0, 0))
    for t in tt[1:-1]:
        p = dach(t, -.15)
        b.rbox((0, *p), (L, .035, .05), "bahn_gruen", .006, 1)
    # Laterne auf dem First
    zf = Z0 + HD
    b.rbox((0, YC, zf + 1.42), (L - 6, 3.6, .12), "zink", .03, 1)
    b.rbox((0, YC, zf + 1.52), (L - 6, 1.2, .12), "zink", .03, 1)
    for e in (-1, 1):
        for i in range(13):
            b.rbox((-54 + i * 9, YC + e * 1.55, zf + .85), (.12, .12, 1.1), "bahn_gruen", .01, 1)
        for j in range(4):
            T = at(0, YC + e * 1.55, zf + .52 + j * .24, 0, e * .6)
            b.add(Netz().rbox((0, 0, 0), (L - 6, .26, .02), "zink", .004, 1), T)
    # Giebelschürzen
    for s in (-1, 1):
        x = s * 57.0
        zu = 10.4
        n = 30
        ys = np.linspace(YC - A + 1.0, YC + A - 1.0, n + 1)
        zt = lambda y: Z0 + HD * math.sqrt(max(1 - ((y - YC) / A) ** 2, 0)) + .1
        ys = [y for y in ys if zt(y) > zu + .3]
        for i, y in enumerate(ys):
            b.rbox((x, y, (zu + zt(y)) / 2), (.10 if i % 3 else .20, .06 if i % 3 else .12, zt(y) - zu), "bahn_gruen", .008, 1)
        for z in (zu, zu + 1.6, zu + 3.2, zu + 4.8, zu + 6.4, zu + 7.6):
            hw = A * math.sqrt(max(1 - ((z - Z0) / HD) ** 2, 0))
            b.rbox((x, YC, z), (.24 if z == zu else .08, 2 * hw, .30 if z == zu else .06), "bahn_gruen", .01, 1)
        hw = A * math.sqrt(1 - ((zu - Z0) / HD) ** 2)
        L_ = [(x, y, max(zu, zt(y) - .1)) for y in np.linspace(YC - hw, YC + hw, 41)]
        g.flat(L_, "glas_dach", n=(s, 0, 0))
        k = int(2 * hw / .42)
        for i in range(k):                                               # Holzzacken an der Unterkante
            y = YC - hw + (i + .5) * 2 * hw / k
            b.add(extrude(Netz(), [(-.19, 0), (.19, 0), (.19, -.36), (.0, -.56), (-.19, -.36)], -.02, .02, "bahn_creme", None, .004), at(x, y, zu - .14, HALF))
        P = [(x, *dach(t, -.3)) for t in np.linspace(0, math.pi, 41)]
        for a, c in zip(P[:-1], P[1:]):
            balken(b, a, c, .5, .26, "zink", (1, 0, 0))
        bahnhofsuhr(H, f"giebel{s + 1}", x, YC, 11.9, s * HALF, .95, 0, True)
        stadtname(H, "{NAME}", "Cinzel", 1.0, "schriftgold", at(x + s * .14, YC, zu + 2.0 + 1.35, s * HALF), .05, breite=16, space=.1)
    for x in BINDER:                                                     # Hallenleuchten
        for y in (31, 39.8, 48.7, 57.6):
            t = math.acos((YC - y) / A)
            z = dach(t, 1.3)[1]
            H.viel("bau_hallenlampe", hallenlampe, at(x, y, 8.6))
            b.tube([(x, y, 9.2), (x, y, z)], .012, "gusseisen", 6, False)
        H.lampe(x, 39.8, 8.2, 2.2, 13), H.lampe(x, 57.6, 8.2, 2.2, 13)


def hallenlampe():
    q = Netz()
    q.revolve([(.0005, .60), (.05, .60), (.06, .42), (.16, .36), (.18, .20), (.42, .02), (.46, -.02), None, (.45, -.02), (.40, .02), (.16, .18)], "bahn_gruen", 28, "z")
    q.revolve([(.0005, -.10), (.14, -.06), (.17, .06), (.15, .18)], "opalglas", 20, "z")
    return q


# ---- Bahnsteige -----------------------------------------------------------------------------------------------------------
def noppen():
    """Leitstreifen: 1,2 m Rippenplatte, 40 cm tief."""
    q = Netz().rbox((0, 0, .001), (1.2, .40, .006), "leitstreifen", .001, 1)
    for i in range(8):
        q.rbox((0, -.175 + i * .05, .006), (1.18, .020, .009), "leitstreifen", .003, 1)
    return q


def bahnsteig(H, i, y0, y1, kanten):
    b = H.z("bau_steig")
    m = H.z("bau_steig_mark")
    e0, e1 = (y0 + (.42 if y0 in kanten else 0)), (y1 - (.42 if y1 in kanten else 0))
    b.flat([(-LS, e0, 0), (LS, e0, 0), (LS, e1, 0), (-LS, e1, 0)], "boden_bahnsteig", n=(0, 0, 1))
    H.wand(-LS, y0, GRUND - .3, LS, y1, 0)
    for y in kanten:
        s = 1 if y == y1 else -1                                          # Richtung zum Gleis
        n = 100
        def stein():
            q = Netz().rbox((0, 0, -.09), (1.492, .50, .18), "granit_hell", .018, 2)
            return q
        for k in range(n):
            H.viel("bau_kantstein", stein, at(-LS + (k + .5) * 1.5, y - s * .17, 0))
        yb = y - s * .02
        b.flat([(-LS, yb, GRUND), (LS, yb, GRUND), (LS, yb, -.12), (-LS, yb, -.12)], "sichtbeton", n=(0, s, 0))
        m.flat([(-LS, y - s * .62, .004), (LS, y - s * .62, .004), (LS, y - s * .72, .004), (-LS, y - s * .72, .004)], "schild_weiss_matt", n=(0, 0, 1))
        for k in range(int(2 * LS / 1.2)):
            H.viel("leitstreifen", noppen, at(-LS + .6 + k * 1.2, y - s * 1.02, .002))
    for s in (-1, 1):                                                    # Rampe am Ende, Gitter mit Tor
        x = s * LS
        xe = s * (LS + 8)
        b.flat([(x, y0, 0), (xe, y0, GRUND + .06), (xe, y1, GRUND + .06), (x, y1, 0)], "sichtbeton", n=(0, 0, 1))
        for y, n in ((y0, -1), (y1, 1)):
            b.flat([(x, y, 0), (xe, y, GRUND + .06), (xe, y, GRUND - .1), (x, y, GRUND - .1)], "sichtbeton", n=(0, n, 0))
        merke(H, "rampen", p=(x, (y0 + y1) / 2, 0), q=(xe, (y0 + y1) / 2, GRUND + .06), b=y1 - y0)
        ym = (y0 + y1) / 2
        for a, c in ((y0 + .9, ym - .55), (ym + .55, y1 - .9)):
            eisengelaender(H, (x - s * .25, a), (x - s * .25, c), 0, 1.05)
        q = Netz()
        for z in (.12, .55, .98):
            q.rbox((0, .5, z), (.03, 1.0, .04), "bahn_gruen", .006, 1)
        for k in range(8):
            q.rbox((0, .04 + k * .135, .55), (.02, .02, .9), "bahn_gruen", .003, 1)
        q.rbox((-s * .03, .5, .72), (.01, .62, .26), "schild_weiss_matt", .004, 1)
        text(q, "ZUTRITT VERBOTEN", "BebasNeue", .085, "schild_rot", at(-s * .037, .5, .69, -s * HALF), 0)
        H.teil(f"steigtor_{i}_{s + 1}", q, at(x - s * .25, ym - .5, 0), art="dreh", grad=88, text="Tor")


def gerade(H):
    for i, (y0, y1) in enumerate(STEIG):
        bahnsteig(H, i, y0, y1, [y1] if i == 0 else [y0, y1])
    b = H.z("bau_mauer")
    # Bahnsteig 1 neben dem Gebäude: Ziegelwand mit Blendbögen
    for x0, x1 in ((-LS, -45.0), (45.0, LS)):
        n = 6
        tor = 2 if x0 < 0 else 3                                         # ein Feld ist offen: Seiteneingang vom Vorplatz
        lo = [loch((k + .5) * 5.0, 3.4, 0 if k == tor else 1.1, 3.0 if k == tor else 1.9, 1.0, offen=k == tor, laibung="stein_hell") for k in range(n)]
        T = mauer(H, "bau_mauer", (x1, 20.0), (x0, 20.0), 0, 5.2, .45, "ziegel_rot", "ziegel_rot", lo)
        for k, l in enumerate(lo):
            if k == tor:
                rahmung(H, T, l["c"], 3.4, 0, 3.0, 1.0, .28, .07, bank=False)
                sign(b, *(T @ np.array([l["c"], -.02, 4.62, 1]))[:3], math.pi, [("icon", "pfeil"), ("text", "VORPLATZ", "schild_gelb")], .36, False)
                sign(b, *(T @ np.array([l["c"], .47, 4.62, 1]))[:3], 0, [("icon", "pfeil"), ("text", "GLEIS 1 - 5", "schild_gelb")], .36, False)
                continue
            rahmung(H, T, l["c"], 3.4, 1.1, 1.9, 1.0, .28, .07)
            for d, e in ((.26, -1), (.34, 1)):
                b.add(Netz().flat([(a, d, c) for a, c in bogen(l["c"], 3.4, 1.1, 1.9, 1.0)], "ziegel_dunkel", n=(0, e, 0)), T)
            p = T @ np.array([l["c"], .24, 2.2, 1])
            plakat(H, *p[:3], math.pi, ("nizza", "elsass", "alpen", "bretagne", "paris", "provence")[(k + (3 if x0 > 0 else 0)) % 6], 1.05, 1.5)
        gesims(b, (T @ np.array([0, 0, 0, 1]))[:2], (T @ np.array([30, 0, 0, 1]))[:2], 4.75, [(.08, 0), (.14, .10), (.30, .18), (.34, .40)], "stein_hell")
        for u0, u1 in ((0, tor * 5.0 + .52), (tor * 5.0 + 4.48, 30)):
            gesims(b, (T @ np.array([u0, 0, 0, 1]))[:2], (T @ np.array([u1, 0, 0, 1]))[:2], 0, [(.10, 0), (.10, .60), (.04, .68)], "granit")
        b.rbox(((x0 + x1) / 2, 19.75, 5.22), (30.2, .7, .10), "stein_hell", .02, 1)


# ---- Brücke -------------------------------------------------------------------------------------------------------------------
def bruecke(H):
    b = H.z("bau_bruecke")
    y0, y1, w = 20.0, 62.6, 4.5
    b.flat([(-w, y0, UP), (w, y0, UP), (w, y1, UP), (-w, y1, UP)], "granit_hell", n=(0, 0, 1))
    b.flat([(-w, y0, UP - .22), (w, y0, UP - .22), (w, y1, UP - .22), (-w, y1, UP - .22)], "bahn_gruen", n=(0, 0, -1))
    H.wand(-w, y0 - .4, UP - .4, w, y1, UP)
    for x in (-w, -1.6, 1.6, w):
        balken(b, (x, y0 + .6, UP - .31), (x, y1, UP - .31), .24, .46, "bahn_gruen", (0, 0, 1), "I", .03)
    for k in range(15):
        y = y0 + 1.2 + k * 2.95
        balken(b, (-w, y, UP - .30), (w, y, UP - .30), .14, .28, "bahn_gruen", (0, 0, 1), "I", .02)
    for x in (-w - .06, w + .06):
        b.rbox((x, (y0 + y1) / 2 + .3, UP - .10), (.12, y1 - y0 - .6, .52), "bahn_gruen", .01, 1)
        for k in range(70):
            bolts(b, [(x + (.06 if x > 0 else -.06), y0 + .9 + k * .6, UP - .10 + e * .16) for e in (-1, 1)], (1 if x > 0 else -1, 0, 0), .022, "bahn_gruen")
    b.rbox((0, y1 + .06, UP - .10), (2 * w + .24, .12, .52), "bahn_gruen", .01, 1)
    # Stützen auf den Bahnsteigen
    def stuetze():
        q = Netz()
        q.rbox((0, 0, .12), (.52, .52, .24), "granit", .02, 1)
        balken(q, (0, 0, .24), (0, 0, UP - .52), .24, .24, "bahn_gruen", (0, 1, 0), "I", .024)
        q.rbox((0, 0, .27), (.40, .40, .05), "bahn_gruen", .008, 1)
        bolts(q, [(a * .16, c * .16, .29) for a in (-1, 1) for c in (-1, 1)], (0, 0, 1), .024, "bahn_gruen")
        for e in (-1, 1):
            balken(q, (e * .10, 0, UP - 1.5), (e * .90, 0, UP - .56), .12, .12, "bahn_gruen", (0, 1, 0))
        return q
    for x in (-3.5, 3.5):
        for y in (22.4, 36.6, 43.0, 54.4, 60.8):
            H.viel("bau_brueckenstuetze", stuetze, at(x, y, 0))
            H.wand(x - .26, y - .26, 0, x + .26, y + .26, UP - .5)
    LT, LR = 1.4 + 37 * .29, UP / math.tan(math.radians(30)) + 2.7
    luecke_r, luecke_l = [], []
    for i, yc in enumerate((39.8, 57.6)):
        yt, yl = yc - 1.2, yc + 2.6
        treppe(H, "treppe", at(w + LT, yt, 0, HALF), 2.8, UP, 1.4)
        aufzug(H, f"steig{i + 2}", w + 1.22, yl, 0, UP, -HALF, 1.9, 2.0)
        b.rbox((w + .08, yl, UP - .06), (.32, 1.4, .12), "bahn_gruen", .01, 1)
        H.wand(w - .1, yl - .7, UP - .2, w + .3, yl + .7, UP)
        for k, y in enumerate((yc - .95, yc + .75)):
            rolltreppe(H, 2 + i * 2 + k, at(-w - LR, y, 0, -HALF), UP, auf=k == 0)
            luecke_l.append((y - .60, y + .60))
        luecke_r += [(yt - 1.42, yt + 1.42), (yl - .55, yl + .55)]
        H.wand(w + LT - 5.5, yt - 1.5, 0, w + LT - 1.9, yt + 1.5, .9)
        for y in (yc - .95, yc + .75):
            H.wand(-w - LR + 2.7, y - .72, 0, -w - LR + 4.4, y + .72, .6)
    for x, L in ((w + .02, sorted(luecke_r)), (-w - .02, sorted(luecke_l))):
        y = y0 + .15
        for a, c in L + [(y1, y1)]:
            if a - y > .2:
                eisengelaender(H, (x, y), (x, a), UP)
            y = c
    eisengelaender(H, (-w, y1), (w, y1), UP)
    # Leitschilder und Anzeigen über der Brücke
    s = H.z("schilder")
    for i, (y, l, r) in enumerate(((31.0, "GLEIS 2", "GLEIS 3"), (49.0, "GLEIS 4", "GLEIS 5"))):
        for x in (-w + .2, w - .2):
            s.tube([(x, y, UP), (x, y, UP + 3.2)], .05, "bahn_gruen", 12)
            H.wand(x - .06, y - .06, UP, x + .06, y + .06, UP + 3.2)
        balken(s, (-w + .2, y, UP + 3.2), (w - .2, y, UP + 3.2), .10, .14, "bahn_gruen")
        sign(s, -2.2, y, UP + 2.75, 0, [("icon", "pfeil", 0), ("icon", "zug"), ("text", l)], .42)
        sign(s, 2.2, y, UP + 2.75, 0, [("icon", "pfeil", 0), ("icon", "zug"), ("text", r)], .42)
        H.schirm(f"bruecke_{i}", 0, y - .07, UP + 2.72, 1.15, .56, 0)
    for x, y in ((-3.9, 26.5), (3.9, 26.5), (-3.9, 47.5), (3.9, 47.5)):
        kuebel(H, x, y, UP, .85)
    for y, sx in ((29.0, -1), (29.0, 1), (46.4, -1), (46.4, 1), (51.4, -1), (51.4, 1)):
        holzbank(H, at(sx * 3.95, y, UP, -sx * HALF), 2.0, False, 3)


# ---- Ausstattung ----------------------------------------------------------------------------------------------------------------
def anzeiger(H, name, x, y, links, rechts):
    """Zugzielanzeiger auf einem Portal quer zum Bahnsteig, von beiden Seiten lesbar; links/rechts Gleisnummern (y klein/groß)."""
    b = H.z("anzeiger")
    zwei = links and rechts
    w = 1.75
    B = 2 * w + .5 if zwei else w + .3
    for e in (-1, 1):
        yy = y + e * (B / 2 - .1)
        b.tube([(x, yy, 0), (x, yy, 3.75)], .055, "bahn_gruen", 14)
        b.revolve([(.0005, 0), (.17, 0), (.17, .03), (.08, .07), (.075, .5), (.055, .54)], "bahn_gruen", 20, "z", (x, yy, 0))
        b.revolve([(.055, 3.7), (.09, 3.78), (.07, 3.86), (.0005, 3.95)], "bahn_gruen", 16, "z", (x, yy, 0))
        H.wand(x - .08, yy - .08, 0, x + .08, yy + .08, 3.8)
    b.rbox((x, y, 3.62), (.12, B, .12), "bahn_gruen", .015, 1)
    L = [(links, -1), (rechts, 1)] if zwei else [(links or rechts, 0)]
    for g, e in L:
        yy = y + e * (w / 2 + .06)
        b.rbox((x, yy, 3.05), (.24, w, .94), "bahn_gruen", .03, 2)
        for s, rz in ((-1, -HALF), (1, HALF)):
            H.schirm(f"gleis_{g}_{name}{'a' if s < 0 else 'b'}", x + s * .125, yy, 3.02, w - .12, .80, rz, 0, False)


def namensschild(H, x, y, rz=0, z=2.6):
    b = H.z("schilder")
    T = at(x, y, z, rz)
    b.add(Netz().rbox((0, 0, 0), (2.6, .05, .46), "schild_blau", .02), T)
    for s in (0, math.pi):
        M = T @ at(0, 0, 0, s) @ at(0, -.027, 0)
        stadtname(H, "{NAME}", "BebasNeue", .33, "schild_weiss", M @ at(0, 0, -.115), breite=2.4)
    for e in (-1.15, 1.15):
        p = (T @ np.array([e, 0, 0, 1]))[:3]
        b.tube([(p[0], p[1], 0), (p[0], p[1], z + .3)], .035, "bahn_gruen", 12)
        H.wand(p[0] - .05, p[1] - .05, 0, p[0] + .05, p[1] + .05, z + .3)


def gleisnummer(H, x, y, nr):
    """Blaues Emailleschild mit Gleisnummer am Mast."""
    b = H.z("schilder")
    b.tube([(x, y, 0), (x, y, 3.0)], .035, "bahn_gruen", 12)
    H.wand(x - .05, y - .05, 0, x + .05, y + .05, 3)
    b.rbox((x, y, 2.7), (.06, .60, .60), "schild_blau", .02)
    for s in (-1, 1):
        text(b, str(nr), "BebasNeue", .52, "schild_weiss", at(x + s * .032, y, 2.52, s * HALF), 0)


def gepaeckwagen(H, x, y, rz):
    """Alter Handwagen der Gepäckträger mit Koffern."""
    T = at(x, y, 0, rz)
    b = H.z("gepaeckwagen")
    q = Netz()
    for k in range(6):
        q.rbox((0, -.40 + k * .16, .62), (2.2, .15, .04), "bretter_boden", .006, 1)
    for e in (-.42, .42):
        q.rbox((0, e, .55), (2.2, .07, .10), "bahn_gruen", .01, 1)
    for x_ in (-.72, .72):
        for e in (-1, 1):
            q.revolve([(.30, -.03), (.33, -.03), (.33, .03), (.30, .03)], "gusseisen", 28, "y", (x_, e * .50, .33))
            for a in range(10):
                t = TAU * a / 10
                q.tube([(x_, e * .50, .33), (x_ + .31 * math.cos(t), e * .50, .33 + .31 * math.sin(t))], .012, "bahn_gruen", 6, False)
            q.revolve([(.0005, -.05), (.05, -.05), (.05, .05), (.0005, .05)], "gusseisen", 14, "y", (x_, e * .50, .33))
        q.tube([(x_, -.52, .33), (x_, .52, .33)], .025, "gusseisen", 8)
        q.rbox((x_, 0, .46), (.10, .80, .16), "bahn_gruen", .01, 1)
    for e in (-1, 1):
        for y_ in (-.40, .40):
            q.tube([(e * 1.08, y_, .62), (e * 1.08, y_, 1.45)], .02, "bahn_gruen", 8)
        for z in (1.0, 1.42):
            q.tube([(e * 1.08, -.40, z), (e * 1.08, .40, z)], .02, "bahn_gruen", 8)
    q.tube([(1.12, 0, .5), (1.75, 0, .10)], .02, "gusseisen", 8)
    q.tube([(1.75, -.18, .10), (1.75, .18, .10)], .018, "gusseisen", 8)
    b.add(q, T)
    wand_T(H, T, -1.15, -.52, 0, 1.15, .52, 1.4)
    r = random.Random(int(x))
    for k, x_ in enumerate((-.75, -.2, .35, .8)):
        for s in range(r.randint(1, 2)):
            m = r.choice(("koffer_blau", "koffer_rot", "koffer_gelb"))
            if s == 0:
                H.viel(f"koffer_{m}", lambda m=m: suitcase(mat=m), T @ at(x_, r.uniform(-.08, .08), .64, HALF + r.uniform(-.1, .1)))
    for k in range(2):
        f = ("stoff_gruen", "stoff_rot")[k]


def kiosk(H, x, y):
    """Kleiner Pavillon auf dem Bahnsteig: Kaffee, Gebäck, Zeitungen; Verkauf nach beiden Längsseiten."""
    b, g = H.z("kiosk"), H.z("kiosk_glas")
    w, d = 4.6, 2.5
    H.wand(x - w / 2, y - d / 2, 0, x + w / 2, y + d / 2, 1.05)
    b.rbox((x, y, .06), (w, d, .12), "granit", .01, 1)
    for ex in (-1, 1):
        for ey in (-1, 1):
            b.rbox((x + ex * (w / 2 - .06), y + ey * (d / 2 - .06), 1.45), (.13, .13, 2.75), "bahn_gruen", .015, 1)
            H.wand(x + ex * (w / 2 - .06) - .07, y + ey * (d / 2 - .06) - .07, 0, x + ex * (w / 2 - .06) + .07, y + ey * (d / 2 - .06) + .07, 2.8)
    for ey in (-1, 1):
        T = at(x, y + ey * (d / 2 - .06), 0, 0 if ey < 0 else math.pi)
        b.add(Netz().rbox((0, 0, .55), (w - .2, .10, .88), "bahn_gruen", .01, 1), T)
        for k in range(5):
            b.add(Netz().rbox((-w / 2 + .5 + k * .9, -.055, .55), (.74, .02, .66), "bahn_gruen", .012, 2), T)
        b.add(Netz().rbox((0, -.08, 1.03), (w - .1, .42, .05), "marmor_theke", .012), T)
        b.add(Netz().rbox((0, -.02, 2.62), (w - .2, .10, .46), "bahn_gruen", .015, 1), T)
        text(b, "Café du Quai", "Lobster", .30, "leuchtweiss", T @ at(0, -.08, 2.53), .01)
        for k in range(14):                                              # Markise
            a = -w / 2 + k * w / 14
            m = "markise_rot" if k % 2 else "markise_a"
            P = [(a, -.10, 2.38), (a + w / 14, -.10, 2.38), (a + w / 14, -.85, 2.12), (a, -.85, 2.12)]
            b.add(Netz().flat(P, m, n=(0, -.3, 1)), T), b.add(Netz().flat([(p, q, z - .006) for p, q, z in P], m, n=(0, .3, -1)), T)
            V = [(a, -.85, 2.12), (a + w / 14, -.85, 2.12), (a + w / 14, -.85, 1.98), (a + w / 28, -.85, 1.94), (a, -.85, 1.98)]
            b.add(Netz().flat(V, m, n=(0, -1, 0)), T), b.add(Netz().flat([(p, q + .006, z) for p, q, z in V], m, n=(0, 1, 0)), T)
    for ex in (-1, 1):
        g.rbox((x + ex * (w / 2 - .06), y, 1.85), (.012, d - .25, 1.5), "glas_klar", .003, 1)
        b.rbox((x + ex * (w / 2 - .06), y, .58), (.10, d - .2, .94), "bahn_gruen", .01, 1)
    b.rbox((x, y, 2.90), (w + .7, d + .7, .10), "bahn_gruen", .03, 2)
    b.loft([[(x - w / 2 - .3, y - d / 2 - .3, 2.95), (x + w / 2 + .3, y - d / 2 - .3, 2.95), (x + w / 2 + .3, y + d / 2 + .3, 2.95), (x - w / 2 - .3, y + d / 2 + .3, 2.95)], [(x - w / 2 + .9, y - .12, 3.6), (x + w / 2 - .9, y - .12, 3.6), (x + w / 2 - .9, y + .12, 3.6), (x - w / 2 + .9, y + .12, 3.6)]], "zink")
    b.rbox((x, y, 2.83), (w - .3, d - .3, .04), "lamelle_holz", .004, 1)
    b.rbox((x, y, 2.80), (w - 1.2, .10, .03), "leucht_linie", .004, 1)
    H.lampe(x, y, 2.7, 1.0, 5, art="rund")
    # Einrichtung
    coffee_machine(b, at(x - 1.4, y, 1.06, 0))
    b.rbox((x - .2, y, .55), (3.4, .62, 1.0), "zug_nussbaum", .01, 1)
    H.ding("CashRegister_01", x + .1, y - .02, 1.05, 180, scale=.75, solid=False)
    for k in range(5):
        H.ding("croissant", x + .75 + (k % 3) * .16, y - .1 + (k // 3) * .14, 1.075, 90 + k * 9, solid=False)
    b.rbox((x + .92, y - .03, 1.06), (.62, .42, .02), "eiche", .006)
    H.ding("strawberry_chocolate_cake", x + 1.3 + .02, y - d / 2 + .06, 1.058, 30, solid=False)
    for k in range(9):
        m = ("dose_rot", "dose_blau", "dose_gelb", "dose_gruen")[k % 4]
        H.viel(m, lambda m=m: can(m), at(x - 1.9 + k * .09, y + d / 2 - .02, 1.057))
    for k in range(7):
        m = ("papier", "karton_rot", "bahn_petrol")[k % 3]
        H.viel(f"heft_{m}", lambda m=m: Netz().rbox((0, 0, .006), (.19, .26, .010), m, .002, 1), at(x + .4 + (k % 4) * .24, y + d / 2 - .03, 1.057 + (k // 4) * .011))
    tafel_steller(H, x + w / 2 + .55, y - .6, 0, HALF, ["Café du Quai", "Espresso  2", "Café au lait  3", "Croissant  1,40", "Sandwich  5"])


def wasserkran(H, x, y, rz):
    """Wasserkran für Dampfloks mit schwenkbarem Ausleger."""
    T = at(x, y, GRUND + .06, rz)
    b = H.z("wasserkran")
    q = Netz()
    q.revolve([(.0005, 0), (.52, 0), (.52, .14), (.36, .20), (.30, .34), (.26, .50), None, (.24, .50), (.21, 3.0), None, (.21, 3.0), (.27, 3.06), (.24, 3.14), (.27, 3.24), (.20, 3.34)], "bahn_gruen", 28, "z")
    q.tube([(.24, 0, 1.1), (.42, 0, 1.1), (.42, 0, 1.25)], .03, "bahn_gruen", 8)
    q.revolve([(.15, -.012), (.17, 0), (.15, .012)], "schalter_rot", 24, "z", (.42, 0, 1.28))
    for a in range(5):
        t = TAU * a / 5
        q.tube([(.42, 0, 1.28), (.42 + .16 * math.cos(t), .16 * math.sin(t), 1.28)], .009, "schalter_rot", 6, False)
    b.add(q, T)
    wand_T(H, T, -.3, -.3, 0, .3, .3, 3.4)
    a = Netz()
    a.revolve([(.22, 0), (.25, .10), (.22, .30), (.16, .36)], "bahn_gruen", 24, "z")
    a.tube([(0, 0, .25), (0, -.10, .55), (0, -.45, .80), (0, -1.0, .88), (0, -2.35, .88), (0, -2.62, .78), (0, -2.70, .55), (0, -2.70, .30)], .125, "bahn_gruen", 16)
    a.tube([(0, -2.70, .32), (0, -2.70, -.35)], [.15, .12], "balg_leder", 14)
    a.tube([(0, 0, .30), (0, 0, 1.5)], .035, "bahn_gruen", 8)
    a.tube([(0, 0, 1.48), (0, -2.3, .98)], .014, "gusseisen", 6)
    a.tube([(0, -2.55, .80), (.35, -2.55, .80), (.35, -2.55, -1.6)], .008, "gusseisen", 6)
    a.revolve([(.03, -1.62), (.05, -1.68), (.03, -1.74)], "messing", 12, "z", (.35, -2.55, 0))
    H.teil("wasserkran", a, T @ at(0, 0, 3.34), art="dreh", grad=88, text="Wasserkran schwenken", griff=[.4, .4, 1.6], griff_z=-2.2)


def ausstattung(H):
    y1, y2, y3 = 23.5, 39.8, 57.6
    # Bahnsteig 1
    for x in (-40, -34, 36, 41, -14.4, 14.4):
        holzbank(H, at(x, 21.05 if abs(x) > 18 else 21.0, 0, math.pi), 2.2, False, 3)
    for x in (-52, -62, 52, 62):
        holzbank(H, at(x, 20.55, 0, math.pi), 2.2, False, 3)
    raucherbereich(H, 0, -68.5, 21.9, 6.0, 3.2)
    for x, l in ((-33.0, 1), (27.5, 1)):
        anzeiger(H, f"s1{'a' if x < 0 else 'b'}", x, 24.0, 1, 0)
    for x in (-46.5, 46.5):
        gleisnummer(H, x, 25.4, 1), abfalltrio(H, x, 20.6, 0, math.pi)
    abfalltrio(H, -5.2, 20.75, 0, math.pi), abfalltrio(H, 37.8 + .8, 20.6, 0, math.pi)
    for x, n in ((7.0 + .8, 10), (-21.6, 11), (47.6 + .7, 12)):
        vending(H, n, x, 20.6, 0, math.pi)
    fahrkartenautomat(H, 10, -16.2, 20.42, math.pi), fahrkartenautomat(H, 11, 16.2, 20.42, math.pi)
    gepaeckwagen(H, -28.5, 22.0, .06), gepaeckwagen(H, 33.0, 21.9, math.pi - .08)
    bahnhofsuhr(H, "s1", 0, 21.35, 4.7, 0, .42, .55)
    for x in (-56, 56):
        namensschild(H, x, 22.4 + 3.0)
    for x in (-24, 24):
        kuebel(H, x + 1.3 * (1 if x > 0 else -1), 20.9, 0, .9)
    # Inselbahnsteige
    for i, (yc, l, r) in enumerate(((y2, 2, 3), (y3, 4, 5))):
        for x in (-26, 25.5, -46, 46, -53.5, 53.5):
            holzbank(H, at(x, yc, 0, 0), 2.4, True, 4)
        for x in (-36.5, 36.5):
            windschutz(H, x, yc)
        for k, x in enumerate((-68, 68)):
            raucherbereich(H, 1 + i * 2 + k, x, yc + .2, 7.0, 3.4)
        for k, x in enumerate((-21.6, -50.0, 21.0, 50.0)):
            anzeiger(H, f"s{i + 2}{'abcd'[k]}", x, yc, l, r)
        for x in (-61.5, 61.5):
            namensschild(H, x, yc)
        for x in (-57.5, 57.5):
            gleisnummer(H, x, yc - 2.6, l), gleisnummer(H, x, yc + 2.6, r)
        for x in (-41.5, 41.5, -23.6 + .2, 28.2 + .2):
            abfalltrio(H, x, yc + (0 if abs(x) > 30 else 0), 0, 0)
        for k, x in enumerate((-30.0, 30.9)):
            vending(H, 20 + i * 4 + k, x, yc - .42, 0, 0), vending(H, 22 + i * 4 + k, x, yc + .42, 0, math.pi)
        for x in (-29.0 + .15, 32.05):
            fahrkartenautomat(H, 20 + i * 2 + (x > 0), x, yc - .27, 0)
        for x in (-43.6, 43.6):
            kuebel(H, x, yc, 0, .9)
        for x in (-63.4, 63.4, -73.0, 73.0):
            bogenlampe(H, x, yc - 1.9, 0, 4.2, 2, HALF)
        bahnhofsuhr(H, f"i{i}a", -19.0, yc, 4.6, HALF, .42, .0), bahnhofsuhr(H, f"i{i}b", 18.4 + .4, yc, 4.6, HALF, .42, .0)
        for x in (-19.0, 18.8):
            H.z("uhren").tube([(x, yc, 0), (x, yc, 4.16)], .06, "bahn_gruen", 14)
            H.z("uhren").revolve([(.0005, 0), (.20, 0), (.20, .04), (.09, .10), (.08, .6), (.06, .64)], "bahn_gruen", 20, "z", (x, yc, 0))
            H.wand(x - .08, yc - .08, 0, x + .08, yc + .08, 4.1)
        trinkbrunnen(H, 1 + i, -47.9, yc + .24, 0)
    for x in (-59.0, -72.8, 59.0, 72.8):
        bogenlampe(H, x, 23.4 + .8, 0, 4.2, 2, HALF)
    gepaeckwagen(H, 24.0, y3 + 2.9, .05)
    wasserkran(H, 79.6, 61.8, math.pi)


if __name__ == "__main__":
    H = Bau("bahnhof_gleise")
    hallendach(H), gerade(H), bruecke(H), ausstattung(H)
    H.fertig(sys.argv[1], "bahnhof_gleise")
