"""Hotel (Hôtel du Pont Neuf) und Kino (Lumière), Obergeschosse: Gästezimmer, große Suite, Personaletage, Filmarchiv, Wohnung
des Kinobesitzers und die Wendeltreppe vom Foyer bis unters Dach."""
from stockmoebel import *  # noqa: F401,F403
from stockmoebel import _hebel
from stockwerke import T, Y1, t
import kita as ki
import random
import strasse as st

TAU = math.tau


# ---- Hilfen ----------------------------------------------------------------------------------------------------
def ecke(E, wand, klein=True):
    """'l' oder 'r': Lage der Ecke mit der kleineren (klein) bzw. größeren Koordinate, wenn man vor der Wand steht."""
    rechts = E.s * (1 if wand in "NB" else -1)
    return "l" if (rechts > 0) == klein else "r"


def schrift(o, txt, size, x=0, y=0, z=0, mat="messing", font="Limelight", depth=.004, rot=0.0):
    k = f"schrift_{txt}_{size}_{mat}_{font}"
    if k not in h.CACHE:
        h.CACHE[k] = h.text_mesh(txt, size, mat, depth, font)
    o.fix(h.CACHE[k], x, y, z, rot, False)


def ring(r, n=32, cx=0.0, cy=0.0, a0=0.0):
    return [(cx + r * math.cos(a0 + TAU * i / n), cy + r * math.sin(a0 + TAU * i / n)) for i in range(n)]


def dreh(prof, mat, n=20):
    b = MeshBuilder()
    b.lathe(prof, 0, 0, mat, n)
    return b


XACHSE = Matrix.Rotation(HALF, 4, "Y")                       # Drehkörper mit Achse z nach +x legen
VORN = Matrix.Rotation(HALF, 4, "X")                         # Achse z nach -y (zum Betrachter)


class Kreis:
    """Stromkreis mit eigenem Schalter: Wandleuchten, deren Glas beim Ausschalten dunkel wird."""

    def __init__(self, R, name, seite, pos, z=1.08):
        self.R, self.E, self.H = R, R.E, R.E.H
        self.name = f"{R.E.k}{name}"
        o = R.an(seite, pos)
        d = -.006 if R.k["kachel"] else 0

        def platte():
            b = MeshBuilder()
            b.box(-.042, -.009, -.042, .042, 0, .042, "messing")
            return b

        def taste():
            b = MeshBuilder()
            b.box(-.026, -.010, -.026, .026, .004, .026, "lack_weiss")
            return b
        o.fix(piece("schalterplatte_messing", platte, .002), 0, d, z)
        self.n = o.move(piece(f"lichtschalter_{self.name}", taste, .002), 0, d - .010, z, ("kipp", 14))
        self.i = 0

    def licht(self, o, x, y, z, energie=.6, reichweite=3.6):
        p = o.at(x, y, z)
        self.H.lamps.append(["", round(p[0], 3), round(p[1], 3), round(self.E.zt, 3), energie, reichweite, round(self.E.zt - p[2], 3), self.name])

    def glas(self, o, me, x, y, z):
        self.i += 1
        n = f"schirm_zier_{self.name}_{self.i}"
        self.H.put(me, *o.at(x, y, z), o.rot, name=n)
        o.geraet("leuchten", self.n, x, y, z, netz=n, mat="opalglas_aus")

    def wand(self, o, x=0, z=1.75, energie=.6, reichweite=3.6, licht=True):
        """Messingarm mit Opalglas-Tulpe an der Wand."""
        def arm():
            b = MeshBuilder()
            k = dreh([(.050, 0), (.050, .006), (.040, .014), (.018, .020), (.012, .030)], "messing", 24)
            b.add(k, VORN)
            b.tube([(0, -.02, 0), (0, -.07, -.03), (0, -.115, -.03), (0, -.13, .005)], .0075, "messing", 10)
            b.lathe([(.010, .0), (.030, .008), (.036, .022), (.034, .026), (.010, .026)], 0, -.13, "messing", 20)
            return b
        o.fix(piece("wandarm", arm, 0), x, 0, z, solid=False)
        self.glas(o, piece("tulpe", lambda: dreh([(.030, 0), (.046, .02), (.058, .06), (.060, .10), (.074, .145), (.070, .146), (.056, .10), (.054, .06), (.040, .02), (.022, .004)], "opalglas", 24), 0), x, -.13, z + .024)
        if licht:
            self.licht(o, x, -.27, z + .17, energie, reichweite)

    def tisch(self, o, x, y, z, energie=.5, reichweite=3.2, m="messing", gross=1.0):
        """Tischlampe mit Fuß und Glasschirm."""
        g = gross
        o.fix(piece(f"lampenfuss_{m}_{g}", lambda: dreh([(a * g, c * g) for a, c in ((.075, 0), (.078, .008), (.060, .020), (.020, .034), (.014, .06), (.024, .09), (.034, .14), (.026, .19), (.011, .215), (.009, .30), (.004, .31))], m, 24), 0), x, y, z, solid=False)
        self.glas(o, piece(f"lampenschirm_{g}", lambda: dreh([(a * g, c * g) for a, c in ((.135, 0), (.085, .16), (.081, .16), (.131, 0))], "opalglas", 32), 0), x, y, z + .20 * g)
        self.licht(o, x, y, z + .52 * g, energie, reichweite)

    def steh(self, o, x=0, y=0, m="messing", hh=1.62, energie=.8, reichweite=4.5):
        """Stehlampe."""
        o.fix(piece(f"stehlampe_{m}_{hh}", lambda: dreh([(.15, 0), (.152, .012), (.13, .024), (.05, .036), (.018, .06), (.013, .10), (.013, .72), (.022, .735), (.022, .765), (.013, .78), (.012, hh - .12), (.004, hh)], m, 28), 0), x, y, 0)
        self.glas(o, piece("stehschirm", lambda: dreh([(.215, 0), (.13, .24), (.126, .24), (.211, 0)], "opalglas", 36), 0), x, y, hh - .22)
        self.licht(o, x, y, hh + .12, energie, reichweite)


def nummer(o, txt, z=1.62):
    """Zimmernummer: Emailschild mit Messingrand und Messingziffern."""
    def f():
        b = MeshBuilder()
        p = [(.105 * math.copysign(abs(math.cos(a)) ** .62, math.cos(a)), .070 * math.copysign(abs(math.sin(a)) ** .62, math.sin(a))) for a in [TAU * i / 36 for i in range(36)]]
        b.prism(p, [], 0, .008, front(), "lack_schwarz")
        b.sweep(p, [(.006, 0), (.006, .011), (.0, .014), (-.007, .011), (-.007, .006)], front(), "messing", closed=True, smooth=True)
        for s in (-1, 1):
            b.add(dreh([(.005, 0), (.004, .003), (.001, .004)], "messing", 10), Matrix.Translation((s * .088, -.008, 0)) @ VORN)
        return b
    o.fix(piece("nummernschild", f, 0), 0, 0, z, solid=False)
    schrift(o, txt, .092, 0, -.011, z, "messing", "Limelight", .002)


def leuchtkasten(o, txt, z=2.42, w=.62, mat="leuchtgruen", grund="lack_schwarz"):
    def f():
        b = MeshBuilder()
        b.box(-w / 2, -.05, -.09, w / 2, 0, .09, grund)
        b.box(-w / 2 + .012, -.052, -.078, w / 2 - .012, -.05, .078, "lack_anthrazit")
        return b
    o.fix(piece(f"leuchtkasten_{w}_{grund}", f, .004), 0, 0, z, solid=False)
    schrift(o, txt, .115, 0, -.054, z, mat, "BebasNeue", .001)


# ---- Schlafen --------------------------------------------------------------------------------------------------
def _bettzeug(b, w, L, laeufer, seed, akzent, th=.56, kissen=2):
    """Matratze, Decke mit Bettläufer, Kissen. Kopf bei y = -0,12."""
    loft(b, [ellipse_ring(0, -L / 2 - .12, w / 2 * k, L / 2 * k, z, 14, 48) for k, z in ((.98, th - .22), (1, th - .19), (1, th - .04), (.97, th))], "stoff_weiss")
    d = MeshBuilder()
    mo.duvet(d, w, -.72, -L - .11, th, "stoff_weiss", seed, drop=.20)
    for i, f in enumerate(d.f):
        y = sum(d.v[a][1] for a in f) / len(f)
        if -L + .08 < y < -L + .62 and min(d.v[a][2] for a in f) > .30:
            d.m[i] = laeufer
    b.add(d)
    for i in range(kissen):
        px = (i - (kissen - 1) / 2) * w / kissen
        mo.pillow(b, px, -.25, th + .20, min(.70, w * .86), .46, .16, "stoff_weiss", 1.12, (.03, -.04)[i % 2], seed + i)
        mo.pillow(b, px * .96, -.44, th + .16, min(.62, w * .8), .42, .15, "stoff_weiss", .95, (-.05, .04)[i % 2], seed + 5 + i)
    mo.pillow(b, .02, -.62, th + .16, .46, .30, .13, akzent, .9, .05, seed + 9)


def hotelbett(o, w=1.6, stoff="samt_rot", laeufer="stoff_rot", rahmen="messing", hh=1.22, seed=1, breit=None, kissen=2):
    """Boxspringbett mit gepolstertem Kopfteil in senkrechten Kissen; breit = Breite des Kopfteils."""
    B = breit or w + .14

    def f():
        b = MeshBuilder()
        n = max(4, round(B / .19))
        p = B / n
        b.box(-B / 2, -.035, .12, B / 2, 0, hh + .012, "eiche_dunkel")
        for i in range(n):
            x = -B / 2 + (i + .5) * p
            R = lambda k, z, d=.052: ellipse_ring(x, -.035, p / 2 * k - .001, d * k, z, 2.6, 18)
            loft(b, [R(.96, .16), R(1, .20), R(1, hh - .05), R(.94, hh - .02), R(.70, hh - .004)], stoff)
        b.sweep([(B / 2 + .012, .12), (B / 2 + .012, hh + .012), (-B / 2 - .012, hh + .012), (-B / 2 - .012, .12)], [(-.012, 0), (-.012, .052), (.004, .058), (.012, .052), (.012, 0)], front(), rahmen)
        loft(b, [ellipse_ring(0, -1.12, (w / 2 + .02) * k, 1.02 * k, z, 16, 48) for k, z in ((.98, .10), (1, .125), (1, .325), (.985, .345))], stoff)
        for s in (-1, 1):
            for y in (-.22, -2.02):
                b.lathe([(.016, 0), (.026, .10)], s * (w / 2 - .10), y, "messing", 14)
        _bettzeug(b, w, 2.0, laeufer, seed, stoff, .56, kissen)
        return b
    o.fix(piece(f"hotelbett_{w}_{stoff}_{laeufer}_{rahmen}_{hh}_{seed}_{B:.2f}", f, 0))


def himmelbett(o, w=1.8, hoch=2.42, stoff="samt_rot", himmel="stoff_weiss", laeufer="stoff_rot", holz="eiche_dunkel"):
    """Himmelbett mit gedrechselten Pfosten, Kranz und gerafften Vorhängen."""
    X, Y0, YE = w / 2 + .06, -.07, -2.20

    def holzteil():
        b = MeshBuilder()
        for s in (-1, 1):
            for y in (Y0, YE):
                b.box(s * X - .045, y - .045, .0, s * X + .045, y + .045, .62, holz)
                b.lathe([(.040, .62), (.046, .64), (.030, .67), (.036, .72), (.043, .84), (.034, .98), (.024, 1.05), (.034, 1.08), (.024, 1.11), (.030, 1.2), (.022, hoch - .22), (.034, hoch - .19), (.026, hoch - .16), (.036, hoch - .10)], s * X, y, holz, 18)
        for s in (-1, 1):
            b.box(s * X - .02, YE, .26, s * X + .02, Y0, .44, holz)
        b.box(-X, YE - .02, .26, X, YE + .02, .46, holz)
        kopf = [(-X, .5), (X, .5), (X, 1.18)] + [(X - 2 * X * i / 16, 1.18 + .20 * math.sin(math.pi * i / 16) ** .8) for i in range(1, 16)] + [(-X, 1.18)]
        b.prism(kopf, [], .03, .075, front(0), holz)
        k2 = [(p[0] * .88, .62 + (p[1] - .5) * .80) for p in kopf]
        b.prism(k2, [], .072, .094, front(0), stoff, holz)
        b.sweep(k2, [(0, .07), (0, .100), (-.018, .106), (-.03, .09), (-.03, .07)], front(0), "messing", closed=True)
        q = [(-X - .05, YE - .05), (X + .05, YE - .05), (X + .05, Y0 + .05), (-X - .05, Y0 + .05)]
        b.sweep(q, [(0, hoch - .10), (0, hoch), (-.05, hoch), (-.05, hoch - .015), (-.03, hoch - .03), (-.02, hoch - .07), (-.02, hoch - .10)], plan(), holz, closed=True)
        b.box(-X - .05, YE - .05, hoch - .02, X + .05, Y0 + .05, hoch - .012, himmel)
        return b

    def tuch():
        b = MeshBuilder()
        for s in (-1, 1):
            for y, d in ((Y0 - .06, -1), (YE + .06, 1)):     # geraffte Schals an den Pfosten
                def fn(u, v, s=s, y=y, d=d):
                    a = v * (hoch - .30)
                    taille = 1 - .62 * math.exp(-((a - 1.15) / .32) ** 2)
                    br = (.30 * (1 - .25 * v)) * taille
                    n = math.sin(u * TAU * 4.5 + s) * .020 * (.5 + .5 * taille)
                    return s * (X - .005) + n * s, y + d * u * br, hoch - .09 - a
                mo.cloth(b, fn, 40, 22, stoff)
            b.add(dreh([(.030, -.02), (.052, 0), (.030, .02)], "schriftgold", 16), Matrix.Translation((s * X, YE + .055, hoch - .09 - 1.15)))
            b.add(dreh([(.030, -.02), (.052, 0), (.030, .02)], "schriftgold", 16), Matrix.Translation((s * X, Y0 - .055, hoch - .09 - 1.15)))
        L = 2 * (2 * X) + 0
        def blende(p, q, n):                                  # Volant rundum
            def fn(u, v):
                x, y = p[0] + (q[0] - p[0]) * u, p[1] + (q[1] - p[1]) * u
                nx, ny = (q[1] - p[1]), -(q[0] - p[0])
                l = math.hypot(nx, ny)
                f = .012 * math.sin(u * TAU * n) * (.4 + v)
                return x + nx / l * f, y + ny / l * f, hoch - .092 - v * (.15 + .035 * abs(math.sin(u * math.pi * n / 3)))
            mo.cloth(b, fn, n * 8, 4, stoff)
        a, c = X + .046, .046
        blende((-a, YE - c), (a, YE - c), 21)
        blende((a, YE - c), (a, Y0), 24)
        blende((-a, Y0), (-a, YE - c), 24)
        _bettzeug(b, w, 1.98, laeufer, 4, stoff, .62)
        loft(b, [ellipse_ring(0, -1.13, w / 2 * k, 1.0 * k, z, 14, 40) for k, z in ((1, .30), (1, .42))], "stoff_leinen")
        return b
    o.fix(piece(f"himmelbett_{w}_{hoch}", holzteil, .003))
    o.fix(piece(f"himmelbett_tuch_{w}_{hoch}", tuch, 0))


def nachttisch(o, m="eiche_dunkel", w=.42, d=.38, hh=.55, x=0, platte="marmor"):
    """Kleiner Nachttisch auf Messingbeinen mit Schublade und offenem Fach."""
    def f():
        b = MeshBuilder()
        q = .02
        b.box(-w / 2, -d, .16, -w / 2 + q, 0, hh - .02, m)
        b.box(w / 2 - q, -d, .16, w / 2, 0, hh - .02, m)
        b.box(-w / 2 + q, -d + .004, .16, w / 2 - q, 0, .18, m)
        b.box(-w / 2 + q, -d + .02, hh - .20, w / 2 - q, 0, hh - .185, m)
        b.box(-w / 2 + q, -.012, .18, w / 2 - q, 0, hh - .02, m)
        b.box(-w / 2 - .012, -d - .014, hh - .02, w / 2 + .012, 0, hh, platte)
        for s in (-1, 1):
            for y in (-d + .03, -.03):
                b.lathe([(.008, 0), (.013, .16)], s * (w / 2 - .03), y, "messing", 10)
        return b
    o.fix(piece(f"nachttisch_{m}_{w}_{hh}_{platte}", f, .002), x)
    a = w - .046
    o.move(piece(f"nachtlade_{m}_{a:.2f}", lambda: drawer(a, .158, d - .02, m), .0015), x - a / 2, -d + .02, hh - .182, ("zug", 24))


# ---- Zimmereinrichtung ------------------------------------------------------------------------------------------
def schreibtisch(o, w=1.15, m="eiche_dunkel", d=.52, laden=2, platte="lack_schwarz", hh=.76):
    """Schreibtisch mit konischen Beinen, Messingschuhen, Schreibunterlage und Schubladen. Rückseite an der Wand."""
    def f():
        b = MeshBuilder()
        for s in (-1, 1):
            for y in (-d + .045, -.045):
                ki.leg(b, s * (w / 2 - .05), y, s * (w / 2 - .035), y - .0, hh - .13, .012, .021, m)
                b.lathe([(.0135, 0), (.0145, .05), (.0135, .052)], s * (w / 2 - .035) + (s * -.015) * 0, y, "messing", 14)
            b.box(s * (w / 2 - .009) - .009, -d + .01, hh - .145, s * (w / 2 - .009) + .009, -.005, hh - .025, m)
        b.box(-w / 2 + .018, -.02, hh - .145, w / 2 - .018, -.005, hh - .025, m)
        b.box(-w / 2 + .018, -d + .02, hh - .145, w / 2 - .018, -.02, hh - .137, m)
        for i in range(1, laden):
            x = -w / 2 + .018 + (w - .036) * i / laden
            b.box(x - .008, -d + .012, hh - .137, x + .008, -.02, hh - .025, m)
        b.box(-w / 2 - .015, -d - .015, hh - .025, w / 2 + .015, 0, hh, m)
        b.box(-.30, -d + .03, hh, .30, -d + .40, hh + .003, platte)
        return b
    o.fix(piece(f"schreibtisch_{w}_{m}_{d}_{laden}_{platte}_{hh}", f, .002))
    a = (w - .036) / laden - .020
    for i in range(laden):
        x = -w / 2 + .018 + (w - .036) * i / laden + .010
        o.move(piece(f"tischlade_{a:.3f}_{m}", lambda: drawer(a, .106, d - .06, m), .0015), x, -d + .012, hh - .134, ("zug", 26))


def kommode(o, breiten=(.6, .6), arten=("l", "lade"), m="eiche_dunkel", top="marmor", hh=.80, d=.46):
    """Reihe aus Unterschränken mit Türen und Schubladen unter einer Platte; Ursprung Mitte. Liefert die x-Mitten."""
    W, x, out = sum(breiten), -sum(breiten) / 2, []
    for w, a in zip(breiten, arten):
        h.base_unit(o.H, *o.at(x, 0, 0), o.rot, w, hh - .03, d, m, a, .08)
        out.append(x + w / 2)
        x += w

    def f():
        b = MeshBuilder()
        b.box(-W / 2 - .015, -d - .035, 0, W / 2 + .015, 0, .03, top)
        return b
    o.fix(piece(f"kommodenplatte_{W:.2f}_{d}_{top}", f, .004), 0, 0, hh - .03)
    return out


def minibar(o, x, hh=.80):
    """Flaschen im offenen Fach hinter der Tür einer kommode()."""
    z0, z1 = .08 + .020, (hh - .03) * .45 + .020
    for i, f in enumerate(("_bordeaux", "_champagne", "_alsace")):
        o.p("wine_bottles_01", x - .16 + i * .15, -.20, z0, i * 70, only=[f], solid=False, scale=.72)
    for i in range(3):
        o.p("brass_goblets", x - .15 + i * .15, -.22, z1, i * 50, only=["_02"], solid=False, scale=.55)


def koffer(m="leder", w=.62, d=.42, hh=.19):
    """Geschlossener Reisekoffer, liegend, mit Riemen, Beschlägen und Griff. Ursprung Mitte unten."""
    b = MeshBuilder()
    R = lambda k, z: ellipse_ring(0, 0, w / 2 * k, d / 2 * k, z, 9, 40)
    loft(b, [R(.97, 0), R(1, .012), R(1, hh * .55)], m)
    loft(b, [R(1.004, hh * .55), R(1.004, hh * .57)], "messing")
    loft(b, [R(1, hh * .57), R(1, hh - .012), R(.97, hh)], m)
    for s in (-1, 1):
        x = s * w * .28
        for z in (-.0005, hh - .001):
            b.box(x - .016, -d / 2 + .01, z, x + .016, d / 2 - .01, z + .004, "tonne_braun")
        for y in (-d / 2 - .0035, d / 2 - .0005):
            b.box(x - .016, y, .005, x + .016, y + .004, hh - .005, "tonne_braun")
        b.box(x - .022, -d / 2 - .008, hh * .50, x + .022, -d / 2 - .002, hh * .66, "messing")
        for y in (-1, 1):
            b.lathe([(.034, hh - .02), (.034, hh - .004), (.028, hh + .001), (.001, hh + .002)], s * (w / 2 - .036), y * (d / 2 - .036), "messing", 14)
    b.tube([(-.07, -d / 2 - .004, hh * .56), (-.065, -d / 2 - .035, hh * .56), (.065, -d / 2 - .035, hh * .56), (.07, -d / 2 - .004, hh * .56)], .009, "tonne_braun", 10)
    return b


def koffer_offen(o, m="leder", w=.66, d=.44):
    """Offener Koffer mit gefalteter Kleidung; der Deckel klappt zu."""
    def f():
        b = MeshBuilder()
        b.box(-w / 2, -d / 2, 0, w / 2, d / 2, .008, m)
        for a in ((-w / 2, -d / 2, w / 2, -d / 2 + .008), (-w / 2, d / 2 - .008, w / 2, d / 2), (-w / 2, -d / 2 + .008, -w / 2 + .008, d / 2 - .008), (w / 2 - .008, -d / 2 + .008, w / 2, d / 2 - .008)):
            b.box(a[0], a[1], .008, a[2], a[3], .12, m)
        b.sweep(rect(-w / 2, -d / 2, w / 2, d / 2), [(-.003, .112), (-.003, .122), (.010, .122), (.010, .112)], plan(), "messing", closed=True)
        for i, (x, y, l, q, k) in enumerate(((-.17, .02, .27, .36, "stoff_taube"), (.14, .09, .30, .20, "stoff_weiss"), (.14, -.11, .30, .17, "stoff_senf"))):
            for j in range(3):
                loft(b, [ellipse_ring(x + .004 * j, y, l / 2 * r, q / 2 * r, .012 + j * .034 + z, 8, 24) for r, z in ((.95, 0), (1, .008), (1, .022), (.94, .031))], k if j != 1 else "stoff_leinen")
        return b

    def deckel():
        b = MeshBuilder()
        b.box(-w / 2, -d, .052, w / 2, 0, .060, m)
        for a in ((-w / 2, -d, w / 2, -d + .008), (-w / 2, -.008, w / 2, 0), (-w / 2, -d + .008, -w / 2 + .008, -.008), (w / 2 - .008, -d + .008, w / 2, -.008)):
            b.box(a[0], a[1], 0, a[2], a[3], .052, m)
        b.box(-w / 2 + .012, -d + .012, .046, w / 2 - .012, -.012, .0515, "stoff_leinen")
        for s in (-1, 1):
            b.box(s * w * .28 - .016, -d, .060, s * w * .28 + .016, 0, .063, "tonne_braun")
        return b
    o.fix(piece(f"koffer_offen_{m}", f, .002))
    n = o.move(piece(f"kofferdeckel_{m}", deckel, .002), 0, d / 2, .124, ("kipp", 0 - 102))
    return n


def kofferbock(o):
    """Klappbarer Kofferständer mit Gurten; Oberkante 0,48."""
    def f():
        b = MeshBuilder()
        for x in (-.30, .30):
            for s in (-1, 1):
                b.tube([(x + s * .008, s * .20 - .24, .0), (x + s * .008, -s * .20 - .24, .47)], .012, "eiche_dunkel", 10)
        for y in (-.44, -.04):
            b.tube([(-.32, y, .47), (.32, y, .47)], .013, "eiche_dunkel", 10)
            b.tube([(-.30, y, .06), (.30, y, .06)], .009, "eiche_dunkel", 8)
        for x in (-.2, 0, .2):
            b.box(x - .025, -.455, .478, x + .025, -.025, .482, "stoff_ocker")
        return b
    o.fix(piece("kofferbock", f, 0))


def emailschild(o, txt, w, z=2.36, g=.075, grund="k_nacht"):
    """Emailliertes Türschild mit weißer Schrift."""
    def f():
        b = MeshBuilder()
        p = [(x, y) for x, y in ki.rrect(-w / 2, -g, w / 2, g, .03)]
        b.prism(p, [], 0, .007, front(), grund)
        q = [(x, y) for x, y in ki.rrect(-w / 2 + .012, -g + .012, w / 2 - .012, g - .012, .022)]
        b.sweep(q, [(0, .006), (0, .0082), (-.004, .0082), (-.004, .006)], front(), "papier", closed=True)
        return b
    o.fix(piece(f"emailschild_{w}_{g}_{grund}", f, .001), 0, 0, z, solid=False)
    schrift(o, txt, round(g * 1.15, 3), 0, -.009, z, "papier", "BebasNeue", .0006)


def telefon(o, x, y, z, rot=0.0, m="lack_schwarz"):
    """Tischtelefon mit Wählscheibe, greifbar."""
    def f():
        b = MeshBuilder()
        loft(b, [ellipse_ring(0, y_, a, c, z_, 5, 28) for a, c, z_, y_ in ((.105, .085, 0, 0), (.108, .088, .012, 0), (.095, .072, .045, .008), (.065, .045, .085, .022), (.050, .034, .095, .024))], m)
        b.add(dreh([(.040, 0), (.040, .008), (.034, .012), (.014, .013), (.013, .016), (.001, .017)], "messing", 24), Matrix.Translation((0, -.038, .058)) @ Matrix.Rotation(math.radians(48), 4, "X"))
        k = [(-.115, .022, .112), (-.10, .022, .128), (-.05, .022, .134), (.05, .022, .134), (.10, .022, .128), (.115, .022, .112)]
        b.tube(k, .013, m, 12)
        for s in (-1, 1):
            b.add(dreh([(.018, 0), (.028, .012), (.028, .026), (.012, .034)], m, 18), Matrix.Translation((s * .115, .022, .088)))
            b.box(s * .040 - .008, .010, .090, s * .040 + .008, .034, .122, "messing")
        return b
    lose(o, piece("telefon_" + m, f, 0), x, y, z, rot, 1.2)


def servierwagen(o, stoff="stoff_weiss"):
    """Zimmerservice: gedeckter Wagen mit Speiseglocke; Ursprung Mitte."""
    def f():
        b = MeshBuilder()
        for x in (-.36, .36):
            for y in (-.21, .21):
                b.tube([(x, y, .09), (x, y, .74)], .011, "messing", 10)
                b.add(dreh([(.045, -.011), (.048, -.006), (.048, .006), (.045, .011)], "gummi", 18), Matrix.Translation((x, y, .048)) @ XACHSE)
        b.box(-.39, -.24, .74, .39, .24, .76, "eiche_dunkel")
        b.box(-.37, -.22, .24, .37, .22, .255, "eiche_dunkel")
        def tuch(u, v):
            s, r = (u * 2 - 1) * .62, (v * 2 - 1) * .46
            ox, oy = max(abs(s) - .392, 0), max(abs(r) - .242, 0)
            w = .010 * math.sin(s * 40) * min(1, oy * 8) + .010 * math.sin(r * 44) * min(1, ox * 8)
            return math.copysign(min(abs(s), .392) + min(ox, .012) + max(w, -.006), s), math.copysign(min(abs(r), .242) + min(oy, .012) + max(w, -.006), r), .7625 - max(ox, oy)
        mo.cloth(b, tuch, 56, 42, stoff)
        b.tube([(.39, -.17, .70), (.47, -.17, .86), (.47, .17, .86), (.39, .17, .70)], .011, "messing", 10)
        return b
    o.fix(piece("servierwagen_" + stoff, f, 0))
    lose(o, piece("speiseglocke", lambda: dreh([(.135, 0), (.135, .006), (.128, .010), (.122, .045), (.095, .090), (.050, .115), (.012, .122), (.008, .135), (.016, .145), (.014, .157), (.002, .162)], "edelstahl", 32), 0), -.16, 0, .766, 0, .5)
    o.p("tea_set_01", .12, .10, .766, 20, only=["_teapot_01", "_teapot_01_lid"], solid=False)
    o.p("tea_set_01", .14, -.11, .766, 0, only=["_cup_small_01"], mass=.2)
    o.p("wine_bottles_01", .29, .06, .766, 0, only=["_champagne"], mass=.9)


def barwagen(o):
    """Barwagen aus Messing und Glas mit losen Flaschen und Kelchen; Ursprung Mitte."""
    def f():
        b = MeshBuilder()
        for x in (-.36, .36):
            b.tube([(x, -.20, .07), (x, -.20, .80), (x, -.17, .84), (x, .17, .84), (x, .20, .80), (x, .20, .07)], .010, "messing", 12)
            for y in (-.20, .20):
                b.add(dreh([(.052, -.012), (.056, -.006), (.056, .006), (.052, .012)], "gummi", 22), Matrix.Translation((x, y, .056)) @ XACHSE)
                b.add(dreh([(.030, -.014), (.030, .014)], "messing", 16), Matrix.Translation((x, y, .056)) @ XACHSE)
        for z in (.22, .70):
            b.box(-.352, -.192, z, .352, .192, z + .008, "glas" if z > .5 else "spiegel")
            for q in (z + .004, z + .055):
                b.tube([(-.36, -.20, q), (.36, -.20, q)], .006, "messing", 8)
                b.tube([(-.36, .20, q), (.36, .20, q)], .006, "messing", 8)
                for x in (-.36, .36):
                    b.tube([(x, -.20, q), (x, .20, q)], .006, "messing", 8)
        return b
    o.fix(piece("barwagen", f, 0))
    for i, (x, y, k) in enumerate(((-.26, .09, "_bordeaux"), (-.13, .10, "_burgundy"), (.0, .09, "_alsace"), (.26, .08, "_champagne"))):
        o.p("wine_bottles_01", x, y, .710, i * 77, only=[k], mass=.9)
    for i, x in enumerate((-.20, .02, .22)):
        o.p("brass_goblets", x, -.09, .710, i * 60, only=["_03"], mass=.25, scale=.75)
    for i, x in enumerate((-.24, -.08, .10)):
        o.p("wine_bottles_01", x, .02, .230, i * 50, only=["_burgundy", "_bordeaux", "_alsace"][i:i + 1], solid=False)


def kamin(o, w=1.40, m="marmor", hh=1.12, deco=False):
    """Marmorkamin mit Feuerstelle, Holzscheiten und Glut; Ursprung Mitte an der Wand."""
    def f():
        b = MeshBuilder()
        a = w / 2
        for s in (-1, 1):
            if deco:
                for i, (x, d) in enumerate(((a - .30, .16), (a - .20, .20), (a - .10, .24))):
                    b.box(min(s * x, s * (x + .10)), -d, 0, max(s * x, s * (x + .10)), 0, hh - .10 - .10 * (2 - i) * 0, m if i != 1 else "marmor_dunkel")
            else:
                b.box(min(s * (a - .26), s * a), -.20, 0, max(s * (a - .26), s * a), 0, hh - .10, m)
                b.sweep(rect(s * (a - .13) - .085, .16, s * (a - .13) + .085, hh - .30), [(0, .195), (0, .212), (-.014, .218), (-.026, .204), (-.026, .195)], front(), m, closed=True)
                b.box(min(s * (a - .27), s * (a + .01)), -.22, 0, max(s * (a - .27), s * (a + .01)), 0, .10, m)
        i0 = a - (.30 if deco else .26)
        b.box(-i0, -.18, hh - .34, i0, 0, hh - .10, m)
        b.sweep([(-a - .0, -.0), (-a - .0, -.24), (a + .0, -.24), (a + .0, -.0)], [(0, hh - .10), (.03, hh - .085), (.045, hh - .05), (.045, hh - .045), (-.0, hh - .045)], plan(), m)
        b.box(-a - .06, -.31, hh - .045, a + .06, 0, hh, m)
        b.box(-i0, -.02, 0, i0, -.004, hh - .34, "schmiedeeisen")
        for s in (-1, 1):
            b.box(min(s * i0, s * (i0 - .015)), -.18, 0, max(s * i0, s * (i0 - .015)), -.02, hh - .34, "ziegel_dunkel")
        b.box(-a - .05, -.62, 0, a + .05, 0, .022, "marmor_dunkel")
        for x in (-.18, .18):
            b.tube([(x, -.05, .09), (x, -.26, .09), (x, -.28, .20)], .010, "schmiedeeisen", 8)
            for y in (-.07, -.24):
                b.tube([(x, y, .02), (x, y, .09)], .009, "schmiedeeisen", 8)
        for x0, y0, z0, x1, y1, z1, r in ((-.27, -.10, .14, .26, -.12, .145, .045), (-.24, -.20, .14, .27, -.19, .14, .042), (-.20, -.13, .21, .22, -.17, .225, .040)):
            b.tube([(x0, y0, z0), (x1, y1, z1)], r, "fachwerk", 12)
        r = random.Random(3)
        for i in range(26):
            x, y = r.uniform(-.26, .26), r.uniform(-.26, -.05)
            s = r.uniform(.012, .026)
            b.box(x - s, y - s, .022, x + s, y + s, .022 + s * 1.3, "leuchtrot" if i % 3 else "schmiedeeisen")
        return b
    o.fix(piece(f"kamin_{w}_{m}_{hh}_{deco}", f, .003))


def spiegel_sonne(o, z=1.7, r=.30):
    """Sonnenspiegel mit Messingstrahlen."""
    def f():
        b = MeshBuilder()
        for i in range(48):
            a = TAU * i / 48
            l = r * (1.62, 1.28, 1.45, 1.28)[i % 4]
            w = .010
            c, s = math.cos(a), math.sin(a)
            b.prism([(c * r - s * w, s * r + c * w), (c * r + s * w, s * r - c * w), (c * l + s * .002, s * l - c * .002), (c * l - s * .002, s * l + c * .002)], [], .006, .012, front(), "messing")
        b.sweep(ring(r, 48), [(.015, 0), (.015, .02), (.0, .030), (-.02, .022), (-.02, .006)], front(), "messing", closed=True, smooth=True)
        b.prism(ring(r - .01, 48), [], .004, .010, front(), "spiegel")
        return b
    o.fix(piece(f"sonnenspiegel_{r}", f, 0), 0, 0, z, solid=False)


def doppelwaschtisch(o, w=1.5, m="lack_schwarz"):
    """Marmorwaschtisch mit zwei Becken, Messinggestell, Hähnen und Spiegeln."""
    def f():
        b = MeshBuilder()
        d, z = .54, .86
        becken = [ellipse_ring(s * w * .25, -.29, .21, .155, 0, 3, 32) for s in (-1, 1)]
        b.prism(rect(-w / 2, -d, w / 2, 0), [[p[:2] for p in q] for q in becken], z - .045, z, plan(), "marmor")
        b.box(-w / 2, -.02, z, w / 2, 0, z + .10, "marmor")
        for s in (-1, 1):
            loft(b, [ellipse_ring(s * w * .25, -.29, .222 * k, .167 * k, zz, 3, 32) for k, zz in ((1, z - .03), (.94, z - .10), (.70, z - .155), (.2, z - .165))][::-1], "porzellan", True, False)
            loft(b, [ellipse_ring(s * w * .25, -.29, .208 * k, .153 * k, zz, 3, 32) for k, zz in ((1, z - .03), (.93, z - .095), (.66, z - .145), (.1, z - .150))], "porzellan", False, True)
            b.lathe([(.020, z - .149), (.018, z - .145), (.002, z - .144)], s * w * .25, -.29, "messing", 14)
            b.tube([(s * w * .25, -.08, z), (s * w * .25, -.08, z + .16), (s * w * .25, -.11, z + .20), (s * w * .25, -.20, z + .19), (s * w * .25, -.22, z + .15)], .012, "messing", 12)
            for y in (-d + .03, -.03):
                b.tube([(s * (w / 2 - .03), y, 0), (s * (w / 2 - .03), y, z - .045)], .014, "messing", 12)
            b.tube([(s * (w / 2 - .03), -d + .03, .22), (s * (w / 2 - .03), -.03, .22)], .009, "messing", 8)
        b.box(-w / 2 + .03, -d + .03, .215, w / 2 - .03, -.03, .235, "marmor")
        for y in (-d + .03,):
            b.tube([(-w / 2 + .03, y, .72), (w / 2 - .03, y, .72)], .009, "messing", 10)
        return b
    o.fix(piece(f"doppelwaschtisch_{w}", f, .002), 0, -.013)
    for s in (-1, 1):
        n = o.move(piece("hahn", _hebel, 0), s * w * .25 + .10, -.095, .862, ("dreh", 75))
        o.move(piece("hahn", _hebel, 0), s * w * .25 - .10, -.095, .862, ("dreh", -75))
        o.geraet("wasser", n, s * w * .25, -.233, 1.005, l=.29)
        o.fix(piece("badspiegel_oval", _ovalspiegel, 0), s * w * .25, -.014, 1.62, solid=False)


def _ovalspiegel():
    b = MeshBuilder()
    p = [(.27 * math.cos(TAU * i / 48), .40 * math.sin(TAU * i / 48)) for i in range(48)]
    b.prism(p, [], .004, .012, front(), "spiegel")
    b.sweep(p, [(.014, 0), (.014, .020), (.0, .028), (-.016, .020), (-.016, .008)], front(), "messing", closed=True, smooth=True)
    return b


def handtuecher(m="stoff_weiss", n=4, w=.34, d=.25, seed=0):
    """Stapel gefalteter Handtücher, Ursprung Mitte unten."""
    b, r = MeshBuilder(), random.Random(seed)
    for i in range(n):
        x, y, a = r.uniform(-.008, .008), r.uniform(-.008, .008), .05
        for j in range(2):
            loft(b, [ellipse_ring(x, y + (.004 if j else 0), w / 2 * k, d / 2 * k, i * a + j * a / 2 + z, 7, 14) for k, z in ((.96, 0), (1, .006), (1, .018), (.96, .0245))], m)
    return b


def rolle(m="stoff_weiss", l=.30, r=.055):
    """Gerolltes Handtuch, liegend entlang x."""
    b = MeshBuilder()
    k = dreh([(r * .55, -l / 2 + .004), (r * .9, -l / 2), (r, -l / 2 + .008), (r, l / 2 - .008), (r * .9, l / 2), (r * .55, l / 2 - .004)], m, 20)
    b.add(k, Matrix.Translation((0, 0, r)) @ XACHSE)
    return b


def papierhalter(o, x=0, z=.72):
    def f():
        b = MeshBuilder()
        b.tube([(-.075, 0, 0), (-.075, -.07, 0), (.075, -.07, 0)], .006, "messing", 10)
        b.add(dreh([(.030, 0), (.035, .008), (.010, .012)], "messing", 16), Matrix.Translation((-.075, 0, 0)) @ VORN)
        b.add(dreh([(.020, -.05), (.052, -.05), (.052, .05), (.020, .05)], "papier", 24), Matrix.Translation((0, -.07, -.0)) @ XACHSE)
        b.box(-.05, -.123, -.16, .05, -.1215, 0, "papier")
        return b
    o.fix(piece("papierhalter", f, 0), x, 0, z, solid=False)


def bademantel(o, m="stoff_weiss", z=1.72):
    """Bademantel am Doppelhaken."""
    def f():
        b = MeshBuilder()
        from stockmoebel import _jacke
        b.add(dreh([(.035, 0), (.035, .008), (.012, .014), (.010, .05), (.016, .06), (.002, .064)], "messing", 18), Matrix.Translation((0, 0, z)) @ VORN)
        _jacke(b, 0, z + .005, m, 2.0, 1.22)
        return b
    o.fix(piece(f"bademantel_{m}", f, 0), solid=False)


# ---- Personaletage -----------------------------------------------------------------------------------------------
def spinde(o, n=4, m="lack_petrol", w=.32):
    """Metallspinde mit Türen, Lüftungsschlitzen und Nummern; Ursprung Mitte."""
    d, hh = .46, 1.82

    def korpus():
        b = MeshBuilder()
        for i in range(n + 1):
            x = -n * w / 2 + i * w
            b.box(x - .004, -d, .10, x + .004, 0, hh, m)
        for z in (.10, 1.50, hh - .008):
            b.box(-n * w / 2, -d + (.02 if z == 1.50 else 0), z, n * w / 2, 0, z + .008, m)
        b.box(-n * w / 2, -.008, .10, n * w / 2, 0, hh, m)
        for i in range(n + 1):
            for y in (-d + .02, -.02):
                b.box(-n * w / 2 + i * w - .012, y - .012, 0, -n * w / 2 + i * w + .012, y + .012, .10, "lack_schwarz")
        for i in range(n):
            x = -n * w / 2 + (i + .5) * w
            b.tube([(x - w / 2, -d / 2, 1.42), (x + w / 2, -d / 2, 1.42)], .007, "edelstahl", 8)
            if i % 2:
                b.tube([(x, -d / 2, 1.44), (x, -d / 2, 1.39), (x, -d / 2 + .16, 1.32), (x, -d / 2 - .16, 1.32), (x, -d / 2, 1.39)], .004, "edelstahl", 6)
                b.prism([(-d / 2 - .17, 1.31), (-d / 2 - .05, 1.38), (-d / 2 + .05, 1.38), (-d / 2 + .17, 1.31), (-d / 2 + .16, .62), (-d / 2 - .16, .62)], [], x - .03, x + .03, side(), ("stoff_weiss", "stoff_taube", "stoff_rot")[i // 2 % 3])
        return b

    def tuer():
        b = MeshBuilder()
        a = w - .010
        b.box(.004, -.016, 0, a, 0, hh - .112, m)
        for z0 in (.12, 1.42):
            for j in range(5):
                b.box(a * .28, -.0185, z0 + j * .035, a * .72, -.015, z0 + j * .035 + .012, "lack_schwarz")
        b.box(a - .055, -.024, .80, a - .030, -.014, .92, "edelstahl")
        b.box(a - .050, -.040, .85, a - .035, -.022, .865, "edelstahl")
        b.box(a * .34, -.019, 1.27, a * .66, -.015, 1.33, "papier")
        return b
    o.fix(piece(f"spinde_{n}_{m}_{w}", korpus, .001))
    for i in range(n):
        x = -n * w / 2 + i * w + .002
        o.move(piece(f"spindtuer_{m}_{w}", tuer, .001), x, -d - .002, .106, ("dreh", -95))


def mangel(o, w=1.5):
    """Heißmangel: Walzen drehen sich auf E, der Motor läuft an."""
    def f():
        b = MeshBuilder()
        for s in (-1, 1):
            x = s * (w / 2 - .09)
            b.prism([(-.62, .0), (-.02, .0), (-.02, 1.12), (-.12, 1.26), (-.40, 1.26), (-.52, 1.12), (-.62, .70)], [], x - .09, x + .09, side(), "lack_creme")
            b.prism([(-.50, .72), (-.14, .72), (-.14, 1.08), (-.24, 1.16), (-.42, 1.16), (-.50, 1.06)], [], x + s * .088, x + s * .098, side(), "lack_petrol")
        b.box(-w / 2 + .18, -.60, .16, w / 2 - .18, -.06, .60, "lack_creme")
        b.box(-w / 2 + .18, -.72, .72, w / 2 - .18, -.50, .745, "edelstahl")
        b.box(-w / 2 + .18, -.44, 1.10, w / 2 - .18, -.10, 1.24, "lack_creme")
        b.tube([(-w / 2 + .20, -.70, .86), (w / 2 - .20, -.70, .86)], .012, "lack_rot", 10)
        for s in (-1, 1):
            b.tube([(s * (w / 2 - .20), -.70, .86), (s * (w / 2 - .20), -.56, .90)], .009, "edelstahl", 8)
        for i in range(3):
            b.add(dreh([(.022, 0), (.022, .012), (.016, .018)], ("lack_rot", "lack_gruen", "edelstahl")[i], 16), Matrix.Translation((w / 2 - .09, -.575, .98 - i * .0)) @ Matrix.Translation(((i - 1) * .05, 0, 0)) @ VORN)
        def tuch(u, v):
            a = v * 1.0
            return (u - .5) * (w - .56), -.40 - min(a, .30) * 1.0 - .0, .775 + .010 * math.sin(u * 30) * a - max(a - .30, 0) * .62
        mo.cloth(b, tuch, 30, 20, "stoff_weiss")
        return b

    def walze():
        b = MeshBuilder()
        l = w - .37
        b.add(dreh([(.03, -l / 2), (.115, -l / 2), (.118, -l / 2 + .004), (.118, l / 2 - .004), (.115, l / 2), (.03, l / 2)], "stoff_leinen", 32), XACHSE)
        b.box(-l / 2 + .01, -.003, .1165, l / 2 - .01, .003, .1195, "stoff_ocker")
        return b
    o.fix(piece(f"mangel_{w}", f, .003))
    n = o.move(piece("mangelwalze", walze, 0), 0, -.36, .90, ("kipp", 720))
    o.geraet("klang", n, 0, -.3, .9, datei="motor")


def waeschewagen(o, seed=0, m="stoff_leinen", voll=True):
    """Wäschewagen: Segeltuchwanne im Stahlrahmen auf Rollen, Ursprung Mitte."""
    def f():
        b = MeshBuilder()
        x, y = .42, .28
        for z in (.18, .82):
            b.tube([(-x, -y, z), (x, -y, z), (x, y, z), (-x, y, z), (-x, -y, z)], .012, "edelstahl", 10)
        for a in (-1, 1):
            for c in (-1, 1):
                b.tube([(a * x, c * y, .09), (a * x, c * y, .82)], .012, "edelstahl", 10)
                b.add(dreh([(.042, -.012), (.045, -.006), (.045, .006), (.042, .012)], "gummi", 18), Matrix.Translation((a * x, c * y, .045)) @ XACHSE)
                b.tube([(a * x - .02, c * y, .045), (a * x + .02, c * y, .045)], .008, "edelstahl", 8)
        loft(b, [ellipse_ring(0, 0, (x - .01) * k, (y - .01) * k, z, 9, 40) for k, z in ((.86, .22), (.93, .30), (.97, .60), (1.0, .82), (1.04, .83), (1.05, .74))], m, True, False)
        loft(b, [ellipse_ring(0, 0, (x - .02) * k, (y - .02) * k, z, 9, 40) for k, z in ((1.0, .82), (.94, .60), (.9, .50 if voll else .26))], m, False, True)
        if voll:
            r = random.Random(seed)
            for i in range(9):
                mo.pillow(b, r.uniform(-.22, .22), r.uniform(-.12, .12), .60 + i * .034, r.uniform(.30, .46), r.uniform(.22, .32), .16, ("stoff_weiss", "stoff_weiss", "stoff_leinen", "stoff_taube")[i % 4], r.uniform(-.5, .5), r.uniform(0, 3), seed + i)
        return b
    o.fix(piece(f"waeschewagen_{seed}_{m}_{voll}", f, 0))


def buegelbrett(o, m="stoff_taube"):
    """Bügelbrett mit Bügeleisen, Brett entlang x."""
    def f():
        b = MeshBuilder()
        p = [(-.62, -.17), (.30, -.17), (.48, -.13), (.60, -.06), (.63, 0), (.60, .06), (.48, .13), (.30, .17), (-.62, .17)]
        b.prism(p, [], .855, .885, plan(), m)
        b.prism([(x * .985, y * .96) for x, y in p], [], .845, .856, plan(), "edelstahl")
        for s in (-1, 1):
            b.tube([(-.42, s * .13, .02), (.30, s * .10, .845)], .011, "edelstahl", 10)
            b.tube([(.42, s * .15, .02), (-.34, s * .12, .845)], .011, "edelstahl", 10)
        for x, y in ((-.42, .17), (.42, .19)):
            b.tube([(x, -y, .015), (x, y, .015)], .013, "gummi", 10)
        return b

    def eisen():
        b = MeshBuilder()
        p = [(-.10, -.05), (.02, -.055), (.08, -.035), (.125, 0), (.08, .035), (.02, .055), (-.10, .05)]
        b.prism(p, [], 0, .012, plan(), "edelstahl")
        b.prism([(x * .94, y * .9) for x, y in p], [], .012, .055, plan(), "lack_wein")
        b.tube([(-.085, 0, .05), (-.080, 0, .115), (.03, 0, .115), (.045, 0, .05)], .012, "lack_schwarz", 12)
        return b
    o.fix(piece("buegelbrett_" + m, f, .002))
    lose(o, piece("buegeleisen", eisen, .003), -.42, 0, .887, .2, 1.4)


def trockner(o):
    """Klappbarer Wäscheständer mit Tüchern."""
    def f():
        b = MeshBuilder()
        for x in (-.55, .55):
            for s in (-1, 1):
                b.tube([(x, s * .28, .0), (x, -s * .28, .98)], .010, "edelstahl", 8)
        for i in range(8):
            y = -.28 + i * .08
            b.tube([(-.55, y, .98), (.55, y, .98)], .005, "edelstahl", 6)
        for i, (y, x0, w, m) in enumerate(((-.28, -.50, .42, "stoff_weiss"), (-.28, .02, .46, "stoff_leinen"), (-.04, -.42, .80, "stoff_weiss"), (.20, -.48, .44, "stoff_taube"), (.20, .04, .40, "stoff_weiss"))):
            y = round((y + .28) / .08) * .08 - .28
            def fn(u, v, y=y, x0=x0, w=w, i=i):
                a = v * 1.24 - .62
                return x0 + u * w, y + math.copysign(.012, a) * min(1, abs(a) * 20) + .006 * math.sin(u * 17 + i), .988 - abs(a) + (.004 if abs(a) < .02 else 0)
            mo.cloth(b, fn, 16, 26, m)
        return b
    o.fix(piece("trockner", f, 0))


def schwerlast(o, w=1.2, hh=2.1, n=5, d=.45, m="lack_anthrazit", brett="eiche"):
    """Offenes Stahlregal mit Holzböden; Ursprung Mitte, liefert die Bodenhöhen."""
    zs = [.10 + i * (hh - .16) / (n - 1) for i in range(n)]

    def f():
        b = MeshBuilder()
        for s in (-1, 1):
            for y in (-d, -.03):
                b.box(s * (w / 2 - .015) - .015, y, 0, s * (w / 2 - .015) + .015, y + .03, hh, m)
            b.tube([(s * (w / 2 - .015), -d + .03, .14), (s * (w / 2 - .015), -.03, hh * .55)], .005, m, 6)
        for z in zs:
            for y in (-d + .002, -.028):
                b.box(-w / 2 + .03, y, z - .045, w / 2 - .03, y + .026, z - .012, m)
            b.box(-w / 2 + .002, -d + .032, z - .012, w / 2 - .002, -.032, z, brett)
        return b
    o.fix(piece(f"schwerlast_{w}_{hh}_{n}_{d}_{m}_{brett}", f, .0015))
    return zs


def waescheregal(o, w=1.2, hh=2.1, n=5, seed=0, farben=("stoff_weiss", "stoff_weiss", "stoff_leinen", "stoff_taube")):
    """Stahlregal voller gefalteter Wäsche; einige Stapel sind greifbar."""
    r = random.Random(seed)
    for k, z in enumerate(schwerlast(o, w, hh, n)):
        x = -w / 2 + .23
        frei = (hh - .16) / (n - 1) - .10 if k < n - 1 else .30
        while x < w / 2 - .18:
            m, c = r.choice(farben), max(2, min(int(frei / .05), r.randint(3, 7)))
            if r.random() < .86:
                me = piece(f"handtuecher_{m}_{c}_{seed % 3}", lambda: handtuecher(m, c, .33, .30, seed), 0)
                if k in (1, 2) and r.random() < .4:
                    lose(o, me, x, -.23, z + .001, r.uniform(-.05, .05), .2 * c)
                else:
                    o.fix(me, x, -.23, z, r.uniform(-.05, .05), False)
            x += .37


# ---- Kino --------------------------------------------------------------------------------------------------------
def _dose(b, M, mat, n=18, r=.180, d=.042, zettel=None):
    k = MeshBuilder()
    k.lathe([(r - .004, 0), (r, .003), (r, d - .010), (r + .003, d - .008), (r + .003, d - .001), (r - .004, d)], 0, 0, mat, n)
    if zettel:
        k.prism([(zx * math.cos(a), zx * math.sin(a)) for zx, a in ((r + .0045, -.22), (r + .0045, 0), (r + .0045, .22), (r - .01, .22), (r - .01, -.22))], [], .006, d - .013, plan(), zettel)
    b.add(k, M)


def filmdose(o, x, y, z, rot=0.0, m="edelstahl", z2="papier"):
    """Filmdose, liegend und greifbar. Höhe 0,042."""
    lose(o, piece(f"filmdose_{m}_{z2}", lambda: _einzeldose(m, z2), 0), x, y, z, rot, 1.4)


def _einzeldose(m, z2):
    b = MeshBuilder()
    _dose(b, Matrix.Rotation(-HALF, 4, "Z"), m, 32, zettel=z2)
    b.prism(ring(.07, 24), [ring(.028, 16)[::-1]], .0415, .0428, plan(), z2)
    return b


def _regaldose(b, x, y, z, mat, zettel, offen):
    """Stehende Dose im Regal: nur der sichtbare vordere Bogen, dafür fein gerundet; offen = freie Stirnflächen (links, rechts)."""
    r, d, n = .180, .042, 16
    w = [math.radians(-28 + 236 * i / n) for i in range(n + 1)]                         # 90° = vorn (-y)
    P = lambda rr, a, xx: (x + xx, y - rr * math.sin(a), z + rr * math.cos(a) * -1)
    pro = [(r - .004, 0), (r, .003), (r, d - .012), (r + .003, d - .010), (r + .003, d - .001), (r - .004, d)]
    for i in range(n):
        for (r0, x0), (r1, x1) in zip(pro, pro[1:]):
            b.face([P(r0, w[i], x0), P(r0, w[i + 1], x0), P(r1, w[i + 1], x1), P(r1, w[i], x1)][::-1], mat)
    if offen[0]:
        b.face([P(r - .004, a, 0) for a in w][::-1], mat)
    if offen[1]:
        b.face([P(r - .004, a, d) for a in w], mat)
    if zettel:
        q = [math.radians(76 + 28 * i / 3) for i in range(4)]
        for i in range(3):
            b.face([P(r + .0015, q[i], .005), P(r + .0015, q[i + 1], .005), P(r + .0015, q[i + 1], d - .014), P(r + .0015, q[i], d - .014)][::-1], zettel)


def _stirn(b, x, y, z, mat, r=.176):
    w = [math.radians(-28 + 236 * i / 16) for i in range(17)]
    b.face([(x, y - r * math.sin(a), z - r * math.cos(a)) for a in w], mat)


def dosenstapel(o, x, y, z, n, farben, zettel=("papier", "k_senf", "lack_rot")):
    """Stapel aus Filmdosen: unten fest, die oberste greifbar."""
    f = [(farben[i % len(farben)], zettel[i % len(zettel)]) for i in range(n)]

    def g():
        b = MeshBuilder()
        for i, (m, q) in enumerate(f[:-1]):
            b.add(_einzeldose(m, q), Matrix.Translation((.004 * math.sin(i * 5), .004 * math.cos(i * 3), i * .043)) @ Matrix.Rotation(i * .8, 4, "Z"))
        return b
    o.fix(piece("dosenstapel_" + "_".join(m + q for m, q in f[:-1]), g, 0), x, y, z)
    filmdose(o, x, y, z + (n - 1) * .043 + .003, 1.1, *f[-1])


def filmregal(o, w=1.0, hh=2.24, n=5, seed=0, voll=.86, d=.42):
    """Archivregal mit stehenden Filmdosen und Rückenzetteln; Ursprung Mitte."""
    ZS = schwerlast(o, w, hh, n, d, "lack_anthrazit", "lack_grau")

    def f():
        b, r = MeshBuilder(), random.Random(seed)
        for k, z in enumerate(ZS[:-1]):
            x, ende, letzte = -w / 2 + .045, -9, None
            while x < w / 2 - .09:
                if r.random() < voll:
                    m = r.choice(("edelstahl", "edelstahl", "zink", "lack_grau", "lack_petrol", "lack_ocker"))
                    links = x > ende + .001
                    ende = x + .048
                    if letzte and links:                      # Lücke: rechte Stirn der vorigen Reihe schließen
                        _stirn(b, letzte[0], -.205, z + .185, letzte[1])
                    _regaldose(b, x, -.205, z + .185, m, r.choice(("papier", "papier", "k_senf", "k_creme", "lack_rot")), (links, False))
                    letzte = (x + .042, m)
                    x += .048
                else:
                    x += r.choice((.05, .10, .16))
            _stirn(b, letzte[0], -.205, z + .185, letzte[1])
            b.tube([(-w / 2 + .03, -d + .012, z + .06), (w / 2 - .03, -d + .012, z + .06)], .005, "edelstahl", 6)
        return b
    o.fix(piece(f"filmdosen_{w}_{hh}_{n}_{seed}", f, 0), solid=False)
    return ZS


def _spule(r=.22, d=.05, film=.72, m="edelstahl", fm="tonne_schwarz"):
    """Filmspule, Achse x."""
    b = MeshBuilder()
    loch = [ring(r * .20, 14, r * .55 * math.cos(TAU * i / 5), r * .55 * math.sin(TAU * i / 5))[::-1] for i in range(5)]
    for x in (-d / 2, d / 2 - .002):
        b.prism(ring(r, 40), loch + [ring(.012, 12)[::-1]], x, x + .002, side(), m)
    b.add(dreh([(r * .16, -d / 2 + .002), (r * film, -d / 2 + .002), (r * film, d / 2 - .002), (r * .16, d / 2 - .002)], fm, 40), XACHSE)
    b.add(dreh([(.022, -d / 2 - .012), (.022, d / 2 + .012)], m, 16), XACHSE)
    return b


def projektor(o, m="lack_salbei", klang=True):
    """35-mm-Bildwerfer auf Säule, Objektiv zeigt nach -y. Spulen drehen sich auf E."""
    def f():
        b = MeshBuilder()
        b.prism(ki.rrect(-.27, -.34, .27, .34, .06), [], 0, .05, plan(), "schmiedeeisen")
        b.prism(ki.rrect(-.14, -.17, .14, .17, .04), [], .05, .92, plan(), m)
        b.prism(ki.rrect(-.20, -.40, .20, .42, .05), [], .92, .97, plan(), "schmiedeeisen")
        b.prism(ki.rrect(-.12, -.30, .10, .02, .03), [], .97, 1.42, plan(), m)                     # Werk
        b.box(-.128, -.26, 1.02, -.118, -.02, 1.37, "schmiedeeisen")
        b.box(-.134, -.24, 1.05, -.126, -.12, 1.34, "glas")
        for z, y in ((1.30, -.17), (1.20, -.21), (1.10, -.17)):
            b.add(dreh([(.026, 0), (.026, .026), (.010, .030)], "edelstahl", 16), Matrix.Translation((-.124, y, z)) @ Matrix.Rotation(-HALF, 4, "Y"))
        b.prism(ki.rrect(-.17, .06, .17, .42, .06), [], .97, 1.46, plan(), m)                      # Lampenhaus
        b.prism(ki.rrect(-.09, .15, .09, .33, .04), [], 1.46, 1.62, plan(), "schmiedeeisen")
        b.lathe([(.05, 1.62), (.05, 1.70), (.085, 1.71), (.085, 1.73), (.01, 1.76)], 0, .24, "schmiedeeisen", 20)
        for i in range(6):
            for s in (-1, 1):
                b.box(s * .172 - .003, .12, 1.10 + i * .045, s * .172 + .003, .36, 1.115 + i * .045, "schmiedeeisen")
        b.add(dreh([(.055, 0), (.055, .06), (.046, .065), (.046, .20), (.052, .205), (.052, .25), (.040, .25), (.036, .22)], "messing", 28), Matrix.Translation((0, -.29, 1.20)) @ VORN)
        b.add(dreh([(.0365, .218), (.02, .226), (.001, .229)], "fensterglas", 24), Matrix.Translation((0, -.29, 1.20)) @ VORN)
        b.tube([(0, -.10, 1.40), (0, -.06, 1.62), (0, -.02, 1.86)], .020, "schmiedeeisen", 12)
        b.tube([(0, -.16, .86), (0, -.30, .74), (0, -.42, .62)], .018, "schmiedeeisen", 12)
        b.tube([(-.05, .10, 1.86), (-.075, -.20, 1.42)], .0025, "tonne_schwarz", 6)
        b.tube([(-.05, -.24, .82), (-.075, -.22, .98)], .0025, "tonne_schwarz", 6)
        b.add(dreh([(.030, 0), (.030, .02), (.022, .024)], "lack_rot", 16), Matrix.Translation((-.17, .24, 1.05)) @ Matrix.Rotation(-HALF, 4, "Y"))
        return b
    o.fix(piece("projektor_" + m, f, .003))
    sp = piece("filmspule_gross", lambda: _spule(.23), 0)
    n = o.move(sp, -.055, -.02, 1.86, ("kipp", -1080))
    o.move(sp, -.055, -.42, .62, ("kipp", -1080))
    if klang:
        o.geraet("klang", n, 0, 0, 1.3, datei="motor")


def schneidetisch(o, w=1.75):
    """Schneidetisch mit vier drehbaren Tellern, Bildschirm und Reglern."""
    def f():
        b = MeshBuilder()
        d, z = .82, .76
        for s in (-1, 1):
            b.prism([(-d + .06, 0), (-.04, 0), (-.04, .05), (-.20, .09), (-.20, z - .09), (-d + .30, z - .09), (-d + .30, .09), (-d + .06, .05)], [], s * (w / 2 - .22) - .03, s * (w / 2 - .22) + .03, side(), "lack_anthrazit")
        b.prism(ki.rrect(-w / 2, -d, w / 2, -.02, .05), [], z - .09, z, plan(), "lack_creme")
        b.prism(ki.rrect(-w / 2 + .02, -d + .02, w / 2 - .02, -.04, .04), [], z, z + .004, plan(), "lack_anthrazit")
        b.prism([(-d, z), (-d + .16, z + .05), (-d + .16, z)], [], -.30, .30, side(), "lack_creme")
        for i in range(8):
            b.box(-.24 + i * .062, -d + .035 + 0, z + .022, -.24 + i * .062 + .034, -d + .075, z + .034, ("lack_rot", "papier", "papier", "papier", "k_senf", "papier", "papier", "lack_gruen")[i])
        b.lathe([(.032, z + .02), (.032, z + .055), (.026, z + .062)], .22, -d + .11, "lack_schwarz", 20)
        b.prism([(-.18, z), (-.02, z), (-.02, z + .56), (-.24, z + .56), (-.28, z + .18), (-.18, z + .12)], [], -.25, .25, side(), "lack_creme")   # Bildgehäuse
        for x in (-.16, 0, .16):
            b.lathe([(.022, z), (.022, z + .05), (.016, z + .056)], x, -.36, "edelstahl", 18)
        for s in (-1, 1):
            b.tube([(s * .46, -.40, z + .035), (s * .16, -.38, z + .035)], .0022, "tonne_schwarz", 6)
            b.tube([(s * .14, -.375, z + .035), (s * .02, -.375, z + .035)], .0022, "tonne_schwarz", 6)
            for y in (-.22, -.58):
                b.lathe([(.05, z), (.05, z + .012)], s * .60, y, "edelstahl", 20)
        return b

    def teller(film):
        def g():
            b = MeshBuilder()
            b.lathe([(.168, 0), (.172, .003), (.172, .008), (.168, .011), (.02, .011)], 0, 0, "edelstahl", 36)
            if film:
                b.lathe([(.030, .011), (film, .011), (film, .046), (.030, .046)], 0, 0, "tonne_schwarz", 36)
            b.lathe([(.030, .011), (.030, .050), (.024, .054), (.008, .056)], 0, 0, "k_creme", 18)
            for i in range(3):
                a = TAU * i / 3
                b.box(.021 * math.cos(a) - .004, .021 * math.sin(a) - .004, .05, .021 * math.cos(a) + .004, .021 * math.sin(a) + .004, .058, "lack_rot")
            return b
        return g
    o.fix(piece(f"schneidetisch_{w}", f, .002))
    for i, (s, y, film) in enumerate(((-1, -.22, .13), (-1, -.58, .10), (1, -.22, .07), (1, -.58, .12))):
        n = o.move(piece(f"schneideteller_{round(film * 100)}", teller(film), 0), s * .60, y, .774, ("dreh", 720 * -s))
        o.geraet("klang", n, s * .6, y, .8, datei="motor")
    o.geraet("tv", None, 0, -.262, 1.18, w=.40, h=.225)


def filmgalgen(o):
    """Filmgalgen: Stoffkorb auf Rollen, darüber hängende Filmstreifen."""
    def f():
        b, r = MeshBuilder(), random.Random(5)
        loft(b, [ellipse_ring(0, 0, .36 * k, .24 * k, z, 8, 36) for k, z in ((.88, .08), (.94, .14), (1, .62), (1.03, .63), (1.03, .56))], "stoff_leinen", True, False)
        loft(b, [ellipse_ring(0, 0, .35 * k, .23 * k, z, 8, 36) for k, z in ((1, .62), (.94, .20))], "stoff_leinen", False, True)
        for x in (-.37, .37):
            b.tube([(x, 0, .06), (x, 0, 1.62)], .010, "edelstahl", 10)
            for y in (-.18, .18):
                b.tube([(x, 0, .06), (x, y, .05)], .009, "edelstahl", 8)
                b.add(dreh([(.026, -.008), (.028, 0), (.026, .008)], "gummi", 14), Matrix.Translation((x, y, .028)) @ XACHSE)
        b.tube([(-.37, 0, 1.60), (.37, 0, 1.60)], .010, "edelstahl", 10)
        for i in range(15):
            x = -.32 + i * .046
            b.tube([(x, .0, 1.60), (x, -.030, 1.595), (x, -.030, 1.58)], .0025, "edelstahl", 5)
            if i % 5 != 3:
                l, ph = r.uniform(.75, 1.20), r.uniform(0, 6)
                def fn(u, v, x=x, l=l, ph=ph):
                    return x + (u - .5) * .030 + .010 * math.sin(v * 5 + ph) * v, -.028 + .030 * math.sin(v * 4 + ph) * v, 1.585 - v * l
                mo.cloth(b, fn, 1, 16, ("tonne_schwarz", "tonne_braun", "lack_anthrazit")[i % 3])
                b.box(x - .012, -.0315, 1.46, x + .012, -.0245, 1.50, "papier") if i % 2 else None
        return b
    o.fix(piece("filmgalgen", f, 0))


def tresor(o, m="lack_petrol"):
    """Panzerschrank mit schwerer Tür, Handrad und Inhalt."""
    w, d, hh = .66, .58, 1.02

    def f():
        b = MeshBuilder()
        q = .07
        b.box(-w / 2, -d, .06, -w / 2 + q, 0, hh, m)
        b.box(w / 2 - q, -d, .06, w / 2, 0, hh, m)
        b.box(-w / 2 + q, -d, .06, w / 2 - q, 0, .06 + q, m)
        b.box(-w / 2 + q, -d, hh - q, w / 2 - q, 0, hh, m)
        b.box(-w / 2 + q, -q, .06 + q, w / 2 - q, 0, hh - q, m)
        b.box(-w / 2 + q, -d + .10, .52, w / 2 - q, -q, .54, "eiche")
        for s in (-1, 1):
            for y in (-d + .07, -.07):
                b.lathe([(.04, 0), (.045, .02), (.035, .06)], s * (w / 2 - .07), y, "schmiedeeisen", 16)
        for i in range(3):
            for j in range(4):
                b.box(-.20 + i * .085, -.36, .541 + j * .012, -.125 + i * .085, -.20, .5525 + j * .012, "k_salbei")
                b.box(-.20 + i * .085 + .03, -.361, .541 + j * .012, -.125 + i * .085 - .025, -.199, .5528 + j * .012, "papier")
        return b

    def tuer():
        b = MeshBuilder()
        a, c = w - .06, hh - .12
        b.box(0, -.075, 0, a, 0, c, m)
        b.sweep(rect(.05, .05, a - .05, c - .05), [(0, .07), (0, .083), (-.008, .086), (-.016, .078), (-.016, .07)], front(), "schriftgold", closed=True)
        b.box(.05, 0, .05, a - .06, .035, c - .05, "edelstahl")
        for i in range(3):
            b.tube([(a - .08, .018, .20 + i * .25), (a - .03, .018, .20 + i * .25)], .016, "edelstahl", 12)
        rad = MeshBuilder()
        p = [(.085 * math.cos(TAU * i / 24), .085 * math.sin(TAU * i / 24), .045) for i in range(25)]
        rad.tube(p, .008, "messing", 8)
        for i in range(5):
            u = TAU * i / 5
            rad.tube([(0, 0, .035), (.115 * math.cos(u), .115 * math.sin(u), .045)], .0065, "messing", 8)
        rad.lathe([(.026, 0), (.022, .04), (.012, .055)], 0, 0, "messing", 18)
        b.add(rad, Matrix.Translation((a * .5, -.075, c * .42)) @ VORN)
        z = dreh([(.045, 0), (.045, .012), (.028, .016), (.026, .035), (.020, .038)], "messing", 28)
        b.add(z, Matrix.Translation((a * .5, -.075, c * .72)) @ VORN)
        for q in (.12, c - .24):
            b.tube([(-.004, -.045, q), (-.004, -.045, q + .12)], .016, "messing", 12)
        return b
    o.fix(piece("tresor_" + m, f, .004))
    o.move(piece("tresortuer_" + m, tuer, .003), -w / 2 + .03, -d - .002, .09, ("dreh", -100))
    filmdose(o, .06, -.27, .132, .4, "zink", "lack_rot")


def preis(o, x, y, z, rot=0.0, art=0):
    """Filmpreis: goldene Figur auf Steinsockel, greifbar."""
    def f():
        b = MeshBuilder()
        if art == 0:
            b.lathe([(.045, 0), (.045, .03), (.036, .034), (.036, .05)], 0, 0, "marmor_dunkel", 24)
            b.lathe([(.030, .05), (.022, .058), (.014, .10), (.017, .14), (.013, .165), (.022, .20), (.027, .235), (.020, .255), (.008, .262), (.016, .275), (.017, .292), (.010, .305), (.001, .309)], 0, 0, "schriftgold", 20)
            b.tube([(-.026, 0, .238), (-.034, -.012, .20), (-.006, -.022, .185)], .0055, "schriftgold", 8)
            b.tube([(.026, 0, .238), (.034, -.012, .20), (.006, -.022, .185)], .0055, "schriftgold", 8)
        else:
            b.box(-.05, -.035, 0, .05, .035, .035, "marmor")
            b.tube([(0, 0, .035), (0, 0, .11)], .005, "schriftgold", 10)
            p = [((.075 if i % 2 == 0 else .032) * math.sin(TAU * i / 10), .18 + (.075 if i % 2 == 0 else .032) * math.cos(TAU * i / 10)) for i in range(10)]
            b.prism(p, [], -.010, .010, front(), "schriftgold")
        return b
    lose(o, piece(f"filmpreis_{art}", f, .0015), x, y, z, rot, 1.6)


# ---- Filmplakate als Bildmosaik aus Farbflächen --------------------------------------------------------------------
def plakat(o, art, z=1.65, k=1.0, rahmen="lack_schwarz"):
    """Gerahmtes Filmplakat 0,70 × 1,00 (mal k); art 0 … 5."""
    W, HH = .70, 1.0
    grund = ("k_nacht", "k_ziegel", "k_creme", "k_salbei_dunkel", "k_taube", "lack_wein")[art]

    def f():
        b = MeshBuilder()
        n = [0]

        def fl(pts, m):
            n[0] += 1
            d = .006 + n[0] * .00035
            pts = [(min(max(x, -W / 2), W / 2), min(max(y, 0), HH)) for x, y in pts]
            b.prism([(x * k, y * k) for x, y in pts], [], d - .0003, d, front(), m)
        kr = lambda x, y, r, m, s=40: fl(ring(r, s, x, y), m)
        b.box(-W / 2 * k, -.006, 0, W / 2 * k, 0, HH * k, grund)
        if art == 0:                                          # Nacht über Paris
            for i in range(7):
                a = .35 + i * .40
                fl([(0, .30), (1.2 * math.cos(a), .30 + 1.2 * math.sin(a)), (1.2 * math.cos(a + .17), .30 + 1.2 * math.sin(a + .17))], "k_taube")
            kr(.16, .74, .105, "k_senf")
            kr(.20, .765, .090, "k_nacht")
            fl([(-.19, .26), (-.12, .26), (-.055, .47), (-.022, .64), (-.008, .86), (.008, .86), (.022, .64), (.055, .47), (.12, .26), (.19, .26), (.085, .50), (.030, .66), (.010, .90), (-.010, .90), (-.030, .66), (-.085, .50)], "lack_schwarz")
            fl([(-.085, .485), (.085, .485), (.080, .51), (-.080, .51)], "lack_schwarz")
            fl([(-.045, .635), (.045, .635), (.042, .655), (-.042, .655)], "lack_schwarz")
            r = random.Random(2)
            x = -W / 2
            while x < W / 2:
                q, c = r.uniform(.05, .11), r.uniform(.29, .37)
                fl([(x, .20), (x + q, .20), (x + q, c), (x + q / 2, c + .02), (x, c)], "lack_schwarz")
                for j in range(3):
                    if r.random() < .7:
                        fl(rect(x + q * .25, .235 + j * .025, x + q * .45, .245 + j * .025), "k_senf")
                x += q
            fl(rect(-W / 2, 0, W / 2, .21), "lack_schwarz")
        elif art == 1:                                        # Le Phare
            fl([(.10, .69), (-.6, .98), (-.6, .60)], "k_senf")
            fl([(.10, .69), (.6, .86), (.6, .66)], "k_senf")
            fl([(.02, .25), (.18, .25), (.145, .62), (.055, .62)], "k_creme")
            for i in range(3):
                a, c = .31 + i * .11, .355 + i * .11
                w0, w1 = .08 - (a - .25) * .095, .08 - (c - .25) * .095
                fl([(.10 - w0, a), (.10 + w0, a), (.10 + w1, c), (.10 - w1, c)], "lack_wein")
            fl(rect(.035, .62, .165, .635), "lack_schwarz")
            fl(rect(.060, .635, .140, .74), "lack_schwarz")
            fl(rect(.070, .65, .130, .725), "leuchtschrift")
            fl([(.05, .74), (.15, .74), (.10, .80)], "lack_schwarz")
            for i, m in enumerate(("k_taube", "k_nacht", "lack_petrol")):
                p = [(-.36 + j * .03, .30 - i * .05 + .018 * math.sin(j * 1.2 + i * 2)) for j in range(25)]
                fl([(-.36, 0)] + p + [(.36, 0)], m)
        elif art == 2:                                        # Métro
            for i in range(18):
                a = math.pi * i / 18
                if i % 2 == 0:
                    fl([(0, .42), (1.0 * math.cos(a), .42 + math.sin(a)), (1.0 * math.cos(a + math.pi / 18), .42 + math.sin(a + math.pi / 18))], "k_ziegel_hell")
            kr(0, .42, .285, "lack_schwarz")
            kr(0, .42, .262, "k_nacht")
            fl([(-.15, .24), (.15, .24), (.165, .48), (.12, .60), (-.12, .60), (-.165, .48)], "k_ziegel")
            fl([(-.10, .43), (-.012, .43), (-.012, .55), (-.085, .55)], "k_creme")
            fl([(.012, .43), (.10, .43), (.085, .55), (.012, .55)], "k_creme")
            for s in (-1, 1):
                kr(s * .10, .335, .026, "leuchtschrift", 20)
            fl([(-.6, 0), (.6, 0), (.6, .245), (-.6, .245)], "lack_schwarz")
        elif art == 3:                                        # La Danseuse
            kr(0, .56, .30, "k_senf")
            kr(0, .56, .27, "k_creme")
            fl([(-.02, .28), (.02, .28), (.035, .50), (.20, .47), (.13, .56), (.04, .62), (.035, .71), (.18, .80), (.17, .825), (.02, .75), (-.02, .75), (-.17, .66), (-.16, .64), (-.03, .69), (-.035, .62), (-.12, .57), (-.21, .49), (-.035, .50)], "lack_schwarz")
            kr(0, .785, .034, "lack_schwarz", 20)
            kr(.022, .815, .017, "lack_schwarz", 14)
            fl([(-.20, .49), (.19, .47), (.13, .56), (.035, .60), (-.035, .60), (-.12, .57)], "k_ziegel")
            fl([(-.36, .21), (.36, .21), (.36, .27), (-.36, .27)], "k_ziegel")
        elif art == 4:                                        # Océan
            fl(rect(-.35, .20, .35, .36), "k_nacht")
            kr(-.16, .80, .075, "k_senf")
            fl([(-.20, .28), (.20, .28), (.235, .60), (0, .665), (-.235, .60)], "lack_schwarz")
            fl([(-.20, .28), (.20, .28), (.208, .345), (-.208, .345)], "k_ziegel")
            fl([(-.003, .28), (.003, .28), (.003, .665), (-.003, .665)], "k_creme")
            fl([(-.20, .60), (0, .665), (.20, .60), (.17, .70), (-.17, .70)], "k_creme")
            fl([(-.13, .70), (.13, .70), (.11, .75), (-.11, .75)], "k_creme")
            for x in (-.055, .055):
                fl([(x - .032, .75), (x + .032, .75), (x + .026, .87), (x - .026, .87)], "k_ziegel")
                fl([(x - .029, .835), (x + .029, .835), (x + .026, .87), (x - .026, .87)], "lack_schwarz")
            for i in range(4):
                fl([(-.35, .30 - i * .022), (.35, .285 - i * .022), (.35, .290 - i * .022), (-.35, .305 - i * .022)], "k_taube")
            fl(rect(-.35, 0, .35, .205), "k_creme")
        else:                                                 # Le Masque
            for i in range(9):
                fl([(-.35 + i * .085, 1.0), (-.31 + i * .085, 1.0), (-.33 + i * .085, .22), (-.355 + i * .085, .22)], "k_ziegel")
            fl([(-.20, .64), (-.17, .76), (0, .73), (.17, .76), (.20, .64), (.15, .43), (0, .32), (-.15, .43)], "k_creme")
            fl([(0, .73), (.17, .76), (.20, .64), (.15, .43), (0, .32)], "k_senf")
            for s in (-1, 1):
                fl([(s * .035, .60), (s * .085, .635), (s * .145, .615), (s * .09, .575)], "lack_schwarz")
            fl([(-.075, .435), (0, .46), (.075, .435), (0, .395)], "lack_schwarz")
            fl(rect(-.35, 0, .35, .22), "lack_schwarz")
        b.sweep([(x * k, y * k) for x, y in rect(-W / 2, 0, W / 2, HH)], [(-.022, 0), (-.022, .020), (-.010, .026), (.006, .020), (.006, .004)][::-1], front(), rahmen, closed=True)
        return b
    z0 = z - HH * k / 2
    o.fix(piece(f"plakat_{art}_{k}_{rahmen}", f, 0), 0, 0, z0, solid=False)
    T_ = ((("NACHT", .135, .135, "schriftgold", "Limelight"), ("ÜBER PARIS", .070, .050, "schriftgold", "Limelight")),
          (("LE PHARE", .115, .110, "k_creme", "Limelight"), ("UN FILM DE J. MARCHAND", .038, .040, "k_senf", "BebasNeue")),
          (("MÉTRO", .165, .140, "k_senf", "Limelight"), ("DERNIÈRE STATION", .050, .045, "k_creme", "BebasNeue")),
          (("LA DANSEUSE", .078, .125, "k_senf", "Limelight"), ("AVEC LOUISE AUBERT", .042, .050, "k_creme", "BebasNeue")),
          (("OCÉAN", .150, .135, "k_nacht", "Limelight"), ("EN COULEURS", .050, .045, "k_ziegel", "BebasNeue")),
          (("LE MASQUE", .092, .140, "k_senf", "Limelight"), ("1931", .070, .050, "k_creme", "PoiretOne")))[art]
    for txt, s, zz, m, ft in T_:
        schrift(o, txt, round(s * k, 3), 0, -.0125, z0 + zz * k, m, ft, .0006)


# ---- Wendeltreppe -------------------------------------------------------------------------------------------------
F1, F2 = 5.4, 9.0
LAUF = ((0.0, F1, 0.0, 800.0, 28), (F1, F2 - F1, 840.0, 560.0, 19))      # (z0, Höhe, Startwinkel, Winkel, Steigungen)


def _hoehe(a):
    """Höhe der Lauffläche beim Winkel a (Grad, ab der ersten Stufe gegen den Uhrzeigersinn)."""
    if a < 800:
        return F1 * max(a, 0) / 800
    if a < 840:
        return F1
    return min(F1 + (F2 - F1) * (a - 840) / 560, F2)


def _pol(r, a, z):
    a = math.radians(a)
    return r * math.cos(a), r * math.sin(a), z


def _stab(l, seed=0):
    """Gusseiserner Geländerstab mit Knoten und Voluten."""
    b = MeshBuilder()
    m = "gusseisen"
    b.lathe([(.016, 0), (.016, .010), (.0075, .022), (.0075, .10), (.013, .115), (.0075, .13), (.0075, l * .46), (.012, l * .49), (.015, l * .52), (.012, l * .55), (.0075, l * .58), (.0075, l)], 0, 0, m, 8)
    return b


def wendeltreppe(E):
    """Gusseiserne Wendeltreppe mit Eichenstufen vom Foyer (z = 0) über das 1. ins 2. OG, samt Geländern um die Augen.
    Unsichtbare Lauffläche 'rampe_wendel' trägt die Figur, alles Sichtbare hat keine Kollision."""
    H = E.H
    cx, cy, R = st.WENDEL
    auf = lambda me, a=0.0, z=0.0, r=0.0: H.z(me, cx + r * math.cos(math.radians(a)), cy + r * math.sin(math.radians(a)), z, math.radians(a))
    RG = .945                                                 # Handlauf

    def stufe(dw, hh):
        def f():
            b = MeshBuilder()
            bogen = [_pol(.968, dw * i / 6 + (3.0 if i == 6 else 0), 0)[:2] for i in range(7)]
            b.prism([_pol(.055, -8, 0)[:2]] + bogen + [_pol(.055, dw + 8, 0)[:2]], [], -.036, 0, plan(), "eiche_dunkel")
            return b
        return f

    def eisen(dw, hh):
        def f():
            b = MeshBuilder()
            m = "gusseisen"
            loch = [ring(.040 - abs(i - 2.2) * .003, 16, .20 + i * .152, -hh / 2 - .010)[::-1] for i in range(5)]
            b.prism(rect(.075, -hh + .002, .935, -.036), loch, -.018, -.011, front(), m)
            b.lathe([(.060, -hh), (.072, -hh + .008), (.072, -hh + .030), (.060, -hh + .040), (.060, -.052), (.074, -.040), (.074, -.004), (.060, 0)], 0, 0, m, 20)
            for q in (dw * .5,):                              # geschwungene Konsole unter dem Tritt
                p = [(.07, -hh + .02), (.20, -.125), (.42, -.078), (.70, -.052), (.92, -.040)]
                b.tube([_pol(r, q, z) for r, z in p], .010, m, 8)
                s = [(.30 + .042 * math.cos(w) * (1 - w / 11), -.100 + 0 - .034 * math.sin(w) * (1 - w / 11)) for w in [i * .5 for i in range(16)]]
                b.tube([_pol(r, q, z) for r, z in s], .005, m, 6)
            b.sweep([_pol(.968, dw * i / 6 + (3 if i == 6 else 0), 0)[:2] for i in range(7)], [(0, -.046), (-.010, -.046), (-.010, .004), (0, .004)], plan(), m)
            return b
        return f
    for li, (z0, dz, a0, wi, n) in enumerate(LAUF):
        dw, hh = wi / n, dz / n
        s, g = piece(f"treppenstufe_{li}", stufe(dw, hh), .005), piece(f"stufeneisen_{li}", eisen(dw, hh), 0)
        for i in range(1, n):
            a = a0 + i * dw
            auf(s, a, z0 + i * hh)
            auf(g, a, z0 + i * hh)
            for q in (.22, .72):
                w = a + q * dw
                if li == 0 and w > 786 or li == 1 and (w < 854 or w > 1386):
                    continue
                auf(piece(f"treppenstab_{li}_{q}", lambda: _stab(.90 + q * hh - .004), 0), w, z0 + i * hh, RG)
        g_ = piece(f"stufeneisen_{li}", eisen(dw, hh), 0)
        auf(g_, a0 + wi, z0 + dz)                             # Antritt des Podests

    def podest(a, c, z, r1=1.045):
        b = MeshBuilder()
        w = [a + (c - a) * i / 10 for i in range(11)]
        b.prism([_pol(.05, a - 6, 0)[:2]] + [_pol(r1, q, 0)[:2] for q in w] + [_pol(.05, c + 6, 0)[:2]], [], z - .036, z + .007, plan(), "eiche_dunkel")
        b.prism([_pol(.06, a, 0)[:2]] + [_pol(1.015, q, 0)[:2] for q in w] + [_pol(.06, c, 0)[:2]], [], z - .050, z - .037, plan(), "gusseisen")
        return b
    H.z(to_mesh(podest(800, 840 + 560 / 19 + 3, F1), "treppenpodest_1", .004), cx, cy)
    H.z(to_mesh(podest(1400, 1440, F2), "treppenpodest_2", .004), cx, cy)

    def saeule():
        b = MeshBuilder()
        m = "gusseisen"
        b.lathe([(.16, 0), (.16, .03), (.13, .04), (.12, .07), (.085, .09), (.080, .16), (.055, .19), (.050, .22), (.050, F2 + .74), (.066, F2 + .76), (.066, F2 + .80), (.050, F2 + .82), (.050, F2 + .90), (.070, F2 + .93), (.070, F2 + .96), (.02, F2 + .98)], 0, 0, m, 24)
        b.lathe([(.018, F2 + .975), (.026, F2 + .99), (.050, F2 + 1.02), (.060, F2 + 1.06), (.050, F2 + 1.10), (.022, F2 + 1.125), (.012, F2 + 1.14), (.002, F2 + 1.18)], 0, 0, "messing", 24)
        for z in (F1, F2):
            b.lathe([(.05, z - .20), (.075, z - .17), (.075, z - .05), (.05, z - .05)], 0, 0, m, 20)
        return b
    H.z(to_mesh(saeule(), "treppensaeule"), cx, cy)

    hl = MeshBuilder()                                        # Handläufe

    def rad(a, k):
        """Radius des Handlaufs: weitet sich zu den Pfosten am Rand des Auges."""
        u = {788: (788 - a) / 14, 852: (a - 852) / 14, 1388: (1388 - a) / 14}.get(k, 1)
        u = max(0, min(1, u))
        return RG + (1.065 - RG) * (1 - u * u * (3 - 2 * u))
    for a0, a1, enden in ((28.6, 788, (788,)), (852, 1388, (852, 1388))):
        w = [a0 + (a1 - a0) * i / round((a1 - a0) / 7) for i in range(round((a1 - a0) / 7) + 1)]
        def p(a, dz):
            k = min(enden, key=lambda q: abs(q - a))
            return _pol(rad(a, k), a, _hoehe(a) + dz)
        hl.tube([p(a, .915) for a in w], .024, "eiche_dunkel", 12)
        hl.tube([p(a, .885) for a in w], .009, "messing", 8)
        hl.tube([p(a, .16) for a in w], .007, "gusseisen", 6)
    for z, a0, a1 in ((F1, 852, 1148), (F2, 1442, 1748)):     # Geländer um das Auge
        w = [a0 + (a1 - a0) * i / 44 for i in range(45)]
        for dz, r, m, n in ((.985, .024, "eiche_dunkel", 12), (.955, .009, "messing", 8), (.10, .008, "gusseisen", 6)):
            hl.tube([_pol(1.065, a, z + dz) for a in w], r, m, n)
        k = round((a1 - a0) / 7.2)
        for i in range(1, k):
            auf(piece("treppenstab_auge", lambda: _stab(.965), 0), a0 + (a1 - a0) * i / k, z + .006, 1.065)
    hl.tube([_pol(.05, 1441.5, F2 + .985), _pol(1.065, 1441.5, F2 + .985)], .024, "eiche_dunkel", 12)
    hl.tube([_pol(.05, 1441.5, F2 + .955), _pol(1.065, 1441.5, F2 + .955)], .009, "messing", 8)
    hl.tube([_pol(.05, 1441.5, F2 + .10), _pol(1.065, 1441.5, F2 + .10)], .008, "gusseisen", 6)
    H.z(to_mesh(hl, "treppenhandlauf"), cx, cy)
    for i in range(1, 8):
        auf(piece("treppenstab_auge", lambda: _stab(.965), 0), 1441.5, F2 + .006, .05 + i * .127)

    def pfosten():
        b = MeshBuilder()
        b.lathe([(.040, 0), (.040, .03), (.028, .045), (.022, .08), (.022, .30), (.032, .33), (.022, .36), (.020, .86), (.034, .90), (.034, .97), (.020, 1.0)], 0, 0, "gusseisen", 16)
        b.lathe([(.012, 1.0), (.030, 1.02), (.040, 1.05), (.030, 1.08), (.004, 1.095)], 0, 0, "messing", 18)
        return b
    for z, a, r in ((0, 28.6, RG), (F1, 788, 1.065), (F1, 852, 1.065), (F2, 1388, 1.065), (F2, 1441.5, 1.065)):
        auf(piece("treppenpfosten", pfosten, 0), a, z + .004, r)

    def kranz():
        b = MeshBuilder()
        b.prism(ring(R + .05, 64), [ring(R - .006, 64)[::-1]], .004, .014, plan(), "messing")
        return b
    for z in (F1, F2):
        H.z(piece("treppenkranz", kranz, 0), cx, cy, z)

    # ---- unsichtbare Lauffläche
    b = MeshBuilder()
    schritt = [i * 5.0 for i in range(289)]
    ri, d = .03, .045
    prof = []
    for a in schritt:
        ra = 1.05 if 795 <= a <= 845 or a >= 1395 else 1.0
        z = _hoehe(a) + (.007 if a > 700 else .002)
        prof.append([_pol(ri, a, z), _pol(ra, a, z), _pol(ra, a, z - d), _pol(ri, a, z - d)])
    for p, q in zip(prof, prof[1:]):
        for j in range(4):
            b.face([p[j], q[j], q[(j + 1) % 4], p[(j + 1) % 4]], "lack_grau")
    b.face(prof[0], "lack_grau")
    b.face(prof[-1][::-1], "lack_grau")

    def mauer(a0, a1, r0, r1, z0, z1, n):
        pr = []
        for i in range(n + 1):
            a = a0 + (a1 - a0) * i / n
            u, o_ = z0(a), z1(a)
            pr.append([_pol(r0(a), a, u), _pol(r1(a), a, u), _pol(r1(a), a, o_), _pol(r0(a), a, o_)])
        for p, q in zip(pr, pr[1:]):
            for j in range(4):
                b.face([p[j], q[j], q[(j + 1) % 4], p[(j + 1) % 4]], "lack_grau")
        b.face(pr[0], "lack_grau")
        b.face(pr[-1][::-1], "lack_grau")
    for a0, a1 in ((28.6, 788), (852, 1388)):
        mauer(a0, a1, lambda a: .940, lambda a: .970, lambda a: _hoehe(a) - .05, lambda a: _hoehe(a) + 1.0, round((a1 - a0) / 6))
    for z, a0, a1 in ((F1, 852, 1148), (F2, 1442, 1748)):
        mauer(a0, a1, lambda a: 1.045, lambda a: 1.085, lambda a: z - .02, lambda a: z + 1.05, 48)
    M = Matrix.Rotation(math.radians(1441.5), 4, "Z")
    k = MeshBuilder()
    k.box(.05, -.015, F2 - .02, 1.06, .015, F2 + 1.05, "lack_grau")
    b.add(k, M)
    b.lathe([(.20, 0), (.20, F2 + 1.1)], 0, 0, "lack_grau", 20)
    H.put(to_mesh(b, "wendel"), cx, cy, 0, name="rampe_wendel")


def mit_auge(E, name):
    """Schneidet das Treppenauge aus dem Bodenbelag des Raumes name (der Rahmen legt sonst eine geschlossene Platte)."""
    alt = E._ausbau
    cx, cy, R = st.WENDEL

    def ausbau(Rm, leisten):
        if Rm.name != name:
            return alt(Rm, leisten)
        b, kasten = E.b, E.b.box

        def box(x0, y0, z0, x1, y1, z1, m):
            if m == Rm.k["boden"] and z1 - z0 < .02:
                b.prism(rect(x0, y0, x1, y1), [ring(R, 64, cx, cy)[::-1]], z0, z1, plan(), m)
            else:
                kasten(x0, y0, z0, x1, y1, z1, m)
        b.box = box
        try:
            alt(Rm, leisten)
        finally:
            del b.box
    E._ausbau = ausbau


# ==== HOTEL ========================================================================================================
def _bettplatz(R, seite, mitte, w, stoff, laeufer, k, name, nm="eiche_dunkel", rahmen="messing", hh=1.22, seed=1, kissen=2, schalter=1, energie=.5):
    """Bett mit Nachttischen und schaltbaren Wandleuchten; mitte = Lage der Bettmitte an der Wand."""
    hotelbett(R.an(seite, mitte), w, stoff, laeufer, rahmen, hh, seed, None, kissen)
    K = Kreis(R, "lese" + name, seite, mitte + schalter * (w / 2 + .16), .78)
    q = w / 2 + .07 + .25
    for s in (-1, 1):
        if s == -schalter and w < 1.3:
            continue
        o = R.an(seite, mitte + s * q)
        nachttisch(o, nm)
        K.wand(o, 0, 1.42, energie, 3.0)
    return K


def _tischplatz(R, seite, pos, stuhl, w=1.15, m="eiche_dunkel", tv=.95, tvz=1.50, platte="lack_schwarz", dreh_=0, telefon_="lack_schwarz"):
    """Schreibtisch mit Stuhl, Fernseher darüber, Telefon und Briefpapier."""
    o = R.an(seite, pos)
    schreibtisch(o, w, m, .50, 2, platte)
    if tv:
        fernseher(o, tv, wandhoch=tvz)
    telefon(o, w * .36, -.24, .761, .3, telefon_)
    papiere(o, -.02, -.24, .765, 3, 4, .16, .10)
    o.p("stationery_supplies", -w * .36, -.20, .761, 0, only=["_pencilcup"], mass=.15)
    o.p(stuhl, .02, -.80, 0, 180 + dreh_, mass=5.0)


def _duschbad(R, E, wand_n_dusche, wc_, becken, tuch, matte, farbe):
    """Dusche in der Ecke (Koordinate an der N-Wand, klein?), WC und Waschbecken als (Seite, Position)."""
    pos, klein = wand_n_dusche
    dusche(R.an("N", pos), ecke(E, "N", klein))
    wc(R.an(*wc_))
    waschbecken(R.an(*becken))
    handtuch(R.an(*tuch), farbe)


def _flur_schmuck(R, stoff, teppich, u1, y=6.34):
    R.teppich(.55, y - .42, u1, y + .42, teppich)


def _hoteletage(E, S):
    """Zimmeretage mit Flur, drei Gästezimmern zur Straße und zum Hof und einem Einzelzimmer in der Kammer."""
    U, K0, K1, B, k = E.U, E.K0, E.K1, E.hof, E.k
    tm = S["tuer"]
    TT = lambda pos, nach="+", band="-", art="tuer", **q: E.tuer(pos, nach, band, art, tm, **q)
    E.huelle(E.tuer(6.6, "-", "-", "wohnung", tm), TT(4.8, "+", "+", "wohnung"))
    E.wand("y", 5.40, 0, U, TT(2.95, "-", "-", "wohnung"), TT(7.88, "+", "-", "durchgang", w=1.0, hh=2.35))
    E.wand("y", 7.15, 0, U, TT(5.2, "+", "+", "wohnung"))
    E.wand("u", 4.25, T, 5.40)
    E.wand("y", 3.26, 0, 4.25, TT(3.2, "+", "-", "durchgang", w=1.5, hh=2.35))
    E.wand("u", 2.0, 3.40, 5.40, TT(4.05, "-", "-", w=.8))
    E.wand("y", 3.26, 4.39, U, TT(6.45, "+", "+", w=.8), TT(8.0, "-", "+", "wohnung"))
    E.wand("u", 7.06, 3.40, 5.40)
    E.wand("u", B - .02, 7.29, Y1, TT(8.3, "+", "-", w=.8))
    E.wand("y", 3.61, K0, K1, TT(9.22, "+", "-", "durchgang", w=.84, hh=2.3))
    E.wand("u", 9.70, 3.75, 5.86, TT(4.25, "+", "-", w=.75))

    # Flur
    R = E.raum("flur", 0, 5.54, U, 7.15, S["flur"], "parkett", paneel=.95, paneelfarbe=S["paneel"], stuck=.12)
    R.lampe(u=6.9)
    R.lampe(u=2.0)
    K = Kreis(R, "wandflur", "N", 6.25)
    K.wand(R.an("S", 4.55), z=1.80, reichweite=3.2)
    K.wand(R.an("N", 3.3), z=1.80, reichweite=3.2)
    R.teppich(.75, 5.93, 7.55, 6.77, S["laeufer"])
    o = R.an("B", 6.345)
    o.p("ClassicConsole_01" if k == 2 else "chinese_console_table", 0, -.31 if k == 2 else -.20, scale=.72 if k == 2 else .80)
    zt = .95 * .72 if k == 2 else .66 * .80
    o.p("ornate_mirror_01", 0, 0, 1.62, mode="wall", scale=1.35)
    o.p("antique_ceramic_vase_01", -.30, -.20, zt + .002, 0, mass=2.0, scale=.8)
    o.p("brass_candleholders", .26, -.20, zt + .002, 0, only=["_02"], mass=.8, scale=.8)
    for u, n, w, hh in S["flurbilder"]:
        R.bild("S", u, 1.62, n, w, hh)
    nummer(R.an("S", 3.68), f"{k}1")
    nummer(R.an("N", 4.46), f"{k}3")
    leuchtkasten(R.an("F", 6.6), "SORTIE", 2.36)
    R.an("N", 7.35).p("korean_fire_extinguisher_01", 0, -.16, 0, 0, scale=.8)
    S["flurding"](E, R)
    # Vorplatz
    R = E.raum("vorplatz", 7.20, 3.40, U, 5.40, S["flur"], "parkett", paneel=.95, paneelfarbe=S["paneel"], stuck=.10)
    R.lampe(energie=.8, reichweite=3.6)
    nummer(R.an("S", 7.33), f"{k}2")
    nummer(R.an("F", 4.06), f"{k}4")
    R.bild("B", 4.4, 1.62, *S["vorbild"])

    # Zimmer 1
    z = S["z1"]
    R = E.raum("zimmer1", 0, T, 4.25, 3.26, z["wand"], z["boden"], stuck=.12, stoff=z["vorhang"], gardine=True)
    R.lampe(u=2.6, y=1.84)
    _bettplatz(R, "B", 1.84, 1.6, z["bett"], z["laeufer"], k, "eins", z["holz"], seed=1 + k)
    _tischplatz(R, "F", 1.25, z["stuhl"], m=z["holz"], platte=z["platte"], dreh_=8)
    o = R.an("F", 2.45)
    x = kommode(o, (.6,), ("l",), z["holz"], "marmor")
    minibar(o, x[0])
    o.p("wine_bottles_01", -.17, -.18, .802, 0, only=["_burgundy"], mass=.9)
    o.p("brass_goblets", .02, -.22, .802, 0, only=["_01"], mass=.25, scale=.62)
    o.p("brass_goblets", .16, -.20, .802, 0, only=["_02"], mass=.25, scale=.62)
    R.teppich(.45, .75, 2.9, 2.95, z["teppich"])
    R.bild("B", 1.84, 1.86, *z["bild"])
    kofferbock(R.an("S", 2.31))
    lose(R.an("S", 2.31), piece("koffer_" + z["koffer"], lambda: koffer(z["koffer"], .58, .40), 0), 0, -.24, .486, 0, 4.0)
    R = E.raum("vorraum1", 2.14, 3.40, 4.25, 5.40, z["wand"], z["boden"], stuck=.10)
    R.lampe(energie=.9, reichweite=4.0)
    schrank(R.an("F", 4.22), z["holz"])
    garderobe(R.an("B", 4.92), .55, 1, 2)
    R = E.raum("bad1", 0, 3.40, 2.0, 5.40, "wand_weiss", z["badboden"], kachel=(z["fliesen"], 1.45), stuck=.05)
    R.lampe(energie=.9, reichweite=3.8)
    dusche(R.an("N", 0), ecke(E, "N"))
    waschbecken(R.an("N", 1.40))
    wc(R.an("S", .95))
    papierhalter(R.an("S", 1.32), 0)
    handtuch(R.an("F", 4.86), z["tuch"], .45)
    R.frei(1.25, 4.42, "S", .001).fix(piece("badematte_" + z["matte"], lambda: ki.badematte(z["matte"]), 0), solid=False)

    # Zimmer 2
    z = S["z2"]
    R = E.raum("zimmer2", 4.39, T, U, 3.26, z["wand"], z["boden"], stuck=.12, stoff=z["vorhang"], gardine=True)
    R.lampe(u=6.8, y=1.9)
    _bettplatz(R, "B", 1.84, 1.6, z["bett"], z["laeufer"], k, "zwei", z["holz"], seed=5 + k)
    _tischplatz(R, "F", 1.60, z["stuhl"], m=z["holz"], platte=z["platte"], dreh_=-14)
    o = R.an("S", 6.805)
    x = kommode(o, (.6,), ("r",), z["holz"], "marmor")
    minibar(o, x[0])
    o.p("potted_plant_04", .16, -.18, .802, 40, mass=.6, scale=.8)
    buchstapel(o, 3, -.12, -.24, .802, 3 + k)
    R.teppich(4.95, .75, 7.2, 2.9, z["teppich"])
    R.bild("B", 1.84, 1.86, *z["bild"])
    o = R.frei(6.93, 2.45, "S", .012)
    koffer_offen(o, z["koffer"])
    R = E.raum("bad2", 4.39, 3.40, 7.06, 5.40, "wand_weiss", z["badboden"], kachel=(z["fliesen"], 1.45), stuck=.05)
    R.lampe(energie=1.0, reichweite=4.2)
    wanne(R.an("B", 4.42))
    wc(R.an("N", 5.72))
    papierhalter(R.an("N", 6.08), 0)
    waschbecken(R.an("N", 6.62))
    handtuch(R.an("S", 5.35), z["tuch"])
    bademantel(R.an("F", 4.75))
    R.frei(5.62, 4.35, "B", .001).fix(piece("badematte_" + z["matte"], lambda: ki.badematte(z["matte"]), 0), solid=False)

    # Zimmer 3
    z = S["z3"]
    R = E.raum("zimmer3", 0, 7.29, B - .02, Y1, z["wand"], z["boden"], stuck=.14, stoff=z["vorhang"], gardine=True)
    R.lampe("Chandelier_01", 3.2, 9.35, 1.3, 6.0, .78)
    if z.get("zwei"):
        for s, y in ((0, 8.62), (1, 10.40)):
            hotelbett(R.an("B", y), 1.0, z["bett"], z["laeufer"], "messing", 1.15, 11 + s, 1.10, 1)
        nachttisch(R.an("B", 9.50), z["holz"], .52)
        K = Kreis(R, "lesedrei", "B", 9.85, .78)
        K.wand(R.an("B", 9.50), 0, 1.45, .6, 3.6)
        buch(R.an("B", 9.50), .05, -.2, .551, .4, 4)
    else:
        _bettplatz(R, "B", 9.45, 1.8, z["bett"], z["laeufer"], k, "drei", z["holz"], hh=1.35, seed=9 + k)
    v = z.get("sofau", 2.95)
    schrank(R.an("F", 9.95), z["holz"])
    R.an("S", v).p(z["sofa"][0], 0, z["sofa"][2], 0, 0, scale=z["sofa"][1])
    R.teppich(1.0, 8.35, 4.35, 10.75, z["teppich"])
    o = R.frei(v + .05, 8.92, "N", .012)
    o.p(z["tisch"][0], 0, 0, 0, z["tisch"][3], scale=z["tisch"][1])
    th = z["tisch"][2]
    o.p("tea_set_01", .12, .02, th + .002, 30, only=["_teapot_01", "_teapot_01_lid"], solid=False)
    o.p("tea_set_01", -.14, -.05, th + .002, 0, only=["_cup_small_01"], mass=.2)
    buch(o, -.10, .14, th + .001, .5, 7 + k)
    R.frei(4.15, 9.45, -118, .012).p(z["sessel"])
    o = R.an("N", 5.38)
    x = kommode(o, (.6,), (ecke(E, "N"),), z["holz"], "marmor", .76, .44)
    minibar(o, x[0], .76)
    o.p("brass_vase_02", .12, -.24, .762, 0, mass=1.2, scale=.8)
    o = R.an("N", 4.46)
    schreibtisch(o, 1.15, z["holz"], .50, 2, z["platte"])
    fernseher(o, 1.0, wandhoch=1.50)
    telefon(o, .40, -.22, .761, -.4)
    o.p("classic_laptop", -.10, -.26, .762, 0, scale=.62)
    o.p(z["stuhl"], .0, -.82, 0, 172, mass=5.0)
    R.bild("N", 5.38, 1.62, z["bild2"][0], .56, .37)
    R.bild("B", 9.45 if not z.get("zwei") else 9.50, 1.95, *z["bild"])
    R.bild("S", v, 1.75, *z["bild3"])
    R.an("S", .45).p("potted_plant_01", 0, -.40, 0, 30, scale=.8)
    kofferbock(R.an("S", 1.35))
    lose(R.an("S", 1.35), piece("koffer_tonne_blau", lambda: koffer("tonne_blau", .58, .40), 0), 0, -.24, .486, 0, 4.0)
    R = E.raum("bad3", B + .12, 7.29, U, Y1, "wand_weiss", z["badboden"], kachel=(z["fliesen"], 1.45), stuck=.06, vorhang="rollo", stoff="stoff_weiss", heizung=False)
    R.lampe(energie=1.0, reichweite=4.8)
    wanne(R.an("N", 7.47))
    waschbecken(R.an("F", 9.55))
    wc(R.an("F", 8.65))
    papierhalter(R.an("F", 8.28), 0)
    handtuch(R.an("B", 9.55), z["tuch"])
    o = R.an("B", 10.35)
    o.p("side_table_01", 0, -.25, scale=.85)
    lose(o, piece("handtuecher_klein_" + z["tuch"], lambda: handtuecher(z["tuch"], 4, .32, .25, 3), 0), 0, -.25, .469, .05, .7)
    R.frei(7.45, 10.35, "S", .001).fix(piece("badematte_" + z["matte"], lambda: ki.badematte(z["matte"]), 0), solid=False)

    # Zimmer 4 (Einzelzimmer in der Kammer)
    z = S["z4"]
    R = E.raum("zimmer4", K0, T, K1, 3.61, z["wand"], z["boden"], stuck=.10, stoff=z["vorhang"], gardine=True)
    R.lampe(u=9.8, y=2.0)
    _bettplatz(R, "N", 10.76, 1.0, z["bett"], z["laeufer"], k, "vier", z["holz"], hh=1.15, seed=15 + k, kissen=1, schalter=-1)
    _tischplatz(R, "B", 1.55, z["stuhl"], 1.0, z["holz"], .80, 1.48, z["platte"], 6)
    R.teppich(9.35, .95, 10.10, 2.9, z["teppich"])
    R.bild("F", 2.2, 1.65, *z["bild"])
    R.an("S", 9.05).p("vintage_suitcase", 0, -.20, 0, 0, only=["_01_bottom", "_01_clasp", "_01_handle", "_01_top"], mass=5.0, scale=.9)
    R = E.raum("vorraum4", K0, 3.75, 9.70, 5.86, z["wand"], z["boden"], stuck=.08)
    R.lampe(energie=.7, reichweite=3.2)
    garderobe(R.an("N", 9.28), .62, 2, 1)
    R = E.raum("bad4", 9.84, 3.75, K1, 5.86, "wand_weiss", z["badboden"], kachel=(z["fliesen"], 1.45), stuck=.05)
    R.lampe(energie=.9, reichweite=3.6)
    dusche(R.an("N", K1), ecke(E, "N", False))
    waschbecken(R.an("N", 10.155))
    wc(R.an("F", 3.99))
    handtuch(R.an("B", 5.15), z["tuch"], .45)


def _wagen_im_flur(E, R):
    servierwagen(R.an("S", 1.15).neu(0, -.27))
    schuhe(R.an("N", 5.95), "leder", 0, -.18)


def _bank_im_flur(E, R):
    R.an("N", 1.75).p("Ottoman_01", 0, -.34, scale=.8)
    R.an("S", 1.15).p("vintage_grandfather_clock_01", 0, -.29, scale=.88, an="klang:gong")
    schuhe(R.an("S", 2.18), "tonne_braun", 0, -.18)


def hotel2(E):
    """2. OG: Zimmer 21 bis 24, Art déco in Petrol und Messing."""
    _hoteletage(E, dict(
        tuer="lack_petrol", flur="tapete_deco_petrol", paneel="lack_petrol", laeufer="teppich_blau", flurding=_wagen_im_flur,
        flurbilder=((5.55, "gemaelde_4", .56, .60), (2.05, "gemaelde_3", .56, .60)), vorbild=("gemaelde_6", .55, .67),
        z1=dict(wand="tapete_deco_petrol", boden="parkett", vorhang="leinen_natur", bett="samt_rot", laeufer="stoff_rot", holz="eiche_dunkel", platte="leder", stuhl="GreenChair_01", teppich="teppich_blau",
                bild=("gemaelde_4", .62, .66), koffer="leder", badboden="boden_schach", fliesen="fliesen_gruen", tuch="stoff_weiss", matte="wolle_salbei"),
        z2=dict(wand="tapete_deco_schwarz", boden="parkett", vorhang="leinen_senf", bett="stoff_senf", laeufer="stoff_ocker", holz="eiche_dunkel", platte="lack_schwarz", stuhl="dining_chair_02", teppich="teppich_blau",
                bild=("gemaelde_1", .86, .62), koffer="tonne_braun", badboden="boden_schach", fliesen="fliesen", tuch="stoff_senf", matte="wolle_senf"),
        z3=dict(wand="tapete_deco_petrol", boden="parkett", vorhang="leinen_taube", bett="leder", laeufer="stoff_ocker", holz="eiche_dunkel", platte="leder", stuhl="GreenChair_01", teppich="teppich",
                sofa=("sofa_02", 1.0, -.46), tisch=("coffee_table_round_01", .62, .304, 0), sessel="mid_century_lounge_chair",
                bild=("gemaelde_1", 1.0, .72), bild2=("foto_1", .8, .52), bild3=("gemaelde_6", .74, .90), badboden="boden_schach", fliesen="fliesen_bad", tuch="stoff_weiss", matte="wolle_taube"),
        z4=dict(wand="tapete_streifen_salbei", boden="parkett", vorhang="leinen_natur", bett="stoff_salbei", laeufer="stoff_salbei", holz="eiche_dunkel", platte="leder", stuhl="painted_wooden_chair_01", teppich="teppich_blau",
                bild=("gemaelde_2", .8, .6), badboden="boden_schach", fliesen="fliesen_gruen", tuch="stoff_weiss", matte="wolle_salbei")))


def hotel3(E):
    """3. OG: Zimmer 31 bis 34, Damast und Rankentapeten in warmen Tönen."""
    _hoteletage(E, dict(
        tuer="lack_creme", flur="tapete_damast_rot", paneel="lack_creme", laeufer="teppich_kino", flurding=_bank_im_flur,
        flurbilder=((5.55, "gemaelde_1", .72, .52), (.45, "foto_0", .32, .46)), vorbild=("gemaelde_5", .66, .50),
        z1=dict(wand="tapete_ranken", boden="parkett_eiche", vorhang="leinen_natur", bett="stoff_salbei", laeufer="stoff_senf", holz="eiche", platte="leder", stuhl="painted_wooden_chair_01", teppich="teppich_rot",
                bild=("gemaelde_2", .86, .64), koffer="tonne_braun", badboden="boden_terrazzo", fliesen="fliesen_gruen", tuch="stoff_salbei", matte="wolle_salbei"),
        z2=dict(wand="tapete_damast_gold", boden="parkett_eiche", vorhang="samt_rot", bett="samt_rot", laeufer="stoff_rot", holz="eiche_dunkel", platte="leder", stuhl="ArmChair_01", teppich="teppich",
                bild=("gemaelde_3", .62, .65), koffer="leder", badboden="boden_terrazzo", fliesen="fliesen", tuch="stoff_rot", matte="wolle_ziegel"),
        z3=dict(wand="tapete_damast_blau", boden="parkett_eiche", vorhang="leinen_nacht", bett="leinen_nacht", laeufer="stoff_taube", holz="lack_weiss", platte="leder", stuhl="GreenChair_01", teppich="teppich_blau", zwei=True, sofau=3.35,
                sofa=("Sofa_01", 1.2, -.42), tisch=("chinese_tea_table", .85, .425, 45), sessel="ArmChair_01",
                bild=("gemaelde_5", .9, .68), bild2=("foto_3", .8, .52), bild3=("gemaelde_1", .95, .68), badboden="boden_terrazzo", fliesen="fliesen_bad", tuch="stoff_weiss", matte="wolle_taube"),
        z4=dict(wand="tapete_ranken_rosa", boden="parkett_eiche", vorhang="leinen_natur", bett="stoff_ziegel", laeufer="stoff_ziegel", holz="eiche", platte="leder", stuhl="dining_chair_02", teppich="teppich_rot",
                bild=("gemaelde_5", .8, .6), badboden="boden_terrazzo", fliesen="fliesen", tuch="stoff_ziegel", matte="wolle_ziegel")))


def hotel4(E):
    """4. OG: Suite Pont Neuf. Salon mit Kamin und Klavier zur Straße, Bar, Himmelbett zum Hof, Marmorbad mit Wanne am Fenster."""
    U, K0, K1, B = E.U, E.K0, E.K1, E.hof
    TT = lambda pos, nach="+", band="-", art="tuer", **q: E.tuer(pos, nach, band, art, "lack_weiss", **q)
    E.huelle(E.tuer(6.6, "-", "-", "wohnung", "eiche_dunkel"), TT(3.0, "+", "+"))
    E.wand("y", 5.20, 0, U, TT(1.65, "+", "-", "durchgang", w=2.0, hh=2.25), TT(6.6, "+", "-", "durchgang", w=1.5, hh=2.25))
    E.wand("u", 3.30, 5.34, 7.16)
    E.wand("y", 7.16, 0, U, TT(4.75, "+", "+"), TT(7.0, "+", "-"))
    E.wand("u", B - .02, 7.30, Y1, TT(10.7, "+", "+", w=.8))
    # Salon
    R = E.raum("salon", 0, T, U, 5.20, "tapete_damast_gruen", "parkett", stuck=.16, paneel=.92, paneelfarbe="lack_weiss", stoff="samt_rot", gardine=True)
    R.lampe("Chandelier_01", 2.2, 2.75, 1.3, 6.5, .62)
    R.lampe("Chandelier_01", 6.95, 1.95, 1.2, 6.0, .62)
    o = R.an("B", 2.75)
    kamin(o, 1.5)
    o.p("ornate_mirror_01", 0, 0, 1.78, mode="wall", scale=1.55)
    o.p("mantel_clock_01", 0, -.15, 1.121, 0, scale=1.0, an="klang:gong")
    o.p("brass_candleholders", -.52, -.15, 1.121, 0, only=["_02"], mass=.8, scale=.8)
    o.p("brass_candleholders", .52, -.15, 1.121, 0, only=["_02"], mass=.8, scale=.8)
    R.teppich(.95, 1.35, 4.55, 4.2, "teppich")
    R.frei(3.72, 2.75, "B", .012).p("sofa_03", 0, 0, 0, 0, scale=.92)
    R.frei(2.2, 2.75, "B", .012).p("CoffeeTable_01", 0, 0, 0, 0, scale=.85)
    o = R.frei(2.2, 2.75, "B", .012)
    o.p("chess_set", -.30, 0, .444, 10, mass=1.0, scale=.68)
    buchstapel(o, 3, .40, .05, .444, 21)
    o.p("brass_goblets", .12, -.18, .444, 0, only=["_02"], mass=.25, scale=.62)
    R.frei(1.85, 1.35, "N", .0).p("ArmChair_01", 0, 0, 0, 12)
    R.frei(1.95, 4.12, "S", .0).p("ArmChair_01", 0, 0, 0, -14)
    o = R.an("N", 4.55)
    mo.set_piano(o.H, *o.at(0, -.0, 0), o.rot)
    o.p("metal_stool_02", 0, -.95, 0, 20, scale=1.0, mass=4.0)
    R.bild("N", 4.55, 1.78, "gemaelde_1", 1.0, .72)
    o = R.an("S", 4.555)
    o.p("side_table_tall_01", 0, -.26, 0, 0)
    o.p("marble_bust_01", 0, -.26, .762, 0, mass=6.0, scale=.9)
    R.teppich(5.75, .85, 8.15, 3.05, "teppich")
    R.frei(6.95, 1.95, "S").p("round_wooden_table_01", 0, 0, .0, 20, scale=.76)
    o = R.frei(6.95, 1.95, "S")
    o.p("brass_candleholders", 0, 0, .770, 0, only=["_01"], solid=False, scale=.55)
    for a in (35, 145, 215, 325):
        q = R.frei(6.95 + .74 * math.sin(math.radians(a)), 1.95 - .74 * math.cos(math.radians(a)), a + 180)
        q.p("GreenChair_01", 0, 0, .001, 0, mass=6.0)
        w = math.radians(a)
        o.p("tea_set_01", .34 * math.sin(w), -.34 * math.cos(w), .770, a, only=["_plate_large_circular_03"], solid=False)
    barwagen(R.an("F", 4.42).neu(0, -.27))
    R.an("F", 1.35).p("fancy_picture_frame_02", 0, 0, 1.75, mode="wall", scale=1.1)
    R.an("F", 4.42).p("fancy_picture_frame_01", 0, 0, 1.72, mode="wall", scale=1.2)
    R.an("B", 4.72).p("potted_plant_01", 0, -.36, 0, 60)
    # Bar
    R = E.raum("bar", 0, 5.34, 3.30, 7.16, "tapete_deco_schwarz", "parkett", stuck=.10, paneel=.92, paneelfarbe="lack_schwarz")
    R.lampe("", 1.0, 5.75, .7, 3.6, .75)
    o = R.an("N", 1.06)

    def rueck():
        b = MeshBuilder()
        w = 1.96
        b.box(-w / 2, -.34, 0, w / 2, 0, .92, "lack_schwarz")
        b.box(-w / 2 - .02, -.36, .92, w / 2 + .02, 0, .95, "marmor_dunkel")
        for i in range(4):
            b.sweep(rect(-w / 2 + .03 + i * w / 4, .12, -w / 2 - .03 + (i + 1) * w / 4, .86), [(0, .335), (0, .352), (-.01, .356), (-.02, .335)][::-1], front(), "messing", closed=True)
        b.box(-w / 2, -.012, .95, w / 2, -.002, 2.18, "spiegel")
        for z in (1.32, 1.70, 2.08):
            b.box(-w / 2 + .01, -.17, z, w / 2 - .01, -.014, z + .010, "glas")
            b.tube([(-w / 2 + .01, -.17, z + .005), (w / 2 - .01, -.17, z + .005)], .006, "messing", 8)
        for x in (-w / 2, 0, w / 2):
            b.tube([(x, -.16, .95), (x, -.16, 2.20)], .009, "messing", 10)
        b.box(-w / 2 - .03, -.20, 2.18, w / 2 + .03, 0, 2.24, "lack_schwarz")
        return b
    o.fix(piece("rueckbar", rueck, .003))
    r = random.Random(4)
    for z in (1.332, 1.712):
        for i in range(12):
            if i not in (5, 6) or z > 1.5:
                o.p("wine_bottles_01", -.86 + i * .156, -.095, z, r.uniform(0, 360), only=[r.choice(("_bordeaux", "_alsace", "_burgundy", "_champagne"))], solid=False, scale=.92)
    for i in range(6):
        o.p("brass_goblets", -.70 + i * .28, -.18, .952, i * 40, only=[("_01", "_02", "_03")[i % 3]], mass=.25, scale=.72)
    q = R.frei(1.06, 6.32, "S")
    q.neu(-.95, .25).fix(piece("bartheke", lambda: la.desk(1.9, .5, 1.06, "lack_schwarz", "marmor", True), .003))
    q.p("wooden_bowl_01", -.55, 0, 1.102, 0, mass=.5, scale=.8)
    q.p("lemon", -.56, .02, 1.130, 0, solid=False)
    q.p("lemon", -.51, -.03, 1.128, 80, solid=False)
    K = Kreis(R, "bar", "F", 6.95)
    K.tisch(q, .62, 0, 1.10, .5, 3.0)
    for x in (-.55, .15):
        q.p("bar_chair_round_01", x, -.58, 0, 180, mass=5.0)
    # Diele
    R = E.raum("diele", 3.44, 5.34, U, 7.16, "tapete_damast_gruen", "boden_schach", stuck=.12, paneel=.92, paneelfarbe="lack_weiss")
    R.lampe(u=6.2, energie=1.1)
    o = R.an("S", 4.62)
    o.p("ClassicConsole_01", 0, -.30, scale=.80)
    o.p("brass_vase_01", -.36, -.26, .762, 0, mass=1.5, scale=.62)
    o.p("ornate_mirror_01", 0, 0, 1.62, mode="wall", scale=1.3)
    telefon(o, .32, -.26, .762)
    R.bild("B", 6.25, 1.62, "gemaelde_4", .70, .74)
    R.an("B", 6.25).p("Ottoman_01", 0, -.33, scale=.9)
    R.teppich(4.3, 5.85, 7.5, 6.75, "teppich_rot")
    K = Kreis(R, "diele", "N", 5.62)
    K.wand(R.an("N", 5.95), z=1.8)
    # Schlafzimmer
    R = E.raum("schlafen", 0, 7.30, B - .02, Y1, "tapete_damast_rot", "parkett", stuck=.14, stoff="leinen_natur", gardine=True)
    R.lampe("Chandelier_01", 3.6, 9.5, 1.1, 6.0, .62)
    himmelbett(R.an("B", 9.45))
    K = Kreis(R, "nacht", "B", 8.40, .80)
    for y in (8.13, 10.77):
        o = R.an("B", y)
        nachttisch(o, "eiche_dunkel", .46)
        K.tisch(o, 0, -.20, .55, .45, 3.0)
    R.teppich(1.2, 7.95, 4.6, 10.95, "teppich")
    R.an("S", 2.15).p("GothicCabinet_01", 0, -.50, scale=.86)
    R.frei(2.75, 9.45, "F", .012).p("Ottoman_01", 0, .0, 0, 0, scale=1.0)
    o = R.an("N", 5.05)
    fernseher(o, 1.10, 1.5, "eiche_dunkel")
    o = R.an("F", 8.65)
    schreibtisch(o, 1.15, "eiche_dunkel", .50, 2, "leder")
    o.p("ornate_mirror_01", 0, 0, 1.42, mode="wall", scale=1.2)
    o.p("brass_vase_04", -.42, -.20, .761, 0, mass=.4)
    o.p("brass_vase_03", -.30, -.16, .761, 0, mass=.4)
    o.p("GreenChair_01", 0, -.80, 0, 176, mass=6.0)
    R.frei(4.6, 10.2, -60, .0).p("ArmChair_01")
    R.an("N", 1.45).p("potted_plant_02", 0, -.36, 0, 20, scale=.9)
    # Ankleide
    R = E.raum("ankleide", B + .12, 7.30, U, Y1, "tapete_ranken_rosa", "parkett", stuck=.08, vorhang="rollo", stoff="stoff_weiss", heizung=False)
    R.lampe()
    schrank(R.an("F", 9.55), "lack_weiss")
    o = R.an("B", 9.30)
    o.fix(piece("ankleidespiegel", lambda: la.mirror_glass(.80, 1.80), .002), 0, 0, .25, solid=False)
    R.frei(7.45, 9.35, "F").p("chinese_stool", 0, 0, 0, 0, scale=.75, mass=4.0)
    o = R.an("N", 7.60)
    x = kommode(o, (.6, .6), ("lade", "lade"), "lack_weiss", "marmor", .78)
    o.p("vintage_suitcase", -.25, -.24, .782, 0, only=["_02_bottom", "_02_clasp", "_02_handle", "_02_top"], mass=4.0, scale=.72)
    lose(o, piece("handtuecher_weiss_4", lambda: handtuecher("stoff_weiss", 4), 0), .32, -.24, .782, 0, .8)
    bademantel(R.an("F", 8.32))
    schuhe(R.an("B", 8.55), "leder", 0, -.18)
    # Bad
    R = E.raum("bad", K0, T, K1, 5.86, "wand_weiss", "boden_schach", kachel=("marmor", 1.35), stuck=.08, vorhang="gardine", stoff="stoff_weiss", heizung=False)
    R.lampe(u=10.0, y=2.2)
    R.lampe(u=10.0, y=4.5, energie=.9)
    wanne(R.an("S", 10.08).neu(0, -.40))
    doppelwaschtisch(R.an("F", 3.42))
    dusche(R.an("N", K1), ecke(E, "N", False))
    wc(R.an("N", 9.25))
    papierhalter(R.an("N", 9.62))
    handtuch(R.an("B", 4.55), "stoff_weiss")
    bademantel(R.an("B", 5.35))
    o = R.an("B", 1.95)
    o.p("side_table_01", 0, -.25, scale=.85)
    o.fix(piece("handtuecher_weiss_4", lambda: handtuecher("stoff_weiss", 4), 0), 0, -.25, .468, 0, False)
    R.frei(10.0, 2.05, "S", .001).fix(piece("badematte_wolle_creme", lambda: ki.badematte("wolle_salbei"), 0), solid=False)
    R.an("S", 9.02).p("brass_vase_01", 0, -.18, 0, 0, mass=1.5)
    R.bild("B", 1.95, 1.72, "gemaelde_3", .55, .58)


def hotel5(E):
    """5. OG unter dem Dach: Personaletage. Wäscherei, Aufenthaltsraum mit Teeküche und Spinden, Wäschelager, Kammer, Bad, Hausdame."""
    U, K0, K1, B = E.U, E.K0, E.K1, E.hof
    TT = lambda pos, nach="+", band="-", art="tuer", **q: E.tuer(pos, nach, band, art, "lack_salbei", **q)
    E.huelle(E.tuer(6.6, "-", "-", "wohnung", "lack_salbei"), TT(4.55, "+", "+", "glas"))
    E.wand("y", 5.40, 0, U, TT(3.55, "-", "+"), TT(5.35, "-", "-", "glas"))
    E.wand("u", 4.25, T, 5.40)
    E.wand("y", 7.10, 0, U, TT(1.0, "+", "-"), TT(4.9, "+", "+"), TT(7.5, "+", "-"))
    E.wand("u", 1.90, 7.24, Y1)
    E.wand("u", B - .02, 7.24, Y1)
    # Flur
    R = E.raum("flur", 0, 5.54, U, 7.10, "wand_flur", "linoleum", stuck=.03, paneel=1.05, paneelfarbe="k_salbei")
    R.lampe(u=6.6)
    R.lampe(u=2.2)
    waeschewagen(R.an("N", 2.45).neu(0, -.32), 3)
    for se, u, txt, w in (("S", 3.55, "BLANCHISSERIE", .62), ("S", 5.35, "SALLE DU PERSONNEL", .84), ("N", 1.0, "LINGERIE", .42), ("N", 4.9, "PRIVÉ", .30), ("N", 7.5, "DOUCHE", .36)):
        emailschild(R.an(se, u), txt, w, 2.34)
    R.an("N", 6.25).p("wall_clock", 0, 0, 1.95, mode="wall")
    pinnwand(R.an("S", 7.0), 1.1, .72, 1.62, 8)
    R.an("S", 1.0).p("plastic_broom", 0, -.29, 0, 0)
    R.an("S", 1.75).p("wooden_bucket_02", 0, -.32, 0, 0, scale=.75, mass=2.0)
    R.an("N", 3.6).p("WetFloorSign_01", 0, -.24, 0, 20, mass=1.0)
    R.an("F", 5.85).p("korean_fire_extinguisher_01", 0, -.17, 0, 0, scale=.8)
    leuchtkasten(R.an("F", 6.6), "SORTIE", 2.33)
    # Wäscherei
    R = E.raum("waescherei", 0, T, 4.25, 5.40, "wand_weiss", "boden_terrazzo", kachel=("fliesen", 1.50), stuck=.03, vorhang="rollo", stoff="stoff_weiss")
    R.lampe(u=2.1, y=1.9)
    R.lampe(u=2.1, y=4.1)
    for y in (2.05, 2.72, 3.39):
        waschmaschine(R.an("B", y))

    def brett():
        b = MeshBuilder()
        b.box(-1.05, -.60, .865, 1.05, -.0, .90, "eiche")
        return b
    o = R.an("B", 2.72)
    o.fix(piece("waschbrett", brett, .003))
    for i, (x, f) in enumerate(((-.85, "stoff_weiss"), (-.45, "stoff_taube"), (.05, "stoff_weiss"))):
        lose(o, piece(f"handtuecher_{f}_{3 + i}", lambda: handtuecher(f, 3 + i, .34, .30, i), 0), x, -.30, .901, 0, .8)
    o.p("all_purpose_cleaner", .50, -.20, .901, 10, mass=1.0)
    o.p("multi_cleaner_bottle", .68, -.18, .901, 0, mass=.6)
    o.p("all_purpose_cleaner", .86, -.22, .901, 60, mass=1.0)

    def bord():
        b = MeshBuilder()
        for z in (1.62, 1.98):
            b.box(-1.0, -.28, z, 1.0, 0, z + .028, "eiche")
            for x in (-.85, 0, .85):
                b.prism([(-.24, z), (-.02, z), (-.02, z - .18)], [], x - .010, x + .010, side(), "lack_salbei")
        return b
    o.fix(piece("waschbord", bord, .002))
    r = random.Random(2)
    for z in (1.649, 2.009):
        for i in range(5):
            if r.random() < .75:
                o.fix(piece("handtuecher_bord_4", lambda: handtuecher("stoff_weiss", 4, .33, .24, 5), 0), -.80 + i * .40, -.145, z, 0, False)
            else:
                o.p("wicker_basket_01", -.80 + i * .40, -.145, z, 0, solid=False, scale=.85)
    mangel(R.an("F", 1.95))
    emailschild(R.an("F", 1.95), "ATTENTION AUX MAINS", 1.05, 1.92, .095, "lack_rot")
    R.an("F", 3.25).p("wall_clock", 0, 0, 1.95, mode="wall")
    R.an("S", 2.30).p("industrial_wall_lamp", 0, 0, 1.9, mode="wall", solid=False)
    buegelbrett(R.frei(2.05, 4.45, "S"))
    waeschewagen(R.frei(2.05, 2.75, "F"), 1)
    o = R.an("F", 3.72)
    o.p("wicker_basket_01", 0, -.24, 0, 90, mass=1.0, scale=1.3)
    o = R.an("N", .95)
    waescheregal(o, 1.5, 2.05, 5, 4)
    # Aufenthaltsraum
    R = E.raum("aufenthalt", 4.39, T, U, 5.40, "wand_kueche", "linoleum", stuck=.03, vorhang="schal", stoff="stoff_senf")
    R.lampe(u=6.4, y=1.9)
    R.lampe(u=6.6, y=4.3)
    li = ecke(E, "B") == "l"
    kueche(R.an("B", .75 if li else 3.15), "lack_salbei", "eiche", "fliesen", None)
    mo.set_fridge(E.H, *R.an("B", 3.58).at(0, -.02), R.an("B", 3.58).rot, "emaille_mint")
    spinde(R.an("N", 7.45), 5, "lack_petrol")
    sc_ = R.an("N", 7.45).neu(0, -1.05)
    sc_.fix(piece("umkleidebank", lambda: sc.bench(1.4, .42, .30, "kiefer", "schmiedeeisen"), .002))
    o = R.frei(6.75, 1.75, "S")
    tisch(o, 1.4, .8, .75, "eiche", "lack_schwarz")
    for i, (x, y, d) in enumerate(((-.38, -.62, 180), (.38, -.60, 176), (-.36, .62, 0), (.40, .64, 6))):
        o.p("SchoolChair_01" if i % 2 else "painted_wooden_chair_01", x, y, 0, d + 0, mass=4.0)
    o.p("tea_set_01", -.32, -.12, .752, 0, only=["_cup_small_01"], mass=.2)
    o.p("tea_set_01", .30, .14, .752, 40, only=["_cup_small_02"], mass=.2)
    o.p("wicker_basket_01", 0, 0, .752, 0, solid=False, scale=.7)
    for i, (x, y) in enumerate(((-.05, -.02), (.06, .03))):
        o.p("croissant", x, y, .775, i * 60, mass=.08)
    papiere(o, .48, -.15, .752, 3, 2, .10, .10)
    R.an("F", 2.55).p("drawer_cabinet", 0, -.28, scale=.9)
    R.an("F", 2.55).p("boombox", 0, -.28, 1.69, 0, scale=.62, an="klang:radio", dauer=True)
    R.an("F", 1.15).p("dartboard", 0, 0, 1.70, mode="wall")
    R.an("B", 4.55).p("postcard_set_01", 0, 0, 1.60, mode="wall")
    R.an("F", 3.55).p("potted_plant_01", 0, -.38, 0, 0, scale=.9)
    # Wäschelager
    R = E.raum("waeschelager", 0, 7.24, 1.90, Y1, "wand_weiss", "linoleum", stuck=.03)
    R.lampe(energie=1.1)
    for i, y in enumerate((8.95, 10.2)):
        waescheregal(R.an("B", y), 1.2, 2.1, 5, i)
    waescheregal(R.an("F", 10.2), 1.2, 2.1, 5, 2, ("stoff_taube", "stoff_salbei", "stoff_weiss"))
    o = R.an("N", .95)
    R.an("F", 8.85).p("cardboard_box_01", 0, -.30, 0, 8)
    R.an("F", 8.85).p("cardboard_box_01", 0, -.30, .342, -6, scale=.9, mass=3.0)
    # Kammer des Zimmermädchens
    R = E.raum("schlafkammer", 2.04, 7.24, B - .02, Y1, "tapete_streifen_salbei", "dielen", stuck=.04, stoff="leinen_natur", gardine=True)
    R.lampe(u=4.2)
    for i, (y, c) in enumerate(((8.65, "stoff_ziegel"), (10.5, "stoff_taube"))):
        o = R.an("B", y)
        o.fix(piece(f"bett_schmal_{c}", lambda: mo.bed(.95, 1.95, "eiche", c, "stoff_weiss", .92, 4 + i, 1), .003))
    o = R.an("B", 9.575)
    nachttisch(o, "eiche", .46, .38, .55, 0, "eiche")
    K = Kreis(R, "kammer", "B", 9.28, .80)
    K.tisch(o, 0, -.20, .55, .5, 3.4, "messing", .9)
    o.p("alarm_clock_01", .14, -.28, .551, 10, scale=.8, an="klang:ticken")
    R.teppich(2.5, 9.18, 4.3, 9.98, "teppich_blau")
    o = R.an("F", 10.55)
    schrank(o, "eiche")
    o = R.an("F", 9.05)
    schreibtisch(o, 1.0, "eiche", .50, 1, "leder")
    o.p("ornate_mirror_01", 0, 0, 1.45, mode="wall")
    o.p("cassette_player", .34, -.20, .761, 0, an="klang:radio", dauer=True)
    buchstapel(o, 3, -.34, -.22, .761, 14)
    o.p("painted_wooden_chair_01", 0, -.72, 0, 172, mass=4.0)
    R.bild("B", 8.65, 1.55, "foto_2", .40, .56)
    R.bild("B", 10.5, 1.55, "foto_3", .62, .42)
    schuhe(R.an("S", 3.35), "leder", 0, -.18)
    schuhe(R.an("S", 3.65), "lack_wein", 0, -.18)
    garderobe(R.an("S", 3.4), .9, 3, 5)
    R.an("N", 4.55).p("potted_plant_02", 0, -.40, 0, 0, scale=.85)
    # Bad
    R = E.raum("bad", B + .12, 7.24, U, Y1, "wand_weiss", "boden_terrazzo", kachel=("fliesen_bad", 1.80), stuck=.03, vorhang="rollo", stoff="stoff_weiss", heizung=False)
    R.lampe(energie=1.1, reichweite=4.8)
    dusche(R.an("N", U), ecke(E, "N", False))
    waschbecken(R.an("F", 9.52))
    wc(R.an("F", 8.62))
    papierhalter(R.an("F", 8.25))
    handtuch(R.an("B", 9.1), "stoff_taube")
    handtuch(R.an("B", 9.9), "stoff_senf")
    o = R.an("B", 10.95)
    schwerlast(o, .8, 1.5, 4, .34, "lack_weiss", "kiefer")
    for z, n in ((.10, 5), (.55, 4), (.99, 3)):
        lose(o, piece(f"handtuecher_bad_{n}", lambda: handtuecher("stoff_weiss", n, .30, .24, n), 0), -.18, -.17, z + .003, 0, .8)
    o.p("wicker_basket_01", .20, -.17, .102, 0, mass=.6, scale=.75)
    o.p("medical_box", .16, -.17, .562, 0, mass=1.0, scale=.55)
    R.frei(7.95, 10.35, "S", .001).fix(piece("badematte_wolle_taube", lambda: ki.badematte("wolle_taube"), 0), solid=False)
    # Hausdame
    R = E.raum("hausdame", K0, T, K1, 5.86, "tapete_streifen_creme", "dielen", stuck=.04, stoff="leinen_natur", gardine=True)
    R.lampe(u=10.0, y=1.9)
    R.lampe(u=10.0, y=4.6, energie=.9)
    o = R.an("F", 1.75)
    schreibtisch(o, 1.4, "eiche", .60, 3, "leder")
    schreibmaschine(o, 0, -.02 - .0, .761, "lack_wein")
    telefon(o, .52, -.26, .761)
    o.p("binder_notebook", -.48, -.30, .762, 10, only=["_closed"], mass=.6)
    o.p("GreenChair_01", 0, -.92, 0, 170, mass=6.0)
    K = Kreis(R, "dame", "F", 2.62)
    K.tisch(o, -.52, -.12, .76, .5, 3.4)
    o.fix(piece("schluesselbrett_h", lambda: la.key_rack(6, 3), .001), -.55, 0, 1.32, solid=False)
    waescheregal(R.an("F", 4.35), 1.5, 2.1, 5, 6)
    o = R.an("N", 9.75)
    o.p("vintage_wooden_drawer_01", 0, -.50, 0, 0, scale=.88)
    o.p("mantel_clock_01", -.35, -.40, .962, 0, an="klang:ticken")
    for i, x in enumerate((.05, .42)):
        lose(o, piece(f"handtuecher_dame_{i}", lambda: handtuecher(("stoff_salbei", "stoff_weiss")[i], 4 + i, .33, .28, i), 0), x, -.42, .962, 0, .8)
    R.bild("N", 9.75, 1.72, "karte", .95, .58)
    o = R.an("B", 2.30)
    o.p("painted_wooden_cabinet", 0, -.32, 0, 0, scale=.9)
    o.p("wicker_basket_02", -.25, -.28, 1.064, 0, only=["_base"], mass=.6, scale=.8)
    o.p("potted_plant_04", .28, -.26, 1.064, 0, mass=.6)
    R.teppich(9.55, 1.0, 10.55, 2.6, "teppich_rot")


# ==== KINO =========================================================================================================
def filmkarton(o, x, y, z, rot, m="k_salbei"):
    """Archivkarton mit Griffloch und Etikett, greifbar."""
    def f():
        b = MeshBuilder()
        b.box(-.16, -.20, 0, .16, .20, .22, m)
        b.box(-.166, -.206, .16, .166, .206, .262, m)
        b.box(-.06, -.2075, .05, .06, -.2, .12, "papier")
        b.box(-.045, -.2085, .20, .045, -.206, .225, "lack_schwarz")
        for j in range(3):
            b.box(-.05, -.2082, .062 + j * .017, .03, -.2074, .067 + j * .017, "lack_grau")
        return b
    lose(o, piece("filmkarton_" + m, f, .002), x, y, z, rot, 3.0)


def bleiglas(o, z0, w, hh):
    """Art-déco-Gitter vor dem Fenster: Sonnenstrahlen über einem Stufenbogen, Messing und farbige Gläser."""
    def f():
        b = MeshBuilder()
        x0, x1 = -w / 2, w / 2
        b.sweep(rect(x0, 0, x1, hh), [(-.03, 0), (-.03, .030), (.03, .030), (.03, 0)], front(), "messing", closed=True)
        steg = lambda p, q, d=.012: b.tube([(p[0], -.014, p[1]), (q[0], -.014, q[1])], d / 2, "schmiedeeisen", 6)
        m = hh * .42
        for i in range(-1, 2):
            steg((i * w / 4, 0), (i * w / 4, m))
        for i in range(1, 4):
            steg((x0, m * i / 3), (x1, m * i / 3))
        for k in range(1, 12):                                # Strahlen
            a = math.pi * k / 12
            c, q = math.cos(a), math.sin(a)
            L = min(w / 2 / max(abs(c), 1e-4), (hh - m) / q)
            steg((.22 * c, m + .22 * q), (L * c, m + L * q))
        for r in (.22, .42, w / 2 - .03):
            b.tube([(r * math.cos(math.pi * i / 28), -.014, m + r * math.sin(math.pi * i / 28)) for i in range(29)], .006, "schmiedeeisen", 6)

        def feld(r0, r1, k, mat):
            a, c = math.pi * k / 12 + .015, math.pi * (k + 1) / 12 - .015
            b.prism([(r0 * math.cos(a), m + r0 * math.sin(a)), (r1 * math.cos(a), m + r1 * math.sin(a)), (r1 * math.cos(c), m + r1 * math.sin(c)), (r0 * math.cos(c), m + r0 * math.sin(c))], [], .006, .011, front(), mat)
        for k in range(12):
            feld(.235, .41, k, ("k_senf", "k_ziegel")[k % 2])
            if k % 2:
                feld(.435, w / 2 - .045, k, "k_salbei")
        b.prism([(.21 * math.cos(math.pi * i / 20), m + .21 * math.sin(math.pi * i / 20)) for i in range(21)], [], .006, .013, front(), "messing")
        for i in range(4):
            for j in (0, 2):
                if (i + j // 2) % 2 == 0:
                    b.box(x0 + w / 4 * i + .015, -.011, m * j / 3 + .015, x0 + w / 4 * (i + 1) - .015, -.006, m * (j + 1) / 3 - .015, "k_ziegel" if j else "k_senf")
        return b
    o.fix(piece(f"bleiglas_{w}_{hh:.2f}", f, 0), 0, -.046, z0, solid=False)


def kino1(E):
    """1. OG über dem Saal: Treppenhalle, Direktion, Filmarchiv, Vorführraum, Schneideraum, WC. Dazu die ganze Wendeltreppe."""
    U = E.U
    mit_auge(E, "halle")
    wendeltreppe(E)
    TT = lambda pos, nach="+", band="-", art="tuer", **q: E.tuer(pos, nach, band, art, "lack_wein", **q)
    E.wand("u", 3.90, T, 4.20, TT(3.40, "+", "+", "glas"))
    E.wand("y", 4.20, 0, U, TT(3.05, "+", "+", "glas"), TT(5.45, "-", "-"))
    E.wand("u", 4.55, 4.34, Y1, TT(8.75, "+", "-"))
    E.wand("y", 7.60, 4.69, U, TT(5.45, "+", "-"), TT(9.95, "+", "+", w=.8))
    E.wand("u", 9.06, 4.34, 7.60)
    # Treppenhalle
    R = E.raum("halle", 0, T, 3.90, 4.20, "tapete_deco_schwarz", "parkett", stuck=.14, paneel=.95, paneelfarbe="lack_wein", vorhang=None, heizung=False)
    R.lampe(u=3.1, y=1.9, energie=1.0)
    bleiglas(R.an("S", 1.13), .66, 1.56, 2.48)
    K = Kreis(R, "halle", "N", 2.35)
    K.wand(R.an("N", 1.95), z=1.85)
    K.wand(R.an("F", 1.0), z=1.85)
    plakat(R.an("N", 1.15), 0, 1.72)
    plakat(R.an("F", 1.75), 1, 1.72)
    leuchtkasten(R.an("N", 3.05), "ARCHIVES", 2.42, .72, "leuchtschrift", "lack_wein")
    leuchtkasten(R.an("F", 3.40), "DIRECTION", 2.42, .78, "leuchtschrift", "lack_wein")
    o = R.an("F", 1.62)
    for i, x in enumerate((-.30, .30)):                       # zwei alte Kinositze an der Wand
        q = o.neu(x)
        q.fix(piece("kinositz", la.cinema_seat, 0))
        q.move(piece("kinoklappe", la.cinema_flap, 0), 0, -.10, .43, ("kipp", 78))
    R.an("N", .52).p("potted_plant_01", 0, -.40, 0, 30, scale=.95)
    # Direktion
    R = E.raum("direktion", 4.04, T, U, 4.20, "tapete_deco_petrol", "parkett", stuck=.18, paneel=.95, paneelfarbe="eiche_dunkel", stoff="samt_rot", gardine=True)
    R.lampe("Chandelier_01", 7.3, 2.2, 1.4, 6.5, .72)
    R.teppich(6.6, .95, 10.2, 3.35, "teppich")
    o = R.frei(8.55, 2.10, "B", .012)
    o.neu(0, .38).fix(piece("direktorentisch", _direktorentisch, .003))
    for x in (-.93, .57):
        for j, hh in enumerate((.20, .20, .20)):
            o.move(piece("direktorlade", lambda: drawer(.36, .195, .55, "eiche_dunkel"), .0015), -x, -.36 + .74, .10 + j * .20, ("zug", 28), math.pi)
    schreibmaschine(o.neu(0, 0, 0, math.pi), -.62, .02, .782, "lack_schwarz")
    q = o.neu(0, 0, 0, math.pi)                               # vom Direktor aus gesehen
    telefon(q, .62, -.05, .782, .3)
    papiere(q, .08, -.12, .785, 5, 7, .24, .12)
    q.p("binder_notebook", .30, .14, .783, 14, only=["_closed"], mass=.6)
    K = Kreis(R, "direktor", "F", 2.95)
    K.tisch(q, .34, .26, .782, .55, 3.4)
    R.frei(9.62, 2.10, "B", .012).p("mid_century_lounge_chair", 0, 0, 0, 8, scale=.95)
    for y, d in ((1.45, 96), (2.75, 84)):
        R.frei(7.25, y, d, .012).p("GreenChair_01", mass=6.0)
    o = R.an("S", 5.85)
    o.p("sofa_02", 0, -.46, 0, 0, scale=1.05)
    for i, (u, a) in enumerate(((5.05, 2), (5.85, 5), (6.65, 3))):
        plakat(R.an("S", u), a, 1.80, .92, "schriftgold")
    R.frei(5.85, 1.86, "S").p("coffee_table_round_01", 0, 0, 0, 0, scale=.62)
    q = R.frei(5.85, 1.86, "S")
    q.p("brass_goblets", -.12, .05, .306, 0, only=["_01"], mass=.25, scale=.6)
    q.p("wine_bottles_01", .08, .10, .306, 0, only=["_bordeaux"], mass=.9, scale=.95)
    o = R.an("N", 8.05)                                       # Regal mit Preisen und Büchern
    buecherwand(o, 2.1, 2.45, "eiche_dunkel", 6, 3, ("wooden_bowl_01", "brass_vase_03", "potted_plant_04"), .55)
    o = R.an("N", 6.55)
    o.fix(piece("preisvitrine", _vitrine, .002))
    for z, a in ((.93, (0, 1, 0)), (1.31, (1, 0, 1)), (1.69, (0, 1, 0))):
        for i, k in enumerate(a):
            preis(o, -.20 + i * .20, -.17, z + .003, .1 * i, k)
    tresor(R.an("F", 3.72))
    o = R.an("F", 3.72)
    o.p("filmstrip_projector_8mm", 0, -.31, 1.022, 0, scale=.85)
    R.bild("F", 1.05, 1.70, "gemaelde_1", 1.0, .72)
    K2 = R.an("S", 7.85)
    K2.p("standing_chalkboard_01", 0, -.52, 0, 0, scale=.95)
    garderobe(R.an("B", 1.35), .7, 1, 4)
    R.an("B", 2.35).p("vintage_grandfather_clock_01", 0, -.29, 0, 0, scale=.95, an="klang:gong")
    # Filmarchiv
    R = E.raum("archiv", 0, 4.34, 4.55, Y1, "wand_arbeit", "dielen", stuck=.05, vorhang="rollo", stoff="leinen_senf")
    R.lampe("hanging_industrial_lamp", 1.02, 7.1, 1.1, 5.5, 1.35)
    R.lampe("hanging_industrial_lamp", 3.35, 6.6, 1.1, 5.5, 1.35)
    R.lampe("hanging_industrial_lamp", 3.0, 10.4, 1.1, 5.5, 1.35)
    for i, y in enumerate((5.0, 6.02, 7.04, 8.06, 9.08)):
        filmregal(R.an("B", y), 1.0, 2.24, 5, i)
    for i, y in enumerate((6.35, 7.37, 8.39)):                # freistehende Doppelreihe
        filmregal(R.frei(1.96, y, "B").neu(0, .0), 1.0, 2.24, 5, 10 + i)
        filmregal(R.frei(1.97, y, "F").neu(0, .0), 1.0, 2.24, 5, 20 + i)
    filmregal(R.an("F", 7.55), 1.0, 2.24, 5, 31)
    for i, (se, p, txt) in enumerate((("B", 5.0, "A – C"), ("B", 6.02, "D – G"), ("B", 7.04, "H – L"), ("B", 8.06, "M – P"), ("B", 9.08, "Q – S"), ("F", 7.55, "T – Z"))):
        emailschild(R.an(se, p).neu(0, -.43), txt, .26, 2.13, .045, "lack_schwarz")
    o = R.an("F", 5.65)
    zs = schwerlast(o, 1.2, 2.0, 4, .45, "lack_anthrazit", "eiche")
    for k, z in enumerate(zs[:3]):
        for i in range(3):
            filmkarton(o, -.38 + i * .38, -.225, z + .002, 0, ("k_salbei", "k_senf", "k_taube")[(i + k) % 3])
    o.p("Megaphone_01", -.35, -.22, zs[3], 20, solid=False)
    o.p("vintage_video_camera", .05, -.22, zs[3] + .002, 0, mass=1.0, scale=1.4)
    o.p("cardboard_box_01", .36, -.22, zs[3] + .002, 4, mass=1.0, scale=.75)
    o = R.an("F", 10.35)                                      # Umspultisch
    schreibtisch(o, 1.5, "eiche", .62, 2, "lack_schwarz")
    _umspuler(o)
    dosenstapel(o, .54, -.36, .761, 4, ("edelstahl", "zink", "lack_ocker"))
    o.p("wooden_stool_01", 0, -.86, 0, 20, mass=3.0, scale=1.1)
    R.frei(2.95, 5.55, 65).p("wooden_ladder", 0, 0, 0, 0, scale=1.0)
    dosenstapel(R.an("N", .52), 0, -.30, 0, 8, ("zink", "edelstahl", "lack_grau"))
    dosenstapel(R.an("N", .95), 0, -.33, 0, 5, ("edelstahl", "lack_petrol", "zink"))
    plakat(R.an("N", 3.45), 3, 1.65)
    # Vorführraum
    R = E.raum("vorfuehrung", 4.69, 4.34, 9.06, 7.60, "wand_kinosaal", "teppich_kino", stuck=.0, paneel=.95, paneelfarbe="lack_schwarz")
    R.lampe(u=6.2, y=5.97, energie=1.0)
    K = Kreis(R, "vorfuehrung", "N", 6.15)
    K.wand(R.an("S", 7.4), z=1.75, energie=.45)
    K.wand(R.an("N", 7.4), z=1.75, energie=.45)
    o = R.an("F", 5.97)
    o.fix(piece("probeleinwand", lambda: _leinwand(2.30, 1.294), .003), 0, 0, .95, solid=False)
    o.geraet("tv", None, 0, -.062, .95 + .647 + .06, w=2.30, h=1.294)
    for s in (-1, 1):
        o.fix(piece(f"probevorhang_{s}", lambda: curtain(.40, 2.75, 4 + s, 5, "samt_rot", .045), 0), s * 1.38 - .20, -.12, 2.86, solid=False)

    def schabracke():
        b = MeshBuilder()
        b.box(-1.60, -.20, 2.78, 1.60, 0, 3.0, "lack_wein")
        b.sweep([(1.6, 2.80), (-1.6, 2.80)], [(0, .19), (0, .215), (-.03, .215), (-.03, .19)], front(), "schriftgold")
        return b
    o.fix(piece("schabracke", schabracke, .003), solid=False)
    for u in (6.75, 7.62):
        for y in (5.37, 5.97, 6.57):
            q = R.frei(u, y, "F").neu(0, .28)
            q.fix(piece("kinositz", la.cinema_seat, 0))
            q.move(piece("kinoklappe", la.cinema_flap, 0), 0, -.10, .43, ("kipp", 78))
    projektor(R.frei(5.18, 5.97, "F"), "lack_salbei")
    # Schneideraum
    R = E.raum("schneideraum", 4.69, 7.74, U, Y1, "wand_arbeit", "linoleum", stuck=.06, vorhang="rollo", stoff="leinen_senf")
    R.lampe(u=6.2, y=9.6)
    R.lampe(u=9.3, y=9.6)
    o = R.an("N", 7.13)
    schneidetisch(o.neu(0, -.10))
    R.frei(7.13, 10.15, "N").p("dining_chair_02", 0, 0, 0, 180 + 8, mass=5.0)
    filmgalgen(R.frei(5.32, 10.62, "S"))
    pinnwand(R.an("S", 7.55), 2.0, 1.0, 1.60, 21)
    o = R.an("S", 7.55)
    o.p("metal_office_desk", 0, -.50, 0, 0, scale=.95)
    o.p("vintage_radio_transceiver", -.62, -.38, .752, 0, an="klang:radio", dauer=True, scale=.85)
    o.p("filmstrip_projector_8mm", .10, -.42, .752, 25, scale=.9)
    papiere(o, .55, -.45, .754, 5, 3, .25, .2)
    K = Kreis(R, "schnitt", "S", 8.80)
    K.tisch(o, .30, -.22, .752, .5, 3.2)
    dosenstapel(o, -.22, -.62, .752, 3, ("edelstahl", "lack_ocker", "zink"))
    R.frei(7.55, 9.05, "S").p("SchoolChair_01", 0, 0, 0, 0 + 174, mass=4.0)
    projektor(R.an("F", 9.05).neu(0, -.48), "lack_petrol")
    o = R.an("F", 9.98)
    o.p("metal_tool_chest", 0, -.26, 0, 0, scale=1.1, mode="floor")
    o = R.an("N", 10.20)
    x = kommode(o, (.55,), ("l",), "lack_salbei", "eiche", .86, .46)
    o.p("vintage_electric_kettle", -.10, -.22, .862, 30, mass=1.0, scale=.9)
    o.p("tea_set_01", .15, -.20, .862, 0, only=["_cup_small_01"], mass=.2)
    o.p("wall_clock", 0, 0, 1.75, mode="wall")
    plakat(R.an("B", 10.35), 2, 1.65)
    plakat(R.an("F", 10.75), 5, 1.65)
    for i, (x, y, z, q) in enumerate(((0, -.30, 0, .05), (.36, -.27, 0, -.1), (.16, -.28, .264, .2))):
        filmkarton(R.an("S", 8.98), x - .16, y, z + .002, q, ("k_salbei", "k_senf", "k_taube")[i])
    # WC
    R = E.raum("wc", 9.20, 4.34, U, 7.60, "wand_weiss", "boden_schach", kachel=("fliesen_gruen", 1.45), stuck=.05)
    R.lampe(energie=.9, reichweite=4.0)
    wc(R.an("S", 9.98))
    papierhalter(R.an("S", 10.40))
    waschbecken(R.an("F", 6.15))
    handtuch(R.an("B", 6.15), "stoff_weiss")
    R.an("B", 4.75).p("wooden_bucket_01", 0, -.22, 0, 0, mass=1.0, scale=.8)


def _direktorentisch():
    """Schwerer Art-déco-Schreibtisch 1,9 × 0,86 m: Blende zum Besucher (-y), Knieraum hinten. Rückkante y = 0."""
    b = MeshBuilder()
    m, w, d, z = "eiche_dunkel", 1.90, .80, .77
    b.box(-w / 2 - .04, -d - .04, z - .045, w / 2 + .04, .04, z, m)
    b.box(-w / 2 + .08, -d + .08, z, w / 2 - .08, -.06, z + .003, "leder")
    b.sweep(rect(-w / 2 - .04, -d - .04, w / 2 + .04, .04), [(-.002, z - .032), (-.002, z - .012), (.004, z - .012), (.004, z - .032)], plan(), "messing", closed=True)
    for s in (-1, 1):
        b.box(s * .75 - .20, -d, .06, s * .75 - .185, -.02, z - .045, m)
        b.box(s * .75 + .185, -d, .06, s * .75 + .20, -.02, z - .045, m)
        b.box(s * .75 - .185, -d + .02, .06, s * .75 + .185, -.02, .08, m)
        b.box(s * .75 - .21, -d - .01, 0, s * .75 + .21, -.01, .06, "lack_schwarz")
        for i in range(5):                                    # gerundete Rippen an den Ecken
            b.lathe([(.020, .06), (.020, z - .045)], s * (w / 2 - .02 - i * .040), -d - .002, m, 12)
    b.box(-w / 2, -d, .06, w / 2, -d + .02, z - .045, m)
    p = [(0, .36)] + [(.26 * math.cos(a), .36 + .26 * math.sin(a)) for a in [math.pi * i / 16 for i in range(17)]]
    for i in range(0, 16, 2):                                 # aufgehende Sonne als Einlage
        a0, a1 = math.pi * i / 16, math.pi * (i + 1) / 16
        b.prism([(.07 * math.cos(a0), .22 + .07 * math.sin(a0)), (.34 * math.cos(a0), .22 + .34 * math.sin(a0)), (.34 * math.cos(a1), .22 + .34 * math.sin(a1)), (.07 * math.cos(a1), .22 + .07 * math.sin(a1))], [], .0, .005, front(-d), "messing")
    b.box(-.36, -d - .005, .205, .36, -d, .215, "messing")
    return b


def _vitrine():
    """Hohe Glasvitrine für Preise, 0,72 m breit; Böden bei 0,93 / 1,31 / 1,69."""
    b = MeshBuilder()
    w, d = .72, .34
    b.box(-w / 2, -d, 0, w / 2, 0, .90, "eiche_dunkel")
    b.sweep(rect(-w / 2 + .06, .10, w / 2 - .06, .82), [(0, d - .005), (0, d + .012), (-.014, d + .018), (-.028, d - .005)][::-1], front(), "eiche_dunkel", closed=True)
    b.box(-w / 2 - .01, -d - .01, .90, w / 2 + .01, 0, .93, "marmor_dunkel")
    b.box(-w / 2 + .02, -.012, .93, w / 2 - .02, 0, 2.10, "spiegel")
    for z in (1.30, 1.68):
        b.box(-w / 2 + .02, -d + .03, z, w / 2 - .02, -.012, z + .010, "glas")
    for x in (-w / 2, w / 2 - .02):
        for y in (-d, -.02):
            b.box(x, y, .93, x + .02, y + .02, 2.10, "messing")
        b.box(x + .006, -d + .02, .93, x + .012, -.02, 2.10, "glas")
    b.box(-w / 2 - .01, -d - .01, 2.10, w / 2 + .01, 0, 2.18, "eiche_dunkel")
    return b


def _leinwand(w, hh):
    b = MeshBuilder()
    b.box(-w / 2 - .06, -.05, 0, w / 2 + .06, 0, hh + .12, "lack_schwarz")
    b.box(-w / 2, -.056, .06, w / 2, -.05, hh + .06, "leinwand")
    return b


def _umspuler(o):
    """Handumspuler: zwei Böcke mit Spulen, linke dreht sich auf E."""
    def f():
        b = MeshBuilder()
        for s in (-1, 1):
            b.box(s * .42 - .05, -.40, .76, s * .42 + .05, -.22, .775, "schmiedeeisen")
            b.tube([(s * .42, -.31, .775), (s * .42, -.31, .98)], .012, "schmiedeeisen", 10)
        b.tube([(-.50, -.31, .98), (-.52, -.31, .98), (-.52, -.31, .90), (-.56, -.31, .90)], .006, "edelstahl", 8)
        b.tube([(-.40, -.36, .83), (.40, -.36, .83)], .0022, "tonne_schwarz", 6)
        b.box(-.10, -.40, .76, .10, -.30, .80, "lack_petrol")
        return b
    o.fix(piece("umspuler", f, 0))
    n = o.move(piece("umspulspule", lambda: _spule(.19, .045, .7), 0), -.42, -.31, .98, ("kipp", 1080))
    o.move(piece("umspulspule_leer", lambda: _spule(.19, .045, .35), 0), .42, -.31, .98, ("kipp", 1080))
    o.geraet("klang", n, -.4, -.3, .98, datei="motor")


def deco_bar(o):
    """Runder Barschrank im Art-déco-Stil mit Spiegelrückwand und zwei Türen."""
    w, d, hh = 1.10, .42, 1.45

    def f():
        b = MeshBuilder()
        b.box(-w / 2 + .04, -d + .04, 0, w / 2 - .04, -.02, .08, "lack_schwarz")
        for z, q in ((.08, .025), (.72, .025), (1.08, .012), (hh - .03, .03)):
            b.box(-w / 2 + (.02 if q < .02 else 0), -d + (.03 if q < .02 else 0), z, w / 2 - (.02 if q < .02 else 0), 0, z + q, "glas" if q < .02 else "eiche_dunkel")
        for x in (-w / 2, w / 2 - .022):
            b.box(x, -d, .105, x + .022, 0, hh - .03, "eiche_dunkel")
        b.box(-w / 2 + .022, -.014, .105, w / 2 - .022, 0, hh - .03, "spiegel")
        b.sweep([(w / 2, 0), (w / 2, -d), (-w / 2, -d), (-w / 2, 0)], [(-.004, hh - .022), (-.004, hh - .010), (.004, hh - .010), (.004, hh - .022)], plan(), "messing")
        return b

    def tuer(s):
        def g():
            b = MeshBuilder()
            a, c = w / 2 - .024, hh - .03 - .110
            q = lambda x: x if s > 0 else -x
            b.box(min(0, q(a)), -.022, 0, max(0, q(a)), 0, c, "eiche_dunkel")
            for i in range(9):                                # Strahlen aus Messing von der unteren Mittelecke
                w0 = math.radians(6 + i * 9.6)
                L = min((a - .02) / max(math.cos(w0), .01), (c - .03) / max(math.sin(w0), .01))
                x0, z0, x1, z1 = .10 * math.cos(w0), .10 * math.sin(w0), L * math.cos(w0), L * math.sin(w0)
                nx, nz = -math.sin(w0) * .0035, math.cos(w0) * .0035
                p = [(a - x0 - nx, z0 + nz), (a - x1 - nx, z1 + nz), (a - x1 + nx, z1 - nz), (a - x0 + nx, z0 - nz)]
                b.prism([(q(x), .01 + z) for x, z in p], [], .020, .0235, front(), "messing")
            b.lathe([(.014, c * .5 - .07), (.014, c * .5 + .07)], q(a - .03), -.030, "messing", 14)
            return b
        return g
    o.fix(piece("decobar", f, .002))
    o.move(piece("decobartuer_l", tuer(1), .001), -w / 2 + .024 - .001, -d - .001, .108, ("dreh", -105))
    o.move(piece("decobartuer_r", tuer(-1), .001), w / 2 - .024 + .001, -d - .001, .108, ("dreh", 105))
    for i, k in enumerate(("_bordeaux", "_burgundy", "_champagne", "_alsace", "_bordeaux")):
        o.p("wine_bottles_01", -.38 + i * .19, -.20, .746, i * 60, only=[k], solid=False, scale=.92)
        o.p("brass_goblets", -.38 + i * .19, -.20, 1.093, i * 40, only=[("_01", "_02", "_03")[i % 3]], solid=False, scale=.75)
    o.p("wicker_basket_01", 0, -.20, .106, 0, solid=False, scale=.9)


def kino2(E):
    """2. OG: Wohnung der Kinobesitzerin, Art déco. Salon mit Heimkino, Klavier und Kamin, Küche, Ankleide, Bad, Schlafzimmer zum Hof."""
    U = E.U
    mit_auge(E, "diele")
    TT = lambda pos, nach="+", band="-", art="tuer", **q: E.tuer(pos, nach, band, art, "lack_schwarz", **q)
    E.wand("u", 3.40, T, 5.60, TT(4.05, "+", "-", "durchgang", w=1.5, hh=2.45))
    E.wand("y", 5.60, 0, U, TT(1.10, "+", "-"), TT(4.55, "+", "+", "glas"), TT(8.05, "+", "+"))
    E.wand("u", 3.20, 5.74, Y1, TT(6.85, "+", "+"))
    E.wand("y", 7.95, 0, 3.20, TT(2.55, "+", "+", w=.8))
    E.wand("u", 7.00, 5.74, Y1)
    # Diele
    R = E.raum("diele", 0, T, 3.40, 5.60, "tapete_deco_schwarz", "parkett", stuck=.14, paneel=.95, paneelfarbe="lack_schwarz", vorhang=None, heizung=False)
    R.lampe(u=2.75, y=4.2, energie=1.0)
    bleiglas(R.an("S", 1.13), .66, 1.56, 2.18)
    K = Kreis(R, "diele", "F", 3.10)
    K.wand(R.an("F", 2.35), z=1.85)
    K.wand(R.an("B", 3.35), z=1.85)
    plakat(R.an("F", 1.55), 3, 1.72)
    plakat(R.an("B", 4.15), 5, 1.72)
    o = R.an("N", 2.45)
    o.p("ClassicConsole_01", 0, -.30, 0, 0, scale=.80)
    spiegel_sonne(o, 1.72, .28)
    telefon(o, .34, -.26, .762)
    o.p("brass_vase_01", -.36, -.26, .762, 0, mass=1.5, scale=.62)
    garderobe(R.an("B", 5.05), .8, 3, 6)
    schuhe(R.an("B", 5.05), "lack_wein", 0, -.17)
    # Salon
    R = E.raum("salon", 3.54, T, U, 5.60, "tapete_deco_petrol", "parkett", stuck=.18, paneel=.45, paneelfarbe="lack_schwarz", stoff="samt_rot", gardine=True)
    R.lampe("Chandelier_01", 5.6, 2.55, 1.4, 6.5, .72)
    R.lampe("Chandelier_01", 9.0, 3.3, 1.2, 6.0, .72)
    # Heimkino an der Flurseite (großes u)
    o = R.an("F", 3.10)
    o.fix(piece("heimleinwand", lambda: _leinwand(2.10, 1.181), .003), 0, 0, 1.00, solid=False)
    o.geraet("tv", None, 0, -.062, 1.00 + .59 + .06, w=2.10, h=1.181)
    for s in (-1, 1):
        o.fix(piece(f"heimvorhang_{s}", lambda: curtain(.36, 2.42, 8 + s, 5, "samt_rot", .04), 0), s * 1.27 - .18, -.11, 2.52, solid=False)
    o.fix(piece("heimstange", _heimstange, 0), 0, 0, 2.52, solid=False)
    o.p("modern_wooden_cabinet", 0, -.27, 0, 0, scale=.92)
    for s in (-1, 1):
        q = R.an("F", 3.10 + s * 0).neu(s * .62, 0)
        preis(q, 0, -.24, .627, 0, 0 if s > 0 else 1)
    R.teppich(6.55, 1.95, 9.75, 4.25, "teppich_rot")
    R.frei(7.15, 3.10, "F", .012).p("sofa_02", 0, 0, 0, 0, scale=1.12)
    R.frei(8.25, 3.10, "F", .012).p("coffee_table_round_01", 0, 0, 0, 0, scale=.62)
    q = R.frei(8.25, 3.10, "F", .012)
    q.p("wooden_bowl_01", .05, .06, .306, 0, mass=.5, scale=.8)
    q.p("office_notepads", -.16, -.10, .306, 20, only=["_note_stack"], solid=False)
    for y, d in ((1.72, 38), (4.36, 142)):
        R.frei(8.55, y, d, .0).p("mid_century_lounge_chair", 0, 0, 0, 0, scale=.92)
    o = R.frei(6.35, 3.10, "F")                               # Projektor hinter dem Sofa
    o.p("round_wooden_table_02", 0, 0, 0, 0, scale=.72)
    o.p("filmstrip_projector_8mm", 0, 0, .542, 180, scale=.95)
    # Kaminseite
    o = R.an("B", 1.75)
    kamin(o, 1.36, "marmor", 1.08, True)
    spiegel_sonne(o, 1.80, .30)
    o.p("mantel_clock_01", 0, -.15, 1.082, 0, an="klang:gong")
    o.p("brass_vase_02", .46, -.15, 1.082, 0, mass=1.2, scale=.75)
    preis(o, -.44, -.15, 1.083, 0, 0)
    R.frei(4.95, 1.05, 142, 0).p("ArmChair_01")
    R.frei(4.95, 2.50, 38, 0).p("ArmChair_01")
    o = R.an("S", 6.35)
    mo.set_piano(o.H, *o.at(0, 0, 0), o.rot)
    o.p("metal_stool_02", 0, -.95, 0, 0, mass=4.0)
    plakat(o, 0, 2.02, .85, "schriftgold")
    deco_bar(R.an("N", 6.25))
    plakat(R.an("N", 6.25), 4, 2.12, .72, "schriftgold")
    K = Kreis(R, "salon", "N", 7.30)
    K.steh(R.an("N", 7.05), 0, -.28)
    R.an("N", 9.80).p("vintage_cabinet_01", 0, -.36, 0, 0, scale=.86)
    R.an("F", 1.10).p("potted_plant_01", 0, -.42, 0, 70)
    R.an("S", 7.95).p("side_table_tall_01", 0, -.25, 0, 0)
    R.an("S", 7.95).p("horse_head", 0, -.25, .762, 180 * 0, mass=5.0, scale=.85)
    R.bild("S", 7.95, 1.72, "gemaelde_6", .60, .73)
    # Küche
    R = E.raum("kueche", 3.34, 5.74, 7.00, Y1, "wand_kueche", "boden_schach", stuck=.12, vorhang="gardine", stoff="leinen_senf")
    R.lampe(u=5.2, y=7.3)
    R.lampe("Chandelier_01", 5.0, 9.85, 1.2, 5.5, .72)
    kueche(R.an("F", 9.35), "lack_petrol", "marmor", "fliesen_gruen", None) if E.s < 0 else kueche(R.an("F", 9.55), "lack_petrol", "marmor", "fliesen_gruen", None)
    mo.set_fridge(E.H, *R.an("F", 9.95).at(0, -.02), R.an("F", 9.95).rot, "emaille_rot")
    o = R.frei(4.95, 9.75, "S")
    o.p("round_wooden_table_01", 0, 0, 0, 0, scale=.75)
    for a in (30, 150, 270):
        w = math.radians(a)
        q = R.frei(4.95 + .74 * math.sin(w), 9.75 - .74 * math.cos(w), a + 180)
        q.p("dining_chair_02", 0, 0, 0, 0, mass=5.0)
    o.p("tea_set_01", 0, .05, .759, 0, only=["_teapot_01", "_teapot_01_lid"], solid=False)
    o.p("tea_set_01", .22, -.18, .759, 0, only=["_cup_small_01"], mass=.2)
    o.p("tea_set_01", -.28, .06, .759, 0, only=["_plate_large_circular_03"], solid=False)
    o.p("croissant", -.28, .06, .776, 40, mass=.08)
    o = R.an("B", 9.0)
    o.p("painted_wooden_cabinet", 0, -.31, 0, 0, scale=.95)
    o.p("cassette_player", -.30, -.24, 1.124, 0, an="klang:radio", dauer=True)
    o.p("food_pears_asian_01", .18, -.26, 1.124, 0, solid=False)
    plakat(o, 2, 1.82, .80)
    R.an("N", 3.95).p("potted_plant_02", 0, -.42, 0, 0)
    R.an("B", 7.85).p("wall_clock", 0, 0, 1.80, mode="wall")
    # Schlafzimmer
    R = E.raum("schlafen", 7.14, 5.74, U, Y1, "tapete_damast_blau", "parkett", stuck=.14, paneel=None, stoff="leinen_nacht", gardine=True)
    R.lampe("Chandelier_01", 8.75, 8.6, 1.1, 6.0, .72)
    hotelbett(R.an("F", 9.05), 1.8, "samt_rot", "stoff_senf", "schriftgold", 1.45, 31, 2.5)
    K = Kreis(R, "nacht", "F", 7.55, .80)
    for y in (7.82, 10.28):
        o = R.an("F", y)
        nachttisch(o, "lack_schwarz", .44, .38, .55, 0, "marmor")
        K.tisch(o, 0, -.20, .55, .45, 3.0)
    spiegel_sonne(R.an("F", 9.05), 2.05, .24)
    R.teppich(8.0, 7.75, 10.0, 10.35, "teppich")
    schrank(R.an("B", 7.75), "lack_schwarz")
    o = R.an("B", 9.75)
    schreibtisch(o, 1.15, "lack_schwarz", .46, 2, "marmor")
    o.fix(piece("badspiegel_oval", _ovalspiegel, 0), 0, -.006, 1.42, solid=False)
    o.p("brass_vase_03", -.40, -.18, .761, 0, mass=.4)
    o.p("brass_vase_04", -.26, -.14, .761, 0, mass=.4)
    o.p("GreenChair_01", 0, -.80, 0, 178, mass=6.0)
    plakat(R.an("S", 9.55), 5, 1.72, 1.0, "schriftgold")
    R.an("S", 9.55).p("Ottoman_01", 0, -.36, 0, 0)
    # Ankleide mit Kostümen
    R = E.raum("ankleide", 0, 5.74, 3.20, 7.95, "tapete_ranken_rosa", "parkett", stuck=.08)
    R.lampe(u=1.7)
    _kleiderstange(R.an("B", 7.0))
    o = R.an("N", 1.05)
    o.fix(piece("ankleidespiegel", lambda: la.mirror_glass(.80, 1.80), .002), .10 * E.s, 0, .12, solid=False)
    o = R.an("S", 2.40)
    x = kommode(o, (.6, .6), ("lade", "lade"), "lack_schwarz", "marmor", .82, .44)
    o.p("vintage_suitcase", -.24, -.22, .822, 0, only=["_01_bottom", "_01_clasp", "_01_handle", "_01_top"], mass=4.0, scale=.7)
    o.p("round_spectacles", .30, -.25, .822, 160, mass=.1)
    R.frei(1.75, 7.05, "S").p("chinese_stool", 0, 0, 0, 0, scale=.72, mass=4.0)
    # Bad
    R = E.raum("bad", 0, 8.09, 3.20, Y1, "wand_rosa", "boden_schach", kachel=("fliesen_gruen", 1.45), stuck=.08, vorhang="rollo", stoff="stoff_weiss")
    R.lampe(energie=1.1, reichweite=5.0)
    wanne(R.an("B", 10.15))
    dusche(R.an("N", 3.20), ecke(E, "N", False))
    waschbecken(R.an("F", 9.62))
    wc(R.an("S", .95))
    papierhalter(R.an("S", 1.38))
    handtuch(R.an("B", 8.75), "stoff_ziegel", .5)
    bademantel(R.an("F", 9.05), "samt_rot")
    R.frei(1.55, 9.95, "B", .001).fix(piece("badematte_wolle_ziegel", lambda: ki.badematte("wolle_ziegel"), 0), solid=False)


def _heimstange():
    b = MeshBuilder()
    b.tube([(-1.60, -.11, .02), (1.60, -.11, .02)], .013, "messing", 10)
    for s in (-1, 1):
        b.add(dreh([(.013, 0), (.028, .015), (.032, .035), (.020, .055), (.004, .064)], "messing", 14), Matrix.Translation((s * 1.60, -.11, .02)) @ Matrix.Rotation(s * HALF, 4, "Y"))
        b.tube([(s * 1.52, 0, .02), (s * 1.52, -.11, .02)], .009, "messing", 8)
    return b


def _kleiderstange(o):
    """Kostümständer aus Messing mit Mänteln und Kleidern."""
    def f():
        from stockmoebel import _jacke
        b = MeshBuilder()
        for s in (-1, 1):
            b.tube([(s * .70, -.34, .06), (s * .70, -.34, 1.68)], .013, "messing", 12)
            b.tube([(s * .70, -.56, .05), (s * .70, -.12, .05)], .012, "messing", 10)
            for y in (-.56, -.12):
                b.add(dreh([(.024, -.010), (.028, 0), (.024, .010)], "gummi", 14), Matrix.Translation((s * .70, y, .028)) @ XACHSE)
        b.tube([(-.74, -.34, 1.68), (.74, -.34, 1.68)], .013, "messing", 12)
        b.tube([(-.70, -.34, .16), (.70, -.34, .16)], .008, "messing", 8)
        for i, (m, l) in enumerate((("samt_rot", 1.25), ("stoff_senf", .90), ("schriftgold", 1.18), ("leinen_nacht", 1.0), ("stoff_weiss", 1.22), ("vorhang_dunkel", 1.10), ("samt_rot", .85), ("k_salbei", 1.2), ("stoff_ziegel", 1.0))):
            q = MeshBuilder()
            _jacke(q, 0, 0, m, i * 1.7, l)
            x = -.56 + i * .14
            b.add(q, Matrix.Translation((x, -.34, 1.60)) @ Matrix.Rotation(HALF, 4, "Z") @ Matrix.Translation((0, .10, 0)))
            b.tube([(x, -.34, 1.60), (x, -.34, 1.67), (x, -.328, 1.70), (x, -.316, 1.685)], .003, "edelstahl", 6)
        return b
    o.fix(piece("kleiderstange", f, 0))


PLAN = {("hotel", 2): hotel2, ("hotel", 3): hotel3, ("hotel", 4): hotel4, ("hotel", 5): hotel5, ("kino", 1): kino1, ("kino", 2): kino2}
