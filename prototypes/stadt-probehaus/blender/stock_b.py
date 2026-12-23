"""Weinhandlung, Friseur und Gemüseladen, Obergeschosse: Weinhändler, Notariat, Baustelle, Schneiderei, junge Familie, Großfamilie, Modellbauer.

Eigene Möbel dieser Gruppe stehen oben (Rückseite y = 0, Front -y, Ursprung am Boden), die Grundrisse unten.
"""
from mathutils import Vector, noise

import kita as ki
from stockmoebel import *  # noqa: F401,F403
from stockmoebel import _hebel
from stockwerke import T, Y1

t = .14
drehen = lambda a, ax="Z": Matrix.Rotation(a, 4, ax)
ort = Matrix.Translation


# ---- Hilfen --------------------------------------------------------------------------------------------------
def netz(fn):
    """Baut einen MeshBuilder aus fn(b)."""
    b = MeshBuilder()
    fn(b)
    return b


def fest(o, name, fn, x=0, y=0, z=0, rot=0.0, fase=.002, solid=True):
    o.fix(piece(name, lambda: netz(fn), fase), x, y, z, rot, solid)


def teil(o, name, fn, x, y, z, how, fase=.002, rot=0.0):
    return o.move(piece(name, lambda: netz(fn), fase), x, y, z, how, rot)


def ding(o, name, fn, x=0, y=0, z=0, rot=0.0, masse=.3, fase=0):
    """Greifbarer Gegenstand aus eigenem Netz."""
    return lose(o, piece(name, lambda: netz(fn), fase), x, y, z + .001, rot, masse)


def dose(b, prof, x, y, m, n=20, z=0.0):
    b.lathe([(r, q + z) for r, q in prof], x, y, m, n)


def quer(b, prof, M, m, n=20):
    """Drehkörper mit beliebiger Lage."""
    q = MeshBuilder()
    q.lathe(prof, 0, 0, m, n)
    b.add(q, M)


def einzeln(o, name, fn, x=0, y=0, z=0, rot=0.0, fase=0):
    """Eigenes Objekt (nicht im Sammelnetz), damit geraet("leuchten", netz=name) es findet."""
    o.H.put(piece(name, lambda: netz(fn), fase), *o.at(x, y, z), o.rot + rot)


def licht(o, kennung, schalter, x, y, z, lx, ly, lz, energie=.7, reichweite=4.0, schirm=None, aus="opalglas_aus"):
    """Eigenes Licht bei (lx, ly, lz), geschaltet über das Bauteil schalter bei (x, y, z); schirm = Netzname, der beim Ausschalten aus wird."""
    n = o.move(piece(f"lichtschalter_{kennung}", schalter, 0), x, y, z, ("kipp", 12))
    o.H.lamps.append(["", *[round(v, 3) for v in o.at(lx, ly, lz)], energie, reichweite, 0, kennung])
    if schirm:
        o.geraet("leuchten", n, netz=schirm, mat=aus)


def _knopf(m="messing"):
    b = MeshBuilder()
    b.lathe([(.002, -.018), (.010, -.016), (.012, 0), (.008, .012), (.002, .014)], 0, 0, m, 14)
    b.tube([(0, 0, .012), (0, 0, .10)], .0012, m, 5)
    return b


def stehlampe(o, kennung, x=0, y=0, hh=1.62, schirm="opalglas", fuss="messing", energie=.8, z=0.0):
    """Stehlampe mit Stoffschirm und Zugkette."""
    def f(b):
        b.lathe([(.145, 0), (.148, .008), (.140, .022), (.05, .034), (.022, .05), (.014, .09), (.012, .55), (.020, .565), (.012, .58), (.011, hh - .28), (.018, hh - .27), (.006, hh - .25), (.006, hh - .10)], 0, 0, fuss, 28)
        for a in (0, 1, 2):
            q = a * TAU / 3
            b.tube([(0, 0, hh - .03), (.155 * math.cos(q), .155 * math.sin(q), hh - .012)], .0022, fuss, 5)
        b.tube([(0, 0, hh - .11), (0, 0, hh - .02)], .004, fuss, 6)
    fest(o, f"stehlampe_{hh}_{fuss}", f, x, y, z, fase=0)
    def s(b):
        n = 40
        for r0, z0, r1, z1, q in ((.215, hh - .30, .155, hh, 1), (.212, hh - .30, .152, hh, -1)):
            for i in range(n):
                a, c = TAU * i / n, TAU * (i + 1) / n
                b.face([(r0 * math.cos(a), r0 * math.sin(a), z0), (r0 * math.cos(c), r0 * math.sin(c), z0), (r1 * math.cos(c), r1 * math.sin(c), z1), (r1 * math.cos(a), r1 * math.sin(a), z1)][::q], schirm, True, True)
    name = f"lampenschirm_{kennung}"
    einzeln(o, name, s, x, y, z)
    licht(o, kennung, _knopf, x + .10, y, z + hh - .36, x, y, z + hh - .16, energie, 4.5, name)


def tischlampe(o, kennung, x=0, y=0, z=0, art="bank", rot=0.0, energie=.55):
    """Schreibtischleuchte mit grünem Glasschirm (bank) oder kleine Stofflampe (stoff)."""
    q = o.neu(x, y, z, rot)
    name = f"lampenschirm_{kennung}"
    if art == "bank":
        def f(b):
            b.lathe([(.085, 0), (.088, .006), (.080, .018), (.03, .026), (.012, .04), (.010, .16), (.016, .17), (.009, .18), (.009, .27)], 0, .04, "messing", 28)
            b.tube([(0, .04, .27), (0, .02, .315), (0, -.02, .335), (0, -.03, .32)], .007, "messing", 10)
            for s in (-1, 1):
                b.tube([(0, .0, .325), (s * .05, 0, .335)], .004, "messing", 6)
            def schale(u, v):
                a = -.2 + 1.9 * v
                return (u - .5) * .27, -.02 - .075 * math.cos(a) + .02, .265 + .075 * math.sin(a)
            ki.slab(b, schale, 10, 10, .004, "gusseisen", "messing")
        fest(q, "bankerlampe", f, fase=0, solid=False)
        einzeln(q, name, lambda b: b.tube([(-.10, -.012, .285), (.10, -.012, .285)], .013, "opalglas", 10))
        licht(q, kennung, _knopf, .07, -.03, .20, 0, -.03, .24, energie, 2.6, name)
    else:
        def f(b):
            b.lathe([(.06, 0), (.062, .006), (.045, .018), (.02, .03), (.036, .07), (.044, .11), (.030, .15), (.010, .17), (.006, .18), (.006, .24)], 0, 0, "porzellan", 24)
        fest(q, "stofflampe", f, fase=0, solid=False)
        def s(b):
            for k in range(28):
                a, c = TAU * k / 28, TAU * (k + 1) / 28
                b.face([(.105 * math.cos(a), .105 * math.sin(a), .19), (.105 * math.cos(c), .105 * math.sin(c), .19), (.065 * math.cos(c), .065 * math.sin(c), .33), (.065 * math.cos(a), .065 * math.sin(a), .33)], "opalglas", True, True)
        einzeln(q, name, s)
        licht(q, kennung, _knopf, .05, -.03, .16, 0, 0, .26, energie, 2.6, name)


def karaffe(b, x=0, y=0, z=0, voll=.09):
    b.lathe([(.048, z), (.062, z + .008), (.075, z + .05), (.070, z + .09), (.030, z + .15), (.018, z + .19), (.017, z + .23), (.028, z + .255), (.026, z + .255), (.015, z + .23), (.016, z + .19), (.027, z + .15), (.066, z + .09), (.071, z + .05), (.058, z + .012), (.002, z + .012)], x, y, "glas", 24)
    b.lathe([(.002, z + .013), (.057, z + .014), (.069, z + .05), (.0655, z + voll), (.001, z + voll + .0005)], x, y, "lack_wein", 24)


def weinglas(wein="lack_wein", voll=True):
    def f(b):
        b.lathe([(.034, 0), (.034, .002), (.008, .007), (.0035, .016), (.0035, .085), (.012, .092), (.033, .112), (.040, .138), (.038, .170), (.032, .205), (.0308, .205), (.0366, .170), (.0386, .138), (.0315, .114), (.002, .096)], 0, 0, "glas", 22)
        if voll:
            b.lathe([(.002, .0975), (.0308, .1150), (.0378, .136), (.0375, .142), (.0005, .1422)], 0, 0, wein, 22)
    return f


def flasche(b, M, sorte=0, n=12):
    """Bordeauxflasche entlang z, Ursprung Boden. sorte wählt Glas, Kapsel und Etikett."""
    g, k = (("lack_laden", "lack_wein"), ("gusseisen", "schriftgold"), ("tonne_braun", "lack_schwarz"), ("lack_laden", "schriftgold"))[sorte % 4]
    q = MeshBuilder()
    q.lathe([(.030, 0), (.037, .004), (.0375, .190), (.030, .215), (.016, .240)], 0, 0, g, n)
    q.lathe([(.0165, .238), (.0150, .275), (.0165, .292), (.0165, .300), (.002, .301)], 0, 0, k, n)
    b.add(q, M)


# ---- Weinhändler ---------------------------------------------------------------------------------------------
def weinregal(seed=1, w=1.02, m="eiche_dunkel"):
    """Rautenregal: 2 x 3 Fächer mit liegenden Flaschen, darüber zwei Borde für stehende Flaschen und Gläser."""
    b, r = MeshBuilder(), random.Random(seed)
    d, a, tt = .32, .47, .022
    for x in (0, a + tt, 2 * (a + tt)):
        b.box(x, -d, 0, x + tt, 0, 2.32, m)
    W = 2 * (a + tt) + tt
    for k in range(4):
        b.box(tt, -d + .004, .10 + k * (a + tt), W - tt, 0, .10 + k * (a + tt) + tt, m)
    b.box(tt, -d + .02, 0, W - tt, -d + .04, .10, m)
    b.box(tt, -.012, .10, W - tt, 0, 2.32, m)
    b.box(tt, -d + .004, 1.94, W - tt, -.012, 1.96, m)
    b.box(-.01, -d - .012, 2.32, W + .01, 0, 2.35, m)
    b.sweep([(W + .01, 0), (W + .01, -d - .012), (-.01, -d - .012), (-.01, 0)], [(0, 2.35), (-.015, 2.35), (-.05, 2.41), (-.05, 2.43), (0, 2.43)], plan(), m)
    b.box(-.01, -d - .012, 2.41, W + .01, 0, 2.43, m)
    q = .0385
    for i in range(2):
        for k in range(3):
            cx, cz = tt + i * (a + tt) + a / 2, .10 + tt + k * (a + tt) + a / 2
            for s in (-1, 1):
                c = MeshBuilder()
                L = a * math.sqrt(2) / 2 - .008
                c.box(-L, -d + .008, -.007, L, -.014, .007, m)
                b.add(c, ort((cx, 0, cz)) @ drehen(s * math.pi / 4, "Y"))
            for p in range(-4, 4):
                for v in range(-4, 4):
                    P, V = (2 * p + 1) * (q + .0015) + math.copysign(.007, p + .5), (2 * v + 1) * (q + .0015) + math.copysign(.007, v + .5)
                    x, z = (P - V) / math.sqrt(2), (P + V) / math.sqrt(2)
                    if z < 0 and abs(x) < -z:                                # unteres Fach: Flaschen liegen auf dem Boden
                        z -= .010
                    if abs(x) > a / 2 - q or abs(z) > a / 2 - q or r.random() < .16 + (.25 if z > 0 and abs(x) < z and z > .12 else 0):
                        continue
                    flasche(b, ort((cx + x, -.020, cz + z)) @ drehen(HALF, "X"), r.choice((0, 0, 1, 2, 3)), 10)
    return b


def kamin(tapete, hoehe, w=1.62, d=.30, stein="marmor"):
    """Kaminvorbau mit Marmoreinfassung. Ursprung Mitte an der Wand."""
    b = MeshBuilder()
    X, o = w / 2, rect(-.36, .08, .36, .74)
    b.prism(rect(-X, 0, X, hoehe), [o], d, .02, front(), tapete, tapete, "ziegel_dunkel")
    b.box(-.42, -.03, .04, .42, -.012, .80, "ziegel_dunkel")
    b.box(-.37, -d + .002, .07, .37, -.02, .082, "ziegel_dunkel")
    P = [(X, 0), (X, -d), (-X, -d), (-X, 0)]
    b.sweep(P, [(0, 0), (-.022, 0), (-.022, .11), (-.017, .13), (-.008, .142), (0, .145)], plan(), "lack_weiss")
    b.sweep(P, [(0, hoehe - .16), (-.02, hoehe - .16), (-.05, hoehe - .10), (-.12, hoehe - .02), (-.16, hoehe - .02), (-.16, hoehe - .001), (0, hoehe - .001)], plan(), "stuck_innen")
    for s in (-1, 1):                                                        # Pilaster mit Konsole
        c = s * .50
        b.box(c - .11, -d - .07, 0, c + .11, -d, .16, stein)
        b.box(c - .095, -d - .055, .16, c + .095, -d, .92, stein)
        b.sweep(rect(c - .065, .22, c + .065, .74), [(0, 0), (0, .010), (.010, .012), (.020, .002), (.020, 0)], front(-d - .055), stein, closed=True)
        q = ki.fein([(-.055, .76), (-.085, .80), (-.12, .86), (-.125, .92)], 4)
        b.prism([(-d, .74)] + [(-d + y, z) for y, z, _ in q] + [(-d, .92)], [], c - .06, c + .06, side(), stein)
    b.box(-.405, -d - .045, .74, .405, -d, .92, stein)
    b.sweep(rect(-.365, .075, .365, .745), [(0, -.01), (0, .018), (-.03, .018), (-.045, .034), (-.045, -.01)], front(-d), stein, closed=True)
    quer(b, [(.062, 0), (.062, .008), (.048, .014), (.036, .010), (.022, .020), (.001, .024)], ort((0, -d - .045, .83)) @ drehen(HALF, "X"), stein, 32)
    b.box(-.68, -d - .10, .92, .68, 0, .945, stein)
    b.box(-.72, -d - .15, .945, .72, -d + .01, .985, stein)
    b.box(-.70, -d - .42, 0, .70, -d - .07, .028, "marmor_dunkel")           # Herdplatte
    b.box(-.39, -d - .08, 0, .39, -d, .075, stein)
    return b


def feuer(o, kennung, d=.30, an_="leuchtschrift"):
    """Eisenrost mit Scheiten, Glut als eigenes Netz; der Messingknopf daneben löscht und entfacht sie."""
    def rost(b):
        for i in range(7):
            x = -.21 + i * .07
            b.tube([(x, -.05, .16), (x, -.18, .13), (x, -.27, .15), (x, -.285, .24)], .008, "schmiedeeisen", 8)
        for y, z in ((-.10, .146), (-.24, .140)):
            b.tube([(-.25, y, z - .008), (.25, y, z - .008)], .009, "schmiedeeisen", 8)
            for s in (-1, 1):
                b.tube([(s * .23, y, z), (s * .23, y, .08)], .010, "schmiedeeisen", 8)
        for s in (-1, 1):
            b.lathe([(.022, .08), (.012, .12), (.012, .26), (.026, .28), (.030, .305), (.022, .33), (.004, .342)], s * .27, -.27, "messing", 18)
        r = random.Random(4)
        for x, y, z, a, l, q in ((0, -.10, .20, .06, .40, .045), (.02, -.19, .205, -.10, .42, .042), (-.02, -.145, .275, .20, .36, .040), (.05, -.20, .30, -.35, .28, .030)):
            c = MeshBuilder()
            ringe = [[(l * (u - .5), (q + .005 * noise.noise(Vector((u * 5, k, x * 30)))) * math.cos(TAU * k / 11), (q + .006 * noise.noise(Vector((u * 5, k, 3 + x * 30)))) * math.sin(TAU * k / 11)) for k in range(11)] for u in (0, .2, .5, .8, 1)]
            loft(c, ringe, "bretter")
            b.add(c, ort((x, y, z)) @ drehen(a))
    fest(o, "kaminrost", rost, 0, 0, 0, fase=0, solid=False)
    def glut(b):
        r = random.Random(2)
        for i in range(46):
            x, y = r.uniform(-.19, .19), r.uniform(-.24, -.06)
            ki.ball(b, x, y, .158 + r.uniform(0, .02), r.uniform(.012, .026), r.uniform(.012, .022), r.uniform(.008, .016), an_, 8, .6, i)
        for i in range(9):                                                   # Flammenzungen zwischen den Scheiten
            x, y, hh = -.15 + i * .038, -.15 + .04 * math.sin(i * 2.4), r.uniform(.07, .17)
            p = [(x + .012 * math.sin(3 * v + i), y, .21 + hh * v) for v in (0, .3, .6, .85, 1)]
            loft(b, [[(c[0] + q * math.cos(TAU * k / 8), c[1] + q * .7 * math.sin(TAU * k / 8), c[2]) for k in range(8)] for c, q in zip(p, (.012, .017, .011, .005, .0006))], an_)
    name = f"glut_{kennung}"
    einzeln(o, name, glut)
    licht(o, kennung, lambda: _knopf(), .62, -d - .02, .60, 0, -d - .20, .46, .45, 3.4, name, "gummi")


def lehnenhocker(o, x=0, y=0, z=0):
    """Runder Klavierhocker mit Polster, dreht sich."""
    def f(b):
        for i in range(3):
            a = i * TAU / 3 + .4
            b.tube(ki.fein([(0, 0, .24), (.07 * math.cos(a), .07 * math.sin(a), .16), (.17 * math.cos(a), .17 * math.sin(a), .05), (.20 * math.cos(a), .20 * math.sin(a), .012)], 4), .017, "eiche_dunkel", 10)
        b.lathe([(.03, .16), (.036, .20), (.026, .26), (.034, .30), (.018, .33), (.016, .44)], 0, 0, "eiche_dunkel", 20)
    fest(o, "klavierhocker_fuss", f, x, y, z, fase=0)
    def s(b):
        b.lathe([(.155, 0), (.165, .008), (.165, .024), (.158, .030)], 0, 0, "eiche_dunkel", 32)
        b.lathe([(.158, .030), (.166, .045), (.160, .064), (.12, .078), (.05, .082), (.001, .080)], 0, 0, "samt_rot", 32)
        for i in range(24):
            ki.ball(b, .163 * math.cos(TAU * i / 24), .163 * math.sin(TAU * i / 24), .030, .004, .004, .004, "messing", 6)
    teil(o, "klavierhocker_sitz", s, x, y, z + .44, ("dreh", 170), 0)


def klavier(o, m="lack_schwarz"):
    """Klavier; die Klappe öffnen spielt ein Stück."""
    mo.set_piano(o.H, *o.at(0, 0, 0), o.rot, m)
    n = f"kipp_m100_{o.H.n}_klavierklappe"
    o.geraet("klang", n, 0, -.3, 1.0, datei="klavier")


def gedeck(b, x, y, rot=0.0, teller=True):
    """Teller, Serviette, Messer und Gabel; Gast sitzt bei -y."""
    q = MeshBuilder()
    if teller:
        q.lathe([(.070, 0), (.075, .004), (.100, .008), (.134, .017), (.136, .019), (.133, .020), (.098, .0115), (.070, .008), (.001, .008)], 0, .01, "porzellan", 36)
        q.tube([(.1275 * math.cos(TAU * i / 40), .01 + .1275 * math.sin(TAU * i / 40), .0185) for i in range(41)], .0013, "schriftgold", 4)
        for i, (u, w) in enumerate(((.075, .010), (.055, .013), (.034, .016))):
            q.box(-w * 2.4, -.055, .0085 + i * .003, w * 2.4, .075, .0115 + i * .003, "stoff_weiss")
    q.box(.158, -.10, 0, .170, -.01, .004, "edelstahl")
    q.prism([(.156, -.01), (.172, -.01), (.176, .06), (.168, .115), (.158, .10)], [], .001, .003, plan(), "edelstahl")
    q.box(-.172, -.10, 0, -.162, .035, .003, "edelstahl")
    q.box(-.179, .035, 0, -.155, .050, .003, "edelstahl")
    for i in range(4):
        q.box(-.179 + i * .0072, .050, 0, -.1766 + i * .0072 + .002, .098, .003, "edelstahl")
    b.add(q, ort((x, y, .0005)) @ drehen(rot))


def sektkuehler(b):
    b.lathe([(.070, 0), (.074, .006), (.088, .17), (.094, .19), (.098, .196), (.095, .200), (.086, .19), (.072, .012), (.001, .011)], 0, 0, "edelstahl", 32)
    for s in (-1, 1):
        b.tube([(s * .088, -.022, .155), (s * .115, -.020, .165), (s * .115, .020, .165), (s * .088, .022, .155)], .005, "messing", 8)
    r = random.Random(1)
    for i in range(22):
        q = MeshBuilder()
        q.box(-.013, -.013, -.013, .013, .013, .013, "milchglas")
        a, c = r.uniform(0, TAU), r.uniform(.0, .062)
        b.add(q, ort((c * math.cos(a), c * math.sin(a), .165 + r.uniform(-.01, .012))) @ drehen(a) @ drehen(r.uniform(0, 1.5), "X"))
    flasche(b, ort((.012, 0, .035)) @ drehen(.16, "Y"), 3, 16)


def wein2(E):
    """2. OG: Etage des Weinhändlers. Speisesaal zum Verkosten mit Kamin, Weinregalen und Klavier."""
    E.H.n = 1000 * E.k                                                       # eindeutige Objektnamen über alle Etagen
    U, K0, K1, B = E.U, E.K0, E.K1, E.hof
    E.huelle(kammer=E.tuer(4.4, "+", "+", "glas"))
    E.wand("y", 5.20, 0, U, E.tuer(U - 1.25, "+", "-", "glas"))
    E.wand("y", 7.30, 0, U, E.tuer(B - .75, "+", "+"), E.tuer(U - 1.05, "+", "-"))
    E.wand("u", B - .02, 7.44, Y1)
    # Speisesaal
    R = E.raum("speisesaal", 0, T, U, 5.20, "tapete_damast_rot", "parkett", stuck=.18, paneel=.95, paneelfarbe="lack_creme", stoff="leinen_senf", gardine=True)
    R.lampe("Chandelier_03", 2.72, 2.8, 1.6, 7.5, .95)
    o = R.an("B", 2.8)
    hh = E.hoehe - .006
    o.fix(piece("kamin_wein2", lambda: kamin("tapete_damast_rot", hh), .002))
    feuer(o, "wein2feuer")
    o.fix(piece("kaminspiegel", lambda: la.mirror_glass(.86, 1.15, "schriftgold"), .002), 0, -.30, 1.24, solid=False)
    o.p("mantel_clock_01", 0, -.385, .986)
    for s in (-1, 1):
        o.p("brass_candleholders", s * .48, -.36, .986, s * 14, only=["holder_02"], mass=1.5, scale=.62)
        o.neu(s * 1.34 - .507).fix(piece(f"weinregal_{s}", lambda: weinregal(3 + s), .0015))
        for z, st in ((1.602, ("bordeaux", "burgundy", "alsace")), (1.962, ("champagne", "bordeaux", "burgundy"))):
            for i in range(7):
                if (i * 5 + s + int(z * 10)) % 7:
                    o.p("wine_bottles_01", s * 1.34 - .40 + i * .135, -.16, z - .024 + .024, i * 50, only=[st[(i + s) % 3]], solid=False)
    # Tafel
    R.teppich(1.15, 1.45, 4.75, 4.15, "teppich")
    o = R.frei(2.85, 2.8, "S", .012)
    tisch(o, 2.7, 1.05, .76, "eiche_dunkel", "eiche_dunkel")
    def laeufer(b):
        b.box(-1.36, -.17, .7605, 1.36, .17, .7625, "leinen_natur")
        for s in (-1, 1):
            b.box(min(s * 1.352, s * 1.356), -.17, .60, max(s * 1.352, s * 1.356), .17, .7615, "leinen_natur")
    fest(o, "tischlaeufer", laeufer, fase=.0008, solid=False)
    def decken(b):
        for i in range(3):
            for s in (-1, 1):
                gedeck(b, -.86 + i * .86, s * -.37, 0 if s > 0 else math.pi)
        gedeck(b, 1.16, 0, HALF)
    fest(o, "gedecke_wein", decken, z=.763, fase=0, solid=False)
    for i in range(3):
        for s in (-1, 1):
            o.p("dining_chair_02", -.86 + i * .86, s * -.74, 0, (180 if s > 0 else 0) + (i * 7 - 6), mass=6.0)
            ding(o, f"weinglas_{(i + s) % 2}", weinglas(voll=(i + s) % 2 == 0), -.86 + i * .86 + s * .15, s * -.20, .763, masse=.15)
    o.p("dining_chair_02", 1.70, 0, 0, 90, mass=6.0)
    ding(o, "karaffe", lambda b: karaffe(b), -.38, .02, .763, masse=.8)
    ding(o, "sektkuehler", sektkuehler, .43, .02, .763, masse=2.0)
    o.p("brass_candleholders", 0, 0, .763, 20, only=["holder_01"], mass=2.0, scale=.72)
    o.p("wooden_cutting_board", .90, .02, .763, 8, mass=.6)
    o.p("CheeseBox_01", -.72, .03, .763, 15, mass=.4, scale=.8)
    ding(o, "baguette_wein", lambda b: b.add(la.loaf(.40, .075, .06, 1, 5)), .90, .02, .803, .2, .25)
    # Seitenteile des Saals
    o = R.an("N", 2.85)
    o.p("vintage_cabinet_01", 0, -.345)
    o.p("brass_goblets", -.55, -.50, .905, 10, only=["01"], solid=False)
    o.p("brass_goblets", -.40, -.46, .905, 60, only=["03"], solid=False)
    fest(o, "karaffe", lambda b: karaffe(b), .52, -.48, .905, fase=0, solid=False)
    R.bild("N", .98, 1.72, "gemaelde_4", .82, .62)
    R.an("N", .78).p("wine_barrel_01", 0, -.42, scale=.92)
    R.an("N", .78).p("wine_bottles_01", .10, -.38, .802, 0, only=["burgundy"], mass=1.3)
    ding(R.an("N", .78), "weinglas_0", weinglas(), -.12, -.46, .802, masse=.15)
    o = R.an("F", 2.45)
    klavier(o)
    lehnenhocker(o, 0, -.86)
    o.p("marble_bust_01", .52, -.17, 1.252, -10, mass=6.0, scale=.62)
    o.p("antique_ceramic_vase_01", -.52, -.18, 1.252, mass=2.0, scale=.72)
    o.p("fancy_picture_frame_02", 0, 0, 2.02, mode="wall", scale=1.05)
    R.an("S", 4.68).p("ArmChair_01", 0, -.52, 0, 24)
    R.an("S", 2.26).p("potted_plant_01", 0, -.36, 0, 60, scale=.95)
    # Diele
    R = E.raum("diele", 0, 5.34, U, 7.30, "tapete_damast_gold", "parkett", stuck=.14, paneel=.95, paneelfarbe="lack_wein")
    R.lampe("lantern_chandelier_01", U - 1.6, None, 1.1, 5.5, .8)
    R.lampe("lantern_chandelier_01", 1.5, None, 1.1, 5.5, .8)
    R.teppich(.9, 5.88, 4.9, 6.78, "teppich_rot")
    R.an("S", 3.0).p("chinese_commode", 0, -.26, scale=.42)
    R.an("S", 3.0).p("horse_head", -.55, -.26, .85, 14, mass=4.0, scale=.85)
    tischlampe(R.an("S", 3.0), "wein2kommode", .55, -.24, .85, "stoff")
    R.an("S", 3.0).p("ornate_mirror_01", 0, 0, 1.72, mode="wall", scale=1.25)
    R.an("B", 6.32).p("vintage_grandfather_clock_01", 0, -.27, scale=.92, an="klang:gong")
    R.an("S", 1.0).p("wooden_crate_01", 0, -.24, 0, 180, mass=6.0, scale=.95)
    R.an("S", 1.0).p("wooden_crate_01", .04, -.24, .336, 176, mass=6.0, scale=.95)
    garderobe(R.an("N", 1.75), 1.0, 3, 1)
    schuhe(R.an("N", 1.75), "leder", -.15, -.2)
    schuhe(R.an("N", 1.75), "tonne_schwarz", .18, -.2)
    R.bild("N", 4.52, 1.68, "gemaelde_1", .70, .52)
    # Schlafzimmer
    R = E.raum("schlafen", 0, 7.44, B - .02, Y1, "tapete_ranken", "parkett", stuck=.14, stoff="leinen_natur", gardine=True)
    R.lampe("Chandelier_01", tief=.75, energie=1.3)
    o = R.an("B", 9.75)
    o.p("GothicBed_01", 0, -1.03, 0)
    for s in (-1, 1):
        o.p("ClassicNightstand_01", s * 1.10, -.24, scale=.86)
        tischlampe(o, f"wein2nacht{s + 1}", s * 1.10, -.22, .602, "stoff", energie=.45)
    R.teppich(.8, 8.55, 3.2, 10.95, "teppich_rot")
    schrank(R.an("F", 10.15))
    o = R.an("S", 1.25)
    o.p("ClassicConsole_01", 0, -.30, scale=.9)
    o.p("ornate_mirror_01", 0, 0, 1.48, mode="wall", scale=1.15)
    o.p("brass_vase_03", -.48, -.26, .856, mass=.4)
    ding(o, "schmuckdose", lambda b: (b.lathe([(.055, 0), (.058, .004), (.058, .035), (.061, .037), (.061, .043), (.04, .056), (.008, .062), (.010, .072), (.001, .078)], 0, 0, "messing", 28)), .40, -.28, .856, masse=.4)
    R.an("S", 1.25).p("GreenChair_01", 0, -.92, 0, 180, mass=8.0)
    R.bild("B", 9.75, 2.05, "gemaelde_5", .90, .68)
    # Bad
    R = E.raum("bad", B + .12, 7.44, U, Y1, "wand_innen", "marmor_dunkel", kachel=("fliesen_gruen", 1.45), stuck=.08, vorhang="rollo", stoff="leinen_natur", heizung=False)
    R.lampe(energie=1.0, reichweite=4.5)
    wanne(R.an("N", (B + .12 + U) / 2 - .06))
    waschbecken(R.an("F", 9.55))
    wc(R.an("F", 8.65))
    handtuch(R.an("B", 9.3), "stoff_rot")
    R.an("B", 10.35).p("painted_wooden_stool", 0, -.26, mass=3.0, scale=.9)
    ding(R.an("B", 10.35), "seife", lambda b: (b.lathe([(.05, 0), (.062, .012), (.058, .014), (.045, .004), (.001, .004)], 0, 0, "porzellan", 24), loft(b, [ellipse_ring(0, 0, .032 * k, .021 * k, z, 2.6, 24) for k, z in ((.8, .005), (1, .009), (1, .018), (.8, .023))], "papier_salbei")), 0, -.24, .525, .4, .2)
    # Küche
    R = E.raum("kueche", K0, T, K1, 5.86, "wand_kueche", "boden_schach", vorhang="gardine", stoff="leinen_senf", stuck=.12)
    R.lampe(u=K0 + 1.2, y=1.8)
    R.lampe(u=K0 + 1.35, y=4.2)
    kueche(R.an("F", 4.40), "lack_wein", "marmor", "fliesen", "porzellan", "l")
    o = R.an("B", 1.95, .40)
    tisch(o.neu(0, 0, 0, HALF), .74, 1.05, .75, "marmor", "eiche_dunkel")
    for x, d in ((-.76, 90), (.76, -90)):
        o.p("painted_wooden_chair_02", x, .02, 0, d, mass=4.0, scale=.88)
    o.p("metal_jug", -.18, .20, .752, 20, mass=1.2, scale=.8)
    o.p("wooden_bowl_01", .12, .04, .752, 0, mass=.5)
    o.p("lemon", .10, .02, .775, 40, solid=False, scale=.9)
    o.p("food_pomegranate_01", .17, .07, .775, 0, solid=False, scale=.8)
    R.an("N", K0 + .68).p("painted_wooden_cabinet", 0, -.33, 0)
    R.an("N", K0 + .68).p("brass_pan_01", -.25, -.30, 1.182, 20, mass=.6)
    R.an("N", K0 + .68).p("ceramic_vase_04", .32, -.30, 1.182, 0, mass=.8, scale=.8)
    R.an("B", 2.75).p("wall_clock", 0, 0, 1.95, mode="wall")
    R.bild("B", 1.55, 1.65, "gemaelde_3", .55, .42)
    for i in range(3):
        R.an("S", 8.33).p("potted_plant_04", -.36 + i * .36, .07, .797, i * 70, solid=False, scale=.72)


# ---- Notariat --------------------------------------------------------------------------------------------------
def buchreihe(l, seed=1, mats=("lack_wein", "leder", "k_salbei_dunkel", "lack_blau", "lack_schwarz"), hh=.25, serie=True, luecke=.06):
    """Reihe stehender Bände mit runden Rücken, Bünden und Goldprägung; Rücken nach -y, Tiefe 18 cm."""
    b, r, x = MeshBuilder(), random.Random(seed), 0.0
    m, w, zz = mats[0], .03, hh
    rest = 0
    while x < l - .05:
        if rest <= 0 or not serie:
            m, w, zz, rest = r.choice(mats), r.uniform(.022, .048), hh * r.uniform(.78, 1), r.randint(3, 9)
            if r.random() < luecke:
                x += r.uniform(.04, .12)
        d = .165
        if x + w > l:
            break
        q = [(x, -.012), (x, -d), (x + w * .25, -d - .007), (x + w * .75, -d - .007), (x + w, -d), (x + w, -.012)]
        b.prism(q, [], 0, zz, plan(), m)
        Q = lambda x0, x1, z0, z1, m_, y=-d - .0082: b.face([(x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1)], m_, False, True)
        b.face([(x + .002, -d + .004, zz + .0004), (x + w - .002, -d + .004, zz + .0004), (x + w - .002, -.014, zz + .0004), (x + .002, -.014, zz + .0004)], "papier", False, True)
        for u in (.12, .20, .80, .88):
            Q(x + w * .25, x + w * .75, zz * u, zz * u + .003, "schriftgold")
        if serie:
            Q(x + w * .25, x + w * .75, zz * .60, zz * .72, ("lack_rot", "lack_schwarz", "papier")[len(m) % 3])
        x += w + .0012
        rest -= 1
    return b


def gesetze(o, w=2.0, hh=2.3, n=7, m="eiche_dunkel", seed=1, base=.12, tief=.28, serie=True):
    """Bibliotheksschrank mit gebundenen Bänden als eigenes Netz."""
    q = o.neu(-w / 2)
    q.fix(piece(f"wandregal_{w}_{hh}_{tief}_{m}_{n}_{base}", lambda: la.wall_shelf(w, hh, tief, m, n, base), .002))
    f = max(1, round(w / 1.05))
    p = (w - .028) / f
    hoch = min(.29, (hh - base) / n - .045)
    for i, z in enumerate(la.levels(hh, n, base)):
        for k in range(f):
            s = (seed + i * 2 + k * 3) % 7
            q.fix(piece(f"buchreihe_{p:.2f}_{hoch:.2f}_{s}_{serie}", lambda: buchreihe(p - .05, s, hh=hoch, serie=serie), 0), k * p + .036, -.03, z + .001, solid=False)


def ordnerreihe(l=.95, seed=1, luecke=.10):
    """Aktenordner mit Rückenschild und Griffloch."""
    b, r, x = MeshBuilder(), random.Random(seed), 0.0
    m = "lack_grau"
    while x < l - .078:
        w = r.choice((.075, .075, .052))
        if r.random() < .22:
            m = r.choice(("lack_grau", "k_nacht", "lack_wein", "k_salbei_dunkel", "lack_schwarz", "k_taube"))
        if r.random() > luecke:
            x1, zt = x + w - .002, .315
            b.box(x, -.285, 0, x1, 0, zt, m)
            Q = lambda a, c, z0, z1, m_, y=-.2854: b.face([(a, y, z0), (c, y, z0), (c, y, z1), (a, y, z1)], m_, False, True)
            b.face([(x + .004, -.279, zt + .0004), (x1 - .004, -.279, zt + .0004), (x1 - .004, -.006, zt + .0004), (x + .004, -.006, zt + .0004)], "papier", False, True)
            Q(x + w * .16, x + w * .82, .13, .275, "papier")
            Q(x + w * .24, x + w * r.uniform(.55, .74), .235, .241, "lack_schwarz", -.2858)
            Q(x + w * .24, x + w * r.uniform(.45, .74), .219, .223, "lack_schwarz", -.2858)
            for q, y, mm in ((.0145, -.2854, "edelstahl"), (.0105, -.2858, "gummi")):
                b.face([(x + w * .49 + q * math.cos(TAU * k / 12), y, .075 + q * math.sin(TAU * k / 12)) for k in range(12)], mm, False, True)
        x += w
    return b


def aktenregal(w=1.9, hh=2.18, d=.36, n=6, seed=0, doppelt=False, rollen=False):
    """Stahlregal mit Ordnern; rollen: fahrbar auf Schienen mit Handrad an der linken Stirnseite. Ursprung links hinten."""
    b, m = MeshBuilder(), "k_nebel"
    z0 = .10 if rollen else .06
    for x in (0, w - .025):
        b.box(x, -d, z0 - .02, x + .025, 0, hh, m)
    b.box(w / 2 - .010, -d + .01, z0, w / 2 + .010, -.012, hh - .02, m)
    p = (hh - z0 - .02) / n
    for i in range(n + 1):
        b.box(.025, -d + .003, z0 + i * p - .018, w - .025, -.003, z0 + i * p, m)
    b.box(.025, -.004, z0, w - .025, 0, hh - .02, m)
    for i in range(n):
        for k in (0, 1):
            b.add(ordnerreihe(w / 2 - .05, seed + i * 2 + k), ort((.030 + k * (w / 2 - .015), -d + .295, z0 + i * p + .0005)))
    if rollen:
        b.box(.02, -d + .02, .035, w - .02, -.02, .08, "lack_grau")
        for x in (.12, w - .12):
            for y in (-d + .06, -.06):
                c = MeshBuilder()
                c.lathe([(.006, -.012), (.032, -.012), (.032, .012), (.006, .012)], 0, 0, "edelstahl", 18)
                b.add(c, ort((x, y, .034)) @ drehen(HALF, "Y"))
        M = ort((0, -d / 2, 1.08)) @ drehen(-HALF, "Y")
        c = MeshBuilder()
        c.lathe([(.025, 0), (.025, .04), (.035, .045), (.030, .06), (.002, .064)], 0, 0, "edelstahl", 20)
        c.tube([(.13 * math.cos(TAU * i / 32), .13 * math.sin(TAU * i / 32), .05) for i in range(33)], .009, "lack_schwarz", 8)
        for i in range(3):
            c.tube([(0, 0, .05), (.13 * math.cos(TAU * i / 3), .13 * math.sin(TAU * i / 3), .05)], .006, "edelstahl", 6)
        c.tube([(.13, 0, .05), (.13, 0, .10)], .010, "lack_schwarz", 8)
        b.add(c, M)
    b.box(-.003, -d / 2 - .07, 1.42, 0, -d / 2 + .07, 1.52, "papier")
    for i in range(3):
        b.box(-.0036, -d / 2 - .055, 1.495 - i * .025, -.003, -d / 2 + .05 - i * .02, 1.500 - i * .025, "lack_schwarz")
    return b


def notartisch(o, l=1.95, w=.95, m="eiche_dunkel"):
    """Schwerer Schreibtisch; Ursprung Mitte, der Notar sitzt bei -y, Schubladen dort."""
    X, Y, s = l / 2, w / 2, .46
    def f(b):
        for q in (-1, 1):
            x0, x1 = sorted((q * (X - .04), q * (X - .04 - s)))
            for y0, y1, xx0, xx1 in ((-Y + .05, Y - .05, x0, x0 + .022), (-Y + .05, Y - .05, x1 - .022, x1), (Y - .072, Y - .05, x0 + .022, x1 - .022)):
                b.box(xx0, y0, .08, xx1, y1, .71, m)
            b.box(x0 + .022, -Y + .05, .08, x1 - .022, Y - .072, .10, m)
            b.box(x0 - .012, -Y + .035, 0, x1 + .012, Y - .035, .085, m)
            b.sweep(rect(x0 + .05, .15, x1 - .05, .65), [(0, -.01), (0, .008), (.012, .016), (.026, .004), (.026, -.01)], lambda u, v, d: (u, Y - .05 + d, v), m, closed=True)
            yy = sorted((q * (X - .04), q * (X - .04) + q * .001))
            b.sweep(rect(-Y + .11, .15, Y - .11, .65), [(0, -.01), (0, .008), (.012, .016), (.026, .004), (.026, -.01)], lambda u, v, d, q=q: (q * (X - .04 + d), u, v), m, closed=True)
        b.box(-X + .5, Y - .10, .28, X - .5, Y - .075, .71, m)
        b.sweep(rect(-X + .56, .33, X - .56, .65), [(0, -.01), (0, .008), (.012, .016), (.026, .004), (.026, -.01)], lambda u, v, d: (u, Y - .075 + d, v), m, closed=True)
        P = [(X - .02, -Y + .02), (-X + .02, -Y + .02), (-X + .02, Y - .02), (X - .02, Y - .02)]
        b.box(-X + .02, -Y + .02, .71, X - .02, Y - .02, .745, m)
        b.sweep(P, [(.0, .745), (-.022, .745), (-.030, .755), (-.022, .772), (0, .780)], plan(), m, closed=True)
        b.box(-X + .02, -Y + .02, .745, X - .02, Y - .02, .780, m)
        b.box(-X + .14, -Y + .12, .7795, X - .14, Y - .12, .7812, "leder")
        for a, c in ((.135, .115), (.150, .130)):
            b.sweep(rect(-X + a, -Y + c, X - a, Y - c), [(0, 0), (0, .0016), (.004, .0016), (.004, 0)], plan(.7802), "schriftgold", closed=True)
    fest(o, f"notartisch_{l}", f)
    lade = lambda w_, h_: piece(f"notarlade_{w_:.3f}_{h_:.2f}", lambda: drawer(w_, h_, .62, m), .002)
    for q in (-1, 1):
        x = (q * (X - .04) if q < 0 else X - .04 - s) + .024
        for z, h_ in ((.102, .27), (.376, .16), (.540, .16)):
            o.move(lade(s - .048, h_), x, -Y + .070, z, ("zug", 36))
    o.move(lade(l - 2 * (s + .04) - .02, .105), -(l / 2 - s - .04) + .010, -Y + .06, .602, ("zug", 32))


def tresor(o, w=.66, d=.56, hh=1.12):
    """Alter Geldschrank mit schwerer Tür, Zahlenschloss und Inhalt. Rückseite y = 0, Ursprung Mitte."""
    X, m = w / 2, "gusseisen"
    def f(b):
        b.prism(ki.rrect(-X, .06, X, hh, .03), [rect(-X + .085, .145, X - .085, hh - .085)], d - .06, .06, front(), m, m, "lack_grau")
        b.prism(ki.rrect(-X, .06, X, hh, .03), [], .06, .0, front(), m)
        for s in (-1, 1):
            for y in (-d + .10, -.08):
                b.lathe([(.035, 0), (.042, .01), (.035, .05), (.028, .062)], s * (X - .07), y, "messing", 18)
        b.box(-X + .085, -d + .10, .58, X - .085, -.06, .592, "lack_grau")
        b.sweep(rect(-X + .02, .08, X - .02, hh - .02), [(0, 0), (0, .004), (.004, .004), (.004, 0)], front(-d + .06), "schriftgold", closed=True)
    fest(o, "tresor", f, fase=.003)
    def tuer(b):
        W = w - .09
        b.prism(ki.rrect(0, 0, W, hh - .15, .02), [], 0, .062, front(), m)
        b.box(.05, 0, .06, W - .05, .045, hh - .21, "lack_grau")
        b.sweep(rect(.05, .05, W - .05, hh - .20), [(0, .06), (0, .068), (.012, .072), (.020, .062), (.020, .06)], front(), "schriftgold", closed=True)
        for i in range(3):
            c = MeshBuilder()
            c.lathe([(.013, 0), (.013, .05), (.010, .056), (.001, .057)], 0, 0, "edelstahl", 14)
            b.add(c, ort((W - .06, .022, .18 + i * .30)) @ drehen(HALF, "Y"))
            b.tube([(-.012, -.055, .12 + i * .33), (-.012, -.055, .20 + i * .33)], .014, "messing", 12)
        c = MeshBuilder()                                                    # Zahlenschloss
        c.lathe([(.060, 0), (.060, .006), (.046, .010), (.044, .026), (.030, .030), (.028, .040), (.001, .042)], 0, 0, "messing", 40)
        for i in range(20):
            a = TAU * i / 20
            q = MeshBuilder()
            q.box(.049, -.0008, .0078, .058 if i % 5 == 0 else .055, .0008, .0092, "lack_schwarz")
            c.add(q, drehen(a))
        b.add(c, ort((W / 2, -.062, .66)) @ drehen(HALF, "X"))
        c = MeshBuilder()                                                    # Drehkreuz
        c.lathe([(.034, 0), (.034, .010), (.016, .014), (.016, .050), (.024, .056), (.016, .070), (.001, .072)], 0, 0, "messing", 24)
        for i in range(3):
            a = TAU * i / 3 + .5
            c.tube([(0, 0, .050), (.10 * math.cos(a), .10 * math.sin(a), .050)], .0075, "messing", 10)
            ki.ball(c, .105 * math.cos(a), .105 * math.sin(a), .050, .013, .013, .013, "messing", 12)
        b.add(c, ort((W / 2, -.062, .44)) @ drehen(HALF, "X"))
    n = teil(o, "tresortuer", tuer, -X + .045, -d + .055, .105, ("dreh", -105), .002)
    o.geraet("klang", n, 0, -d, .6, datei="klick")
    for i in range(3):
        for k in range(2 if i < 2 else 1):
            ding(o, "goldbarren", lambda b: loft(b, [[(-.075, -.030, 0), (.075, -.030, 0), (.075, .030, 0), (-.075, .030, 0)], [(-.066, -.022, .030), (.066, -.022, .030), (.066, .022, .030), (-.066, .022, .030)]], "schriftgold"), -.13 + (k if i < 2 else .5) * .17, -.36 + (i % 2) * .08 if i < 2 else -.32, .1455 + (.031 if i == 2 else 0), .02, 1.0)
    def akten(b):
        r = random.Random(3)
        for i in range(9):
            q = MeshBuilder()
            q.box(-.115, -.155, 0, .115, .155, .011, r.choice(("papier_senf", "papier_taube", "papier_ziegel", "papier_creme")))
            q.box(-.110, -.150, .003, .118, .152, .008, "papier")
            b.add(q, ort((-.08 + r.uniform(-.006, .006), -.27, .593 + i * .0115)) @ drehen(r.uniform(-.05, .05)))
        b.tube([(-.08, -.427, .60), (-.08, -.430, .70), (-.08, -.11, .70)], .0025, "seil_rot", 5)
    fest(o, "tresorakten", akten, solid=False, fase=0)
    ding(o, "geldkassette", lambda b: (b.box(-.09, -.07, 0, .09, .07, .075, "lack_wein"), b.box(-.092, -.072, .055, .092, .072, .078, "lack_wein"), b.tube([(-.03, 0, .078), (-.03, 0, .092), (.03, 0, .092), (.03, 0, .078)], .004, "messing", 8)), .14, -.28, .593, masse=1.2, fase=.002)


def telefon(o, x=0, y=0, z=0, rot=0.0, m="lack_schwarz"):
    """Wählscheibentelefon; der Hörer lässt sich abheben (kippt zur Seite)."""
    q = o.neu(x, y, z, rot)
    def f(b):
        R = lambda w, l, zz, cy=0.0: ellipse_ring(0, cy, w, l, zz, 3.4, 36)
        loft(b, [R(.105, .095, .004), R(.112, .102, .010), R(.108, .098, .030), R(.088, .072, .062, .014), R(.072, .046, .092, .026), R(.068, .040, .100, .028), R(.055, .030, .103, .028)], m)
        for s in (-1, 1):
            b.box(s * .052 - .016, .012, .098, s * .052 + .016, .046, .114, m)
            b.box(s * .052 - .016, .006, .110, s * .052 + .016, .013, .128, m)
            b.box(s * .052 - .016, .045, .110, s * .052 + .016, .052, .128, m)
        c = MeshBuilder()
        c.lathe([(.050, 0), (.050, .005), (.046, .008), (.001, .008)], 0, 0, "papier", 36)
        c.tube([(.050 * math.cos(TAU * i / 36), .050 * math.sin(TAU * i / 36), .008) for i in range(37)], .0028, "edelstahl", 6)
        c.lathe([(.018, .008), (.018, .013), (.001, .0135)], 0, 0, "papier_creme", 24)
        for i in range(10):
            a = .7 + i * .48
            c.tube([(.034 * math.cos(a) + .0085 * math.cos(TAU * k / 14), .034 * math.sin(a) + .0085 * math.sin(TAU * k / 14), .011) for k in range(15)], .0016, "edelstahl", 5)
            c.lathe([(.0070, .008), (.0070, .0086), (.0005, .0087)], .034 * math.cos(a), .034 * math.sin(a), "lack_schwarz", 10)
        b.add(c, ort((0, -.045, .060)) @ drehen(.80, "X"))
        b.tube(ki.fein([(-.09, .03, .012), (-.15, .02, .006), (-.17, .08, .006), (-.12, .15, .006), (-.02, .19, .006)], 5), .003, m, 6)
    fest(q, "telefon_" + m, f, fase=0, solid=False)
    def hoerer(b):
        p = ki.fein([(-.105, 0, -.004), (-.085, 0, .022), (-.045, 0, .034), (0, 0, .037), (.045, 0, .034), (.085, 0, .022), (.105, 0, -.004)], 4)
        loft(b, [[(c[0], .012 * math.cos(TAU * k / 14), c[2] + .010 * math.sin(TAU * k / 14)) for k in range(14)] for c in p], m)
        for s in (-1, 1):
            quer(b, [(.012, .006), (.024, 0), (.028, -.012), (.026, -.022), (.018, -.025), (.001, -.024)][::-1], ort((s * .098, 0, .004)) @ drehen(s * .22, "Y"), m, 24)
    n = teil(q, "telefonhoerer_" + m, hoerer, 0, .029, .120, ("kipp", 32), 0)
    q.geraet("klang", n, 0, 0, .1, datei="klick")


def waage(o, x=0, y=0, z=0):
    """Justitiawaage aus Messing; ein Stoß lässt den Balken wippen."""
    def f(b):
        b.lathe([(.085, 0), (.088, .008), (.080, .018), (.035, .030), (.018, .045), (.012, .075), (.020, .095), (.012, .115), (.009, .30), (.016, .315), (.010, .33), (.010, .40), (.016, .412), (.002, .43)], 0, 0, "messing", 30)
    fest(o, "waagefuss", f, x, y, z, fase=0, solid=False)
    def balken(b):
        b.tube(ki.fein([(0, -.19, -.012), (0, -.10, .012), (0, 0, .002), (0, .10, .012), (0, .19, -.012)], 6), .006, "messing", 10)
        ki.ball(b, 0, 0, .002, .012, .012, .012, "messing", 14)
        for s in (-1, 1):
            c = s * .19
            for i in range(3):
                a = TAU * i / 3 + .5
                b.tube([(0, c, -.014), (.056 * math.cos(a), c + .056 * math.sin(a), -.20)], .0012, "messing", 5)
            b.lathe([(.002, -.222), (.030, -.218), (.050, -.208), (.060, -.198), (.0615, -.1965), (.050, -.205), (.030, -.215), (.001, -.219)], 0, c, "messing", 28)
        for i in range(3):
            b.lathe([(.009, -.2165), (.010, -.214), (.010, -.198), (.004, -.196), (.004, -.192), (.007, -.188), (.001, -.184)], .018 * math.cos(i * 2.1), .19 + .018 * math.sin(i * 2.1), "messing", 14)
    n = teil(o, "waagebalken", balken, x, y, z + .355, ("kipp", 9), 0)
    o.geraet("klang", n, x, y, z + .3, datei="klick")


def stempelkarussell(o, x=0, y=0, z=0):
    def f(b):
        b.lathe([(.045, 0), (.048, .004), (.044, .012), (.006, .018), (.005, .16), (.011, .168), (.002, .182)], 0, 0, "edelstahl", 24)
        b.lathe([(.052, .128), (.052, .133), (.004, .134)], 0, 0, "edelstahl", 24)
        for i in range(7):
            a = TAU * i / 7
            u, v = .050 * math.cos(a), .050 * math.sin(a)
            b.lathe([(.007, .072), (.012, .085), (.008, .102), (.006, .118), (.010, .130), (.009, .142), (.002, .146)], u, v, "lack_wein" if i % 3 else "eiche_dunkel", 12)
            c = MeshBuilder()
            c.box(-.017, -.009, .052, .017, .009, .072, "eiche_dunkel")
            c.box(-.017, -.009, .049, .017, .009, .052, "gummi")
            b.add(c, ort((u, v, 0)) @ drehen(a + HALF))
    teil(o, "stempelkarussell", f, x, y, z + .001, ("dreh", 150), 0)


def schirmstaender(b):
    b.lathe([(.115, 0), (.118, .006), (.110, .02), (.112, .50), (.120, .515), (.122, .525), (.114, .525), (.104, .50), (.104, .02), (.001, .015)], 0, 0, "messing", 32)
    for i, (a, m) in enumerate(((.4, "stoff_blau"), (2.4, "vorhang_dunkel"), (4.3, "stoff_ziegel"))):
        d = Vector((.10 * math.cos(a), .10 * math.sin(a), 0))
        p0, p1 = Vector((-d.x * .4, -d.y * .4, .02)), Vector((d.x * .9, d.y * .9, .86))
        rg = []
        ax = (p1 - p0)
        for v, q in ((.10, .006), (.18, .020), (.55, .034), (.82, .026), (.86, .010)):
            c = p0 + ax * v
            rg.append([(c.x + q * (1 + .16 * math.cos(8 * TAU * k / 32)) * math.cos(TAU * k / 32), c.y + q * (1 + .16 * math.cos(8 * TAU * k / 32)) * math.sin(TAU * k / 32), c.z) for k in range(32)])
        loft(b, rg, m)
        b.tube([p0, p1], .004, "edelstahl", 8)
        b.tube(ki.fein([p1, p1 + Vector((0, 0, .05)), p1 + Vector((d.x * .25, d.y * .25, .085)), p1 + Vector((d.x * .55, d.y * .55, .06)), p1 + Vector((d.x * .58, d.y * .58, .02))], 5), .010, "eiche_dunkel", 10)


def teekueche(o, m="lack_salbei", platte="marmor", fliesen="fliesen"):
    """Kleine Zeile 1,2 m mit Spüle, zwei Unterschränken und Hängeschrank. Ursprung links."""
    for x, k in ((0, "l"), (.6, "lade")):
        h.base_unit(o.H, *o.at(x, 0, 0), o.rot, .6, .86, .58, m, k)
    for x, k in ((0, "l"), (.6, "r")):
        o.fix(piece(f"haenge_{m}_0.60", lambda: carcass(.6, .80, .32, m, shelves=(.36, .68)), .001), x, 0, 1.45)
        o.move(piece(f"haengefront_{m}_0.60_{k}", lambda: front_panel(.6, .80, m, k), .0015), x if k == "l" else x + .6, -.32, 1.45, ("dreh", -100 if k == "l" else 100))
    def tops(b):
        b.box(-.02, -.615, .86, 1.22, 0, .90, platte)
        b.box(-.02, -.012, .90, 1.22, 0, 1.45, fliesen)
        b.box(.08, -.50, .895, .52, -.10, .906, "edelstahl")
        b.box(.11, -.46, .905, .49, -.14, .908, "lack_grau")
        b.tube([(.3, -.07, .9), (.3, -.07, 1.14)] + [(.3, -.16 + .09 * math.cos(a), 1.14 + .09 * math.sin(a)) for a in (.5, 1, 1.57, 2.1, 2.6, 3.14)] + [(.3, -.25, 1.08)], .011, "edelstahl", 8)
    fest(o, f"teezeile_{platte}_{fliesen}", tops, fase=.001)
    n = o.move(piece("hahn", _hebel, 0), .40, -.07, .90, ("dreh", 75))
    o.geraet("wasser", n, .30, -.25, 1.08, l=.172)


def karteischrank(o, m="k_nebel", n=4, w=.46, d=.58, hh=1.32):
    """Hängeregistratur, Ursprung Mitte; jede Schublade läuft."""
    p = (hh - .06) / n
    fest(o, f"kartei_{m}", lambda b: b.add(carcass(w, hh, d, m, shelves=(), plinth=.05), ort((-w / 2, 0, 0))), fase=.001)
    def lade(b):
        b.box(.004, -.022, .004, w - .004, 0, p - .004, m)
        b.tube([(w / 2 - .06, -.02, p * .62), (w / 2 - .06, -.045, p * .62), (w / 2 + .06, -.045, p * .62), (w / 2 + .06, -.02, p * .62)], .006, "edelstahl", 8)
        b.box(w / 2 - .05, -.0235, p * .74, w / 2 + .05, -.022, p * .88, "papier")
        for x in (.024, w - .036):
            b.box(x, 0, .03, x + .012, d - .06, p * .7, m)
        b.box(.036, 0, .03, w - .036, d - .06, .036, m)
        b.box(.036, d - .072, .036, w - .036, d - .06, p * .7, m)
        r = random.Random(1)
        for i in range(24):
            y = .02 + i * .021
            b.box(.045, y, .037, w - .045, y + r.uniform(.004, .013), p * r.uniform(.70, .78), r.choice(("papier_senf", "papier_creme", "papier_taube", "papier_ziegel", "papier_salbei")))
    for i in range(n):
        teil(o, f"karteilade_{m}", lade, -w / 2, -d - .001, .055 + i * p, ("zug", 44), 0)


def wein3(E):
    """3. OG: Notariat. Empfang mit Wartebank, Sekretariat, großes Arbeitszimmer, Archiv mit Rollregalen, Teeküche und WC."""
    E.H.n = 1000 * E.k                                                       # eindeutige Objektnamen über alle Etagen
    U, K0, K1, B = E.U, E.K0, E.K1, E.hof
    W = 4.50
    E.huelle(kammer=E.tuer(4.4, "+", "+", "glas", "eiche_dunkel"), eingang=E.tuer(6.6, "-", "-", "wohnung", "eiche_dunkel"))
    E.wand("u", W, T, 7.30, E.tuer(3.4, "-", "+", "tuer", "eiche_dunkel"))
    E.wand("y", 7.30, 0, U, E.tuer(3.62, "+", "+", "tuer", "eiche_dunkel"), E.tuer(5.72, "+", "+", "tuer", "eiche_dunkel"))
    E.wand("u", B - .02, 7.44, Y1)
    E.wand("y", 9.36, B + .12, U, E.tuer(5.88, "+", "-", "tuer", "eiche_dunkel"))
    # Empfang
    R = E.raum("empfang", W + .14, T, U, 7.30, "tapete_streifen_creme", "parkett_eiche", stuck=.12, paneel=1.05, paneelfarbe="eiche_dunkel", stoff="leinen_natur", gardine=True)
    R.lampe(y=1.9)
    R.lampe(y=5.4)
    R.teppich(5.15, 1.5, 6.15, 6.9, "teppich_blau")
    o = R.an("B", 5.35)
    o.p("sofa_02", 0, -.43)
    R.bild("B", 5.35, 1.72, "karte", 1.15, .78)
    o = R.an("B", 6.72)
    o.p("side_table_tall_01", 0, -.24, mass=5.0, scale=.9)
    o.p("potted_plant_02", 0, -.24, .685, 30, scale=.55, mass=2.0)
    o = R.an("B", 2.1)
    for s in (-1, 1):
        o.p("modern_arm_chair_01", s * .62, -.42, 0, s * -4, scale=.86)
    o.p("side_table_01", 0, -.24, 0, scale=.62)
    for i in range(4):
        buch(o, (-.02, .01, 0, .02)[i], -.24, .342 + i * .0335, (.2, -.1, .3, 0)[i], 3 + i * 4)
    R.bild("B", 2.1, 1.65, "foto_1", .62, .44)
    R.bild("F", 2.35, 1.68, "gemaelde_1", .80, .60)
    garderobe(R.an("F", 5.35), .7, 2, 4)
    ding(R.an("F", 5.35), "schirmstaender", schirmstaender, .28, -.18, 0, masse=4.0)
    R.an("F", 1.35).p("potted_plant_01", 0, -.36, 0, 200, scale=.92)
    R.an("F", 3.42).p("wall_clock", 0, 0, 1.92, mode="wall")
    def schild(b):
        b.box(-.21, -.012, -.13, .21, 0, .13, "messing")
        for s in (-1, 1):
            for q in (-1, 1):
                quer(b, [(.007, 0), (.006, .004), (.001, .005)], ort((s * .19, -.012, q * .11)) @ drehen(HALF, "X"), "schmiedeeisen", 10)
    fest(R.an("B", 4.02 + .22), "notarschild", schild, 0, 0, 1.66, solid=False)
    for txt, g, z in (("NOTARIAT", .052, 1.70), ("Dr. H. Lindner", .040, 1.62), ("Eintreten nach Aufruf", .022, 1.565)):
        R.an("B", 4.02 + .22).fix(piece(f"text_{txt}", lambda: _schrift(txt, g), 0), 0, -.0125, z, solid=False)
    # Arbeitszimmer des Notars
    R = E.raum("notar", 0, T, W, 7.30, "tapete_damast_blau", "parkett", stuck=.18, paneel=1.05, paneelfarbe="eiche_dunkel", stoff="leinen_nacht", gardine=True)
    R.lampe("Chandelier_01", 2.25, 2.6, 1.4, 7.0, .75)
    R.lampe("Chandelier_01", 2.25, 5.65, 1.3, 6.5, .75)
    for y, s in ((1.75, 1), (3.85, 3), (5.95, 5)):
        gesetze(R.an("B", y), 2.05, 2.36, 7, "eiche_dunkel", s)
    R.teppich(1.0, 1.15, 3.55, 4.05, "teppich")
    o = R.frei(2.25, 2.42, "S", .012)
    notartisch(o)
    R.frei(2.25, 1.30, "N", .012).p("mid_century_lounge_chair", 0, 0, 0, 8, scale=.80, mass=12.0)
    tischlampe(o, "wein3bank", -.62, .22, .782, "bank", math.pi)
    telefon(o, .66, .16, .782, .2)
    stempelkarussell(o, .38, .28, .782)
    papiere(o, 0, -.12, .782, 4, 7, .26, .10)
    ding(o, "aktendeckel", _aktendeckel, -.42, -.12, .782, .12, .4)
    ding(o, "aktendeckel", _aktendeckel, -.43, -.115, .799, .04, .4)
    ding(o, "fueller", lambda b: (b.tube([(-.07, 0, .007), (.07, 0, .007)], .006, "lack_schwarz", 12), b.tube([(.015, 0, .007), (.019, 0, .007)], .0066, "schriftgold", 12), b.tube([(.03, 0, .0145), (.068, 0, .0145)], .0016, "schriftgold", 6)), .20, -.14, .784, .5, .1)
    o.p("round_spectacles", .02, .16, .782, 170, mass=.1)
    waage(o, 0, .30, .782)
    for s in (-1, 1):
        R.frei(2.25 + s * .52, 3.42, "S", .012).p("modern_arm_chair_01", 0, 0, 0, s * 8, scale=.92)
    R.bild("S", 2.25, 1.85, "gemaelde_4", .80, .62)
    # Besprechung
    R.teppich(1.15, 4.65, 3.35, 6.65, "teppich_blau")
    o = R.frei(2.25, 5.65, "S", .012)
    o.p("round_wooden_table_01", scale=.86)
    for a in (35, 145, 250):
        q = math.radians(a)
        o.p("GreenChair_01", .86 * math.sin(q), -.86 * math.cos(q), 0, a + 0, mass=8.0)
    ding(o, "karaffe_wasser", _wasserkaraffe, .05, .10, .870, masse=.8)
    for i in range(2):
        ding(o, "wasserglas", _wasserglas, -.16 + i * .10, .20 - i * .05, .870, masse=.12)
    o.p("binder_notebook", -.10, -.18, .870, 12, only=["binder_notebook"], solid=False)
    # Wandschränke
    o = R.an("F", 1.85)
    tresor(o)
    o.p("lion_head", 0, -.28, 1.122, 0, mass=5.0, scale=.72)
    R.bild("F", 1.85, 1.98, "gemaelde_2", .72, .50)
    o = R.an("F", 5.75)
    o.p("GothicCommode_01", 0, -.32)
    globus(o, -.34, -.30, 1.212)
    o.p("brass_vase_01", .36, -.30, 1.212, 0, mass=1.5, scale=.62)
    o.p("fancy_picture_frame_01", 0, 0, 1.98, mode="wall", scale=1.25)
    R.an("F", 4.62).p("potted_plant_02", 0, -.36, 0, 60, scale=.9)
    R.an("N", 1.85).p("chinese_console_table", 0, -.22, scale=.92)
    R.an("N", 1.85).p("mantel_clock_01", 0, -.18, .608, an="klang:gong")
    R.an("N", 1.85).p("brass_candleholders", -.52, -.18, .608, 0, only=["holder_02"], mass=1.0, scale=.7)
    R.an("N", 1.85).p("horse_statue_01", .50, -.18, .608, 30, mass=.8)
    R.an("N", 1.85).p("ornate_mirror_01", 0, 0, 1.75, mode="wall", scale=1.3)
    # Archiv
    R = E.raum("archiv", 0, 7.44, B - .02, Y1, "wand_innen", "linoleum", stuck=.06, vorhang="rollo", stoff="stoff_leinen")
    R.lampe("caged_hanging_light", 1.0, 9.2, 1.1, 5.0, .85)
    R.lampe("caged_hanging_light", 2.9, 9.6, 1.1, 5.5, .85)
    L = 1.95
    o = R.an("S", L / 2 + .012).neu(-L / 2)
    o.fix(piece("aktenregal_fest", lambda: aktenregal(L), 0))
    for i, (y, z, s) in enumerate(((-.40, 0, 5), (-.80, 62, 9))):
        reg = lambda s=s: aktenregal(L, seed=s, rollen=True)
        q = o
        if z:
            q.move(piece(f"aktenregal_rollen_{s}", reg, 0), 0, y, 0, ("zug", z))
        else:
            q.fix(piece(f"aktenregal_rollen_{s}", reg, 0), 0, y, 0)
    fest(o, "rollschienen", lambda b: [b.box(x - .016, -1.90, 0, x + .016, -.38, .006, "edelstahl") for x in (.12, L - .12)], fase=0, solid=False)
    o.neu(L, -2.34, 0, math.pi).fix(piece("aktenregal_fest2", lambda: aktenregal(L, seed=14), 0), 0, 0, 0)
    o = R.an("F", 10.55)
    karteischrank(o.neu(.235))
    karteischrank(o.neu(-.235))
    ding(o, "ordner_einzeln", lambda b: b.add(ordnerreihe(.16, 2, 0)), -.40, -.14, 1.322, 0, .8)
    o.p("cardboard_box_01", .24, -.28, 1.322, 8, mass=1.5, scale=.72)
    o = R.an("N", .62)
    o.p("cardboard_box_01", 0, -.30, 0, 4, mass=3.0)
    o.p("cardboard_box_01", .02, -.31, .342, -9, mass=3.0, scale=.86)
    o = R.frei(2.72, 10.05, "S")
    o.p("wooden_table_02", 0, 0, 0, 90, scale=.95)
    o.p("binder_notebook", .02, .12, .762, 80, only=["notebook_closed"], mass=.5)
    tischlampe(o, "wein3archiv", -.12, -.34, .762, "bank", -HALF)
    o.p("metal_stool_02", -.62, .05, 0, 0, mass=4.0)
    ding(o, "aktendeckel", _aktendeckel, 0, -.10, .762, 1.5, .4)
    R.an("B", 10.75).p("wooden_ladder", 0, -.30, 0, 90, solid=False)
    # Teeküche und WC
    R = E.raum("teekueche", B + .12, 7.44, U, 9.36, "wand_kueche", "boden_terrazzo", stuck=.08)
    R.lampe(energie=1.0, reichweite=4.5)
    teekueche(R.an("B", 8.52).neu(-.6), "k_salbei", "eiche", "fliesen_gruen")
    q = R.an("B", 8.52).neu(-.6)
    q.p("vintage_microwave", .92, -.34, .902, 0, scale=.56, solid=False)
    q.p("vintage_electric_kettle", .60, -.20, .902, 30, mass=1.0, scale=.8)
    q.p("tea_set_01", .60, -.45, .902, 0, only=["cup_small_01"], mass=.2)
    R.an("F", 8.75).p("small_wooden_table_01", 0, -.24, scale=.8)
    o = R.an("F", 8.75)
    o.p("tea_set_01", -.12, -.22, .426, 30, only=["teapot_01", "teapot_01_lid"], solid=False)
    o.p("wicker_basket_01", .18, -.22, .426, 8, mass=.4, scale=.8)
    pinnwand(o, .75, .5, 1.55, 6)
    R.an("F", 7.85).p("korean_fire_extinguisher_01", 0, -.20, 0, 0, mass=8.0, scale=.9)
    R = E.raum("wc", B + .12, 9.50, U, Y1, "wand_innen", "boden_terrazzo", kachel=("fliesen", 1.45), stuck=.06, vorhang="rollo", stoff="stoff_weiss", heizung=False)
    R.lampe(energie=1.0, reichweite=4.0)
    wc(R.an("F", 10.90))
    waschbecken(R.an("B", 10.75))
    handtuch(R.an("N", 4.86), "stoff_taube", .42)
    R.an("F", 10.30).p("medical_tape", 0, -.06, .70, 0, scale=2.2, solid=False)
    # Sekretariat
    R = E.raum("sekretariat", K0, T, K1, 5.86, "tapete_streifen_salbei", "parkett_eiche", stuck=.12, stoff="leinen_natur", gardine=True)
    R.lampe(u=K0 + 1.33, y=1.7)
    R.lampe(u=K0 + 1.33, y=4.1)
    R.teppich(K0 + .75, 1.05, K0 + 2.45, 3.2, "teppich_blau")
    o = R.frei(K0 + 1.42, 2.18, "S", .012)
    o.p("metal_office_desk", 0, 0, 0, 180, scale=.86)
    R.frei(K0 + 1.42, 1.35, "N", .012).p("SchoolChair_01", 0, 0, 0, 5, mass=4.0)
    schreibmaschine(o, -.18, .10, .692)
    telefon(o, .52, .12, .692, -.2, "lack_wein")
    tischlampe(o, "wein3sekr", -.66, .15, .692, "bank", math.pi)
    papiere(o, .30, -.18, .692, 5, 11, .22, .12)
    o.p("vintage_stapler", .58, -.16, .692, 40, mass=.4)
    aktenschrank = R.an("F", 4.62)
    karteischrank(aktenschrank.neu(-.47), "k_salbei")
    karteischrank(aktenschrank, "k_salbei")
    karteischrank(aktenschrank.neu(.47), "k_salbei")
    aktenschrank.p("boombox", -.36, -.25, 1.322, 0, an="klang:radio", scale=.62, solid=False)
    aktenschrank.p("potted_plant_04", .20, -.26, 1.322, 0, mass=.8, scale=1.1)
    R.bild("F", 4.62, 1.95, "foto_3", .70, .48)
    o = R.an("F", 2.35)
    o.neu(-.80).fix(piece("ordnerbord", lambda: la.wall_shelf(1.6, .80, .30, "eiche", 2, 0, False), .002), 0, 0, 1.45)
    for i, z in enumerate(la.levels(.80, 2, 0)):
        for k in range(2):
            o.neu(-.80).fix(piece(f"ordnerreihe_{i}_{k}", lambda: ordnerreihe(.72, 20 + i * 2 + k), 0), .04 + k * .78, -.012, 1.451 + z, solid=False)
    o = R.an("N", K0 + 1.55)
    o.p("painted_wooden_bench", 0, -.28)
    pinnwand(R.an("N", K0 + 1.35), 1.3, .85, 1.62, 3)
    R.bild("B", 2.7, 1.68, "foto_0", .46, .60)
    R.an("B", 1.35).p("potted_plant_01", 0, -.36, 0, 10, scale=.85)


def _schrift(txt, g, m="lack_schwarz", tief=.0012, font=None):
    """Kleine Schrift ohne Fase, Vorderseite nach -y."""
    import os

    import bpy
    cu = bpy.data.curves.new("t_" + txt, "FONT")
    cu.body, cu.size, cu.extrude, cu.resolution_u = txt, g, tief, 1
    cu.align_x, cu.align_y, cu.space_character = "CENTER", "CENTER", 1.1
    pfad = os.path.join(os.path.dirname(os.path.abspath(__file__)), "schriften", font + ".ttf") if font else "/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf"
    if os.path.exists(pfad):
        cu.font = bpy.data.fonts.load(pfad, check_existing=True)
    ob = bpy.data.objects.new("t", cu)
    bpy.context.scene.collection.objects.link(ob)
    bpy.context.view_layer.update()
    me = bpy.data.meshes.new_from_object(ob.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    bpy.data.objects.remove(ob)
    b, M = MeshBuilder(), drehen(HALF, "X")
    for p in me.polygons:
        if p.normal.z > -.5:                                                 # Rückseite weglassen
            b.face([tuple(M @ me.vertices[i].co) for i in p.vertices], m, False, True)
    return b


def _aktendeckel(b):
    b.box(-.12, -.16, 0, .12, .16, .0015, "papier_senf")
    b.box(-.115, -.155, .0015, .112, .155, .013, "papier")
    b.box(-.12, -.16, .013, .12, .16, .0148, "papier_senf")
    b.box(-.05, .02, .0148, .05, .08, .0153, "papier")
    b.tube([(-.119, -.07, .008), (0, -.07, .0165), (.119, -.07, .008)], .0015, "seil_rot", 5)


def _wasserkaraffe(b):
    b.lathe([(.045, 0), (.050, .006), (.055, .06), (.045, .13), (.026, .175), (.024, .21), (.032, .235), (.030, .235), (.021, .21), (.023, .175), (.042, .13), (.051, .06), (.046, .010), (.001, .010)], 0, 0, "glas", 24)
    b.lathe([(.001, .011), (.0455, .012), (.0503, .06), (.0425, .125), (.001, .1255)], 0, 0, "wasser", 24)


def _wasserglas(b):
    b.lathe([(.028, 0), (.033, .10), (.0315, .10), (.0268, .008), (.001, .008)], 0, 0, "glas", 20)
    b.lathe([(.001, .009), (.0264, .009), (.0295, .060), (.001, .0602)], 0, 0, "wasser", 20)


# ---- Baustelle -----------------------------------------------------------------------------------------------
def farbfeld(l, z1=2.30, seed=0, m="wand_eltern", offen="r", z0=.0):
    """Mit der Rolle gestrichene Fläche aus einzelnen Bahnen; an der offenen Seite dünnen die Bahnen aus. x 0 … l."""
    b, r, x, i = MeshBuilder(), random.Random(seed), 0.0, 0
    while x < l:
        w = r.uniform(.20, .25)
        q = (l - x) / l if offen == "r" else x / l
        frei = max(0, .32 - q) / .32
        a, c = z0 + r.uniform(0, .04) + frei * r.uniform(.05, .75), z1 - r.uniform(0, .05) - frei * r.uniform(.05, .85)
        if c - a > .1:
            p = [(x - .004, a + r.uniform(0, .02))] + [(x + w * k / 6, a + r.uniform(-.012, .012)) for k in range(1, 6)] + [(x + w + .004, a + r.uniform(0, .02))]
            p += [(x + w + .004, c - r.uniform(0, .02))] + [(x + w * k / 6, c + r.uniform(-.012, .012)) for k in range(5, 0, -1)] + [(x - .004, c - r.uniform(0, .02))]
            b.prism(p, [], .0008 + (i % 2) * .0006, 0, front(), m)
        x, i = x + w, i + 1
    return b


def fetzen(w, hh, seed, m, tief=.0014, rand="papier", breit=.012):
    """Unregelmäßig abgerissene Fläche mit hellem Papierrand, Mitte im Ursprung, senkrecht."""
    b = MeshBuilder()
    n = 64
    def form(k, off):
        p = []
        for i in range(n):
            a = TAU * i / n
            c, s = math.cos(a), math.sin(a)
            q = 1 / max(abs(c), abs(s)) ** .8
            f = 1 + .26 * noise.noise(Vector((c * 2.1, s * 2.1, seed))) + .10 * noise.noise(Vector((c * 9, s * 9, seed))) + .05 * noise.noise(Vector((c * 26, s * 26, seed)))
            p.append(((w / 2 * q * f + off) * c * k, (hh / 2 * q * f + off) * s * k))
        return p
    if rand:
        b.prism(form(1, breit), [], tief * .6, 0, front(), rand)
    b.prism(form(1, 0), [], tief, 0, front(), m)
    return b


def putzloch(w=.8, hh=.6, seed=3):
    """Abgeschlagener Putz: Ziegel mit Rand aus Grobputz."""
    b = fetzen(w, hh, seed, "ziegel_dunkel", .003, "boden_beton", .05)
    return b


def eimer(farbe="wand_eltern", voll=True, etikett="k_salbei"):
    def f(b):
        b.lathe([(.108, 0), (.112, .004), (.128, .23), (.134, .232), (.134, .244), (.128, .246), (.125, .246), (.110, .012), (.001, .010)], 0, 0, "porzellan", 32)
        for i in range(32):
            a, c = TAU * i / 32 * .6, TAU * (i + 1) / 32 * .6
            r0, r1 = .1150, .1246
            b.face([(r0 * math.cos(a), r0 * math.sin(a), .06), (r0 * math.cos(c), r0 * math.sin(c), .06), (r1 * math.cos(c), r1 * math.sin(c), .185), (r1 * math.cos(a), r1 * math.sin(a), .185)], etikett, True, True)
        b.tube(ki.fein([(-.132, 0, .225), (-.12, -.07, .20), (0, -.145, .165), (.12, -.07, .20), (.132, 0, .225)], 5), .0028, "edelstahl", 6)
        b.tube([(-.035, -.146, .163), (.035, -.146, .163)], .008, "lack_schwarz", 8)
        if voll:
            b.lathe([(.001, .1955), (.1215, .195)][::-1], 0, 0, farbe, 32)
            for a, l in ((2.9, .13), (3.3, .07), (4.4, .10)):
                b.tube([(.1265 * math.cos(a), .1265 * math.sin(a), .246), (.1345 * math.cos(a), .1345 * math.sin(a), .240), ((.128 - l * .06) * math.cos(a), (.128 - l * .06) * math.sin(a), .235 - l)], .006, farbe, 6)
        else:
            b.lathe([(.136, .238), (.137, .250), (.128, .254), (.110, .250), (.001, .250)], 0, 0, "porzellan", 32)
    return f


def farbwanne(farbe="wand_eltern"):
    def f(b):
        b.prism([(-.18, .0), (.16, .0), (.17, .075), (.16, .075), (.15, .012), (.02, .012), (-.14, .062), (-.18, .062)], [], -.15, .15, side(), "lack_schwarz")
        for s in (-1, 1):
            b.box(min(s * .15, s * .158), -.18, 0, max(s * .15, s * .158), .17, .075, "lack_schwarz")
        b.prism([(-.05, .0125), (.149, .0125), (.152, .030), (-.05, .030)], [], -.149, .149, side(), farbe)
        for i in range(7):
            b.box(-.13, -.13 + i * .014, .060 - i * .0047, .13, -.126 + i * .014, .063 - i * .0047, farbe if i > 2 else "lack_schwarz")
    return f


def rolle(b, farbe="wand_eltern", stiel=.0):
    """Farbrolle, liegt mit der Walze entlang x; stiel = Länge des Teleskopstiels."""
    M = drehen(HALF, "Y")
    quer(b, [(.012, -.125), (.032, -.125), (.036, -.115), (.036, .115), (.032, .125), (.012, .125)], ort((0, 0, .036)) @ M, farbe, 22)
    b.tube(ki.fein([(.12, 0, .036), (.150, 0, .036), (.150, -.03, .038), (.145, -.10, .042), (.02, -.115, .046), (0, -.13, .048), (0, -.19, .050)], 4), .0038, "edelstahl", 8)
    b.tube([(0, -.18, .050), (0, -.20, .050), (0, -.30, .048), (0, -.32, .046)], .014, "lack_rot", 12)
    if stiel:
        b.tube([(0, -.31, .047), (0, -.31 - stiel, .02)], .011, "edelstahl", 12)


def malerpinsel(b, farbe="wand_eltern"):
    b.prism([(-.008, 0), (-.012, .025), (-.013, .05), (-.010, .075), (-.009, .10), (-.013, .125), (-.020, .145), (.020, .145), (.013, .125), (.009, .10), (.010, .075), (.013, .05), (.012, .025), (.008, 0)], [], .006, .018, plan(), "kiefer")
    b.box(-.026, .140, .004, .026, .180, .020, "edelstahl")
    b.prism([(-.026, .18), (.026, .18), (.022, .235), (-.022, .235)], [], .005, .019, plan(), "leder")
    b.prism([(-.0245, .205), (.0245, .205), (.0225, .238), (-.0225, .238)], [], .004, .020, plan(), farbe)


def tapeziertisch(b, l=2.0, w=.60, z=.78):
    for s in (-1, 1):
        b.box(min(s * .004, s * l / 2), -w / 2, z - .012, max(s * .004, s * l / 2), w / 2, z, "kiefer")
        b.sweep(rect(min(s * .004, s * l / 2), -w / 2, max(s * .004, s * l / 2), w / 2), [(0, z - .030), (0, z + .001), (-.012, z + .001), (-.012, z - .030)], plan(), "edelstahl", closed=True)
        for q in (-1, 1):
            b.tube([(s * (l / 2 - .12), q * (w / 2 - .05), z - .014), (s * (l / 2 - .34), q * (w / 2 - .02), .0)], .010, "edelstahl", 10)
            b.tube([(s * .10, q * (w / 2 - .05), z - .014), (s * .30, q * (w / 2 - .02), .0)], .010, "edelstahl", 10)
        b.tube([(s * (l / 2 - .28), -w / 2 + .025, .21), (s * (l / 2 - .28), w / 2 - .025, .21)], .008, "edelstahl", 8)
        b.tube([(s * .245, -w / 2 + .025, .21), (s * .245, w / 2 - .025, .21)], .008, "edelstahl", 8)


def tapetenrolle(m="tapete_deco_petrol"):
    def f(b):
        pts = [((.018 + .0028 * a / TAU) * math.cos(a), (.018 + .0028 * a / TAU) * math.sin(a)) for a in [TAU * i / 20 for i in range(0, 20 * 13 + 1)]]
        q = MeshBuilder()
        q.lathe([(.017, -.265), (.053, -.265), (.054, -.262), (.054, .262), (.053, .265), (.017, .265), (.017, -.265)], 0, 0, m, 28)
        for s in (-1, 1):
            for r_ in (.024, .031, .038, .046):
                q.tube([(r_ * math.cos(TAU * i / 28), r_ * math.sin(TAU * i / 28), s * .2652) for i in range(29)], .0008, "papier", 3)
        b.add(q, ort((0, 0, .054)) @ drehen(HALF, "Y"))
    return f


def abdecktuch(o, name, kisten, x0, y0, x1, y1, m="stoff_weiss", x=0, y=0, z=0, rot=0.0, steil=3.2, n=84, seed=0):
    """Staubtuch über Möbeln: kisten = [(x0, y0, x1, y1, Höhe)], das Tuch fällt mit Falten auf den Boden."""
    def f(b):
        nx, ny = n, round(n * (y1 - y0) / (x1 - x0))
        def punkt(u, v):
            px, py = x0 + (x1 - x0) * u, y0 + (y1 - y0) * v
            best, art = 0, 0
            for a, c, d, e_, hh in kisten:
                dx, dy = max(a - px, 0, px - d), max(c - py, 0, py - e_)
                w = math.hypot(dx, dy)
                s = (px + py) if dx and dy else (py if dx else px)
                welle = 1 + .34 * math.sin(s * 17 + 2.3 * noise.noise(Vector((px * 2, py * 2, seed)))) * min(1, w * 6)
                q = hh - max(0, w * welle - .02) * steil * (1 + w)
                if q > best:
                    best, art = q, min(1, w * 9)
            falte = .010 * noise.noise(Vector((px * 5, py * 5, seed + 3))) + .006 * noise.noise(Vector((px * 13 + py * 4, py * 9, seed)))
            boden = .008 + .016 * abs(noise.noise(Vector((px * 7, py * 7, seed + 9))))
            hoch = max(best + falte, boden)
            return px + .03 * noise.noise(Vector((px * 3, py * 3, 5))), py + .03 * noise.noise(Vector((px * 3, py * 3, 8))), hoch
        base = len(b.v)
        g = [[punkt(i / nx, j / ny) for i in range(nx + 1)] for j in range(ny + 1)]
        for _ in range(2):                                                   # Kanten weich ziehen
            g = [[(g[j][i][0], g[j][i][1], (2 * g[j][i][2] + g[max(j - 1, 0)][i][2] + g[min(j + 1, ny)][i][2] + g[j][max(i - 1, 0)][2] + g[j][min(i + 1, nx)][2]) / 6) for i in range(nx + 1)] for j in range(ny + 1)]
        b.v += [p for zeile in g for p in zeile]
        for j in range(ny):
            for i in range(nx):
                a = base + j * (nx + 1) + i
                b.sheets.add(len(b.f))
                b.f.append((a, a + 1, a + nx + 2, a + nx + 1))
                b.m.append(m)
                b.s.append(True)
    fest(o, name, f, x, y, z, rot, 0)


def baulampe(o, kennung, x=0, y=0, z=0, hh=1.55):
    """Strahler auf Dreibein, leuchtet nach -y."""
    def f(b):
        for i in range(3):
            a = TAU * i / 3 + HALF
            b.tube([(0, 0, .72), (.36 * math.cos(a), .36 * math.sin(a), .015)], .010, "lack_gelb", 8)
            b.tube([(0, 0, .34), (.20 * math.cos(a), .20 * math.sin(a), .325)], .005, "edelstahl", 6)
            ki.ball(b, .36 * math.cos(a), .36 * math.sin(a), .014, .016, .016, .013, "gummi", 10)
        b.tube([(0, 0, .30), (0, 0, .95)], .014, "lack_gelb", 12)
        b.tube([(0, 0, .95), (0, 0, hh - .10)], .010, "edelstahl", 12)
        b.lathe([(.02, .93), (.02, .97), (.012, .975)], 0, 0, "lack_schwarz", 14)
        b.tube([(-.15, 0, hh), (-.15, .0, hh - .10), (.15, 0, hh - .10), (.15, 0, hh)], .008, "lack_gelb", 8)
        M = ort((0, 0, hh)) @ drehen(-.12, "X")
        q = MeshBuilder()
        q.prism(rect(-.135, -.095, .135, .095), [rect(-.115, -.075, .115, .075)], .035, -.02, front(), "lack_schwarz")
        q.box(-.125, .02, -.085, .125, .055, .085, "lack_schwarz")
        for i in range(8):
            q.box(-.115 + i * .031, .055, -.08, -.109 + i * .031, .085, .08, "lack_schwarz")
        for i in range(6):
            q.tube([(-.10 + i * .04, -.036, -.09), (-.10 + i * .04, -.036, .09)], .0018, "edelstahl", 5)
        q.box(-.03, .02, .095, .03, .04, .115, "lack_gelb")
        b.add(q, M)
        b.tube(ki.fein([(0, .06, hh - .06), (.02, .08, 1.0), (.03, .06, .4), (.10, .16, .02), (.30, .34, .008), (.62, .30, .008)], 5), .004, "gummi", 6)
    fest(o, "baulampe", f, x, y, z, fase=0)
    name = f"strahler_{kennung}"
    einzeln(o, name, lambda b: b.add(netz(lambda q: q.box(-.114, -.012, -.074, .114, -.006, .074, "leuchtweiss")), ort((0, 0, hh)) @ drehen(-.12, "X")), x, y, z)
    licht(o, kennung, lambda: netz(lambda b: b.box(-.018, -.012, -.026, .018, .012, .026, "lack_rot")), x, y + .012, z + 1.02, x, y - .16, z + hh, 1.5, 7.0, name, "milchglas")


def gluehbirne(o, kennung, tief=.62, energie=1.0, x=0, y=0):
    """Nackte Birne am Kabel mit Zugschalter; Ursprung an der Decke."""
    def f(b):
        b.lathe([(.001, 0), (.045, 0), (.040, -.018), (.008, -.028), (.001, -.028)][::-1], 0, 0, "porzellan", 20)
        b.tube([(0, 0, -.02), (.004, 0, -tief * .5), (0, 0, -tief + .10)], .003, "lack_schwarz", 6)
        b.lathe([(.010, -tief + .11), (.019, -tief + .10), (.021, -tief + .045), (.016, -tief + .035)][::-1], 0, 0, "lack_schwarz", 16)
    fest(o, f"fassung_{tief}", f, x, y, 0, fase=0, solid=False)
    name = f"birne_{kennung}"
    einzeln(o, name, lambda b: b.lathe([(.013, .035), (.014, .020), (.026, -.002), (.031, -.022), (.026, -.042), (.012, -.054), (.001, -.056)][::-1], 0, 0, "opalglas", 20), x, y, -tief)
    def zug():
        b = _knopf()
        b.tube([(-.030, 0, .34), (-.012, 0, .345), (0, 0, .30), (0, 0, .09)], .0012, "messing", 5)
        return b
    licht(o, kennung, zug, x + .045, y, -tief - .28, x, y, -tief - .10, energie, 6.5, name)


def kabeltrommel(b):
    for s in (-1, 1):
        quer(b, [(.030, 0), (.135, 0), (.140, .004), (.135, .010), (.030, .010)], ort((s * .065 - (.010 if s > 0 else 0), 0, .17)) @ drehen(HALF, "Y"), "lack_orange", 32)
    for i in range(9):
        b.tube([(-.055 + i * .0135, (.095 + .004 * (i % 2)) * math.cos(TAU * k / 24), .17 + (.095 + .004 * (i % 2)) * math.sin(TAU * k / 24)) for k in range(25)], .0075, "gummi", 6)
    b.tube([(-.095, -.12, .012), (-.095, 0, .30), (-.095, 0, .33), (.095, 0, .33), (.095, 0, .30), (.095, -.12, .012), (-.095, -.12, .012)], .009, "edelstahl", 8)
    b.tube([(-.095, .11, .012), (-.095, 0, .17), (.095, 0, .17), (.095, .11, .012), (-.095, .11, .012)], .009, "edelstahl", 8)


def dielenfeld(E, x0, x1, y0, y1, w=.145, l=1.30, dick=.014):
    """Neue Eichendielen in Reihen entlang der Straße, zur Kante x1 hin mit offenem Versatz."""
    b, r, y, k = MeshBuilder(), random.Random(3), y0, 0
    while y < y1 - .01:
        x, y2 = x0 - (k % 3) * l / 3, min(y + w, y1)
        ende = x1 + ((k * 5) % 7 - 3) * .16
        while x < ende - .05:
            a, c = max(x, x0), x + l
            if c <= ende + l * .5:
                p, q = sorted((E.x(a + .0004), E.x(c - .0004)))
                b.box(p, y + .0004, E.z + E.fb, q, y2 - .0004, E.z + E.fb + dick, "eiche")
            x += l
        y, k = y2, k + 1
    return b


def dielenpaket(b, n=4, l=1.30):
    for i in range(n):
        for k in range(3):
            b.box(-l / 2, -.222 + k * .148, i * .0145, l / 2, -.222 + k * .148 + .145, i * .0145 + .014, "eiche")
    for x in (-.42, .42):
        b.box(x - .008, -.224, -.0005, x + .008, .224, n * .0145 + .001, "lack_blau")


def fliesenstapel(b, n=9, m="fliesen_gruen", s=.20):
    r = random.Random(2)
    for i in range(n):
        q = MeshBuilder()
        q.box(-s / 2, -s / 2, 0, s / 2, s / 2, .008, "k_salbei_dunkel" if m == "gruen" else "porzellan")
        b.add(q, ort((r.uniform(-.004, .004), r.uniform(-.004, .004), i * .0085)) @ drehen(r.uniform(-.03, .03)))


def gipsplatten(b, n=4, w=1.0, l=2.0):
    for i in range(n):
        q = MeshBuilder()
        q.box(-w / 2, -.0125, 0, w / 2, 0, l, "papier")
        q.box(-w / 2 - .0003, -.0110, .0003, w / 2 + .0003, -.0015, l + .0003, "milchglas")
        b.add(q, ort(((i % 2) * .03, -.30 - i * .0145, 0)) @ drehen(-.145, "X"))


def malervlies(w, l, seed=0, m="papier_creme"):
    """Bahn Abdeckpapier auf dem Boden, leicht gewellt, mit Farbspritzern."""
    b, r = MeshBuilder(), random.Random(seed)
    f = lambda u, v: ((u - .5) * w + .008 * math.sin(v * 5 + seed), (v - .5) * l, .003 + .007 * abs(noise.noise(Vector((u * 2.4, v * l * 3, seed)))) * (1 - .3 * abs(2 * u - 1)))
    mo.cloth(b, f, 14, max(10, round(l * 14)), m)
    for i in range(26):
        x, y, q = r.uniform(-w * .45, w * .45), r.uniform(-l * .45, l * .45), r.choice((.005, .008, .012, .022))
        b.face([(x + q * (1 + .25 * math.sin(3 * a + i)) * math.cos(a), y + q * (1 + .25 * math.sin(3 * a + i)) * math.sin(a), .0112) for a in [TAU * k / 14 for k in range(14)]], r.choice(("wand_eltern", "wand_eltern", "papier")), False, True)
    return b


def moertelkuebel(b):
    b.lathe([(.17, 0), (.18, .004), (.225, .28), (.240, .285), (.240, .300), (.226, .302), (.218, .300), (.175, .012), (.001, .010)], 0, 0, "gummi", 32)
    ring = [[((.208 * q) * math.cos(TAU * k / 32), (.208 * q) * math.sin(TAU * k / 32), .19 + (.03 * noise.noise(Vector((q * 3 * math.cos(TAU * k / 32), q * 3 * math.sin(TAU * k / 32), 1))) if q < .99 else 0)) for k in range(32)] for q in (1, .8, .55, .3, .01)]
    loft(b, ring, "boden_beton", False)
    for s in (-1, 1):
        b.tube(ki.fein([(s * .238, -.05, .285), (s * .275, -.045, .27), (s * .275, .045, .27), (s * .238, .05, .285)], 4), .009, "gummi", 8)


def krepprolle(b):
    b.lathe([(.038, 0), (.055, 0), (.055, .03), (.038, .03), (.038, 0)], 0, 0, "papier_senf", 28)


def wein4(E):
    """4. OG: Altbauwohnung mitten in der Renovierung. Vorn Baustelle, hinten ein fertiges Zimmer."""
    E.H.n = 1000 * E.k                                                       # eindeutige Objektnamen über alle Etagen
    U, K0, K1, B = E.U, E.K0, E.K1, E.hof
    E.huelle(kammer=E.tuer(4.35, "+", "+", "durchgang"))
    E.wand("y", 5.20, 0, U, E.tuer(U - 1.25, "+", "-", "durchgang"))
    E.wand("y", 7.30, 0, U, E.tuer(B - .75, "+", "+"), E.tuer(U - 1.05, "+", "-"))
    E.wand("u", B - .02, 7.44, Y1)
    farbe = "wand_eltern"
    # Großes Zimmer: halb gestrichen, halb verlegt
    R = E.raum("baustelle", 0, T, U, 5.20, "wand_innen", "bretter_boden", stuck=0, sockel=False, vorhang=None)
    E.H.w(to_mesh(dielenfeld(E, 0, 2.75, T, 5.20), "neue_dielen", .001))
    n_ = .014
    o = R.an("B", 1.45)                                                      # Brandwand: x läuft zum Hof hin
    fest(o.neu(-1.02), "farbfeld_brand", lambda b: b.add(farbfeld(3.1, 2.38, 2, farbe, "r", .02)), fase=0, solid=False)
    o = R.an("N", 0)
    fest(o.neu(.01), "farbfeld_hof", lambda b: b.add(farbfeld(2.0, 2.36, 5, farbe, "r", .02)), fase=0, solid=False)
    for x, k in ((2.95, "wand_salon"), (3.27, "wand_eltern"), (3.59, "wand_rosa"), (3.91, "wand_schlaf")):
        fest(o, f"farbprobe_{k}", lambda b: b.add(fetzen(.20, .24, x * 7, k, .0012, None)), x, 0, 1.52, fase=0, solid=False)
    o = R.an("F", 2.45)
    fest(o, "tapetenrest_a", lambda b: b.add(fetzen(1.5, 1.45, 4, "tapete_ranken_rosa")), -.45, 0, 1.30, fase=0, solid=False)
    fest(o, "tapetenrest_b", lambda b: b.add(fetzen(.55, .85, 9, "tapete_damast_gold")), .48, 0, 1.85, fase=0, solid=False)
    fest(o, "putzloch", lambda b: b.add(putzloch(.72, .52, 3)), .46, 0, 1.02, fase=0, solid=False)
    def bahn(b):                                                             # sich lösende Tapetenbahn
        mo.cloth(b, lambda u, v: ((u - .5) * .30, -.004 - .16 * v ** 2.2, -.05 - .55 * v + .10 * v ** 4), 6, 18, "papier")
        mo.cloth(b, lambda u, v: ((u - .5) * .30, -.002 - .16 * v ** 2.2, -.05 - .55 * v + .10 * v ** 4), 6, 18, "tapete_ranken_rosa")
    fest(o, "tapetenbahn", bahn, -.80, 0, 1.55, fase=0, solid=False)
    q = R.frei(4.9, 2.6, "S")
    q = Ort_decke(E, 1.75, 2.7)
    gluehbirne(q, "wein4birne1", .42, 1.1)
    gluehbirne(Ort_decke(E, 5.05, 3.0), "wein4birne2", .42, 1.0)
    # Malerecke
    o = R.frei(1.02, 3.15, "F", n_)
    o.p("wooden_ladder", 0, 0, 0, 90)
    ding(o, "eimer_farbe", eimer(farbe), .62, -.02, 0, .6, 3.0)
    ding(o, "farbwanne", farbwanne(farbe), .62, .46, 0, .3, .5)
    fest(o, "farbrolle", lambda b: rolle(b, farbe), .56, .54, .030, 2.8, 0, False)
    R.frei(1.0, 2.6, "F", n_).fix(piece("malervlies_a", lambda: malervlies(3.3, 1.15, 1), 0), 0, -.25, 0, 0, False)
    fest(R.an("B", 4.55), "rolle_stiel", lambda b: b.add(netz(lambda q: rolle(q, farbe, 1.15)), ort((0, -.16, 1.60)) @ drehen(HALF + .10, "X")), 0, 0, 0, fase=0, solid=False)
    # Abgedecktes Sofa und Tisch
    o = R.an("N", 2.95)
    abdecktuch(o, "staubtuch_sofa", [(-.98, -.86, .98, -.10, .44), (-.98, -.32, .98, -.10, .84), (-1.02, -.86, -.80, -.10, .62), (.80, -.86, 1.02, -.10, .62)], -1.42, -1.34, 1.42, -.03, "stoff_weiss", 0, 0, n_, n=96, seed=2)
    abdecktuch(R.an("S", 4.68), "staubtuch_sessel", [(-.34, -.80, .34, -.16, .42), (-.34, -.34, .34, -.16, .92), (-.36, -.80, -.24, -.16, .60), (.24, -.80, .36, -.16, .60)], -.60, -1.10, .60, -.02, "leinen_natur", 0, 0, 0, n=60, seed=5)
    # Tapeziertisch
    o = R.frei(4.35, 3.05, 78)
    fest(o, "tapeziertisch", tapeziertisch)
    fest(o, "tapetenbahn_tisch", lambda b: b.box(-.52, -.262, .7812, .93, .262, .7820, "tapete_deco_petrol"), fase=0, solid=False)
    fest(o, "tapetenrolle_offen", tapetenrolle(), -.55, 0, .7815, HALF, 0, False)
    ding(o, "tapetenrolle_deco", tapetenrolle(), -.82, -.02, .782, HALF + .1, .6)
    ding(o, "pinsel_a", malerpinsel, .42, -.10, .784, .9, .1)
    ding(o, "krepprolle", krepprolle, .18, .16, .784, 0, .1)
    o.p("industrial_pipe_lamp", .80, .12, .782, 200, an="licht", lz=.24, energie=.5, solid=False)
    o.p("folding_wooden_stool", .15, -.72, 0, 10, mass=3.0)
    # Bodenleger
    o = R.frei(2.75, 1.45, 90)
    fest(o, "dielenpaket", dielenpaket, .0, -.40, 0, fase=.0008)
    o = R.frei(3.0, 2.25, 20)
    ding(o, "schlagklotz", lambda b: b.box(-.09, -.03, 0, .09, .03, .04, "kantholz"), .02, .10, 0, .5, .4, .002)
    ding(o, "hammerliegt", lambda b: (b.tube([(-.15, 0, .016), (.12, 0, .016)], .013, "kiefer", 10), b.box(.11, -.045, .002, .150, .045, .036, "gummi")), .25, -.12, 0, .8, .6)
    ding(o, "zollstock", lambda b: [b.box(-.115, -.016 + i * .0035, 0, .115, -.013 + i * .0035, .016, "lack_gelb") for i in range(9)], -.18, -.10, 0, .3, .1)
    # Baustoffe an der Flurwand
    o = R.an("F", 1.10)
    fest(o, "gipsplatten", gipsplatten, 0, 0, 0, fase=0)
    o = R.an("F", 2.90)
    o.p("cement_bag", 0, -.42, 0, 90, mass=20.0)
    o.p("cement_bag", .02, -.42, .182, 86, mass=20.0)
    ding(o, "moertelkuebel", moertelkuebel, -.10, -1.08, 0, 0, 6.0)
    o.p("trowel_01", .30, -1.02, 0, 40, mass=.3)
    o.p("metal_tool_chest", .84, -.24, 0, 0, mass=12.0)
    baulampe(R.frei(3.30, 3.75, -70, 0), "wein4strahler")
    ding(R.frei(3.95, 4.55, 30), "kabeltrommel", kabeltrommel, 0, 0, 0, 0, 3.0)
    o = R.an("F", 3.55)
    o.p("painted_wooden_stool", 0, -.26, 0, 4)
    o.p("boombox", 0, -.24, .582, 0, an="klang:radio", scale=.66, solid=False)
    # Flur
    R = E.raum("flur", 0, 5.34, U, 7.30, "wand_innen", "bretter_boden", stuck=0, sockel=False)
    gluehbirne(Ort_decke(E, U - 1.6, 6.32), "wein4flur1", .36, .9)
    gluehbirne(Ort_decke(E, 1.7, 6.32), "wein4flur2", .36, .9)
    R.frei(4.9, 6.35, "F").fix(piece("malervlies_flur_a", lambda: malervlies(.95, 3.0, 4), 0), 0, 0, 0, 0, False)
    R.frei(2.0, 6.45, "F").fix(piece("malervlies_flur_b", lambda: malervlies(.95, 2.9, 7), 0), 0, 0, 0, .04, False)
    o = R.an("S", 1.75)
    fest(o.neu(-1.6), "farbfeld_flur", lambda b: b.add(farbfeld(2.6, 2.36, 8, "wand_salon", "l", .02)), fase=0, solid=False)
    def alte_tuer(b):
        q = panel_door(.82, 2.05, "lack_creme", ((.18, .46, .78), 0)[0], glazed=0)
        b.add(q, ort((-.41, -.36, .003)) @ drehen(-.150, "X"))
        q = panel_door(.82, 2.05, "lack_weiss", ((.36,), 1)[0], glazed=1)
        b.add(q, ort((-.35, -.44, .003)) @ drehen(-.150, "X"))
    fest(o, "alte_tueren", alte_tuer, .10, 0, 0)
    o = R.an("B", 6.0)
    o.p("trashbag", .0, -.36, 0, 20, mass=2.0)
    o.p("trashbag", .58, -.40, 0, 130, mass=2.0, scale=.9)
    R.an("B", 6.95).p("wooden_broom", 0, -.10, 0, 0, solid=False)
    o = R.an("N", 1.3)
    for i in range(2):
        o.p("cardboard_box_01", -.35 + i * .50, -.24, 0, 92 - i * 6, mass=4.0, scale=.92)
    o.p("cardboard_box_01", -.10, -.24, .314, 80, mass=3.0, scale=.85)
    garderobe(R.an("S", 4.05), .7, 2, 2)
    schuhe(R.an("S", 4.05), "leder", 0, -.2)
    # Fertiges Zimmer
    R = E.raum("fertig", 0, 7.44, B - .02, Y1, "wand_salon", "parkett_eiche", stuck=.10, stoff="leinen_senf", gardine=True, waende={"B": "tapete_deco_petrol"})
    R.lampe("decke")
    bett(R.an("B", 9.85), 1.6, "eiche", "stoff_senf", tisch="side_table_01", lampe=False)
    tischlampe(R.an("B", 9.85), "wein4nacht1", 1.18, -.24, .552, "stoff")
    R.an("B", 9.85).p("alarm_clock_01", -1.10, -.26, .552, 14, mass=.3)
    buchstapel(R.an("B", 9.85), 3, -1.26, -.24, .552, 3)
    R.bild("B", 9.85, 1.72, "gemaelde_6", .62, .78)
    rt = R.frei(2.75, 9.4)
    rt.fix(piece("rundteppich_neu", lambda: ki.rundteppich(1.0, ("wolle_creme", "wolle_taube", "wolle_creme", "wolle_senf")), 0), 0, 0, 0, 0, False)
    R.an("F", 10.45).p("mid_century_lounge_chair", -.0, -.68, 0, -24, scale=.88)
    stehlampe(R.an("F", 11.10), "wein4steh", .0, -.30, 1.55)
    R.an("F", 9.05).p("drawer_cabinet", 0, -.27, scale=.92)
    R.an("F", 9.05).p("potted_plant_04", -.25, -.24, 1.735, 0, solid=False)
    o = R.an("S", 1.3)
    o.p("modern_wooden_cabinet", 0, -.28, scale=.82)
    fernseher(o, 1.05, wandhoch=1.25)
    o.p("cassette_player", -.70, -.26, .566, 0, solid=False)
    o.p("ceramic_vase_01", .74, -.26, .566, 0, mass=.8, scale=.8)
    R.an("S", 2.72).p("potted_plant_02", 0, -.38, 0, 30, scale=.9)
    # Bad: benutzbar, Fliesen erst zur Hälfte
    R = E.raum("bad", B + .12, 7.44, U, Y1, "putz_grau", "boden_terrazzo", stuck=0, sockel=False, vorhang="rollo", stoff="stoff_weiss", heizung=False)
    R.lampe(energie=1.0, reichweite=4.5)
    def fliesen(l, stufen, seed):
        def f(b):
            r = random.Random(seed)
            n = round(l / .205)
            for i in range(n):
                for k in range(7 if i < n - stufen else max(0, 7 - 1 - (i - (n - stufen)) * 1)):
                    b.box(i * .205 + .0015, -.009, .01 + k * .205, i * .205 + .2035, 0, .01 + k * .205 + .202, "porzellan" if k == 5 else "k_nebel")
        return f
    fest(R.an("N", B + .14), "badfliesen_n", fliesen(2.05, 0, 1), fase=.0012, solid=False)
    fest(R.an("F", Y1 - .01), "badfliesen_f", fliesen(3.9, 5, 2), fase=.0012, solid=False)
    wanne(R.an("N", (B + .12 + U) / 2 - .06))
    waschbecken(R.an("F", 9.75).neu(0, -.01), spiegel=False)
    fest(R.an("F", 9.75), "notspiegel", lambda b: (b.box(-.18, -.018, 0, .18, -.012, .50, "spiegel"),), z=1.40, fase=0, solid=False)
    wc(R.an("F", 8.95).neu(0, -.01))
    o = R.an("B", 8.75)
    for i, x in enumerate((-.12, .12, .36)):
        ding(o, f"fliesenstapel_{(9, 6, 11)[i]}", lambda b: fliesenstapel(b, (9, 6, 11)[i], "x"), x, -.16, 0, .05 * i, 3.0)
    o.p("cement_bag", .95, -.28, 0, 0, mass=20.0, scale=.9)
    ding(o, "eimer_kleber", eimer("boden_beton", True, "k_ziegel"), .10, -.52, 0, 2.0, 3.0)
    handtuch(R.an("B", 10.3), "stoff_senf")
    # Küche: frisch montiert
    R = E.raum("kueche", K0, T, K1, 5.86, "wand_innen", "boden_beton", stuck=0, sockel=False, vorhang=None)
    gluehbirne(Ort_decke(E, K0 + 1.2, 1.9), "wein4kueche1", .36, 1.0)
    gluehbirne(Ort_decke(E, K0 + 1.35, 4.3), "wein4kueche2", .36, .9)
    kueche(R.an("F", 4.45), "k_taube", "eiche", "fliesen", "emaille_mint", "l", deko=False)
    fest(R.an("B", 1.3).neu(-.85), "farbfeld_kueche", lambda b: b.add(farbfeld(2.4, 2.36, 12, "wand_sonne", "r", .02)), fase=0, solid=False)
    k = R.an("F", 4.45)
    k.p("vintage_electric_kettle", .82, -.3, .905, 40, mass=1.0)
    ding(k, "eimer_zu", eimer("wand_sonne", False, "k_senf"), 2.08, -.32, .902, 1.0, 3.0)
    k.p("tea_set_01", .98, -.18, .905, 0, only=["cup_small_01"], mass=.2)
    o = R.an("B", 2.05, .40)
    def bocktisch(b):                                                        # Türblatt auf zwei Böcken
        b.box(-.80, -.36, .735, .80, .36, .775, "kiefer")
        for s in (-1, 1):
            b.box(s * .52 - .03, -.34, .655, s * .52 + .03, .34, .735, "kantholz")
            for q in (-1, 1):
                for e_ in (-1, 1):
                    b.tube([(s * .52 + e_ * .015, q * .27, .68), (s * .52 + e_ * .16, q * .33, 0)], .017, "kantholz", 4)
            b.box(s * .52 - .11, -.012 - .28, .24, s * .52 + .11, .012 - .28, .29, "kantholz")
    fest(o, "bocktisch", bocktisch)
    o.p("cardboard_box_01", -.45, .0, .776, 10, mass=1.0, scale=.62)
    o.p("wooden_bowl_01", .30, .05, .776, 0, mass=.5)
    o.p("croissant", .30, .05, .800, 40, solid=False)
    o.p("modified_thermos", .02, -.12, .776, 60, mass=.6)
    papiere(o, .52, -.05, .776, 3, 5, .10, .06)
    for x in (-.28, .34):
        o.p("wooden_stool_01", x, -.60, 0, x * 90, mass=3.0)
    o = R.an("N", K0 + .72)
    o.p("cardboard_box_01", -.24, -.30, 0, 0, mass=4.0)
    o.p("cardboard_box_01", .26, -.32, 0, 12, mass=4.0)
    o.p("cardboard_box_01", 0, -.30, .342, -6, mass=4.0)


def Ort_decke(E, u, y):
    """Ort unter der Decke."""
    from stockwerke import Ort
    return Ort(E.H, E.x(u), y, E.zt, 0)


# ---- Schneiderei ---------------------------------------------------------------------------------------------
def naehtisch(o, sitz=True):
    """Tretnähmaschine auf gusseisernem Gestell; das Handrad dreht und rattert, zwei Schubladen. Näherin sitzt bei -y."""
    def f(b):
        b.prism(ki.rrect(-.48, -.23, .48, .23, .03), [], .735, .770, plan(), "eiche_dunkel")
        b.box(-.285, -.17, .690, .285, .17, .735, "eiche_dunkel")
        for s in (-1, 1):                                                    # Kästen für die Schubladen
            x0, x1 = sorted((s * .47, s * .29))
            b.box(x0, -.20, .56, x0 + .012, .20, .735, "eiche_dunkel"); b.box(x1 - .012, -.20, .56, x1, .20, .735, "eiche_dunkel")
            b.box(x0, -.20, .548, x1, .20, .560, "eiche_dunkel"); b.box(x0 + .012, .188, .56, x1 - .012, .20, .735, "eiche_dunkel")
            X = s * .33                                                      # Seitenteil: Gusseisen mit Ranken
            for y0, y1 in ((-.19, -.10), (.19, .10)):
                b.tube(ki.fein([(X, y0 * 1.15, .012), (X, y0 * 1.02, .06), (X, y1 * .55, .26), (X, y1 * .75, .44), (X, y0 * .95, .52), (X, y0, .549)], 5), .013, "schmiedeeisen", 8)
                b.tube([(X, y0 * 1.15 - .02 * math.copysign(1, y0), .008), (X, y0 * 1.15 + .02 * math.copysign(1, y0), .008)], .015, "schmiedeeisen", 8)
            b.box(X - .008, -.19, .530, X + .008, .19, .549, "schmiedeeisen")
            for q in (-1, 1):
                for r_, zc, a0 in ((.052, .52, 0), (.040, .36, 2.0), (.032, .17, 4)):
                    b.tube([(X, q * (.055 + (r_ * (1 - i / 34)) * math.cos(a0 + i * .36) * .9), zc + (r_ * (1 - i / 34)) * math.sin(a0 + i * .36)) for i in range(30)], .0048, "schmiedeeisen", 5)
        b.tube([(-.33, .10, .10), (.33, .10, .10)], .011, "schmiedeeisen", 8)
        b.tube([(-.33, 0, .27), (.33, 0, .27)], .010, "schmiedeeisen", 8)
        c = MeshBuilder()                                                    # Schwungrad mit Riemen
        c.tube([(.145 * math.cos(TAU * i / 36), .145 * math.sin(TAU * i / 36), 0) for i in range(37)], .010, "schmiedeeisen", 8)
        for i in range(5):
            c.tube([(0, 0, 0), (.145 * math.cos(TAU * i / 5), .145 * math.sin(TAU * i / 5), 0)], .006, "schmiedeeisen", 6)
        c.lathe([(.024, -.02), (.024, .02)], 0, 0, "schmiedeeisen", 14)
        b.add(c, ort((.29, .02, .34)) @ drehen(HALF, "Y"))
        for y in (-.125, .165):
            b.tube([(.29, y, .34), (.275, .02 + (y - .02) * .42, .84)], .003, "leder", 6)
        q = MeshBuilder()                                                    # Trittplatte mit Gitter
        frame_rect(q, -.17, -.13, .17, .13, .016, -.006, .006, "schmiedeeisen")
        for i in range(9):
            q.box(-.15 + i * .036, -.005, -.12, -.142 + i * .036, .005, .12, "schmiedeeisen")
        for i in range(4):
            q.box(-.16, -.004, -.085 + i * .055, .16, .004, -.078 + i * .055, "schmiedeeisen")
        b.add(q, ort((0, -.01, .105)) @ drehen(HALF - .22, "X"))
    fest(o, "naehtisch", f, fase=0)
    def lade(b):
        b.box(.002, -.016, .002, .150, 0, .150, "eiche_dunkel")
        b.sweep(rect(.022, .024, .130, .128), [(0, .015), (0, .022), (.008, .024), (.016, .016), (.016, .015)], front(), "eiche_dunkel", closed=True)
        quer(b, [(.005, 0), (.005, .012), (.011, .018), (.009, .026), (.001, .028)], ort((.076, -.020, .076)) @ drehen(HALF, "X"), "messing", 14)
        b.box(.008, 0, .008, .014, .33, .11, "eiche"); b.box(.138, 0, .008, .144, .33, .11, "eiche"); b.box(.014, .324, .008, .138, .33, .11, "eiche"); b.box(.014, 0, .008, .138, .324, .014, "eiche")
        r = random.Random(3)
        for i in range(12):
            garn(b, .030 + (i % 4) * .030, .05 + (i // 4) * .06, .015, r.choice(ki.KF + ("lack_rot", "lack_blau", "papier")), .8)
    for x in (-.457, .305):
        teil(o, "naehlade", lade, x, -.20, .566, ("zug", 24), .001)
    q = o.neu(.02, .03, .770)
    m, g = "lack_schwarz", "schriftgold"
    def masch(b):
        b.prism(ki.rrect(-.205, -.088, .205, .088, .012), [], 0, .032, plan(), m)
        b.sweep(ki.rrect(-.196, -.079, .196, .079, .010), [(0, .0322), (0, .0330), (.003, .0330), (.003, .0322)], plan(), g, closed=True)
        b.box(-.170, -.060, .032, -.110, .062, .0332, "edelstahl")
        b.box(-.150, -.012, .0332, -.130, .010, .0338, "lack_grau")
        ell = lambda cx, cy, cz, rx, ry, ax: [((cx, cy + rx * math.cos(TAU * k / 20), cz + ry * math.sin(TAU * k / 20)) if ax == "x" else (cx + rx * math.cos(TAU * k / 20), cy + ry * math.sin(TAU * k / 20), cz)) for k in range(20)]
        loft(b, [ell(.125, .010, .030, .052, .050, "z"), ell(.125, .010, .045, .040, .040, "z"), ell(.125, .010, .090, .030, .032, "z"), ell(.125, .010, .160, .032, .034, "z"), ell(.122, .010, .205, .034, .034, "z")], m)
        loft(b, [ell(.150, .010, .218, .030, .030, "x"), ell(.140, .010, .218, .036, .036, "x"), ell(.100, .010, .219, .036, .034, "x"), ell(.040, .010, .216, .028, .025, "x"), ell(-.040, .010, .214, .025, .022, "x"), ell(-.100, .010, .212, .027, .027, "x"), ell(-.140, .010, .205, .030, .038, "x"), ell(-.160, .010, .200, .028, .036, "x")], m)
        b.box(-.160, -.018, .125, -.122, .036, .205, m)
        b.prism(ki.rrect(-.014, .118, .034, .228, .012), [], -.163, -.160, lambda u, v, d: (d, u, v), "edelstahl")
        b.tube([(-.140, .008, .125), (-.140, .008, .060)], .0045, "edelstahl", 10)
        b.tube([(-.140, .008, .060), (-.140, .008, .036)], .0011, "edelstahl", 6)
        b.tube([(-.148, .020, .125), (-.148, .020, .046)], .0035, "edelstahl", 8)
        b.box(-.156, -.014, .0342, -.143, .020, .0368, "edelstahl"); b.box(-.137, -.014, .0342, -.126, .020, .0368, "edelstahl")
        b.tube([(-.145, .02, .040), (-.145, .01, .046), (-.142, .0, .037)], .003, "edelstahl", 6)
        quer(b, [(.012, 0), (.013, .003), (.004, .006), (.004, .010), (.011, .013), (.001, .015)], ort((-.120, -.020, .165)) @ drehen(HALF, "X"), "edelstahl", 18)
        quer(b, [(.017, 0), (.017, .003), (.011, .005), (.001, .006)], ort((.125, -.023, .120)) @ drehen(HALF, "X"), g, 22)
        for s in (-1, 1):                                                    # Goldranken auf Arm und Fuß
            b.tube([(.10 - i * .010, .010 + s * (.0355 - .00068 * i), .2155 + .006 * math.sin(i * .9)) for i in range(17)], .0011, g, 4)
        for i in range(4):
            b.tube([(-.08 + i * .06 + .018 * (1 - k / 18) * math.cos(k * .55), -.060 + .012 * (1 - k / 18) * math.sin(k * .55), .0326) for k in range(16)], .0009, g, 4)
        garn(b, .060, .012, .244, "lack_rot", 1.0)
        garn(b, .100, .012, .252, "papier", .9)
        b.tube([(.060, .012, .272), (-.02, -.012, .246), (-.105, -.020, .236), (-.122, -.034, .175), (-.139, -.024, .130), (-.140, .004, .062)], .0006, "lack_rot", 4)
        mo.cloth(b, lambda u, v: (-.235 + .20 * u, -.20 + .30 * v, .0345 - (.034 + .10 * max(0, .25 - v) if v < .30 else 0) + .004 * math.sin(u * 14 + v * 9) * (v < .3)), 14, 24, "stoff_ziegel")
    fest(q, "naehmaschine", masch, fase=0, solid=False)
    def rad(b):
        quer(b, [(.010, -.008), (.030, -.006), (.050, -.010), (.060, -.008), (.062, 0), (.060, .008), (.050, .010), (.026, .004), (.022, .014), (.012, .018), (.001, .019)], drehen(HALF, "Y"), "edelstahl", 36)
        b.tube([(.004, .044, .0), (.036, .044, .0)], .006, m, 10)
    n = teil(q, "naehrad", rad, .166, .010, .218, ("kipp", 350), 0)
    q.geraet("klang", n, 0, 0, .1, datei="tippen")


def garn(b, x, y, z, m, k=1.0, n=14):
    """Garnrolle, 3 cm hoch."""
    b.lathe([(.0088 * k, .004 * k + z), (.0098 * k, .010 * k + z), (.0098 * k, .024 * k + z), (.0088 * k, .029 * k + z)], x, y, m, n)
    for a in (0, .029):
        b.lathe([(.0112 * k, (a) * k + z), (.0112 * k, (a + .004) * k + z)], x, y, "kiefer", n)


def garnbrett(b, spalten=14, reihen=7, w=1.0, hh=.66):
    frame_rect(b, -w / 2, 0, w / 2, hh, .03, -.03, 0, "eiche_dunkel")
    b.box(-w / 2 + .03, -.010, .03, w / 2 - .03, 0, hh - .03, "kiefer")
    r = random.Random(5)
    for k in range(reihen):
        m = ("lack_rot", "k_ziegel_hell", "k_senf", "papier", "k_salbei", "k_taube", "k_nacht")[k % 7]
        for i in range(spalten):
            x, z = -w / 2 + .075 + i * (w - .15) / (spalten - 1), .070 + k * .086
            if r.random() < .06:
                b.tube([(x, -.008, z), (x, -.06, z + .010)], .0022, "kiefer", 5)
                continue
            q = MeshBuilder()
            q.lathe([(.022, 0), (.022, .004), (.018, .007), (.0195, .013), (.0195, .037), (.018, .043), (.022, .046), (.022, .050), (.004, .050)], 0, 0, m if r.random() < .8 else "lack_schwarz", 10)
            b.add(q, ort((x, -.012, z)) @ drehen(HALF + .15, "X"))


def bueste(kleid=None, seed=0):
    """Schneiderbüste auf Drechselfuß, 1,58 m; kleid: None, 'abend', 'jacke'."""
    K = [(.80, .168, .118, 0), (.86, .178, .128, .004), (.94, .166, .118, .004), (1.02, .132, .098, 0), (1.07, .122, .092, 0), (1.14, .138, .102, -.004), (1.22, .158, .124, -.014), (1.28, .160, .118, -.010), (1.35, .172, .088, 0), (1.40, .165, .068, .006), (1.435, .115, .055, .010), (1.455, .062, .052, .012), (1.50, .054, .052, .008), (1.53, .056, .054, .006)]
    R = lambda z, rx, ry, y, d=0.0, n=40: ellipse_ring(0, y, rx + d, ry + d, z, 2.25, n)
    def f(b):
        for i in range(3):
            a = TAU * i / 3 + .5
            b.tube(ki.fein([(0, 0, .30), (.08 * math.cos(a), .08 * math.sin(a), .20), (.20 * math.cos(a), .20 * math.sin(a), .06), (.25 * math.cos(a), .25 * math.sin(a), .014)], 5), .016, "eiche_dunkel", 10)
        b.lathe([(.022, .20), (.034, .26), (.024, .34), (.030, .40), (.018, .46), (.016, .62), (.026, .66), (.018, .72), (.018, .82)], 0, 0, "eiche_dunkel", 18)
        loft(b, [R(*k) for k in K], "stoff_leinen" if kleid != "abend" else "leinen_natur")
        b.lathe([(.056, 1.528), (.050, 1.545), (.012, 1.556), (.012, 1.575), (.020, 1.590), (.014, 1.606), (.002, 1.612)], 0, .006, "eiche_dunkel", 20)
        for a in (0, HALF, math.pi, -HALF):                                  # Teilungsnähte
            pts = []
            for z, rx, ry, y in K:
                c, s = math.cos(a), math.sin(a)
                pts.append(((rx + .001) * c, y + (ry + .001) * s, z))
            b.tube(ki.fein(pts, 2), .0016, "lack_schwarz" if kleid is None else "stoff_leinen", 4)
        if kleid == "abend":
            m = "samt_rot"
            loft(b, [R(*k, .005) for k in K[2:8]], m, False, False)
            def rock(u, v):
                a = TAU * u
                e = .205 + .16 * v ** 1.1
                w = 1 + .13 * v ** .8 * math.sin(11 * a + 1.5 * math.sin(3 * a)) + .05 * v * math.sin(23 * a)
                return e * w * .92 * math.cos(a) * (1 - .20 * (1 - v) ** 6), .02 * v + e * w * .80 * math.sin(a) * (1 - .28 * (1 - v) ** 6), 1.045 - 1.02 * v
            mo.cloth(b, rock, 110, 14, m)
            mo.cloth(b, lambda u, v: rock(1 - u, v), 110, 14, m)
            b.tube([(.137 * math.cos(TAU * i / 40), .103 * math.sin(TAU * i / 40), 1.045) for i in range(41)], .009, "schriftgold", 6)
            for s in (-1, 1):
                b.tube(ki.fein([(s * .085, -.118, 1.262), (s * .105, -.085, 1.36), (s * .10, .0, 1.425), (s * .09, .065, 1.36), (s * .07, .098, 1.27)], 5), .007, m, 6)
        elif kleid == "jacke":
            m = "stoff_taube"
            J = [(.80, .186, .134, 0)] + [(z, rx + .012, ry + .012, y) for z, rx, ry, y in K[1:11]]
            loft(b, [R(*k) for k in J], m, False, False)
            for s in (-1, 1):                                                # Revers, Ärmel, Tasche
                b.prism([(s * .004, 1.10), (s * .070, 1.30), (s * .055, 1.40), (s * .030, 1.42), (s * .018, 1.30)][::s], [], 0, .006, lambda u, v, d: (u, -.120 - .020 * math.exp(-((v - 1.22) / .09) ** 2) + .55 * max(0, v - 1.28) - d, v), m)
                def arm(u, v, s=s):
                    a = -TAU * u
                    r_ = .060 - .018 * v
                    return s * (.182 + .055 * v) + r_ * math.cos(a), -.01 - .04 * v + r_ * .95 * math.sin(a), 1.385 - .50 * v + (.030 * math.cos(a) * -s * (1 - v))
                mo.cloth(b, arm, 18, 12, m)
                b.box(min(s * .055, s * .125), -.146, .955, max(s * .055, s * .125), -.128, .975, m)
            for i in range(3):
                quer(b, [(.010, 0), (.010, .003), (.002, .004)], ort((.012, -.126 - .008 * i % .01, .98 + i * .06)) @ drehen(HALF, "X"), "messing", 14)
            b.tube([(-.10, -.119, 1.32), (-.02, -.130, 1.12), (.03, -.132, .86)], .0012, "papier", 4)
    return f


def stoffrolle(b, M, m, l=.92, r=.050, n=14):
    q = MeshBuilder()
    q.lathe([(r * .30, -l / 2 - .03), (r * .30, -l / 2), (r, -l / 2), (r, l / 2), (r * .30, l / 2), (r * .30, l / 2 + .03)], 0, 0, m, n)
    q.lathe([(r * .28, -l / 2 - .032), (r * .28, l / 2 + .032)], 0, 0, "kork", 10)
    for s in (-1, 1):
        for k in (.5, .7, .88):
            q.tube([(r * k * math.cos(TAU * i / 14), r * k * math.sin(TAU * i / 14), s * (l / 2 + .0006)) for i in range(15)], .0012, "lack_grau", 3)
    b.add(q, M @ drehen(HALF, "Y"))


STOFFE = ("stoff_rot", "stoff_taube", "stoff_senf", "stoff_salbei", "stoff_ziegel", "leinen_nacht", "leinen_natur", "stoff_ocker", "samt_rot", "stoff_leinen", "leinen_taube", "stoff_weiss", "stoff_sterne", "wolle_salbei", "wolle_taube", "wolle_senf", "markise_b", "floral")


def stoffregal(w=2.12, hh=2.25, d=.42, n=5, m="eiche", seed=1):
    """Regal voller Stoffballen: liegende Rollen und gefaltete Bahnen."""
    b, r = MeshBuilder(), random.Random(seed)
    b.add(la.wall_shelf(w, hh, d, m, n, .10, False), ort((-w / 2, 0, 0)))
    p = (w - .028) / 2
    z_ = la.levels(hh, n, .10)
    for i, z in enumerate(z_):
        for k in range(2):
            cx = -w / 2 + .014 + (k + .5) * p
            if (i + k) % 3 == 1:                                             # gefaltete Stoffe
                for s in (-1, 0, 1):
                    q = z + .001
                    while q < z + (hh - .10) / n - .11:
                        t_ = r.uniform(.022, .045)
                        l = .145 + r.uniform(-.006, .006)
                        y0 = -d + .035 + r.uniform(0, .02)
                        b.prism([(y0 + .012, q), (y0, q + t_ * .3), (y0, q + t_ * .7), (y0 + .012, q + t_), (-.05, q + t_), (-.05, q)], [], cx + s * .315 - l, cx + s * .315 + l, side(), r.choice(STOFFE[:-1]))
                        q += t_ + .001
            else:
                rr = .054
                for lage, y in ((0, -.10), (0, -.21), (0, -.32), (1, -.155), (1, -.265), (2, -.21)):
                    if lage == 2 and r.random() < .5:
                        continue
                    stoffrolle(b, ort((cx + r.uniform(-.015, .015), y, z + rr + lage * rr * 1.75)), r.choice(STOFFE[:-1]), .88, rr - .001)
    return b


def zuschneidetisch(o, l=2.10, w=1.05):
    def f(b):
        X, Y = l / 2, w / 2
        b.box(-X, -Y, .875, X, Y, .915, "eiche")
        b.box(-X + .05, -Y + .05, .80, X - .05, Y - .05, .875, "lack_salbei")
        for sx in (-1, 1):
            for sy in (-1, 1):
                x, y = sx * (X - .09), sy * (Y - .09)
                b.box(x - .035, y - .035, 0, x + .035, y + .035, .80, "lack_salbei")
        b.box(-X + .08, -Y + .08, .22, X - .08, Y - .08, .245, "eiche")
        r = random.Random(8)
        for i in range(7):
            stoffrolle(b, ort((-.42 + (i % 2) * .02, -.30 + i * .10, .30)), STOFFE[(i * 5 + 3) % 17], .95, .048)
        for k in range(2):
            z = .246
            for i in range(6):
                t_ = r.uniform(.025, .05)
                b.box(.28 + k * .36, -.28, z, .58 + k * .36, .25 + r.uniform(-.03, .03), z + t_, STOFFE[(i * 3 + k * 7) % 17])
                z += t_ + .001
        for i in range(int(l * 20) - 1):                                     # Messingmaß an der Kante
            x = -X + .05 * (i + 1)
            b.box(x - .0006, -Y + .001, .9150, x + .0006, -Y + (.022 if i % 2 else .034), .9156, "messing")
    fest(o, f"zuschneidetisch_{l}", f)
    def auflage(b):
        mo.cloth(b, lambda u, v: (-.98 + 1.55 * u, -.44 + 1.02 * v, .9165 + .0025 * abs(noise.noise(Vector((u * 6, v * 5, 2)))) if v < .93 else .9165 - (v - .93) * 4.2 + 0), 24, 28, "wolle_taube")
        S = [[(0, 0), (.30, .02), (.34, .20), (.26, .34), (.17, .30), (.09, .36), (.02, .30)], [(0, 0), (.52, .05), (.54, .22), (.30, .26), (.02, .20)], [(0, 0), (.22, 0), (.26, .10), (.11, .17), (-.03, .11)]]
        for i, (x, y, a) in enumerate(((-.90, -.36, .05), (-.48, -.34, .0), (-.86, .06, -.08), (-.28, .02, .12), (.16, -.30, .5))):
            q = MeshBuilder()
            s = S[i % 3]
            q.prism(s, [], .0005, 0, plan(), "papier_creme")
            q.tube([(*p_, .0008) for p_ in s + s[:1]], .0012, "lack_schwarz", 4)
            c = (sum(p_[0] for p_ in s) / len(s), sum(p_[1] for p_ in s) / len(s))
            q.tube([(c[0] - .06, c[1], .0008), (c[0] + .06, c[1], .0008)], .0010, "lack_rot", 4)
            for p_ in s[::2]:
                x_, y_ = p_[0] * .9 + c[0] * .1, p_[1] * .9 + c[1] * .1
                q.tube([(x_, y_, .001), (x_ + .006, y_ + .004, .010)], .0006, "edelstahl", 4)
                ki.ball(q, x_ + .006, y_ + .004, .011, .0028, .0028, .0028, ("lack_rot", "lack_blau", "lack_gelb")[i % 3], 8)
            b.add(q, ort((x, y, .9205)) @ drehen(a))
        b.tube(ki.fein([(.45, -.40, .919), (.62, -.25, .919), (.80, -.34, .919), (.92, -.15, .919), (.78, .02, .919), (.60, .06, .919), (.70, .24, .919), (.95, .28, .919)], 6), .0032, "lack_gelb", 4)
        b.box(-.20, .30, .9195, .40, .335, .923, "kiefer")
    fest(o, "zuschnitt", auflage, fase=0, solid=False)
    ding(o, "stoffschere", schere, .60, -.12, .917, .9, .3)
    ding(o, "nadelkissen", lambda b: (loft(b, [ellipse_ring(0, 0, .040 * k, .040 * k, z, 2, 24) for k, z in ((.7, 0), (1, .010), (1, .020), (.75, .036), (.1, .041))], "samt_rot"), [(b.tube([(.024 * math.cos(i), .024 * math.sin(i), .034), (.038 * math.cos(i), .038 * math.sin(i), .056)], .0006, "edelstahl", 4), ki.ball(b, .038 * math.cos(i), .038 * math.sin(i), .057, .003, .003, .003, ("lack_gelb", "lack_blau", "papier")[i % 3], 8)) for i in range(9)]), .82, .10, .917, 0, .1)
    ding(o, "schneiderkreide", lambda b: b.prism([(-.025, -.02), (.025, -.02), (.03, 0), (0, .03), (-.03, 0)], [], 0, .007, plan(), "papier"), .42, .16, .917, .4, .1, .002)


def schere(b, l=.27):
    for s in (-1, 1):
        q = MeshBuilder()
        z = .0065 if s > 0 else .0015
        q.prism([(-.004, 0), (.011, 0), (.010, l * .30), (.0015, l * .62), (-.004, l * .60)], [], z, z + .004, plan(), "edelstahl")
        q.prism([(-.006, 0), (.010, 0), (.004, -.03), (-.018, -.05), (-.024, -.04)], [], z, z + .006, plan(), "lack_schwarz")
        q.tube([(-.030 + .019 * math.cos(TAU * i / 20), -.075 + .032 * math.sin(TAU * i / 20), .0075) for i in range(21)], .0055, "lack_schwarz", 8)
        M = Matrix.Scale(s, 4, (1, 0, 0)) @ drehen(-.16)
        b.add(q, M)
    b.lathe([(.006, .010), (.006, .0135), (.001, .0145)], 0, 0, "messing", 14)


def klappspiegel(o, hh=1.92):
    """Dreiteiliger Anprobespiegel, die Flügel schwenken. Rückseite y = 0."""
    fuss = lambda b: (la_spiegel(b, .72, hh), [b.box(s * .30 - .03, -.20, 0, s * .30 + .03, .0, .05, "eiche_dunkel") for s in (-1, 1)])
    def la_spiegel(b, w, h_):
        b.box(-w / 2 + .03, -.026, .10, w / 2 - .03, -.018, h_ - .05, "spiegel")
        b.box(-w / 2 + .01, -.018, .05, w / 2 - .01, 0, h_, "eiche_dunkel")
        frame_rect(b, -w / 2, .05, w / 2, h_, .05, -.040, -.002, "eiche_dunkel")
        b.sweep([(w / 2, h_), (-w / 2, h_)], [(0, 0), (0, .045), (-.03, .055), (-.045, .03), (-.045, 0)], front(), "eiche_dunkel")
    fest(o, "anprobe_mitte", fuss, 0, -.10)
    for s in (-1, 1):
        def fl(b, s=s):
            q = MeshBuilder()
            la_spiegel(q, .46, hh - .02)
            b.add(q, ort((s * .235, 0, .01)))
            for z in (.35, 1.5):
                b.tube([(0, -.02, z), (0, -.02, z + .09)], .008, "messing", 10)
        teil(o, f"anprobe_fluegel_{s}", fl, s * .365, -.10, 0, ("dreh", s * -45), rot=-.38 * s)


def anprobepodest(b, r=.52):
    b.lathe([(r, 0), (r, .16), (r + .012, .165), (r + .012, .178), (r, .185)], 0, 0, "eiche_dunkel", 48)
    b.lathe([(r - .02, .186), (r - .025, .192), (.001, .192)], 0, 0, "samt_rot", 48)
    for i in range(24):
        a = TAU * i / 24
        ki.ball(b, (r - .012) * math.cos(a), (r - .012) * math.sin(a), .189, .006, .006, .004, "messing", 8)


def kabinenvorhang(o, w=2.2, z=2.35, m="samt_rot"):
    """Schiene mit zwei schweren Vorhängen, die sich zuziehen lassen; Ursprung Mitte."""
    def f(b):
        b.tube([(-w / 2, 0, z), (w / 2, 0, z)], .015, "messing", 12)
        for s in (-1, 1):
            ki.ball(b, s * (w / 2 + .02), 0, z, .028, .028, .028, "messing", 16)
            b.tube([(s * (w / 2 - .06), 0, z), (s * (w / 2 - .06), .10, z)], .009, "messing", 8)
            quer(b, [(.030, 0), (.028, .006), (.010, .010)], ort((s * (w / 2 - .06), .10, z)) @ drehen(HALF, "X"), "messing", 18)
    fest(o, f"kabinenstange_{w}", f, fase=0, solid=False)
    for s in (-1, 1):
        me = piece(f"kabinenschal_{m}_{z}_{s}", lambda: ki._schal(z - .05, m, 8 + s, s), 0)
        o.move(me, s * (w / 2 - .02), 0, z - .02, ("vorhang", round((w / 2) / .34 * 100)))


def kleiderstange(b, l=1.30, seed=0, stuecke=9, hh=1.62):
    for s in (-1, 1):
        b.tube([(s * l / 2, 0, .06), (s * l / 2, 0, hh)], .013, "messing", 12)
        b.tube([(s * l / 2, -.24, .06), (s * l / 2, .24, .06)], .013, "messing", 12)
        for y in (-.22, .22):
            quer(b, [(.008, -.012), (.028, -.012), (.028, .012), (.008, .012)], ort((s * l / 2, y, .030)) @ drehen(HALF, "Y"), "gummi", 16)
    b.tube([(-l / 2 - .03, 0, hh), (l / 2 + .03, 0, hh)], .013, "messing", 12)
    b.tube([(-l / 2, 0, .16), (l / 2, 0, .16)], .009, "messing", 10)
    r = random.Random(seed)
    for i in range(stuecke):
        x = -l / 2 + .12 + i * (l - .24) / (stuecke - 1) + r.uniform(-.012, .012)
        m, lang, a = r.choice(STOFFE[:-1]), r.uniform(.62, 1.15), r.uniform(-.10, .10)
        q = MeshBuilder()
        q.tube([(0, 0, .012), (.010, 0, .020), (0, 0, .032), (-.012, 0, .015), (0, 0, -.01), (0, 0, -.055)][::-1], .0022, "edelstahl", 5)
        q.tube(ki.fein([(0, -.205, -.115), (0, -.09, -.070), (0, 0, -.055), (0, .09, -.070), (0, .205, -.115)], 3), .008, "kiefer", 7)
        def kl(u, v, m=m, lang=lang, i=i):
            w_ = -TAU * u
            b_ = .055 + .165 * min(1, v * 7) ** .6 - .045 * math.exp(-((v * lang - .42) / .12) ** 2) + (.05 * v if lang > .85 else 0)
            t_ = .012 + .030 * min(1, v * 5) * (1 + .35 * math.sin(6 * w_ + i) * v)
            return t_ * math.cos(w_), b_ * math.sin(w_) * (1 + .04 * math.sin(9 * w_ + i) * v), -.055 - .07 * min(1, abs(math.sin(w_)) * b_ / .20) * (1 - v) - lang * v
        mo.cloth(q, kl, 28, 14, m)
        b.add(q, ort((x, 0, hh)) @ drehen(a))


def buegelbrett(o):
    def f(b):
        P = [(-.62, -.02), (-.58, -.11), (-.40, -.17), (.55, -.19), (.60, -.15), (.60, .15), (.55, .19), (-.40, .17), (-.58, .11), (-.62, .02)]
        b.prism(P, [], .845, .862, plan(), "edelstahl")
        b.prism([(x * 1.01, y * 1.03) for x, y in P], [], .862, .880, plan(), "stoff_taube")
        for s in (-1, 1):
            b.tube([(-.38, s * .10, .845), (.42, s * .16, .012)], .011, "lack_weiss", 10)
            b.tube([(.36, s * .08, .845), (-.42, s * .16, .012)], .011, "lack_weiss", 10)
        for x in (-.42, .42):
            b.tube([(x, -.18, .012), (x, .18, .012)], .012, "gummi", 10)
        b.tube([(.01, -.13, .43), (.01, .13, .43)], .007, "edelstahl", 8)
        b.box(.45, -.14, .880, .60, .14, .884, "edelstahl")
    fest(o, "buegelbrett", f, fase=.001)
    def eisen(b):
        S = lambda k, z: [(x * k, y * k, z) for x, y in ((-.115, 0), (-.095, -.025), (-.05, -.046), (.02, -.055), (.09, -.055), (.10, -.045), (.10, .045), (.09, .055), (.02, .055), (-.05, .046), (-.095, .025))]
        loft(b, [S(1, 0), S(1, .007)], "edelstahl")
        loft(b, [S(.97, .007), S(.95, .030), S(.70, .052)], "lack_rot")
        b.tube(ki.fein([(-.055, 0, .048), (-.060, 0, .085), (-.020, 0, .105), (.055, 0, .102), (.070, 0, .050)], 5), .011, "lack_schwarz", 10)
        b.tube(ki.fein([(.070, 0, .085), (.13, .02, .07), (.17, .06, .02), (.15, .10, .008)], 4), .004, "gummi", 6)
    ding(o, "buegeleisen", eisen, .49, 0, .884, .05, 1.2)


def hutschachtel(m, r=.17, hh=.17):
    def f(b):
        b.lathe([(r, 0), (r, hh)], 0, 0, m, 36)
        b.lathe([(r + .004, hh - .045), (r + .004, hh), (r - .002, hh + .004), (.001, hh + .004)], 0, 0, "papier_creme", 36)
        b.tube([(0, -r - .005, .01), (0, -r - .006, hh), (0, 0, hh + .007), (0, r + .006, hh), (0, r + .005, .01)], .004, "seil_rot", 6)
    return f


def polstersofa(o, w=1.95, m="leinen_taube", kissen=("stoff_senf", "stoff_ziegel"), d=.90, seed=0):
    """Weiches Sofa mit zwei oder drei Sitzpolstern auf Holzfüßen. Rückseite y = 0, Ursprung Mitte."""
    n = 3 if w > 2.1 else 2
    def f(b):
        X = w / 2
        for sx in (-1, 1):
            for y in (-d + .08, -.09):
                b.lathe([(.014, 0), (.022, .13)], sx * (X - .10), y, "eiche", 14)
        K = lambda x0, y0, z0, x1, y1, z1, e=5.0: loft(b, [ellipse_ring((x0 + x1) / 2, (y0 + y1) / 2, (x1 - x0) / 2 * k, (y1 - y0) / 2 * k, z, 9 if e == 5 else e, 40) for k, z in ((.97, z0), (1, z0 + .02), (1, z1 - .035), (.985, z1 - .012), (.94, z1))], m)
        K(-X + .02, -d + .03, .13, X - .02, -.03, .30)
        for s in (-1, 1):
            K(min(s * X, s * (X - .17)), -d, .13, max(s * X, s * (X - .17)), -.02, .60)
        K(-X + .10, -.20, .13, X - .10, -.0, .78)
        p = (w - .34) / n
        for i in range(n):
            cx = -X + .17 + (i + .5) * p
            mo.pillow(b, cx, -d / 2 - .06, .375, p + .02, d - .16, .20, m, 0, 0, seed + i)
            mo.pillow(b, cx, -.235, .64, p + .01, .46, .20, m, HALF - .20, 0, seed + 5 + i)
        for i, c in enumerate(kissen):
            s = -1 if i % 2 == 0 else 1
            mo.pillow(b, s * (X - .40 - .1 * (i // 2)), -.40, .66, .44, .42, .15, c, HALF - .42, s * -.22, seed + 9 + i)
    fest(o, f"polstersofa_{w}_{m}_{'_'.join(kissen)}", f, fase=0)


def friseur2(E):
    """2. OG: Maßschneiderei im Straßenzimmer mit Anprobe im Erker, dahinter die kleine Wohnung der Schneiderin."""
    E.H.n = 1000 * E.k                                                       # eindeutige Objektnamen über alle Etagen
    U, K0, K1, B = E.U, E.K0, E.K1, E.hof
    N = 4.66
    E.huelle(kammer=E.tuer(5.32, "+", "+"))
    E.wand("y", N, 0, U, E.tuer(5.25, "-", "+", "glas"))
    E.wand("y", 7.30, 0, U, E.tuer(B - .75, "+", "+"), E.tuer(U - 1.05, "+", "-"))
    E.wand("u", B - .02, 7.44, Y1)
    # Atelier
    R = E.raum("atelier", 0, T, U, N, "wand_atelier", "dielen", stuck=.14, paneel=.90, paneelfarbe="lack_salbei", stoff="leinen_natur", gardine=True)
    R.lampe("caged_hanging_light", 2.75, 2.95, 1.3, 6.5, .85)
    R.lampe(None, 5.3, 2.4, 1.1, 5.5, .8) if E.hoehe >= 2.95 else R.lampe("modern_ceiling_lamp_01", 5.3, 2.5, 1.1, 5.5, .8)
    R.an("B", 2.95).fix(piece("stoffregal", lambda: stoffregal(), .001))
    o = R.frei(1.23, 1.02, "N")
    naehtisch(o)
    o.p("wooden_stool_01", 0, -.52, 0, 30, mass=3.0, scale=1.08)
    tischlampe(o, "friseur2naeh", -.36, .12, .771, "bank", .35, .5)
    zuschneidetisch(R.frei(2.85, 2.95, "S"))
    klappspiegel(R.an("S", 2.72))
    o = R.frei(4.63, .30, "N")
    fest(o, "anprobepodest", anprobepodest, 0, .22, 0, fase=0)
    kabinenvorhang(R.an("S", 4.63).neu(0, -.12), 2.24, 2.42 if E.hoehe > 2.8 else 2.3)
    R.frei(5.92, 1.25, "B").fix(piece("bueste_abend", lambda: netz(bueste("abend")), 0))
    R.frei(5.95, 2.35, "B").fix(piece("bueste_jacke", lambda: netz(bueste("jacke")), 0))
    R.frei(4.62, 4.02, 25).fix(piece("bueste_leinen", lambda: netz(bueste()), 0))
    o = R.an("N", 3.35)
    fest(o, "kleiderstange_1", lambda b: kleiderstange(b, 1.35, 2), 0, -.30, 0, fase=0)
    o = R.an("N", 1.45)
    buegelbrett(o.neu(0, -.30))
    fest(o, "garnbrett", garnbrett, 0, 0, 1.28, fase=0, solid=False)
    o = R.an("F", 3.55)
    o.p("WoodenTable_03", 0, -.30, scale=.88)
    for i, (m, r_, h_, z) in enumerate((("papier_taube", .17, .17, 0), ("papier_ziegel", .145, .15, .188))):
        fest(o, f"hutschachtel_{m}", hutschachtel(m, r_, h_), -.30, -.28, .690 + z, i * .8, 0, False)
    o.p("brass_vase_02", .32, -.24, .732, 0, mass=1.0, scale=.8)
    R.bild("F", 3.55, 1.80, "gemaelde_6", .56, .70)
    # Diele mit Empfang
    R = E.raum("diele", 0, N + .14, U, 7.30, "tapete_streifen_creme", "parkett", stuck=.12, paneel=.90, paneelfarbe="lack_salbei")
    R.lampe("modern_ceiling_lamp_01", U - 1.6, None, 1.1, 5.5, .8)
    R.lampe("modern_ceiling_lamp_01", 1.5, None, 1.1, 5.5, .8)
    o = R.an("B", 6.05)
    o.p("painted_wooden_sofa", 0, -.41, scale=.88)
    o.p("throw_pillows_01", -.62, -.34, .46, 8, first=True, solid=False, scale=.85)
    R.bild("B", 6.05, 1.75, "gemaelde_1", 1.0, .72)
    R.teppich(.95, 5.05, 3.15, 7.05, "teppich")
    o = R.frei(1.75, 6.05, "F", .012)
    o.p("coffee_table_round_01", 0, 0, 0, 0, scale=.72)
    buchstapel(o, 3, .12, .06, .355, 21)
    o.p("tea_set_01", -.16, -.08, .355, 0, only=["cup_small_01"], mass=.2)
    o = R.an("S", 2.25)
    o.p("chinese_console_table", 0, -.21, scale=.88)
    o.p("antique_ceramic_vase_01", -.52, -.20, .582, 0, mass=2.0, scale=.85)
    tischlampe(o, "friseur2diele", .52, -.20, .582, "stoff")
    o.p("ornate_mirror_01", 0, 0, 1.55, mode="wall", scale=1.25)
    garderobe(R.an("N", 1.55), 1.0, 3, 0)
    schuhe(R.an("N", 1.55), "leder", .1, -.2)
    R.an("N", 2.45).p("potted_plant_01", 0, -.36, 0, 70, scale=.9)
    # Wohn- und Schlafzimmer der Schneiderin
    R = E.raum("wohnschlaf", 0, 7.44, B - .02, Y1, "tapete_ranken_rosa", "parkett", stuck=.12, stoff="leinen_taube", gardine=True)
    R.lampe("Chandelier_01", tief=.75, energie=1.2)
    bett(R.an("B", 10.35), 1.2, "lack_weiss", "stoff_taube", kissen=1, tisch="painted_wooden_nightstand", lampe=False, beide=False)
    tischlampe(R.an("B", 10.35), "friseur2nacht", .98, -.24, .622, "stoff") 
    schrank(R.an("S", .95), "eiche")
    R.teppich(1.5, 8.55, 3.5, 10.9, "teppich_blau")
    o = R.an("F", 10.35)
    o.p("Sofa_01", 0, -.46, scale=1.12)
    o.p("throw_pillows_01", .45, -.34, .45, -12, first=True, solid=False, scale=.85)
    R.bild("F", 10.35, 1.70, "gemaelde_5", .80, .60)
    o = R.frei(2.75, 10.35, "F", .012)
    o.p("chinese_tea_table", 0, 0, 0, 0, scale=.68)
    o.p("wooden_bowl_01", 0, 0, .342, 0, mass=.5, scale=.9)
    o = R.an("F", 8.85)
    o.p("painted_wooden_cabinet", 0, -.32, 0, scale=.82)
    o.p("Television_01", 0, -.30, .968, 0, scale=.86, solid=False)
    o.geraet("tv", None, -.052, -.462, 1.163, w=.33, h=.25)
    # Bad
    R = E.raum("bad", B + .12, 7.44, U, Y1, "wand_rosa", "boden_schach", kachel=("fliesen", 1.45), stuck=.06, vorhang="rollo", stoff="stoff_weiss", heizung=False)
    R.lampe(energie=1.0, reichweite=4.5)
    wanne(R.an("N", (B + .12 + U) / 2 - .06))
    waschbecken(R.an("F", 9.55))
    wc(R.an("F", 8.65))
    handtuch(R.an("B", 9.3), "stoff_ziegel")
    R.an("B", 10.30).p("side_table_tall_01", 0, -.24, mass=5.0, scale=.8)
    R.an("B", 10.30).p("blume:fern_02", 0, -.24, .610, 40)
    # Küche
    R = E.raum("kueche", K0, T, K1, 5.86, "wand_kueche", "boden_terra", vorhang="gardine", stoff="stoff_salbei", stuck=.10)
    R.lampe(u=K0 + 1.2, y=1.7)
    R.lampe(u=K0 + 1.35, y=4.3)
    kueche(R.an("F", 1.75), "lack_salbei", "eiche", "fliesen", "porzellan", "r")
    o = R.an("B", 2.25, .42)
    tisch(o.neu(0, 0, 0, HALF), .74, 1.0, .75, "marmor", "lack_weiss")
    for x, d_ in ((-.74, 90), (.74, -90)):
        o.p("painted_wooden_chair_01", x, .02, 0, d_, mass=4.0)
    o.p("tea_set_01", -.16, -.10, .752, 30, only=["teapot_01", "teapot_01_lid"], solid=False)
    o.p("tea_set_01", .10, .06, .752, 0, only=["cup_small_01"], mass=.2)
    o.p("carrot_cake", .20, -.16, .752, 0, mass=.4, scale=.8)
    o = R.an("B", 3.92)
    o.p("painted_wooden_cabinet_02", 0, -.35, scale=.86)
    R.an("B", 3.05).p("wall_clock", 0, 0, 1.9, mode="wall")
    pinnwand(R.an("N", K0 + 1.5), .8, .55, 1.55, 9)


# ---- Junge Familie -------------------------------------------------------------------------------------------
def pp(b, x0, y0, z0, x1, y1, z1, m, mz=None):
    b.box(min(x0, x1), min(y0, y1), z0, max(x0, x1), max(y0, y1), z1, m)


def gitterbett(o, m="lack_weiss", decke="stoff_sterne"):
    """Babybett 1,24 × 0,66 m, Rückseite y = 0, Ursprung Mitte; der vordere Seitenteil lässt sich absenken."""
    W, D = .62, .66
    def f(b):
        for s in (-1, 1):                                                    # Kopf- und Fußteil mit Bogen
            x0, x1 = sorted((s * W, s * (W - .03)))
            P = [(-D, .06), (0, .06)] + [(-D / 2 + D / 2 * math.cos(math.pi * k / 16), .88 + .10 * math.sin(math.pi * k / 16)) for k in range(17)]
            H_ = [(-D + .09, .46), (-.09, .46)] + [(-D / 2 + (D / 2 - .09) * math.cos(math.pi * k / 14), .80 + .085 * math.sin(math.pi * k / 14)) for k in range(15)]
            b.prism(P, [H_], x0, x1, side(), m)
            for k in range(6):
                y = -D + .09 + (k + 1) * (D - .18) / 7
                b.tube([((x0 + x1) / 2, y, .455), ((x0 + x1) / 2, y, .86)], .008, "kiefer", 8)
            for y in (-D + .04, -.04):
                b.lathe([(.022, 0), (.026, .02), (.022, .06)], (x0 + x1) / 2, y, "kiefer", 14)
        for z in (.30, .84):
            b.box(-W + .03, -.032, z, W - .03, -.006, z + .045, m)
        for k in range(13):
            x = -W + .03 + (k + 1) * (2 * W - .06) / 14
            b.tube([(x, -.019, .345), (x, -.019, .84)], .0075, m, 8)
        b.box(-W + .03, -D + .04, .30, W - .03, -.035, .325, "kiefer")
        loft(b, [ellipse_ring(0, -D / 2, (W - .035) * k, (D / 2 - .042) * k, z, 14, 44) for k, z in ((.98, .326), (1, .34), (1, .42), (.985, .43))], "stoff_weiss")
        q = MeshBuilder()
        mo.duvet(q, D - .20, 0, -.62, 0, decke, 11, .0)
        b.add(q, ort((-.06, -D / 2, .435)) @ drehen(HALF))
        mo.pillow(b, -W + .20, -D / 2, .465, .24, .38, .08, "stoff_weiss", 0, 0, 4)
        for i in range(34):                                                  # Nestchen am Kopfende
            pass
        n_ = ki.fein([(-W + .34, -D + .085, 0), (-W + .10, -D + .09, 0), (-W + .072, -D / 2, 0), (-W + .10, -.09, 0), (-W + .34, -.085, 0)], 6)
        b.tube([(x, y, .485) for x, y, _ in n_], .042, "stoff_salbei", 12)
    fest(o, "gitterbett", f, fase=.003)
    def seite(b):
        for z in (0, .50):
            b.box(-W + .034, -.012, z, W - .034, .014, z + .045, m)
        for k in range(13):
            x = -W + .03 + (k + 1) * (2 * W - .06) / 14
            b.tube([(x, .001, .045), (x, .001, .50)], .0075, m, 8)
    teil(o, "gitterbettseite", seite, 0, -D + .012, .335, ("rollo", .24) if False else ("kipp", 118))


def mobile(o, x, y, z):
    """Mobile am Haken: Wolken, Mond und Sterne; schaukelt beim Anstoßen. z = Höhe des Hakens."""
    q = o.neu(x, y, z)
    fest(q, "mobilehaken", lambda b: b.lathe([(.020, -.012), (.022, 0)], 0, 0, "messing", 16), fase=0, solid=False)
    def f(b):
        b.tube([(0, 0, 0), (0, 0, -.22)], .0012, "stoff_weiss", 4)
        ki.ball(b, 0, 0, -.225, .016, .016, .016, "kiefer", 14)
        for a in (0, HALF):
            c, s = math.cos(a), math.sin(a)
            b.tube(ki.fein([(-.21 * c, -.21 * s, -.255), (0, 0, -.225), (.21 * c, .21 * s, -.255)], 5), .006, "kiefer", 8)
        stern = [(.045 * (1 if k % 2 == 0 else .48) * math.sin(TAU * k / 10), .045 * (1 if k % 2 == 0 else .48) * math.cos(TAU * k / 10)) for k in range(10)]
        mond = [(.05 * math.cos(a), .05 * math.sin(a)) for a in [1.1 + 4.1 * k / 18 for k in range(19)]] + [(.018 + .040 * math.cos(a), .003 + .040 * math.sin(a)) for a in [4.9 - 3.6 * k / 14 for k in range(15)]]
        for i, (px, py, l, art) in enumerate(((-.21, 0, .20, "s"), (.21, 0, .26, "m"), (0, -.21, .24, "w"), (0, .21, .17, "h"), (0, 0, .33, "s2"))):
            z0 = -.255 if px or py else -.24
            b.tube([(px, py, z0), (px, py, z0 - l + .03)], .0009, "stoff_weiss", 4)
            g = MeshBuilder()
            if art in ("s", "s2"):
                g.prism(stern, [], -.007, .007, front(), "stoff_senf" if art == "s" else "stoff_ziegel")
            elif art == "m":
                g.prism(mond, [], -.007, .007, front(), "stoff_ocker")
            else:
                for dx, dz, r_ in ((-.032, 0, .024), (0, .010, .034), (.034, 0, .026), (.012, -.008, .024), (-.014, -.008, .024)):
                    ki.ball(g, dx, 0, dz, r_, r_ * .7, r_, "stoff_weiss" if art == "w" else "stoff_taube", 16)
            b.add(g, ort((px, py, z0 - l)) @ drehen(i * 1.1))
    return teil(q, "mobile", f, 0, 0, -.012, ("pendel", 16), 0)


def wickelkommode(o, m="lack_weiss"):
    """Wickelkommode, 1,00 m breit, sechs Schubladen, Auflage mit Rand. Ursprung Mitte."""
    W, D, Z = .50, .52, .88
    def f(b):
        for s in (-1, 1):
            pp(b, s * W, -D, .08, s * (W - .022), 0, Z, m)
            for y in (-D + .05, -.05):
                b.lathe([(.016, 0), (.024, .08)], s * (W - .05), y, "kiefer", 12)
        b.box(-W + .022, -.012, .08, W - .022, 0, Z, m)
        b.box(-W + .022, -D + .01, .08, W - .022, -.012, .10, m)
        b.box(-.011, -D + .004, .10, .011, -.012, Z, m)
        b.box(-W - .012, -D - .015, Z, W + .012, 0, Z + .026, "kiefer")
        for s in (-1, 1):                                                    # Rand der Wickelfläche
            b.prism([(-D + .02, Z + .026), (0, Z + .026), (0, Z + .15), (-D + .20, Z + .15), (-D + .02, Z + .06)], [], s * W - .011, s * W + .011, side(), m)
        b.box(-W + .011, -.022, Z + .026, W - .011, 0, Z + .15, m)
        R = [ki.rrect(-.36 * k, -.44 * k - .02, .36 * k, .40 * k - .02, .07) for k in (.96, 1, .97)]
        loft(b, [[(x - .06, y * .5 - .25, z) for x, y in r_] for r_, z in zip(R, (Z + .027, Z + .050, Z + .072))], "stoff_sterne")
        for s in (-1, 1):
            b.tube([(-.06 + s * .33, -.43, Z + .072), (-.06 + s * .335, -.06, Z + .072)], .030, "stoff_sterne", 12)
    fest(o, "wickelkommode", f, fase=.002)
    def lade(b):
        w, hh = .474, .245
        b.box(0, -.018, 0, w, 0, hh, m)
        b.tube([(w / 2 - .06, -.030, hh - .05), (w / 2 + .06, -.030, hh - .05)], .006, "kiefer", 10)
        for x in (w / 2 - .05, w / 2 + .05):
            b.tube([(x, -.018, hh - .05), (x, -.030, hh - .05)], .005, "kiefer", 8)
        b.box(.012, 0, .012, .022, .43, .17, "kiefer"); b.box(w - .022, 0, .012, w - .012, .43, .17, "kiefer"); b.box(.022, .42, .012, w - .022, .43, .17, "kiefer"); b.box(.022, 0, .012, w - .022, .42, .020, "kiefer")
        r = random.Random(7)
        for i in range(3):
            z = .021
            for k in range(4):
                t_ = r.uniform(.026, .036)
                b.box(.035 + i * .137, .03 + r.uniform(0, .01), z, .160 + i * .137, .36, z + t_, r.choice(("stoff_salbei", "stoff_weiss", "stoff_senf", "stoff_taube", "stoff_sterne", "stoff_ziegel")))
                z += t_ + .001
    for x in (-W + .024 , .002 + .011 - .011):
        for k in range(3):
            teil(o, "wickellade", lade, x + (.001 if x < 0 else .001), -D, .104 + k * .257, ("zug", 30), .002)
    dosen = lambda b: [(b.lathe([(r_, 0), (r_, h_), (r_ * .55, h_ + .008), (r_ * .55, h_ + .022), (.001, h_ + .022)], x, 0, m_, 18)) for x, r_, h_, m_ in ((-.07, .024, .13, "lack_rosa"), (0, .028, .10, "k_creme"), (.07, .022, .15, "k_salbei"))]
    fest(o, "pflegeflaschen", dosen, .38, -.13, Z + .026, fase=0, solid=False)
    fest(o, "windelstapel", lambda b: [mo.pillow(b, 0, 0, .012 + i * .021, .20, .17, .024, "stoff_weiss", 0, 0, i) for i in range(6)], .39, -.32, Z + .026, fase=0, solid=False)


def kinderwagen(m="leinen_nacht"):
    """Kinderwagen mit Wanne, Faltverdeck, vier Speichenrädern und Korb; Schieber bei +y, 0,58 m breit."""
    b = MeshBuilder()
    for y in (-.33, .33):
        b.tube([(-.27, y, .15), (.27, y, .15)], .009, "edelstahl", 10)
        for s in (-1, 1):
            q = MeshBuilder()
            q.tube([(.135 * math.cos(TAU * i / 32), .135 * math.sin(TAU * i / 32), 0) for i in range(33)], .015, "gummi", 10)
            q.tube([(.118 * math.cos(TAU * i / 32), .118 * math.sin(TAU * i / 32), 0) for i in range(33)], .006, "edelstahl", 6)
            for i in range(12):
                q.tube([(0, 0, .010 * (-1) ** i), (.118 * math.cos(TAU * i / 12), .118 * math.sin(TAU * i / 12), 0)], .0018, "edelstahl", 4)
            q.lathe([(.001, -.022), (.020, -.020), (.022, .020), (.001, .022)], 0, 0, "lack_schwarz", 14)
            b.add(q, ort((s * .27, y, .15)) @ drehen(HALF, "Y"))
    for s in (-1, 1):
        x = s * .235
        b.tube(ki.fein([(x, -.33, .15), (x, -.05, .40), (x, .33, .66), (x, .56, .98)], 6), .011, "edelstahl", 10)
        b.tube(ki.fein([(x, .33, .15), (x, .05, .40), (x, -.22, .56)], 5), .011, "edelstahl", 10)
    b.tube([(-.235, .56, .98), (.235, .56, .98)], .017, "leder", 14)
    b.box(-.20, -.28, .19, .20, .28, .20, "stoff_taube")
    mo.cloth(b, lambda u, v: (.21 * math.cos(-TAU * u) * (1 + .06 * v), .29 * math.sin(-TAU * u) * (1 + .05 * v), .20 + .12 * v), 32, 3, "stoff_taube")
    R = lambda k, z, dy=0.0: [(x * k, y * k + dy, z) for x, y in ki.rrect(-.21, -.43, .21, .40, .16)]
    loft(b, [R(.86, .52), R(.95, .54), R(1.0, .62), R(1.03, .76), R(1.05, .765), R(1.05, .785), R(.97, .785), R(.95, .74)], m, True, False)
    loft(b, [R(.95, .66), R(.94, .72), R(.88, .74)], "stoff_weiss")
    def decke(u, v):
        x = (u - .5) * .46
        y = -.44 + .46 * v
        return x, y, .800 + .05 * math.cos(x * 6) * math.sin(math.pi * min(1, v + .15)) - (.05 * (abs(u - .5) * 2) ** 6) + .004 * math.sin(v * 24 + 3 * u)
    mo.cloth(b, decke, 18, 18, "stoff_sterne")
    def dach(u, v):                                                          # Faltverdeck über dem Kopfende
        a = -.05 + (math.pi * .58) * v
        f_ = 1 + .030 * math.cos(v * 5 * TAU)
        e_ = (1 - abs(2 * u - 1) ** 3.2) ** .42
        x = (2 * u - 1) * .222
        return x, .09 + .33 * f_ * math.cos(a) * (.30 + .70 * e_) , .785 + .36 * f_ * math.sin(a) * e_ if v > 0 else .785
    mo.cloth(b, dach, 26, 40, m)
    mo.cloth(b, lambda u, v: tuple(c_ * (1 if i else .985) - (.004 if i == 2 else 0) for i, c_ in enumerate(dach(1 - u, v))), 26, 40, "stoff_weiss")
    mo.pillow(b, 0, .25, .775, .30, .22, .07, "stoff_weiss", 0, 0, 3)
    return b


def hochstuhl(m="kiefer", c="stoff_senf"):
    b = MeshBuilder()
    for s in (-1, 1):
        x = s * .20
        b.prism([(-.27, 0), (-.23, 0), (.10, .84), (.06, .84)], [], x - .012, x + .012, side(), m)
        b.box(x - .012, -.27, 0, x + .012, .22, .035, m)
        b.box(x - .012, -.24, .70, x + .012, .06, .725, m)
    b.box(-.188, -.17, .52, .188, .06, .54, m)
    b.box(-.188, -.24, .26, .188, .0, .28, m)
    for z in (.62, .74):
        b.prism([(-.188, 0), (-.10, .03), (.10, .03), (.188, 0), (.188, .016), (.10, .046), (-.10, .046), (-.188, .016)], [], z, z + .075, lambda u, v, d: (u, v + .035 + (d - .6) * .38, d), m)
    mo.pillow(b, 0, -.05, .556, .34, .22, .04, c, 0, 0, 1)
    b.prism(ki.rrect(-.22, -.42, .22, -.18, .06), [], .725, .742, plan(), "lack_weiss")
    b.tube([(*p_, .744) for p_ in ki.rrect(-.21, -.41, .21, -.19, .05) + ki.rrect(-.21, -.41, .21, -.19, .05)[:1]], .006, "lack_weiss", 8)
    b.lathe([(.060, .744), (.075, .775), (.071, .775), (.056, .750), (.001, .750)], -.06, -.30, "k_salbei", 24)
    b.lathe([(.055, .755), (.03, .764), (.001, .766)], -.06, -.30, "k_senf", 16)
    b.tube([(.06, -.34, .748), (.11, -.27, .749)], .004, "k_ziegel", 6)
    return b


def waeschestaender(b):
    """Flügeltrockner mit Babywäsche."""
    L, W = .60, .27
    for s in (-1, 1):
        x = s * L
        b.tube([(x * .9, -.26, .012), (x * .9, .22, .92)], .009, "lack_weiss", 8)
        b.tube([(x * .9, .26, .012), (x * .9, -.22, .92)], .009, "lack_weiss", 8)
        b.tube([(x, -W, .92), (x, W, .92)], .008, "lack_weiss", 8)
        b.tube([(x, -W, .92), (x, -W - .32, 1.08)], .008, "lack_weiss", 8)
        b.tube([(x, W, .92), (x, W + .32, 1.08)], .008, "lack_weiss", 8)
    st_ = [(-W + i * W / 3, .92) for i in range(7)] + [(q * (W + .32 * k / 3), .92 + .16 * k / 3) for q in (-1, 1) for k in (1, 2, 3)]
    for y, z in st_:
        b.tube([(-L, y, z), (L, y, z)], .0032, "edelstahl", 6)
    for y in (-.26, .26):
        b.tube([(-L * .9, y, .012), (L * .9, y, .012)], .009, "lack_weiss", 8)
    r = random.Random(4)
    F = ("stoff_weiss", "stoff_salbei", "stoff_senf", "stoff_taube", "stoff_ziegel", "stoff_sterne", "lack_rosa")
    def tuch(x, w, y, z, l, m, art):
        if art == "strampler":
            P = [(-.10, -.02), (-.16, -.12), (-.12, -.15), (-.085, -.11), (-.09, -.24), (-.10, -.40), (-.03, -.40), (0, -.27), (.03, -.40), (.10, -.40), (.09, -.24), (.085, -.11), (.12, -.15), (.16, -.12), (.10, -.02), (.04, 0), (0, -.03), (-.04, 0)]
            b.prism([(x + q * .95, z + .006 + h_ * .95) for q, h_ in P[::-1]], [], y - .004, y + .004, lambda u, v, d: (u, d + .010 * math.sin(u * 30) * (z - v), v), m)
        else:
            for q in (0, 1):
                fn = lambda u, v: (x + (u - .5) * w, y + (.006 if (v < .5) else -.006) * (1 + 2 * abs(v - .5)) + .008 * math.sin(u * 13 + y * 40) * abs(v - .5) * 2, z + .005 - l * abs(2 * v - 1) * (1 if v < .5 else .82))
                mo.cloth(b, fn if q else (lambda u, v: fn(1 - u, v)), 12, 12, m)
    for i, (y, z) in enumerate(st_):
        if i in (1, 4, 6, 11):
            continue
        x = -L + .06
        while x < L - .28:
            art = "strampler" if r.random() < .5 else "tuch"
            w = .30 if art == "strampler" else r.uniform(.18, .38)
            tuch(x + w / 2, w, y, z, r.uniform(.24, .40), r.choice(F), art)
            x += w + r.uniform(.03, .10)


def krabbeldecke(b):
    """Gepolsterte Spieldecke mit Bögen und hängendem Spielzeug, 1,1 m."""
    N = 6
    F = ("stoff_salbei", "stoff_weiss", "stoff_senf", "stoff_taube", "stoff_ziegel", "stoff_sterne")
    s = 1.10 / N
    for i in range(N):
        for j in range(N):
            x, y = -.55 + i * s, -.55 + j * s
            loft(b, [[(x + s / 2 + (p_[0]) * k, y + s / 2 + p_[1] * k, z) for p_ in ki.rrect(-s / 2, -s / 2, s / 2, s / 2, .012, 2)] for k, z in ((1, .001), (1, .010), (.88, .020), (.4, .024))], F[(i * 2 + j * 3 + i * j) % 6])
    for a in (0, HALF):
        c, d = math.cos(a + .785), math.sin(a + .785)
        b.tube(ki.fein([(-.66 * c, -.66 * d, .02), (-.52 * c, -.52 * d, .34), (-.2 * c, -.2 * d, .50), (0, 0, .52 + a * .015), (.2 * c, .2 * d, .50), (.52 * c, .52 * d, .34), (.66 * c, .66 * d, .02)], 5), .012, "stoff_taube" if a else "stoff_ziegel", 10)
    for k, (x, y, m) in enumerate(((.18, .18, "lack_rot"), (-.18, .18, "lack_gelb"), (.18, -.18, "k_salbei"), (0, 0, "lack_blau"))):
        zt = .49 if k < 3 else .53
        b.tube([(x, y, zt), (x, y, zt - .12)], .002, "stoff_weiss", 4)
        if k % 2:
            ki.ball(b, x, y, zt - .15, .032, .032, .032, m, 18)
        else:
            q = MeshBuilder()
            q.tube([(.030 * math.cos(TAU * i / 20), .030 * math.sin(TAU * i / 20), 0) for i in range(21)], .009, m, 8)
            b.add(q, ort((x, y, zt - .16)) @ drehen(HALF, "X"))


def ecke_auf(o, m, w=1.95):
    """Couchdecke, lässig über eine Sofaecke geworfen."""
    pass


def friseur3(E):
    """3. OG: junge Familie mit Baby; helle Hölzer, Salbei und Senf."""
    E.H.n = 1000 * E.k
    U, K0, K1, B = E.U, E.K0, E.K1, E.hof
    N, V, C = 4.66, 2.66, E.hoehe
    E.huelle(kammer=E.tuer(5.32, "+", "-"))
    E.wand("y", N, 0, U, E.tuer(1.75, "-", "+"), E.tuer(5.35, "-", "+", "glas"))
    E.wand("u", V, T, N, E.tuer(3.78, "+", "+", "durchgang"))
    E.wand("y", 7.30, 0, U, E.tuer(B - .75, "+", "+"), E.tuer(U - 1.05, "+", "-"))
    E.wand("u", B - .02, 7.44, Y1)
    # Küche
    R = E.raum("kueche", 0, T, V, N, "wand_kueche", "boden_schach", vorhang="schal", stoff="stoff_senf", stuck=.05)
    R.lampe(u=1.55, y=2.9)
    R.lampe("modern_ceiling_lamp_01", 2.05, 1.70, .72, 4.5, .55)
    kueche(R.an("B", 3.62), "lack_weiss", "eiche", "fliesen_bad", "k_salbei", "l")
    o = R.an("F", 1.70, .40)
    tisch(o.neu(0, 0, 0, 0), 1.20, .74, .75, "eiche", "lack_weiss")
    o.p("dining_chair_02", .02, -.52, 0, 0, mass=4.0)
    o.p("dining_chair_02", -.80, .02, 0, -90, mass=4.0)
    o.fix(piece("hochstuhl", hochstuhl, .002), .88, .02, 0, -HALF)
    o.p("wooden_bowl_02", -.05, .14, .752, 0, mass=.5, scale=.8)
    for i, (x, y) in enumerate(((-.09, .14), (-.02, .11), (-.03, .18))):
        o.p("food_apple_01", x, y, .775, i * 70, solid=False)
    o.p("tea_set_01", -.32, -.14, .752, 0, only=["cup_small_01"], mass=.2)
    pinnwand(R.an("F", 2.86), .7, .5, 1.55, 14)
    R.an("N", .62).p("metal_trash_can", 0, -.24, 0, 0, scale=.62, solid=False) if False else None
    # Wohnzimmer
    R = E.raum("wohnen", V + .14, T, U, N, "wand_familie", "parkett_eiche", stuck=.05, stoff="leinen_natur", gardine=True)
    R.lampe("modern_ceiling_lamp_01", 4.6, 2.35, 1.2, 6.5, .60)
    o = R.an("F", 2.25)
    polstersofa(o, 1.95, "leinen_taube", ("stoff_senf", "stoff_ziegel", "stoff_salbei"))
    R.bild("F", 2.25, 1.55, "gemaelde_2", 1.05, .74)
    stehlampe(R.an("F", 3.56), "friseur3wohn", 0, -.28, 1.55)
    R.teppich(3.75, 1.15, 5.75, 3.35, "wolle_creme")
    o = R.frei(4.72, 2.30, "F", .012)
    fest(o, "krabbeldecke", krabbeldecke, fase=0, solid=False)
    o.fix(piece("teddy_stoff_ziegel", lambda: ki.teddy(), 0), .78, .62, 0, .5, solid=False)
    ding(o, "ringpyramide", ki.ringpyramide, -.72, -.42, 0, 0, .3) if False else o.move(piece("ringpyramide", ki.ringpyramide, 0), -.70, .60, 0, ("lose", .3))
    fernseher(R.an("B", 1.85), 1.10, 1.5, "eiche")
    o = R.an("N", 3.62)
    regal_ = [("ceramic_vase_03", dict(scale=.7), .20), ("book_encyclopedia_set_01", {}, .30), ("carved_wooden_elephant", {}, .28), ("potted_plant_04", dict(scale=.7), .25), ("Camera_01", {}, .22), ("book_encyclopedia_set_01", {}, .30), ("wicker_basket_01", dict(scale=.5), .28)]
    teile_regal(o, 1.10, 1.95, "eiche", 5, regal_, 4)
    R.an("S", 3.18).p("blume:calathea_orbifolia_01", 0, -.32, 0, 40)
    R.an("S", 6.10).p("pachira_aquatica_01", 0, -.36, 0, 0, scale=.85)
    # Diele
    R = E.raum("diele", 0, N + .14, U, 7.30, "wand_flur", "parkett_eiche", stuck=.05, paneel=1.05, paneelfarbe="k_salbei")
    R.lampe(u=U - 1.6)
    R.lampe(u=1.5)
    R.frei(2.75, 5.75, -70).fix(piece("kinderwagen", kinderwagen, 0))
    garderobe(R.an("N", 1.55), 1.3, 5, 3)
    schuhe(R.an("N", 1.55), "leder", -.25, -.2)
    schuhe(R.an("N", 1.55), "stoff_senf", .25, -.2)
    o = R.an("B", 6.05)
    fest(o, "waeschestaender", waeschestaender, 0, -.72, fase=0)
    o.p("wicker_basket_01", 1.0, -.30, 0, 0, scale=.9, solid=True) if False else None
    R.bild("S", 3.55, 1.60, "foto_1", .62, .44)
    R.bild("S", 4.25, 1.60, "foto_0", .40, .52)
    o = R.an("S", 3.55)
    o.p("painted_wooden_bench", 0, -.24, scale=.8)
    # Kinderzimmer
    R = E.raum("kinderzimmer", K0, T, K1, 5.86, "wand_sonne", "dielen_hell", stuck=.05, stoff="stoff_salbei", gardine=True, vorhang="schal")
    R.lampe(u=7.9, y=3.9, energie=.9)
    o = R.an("F", 1.75)
    gitterbett(o)
    mobile(o, 0, -.36, C)
    o.p("bild:kind_4", 0, 0, 1.62, w=.52, h=.37) if False else R.bild("F", 1.75, 1.62, "kind_4", .52, .37)
    o = R.an("F", 3.35)
    wickelkommode(o)
    tischlampe(o, "friseur3wickel", -.62 + .20, -.12, 1.03, "stoff", energie=.4) if False else None
    R.bild("F", 3.35, 1.62, "kind_2", .52, .37)
    o = R.an("F", 4.75)
    mo.set_play_shelf(o.H, *o.at(-.745, 0, 0), o.rot)
    for x, f_, r_ in ((-.50, lambda: ki.holzauto("lack_rot"), .8), (.45, ki.abakus, 0)):
        o.fix(piece(f"spielzeug_{x}", f_, 0), x - (.17 if x > 0 else 0), -.20, .772, r_, solid=False)
    o.fix(piece("teddy_stoff_taube", lambda: ki.teddy("stoff_taube"), 0), .02, -.20, .772, .1, solid=False)
    o.p("rubber_duck_toy", -.22, -.20, .772, 30, mass=.2)
    R.teppich(0, 0, 0, 0) if False else R.frei(7.80, 2.45, "F").fix(piece("rundteppich", lambda: ki.rundteppich(.82), 0), solid=False)
    o = R.frei(7.18, 1.22, 150)
    o.p("Rockingchair_01", 0, 0, 0, 0, scale=.95)
    o = R.an("B", 3.55)
    ki.set_buecher(o.H, o.neu(-.42), 0, 3, 3, 5)
    R.frei(7.55, 2.75, 60, .014).fix(piece("schaukelpferd", ki.schaukelpferd, 0), 0, 0, 0, 0)
    for u, y, d, m, r_ in ((7.35, 4.75, .30, "k_creme", .17), (8.55, 2.6, .34, "k_salbei", .15)):
        q = R.frei(u, y, "S")
        fest(q.neu(0, 0, C), f"lampion_{m}_{r_}", lambda b: b.add(ki.lampion(m, r_), ort((0, 0, -d))), fase=0, solid=False)
        fest(q.neu(0, 0, C), f"lampionschnur_{d}", lambda b: b.tube([(0, 0, 0), (0, 0, -d)], .0012, "stoff_weiss", 4), fase=0, solid=False)
    # Schlafzimmer
    R = E.raum("schlafen", 0, 7.44, B - .02, Y1, "wand_schlaf", "parkett_eiche", stuck=.05, stoff="leinen_nacht", gardine=True)
    R.lampe("modern_ceiling_lamp_01", None, None, 1.0, 5.5, .55)
    bett(R.an("B", 9.75), 1.6, "eiche", "leinen_nacht", tisch="ClassicNightstand_01", lampe=False)
    for s_ in (-1, 1):
        tischlampe(R.an("B", 9.75), f"friseur3nacht{s_ + 1}", s_ * 1.18, -.24, .552, "stoff", energie=.45)
    R.bild("B", 9.75, 1.65, "gemaelde_5", .90, .66)
    R.teppich(.9, 8.75, 3.0, 10.75, "wolle_taube")
    schrank(R.an("F", 9.95), "lack_weiss")
    R.an("F", 9.10).p("ornate_mirror_01", 0, 0, 1.45, mode="wall", scale=1.15) if False else None
    R.an("F", 11.05).p("wicker_basket_01", 0, -.30, 0, 0, scale=.8)
    R.an("B", 11.20).p("potted_plant_02", 0, -.33, 0, 0, scale=.9)
    # Bad
    R = E.raum("bad", B + .12, 7.44, U, Y1, "wand_blau", "boden_terrazzo", kachel=("fliesen_bad", 1.45), stuck=.04, vorhang="rollo", stoff="stoff_weiss", heizung=False)
    R.lampe(energie=1.0, reichweite=4.5)
    dusche(R.an("N", B + .12, 0), "l")
    wc(R.an("F", 8.65))
    waschbecken(R.an("F", 9.60))
    waschmaschine(R.an("B", 9.40))
    o = R.an("B", 9.40)
    o.p("wicker_basket_01", 0, -.29, .862, 0, scale=.50, solid=False)
    handtuch(R.an("B", 8.55), "stoff_senf")
    R.frei(5.75, 9.6, "F").fix(piece("badematte_wolle_salbei", lambda: ki.badematte("wolle_salbei"), 0), 0, 0, 0, HALF, solid=False)


PLAN = {("wein", 2): wein2, ("wein", 3): wein3, ("wein", 4): wein4, ("friseur", 2): friseur2, ("friseur", 3): friseur3}
