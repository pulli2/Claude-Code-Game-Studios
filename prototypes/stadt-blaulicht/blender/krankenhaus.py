"""Klinikum Sunrock City. Grundstück 152 x 110 m, Ursprung in der Mitte, Straße bei y = -55. Aufruf: python krankenhaus.py <ausgabeordner>

Erdgeschoss begehbar: Eingangshalle, Café, Blutspende, Sprechzimmer, Notaufnahme mit Wartebereich, Behandlung und Schockraum, Röntgen, CT,
Labor, OP mit Waschraum, zwei Krankenzimmer, Kinderzimmer, Stationsstützpunkt, Treppenhaus. Darüber fünf Bettengeschosse und Hubschrauberplatz.
"""
from klinikteile import *  # noqa: F401,F403
from leben import aktenkoffer, aktenstapel, aushang, blumenkuebel, fahrrad, flasche, garderobe, geher, notizen, person, rucksack, snackautomat, teppich, wimpel, zeitschriften
from polizei import antennenmast, container, fahnenmast, fahrradbuegel, kamera, laborhocker, lampe_aussenwand, sitzbank, zwei

W = .36
PX, PY0, PY1, PD = 46.0, -22.0, 2.0, 4.7                        # Sockelbau: halbe Länge, Süd, Nord, Dachkante
XI, YI0, YI1, HR, HL = PX - W, PY0 + W, PY1 - W, 3.2, 4.2
F1, F2 = -12.0, -9.4                                            # Flurwände
S0, N0 = F1 - .16, F2 + .16                                     # Raumseite der Flurwände
TA, TB, TY = -30.0, 34.0, -15.0                                 # Bettenhaus: West, Ost, Süd
OG = [4.7 + 3.6 * k for k in range(5)]
DACH = OG[-1] + 3.6
FELD = [TA + 3.2 + 3.6 * i for i in range(17)]                  # Fensterachsen des Bettenhauses
K, KT = "wand_klinik", "wand_tuerkis"
SUED = [-36.0, -22.0, -12.0, 12.0, 26.0, 36.0]
NORD = [-35.0, -25.5, -21.0, -17.2, -13.9, -6.0, 5.0, 9.0, 19.0, 26.0, 33.0, 38.5]
TUEREN = {"schock": -40.6, "behandlung": -29.0, "blut": 31.0, "arzt": 41.0}
TUEREN_N = {"roentgen": -40.0, "ct": -30.2, "schalt": -23.2, "wc": -19.0, "treppe": -15.47, "labor": -.4, "wasch": 7.0, "zimmer1": 22.6, "zimmer2": 29.6, "station": 35.8, "kinder": 42.1}
BREIT = {"schock": 1.8, "roentgen": 1.4, "ct": 1.4, "wasch": 1.4, "zimmer1": 1.3, "zimmer2": 1.3, "kinder": 1.3}


# ---- Hülle ----------------------------------------------------------------------------------------------------------------------
def huelle(H):
    Z = Zimmer()
    b = H.z("bau_fassade")
    s, n = lambda x: x + PX, lambda x: PX - x
    w, o = lambda y: PY1 - y, lambda y: y - PY0
    grenzen = lambda xs, f, m: [(min(f(a), f(c)), max(f(a), f(c)), k) for a, c, k in zip([-PX] + [x + .08 for x in xs], [x + .08 for x in xs] + [PX], m)]
    # Sockelbau
    f = [(s(x), 2.9, .85, 2.2, 2, None) for x in (-32.2, -28.6, -25.0, 14.4, 18.6, 22.8, 29.2, 32.8, 39.2, 42.8)] + [(s(x), 2.6, 2.05, 1.0, 2, None) for x in (-43.0, -39.0)] + [(s(-20.0), 1.8, .3, 2.75, 1, None), (s(-13.7), 1.8, .3, 2.75, 1, None)]
    fassade(H, Z, (-PX, PY0), (PX, PY0), -.3, PD, W, "fassade_klinik", K, f, [loch(s(-16.85), 2.6, 0, 2.6, offen=True), loch(s(0), 20.0, 0, 4.1, offen=True)],
            innen=grenzen(SUED, s, [K, K, K, K, "wand_akzent", K, K]))
    f = [(n(x), 2.6, .85, 2.1, 2, None) for x in (-3.2, .2, 3.0, 22.6, 29.6, 35.8, 41.9)] + [(n(-15.47), 1.6, 3.0, 1.4, 1, None), (n(-19.1), 1.8, 2.2, .7, 1, None)]
    f += [(n(x), 2.9, z + .85, 2.1, 2, z) for z in OG for x in FELD if not (z == OG[0] and abs(x + 15.47) < 3.2)] + [(n(-15.47), 1.6, OG[0] + .9, 1.6, 1, None)]
    # Nordwand: Mitte über alle Geschosse, seitlich nur Sockelhöhe
    m = grenzen(NORD, n, ["wand_op", "wand_op", K, "fliesen_wc", KT, K, K, "wand_op", "wand_op", K, K, K, "wand_kinder"])
    T = at(PX, PY1, 0, math.pi)
    teile = [(-PX, TA), (TA, TB), (TB, PX)]
    for a, c in teile:
        hoch = DACH if (a, c) == (TA, TB) else PD
        g = [(q[0] - n(c), *q[1:]) for q in f if n(c) < q[0] < n(a)]
        innen = [(max(u, n(c)) - n(c), min(v, n(a)) - n(c), k) for u, v, k in m if v > n(c) and u < n(a)]
        fassade(H, Z, (c, PY1), (a, PY1), -.3, hoch, W, "fassade_klinik", K, g, innen=innen)
    fassade(H, Z, (-PX, PY1), (-PX, PY0), -.3, PD, W, "fassade_klinik", K, [], [loch(w(-10.7), 2.4, 0, 2.6, offen=True)], innen=[(0, w(-9.32), "wand_op"), (w(-9.32), w(PY0), K)])
    fassade(H, Z, (PX, PY0), (PX, PY1), -.3, PD, W, "fassade_klinik", K, [(o(-18.6), 2.6, .85, 2.2, 2, None), (o(-15.0), 2.6, .85, 2.2, 2, None), (o(-5.4), 2.6, .85, 2.1, 2, None), (o(-1.6), 2.6, .85, 2.1, 2, None)], [loch(o(-10.7), 2.4, 0, 2.6, offen=True)],
            innen=[(0, o(-12.08), K), (o(-12.08), o(-9.32), K), (o(-9.32), o(PY1), "wand_kinder")])
    # Bettenhaus
    t = lambda x: x - TA
    fassade(H, Z, (TA, TY), (TB, TY), PD - .02, DACH, W, "fassade_klinik", K, [(t(x), 2.9, z + .85, 2.1, 2, z) for z in OG for x in FELD], koll=False, raum="raum_klinik")
    seite = [2.6, 6.2, 9.8, 13.4]
    fassade(H, Z, (TA, PY1), (TA, TY), PD - .02, DACH, W, "fassade_klinik", K, [(17 - y, 2.9, z + .85, 2.1, 2, z) for z in OG for y in seite], koll=False, raum="raum_klinik")
    fassade(H, Z, (TB, TY), (TB, PY1), PD - .02, DACH, W, "fassade_klinik", K, [(y, 2.9, z + .85, 2.1, 2, z) for z in OG for y in seite], koll=False, raum="raum_klinik")
    H.wand(TA, TY, PD, TB, PY1, DACH)
    for mat in list(Z.liste):                                    # alle Obergeschosse zeigen Krankenzimmer
        if mat == "raum_wache":
            Z.liste.setdefault("raum_klinik", []).extend(Z.liste.pop(mat))
    Z.fertig(H)
    # Türkise Felder zwischen den Fenstern, Gesimse, dunkler Sockel
    def band(T, felder, L):
        for i, z in enumerate(OG):
            for k in range(len(felder) + 1):
                a, c = (felder[k - 1] + 1.45 if k else .5), (felder[k] - 1.45 if k < len(felder) else L - .5)
                if c - a > .05:
                    b.add(Netz().rbox(((a + c) / 2, -.012, z + 1.9), (c - a, .024, 2.1), ("platte_tuerkis", "platte_tuerkis_hell", "platte_tuerkis_tief")[(k * 7 + i * 5 + k * i) % 3], .004, 1), T)
            b.add(Netz().rbox((L / 2, -.05, z + .02), (L + .1, .10, .10), "alu_hell", .008, 1), T)
    band(at(TA, TY, 0), [t(x) for x in FELD], TB - TA)
    band(at(TB, TY, 0, HALF), seite, 17), band(at(TA, PY1, 0, -HALF), [17 - y for y in seite[::-1]], 17), band(at(TB, PY1, 0, math.pi), [TB - x for x in FELD[::-1]], TB - TA)
    for T, L, cut in ((at(-PX, PY0, 0), 92, [(s(-18.15), s(-15.55)), (s(-10.4), s(10.4))]), (at(PX, PY0, 0, HALF), 24, [(o(-11.9), o(-9.5))]), (at(PX, PY1, 0, math.pi), 92, []), (at(-PX, PY1, 0, -HALF), 24, [(w(-9.5), w(-11.9))])):
        a = 0
        for u, v in cut + [(L, L)]:
            if u - a > .05:
                b.add(Netz().rbox(((a + u) / 2, -.02, .02), (u - a, .06, .54), "platte_dunkel", .01, 1), T)
            a = v
    for T, L in ((at(-PX, PY0, 0), 92), (at(PX, PY0, 0, HALF), 24), (at(-PX, PY1, 0, -HALF), 24)):
        b.add(Netz().rbox((L / 2, -.035, 4.42), (L + .08, .09, .34), "platte_tuerkis", .01, 1), T)
    daecher(H)
    eingang(H)


def daecher(H):
    b = H.z("bau_dach")
    # Sockeldach als Gründach mit Kiesrand
    for x0, y0, x1, y1 in ((-PX + .3, PY0 + .3, PX - .3, TY), (-PX + .3, TY, TA, PY1 - .3), (TB, TY, PX - .3, PY1 - .3)):
        b.flat([(x0, y0, PD + .08), (x1, y0, PD + .08), (x1, y1, PD + .08), (x0, y1, PD + .08)], "dach_kies", n=(0, 0, 1))
        g = .8
        b.flat([(x0 + g, y0 + g, PD + .13), (x1 - g, y0 + g, PD + .13), (x1 - g, y1 - g, PD + .13), (x0 + g, y1 - g, PD + .13)], "gruendach", n=(0, 0, 1))
        for p, q in (((x0 + g, y0 + g), (x1 - g, y0 + g)), ((x1 - g, y0 + g), (x1 - g, y1 - g)), ((x1 - g, y1 - g), (x0 + g, y1 - g)), ((x0 + g, y1 - g), (x0 + g, y0 + g))):
            balken(b, (*p, PD + .10), (*q, PD + .10), .04, .12, "alu_hell")
    for p0, p1 in (((-PX, PY0), (PX, PY0)), ((PX, PY0), (PX, PY1)), ((PX, PY1), (TB, PY1)), ((TA, PY1), (-PX, PY1)), ((-PX, PY1), (-PX, PY0))):
        mauer(H, "bau_dach", p0, p1, PD, PD + .8, .30, "fassade_klinik", "attika_innen", koll=False)
        L = math.dist(p0, p1)
        b.add(Netz().rbox((L / 2, .14, PD + .815), (L + .08, .40, .04), "alu_anthrazit", .008, 1), at(*p0, 0, math.atan2(p1[1] - p0[1], p1[0] - p0[0])))
    H.wand(-PX, PY0, PD - .3, PX, PY1, PD + .08)
    attika(H, TA, TY, TB, PY1, DACH, h=1.0, ma="fassade_klinik")
    # Technikgeschoss und Landeplatz
    d = H.z("bau_dachtechnik")
    d.rbox((-19, -6.5, DACH + 1.6), (16, 9, 3.1), "alu_hell", .02, 1)
    for k in range(18):
        d.rbox((-19, -6.5, DACH + .35 + k * .155), (16.1, 9.1, .05), "gestell_grau", .01, 1)
    for x in (-24.5, -20.5):
        klimageraet(H, at(x, -6.5, DACH + 3.15))
    H.wand(-27, -11, DACH, -11, -2, DACH + 3.2)
    antennenmast(H, -13.0, -4.0, DACH + 3.1, 8.0)
    for x in (-38, 40):
        klimageraet(H, at(x, -4.0, PD + .13))
    landeplatz(H, 19.5, -6.5, DACH + 2.6, 11.0)
    for i in range(7):                                           # Solarfeld auf dem Sockeldach
        H.viel("bau_solar", lambda: Netz().rbox((0, 0, .02), (1.76, 1.72, .04), "alu_hell", .004, 1).rbox((0, 0, .041), (1.70, 1.66, .003), "solarzelle", .001, 1), at(16 + i * 2.4, -18.4, PD + .62, 0, .30))
        for e in (-.75, .75):
            for y, h in ((-.7, .28), (.7, .70)):
                H.viel(f"bau_solarfuss_{round(h * 100)}", lambda h=h: Netz().rbox((0, 0, h / 2), (.04, .04, h), "gestell_grau", .004, 1), at(16 + i * 2.4 + e, -18.4 + y * .95, PD + .13))
    # Leuchtschrift und Zeichen am Dachrand
    leuchtbuchstaben(H, "KLINIKUM", at(2.0, TY - .03, DACH - .02), 1.55, "leuchttuerkis", .20, space=.16)
    logo(b, at(-24.0, TY - .16, DACH - 2.0 + 2.2), 2.4)


def landeplatz(H, cx, cy, z, r):
    """Achteckiges Deck auf Stahlstützen mit Fangnetz, Randfeuern, Treppe und Windsack."""
    b = H.z("bau_landeplatz")
    P = [(cx + r * math.cos(TAU * (i + .5) / 8), cy + r * math.sin(TAU * (i + .5) / 8)) for i in range(8)]
    b.flat([(*p, z) for p in P], "deck_gruen", n=(0, 0, 1)), b.flat([(*p, z - .34) for p in P], "alu_hell", n=(0, 0, -1))
    for p, q in zip(P, P[1:] + P[:1]):
        nn = np.array([(p[0] + q[0]) / 2 - cx, (p[1] + q[1]) / 2 - cy])
        nn /= np.linalg.norm(nn)
        b.flat([(*p, z - .34), (*q, z - .34), (*q, z), (*p, z)], "platte_tuerkis", n=(*nn, 0))
        a, c = (np.array(p) + nn * 1.4), (np.array(q) + nn * 1.4)
        G = [[(*p, z - .05), (*q, z - .05)], [(*a, z + .12), (*c, z + .12)]]
        b.grid(G, "stabmatte"), b.grid(G, "stabmatte", flip=True)
        b.tube([(*a, z + .12), (*c, z + .12)], .03, "stahl_gebuerstet", 8)
        for t in (0, .25, .5, .75):
            u = np.array(p) * (1 - t) + np.array(q) * t
            b.tube([(*u, z - .15), (*(u + nn * 1.4), z + .12)], .025, "stahl_gebuerstet", 6)
            m = u - nn * .35
            b.revolve([(.0005, .10), (.05, .09), (.08, .05), (.09, 0)][::-1], "leuchtgruen", 14, "z", (*m, z))
    M = at(cx, cy, z + .012, 0, -HALF)
    for r0, r1, m in ((r * .80, r * .76, "farbe_weiss"), (r * .50, r * .465, "farbe_gelb")):
        for i in range(48):
            a, c = TAU * i / 48, TAU * (i + 1) / 48
            b.flat([(cx + q * math.cos(t), cy + q * math.sin(t), z + .012) for q, t in ((r0, a), (r0, c), (r1, c), (r1, a))], m, n=(0, 0, 1))
    b.add(Netz().flat([(x, 0, y) for x, y in ((-1.5, -2.1), (-.85, -2.1), (-.85, -.35), (.85, -.35), (.85, -2.1), (1.5, -2.1), (1.5, 2.1), (.85, 2.1), (.85, .35), (-.85, .35), (-.85, 2.1), (-1.5, 2.1))], "farbe_rot", n=(0, -1, 0)), M)
    H.wand(cx - r * .92, cy - r * .92, z - .34, cx + r * .92, cy + r * .92, z)
    for i in range(3):
        for j in range(3):
            x, y = cx - 6 + i * 6, cy - 5.2 + j * 5.2
            b.rbox((x, y, (DACH + z - .34) / 2), (.22, .22, z - .34 - DACH), "stahl_gebuerstet", .01, 1)
    for j in range(3):
        balken(b, (cx - r * .85, cy - 5.2 + j * 5.2, z - .50), (cx + r * .85, cy - 5.2 + j * 5.2, z - .50), .20, .32, "alu_hell", form="I", t=.02)
    # Treppe zum Dach
    n, x0 = 14, cx - r * .924
    for i in range(n):
        h = z - (i + 1) * (z - DACH - .08) / (n + 1)
        b.rbox((x0 - .15 - i * .27, cy, h - .02), (.29, 1.2, .04), "riffelblech", .004, 1)
    for e in (-.62, .62):
        p, q = (x0, cy + e, z - .12), (x0 - .1 - n * .27, cy + e, DACH + .10)
        balken(b, p, q, .05, .22, "gestell_grau")
        for h in (.55, 1.05):
            b.tube([(p[0], p[1], p[2] + h), (q[0], q[1], q[2] + h)], .02, "stahl_gebuerstet", 8)
        for k in range(5):
            t = k / 4
            b.tube([tuple(np.array(p) * (1 - t) + np.array(q) * t), tuple(np.array(p) * (1 - t) + np.array(q) * t + np.array([0, 0, 1.05]))], .018, "stahl_gebuerstet", 8)
    windsack(H, TB - 1.2, PY1 - 1.0, DACH + .1)


def eingang(H):
    b = H.z("bau_fassade")
    glasfront(H, at(0, PY0 + .16, 0), 20.0, 4.1, 14, (2.6,), tuer=(0, 2.86, 2.6))
    automatiktuer(H, 0, at(0, PY0 + .20, 0), 2.76, 2.42)
    extrude(b, [(-10.4, 0), (-10, 0), (-10, 4.1), (10, 4.1), (10, 0), (10.4, 0), (10.4, 4.5), (-10.4, 4.5)], -.02, .40, "platte_tuerkis", at(0, PY0 + .02, 0), .012)
    # Vordach mit Holzuntersicht und Rundstützen
    P = rrect(-9.0, -7.2, 9.0, 0, 1.4, 8)
    b.loft([[(x, PY0 + y - .3, z) for x, y in P] for z in (3.45, 3.80)], "lack_weiss_matt", True, True)
    lamellendecke(b, -8.0, PY0 - 7.2, 8.0, PY0 - .6, 3.45)
    b.rbox((0, PY0 - 7.505, 3.62), (15.2, .02, .06), "leuchttuerkis", .004, 1)
    for x in (-6.6, 6.6):
        for y in (-6.0, -1.8):
            zylinder(b, (x, PY0 + y, 0), (x, PY0 + y, 3.45), .14, "lack_weiss_matt", 28)
            b.revolve([(.0005, 0), (.22, 0), (.22, .02), (.0005, .021)], "stahl_gebuerstet", 28, "z", (x, PY0 + y, .001))
            H.wand(x - .14, PY0 + y - .14, 0, x + .14, PY0 + y + .14, 3.4)
    for x in (-5.4, -1.8, 1.8, 5.4):
        for y in (-5.4, -2.2):
            b.revolve([(.0005, 0), (.07, 0), (.08, .012)], "leucht_linie", 20, "z", (x, PY0 + y, 3.394))
    for x in (-3.6, 3.6):
        H.lampe(x, PY0 - 3.8, 3.35, 2.0, 7.0, art="aussen")
    stadtname(H, "KLINIKUM {NAME}", "Barlow-Bold", .70, "leuchtweiss_hell", at(0, PY0 - 6.9, 3.84), .10, breite=13.5, space=.04)
    # Notaufnahme zu Fuß
    automatiktuer(H, 1, at(-16.85, PY0 + .20, 0), 2.5, 2.42)
    b.rbox((-16.85, PY0 - 1.3, 3.0), (5.6, 2.5, .22), "notfall_rot", .02, 1).rbox((-16.85, PY0 - 1.3, 2.885), (5.3, 2.2, .02), "lack_weiss_matt", .004, 1)
    for e in (-2.6, 2.6):
        b.tube([(-16.85 + e, PY0 - 2.3, 3.1), (-16.85 + e, PY0, 4.1)], .025, "stahl_gebuerstet", 10)
    H.lampe(-16.85, PY0 - 1.2, 2.85, 1.8, 6.0, art="aussen")
    leuchtbuchstaben(H, "NOTAUFNAHME", at(-16.85, PY0 - 2.56, 3.14), .50, "leuchtrot_hell", .08, space=.05)
    # Rettungszufahrt: Tür im Westen unter dem Schutzdach
    automatiktuer(H, 2, at(-PX + .20, -10.7, 0, -HALF), 2.3, 2.42)
    automatiktuer(H, 3, at(PX - .20, -10.7, 0, HALF), 2.3, 2.42)
    x0, x1, y0, y1 = -60.0, -PX, -17.4, -3.6
    b.rbox(((x0 + x1) / 2 - .02, (y0 + y1) / 2, 4.32), (x1 - x0 - .04, y1 - y0, .40), "notfall_rot", .03, 2)
    b.rbox(((x0 + x1) / 2, (y0 + y1) / 2, 4.10), (x1 - x0 - .4, y1 - y0 - .4, .05), "lack_weiss_matt", .004, 1)
    H.wand(x0, y0, 4.1, x1, y1, 4.5)
    for x in (x0 + .8, -50.6):
        for y in (y0 + .7, y1 - .7):
            b.rbox((x, y, 2.05), (.36, .36, 4.1), "platte_dunkel", .02, 1)
            b.rbox((x, y, .5), (.40, .40, 1.0), "leitlinie_gelb", .02, 1)
            H.wand(x - .2, y - .2, 0, x + .2, y + .2, 4.1)
    for x in (-56.5, -49.5):
        for y in (-13.8, -7.4):
            b.rbox((x, y, 4.068), (2.4, .16, .02), "led_feld", .004, 1)
            H.lampe(x, y, 4.0, 2.2, 8.0, art="aussen")
    leuchtbuchstaben(H, "RETTUNGSDIENST", at(-53, y0 - .02, 4.16), .34, "leuchtweiss_hell", .04, space=.05)
    leuchtbuchstaben(H, "RETTUNGSDIENST", at(x0 - .02, -10.5, 4.16, -HALF), .34, "leuchtweiss_hell", .04, space=.05)
    for x, y, r in ((-44.5, PY0, 0), (44.5, PY0, 0), (12.5, PY0, 0), (-PX, .5, -HALF), (PX, .5, HALF), (-8, PY1, math.pi)):
        kamera(H, at(x, y, 3.9, r))
    for x in (-40, -24, -8, 10, 26, 40):
        lampe_aussenwand(H, at(x, PY1, 3.2, math.pi))


# ---- Innenwände, Flur --------------------------------------------------------------------------------------------------------------
def waende(H):
    TUER = lambda c, w=1.0: loch(c, w, 0, 2.12, offen=True)
    q = lambda x: XI - x
    west = [-XI] + [x + .08 for x in SUED]
    ost = [x + .08 for x in SUED] + [XI]
    m = [K, K, K, K, "wand_akzent", K, KT]
    l = [TUER(q(x), BREIT.get(k, 1.0)) for k, x in TUEREN.items()] + [loch(q(-17.0), 5.0, 0, 2.8, offen=True), loch(q(0), 18.0, 0, 2.9, offen=True), loch(q(16.4), 3.0, 0, 2.7, offen=True)]
    mauer(H, "bau_innen", (XI, F1), (-XI, F1), 0, HL, .16, K, K, l, innen=[(q(c), q(a), k) for a, c, k in zip(west, ost, m)])
    p = lambda x: x + XI
    west, ost = [-XI] + [x + .08 for x in NORD], [x + .08 for x in NORD] + [XI]
    m = ["wand_op", "wand_op", K, "fliesen_wc", KT, K, K, "wand_op", "wand_op", K, K, K, "wand_kinder"]
    l = [TUER(p(x), BREIT.get(k, 1.0)) for k, x in TUEREN_N.items() if k != "station"] + [loch(p(35.8), 3.8, 1.05, 1.55), loch(p(-23.2 + 1.35), .01, .5, .01, ohne=True)][:1]
    l += [TUER(p(37.95), .9)]
    mauer(H, "bau_innen", (-XI, F2), (XI, F2), 0, HR, .16, K, K, l, innen=[(p(a), p(c), k) for a, c, k in zip(west, ost, m)])
    # Trennwände Süd
    for x, a, c in zip(SUED, [K, K, K, K, "wand_akzent", K], [K, K, K, "wand_akzent", K, KT]):
        lo = [loch(S0 - (-17.0), 5.6, 0, 3.0, offen=True)] if x == 12.0 else []
        mauer(H, "bau_innen", (x, S0), (x, YI0), 0, HL, .16, a, c, lo, enden=(False, False))
    for x, a, c in zip(NORD, ["wand_op", "wand_op", K, "fliesen_wc", KT, K, K, "wand_op", "wand_op", K, K, K], ["wand_op", K, "fliesen_wc", KT, K, K, "wand_op", "wand_op", K, K, K, "wand_kinder"]):
        lo = []
        if x == -25.5:                                           # Sichtfenster zum CT
            lo = [loch(YI1 - (-4.2), 3.2, .95, 1.25)]
        if x == 9.0:                                             # Waschraum zum OP
            lo = [loch(YI1 - (-6.6), 1.6, 0, 2.12, offen=True), loch(YI1 - (-1.6), 2.4, 1.15, 1.0)]
        mauer(H, "bau_innen", (x, YI1), (x, N0), 0, HR, .16, a, c, lo, enden=(False, False))
    fenster = [(-25.42, -4.2, 3.2, .95, 1.25), (9.08, -1.6, 2.4, 1.15, 1.0)]
    b = H.z("innenfenster")
    for x, y, w, u, h in fenster:
        q_ = Netz()
        extrude(q_, rechteck(-w / 2, u, w / 2, u + h), -.10, .10, "alu_hell", None, .006, holes=[rechteck(-w / 2 + .05, u + .05, w / 2 - .05, u + h - .05)])
        q_.rbox((0, 0, u + h / 2), (w - .08, .012, h - .08), "glas_klar", .002, 1)
        b.add(q_, at(x, y, 0, HALF))
    # Türen
    V, R = lambda x: at(x, F1, 0, math.pi), lambda x: at(x, F2, 0)
    zwei(H, "schock", V(TUEREN["schock"]), 1.8, ["Schockraum", "Nur Personal"])
    for k, sch, g in (("behandlung", ["Behandlung", "Plätze 1 bis 4"], True), ("blut", ["Blutspende", "Mo bis Sa 8 bis 18"], True), ("arzt", ["Sprechzimmer 1", "Dr. Alvarez"], False)):
        drehtuer(H, k, V(TUEREN[k]), 1.0, 2.12, .16, "tuer_eiche", glas=g, schild=sch, text=sch[0])
    namen = {"roentgen": ["Röntgen", "Bitte warten"], "ct": ["CT", "Kontrollbereich"], "schalt": ["Schaltraum", "Nur Personal"], "wc": ["WC"], "treppe": ["Treppenhaus", "Stationen 1 bis 5"], "labor": ["Labor"], "wasch": ["OP-Bereich", "Zutritt nur in OP-Kleidung"],
             "zimmer1": ["Zimmer 01"], "zimmer2": ["Zimmer 02"], "kinder": ["Kinderzimmer", "Zimmer 03"]}
    for k, sch in namen.items():
        w = BREIT.get(k, 1.0)
        drehtuer(H, k, R(TUEREN_N[k]), w, 2.12, .16, "tuer_petrol" if k in ("ct", "roentgen", "wasch", "treppe") else "tuer_eiche", glas=k in ("treppe", "labor", "wasch"), schild=sch, text=sch[0])
    drehtuer(H, "station", R(37.95), .9, 2.12, .16, "tuer_eiche", glas=True, text="Stationsstützpunkt")
    for x in (-40.0, -30.2):                                     # Warnleuchten Röntgen
        H.z("schilder").add(Netz().rbox((0, -.05, 2.42), (.46, .08, .16), "geraet_weiss", .01, 1).rbox((0, -.092, 2.42), (.42, .004, .12), "leuchtrot_matt", .001, 1), R(x))
        text(H.z("schilder"), "AUFNAHME", HALB, .06, "schrift_weiss", R(x) @ at(0, -.0955, 2.40), 0, space=.008)


def flur(H):
    zimmerflaeche(H, -XI, F1, XI, F2, HR, "boden_kl_flur", licht=[(x, -10.7) for x in np.arange(-43.2, 45, 4.8)], e=.95, r=6.5, sockel=None, fries=("fries_tuerkis", .16, .16))
    b = H.z("flur")
    for y, m, x0, x1 in ((-10.95, "leitlinie_rot", -XI, -17.0), (-10.70, "leitlinie_tuerkis", -17.0, 45.0), (-10.45, "leitlinie_gelb", -40.0, 0)):
        b.flat([(x0, y - .045, .003), (x1, y - .045, .003), (x1, y + .045, .003), (x0, y + .045, .003)], m, n=(0, 0, 1))
    # Handläufe zwischen den Türen
    def laeufe(y, frei, seite):
        a = -XI + .1
        for u, v in sorted(frei) + [(XI - .1, XI)]:
            if u - a > .7:
                handlauf(H, (a, y), (u, y)) if seite > 0 else handlauf(H, (u, y), (a, y))
            a = max(a, v)
    laeufe(F2, [(x - BREIT.get(k, 1.0) / 2 - .10, x + BREIT.get(k, 1.0) / 2 + .10) for k, x in TUEREN_N.items() if k != "station"] + [(33.8, 38.6), (-13.4, -6.4)], 1)
    laeufe(F1, [(x - BREIT.get(k, 1.0) / 2 - .10, x + BREIT.get(k, 1.0) / 2 + .10) for k, x in TUEREN.items()] + [(-19.6, -14.4), (-9.1, 9.1), (14.8, 18.0)], -1)
    for i, x in enumerate((-12.4, -9.95, -7.5)):
        aufzug(H, at(x, F2, 0), i, ("3", "0", "5")[i])
    # Orientierung: Hängeschilder mit farbigen Pfeilen
    def wegweiser(x, zeilen, rz):
        T = at(x, -10.7, 2.72, rz)
        h = .13 * len(zeilen) + .06
        b.add(Netz().rbox((0, 0, 0), (2.1, .05, h), "schild_tuerkis", .008, 1), T)
        for e in (-.9, .9):
            b.add(Netz().tube([(e, 0, h / 2), (e, 0, HR - 2.72)], .006, "stahl_gebuerstet", 6), T)
        for i, (p, t) in enumerate(zeilen):
            z = h / 2 - .095 - i * .13
            text(b, t, HALB, .082, "schrift_weiss", T @ at(-.78, -.0262, z - .028), 0, "l")
            a = {"l": math.pi, "r": 0, "o": HALF}[p]
            c, s_ = math.cos(a), math.sin(a)
            P = [(-.045, -.012), (.0, -.012), (.0, -.035), (.045, 0), (.0, .035), (.0, .012), (-.045, .012)]
            b.add(Netz().flat([(-.90 + u * c - v * s_, -.0262, z + u * s_ + v * c) for u, v in P], "schrift_weiss", n=(0, -1, 0)), T)
    wegweiser(-10.4, [("o", "Notaufnahme"), ("o", "Röntgen · CT"), ("r", "Aufzüge · Stationen")], HALF * -1)
    wegweiser(10.4, [("o", "OP · Zimmer 01 bis 03"), ("r", "Café · Blutspende"), ("o", "Garten")], HALF)
    wegweiser(-24.6, [("o", "Eingangshalle"), ("l", "Wartebereich")], HALF)
    for x, y, r, m in ((-33.0, F1, math.pi, "plakat_notruf"), (24.8, F1, math.pi, "plakat_blut"), (2.6, F2, 0, "plakat_haende"), (17.0, F2, 0, "tafel_kl_station")):
        tafelbild(H, at(x, y, 1.68, r), 1.3 if m.startswith("tafel") else .70, .9 if m.startswith("tafel") else 1.0, m, ablage=False)
    for x, y, r in ((-37.8, F1, math.pi), (-27.3, F2, 0), (4.2, F2, 0), (20.8, F2, 0), (28.0, F1, math.pi), (43.7, F2, 0)):
        spenderpaar(H, at(x, y, 1.35, r))
    for x in (-20.6, 12.8, 32.2):
        feuerloescher_wand(H, at(x, F2, .55))
    fluchtschild(H, at(-XI, -10.7, 2.85, HALF)), fluchtschild(H, at(XI, -10.7, 2.85, -HALF))
    wanduhr(H, -5.0, F2 - .004, 2.55, 0)
    # Betten, Tragen und Rollstühle am Rand
    H.viel("kl_trage", trage, at(-43.6, F2 - .42, 0, -HALF)), H.wand(-43.6, F2 - .8, 0, -41.6, F2 - .05, 1.0)
    H.viel("kl_bett_leer", lambda: bett(False), at(15.2, F2 - .56, 0, HALF)), H.wand(13.0, F2 - 1.1, 0, 15.2, F2 - .05, .9)
    H.ding("wheelchair_01", 9.9, F1 + .52, 0, 200), H.ding("wheelchair_01", 11.0, F1 + .52, 0, 170)
    H.viel("kl_wagen", verbandwagen, at(26.9, F2, 0)), H.wand(26.5, F2 - .5, 0, 27.3, F2, .9)
    H.viel("kl_infusion", infusion, at(12.3, F2 - .5, 0, .4))
    H.ding("potted_plant_02", 45.0, -11.6, 0, 40, scale=.9)


# ---- Eingangshalle und Süden --------------------------------------------------------------------------------------------------------
def halle(H):
    x0, x1 = -11.84, 12.0
    zimmerflaeche(H, x0, YI0, x1, S0, HL, "boden_kl_halle", licht=[], sockel=None, fries=("fries_tuerkis", .35, .24))
    b = H.z("halle")
    for i, (x, y, r) in enumerate(((-6.5, -17.6, 1.5), (0, -16.2, 1.9), (6.5, -17.6, 1.5), (-3.2, -19.6, .8), (3.4, -19.4, .8))):   # Ringleuchten
        z = 3.55 - .12 * (i % 3)
        b.tube([(x + r * math.cos(t), y + r * math.sin(t), z) for t in np.linspace(0, TAU, 65)], .045, "lack_weiss_matt", 10, False)
        for f, w in ((.96, -.030), (1.04, -.030)):
            b.tube([(x + r * f * math.cos(t), y + r * f * math.sin(t), z + w) for t in np.linspace(0, TAU, 65)], .022, "led_feld", 6, False)
        for k in range(3):
            a = TAU * k / 3 + i
            b.tube([(x + r * math.cos(a), y + r * math.sin(a), z), (x + r * .3 * math.cos(a), y + r * .3 * math.sin(a), HL)], .003, "stahl_gebuerstet", 5, False)
        H.lampe(x, y, z - .1, 2.4 if r > 1 else 1.2, 8.5)
    for x in (-10.4, 10.4):
        for y in (-19.8, -14.2):
            ledfeld(H, x, y, HL, 1.0, 7.0)
    # Empfang: geschwungener Tresen aus Eiche und Türkis
    cx, cy, R = -4.2, -13.1, 2.9
    B = [(math.pi * (1.13 + .74 * k / 30)) for k in range(31)]
    ring = lambda r, z: [(cx + r * math.cos(t), cy + r * .62 * math.sin(t), z) for t in B]
    def schale(r0, r1, z0, z1, m, oben=None):
        b.grid([ring(r1, z0), ring(r1, z1)], m), b.grid([ring(r1, z0), ring(r1, z1)], m, flip=True), b.grid([ring(r0, z0), ring(r0, z1)], m), b.grid([ring(r0, z0), ring(r0, z1)], m, flip=True)
        b.grid([ring(r0, z1), ring(r1, z1)], oben or m), b.grid([ring(r0, z1), ring(r1, z1)], oben or m, flip=True)
        for k in (0, -1):
            P = [ring(r0, z0)[k], ring(r1, z0)[k], ring(r1, z1)[k], ring(r0, z1)[k]]
            n_ = np.cross(np.array(P[1]) - P[0], np.array(P[3]) - P[0])
            b.flat(P, m, n=tuple(n_ * (1 if (k == 0) == (n_[0] < 0) else -1)))
    schale(2.52, 2.95, 0, .10, "gestell_schwarz"), schale(2.50, 3.0, .10, 1.06, "schild_tuerkis"), schale(2.46, 3.08, 1.06, 1.10, "arbeitsplatte_weiss")
    schale(1.95, 2.50, .70, .74, "platte_hell")
    for k in range(74):
        t = math.pi * (1.14 + .72 * k / 73)
        b.add(Netz().rbox((0, -.014, .60), (.05, .03, .80), "eiche", .005, 1), at(cx + 3.0 * math.cos(t), cy + 3.0 * .62 * math.sin(t), 0, math.atan2(math.sin(t) / .62, math.cos(t)) + HALF))
    b.grid([ring(3.03, .10), ring(3.03, .13)], "leuchttuerkis"), b.grid([ring(3.03, .10), ring(3.03, .13)], "leuchttuerkis", flip=True)
    for k in range(0, 30, 3):
        p, q = ring(2.75, 0)[k], ring(2.75, 0)[min(30, k + 3)]
        H.wand(min(p[0], q[0]) - .15, min(p[1], q[1]) - .15, 0, max(p[0], q[0]) + .15, max(p[1], q[1]) + .15, 1.1)
    for i, t in enumerate((1.30, 1.5, 1.70)):
        a = math.pi * t
        T = at(cx + 2.22 * math.cos(a), cy + 2.22 * .62 * math.sin(a), .74, math.atan2(math.sin(a) / .62, math.cos(a)) - HALF)
        bildschirm(H, T, "mon_kl_akte" if i != 1 else "mon_akte")
    for x, r in ((-5.3, .4), (-3.2, -.3)):
        drehstuhl(H, at(x, -13.35, 0, r), "stuhl_schwarz")
    text(b, "EMPFANG", FETT, .24, "schrift_weiss", at(cx, cy - 3.0 * .62 - .045, .52), .02, space=.03)
    # Rückwand hinter dem Empfang: Lamellen und Zeichen seitlich der Öffnung
    for e, xa, xb in ((-1, x0, -9.0), (1, 9.0, x1)):
        L = xb - xa
        for k in range(int(L / .11)):
            H.viel("bau_lamelle_klinik", lambda: Netz().rbox((0, -.03, 0), (.05, .06, HL - .1), "eiche", .004, 1), at(xa + .08 + k * .11, S0, HL / 2))
    b.rbox((0, S0 - .03, 3.52), (17.8, .05, 1.16), "platte_petrol", .01, 1)
    stadtname(H, "KLINIKUM {NAME}", "Barlow-Bold", .46, "schrift_weiss", at(1.0, S0 - .058, 3.36), .03, breite=9.0, space=.03)
    logo(b, at(-5.6, S0 - .058, 3.53), .95)
    # Wartezonen
    def insel(x, y, rz):
        M = at(x, y, 0, rz)
        b.add(Netz().rbox((0, 0, .008), (3.6, 2.8, .016), "teppich_petrol", .004, 1), M)
        for k, (u, v, a, m) in enumerate(((-1.15, .55, HALF, "sitz_tuerkis"), (-1.15, -.45, HALF, "sitz_senf"), (1.15, .5, -HALF, "sitz_tuerkis"), (1.15, -.5, -HALF, "sitz_tuerkis"), (0, 1.05, 0, "sitz_senf"))):
            H.viel("kl_sessel_" + m, lambda m=m: sessel(m), M @ at(u, v, .016, a)), wand_T(H, M @ at(u, v, 0, a), -.36, -.34, 0, .36, .36, .75), sitz(H, M @ at(u, v, 0, a), 0, 0, .44)
        p = (M @ np.array([0, -.05, .016, 1]))[:3]
        H.ding("modern_coffee_table_02", *[round(float(v), 2) for v in p], round(math.degrees(rz)))
    insel(8.2, -19.0, 0), insel(-9.3, -18.9, 0)
    kuebel_gross(H, -10.9, -13.2), kuebel_gross(H, 10.9, -21.0), kuebel_gross(H, -4.2, -20.9, .8), kuebel_gross(H, 4.2, -20.9, .8)
    # Infosäule und Automat
    T = at(4.2, -13.6, 0, 0)
    b.add(quad(Netz().rbox((0, 0, .95), (.70, .16, 1.9), "platte_petrol", .02, 2), -.30, .72, .30, 1.08, -.0815, "mon_kl_warte"), T), text(b, "ANMELDUNG", HALB, .085, "schrift_weiss", T @ at(0, -.082, 1.62), 0, space=.01), H.wand(3.85, -13.7, 0, 4.55, -13.5, 1.9)
    H.ding("wheelchair_01", 6.6, -12.75, 0, 185), H.ding("wheelchair_01", 7.6, -12.75, 0, 170)
    b.rbox((0, YI0 + 1.5, .008), (4.2, 2.4, .016), "fussmatte", .004, 1)
    monitorwand(H, at(x0 + .08, -15.6, 1.75, HALF), ["mon_kl_warte"], 1, 1.6, .9)
    fluchtschild(H, at(0, YI0 + .28, 2.98, math.pi))


def sessel(m):
    """Niedriger Schalensessel, Blick nach -y."""
    q = Netz()
    q.rbox((0, -.02, .36), (.62, .60, .14), m, .05, 4)
    A = np.linspace(-.15, math.pi + .15, 25)
    G = [[((.36 + .03 * f) * math.cos(t), .02 + (.33 + .03 * f) * math.sin(t), z) for t in A] for f, z in ((0, .30), (.6, .50), (1, .74))]
    I = [[((.29 + .02 * f) * math.cos(t), .0 + (.26 + .02 * f) * math.sin(t), z) for t in A] for f, z in ((0, .30), (.6, .50), (1, .74))]
    for g in (G, I):
        q.grid(g, m), q.grid(g, m, flip=True)
    q.tube([tuple((np.array(a) + np.array(c)) / 2) for a, c in zip(G[2], I[2])], .037, m, 12)
    for a, c in ((G, I),):
        for k in (0, -1):
            q.tube([tuple((np.array(a[j][k]) + np.array(c[j][k])) / 2) for j in range(3)], .037, m, 12)
    for x in (-.24, .24):
        for y in (-.22, .22):
            q.tube([(x * .85, y * .85, .30), (x * 1.1, y * 1.1, 0)], [.018, .011], "eiche", 10)
    return q


def kuebel_gross(H, x, y, s=1.0):
    H.viel("kl_kuebel", lambda: Netz().revolve([(.0005, .0), (.24, 0), (.30, .06), (.33, .50), (.33, .54), (.30, .54), (.29, .46), (.0005, .46)], "lack_weiss_matt", 40, "z").revolve([(.0005, .47), (.295, .47)], "erde", 30, "z"), at(x, y, 0, 0, s=s))
    H.ding("pachira_aquatica_01", x, y, .45 * s, (x * 40) % 360, scale=.8 * s, solid=False, only=["_bark_d", "_leaves_d"])
    H.wand(x - .3 * s, y - .3 * s, 0, x + .3 * s, y + .3 * s, 1.2)


def cafe(H):
    x0, x1 = 12.16, 26.0
    zimmerflaeche(H, x0, YI0, x1, S0, HL, [("parkett_fisch", x0, YI0, x1, -16.0), ("boden_kl_cafe", x0, -16.0, x1, S0)], licht=[(24.0, -14.0), (20.2, -14.0)], e=.8, r=6.5, tueren=[("n", 14.9, 17.9), ("w", -19.8, -14.2)])
    b = H.z("cafe")
    b.rbox((22.8, S0 - .03, 2.2), (6.2, .05, 3.0), "schild_tuerkis", .008, 1)
    text(b, "CAFÉ SONNENDECK", FETT, .30, "leuchtweiss_hell", at(22.8, S0 - .062, 3.05), .015, space=.03)
    for i, (t, p) in enumerate((("Kaffee", "2,20"), ("Cappuccino", "2,90"), ("Tee", "2,00"), ("Suppe des Tages", "4,50"), ("Belegtes Brot", "3,80"), ("Karottenkuchen", "3,20"))):
        x = 20.35 + (i // 3) * 2.6
        text(b, t, NORMAL, .13, "schrift_weiss", at(x, S0 - .058, 2.62 - (i % 3) * .24), 0, "l"), text(b, p, NORMAL, .13, "schrift_weiss", at(x + 1.75, S0 - .058, 2.62 - (i % 3) * .24), 0, "l")
    # Theke: Vitrine, Kasse, Kaffeemaschine hinten
    vitrine(H, at(21.4, -14.6, 0), 2.6)
    b.rbox((23.65, -14.6, .54), (1.9, .78, 1.08), "eiche", .012, 1).rbox((23.65, -14.6, 1.10), (1.94, .84, .04), "marmor_dunkel", .006, 1), H.wand(22.7, -15.0, 0, 24.6, -14.2, 1.1)
    H.ding("CashRegister_01", 23.5, -14.55, 1.12, 0, solid=False)
    H.ding("bananas", 24.2, -14.5, 1.12, 30, solid=False), H.ding("food_apple_01", 24.35, -14.75, 1.12, 0, solid=False), H.ding("food_apple_01", 24.24, -14.78, 1.12, 90, solid=False)
    b.rbox((22.8, S0 - .36, .46), (5.4, .60, .92), "moebel_front", .008, 1).rbox((22.8, S0 - .36, .94), (5.44, .64, .04), "marmor_dunkel", .006, 1), H.wand(20.1, S0 - .68, 0, 25.5, S0 - .06, .96)
    for i in range(9):
        b.rbox((20.1 + (i + .5) * .6, S0 - .665, .46), (.59, .012, .84), "eiche", .003, 1)
    H.viel("kl_espresso", espressomaschine, at(22.0, S0 - .34, .96)), H.ding("vintage_electric_kettle", 23.1, S0 - .35, .96, 40, solid=False)
    for i in range(6):
        becher(H, at(23.7 + (i % 3) * .11, S0 - .30 - (i // 3) * .12, .96, i), "becher_weiss")
    H.ding("tea_set_01", 24.6, S0 - .36, .96, 180, solid=False)
    for i in range(3):                                           # Pendelleuchten über der Theke
        x = 20.8 + i * 1.6
        b.revolve([(.02, .30), (.05, .29), (.17, .04), (.18, 0), (.165, .0), (.05, .24), (.02, .25)], "schild_tuerkis", 32, "z", (x, -14.6, 2.25)), b.revolve([(.0005, -.05), (.045, 0), (.03, .08), (.0005, .10)], "led_feld", 18, "z", (x, -14.6, 2.33)), b.tube([(x, -14.6, 2.54), (x, -14.6, HL)], .004, "gestell_schwarz", 5)
        H.lampe(x, -14.6, 2.3, .8, 4.0)
    for i, (x, y) in enumerate(((14.4, -20.2), (17.6, -20.3), (20.9, -20.2), (24.2, -20.2), (15.9, -17.6), (19.2, -17.7), (24.4, -17.6))):
        H.viel("kl_bistro", bistrotisch, at(x, y, 0)), H.wand(x - .3, y - .3, .1, x + .3, y + .3, .75)
        for k in range(2 + (i % 3 == 0)):
            a = i * .9 + k * (math.pi if i % 3 else TAU / 3)
            schalenstuhl(H, at(x + .68 * math.sin(a), y - .68 * math.cos(a), 0, a + math.pi), ("sitz_tuerkis", "sitz_senf", "sitz_blau")[(i + k) % 3])
        if i % 2 == 0:
            becher(H, at(x + .12, y - .1, .752, i), "becher_weiss"), becher(H, at(x - .14, y + .08, .752, i + 2), "becher_weiss")
        elif i % 3 == 0:
            H.ding("croissant", x + .05, y, .755, 40, solid=False)
        H.lampe(x, y, 3.0, .6, 4.5) if i in (0, 2, 4, 6) else None
    for x, y in ((14.4, -20.2), (20.9, -20.2), (15.9, -17.6), (24.4, -17.6)):
        b.revolve([(.02, .26), (.05, .25), (.21, .03), (.22, 0), (.205, .0), (.05, .21), (.02, .22)], "lack_weiss_matt", 32, "z", (x, y, 2.95)), b.tube([(x, y, 3.2), (x, y, HL)], .004, "gestell_schwarz", 5), b.revolve([(.0005, 0), (.05, .03), (.0005, .1)], "led_feld", 18, "z", (x, y, 3.0))
    kuebel_gross(H, 12.8, -21.0, .9), kuebel_gross(H, 25.4, -16.4 + .1, .8)
    tafelbild(H, at(x1, -18.8, 1.75, -HALF), 1.2, .85, "foto_wache_5", "eiche", ablage=False)


def blutspende(H):
    x0, x1 = 26.16, 36.0
    zimmerflaeche(H, x0, YI0, x1, S0, HR, [("linoleum_hell", x0, -18.6, x1, S0), ("fries_tuerkis", x0, -18.9, x1, -18.6), ("linoleum_op", x0, YI0, x1, -18.9)], licht=[(x, y) for x in (28.6, 33.4) for y in (-19.4, -14.6)], e=.95, r=6.0, tueren=[("n", 30.4, 31.6)])
    b = H.z("blut")
    for i, x in enumerate((27.9, 30.2, 32.5, 34.8)):
        T = at(x, YI0 + .75, 0, math.pi)
        H.viel("kl_spendeliege", spendeliege, T), wand_T(H, T, -.45, -1.66, 0, .45, 0, .85)
        H.viel("kl_blutwippe", blutwippe, T @ at(-.78, -.9, 0, HALF)), H.wand(x + .6, YI0 + 1.45, 0, x + .96, YI0 + 1.85, .75)
        H.viel("kl_infusion", infusion, T @ at(.68, -.25, 0, .5)) if i % 2 else None
    tafelbild(H, at(x0, -17.0, 1.7, HALF), .70, 1.0, "plakat_blut", ablage=False)
    arbeitsplatz(H, at(33.6, -13.6, 0, math.pi), ("mon_kl_akte",), 5, "stuhl_schwarz")
    laborzeile(H, at(28.0, S0, 0), 2.8), H.viel("kl_roehrchen", roehrchen, at(27.4, S0 - .42, .912, .1)), H.viel("kl_roehrchen", roehrchen, at(28.3, S0 - .40, .912, -.2))
    H.viel("kl_wagen", verbandwagen, at(x1, -16.4, 0, -HALF)), H.wand(x1 - .5, -16.75, 0, x1, -16.05, .9)
    b.rbox((x1 - .33, -14.9, .95), (.62, .66, 1.9), "geraet_weiss", .02, 2), b.add(Netz().rbox((0, -.335, 1.05), (.56, .02, 1.5), "glas_klar", .006, 1).rbox((.24, -.36, 1.0), (.02, .03, .5), "stahl_gebuerstet", .006, 1), at(x1 - .33, -14.9, 0, -HALF)), H.wand(x1 - .66, -15.25, 0, x1, -14.55, 1.9)
    H.ding("potted_plant_02", 35.5, S0 - .5, 0, 80, scale=.9), papierkorb(H, 32.4, S0 - .35)
    wanduhr(H, x0 + .004, -14.4, 2.55, HALF)


def sprechzimmer(H):
    x0, x1 = 36.16, XI
    zimmerflaeche(H, x0, YI0, x1, S0, HR, [("teppich_wach_petrol", 38.0, YI0, x1, -15.9), ("linoleum_hell", x0, -15.9, x1, S0), ("linoleum_hell", x0, YI0, 38.0, -15.9)], licht=[(x, y) for x in (38.6, 43.2) for y in (-19.2, -14.8)], e=.9, r=6.0, tueren=[("n", 40.4, 41.6)])
    b = H.z("arzt")
    arbeitsplatz(H, at(43.9, -18.4, 0, -HALF), ("mon_kl_akte", "mon_kl_thorax"), 8, "stuhl_schwarz", 1.8)
    for y in (-17.8, -19.1):
        schalenstuhl(H, at(41.9, y - .2, 0, HALF * 1.1), "sitz_tuerkis") if y < -18 else None
    H.viel("kl_liege", liege, at(x0 + .55, -13.0, 0)), H.wand(x0 + .2, -14.9, 0, x0 + .9, -13.05, .75)
    vorhang_kabine(H, [(x0 + 1.5, S0 - .1), (x0 + 1.5, -15.6), (x0 + .1, -15.6)], 2.3, 3, auf=.45)
    H.viel("kl_ultraschall", ultraschall, at(x0, -16.6, 0, HALF)), H.wand(x0, -16.9, 0, x0 + .7, -16.3, 1.4)
    waschtisch(H, "arzt", at(44.4, S0, 0), 1.0), spenderpaar(H, at(43.3, S0, 1.4))
    regal(H, at(x0, -20.3, 0, HALF) @ at(0, -.38, 0), 1.0, 2.05, seed=12, tueren=True)
    b.add(quad(Netz().rbox((0, -.03, 1.72), (1.1, .06, .75), "geraet_weiss", .01, 1), -.51, 1.39, .51, 2.05, -.0615, "mon_kl_roentgen"), at(38.6, S0, 0))
    q = Netz()                                                   # Standwaage mit Messlatte
    q.rbox((0, -.25, .04), (.42, .45, .08), "geraet_weiss", .015, 2).rbox((0, -.25, .082), (.36, .38, .006), "gummi", .002, 1).rbox((0, -.03, 1.05), (.06, .04, 2.05), "alu_hell", .006, 1).rbox((0, -.07, 1.25), (.24, .06, .14), "geraet_weiss", .015, 1).rbox((0, -.102, 1.25), (.16, .004, .06), "schirm_medizin", .001, 1).rbox((0, -.16, 1.72), (.05, .26, .015), "alu_hell", .003, 1)
    b.add(q, at(42.6, S0, 0)), H.wand(42.35, S0 - .5, 0, 42.85, S0, 2.0)
    tafelbild(H, at(x0, -18.4, 1.7, HALF), .70, 1.0, "plakat_haende", ablage=False)
    H.ding("potted_plant_01", 45.0, -21.0, 0, 0), papierkorb(H, 44.9, -16.9)
    wanduhr(H, XI - .004, -16.8, 2.6, -HALF)


def warten(H):
    x0, x1 = -21.84, -12.0
    zimmerflaeche(H, x0, YI0, x1, S0, HR, "boden_kl_warten", licht=[(x, y) for x in (-19.4, -14.6) for y in (-19.4, -14.8)], e=.95, r=6.0, tueren=[("n", -19.5, -14.5)])
    b = H.z("warten")
    # Anmeldung Notaufnahme an der Westwand
    T = at(x0 + 1.55, -15.4, 0, HALF)
    q = Netz().rbox((0, 0, .54), (3.6, .55, 1.08), "notfall_rot", .02, 2).rbox((0, -.02, 1.10), (3.7, .66, .04), "arbeitsplatte_weiss", .008, 1).rbox((0, .55, .72), (3.6, .62, .03), "platte_hell", .004, 1)
    q.rbox((0, .02, 1.48), (3.4, .012, .68), "glas_klar", .003, 1)
    for e in (-1.65, 0, 1.65):
        q.rbox((e, .02, 1.44), (.03, .05, .68), "stahl_gebuerstet", .006, 1)
    b.add(q, T), wand_T(H, T, -1.8, -.3, 0, 1.8, .85, 1.12)
    text(b, "ANMELDUNG NOTAUFNAHME", FETT, .17, "schrift_weiss", T @ at(0, -.278, .62), .008, space=.02)
    for e in (-.9, .9):
        bildschirm(H, T @ at(e, .60, .735, math.pi), "mon_kl_akte")
    for i in range(3):
        for k in (0,):
            wartebank(H, at(-13.2, -20.0, 0, -HALF), 3, "sitz_tuerkis") if i == 0 else None
    wartebank(H, at(-12.45, -15.6, 0, -HALF), 4, "sitz_tuerkis"), wartebank(H, at(-20.6, -18.4 - .4, 0, HALF), 3, "sitz_tuerkis")
    monitorwand(H, at(x1 - .08, -18.4, 1.85, -HALF), ["mon_kl_warte"], 1, 1.45, .82)
    tafelbild(H, at(x0, -18.9, 1.7, HALF), .70, 1.0, "plakat_notruf", ablage=False), tafelbild(H, at(x0, -13.1, 1.7, HALF), .70, 1.0, "plakat_haende", ablage=False)
    b.rbox((-16.85, YI0 + 1.2, .008), (3.0, 1.8, .016), "fussmatte", .004, 1)
    wasserspender(H, at(x1, -12.9, 0, -HALF)), H.ding("wheelchair_01", -13.4, -21.0, 0, 215), kuebel_gross(H, -21.1, -21.0, .8)
    wanduhr(H, -13.2, S0 - .004, 2.6, 0)
    fluchtschild(H, at(-16.85, YI0, 2.85, math.pi))


def behandlung(H):
    x0, x1 = -35.84, -22.0
    zimmerflaeche(H, x0, YI0, x1, S0, HR, [("linoleum_op", x0, YI0, x1, YI0 + 3.1), ("fries_tuerkis", x0, YI0 + 3.1, x1, YI0 + 3.4), ("linoleum_hell", x0, YI0 + 3.4, x1, S0)], licht=[(x, y) for x in (-34.0, -30.6, -27.2, -23.8) for y in (-19.4, -14.6)], e=.95, r=5.5, tueren=[("n", -29.6, -28.4)])
    b = H.z("behandlung")
    w = (x1 - x0) / 4
    for i in range(4):                                           # vier Kojen an der Fensterseite
        c = x0 + (i + .5) * w
        T = at(c, YI0 + .06, 0, math.pi)
        H.viel("kl_trage", trage, T @ at(0, -.05, 0)) if i != 2 else H.viel("kl_bett", bett, T @ at(0, -.05, 0))
        wand_T(H, T, -.45, -2.1, 0, .45, 0, .95)
        H.viel("kl_monitor", monitor_patient, at(c + 1.15, YI0, 1.62, math.pi))
        H.viel("kl_infusion", infusion, T @ at(.75, -.45, 0, 1.0 + i))
        H.viel("kl_wagen", verbandwagen, T @ at(-1.15, 0, 0)), wand_T(H, T, -1.5, -.5, 0, -.8, 0, .9)
        H.viel("laborhocker", laborhocker, T @ at(.95, -1.5, 0))
        if i:
            vorhang_kabine(H, [(x0 + i * w, YI0 + .1), (x0 + i * w, YI0 + 3.1)], 2.35, i, auf=(.0, .55, .1, .3)[i])
        vorhang_kabine(H, [(x0 + i * w + .1, YI0 + 3.2), (x0 + (i + 1) * w - .1, YI0 + 3.2)], 2.35, i + 9, auf=(.72, .70, .25, .74)[i])
        text(b, str(i + 1), FETT, .30, "leitlinie_tuerkis", at(c - 1.25, YI0 + .004, 2.35, math.pi), 0)
    # Arztplatz in der Mitte, Schränke an der Flurwand
    arbeitsplatz(H, at(-32.6, -14.2, 0, 0), ("mon_kl_akte", "mon_kl_roentgen"), 3, "stuhl_schwarz", 1.8), arbeitsplatz(H, at(-25.6, -14.2, 0, 0), ("mon_kl_akte",), 4, "stuhl_schwarz", 1.6)
    laborzeile(H, at(-24.0, S0, 0), 3.4), laborzeile(H, at(-33.4, S0, 0), 3.4)
    H.viel("kl_notfallwagen", lambda: verbandwagen(True), at(x1, -15.4, 0, -HALF)), H.wand(x1 - .5, -15.75, 0, x1, -15.05, 1.1)
    H.viel("kl_geraet", geraetewagen, at(x0, -16.8, 0, HALF)), H.wand(x0, -17.1, 0, x0 + .65, -16.5, 1.5)
    H.ding("medical_box", -24.8, S0 - .35, .91, 180, solid=False), H.ding("medical_tape", -32.4, S0 - .35, .91, 20, solid=False)
    wanduhr(H, -30.3, S0 - .004, 2.6, 0), papierkorb(H, -31.2, -14.0), spenderpaar(H, at(-27.4, S0, 1.4))


def schockraum(H):
    x0, x1 = -XI, -36.0
    zimmerflaeche(H, x0, YI0, x1, S0, HR, [("linoleum_hell", x0, YI0, -43.0, S0), ("linoleum_hell", -38.6, YI0, x1, S0), ("linoleum_hell", -43.0, YI0, -38.6, -18.5), ("linoleum_hell", -43.0, -14.7, -38.6, S0), ("linoleum_op", -43.0, -18.5, -38.6, -14.7)], licht=[(x, y) for x in (-43.6, -38.0) for y in (-19.6, -14.2)], e=1.1, r=6.0, tueren=[("n", -41.6, -39.6)])
    b = H.z("schock")
    c = (-40.8, -16.6)
    H.viel("kl_trage", trage, at(c[0], c[1] - 1.0, 0, math.pi)), H.wand(c[0] - .4, c[1] - 1.0, 0, c[0] + .4, c[1] + 1.05, .95)
    op_leuchte(H, c[0], c[1] - .2, HR, .6)
    b.flat([(c[0] - 2.2, c[1] - 1.9, .004), (c[0] + 2.2, c[1] - 1.9, .004), (c[0] + 2.2, c[1] + 1.9, .004), (c[0] - 2.2, c[1] + 1.9, .004)], "leitlinie_rot", [[(c[0] + e * 2.12, c[1] + f * 1.82, .004) for e, f in ((-1, -1), (1, -1), (1, 1), (-1, 1))]], n=(0, 0, 1))
    deckenampel(H, c[0] - 1.35, c[1] - 1.5, HR)
    H.viel("kl_geraet", geraetewagen, at(c[0] + 1.3, c[1] - 1.7, 0, math.pi - .5)), H.wand(c[0] + 1.0, c[1] - 1.75, 0, c[0] + 1.6, c[1] - 1.1, 1.5)
    H.viel("kl_infusion", infusion, at(c[0] - .8, c[1] + .4, 0, 2.0)), H.viel("kl_infusion", infusion, at(c[0] + .75, c[1] - .9, 0, .3))
    H.viel("kl_notfallwagen", lambda: verbandwagen(True), at(x0, -14.2, 0, HALF)), H.wand(x0, -14.55, 0, x0 + .5, -13.85, 1.1)
    H.viel("kl_wagen", verbandwagen, at(x0, -15.4, 0, HALF)), H.wand(x0, -15.75, 0, x0 + .5, -15.05, .95)
    H.viel("kl_ultraschall", ultraschall, at(x0, -19.2, 0, HALF)), H.wand(x0, -19.5, 0, x0 + .7, -18.9, 1.5)
    laborzeile(H, at(x1, -17.6, 0, -HALF), 4.2)
    monitorwand(H, at(x0 + .08, -17.2, 1.75, HALF), ["mon_kl_ekg", "mon_kl_thorax"], 2, .95, .60)
    H.ding("medical_box", x1 - .4, -16.4, .91, 90, solid=False)
    wanduhr(H, -37.8, S0 - .004, 2.6, 0, .2), spenderpaar(H, at(-43.4, S0, 1.4)), papierkorb(H, -36.5, -14.7)


def deckenampel(H, x, y, h):
    """Versorgungseinheit an Deckenarm mit Gasen, Steckdosen und Ablagen."""
    def netz():
        q = Netz().revolve([(.0005, 0), (.15, 0), (.15, -.06), (.06, -.09), (.0005, -.09)][::-1], "geraet_weiss", 28, "z")
        q.tube([(0, 0, -.05), (0, 0, -.45)], .055, "geraet_weiss", 18), q.rbox((.30, 0, -.48), (.74, .14, .10), "geraet_weiss", .03, 2), q.tube([(.60, 0, -.50), (.60, 0, -.75)], .05, "geraet_weiss", 16)
        q.rbox((.60, 0, -1.30), (.32, .24, 1.15), "geraet_weiss", .02, 2)
        for k in range(5):
            for e in (-1, 1):
                q.rbox((.60 - .07, e * .123, -.95 - k * .10), (.07, .006, .07), "lack_weiss_matt", .003, 1)
                q.revolve([(.0005, -.02), (.018, -.02), (.024, -.008), (.024, 0)][::-1] if e < 0 else [(.024, 0), (.024, .008), (.018, .02), (.0005, .02)], ("leitlinie_blau", "gestell_schwarz", "leitlinie_gelb", "leitlinie_blau", "geraet_weiss")[k], 16, "y", (.60 + .07, e * .121, -.95 - k * .10))
        for z in (-1.55, -1.84):
            q.rbox((.60, 0, z), (.56, .46, .025), "geraet_grau", .008, 1)
        q.rbox((.60, 0, -1.47), (.34, .30, .13), "geraet_weiss", .015, 2), q.rbox((.60, -.152, -1.47), (.26, .004, .08), "schirm_medizin", .001, 1)
        return q
    H.viel("kl_ampel", netz, at(x, y, h))


# ---- Norden ------------------------------------------------------------------------------------------------------------------------
def diagnostik(H):
    # Röntgen
    x0, x1 = -XI, -35.0
    zimmerflaeche(H, x0, N0, x1, YI1, HR, "linoleum_op", licht=[(x, y) for x in (-43.2, -37.4) for y in (-7.0, -.8)], e=.9, r=6.5, tueren=[("s", -40.8, -39.2)])
    b = H.z("roentgen")
    roentgen(H, at(-41.0, -3.2, 0), HR)
    b.add(rasterwand(), at(-37.2, YI1, 0)), H.wand(-37.6, YI1 - .4, 0, -36.8, YI1, 2.1)
    # Strahlenschutzkabine mit Bedienpult
    b.rbox((-36.6, -6.4, .55), (.10, 2.4, 1.1), "wand_blei", .01, 1).rbox((-36.6, -6.4, 1.65), (.08, 2.4, 1.1), "glas_klar", .004, 1).rbox((-36.6, -6.4, 2.22), (.12, 2.44, .06), "alu_hell", .008, 1), H.wand(-36.7, -7.6, 0, -36.5, -5.2, 2.25)
    schreibtisch(H, at(-35.9, -6.2, 0, HALF), 1.5, .6), bildschirm(H, at(-35.75, -6.45, .741, -HALF), "mon_kl_thorax")
    for i in range(3):                                           # Bleischürzen
        b.add(schuerze(("polster_petrol", "leitlinie_blau", "notfall_rot")[i]), at(x0, -7.6 + i * .62, 1.75, HALF))
    b.add(Netz().tube([(-.95, -.09, 0), (.95, -.09, 0)], .016, "stahl_gebuerstet", 10), at(x0, -6.98, 1.82, HALF))
    b.add(quad(Netz().rbox((0, -.03, 1.72), (1.6, .06, .85), "geraet_weiss", .01, 1), -.76, 1.34, .76, 2.10, -.0615, "mon_kl_roentgen"), at(x0, -1.8, 0, HALF))
    # CT
    x0, x1 = -34.84, -25.5
    zimmerflaeche(H, x0, N0, x1, YI1, HR, [("linoleum_hell", x0, N0, x1, -5.0), ("linoleum_hell", x0, -5.0, -33.0, YI1), ("linoleum_hell", -28.2, -5.0, x1, YI1), ("fries_tuerkis", -33.0, -5.0, -28.2, -4.8), ("fries_tuerkis", -33.0, -4.8, -32.8, YI1), ("fries_tuerkis", -28.4, -4.8, -28.2, YI1), ("linoleum_op", -32.8, -4.8, -28.4, YI1)], licht=[(x, y) for x in (-32.8, -27.6) for y in (-7.0, -4.0, -.6)], e=.85, r=6.0, tueren=[("s", -31.0, -29.4)])
    ct(H, at(-30.6, -1.2, 0))
    himmelsdecke(H, -30.6, -3.4)
    laborzeile(H, at(x0, -6.2, 0, HALF), 3.5), H.ding("medical_box", x0 + .4, -5.4, .91, 270, solid=False)
    H.viel("kl_infusion", infusion, at(-29.6, -3.3, 0, 1.2))
    H.viel("kl_wagen", verbandwagen, at(-26.6, YI1, 0)), H.wand(-27.0, YI1 - .5, 0, -26.2, YI1, .95)
    # Schaltraum
    x0, x1 = -25.34, -21.0
    zimmerflaeche(H, x0, N0, x1, YI1, HR, "teppich_petrol", licht=[(-23.2, -7.2), (-23.2, -.6)], e=.45, r=5.5, tueren=[("s", -23.8, -22.6)])
    b = H.z("schalt")
    b.rbox((x0 + .42, -4.2, .73), (.80, 4.2, .04), "platte_hell", .008, 1), H.wand(x0, -6.3, .60, x0 + .82, -2.1, .75)
    for y in (-6.2, -4.2, -2.2):
        b.rbox((x0 + .42, y, .36), (.70, .04, .70), "gestell_grau", .006, 1)
    for i, (y, m) in enumerate(((-5.55, "mon_kl_ct"), (-4.95, "mon_kl_akte"), (-3.5, "mon_kl_ct"), (-2.9, "mon_kl_thorax"))):
        bildschirm(H, at(x0 + .30, y, .75, HALF), m)
    for y in (-5.25, -3.2):
        tastatur(H, at(x0 + .60, y, .75, HALF)), drehstuhl(H, at(x0 + 1.30, y, 0, -HALF + .2), "stuhl_schwarz")
    regal(H, at(x1 - .38, -4.6, 0, -HALF), 1.2, 2.05, seed=41), regal(H, at(x1 - .38, -3.3, 0, -HALF), 1.2, 2.05, seed=42)
    becher(H, at(x0 + .55, -4.3, .75, 1), "becher_blau"), H.ding("potted_plant_04", -21.5, 1.0, 0, 0)
    b.add(quad(Netz().rbox((0, -.03, 1.72), (1.6, .06, .85), "geraet_weiss", .01, 1), -.76, 1.34, .76, 2.10, -.0615, "mon_kl_ct"), at(-23.2, YI1, 0))
    # WC, Treppenhaus
    wc_raum(H, "klinik", -20.84, N0, -17.2, YI1 - .012, HR, None, kabinen=3, boden="boden_wc")
    handtuchspender(H, at(-20.84, -5.6, 1.35, HALF))
    treppenhaus(H, -17.04, N0, -13.9, YI1, OG[0], KT, "Station 1")
    zimmerflaeche(H, -17.04, N0, -13.9, YI1, 7.7, "boden_wache", licht=[(-15.47, -7.2), (-15.47, -1.0)], e=1.2, r=8.0, sockel=None)
    i = H.z("bau_innen")
    i.flat([(-17.04, N0 + .012, HR - .06), (-13.9, N0 + .012, HR - .06), (-13.9, N0 + .012, 7.7), (-17.04, N0 + .012, 7.7)], KT, n=(0, 1, 0))
    for x, n in ((-17.038, 1), (-13.902, -1)):
        i.flat([(x, N0, HR - .06), (x, YI1, HR - .06), (x, YI1, 7.7), (x, N0, 7.7)], KT, n=(n, 0, 0))
    T = at(-15.47, N0 + .012, OG[0], math.pi)
    H.z("flur").add(Netz().rbox((0, -.03, 1.06), (.98, .05, 2.1), "tuer_petrol", .006, 1).rbox((.38, -.075, 1.02), (.12, .04, .02), "stahl_gebuerstet", .006), T), zarge(H.z("flur"), T @ at(0, -.05, 0), .98, 2.1, .02)
    tuerschild(H, T @ at(-.80, 0, 1.52), ["Station 1", "Bitte klingeln"])
    text(H.z("schilder"), "0", FETT, 1.1, "schrift_weiss", at(-13.905, -5.0, 1.3, -HALF), .004)


def schuerze(m):
    """Bleischürze am Haken."""
    q = Netz()
    R = lambda z, w, d: [(w * math.cos(t), -.09 + d * math.sin(t) + .01 * math.sin(4 * t + z * 5), z) for t in np.arange(26) * TAU / 26]
    q.loft([R(-.02, .06, .03), R(-.05, .20, .045), R(-.22, .21, .05), R(-.30, .27, .055), R(-1.05, .30, .06)], m)
    q.tube([(0, -.09, .07), (0, -.09, 0)], .006, "stahl_gebuerstet", 6)
    q.rbox((0, -.147, -.52), (.50, .012, .05), "gestell_schwarz", .004, 1)
    return q


def himmelsdecke(H, x, y):
    """Leuchtbild mit Himmel über dem CT-Tisch."""
    b = H.z("ct")
    b.rbox((x, y, HR - .012), (2.5, 1.9, .024), "alu_hell", .004, 1)
    b.raw([(x - 1.2, y - .9, HR - .026), (x + 1.2, y - .9, HR - .026), (x + 1.2, y + .9, HR - .026), (x - 1.2, y + .9, HR - .026)], [(0, 0, -1)] * 4, [(0, 0), (1, 0), (1, 1), (0, 1)], [(0, 1, 2), (0, 2, 3)], "mon_kl_himmel")


def labor(H):
    x0, x1 = -5.84, 5.0
    zimmerflaeche(H, x0, N0, x1, YI1, HR, "boden_kl_labor", licht=[(x, y) for x in (-3.4, 2.6) for y in (-7.0, -3.8, -.6)], e=.95, r=6.0, tueren=[("s", -1.0, .2)])
    b = H.z("labor")
    laborzeile(H, at(x0, -3.6, 0, HALF), 6.3), laborzeile(H, at(x1, -4.4, 0, -HALF), 4.9)
    # Mittelinsel
    for r in (0, math.pi):
        laborzeile(H, at(-.4, -3.2, 0, r + HALF), 4.2, oben=False)
    b.rbox((-.4, -3.2, 1.28), (.34, 4.2, .025), "glas_klar", .003, 1)
    for y in (-5.2, -3.2, -1.2):
        b.rbox((-.4, y, 1.09), (.30, .02, .36), "alu_hell", .004, 1)
    H.ding("chemistry_set", -.75, -2.0, .91, 90, solid=False), H.ding("vintage_microscope", x0 + .42, -4.6, .91, 90, solid=False), H.ding("vintage_microscope", x0 + .42, -2.9, .91, 70, solid=False)
    for x, y, r in ((-.05, -4.4, .1), (-.85, -4.6, 1.5), (-.1, -1.9, 1.7), (x1 - .4, -3.1, 1.4), (x1 - .38, -3.5, 1.7)):
        H.viel("kl_roehrchen", roehrchen, at(x, y, .912, r))
    H.viel("kl_zentrifuge", zentrifuge, at(x1 - .38, -5.6, .91, -HALF)), H.viel("kl_zentrifuge", zentrifuge, at(x0 + .38, -1.5, .91, HALF))
    for y, m in ((-3.9, "mon_kl_akte"), (-.95, "mon_finger")):
        bildschirm(H, at(x0 + .25, y + .15, .91, HALF), "mon_kl_akte") if y < -3 else None
    bildschirm(H, at(x1 - .25, -4.4, .91, -HALF), "mon_kl_akte"), tastatur(H, at(x1 - .52, -4.4, .91, -HALF))
    for x, y in ((x0 + 1.15, -4.5), (x0 + 1.2, -2.8), (x1 - 1.15, -4.4), (.65, -3.4)):
        H.viel("laborhocker", laborhocker, at(x, y, 0)), H.wand(x - .2, y - .2, 0, x + .2, y + .2, .66)
    for i, x in enumerate((-4.9, -4.15)):                        # Laborkühlschränke an der Flurwand
        b.add(Netz().rbox((0, -.34, .98), (.72, .66, 1.92), "geraet_weiss", .02, 2).rbox((0, -.678, 1.08), (.60, .012, 1.45), "glas_klar", .006, 1).rbox((.30, -.70, 1.05), (.02, .03, .5), "stahl_gebuerstet", .006, 1).rbox((0, -.677, 1.87), (.40, .006, .07), "schirm_medizin", .002, 1), at(x, N0, 0, math.pi)), H.wand(x - .36, N0, 0, x + .36, N0 + .68, 1.95)
    waschtisch(H, "labor", at(3.2, N0, 0, math.pi), 1.2), spenderpaar(H, at(1.8, N0, 1.4, math.pi)), papierkorb(H, 4.5, -8.6)
    wanduhr(H, -2.4, N0 + .004, 2.6, math.pi)


def operation(H):
    # Waschraum
    zimmerflaeche(H, 5.16, N0, 9.0, YI1, HR, "linoleum_op", licht=[(7.08, -7.2), (7.08, -3.4), (7.08, -.2)], e=1.0, r=5.5, tueren=[("s", 6.2, 7.8), ("o", -7.4, -5.8)])
    b = H.z("op")
    waschplatz(H, at(9.0, -1.6, 0, -HALF))
    stahlregal(H, at(5.16, -2.4, 0, HALF) @ at(0, -.5, 0), 1.25, 2.0, .5, 4, ware_kartons, seed=21), spind(H, at(5.16, -5.4, 0, HALF), 5, mat="spind_tuerkis")
    umkleidebank(H, at(6.6, -4.9, 0, HALF), 1.6), tafelbild(H, at(7.0, YI1, 1.7), .70, 1.0, "plakat_haende", ablage=False)
    for i in range(4):
        b.add(kittel(), at(5.16, -8.5 + i * .42 - .3, 1.75, HALF)) if i < 3 else None
    # Durchgang zum OP mit Rahmen
    T = at(9.0, -6.6, 0, -HALF)
    zarge(b, at(9.0, -6.6, 0, -HALF) @ at(0, 0, 0), 1.6, 2.12, .16, "stahl_gebuerstet")
    x0, x1 = 9.16, 19.0
    zimmerflaeche(H, x0, N0, x1, YI1, HR, [("linoleum_hell", x0, N0, x1, -7.0), ("linoleum_hell", x0, -1.0, x1, YI1), ("linoleum_hell", x0, -7.0, 11.3, -1.0), ("linoleum_hell", 17.1, -7.0, x1, -1.0), ("fries_tuerkis", 11.3, -7.0, 17.1, -6.8), ("fries_tuerkis", 11.3, -1.2, 17.1, -1.0), ("fries_tuerkis", 11.3, -6.8, 11.5, -1.2), ("fries_tuerkis", 16.9, -6.8, 17.1, -1.2), ("linoleum_op", 11.5, -6.8, 16.9, -1.2)], licht=[(x, y) for x in (11.0, 14.1, 17.2) for y in (-7.4, -.6)], e=1.0, r=6.0, tueren=[("w", -7.4, -5.8)])
    c = (14.2, -3.9)
    H.viel("kl_op_tisch", op_tisch, at(*c, 0)), H.wand(c[0] - .35, c[1] - 1.05, 0, c[0] + .35, c[1] + 1.0, .95)
    op_leuchte(H, c[0], c[1] + .1, HR, 2.2), deckenampel(H, c[0] + 1.5, c[1] + 1.8, HR), deckenampel(H, c[0] - 2.6, c[1] + 1.7, HR)
    H.viel("kl_instrumente", instrumententisch, at(c[0] - 1.35, c[1] - .7, 0, HALF)), H.wand(c[0] - 1.65, c[1] - 1.2, 0, c[0] - 1.05, c[1] - .2, .95)
    H.viel("kl_instrumente_b", lambda: instrumententisch(5), at(c[0] + .1, c[1] - 1.75, 0)), H.wand(c[0] - .4, c[1] - 2.05, 0, c[0] + .6, c[1] - 1.45, .95)
    H.viel("kl_geraet", geraetewagen, at(c[0] + .75, c[1] + 2.1, 0, .3)), H.wand(c[0] + .5, c[1] + 1.5, 0, c[0] + 1.1, c[1] + 2.1, 1.5)
    H.viel("kl_infusion", infusion, at(c[0] - .8, c[1] + 1.0, 0, .3)), H.viel("laborhocker", laborhocker, at(c[0] - .2, c[1] + 1.6, 0))
    H.viel("laborhocker", laborhocker, at(c[0] + 1.3, c[1] - .3, 0))
    monitorwand(H, at(x1 - .08, -3.9, 1.5, -HALF), ["mon_kl_ekg", "mon_kl_ct"], 2, 1.1, .68)
    for i, y in enumerate((-8.2, -7.0)):                         # Glasschränke für Instrumente
        T = at(x1, y, 0, -HALF)
        b.add(Netz().rbox((0, -.21, 1.0), (1.1, .40, 2.0), "geraet_weiss", .01, 1).rbox((0, -.412, 1.40), (1.02, .008, 1.10), "glas_klar", .003, 1).rbox((0, -.412, .42), (1.04, .01, .72), "alu_hell", .004, 1).rbox((.03, -.43, 1.35), (.015, .025, .4), "stahl_gebuerstet", .005, 1), T), wand_T(H, T, -.55, -.42, 0, .55, 0, 2.0)
    laborzeile(H, at(12.6, YI1, 0), 4.2)
    uhr = (17.4, YI1 - .004, 2.55, 0, .22)
    wanduhr(H, *uhr)
    papierkorb(H, 9.6, -8.6)


def kittel():
    q = schuerze("op_tuch")
    for e in (-1, 1):
        q.tube([(e * .17, -.09, -.08), (e * .26, -.10, -.30), (e * .28, -.12, -.62)], [.065, .062, .052], "op_tuch", 12)
    return q


def zimmer(H):
    for i, (x0, x1, k) in enumerate(((19.16, 26.0, "zimmer1"), (26.16, 33.0, "zimmer2"))):
        zimmerflaeche(H, x0, N0, x1, YI1, HR, "parkett_fisch", licht=[(x0 + 1.7, -7.4), (x1 - 1.7, -7.4), ((x0 + x1) / 2, -3.2)], e=.7, r=6.0, tueren=[("s", TUEREN_N[k] - .75, TUEREN_N[k] + .75)])
        b = H.z(k)
        for n, y in enumerate((-5.7, -1.7)):                     # zwei Betten an der Westwand
            T = at(x0, y, 0, HALF)
            H.viel("kl_bett_leer", lambda: bett(False), T @ at(0, -.06, 0)) if (i, n) != (0, 0) else H.viel("kl_bett", bett, T @ at(0, -.06, 0))
            wand_T(H, T, -.5, -2.2, 0, .5, 0, .85)
            b.add(Netz().rbox((0, -.012, 1.25), (3.5, .024, 2.0), "laminat_eiche", .004, 1), T)
            medienleiste(H, T @ at(.1, -.024, 1.62), 1.9)
            H.viel("kl_nachttisch", nachttisch, T @ at(.95, -.03, 0)), wand_T(H, T, .7, -.5, 0, 1.2, 0, .76)
            H.viel("kl_infusion", infusion, T @ at(-.85, -.45, 0, n + i)) if (i + n) % 2 == 0 else None
            H.viel("kl_monitor", monitor_patient, T @ at(-1.05, -.024, 1.50)) if n == 0 else None
            p = (T @ np.array([.95, -.25, .76, 1]))[:3]
            if n == i:
                H.ding("ceramic_vase_01", *[round(float(v), 2) for v in p], 0, solid=False, scale=.7), H.ding("flower_gazania", round(float(p[0]), 2), round(float(p[1]), 2), round(float(p[2]) + .10, 2), 0, solid=False, scale=.7)
            else:
                becher(H, T @ at(.95, -.2, .757, 1), "becher_weiss"), H.ding("food_apple_01", round(float(p[0]) + .1, 2), round(float(p[1]) + .1, 2), round(float(p[2]), 2), 0, solid=False)
        vorhang_kabine(H, [(x0 + .1, -3.75), (x0 + 2.7, -3.75)], 2.35, i + 30, "vorhang_sand", auf=.62)
        # Schrankwand und Nasszelle-Tür gegenüber, Fernseher, Besucherstühle
        T = at(x1, -6.9, 0, -HALF)
        b.add(Netz().rbox((0, -.29, 1.1), (2.4, .58, 2.2), "moebel_weiss", .008, 1), T), wand_T(H, T, -1.2, -.6, 0, 1.2, 0, 2.2)
        for n in range(4):
            b.add(Netz().rbox((-.9 + n * .6, -.59, 1.12), (.59, .018, 2.12), "laminat_eiche", .004, 1).rbox((-.9 + n * .6 + (.22 if n % 2 == 0 else -.22), -.608, 1.15), (.014, .02, .26), "stahl_gebuerstet", .005, 1), T)
        monitorwand(H, at(x1 - .08, -3.7, 1.65, -HALF), ["mon_nachrichten"], 1, 1.1, .62)
        besprechungstisch(H, at(x1 - .75, -.9, 0, HALF), 1.1, .75, "platte_hell")
        schalenstuhl(H, at(x1 - .75, -1.85, 0, math.pi), "sitz_tuerkis"), schalenstuhl(H, at(x1 - 1.55, -.8, 0, HALF), "sitz_tuerkis")
        H.ding("potted_plant_04", x1 - .5, 1.15, 0, 30) if i else H.ding("potted_plant_02", x1 - .5, 1.05, 0, 30, scale=.85)
        vorhangpaar(H, (x0 + x1) / 2 + .02, YI1 - .10, 2.6, "vorhang_sand"), tafelbild(H, at(x1, -1.0 + .1, 1.75, -HALF), .8, .55, ("foto_wache_6", "foto_wache_8")[i], "eiche", ablage=False)
        spenderpaar(H, at(x0 + .75, N0, 1.4, math.pi)), fluchtschild(H, at(TUEREN_N[k], N0, 2.45, math.pi)) if i == 0 else None


def vorhangpaar(H, x, y, w, mat):
    """Seitlich geraffte Fenstervorhänge an einer Schiene."""
    b = H.z("vorhaenge")
    b.rbox((x, y, 3.05), (w + .9, .05, .04), "alu_hell", .006, 1)
    for e in (-1, 1):
        G = [[(x + e * (w / 2 + .38 - u * .62), y + (.030 + .012 * f) * math.sin(u * 46 + f), z) for u in np.linspace(0, 1, 50)] for f, z in ((0, 3.03), (.5, 1.6), (1, .04))]
        b.grid(G, mat), b.grid(G, mat, flip=True)


def station(H):
    x0, x1 = 33.16, 38.5
    zimmerflaeche(H, x0, N0, x1, YI1, HR, [("boden_kl_flur", x0, N0, x1, -4.2), ("fries_tuerkis", x0, -4.2, x1, -4.0), ("parkett_fisch", x0, -4.0, x1, YI1)], licht=[(35.0, -7.4), (35.8, -4.0), (35.8, -.6)], e=.9, r=5.5, tueren=[("s", 37.4, 38.5)])
    b = H.z("station")
    # Tresen im Durchblick zum Flur
    b.rbox((35.8, F2 + .08, 1.07), (3.9, .62, .05), "eiche", .012, 2), b.rbox((35.8, F2 - .016, .54), (3.8, .03, 1.0), "platte_petrol", .006, 1)
    text(b, "STATION", FETT, .30, "schrift_weiss", at(35.8, F2 - .032, .45), .012, space=.04)
    q = Netz()
    extrude(q, rechteck(-1.9, 1.05, 1.9, 2.60), -.17, .01, "alu_hell", None, .006, holes=[rechteck(-1.84, 1.10, 1.84, 2.54)])
    b.add(q, at(35.8, F2, 0))
    H.wand(33.9, F2 - .2, 0, 37.7, F2 + .4, 1.1)
    b.rbox((35.8, N0 + .50, .73), (3.9, .70, .03), "platte_hell", .006, 1), H.wand(33.9, N0 + .1, .5, 37.4, N0 + .85, .75)
    for e in (-1.8, 0, 1.8):
        b.rbox((35.8 + e, N0 + .50, .36), (.04, .62, .71), "gestell_grau", .005, 1)
    for x, m in ((34.6, "mon_kl_ekg"), (35.2, "mon_kl_akte"), (36.6, "mon_kl_akte")):
        bildschirm(H, at(x, N0 + .32, .745, math.pi), m)
    for x in (34.9, 36.6):
        tastatur(H, at(x, N0 + .66, .745, math.pi)), drehstuhl(H, at(x, N0 + 1.35, 0, .2 - (x > 36) * .5), "stuhl_schwarz")
    telefon(H, at(35.8, N0 + .55, .745, math.pi))
    kaffeekueche(H, at(x1, -1.6, 0, -HALF), 2.4), tafelbild(H, at(x0, -6.2, 1.65, HALF), 1.6, 1.05, "tafel_kl_station")
    for i in range(2):                                           # Medikamentenschränke
        T = at(x0, -3.6 + i * 1.15, 0, HALF)
        b.add(Netz().rbox((0, -.21, 1.05), (1.1, .42, 2.1), "geraet_weiss", .01, 1).rbox((0, -.424, 1.45), (1.04, .008, 1.2), "glas_klar", .003, 1).rbox((0, -.424, .45), (1.04, .012, .78), "leitlinie_tuerkis", .004, 1).rbox((.03, -.44, 1.35), (.015, .025, .4), "stahl_gebuerstet", .005, 1), T), wand_T(H, T, -.55, -.42, 0, .55, 0, 2.1)
    H.ding("clipboard", 37.2, N0 + .10 - .2, 1.095, 20, solid=False), H.ding("potted_plant_01", 34.0, 1.0, 0, 0)
    besprechungstisch(H, at(35.7, -2.0, 0, HALF), 1.4, .8, "platte_hell")
    for e in (-1, 1):
        schalenstuhl(H, at(35.7 + e * .75, -2.0, 0, -e * HALF), "sitz_senf")
    becher(H, at(35.6, -2.3, .745, 2), "becher_rot")


def kinder(H):
    x0, x1 = 38.66, XI
    zimmerflaeche(H, x0, N0, x1, YI1, HR, "boden_kl_kind", licht=[(40.6, -7.4), (43.8, -7.4), (42.2, -3.2)], e=.85, r=6.0, tueren=[("s", 41.3, 42.9)])
    b = H.z("kinder")
    for n, y in enumerate((-5.8, -1.9)):
        T = at(x0, y, 0, HALF)
        H.viel("kl_bett_kind", lambda: bett_kind(), T @ at(0, -.06, 0)), wand_T(H, T, -.5, -2.2, 0, .5, 0, .85)
        medienleiste(H, T @ at(.1, 0, 1.62), 1.7), H.viel("kl_nachttisch", nachttisch, T @ at(.95, -.0, 0)), wand_T(H, T, .7, -.5, 0, 1.2, 0, .76)
    H.viel("kl_monitor", monitor_patient, at(x0, -7.0, 1.5, HALF)), H.viel("kl_infusion", infusion, at(x0 + .45, -2.75, 0, .4))
    # Wandbild: Hügel, Sonne, Wolken aus farbigen Platten
    T = at(x1, -3.5, 0, -HALF)
    M = lambda y: T @ at(0, y, 0)
    for k, (m, c, a, z) in enumerate((("wiese_hell", 0.4, .34, 1.02), ("wiese_mittel", 1.9, .28, .82), ("wiese_dunkel", 3.0, .20, .60))):
        P = [(-2.2, .10)] + [(2.2, .10)] + [(x, z + a * math.sin(x * 1.3 + c) + .06 * math.sin(3 * x)) for x in np.linspace(2.2, -2.2, 34)]
        extrude(b, P, 0, .012 + .010 * k, m, T, .003)
    extrude(b, kreis(-1.25, 2.25, .30, 36), 0, .015, "sonne_gelb", T, .004)
    for i in range(12):
        w = TAU * i / 12
        extrude(b, strich(-1.25 + .37 * math.cos(w), 2.25 + .37 * math.sin(w), -1.25 + .50 * math.cos(w), 2.25 + .50 * math.sin(w), .05), 0, .012, "sonne_gelb", T, .003)
    for cx, cz, s in ((.4, 2.45, 1.0), (1.55, 2.15, .75)):
        for u, v, r in ((-.24, 0, .15), (0, .08, .21), (.25, 0, .16)):
            extrude(b, kreis(cx + u * s, cz + v * s, r * s, 28), 0, .012 + .001 * int(u * 10 + 4), "papier", T, .003)
    # Spielecke
    b.rbox((43.6, -.6, .010), (2.6, 2.4, .020), "teppich_kinder", .006, 1)
    q = Netz().revolve([(.0005, .46), (.42, .46), (.44, .475), (.42, .49), (.0005, .49)], "sonne_gelb", 40, "z")
    for i in range(3):
        a = TAU * i / 3
        q.tube([(.25 * math.cos(a), .25 * math.sin(a), .46), (.34 * math.cos(a), .34 * math.sin(a), .02)], .022, "eiche", 10)
    b.add(q, at(43.6, -.6, 0)), H.wand(43.3, -.9, .1, 43.9, -.3, .5)
    for i, m in enumerate(("sitz_rot", "sitz_blau", "sitz_tuerkis")):
        a = 2.2 + i * 1.9
        H.viel("kl_kinderhocker_" + m, lambda m=m: Netz().revolve([(.0005, 0), (.15, 0), (.16, .02), (.13, .15), (.16, .28), (.15, .30), (.0005, .305)], m, 32, "z"), at(43.6 + .72 * math.cos(a), -.6 + .72 * math.sin(a), .02))
    H.dinge.append(["klotz", 43.55, -.65, .49, 20, {}]), H.ding("rubber_duck_toy", 44.0, .15, .02, 210, solid=False), H.ding("football", 45.0, .9, 0, 0)
    tafelbild(H, at(x0, .95, 1.7, HALF), .60, .86, "plakat_kinder", ablage=False), vorhangpaar(H, 41.9, YI1 - .10, 2.6, "vorhang_senf")
    schalenstuhl(H, at(41.2, -3.9, 0, HALF + .3), "sitz_senf"), regal(H, at(44.4, N0 + .38, 0, math.pi) @ at(0, 0, 0), 1.6, 1.0, boeden=2, art="leer", seed=3)
    H.dinge.append(["buecher", 44.1, N0 + .22, 1.02, 180, {"seed": 4}]), spenderpaar(H, at(39.8, N0, 1.4, math.pi))


def bett_kind():
    q = bett(True)
    q.mats = [{"bettdecke": "bettdecke_kind", "laminat_hell": "sonne_gelb"}.get(m, m) for m in q.mats]
    return q


# ---- Leben ---------------------------------------------------------------------------------------------------------------------------
def liegt(H, art, T, fersen, z, beuge=0.0, stoff=None, breit=.43, bis=.98, ton=0):
    """Mensch auf Bett, Trage oder Tisch. T: Kopf nach +y; fersen: y der Fersen; z: Höhe der Liegefläche. Mit Decke, wenn stoff gesetzt ist."""
    T = np.asarray(T, float)
    p = T @ np.array([0, fersen, z, 1.0])
    person(H, art, f"liegen:{beuge}", p[0], p[1], math.degrees(math.atan2(T[1, 0], T[0, 0])), float(p[2]), ton)
    if not stoff:
        return
    B = np.linspace(-.14, bis, 57)                               # Decke liegt über Füßen, Beinen, Becken
    hoch = lambda v: np.interp(v, (-.14, -.07, 0, .06, .20, .50, .80, 1.0), (.02, .20, .37, .345, .25, .29, .34, .35))
    weit = lambda v: np.interp(v, (-.14, .2, .6, .8, 1.0), (.38, .37, .37, .42, .43))
    G = []
    for v in B:
        r = []
        for u in np.linspace(-1, 1, 45):
            x = u * (breit + .26)
            f = .009 * math.sin(11 * v + 5 * u) + .007 * math.sin(23 * v - 9 * u) + .008 * math.sin(7 * u + 3 * v)
            h = hoch(v) * math.exp(-(abs(x) / weit(v)) ** 4) + .018
            if abs(x) < breit:
                r.append((x, fersen + v, z + h + f))
            else:
                s = abs(x) - breit
                r.append((math.copysign(breit + .034 + .014 * math.sin(16 * v), x), fersen + v, z + .018 + f * .5 - s))
        G.append(r)
    q = Netz()
    t = Netz().grid(G, stoff)
    a = bool(np.concatenate(t.N)[len(np.concatenate(t.N)) // 2][2] < 0)
    q.grid(G, stoff, flip=a), q.grid(G, stoff, flip=not a)
    if stoff.startswith("bettdecke"):                            # umgeschlagenes Laken am oberen Rand
        U = [[(x * 1.004, fersen + bis - .17 + .18 * k / 4, zz + .012 + .012 * math.sin(math.pi * k / 4)) for x, _, zz in G[-1]] for k in range(5)]
        q.grid(U, "bettwaesche", flip=a), q.grid(U, "bettwaesche", flip=not a)
    H.z("decken").add(q, T)


def lebendig(H):
    """Patienten, Pflege, Ärzte, Besucher und alles, was sie liegen lassen."""
    # Eingangshalle
    person(H, "kl_a", "sitzen", -5.3, -13.35, 20), person(H, "kl_b", "sitzen", -3.2, -13.35, -15)
    person(H, "f_alt", "reden", -4.9, -15.75, 175), person(H, "m_shirt", "zuhoeren", -3.4, -16.0, 170), person(H, "f_jeans", "handy", 5.3, -14.6, 215)
    person(H, "m_hemd", "sitzen", 6.92, -19.45, 90), person(H, "f_kleid", "sitzen", 8.2, -17.82, 0), person(H, "m_pulli", "sitzen", -8.02, -18.4, 270)
    person(H, "kl_d", "reden", 1.6, -17.3, 80), person(H, "f_kostuem", "zuhoeren", 2.7, -17.1, 265)
    geher(H, "m_sakko", [[.7, -20.9], [.6, -15.4], [6.0, -11.2]]), geher(H, "f_sport", [[-1.2, -15.6], [-1.0, -20.8]])
    zeitschriften(H, at(8.2, -19.05, .47, .3), 4, 3), zeitschriften(H, at(-9.3, -18.95, .47, 1.1), 3, 5), rucksack(H, 6.6, -18.5, 0, .4, "stoff_senf")
    aktenstapel(H, at(-4.2, -14.42, .74, .2), 5, 2), aushang(H, at(-11.84, -19.6, 1.65, HALF), 1.5, 1.0, 51)
    snackautomat(H, at(11.95, -13.0, 0, -HALF), "platte_petrol", "PAUSE"), H.wand(11.1, -13.6, 0, 12.0, -12.4, 1.95)
    blumenkuebel(H, -2.9, -21.1, .5), blumenkuebel(H, 2.9, -21.1, .5)
    # Café
    TI = ((14.4, -20.2), (17.6, -20.3), (20.9, -20.2), (24.2, -20.2), (15.9, -17.6), (19.2, -17.7), (24.4, -17.6))
    for i, k, art, tut in ((0, 0, "f_rock", "sitzen"), (0, 1, "m_sakko", "sitzen"), (2, 1, "kl_c", "sitzen"), (2, 0, "kl_d", "sitzen"), (3, 2, "m_blau", "sitzen"), (4, 0, "f_alt", "sitzen"), (5, 1, "f_jeans", "sitzen")):
        x, y = TI[i]
        a = i * .9 + k * (math.pi if i % 3 else TAU / 3)
        person(H, art, tut, x + .68 * math.sin(a), y - .68 * math.cos(a), math.degrees(a) + 180, ton=i)
    person(H, "m_shirt", "reden", 23.3, -13.6, 0, ton=1), person(H, "f_sport", "zuhoeren", 23.4, -15.7, 180), person(H, "kl_a", "handy", 22.2, -15.9, 200)
    H.ding("strawberry_chocolate_cake", 17.6, -20.3, .755, 20, solid=False), H.ding("croissant", 24.2, -20.25, .755, 70, solid=False), zeitschriften(H, at(19.2, -17.7, .752, .5), 2, 7)
    wimpel(H, (12.3, -16.0, 3.75), (25.9, -16.0, 3.75), ("fries_stoff_tuerkis", "stoff_weiss", "stoff_gold"), .35)
    # Blutspende: zwei spenden, eine nimmt auf
    person(H, "kl_b", "reden", 29.0, -19.9, 250), person(H, "kl_a", "sitzen", 33.6, -12.97, 0), person(H, "m_blau", "sitzen", 33.4, -15.0, 180, ton=1)
    schalenstuhl(H, at(33.4, -15.0, 0, math.pi), "sitz_tuerkis"), garderobe(H, at(26.16, -19.3, 1.72, HALF), 5, (0, 2, 3)), aushang(H, at(36.0, -18.8, 1.65, -HALF), 1.4, 1.0, 53)
    H.ding("bananas", 28.7, S0 - .35, .91, 40, solid=False), flasche(H, at(29.05, S0 - .3, .91)), aktenstapel(H, at(33.0, -13.7, .741, .3), 5, 6)
    teppich(H, 32.3, -17.6, 35.2, -14.4, "teppich_petrol", "fries_tuerkis")
    # Sprechzimmer
    person(H, "kl_c", "sitzen", 44.62, -18.4, 270), schalenstuhl(H, at(42.3, -19.0, 0, HALF), "sitz_senf"), person(H, "f_kleid", "sitzen", 42.3, -19.0, 90, ton=3)
    aktenstapel(H, at(43.9, -17.75, .741, .4), 7, 1), notizen(H, at(43.75, -18.9, .7415, -1.4))
    garderobe(H, at(XI, -13.6, 1.72, -HALF), 4, (0, 2)), H.ding("blume:anthurium_botany_01", 44.2, -19.15, .741, 0)
    # Notaufnahme: Anmeldung und Wartende
    T = at(-20.29, -15.4, 0, HALF)
    for e, art in ((-.9, "kl_a"), (.9, "kl_b")):
        p = T @ np.array([e, 1.15, 0, 1])
        drehstuhl(H, at(p[0], p[1], 0, HALF), "stuhl_schwarz"), person(H, art, "sitzen", p[0], p[1], 90)
    person(H, "f_rock", "reden", -19.2, -14.6, 270, ton=1), person(H, "m_pulli", "sitzen", -13.2, -19.44, 270, z=-.02), person(H, "f_jeans", "handy", -15.2, -20.3, 40, ton=2)
    person(H, "m_hemd", "sitzen", -12.45, -14.76, 270, z=-.02), person(H, "f_alt", "sitzen", -12.45, -15.88, 270, z=-.02), person(H, "m_shirt", "sitzen", -20.6, -18.8, 90, z=-.02, ton=1)
    H.ding("side_table_01", -20.75, -17.55, 0, 90), zeitschriften(H, at(-20.75, -17.55, .56), 4, 9), rucksack(H, -13.7, -18.9, 0, 2.0, "stoff_grau"), aushang(H, at(-21.84, -20.6, 1.65, HALF), .9, .9, 55)
    # Behandlung
    w = 13.84 / 4
    for i, art, ton in ((0, "m_shirt", 0), (1, "f_sport", 0), (3, "m_blau", 2)):
        T = at(-35.84 + (i + .5) * w, YI0 + .01, 0, math.pi)
        liegt(H, art, T, -1.84, .825, .30, "bettdecke" if i != 1 else None, .36, .95, ton)
    person(H, "kl_c", "reden", -34.5, -18.9, -20), person(H, "kl_a", "umschauen", -29.6, -19.4, 100), person(H, "f_kostuem", "sitzen", -24.95, -20.1, 90)
    schalenstuhl(H, at(-24.95, -20.1, 0, HALF), "sitz_tuerkis")
    person(H, "kl_a", "sitzen", -32.6, -14.88, 180), person(H, "kl_b", "sitzen", -25.6, -14.88, 180), geher(H, "kl_a", [[-34.4, -16.6], [-22.9, -16.4]])
    for x, k in ((-33.2, 1), (-26.2, 2), (-25.05, 5)):
        aktenstapel(H, at(x, -14.25, .741, .3 * k), 3 + k, k)
    aushang(H, at(-22.0, -17.6, 1.65, -HALF), 1.2, .9, 57)
    # Schockraum: Patient wird versorgt
    liegt(H, "m_hemd", at(-40.8, -17.65, 0, math.pi), -1.84, .825, .30, "op_tuch", .36, .85)
    person(H, "kl_d", "reden", -41.65, -16.4, 90), person(H, "kl_b", "zuhoeren", -39.95, -16.3, 270), person(H, "kl_a", "umschauen", -40.0, -18.3, 300)
    # Röntgen, CT, Schaltraum
    person(H, "kl_b", "stehen", -35.75, -5.4, 250), person(H, "m_pulli", "stehen", -37.2, .95, 180, ton=2)
    liegt(H, "f_kleid", at(-30.6, -1.2, 0), -2.42, .79, 0.0, "op_tuch", .235, .58)
    person(H, "kl_a", "reden", -29.75, -2.3, 285)
    person(H, "kl_d", "sitzen", -24.04, -5.25, 270), person(H, "kl_c", "sitzen", -24.04, -3.2, 270), aktenstapel(H, at(-24.95, -4.75, .75, HALF), 5, 4), notizen(H, at(-24.8, -2.5, .751, 1.3)), flasche(H, at(-24.75, -2.35, .75))
    # Labor
    person(H, "kl_c", "stehen", -4.6, -4.05, 270), person(H, "kl_d", "sitzen", 3.85, -4.4, 90, z=.17), person(H, "kl_a", "umschauen", .85, -2.4, 270)
    aktenstapel(H, at(-.6, -3.3, .91, .4), 4, 8), notizen(H, at(4.55, -3.9, .912, -1.4))
    # OP: Vorbereitung
    liegt(H, "f_alt", at(14.2, -3.9, 0), -.90, .89, 0.0, "op_tuch", .29, 1.18)
    person(H, "kl_b", "reden", 14.95, -3.7, 270), person(H, "kl_a", "zuhoeren", 13.4, -3.3, 90), person(H, "kl_b", "umschauen", 12.1, -5.5, 60), H.viel("kl_geraet", geraetewagen, at(10.0, YI1 - .1, 0, .2)), H.wand(9.7, YI1 - .8, 0, 10.4, YI1, 1.5), H.viel("kl_wagen", verbandwagen, at(9.16, -3.4, 0, HALF)), H.wand(9.16, -3.8, 0, 9.7, -3.0, .95), stahlregal(H, at(17.2, N0, 0, math.pi) @ at(0, -.5, 0), 1.25, 2.0, .5, 4, ware_kartons, seed=27), person(H, "kl_a", "stehen", 7.95, -1.95, 90)
    # Krankenzimmer
    for x0, y, art, b in ((19.16, -1.7, "m_hemd", "bettdecke"), (26.16, -5.7, "m_shirt", "bettdecke"), (26.16, -1.7, "f_jeans", "bettdecke")):
        liegt(H, art, at(x0, y, 0, HALF) @ at(0, -.06, 0), -1.86, .68, .29, b, ton=0 if art == "m_shirt" else int(x0) % 2)
    person(H, "f_kleid", "sitzen", 25.25, -1.85, 180, ton=1), person(H, "kl_a", "reden", 20.9, -7.0, 340), person(H, "kl_c", "reden", 28.5, -7.0, 330), person(H, "kl_b", "zuhoeren", 29.3, -6.9, 300)
    person(H, "f_kostuem", "sitzen", 32.25, -1.85, 180), person(H, "f_rock", "sitzen", 20.35, -5.92, 0, z=.25, ton=2)
    for x in (24.95, 31.95):
        teppich(H, x - 1.25, -2.6, x + .95, .4, "teppich_petrol", "fries_tuerkis"), zeitschriften(H, at(x + .3, -.9, .745, .4), 3, int(x))
    rucksack(H, 24.4, -2.2, 0, .5, "stoff_oliv"), H.ding("croissant", 32.0, -.6, .745, 30, solid=False)
    # Station
    person(H, "kl_a", "sitzen", 34.9, N0 + 1.35, 10), person(H, "kl_b", "reden", 36.6, F2 - .75, 170), person(H, "kl_c", "sitzen", 34.95, -2.0, 90), person(H, "kl_d", "sitzen", 36.45, -2.0, 270)
    aktenstapel(H, at(36.0, N0 + .62, .745, 2.9), 7, 3), notizen(H, at(35.4, N0 + .66, .7455, math.pi)), H.ding("croissant", 35.75, -1.7, .745, 0, solid=False), garderobe(H, at(33.16, -.4, 1.72, HALF), 4, (0, 1, 3))
    # Kinderzimmer
    person(H, "f_kleid", "sitzen", 41.2, -3.9, 90 + 17, ton=2), person(H, "kl_a", "reden", 41.4, -6.4, 285)
    wimpel(H, (38.8, -3.6, 3.05), (45.5, -3.6, 3.05), ("stoff_rot", "stoff_gold", "ordner_blau", "stoff_weiss")), H.ding("football", 42.3, -4.9, .02, 40), H.ding("rubber_duck_toy", 42.7, -1.5, .02, 80, solid=False)
    # Flur
    for a, p in (("kl_b", [[-42.0, -10.9], [-24.0, -10.8], [-13.0, -10.9]]), ("kl_c", [[14.0, -10.5], [30.0, -10.6], [44.0, -10.5]]), ("m_sakko", [[-9.0, -11.0], [9.0, -10.9], [24.0, -11.1]])):
        geher(H, a, p)
    person(H, "f_kostuem", "handy", -11.0, -10.3, 160), person(H, "kl_d", "reden", 18.9, -10.3, 265), person(H, "f_jeans", "zuhoeren", 17.9, -10.35, 85, ton=3), person(H, "m_shirt", "sitzen", 9.9, F1 + .52, 200, z=.02, ton=1)
    for x, k in ((-25.6, 61), (33.6, 63), (12.0 + 1.3, 65)):
        aushang(H, at(x, F1, 1.65, math.pi), 1.4, .95, k)
    # Vorplatz, Garten
    for i, (x, f, k) in enumerate(((-14.35, "rad_gruen", False), (-13.4, "rad_rot", True), (13.05, "rad_weiss", False), (14.0, "rad_blau", True))):
        fahrrad(H, x, -28.75, math.pi * (i % 2), f, k)
    for x in (-5.4, 5.4):
        for y in (-46.0, -39.5, -33.0):
            blumenkuebel(H, x, y, .7)
    person(H, "f_alt", "sitzen", -7.6, -41.8, 90), person(H, "m_hemd", "sitzen", 7.6, -36.9, 270, ton=1), person(H, "kl_b", "handy", 9.4, -24.6, 210), person(H, "f_rock", "reden", -3.6, -28.0, 60), person(H, "m_pulli", "zuhoeren", -2.7, -27.5, 235, ton=2)
    geher(H, "f_jeans", [[-1.5, -53.0], [-1.2, -26.0]]), geher(H, "m_shirt", [[2.2, -27.0], [2.4, -52.0]]), geher(H, "f_sport", [[-12.5, 45.0], [-12.4, 6.0]]), geher(H, "m_hemd", [[21.0, 7.0], [21.4, 20.5]])
    person(H, "m_blau", "umschauen", -57.6, -11.0, 40), person(H, "kl_a", "reden", -50.6, -9.6, 280)
    person(H, "f_alt", "sitzen", 16.9, 25.2, 90), person(H, "kl_a", "sitzen", 16.9, 25.9, 90), person(H, "f_kleid", "sitzen", 62.2, 2.2, 90)


# ---- Außenanlagen --------------------------------------------------------------------------------------------------------------------
def boden(H, felder):
    """Bodenflächen: spätere Einträge überdecken frühere, ohne dass Flächen übereinander liegen."""
    xs = sorted({round(v, 3) for f in felder for v in (f[0], f[2])})
    ys = sorted({round(v, 3) for f in felder for v in (f[1], f[3])})
    for y0, y1 in zip(ys, ys[1:]):
        lauf = None
        for x0, x1 in zip(xs, xs[1:]):
            m = None
            for f in felder:
                if f[0] - 1e-6 <= x0 and x1 <= f[2] + 1e-6 and f[1] - 1e-6 <= y0 and y1 <= f[3] + 1e-6:
                    m = f[4]
            if lauf and lauf[2] == m and abs(lauf[1] - x0) < 1e-6:
                lauf[1] = x1
            else:
                if lauf and lauf[2]:
                    flaeche(H, lauf[0], y0, lauf[1], y1, 0, lauf[2])
                lauf = [x0, x1, m]
        if lauf and lauf[2]:
            flaeche(H, lauf[0], y0, lauf[1], y1, 0, lauf[2])


def aussen(H):
    A, S, R, P = "hof_asphalt", "platz_platten", "rasen_flaeche", "weg_kies"
    felder = [(-76, -55, 76, 55, S), (-74, -51, 74, 53, R),
              (-66, -55, -47, 40, A),                            # Rettungszufahrt und Wirtschaftshof
              (-47, 14, -20, 40, A),
              (-46, -23.5, 46, -22, S), (-46, -27, 46, -22, S), (46, -22, 47.6, 4, S), (-46, 2, 46, 4, S),
              (-44, -50, -14, -31, A), (14, -50, 58, -31, A),    # Besucherparkplätze
              (-32, -55, -25, -50, A), (30, -55, 37, -50, A),
              (-12, -55, 12, -22, S),
              (47.6, -12.2, 66, -9.2, P), (63, -28, 66, 48, P), (-14, 44, 66, 47, P), (-14, 4, -11, 47, P), (20, 4, 23, 47, P), (-14, 24, 66, 27, P),
              (15.5, 18.5, 27.5, 32.5, P),
              (-PX, PY0, PX, PY1, None)]
    boden(H, felder)
    rand(H, 76, 55, [(-66.0, -47.0), (-32.0, -25.0), (30.0, 37.0)])
    H.wand(-76, -55, -.5, 76, 55, 0)
    # Beläge brauchen Kanten: Bordsteine an den Parkplätzen und Einfassungen am Weg
    for x0, x1, luecke in ((-44, -14, (-32, -25)), (14, 58, (30, 37))):
        for p, q in (((x0, -31), (x1, -31)), ((x0, -50), (x0, -31)), ((x1, -50), (x1, -31)), ((x0, -50), (luecke[0], -50)), ((luecke[1], -50), (x1, -50))):
            bordstein(H, p, q)
    for p, q in (((-66, -51), (-66, 40)), ((-47, -51), (-47, -28)), ((-47, 4), (-47, 14)), ((-47, 14), (-20, 14)), ((-20, 14), (-20, 40)), ((-66, 40), (-20, 40))):
        bordstein(H, p, q)
    # Parkplätze
    m = H.z("bau_mark")
    autos = iter(("zivil_silber", "zivil_blau", "zivil_weiss", "zivil_grau", "zivil_rot", "zivil_schwarz", "zivil_silber", "zivil_weiss", "zivil_blau", "zivil_grau", "zivil_schwarz", "zivil_silber", "zivil_weiss", "zivil_rot", "zivil_grau", "zivil_blau", "zivil_silber", "zivil_weiss"))
    for x0, n, belegt in ((-43.6, 11, (0, 1, 3, 6, 7, 10)), (14.4, 16, (0, 2, 3, 5, 8, 9, 12, 14))):
        stellplaetze(H, x0, -36.4, n)
        for k in belegt:
            fahrzeug(H, next(autos), x0 + (k + .5) * 2.6, -33.7, 180 if k % 3 else 0)
    for x0, n, belegt in ((-43.6, 4, (1, 3)), (-24.6, 4, (0,)), (14.4, 6, (4,)), (37.4, 7, (2, 5))):
        stellplaetze(H, x0, -49.8, n)
        for k in belegt:
            fahrzeug(H, next(autos, "zivil_grau"), x0 + (k + .5) * 2.6, -47.1, 0 if k % 2 else 180)
    for x in (-15.3, 15.7):                                      # Behindertenparkplätze nahe am Eingang
        m.flat([(x - 1.15, -36.2, .013), (x + 1.15, -36.2, .013), (x + 1.15, -33.6, .013), (x - 1.15, -33.6, .013)], "farbe_blau", n=(0, 0, 1)) if x < 0 else None
    pfeil = [(-.10, .9), (.10, .9), (.10, -.3), (.38, -.3), (0, -1.2), (-.38, -.3), (-.10, -.3)]
    for x, y, r in ((-30.2, -47, math.pi), (-26.8, -47, 0), (31.8, -47, math.pi), (35.2, -47, 0), (-38, -41.6, HALF), (-20, -41.6, -HALF), (22, -41.6, HALF), (48, -41.6, -HALF), (-58, -40, math.pi), (-58, -26, math.pi)):
        m.add(Netz().flat([(a, c, .012) for a, c in pfeil], "farbe_weiss", n=(0, 0, 1)), at(x, y, 0, r))
    # Rettungszufahrt
    text(m, "NUR RETTUNGSDIENST", FETT, 1.05, "farbe_rot", at(-56.5, -47.5, .013, 0, -HALF), 0, space=.10)
    for y in (-14.2, -7.0):
        streifen(H, -59.6, y - 1.9, -51.6, y - 1.78, mat="farbe_gelb"), streifen(H, -59.6, y + 1.78, -51.6, y + 1.9, mat="farbe_gelb")
    for k in range(12):
        x = -51.2 + k * .42
        m.flat([(x, -12.6, .012), (x + .14, -12.6, .012), (x + .44, -11.5, .012), (x + .30, -11.5, .012)], "farbe_gelb", n=(0, 0, 1)) if x < -46.6 else None
    fahrzeug(H, "rettung", -55.6, -14.2, 90, blaulicht=True), fahrzeug(H, "rettung", -55.4, -7.0, 90), fahrzeug(H, "notarzt", -62.8, -20.5, 0), fahrzeug(H, "rettung", -62.6, 8.0, 0)
    # Wirtschaftshof
    stellplaetze(H, -46.4, 34.4, 9)
    for k, c in ((0, "zivil_weiss"), (2, "zivil_grau"), (3, "zivil_blau"), (6, "zivil_silber")):
        fahrzeug(H, c, -46.4 + (k + .5) * 2.6, 37.2, 180 if k % 2 else 0)
    for i, f in enumerate(("tonne_blau", "tonne_gruen", "tonne_schwarz", "tonne_blau")):
        H.viel("muellcontainer_" + f, lambda f=f: container(f), at(-44.6 + i * 1.6, 15.2, 0, 0)), H.wand(-45.3 + i * 1.6, 14.7, 0, -43.9 + i * 1.6, 15.8, 1.3)
    b = H.z("bau_hof")                                           # Sauerstofftank mit Verdampfer im Gitter
    b.rbox((-28.5, 19.0, .10), (7.0, 5.0, .20), "sichtbeton_hell", .02, 1), H.wand(-32, 16.5, 0, -25, 21.5, .2)
    b.revolve([(.0005, 1.0), (.6, 1.05), (1.15, 1.35), (1.25, 1.7), (1.25, 6.6), (1.15, 6.95), (.6, 7.25), (.0005, 7.3)], "lack_weiss_matt", 48, "z", (-30.0, 19.0, 0)), H.wand(-31.2, 17.8, 0, -28.8, 20.2, 7)
    for a in range(3):
        w = TAU * a / 3
        b.rbox((-30 + 1.0 * math.cos(w), 19 + 1.0 * math.sin(w), .70), (.20, .20, 1.0), "gestell_grau", .01, 1)
    text(b, "SAUERSTOFF", FETT, .42, "schrift_blau", at(-30.0, 19 - 1.262, 4.6), .008, space=.03)
    for i in range(5):
        for j in range(3):
            b.rbox((-27.8 + i * .42, 18.2 + j * .8, 1.7), (.05, .55, 2.9), "alu_hell", .004, 1), b.rbox((-27.8 + i * .42, 18.2 + j * .8, 1.7), (.34, .05, 2.9), "alu_hell", .004, 1)
    b.tube([(-28.8, 19.0, 1.4), (-28.2, 19.0, 1.4), (-28.2, 19.0, .5), (-25.8, 19.0, .5)], .05, "kupfer", 12)
    for p, q in (((-32.2, 16.3), (-24.8, 16.3)), ((-24.8, 16.3), (-24.8, 21.7)), ((-24.8, 21.7), (-32.2, 21.7)), ((-32.2, 21.7), (-32.2, 16.3))):
        pfostenzaun(H, p, q, h=2.4)
    # Vorplatz: Beete, Bänke, Fahnen, Stele
    for s_ in (-1, 1):
        beet_modern(H, *sorted((s_ * 7.0, s_ * 11.0))[:1], -47.5, sorted((s_ * 7.0, s_ * 11.0))[1], -44.5, art=("lorbeer", "buchskugel"), s=.8, seed=5 + s_) if True else None
        beet_modern(H, sorted((s_ * 8.6, s_ * 11.4))[0], -38.5, sorted((s_ * 8.6, s_ * 11.4))[1], -32.0, art=("lorbeer", "hartriegel"), s=.8, seed=8 + s_)
        for y in (-41.8, -36.5 + 0):
            sitzbank(H, at(s_ * 7.6, y, 0, s_ * -HALF))
        for y in (-52.6, -30.4):
            mastleuchte(H, s_ * 10.6, y, 0 if y > -40 else math.pi, 5.0)
        beet_modern(H, 21 if s_ > 0 else -44, -25.6, 44 if s_ > 0 else -21, -24.2, art=("buchskugel", "lorbeer"), s=.7, seed=17 + s_)
    for i in range(3):
        fahnenmast(H, -5.0 + i * 5.0, -52.4, i)
    for x in (-3.4, -1.7, 0, 1.7, 3.4):
        polleraussen(H, x, -54.2)
    fahrradbuegel(H, 13.4 - 27.6, -28.8 + .0, 0), fahrradbuegel(H, 13.2, -28.6, 7)
    stele(H, -13.6 + 2.6, -51.0)
    stele(H, -45.4, -52.4, True)
    # Bäume, Garten
    r = random.Random(12)
    baeume = [(-70, y) for y in (-44, -30, -16, -2, 12, 26, 40)] + [(70, y) for y in (-46, -34, -20, -6, 10, 22, 36, 48)] + [(x, 50.2) for x in (-60, -46, -32, 6, 34, 50)]
    baeume += [(-6.0, 34), (4, 18), (10, 38), (32, 12), (38, 20), (34, 36), (46, 40), (54, 18), (56, 34), (44, 9.5), (54, -2), (54, -20), (58, -27.5), (-3.0, 11.0), (-29, -28.8), (-38, -28.8), (52, -28.8), (28, -28.8), (40, -28.8), (-6.5, 49.5)]
    arten = ("ahorn_strasse_a", "linde_strasse_a", "buche_park_a", "ahorn_strasse_b")
    for i, (x, y) in enumerate(baeume):
        pflanze(H, arten[(i * 3) % 4] if y > 4 else arten[i % 2 * 3], x + r.uniform(-.6, .6), y + r.uniform(-.5, .5), 0, r.uniform(.85, 1.1))
    for x, y in ((28.5, 23.0), (28.5, 28.0), (14.5, 23.0), (14.5, 28.0), (60, 6), (60, 14), (12, 6), (30, 6), (2, 29), (40, 29.4), (50, 29.6), (2, 42), (30, 42), (-9, 16), (-9, 36)):
        pflanze(H, ("hartriegel", "hasel", "lorbeer")[int(x + y) % 3], x, y, 0, r.uniform(.8, 1.0)), pflanze(H, ("buchskugel", "lorbeer")[int(x) % 2], x + 1.1, y + .5, 0, .8)
    brunnen(H, 21.5, 25.5)
    for x, y, a in ((16.9, 25.5, HALF), (26.1, 25.5, -HALF), (62.2, 2.0, HALF), (62.2, 18, HALF), (38, 43.2, math.pi), (4, 43.2, math.pi), (-10.2, 12.0, -HALF), (-10.2, 31.0, -HALF), (45, 23.2, math.pi), (54, -13.0, math.pi)):
        sitzbank(H, at(x, y, 0, a))
    for x, y, a in ((-14.8, 14, HALF), (-14.8, 34, HALF), (23.8, 12, -HALF), (23.8, 38, -HALF), (66.8, 0, -HALF), (66.8, 20, -HALF), (66.8, 40, -HALF), (42, 27.8, math.pi), (5, 27.8, math.pi), (54, -8.4, math.pi), (-66.8, -34, -HALF), (-66.8, -4, -HALF), (-66.8, 26, -HALF), (-34, 40.8, math.pi), (-29, -29.4, math.pi * 0), (36, -29.4, 0), (57, -29.4, 0), (-58, -51.8, math.pi)):
        mastleuchte(H, x, y, a, 4.0 if y > 4 and x > -15 else 6.0)


def brunnen(H, x, y):
    """Runder Brunnen mit drei Granitkugeln im Therapiegarten."""
    b = H.z("bau_brunnen")
    b.revolve([(2.5, 0), (2.5, .42), (2.46, .46), (2.14, .46), (2.10, .42), (2.10, .05), (.0005, .05)], "sichtbeton_hell", 72, "z", (x, y, 0))
    b.revolve([(.0005, .34), (2.11, .34)], "wasser_brunnen", 72, "z", (x, y, 0))
    for i, (u, v, r) in enumerate(((0, .25, .62), (-.95, -.55, .42), (.85, -.6, .32))):
        K = [(r * math.cos(t), .30 + r + r * math.sin(t)) for t in np.linspace(-HALF + .001, HALF - .001, 21)]
        b.revolve(K, "granit_hell", 40, "z", (x + u, y + v, -.12))
        b.revolve([(.0005, .33 + 2 * r - .12), (.05, .33 + 2 * r - .12), (.03, .42 + 2 * r - .12), (.0005, .46 + 2 * r - .12)], "wasser_brunnen", 14, "z", (x + u, y + v, -.02))
    H.wand(x - 2.3, y - 1.4, 0, x + 2.3, y + 1.4, .46), H.wand(x - 1.4, y - 2.3, 0, x + 1.4, y + 2.3, .46)


def stele(H, x, y, notfall=False):
    b = H.z("bau_schild")
    m = "notfall_rot" if notfall else "platte_petrol"
    b.rbox((x, y, 1.75), (1.7, .22, 3.5), m, .02, 2), H.wand(x - .85, y - .11, 0, x + .85, y + .11, 3.5)
    for e, rz in ((-1, 0), (1, math.pi)):
        T = at(x, y, 0, rz) @ at(0, -.111, 0)
        logo(b, T @ at(-.48, 0, 3.02), .52, hell=False) if not notfall else None
        if notfall:
            text(b, "NOTFALL", FETT, .30, "leuchtweiss_hell", T @ at(0, 0, 2.95), .012, space=.02)
            Z = (("o", "Rettungsdienst"), ("r", "Notaufnahme zu Fuß"), ("r", "Besucherparkplatz"))
        else:
            text(b, "KLINIKUM", FETT, .19, "schrift_weiss", T @ at(-.14, 0, 2.95), .008, "l", .006)
            Z = (("o", "Empfang"), ("l", "Notaufnahme"), ("r", "Café Sonnendeck"), ("r", "Therapiegarten"), ("l", "Parkplatz 1"), ("r", "Parkplatz 2"))
        for i, (p, t) in enumerate(Z):
            z = 2.45 - i * .30
            text(b, t, HALB, .125, "schrift_weiss", T @ at(-.48, 0, z), .004, "l")
            a = {"l": math.pi, "r": 0, "o": HALF}[p if rz == 0 or p == "o" else {"l": "r", "r": "l"}[p]]
            c, s = math.cos(a), math.sin(a)
            b.add(Netz().flat([(-.65 + u * c - v * s, -.002, z + .045 + u * s + v * c) for u, v in ((-.07, -.018), (0, -.018), (0, -.055), (.07, 0), (0, .055), (0, .018), (-.07, .018))], "schrift_weiss", n=(0, -1, 0)), T)


if __name__ == "__main__":
    H = Bau("krankenhaus")
    huelle(H), waende(H), flur(H), halle(H), cafe(H), blutspende(H), sprechzimmer(H), warten(H), behandlung(H), schockraum(H)
    diagnostik(H), labor(H), operation(H), zimmer(H), station(H), kinder(H), aussen(H), lebendig(H)
    H.fertig(sys.argv[1], "krankenhaus")
