"""Ausrüstung: Ski, Stöcke, Snowboard, Schuhe, Helme, Brillen. Von haeuser.py, klein.py und leute.py benutzt; Vorlagen ohne eigenes Netz."""
from kit import *


def lose(name):
    m = Modell(name)
    TEILE.pop(name)
    return m


def ski(lang=1.68, fein=True):
    """Ein Ski, Lauffläche bei z = 0, Spitze nach +y, Bindungsmitte im Ursprung. Oberseite trägt Streifen 0 von bild_ski."""
    t = lose("ski")
    h, v = -lang * 0.47, lang * 0.53
    st = [(h, .033, .012), (h + .02, .045, .004), (h + .12, .048, 0), (h * .4, .038, .004), (0, .035, .006), (v * .4, .039, .004), (v - .30, .052, 0), (v - .15, .052, .018), (v - .06, .042, .05), (v - .015, .024, .078), (v, .006, .088)]
    if not fein:
        st = [st[k] for k in (0, 2, 4, 6, 7, 9, 10)]
    d = .013
    O = [[V((s * w, y, z + d)) for s in (-1, 1)] for y, w, z in st]
    U = [[V((s * w * 1.04, y, z)) for s in (-1, 1)] for y, w, z in st]
    for i in range(len(st) - 1):
        f0, f1 = (st[i][0] - h) / lang, (st[i + 1][0] - h) / lang
        t.flaeche([O[i][0], O[i][1], O[i + 1][1], O[i + 1][0]], "bild_ski", [(.008, f0), (.117, f0), (.117, f1), (.008, f1)], True)
        t.flaeche([U[i][1], U[i][0], U[i + 1][0], U[i + 1][1]], "kunststoff_schwarz", None, True)
        t.flaeche([U[i][0], O[i][0], O[i + 1][0], U[i + 1][0]], "stahl_dunkel", None, True)
        t.flaeche([O[i][1], U[i][1], U[i + 1][1], O[i + 1][1]], "stahl_dunkel", None, True)
    z = .018
    t.klotz((0, .17, z + .012), (.062, .11, .024), "kunststoff_schwarz", None, .004)
    t.klotz((0, .20, z + .042), (.058, .05, .036), "farbe_rot", None, .010)
    t.klotz((0, -.16, z + .012), (.062, .13, .024), "kunststoff_schwarz", None, .004)
    t.klotz((0, -.19, z + .045), (.056, .07, .045), "farbe_rot", None, .012)
    t.klotz((0, -.255, z + .05), (.034, .07, .012), "kunststoff_schwarz", Matrix.Rotation(math.radians(-24), 3, 'X'), .003)
    if fein:
        for s in (-1, 1):
            t.zug([(s * .035, -.09, z + .01), (s * .052, -.12, z + .01), (s * .052, -.20, z + .02)], .005, "stahl_dunkel", 5)
    return t


def stock(lang=1.18):
    """Skistock, Spitze im Ursprung, Griff oben (+z)."""
    t = lose("stock")
    t.rohr((0, 0, 0), (0, 0, .06), .002, .005, "stahl_dunkel", 6)
    t.rohr((0, 0, .05), (0, 0, lang - .10), .006, .008, "aluminium", 8)
    t.drehen([(.008, .065), (.045, .06), (.047, .066), (.02, .075), (.008, .09)], (0, 0, 0), "kunststoff_schwarz", 10)
    t.drehen([(.012, lang - .16), (.017, lang - .15), (.015, lang - .09), (.018, lang - .03), (.019, lang), (.0, lang + .008)], (0, 0, 0), "gummi", 10)
    t.zug([(0, .015, lang - .005), (.012, .05, lang - .06), (.01, .055, lang - .15), (0, .02, lang - .05)], .006, "gummi", 5, flach=.4)
    return t


def board(lang=1.55):
    t = lose("board")
    n = 13
    st = []
    for k in range(n):
        u = -1 + 2 * k / (n - 1)
        w = .145 * (1 - .10 * (1 - u * u)) * math.sqrt(max(.02, 1 - abs(u) ** 9))
        st.append((u * lang / 2, w, .07 * max(0, abs(u) - .82) / .18))
    for i in range(n - 1):
        (y0, w0, z0), (y1, w1, z1) = st[i], st[i + 1]
        a, b = (y0 / lang + .5), (y1 / lang + .5)
        t.flaeche([(-w0, y0, z0 + .012), (w0, y0, z0 + .012), (w1, y1, z1 + .012), (-w1, y1, z1 + .012)], "bild_ski", [(.01, a), (.24, a), (.24, b), (.01, b)], True)
        t.flaeche([(w0, y0, z0), (-w0, y0, z0), (-w1, y1, z1), (w1, y1, z1)], "kunststoff_weiss", None, True)
        for s in (-1, 1):
            q = [(s * w0, y0, z0 + (.012 if s < 0 else 0)), (s * w0, y0, z0 + (0 if s < 0 else .012)), (s * w1, y1, z1 + (0 if s < 0 else .012)), (s * w1, y1, z1 + (.012 if s < 0 else 0))]
            t.flaeche(q[::-1], "stahl_dunkel")
    for y, w in ((-.24, -9), (.24, 15)):
        D = Matrix.Rotation(math.radians(w), 3, 'Z')
        t.klotz((0, y, .022), (.27, .12, .02), "kunststoff_schwarz", D, .006)
        t.klotz(V((-.13, y, .12)), (.025, .15, .2), "kunststoff_schwarz", D, .01)
        t.zug(bezier([(-.10, y - .055, .03), (0, y - .05, .11), (.09, y - .055, .03)], 5), .014, "gummi", 6, flach=.4)
        t.zug(bezier([(.03, y - .06, .03), (.05, y, .10), (.03, y + .06, .03)], 5), .012, "gummi", 6, flach=.4)
    return t


def schuh(farbe="farbe_schwarz", zweit="farbe_weiss"):
    """Skischuh, Sohle bei z = 0, Spitze nach +y, Knöchel über y = -.03."""
    t = lose("schuh")
    t.huelle([ring(y, w, 0, z, 4.2, 0, 14) for y, w, z in ((-.135, .034, .028), (-.13, .036, .03), (.165, .042, .03), (.17, .035, .026))][::-1], "kunststoff_schwarz")
    t.huelle([ring(y, w, .022, z, 2.7, 0, 14) for y, w, z in ((.158, .022, .058), (.145, .040, .078), (.09, .049, .098), (.03, .046, .15), (-.03, .046, .20), (-.09, .044, .20), (-.125, .030, .17))], farbe)
    R = []
    for k in range(6):
        f = k / 5
        z, y, w, d = .14 + .20 * f, -.035 + .035 * f, .052 + .006 * f, .066 + .008 * f
        R.append([V((w * math.cos(a), y + d * math.sin(a), z + .02 * math.sin(a) * f)) for a in [2 * math.pi * q / 14 for q in range(14)]])
    v = lambda i, k: zweit if 1 <= k <= 5 else farbe
    t.netz(R, v, True)
    t.drehen([(.050, 0), (.056, .012), (.046, .018), (.040, -.03)], (0, .0, .335), "polster", 14, None, False)
    for z, y in ((.10, .085), (.145, .04), (.215, .045), (.27, .055)):
        t.klotz((.02, y, z), (.075, .016, .014), "aluminium", Matrix.Rotation(math.radians(20), 3, 'Y'), .003)
    return t


def helm(farbe="farbe_schwarz", brille=True):
    """Helm, Ursprung in der Kopfmitte auf Höhe der Augen."""
    t = lose("helm")
    R = []
    for k in range(9):
        f = k / 8
        a = math.radians(4 + 84 * f)
        R.append([V((.105 * math.cos(a) * math.cos(q) * 1.0, -.012 + .13 * math.cos(a) * math.sin(q), .045 + .125 * math.sin(a) - (.055 * max(0, -math.sin(q)) ** 1.5) * (1 - f))) for q in [2 * math.pi * i / 24 for i in range(24)]])
    t.netz(R, lambda i, k: "kunststoff_schwarz" if i == 0 else farbe, True)
    t.flaeche(R[-1], farbe, None, True)
    for s in (-1, 1): # Ohrpolster
        t.huelle([ring(y, .016, -.075, .06, 2.4, s * .092, 12) for y in (-.062, -.05, 0, .03, .038)][::-1], "polster")
        for y in (-.03, .0, .03):
            t.klotz((s * .055, y + .02, .152), (.012, .022, .02), "kunststoff_schwarz", None, .003)
    if brille:
        B = [[V((.098 * math.sin(a), -.012 + .150 * math.cos(a) - (.018 if z in (-.04, .054) else 0), z + (.012 * (1 - abs(math.sin(a))) if z < 0 and abs(a) < .25 else 0))) for a in [math.radians(-66 + 132 * k / 12) for k in range(13)]] for z in (-.04, -.03, .044, .054)]
        t.netz([r[::-1] for r in B], lambda i, k: "visier" if i == 1 else "kunststoff_schwarz")
        t.zug([V((.104 * math.cos(q), -.012 + .132 * math.sin(q), .012)) for q in [math.radians(150 + 240 * k / 16) for k in range(17)]], .017, "gummi", 6, flach=.25)
    return t
