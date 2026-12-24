"""Bahngelände: Schwellen, Masten, Signale, Prellböcke, Tunnelportale, Containerplatz mit Kran, Lokschuppen, Stellwerk, Bekohlung.

Aufruf: python gueterhof.py <zielordner>  ->  bahnhof_gelaende.glb, bahnhof_gelaende.json
Schienenoberkante z = -0,76, Gelände z = -1,08. Oft wiederholte Teile sind Vorlagen; die Lagen entlang der Gleise setzt gleis.gd.
"""
from bahnbau import *  # noqa: F401,F403
from bahnhof import plakat, stuhl  # noqa: F401
from zuege_gueter import handrad, well_kiste
from zugteile import isolator, radsatz

SOK, ERDE = -.76, -1.08
GL = {1: 28.65, 2: 33.15, 3: 46.45, 4: 50.95, 5: 64.25, 6: 69.5, 7: 74.5, 8: 79.5}
S = lambda a, c, y=0.0: [(a * e, y, c) for e in (-1, 1)]


# ---- Gleis ----------------------------------------------------------------------------------------------------------------
def schwelle():
    """Spannbetonschwelle, längs y verlegt zu denken: Gleisachse = y, Oberkante Schwelle z = -0,172 unter Schienenoberkante 0."""
    q = Netz()
    for e in (-1, 1):
        q.loft([[(e * x, y, z) for x, y, z in ring] for ring in (
            [(1.30, -.13, -.38), (1.30, .13, -.38), (1.30, .105, -.20), (1.30, -.105, -.20)],
            [(1.05, -.15, -.40), (1.05, .15, -.40), (1.05, .115, -.176), (1.05, -.115, -.176)],
            [(.50, -.15, -.40), (.50, .15, -.40), (.50, .115, -.178), (.50, -.115, -.178)],
            [(.18, -.12, -.40), (.18, .12, -.40), (.18, .09, -.225), (.18, -.09, -.225)],
            [(0, -.12, -.40), (0, .12, -.40), (0, .09, -.225), (0, -.09, -.225)])], "schwelle_beton", True, False)
        x = e * .7535
        q.rbox((x, 0, -.170), (.24, .15, .010), "zug_gummi", .002, 1)
        for f in (-1, 1):                                                # Winkelführungsplatte, Spannklemme, Schraube
            q.rbox((x + f * .115, 0, -.160), (.075, .14, .022), "zug_schwarz", .004, 1)
            q.tube([(x + f * .060, -.055, -.140), (x + f * .10, -.062, -.132), (x + f * .135, -.035, -.140), (x + f * .105, 0, -.136), (x + f * .135, .035, -.140), (x + f * .10, .062, -.132), (x + f * .060, .055, -.140)], .0075, "zug_schraube", 5)
            zylinder(q, (x + f * .115, 0, -.155), (x + f * .115, 0, -.112), .016, "zug_schraube", 6)
            zylinder(q, (x + f * .115, 0, -.145), (x + f * .115, 0, -.136), .028, "zug_schraube", 10)
    return q


def holzschwelle():
    q = Netz().rbox((0, 0, -.25), (2.6, .26, .16), "schwelle_holz", .012, 1)
    for e in (-1, 1):
        x = e * .7535
        q.rbox((x, 0, -.164), (.34, .18, .016), "zug_dg_rost", .004, 1)
        for f in (-1, 1):
            q.rbox((x + f * .10, 0, -.146), (.05, .10, .022), "zug_dg_rost", .004, 1)
            zylinder(q, (x + f * .105, 0, -.150), (x + f * .105, 0, -.110), .018, "zug_schraube", 6)
            zylinder(q, (x + f * .145, .05, -.158), (x + f * .145, .05, -.138), .016, "zug_schraube", 6)
    return q


def weichenantrieb():
    q = Netz().rbox((1.75, 0, -.12), (.62, .95, .24), "zug_dg_hell", .03, 2)
    q.rbox((1.75, 0, .012), (.52, .80, .03), "zug_dg_hell", .012, 1)
    for y in (-.32, .32):
        q.rbox((1.75, y, .03), (.10, .06, .03), "zug_schwarz", .006, 1)
    for y in (-.1, .12):
        q.tube([(1.5, y, -.13), (-.72, y, -.13)], .02, "zug_blank", 8)
    q.tube([(2.05, .2, -.10), (2.3, .3, -.2), (2.5, .5, -.36)], .028, "schlauch_zug", 8)
    return q


def prellbock():
    """Gleisende bei y = 0, Zug kommt aus -y. Schienenoberkante 0."""
    q = Netz()
    for e in (-1, 1):
        x = e * .7535
        q.add(Netz().tube([(x, -1.5, .02), (x, -.6, .15), (x, 0, .72), (x, .05, .98)], .05, "werk_rot", 10))
        balken(q, (x, .05, -.10), (x, .05, 1.25), .16, .16, "werk_rot", (0, 1, 0), "I", .016)
        balken(q, (x, 1.7, -.10), (x, .10, 1.1), .14, .14, "werk_rot", (0, 0, 1), "I", .014)
        balken(q, (x, -1.6, -.08), (x, 1.8, -.08), .16, .12, "zug_dg_rost", (0, 0, 1), "I", .016)
    q.rbox((0, -.10, 1.06), (2.7, .22, .36), "bretter", .02, 1)
    q.rbox((0, -.22, 1.06), (2.5, .02, .30), "schild_rot", .004, 1)
    for k in range(5):
        x = -1.0 + k * .5
        extrude(q, [(x - .17, .93), (x + .03, .93), (x + .17, 1.19), (x - .03, 1.19)], 0, .004, "schild_weiss_matt", at(0, -.231, 0), 0)
    for e in (-1, 1):
        zylinder(q, (e * .875, -.22, 1.06), (e * .875, -.42, 1.06), .10, "zug_schwarz", 20, .01)
        zylinder(q, (e * .875, -.42, 1.06), (e * .875, -.47, 1.06), .21, "zug_teller", 28, .012)
    q.rbox((0, .15, 1.62), (.34, .10, .34), "zug_schwarz", .02, 1)
    zylinder(q, (0, .10, 1.62), (0, .07, 1.62), .11, "zug_licht_rot", 20)
    balken(q, (0, .15, 1.2), (0, .15, 1.5), .06, .06, "zug_schwarz", (0, 1, 0))
    return q


# ---- Fahrleitung und Signale -----------------------------------------------------------------------------------------------------
def fuss(q, s=.7):
    q.rbox((0, 0, -.35), (s, s, .9), "sichtbeton", .03, 1)
    q.rbox((0, 0, .12), (.46, .46, .03), "zug_dg_hell", .006, 1)
    bolts(q, [(a * .18, c * .18, .135) for a in (-1, 1) for c in (-1, 1)], (0, 0, 1), .022, "zug_schraube")


def gittermast(q, h, w=.36, w1=.24):
    """Vierkant-Gittermast."""
    ecke = lambda z, a, c: (a * (w + (w1 - w) * z / h) / 2, c * (w + (w1 - w) * z / h) / 2, z)
    for a in (-1, 1):
        for c in (-1, 1):
            balken(q, ecke(.12, a, c), ecke(h, a, c), .07, .07, "mast_zink", (0, -c, 0), "L", .008)
    n = round(h / .55)
    zz = [.15 + (h - .2) * i / n for i in range(n + 1)]
    for i in range(n):
        f = 1 if i % 2 else -1
        for c in (-1, 1):
            q.tube([ecke(zz[i], f, c), ecke(zz[i + 1], -f, c)], .012, "mast_zink", 5, False)
            q.tube([ecke(zz[i], c, f), ecke(zz[i + 1], c, -f)], .012, "mast_zink", 5, False)


def mast():
    """Fahrleitungsmast, Fuß auf Gelände z = 0; Gleis liegt auf der +x-Seite, Gleisachse bei x = 3.1. Fahrdraht z = 5.82."""
    q = Netz()
    fuss(q)
    balken(q, (0, 0, .13), (0, 0, 8.3), .26, .26, "mast_zink", (0, 1, 0), "I", .016)
    q.rbox((0, 0, 8.31), (.30, .30, .02), "mast_zink", .004, 1)
    q.rbox((-.0, -.145, 2.1), (.20, .012, .30), "schild_gelb_matt", .003, 1)
    ausleger(q, 0, 3.1)
    return q


def ausleger(q, x0, x1, zd=5.82):
    """Rohrausleger mit Isolatoren; trägt Tragseil (zd + 1.25) und Fahrdraht (zd)."""
    zt = zd + 1.25
    for z, dz in ((zt + .22, 0), (zd + .52, 0)):
        T = frame((x0 + .13, 0, z), (0, 0, 1), (x1 - x0, 0, 0))
        t = Netz()
        isolator(t, 0, 0, .02, .42, .07, 6)
        q.add(t, T)
        q.rbox((x0 + .10, 0, z), (.10, .14, .16), "mast_zink", .01, 1)
    q.tube([(x0 + .55, 0, zt + .22), (x1 - .05, 0, zt + .10), (x1 + .25, 0, zt + .08)], .028, "mast_zink", 10)
    q.tube([(x0 + .55, 0, zd + .52), (x1 - .25, 0, zt + .08)], .034, "mast_zink", 10)
    q.tube([(x0 + 1.15, 0, zd + .92), (x1 + .55, 0, zd + .42)], .022, "mast_zink", 8)
    q.tube([(x1 + .45, 0, zd + .43), (x1 + .42, 0, zd + .22), (x1 + .02, 0, zd + .015)], .012, "mast_zink", 6)
    zylinder(q, (x1, 0, zt - .03), (x1, 0, zt + .10), .03, "zug_schwarz", 10)
    q.rbox((x1, 0, zd + .02), (.05, .07, .05), "zug_kupfer", .006, 1)


def haengesaeule():
    """Hängt an Querjoch oder Dachbinder: Ursprung am Fahrdraht, Aufhängung bei z = 2.6."""
    q = Netz()
    q.tube([(0, 0, 2.6), (0, 0, 1.75)], .032, "mast_zink", 10)
    t = Netz()
    isolator(t, 0, 0, 1.30, .42, .065, 6)
    q.add(t)
    q.tube([(0, 0, 1.30), (0, 0, 1.22)], .02, "mast_zink", 8)
    q.tube([(.62, 0, 2.6), (.62, 0, .62)], .030, "mast_zink", 10)
    t = Netz()
    isolator(t, 0, 0, 0, .26, .05, 4)
    q.add(t, frame((.60, 0, .45), (0, 0, 1), (-1, 0, 0)))
    q.tube([(.62, 0, .64), (.62, 0, .40)], .022, "mast_zink", 8)
    q.tube([(.34, 0, .45), (.20, 0, .30), (.0, 0, .02)], .012, "mast_zink", 6)
    q.rbox((0, 0, .02), (.05, .07, .05), "zug_kupfer", .006, 1)
    return q


def querjoch():
    """Gitterjoch über alle acht Gleise. Ursprung: Gelände z = 0, y wie im Plan; Stützen bei 25.6, 40, 57.8, 82.6."""
    q = Netz()
    zu, zo = 8.42, 9.12
    for y in (25.6, 39.8, 57.6, 82.6):
        m = Netz()
        fuss(m, .9)
        gittermast(m, zo + .1, .50, .40)
        q.add(m, at(0, y, 0))
    y0, y1 = 25.2, 83.0
    n = 48
    for a in (-1, 1):
        for z in (zu, zo):
            balken(q, (a * .26, y0, z), (a * .26, y1, z), .08, .08, "mast_zink", (0, 0, 1), "L", .009)
        for i in range(n):
            ya, yb = y0 + (y1 - y0) * i / n, y0 + (y1 - y0) * (i + 1) / n
            q.tube([(a * .26, ya, zu if i % 2 else zo), (a * .26, yb, zo if i % 2 else zu)], .013, "mast_zink", 5, False)
            for z in (zu, zo):
                q.tube([(-.26 if i % 2 else .26, ya, z), (.26 if i % 2 else -.26, yb, z)], .010, "mast_zink", 4, False)
    return q


def signalmast():
    """Hauptsignal: Ursprung Gelände, Betrachter bei -y. Optiken: setzt Godot bei (0, -.19, 4.95/4.65/4.35)."""
    q = Netz()
    fuss(q, .6)
    zylinder(q, (0, 0, .13), (0, 0, 4.0), .07, "mast_zink", 18)
    for i in range(6):
        for k in range(1):
            q.rbox((0, .02, .33 + i * .33), (.0 + .30, .02, .02), "mast_zink", .004, 1) if i < 0 else None
    extrude(q, rrect(-.27, 3.95, .27, 5.35, .25, 8), -.02, .03, "signal_schwarz", at(0, -.06, 0), .006)
    extrude(q, rrect(-.285, 3.935, .285, 5.365, .265, 8), -.026, -.021, "schild_weiss_matt", at(0, -.06, 0), 0)
    q.rbox((0, .03, 4.65), (.34, .16, 1.05), "signal_schwarz", .02, 1)
    for z in (4.95, 4.65, 4.35):
        q.revolve([(.095, 0), (.10, -.02), (.10, -.10), None, (.092, -.10), (.09, 0)], "signal_schwarz", 24, "y", (0, -.09, z))
        s = Netz()
        P = [(math.cos(a) * .10, math.sin(a) * .10) for a in np.linspace(.15, math.pi - .15, 13)]
        s.loft([[(x, -.09, c), (x * .96, -.09, c * .96), (x * .96, -.30 + .10 * (1 - c / .1), c * .96), (x, -.30 + .10 * (1 - c / .1), c)] for x, c in P], "signal_schwarz", True, True)
        q.add(s, at(0, 0, z))
    q.rbox((0, -.095, 3.55), (.30, .02, .42), "schild_weiss_matt", .004, 1)
    q.rbox((0, -.10, 3.55), (.24, .02, .36), "schild_rot", .004, 1)
    for k in range(9):                                                   # Leiter
        q.tube([(-.18, .20, .5 + k * .36), (.18, .20, .5 + k * .36)], .010, "mast_zink", 5)
    for e in (-1, 1):
        q.tube([(e * .18, .20, .15), (e * .18, .20, 4.3), (e * .10, .06, 4.4)], .014, "mast_zink", 6)
    q.rbox((.45, .30, .45), (.42, .30, .8), "zug_dg_hell", .02, 1)
    return q


def optik():
    return Netz().revolve([(.0005, -.012), (.05, -.008), (.088, 0)], "signal_optik", 24, "y")


def sperrsignal():
    q = Netz().rbox((0, 0, .05), (.44, .44, .5), "sichtbeton", .03, 1)
    zylinder(q, (0, 0, .3), (0, 0, .5), .04, "mast_zink", 12)
    extrude(q, rrect(-.22, .48, .22, .92, .14, 6), -.09, .09, "signal_schwarz", None, .01)
    for x, z in ((-.10, .60), (.10, .80), (-.10, .80), (.10, .60)):
        q.revolve([(.0005, -.105), (.05, -.10), (.055, -.09)], "zug_licht_aus" if (x > 0) == (z > .7) else "zug_licht_rot_aus", 16, "y", (x, 0, z))
    return q


def kabelschacht():
    q = Netz()
    for k in range(4):
        q.rbox((0, -.75 + k * .5, -.0), (.42, .49, .10), "sichtbeton", .012, 1)
    return q


def kmtafel():
    q = Netz()
    q.rbox((0, 0, .6), (.07, .07, 1.4), "mast_zink", .006, 1)
    q.rbox((0, -.045, 1.25), (.36, .02, .46), "schild_weiss_matt", .004, 1)
    text(q, "4", "BebasNeue", .24, "schrift_dunkel", at(0, -.056, 1.24), 0)
    text(q, "2", "BebasNeue", .16, "schrift_dunkel", at(0, -.056, 1.07), 0)
    return q


# ---- Tunnel ---------------------------------------------------------------------------------------------------------------------
BR, GH, ST = 9.8, 4.7, 3.3          # Öffnung: Breite, gerade Höhe, Bogenstich
def portal(H, name, e):
    """Drei Röhren nebeneinander, gebaut um y0 = 48.8. Betrachter bei -y, Gelände z = 0. e = 1 Ostseite (y nach links), -1 Westseite."""
    F = Bau(name)
    lo = [loch(31 - e * d, BR, 0, GH, ST, offen=True) for d in (-17.9, 0, 18.075)]
    oben = [(62, 9.8), (55, 11.2), (7, 11.2), (0, 9.8)]
    T = mauer(F, "p", (-31, 0), (31, 0), -.6, 11.2, 1.4, "portal_stein", "portal_stein", lo, oben=oben, koll=False)
    b = F.z("p")
    for q in lo:
        extrude(b, u_form(0, BR, 0, GH, ST, .75, 24), -.02, .16, "stein_grau", T @ at(q["c"], 0, 0), .03)
        a = BR / 2
        R = (a * a + ST * ST) / (2 * ST)
        zt = GH + ST
        extrude(b, [(-.34, zt - .10), (.34, zt - .10), (.50, zt + 1.25), (-.50, zt + 1.25)], 0, .40, "stein_grau", T @ at(q["c"], 0, 0), .04)
        for k in range(-7, 8):                                           # Fugen der Keilsteine
            if k:
                t = k * .125
                c0 = np.array([R * math.sin(t), GH + ST - R + R * math.cos(t)])
                n_ = np.array([math.sin(t), math.cos(t)])
                p, r = c0 + n_ * .02, c0 + n_ * .73
                m = np.array([n_[1], -n_[0]]) * .012
                extrude(b, [tuple(p - m), tuple(p + m), tuple(r + m), tuple(r - m)], .155, .164, "fuge_dunkel", T @ at(q["c"], 0, 0), 0)
    for x in (.9, 61.1) + tuple((lo[i]["c"] + lo[i + 1]["c"]) / 2 for i in (0, 1)):
        w = 2.0 if 1 < x < 61 else 1.8
        b.rbox((x - 31, -.45, 5.2), (w, .9, 11.6), "portal_stein", .05, 1)
        b.rbox((x - 31, -.45, 11.15), (w + .4, 1.3, .45), "stein_grau", .05, 1)
        b.rbox((x - 31, -.45, 11.5), (w + .1, 1.0, .35), "stein_grau", .08, 1)
        b.rbox((x - 31, -.5, .35), (w + .3, 1.1, 1.3), "stein_grau", .05, 1)
    gesims(b, (-24, 0), (24, 0), 9.75, [(.05, 0), (.22, .16), (.30, .28), (.55, .40), (.60, .72)], "stein_grau")
    b.rbox((0, .55, 11.35), (48.4, 1.9, .34), "stein_grau", .04, 1)
    for s_ in (-1, 1):
        balken(b, (s_ * 24, .55, 11.35), (s_ * 31.2, .55, 9.95), 1.9, .34, "stein_grau")
    c = lo[1]["c"] - 31
    extrude(b, rrect(c - 1.5, 8.55, c + 1.5, 9.5, .1), 0, .46, "stein_hell", None, .03)
    text(b, "1898", "Playfair", .62, "fuge_dunkel", at(c, -.468, 8.80), .0)
    for x in np.arange(-23, 23.5, 1.9):                                   # Geländer
        b.rbox((x, .55, 12.05), (.07, .07, 1.1), "bahn_gruen", .008, 1)
    for z in (11.95, 12.55):
        b.tube([(-23, .55, z), (23, .55, z)], .028, "bahn_gruen", 8)
    H.B.put("muster_" + name, b, at(0, 0, -60), local=True)
    H.muster[name] = []


def tunnellampe():
    q = Netz().rbox((0, 0, 0), (.12, .60, .14), "zug_dg_hell", .02, 1)
    q.rbox((.07, 0, 0), (.03, .52, .10), "tunnel_licht", .01, 1)
    q.tube([(-.06, -8, .1), (-.06, 8, .1)], .022, "schlauch_zug", 6, False)
    return q


# ---- Containerplatz ------------------------------------------------------------------------------------------------------------------
KY0, KY1 = 72.0, 101.0
CONT = [("blau", "container_blau"), ("rot", "container_rot"), ("gruen", "container_gruen"), ("grau", "container_grau"), ("orange", "container_orange")]


def container(mat, L):
    def netz():
        q = Netz()
        well_kiste(q, -L / 2, L / 2, 0, 2.59, 2.44, mat, 1)
        return q
    return netz


def containerplatz(H):
    b = H.z("platz")
    x0, x1 = -72, 62
    b.flat([(x0 - 2, 82.6, ERDE + .06), (x1 + 2, 82.6, ERDE + .06), (x1 + 2, 104.5, ERDE + .06), (x0 - 2, 104.5, ERDE + .06)], "hof_beton", n=(0, 0, 1))
    H.wand(x0 - 2, 82.6, ERDE - .4, x1 + 2, 104.5, ERDE + .06)
    b.rbox(((x0 + x1) / 2, 82.5, ERDE), (x1 - x0 + 4, .25, .16), "granit", .02, 1)
    z = ERDE + .06
    for y in (KY0, KY1):                                                 # Kranschienen
        b.rbox(((x0 + x1) / 2, y, z - .12), (x1 - x0, .8, .28), "sichtbeton", .02, 1)
        balken(b, (x0, y, z + .06), (x1, y, z + .06), .10, .10, "zug_blank", (0, 0, 1), "I", .02)
        for x in (x0, x1):
            b.rbox((x, y, z + .35), (.35, .4, .7), "warngelb", .03, 1)
    m = H.z("platz_mark")
    for k in range(10):                                                  # Stellplätze
        x = x0 + 5 + k * 12.9
        for y in (87.3, 90.3, 93.3, 96.3):
            m.flat([(x - 6.2, y - 1.34, z + .004), (x + 6.2, y - 1.34, z + .004), (x + 6.2, y - 1.24, z + .004), (x - 6.2, y - 1.24, z + .004)], "bahn_gelb", n=(0, 0, 1))
    for a in (0, 1):
        m.flat([(x0, 99.0 + a * .4, z + .004), (x1, 99.0 + a * .4, z + .004), (x1, 99.12 + a * .4, z + .004), (x0, 99.12 + a * .4, z + .004)], "schild_weiss_matt", n=(0, 0, 1))
    r = np.random.default_rng(11)
    for k in range(10):
        for j, y in enumerate((87.3, 90.3, 93.3, 96.3)):
            if k == 3 and j < 2 or r.random() < .16:
                continue
            for t in range(r.integers(1, 4)):
                n, mt = CONT[r.integers(5)]
                x = x0 + 5 + k * 12.9
                if r.random() < .3 and t == 0 or r.random() < .2:
                    for e in (-1, 1):
                        n, mt = CONT[r.integers(5)]
                        H.viel(f"cont6_{n}", container(mt, 6.06), at(x + e * 3.05, y, z + t * 2.6, HALF + math.pi * int(r.integers(2))))
                else:
                    H.viel(f"cont12_{n}", container(mt, 12.19), at(x + r.uniform(-.06, .06), y + r.uniform(-.03, .03), z + t * 2.6, HALF + math.pi * int(r.integers(2))))
            H.wand(x0 + 5 + k * 12.9 - 6.1, y - 1.22, z, x0 + 5 + k * 12.9 + 6.1, y + 1.22, z + 2.6 * (t + 1))
    kran(H)


def kran(H):
    """Portalkran: Knoten kran (fährt in x), katze (y), greifer (z); Ursprung Kranmitte x = 0, Schiene z = 0."""
    k = Netz()
    zt = 11.2
    for y in (KY0, KY1):
        for e in (-1, 1):
            balken(k, (e * 3.4, y, .55), (e * 1.7, y, zt), .55, .55, "kran_gelb", (0, 1, 0), "kasten")
            k.rbox((e * 3.4, y, .42), (1.9, .52, .55), "kran_gelb", .04, 1)
            for f in (-1, 1):
                zylinder(k, (e * 3.4 + f * .55, y - .13, .24), (e * 3.4 + f * .55, y + .13, .24), .24, "zug_dg", 24, .02)
            k.rbox((e * 4.45, y, .42), (.25, .3, .4), "warngelb", .04, 1)
            k.rbox((e * 3.4, y + (.42 if y > 90 else -.42) * .9, .7), (.5, .35, .45), "zug_dg_hell", .03, 1)
        balken(k, (-3.4, y, .62), (3.4, y, .62), .45, .5, "kran_gelb")
        balken(k, (-2.55, y, 6.0), (2.55, y, 6.0), .35, .4, "kran_gelb")
    for e in (-1, 1):
        balken(k, (e * 1.7, KY0 - 4.5, zt + .5), (e * 1.7, KY1 + 4.0, zt + .5), .60, 1.15, "kran_gelb")
        balken(k, (e * 1.7, KY0 - 4.4, zt + 1.14), (e * 1.7, KY1 + 3.9, zt + 1.14), .09, .10, "zug_blank")
        xg = e * 2.55
        k.rbox((e * 2.3, (KY0 + KY1) / 2, zt + .98), (.70, KY1 - KY0 + 8, .05), "zug_riffel", .008, 1)
        for z in (.55, 1.08):
            k.tube([(xg + e * .1, KY0 - 4.3, zt + 1.0 + z), (xg + e * .1, KY1 + 3.8, zt + 1.0 + z)], .020, "warngelb", 7)
        for j in range(20):
            y = KY0 - 4.3 + j * (KY1 - KY0 + 8.1) / 19
            k.tube([(xg + e * .1, y, zt + 1.0), (xg + e * .1, y, zt + 2.08)], .018, "warngelb", 6)
        T = at(e * 2.013, 86.5, zt + .22, e * HALF)
        text(k, "FRET BOURGOGNE", "BebasNeue", .72, "schrift_dunkel", T, 0, "c", .08)
        text(k, "40 t", "BebasNeue", .60, "schrift_dunkel", at(e * 2.013, 86.5 + e * 9.5, zt + .24, e * HALF), 0)
    for y in (KY0 - 4.5, KY1 + 4.0):
        balken(k, (-1.7, y, zt + .5), (1.7, y, zt + .5), .5, 1.0, "kran_gelb")
    for j in range(28):                                                  # Leiter mit Rückenschutz
        z = .9 + j * .38
        t = (z - .55) / (zt - .55)
        x = 3.4 - 1.7 * t
        k.tube([(x + .36, KY1 - .22, z), (x + .36, KY1 + .22, z)], .013, "warngelb", 6)
    for f in (-1, 1):
        k.tube([(3.76, KY1 + f * .22, .7), (2.1, KY1 + f * .22, zt + .9)], .018, "warngelb", 6)
    H.B.put("kran", k, at(-20, 0, ERDE + .20), local=True)
    c = Netz()                                                           # Laufkatze mit Kabine
    c.rbox((0, 0, .55), (3.9, 3.2, .35), "kran_gelb", .04, 1)
    for e in (-1, 1):
        for f in (-1, 1):
            zylinder(c, (e * 1.7 - .08, f * 1.2, .20), (e * 1.7 + .08, f * 1.2, .20), .20, "zug_dg", 22, .02)
            c.rbox((e * 1.7, f * 1.2, .42), (.3, .3, .3), "kran_gelb", .03, 1)
    zylinder(c, (-1.1, -.5, 1.05), (1.1, -.5, 1.05), .32, "zug_dg", 28, .02)
    zylinder(c, (-1.1, .6, 1.05), (1.1, .6, 1.05), .32, "zug_dg", 28, .02)
    c.rbox((1.35, 0, 1.05), (.42, 1.7, .7), "zug_dg_hell", .04, 1)
    c.rbox((0, 1.35, 1.0), (1.5, .4, .55), "zug_dg_hell", .04, 1)
    kb = (0, -2.6, -.85)
    c.rbox((0, -2.6, -1.93), (1.5, 1.7, .10), "kran_gelb", .02, 1)
    c.rbox((0, -2.6, .15), (1.6, 1.8, .12), "kran_gelb", .03, 1)
    for a in (-1, 1):
        for f in (-1, 1):
            c.rbox((a * .71, -2.6 + f * .81, -.9), (.08, .08, 2.0), "kran_gelb", .01, 1)
        c.rbox((a * .71, -2.6, -.55), (.014, 1.55, 1.2), "glas_klar", .003, 1)
        c.rbox((a * .71, -2.6, -1.52), (.04, 1.6, .78), "kran_gelb", .01, 1)
    c.rbox((0, -3.41, -.9), (1.36, .014, 1.9), "glas_klar", .003, 1)
    c.rbox((0, -1.79, -.9), (1.4, .04, 2.0), "kran_gelb", .01, 1)
    c.rbox((0, -2.45, -1.45), (.5, .5, .12), "polster_leder", .05, 2)
    c.rbox((0, -2.18, -1.05), (.5, .10, .75), "polster_leder", .05, 2)
    c.rbox((0, -2.45, -1.7), (.12, .12, .45), "zug_dg", .01, 1)
    for a in (-1, 1):
        c.rbox((a * .42, -2.65, -1.25), (.20, .45, .10), "pult_grau", .02, 1)
        c.tube([(a * .42, -2.7, -1.2), (a * .42, -2.7, -1.02)], .014, "zug_blank", 8)
        c.revolve([(.0005, .035), (.03, .02), (.026, -.02), (.0005, -.03)][::-1], "pult_dunkel", 14, "z", (a * .42, -2.7, -1.0))
    H.B.put("katze", c, at(-20, 79.5, ERDE + .20 + zt + 1.19), local=True)
    g = Netz()                                                           # Spreader, Unterkante z = 0 (auf Containerdach)
    for e in (-1, 1):
        g.rbox((0, e * .55, .32), (6.2, .26, .34), "kran_gelb", .03, 1)
        g.rbox((e * 4.6, 0, .30), (3.0, .30, .26), "kran_gelb", .03, 1)
        g.rbox((e * 5.98, 0, .22), (.26, 2.44, .28), "kran_gelb", .03, 1)
        g.rbox((e * 2.9, 0, .32), (.26, 1.3, .34), "kran_gelb", .03, 1)
        for f in (-1, 1):
            g.rbox((e * 5.98, f * 1.14, .07), (.20, .18, .14), "zug_dg", .02, 1)
            extrude(g, [(-.10, .0), (.10, 0), (.16, .34), (-.16, .34)], -.01, .01, "kran_gelb", at(e * 5.98, f * 1.24, .02), .004)
    g.rbox((0, 0, .62), (1.7, .9, .42), "zug_dg_hell", .04, 1)
    for a in (-1, 1):
        for f in (-1, 1):
            zylinder(g, (a * .75 - .05, f * .5, .98), (a * .75 + .05, f * .5, .98), .20, "zug_dg", 20, .01)
    H.B.put("greifer", g, at(-20, 79.5, ERDE + .20 + 7), local=True)
    H.B.put("kranseil", Netz().tube([(0, 0, 0), (0, 0, 1)], .016, "zug_schwarz", 6), at(0, 0, -40), local=True)
    p = H.z("platz")                                                     # Bedienpult
    p.rbox((-28, 85.2, ERDE + .5), (.5, .4, 1.0), "warngelb", .03, 1)
    p.rbox((-28, 85.05, ERDE + 1.08), (.56, .5, .10), "zug_dg_hell", .02, 1)
    text(p, "PORTALKRAN", "BebasNeue", .09, "schrift_dunkel", at(-28, 84.993, ERDE + .78), 0)
    H.wand(-28.3, 84.9, ERDE, -27.7, 85.4, ERDE + 1.1)
    H.teil("knopf_kran", Netz().revolve([(.045, 0), (.05, .02), (.04, .035), (.0005, .04)], "taste_gruen", 20, "z"), at(-28, 85.0, ERDE + 1.13), art="knopf", weg=[0, 0, -.014], text="Kran: Container verladen", aktion="kran", griff=[.5, .45, .3])


# ---- Lokschuppen ------------------------------------------------------------------------------------------------------------------------
def rundfenster(H, T, c, u):
    fenster(H, T, c, 2.4, u, 2.6, .7, .2, "bahn_gruen", (4, 5))
    rahmung(H, T, c, 2.4, u, 2.6, .7, .24, .06, "stein_hell")


def lokschuppen(H):
    """Backsteinhalle über Gleis 8, mit Arbeitsgrube, Werkbänken, Ersatzteilen."""
    x0, x1, y0, y1 = 118.0, 156.0, 77.0, 94.0
    z = ERDE + .10
    h = 7.2
    fl = 2.6                                                              # Giebelhöhe
    yt = 79.5
    giebel = [(17, h), (8.5, h + fl), (0, h)]
    # Längswände
    T = mauer(H, "schuppen", (x0, y0), (x1, y0), z, z + h, .5, "ziegel_rot", "wand_werk", [loch(3.2 + k * 6.3, 2.4, z + 1.9, 2.6, .7, laibung="stein_hell") for k in range(6)])
    for k in range(6):
        rundfenster(H, T, 3.2 + k * 6.3, z + 1.9)
    lo = [loch(3.2 + k * 6.3, 2.4, z + 1.9, 2.6, .7, laibung="stein_hell") for k in range(6) if k != 2] + [loch(3.2 + 12.6, 1.3, z, 2.3, offen=True, laibung="stein_hell")]
    T = mauer(H, "schuppen", (x1, y1), (x0, y1), z, z + h, .5, "ziegel_rot", "wand_werk", lo)
    for k in range(6):
        if k != 2:
            rundfenster(H, T, 3.2 + k * 6.3, z + 1.9)
    from bahnhof import tuerblatt
    # Giebel: West mit Tor, Ost geschlossen
    ob = [(17, z + h), (8.5, z + h + fl), (0, z + h)]
    T = mauer(H, "schuppen", (x0, y1), (x0, y0), z, z + h, .5, "ziegel_rot", "wand_werk", [loch(y1 - yt, 4.7, z, 5.2, .9, offen=True, laibung="stein_hell"), loch(y1 - 89.5, 3.4, z, 3.6, .5, offen=True, laibung="stein_hell"), loch(8.5, 1.6, z + h + .1, .8, .8, laibung="stein_hell")], oben=ob)
    rahmung(H, T, y1 - yt, 4.7, z, 5.2, .9, .35, .08, "stein_hell", False)
    rahmung(H, T, y1 - 89.5, 3.4, z, 3.6, .5, .28, .08, "stein_hell", False)
    for c, w, hh in ((y1 - yt, 4.7, 5.6), (y1 - 89.5, 3.4, 3.85)):       # offene Torflügel
        for e in (-1, 1):
            q = Netz().rbox((0, 0, hh / 2), (w / 2, .08, hh), "bahn_gruen", .01, 1)
            for k in range(6):
                q.rbox((-w / 4 + w / 2 * (k + .5) / 6, -.045, hh / 2), (w / 12 - .02, .02, hh - .1), "bahn_gruen", .006, 1)
            for zz in (.5, hh * .5, hh - .5):
                q.rbox((0, -.07, zz), (w / 2 - .1, .02, .10), "gusseisen", .004, 1)
            H.z("schuppen_tor").add(q, T @ at(c + e * (w / 2 + .15), -.10 - w / 4 * math.sin(1.35), 0 + z, 0) @ at(0, 0, 0, e * 1.35))
    text(H.z("schuppen"), "DÉPÔT", "Playfair", .8, "stein_hell", T @ at(6.9, -.02, z + 6.2), .06)
    T = mauer(H, "schuppen", (x1, y0), (x1, y1), z, z + h, .5, "ziegel_rot", "wand_werk", [loch(c, 2.4, z + 1.9, 2.6, .7, laibung="stein_hell") for c in (3.4, 8.5, 13.6)], oben=ob)
    for c in (3.4, 8.5, 13.6):
        rundfenster(H, T, c, z + 1.9)
    b = H.z("schuppen")
    for (a, c) in (((x0, y0), (x1, y0)), ((x1, y1), (x0, y1))):
        gesims(b, a, c, z, [(.10, 0), (.10, .9), (.03, .98)], "stein_grau")
        gesims(b, a, c, z + h - .45, [(.03, 0), (.12, .12), (.20, .30), (.30, .45)], "ziegel_dunkel")
    # Dach mit Oberlicht
    d = H.z("schuppen_dach")
    ym = (y0 + y1) / 2
    for e in (-1, 1):
        ya, za = ym + e * 9.0, z + h - .15
        yo, zo = ym + e * 1.5, z + h + fl - .42
        for zz, m_, n in ((.10, "schiefer_grau", 1), (-.05, "decke_bretter", -1)):
            d.flat([(x0 - .5, ya, za + zz), (x1 + .5, ya, za + zz), (x1 + .5, yo, zo + zz), (x0 - .5, yo, zo + zz)], m_, n=(0, e * .3 * n, n))
        d.flat([(x0 - .5, ya, za - .05), (x1 + .5, ya, za - .05), (x1 + .5, ya, za + .10), (x0 - .5, ya, za + .10)], "zink", n=(0, e, 0))
        d.tube([(x0 - .5, ya + e * .05, za), (x1 + .5, ya + e * .05, za)], .075, "zink", 10)
        for x in (x0 + .3, x1 - .3):
            d.tube([(x, ya, za), (x, ym + e * 8.6, za - .5), (x, ym + e * 8.6, z + .1)], .05, "zink", 10)
        d.flat([(x0 + 2, ym + e * 1.5, zo + .1), (x1 - 2, ym + e * 1.5, zo + .1), (x1 - 2, ym + e * 1.5, zo + 1.0), (x0 + 2, ym + e * 1.5, zo + 1.0)], "glas_dach", n=(0, e, 0))
        d.flat([(x0 + 1.8, ym + e * 1.8, zo + .95), (x1 - 1.8, ym + e * 1.8, zo + .95), (x1 - 1.8, ym, zo + 1.5), (x0 + 1.8, ym, zo + 1.5)], "schiefer_grau", n=(0, e * .3, 1))
        d.flat([(x0 + 1.8, ym + e * 1.8, zo + .90), (x1 - 1.8, ym + e * 1.8, zo + .90), (x1 - 1.8, ym, zo + 1.45), (x0 + 1.8, ym, zo + 1.45)], "decke_bretter", n=(0, 0, -1))
        for k in range(18):
            d.rbox((x0 + 2 + k * 2.0, ym + e * 1.5, zo + .55), (.08, .10, .95), "bahn_gruen", .01, 1)
        d.flat([(x0 - .5, ym, zo + .1 + .05), (x0 + 2, ym, zo + .15), (x0 + 2, yo, zo + .1), (x0 - .5, yo, zo + .1)], "schiefer_grau", n=(0, 0, 1))
        d.flat([(x1 + .5, ym, zo + .1 + .05), (x1 - 2, ym, zo + .15), (x1 - 2, yo, zo + .1), (x1 + .5, yo, zo + .1)], "schiefer_grau", n=(0, 0, 1))
    for x in (x0 + 2, x1 - 2):
        d.flat([(x, ym - 1.5, zo), (x, ym + 1.5, zo), (x, ym + 1.5, zo + .95), (x, ym, zo + 1.5), (x, ym - 1.5, zo + .95)], "schiefer_grau", n=(1 if x > 130 else -1, 0, 0))
    def binder():
        q = Netz()
        P = lambda y: (0, y, h - .35 + fl * (1 - abs(y) / 8.5) - .05)
        balken(q, (0, -8.4, h - .55), (0, 8.4, h - .55), .14, .16, "bahn_gruen", (0, 0, 1), "I", .014)
        for e in (-1, 1):
            balken(q, (0, e * 8.4, h - .45), P(0), .14, .18, "bahn_gruen", (0, 0, 1), "I", .014)
            for y in (2.8, 5.6):
                balken(q, (0, e * y, h - .5), P(e * y), .08, .08, "bahn_gruen", (1, 0, 0), "I", .01)
                balken(q, (0, e * y, h - .5), P(e * (y - 2.8)), .06, .06, "bahn_gruen", (1, 0, 0), "I", .01)
        return q
    for k in range(7):
        H.viel("bau_schuppenbinder", binder, at(x0 + 1.6 + k * 5.8, ym, z))
    # Boden mit Grube
    zf = SOK - .02
    g0, g1, gw = x0 + 6, x1 - 8, .62
    loch_ = [(g0, yt - gw, zf), (g1, yt - gw, zf), (g1, yt + gw, zf), (g0, yt + gw, zf)]
    b.flat([(x0, y0 + .4, zf), (x1 - .4, y0 + .4, zf), (x1 - .4, y1 - .4, zf), (x0, y1 - .4, zf)], "hof_beton", [loch_], n=(0, 0, 1))
    zu = zf - 1.35
    b.flat([(g0, yt - gw, zu), (g1, yt - gw, zu), (g1, yt + gw, zu), (g0, yt + gw, zu)], "hof_beton", n=(0, 0, 1))
    for e in (-1, 1):
        b.flat([(g0, yt + e * gw, zu), (g1, yt + e * gw, zu), (g1, yt + e * gw, zf), (g0, yt + e * gw, zf)], "fliesen_fassade", n=(0, -e, 0))
        for k in range(5):
            b.rbox((g0 + 3 + k * 4.6, yt + e * (gw - .02), zu + .9), (.6, .05, .12), "kabine_licht", .01, 1)
    for k in range(7):                                                   # Stufen in die Grube
        b.rbox((g0 + .14 + k * .28, yt, zf - .19 - k * .19 - .4), (.28, 2 * gw, .8), "hof_beton", .01, 1)
    b.flat([(g1, yt - gw, zu), (g1, yt + gw, zu), (g1, yt + gw, zf), (g1, yt - gw, zf)], "fliesen_fassade", n=(-1, 0, 0))
    H.wand(x0, y0, zf - .5, x1, yt - gw, zf), H.wand(x0, yt + gw, zf - .5, x1, y1, zf)
    H.wand(x0, yt - gw, zf - .5, g0, yt + gw, zf), H.wand(g1, yt - gw, zu - .5, x1, yt + gw, zf)
    H.wand(g0, yt - gw, zu - .5, g1, yt + gw, zu)
    H.wand(x0 + .5, yt - gw - .3, zu, x1, yt - gw, zf), H.wand(x0 + .5, yt + gw, zu, x1, yt + gw + .3, zf)
    merke(H, "rampen", p=(g0, yt, zf), q=(g0 + 1.96, yt, zu), b=2 * gw)
    merke(H, "rampen", p=(x0 - 3.2, 89.5, ERDE), q=(x0 + .1, 89.5, zf), b=4.4)
    b.flat([(x0 - 3.2, 87.3, ERDE), (x0, 87.3, zf), (x0, 91.7, zf), (x0 - 3.2, 91.7, ERDE)], "hof_beton", n=(-.1, 0, 1))
    m = H.z("schuppen_mark")
    for y in (yt - 1.95, yt + 1.95):
        m.flat([(x0 + 1, y - .05, zf + .004), (x1 - 1, y - .05, zf + .004), (x1 - 1, y + .05, zf + .004), (x0 + 1, y + .05, zf + .004)], "bahn_gelb", n=(0, 0, 1))
    # Einrichtung entlang der Nordwand
    e_ = H.z("werkstatt")
    for k, x in enumerate((123.0, 137.5, 144.0)):                         # Werkbänke
        e_.rbox((x, 92.9, zf + .86), (3.0, .8, .07), "bretter_boden", .012, 1)
        for a in (-1.35, 1.35):
            for c in (-.32, .32):
                balken(e_, (x + a, 92.9 + c, zf), (x + a, 92.9 + c, zf + .82), .06, .06, "bahn_gruen", (0, 1, 0), "L", .008)
        e_.rbox((x, 92.9, zf + .25), (2.7, .7, .04), "zug_riffel", .006, 1)
        e_.rbox((x + .9, 92.85, zf + .62), (.8, .7, .36), "bahn_gruen", .02, 1)
        for i in range(2):
            e_.rbox((x + .9, 92.49, zf + .70 - i * .17), (.72, .02, .14), "bahn_gruen", .006, 1)
            e_.tube([(x + .8, 92.47, zf + .70 - i * .17), (x + 1.0, 92.47, zf + .70 - i * .17)], .010, "zug_blank", 6)
        H.wand(x - 1.5, 92.5, zf, x + 1.5, 93.3, zf + .9)
        s = at(x - .95, 92.7, zf + .895)                                  # Schraubstock
        q = Netz().rbox((0, .02, .05), (.20, .30, .10), "werk_blau", .02, 1)
        q.rbox((0, .08, .16), (.24, .07, .12), "werk_blau", .015, 1), q.rbox((0, -.10, .16), (.24, .07, .12), "werk_blau", .015, 1)
        q.tube([(0, -.10, .10), (0, -.30, .10)], .016, "zug_blank", 8), q.tube([(-.12, -.29, .10), (.12, -.29, .10)], .008, "zug_blank", 6)
        e_.add(q, s)
        e_.rbox((x + .1, 93.38, zf + 1.65), (2.8, .03, 1.1), "lochblech", .006, 1)
        for i in range(9):                                               # Schraubenschlüssel der Größe nach
            l = .22 + i * .045
            xx = x - 1.1 + i * .16
            e_.rbox((xx, 93.35, zf + 2.05 - l / 2), (.018 + i * .001, .012, l), "zug_blank", .004, 1)
            for zz in (2.05, 2.05 - l):
                e_.revolve([(.014 + i * .001, -.007), (.028 + i * .002, -.007), None, (.028 + i * .002, .007), (.014 + i * .001, .007)], "zug_blank", 12, "y", (xx, 93.35, zf + zz))
        for i in range(3):
            e_.tube([(x + .55 + i * .22, 93.35, zf + 1.95), (x + .55 + i * .22, 93.35, zf + 1.62)], .012, "bretter", 8)
            e_.rbox((x + .55 + i * .22, 93.33, zf + 1.98), (.12, .035, .04), "zug_dg", .006, 1)
        H.ding(("metal_toolbox", "metal_tool_chest", "metal_toolbox")[k], x + .55, 92.85, zf + .895, 170) if k != 1 else None
        H.lampe(x, 92.0, zf + 3.4, .7, 6.0)
        e_.tube([(x, 92.0, zf + 6.6), (x, 92.0, zf + 3.7)], .010, "zug_schwarz", 6)
        e_.revolve([(.05, .22), (.07, .16), (.24, .02), (.25, 0)], "bahn_gruen", 28, "z", (x, 92.0, zf + 3.5)), e_.revolve([(.0005, 0), (.09, .03), (.0005, .09)], "leucht_linie", 16, "z", (x, 92.0, zf + 3.5))
    for k, x in enumerate((127.5, 130.0)):                               # Radsätze zum Tausch
        q = radsatz(.46)
        e_.add(q, at(x, 90.6, zf + .46 + .02, 0))
        H.wand(x - .9, 90.1, zf, x + .9, 91.1, zf + .95)
        for sgn in (-1, 1):
            e_.rbox((x + sgn * .75, 90.6 - .42, zf + .06), (.16, .16, .12), "bretter", .01, 1), e_.rbox((x + sgn * .75, 90.6 + .42, zf + .06), (.16, .16, .12), "bretter", .01, 1)
    for k, (x, y) in enumerate(((150.5, 92.6), (151.4, 92.7), (150.9, 91.9), (152.5, 92.8))):
        fass(H, x, y, zf, k)
    H.wand(150, 91.5, zf, 153, 93.3, zf + .9)
    q = Netz()                                                           # Regal mit Ersatzteilen
    for x in (0, 1.3, 2.6, 3.9):
        for y in (-.25, .25):
            q.rbox((x, y, 1.1), (.05, .05, 2.2), "bahn_stahl", .006, 1)
    for zz in (.15, .75, 1.35, 1.95):
        q.rbox((1.95, 0, zz), (3.95, .56, .035), "zug_riffel", .006, 1)
    r = np.random.default_rng(3)
    for zz in (.17, .77, 1.37):
        x = .12
        while x < 3.6:
            w = r.uniform(.25, .5)
            a = r.integers(4)
            if a == 0:
                q.rbox((x + w / 2, 0, zz + .12), (w - .04, .42, .22), ("fach_blau", "schild_rot", "bahn_gruen", "karton")[r.integers(3)], .012, 1)
            elif a == 1:
                zylinder(q, (x + w / 2, 0, zz), (x + w / 2, 0, zz + .3), w * .36, "zug_dg_rost", 20, .02)
            elif a == 2:
                q.rbox((x + w / 2, 0, zz + .15), (w - .05, .40, .30), "kiste", .008, 1)
            else:
                for i in range(3):
                    q.revolve([(w * .2, 0), (w * .4, .0), (w * .4, .05), (w * .2, .05), (w * .2, 0)], "zug_bremse", 24, "z", (x + w / 2, 0, zz + .005 + i * .055))
            x += w
    e_.add(q, at(x1 - .75, 82.0, zf, HALF))
    H.wand(x1 - 1.1, 82.0, zf, x1 - .4, 86.0, zf + 2.2)
    # Hebebock-Paare neben dem Gleis
    def bock():
        q = Netz()
        q.rbox((0, 0, .10), (1.0, .9, .14), "warngelb", .02, 1)
        q.rbox((0, .1, 1.35), (.42, .36, 2.4), "warngelb", .03, 1)
        q.rbox((0, -.35, .75), (.34, .55, .18), "zug_dg", .02, 1)
        zylinder(q, (0, -.1, .2), (0, -.1, 2.5), .045, "zug_blank", 14)
        q.rbox((0, .1, 2.72), (.36, .4, .34), "zug_dg_hell", .03, 1)
        for e in (-1, 1):
            zylinder(q, (e * .42, .5, .14), (e * .5, .5, .14), .13, "zug_schwarz", 20, .01)
        return q
    for x in (131.0, 142.0):
        for e in (-1, 1):
            if e < 0:
                continue
            H.viel("hebebock", bock, at(x, yt + e * 2.55, zf, 0))
            H.wand(x - .5, yt + e * 2.55 - .5, zf, x + .5, yt + e * 2.55 + .5, zf + 2.6)
    for k in range(4):
        for y in (ym - 2, ym + 4.6):
            x = x0 + 5 + k * 9.3
            e_.tube([(x, y, z + h - .6), (x, y, z + 5.35)], .010, "zug_schwarz", 6)
            e_.revolve([(.05, .30), (.09, .22), (.34, .03), (.35, 0)], "bahn_gruen", 28, "z", (x, y, z + 5.1)), e_.revolve([(.0005, 0), (.12, .04), (.0005, .12)], "leucht_linie", 16, "z", (x, y, z + 5.1))
            H.lampe(x, y, z + 5.0, 1.2, 10.0)
    q = Netz()                                                           # Schild und Verbandkasten
    q.rbox((0, 0, 0), (1.5, .02, .5), "schild_gelb_matt", .004, 1)
    text(q, "HELM TRAGEN · VORSICHT GRUBE", "BebasNeue", .13, "schrift_dunkel", at(0, -.012, -.04), 0)
    e_.add(q, at(x0 + .515, 84.8, zf + 2.6, HALF))
    feuerkasten(e_, x0 + .53, 86.4, zf + 1.2, HALF)
    H.ding("wooden_picnic_table", 121.5, 97.5, ERDE, 12)
    abfalltrio(H, 118.6, 95.6, ERDE, 0)


# ---- Stellwerk ---------------------------------------------------------------------------------------------------------------------------
def stellwerk(H):
    """Mechanisches Stellwerk: gemauerter Unterbau, verglaster Bedienraum mit Hebelbank. Mitte (-98, 88)."""
    X, Y = -98.0, 87.5
    w, d, z0, zf = 9.0, 4.6, ERDE, 2.3
    x0, x1, y0, y1 = X - w / 2, X + w / 2, Y - d / 2, Y + d / 2
    lo = [loch(1.8 + k * 2.7, 1.2, z0 + 1.0, 1.1, .35, laibung="stein_hell") for k in range(3)]
    for p, q, l in (((x0, y0), (x1, y0), lo), ((x1, y0), (x1, y1), []), ((x1, y1), (x0, y1), lo), ((x0, y1), (x0, y0), [])):
        T = mauer(H, "stellwerk", p, q, z0, zf - .15, .38, "ziegel_gelb", "ziegel_gelb", l)
        for s in l:
            fenster(H, T, s["c"], 1.2, z0 + 1.0, 1.1, .35, .15, "bahn_gruen", (2, 2))
            rahmung(H, T, s["c"], 1.2, z0 + 1.0, 1.1, .35, .2, .05, "ziegel_rot")
        gesims(H.z("stellwerk"), p, q, z0, [(.08, 0), (.08, .5), (.02, .56)], "stein_grau")
    b = H.z("stellwerk")
    b.rbox((X, Y, zf - .08), (w + .5, d + .5, .16), "stein_hell", .02, 1)
    b.flat([(x0 + .1, y0 + .1, zf + .004), (x1 - .1, y0 + .1, zf + .004), (x1 - .1, y1 - .1, zf + .004), (x0 + .1, y1 - .1, zf + .004)], "dielen", n=(0, 0, 1))
    H.wand(x0 - .25, y0 - .25, zf - .3, x1 + .25, y1 + .25, zf)
    # Holzaufbau mit Fensterband
    t, br, zo = .14, .85, 2.75
    def feld(p, q, n, tuer=None):
        p, q = np.array(p, float), np.array(q, float)
        L = np.linalg.norm(q - p)
        T = at(p[0], p[1], zf, math.atan2(*(q - p)[::-1]))
        s = L / n
        for i in range(n):
            c = (i + .5) * s
            if tuer == i:
                b.rbox((c, t / 2, 2.35), (s, t, .8), "bahn_creme", .01, 1, T)
                wand_T(H, T, i * s, 0, 2.1, (i + 1) * s, t, zo)
                continue
            b.rbox((c, t / 2, br / 2), (s - .01, t, br), "bahn_creme", .008, 1, T)
            for j in range(5):
                b.rbox((c - s / 2 + s * (j + .5) / 5, -.01, br / 2), (s / 5 - .012, .02, br - .1), "bahn_gruen", .006, 1, T)
            b.rbox((c, t / 2, 2.55), (s, t, .40), "bahn_creme", .008, 1, T)
            wand_T(H, T, i * s, 0, 0, (i + 1) * s, t, zo)
            q_ = Netz()
            for a in (-1, 1):
                q_.rbox((a * (s / 2 - .06), 0, 0), (.09, .07, 1.5), "lack_weiss", .008, 1)
            for zz in (-.71, 0.18, .71):
                q_.rbox((0, 0, zz), (s - .12, .07 if abs(zz) > .3 else .035, .08 if abs(zz) > .3 else .035), "lack_weiss", .008, 1)
            q_.rbox((0, 0, 0), (.035, .035, 1.4), "lack_weiss", .006, 1)
            b.add(q_, T @ at(c, t / 2, 1.60))
            H.z("stellwerk_glas").flat([(c - s / 2 + .1, t / 2, .9), (c + s / 2 - .1, t / 2, .9), (c + s / 2 - .1, t / 2, 2.3), (c - s / 2 + .1, t / 2, 2.3)], "glas_klar", n=(0, -1, 0), T=T) if False else H.z("stellwerk_glas").add(Netz().flat([(c - s / 2 + .1, t / 2, .9), (c + s / 2 - .1, t / 2, .9), (c + s / 2 - .1, t / 2, 2.3), (c - s / 2 + .1, t / 2, 2.3)], "glas_klar", n=(0, -1, 0)), T)
        for i in range(n + 1):
            b.rbox((min(max(i * s, .07), L - .07), t / 2, zo / 2), (.14, t + .03, zo), "bahn_gruen", .01, 1, T)
        return T, s
    feld((x0, y0), (x1, y0), 6)
    feld((x1, y1), (x0, y1), 6)
    feld((x0, y1), (x0, y0), 3)
    T, s = feld((x1, y0), (x1, y1), 3, 1)
    q = Netz().rbox((s / 2 - .10, 0, 1.0), (s - .16, .05, 2.02), "bahn_gruen", .008, 1)
    q.rbox((s / 2 - .10, 0, 1.45), (s - .6, .056, .8), "glas_klar", .004, 1)
    for a in (-1, 1):
        q.tube([(s - .32, a * .03, 1.0), (s - .32, a * .08, 1.0), (s - .46, a * .08, 1.0)], .011, "messing", 8)
    H.teil("tuer_stellwerk", q, T @ at(s + .08 - .0 + .0, t / 2, .0), art="dreh", grad=-95, text="Tür")
    # Dach
    r = H.z("stellwerk_dach")
    zz, o = zf + zo, .75
    r.rbox((X, Y, zz + .03), (w + 2 * o, d + 2 * o, .10), "lack_weiss", .02, 1)
    for e in (-1, 1):
        r.flat([(x0 - o, Y + e * (d / 2 + o), zz + .08), (x1 + o, Y + e * (d / 2 + o), zz + .08), (x1 - 1.6, Y, zz + 1.75), (x0 + 1.6, Y, zz + 1.75)], "schiefer_grau", n=(0, e * .5, 1))
        r.flat([(X + e * (w / 2 + o), Y - d / 2 - o, zz + .08), (X + e * (w / 2 + o), Y + d / 2 + o, zz + .08), (X + e * (w / 2 - 1.6), Y, zz + 1.75)], "schiefer_grau", n=(e * .5, 0, 1))
        r.tube([(x0 - o, Y + e * (d / 2 + o + .05), zz + .03), (x1 + o, Y + e * (d / 2 + o + .05), zz + .03)], .06, "zink", 10)
    r.tube([(x0 + 1.6, Y, zz + 1.77), (x1 - 1.6, Y, zz + 1.77)], .06, "zink", 10)
    r.rbox((X - 1.5, Y + .8, zz + 1.6), (.55, .55, 1.5), "ziegel_rot", .02, 1), r.rbox((X - 1.5, Y + .8, zz + 2.38), (.68, .68, .10), "stein_hell", .02, 1)
    H.wand(x0, y0, zz, x1, y1, zz + .2)
    for e in (-1, 1):
        q = Netz().rbox((0, 0, 0), (3.4, .05, .52), "schild_blau", .01, 1)
        S = at(X, Y + e * (d / 2 + .10), zz - .28, 0 if e < 0 else math.pi)
        stadtname(H, "{NAME} SÜD", "BebasNeue", .34, "schild_weiss", S @ at(0, -.027, -.115), breite=3.2, space=.03)
        r.add(q, S)
    # Außentreppe
    treppe(H, "stellwerktreppe", at(x1 + .85, y0 - 3.7, ERDE + .02, 0), 1.1, zf - ERDE - .02, .9, .18, .25, "bretter_boden", True, "bretter")
    yy = y0 - 3.7
    n = round((zf - ERDE - .02) / .18)
    L = n * .25 + .9
    b.rbox((x1 + .85, yy + L + .75, zf - .05), (1.4, 1.7, .10), "bretter_boden", .01, 1)
    H.wand(x1 + .1, yy + L - .1, zf - .1, x1 + 1.55, yy + L + 1.6, zf)
    for a in (.2, 1.5):
        for c in (.15, 1.5):
            b.rbox((x1 + a, yy + L + c, (zf + ERDE) / 2), (.12, .12, zf - ERDE), "bretter", .01, 1)
    eisengelaender(H, (x1 + 1.5, yy + L), (x1 + 1.5, yy + L + 1.6), zf), eisengelaender(H, (x1 + 1.5, yy + L + 1.6), (x1 + .15, yy + L + 1.6), zf)
    # Hebelbank
    i_ = H.z("stellwerk_innen")
    hx0 = X - 3.0
    i_.rbox((X - .4, Y - 1.0, zf + .20), (6.2, .55, .40), "bahn_gruen", .03, 1)
    i_.rbox((X - .4, Y - 1.0, zf + .41), (6.3, .62, .03), "zug_riffel", .008, 1)
    H.wand(X - 3.5, Y - 1.3, zf, X + 2.7, Y - .7, zf + 1.2)
    farben = ["schild_rot"] * 6 + ["schild_blau"] * 6 + ["schrift_weiss"] * 2
    for k in range(14):
        x = hx0 + k * .40
        q = Netz()
        q.rbox((0, 0, .02), (.05, .16, .10), "zug_dg", .01, 1)
        q.tube([(0, 0, 0), (0, 0, .85)], .015, farben[k], 10)
        q.tube([(0, 0, .85), (0, 0, 1.06)], .018, "zug_blank", 12)
        q.tube([(0, .04, .50), (0, .045, .98)], .007, "zug_blank", 6)
        H.teil(f"hebel_{k}", q, at(x, Y - .98, zf + .42, 0, .32), art="dreh", achse="x", grad=-38, text=("Signal Gleis %d" % (k + 1)) if k < 6 else ("Weiche %d" % (k - 5)) if k < 12 else ("Glocke" if k == 12 else "Bahnsteigbeleuchtung"), aktion=f"hebel:{k}", griff=[.12, .16, .5], griff_z=.35)
        i_.rbox((x, Y - 1.30, zf + .33), (.17, .012, .11), "messing", .003, 1)
        text(i_, str(k + 1), "BebasNeue", .08, "schrift_dunkel", at(x, Y - .690, zf + .30, math.pi), 0)
    # Gleisbild über der Hebelbank, Blick nach -y
    T = at(X - .4, y0 + .42, zf + 2.38, math.pi, .25)
    q = Netz().rbox((0, .02, 0), (5.2, .05, .62), "bahn_petrol", .015, 1)
    for k in range(8):
        zz_ = -.24 + k * .068
        q.rbox((0, -.008, zz_), (4.8 if k < 6 else 3.2, .006, .014), "schrift_weiss", .001, 1)
        text(q, str(k + 1), "BebasNeue", .05, "schrift_messing", at(-2.52, -.012, zz_ - .015), 0)
    for a, c, y_ in ((-1.7, .3, 5), (1.7, -.3, 5), (-1.3, .3, 6), (1.3, -.3, 6), (-2.1, .3, 0), (2.1, -.3, 2)):
        q.tube([(a, -.008, -.24 + y_ * .068), (a + c, -.008, -.24 + (y_ + 1) * .068)], .007, "schrift_weiss", 5)
    i_.add(q, T)
    # Schreibtisch, Ofen, Uhr, Teekessel
    i_.rbox((X + 2.9, Y + 1.55, zf + .74), (1.7, .75, .05), "eiche_dunkel", .01, 1)
    for a in (-.75, .75):
        i_.rbox((X + 2.9 + a, Y + 1.55, zf + .36), (.10, .68, .72), "eiche_dunkel", .01, 1)
    H.wand(X + 2.0, Y + 1.15, zf, X + 3.8, Y + 1.95, zf + .78)
    H.ding("book_encyclopedia_set_01", X + 3.35, Y + 1.7, zf + .765, 180), H.ding("desk_lamp_arm_01", X + 2.35, Y + 1.75, zf + .765, 200)
    stuhl(H, X + 2.9, Y + .75, zf, 180)
    q = Netz()                                                           # Kanonenofen
    q.revolve([(.0005, 0), (.24, 0), (.24, .05), (.19, .10), None, (.19, .10), (.22, .35), (.22, .55), (.17, .80), None, (.21, .80), (.21, .84), (.0005, .86)], "gusseisen", 28, "z")
    q.rbox((0, -.20, .42), (.18, .05, .20), "gusseisen", .015, 1)
    q.tube([(0, .10, .84), (0, .10, 1.7), (.0, .10, 2.7)], .06, "gusseisen", 14)
    for a in range(3):
        t_ = TAU * a / 3
        q.tube([(.2 * math.cos(t_), .2 * math.sin(t_), .06), (.25 * math.cos(t_), .25 * math.sin(t_), -.12)], .018, "gusseisen", 6)
    i_.add(q, at(X - 1.5, Y + 1.1, zf + .12))
    i_.rbox((X - 1.5, Y + 1.1, zf + .008), (.9, .9, .016), "zug_riffel", .004, 1)
    H.wand(X - 1.75, Y + .85, zf, X - 1.25, Y + 1.35, zf + 2.6)
    H.ding("brass_goblets", X - 1.42, Y + 1.0, zf + .975, 0) if False else None
    H.ding("Teapot_02" if False else "tea_set_01", X + 2.75, Y + 1.5, zf + .765, 30)
    bahnhofsuhr(H, "stellwerk", X + .9, y1 - .19, zf + 2.36, 0, .22, 0, False)
    H.ding("ArmChair_01", X - 3.4, Y + 1.2, zf, 135)
    H.lampe(X - 2, Y, zf + 2.55, .8, 6.5), H.lampe(X + 2, Y, zf + 2.55, .8, 6.5)
    for x in (X - 2, X + 2):
        i_.revolve([(.0005, -.02), (.10, .0), (.16, .10), (.12, .2)], "opalglas", 24, "z", (x, Y, zf + 2.56)), i_.revolve([(.06, 0), (.06, .06), (.0005, .06)], "messing", 16, "z", (x, Y, zf + 2.73))


# ---- Bekohlung und Wasserturm -----------------------------------------------------------------------------------------------------------------
def bekohlung(H):
    x, y, z = 104.0, 57.5, ERDE
    b = H.z("bekohlung")
    # Kohlenbansen aus Altschwellen
    for (xa, ya, xb, yb) in ((x - 7, y - 3, x + 7, y - 3), (x + 7, y - 3, x + 7, y + 2.6), (x - 7, y - 3, x - 7, y + 2.6)):
        L = math.dist((xa, ya), (xb, yb))
        n = max(2, round(L / 2.4))
        for k in range(8):
            c = ((xa + xb) / 2, (ya + yb) / 2, z + .12 + k * .24)
            b.rbox(c, (L if ya == yb else .16, L if xa == xb else .16, .235), "schwelle_holz", .012, 1)
        for k in range(n + 1):
            p = (xa + (xb - xa) * k / n, ya + (yb - ya) * k / n)
            balken(b, (*p, z), (*p, z + 2.15), .16, .26, "zug_dg_rost", (0, 1, 0) if xa == xb else (1, 0, 0), "I", .014)
        H.wand(min(xa, xb) - .1, min(ya, yb) - .1, z, max(xa, xb) + .1, max(ya, yb) + .1, z + 2.1)
    r = np.random.default_rng(4)                                         # Kohlenhaufen
    U, W = np.meshgrid(np.linspace(-6.9, 6.9, 70), np.linspace(-2.9, 4.2, 38), indexing="ij")
    hh = 1.75 * np.clip(1 - np.maximum(0, (W + .2) / 4.2) ** 1.4, 0, 1) * (1 - .25 * (np.abs(U) / 6.9) ** 3)
    from scipy.ndimage import gaussian_filter
    hh = np.maximum(hh + gaussian_filter(r.normal(size=U.shape), 2.2) * .9 + gaussian_filter(r.normal(size=U.shape), .7) * .12 - np.clip((W - 3.2) * .5, 0, 1), -.05)
    b.grid(np.stack([x + U, y + W, z + hh], 2), "kohle", uv=np.stack([U, W], 2))
    for k in range(160):
        u, w = r.uniform(-7.2, 7.2), r.normal(4.2, .7)
        s = r.uniform(.04, .11)
        b.rbox((x + u, y + w, z + s * .3), (s, s * 1.2, s), "kohle", s * .25, 1, at(0, 0, 0)) if w < 6 else None
    H.wand(x - 6.9, y - 2.9, z, x + 6.9, y + 1.0, z + 1.5)
    # Drehkran mit Kübel
    q = Netz()
    q.revolve([(.0005, 0), (1.0, 0), (1.0, .35), (.75, .45), (.0005, .45)], "sichtbeton", 28, "z")
    b.add(q, at(x + 9.2, y + 1.0, z - .1))
    H.wand(x + 8.2, y, z, x + 10.2, y + 2, z + 3)
    k = Netz()
    k.rbox((0, 0, .65), (1.5, 1.9, .4), "bahn_gruen", .04, 1)
    k.rbox((0, .75, 1.35), (1.1, .5, 1.0), "bahn_gruen", .04, 1)
    for e in (-1, 1):
        balken(k, (e * .42, -.5, .8), (e * .10, -5.2, 5.6), .14, .20, "bahn_gruen", (0, 0, 1), "U", .016)
        balken(k, (e * .42, .7, .8), (e * .3, .3, 3.2), .12, .12, "bahn_gruen", (0, 1, 0), "I", .012)
        k.tube([(e * .3, .3, 3.2), (e * .10, -5.1, 5.6)], .018, "zug_schwarz", 6)
    for j in range(6):
        t = (j + .7) / 6.5
        k.tube([(-.42 + .32 * t, -.5 - 4.7 * t, .8 + 4.8 * t), (.42 - .32 * t, -.5 - 4.7 * t, .8 + 4.8 * t)], .03, "bahn_gruen", 6)
    zylinder(k, (-.12, -5.2, 5.65), (.12, -5.2, 5.65), .22, "zug_dg", 22, .02)
    zylinder(k, (-.4, .2, 1.25), (.4, .2, 1.25), .22, "zug_dg", 22, .02)
    k.tube([(0, -5.42, 5.65), (0, -5.42, 3.3)], .014, "zug_schwarz", 6)
    k.revolve([(.0005, 1.7), (.38, 1.75), (.52, 2.6), None, (.50, 2.6), (.36, 1.78), (.0005, 1.75)], "zug_dg_rost", 24, "z", (0, -5.42, 0))
    k.tube([(-.52, -5.42, 2.5), (-.45, -5.42, 3.1), (0, -5.42, 3.3), (.45, -5.42, 3.1), (.52, -5.42, 2.5)], .02, "zug_dg", 8)
    k.revolve([(.0005, 2.75), (.25, 2.7), (.44, 2.52)], "kohle", 16, "z", (0, -5.42, 0))
    handrad(k, (.62, .1, 1.3), .30)
    H.teil("kohlenkran", k, at(x + 9.2, y + 1.0, z + .28, 2.9), art="dreh", grad=95, text="Kohlenkran schwenken", griff=[1.8, 2.2, 1.6], griff_z=-1.6)
    # Wasserturm
    x, y = 122.0, 57.6
    b = H.z("wasserturm")
    q = Netz()
    q.revolve([(3.1, 0), (3.1, .8), None, (3.0, .8), (2.7, 6.2), None, (2.9, 6.2), (3.35, 6.8)], "ziegel_rot", 48, "z")
    q.revolve([(3.16, 0), (3.16, .75), (3.02, .86)], "stein_grau", 48, "z")
    q.revolve([(3.35, 6.8), (3.45, 6.8), (3.45, 7.0), (3.3, 7.05)], "stein_hell", 48, "z")
    q.revolve([(3.3, 7.05), (3.3, 9.7)], "bahn_gruen", 48, "z")
    for zz in (7.3, 8.3, 9.4):
        q.revolve([(3.3, zz), (3.34, zz), (3.34, zz + .10), (3.3, zz + .10)], "bahn_gruen", 48, "z")
    bolts(q, [(3.31 * math.cos(TAU * k / 48), 3.31 * math.sin(TAU * k / 48), zz) for k in range(48) for zz in (7.6, 7.9, 8.7, 9.0)], (0, 0, 1), .03, "bahn_gruen", .03) if False else None
    q.revolve([(3.7, 9.65), (3.7, 9.75), (.4, 11.3), (.35, 11.35)], "schiefer_grau", 48, "z")
    q.revolve([(3.3, 9.7), (3.7, 9.65)], "lack_weiss", 48, "z")
    q.revolve([(.35, 11.3), (.30, 11.9), (.45, 11.95), (.0005, 12.5)], "zink", 24, "z")
    b.add(q, at(x, y, z))
    T = at(x, y, z)
    for k in range(4):
        a = HALF * k + math.pi / 4
        for zz in (2.6, 4.6):
            rr = 3.0 - (zz - .8) * .0556 + .02
            M = T @ at(0, 0, 0, a) @ at(0, -rr, zz)
            extrude(b, bogen(0, .7, -.6, 1.0, .25), -.08, .03, "stein_hell", M, .01)
            extrude(b, bogen(0, .5, -.5, .85, .18), .031, .036, "schirm", M, 0)
            b.rbox((0, -.04, 0), (.03, .02, 1.0), "lack_weiss", .003, 1, M)
    M = T @ at(0, 0, 0, HALF * .2) @ at(0, -3.04, 0)
    b.rbox((0, .02, 1.05), (1.1, .16, 2.2), "stein_hell", .02, 1, M), b.rbox((0, -.05, 1.02), (.86, .08, 2.04), "bahn_gruen", .01, 1, M)
    H.wand(x - 2.9, y - 2.9, z, x + 2.9, y + 2.9, z + 9.7)


# ---- Zaun, Kleinkram ---------------------------------------------------------------------------------------------------------------------------
def zaunfeld():
    q = Netz()
    q.rbox((0, 0, .9), (.06, .06, 2.0), "mast_zink", .006, 1)
    q.tube([(0, 0, 1.9), (0, .18, 2.15)], .02, "mast_zink", 6)
    for z in (.10, 1.85):
        q.tube([(0, 0, z), (3.0, 0, z)], .018, "mast_zink", 6, False)
    q.raw([(0, .01, .05), (3, .01, .05), (3, .01, 1.85), (0, .01, 1.85)], [(0, -1, 0)] * 4, [(0, 0), (3, 0), (3, 1.8), (0, 1.8)], [(0, 1, 2), (0, 2, 3)], "maschendraht")
    return q


def fass(H, x, y, z, k):
    m = ("fach_blau", "werk_rot", "bahn_gruen")[k % 3]
    def netz():
        q = Netz().revolve([(.0005, .015), (.27, .015), None, (.285, 0), (.292, .012), (.285, .03), (.283, .28), (.296, .295), (.283, .31), (.283, .57), (.296, .585), (.283, .60), (.285, .85), (.292, .868), (.285, .88), (.272, .876), None, (.27, .862), (.0005, .862)], m, 32, "z")
        zylinder(q, (.17, 0, .86), (.17, 0, .882), .032, "zug_schraube", 12), zylinder(q, (-.19, .02, .86), (-.19, .02, .876), .018, "zug_schraube", 10)
        return q
    H.viel(f"fass_{k % 3}", netz, at(x, y, z, k * 1.7))
    H.wand(x - .28, y - .28, z, x + .28, y + .28, z + .88)


def schaltschrank():
    q = Netz().rbox((0, 0, .12), (1.0, .5, .3), "sichtbeton", .02, 1)
    q.rbox((0, 0, .85), (.9, .40, 1.25), "zug_dg_hell", .02, 1), q.rbox((0, 0, 1.51), (.98, .48, .06), "zug_dg_hell", .02, 1)
    for e in (-1, 1):
        q.rbox((e * .22, -.205, .85), (.42, .012, 1.16), "zug_dg_hell", .004, 1), q.rbox((e * .06, -.22, .9), (.02, .02, .16), "zug_schwarz", .004, 1)
    extrude(q, [(.12, 1.10), (.32, 1.10), (.22, 1.27)], 0, .004, "schild_gelb_matt", at(0, -.213, 0), 0)
    return q


def kleinkram(H):
    r = np.random.default_rng(8)
    z = ERDE
    for x, y, n in ((-84, 82.6, 5), (92, 84.5, 7), (112.5, 84.4, 4)):      # Stapel alter Schwellen
        for k in range(n):
            for j in range(4):
                H.viel("schwellenstapel", lambda: Netz().rbox((0, 0, 0), (2.6, .26, .16), "schwelle_holz", .012, 1), at(x + (0 if k % 2 else (j - 1.5) * .62), y + ((j - 1.5) * .62 if k % 2 else 0), z + .08 + k * .16, HALF * (0 if k % 2 else 1) + r.uniform(-.02, .02)))
        H.wand(x - 1.2, y - 1.2, z, x + 1.2, y + 1.2, z + n * .16)
    def schienenstapel():
        q = Netz()
        for k in range(3):
            for j in range(6 - k):
                balken(q, (-6, (j - (5 - k) / 2) * .19, .20 + k * .19), (6, (j - (5 - k) / 2) * .19, .20 + k * .19), .14, .17, "zug_dg_rost", (0, 0, 1), "I", .03)
        for x in (-4.5, 0, 4.5):
            q.rbox((x, 0, .05), (.2, 1.6, .12), "schwelle_holz", .01, 1)
        return q
    for x, y in ((74.5, 84.3), (100.5, 88.0)):
        H.viel("schienenstapel", schienenstapel, at(x, y, z))
        H.wand(x - 6, y - .7, z, x + 6, y + .7, z + .7)
    for x, y, rz in ((-80, 71.9, 0), (84, 71.9, 0), (-110, 60.0, .1), (160, 40.0, 0), (-150, 40.0, 0)):
        H.viel("schaltschrank", schaltschrank, at(x, y, z, rz))
        H.wand(x - .5, y - .3, z, x + .5, y + .3, z + 1.5)
    H.ding("metal_trash_can", 91, 86.4, z, 20), fass(H, 111.6, 92.6, z, 1), fass(H, 110.9, 93.2, z, 2)


if __name__ == "__main__":
    H = Bau("bahnhof_gelaende")
    for n, f in (("schwelle", schwelle), ("holzschwelle", holzschwelle), ("weichenantrieb", weichenantrieb), ("prellbock", prellbock), ("mast", mast), ("haengesaeule", haengesaeule), ("querjoch", querjoch), ("signal", signalmast),
                 ("optik", optik), ("sperrsignal", sperrsignal), ("kabelschacht", kabelschacht), ("kmtafel", kmtafel), ("tunnellampe", tunnellampe), ("zaunfeld", zaunfeld), ("stufe", step_mesh)):
        H.B.put("muster_" + n, f(), at(0, 0, -60), local=True)
        H.muster[n] = []
    portal(H, "portal_o", 1), portal(H, "portal_w", -1)
    containerplatz(H), lokschuppen(H), stellwerk(H), bekohlung(H), kleinkram(H)
    H.fertig(sys.argv[1], "bahnhof_gelaende")
