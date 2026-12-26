"""Was Räume bewohnt aussehen lässt: Aushänge, Jacken, Rucksäcke, Aktenstapel, Automaten, Pokale, Fahnen, Kabel und Personen.
Maße in Metern, Rückseite bei y = 0, Vorderseite nach -y. Alles liegt oder hängt auf echten Flächen."""
from blaukern import *  # noqa: F401,F403


def person(H, art, tut, x, y, deg=0.0, z=0.0, ton=0):
    """Figur aufstellen. deg 0 blickt nach -y (zur Straße), 90 nach +x. Sitzflächen liegen bei 0,47 m."""
    H.extra.setdefault("leute", []).append([art, tut, round(x, 3), round(y, 3), round(z, 3), round(deg, 1), ton])


def geher(H, art, punkte, ton=0):
    """Figur, die zwischen den Punkten hin und her geht. punkte: [[x, y], …]"""
    H.extra.setdefault("leute", []).append([art, "gehen", [[round(float(v), 2) for v in p] for p in punkte], ton])


# ---- Papier und Wand -------------------------------------------------------------------------------------------------
ZETTEL = ("papier", "zettel_gelb", "papier", "zettel_blau", "papier", "zettel_rosa")


def aushang(H, T, w=1.2, h=.9, seed=1, rahmen="alu_hell", grund="kork"):
    """Korktafel mit angepinnten Blättern, Notizzetteln und Fotos; T = Mitte an der Wand."""
    r = random.Random(seed)
    q = Netz()
    extrude(q, rechteck(-w / 2 - .02, -h / 2 - .02, w / 2 + .02, h / 2 + .02), 0, .02, rahmen, None, .004, holes=[rechteck(-w / 2, -h / 2, w / 2, h / 2)])
    q.rbox((0, -.006, 0), (w, .012, h), grund, .001, 1)
    x = -w / 2 + .13
    k = 0
    while x < w / 2 - .10:
        z = h / 2 - .17
        while z > -h / 2 + .12:
            if r.random() < .86:
                quer = r.random() < .25
                a, c = (.297, .21) if quer else (.21, .297)
                klein = r.random() < .22
                if klein:
                    a = c = .076
                M = at(x + r.uniform(-.012, .012), -.0135 - .0006 * (k % 5), z + r.uniform(-.015, .015), 0, 0) @ dreh_y(r.uniform(-.07, .07))
                m = r.choice(ZETTEL[1:]) if klein else "papier"
                q.add(Netz().rbox((0, 0, 0), (a, .0008, c), m, .0002, 1), M)
                if not klein:
                    q.add(Netz().rbox((0, -.0006, c / 2 - .035), (a * .72, .0004, .016), r.choice(("schrift_dunkel", "schild_rot", "schrift_blau")), .0001, 1), M)
                    for i in range(int((c - .09) / .017)):
                        L = a * .76 * (1 if i % 4 != 3 else r.uniform(.3, .8))
                        q.add(Netz().rbox((-(a * .76 - L) / 2, -.0006, c / 2 - .066 - i * .017), (L, .0004, .0042), "schrift_grau", .0001, 1), M)
                q.add(Netz().revolve([(.0005, -.012), (.005, -.011), (.0055, -.004), (.003, 0)], ("folie_rot", "ordner_blau", "ordner_gruen", "handlauf_gelb")[k % 4], 10, "y", (0, 0, c / 2 - .010)), M)
                k += 1
            z -= .34
        x += .25
    H.z("aushang").add(q, T)


def dreh_y(a):
    M = np.eye(4)
    M[0, 0] = M[2, 2] = math.cos(a)
    M[0, 2], M[2, 0] = math.sin(a), -math.sin(a)
    return M


def wimpel(H, p0, p1, farben=("stoff_rot", "stoff_weiss", "ordner_blau", "stoff_gold"), tief=.22):
    """Wimpelkette zwischen zwei Punkten (x, y, z)."""
    p0, p1 = np.array(p0, float), np.array(p1, float)
    L = np.linalg.norm(p1 - p0)
    c = lambda t: p0 + (p1 - p0) * t - np.array([0, 0, tief * 4 * t * (1 - t)])
    q = H.z("aushang")
    q.tube([tuple(c(t)) for t in np.linspace(0, 1, 25)], .003, "papier", 6)
    n = int(L / .24)
    for i in range(n):
        a, b = c((i + .12) / n), c((i + .88) / n)
        s = (a + b) / 2 + [0, 0, -.22]
        for f in (1, -1):
            u = np.cross(b - a, s - a) * f
            q.raw([tuple(a), tuple(b), tuple(s)], [tuple(u / np.linalg.norm(u))] * 3, [(0, 0), (1, 0), (.5, 1)], [(0, 1, 2) if f > 0 else (0, 2, 1)], farben[i % len(farben)])


# ---- Kleidung und Taschen -------------------------------------------------------------------------------------------
def jacke_zivil(mat, futter="stoff_nacht", lang=.72, kapuze=False):
    """Jacke oder Mantel am Haken; Haken bei z = 0."""
    q = Netz()
    R = []
    for z, w, d in ((-.05, .05, .035), (-.08, .12, .055), (-.12, .19, .065), (-.20, .215, .075), (-lang * .6, .20, .085), (-lang, .22, .10)):
        R.append([(w * math.copysign(abs(math.cos(t)) ** .8, math.cos(t)), -.08 + d * math.sin(t) * (1 + .10 * math.sin(6 * t + z * 7)), z + .012 * math.cos(3 * t)) for t in np.arange(30) * TAU / 30])
    q.loft(R, mat, False, True, capmat=futter)
    for e in (-1, 1):
        q.tube([(e * .175, -.08, -.13), (e * .235, -.085, -.26), (e * .245, -.095, -.42), (e * .235, -.115, -.60)], [.060, .056, .050, .044], mat, 14)
        q.rbox((e * .11, -.158, -lang * .72), (.11, .012, .015), futter, .004, 1)
    q.rbox((0, -.158, -lang * .55), (.012, .010, lang * .75), "stahl_gebuerstet", .003, 1)
    if kapuze:
        q.loft([[(.10 * s * math.cos(t), -.12 - .05 * s * math.sin(t), z + .04 * math.sin(t)) for t in np.arange(20) * TAU / 20] for z, s in ((-.06, .9), (-.10, 1.15), (-.17, 1.1), (-.23, .6))], mat, True, True)
    q.tube([(0, -.012, .02), (0, -.03, .03), (0, -.045, .0), (0, -.06, -.05)], .005, "stahl_gebuerstet", 6)
    return q


JACKEN = (("stoff_oliv", .74, True), ("stoff_blau", .70, False), ("stoff_beige", 1.0, False), ("stoff_rot", .68, True), ("stoff_grau", .78, False), ("stoff_senf", .70, True))


def garderobe(H, T, n=6, belegt=(0, 1, 3, 4), hut=True):
    """Hakenleiste mit Jacken, darüber Ablage. T = Wand, z = Höhe der Haken (etwa 1,75)."""
    T = np.asarray(T, float)
    L = n * .22 + .10
    q = Netz().rbox((0, -.012, .02), (L, .024, .14), "platte_hell", .005, 2)
    q.rbox((0, -.13, .22), (L, .24, .022), "platte_hell", .005, 2)
    for e in (-1, 1):
        q.rbox((e * (L / 2 - .05), -.11, .15), (.02, .20, .12), "gestell_schwarz", .004, 1)
    for i in range(n):
        x = -L / 2 + .16 + i * .22
        q.tube([(x, -.024, .02), (x, -.055, .015), (x, -.068, .035)], .006, "stahl_gebuerstet", 8)
        if i in belegt:
            m, l, k = JACKEN[(i * 5 + round(float(T[0, 3] * 3))) % 6]
            H.viel(f"jacke_{m}", lambda m=m, l=l, k=k: jacke_zivil(m, lang=l, kapuze=k), T @ at(x, -.022, .015, .10 * math.sin(i * 7)))
    H.z("aushang").add(q, T)


def rucksack(H, x, y, z=0, rz=0.0, mat="stoff_oliv"):
    def netz():
        q = Netz()
        R = lambda z, w, d, y: [(w * math.copysign(abs(math.cos(t)) ** .55, math.cos(t)), y + d * math.copysign(abs(math.sin(t)) ** .7, math.sin(t)), z) for t in np.arange(28) * TAU / 28]
        q.loft([R(.005, .13, .07, 0), R(.03, .155, .09, 0), R(.22, .16, .095, .005), R(.36, .145, .085, .015), R(.43, .10, .055, .025), R(.445, .05, .03, .03)], mat, True, True)
        q.loft([R(.05, .11, .035, -.095), R(.07, .12, .045, -.10), R(.19, .115, .042, -.10), R(.215, .09, .028, -.09)], mat, True, True)
        q.tube([(-.10, -.144, .185), (.10, -.144, .185)], .004, "stahl_gebuerstet", 6), q.tube([(-.13, -.062, .30), (-.06, -.085, .385), (.06, -.085, .385), (.13, -.062, .30)], .004, "stahl_gebuerstet", 6)
        for e in (-.07, .07):
            q.tube([(e, .095, .38), (e * 1.2, .145, .30), (e * 1.25, .14, .15), (e * 1.2, .09, .06)], [.018, .022, .020, .010], "gestell_schwarz", 8)
        q.tube([(-.03, .03, .44), (-.02, .035, .475), (.02, .035, .475), (.03, .03, .44)], .007, "gestell_schwarz", 8)
        return q
    H.viel("rucksack_" + mat, netz, at(x, y, z, rz))


# ---- Schreibtisch ---------------------------------------------------------------------------------------------------------
def aktenstapel(H, T, n=6, seed=1):
    """Mappen übereinander, leicht verrutscht; einzelne Blätter schauen heraus."""
    art = seed % 3
    def netz():
        r = random.Random(art * 7 + n)
        q, z = Netz(), 0.0
        for i in range(n):
            d = r.uniform(.006, .020)
            M = at(r.uniform(-.014, .014), r.uniform(-.012, .012), z, r.uniform(-.10, .10))
            q.add(Netz().rbox((0, 0, d / 2), (.235, .315, d), ("mappe_sand", "mappe_rot", "mappe_blau", "mappe_gruen", "mappe_sand")[(i + art) % 5], .0025, 1).rbox((.005, .002, d / 2), (.232, .305, d * .62), "papier", .001, 1), M)
            if r.random() < .5:
                q.add(Netz().rbox((r.uniform(-.02, .03), -.02, d + .0006), (.21, .297, .0010), "papier", .0003, 1), M)
                z += .0012
            z += d + .0004
        return q
    H.viel(f"aktenstapel_{art}_{n}", netz, T)


def notizen(H, T):
    """Haftnotizen und Stift, etwa am Rand eines Schreibtischs."""
    def netz():
        q = Netz()
        for i, (x, y, a, m) in enumerate(((0, 0, .1, "zettel_gelb"), (.085, .02, -.15, "zettel_rosa"), (.03, -.09, .3, "zettel_blau"))):
            q.add(Netz().rbox((0, 0, .0006 + .0002 * i), (.076, .076, .0012), m, .0003, 1).rbox((-.004, .012, .0014), (.05, .003, .0004), "schrift_blau", .0001, 1).rbox((-.010, .000, .0014), (.038, .003, .0004), "schrift_blau", .0001, 1), at(x, y, 0, a))
        q.tube([(.02, -.16, .005), (.15, -.12, .005)], .0042, "ordner_blau", 8)
        return q
    H.viel("notizen", netz, T)


def flasche(H, T, mat="flasche_gruen"):
    def netz():
        return Netz().revolve([(.0005, 0), (.034, 0), (.037, .006), (.037, .15), (.030, .19), (.014, .225), (.013, .238), (.016, .239), (.016, .258), (.0005, .260)], mat, 20, "z").revolve([(.0375, .05), (.0375, .13)], "zettel_blau", 20, "z")
    H.viel("flasche_" + mat, netz, T)


def aktenkoffer(H, T):
    def netz():
        q = Netz().rbox((0, 0, .165), (.44, .10, .32), "leder_braun", .018, 3).rbox((0, -.052, .24), (.45, .012, .17), "leder_braun", .008, 2)
        q.tube([(-.07, 0, .32), (-.06, 0, .365), (.06, 0, .365), (.07, 0, .32)], .009, "leder_braun", 8)
        for x in (-.12, .12):
            q.rbox((x, -.062, .17), (.035, .010, .05), "messing", .003, 1)
        return q
    H.viel("aktenkoffer", netz, T)


def verlaengerung(H, punkte, mat="gestell_schwarz"):
    """Kabel am Boden entlang; punkte: (x, y)."""
    H.z("aushang").tube([(x, y, .006) for x, y in punkte], .0045, mat, 6)


# ---- Größere Stücke ----------------------------------------------------------------------------------------------------------
def snackautomat(H, T, farbe="tor_rot", name="KAFFEEPAUSE"):
    """Verkaufsautomat mit Glasfront, sechs Etagen Ware und beleuchtetem Bedienfeld."""
    T = np.asarray(T, float)
    q = Netz()
    q.rbox((0, -.02, .93), (.92, .02, 1.80), farbe, .004, 1)
    for x, w in ((-.45, .03), (.45, .03), (.27, .03)):
        q.rbox((x, -.42, .93), (w, .80, 1.80), farbe, .006, 1)
    q.rbox((0, -.42, 1.82), (.93, .82, .06), farbe, .012, 2).rbox((0, -.42, .06), (.90, .78, .10), "gestell_schwarz", .006, 1).rbox((-.09, -.42, .30), (.70, .76, .40), farbe, .008, 1)
    q.rbox((-.09, -.815, .30), (.52, .02, .16), "gestell_schwarz", .006, 1)                                       # Ausgabeklappe
    q.rbox((.36, -.80, .93), (.17, .04, 1.72), "gestell_schwarz", .008, 1)
    quad(q, .295, 1.28, .425, 1.42, -.8215, "leuchttuerkis"), quad(q, .29, 1.46, .43, 1.70, -.8215, "schirm")
    for i in range(4):
        for k in range(3):
            q.rbox((.32 + k * .04, -.823, 1.20 - i * .045), (.028, .006, .030), "taste_grau", .003, 1)
    q.rbox((.36, -.823, .96), (.07, .008, .015), "stahl_gebuerstet", .002, 1)
    text(q, name, FETT, .085, "schrift_weiss", at(-.09, -.8315, 1.795), .002, space=.01)
    q.rbox((-.09, -.80, 1.755), (.66, .02, .018), "leuchtweiss_hell", .003, 1)
    q.rbox((-.09, -.04, 1.13), (.70, .01, 1.26), "lack_weiss_matt", .002, 1)
    waren = ("tuete_rot", "tuete_gelb", "tuete_blau", "tuete_gruen", "mappe_sand", "flasche_gruen", "tuete_orange")
    for i in range(6):
        z = .53 + i * .205
        q.rbox((-.09, -.41, z), (.70, .72, .010), "stahl_gebuerstet", .002, 1).rbox((-.09, -.772, z + .004), (.70, .008, .03), "gestell_schwarz", .001, 1)
        n = 6 if i > 1 else 7
        for k in range(n):
            x = -.09 - .35 + (k + .5) * .70 / n
            m = waren[(i * 3 + k * 2) % 7]
            q.rbox((x, -.777, z + .004), (.05, .002, .018), "papier", .0004, 1)
            for d in range(2 + (i + k) % 3):
                y = -.70 + d * .13
                if i > 1:                                        # Tüten, oben und unten gekräuselt
                    q.loft([[(x + a * sx, y + b * sy, z + .006 + h) for a, b in rrect(-.045, -.028, .045, .028, .012, 3)] for h, sx, sy in ((0, 1, .15), (.02, 1, .75), (.07, 1.02, 1), (.12, 1, .7), (.145, .98, .12))], m, True, True)
                else:                                            # Dosen
                    q.revolve([(.0005, 0), (.028, 0), (.032, .008), (.032, .105), (.026, .118), (.0005, .116)], m, 18, "z", (x, y, z + .006))
    q.rbox((-.09, -.800, 1.13), (.68, .006, 1.25), "glas_klar", .002, 1)
    H.z("automaten").add(q, T), wand_T(H, T, -.47, -.84, 0, .47, 0, 1.85)
    P = T @ np.array([-.09, -.6, 1.70, 1])
    H.lampe(P[0], P[1], P[2], .35, 2.0)


def pokalregal(H, T, w=1.4, seed=1):
    """Wandbord mit Pokalen, Urkunden und einem Mannschaftsfoto; z der Lage = Bordhöhe."""
    r = random.Random(seed)
    q = Netz()
    for z in (0, .42):
        q.rbox((0, -.13, z), (w, .26, .028), "platte_hell", .005, 2)
        for e in (-1, 1):
            q.rbox((e * (w / 2 - .12), -.12, z - .045), (.02, .22, .065), "gestell_schwarz", .004, 1)
        x = -w / 2 + .12
        while x < w / 2 - .08:
            s = r.uniform(.75, 1.25)
            if r.random() < .72:
                m = r.choice(("messing", "messing", "stahl_gebuerstet", "kupfer"))
                q.rbox((x, -.13, z + .034), (.09 * s, .09 * s, .04), "marmor_dunkel", .004, 1)
                q.revolve([(.0005, .054), (.022 * s, .054), (.008 * s, .075), (.007 * s, .054 + .07 * s), (.018 * s, .054 + .08 * s), (.040 * s, .054 + .12 * s), (.048 * s, .054 + .19 * s), (.052 * s, .054 + .20 * s), (.046 * s, .054 + .195 * s), (.0005, .054 + .12 * s)], m, 24, "z", (x, -.13, z))
                for e in (-1, 1):
                    q.tube([(x + e * .046 * s, -.13, z + .054 + .18 * s), (x + e * .078 * s, -.13, z + .054 + .17 * s), (x + e * .070 * s, -.13, z + .054 + .12 * s), (x + e * .036 * s, -.13, z + .054 + .11 * s)], .004 * s, m, 6)
                x += .13 * s + .05
            else:
                M = at(x + .06, -.06, z + .015, 0, .16)
                q.add(Netz().rbox((0, 0, .11), (.17, .014, .22), "gestell_schwarz", .003, 1).rbox((0, -.0078, .11), (.14, .001, .19), "papier", .0003, 1).rbox((0, -.0086, .15), (.09, .001, .018), "schriftgold", .0003, 1).rbox((0, -.0086, .10), (.10, .001, .006), "schrift_grau", .0003, 1), M)
                x += .24
    H.z("aushang").add(q, T)


def standfahne(H, x, y, rz=0.0, farben=("stoff_rot", "stoff_weiss")):
    """Fahne im Ständer, das Tuch fällt in Falten."""
    q = Netz().revolve([(.0005, 0), (.17, 0), (.17, .02), (.06, .05), (.03, .10), (.022, .20), (.0005, .20)], "messing", 28, "z")
    q.tube([(0, 0, .10), (.10, 0, 2.30)], .014, "eiche", 12).revolve([(.0005, 2.30), (.022, 2.31), (.028, 2.345), (.012, 2.38), (.0005, 2.42)], "messing", 16, "z", (.10, 0, 0))
    for k, m in enumerate(farben):
        a0, a1 = k / len(farben), (k + 1) / len(farben)
        P = [[(.095 - .045 * t + .30 * u * (.35 + .65 * (1 - t) ** .5) * (.4 + .6 * t), .055 * math.sin(u * 13 + t * 2) * (.4 + .6 * t), 2.26 - 1.35 * t - .42 * u) for u in np.linspace(a0, a1, 13)] for t in np.linspace(0, 1, 16)]
        q.grid(np.array(P), m), q.grid(np.array(P), m, flip=True)
    H.z("aushang").add(q, at(x, y, 0, rz)), H.wand(x - .15, y - .15, 0, x + .15, y + .15, 1.2)


def zeitschriften(H, T, n=4, seed=1):
    def netz():
        r = random.Random(seed)
        q = Netz()
        for i in range(n):
            q.add(Netz().rbox((0, 0, .004), (.21, .28, .006), ("tuete_rot", "mappe_blau", "tuete_gelb", "mappe_gruen", "zettel_rosa")[(i + seed) % 5], .0015, 1).rbox((0, .09, .0075), (.17, .045, .0006), "papier", .0002, 1).rbox((.01, -.03, .0075), (.15, .13, .0006), ("schrift_blau", "schrift_dunkel", "mappe_sand")[i % 3], .0002, 1), at((i - n / 2) * .10 + r.uniform(-.02, .02), r.uniform(-.04, .04), i * .0072, r.uniform(-.5, .5)))
        return q
    H.viel(f"zeitschriften_{n}_{seed % 5}", netz, T)


def teppich(H, x0, y0, x1, y1, mat, rand=None, z=.008):
    b = H.z("aushang")
    b.rbox(((x0 + x1) / 2, (y0 + y1) / 2, z / 2), (x1 - x0, y1 - y0, z), rand or mat, .003, 1)
    if rand:
        b.rbox(((x0 + x1) / 2, (y0 + y1) / 2, z / 2 + .0015), (x1 - x0 - .16, y1 - y0 - .16, z), mat, .002, 1)


# ---- Draußen ---------------------------------------------------------------------------------------------------------------
def rad(farbe, korb=False):
    """Stadtrad: Rahmen aus Rohr, Speichenräder, Kette, Schutzbleche, Sattel, Lenker, Ständer. Fahrtrichtung -y, lehnt leicht zur Seite."""
    q = Netz()
    rh, v, h = .345, -.54, .50                                   # Radhalbmesser, Achsen vorn und hinten
    for y in (v, h):
        o = (0, y, rh)
        q.revolve([(rh, -.012), (rh + .010, 0), (rh, .012), (rh - .018, .013), (rh - .022, 0), (rh - .018, -.013), (rh, -.012)][::-1], "gummi", 48, "x", o)
        q.revolve([(rh - .018, -.010), (rh - .018, .010), (rh - .034, .008), (rh - .034, -.008), (rh - .018, -.010)][::-1], "alu_hell", 48, "x", o)
        q.revolve([(.0005, -.045), (.012, -.045), (.022, -.028), (.014, -.022), (.014, .022), (.022, .028), (.012, .045), (.0005, .045)], "stahl_gebuerstet", 14, "x", o)
        for k in range(28):
            a, c = TAU * k / 28, TAU * k / 28 + (.32 if k % 2 else -.32)
            q.tube([((-1) ** (k // 2) * .024, y + .02 * math.cos(c), rh + .02 * math.sin(c)), (0, y + (rh - .034) * math.cos(a), rh + (rh - .034) * math.sin(a))], .0011, "stahl_gebuerstet", 4, False)
        B = [(y + (rh + .03) * math.cos(t), rh + (rh + .03) * math.sin(t)) for t in (np.linspace(.10, 2.6, 15) if y < 0 else np.linspace(-.15, 2.5, 16))]
        q.grid(np.array([[(e * .026, a, c + (.0 if e else .010)) for a, c in B] for e in (-1, 0, 1)]), "gestell_schwarz"), q.grid(np.array([[(e * .026, a, c + (.0 if e else .010)) for a, c in B] for e in (-1, 0, 1)]), "gestell_schwarz", flip=True)
    tret, sitz, kopf, kopfu = (0, .06, .29), (0, .20, .74), (0, -.36, .84), (0, -.385, .70)
    for P, r in (([tret, sitz], .016), ([kopfu, (0, -.20, .42), tret], .019), ([kopf, (0, -.12, .62), (0, .165, .60)], .016), ([kopf, kopfu], .021)):
        q.tube(P, r, farbe, 12)
    for e in (-1, 1):
        q.tube([(e * .010, .06, .29), (e * .055, h, rh)], .009, farbe, 8), q.tube([(e * .012, .19, .69), (e * .055, h, rh)], .008, farbe, 8)
        q.tube([(0, -.385, .70), (e * .045, -.40, .64), (e * .048, v, rh)], .011, farbe, 8)
        q.tube([(0, -.352, .98), (e * .06, -.36, 1.02), (e * .20, -.33, 1.03), (e * .30, -.18, 1.00)], .0105, "stahl_gebuerstet", 10)
        q.tube([(e * .262, -.243, 1.010), (e * .305, -.165, .998)], .016, "leder_braun", 12)
        q.tube([(e * .05, .06, .29), (e * .055, .06 + e * .12, .29 - e * .10)], .008, "stahl_gebuerstet", 8), q.rbox((e * .105, .06 + e * .12, .29 - e * .10), (.09, .07, .02), "gummi", .004, 1)
    q.tube([kopf, (0, -.352, .98)], .012, "stahl_gebuerstet", 10), q.tube([sitz, (0, .225, .86)], .012, "stahl_gebuerstet", 10)
    q.loft([[(w * math.cos(t), y + .0 * t, .885 + d * math.sin(t)) for t in np.arange(14) * TAU / 14] for y, w, d in ((.06, .012, .010), (.10, .022, .016), (.20, .045, .020), (.28, .085, .024), (.325, .080, .022), (.34, .05, .014))], "leder_braun", True, True)
    q.revolve([(.0005, -.004), (.085, -.004), (.085, .004), (.0005, .004)], "stahl_gebuerstet", 32, "x", (.045, .06, .29))
    q.tube([(.045, .06, .375), (.045, h, rh + .035)], .004, "gestell_schwarz", 6), q.tube([(.045, .06, .205), (.045, h, rh - .035)], .004, "gestell_schwarz", 6)
    for e in (-.05, .05):                                        # Gepäckträger
        q.tube([(e, .26, .735), (e, .72, .735)], .005, "gestell_schwarz", 6), q.tube([(e * 1.2, .66, .735), (e * 1.15, h, rh)], .004, "gestell_schwarz", 6)
    for y in (.30, .44, .58, .72):
        q.tube([(-.05, y, .735), (.05, y, .735)], .004, "gestell_schwarz", 6)
    q.rbox((0, -.44, .90), (.05, .04, .06), "gestell_schwarz", .012, 2).rbox((0, -.462, .90), (.038, .006, .045), "lack_weiss_matt", .003, 1).rbox((0, .755, .70), (.06, .02, .035), "folie_rot", .005, 1)
    if korb:
        for z in (.86, .93, 1.00, 1.07):
            q.tube([(x, y - .58, z) for x, y in rrect(-.17 - (z - .86) * .15, -.12, .17 + (z - .86) * .15, .12, .04, 3) + [(-.17 - (z - .86) * .15, -.08)]], .0035, "gestell_schwarz", 5)
        for x, y in rrect(-.17, -.12, .17, .12, .04, 3):
            q.tube([(x, y - .58, .86), (x * 1.18, y - .58, 1.07)], .0025, "gestell_schwarz", 5)
        q.rbox((0, -.58, .862), (.32, .22, .006), "gestell_schwarz", .002, 1)
    q.tube([(-.03, .20, .30), (-.17, .24, .005)], .007, "stahl_gebuerstet", 8)
    return q


def fahrrad(H, x, y, rz=0.0, farbe="rad_gruen", korb=False):
    H.viel("fahrrad_" + farbe, lambda: rad(farbe, korb), at(x, y, 0, rz, 0) @ dreh_y(-.05)), H.wand(x - .25, y - .8, 0, x + .25, y + .8, 1.0) if abs(math.sin(rz)) < .7 else H.wand(x - .8, y - .25, 0, x + .8, y + .25, 1.0)


def blumenkuebel(H, x, y, s=.55, arten=("flower_gazania", "flower_empodium"), farbe="platte_dunkel"):
    """Pflanzkübel mit blühenden Stauden."""
    q = Netz()
    q.loft([[(a * k, b * k, z) for a, b in rrect(-s, -s, s, s, .08, 4)] for z, k in ((0, .86), (.02, .88), (.56, 1.0), (.60, 1.0), (.60, .90), (.50, .89))], farbe, True, False)
    q.flat([(a * .9, b * .9, .53) for a, b in rechteck(-s, -s, s, s)], "erde", n=(0, 0, 1))
    H.z("bau_kuebel").add(q, at(x, y, 0)), H.wand(x - s, y - s, 0, x + s, y + s, .75)
    r = random.Random(int(x * 13 + y * 7))
    for i in range(4):
        for k in range(4):
            H.ding(arten[(i + k) % len(arten)], x + (i - 1.5) * s * .42 + r.uniform(-.05, .05), y + (k - 1.5) * s * .42 + r.uniform(-.05, .05), .53, r.uniform(0, 360), solid=False, scale=r.uniform(1.1, 1.6))
