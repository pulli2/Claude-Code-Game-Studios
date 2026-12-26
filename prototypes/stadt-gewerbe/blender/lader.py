"""Ladesäulen von STROMTAL: für den Ladepark, die Tankstelle und den Parkplatz des Supermarkts."""
from waren import *  # noqa: F401,F403


def kabelbogen(q, P, r=.017, mat="gummi", n=20):
    """Hängendes Kabel durch Stützpunkte, als Catmull-Rom-Kurve."""
    P = [np.array(p, float) for p in P]
    P = [2 * P[0] - P[1], *P, 2 * P[-1] - P[-2]]
    K = []
    for a, b, c, d in zip(P, P[1:], P[2:], P[3:]):
        for t in np.linspace(0, 1, n, endpoint=False):
            K.append(tuple(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3)))
    K.append(tuple(P[-2]))
    return q.tube(K, r, mat, 8)


def stecker():
    """CCS-Stecker mit Griff; die Kontakte zeigen nach -y."""
    q = Netz()
    q.rbox((0, .0, 0), (.066, .10, .105), "geraet_schwarz", .018, 3).rbox((0, -.055, .018), (.052, .02, .052), "gestell_grau", .012, 2).rbox((0, -.055, -.030), (.052, .02, .026), "gestell_grau", .008, 2)
    q.tube([(0, .04, .02), (0, .10, .05), (0, .15, .035), (0, .19, -.02)], [.024, .021, .020, .018], "geraet_schwarz", 12)
    return q.rbox((0, .03, .058), (.03, .06, .012), "strom_gruen", .004, 1)


def schnelllader(frei=True):
    """Schnelllader, 0,95 x 0,62 x 2,25 m. Bedienseite nach -y, zwei Kabel an den Seiten."""
    q = Netz()
    q.rbox((0, 0, .06), (1.05, .74, .12), "sichtbeton_hell", .012, 1)
    q.rbox((0, .01, 1.12), (.92, .56, 2.0), "strom_weiss", .05, 4), q.rbox((0, -.275, 1.15), (.70, .04, 1.90), "geraet_schwarz", .016, 2), q.rbox((0, .0, 2.14), (.96, .60, .10), "strom_dunkel", .03, 3)
    for e in (-1, 1):
        q.rbox((e * .372, -.283, 1.15), (.016, .020, 1.86), "leucht_strom", .005, 1)
        for k in range(14):
            q.rbox((e * .461, .05, .45 + k * .052), (.012, .36, .022), "gestell_grau", .003, 1)
        q.rbox((e * .474, -.10, 1.18), (.04, .13, .20), "geraet_schwarz", .012, 2), q.rbox((e * .47, -.10, 1.76), (.05, .10, .10), "strom_dunkel", .012, 2)
    q.rbox((0, .285, 1.1), (.80, .02, 1.6), "gestell_grau", .006, 1)
    aufdruck(q, "lade_frei" if frei else "lade_schirm", -.205, 1.15, .205, 1.728, -.297, "schild_licht")
    q.rbox((0, -.30, .98), (.20, .02, .12), "geraet_grau", .008, 1).rbox((0, -.312, .985), (.12, .004, .07), "schirm_dunkel", .002, 1).rbox((.24, -.302, .98), (.05, .02, .05), "taste_rot", .010, 2)
    aufdruck(q, "volta_logo", -.14, .42, .14, .70, -.2965, "schild_licht")
    return q


def lader(H, T, laedt=(), seed=0, buchse=None):
    """Säule mit zwei Kabeln. laedt: Seiten (-1, 1), deren Stecker im Auto steckt; buchse: {seite: Punkt (x, y, z) am Kotflügel, vom Lader aus}."""
    T = np.asarray(T, float)
    H.viel("schnelllader_" + ("frei" if not laedt else "laedt"), lambda: schnelllader(not laedt), T), wand_T(H, T, -.5, -.32, 0, .5, .34, 2.2)
    q = Netz()
    for e in (-1, 1):
        if e in laedt and buchse and e in buchse:
            z = np.array(buchse[e], float)
            a = z + np.array([-e * .19, 0, -.02])                  # Ende des Griffs
            q.add(stecker(), at(z[0] - e * .06, z[1], z[2], e * HALF))
            kabelbogen(q, [(e * .49, -.10, 1.72), (e * .60, -.26, 1.30), (e * .56, z[1] * .25, .30), (e * .50, z[1] * .60, .05), (a[0] - e * .05, z[1] * .92, .25), (a[0] - e * .02, a[1], a[2] - .14), tuple(a)])
        else:
            kabelbogen(q, [(e * .49, -.10, 1.72), (e * .66, -.14, 1.30), (e * .70, -.24, .50), (e * .62, -.34, .22), (e * .56, -.36, .55), (e * .52, -.24, .98), (e * .505, -.18, 1.12)])
            q.add(stecker(), T=at(e * .505, -.20, 1.19, 0, 0))
    H.z("ladekabel").add(q, T)


def anfahrschutz(H, x, y, rz=0.0, w=1.3):
    H.viel(f"anfahrschutz_{round(w * 100)}", lambda: Netz().tube([(-w / 2, 0, 0), (-w / 2, 0, .62), (-w / 2 + .08, 0, .72), (w / 2 - .08, 0, .72), (w / 2, 0, .62), (w / 2, 0, 0)], .038, "warngelb", 12).revolve([(.0005, .012), (.08, .012), (.085, 0)][::-1], "gestell_grau", 16, "z", (-w / 2, 0, 0)).revolve([(.0005, .012), (.08, .012), (.085, 0)][::-1], "gestell_grau", 16, "z", (w / 2, 0, 0)), at(x, y, 0, rz))
    H.wand(*(np.array([x, y]) - (np.array([w / 2, .05]) if abs(math.sin(rz)) < .5 else np.array([.05, w / 2]))), 0, *(np.array([x, y]) + (np.array([w / 2, .05]) if abs(math.sin(rz)) < .5 else np.array([.05, w / 2]))), .75)


def ladeplatz(H, x0, y0, w, l, rz=0.0):
    """Grüner Stellplatz mit Zeichen; Ursprung an der vorderen linken Ecke, das Auto fährt nach +y ein."""
    M = at(x0, y0, 0, rz)
    b = H.z("bau_mark")
    b.add(Netz().flat([(.07, 0, .009), (w - .07, 0, .009), (w - .07, l, .009), (.07, l, .009)], "farbe_strom", n=(0, 0, 1)), M)
    for x in (0, w):
        b.add(Netz().flat([(x - .06, 0, .013), (x + .06, 0, .013), (x + .06, l, .013), (x - .06, l, .013)], "farbe_weiss", n=(0, 0, 1)), M)
    P = [(.10, .62), (-.24, -.06), (-.02, -.06), (-.12, -.62), (.24, .12), (.02, .12)]
    b.add(Netz().flat([(a * 1.5, c * 1.5, .014) for a, c in P], "farbe_weiss", n=(0, 0, 1)), M @ at(w / 2, 1.3, 0))
