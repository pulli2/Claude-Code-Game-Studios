"""Medizinische Einrichtung für das Krankenhaus: Betten, Liegen, Geräte, Vorhänge, OP, CT, Röntgen, Labor, Café.

Alle Teile liegen im gleichen System wie blaukern.py: Rückseite an der Wand bei y = 0, Bedienung und Blick nach -y.
"""
from blauraeume import *  # noqa: F401,F403


def _kissen(q, x, y, z, w, d, h, mat, n=14):
    """Weiches Kissen mit eingezogenen Ecken."""
    for s in (1, -1):
        G = []
        for i in range(n + 1):
            u = -1 + 2 * i / n
            G.append([(x + u * w / 2 * (1 - .06 * v * v), y + v * d / 2 * (1 - .06 * u * u), z + s * h / 2 * max(0, (1 - abs(u) ** 3.2) * (1 - abs(v) ** 3.2)) ** .55) for v in (-1 + 2 * k / n for k in range(n + 1))])
        t = Netz().grid(G, mat)
        q.grid(G, mat, flip=bool((np.concatenate(t.N)[len(np.concatenate(t.N)) // 2][2] > 0) != (s > 0)))


def _rollen(q, xs, ys, z=.075, r=.062):
    """Lenkrollen mit Gabel und Bremshebel."""
    for x in xs:
        for y in ys:
            q.revolve([(.0005, -.022), (r * .8, -.022), (r, -.014), (r, .014), (r * .8, .022), (.0005, .022)], "gummi_grau", 20, "x", (x, y, r))
            for e in (-1, 1):
                q.rbox((x + e * .030, y + .01, r + .025), (.008, .045, .09), "alu_hell", .003, 1)
            q.rbox((x, y + .012, r * 2 + .012), (.07, .06, .02), "alu_hell", .006, 1)


def bett(decke=True):
    """Krankenhausbett: Kopfende bei y = 0, 2,15 m lang. Rückenteil leicht aufgestellt."""
    q = Netz()
    _rollen(q, (-.38, .38), (-.30, -1.85))
    q.rbox((0, -1.075, .23), (.62, 1.75, .06), "geraet_weiss", .012, 2)
    for y in (-.55, -1.6):                                       # Hubsäulen
        q.rbox((0, y, .36), (.26, .20, .22), "geraet_grau", .02, 2)
    q.rbox((0, -1.075, .50), (.86, 2.02, .07), "geraet_weiss", .02, 2)
    # Kopf- und Fußteil mit Holzfüllung
    for y, h, z in ((-.03, .62, .78), (-2.12, .44, .69)):
        extrude(q, rrect(-.47, z - h / 2, .47, z + h / 2, .09, 6), -.02, .02, "geraet_weiss", at(0, y, 0), .008, holes=[rrect(-.36, z - h / 2 + .09, .36, z + h / 2 - .12, .05, 5)])
        q.rbox((0, y, z - .015), (.72, .018, h - .20), "laminat_hell", .004, 1)
    # Matratze: Rückenteil geneigt
    a = .30
    L = [(-2.04, .60), (-.90, .60), (-.90 + .80 * math.cos(a), .60 + .80 * math.sin(a))]
    prof = [(-2.05, .54), (-.90, .54), (-.90 + .82 * math.cos(a), .54 + .82 * math.sin(a)), (-.94 + .82 * math.cos(a), .68 + .82 * math.sin(a)), (-.93, .68), (-2.05, .68)]
    wange(q, prof, -.43, .43, "matratze_blau", .03)
    lak = [(y, z + .006) for y, z in prof[2:]]
    q.grid([[(x, y, z) for y, z in lak] for x in np.linspace(-.42, .42, 5)], "bettwaesche", flip=False)
    q.grid([[(x, y, z) for y, z in lak] for x in np.linspace(-.42, .42, 5)][::-1], "bettwaesche", flip=False)
    _t = Netz()
    _kissen(_t, 0, 0, 0, .72, .42, .15, "bettwaesche")
    q.add(_t, at(0, -.90 + .60 * math.cos(a), .76 + .60 * math.sin(a), 0, a))
    if decke:                                                    # Bettdecke mit Falten und Überwurf an den Seiten
        G = []
        for i in range(37):
            y = -1.98 + i * (1.18 / 36)
            r = []
            for k in range(41):
                u = -1 + 2 * k / 40
                x = u * .62
                f = .010 * math.sin(9 * y + 4 * u) + .008 * math.sin(17 * y - 7 * u) + .012 * math.sin(5 * u + 2.0 * y)
                if abs(x) < .43:
                    r.append((x, y, .715 + f + .02 * math.cos(u * 2.4)))
                else:
                    s = abs(x) - .43
                    r.append((math.copysign(.445 + .015 * math.sin(14 * y), x), y, .715 + f * .5 - s * 1.05))
            G.append(r)
        t = Netz().grid(G, "bettdecke")
        q.grid(G, "bettdecke", flip=bool(np.concatenate(t.N)[20][2] < 0))
        q.grid(G, "bettdecke", flip=not bool(np.concatenate(t.N)[20][2] < 0))
        U = [[(u * .43, -.80 + .20 * v, .735 + .012 * math.sin(8 * u) + .02 * math.sin(math.pi * v)) for u in np.linspace(-1, 1, 21)] for v in np.linspace(0, 1, 7)]
        t = Netz().grid(U, "bettwaesche")
        q.grid(U, "bettwaesche", flip=bool(np.concatenate(t.N)[5][2] < 0))
    # Seitengitter: am Kopf hoch, am Fuß abgesenkt
    for e in (-1, 1):
        for y0, y1, z0, z1 in ((-.95, -.30, .62, .98), (-1.85, -1.15, .32, .58)):
            q.tube([(e * .485, y0, z0), (e * .485, y0, z1 - .05), (e * .485, y0 + .05, z1), (e * .485, y1 - .05, z1), (e * .485, y1, z1 - .05), (e * .485, y1, z0)], .014, "geraet_weiss", 10)
            for k in (1, 2):
                q.tube([(e * .485, y0, z0 + (z1 - z0) * k / 3), (e * .485, y1, z0 + (z1 - z0) * k / 3)], .010, "geraet_weiss", 8)
    # Aufrichter mit Triangel
    q.tube([(-.36, -.02, .50), (-.36, -.02, 1.75), (-.34, -.06, 1.92), (-.22, -.35, 2.0), (-.10, -.75, 2.0)], .018, "stahl_gebuerstet", 12)
    q.tube([(-.10, -.74, 2.0), (-.10, -.74, 1.72)], .004, "gestell_schwarz", 6)
    q.tube([(-.10, -.74, 1.72), (-.21, -.74, 1.58), (.01, -.74, 1.58), (-.10, -.74, 1.72)], .010, "geraet_weiss", 8)
    q.rbox((.30, -2.15, .66), (.22, .02, .30), "geraet_weiss", .004, 1).rbox((.30, -2.163, .65), (.19, .004, .26), "papier", .001, 1)
    return q


def trage(gelb=False):
    """Rolltrage der Notaufnahme, Kopf bei y = 0."""
    q = Netz()
    _rollen(q, (-.28, .28), (-.25, -1.75), r=.085)
    for e in (-1, 1):
        q.tube([(e * .28, -.25, .20), (e * .28, -1.75, .20)], .022, "stahl_gebuerstet", 12)
    for y in (-.65, -1.35):
        q.tube([(0, y, .2), (0, y, .68)], .045, "stahl_gebuerstet", 18), q.tube([(0, y, .2), (0, y, .46)], .06, "geraet_grau", 18)
        q.tube([(-.28, y, .20), (.28, y, .20)], .020, "stahl_gebuerstet", 10)
    q.rbox((0, -1.0, .70), (.62, 1.92, .05), "geraet_grau", .012, 2)
    q.rbox((0, -1.32, .775), (.60, 1.24, .10), "polster_orange" if gelb else "polster_petrol", .03, 3)
    q.add(Netz().rbox((0, .33, .05), (.60, .68, .10), "polster_orange" if gelb else "polster_petrol", .03, 3), at(0, -.69, .725, 0, .32))
    t = Netz()
    _kissen(t, 0, 0, 0, .48, .30, .10, "bettwaesche")
    q.add(t, at(0, -.20, 1.03, 0, .32))
    for e in (-1, 1):
        q.tube([(e * .335, -.45, .72), (e * .335, -.45, .98), (e * .335, -.52, 1.02), (e * .335, -1.40, 1.02), (e * .335, -1.47, .98), (e * .335, -1.47, .72)], .013, "stahl_gebuerstet", 10)
        for k in range(1, 5):
            q.tube([(e * .335, -.45 - k * .204, .72), (e * .335, -.45 - k * .204, 1.02)], .007, "stahl_gebuerstet", 6)
    q.tube([(-.2, -1.97, .72), (-.2, -2.04, .80), (.2, -2.04, .80), (.2, -1.97, .72)], .013, "stahl_gebuerstet", 10)
    return q


def infusion():
    q = Netz()
    for i in range(5):
        a = TAU * i / 5
        q.tube([(.02 * math.cos(a), .02 * math.sin(a), .10), (.26 * math.cos(a), .26 * math.sin(a), .07)], .012, "stahl_gebuerstet", 8)
        q.revolve([(.0005, -.012), (.026, -.012), (.026, .012), (.0005, .012)], "gummi_grau", 14, "x", (.26 * math.cos(a), .26 * math.sin(a), .027))
    q.tube([(0, 0, .08), (0, 0, 2.02)], .012, "stahl_gebuerstet", 12)
    for e in (-1, 1):
        q.tube([(0, 0, 2.0), (e * .10, 0, 2.04), (e * .13, 0, 2.08), (e * .14, 0, 2.03)], .005, "stahl_gebuerstet", 6)
    q.loft([[(.13 + a * math.cos(t), c * math.sin(t), z) for t in np.arange(20) * TAU / 20] for a, c, z in ((.015, .008, 1.70), (.055, .025, 1.74), (.060, .032, 1.86), (.052, .020, 1.97), (.012, .006, 2.01))], "beutel_klar")
    q.rbox((.13, -.030, 1.86), (.07, .003, .10), "papier", .001, 1)
    q.tube([(.13, 0, 1.70), (.13, 0, 1.52), (.10, -.03, 1.30), (.06, -.09, 1.18), (.09, -.10, .98), (.03, -.10, .90)], .0035, "schlauch_klar", 6)
    q.revolve([(.0005, 1.54), (.012, 1.54), (.013, 1.60), (.0005, 1.61)], "beutel_klar", 12, "z", (.13, 0, 0))
    q.rbox((0, -.06, 1.18), (.15, .13, .21), "geraet_weiss", .016, 2).rbox((-.01, -.1265, 1.22), (.10, .003, .06), "schirm_medizin", .001, 1)
    for k in range(3):
        q.rbox((-.04 + k * .035, -.1265, 1.13), (.022, .004, .018), ("rettung_gruen", "taste_grau", "leucht_rot_klein")[k], .003, 1)
    return q


def monitor_patient(bild="mon_kl_ekg"):
    """Patientenmonitor am Wandarm; Mitte des Arms bei T."""
    q = Netz().rbox((0, -.02, 0), (.10, .04, .22), "geraet_grau", .008, 1)
    q.tube([(0, -.03, 0), (0, -.20, .02), (.02, -.30, .02)], .022, "alu_hell", 12)
    M = at(.02, -.36, .04, 0, -.12)
    q.add(quad(Netz().rbox((0, 0, 0), (.44, .09, .34), "geraet_weiss", .02, 2), -.195, -.125, .195, .135, -.0462, bild), M)
    for k in range(5):
        q.add(Netz().rbox((-.15 + k * .05, -.047, -.148), (.030, .006, .014), "taste_grau", .002, 1), M)
    for k, m in enumerate(("ordner_gruen", "taste_rot", "leitlinie_gelb")):
        q.tube([(-.16 + k * .03, -.36, -.12), (-.18 + k * .02, -.38, -.40 - k * .05), (-.06 + k * .05, -.30, -.62), (.10 + k * .02, -.24, -.45)], .004, m, 6)
    return q


def medienleiste(H, T, w=1.8, licht=True):
    """Versorgungsleiste über dem Bett mit Gasanschlüssen, Steckdosen und Leselicht."""
    def netz():
        q = Netz()
        q.rbox((0, -.045, 0), (w, .09, .24), "geraet_weiss", .018, 2)
        q.rbox((0, -.092, -.02), (w - .06, .004, .12), "alu_hell", .001, 1)
        q.rbox((0, -.050, .124), (w - .10, .06, .010), "led_feld", .002, 1)
        for i, m in enumerate(("leitlinie_blau", "gestell_schwarz", "leitlinie_gelb")):
            q.revolve([(.0005, -.118), (.020, -.118), (.026, -.110), (.026, -.090)][::-1], m, 18, "y", (-w / 2 + .22 + i * .11, 0, -.02))
        for i in range(4):
            q.rbox((.05 + i * .10, -.096, -.02), (.076, .008, .076), "lack_weiss_matt", .004, 1)
            q.revolve([(.0005, -.1005), (.020, -.1005)], "taste_grau", 16, "y", (.05 + i * .10, 0, -.02))
        q.rbox((w / 2 - .22, -.10, -.02), (.07, .02, .10), "leitlinie_rot", .004, 1)
        return q
    H.viel(f"medienleiste_{round(w * 100)}", netz, T)
    if licht:
        p = np.asarray(T, float) @ np.array([0, -.4, .35, 1])
        H.lampe(*p[:3], .5, 3.0)


def nachttisch():
    q = Netz()
    _rollen(q, (-.17, .17), (-.08, -.40), r=.03)
    q.rbox((0, -.24, .42), (.46, .46, .62), "moebel_weiss", .008, 1)
    for z, h in ((.62, .16), (.32, .38)):
        q.rbox((0, -.478, z), (.44, .018, h), "laminat_hell", .003, 1), q.rbox((0, -.495, z + h / 2 - .04), (.14, .014, .012), "stahl_gebuerstet", .004, 1)
    q.rbox((0, -.24, .745), (.50, .50, .025), "laminat_hell", .006, 1)
    return q


def liege():
    """Untersuchungsliege mit Papierauflage, Kopf bei y = 0."""
    q = Netz()
    for x in (-.24, .24):
        for y in (-.2, -1.7):
            q.rbox((x, y, .30), (.045, .045, .60), "stahl_gebuerstet", .005, 1)
        q.rbox((x, -.95, .585), (.045, 1.55, .045), "stahl_gebuerstet", .005, 1)
    q.rbox((0, -1.28, .665), (.64, 1.26, .11), "polster_petrol", .03, 3)
    q.add(Netz().rbox((0, .30, .055), (.64, .62, .11), "polster_petrol", .03, 3), at(0, -.63, .61, 0, .42))
    a = .42
    pts = [(-1.905, .55), (-1.90, .724), (-.66, .724), (-.63 + .60 * math.cos(a) - .112 * math.sin(a), .61 + .60 * math.sin(a) + .115 * math.cos(a))]
    G = [[(x, y, z) for y, z in pts] for x in (-.25, .25)]
    t = Netz().grid(G, "papier")
    q.grid(G, "papier", flip=bool(np.concatenate(t.N)[1][2] < 0))
    return q


def geraetewagen(bild="mon_kl_ekg", farbe="leitlinie_tuerkis"):
    """Fahrbarer Turm mit Bildschirm, Schubladen und Kabeln (Beatmung, EKG)."""
    q = Netz()
    _rollen(q, (-.22, .22), (-.06, -.46), r=.05)
    q.rbox((0, -.26, .15), (.56, .52, .05), "geraet_grau", .02, 2)
    q.rbox((0, -.26, .52), (.44, .42, .68), "geraet_weiss", .02, 2)
    for k in range(3):
        q.rbox((0, -.474, .30 + k * .19), (.40, .012, .17), "geraet_weiss", .006, 1).rbox((0, -.486, .345 + k * .19), (.20, .012, .014), farbe, .004, 1)
    q.rbox((0, -.26, .88), (.52, .50, .035), "geraet_grau", .012, 2)
    q.rbox((0, -.22, 1.02), (.40, .32, .24), "geraet_weiss", .02, 2)
    for k in range(3):
        q.revolve([(.0005, -.405), (.022, -.405), (.026, -.395), (.026, -.38)][::-1], "geraet_grau", 18, "y", (-.12 + k * .12, 0, .95))
        q.revolve([(.0005, -.386), (.018, -.386)], "beutel_klar", 14, "y", (-.12 + k * .12, 0, 1.06))
    q.tube([(0, -.16, 1.14), (0, -.16, 1.36)], .022, "alu_hell", 12)
    M = at(0, -.20, 1.45, 0, -.10)
    q.add(quad(Netz().rbox((0, 0, 0), (.44, .06, .32), "geraet_schwarz", .012, 2), -.205, -.145, .205, .145, -.0312, bild), M)
    for e in (-1, 1):                                            # Beatmungsschläuche
        P = [(e * .10, -.38, .98), (e * .16, -.54, .96), (e * .22, -.60, .70), (e * .10, -.66, .62), (0, -.62, .84)]
        q.tube(_weich(P), [.017 if i % 2 else .014 for i in range(len(_weich(P)))], "schlauch_klar", 10)
    q.tube([(-.27, -.04, .88), (-.27, .0, .98), (.27, .0, .98), (.27, -.04, .88)], .012, "stahl_gebuerstet", 10)
    return q


def _weich(P, n=9):
    Q = []
    for i in range(len(P) - 1):
        p0, p1, p2, p3 = (np.array(P[max(0, min(len(P) - 1, i + d))], float) for d in (-1, 0, 1, 2))
        Q += [tuple(.5 * (2 * p1 + (p2 - p0) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (3 * p1 - p0 - 3 * p2 + p3) * t ** 3)) for t in np.linspace(0, 1, n, endpoint=False)]
    return Q + [tuple(P[-1])]


def verbandwagen(rot=False):
    """Schubladenwagen mit Ablage; rot = Notfallwagen mit Defibrillator."""
    q = Netz()
    f = "notfall_rot" if rot else "leitlinie_tuerkis"
    _rollen(q, (-.28, .28), (-.07, -.43), r=.05)
    q.rbox((0, -.25, .50), (.66, .46, .74), "geraet_weiss", .012, 2)
    for k, (z, h) in enumerate(((.20, .20), (.38, .14), (.53, .14), (.67, .12), (.795, .10))):
        q.rbox((0, -.487, z), (.63, .016, h - .008), f, .005, 1), q.rbox((0, -.502, z + h / 2 - .032), (.30, .016, .014), "alu_hell", .004, 1)
    q.rbox((0, -.25, .885), (.70, .50, .03), "stahl_gebuerstet", .008, 1)
    for a, c in (((-.35, 0), (.35, 0)), ((-.35, -.5), (-.35, 0)), ((.35, -.5), (.35, 0))):
        q.tube([(*a, .93), (*c, .93)], .006, "stahl_gebuerstet", 6)
    if rot:
        q.rbox((-.12, -.24, 1.01), (.32, .26, .22), "geraet_grau", .025, 2)
        quad(q, -.25, .97, -.03, 1.09, -.3712, "mon_kl_ekg")
        for e in (-1, 1):
            q.rbox((.10 + e * .0, -.18 - .09 * (e > 0), 1.00), (.06, .07, .12), "leitlinie_gelb", .012, 1)
        q.tube(_weich([(.06, -.36, .94), (.16, -.40, .92), (.22, -.30, .91), (.18, -.20, .95)]), .006, "gestell_schwarz", 6)
    else:
        for i in range(3):
            q.rbox((-.22 + i * .15, -.12, .955), (.13, .11, .11), "papier", .004, 1).rbox((-.22 + i * .15, -.1765, .955), (.11, .002, .05), ("leitlinie_blau", "leitlinie_tuerkis", "ordner_gruen")[i], .001, 1)
        q.revolve([(.0005, .90), (.035, .90), (.035, 1.03), (.012, 1.05), (.012, 1.08), (.0005, 1.08)], "desinfekt", 18, "z", (.25, -.14, 0))
        q.loft([[(-.12 + a * x, -.34 + a * y, z) for x, y in rrect(-.13, -.07, .13, .07, .05, 5)] for a, z in ((.8, .902), (1.0, .945), (1.03, .95), (.95, .945), (.78, .908))], "stahl_gebuerstet", True, True)
    return q


def vorhang_kabine(H, p, h=2.35, seed=1, mat="vorhang_tuerkis", auf=.0):
    """Trennvorhang an einer Deckenschiene entlang der Punkte p [(x, y), …], Decke bei 3,0 m. auf: Anteil, der zusammengeschoben ist."""
    b = H.z("vorhaenge")
    P = [np.array(v, float) for v in p]
    b.tube([(*v, h + .12) for v in P], .014, "alu_hell", 8)
    for v in P:
        b.tube([(*v, h + .12), (*v, 3.18)], .006, "alu_hell", 6)
    S, L = [], 0
    for a, c in zip(P, P[1:]):
        l = np.linalg.norm(c - a)
        d = (c - a) / l
        for t in np.arange(0, l, .022):
            S.append((a + d * t, np.array([-d[1], d[0]]), L + t))
        L += l
    S = [s for s in S if s[2] >= L * auf]
    r = random.Random(seed)
    ph = r.uniform(0, 6)
    k = 26 / (1 - auf * .3)
    G = [[(*(s + n * (.030 + .02 * f) * math.sin(k * u + ph + .5 * math.sin(3 * u))), z) for s, n, u in S] for f, z in ((0, h + .08), (.3, h - .4), (.8, 1.2), (1.2, .38))]
    b.grid(G, mat), b.grid(G, mat, flip=True)
    N = [[(*(s + n * .030 * math.sin(k * u + ph + .5 * math.sin(3 * u))), z) for s, n, u in S] for z in (h + .08, h + .105)]
    b.grid(N, "alu_hell"), b.grid(N, "alu_hell", flip=True)


def op_leuchte(H, x, y, decke=3.2, rz=0.0):
    def netz():
        q = Netz()
        q.revolve([(.0005, 0), (.16, 0), (.16, -.05), (.05, -.08), (.05, -.45), (.0005, -.45)][::-1], "geraet_weiss", 32, "z")
        for i, (a, l, z, r) in enumerate(((.5, .85, -.42, .34), (2.9, .75, -.32, .28))):
            c, s = math.cos(a), math.sin(a)
            q.tube([(0, 0, z), (c * l, s * l, z), (c * l, s * l, z - .28)], .030, "geraet_weiss", 14)
            q.tube([(c * l, s * l, z - .26), (c * (l + r * .9), s * (l + r * .9), z - .32), (c * (l + r), s * (l + r), z - .48)], .022, "geraet_weiss", 12)
            M = at(c * l, s * l, z - .52, 0, .18 if i else -.14)
            q.add(Netz().revolve([(.0005, .07), (r * .5, .065), (r * .95, .03), (r, .0), (r * .97, -.02), (.0005, -.02)][::-1], "geraet_weiss", 40, "z"), M)
            for k in range(19):
                rr = 0 if k == 0 else (r * .42 if k < 7 else r * .78)
                w = TAU * k / 6 if k < 7 else TAU * k / 12
                q.add(Netz().revolve([(.0005, -.0225), (r * .13, -.0225)], "led_feld", 14, "z", (rr * math.cos(w), rr * math.sin(w), 0)), M)
            q.add(Netz().revolve([(.0005, -.10), (.022, -.10), (.025, -.02)][::-1], "geraet_grau", 14, "z"), M)
        return q
    H.viel("op_leuchte", netz, at(x, y, decke, rz))
    H.lampe(x, y, decke - .95, 2.6, 4.5)


def op_tisch():
    """OP-Tisch, Kopf bei +y, Mitte im Ursprung."""
    q = Netz()
    q.rbox((0, .05, .06), (.62, 1.0, .11), "stahl_gebuerstet", .03, 2)
    q.rbox((0, .05, .42), (.30, .38, .62), "stahl_gebuerstet", .02, 2), q.rbox((0, .05, .60), (.36, .44, .20), "geraet_grau", .02, 2)
    q.rbox((0, 0, .78), (.54, 1.95, .05), "stahl_gebuerstet", .01, 1)
    for y, l in ((.80, .34), (.30, .62), (-.52, .98)):
        q.rbox((0, y, .845), (.56, l, .08), "leder_schwarz", .025, 3)
    G = [[(x * .30 if abs(x) < .98 else math.copysign(.32, x), y, .892 + .006 * math.sin(8 * y + 5 * x) if abs(x) < .98 else .62 + .02 * math.sin(6 * y)) for x in np.linspace(-1, 1, 15)] for y in np.linspace(-1.02, .52, 25)]
    t = Netz().grid(G, "op_tuch")
    f = bool(np.concatenate(t.N)[7][2] < 0)
    q.grid(G, "op_tuch", flip=f), q.grid(G, "op_tuch", flip=not f)
    for e in (-1, 1):                                            # Armlagerung
        q.add(Netz().rbox((0, .30, 0), (.14, .60, .05), "leder_schwarz", .02, 2), at(e * .28, .55, .84, -e * 1.2))
    t = Netz()
    _kissen(t, 0, .84, .915, .36, .26, .08, "op_tuch")
    q.add(t)
    return q


def instrumententisch(seed=1):
    q = Netz()
    _rollen(q, (-.42, .42), (-.24, .24), r=.045)
    for x in (-.42, .42):
        for y in (-.24, .24):
            q.tube([(x, y, .10), (x, y, .90)], .013, "stahl_gebuerstet", 10)
    q.rbox((0, 0, .91), (.92, .56, .02), "stahl_gebuerstet", .006, 1).rbox((0, 0, .30), (.86, .50, .015), "stahl_gebuerstet", .004, 1)
    q.rbox((0, 0, .923), (.98, .60, .006), "op_tuch", .003, 1)
    for e in (-1, 1):
        q.rbox((0, e * .302, .80), (.98, .006, .25), "op_tuch", .002, 1)
    r = random.Random(seed)
    for i in range(11):                                          # Klemmen, Scheren, Skalpelle
        x, a = -.40 + i * .058, r.uniform(-.05, .05)
        M = at(x, -.08, .932, a)
        l = r.uniform(.14, .19)
        for e in (-1, 1):
            q.add(Netz().tube([(e * .003, l * .55, 0), (e * .004, .02, 0), (e * .014, -l * .35, 0)], .0035, "chrom", 6), M)
            if i % 4 != 3:
                q.add(Netz().tube([(e * .014 + .010 * math.cos(t), -l * .35 - .012 + .012 * math.sin(t), 0) for t in np.linspace(0, TAU, 13)], .0025, "chrom", 5, False), M)
    for x, y, s in ((.30, .10, 1.0), (.33, -.14, .7)):
        q.loft([[(x + s * a * .10 * math.cos(t), y + s * a * .075 * math.sin(t), z) for t in np.arange(24) * TAU / 24] for a, z in ((.7, .928), (1.0, .965), (1.04, .97), (.95, .966), (.66, .934))], "chrom", True, True)
    q.rbox((-.12, .16, .945), (.30, .16, .035), "op_tuch", .012, 2)
    return q


def ct(H, T):
    """Computertomograph: Ring mit Öffnung, davor der Patiententisch. Mitte des Rings bei T, Tisch nach -y."""
    def netz():
        q = Netz()
        W, HH, R, c = 2.10, 1.95, .38, 1.02
        P = rrect(-W / 2, .06, W / 2, HH, .34, 10)
        K = lambda r: kreis(0, c, r, 48)
        extrude(q, P, -.40, .40, "geraet_weiss", None, .07, holes=[K(.46)])
        for s in (-1, 1):                                        # Trichter zur Öffnung
            q.revolve([(.462, s * .40), (.44, s * .39), (.395, s * .26), (R, s * .10), (R, 0)][::(1 if s < 0 else -1)], "geraet_weiss", 64, "y", (0, 0, c))
            q.revolve([(.372, s * .015), (.379, s * .015)], "leuchttuerkis", 64, "y", (0, 0, c))
        q.revolve([(.50, -.409), (.53, -.409)][::-1], "leuchttuerkis", 72, "y", (0, 0, c))
        q.rbox((0, 0, .04), (W - .3, .70, .08), "geraet_grau", .02, 1)
        for e in (-1, 1):
            q.rbox((e * .78, -.412, 1.05), (.18, .012, .30), "geraet_schwarz", .008, 1)
            for k in range(6):
                q.rbox((e * .78 + (-.04 if k % 2 else .04), -.420, 1.13 - (k // 2) * .07), (.05, .006, .04), ("rettung_gruen", "taste_grau", "taste_grau", "taste_grau", "taste_grau", "leucht_rot_klein")[k], .004, 1)
        q.rbox((0, -.41, 1.70), (.52, .012, .10), "geraet_schwarz", .006, 1)
        text(q, "BEREIT", HALB, .055, "leuchttuerkis", at(0, -.418, 1.68), 0, space=.01)
        # Tisch
        q.rbox((0, -1.75, .34), (.52, 1.50, .60), "geraet_weiss", .05, 3), q.rbox((0, -1.75, .05), (.62, 1.7, .10), "geraet_grau", .02, 1)
        q.rbox((0, -1.62, .70), (.46, 2.10, .10), "geraet_weiss", .03, 2)
        S = [(-.23, .10), (-.18, .045), (-.08, .012), (0, .004), (.08, .012), (.18, .045), (.23, .10)]
        G = [[(x, y, .775 + z) for x, z in S] for y in np.linspace(-2.75, .25, 5)]
        t = Netz().grid(G, "polster_petrol")
        f = bool(np.concatenate(t.N)[3][2] < 0)
        q.grid(G, "polster_petrol", flip=f), q.grid([[(x, y, z - .035) for x, y, z in r] for r in G], "geraet_weiss", flip=not f)
        for e in (-1, 1):
            q.tube([(e * .235, -2.75, .872), (e * .235, .25, .872)], .018, "geraet_weiss", 8)
        t = Netz()
        _kissen(t, 0, 0, .845, .34, .26, .08, "bettwaesche")
        q.add(t, at(0, -.35, 0))
        return q
    H.z("ct").add(netz(), T)
    wand_T(H, T, -1.05, -.4, 0, 1.05, .4, 1.95), wand_T(H, T, -.31, -2.75, 0, .31, -.4, .87)


def roentgen(H, T, decke=3.2):
    """Röntgenplatz: Tisch mit Schwimmplatte, Strahler an Deckenschienen. Mitte des Tisches bei T."""
    q = Netz()
    q.rbox((0, 0, .36), (1.10, .56, .64), "geraet_weiss", .04, 3), q.rbox((0, 0, .04), (1.2, .64, .08), "geraet_grau", .015, 1)
    q.rbox((0, 0, .72), (2.20, .74, .06), "geraet_grau", .02, 2), q.rbox((0, 0, .765), (2.10, .66, .03), "platte_karbon", .008, 1)
    for e in (-1, 1):
        q.rbox((0, e * .375, .72), (2.1, .02, .035), "stahl_gebuerstet", .004, 1)
        q.rbox((0, e * 1.0, decke - .06), (4.2, .10, .10), "alu_hell", .008, 1)
        q.rbox((e * .55 + .1, 0, decke - .15), (.10, 2.3, .09), "alu_hell", .008, 1)
    X = .1
    q.rbox((X, 0, decke - .26), (1.2, .50, .16), "geraet_weiss", .03, 2)
    for k, (r, a, c) in enumerate(((.13, decke - .34, 2.55), (.105, 2.60, 2.25), (.082, 2.30, 1.98))):
        q.tube([(X, 0, a), (X, 0, c)], r, "geraet_weiss" if k % 2 == 0 else "geraet_grau", 24)
    q.rbox((X, 0, 1.96), (.30, .30, .14), "geraet_weiss", .03, 2)
    q.revolve([(.0005, -.32), (.12, -.32), (.145, -.29), (.145, .29), (.12, .32), (.0005, .32)], "geraet_weiss", 32, "x", (X, 0, 1.84))
    q.rbox((X, 0, 1.68), (.26, .26, .14), "geraet_grau", .02, 2), q.rbox((X, 0, 1.60), (.20, .20, .03), "geraet_schwarz", .006, 1)
    q.rbox((X, -.20, 1.84), (.30, .10, .22), "geraet_schwarz", .015, 1).rbox((X, -.252, 1.86), (.22, .004, .13), "schirm_medizin", .001, 1)
    q.tube([(X - .22, -.24, 1.72), (X - .22, -.32, 1.72), (X + .22, -.32, 1.72), (X + .22, -.24, 1.72)], .013, "gestell_schwarz", 10)
    b = H.z("roentgen")
    b.add(q, T)
    wand_T(H, T, -1.1, -.37, 0, 1.1, .37, .8)
    p = np.asarray(T, float) @ np.array([X, 0, 1.5, 1])
    H.lampe(*p[:3], .5, 1.6)


def rasterwand():
    """Wandstativ für Lungenaufnahmen."""
    q = Netz().rbox((0, -.06, 1.10), (.16, .12, 2.15), "geraet_weiss", .015, 2).rbox((0, -.21, .03), (.5, .40, .06), "geraet_grau", .015, 1)
    q.rbox((0, -.20, 1.35), (.56, .12, .60), "geraet_weiss", .025, 2).rbox((0, -.262, 1.35), (.46, .006, .48), "platte_karbon", .003, 1)
    for a, c in (((-.20, 1.35), (.20, 1.35)), ((0, 1.13), (0, 1.57))):
        q.flat([(x, -.2655, z) for x, z in strich(*a, *c, .004)], "schrift_hellgrau", n=(0, -1, 0))
    for e in (-1, 1):
        q.tube([(e * .28, -.18, 1.52), (e * .36, -.22, 1.52), (e * .38, -.32, 1.44), (e * .38, -.32, 1.28)], .012, "gestell_schwarz", 10)
    return q


def spendeliege(farbe="polster_petrol"):
    """Blutspendesessel: Rückenlehne, Sitz und Beinteil gepolstert, breite Armauflagen. Kopf bei y = 0."""
    q = Netz()
    prof = [(-.10, 1.22), (-.02, 1.16), (-.45, .50), (-.98, .46), (-1.62, .30), (-1.66, .40), (-1.02, .58), (-.56, .62), (-.20, 1.20)]
    wange(q, prof, -.29, .29, farbe, .025)
    for k, (a, c) in enumerate((((-.52, .60), (-.36, .87)), ((-.32, .93), (-.17, 1.17)))):
        d = math.atan2(c[1] - a[1], c[0] - a[0])
        q.add(Netz().rbox((0, 0, .015), (.50, math.dist(a, c) - .02, .07), farbe, .03, 3), at(0, (a[0] + c[0]) / 2, (a[1] + c[1]) / 2, 0, d))
    q.rbox((0, -.75, .635), (.50, .42, .06), farbe, .025, 3)
    q.rbox((0, -.72, .25), (.34, .60, .38), "geraet_weiss", .03, 2), q.rbox((0, -.72, .04), (.52, .95, .07), "geraet_grau", .02, 2)
    for e in (-1, 1):
        q.tube([(e * .33, -.42, .40), (e * .36, -.46, .74)], .018, "stahl_gebuerstet", 10)
        q.rbox((e * .38, -.70, .77), (.17, .62, .06), farbe, .028, 3)
    return q


def blutwippe():
    """Mischwaage mit Blutbeutel auf Rollständer."""
    q = Netz()
    q.rbox((0, 0, .03), (.36, .36, .05), "geraet_grau", .015, 2), q.tube([(0, 0, .05), (0, 0, .56)], .022, "stahl_gebuerstet", 12)
    q.rbox((0, 0, .62), (.24, .30, .13), "geraet_weiss", .02, 2).rbox((0, -.152, .63), (.14, .004, .05), "schirm_medizin", .001, 1)
    q.add(Netz().rbox((0, 0, 0), (.22, .28, .012), "stahl_gebuerstet", .004, 1).rbox((0, 0, .02), (.13, .19, .03), "blutbeutel", .014, 2).rbox((0, .02, .0365), (.09, .09, .002), "papier", .0006, 1), at(0, 0, .705, 0, .09))
    q.tube(_weich([(0, .09, .73), (.05, .20, .80), (.22, .26, .86), (.34, .16, .82)]), .0035, "blutbeutel", 6)
    return q


def spenderpaar(H, T):
    """Desinfektionsspender und Handschuhboxen an der Wand."""
    def netz():
        q = Netz().rbox((0, -.05, 0), (.10, .09, .24), "geraet_weiss", .012, 2).rbox((0, -.097, .03), (.05, .004, .13), "desinfekt", .002, 1)
        q.rbox((0, -.10, -.09), (.05, .10, .012), "alu_hell", .004, 1)
        for i, m in enumerate(("leitlinie_blau", "leitlinie_tuerkis", "ordner_grau")):
            q.rbox((.24, -.05, .11 - i * .11), (.24, .09, .10), "papier", .004, 1).rbox((.24, -.0965, .11 - i * .11), (.20, .002, .07), m, .001, 1)
            _kissen(q, .24, -.10, .11 - i * .11, .08, .03, .03, "handschuh")
        return q
    H.viel("spenderpaar", netz, T)


def handlauf(H, p0, p1, z=.92):
    """Holzhandlauf mit Wandschutz im Krankenhausflur."""
    b = H.z("handlauf")
    p0, p1 = np.array(p0, float), np.array(p1, float)
    L = float(np.linalg.norm(p1 - p0))
    if L < .4:
        return
    T = at(*p0, 0, math.atan2(*(p1 - p0)[::-1]))
    b.add(Netz().rbox((L / 2, -.075, z), (L - .1, .045, .10), "eiche", .018, 2).rbox((L / 2, -.012, .36), (L - .02, .024, .20), "wandschutz", .006, 1), T)
    for i in range(max(2, round(L / 1.2))):
        x = .15 + i * (L - .3) / (max(2, round(L / 1.2)) - 1)
        b.add(Netz().rbox((x, -.03, z - .02), (.04, .06, .03), "stahl_gebuerstet", .006, 1), T)


def aufzug(H, T, i, etage="0"):
    """Aufzugtür mit Edelstahlrahmen und Anzeige; Wand bei y = 0."""
    b = H.z("aufzug")
    w, h = 1.4, 2.2
    q = Netz()
    extrude(q, [(-w / 2 - .14, 0), (-w / 2, 0), (-w / 2, h), (w / 2, h), (w / 2, 0), (w / 2 + .14, 0), (w / 2 + .14, h + .24), (-w / 2 - .14, h + .24)], -.02, .035, "stahl_gebuerstet", None, .006)
    for e in (-1, 1):
        q.rbox((e * w / 4, .012, h / 2), (w / 2 - .003, .02, h - .01), "stahl_gebuerstet", .002, 1)
    q.rbox((0, .004, h / 2), (.004, .02, h), "gestell_schwarz", .001, 1)
    q.rbox((0, -.037, h + .12), (.34, .006, .12), "geraet_schwarz", .002, 1)
    text(q, etage, HALB, .075, "leuchttuerkis", at(.03, -.0412, h + .093), 0)
    q.flat([(x - .06, -.0412, z + h + .12) for x, z in ((-.03, -.02), (.03, -.02), (0, .03))], "leuchttuerkis", n=(0, -1, 0))
    q.rbox((0, -.06, .003), (w, .10, .006), "stahl_gebuerstet", .001, 1)
    q.rbox((w / 2 + .34, -.008, 1.10), (.11, .016, .26), "stahl_gebuerstet", .004, 1)
    for z in (1.15, 1.05):
        q.revolve([(.0005, -.024), (.020, -.024), (.024, -.016)][::-1], "leuchttuerkis" if z > 1.1 else "alu_hell", 18, "y", (w / 2 + .34, 0, z))
    b.add(q, T)


def ultraschall():
    q = geraetewagen("mon_kl_ultraschall", "leitlinie_blau")
    q.add(Netz().rbox((0, 0, 0), (.50, .26, .03), "geraet_grau", .012, 2).rbox((0, -.01, .018), (.40, .16, .006), "taste_grau", .002, 1), at(0, -.62, .90, 0, .10))
    for k in range(3):
        q.tube([(.28, -.35 - k * .06, .98), (.28, -.35 - k * .06, .88)], [.016, .011], "geraet_weiss", 10)
        q.tube(_weich([(.28, -.35 - k * .06, .88), (.31, -.34 - k * .06, .55), (.29, -.25, .40), (.23, -.2, .62)]), .005, "geraet_schwarz", 6)
    return q


def zentrifuge():
    q = Netz().rbox((0, 0, .15), (.42, .46, .28), "geraet_weiss", .04, 3)
    q.revolve([(.0005, .33), (.12, .325), (.165, .30), (.17, .285)][::-1], "geraet_grau", 36, "z", (0, .02, 0))
    q.rbox((0, -.232, .10), (.30, .006, .09), "geraet_schwarz", .003, 1).rbox((-.06, -.236, .105), (.12, .004, .045), "schirm_medizin", .001, 1)
    for k in range(3):
        q.rbox((.05 + k * .035, -.237, .105), (.022, .005, .022), ("rettung_gruen", "taste_grau", "leucht_rot_klein")[k], .004, 1)
    return q


def roehrchen(farbe="taste_rot"):
    """Ständer mit Blutröhrchen."""
    q = Netz()
    for z in (.008, .055):
        q.rbox((0, 0, z), (.26, .085, .008), "geraet_weiss", .002, 1)
    for e in (-1, 1):
        q.rbox((e * .127, 0, .032), (.006, .085, .06), "geraet_weiss", .001, 1)
    for i in range(8):
        for j in range(3):
            if (i * 3 + j * 5) % 7 != 3:
                x, y = -.108 + i * .031, -.026 + j * .026
                q.tube([(x, y, .012), (x, y, .095)], .0065, "glas_klar", 8), q.tube([(x, y, .013), (x, y, .055)], .0055, "blutbeutel", 8)
                q.tube([(x, y, .090), (x, y, .108)], .008, (farbe, "leitlinie_blau", "leitlinie_gelb")[(i // 3 + j) % 3], 10)
    return q


def laborzeile(H, T, w, oben=True, spuele=False):
    """Labortisch mit Unterschränken, Reagenzregal darüber."""
    T = np.asarray(T, float)
    n = max(1, round(w / .7))
    q = Netz().rbox((0, -.36, .89), (w, .74, .04), "arbeitsplatte_weiss", .006, 1).rbox((0, -.33, .06), (w - .04, .56, .12), "gestell_grau", .003, 1).rbox((0, -.33, .49), (w, .62, .75), "moebel_weiss", .003, 1)
    for i in range(n):
        x = -w / 2 + (i + .5) * w / n
        q.rbox((x, -.65, .43), (w / n - .008, .018, .60), "moebel_weiss", .004, 1), q.rbox((x, -.65, .80), (w / n - .008, .018, .13), "leitlinie_tuerkis", .004, 1)
        q.rbox((x, -.667, .80), (.16, .014, .012), "stahl_gebuerstet", .004, 1), q.rbox((x, -.667, .69), (.16, .014, .012), "stahl_gebuerstet", .004, 1)
    if oben:
        for z in (1.42, 1.74):
            q.rbox((0, -.15, z), (w, .28, .02), "glas_klar" if z > 1.5 else "moebel_weiss", .003, 1), q.rbox((0, -.292, z + .035), (w, .006, .010), "stahl_gebuerstet", .001, 1)
        for i in range(n + 1):
            q.rbox((-w / 2 + .012 + i * (w - .024) / n, -.15, 1.58), (.02, .26, .36), "alu_hell", .003, 1)
        q.rbox((0, -.16, 1.40), (w - .2, .05, .015), "led_feld", .003, 1)
        r = random.Random(int(w * 100))
        x = -w / 2 + .08
        while x < w / 2 - .08:                                   # Flaschen und Gläser
            for z in (1.43, 1.75):
                if r.random() < .78:
                    m, a, h = r.choice((("glas_braun", .038, .17), ("beutel_klar", .042, .14), ("geraet_weiss", .034, .15), ("desinfekt", .036, .16), ("glas_braun", .030, .12)))
                    y = -.13 - r.uniform(0, .06)
                    q.revolve([(.0005, z), (a, z), (a, z + h * .72), (a * .42, z + h * .86), (a * .42, z + h * .93), (.0005, z + h * .93)], m, 18, "z", (x, y, 0))
                    q.revolve([(.0005, z + h), (a * .5, z + h), (a * .5, z + h * .90), (.0005, z + h * .90)][::-1], r.choice(("taste_rot", "leitlinie_blau", "geraet_schwarz")), 14, "z", (x, y, 0))
            x += r.uniform(.085, .13)
    H.z("labor").add(q, T)
    wand_T(H, T, -w / 2, -.73, 0, w / 2, 0, .91)
    if oben:
        wand_T(H, T, -w / 2, -.29, 1.38, w / 2, 0, 2.0)


def waschplatz(H, T):
    """Chirurgische Waschrinne aus Edelstahl mit drei Armhebeln."""
    def netz():
        q = Netz()
        w = 2.4
        prof = [(-.02, .98), (-.02, .70), (-.30, .62), (-.52, .78), (-.56, .98), (-.53, .99), (-.49, .80), (-.30, .66), (-.05, .73), (-.05, .98)]
        wange(q, prof, -w / 2, w / 2, "stahl_gebuerstet", .004)
        for e in (-1, 1):
            wange(q, [(-.02, .66), (-.30, .60), (-.56, .78), (-.57, 1.0), (-.02, 1.0)], e * w / 2 - .012, e * w / 2 + .012, "stahl_gebuerstet", .004)
        q.rbox((0, -.01, 1.32), (w, .02, .70), "stahl_gebuerstet", .004, 1), q.rbox((0, -.10, .34), (w - .5, .16, .55), "stahl_gebuerstet", .01, 1)
        for i in range(3):
            x = -.8 + i * .8
            q.tube([(x, -.02, 1.18), (x, -.12, 1.20), (x, -.26, 1.22), (x, -.30, 1.16)], .012, "chrom", 12)
            q.tube([(x, -.05, 1.14), (x, -.10, 1.10), (x + .02, -.32, 1.08)], .008, "chrom", 8)
            q.rbox((x + .26, -.06, 1.34), (.10, .09, .22), "geraet_weiss", .012, 2), q.rbox((x + .26, -.14, 1.22), (.03, .16, .008), "chrom", .003, 1)
        return q
    H.viel("waschrinne", netz, T)
    wand_T(H, T, -1.2, -.56, 0, 1.2, 0, 1.0)


def vitrine(H, T, w=2.2):
    """Kühlvitrine im Café mit gebogener Scheibe; Verkäufer bei +y."""
    T = np.asarray(T, float)
    q = Netz().rbox((0, 0, .42), (w, .78, .84), "eiche", .01, 1).rbox((0, 0, .05), (w - .06, .70, .10), "gestell_schwarz", .004, 1)
    q.rbox((0, 0, .86), (w, .80, .04), "marmor_dunkel", .006, 1), q.rbox((0, .12, 1.36), (w, .50, .03), "marmor_dunkel", .006, 1)
    G = [[(x, y, z) for y, z in ((-.38, .88), (-.375, 1.12), (-.33, 1.28), (-.22, 1.35), (-.12, 1.36))] for x in (-w / 2 + .01, w / 2 - .01)]
    q.grid(G, "glas_klar", cv=False), q.grid(G, "glas_klar", flip=True)
    for e in (-1, 1):
        q.flat([(e * (w / 2 - .005), y, z) for y, z in ((-.38, .88), (.36, .88), (.36, 1.35), (-.12, 1.35), (-.22, 1.34), (-.33, 1.27), (-.375, 1.12))], "glas_klar", n=(e, 0, 0))
        q.rbox((e * (w / 2 - .012), .35, 1.12), (.024, .03, .46), "stahl_gebuerstet", .004, 1)
    q.rbox((0, .06, 1.10), (w - .06, .52, .008), "glas_klar", .002, 1), q.rbox((0, .10, 1.338), (w - .1, .04, .012), "led_feld", .002, 1)
    H.z("cafe").add(q, T)
    wand_T(H, T, -w / 2, -.4, 0, w / 2, .4, 1.37)
    for i, (n, x, y, z) in enumerate((("carrot_cake", -.75, -.05, .885), ("strawberry_chocolate_cake", -.25, -.05, .885), ("carrot_cake", .30, -.05, .885), ("croissant", .72, -.12, .885), ("croissant", .90, .02, .885), ("croissant", .78, .12, .885), ("croissant", -.8, .06, 1.106), ("croissant", -.6, .10, 1.106), ("croissant", -.42, .02, 1.106), ("strawberry_chocolate_cake", .35, .06, 1.106))):
        p = T @ np.array([x * w / 2.2, y, z, 1])
        H.ding(n, *[round(float(v), 3) for v in p[:3]], i * 47, solid=False)


def espressomaschine():
    q = Netz().rbox((0, 0, .24), (.72, .48, .36), "geraet_schwarz", .03, 2).rbox((0, 0, .435), (.74, .50, .03), "chrom", .008, 1).rbox((0, -.10, .03), (.72, .60, .05), "chrom", .01, 1)
    for k in range(9):
        q.rbox((-.32 + k * .08, -.27, .058), (.06, .22, .006), "stahl_gebuerstet", .002, 1)
    for e in (-1, 1):
        q.revolve([(.0005, .16), (.045, .16), (.045, .24), (.03, .26), (.0005, .26)], "chrom", 24, "z", (e * .17, -.27, 0))
        q.tube([(e * .17, -.31, .185), (e * .17, -.47, .175)], [.012, .016], "gestell_schwarz", 10)
        q.tube([(e * .34, -.24, .30), (e * .37, -.30, .28), (e * .37, -.32, .10)], .007, "chrom", 8)
        for k in range(4):
            q.rbox((e * .17 - .045 + k * .03, -.242, .34), (.018, .006, .018), "leuchttuerkis" if k == 0 else "chrom", .004, 1)
    for i in range(8):
        q.revolve([(.0005, .45), (.026, .45), (.036, .50), (.034, .502), (.024, .456), (.0005, .456)], "porzellan", 16, "z", (-.28 + (i % 4) * .085 + (.24 if i % 4 > 1 else 0), -.08 + (i // 4) * .10, 0))
    return q


def bistrotisch():
    q = Netz().revolve([(.0005, 0), (.24, 0), (.24, .012), (.05, .03), (.032, .06), (.032, .70), (.10, .72), (.0005, .72)], "gestell_schwarz", 32, "z")
    q.revolve([(.0005, .72), (.36, .72), (.37, .73), (.37, .745), (.36, .752), (.0005, .752)], "eiche", 48, "z")
    return q


def windsack(H, x, y, z):
    b = H.z("bau_dachtechnik")
    b.tube([(x, y, z), (x, y, z + 4.2)], .04, "schrift_weiss", 12)
    for i in range(5):
        r0, r1 = .30 - i * .035, .30 - (i + 1) * .035
        m = "folie_rot" if i % 2 == 0 else "folie_weiss"
        K = lambda k, r: [(x + .1 + k * .42, y + r * math.cos(t), z + 4.0 - k * k * .035 + r * math.sin(t)) for t in np.linspace(0, TAU, 21)]
        G = [K(i, r0), K(i + 1, r1)]
        b.grid(G, m), b.grid(G, m, flip=True)
    b.tube([(x, y, z + 4.15), (x + .1, y, z + 4.28)], .01, "gestell_grau", 6), b.tube([(x, y, z + 3.75), (x + .1, y, z + 3.71)], .01, "gestell_grau", 6)


def logo(b, T, s=1.0, hell=True):
    """Zeichen des Klinikums: abgerundetes Kreuz mit aufgehender Sonne."""
    T = np.asarray(T, float)
    a, c = .17 * s, .5 * s
    P = [(-a, -c), (a, -c), (a, -a), (c, -a), (c, a), (a, a), (a, c), (-a, c), (-a, a), (-c, a), (-c, -a), (-a, -a)]
    extrude(b, rounded(P, .07 * s, 5), 0, .06 * s, "leuchttuerkis" if hell else "schild_tuerkis", T, .012 * s)
    M = T @ at(0, -.0612 * s, -.03 * s, s=s)
    S = [(.13 * math.cos(t), .13 * math.sin(t)) for t in np.linspace(0, math.pi, 21)]
    q = Netz().flat([(x, 0, z) for x, z in S], "schrift_weiss", n=(0, -1, 0))
    for i in range(5):
        w = math.pi * (i + .5) / 5
        q.flat([(x, 0, z) for x, z in strich(.165 * math.cos(w), .165 * math.sin(w), .225 * math.cos(w), .225 * math.sin(w), .022)], "schrift_weiss", n=(0, -1, 0))
    q.flat([(x, 0, z) for x, z in rrect(-.20, -.055, .20, -.030, .012, 3)], "schrift_weiss", n=(0, -1, 0))
    b.add(q, M)
