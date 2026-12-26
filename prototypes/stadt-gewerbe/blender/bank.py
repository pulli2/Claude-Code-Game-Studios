"""MERIDIAN Bankhaus. Grundstück 72 x 50 m, Ursprung in der Mitte, Straße bei y = -25. Aufruf: python bank.py <ausgabeordner>

Erdgeschoss begehbar: SB-Foyer mit Geldautomaten, Schalterhalle mit Kassettendecke, Wartebereich, Beratung, Direktion, Besprechung,
Personalküche, WC, Geldbearbeitung und Tresorraum mit runder Panzertür. Darüber zwei Bürogeschosse.
"""
from gewerbekern import *  # noqa: F401,F403

X, Y0, Y1, W = 15.0, -11.0, 11.0, .5                            # Außenmaße, Wandstärke
XI, YI0, YI1 = X - W, Y0 + W, Y1 - W
HH, HS = 6.2, 4.4                                               # Höhe der Halle, Höhe der Seitenräume
XW = 8.0                                                        # Innenwände Halle zu Flügeln (8,0 bis 8,2)
YF, YN = -7.3, 5.2                                              # Glaswand Foyer, Rückwand der Halle (5,2 bis 5,7)
Z1, Z2, TOP = 6.6, 10.2, 13.6                                   # Geschosse, Traufe
B, BM, BH = "wand_bank", "wand_marmor_bank", "wand_bank_hinten"
S = "stein_hell"
VITREN = [-12.4, -10.0, -6.4, -3.6, 3.6, 6.4, 10.0, 12.4]       # Fensterachsen vorn (Mitte = Portal)


# ---- Hülle -------------------------------------------------------------------------------------------------------------------
def huelle(H):
    b, Z = H.z("bau_fassade"), Zimmer()
    FB, FG = "fassade_bank", "fassade_bank_glatt"
    def seite(p0, p1, achsen_u, achsen_o, tueren=(), innen_=None, portal=None):
        L = math.dist(p0, p1)
        lu = [loch(c, 1.5, 1.05, 2.5, .75, laibung=S) for c in achsen_u]
        T = mauer(H, "bau_wand", p0, p1, 0, Z1, W, FB, BM, lu + list(tueren), innen=innen_)
        lo = [loch(c, 1.4, z + .95, h, laibung=S) for z, h, ax in ((Z1, 2.05, [c for c in achsen_o if not portal or abs(c - L / 2) > 9.4]), (Z2, 1.75, achsen_o)) for c in ax]
        mauer(H, "bau_wand", p0, p1, Z1, TOP, W, FG, B, lo)
        for q in lu:
            rahmung(H, T, q["c"], 1.5, 1.05, 2.5, .75, .24, .10)
            fenster(H, T, q["c"], 1.5, 1.05, 2.5, .75, .24, "bahn_gruen", (2, 3))
            g = Netz()                                           # Ziergitter unten
            for k in range(9):
                g.tube([(-.68 + k * .17, 0, 0), (-.68 + k * .17, 0, .82), (-.68 + k * .17, 0, .90)], [.009, .009, .002], "gusseisen", 6)
            for z in (.08, .70):
                g.rbox((0, 0, z), (1.5, .02, .025), "gusseisen", .004, 1)
            H.viel("bau_ziergitter", lambda g=g: g, T @ at(q["c"], .10, 1.06))
        for q in lo:
            H.viel(f"bau_gewaende_{round(q['h'] * 100)}", lambda q=q: rahmen_oben(q["h"]), T @ at(q["c"], 0, q["u"]))
            fenster(H, T, q["c"], 1.4, q["u"], q["h"], 0, .20, "bahn_gruen", (2, 2))
            z = Z1 if q["u"] < Z2 else Z2
            Z.scheibe(T, q["c"] - .66, q["c"] + .66, q["u"] + .04, q["u"] + q["h"] - .04, .30, z + .25, round(q["c"] * 7 + z) % 60 + .5 - (q["c"] / 3.6) % 1, 3.6, "raum_wache")
        return T
    q = lambda x: x + X
    ein = loch(X, 2.8, 0, 2.75, 1.4, True, S)
    T = seite((-X, Y0), (X, Y0), [q(x) for x in VITREN], [q(x) for x in (-12.4, -10.0, -6.9, -3.45, 0, 3.45, 6.9, 10.0, 12.4)], [ein],
              [(0, X - 8.2, B), (X - 8.2, X + 8.2, BM), (X + 8.2, 2 * X, "wand_bank_blau")], True)
    rahmung(H, T, X, 2.8, 0, 2.75, 1.4, .34, .16, bank=False)
    r = lambda y: y - Y0
    seite((X, Y0), (X, Y1), [r(y) for y in (-8.6, -5.8, -2.2, .4)], [r(y) for y in (-8.6, -5.4, -2.2, 1.0, 4.2, 7.4)], [], [(0, 7.1, "wand_bank_blau"), (7.1, 13.2, B), (13.2, 22, BH)])
    seite((-X, Y1), (-X, Y0), [Y1 - y for y in (-8.6, -5.8, -2.2, .4)], [Y1 - y for y in (-8.6, -5.4, -2.2, 1.0, 4.2, 7.4)], [], [(0, 8.8, BH), (8.8, 14.9, B), (14.9, 22, B)])
    hof = loch(X - 12.9, 1.05, 0, 2.15, 0, True, S)
    T = seite((X, Y1), (-X, Y1), [X + 9.6], [X - x for x in (-12.4, -9.0, -5.4, -1.8, 1.8, 5.4, 9.0, 12.4)], [hof], [(0, 9.6, BH), (9.6, 20.4, "wand_beton_bank"), (20.4, 30, BH)])
    drehtuer(H, "hof", at(12.9, Y1, 0, math.pi) @ at(0, .16, 0), 1.05, 2.15, .16, "tresorstahl_dunkel", text="Hoftür")
    # Gesimse rundum
    for p, e in (((-X, Y0), (X, Y0)), ((X, Y0), (X, Y1)), ((X, Y1), (-X, Y1)), ((-X, Y1), (-X, Y0))):
        portal = p[1] == Y0 and e[1] == Y0
        for a, c in ([((-X, Y0), (-1.75, Y0)), ((1.75, Y0), (X, Y0))] if portal else [(p, e)]) if e != (-X, Y1) else [((X, Y1), (13.5, Y1)), ((12.3, Y1), (-X, Y1))]:
            gesims(b, a, c, 0, SOCKEL, "granit", .0)
        gesims(b, p, e, Z1 - .16, GURT, S, .16), gesims(b, p, e, Z2 - .10, [(.05, 0), (.09, .04), (.10, .12), (.06, .16)], S, .1)
        gesims(b, p, e, TOP - .10, KRANZ, S, .66)
        zahnschnitt(H, p, e, TOP + .12, S, .30)
        T = at(*p, 0, math.atan2(e[1] - p[1], e[0] - p[0]))
        L = math.dist(p, e)
        for s in (.45, L - .45):                                 # Eckquader
            for k in range(11):
                w = (.95, .65)[k % 2]
                b.add(Netz().rbox((s + (w / 2 - .45) * (1 if s < 1 else -1), -.035, .72 + .27 + k * .52), (w, .11, .50), S, .02, 2), T)
            pilaster(b, T, s, .72, Z1 + .10, TOP - .12, .10)
        # Balustrade
        n = round(L / 2.5)
        for k in range(n + 1):
            b.add(Netz().rbox((min(max(k * L / n, .28), L - .28), .18, TOP + 1.18), (.56, .56, 1.08), S, .02, 1).rbox((min(max(k * L / n, .28), L - .28), .18, TOP + 1.75), (.66, .66, .10), S, .02, 2), T)
        b.add(Netz().rbox((L / 2, .18, TOP + .74), (L, .44, .20), S, .02, 1).rbox((L / 2, .18, TOP + 1.58), (L, .40, .14), S, .03, 2), T)
        for k in range(n):
            for i in range(6):
                H.viel("bau_baluster", lambda: Netz().revolve([(.0005, 0), (.09, 0), (.09, .06), (.05, .10), (.10, .26), (.085, .36), (.045, .52), (.06, .56), (.08, .58), (.08, .68), (.0005, .68)], S, 14, "z"), T @ at((k + (i + 1.35) / 7.7) * L / n, .18, TOP + .83))
    for x in (-X + .3, X - .3):
        vase(H, x, Y0 + .3, TOP + 1.80)
    d = H.z("bau_dach")
    d.flat([(-X + .1, Y0 + .1, TOP + .55), (X - .1, Y0 + .1, TOP + .55), (X - .1, Y1 - .1, TOP + .55), (-X + .1, Y1 - .1, TOP + .55)], "dach_kies", n=(0, 0, 1))
    H.wand(-X, Y0, TOP - .2, X, Y1, TOP + .55)
    for x0, x1, z in ((-X + .1, -XW - .1, HS + .10), (XW + .1, X - .1, HS + .10), (-X + .1, X - .1, Z1 + .06)):   # Geschossdecken, sonst scheint die Sonne durch
        d.rbox(((x0 + x1) / 2, 0, z), (x1 - x0, 2 * Y1 - .2, .08), "attika_innen", .004, 1)
    for x, y in ((-9, 4), (-4.5, 4), (9, 4)):
        klimageraet(H, at(x, y, TOP + .55))
    d.rbox((3.0, 4.5, TOP + 1.8), (5.0, 4.0, 2.5), "alu_anthrazit", .02, 1), d.rbox((3.0, 4.5, TOP + 3.1), (5.3, 4.3, .14), "alu_hell", .02, 1)
    for x, y, r_ in ((-9.0, Y0, 0), (9.0, Y0, 0), (-X, 6.5, -HALF), (X, 6.5, HALF), (11.4, Y1, math.pi)):
        kamera(H, at(x, y, 5.35 if y == Y0 else 4.4, r_))
    Z.fertig(H)


def rahmen_oben(h):
    q = Netz()
    extrude(q, u_form(0, 1.4, 0, h, 0, .20), -.02, .08, S, None, .015)
    q.rbox((0, -.09, h + .25), (2.0, .24, .10), S, .02, 2).rbox((0, -.09, -.05), (2.0, .26, .10), S, .02, 2)
    return q


def krone(b, T, s, mat="schriftgold", ring=True):
    """Zeichen der Bank: Krone im Ring."""
    P = [(-.30, -.26), (.30, -.26), (.30, .20), (.13, -.02), (0, .28), (-.13, -.02), (-.30, .20)]
    I = [(-.22, -.18), (.22, -.18), (.22, .02), (.11, -.12), (0, .09), (-.11, -.12), (-.22, .02)]
    q = Netz()
    extrude(q, P, 0, .06, mat, None, .012, holes=[I])
    for x, z in ((-.30, .24), (0, .33), (.30, .24)):
        q.revolve([(max(.0005, .05 * math.sin(t)), -.05 * math.cos(t)) for t in np.linspace(0, math.pi, 9)], mat, 16, "z", (x, -.03, z))
    if ring:
        for r, d in ((.56, .035), (.48, .012)):
            q.tube([(r * math.cos(t), -.03, .01 + r * math.sin(t)) for t in np.linspace(0, TAU, 61)], d, mat, 10, False)
    b.add(q, np.asarray(T) @ at(s=s))


def saeule(h=6.6, r=.42):
    """Ionische Säule mit Kanneluren."""
    q = Netz()
    q.rbox((0, 0, .10), (r * 2.7, r * 2.7, .20), S, .02, 1)
    q.revolve([(r * 1.30, .20), (r * 1.36, .26), (r * 1.30, .33), (r * 1.14, .36), (r * 1.10, .42), (r * 1.20, .48), (r * 1.10, .54), (r * 1.02, .57), (r, .62)], S, 48, "z")
    n, zs = 20, [.62, .72, 1.6, 2.6, 3.6, 4.6, 5.4, h - .82, h - .72]
    R = []
    for i, z in enumerate(zs):
        k = r * (1 - .15 * ((z - .62) / (h - 1.3)) ** 1.6)
        t = 0 if i in (0, len(zs) - 1) else .055
        R.append([(( k - (t if j % 4 in (2,) else t * .55 if j % 4 in (1, 3) else 0)) * math.cos(TAU * j / (4 * n)), (k - (t if j % 4 == 2 else t * .55 if j % 4 in (1, 3) else 0)) * math.sin(TAU * j / (4 * n)), z) for j in range(4 * n)])
    q.loft(R, S, False, False)
    k = r * .85
    q.revolve([(k, h - .74), (k + .04, h - .70), (k, h - .66), (k, h - .50), (k + .10, h - .40), (k + .10, h - .30)], S, 48, "z")
    for sy in (-1, 1):                                           # Voluten
        for e in (-1, 1):
            c = (e * (k + .06), sy * (k + .02), h - .40)
            q.tube([(c[0] + e * (.19 - .16 * t) * math.cos(1.57 - t * 9), c[1], c[2] + (.19 - .16 * t) * math.sin(1.57 - t * 9)) for t in np.linspace(0, 1, 30)], [.036 - .016 * t for t in np.linspace(0, 1, 30)], S, 8)
            zylinder(q, (c[0], c[1] - .03 * sy, c[2]), (c[0], c[1] - 2 * sy * k, c[2]), .15, S, 24) if sy > 0 else None
        q.rbox((0, sy * (k + .02), h - .225), (2 * k + .15, .10, .08), S, .02, 2)
    q.rbox((0, 0, h - .06), (r * 2.55, r * 2.55, .12), S, .02, 2)
    return q


def portikus(H):
    b = H.z("bau_fassade")
    yv, h = -14.0, 6.6
    for x in (-7.5, -4.5, -1.75, 1.75, 4.5, 7.5):
        H.viel("bau_saeule", saeule, at(x, yv, 0)), H.wand(x - .45, yv - .45, 0, x + .45, yv + .45, h)
    T0 = at(-X, Y0, 0)
    for x in (-7.9, 7.9):
        pilaster(b, T0, x + X, .8, 0, h, .22)
    # Gebälk
    y0, y1, x1 = yv - .48, Y0, 8.1
    b.rbox((0, (y0 + y1) / 2, h + .28), (2 * x1, y1 - y0, .56), S, .02, 1), b.rbox((0, (y0 + y1) / 2 + .02, h + .84), (2 * x1 - .06, y1 - y0 - .04, .56), "fassade_bank_glatt", .01, 1)
    for p, e in (((-x1, y1), (-x1, y0)), ((-x1, y0), (x1, y0)), ((x1, y0), (x1, y1))):
        gesims(b, p, e, h + .46, [(.03, 0), (.05, .04), (.06, .10)], S, .06), gesims(b, p, e, h + 1.10, [(.05, 0), (.08, .06), (.30, .10), (.33, .22), (.38, .28)], S, .38), zahnschnitt(H, p, e, h + 1.12, S, .26)
    zg, rise, xg = h + 1.38, 2.0, x1 + .36
    extrude(b, [(-xg, zg), (xg, zg), (0, zg + rise)], -(y1 - y0) + .05, -.16, "fassade_bank_glatt", at(0, y0, 0), .01)   # Giebelfeld liegt zurück
    a = math.atan2(rise, xg)
    for e in (-1, 1):
        L = math.hypot(rise, xg) + .12
        M = at(e * xg / 2, 0, zg + rise / 2) @ rot_y(e * a)
        for dy, dz, w, t in ((-.12, .02, .84, .12), (-.20, .13, 1.0, .14), (-.24, .24, 1.08, .08)):
            b.add(Netz().rbox((0, y0 + dy + w / 2 - .1, dz), (L, w, t), S, .02, 1), M)
        b.add(Netz().rbox((0, (y0 + y1) / 2 + .3, .26), (L, y1 - y0 - .5, .06), "alu_anthrazit", .01, 1), M)
    text(b, "MERIDIAN BANKHAUS", "Cinzel", .50, "schriftgold", at(0, y0 + .035, h + .66), .05, space=.07)
    krone(b, at(0, y0 + .20, zg + .80), 1.25)
    for e in (-1, 1):                                            # Lorbeerzweige im Giebel
        P = [np.array([e * (1.15 + 3.4 * t), 0, zg + .34 + .62 * math.sin(t * 2.4) * (1 - .55 * t)]) for t in np.linspace(0, 1, 18)]
        b.tube([tuple(p + np.array([0, y0 + .11, 0])) for p in P], [.035 - .022 * i / 17 for i in range(18)], S, 8)
        for i in range(1, 17):
            for s_ in (-1, 1):
                H.viel("bau_lorbeer", lambda: Netz().loft([[(.15 * u, .035 * w_ * math.cos(t), .055 * w_ * math.sin(t)) for t in np.linspace(0, TAU, 9)[:-1]] for u, w_ in ((0, .3), (.4, 1), (1.1, .9), (1.9, .12))], S), at(P[i][0], y0 + .08, P[i][2]) @ rot_y(-(0 if e > 0 else math.pi) - e * s_ * .75))
    H.wand(-x1, y0, h, x1, y1, h + 1.4)
    # Untersicht mit Laternen, Granitpodest
    b.rbox((0, (y0 + y1) / 2, h - .012), (2 * x1 - 1.1, y1 - y0 - .9, .02), "stuck_halle", .004, 1)
    for x in (-6.0, -3.1, 0, 3.1, 6.0):
        q = Netz()
        for x_, w_ in ((-1.1, .12), (1.1, .12)):
            q.rbox((x_, 0, -.05), (w_, 2.0, .08), S, .02, 1)
        for y_ in (-.95, .95):
            q.rbox((0, y_, -.05), (2.3, .12, .08), S, .02, 1)
        H.viel("bau_kassette_aussen", lambda q=q: q, at(x, -12.5, h - .02))
    for x in (-3.1, 3.1):
        laterne(H, x, -12.5, h - .06), H.lampe(x, -12.5, 5.0, 2.6, 9.0, art="aussen")
    laterne(H, 0, -12.5, h - .06), H.lampe(0, -12.5, 5.0, 2.2, 8.0, art="aussen")
    # Portal: Bronzetür mit Oberlicht
    automatiktuer(H, 0, at(0, Y0 + .24, 0), 2.7, 2.62, "bronze", streifen="messing_matt")
    M = at(0, Y0 + .26, 0)
    L_ = bogen(0, 2.8, 2.75, 0.0, 1.4)[0:]
    extrude(b, [(a, c) for a, c in L_], -.04, .04, "bronze", M, .008, holes=[[(p, q_) for p, q_ in inset(orient(L_), .09)]])
    H.z("glasfront_scheiben").add(Netz().flat([(p, 0, q_) for p, q_ in inset(orient(L_), .08)], "glas_klar", n=(0, -1, 0)), M)
    for k in range(1, 6):
        w = math.pi * k / 6
        b.add(Netz().tube([(.25 * math.cos(w), 0, 2.84 + .25 * math.sin(w)), (1.32 * math.cos(w), 0, 2.80 + 1.32 * math.sin(w))], .018, "bronze", 8), M)
    b.add(Netz().tube([(.25 * math.cos(w), 0, 2.84 + .25 * math.sin(w)) for w in np.linspace(0, math.pi, 15)], .02, "bronze", 8), M)
    for e in (-1, 1):
        tafel(H, at(e * 2.35, Y0, 1.75), "bank_logo", .62, rahmen="messing", zone="bau_schild", dick=.035)
        lampe_wand(H, e * 2.35, Y0, 2.9, 0, .6, 5)


def laterne(H, x, y, decke):
    def netz():
        q = Netz().revolve([(.0005, 0), (.16, 0), (.16, -.03), (.05, -.08), (.0005, -.08)][::-1], "bronze", 24, "z").tube([(0, 0, -.06), (0, 0, -.85)], .012, "bronze", 8)
        for k in range(6):
            a = TAU * k / 6
            c, s = math.cos(a), math.sin(a)
            q.tube([(0, 0, -.84), (.17 * c, .17 * s, -.98), (.21 * c, .21 * s, -1.05), (.15 * c, .15 * s, -1.60), (0, 0, -1.68)], .011, "bronze", 6)
        q.revolve([(.0005, -.92), (.10, -.95), (.23, -1.04), (.23, -1.06), (.19, -1.06)][::-1], "bronze", 6, "z").revolve([(.0005, -1.55), (.11, -1.52), (.16, -1.10), (.0005, -1.08)], "opalglas", 24, "z").revolve([(.0005, -1.74), (.03, -1.70), (.12, -1.62), (.16, -1.58), (.0005, -1.57)], "bronze", 24, "z")
        return q
    H.viel("bau_laterne", netz, at(x, y, decke))


# ---- Innenwände ----------------------------------------------------------------------------------------------------------------
TV = 2.0                                                        # Halbe Breite der Schleuse zum Tresor zwischen den Schaltern
VX = 5.0                                                        # Tresorraum: halbe Breite


def waende(H):
    t_ = lambda c, w=.98: loch(c, w, 0, 2.12, offen=True)
    # Halle nach Westen: Wartebereich offen, Beratung mit Glas; nach Osten: Direktion, Kundenberatung mit Glas
    W1, W2 = -4.0, 2.3                                            # Trennwände der Flügel (Mitte)
    T = innen(H, (-XW - .2, YI0), (-XW - .2, YN), HH, BM, B, [t_(-5.4 - YI0), loch(-.85 - YI0, 4.6, 0, 3.0, .9, True, S), t_(4.1 - YI0)])
    rahmung(H, T, -.85 - YI0, 4.6, 0, 3.0, .9, .26, .06, bank=False), rahmung(H, T, -5.4 - YI0, .98, 0, 2.12, 0, .14, .03, bank=False, stein=False), rahmung(H, T, 4.1 - YI0, .98, 0, 2.12, 0, .14, .03, bank=False, stein=False)
    q = lambda y: YN - y
    T = innen(H, (XW + .2, YN), (XW + .2, YI0), HH, BM, "wand_bank_blau", [t_(q(-5.4)), loch(q(-.85), 4.6, 0, 3.0, .9, True, S), t_(q(4.1))], innen=[(0, q(W2), B), (q(W2), q(W1), B), (q(W1), q(YI0), "wand_bank_blau")])
    rahmung(H, T, q(-.85), 4.6, 0, 3.0, .9, .26, .06, bank=False), rahmung(H, T, q(-5.4), .98, 0, 2.12, 0, .14, .03, bank=False, stein=False), rahmung(H, T, q(4.1), .98, 0, 2.12, 0, .14, .03, bank=False, stein=False)
    drehtuer(H, "beratung", at(-XW - .01, -5.4, 0, HALF), .98, 2.12, .16, "eiche_dunkel", "messing_matt", schild=["Beratung", "Frau Lindner"], text="Beratung", griff="messing")
    drehtuer(H, "personal", at(-XW - .01, 4.1, 0, HALF), .98, 2.12, .16, "eiche_dunkel", "messing_matt", schild=["Personal"], text="Personal", griff="messing")
    drehtuer(H, "direktion", at(XW + .01, -5.4, 0, -HALF), .98, 2.12, .16, "eiche_dunkel", "messing_matt", schild=["Direktion", "H. Falkner"], text="Direktion", griff="messing", links=False)
    drehtuer(H, "geld", at(XW + .01, 4.1, 0, -HALF), .98, 2.12, .16, "tresorstahl_dunkel", "tresorstahl", schild=["Geldbearbeitung", "Kein Zutritt"], text="Geldbearbeitung", links=False)
    # Flügel quer
    for s in (-1, 1):
        a, c = sorted((s * (XW + .2), s * XI))
        m1, m2 = (B, B) if s < 0 else ("wand_bank_blau", B)
        innen(H, (a, W1 - .1), (c, W1 - .1), HS, m1, m2)
        innen(H, (a, W2 - .1), (c, W2 - .1), HS, B, B)
    # Rückwand der Halle mit rundem Tresorportal
    p = lambda x: x + XI
    tr = loch(p(0), 3.3, 0, 3.0, 0, True, "tresorstahl_dunkel")
    mauer(H, "bau_innen", (-XI, YN), (XI, YN), 0, HH, .5, BM, B, [tr], innen=[(0, p(-VX), BH), (p(-VX), p(VX), "wand_beton_bank"), (p(VX), 2 * XI, BH)], enden=(False, False))
    mauer(H, "bau_innen", (-VX - .3, YI1), (-VX - .3, YN + .5), 0, HS, .3, BH, "wand_beton_bank", enden=(False, False)), mauer(H, "bau_innen", (VX + .3, YN + .5), (VX + .3, YI1), 0, HS, .3, BH, "wand_beton_bank", enden=(False, False))
    # Nordwest: Flur, WC, Küche. Nordost: Geldbearbeitung und Hofschleuse
    T = innen(H, (-11.4, YI1), (-11.4, YN + .5), HS, "fliesen_wc", BH, [t_(YI1 - 6.6)], t=.16)
    drehtuer(H, "wc", T @ at(YI1 - 6.6, 0, 0), .98, 2.12, .16, "eiche_dunkel", "messing_matt", schild=["WC"], text="WC", griff="messing")


# ---- Foyer und Halle --------------------------------------------------------------------------------------------------------------
def atm(rahmen=True):
    """Geldautomat, in die Wandverkleidung eingelassen; Bedienseite -y."""
    q = Netz().rbox((0, .24, 1.02), (.92, .52, 2.04), "platte_nacht", .02, 2)
    q.rbox((0, -.045, 1.86), (.86, .05, .30), "messing_matt", .008, 1), aufdruck(q, "atm_kopf", -.41, 1.755, .41, 1.93, -.0712, "schild_licht")
    extrude(q, rechteck(-.40, .82, .40, 1.66), .01, .05, "tresorstahl", None, .008, holes=[rechteck(-.35, 1.13, .10, 1.50)])
    q.add(Netz().rbox((0, .02, 0), (.45, .04, .37), "geraet_schwarz", .004, 1), at(-.125, -.02, 1.315))
    aufdruck(q, "atm_schirm", -.33, 1.155, .08, 1.475, -.0215 - .0005, "schild_licht")
    for i in range(4):                                           # Tasten neben dem Schirm
        for x in (-.375, .125):
            q.rbox((x, -.055, 1.19 + i * .085), (.026, .012, .03), "stahl_gebuerstet", .003, 1)
    q.rbox((.265, -.058, 1.44), (.16, .02, .09), "geraet_schwarz", .006, 1).rbox((.265, -.070, 1.44), (.11, .006, .010), "leucht_gruen_klein", .002, 1)      # Karte
    q.rbox((.265, -.058, 1.30), (.16, .02, .07), "geraet_schwarz", .006, 1).rbox((.265, -.069, 1.30), (.12, .004, .012), "schirm_dunkel", .001, 1)          # Beleg
    q.rbox((.265, -.055, 1.17), (.13, .012, .09), "geraet_grau", .004, 1)
    aufdruck(q, "kamera", .235, 1.135, .295, 1.205, -.0622)
    M = at(0, -.05, .95, 0, -.95)                                  # schräges Pult mit Tastatur
    q.add(Netz().rbox((0, .0, 0), (.80, .30, .05), "stahl_gebuerstet", .012, 2), at(0, -.13, .93, 0, .30))
    for i in range(4):
        for k in range(4):
            q.add(Netz().rbox((-.17 + k * .047, -.075 + i * .044, .030), (.038, .034, .014), ("tresorstahl", "tresorstahl", "tresorstahl", ("taste_rot", "handlauf_gelb", "rettung_gruen", "tresorstahl")[3 - i])[k], .004, 1), at(0, -.13, .93, 0, .30))
    q.rbox((.20, -.06, .765), (.30, .03, .075), "geraet_schwarz", .008, 1).rbox((.20, -.078, .765), (.24, .008, .018), "leucht_gruen_klein", .003, 1)
    for s in (-1, 1):                                            # Sichtschutz
        extrude(q, [(0, .80), (.42, .92), (.42, 1.30), (.14, 1.72), (0, 1.72)], -.012, .012, "glas_dunkel", at(s * .455, 0, 0, -HALF), .003)
    q.rbox((0, -.012, .36), (.80, .02, .60), "tresorstahl_dunkel", .01, 1)
    krone(q, at(0, -.024, .38), .32, "messing_matt")
    return q


def foyer(H):
    zimmerflaeche(H, -8.0, YI0, 8.0, YF, HH - 1.4, "boden_bank_foyer", "stuck_halle", fries=("fries_marmor_nacht", .22, .22), sockel=None)
    b = H.z("foyer")
    # Glaswand zur Halle mit Bronzeprofilen
    glasfront(H, at(0, YF, 0), 16.0, 4.8, 12, (2.65,), "bronze", tuer=(0, 2.66, 2.65))
    automatiktuer(H, 1, at(0, YF + .06, 0), 2.56, 2.5, "bronze", streifen="messing_matt")
    b.rbox((0, YF + .1, 5.5), (16, .24, 1.42), BM, .004, 1), b.rbox((0, YF + .1, 4.86), (16, .32, .16), S, .03, 2)
    text(b, "MERIDIAN", "Cinzel", .62, "schriftgold", at(0, YF + .225, 5.28, math.pi), .04, space=.10)
    # Vier Automaten an den Stirnseiten und Vorderwand
    for i, (x, y, r) in enumerate(((-7.99, -9.55, HALF), (-7.99, -8.25, HALF), (7.99, -9.55, -HALF), (7.99, -8.25, -HALF))):
        T = at(x, y, 0, r) @ at(0, -.52, 0)
        H.viel("atm", atm, T), wand_T(H, T, -.46, -.05, 0, .46, .5, 2.04)
        H.lampe(*(T @ np.array([0, -.5, 3.4, 1]))[:3], .9, 5.0)
    for x, s in ((-7.99, 1), (7.99, -1)):                         # Verkleidung um die Automaten
        T = at(x, -8.9, 0, s * HALF)
        q = Netz()
        q.rbox((0, -.26, 2.16), (2.9, .54, .24), "eiche_dunkel", .01, 1), q.rbox((0, -.26, 2.31), (3.0, .60, .06), "messing_matt", .01, 1)
        for e in (-1.28, 0, 1.28):
            w = .36 if e else .38
            q.rbox((e * 1.0, -.26, 1.02), (w * (1 if e == 0 else .95), .54, 2.04), "eiche_dunkel", .01, 1)
        b.add(q, T)
        text(b, "24 Stunden für Sie da", "Playfair", .17, "schriftgold", T @ at(0, -.545, 2.09), .008, space=.01)
    for x, k in ((-5.0, "p_anlage"), (5.0, "p_haus")):
        tafel(H, at(x, YI0, 1.75, math.pi), k, .86, rahmen="messing_matt", licht=True), H.lampe(x, -9.6, 4.4, .7, 5.0)
    for x in (-2.2, 2.2):                                        # Stehpulte mit Formularen
        q = Netz().rbox((0, 0, .52), (.10, .10, 1.0), "messing_matt", .01, 1).rbox((0, 0, .015), (.44, .36, .03), "messing_matt", .01, 1).rbox((0, 0, 1.06), (.86, .46, .04), "marmor_dunkel", .01, 2)
        for k in range(4):
            q.add(Netz().rbox((0, 0, 0), (.15, .02, .11), ("papier", "zettel_blau", "papier", "zettel_gelb")[k], .001, 1), at(-.30 + k * .17, .12, 1.14, 0, -.3))
        q.rbox((-.22, .13, 1.10), (.75, .05, .05), "eiche_dunkel", .006, 1).tube([(.32, -.05, 1.08), (.36, -.06, 1.13), (.42, -.08, 1.24)], .006, "messing", 8)
        b.add(q, at(x * 1.45, -8.95, 0)), H.wand(x * 1.45 - .42, -9.2, 0, x * 1.45 + .42, -8.7, 1.1)
    b.rbox((0, YI0 + 1.05, .008), (3.0, 1.7, .016), "fussmatte", .004, 1)
    kronleuchter(H, 0, -8.9, HH - 1.4, 1.35, 8, .55, 2.0, 9)
    kuebel_gross(H, -1.95, -10.05, .75), kuebel_gross(H, 1.95, -10.05, .75), papierkorb(H, -6.95, -10.15), papierkorb(H, 6.95, -10.15)
    fluchtschild(H, at(0, YF - .06, 4.15, 0)), fluchtschild(H, at(0, YI0 + .02, 4.42, math.pi))


def halle(H):
    b = H.z("halle")
    boden_halle(H, b)
    H.extra.setdefault("raeume", []).append([-8.0, YF, .02, 8.0, YN, HH + .3, .85])
    # Kassettendecke
    nx, ny = 6, 5
    x0, x1, y0, y1 = -8.0, 8.0, YF + .2, YN
    dx, dy = (x1 - x0) / nx, (y1 - y0) / ny
    c = H.z("bau_decke")
    c.flat([(x0, y0, HH + .30), (x1, y0, HH + .30), (x1, y1, HH + .30), (x0, y1, HH + .30)], "stuck_halle_ton", n=(0, 0, -1))
    for i in range(nx + 1):
        c.rbox((x0 + i * dx, (y0 + y1) / 2, HH + .08), (.46, y1 - y0, .44), "stuck_halle", .03, 2)
    for j in range(ny + 1):
        c.rbox((0, y0 + j * dy, HH + .085), (x1 - x0, .44, .43), "stuck_halle", .03, 2)
    for i in range(nx):
        for j in range(ny):
            M = at(x0 + (i + .5) * dx, y0 + (j + .5) * dy, HH + .30)
            hell = i in (1, 2, 3, 4) and j in (1, 2, 3) and not (i in (2, 3) and j == 2)
            def kassette(hell):
                q = Netz()
                a, e = dx / 2 - .23, dy / 2 - .22
                for k, (u, z) in enumerate(((.0, -.20), (.11, -.10), (.20, -.04))):
                    extrude(q, rechteck(-a + u, -e + u, a - u, e - u), .0, -z, "stuck_gold" if k == 1 else "stuck_halle", at(0, 0, 0, 0, HALF), .012, holes=[rechteck(-a + u + .13, -e + u + .13, a - u - .13, e - u - .13)])
                if hell:
                    q.flat([(-a + .3, -e + .3, -.012), (a - .3, -e + .3, -.012), (a - .3, e - .3, -.012), (-a + .3, e - .3, -.012)], "kassettenlicht", n=(0, 0, -1))
                    for v in (-1, 1):
                        q.rbox((v * .22, 0, -.02), (.03, 2 * e - .6, .03), "messing_matt", .004, 1), q.rbox((0, v * .24, -.02), (2 * a - .6, .03, .03), "messing_matt", .004, 1)
                else:
                    q.revolve([(.0005, -.10), (.05, -.09), (.09, -.05), (.12, -.055), (.16, -.02), (.18, 0)], "stuck_gold", 24, "z")
                    for k in range(8):
                        w = TAU * k / 8
                        q.add(Netz().loft([[(u, .055 * v * math.cos(t), -.03 + .03 * v * math.sin(t)) for t in np.linspace(0, TAU, 9)[:-1]] for u, v in ((.14, .5), (.22, 1), (.32, .85), (.41, .1))], "stuck_gold"), at(0, 0, 0, w))
                return q
            H.viel("bau_kassette_" + ("hell" if hell else "rosette"), lambda hell=hell: kassette(hell), M)
            if hell:
                H.lampe(M[0, 3], M[1, 3], HH + .1, 1.75, 10.0)
    kronleuchter(H, 0, -1.05, HH - .05, 1.7, 12, 1.0, 2.4, 12)
    # Pilaster, Sockel und Gesims an den Seitenwänden
    for s in (-1, 1):
        T = at(-XW, YN, 0, -HALF) if s < 0 else at(XW, YF, 0, HALF)      # Betrachter in der Halle
        L = YN - YF
        T = at(-XW, YF, 0, HALF) if s < 0 else at(XW, YN, 0, -HALF)
        u = (lambda y: y - YF) if s < 0 else (lambda y: YN - y)
        for y in (-6.75, -3.75, 2.05, 3.05, 4.95):
            pil(b, T, u(y), .42, 5.0)
        tue = sorted((u(y) - w, u(y) + w) for y, w in ((-5.4, .66), (-.85, 2.6), (4.1, .66)))
        k = .0
        for a, e in tue + [(L, L)]:
            if a - k > .05:
                p, r_ = (T @ np.array([k, 0, 0, 1]))[:2], (T @ np.array([a, 0, 0, 1]))[:2]
                gesims(b, p, r_, 0, [(.05, 0), (.05, .24), (.02, .30)], "marmor_dunkel"), gesims(b, p, r_, 1.10, [(.02, 0), (.05, .02), (.05, .08), (.02, .10)], "messing_matt")
            k = e
        gesims(b, T[:2, 3], (T @ np.array([L, 0, 0, 1]))[:2], 5.0, [(.08, 0), (.12, .06), (.12, .18), (.26, .26), (.30, .42), (.42, .50), (.44, .62)], "stuck_halle")
        for y, d in ((-5.4, "gemaelde_8" if s < 0 else "gemaelde_10"), (4.1, "gemaelde_15" if s < 0 else "gemaelde_18")):
            p = T @ np.array([u(y), -.005, 3.55, 1])
            bild(H, f"halle_{s + 1}_{round(y)}", d, *p[:3], math.atan2(T[1, 0], T[0, 0]), 1.7, 1.2, "schriftgold", .09)
        for y in (-3.75, 2.05):
            p = T @ np.array([u(y), -.10, 2.6, 1])
            lampe_wand(H, *p[:3], math.atan2(T[1, 0], T[0, 0]), .5, 4.5)
    T = at(-XW, YN, 0)
    for x in (-7.7, -4.95, -2.35, 2.35, 4.95, 7.7):
        pil(b, T, x + XW, .42, 5.0)
    for a, e in ((-8.0, -2.1), (2.1, 8.0)):
        gesims(b, (a, YN), (e, YN), 0, [(.05, 0), (.05, .24), (.02, .30)], "marmor_dunkel"), gesims(b, (a, YN), (e, YN), 1.10, [(.02, 0), (.05, .02), (.05, .08), (.02, .10)], "messing_matt")
    gesims(b, (-XW, YN), (XW, YN), 5.0, [(.08, 0), (.12, .06), (.12, .18), (.26, .26), (.30, .42), (.42, .50), (.44, .62)], "stuck_halle")
    # Uhr über dem Tresor, Kurse und Plakat hinter den Schaltern
    M = at(0, YN - .02, 4.12)
    b.revolve([(.0005, -.10), (.56, -.10), (.62, -.13), (.68, -.10), (.70, 0)], "messing", 56, "y", (0, YN - .02, 4.12))
    b.add(zifferblatt(.52, "rom"), M @ at(0, -.105, 0)), zeiger(H, "halle", M @ at(0, -.11, 0), .52, False)
    tafel(H, at(-3.65, YN, 2.75), "kurse", 1.95, rahmen="messing_matt", licht=True, dick=.05), tafel(H, at(3.65, YN, 2.75), "kurse", 1.95, rahmen="messing_matt", licht=True, dick=.05)
    for x, k in ((-6.35, "p_anlage"), (6.35, "p_haus")):
        tafel(H, at(x, YN, 2.65), k, 1.05, rahmen="messing_matt", licht=True, dick=.05)


def pil(b, T, x, w, h):
    q = Netz().rbox((x, -.05, h / 2), (w, .10, h), S, .01, 1).rbox((x, -.07, .20), (w + .10, .16, .40), "marmor_dunkel", .015, 1)
    for k in range(3):
        q.rbox((x - w / 2 + .09 + k * .12, -.105, h / 2 + .10), (.055, .02, h - 1.3), S, .009, 2)
    q.rbox((x, -.07, h - .33), (w + .06, .14, .05), "schriftgold", .015, 2).rbox((x, -.08, h - .15), (w + .12, .18, .30), S, .03, 2)
    for e in (-1, 1):
        q.revolve([(.0005, -.035), (.05, -.03), (.075, 0), (.05, .02)], "schriftgold", 20, "y", (x + e * (w / 2 - .03), -.17, h - .16))
    b.add(q, T)


def boden_halle(H, b):
    x0, y0, x1, y1 = -8.0, YF, 8.0, YN
    cx, cy, R = 0, -2.7, 2.35
    ring = [(x, y, 0) for x, y in kreis(cx, cy, R, 72)]
    I = rechteck(x0 + .9, y0 + .7, x1 - .9, .15)
    A = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    J = rechteck(x0 + .5, y0 + .3, x1 - .5, .55)
    b.flat([(x, y, 0) for x, y in A], "boden_bank_foyer", [[(x, y, 0) for x, y in J]], n=(0, 0, 1))
    b.flat([(x, y, 0) for x, y in J], "fries_marmor_nacht", [[(x, y, 0) for x, y in I]], n=(0, 0, 1))
    b.flat([(x, y, 0) for x, y in I], "boden_bank", [ring], n=(0, 0, 1))
    b.flat(ring, "fries_marmor_nacht", [[(x, y, 0) for x, y in kreis(cx, cy, R - .16, 72)]], n=(0, 0, 1))
    b.flat([(x, y, 0) for x, y in kreis(cx, cy, R - .16, 72)], "messing_matt", [[(x, y, 0) for x, y in kreis(cx, cy, R - .20, 72)]], n=(0, 0, 1))
    st = [((R - .28 if i % 4 == 0 else R - .75 if i % 2 == 0 else .62) * math.cos(math.pi * i / 8 + HALF) + cx, (R - .28 if i % 4 == 0 else R - .75 if i % 2 == 0 else .62) * math.sin(math.pi * i / 8 + HALF) + cy) for i in range(16)]
    b.flat([(x, y, 0) for x, y in kreis(cx, cy, R - .20, 72)], "boden_bahnhof_hell", [[(x, y, 0) for x, y in st]], n=(0, 0, 1))
    for i in range(16):
        p, q = st[i], st[(i + 1) % 16]
        b.flat([(cx, cy, 0), (*p, 0), (*q, 0)], ("stern_blau", "messing_matt")[i % 2], n=(0, 0, 1))
    H.wand(-X, Y0, -.5, X, Y1, 0)


def schalter(H):
    b = H.z("schalter")
    for s in (-1, 1):
        xa, xb = sorted((s * 2.25, s * 7.55))
        c = (xa + xb) / 2
        L = xb - xa
        T = at(c, 1.15, 0)
        q = Netz()
        q.rbox((0, .10, .06), (L - .08, .60, .12), "marmor_dunkel", .01, 1).rbox((0, .10, .58), (L, .64, .92), "eiche_dunkel", .01, 1)
        n = 6
        for i in range(n):
            w = L / n
            x = -L / 2 + (i + .5) * w
            q.rbox((x, -.235, .60), (w - .10, .03, .74), "wand_marmor_bank", .012, 2)
            for e in (-1, 1):
                q.rbox((x + e * (w / 2 - .055), -.245, .60), (.014, .03, .74), "messing", .004, 1)
            for z in (.235, .965):
                q.rbox((x, -.245, z), (w - .10, .03, .014), "messing", .004, 1)
        q.rbox((0, .04, 1.075), (L + .10, .86, .05), "marmor_dunkel", .015, 2)
        q.rbox((0, .62, .73), (L - .1, .55, .04), "eiche_dunkel", .008, 1)
        b.add(q, T), wand_T(H, T, -L / 2, -.28, 0, L / 2, .85, 1.1)
        # Glas mit Messingrahmen und Zahlteller
        for i, x in enumerate((-L / 4, L / 4)):
            g = Netz()
            for e in (-1, 0, 1):
                g.tube([(e * L / 4 * .98, 0, 1.10), (e * L / 4 * .98, 0, 2.02)], .016, "messing", 12)
            g.tube([(-L / 4, 0, 2.02), (L / 4, 0, 2.02)], .018, "messing", 12), g.tube([(-L / 4, 0, 1.34), (L / 4, 0, 1.34)], .010, "messing", 10)
            for e in (-1, 1):
                H.z("glasfront_scheiben").add(Netz().flat([(e * L / 8 - L / 8 + .02, 0, 1.35), (e * L / 8 + L / 8 - .02, 0, 1.35), (e * L / 8 + L / 8 - .02, 0, 2.0), (e * L / 8 - L / 8 + .02, 0, 2.0)], "glas_klar", n=(0, -1, 0)), T @ at(x, 0, 0))
            b.add(g, T @ at(x, 0, 0))
            wand_T(H, T @ at(x, 0, 0), -L / 4, -.03, 1.1, L / 4, .03, 2.0)
            nr = (0 if s < 0 else 2) + i
            k = Netz().rbox((0, 0, 0), (.46, .06, .30), "messing_matt", .012, 2)
            for r_ in (0, math.pi):
                p = Netz()
                aufdruck(p, "schalter_nr", -.20, -.12, .20, .12, -.0315, "schild_licht", teil_uv("schalter_nr", nr * .25, .0, nr * .25 + .25, 1))
                k.add(p, at(0, 0, 0, r_))
            b.add(k, T @ at(x, 0, 2.22))
            t = Netz().revolve([(.0005, .012), (.11, .012), (.14, .028), (.15, .028), (.145, .0), (.0005, 0)], "messing", 32, "z")
            b.add(t, T @ at(x - .15, -.22, 1.10))
            M = T @ at(x, .60, .75, math.pi)
            bildschirm(H, M @ at(-.38, .06, 0, .25), "mon_akte", .48, .29), tastatur(H, M @ at(-.02, -.10, 0)), telefon(H, M @ at(.62, .06, 0, -.2)), papier(H, M @ at(.32, -.06, 0, .2), 2, nr)
            drehstuhl(H, T @ at(x, 1.32, 0, .1 * (-1) ** i), "stuhl_schwarz", setzen=False)
            for j in range(3):
                H.viel("geldbuendel_50", lambda: buendel("schein_50"), M @ at(.10 + j * .02, .16, .0 + j * .018, .05 * j))
            blume = Netz()
            H.viel("schalter_halter", lambda: Netz().rbox((0, 0, .06), (.12, .07, .12), "messing_matt", .008, 1).rbox((0, -.02, .12), (.10, .012, .16), "papier", .001, 1).rbox((0, .01, .13), (.10, .012, .16), "zettel_blau", .001, 1), T @ at(x + .9, -.26, 1.10))
        # Tür im Tresen zur Mitte
    for e in (-1, 1):                                            # Messingtor zwischen den Schaltern
        q = Netz()
        for x in np.linspace(.04, 1.04, 9):
            q.tube([(x, 0, .12), (x, 0, 1.10)], .010, "messing", 8, False)
        for z in (.12, .30, 1.10):
            q.rbox((.54, 0, z), (1.08, .03, .035), "messing", .008, 2)
        krone(q, at(.54, -.012, .60), .30, "messing", True)
        H.teil(f"tuer_tor_{'l' if e < 0 else 'r'}", q, at(e * 1.12, 1.15, 0, 0 if e < 0 else math.pi), art="dreh", grad=88 if e < 0 else -88, text="Tor", offen=1.0 if e < 0 else 0.0)
        b.rbox((e * 1.18, 1.15, .56), (.10, .10, 1.12), "messing", .012, 2), b.revolve([(.0005, -.07), (.05, -.05), (.07, 0), (.05, .05), (.0005, .07)], "messing", 20, "z", (e * 1.18, 1.15, 1.19)), H.wand(e * 1.18 - .05, 1.1, 0, e * 1.18 + .05, 1.2, 1.2)
        for z in (.12, .30, 1.10):
            b.rbox((e * 1.72, 1.15, z), (1.02, .03, .035), "messing", .008, 2)
        for x in np.linspace(1.30, 2.16, 8):
            b.tube([(e * x, 1.15, .12), (e * x, 1.15, 1.10)], .010, "messing", 8, False)
        H.wand(e * 1.2, 1.1, 0, e * 2.25, 1.2, 1.0)
    # Gurtpfosten für die Schlange
    for s in (-1, 1):
        P = [(s * 3.0, .1), (s * 3.0, -1.5), (s * 5.0, -1.5), (s * 5.0, .1)]
        band(b, P)
        for p in P:
            H.wand(p[0] - .06, p[1] - .06, 0, p[0] + .06, p[1] + .06, 1.0)


def band(b, P):
    """Messingpfosten mit dunkelblauem Samtseil."""
    for x, y in P:
        b.revolve([(.0005, 0), (.17, 0), (.17, .02), (.13, .05), (.03, .08), None, (.03, .08), (.022, .12), (.022, .90), (.035, .93), (.022, .96), (.045, 1.00), (.03, 1.045), (.0005, 1.055)], "messing", 24, "z", (x, y, 0))
    for (xa, ya), (xb, yb) in zip(P, P[1:]):
        b.tube([(xa + (xb - xa) * t, ya + (yb - ya) * t, .92 - .26 * 4 * t * (1 - t)) for t in np.linspace(.015, .985, 15)], .020, "stoff_nacht", 10)


def buendel(key):
    """Geldbündel mit Banderole, liegend."""
    q = Netz().rbox((0, 0, .008), (.142, .074, .016), "papier", .001, 1)
    liegend(q, key, -.0705, -.0365, .0705, .0365, .0163)
    q.rbox((0, 0, .008), (.030, .0752, .0172), "papier" if key == "schein_100" else "zettel_blau", .0008, 1)
    return q


# ---- Tresor -----------------------------------------------------------------------------------------------------------------------
def barren():
    a, c, h = .125, .038, .040
    P = lambda k, z: [(x * a * k, y * (c - (1 - k) * .10), z) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    q = Netz().loft([P(1, 0), P(1, .003), P(.93, h - .003), P(.915, h)], "goldbarren")
    q.rbox((0, 0, h + .0002), (.12, .034, .0012), "goldbarren", .0004, 1)
    return q


def tresor(H):
    x0, x1, y0, y1, h = -VX, VX, YN + .5, YI1, 3.1
    zimmerflaeche(H, x0, y0, x1, y1, h, "boden_tresor", "wand_beton_bank", [(-3.2, 8.1), (0, 7.3), (3.2, 8.1), (0, 9.4)], None, e=1.35, r=6.5)
    b = H.z("tresor")
    # Rundes Portal: Stahlplatte mit kreisrunder Öffnung, Ring, Nieten
    cz, R = 1.28, 1.25
    T = at(0, YN, 0)
    k = [(R * math.cos(t), cz + R * math.sin(t)) for t in np.linspace(0, TAU, 73)[:-1]]
    extrude(b, rechteck(-1.80, 0, 1.80, 3.05), -.52, .06, "tresorstahl_dunkel", T, .015, holes=[k])
    for r0, r1, d, m in ((R - .004, R + .10, .10, "tresorstahl"), (R + .16, R + .22, .085, "messing")):
        b.revolve([(r0, .05), (r0, -d), (r0 + .02, -d - .02), (r1 - .02, -d - .02), (r1, -d), (r1, .05)], m, 96, "y", (0, YN, cz))
        b.revolve([(r0, -.05), (r0, d), (r0 + .02, d + .02), (r1 - .02, d + .02), (r1, d), (r1, -.05)][::-1], m, 96, "y", (0, YN + .5, cz)) if m == "tresorstahl" else None
    for i in range(28):
        t = TAU * i / 28
        p = (1.62 * math.cos(t), 1.50 + 1.40 * math.sin(t))
        if p[1] > .5 or abs(p[0]) > .9:                             # unten liegt die Rampe
            H.viel("tresorniete", lambda: Netz().revolve([(.0005, -.030), (.018, -.028), (.030, -.012), (.034, 0)], "messing", 16, "y"), T @ at(p[0], -.06, p[1]))
    b.rbox((0, YN + .25, .07), (1.06, .60, .14), "riffelblech", .01, 1)
    for y, s in ((YN - .05, -1), (YN + .55, 1)):
        b.raw([(-.53, y, .14), (.53, y, .14), (.53, y + s * .55, .004), (-.53, y + s * .55, .004)], [(0, s * .25, .97)] * 4, [(0, 0), (1.06, 0), (1.06, .55), (0, .55)], [(0, 1, 2), (0, 2, 3)] if s < 0 else [(0, 2, 1), (0, 3, 2)], "riffelblech")
        merke(H, "rampen", p=(0, y + s * .55, 0), q=(0, y, .14), b=1.7)
    H.wand(-.9, YN - .05, 0, .9, YN + .55, .14), H.wand(-1.8, YN - .06, 0, -1.0, YN + .52, 3.05), H.wand(1.0, YN - .06, 0, 1.8, YN + .52, 3.05), H.wand(-1.8, YN - .06, 2.45, 1.8, YN + .52, 3.05)
    # Tür: Scheibe mit Konus, Speichenrad, Riegelkranz; Angel links
    q = Netz()
    c = (1.46, 0, cz)
    q.revolve([(.0005, -.30), (.50, -.30), (.54, -.26), (.58, -.24), (1.08, -.24), (1.14, -.20), (1.30, -.18), (1.32, -.16), (1.32, -.11), (1.225, -.10), None, (1.225, -.10), (1.19, .12), (1.16, .14), (1.16, .22), (.0005, .22)], "tresorstahl", 96, "y", c)
    for r_, z in ((1.24, -.186), (.80, -.246), (.52, -.306)):
        q.tube([(c[0] + r_ * math.cos(t), z, c[2] + r_ * math.sin(t)) for t in np.linspace(0, TAU, 73)], .013, "messing", 8, False)
    for i in range(24):                                         # Riegel innen, Schrauben außen
        t = TAU * (i + .5) / 24
        d = np.array([math.cos(t), 0, math.sin(t)])
        zylinder(q, tuple(np.array(c) + d * .96 + [0, .17, 0]), tuple(np.array(c) + d * 1.20 + [0, .17, 0]), .036, "messing", 16)
        q.revolve([(.0005, -.268), (.020, -.266), (.026, -.24)], "messing", 6, "y", (c[0] + 1.0 * d[0], 0, c[2] + 1.0 * d[2]))
    q.revolve([(.0005, .24), (.30, .24), (.34, .22)][::-1], "messing", 40, "y", c)
    for i in range(6):                                          # Gestänge auf der Innenseite
        t = TAU * i / 6
        zylinder(q, (c[0] + .3 * math.cos(t), .245, c[2] + .3 * math.sin(t)), (c[0] + .95 * math.cos(t), .245, c[2] + .95 * math.sin(t)), .022, "tresorstahl_dunkel", 12)
    for i in range(5):                                          # Speichenrad
        t = TAU * i / 5 + HALF
        P = lambda r_, y: (c[0] + r_ * math.cos(t), y, c[2] + r_ * math.sin(t))
        q.tube([P(.0, -.42), P(.20, -.43), P(.40, -.43)], .018, "messing", 12), q.revolve([(max(.0005, .036 * math.sin(a)), -.036 * math.cos(a)) for a in np.linspace(0, math.pi, 9)], "messing", 16, "z", P(.42, -.43))
    q.tube([(c[0] + .30 * math.cos(t), -.43, c[2] + .30 * math.sin(t)) for t in np.linspace(0, TAU, 49)], .018, "messing", 12, False)
    q.revolve([(.0005, -.47), (.06, -.46), (.075, -.42), (.06, -.38), (.05, -.30)], "messing", 32, "y", c)
    for x in (-.62, .62):                                        # Zahlenschlösser
        q.revolve([(.0005, -.31), (.07, -.31), (.085, -.28), (.10, -.27), (.10, -.23)], "messing", 32, "y", (c[0] + x * .62 / .62 * 1.0, 0, c[2] + .42))
        q.revolve([(.0005, -.335), (.03, -.335), (.032, -.31)], "geraet_schwarz", 24, "y", (c[0] + x, 0, c[2] + .42))
    q.rbox((c[0], -.248, c[2] - .66), (.50, .012, .19), "messing", .006, 1), aufdruck(q, "tresor_schild", c[0] - .23, c[2] - .745, c[0] + .23, c[2] - .575, -.2552)
    for z in (cz - .72, cz + .72):                               # Angeln
        zylinder(q, (0, -.10, z - .22), (0, -.10, z + .22), .075, "tresorstahl_dunkel", 24), q.rbox((.30, -.17, z), (.60, .12, .28), "tresorstahl_dunkel", .03, 2)
        b.rbox((-1.50, YN - .06, z), (.22, .16, .30), "tresorstahl_dunkel", .02, 2)
    H.teil("tuer_tresor", q, at(-1.46, YN - .10, 0), art="dreh", grad=-104, text="Tresortür", offen=1.0)
    H.wand(-1.72, YN - 2.8, 0, -1.40, YN - .3, 2.6)
    # Schließfachwände
    def faecher():
        q = Netz().rbox((0, .10, 1.10), (1.22, .20, 2.20), "tresorstahl_dunkel", .006, 1)
        hs = [.105] * 8 + [.16] * 5 + [.24] * 2
        z = .05
        r = random.Random(4)
        nr = 0
        for h_ in hs:
            n = 4 if h_ < .12 else 3 if h_ < .2 else 2
            for i in range(n):
                w = 1.18 / n
                x = -.59 + (i + .5) * w
                q.rbox((x, -.008, z + h_ / 2), (w - .012, .018, h_ - .012), "tresorstahl", .003, 1)
                q.revolve([(.0005, -.027), (.010, -.026), (.012, -.016)], "messing", 10, "y", (x + w * .28, 0, z + h_ / 2)), q.revolve([(.0005, -.027), (.010, -.026), (.012, -.016)], "messing", 10, "y", (x + w * .38, 0, z + h_ / 2))
                q.rbox((x - w * .22, -.018, z + h_ / 2), (.055, .003, .024), "messing", .001, 1)
                nr += 1
            z += h_
        q.rbox((0, .08, 2.23), (1.24, .26, .07), "tresorstahl", .01, 1)
        return q
    def reihe(T, n):
        for i in range(n):
            H.viel("schliessfaecher", faecher, T @ at((i - (n - 1) / 2) * 1.23, 0, 0))
        wand_T(H, T, -n * .615, -.03, 0, n * .615, .2, 2.3)
    reihe(at(x0 + .20, (y0 + y1) / 2 + .1, 0, HALF), 3), reihe(at(x1 - .20, (y0 + y1) / 2 + .1, 0, -HALF), 3)
    for x in (-3.55, 3.55):
        reihe(at(x, y1 - .20, 0), 2)
    q = Netz()                                                   # Offenes Fach mit Kassette
    # Goldregal an der Rückwand
    g = Netz()
    for z in (.10, .62, 1.14, 1.66):
        g.rbox((0, -.24, z), (4.3, .50, .05), "tresorstahl", .006, 1)
    for x in (-2.12, -.71, .71, 2.12):
        for y in (-.03, -.45):
            g.rbox((x, y, 1.0), (.05, .05, 2.0), "tresorstahl_dunkel", .006, 1)
    b.add(g, at(0, y1, 0)), H.wand(-2.2, y1 - .5, 0, 2.2, y1, 2.0)
    r = random.Random(3)
    for z in (.125, .645, 1.165):
        for f in range(3):
            xm = -1.415 + f * 1.415
            if (z > 1 and f == 1) or (z < .2 and f != 1):       # Geld statt Gold
                for i in range(6):
                    for j in range(2):
                        for l in range(r.randint(5, 10)):
                            key = "schein_100" if (i + f) % 2 else "schein_50"
                            H.viel("geldbuendel_" + key[7:], lambda key=key: buendel(key), at(xm - .46 + i * .185, y1 - .14 - j * .17, z + l * .0175, HALF + r.uniform(-.04, .04)))
            else:
                n = 4
                for l in range(n):
                    for i in range(4 - (l == n - 1)):
                        for j in range(4 - (l == n - 1)):
                            H.viel("goldbarren", barren, at(xm - .42 + i * .28 + (.14 if l == n - 1 else 0), y1 - .11 - j * .085, z + l * .0405))
    # Palette mit Gold in der Mitte
    P = Netz()
    for x in (-.42, 0, .42):
        P.rbox((x, 0, .05), (.10, .80, .10), "eiche", .006, 1)
    for i in range(7):
        P.rbox((0, -.36 + i * .12, .115), (1.0, .10, .03), "eiche", .004, 1)
    b.add(P, at(-1.9, 7.5, 0, .12)), H.wand(-2.45, 7.0, 0, -1.35, 8.0, .75)
    for l in range(9):
        n, m, dr = (3, 8, 0) if l % 2 == 0 else (3, 8, HALF)
        for i in range(n):
            for j in range(m):
                if l == 8 and (i + j) % 3 == 0:
                    continue
                u, v_ = (i - 1) * .262, (j - 3.5) * .086
                M = at(-1.9, 7.5, .131 + l * .0405, .12) @ at(0, 0, 0, dr) @ at(u, v_, 0)
                H.viel("goldbarren", barren, M)
    # Tisch mit geöffnetem Schließfach
    besprechungstisch(H, at(1.9, 7.5, 0), 1.5, .85, "eiche_dunkel"), schalenstuhl(H, at(1.9, 8.2, 0, 0), "leder_nacht")
    q = Netz()
    extrude(q, rechteck(-.15, -.25, .15, .25), 0, .10, "tresorstahl", at(0, 0, 0, 0, -HALF), .004, holes=[rechteck(-.142, -.242, .142, .242)]), q.rbox((0, 0, .004), (.29, .49, .006), "stoff_nacht", .001, 1)
    b.add(q, at(1.75, 7.5, .746, .25))
    b.add(Netz().tube([(.05 * math.cos(t) * (1 + .2 * math.sin(3 * t)), .06 * math.sin(t), .012 + .004 * math.sin(5 * t)) for t in np.linspace(0, TAU, 40)], .006, "goldbarren", 8, False), at(1.76, 7.42, .752)), H.viel("goldbarren", barren, at(1.70, 7.62, .754, .4)), H.viel("goldbarren", barren, at(2.35, 7.35, .745, .7))
    papier(H, at(2.25, 7.6, .746, .3), 3, 4), H.ding("desk_lamp_arm_01", 2.45, 7.75, .746, 30, solid=False)
    # Geldwagen
    q = Netz()
    for z in (.18, .55, .92):
        q.rbox((0, 0, z), (.80, .50, .03), "tresorstahl", .006, 1)
    for x in (-.38, .38):
        for y in (-.23, .23):
            q.tube([(x, y, .10), (x, y, 1.0)], .014, "stahl_gebuerstet", 10), q.revolve([(.0005, -.02), (.05, -.02), (.05, .02), (.0005, .02)], "gummi", 20, "x", (x, y, .05))
    q.tube([(.40, -.23, 1.0), (.50, -.23, 1.04), (.50, .23, 1.04), (.40, .23, 1.0)], .014, "stahl_gebuerstet", 10)
    b.add(q, at(3.4, 6.5, 0, .5)), H.wand(3.0, 6.1, 0, 3.9, 6.9, 1.0)
    for i, (x, y) in enumerate(((-.2, -.1), (.0, -.1), (.2, -.1), (-.2, .1), (.05, .12))):
        for l in range(3 + i % 3):
            H.viel("geldbuendel_" + ("50", "100")[i % 2], lambda i=i: buendel(("schein_50", "schein_100")[i % 2]), at(3.4, 6.5, .935 + l * .0175, .5) @ at(x, y, 0, HALF))
    for i, x in enumerate((-.22, .15)):
        b.add(geldsack(), at(3.4, 6.5, .565, .5) @ at(x, 0, 0, i * 1.0))
    b.add(geldsack(), at(4.3, 6.2, 0, .3)), b.add(geldsack(), at(4.0, 5.95 + .1, 0, 1.3))
    kamera(H, at(x0 + .2, y0, 2.75, math.pi * .999)), tafel(H, at(3.2, y0, 2.0, math.pi), "kamera", .30, rahmen="tresorstahl")


def geldsack():
    q = Netz()
    n = 24
    R = lambda r, z, k=0: [(r * (1 + k * .06 * math.cos(9 * t)) * math.cos(t), r * .85 * (1 + k * .06 * math.cos(9 * t + 1)) * math.sin(t), z) for t in np.linspace(0, TAU, n + 1)[:-1]]
    q.loft([R(.10, 0), R(.155, .02), R(.17, .10, .4), R(.155, .20, .8), R(.10, .27, 1.4), R(.045, .30, 2), R(.05, .32, 2), R(.085, .37, 2.4)], "stoff_beige")
    q.tube([(.048 * math.cos(t), .042 * math.sin(t), .305) for t in np.linspace(0, TAU, 20)], .007, "leder_braun", 8, False)
    return q


# ---- Nebenräume --------------------------------------------------------------------------------------------------------------------
def ledersofa(w=1.9, m="leder_cognac"):
    """Sofa im Klubstil, Blick nach -y."""
    q = Netz().rbox((0, .02, .24), (w - .10, .74, .16), m, .04, 3)
    n = max(1, round((w - .4) / .62))
    for i in range(n):
        x = -(w - .44) / 2 + (i + .5) * (w - .44) / n
        q.rbox((x, -.05, .385), ((w - .44) / n - .012, .66, .15), m, .055, 4), q.add(Netz().rbox((0, 0, 0), ((w - .44) / n - .012, .15, .42), m, .06, 4), at(x, .30, .62, 0, -.16))
        for a in (-.15, .15):
            for z in (-.08, .08):
                q.add(Netz().revolve([(.0005, -.004), (.012, 0)], m, 10, "y"), at(x + a, .30, .62, 0, -.16) @ at(0, -.077, z))
    q.rbox((0, .39, .52), (w - .06, .13, .66), m, .05, 4)
    for e in (-1, 1):
        q.rbox((e * (w / 2 - .11), .02, .40), (.20, .82, .42), m, .08, 5)
        for y in (-.30, .34):
            q.revolve([(.0005, 0), (.022, 0), (.032, .15), (.0005, .15)], "eiche_dunkel", 14, "z", (e * (w / 2 - .12), y, .005))
    return q


def sofa(H, T, w=1.9, m="leder_cognac"):
    H.viel(f"sofa_{round(w * 10)}_{m}", lambda: ledersofa(w, m), T), wand_T(H, T, -w / 2, -.38, 0, w / 2, .46, .85)
    for k in range(max(1, round((w - .4) / .62))):
        n = max(1, round((w - .4) / .62))
        sitz(H, T, (k - (n - 1) / 2) * .62, -.05, .47)


def fluegelraum(H, x0, y0, x1, y1, bo, fries, licht, e=1.1, dunkel=False):
    zimmerflaeche(H, x0, y0, x1, y1, HS, bo, "stuck_halle", [], None, e=e, fries=fries)
    b = H.z("fluegel")
    for p, q in (((x0, y1), (x1, y1)), ((x1, y1), (x1, y0)), ((x1, y0), (x0, y0)), ((x0, y0), (x0, y1))):    # Deckenleiste
        gesims(b, p, q, HS - .26, [(.02, 0), (.05, .05), (.09, .10), (.16, .16), (.18, .25)], "stuck_halle")
    H.extra["raeume"][-1][6] = .55
    for x, y in licht:
        kugelleuchte(H, x, y, HS, 1.0, 2.0, 8.0, 1.25)


def beratung(H):
    x0, x1 = -XI, -XW - .2
    fluegelraum(H, x0, YI0, x1, -4.1, "teppich_bank", ("parkett_fisch", .0, .55), [(-11.4, -7.3)])
    b = H.z("fluegel")
    for p, q in (((x1, YI0), (x1, -6.1)), ((x1, -4.7), (x1, -4.1)), ((x1, -4.1), (x0, -4.1))):                    # Täfelung ohne Fensterseiten
        taefer(b, p, q, 1.2)
    T = at(-11.6, -7.0, 0, -HALF)
    schreibtisch(H, T, 1.9, .9, platte="eiche_dunkel"), bildschirm(H, T @ at(.5, .1, .741, -.3), "mon_akte", .56, .33), tastatur(H, T @ at(.25, -.2, .741, -.1)), telefon(H, T @ at(-.75, -.1, .741, .2)), papier(H, T @ at(-.2, .15, .741, .1), 3, 2)
    drehstuhl(H, T @ at(.05, -.85, 0, math.pi), "stuhl_schwarz")
    for u in (-.5, .5):
        H.viel("kl_sessel_leder_cognac", lambda: sessel("leder_cognac"), T @ at(u, 1.15, 0, .15 * u)), wand_T(H, T @ at(u, 1.15, 0), -.34, -.34, 0, .34, .36, .7), sitz(H, T @ at(u, 1.15, 0, .15 * u), 0, 0, .44)
    for i, x in enumerate((-13.6, -12.5)):
        regal(H, at(x, -4.1, 0) @ at(0, -.38 - .05, 0), 1.05, 2.1, seed=31 + i, mat="eiche_dunkel")
    kuebel_gross(H, -8.75, -10.0, .85)
    tafel(H, at(x1, -7.3, 2.2, -HALF), "p_haus", .85, rahmen="messing_matt"), bild(H, "ber", "gemaelde_7", -10.4, -4.1 - .005, 2.35, 0, 1.5, 1.05, "schriftgold", .08)
    H.ding("desk_lamp_arm_01", -11.35, -7.75, .741, 20, solid=False)


def direktion(H):
    x0, x1 = XW + .2, XI
    fluegelraum(H, x0, YI0, x1, -4.1, "parkett_fisch", None, [(11.4, -7.3)])
    b = H.z("fluegel")
    for p, q in (((x0, -4.1), (x0, -4.7)), ((x0, -6.1), (x0, YI0)), ((x1, -4.1), (x0, -4.1))):
        taefer(b, q, p, 1.3)
    teppich(H, 9.4, -9.6, 13.4, -5.4, "teppich_bank", "fries_nacht")
    T = at(12.2, -7.4, 0, HALF)
    q = Netz().rbox((0, 0, .755), (2.2, 1.0, .05), "eiche_dunkel", .015, 2).rbox((0, -.02, .783), (1.2, .60, .006), "leder_nacht", .002, 1)
    for e in (-1, 1):
        q.rbox((e * .78, 0, .37), (.52, .88, .72), "eiche_dunkel", .01, 1)
        for k in range(3):
            q.rbox((e * .78, -.448, .16 + k * .225), (.46, .02, .20), "eiche_dunkel", .008, 2).tube([(e * .78 - .06, -.46, .17 + k * .225), (e * .78 - .05, -.49, .16 + k * .225), (e * .78 + .05, -.49, .16 + k * .225), (e * .78 + .06, -.46, .17 + k * .225)], .006, "messing", 8)
    q.rbox((0, .40, .42), (1.1, .03, .60), "eiche_dunkel", .006, 1)
    b.add(q, T), wand_T(H, T, -1.1, -.5, 0, 1.1, .5, .78)
    bildschirm(H, T @ at(-.65, .05, .781, .3), "mon_karte", .6, .34), telefon(H, T @ at(.75, -.05, .781, -.2)), papier(H, T @ at(.1, -.1, .787, .1), 2, 9), H.ding("desk_lamp_arm_01", *(T @ np.array([.9, .3, .781, 1]))[:3], 220, solid=False)
    b.add(Netz().rbox((0, 0, .02), (.24, .08, .04), "messing", .006, 1).rbox((0, -.03, .05), (.22, .01, .05), "messing", .003, 1), T @ at(.1, .38, .781, math.pi))
    drehstuhl(H, T @ at(.05, -.9, 0, math.pi + .15), "stuhl_schwarz")
    for u in (-.55, .55):
        H.viel("kl_sessel_leder_nacht", lambda: sessel("leder_nacht"), T @ at(u, 1.2, 0, .12 * u)), wand_T(H, T @ at(u, 1.2, 0), -.34, -.34, 0, .34, .36, .7), sitz(H, T @ at(u, 1.2, 0, .12 * u), 0, 0, .44)
    bild(H, "direktor", "gemaelde_16", 11.4, -4.1 - .005, 2.5, 0, 2.0, 1.4, "schriftgold", .10)
    q = Netz().rbox((0, -.24, .42), (2.4, .44, .80), "eiche_dunkel", .01, 1).rbox((0, -.24, .835), (2.5, .50, .03), "marmor_dunkel", .008, 1)
    for i in range(4):
        q.rbox((-.9 + i * .6, -.466, .42), (.56, .02, .70), "eiche_dunkel", .01, 2).rbox((-.9 + i * .6 + (.2 if i % 2 == 0 else -.2), -.485, .50), (.014, .02, .12), "messing", .004, 1)
    b.add(q, at(11.4, -4.1 - .06, 0)), H.wand(10.2, -4.65, 0, 12.6, -4.1, .85)
    for i, x in enumerate((10.5, 12.2)):
        b.revolve([(.0005, 0), (.07, 0), (.07, .03), (.05, .035), (.05, .06), (.014, .07), (.012, .13), (.05, .17), (.08, .24), (.09, .32), (.085, .32), (.07, .24), (.0005, .19)], "schriftgold", 28, "z", (x, -4.4, .85))
    H.ding("tea_set_01", 11.3, -4.4, .85, 180, solid=False)
    kuebel_gross(H, 8.8, -9.95, .9)
    globus(H, 13.75, -4.9)


def globus(H, x, y):
    b = H.z("fluegel")
    b.revolve([(.0005, 0), (.20, 0), (.20, .03), (.05, .07), (.03, .10), (.035, .40), (.06, .46), (.03, .50), (.0005, .50)], "eiche_dunkel", 28, "z", (x, y, 0))
    b.tube([(x + .30 * math.sin(t), y, .84 - .30 * math.cos(t)) for t in np.linspace(.35, math.pi + .35, 25)], .012, "messing", 8)
    b.revolve([(max(.0005, .26 * math.sin(t)), -.26 * math.cos(t)) for t in np.linspace(0, math.pi, 21)], "leder_cognac", 36, "z", (x, y, .84)), b.revolve([(.262, -.006), (.268, 0), (.262, .006)], "messing", 36, "z", (x, y, .84))
    H.wand(x - .2, y - .2, 0, x + .2, y + .2, 1.1)


def warten(H):
    x0, x1 = -XI, -XW - .2
    fluegelraum(H, x0, -3.9, x1, 2.2, "boden_bank_foyer", ("fries_marmor_nacht", .25, .18), [(-11.4, -.85)])
    b = H.z("fluegel")
    teppich(H, -13.3, -2.6, -9.6, .9, "teppich_bank", "messing_matt")
    sofa(H, at(-13.6, -.85, 0, HALF), 2.4), sofa(H, at(-11.4, 1.55, 0), 1.75), sofa(H, at(-11.4, -3.25, 0, math.pi), 1.75)
    H.ding("modern_coffee_table_02", -11.6, -.85, .012, 90), zeitschriften(H, at(-11.6, -.6, .47, .4), 4, 4), H.ding("blume:anthurium_botany_01", -11.65, -1.15, .47, 0)
    kuebel_gross(H, -13.9, 1.65, .9), kuebel_gross(H, -13.9, -3.35, .9)
    # Kaffeestation
    q = Netz().rbox((0, -.24, .44), (1.1, .46, .86), "eiche_dunkel", .01, 1).rbox((0, -.24, .885), (1.16, .52, .03), "marmor_dunkel", .008, 1)
    for e in (-1, 1):
        q.rbox((e * .27, -.476, .45), (.50, .02, .74), "eiche_dunkel", .01, 2).rbox((e * .05, -.495, .52), (.014, .02, .12), "messing", .004, 1)
    b.add(q, at(-9.1, 2.2, 0)), H.wand(-9.7, 1.7, 0, -8.5, 2.2, .9)
    H.viel("kl_espresso", espressomaschine, at(-9.3, 1.95, .90)), [becher(H, at(-8.80 + (i % 2) * .1, 1.90 + (i // 2) * .1, .90, i), "becher_weiss") for i in range(4)]
    tafel(H, at(-12.9, 2.2, 2.5), "p_anlage", .85, rahmen="messing_matt"), bild(H, "warten", "gemaelde_10", -11.2, -3.9 + .005, 2.6, math.pi, 1.7, 1.2, "schriftgold", .09)


def kundenberatung(H):
    x0, x1 = XW + .2, XI
    fluegelraum(H, x0, -3.9, x1, 2.2, "teppich_bank", ("fries_marmor_nacht", .0, .35), [(11.4, -.85)])
    b = H.z("fluegel")
    for i, y in enumerate((-2.35, .75)):
        T = at(12.2, y, 0, HALF)
        schreibtisch(H, T, 1.7, .8, platte="eiche_dunkel"), bildschirm(H, T @ at(-.45, .1, .741, .3), "mon_akte", .55, .33), tastatur(H, T @ at(-.1, -.18, .741)), telefon(H, T @ at(.6, .05, .741, -.2)), papier(H, T @ at(.25, .1, .741, .2), 2, i)
        drehstuhl(H, T @ at(0, -.8, 0, math.pi), "stuhl_schwarz")
        for u in (-.38, .38):
            schalenstuhl(H, T @ at(u, .95, 0, .2 * u), "leder_nacht")
        q = Netz()
        for z in (.78, 1.55):
            q.tube([(-1.45, 0, z), (1.45, 0, z)], .012, "messing", 8)
        b.rbox((11.3, -.80, .75), (2.5, .05, 1.5), "eiche_dunkel", .01, 1) if i == 0 else None
    b.rbox((11.3, -.80, 1.53), (2.56, .08, .05), "messing_matt", .01, 1), H.wand(10.0, -.84, 0, 12.6, -.76, 1.5)
    kuebel_gross(H, 13.9, -3.35, .85), kuebel_gross(H, 8.8, 1.6, .85)
    bild(H, "kb", "gemaelde_15", 11.4, -3.9 + .005, 2.6, math.pi, 1.7, 1.2, "schriftgold", .09), tafel(H, at(11.6, 2.2, 2.4), "p_haus", .9, rahmen="messing_matt")


def personal(H):
    """Flur hinter der Personaltür (Südwest hinter der Halle), Küche, WC."""
    x0, x1 = -XI, -XW - .2
    fluegelraum(H, x0, 2.4, x1, YN, "parkett_fisch", None, [(-11.4, 3.8)])
    b = H.z("fluegel")
    spind(H, at(-13.3, 2.4 + .02, 0, math.pi), 5, 3, "spind_blau"), spind(H, at(-11.6, 2.4 + .02, 0, math.pi), 4, 4, "spind_blau")
    aushang(H, at(-10.0, 2.4, 1.65, math.pi), 1.2, .9, 21), drucker(H, at(-13.9, YN - .01, 0)), garderobe(H, at(-9.4, YN, 1.72, 0), 4, (0, 2, 3))
    # Küche hinter der Rückwand: Durchgang
    zimmerflaeche(H, -11.24, YN + .5, -VX - .3, YI1, 3.2, "boden_kueche", licht=[(-9.6, 7.2), (-6.8, 7.2), (-8.2, 9.2)], e=1.1, r=6.5, sockel="sockelleiste")
    kaffeekueche(H, at(-6.9, YI1, 0), 2.8), kuehlschrank(H, at(-8.75, YI1, 0))
    besprechungstisch(H, at(-8.3, 7.3, 0), 1.7, .85, "platte_hell")
    for x, y, r in ((-8.8, 6.65, math.pi), (-7.8, 6.65, math.pi), (-8.8, 7.95, 0), (-7.8, 7.95, 0)):
        schalenstuhl(H, at(x, y, 0, r), ("sitz_blau", "sitz_senf")[int(x * 10) % 2])
    snackautomat(H, at(-VX - .3, 9.0, 0, -HALF), "platte_nacht", "PAUSE"), wanduhr(H, -7.0, YN + .504, 2.35, math.pi)
    aushang(H, at(-9.0, YN + .5, 1.65, math.pi), 1.5, 1.0, 27), tafel(H, at(-11.4, 9.0, 1.75, HALF), "p_haus", .62, None, "messing_matt")
    wc_raum(H, "bank", -XI, YN + .5, -11.4, YI1, 3.0, ("o", 6.1, 7.1), 2)


def geldraum(H):
    x0, x1 = XW + .2, XI
    fluegelraum(H, x0, 2.4, x1, YN, "boden_tresor", None, [(11.4, 3.8)])
    b = H.z("fluegel")
    monitorwand(H, at(9.9, 2.4 + .02, 1.35, math.pi), ["mon_karte", "mon_akte"], 2, .80, .46)
    zimmerflaeche(H, VX + .3, YN + .5, XI, YI1, 3.2, "boden_tresor", licht=[(7.0, 7.2), (10.0, 7.2), (12.9, 7.2), (8.5, 9.4), (11.6, 9.4)], e=1.15, r=6.5)
    # Zähltische mit Maschinen
    for i, x in enumerate((7.4, 9.7)):
        T = at(x, YI1 - .45, 0, math.pi)
        schreibtisch(H, at(x, YI1 - .45, 0), 1.9, .8, platte="platte_hell")
        q = Netz().rbox((0, 0, .11), (.34, .30, .22), "geraet_grau", .02, 2).rbox((0, -.10, .235), (.24, .10, .05), "geraet_schwarz", .01, 1).rbox((0, -.17, .06), (.22, .10, .02), "geraet_schwarz", .005, 1).rbox((.10, -.155, .16), (.09, .01, .04), "leucht_gruen_klein", .002, 1)
        b.add(q, at(x + .35, YI1 - .5, .741)), H.viel("geldbuendel_50", lambda: buendel("schein_50"), at(x + .35, YI1 - .67, .811))
        for k in range(14):
            H.viel("geldbuendel_" + ("50", "100")[k % 2], lambda k=k: buendel(("schein_50", "schein_100")[k % 2]), at(x - .65 + (k % 5) * .165, YI1 - .30, .741 + (k // 5) * .0175, HALF))
        drehstuhl(H, at(x, YI1 - 1.35, 0, math.pi), "stuhl_schwarz")
    stahlregal(H, at(5.35, 8.0, 0, HALF), 1.6, 2.0, .5, 4, ware_kartons, 5), stahlregal(H, at(XI, 7.4, 0, -HALF) @ at(0, -.5, 0), 1.5, 2.0, .5, 4, ware_kartons, 8)
    # Transportwagen, Kassetten, Dienstplan, Kamerabilder und Uhr
    monitorwand(H, at(XI, 9.6, 1.55, -HALF), ["mon_karte", "mon_akte"], 1, .80, .46), aushang(H, at(11.6, YN + .5, 1.65, math.pi), 1.5, 1.0, 31), wanduhr(H, 9.6, YN + .504, 2.35, math.pi)
    tafel(H, at(8.2, YN + .5, 1.7, math.pi), "kamera", .30, None, "gestell_schwarz"), tafel(H, at(11.4, YI1, 1.75), "p_anlage", .62, None, "messing_matt"), feuerloescher_wand(H, at(13.6, YN + .5, 0, math.pi))
    for x, y, rz in ((10.2, 7.3, .3), (12.3, 8.6, -1.2)):
        q = Netz()
        for z in (.22, .62, 1.0):
            q.rbox((0, 0, z), (.92, .55, .03), "stahl_gebuerstet", .008, 1)
        for ex in (-1, 1):
            q.tube([(ex * .44, -.25, .12), (ex * .44, -.25, 1.12), (ex * .44, .25, 1.12), (ex * .44, .25, .12)], .014, "stahl_gebuerstet", 8)
            for ey in (-.25, .25):
                q.revolve([(.0005, -.015), (.055, -.015), (.055, .015), (.0005, .015)], "gummi_grau", 14, "x", (ex * .44, ey, .056))
        for k, z in enumerate((.235, .635, .635, 1.015)):
            q.rbox(((-.22, -.22, .22, .2)[k], 0, z + .09), (.38, .46, .18), ("kiste_blau", "tresorstahl_dunkel", "kiste_blau", "tresorstahl_dunkel")[k], .012, 1), q.rbox(((-.22, -.22, .22, .2)[k], -.24, z + .12), (.12, .02, .03), "gestell_schwarz", .004, 1)
        b.add(q, at(x, y, 0, rz)), H.wand(x - .4, y - .4, 0, x + .4, y + .4, 1.1)
    for i in range(5):
        b.add(geldsack(), at(6.6 + (i % 3) * .36, 6.0 + (i // 3) * .33, 0, i * 1.3))



# ---- Leben -----------------------------------------------------------------------------------------------------------------------------
def lebendig(H):
    # Schalter: vier Angestellte, Kunden davor, Schlange
    for i, (x, art) in enumerate(((-6.22, "f_kostuem"), (-3.58, "m_hemd"), (3.58, "f_rock"), (6.22, "m_anzug"))):
        person(H, art, "sitzen", x, 2.47, 0, ton=i)
    person(H, "f_alt", "reden", -6.3, .45, 180), person(H, "m_pulli", "stehen", 3.55, .42, 180, ton=2), person(H, "f_jeans", "zuhoeren", 6.25, .45, 180)
    person(H, "m_sakko", "handy", -4.0, -.5, 175), person(H, "f_kleid", "umschauen", -3.95, -2.0, 165, ton=1), person(H, "m_shirt", "stehen", 4.0, -.7, 180, ton=1)
    person(H, "m_anzug", "reden", 1.75, -4.4, 250), person(H, "f_kostuem", "zuhoeren", .75, -4.75, 70, ton=2)
    geher(H, "m_sakko", [[-.6, -6.4], [-1.6, -3.4], [-7.0, -1.0], [-9.4, -.9]], 2), geher(H, "f_rock", [[.6, .3], [.5, -6.2]], 3)
    person(H, "m_blau", "umschauen", 7.3, -6.55, 300)
    # Foyer
    person(H, "f_sport", "stehen", -6.55, -9.55, 270), person(H, "m_pulli", "handy", -5.3, -9.3, 268, ton=1), person(H, "f_alt", "stehen", 6.55, -8.25, 90)
    # Warten, Beratung, Direktion
    person(H, "f_jeans", "sitzen", -13.55, -1.45, 90, ton=1), person(H, "m_hemd", "sitzen", -11.7, 1.5, 0, ton=2), person(H, "f_kleid", "sitzen", -11.1, -3.2, 180)
    person(H, "f_kostuem", "sitzen", -12.45, -6.95, 90), person(H, "m_shirt", "sitzen", -10.45, -6.5, 270), person(H, "f_rock", "sitzen", -10.45, -7.5, 270, ton=2)
    person(H, "m_anzug", "sitzen", 13.1, -7.35, 270, ton=1), person(H, "m_sakko", "sitzen", 11.0, -7.95, 90)
    person(H, "f_kostuem", "sitzen", 13.0, -2.35, 270, ton=3), person(H, "f_alt", "sitzen", 11.25, -2.0, 90), person(H, "m_hemd", "sitzen", 13.0, .75, 270)
    # Personal
    person(H, "f_rock", "sitzen", -8.8, 6.65, 180), person(H, "m_hemd", "sitzen", -7.8, 7.95, 0, ton=1), becher(H, at(-8.6, 7.1, .746)), becher(H, at(-8.0, 7.5, .746, 2), "becher_rot"), H.ding("croissant", -8.3, 7.2, .746, 30, solid=False), H.ding("bananas", -8.35, 7.5, .746, 80, solid=False)
    person(H, "m_blau", "sitzen", 7.4, YI1 - 1.35, 180), person(H, "f_jeans", "sitzen", 9.7, YI1 - 1.35, 180, ton=2), person(H, "m_anzug", "umschauen", .3, 6.7, 30, ton=2)
    rucksack(H, -10.8, 1.0, 0, .4, "stoff_senf")
    aktenstapel(H, at(-12.0, -7.8, .741, .2), 5, 3), aktenstapel(H, at(12.0, .1, .741, .3), 6, 5), notizen(H, at(12.45, -1.75, .7415, -1.4))
    # Platz
    person(H, "f_kleid", "handy", -9.8, -15.2, 20, ton=2), person(H, "m_shirt", "reden", 9.6, -16.0, 100), person(H, "f_jeans", "zuhoeren", 10.5, -16.1, 280, ton=1), person(H, "m_hemd", "sitzen", -16.9, -17.3, 0, z=-.02)
    geher(H, "m_anzug", [[-.8, -23.6], [-.7, -12.6]]), geher(H, "f_sport", [[-33.0, -23.3], [33.0, -23.2]], 1), geher(H, "f_kostuem", [[1.0, -12.6], [1.4, -20.0], [20.0, -21.4]], 2), person(H, "m_blau", "reden", 19.6, 13.8, 200, ton=1)


# ---- Außenanlagen ----------------------------------------------------------------------------------------------------------------------
def aussen(H):
    A, P_, R, K = "hof_asphalt", "platz_platten", "rasen_flaeche", "weg_kies"
    boden(H, [(-36, -25, 36, 25, P_), (-34, -9, -17, 23, R), (17, -9, 34, 23, A), (-17, 13, 17, 23, A), (-31, -6, -29, 20, K), (-34, 5, -17, 7, K), (22, -25, 29, -9, A), (-X, Y0, X, Y1, None)])
    rand(H, 36, 25, [(22.0, 29.0)]), H.wand(-36, -25, -.5, 36, 25, 0)
    bd = lambda x0, y0, x1, y1, m, z=.004: H.z("bau_mark").flat([(x, y, z) for x, y in rechteck(x0, y0, x1, y1)], m, n=(0, 0, 1))
    for x in np.arange(-32.4, 21, 4.8):
        bd(x - .15, -24.6, x + .15, -9.2 if abs(x) > 15.5 else Y0 - .75, "platz_band")
    for y in (-23.0, -17.2):
        bd(-35.6, y - .15, 21.8, y + .15, "platz_band", .0055)
    bd(-9.2, -15.2, 9.2, Y0 - .1, "granit_hell", .007), bd(-2.4, -24.6, 2.4, -15.2, "granit_hell", .008)
    for e in (-1, 1):
        bd(e * 2.4 - .05, -24.6, e * 2.4 + .05, -15.2, "messing_matt", .009)
        beet_modern(H, min(e * 5.2, e * 13.6), -20.8, max(e * 5.2, e * 13.6), -18.4, art=("buchskugel", "lorbeer"), s=.75, seed=4 + e)
        sitzbank(H, at(e * 16.8, -17.35, 0, 0)), sitzbank(H, at(e * 7.6, -16.9, 0, math.pi)) if e < 0 else None
        for y in (-23.8, -16.4):
            bogenlampe(H, e * 4.0, y, 0, 4.0, 2, 0)
        for y in (-15.6,):
            kuebel_gross(H, e * 10.6, y - .1, 1.15)
    for i, x in enumerate((-20.6, -18.6, -16.6)):
        fahne(H, x, -22.6, i)
    fahrradbuegel(H, 15.2, -22.6, 5)
    for i, (x, f, k) in enumerate(((15.4, "rad_gruen", 1), (17.2, "rad_weiss", 0), (18.1, "rad_rot", 1))):
        fahrrad(H, x, -22.6, math.pi * (i % 2), f, bool(k))
    stele(H, 20.4, -23.6)
    for x in (-9.0, -6.0, 6.0, 9.0):
        blumenkuebel(H, x, -22.2, .6)
    # Garten im Westen
    r = random.Random(5)
    for i, (x, y) in enumerate(((-33, -14), (-26.5, -13.5), (-32.8, -1), (-20.5, -4), (-32.6, 12), (-20.4, 15.5), (-26, 20.6), (30.5, -14), (33.0, -20.5), (19.0, -14.5))):
        pflanze(H, ("linde_strasse_a", "ahorn_strasse_a", "ahorn_strasse_b")[i % 3], x, y, 0, r.uniform(.75, .95))
    for i, (x, y) in enumerate(((-24, -5), (-22.4, 0), (-24.6, 11), (-22, 18), (-33.2, 5), (-19, 2.6), (-19, 9.4), (-25.5, 2.4), (-26.2, 15.0))):
        pflanze(H, ("hartriegel", "hasel", "lorbeer")[i % 3], x, y, 0, r.uniform(.8, 1)), pflanze(H, "buchskugel", x + 1.2, y + .6, 0, .8)
    for y in (-2.0, 12.0):
        sitzbank(H, at(-28.4, y, 0, -HALF))
    for p, q in (((-34, -9), (-17, -9)), ((-34, 23), (-17, 23)), ((-17, -9), (-17, 13)), ((-34, -9), (-34, 23)), ((17, -9), (22, -9)), ((29, -9), (34, -9))):
        bordstein(H, p, q)
    # Parkplatz im Osten, Hof im Norden
    stellplaetze(H, 34, -5.4, 9, 2.6, 5.0, HALF)
    for k, c, g in ((0, "zivil_schwarz", 90), (1, "zivil_silber", 90), (3, "zivil_blau", 270), (4, "zivil_schwarz", 90), (6, "zivil_weiss", 90), (8, "zivil_grau", 270)):
        fahrzeug(H, c, 31.4, -5.4 + (k + .5) * 2.6, g)
    pf = [(-.10, .9), (.10, .9), (.10, -.3), (.38, -.3), (0, -1.2), (-.38, -.3), (-.10, -.3)]
    for x, y, a in ((23.8, -19, math.pi), (27.2, -19, 0), (23.0, 2, math.pi), (23.0, 14, math.pi), (4.0, 18, HALF)):
        H.z("bau_mark").add(Netz().flat([(u, v_, .012) for u, v_ in pf], "farbe_weiss", n=(0, 0, 1)), at(x, y, 0, a if y < 15 else -HALF))
    text(H.z("bau_mark"), "KUNDEN", FETT, .8, "farbe_weiss", at(25.5, -12.6, .012, 0, -HALF), 0, space=.08)
    fahrzeug(H, "transporter_anthrazit", 14.4, 16.6, 90)
    for i, f in enumerate(("tonne_blau", "tonne_gruen", "tonne_schwarz")):
        H.viel("muellcontainer_" + f, lambda f=f: container(f), at(-13.5 + i * 1.6, Y1 + .95, 0, math.pi)), H.wand(-14.2 + i * 1.6, Y1 + .4, 0, -12.8 + i * 1.6, Y1 + 1.5, 1.3)
    for a, e in (((-17, 23), (17, 23)), ((17, 23), (34, 23)), ((-17, 13), (-17, 23))):
        pfostenzaun(H, a, e)
    for x, y, a in ((-16.4, 22.4, 0), (0, 22.4, 0), (18.0, 22.4, 0), (33.4, 8.0, -HALF), (20.6, -10.0, HALF)):
        mastleuchte(H, x, y, a, 5.5)
    for x in (-12.4, 0, 11.4):
        lampe_aussenwand(H, at(x, Y1, 3.0, math.pi))
    for x in (-1.6, 0, 1.6, -3.2, 3.2):
        polleraussen(H, x, -24.4)


def fahne(H, x, y, i):
    b = H.z("bau_fahnen")
    b.revolve([(.0005, 0), (.16, 0), (.16, .03), (.07, .05), (.06, .06), (.030, 7.9), (.045, 7.93), (.045, 7.99), (.0005, 8.03)], "stahl_gebuerstet", 20, "z", (x, y, 0)), H.wand(x - .08, y - .08, 0, x + .08, y + .08, 8)
    n, m = 17, 13
    G = np.array([[(x + .06 + k / (n - 1) * 1.1, y + .12 * math.sin(k * .7 + i * 2 + j * .25) * (k / (n - 1)) ** .8, 7.75 - j / (m - 1) * 3.0 - .05 * (k / (n - 1)) ** 2) for j in range(m)] for k in range(n)])
    for f in (0, 1):
        for a, c, m_ in ((0, 6, "stoff_nacht"), (5, 12, "stoff_gold"), (11, 17, "stoff_nacht")):
            b.grid(G[a:c] + (np.array([0, .003, 0]) if f else 0), m_, flip=bool(f))


def stele(H, x, y):
    b = H.z("bau_schild")
    b.rbox((x, y, 1.45), (1.2, .24, 2.9), "platte_nacht", .02, 2), H.wand(x - .6, y - .12, 0, x + .6, y + .12, 2.9)
    for r in (0, math.pi):
        T = at(x, y, 0, r) @ at(0, -.1205, 0)
        krone(b, T @ at(0, 0, 2.38), .62)
        text(b, "MERIDIAN", "Cinzel", .17, "schriftgold", T @ at(0, 0, 1.78), .008, space=.02)
        for i, t_ in enumerate(("Bankhaus seit 1887", "Mo bis Fr 9 bis 18 Uhr", "Geldautomaten 24 Stunden", "Kundenparkplatz rechts" if r == 0 else "Kundenparkplatz links")):
            text(b, t_, HALB, .078, "schrift_weiss", T @ at(0, 0, 1.52 - i * .15), .002)


if __name__ == "__main__":
    H = Bau("bank")
    huelle(H), portikus(H), waende(H), foyer(H), halle(H), schalter(H), tresor(H), beratung(H), direktion(H), warten(H), kundenberatung(H), personal(H), geldraum(H), lebendig(H), aussen(H)
    H.fertig(sys.argv[1], "bank")
