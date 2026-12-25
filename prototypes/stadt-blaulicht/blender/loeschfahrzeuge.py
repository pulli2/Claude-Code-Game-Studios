"""Löschfahrzeuge der Feuerwache, eigene Entwürfe: Hilfeleistungslöschfahrzeug (hlf), dasselbe mit offenen Geräteräumen (hlf_offen), Drehleiter (dlk).

Gebaut wird mit Front nach +y, Ursprung auf der Fahrbahn in Fahrzeugmitte; `drehen` stellt die Front für den Bauplan nach -y.
"""
from blaukern import *  # noqa: F401,F403
from zugteile import Kasten, scheibe  # noqa: E402
from bahnkern import Schnitt, surface, grow, dense, rounded, rrect  # noqa: E402

ROT, WEISS, GELB = "feuerrot", "lack_weiss_matt", "reflex_gelb"
RAD = .51
B2 = 1.25                                                       # halbe Breite


def lkw_rad(zwilling=False):
    """Rad mit Profil, Felge, Radmuttern und Nabe; Außenseite +x, Innenkante bei x = 0."""
    b = Netz()
    klotz = Netz().loft([[(x * k, y * k, z) for x, y in rechteck(-.0375, -.026, .0375, .026)] for z, k in ((-.007, 1), (.007, .93))], "gummi", False)
    def reifen(x):
        b.revolve([(.295, x + .03), (.33, x + .008), (.42, x), (.485, x + .012), (.503, x + .03), (.503, x + .27), (.485, x + .288), (.42, x + .30), (.33, x + .292), (.295, x + .27)][::-1], "gummi", 48, "x")
        for k in range(40):
            a = TAU * k / 40
            for i, dx in enumerate((.06, .15, .24)):
                b.add(klotz, at(x + dx, 0, 0) @ np.array([[1, 0, 0, 0], [0, math.cos(a + i * .078), -math.sin(a + i * .078), 0], [0, math.sin(a + i * .078), math.cos(a + i * .078), 0], [0, 0, 0, 1]]) @ at(0, 0, .506, .25 * (1 - i)))
    reifen(0)
    if zwilling:
        reifen(.33)
    x0 = .33 if zwilling else 0
    t = -.02 if zwilling else .20                                # Lage der Radscheibe
    b.revolve([(.300, x0 + .285), (.292, x0 + .27), (.270, x0 + .255), (.262, x0 + t + .06), (.225, x0 + t + .02), (.20, x0 + t + .012), (.165, x0 + t + .012), None, (.165, x0 + t + .012), (.150, x0 + t + (.10 if zwilling else .05)), (.12, x0 + t + (.13 if zwilling else .07)), (.0005, x0 + t + (.135 if zwilling else .075))][::-1], "felge_silber", 48, "x")
    b.revolve([(.300, .015), (.27, .04), (.0005, .05)], "gestell_schwarz", 32, "x")
    for k in range(10):
        a = TAU * k / 10
        zylinder(b, (x0 + t + .010, .1825 * math.cos(a), .1825 * math.sin(a)), (x0 + t + .042, .1825 * math.cos(a), .1825 * math.sin(a)), .014, "stahl_gebuerstet", 6)
    return b


class Lkw:
    def __init__(self, L):
        self.L, self.q = L, Netz()

    def rad(self, y, zwilling=False):
        w = lkw_rad(zwilling)
        k = .64 if zwilling else .30
        for e in (1, -1):
            self.q.add(w, at(e * (B2 - .02 - k), y, RAD) @ np.diag([e, 1, 1, 1.0]))
        self.q.tube([(-.9, y, RAD), (.9, y, RAD)], .075, "gestell_schwarz", 12)
        self.q.revolve([(.0005, -.17), (.12, -.15), (.18, 0), (.12, .15), (.0005, .17)], "gestell_schwarz", 20, "x", (0, y, RAD))

    def rahmen(self, y0, y1):
        for e in (-1, 1):
            balken(self.q, (e * .40, y0, .86), (e * .40, y1, .86), .08, .24, "gestell_schwarz", form="U", t=.012)
        for y in np.arange(y0 + .3, y1, 1.1):
            self.q.rbox((0, y, .86), (.75, .10, .16), "gestell_schwarz", .01, 1)

    def fuge(self, S, loop, flip, br=.007, mat="gestell_schwarz"):
        """Schmale dunkle Fuge entlang eines Umrisses auf der Haut."""
        g = grow(loop, br)
        a = np.array(g)
        self.q.skin(S, np.linspace(a[:, 0].min() - .05, a[:, 0].max() + .05, 5), np.linspace(a[:, 1].min() - .05, a[:, 1].max() + .05, 5), mat, holes=[loop], outline=[g], offset=.0015, flip=flip, near=.003)


def kabine(F, yh, yv, yr, gruppe=True, nr="1"):
    """Fahrerhaus von yh bis yv, Vorderachse bei yr. gruppe: zweite Sitzreihe mit eigenen Türen."""
    q = F.q
    zb, zt = .50, 3.02
    s = Schnitt([(0, zt), (1.02, zt - .03, .5), (B2 - .035, zt - .18, .16), (B2, 1.72, .6), (B2, zb, .05), (0, zb)])
    K = Kasten(s, yh, yv, dict(r=.30, t=.24, dom=.05, cz=1.62, neig=[(.5, .03), (.95, .0), (1.62, .0), (1.75, .015), (2.75, .20), (3.02, .27)]), dict(r=.03))
    bogen = [(yr + .655 * math.cos(a), max(zb + .002, RAD + .02 + .655 * math.sin(a))) for a in np.linspace(math.pi + .05, -.05, 25)]
    loch, reg, tueren, fenster = [], [], [], []
    felder = [(yr + .14 - .42, yv - .30, "v")] if False else []
    v0, v1 = yr - .62, yv - .30                                  # Fahrertür: hinter dem Radlauf hoch, vorn bis zur Ecke
    for sd in (1, -1):
        loch.append(K.seite_poly(bogen, sd))
        t = rounded([(v0 - .50, 1.22), (v0 + .02, 1.22), (v0 + .30, 1.28), (v1 - .05, 1.28), (v1, 1.5), (v1 - .11, 2.72), (v0 - .50, 2.72)], .07, 4)
        f = rounded([(v0 - .42, 1.78), (v1 - .12, 1.72), (v1 - .21, 2.60), (v0 - .42, 2.60)], .07, 4)
        tueren.append(K.seite_poly(t, sd)), fenster.append(K.seite_poly(f, sd))
        if gruppe:
            a, c = yh + .12, v0 - .56
            tueren.append(K.seite_poly(rounded([(a, .66), (c, .66), (c, 2.72), (a, 2.72)], .07, 4), sd))
            fenster.append(K.seite_poly(rounded([(a + .10, 1.72), (c - .08, 1.72), (c - .08, 2.60), (a + .10, 2.60)], .07, 4), sd))
    y0 = -K.k[-1][1]
    reg.append((K.band(1.40, 1.60, y0, yv + .3), WEISS))
    reg.append((K.band(1.345, 1.40, y0, yv + .3), GELB))
    reg.append((K.band(zb - .1, .78, y0, yv + .3), "gestell_schwarz"))
    stirn = lambda pts: K.stirn_flaeche(1, pts, .08)
    frontscheibe = K.auf_stirn(1, rounded([(-1.10, 1.70), (1.10, 1.70), (1.045, 2.70), (-1.045, 2.70)], .10, 4), .08)
    sreg = [([l], WEISS) for l in stirn([(-1.35, 1.40), (1.35, 1.40), (1.35, 1.60), (-1.35, 1.60)])] + [([l], GELB) for l in stirn([(-1.35, 1.345), (1.35, 1.345), (1.35, 1.40), (-1.35, 1.40)])]
    sreg += [([l], "gestell_schwarz") for l in stirn([(-1.35, .3), (1.35, .3), (1.35, .92), (-1.35, .92)])]
    K.haut(q, ROT, loch + fenster, reg, .045, "kabine_innen", 1.0, (True, True), ([frontscheibe], ()), (sreg, ()))
    for sd in (0, 1):
        q.rim(K.S, loch[sd], 0, -.30, "gestell_schwarz", flip=True)
        kr = Netz()                                              # Kotflügelkante
        P = [(yr + r * math.cos(a), RAD + .02 + r * math.sin(a)) for r in (.655, .715) for a in np.linspace(math.pi, 0, 21)]
        x = (1 if sd == 0 else -1) * (B2 + .012)
        kr.flat([(x, p[0], p[1]) for p in P[:21]] + [(x, p[0], p[1]) for p in P[21:][::-1]], "gestell_schwarz", n=(x, 0, 0))
        q.add(kr)
    for l in fenster:
        scheibe(q, K.S, l, True, .012, .045, "glas_dunkel", "zug_gummi", .025)
    scheibe(q, K.stirn(1), frontscheibe, False, .008, .05, "glas_klar", "zug_gummi", .03)
    for l in tueren:
        F.fuge(K.S, l, True)
    front = lambda x, z, d=0.0: _auf(K, x, z, d)
    # Türgriffe, Trittstufen, Haltestangen
    for sd in (1, -1):
        X = lambda z: sd * K.s.x_z(z)
        for y in [v0 - .38] + ([yh + .30] if gruppe else []):
            q.rbox((X(1.5) + sd * .006, y, 1.50), (.012, .22, .09), "gestell_schwarz", .005, 1)
            q.rbox((X(1.5) + sd * .022, y, 1.51), (.022, .17, .028), "geraet_schwarz", .008, 2)
        for z, d in ((.58, .02), (.86, -.02)):
            q.rbox((sd * (B2 - .13), v0 - .30, z), (.27, .42, .035), "riffelblech", .006, 1) if z < .8 else None
        if gruppe:
            q.rbox((sd * (B2 + .01), (yh + v0) / 2 - .22, .53), (.16, .95, .03), "riffelblech", .006, 1)
        for y in ([v0 - .535] if gruppe else []):
            q.tube([(X(1.75) + sd * .0, y, 1.75), (X(1.75) + sd * .05, y, 1.78), (X(2.5) + sd * .05, y, 2.47), (X(2.5), y, 2.5)], .013, "handlauf_gelb", 10)
        # Spiegel
        y = yv - .16
        q.tube([(sd * 1.13, y - .10, 2.62), (sd * 1.36, y + .06, 2.60), (sd * 1.40, y + .06, 2.45), (sd * 1.40, y + .06, 1.85), (sd * 1.18, y - .02, 1.80)], .014, "gestell_schwarz", 10)
        q.rbox((sd * 1.42, y + .045, 2.26), (.24, .11, .42), "geraet_schwarz", .04, 3)
        q.rbox((sd * 1.42, y - .012, 2.26), (.19, .006, .36), "spiegel", .002, 1)
        q.rbox((sd * 1.42, y + .045, 1.92), (.22, .10, .20), "geraet_schwarz", .04, 3)
        q.rbox((sd * 1.42, y - .007, 1.92), (.17, .006, .15), "spiegel", .002, 1)
    # Front: Kühlergrill, Stoßstange, Scheinwerfer, Schrift
    for k in range(5):
        z = .98 + k * .072
        P = [front(x, z, .012) for x in np.linspace(-.72, .72, 13)]
        for a, c in zip(P, P[1:]):
            m = (a + c) / 2
            q.rbox((0, 0, 0), (np.linalg.norm(c - a) + .004, .03, .040), "gestell_schwarz", .006, 1, at(*m, math.atan2(c[1] - a[1], c[0] - a[0]), 0))
    st = rrect(-1.262, yv - .36, 1.262, yv + .115, .20, 6)
    ring = lambda d, z: [(x * (1 - d / 1.3), y - d * (1 if y > yv - .2 else 0), z) for x, y in st]
    q.loft([ring(.04, .40), ring(0, .44), ring(0, .74), ring(.012, .80), ring(.05, .82)], WEISS)
    q.rbox((0, yv + .1175, .60), (1.0, .012, .13), "gestell_schwarz", .004, 1)
    kennzeichen(q, at(0, yv + .125, .60, math.pi), f"SC F {nr}12")
    for e in (-1, 1):
        q.rbox((e * .86, yv + .105, .63), (.50, .05, .21), "gestell_schwarz", .02, 2)
        for x, r in ((.74, .075), (.92, .075)):
            q.revolve([(.0005, .134), (r * .8, .136), (r, .128), None, (r, .128), (r, .11)], "leucht_scheinwerfer", 28, "y", (e * x, yv, .63))
            q.revolve([(r, .110), (r, .134), (r + .010, .134), (r + .010, .110)], "chrom", 28, "y", (e * x, yv, .63))
        q.rbox((e * 1.055, yv + .118, .63), (.07, .03, .14), "blinker_orange", .008, 1)
        q.rbox((e * .30, yv + .10, .50), (.10, .05, .06), "gestell_schwarz", .01, 1)
        p = front(e * .93, 1.14, .012)
        q.rbox((0, 0, 0), (.17, .035, .06), "blaulicht_glas", .012, 2, at(*p, math.atan2(-e * .12, 1)))
    def bogenschrift(txt, z, size, mat, d=.004):
        n = len(txt)
        w = [glyphs(c, FETT, size)[1] + .012 for c in txt]
        x = sum(w) / 2
        for c, k in zip(txt, w):
            p, p2 = front(x - k * .15, z, d), front(x - k * .85, z, d)
            hoch = front(x - k / 2, z + .1, d) - front(x - k / 2, z, d)
            text(q, c, FETT, size, mat, at(*((p + p2) / 2), math.pi + math.atan2(p2[1] - p[1], p2[0] - p[0]) - math.pi, 0) @ at(0, 0, 0, math.pi if False else 0, 0) if False else _schild(p, p2, hoch), 0)
            x -= k
    bogenschrift("FEUERWEHR", 1.425, .20, ROT)
    for e in (-.55, .15):                                         # Scheibenwischer
        a, c = front(e * 1.0, 1.70, .03), front(e + .55, 1.86, .03)
        q.tube([tuple(a), tuple(front(e + .12, 1.80, .045)), tuple(c)], .010, "gestell_schwarz", 6)
        q.tube([tuple(front(e + .08, 1.76, .018)), tuple(front(e + .82, 1.90, .018))], .008, "gummi", 6)
    # Innenraum
    q.rbox((0, (yh + yv) / 2 - .1, 1.12), (2.36, yv - yh - .35, .10), "gestell_schwarz", .01, 1)
    q.rbox((0, yv - .42, 1.38), (2.24, .42, .46), "geraet_schwarz", .06, 3)
    q.add(Netz().rbox((0, 0, 0), (.62, .05, .30), "geraet_schwarz", .02, 2).rbox((0, -.027, 0), (.52, .004, .22), "schirm_dunkel", .002, 1), at(-.45, yv - .66, 1.62, 0, -.35))
    M = at(-.58, yv - .74, 1.60, 0, -.95)
    q.add(Netz().revolve([(.205 + .017 * math.cos(t), .017 * math.sin(t)) for t in np.linspace(0, TAU, 9)], "geraet_schwarz", 32, "y").rbox((0, 0, 0), (.38, .03, .05), "geraet_schwarz", .01, 1).rbox((0, .15, -.02), (.05, .30, .05), "geraet_schwarz", .01, 1), M)
    def sessel(x, y, d):
        q.add(Netz().rbox((0, 0, .27), (.50, .50, .14), "stuhl_schwarz", .05, 3).rbox((0, 0, .10), (.36, .40, .22), "gestell_schwarz", .02, 1).add(Netz().rbox((0, 0, .36), (.48, .13, .72), "stuhl_schwarz", .05, 3).rbox((0, 0, .82), (.28, .10, .20), "stuhl_schwarz", .04, 3), at(0, -.26, .32, 0, .14)), at(x, y, 1.17, d))
    sessel(-.58, yv - 1.14, 0), sessel(.62, yv - 1.14, 0)
    if gruppe:
        for x in (-.82, -.28, .28, .82):
            sessel(x, yh + .42, 0)
        q.rbox((0, v0 - .52, 1.62), (2.2, .06, .9), "kabine_innen", .02, 1)
    # Dach: Blaulichtbalken
    K2, bl = blaulicht_dach(1.75)
    q.add(K2, at(0, yv - .72, zt - .035, math.pi))
    F.blitz.add(bl, at(0, yv - .72, zt - .035, math.pi))
    for e in (-1, 1):
        q.revolve([(.0005, .26), (.02, .26), (.09, .22), (.10, .20), (.03, .05), (.0005, 0)], "chrom", 20, "y", (e * .22, yv - 1.45, zt + .08))
        q.rbox((e * .22, yv - 1.32, zt + .02), (.05, .10, .09), "gestell_schwarz", .01, 1)
    return K


def _auf(K, x, z, d):
    p, v = K.auf_stirn(1, [(x, z), (x, z + 1e-4)], 9)[0]
    P, N = surface(K.stirn(1), np.array([p]), np.array([v]), False)
    return P[0] + N[0] * d


def _schild(p, p2, hoch):
    """Lage eines Buchstabens: von p nach p2 lesend, Betrachter vor der Front."""
    x = (p2 - p) / np.linalg.norm(p2 - p)
    z = hoch - x * hoch.dot(x)
    z /= np.linalg.norm(z)
    T = np.eye(4)
    T[:3, 0], T[:3, 1], T[:3, 2], T[:3, 3] = x, np.cross(z, x), z, (p + p2) / 2
    return T


def blaulicht_dach(w):
    from blaufahrzeuge import balken_blaulicht
    return balken_blaulicht(w, .34, .15, .07)


def kennzeichen(q, T, txt):
    q.add(Netz().rbox((0, -.004, 0), (.52, .008, .11), "papier", .003, 1), T)
    text(q, txt, FETT, .085, "gestell_schwarz", np.asarray(T) @ at(0, -.0086, -.030), 0)


def rollladen(q, T, w, h, offen=False):
    """Alu-Rollladen, Mitte unten bei T, Blick von -y."""
    b = Netz()
    if offen:
        b.rbox((0, .04, h - .035), (w, .06, .07), "alu_hell", .01, 1)
    else:
        n = round(h / .042)
        P = []
        for i in range(n):
            z = i * h / n
            P += [(.012, z), (.002, z + h / n * .22), (.0, z + h / n * .55), (.004, z + h / n * .9)]
        P.append((.012, h))
        b.grid([[(x, y, z) for y, z in P] for x in (-w / 2, w / 2)], "alu_hell")
        if np.concatenate(b.N)[2][1] > 0:
            b.N[-1], b.F[-1] = -b.N[-1], b.F[-1][:, ::-1]
        b.rbox((0, -.006, .05), (w, .03, .075), "alu_hell", .008, 1)
        b.tube([(-w / 2 + .10, -.03, .055), (w / 2 - .10, -.03, .055)], .011, "handlauf_gelb", 8)
    for e in (-1, 1):
        b.rbox((e * (w / 2 + .012), .0, h / 2), (.030, .05, h + .02), "alu_hell", .006, 1)
    q.add(b, T)


def schlauchrolle(b, T, r=.20, mat="schlauch_weiss"):
    """Aufgerollter Druckschlauch, Achse x, mit Kupplungen."""
    P = [(.05 + (r - .05) * i / 4 + (.006 if i % 2 else 0), 0) for i in range(5)]
    q = Netz()
    for sg in (-1, 1):
        q.revolve([(a + d, sg * (.038 - (.004 if d else 0))) for a, _ in P for d in (0, (r - .05) / 9)], mat, 22, "x")
    q.revolve([(r + .004, -.036), (r + .010, 0), (r + .004, .036)], mat, 28, "x")
    q.revolve([(.0005, -.05), (.035, -.05), (.035, .05), (.0005, .05)], "alu_hell", 16, "x", (0, .05, r + .02)) if False else q.revolve([(.0005, -.055), (.036, -.05), (.036, .05), (.0005, .055)], "alu_hell", 16, "x", (0, r * .82, r * .70))
    b.add(q, T)


def fach(q, T, w, h, d, art):
    """Geräteraum hinter dem Rollladen: Auszüge und Ausrüstung. T Mitte unten, Tiefe +y."""
    b = Netz()
    m = "alu_hell"
    b.flat([(-w / 2, 0, 0), (w / 2, 0, 0), (w / 2, d, 0), (-w / 2, d, 0)], "riffelblech", n=(0, 0, 1))
    b.flat([(-w / 2, 0, h), (w / 2, 0, h), (w / 2, d, h), (-w / 2, d, h)], "kabine_innen", n=(0, 0, -1))
    b.flat([(-w / 2, d, 0), (w / 2, d, 0), (w / 2, d, h), (-w / 2, d, h)], "kabine_innen", n=(0, -1, 0))
    for e in (-1, 1):
        b.flat([(e * w / 2, 0, 0), (e * w / 2, d, 0), (e * w / 2, d, h), (e * w / 2, 0, h)], "kabine_innen", n=(-e, 0, 0))
        b.rbox((e * (w / 2 - .03), .03, h / 2), (.012, .012, h - .2), "led_feld", .003, 1)
    boden = lambda z: b.rbox((0, d / 2 + .02, z), (w - .02, d - .08, .02), m, .004, 1).rbox((0, .05, z + .02), (w - .02, .012, .05), m, .004, 1)
    if art == "schlauch":
        for z in (.50, 1.0, 1.5):
            if z < h - .3:
                boden(z)
        for z in (.02, .53, 1.03):
            if z + .4 < h:
                for i in range(int((w - .1) / .105)):
                    schlauchrolle(b, at(-w / 2 + .10 + i * .105, .28, z + .215), .20, ("schlauch_weiss", "schlauch_weiss", "schlauch_rot")[i % 3])
        if h > 1.75:
            for i in range(3):
                strahlrohr(b, at(-w / 4 + i * w / 4, .22, 1.60, HALF * .1))
    elif art == "geraet":
        boden(.62), boden(1.18)
        tragkraft(b, at(-.12, .30, .02))
        for i in range(3):
            pressluft(b, at(-w / 2 + .20 + i * .30, .30, .66))
        kanister(b, at(w / 2 - .16, .26, .02), "folie_rot"), kanister(b, at(w / 2 - .16, .26, .66), "handlauf_gelb")
        spreizer(b, at(-.10, .28, 1.24))
        for i in range(2):
            helm_f(b, at(-w / 2 + .20 + i * .30, .28, 1.60 if h > 1.9 else 1.23)) if h > 1.9 else None
    else:
        boden(.52)
        for i in range(max(1, int(w / .42))):
            kiste(b, at(-w / 2 + .23 + i * .42, .27, .02), ("kiste_rot", "kiste_grau", "kiste_blau")[i % 3])
            kiste(b, at(-w / 2 + .23 + i * .42, .27, .54), ("kiste_grau", "kiste_blau", "kiste_rot")[i % 3])
        for i in range(int(w / .16)):
            pylone(b, at(-w / 2 + .12, .20, 1.02 + i * .05)) if i < 5 and h > 1.6 else None
        axt(b, at(w / 4, d - .03, 1.05))
    q.add(b, T)


def strahlrohr(b, T):
    b.add(Netz().revolve([(.0005, -.20), (.030, -.20), (.030, -.15), None, (.020, -.15), (.020, .02), None, (.034, .02), (.040, .12), (.045, .20), (.030, .205), (.0005, .19)], "geraet_schwarz", 20, "y").rbox((0, -.05, -.08), (.03, .045, .14), "geraet_schwarz", .012, 2).tube([(-.03, -.02, .02), (-.03, .0, .07), (.03, .0, .07), (.03, -.02, .02)], .008, "folie_rot", 8), T)


def tragkraft(b, T):
    """Stromerzeuger im Rohrrahmen."""
    q = Netz().rbox((-.12, 0, .24), (.30, .34, .32), "folie_rot", .03, 2).rbox((.20, 0, .24), (.28, .30, .30), "gestell_schwarz", .03, 2).rbox((.20, -.155, .26), (.22, .01, .18), "alu_hell", .004, 1)
    for x in (.14, .26):
        q.revolve([(.0005, -.005), (.03, -.005), (.03, .01), (.0005, .012)][::-1], "ordner_blau", 16, "y", (x, -.168, .26))
    for y in (-.21, .21):
        q.tube(rounded([(-.36, .03), (.42, .03), (.42, .48), (-.36, .48)], .05, 3) and [(x, y, z) for x, z in rounded([(-.36, .03), (.42, .03), (.42, .48), (-.36, .48)], .05, 3) + [(-.36, .1)]], .014, "gestell_schwarz", 8)
    for x in (-.36, .42):
        for z in (.10, .42):
            q.tube([(x, -.21, z), (x, .21, z)], .012, "gestell_schwarz", 8)
    b.add(q, T)


def pressluft(b, T):
    q = Netz().rbox((0, .06, .24), (.26, .03, .46), "gestell_schwarz", .02, 2)
    q.revolve([(.0005, 0), (.05, .0), (.075, .03), (.075, .37), (.05, .41), (.022, .43), (.022, .47), (.0005, .47)], "handlauf_gelb", 24, "z", (0, -.03, .02))
    q.revolve([(.0755, .15), (.0757, .22)], "gestell_schwarz", 24, "z", (0, -.03, .02))
    q.tube([(0, -.03, .50), (.10, -.06, .48), (.13, -.09, .30), (.06, -.13, .16)], .012, "geraet_schwarz", 8)
    for e in (-.09, .09):
        q.tube([(e, .04, .45), (e * 1.1, -.10, .38), (e * 1.2, -.12, .18), (e, .03, .05)], .014, "geraet_schwarz", 6)
    b.add(q, T)


def kanister(b, T, mat):
    q = Netz().loft([[(x, y, z) for x, y in rrect(-.09 + s, -.15 + s, .09 - s, .15 - s, .03, 4)] for s, z in ((.01, 0), (0, .012), (0, .32), (.01, .35), (.03, .365))], mat)
    q.tube([(0, .08, .36), (0, .07, .41), (0, -.05, .41), (0, -.06, .36)], .014, mat, 8)
    q.revolve([(.0005, 0), (.025, 0), (.025, .04), (.0005, .04)], "gestell_schwarz", 12, "z", (0, -.105, .355))
    b.add(q, T)


def spreizer(b, T):
    q = Netz().rbox((0, 0, .09), (.40, .16, .16), "geraet_schwarz", .03, 2).revolve([(.0005, -.12), (.055, -.12), (.055, .12), (.0005, .12)], "folie_rot", 20, "x", (-.32, 0, .09))
    for e in (-1, 1):
        extrude(q, rounded([(.18, .09 + e * .02), (.30, .09 + e * .09), (.62, .09 + e * .03), (.62, .09 + e * .005), (.30, .09 + e * .04), (.20, .09)], .01, 2), -.025, .025, "alu_hell", None, .004)
    q.tube([(-.05, 0, .16), (-.05, 0, .27), (.10, 0, .27), (.10, 0, .16)], .014, "geraet_schwarz", 8)
    b.add(q, T)


def helm_f(b, T, mat="helm_leucht"):
    """Feuerwehrhelm mit Kamm, Visier und Nackenschutz; Blick -y."""
    q = Netz()
    n = 28
    R = []
    for k in range(9):
        f = k / 8 * HALF
        R.append([(.118 * math.cos(f) * math.cos(a), .148 * math.cos(f) * math.sin(a) + .004, .085 + .135 * math.sin(f)) for a in np.arange(n) * TAU / n])
    R[-1] = [(x * .02, y * .02 + .004, .2205) for x, y, _ in R[0]]
    U = [[(p[0] * s, p[1] * s, z) for p in R[0]] for s, z in ((.93, .0), (1.0, .004), (1.015, .04))]
    q.loft(U + R, mat, True, False)
    q.tube([(0, .148 * math.cos(t) + .004, .088 + .142 * math.sin(t)) for t in np.linspace(.35, math.pi - .25, 14)], .012, mat, 8)
    for e in (-1, 1):
        q.add(Netz().revolve([(.0005, .012), (.022, .010), (.026, 0)], "geraet_schwarz", 16, "x"), at(e * .118, -.03, .10) @ np.diag([e, 1, 1, 1.0]))
        q.tube([(e * .123 * math.cos(t), .155 * math.sin(t), .062) for t in np.linspace(-1.2, 1.2, 9)], .006, "reflex_gelb", 6)
    P = [[(.132 * math.sin(a), -.158 * math.cos(a), z) for a in np.linspace(-1.05, 1.05, 13)] for z in (.10, .16)]
    q.grid(P, "visier_gold"), q.grid(P, "visier_gold", flip=True)
    q.grid([[(.112 * math.sin(a), .150 * math.cos(a) + .01 * k, .03 - k * .06) for a in np.linspace(-1.1, 1.1, 11)] for k in range(3)], "stoff_nacht"), q.grid([[(.112 * math.sin(a), .150 * math.cos(a) + .01 * k, .03 - k * .06) for a in np.linspace(-1.1, 1.1, 11)] for k in range(3)], "stoff_nacht", flip=True)
    b.add(q, T)


def kiste(b, T, mat):
    q = Netz().loft([[(x, y, z) for x, y in rrect(-.19 * k, -.27 * k, .19 * k, .27 * k, .03, 3)] for k, z in ((.93, 0), (.95, .02), (1, .25), (1.05, .255), (1.05, .30), (1.02, .315))], mat)
    q.rbox((0, -.285, .22), (.14, .03, .025), "geraet_schwarz", .008, 1)
    q.rbox((0, -.272, .12), (.16, .004, .06), "papier", .001, 1)
    b.add(q, T)


def pylone(b, T):
    q = Netz().rbox((0, 0, .01), (.22, .22, .02), "kegel_orange", .006, 1).revolve([(.085, .02), (.055, .15), None, (.055, .15), (.036, .23), None, (.036, .23), (.018, .30), (.0005, .305)], "kegel_orange", 20, "z").revolve([(.0555, .152), (.0372, .228)], "papier", 20, "z")
    b.add(q, T)


def axt(b, T):
    q = Netz().tube([(0, 0, 0), (0, 0, .75)], .016, "bank_holz", 8)
    extrude(q, rounded([(-.03, .68), (.03, .68), (.10, .64), (.15, .65), (.15, .79), (.10, .78), (.03, .74), (-.03, .74), (-.12, .71)], .008, 2), -.012, .012, "folie_rot", None, .004)
    b.add(q, T)


def leiter(b, T, L, w=.42, mat="alu_hell", s=.28, holm=.05):
    """Steckleiterteil, liegt in der xy-Ebene von T entlang y."""
    q = Netz()
    for e in (-1, 1):
        q.rbox((e * w / 2, L / 2, 0), (.025, L, holm), mat, .004, 1)
    for k in range(int(L / s)):
        q.tube([(-w / 2, .15 + k * s, 0), (w / 2, .15 + k * s, 0)], .014, mat, 8, False)
    b.add(q, T)


def aufbau(F, y0, y1, yr, offen=False):
    """Koffer mit Geräteräumen, Hinterachse bei yr."""
    q = F.q
    zb, zt = .62, 3.05
    s = Schnitt([(0, zt), (B2, zt, .06), (B2, zb, .02), (0, zb)])
    K = Kasten(s, y0, y1, dict(r=.03), dict(r=.03))
    loch, reg = [], []
    felder = [(yr + .74, y1 - .14, .74), (yr - .66, yr + .66, 1.26), (y0 + .14, yr - .74, .74)]
    bogen = [(yr + .64 * math.cos(a), max(zb + .002, RAD + .02 + .64 * math.sin(a))) for a in np.linspace(math.pi + .05, -.05, 25)]
    for sd in (1, -1):
        loch.append(K.seite_poly(bogen, sd))
        for a, c, u in felder:
            loch.append(K.seite(a, u, c, 2.72, .012, sd, 2))
    heck = K.auf_stirn(-1, [(-.80, 1.00), (.80, 1.00), (.80, 2.72), (-.80, 2.72)], .2)
    reg += [(K.band(2.76, 2.90, y0 - .1, y1 + .1), WEISS), (K.band(2.72, 2.76, y0 - .1, y1 + .1), GELB), (K.band(zb - .1, .70, y0 - .1, y1 + .1), GELB)]
    hreg = [(K.stirn_flaeche(-1, [(-1.3, .5), (1.3, .5), (1.3, .98), (-1.3, .98)], .1), "warn_rotweiss")]
    for e in (-1, 1):
        hreg.append((K.stirn_flaeche(-1, [(min(e * .86, e * 1.3), 1.0), (max(e * .86, e * 1.3), 1.0), (max(e * .86, e * 1.3), 2.72), (min(e * .86, e * 1.3), 2.72)], .1), "warn_rotweiss"))
    K.haut(q, ROT, loch, reg, 0, "kabine_innen", 1.0, (True, True), ((), [heck]), ((), hreg))
    for i, l in enumerate(loch):
        q.rim(K.S, l, 0, -.30 if i % 4 == 0 else -.05, "gestell_schwarz" if i % 4 == 0 else "alu_hell", flip=True)
    # innere Hülle, damit offene Fächer dicht sind
    arten = {1: ("schlauch", "geraet", "kiste"), -1: ("kiste", "schlauch", "geraet")}
    for sd in (1, -1):
        for i, (a, c, u) in enumerate(felder):
            T = at(sd * (B2 - .035), (a + c) / 2, u, HALF * sd)
            auf = offen and sd == 1
            rollladen(q, T, c - a - .05, 2.70 - u, auf)
            if auf:
                fach(q, T @ at(0, .04, 0), c - a - .06, 2.70 - u, .60, arten[sd][i])
        kr = Netz()
        P = [(yr + r * math.cos(a), RAD + .02 + r * math.sin(a)) for r in (.64, .70) for a in np.linspace(math.pi, 0, 21)]
        x = sd * (B2 + .012)
        kr.flat([(x, p[0], p[1]) for p in P[:21]] + [(x, p[0], p[1]) for p in P[21:][::-1]], "gestell_schwarz", n=(x, 0, 0))
        q.add(kr)
        T = at(sd * (B2 + .002), 0, 0, HALF * sd)
        text(q, "FEUERWEHR", FETT, .125, ROT, at(sd * (B2 + .003), (y0 + y1) / 2 + .9 * sd * 0, 2.785, HALF * sd), 0, space=.02)
        q.tube([(sd * (B2 + .02), y0 + .15, zt + .02), (sd * (B2 - .02), y0 + .15, zt + .10), (sd * (B2 - .02), y1 - .15, zt + .10), (sd * (B2 + .0), y1 - .15, zt + .02)], .016, "alu_hell", 8)
        for y in np.linspace(y0 + .5, y1 - .5, 4):
            q.rbox((sd * (B2 + .004), y, .665), (.01, .10, .035), "blinker_orange", .003, 1)
            q.rbox((sd * (B2 - .05), y, zt + .03), (.05, .22, .05), "led_feld" if False else "gestell_schwarz", .008, 1)
    # Heck
    T = at(0, y0 + .035, 1.0)
    rollladen(q, T, 1.56, 1.70, offen)
    if offen:
        b = Netz()                                               # Pumpenstand
        b.rbox((0, .52, .85), (1.54, .04, 1.68), "kabine_innen", .004, 1)
        b.flat([(-.78, 0, 0), (.78, 0, 0), (.78, .52, 0), (-.78, .52, 0)], "riffelblech", n=(0, 0, 1))
        b.flat([(-.78, 0, 1.7), (.78, 0, 1.7), (.78, .52, 1.7), (-.78, .52, 1.7)], "kabine_innen", n=(0, 0, -1))
        for e in (-1, 1):
            b.flat([(e * .78, 0, 0), (e * .78, .52, 0), (e * .78, .52, 1.7), (e * .78, 0, 1.7)], "kabine_innen", n=(-e, 0, 0))
            for x in (.35, .62):
                b.revolve([(.0005, -.20), (.052, -.20), (.056, -.17), (.045, -.15), (.045, 0)], "alu_hell", 24, "y", (e * x, .50, .32))
                b.revolve([(.065, -.012), (.075, 0), (.065, .012), (.055, 0), (.065, -.012)], "folie_rot", 24, "y", (e * x, .36, .56))
                b.tube([(e * x, .50, .56), (e * x, .37, .56)], .010, "alu_hell", 8)
        b.revolve([(.0005, -.16), (.075, -.16), (.08, -.12), (.065, -.10), (.065, 0)], "alu_hell", 28, "y", (0, .50, .30))
        b.rbox((0, .47, 1.05), (1.0, .06, .42), "geraet_schwarz", .02, 2)
        for i, x in enumerate((-.36, -.14)):
            b.revolve([(.0005, -.030), (.078, -.030), None, (.078, -.030), (.088, -.030), (.09, 0)], "chrom", 28, "y", (x, .445, 1.08))
            b.revolve([(.0005, -.0315), (.076, -.0315)], "papier", 28, "y", (x, .445, 1.08))
            b.add(Netz().rbox((0, -.033, .025), (.006, .002, .07), "folie_rot", .0006, 1), at(x, .445, 1.08, 0, 0) @ at(0, 0, 0, 0, 0, .8 - i * 1.6))
        b.rbox((.24, .437, 1.12), (.32, .006, .18), "mon_einsatz", .001, 1) if False else quad(b, .08, 1.03, .40, 1.21, .438, "mon_einsatz")
        for k in range(5):
            b.revolve([(.0005, -.02), (.016, -.018), (.018, 0)], ("rettung_gruen", "folie_rot", "gestell_grau", "gestell_grau", "handlauf_gelb")[k], 14, "y", (.10 + k * .07, .44, .92))
        q.add(b, at(0, y0 + .05, 1.0))
    for e in (-1, 1):
        q.rbox((e * 1.07, y0 - .02, .80), (.30, .05, .15), "gestell_schwarz", .01, 1)
        for k, m in enumerate(("ruecklicht_rot", "blinker_orange", "ruecklicht_rot")):
            q.rbox((e * (.98 + k * .09), y0 - .048, .80), (.08, .012, .12), m, .006, 1)
        q.rbox((e * 1.10, y0 - .02, 2.94), (.16, .05, .08), "blaulicht_glas", .015, 2)
        q.rbox((e * .60, y0 - .10, .50), (.10, .22, .10), "gestell_schwarz", .01, 1)
    q.rbox((0, y0 - .16, .50), (2.3, .12, .12), "gestell_schwarz", .015, 1)
    q.rbox((0, y0 - .14, .64), (1.6, .24, .03), "riffelblech", .006, 1)
    kennzeichen(q, at(0, y0 - .012, .82), "SC F 112")
    text(q, "FEUERWEHR", FETT, .15, ROT, at(0, y0 - .003, 2.80), 0, space=.02)
    q.flat([(-.75, y0 - .0015, 2.76), (.75, y0 - .0015, 2.76), (.75, y0 - .0015, 2.95), (-.75, y0 - .0015, 2.95)], WEISS, n=(0, -1, 0))
    for e in (-1, 1):                                            # Aufstiegsleiter
        q.tube([(.92 + e * .13, y0 - .02, 1.05), (.92 + e * .13, y0 - .09, 1.08), (.92 + e * .13, y0 - .09, 3.15), (.92 + e * .13, y0 + .12, 3.32), (.92 + e * .13, y0 + .35, 3.25), (.92 + e * .13, y0 + .35, 3.05)], .015, "alu_hell", 8)
    for k in range(7):
        q.tube([(.79, y0 - .09, 1.22 + k * .28), (1.05, y0 - .09, 1.22 + k * .28)], .013, "alu_hell", 8)
    # Dach: Riffelblech, Leitern, Kasten, Saugschläuche
    q.rbox((0, (y0 + y1) / 2, zt + .008), (2.36, y1 - y0 - .1, .012), "riffelblech", .003, 1)
    for k in range(2):
        leiter(q, at(-.70, y0 + .25, zt + .16 + k * .075), y1 - y0 - .6)
    leiter(q, at(-.18, y0 + .25, zt + .16), y1 - y0 - .3, .38)
    for y in (y0 + .7, y1 - .8):
        q.rbox((-.44, y, zt + .08), (1.0, .06, .10), "gestell_schwarz", .01, 1)
    q.rbox((.62, (y0 + y1) / 2 - .2, zt + .16), (.62, 2.2, .28), "alu_hell", .02, 2)
    q.rbox((.62, (y0 + y1) / 2 - .2, zt + .31), (.66, 2.24, .02), "riffelblech", .004, 1)
    q.tube([(.62, y1 - .5, zt), (.62, y1 - .5, zt + .32)], .05, "alu_hell", 14)
    q.add(Netz().revolve([(.0005, -.50), (.05, -.50), (.06, -.40), (.035, -.36), (.045, 0), (.06, .06), (.0005, .07)], "folie_rot", 20, "y"), at(.62, y1 - .5, zt + .42, math.pi, .10))
    # Lichtmast
    q.rbox((.10, y1 - .25, zt + .12), (.30, .24, .20), "gestell_schwarz", .02, 2)
    for e in (-1, 1):
        q.rbox((.10 + e * .22, y1 - .25, zt + .26), (.24, .10, .16), "geraet_schwarz", .015, 2).rbox((.10 + e * .22, y1 - .197, zt + .26), (.20, .006, .12), "leuchte_aus", .003, 1)
    return K


def drehen(b):
    r = Netz()
    r.add(b, at(0, 0, 0, math.pi))
    return r


def hlf(offen=False):
    F = Lkw(8.6)
    F.blitz = Netz()
    kabine(F, .98, 4.30, 2.86)
    aufbau(F, -4.28, .93, -1.75, offen)
    F.rahmen(-4.2, 4.0)
    F.rad(2.86), F.rad(-1.75, True)
    F.q.rbox((0, .55, .80), (1.0, 1.5, .5), "gestell_schwarz", .03, 1)
    return drehen(F.q), drehen(F.blitz)


def dlk():
    """Drehleiter mit Rettungskorb; Leitersatz liegt nach vorn über dem Fahrerhaus."""
    F = Lkw(9.9)
    F.blitz = Netz()
    q = F.q
    yv = 4.05
    kabine(F, 1.95, yv, yv - 1.44, False, "3")
    y0, y1, yr = -4.55, 1.88, -1.95
    # Unterbau mit flachen Gerätekästen
    s = Schnitt([(0, 1.62), (B2, 1.62, .03), (B2, .62, .02), (0, .62)])
    K = Kasten(s, y0, y1, dict(r=.03), dict(r=.03))
    bogen = [(yr + .64 * math.cos(a), max(.622, RAD + .02 + .64 * math.sin(a))) for a in np.linspace(math.pi + .05, -.05, 25)]
    felder = [(yr + .80, yr + 2.05), (yr + 2.20, y1 - .12), (y0 + .14, yr - .80)]
    loch = []
    for sd in (1, -1):
        loch.append(K.seite_poly(bogen, sd))
        for a, c in felder:
            loch.append(K.seite(a, .74, c, 1.40, .012, sd, 2))
    K.haut(q, ROT, loch, [(K.band(1.44, 1.56, y0 - .1, y1 + .1), WEISS), (K.band(.5, .70, y0 - .1, y1 + .1), GELB)], 0, "kabine_innen", 1.0, (True, True), ((), ()), ((), [(K.stirn_flaeche(-1, [(-1.3, .5), (1.3, .5), (1.3, 1.42), (-1.3, 1.42)], .1), "warn_rotweiss")]))
    for i, l in enumerate(loch):
        q.rim(K.S, l, 0, -.30 if i % 4 == 0 else -.05, "gestell_schwarz" if i % 4 == 0 else "alu_hell", flip=True)
    q.rbox((0, (y0 + y1) / 2, 1.628), (2.4, y1 - y0 - .08, .012), "riffelblech", .003, 1)
    for sd in (1, -1):
        for a, c in felder:
            rollladen(q, at(sd * (B2 - .035), (a + c) / 2, .74, HALF * sd), c - a - .05, .65)
        kr = Netz()
        P = [(yr + r * math.cos(a), RAD + .02 + r * math.sin(a)) for r in (.64, .70) for a in np.linspace(math.pi, 0, 21)]
        x = sd * (B2 + .012)
        kr.flat([(x, p[0], p[1]) for p in P[:21]] + [(x, p[0], p[1]) for p in P[21:][::-1]], "gestell_schwarz", n=(x, 0, 0))
        q.add(kr)
        text(q, "FEUERWEHR", FETT, .10, ROT, at(sd * (B2 + .003), .6, 1.462, HALF * sd), 0, space=.02)
        for y in (y1 - .35, y0 + .45):                             # Abstützungen
            q.rbox((sd * 1.0, y, .55), (.55, .20, .16), "gestell_schwarz", .01, 1)
            q.rbox((sd * 1.18, y, .42), (.12, .12, .18), "stahl_gebuerstet", .01, 1)
            q.rbox((sd * 1.18, y, .33), (.30, .30, .03), "stahl_gebuerstet", .01, 1)
        q.tube([(sd * (B2 - .06), y0 + .3, 1.63), (sd * (B2 - .06), y0 + .3, 2.05), (sd * (B2 - .06), yr - .9, 2.05), (sd * (B2 - .06), yr - .9, 1.63)], .015, "handlauf_gelb", 8)
        q.rbox((sd * 1.07, y0 - .02, .82), (.30, .05, .15), "gestell_schwarz", .01, 1)
        for k, m in enumerate(("ruecklicht_rot", "blinker_orange", "ruecklicht_rot")):
            q.rbox((sd * (.98 + k * .09), y0 - .048, .82), (.08, .012, .12), m, .006, 1)
        q.rbox((sd * 1.10, y0 - .02, 1.52), (.16, .05, .08), "blaulicht_glas", .015, 2)
    kennzeichen(q, at(0, y0 - .012, .82), "SC F 330")
    # Drehkranz und Lafette
    yt = -2.7
    q.revolve([(.0005, 1.63), (.92, 1.63), None, (.92, 1.63), (.92, 1.72), None, (.92, 1.72), (.84, 1.74), None, (.84, 1.74), (.84, 1.80), None, (.84, 1.80), (.0005, 1.80)], "gestell_grau", 48, "z", (0, yt, 0))
    neig = -.014
    for e in (-1, 1):
        wange(q, rounded([(yt - .75, 1.80), (yt + .65, 1.80), (yt + .30, 2.28), (yt - .35, 2.86), (yt - .75, 2.86)], .06, 3), e * .56 - .03, e * .56 + .03, ROT, .008)
        zylinder(q, (e * .44, yt + .62, 1.90), (e * .44, yt + 1.95, 2.42), .055, "gestell_schwarz", 16)
        zylinder(q, (e * .44, yt + 1.95, 2.42), (e * .44, yt + 2.2, 2.52), .035, "chrom", 16)
    q.rbox((0, yt - .62, 2.10), (1.06, .30, .55), "gestell_grau", .03, 2)
    # Bedienstand links am Drehkranz
    b = Netz().rbox((0, 0, .32), (.48, .46, .12), "stuhl_schwarz", .04, 3).rbox((0, .24, .66), (.46, .12, .62), "stuhl_schwarz", .04, 3).rbox((0, 0, .14), (.40, .40, .26), "gestell_schwarz", .02, 1).rbox((0, -.45, .55), (.42, .12, .34), "geraet_schwarz", .03, 2)
    quad(b, -.15, .60, .15, .70, -.388, "schirm_dunkel", n=(0, 1, 0)) if False else None
    for x in (-.12, .12):
        b.tube([(x, -.42, .72), (x, -.40, .84)], .010, "geraet_schwarz", 8).revolve([(.0005, 0), (.022, .01), (.022, .04), (.0005, .05)], "geraet_schwarz", 12, "z", (x, -.40, .83))
    q.add(b, at(-.92, yt - .1, 1.74, math.pi))
    # Leitersatz: vier Fachwerkleitern ineinander
    M = at(0, yt - .55, 2.62, 0, neig)
    La = 7.6
    for k, (w, h, l0, l1) in enumerate(((.98, .46, 0, La), (.84, .40, .15, La + .2), (.70, .34, .30, La + .4), (.56, .28, .45, La + .6))):
        b, z = Netz(), .02 + k * .07
        for e in (-1, 1):
            b.rbox((e * w / 2, (l0 + l1) / 2, z), (.055, l1 - l0, .07), "alu_hell", .006, 1)
            b.rbox((e * w / 2, (l0 + l1) / 2, z + h), (.045, l1 - l0, .045), "alu_hell", .006, 1)
            n = int((l1 - l0) / .62)
            for i in range(n):
                a, c = l0 + (i + .02) * (l1 - l0) / n, l0 + (i + .98) * (l1 - l0) / n
                b.tube([(e * w / 2, a, z + .03), (e * w / 2, (a + c) / 2, z + h)], .015, "alu_hell", 6, False).tube([(e * w / 2, (a + c) / 2, z + h), (e * w / 2, c, z + .03)], .015, "alu_hell", 6, False)
        for i in range(int((l1 - l0) / .30)):
            b.rbox((0, l0 + .15 + i * .30, z), (w, .035, .025), "alu_hell", .006, 1) if k in (0, 3) else None
        q.add(b, M)
    # Rettungskorb vor der Front, nach oben geklappt
    b = Netz()
    P = [(-.95, 0), (.95, 0), (.95, .60), (.70, .90), (-.70, .90), (-.95, .60)]
    extrude(b, P, 0, .05, "riffelblech", at(0, 0, 0, 0, HALF) @ np.diag([1, 1, 1, 1.0]), .006)
    b = Netz().loft([[(x, y, z) for x, y in P] for z in (0, .05)], "riffelblech").loft([[(x * 1.01, y * 1.01, z) for x, y in P] for z in (.05, .30)], ROT, False, False)
    b.loft([[(x * .985, y * .985 + .008, z) for x, y in P][::-1] for z in (.05, .30)], ROT, False, False)
    for z in (.62, 1.05):
        b.tube([(x, y, z) for x, y in P + P[:1]], .019, "alu_hell", 8)
    for x, y in P + [(0, 0), (0, .9), (-.35, .9), (.35, .9)]:
        b.tube([(x, y, .30), (x, y, 1.05)], .016, "alu_hell", 8)
    for x in (-.55, .55):
        b.rbox((x, .93, .72), (.24, .10, .18), "geraet_schwarz", .02, 2).rbox((x, .982, .72), (.20, .006, .14), "leuchte_aus", .003, 1)
    text(b, "SUNROCK", FETT, .17, "schrift_weiss", at(0, .915, .10, math.pi), 0, space=.02)
    q.add(b, at(0, yv + .32, 2.28))
    q.rbox((0, yv + .22, 2.55), (.62, .36, .20), "gestell_grau", .02, 1)
    # Auflage über dem Fahrerhaus
    for e in (-1, 1):
        q.rbox((e * .38, 1.72, 2.35), (.08, .10, 1.3), "gestell_schwarz", .01, 1).tube([(e * .38, 1.72, 2.2), (e * .38, .8, 1.64)], .025, "gestell_schwarz", 8)
    q.rbox((0, 1.72, 2.62), (1.10, .12, .06), "gestell_schwarz", .01, 1)
    F.rahmen(y0 + .1, 3.7)
    F.rad(yv - 1.44), F.rad(yr, True)
    return drehen(q), drehen(F.blitz)
