"""Polizeiwache Sunrock City. Grundstück 72 x 50 m, Ursprung in der Mitte, Straße bei y = -25. Aufruf: python polizei.py <ausgabeordner>

Erdgeschoss begehbar: Halle mit Wachtresen, Einsatzzentrale, Besprechung, Großraumbüro, Leitung, Vernehmung mit Einwegspiegel,
Gewahrsam mit drei Zellen, Ausrüstung, Umkleide, Spurensicherung, Küche, WC, Treppenhaus. Dahinter der Hof mit Streifenwagen.
"""
from blauraeume import *  # noqa: F401,F403
from leben import *  # noqa: F401,F403

XA, YS, YN, T_ = 25.2, -18.0, -2.0, .36                         # Außenmaße, Wandstärke
XI, HR, HL = XA - T_, 3.3, 7.3                                  # Innenmaß, Raumhöhe, Hallenhöhe
F1, F2 = -10.70, -8.34                                          # Flurwände (Vorderkanten), je 16 cm stark
OG = [4.2, 7.7, 11.2]
DACH = 14.7
FELD = [-23.4 + 3.6 * i for i in range(14)]


def huelle(H):
    Z = Zimmer()
    oben = lambda felder, L, sp: [(sp(x), 2.9, z + .85, 2.1, 2, z) for z in OG for x in felder if not (L and z == 4.2 and abs(x) < 7)]
    # Süd
    s = lambda x: x + XA
    eg = [(s(x), 2.9, .85, 2.35, 2, None) for x in FELD if abs(x) > 7]
    fassade(H, Z, (-XA, YS), (XA, YS), -.3, DACH, T_, "fassade_stein", "wand_wache", eg + oben(FELD, True, s),
            [loch(XA, 13.6, 0, 7.2, offen=True, ohne=False)], innen=[(0, s(-14.32), "wand_wache"), (s(-14.32), s(-7.2), "wand_wache_blau"), (s(-7.2), s(7.2), "wand_wache"), (s(7.2), 2 * XA, "wand_wache")])
    # Nord
    n = lambda x: XA - x
    eg = [(n(x), 2.9, .95, 2.2, 2, None) for x in (-1.8, 1.8, 19.8, 23.4)] + [(n(x), 1.6, 2.15, .75, 1, None) for x in (-20.05, -17.1, -14.15, 5.4, 9.0, 12.6)]
    fassade(H, Z, (XA, YN), (-XA, YN), -.3, DACH, T_, "fassade_stein", "wand_wache", eg + oben(FELD, False, n), [loch(n(-11.71), 1.1, 0, 2.2, offen=True)])
    # Ost und West
    q = [2.6, 6.2, 9.8, 13.4]
    fassade(H, Z, (XA, YS), (XA, YN), -.3, DACH, T_, "fassade_stein", "wand_wache", [(3.7, 2.9, .85, 2.35, 2, None), (8.56, 1.5, .3, 2.6, 1, None)] + oben(q, False, lambda x: x))
    fassade(H, Z, (-XA, YN), (-XA, YS), -.3, DACH, T_, "fassade_stein", "wand_wache", [(7.44, 1.5, .3, 2.6, 1, None)] + oben(q, False, lambda x: x))
    Z.fertig(H)
    b = H.z("bau_fassade")
    # Dunkle Metallfelder zwischen den Fenstern bilden Bänder, davor schlanke Lisenen
    def band(T, felder, L, skip=lambda z, x: False):
        for z in OG:
            for i in range(len(felder) + 1):
                x = (felder[0] - 1.8) if i == 0 else felder[i - 1] + 1.8
                if skip(z, x):
                    continue
                w = .35 if i in (0, len(felder)) else .7
                dx = .175 if i == 0 else -.175 if i == len(felder) else 0
                H.viel(f"bau_feld_{round(w * 100)}", lambda w=w: Netz().rbox((0, -.012, 1.05), (w, .024, 2.1), "platte_nacht", .004, 1), T @ at(x + dx, 0, z + .85))
        for i in range(1, len(felder)):
            x = felder[i] - 1.8
            u = 7.75 if skip(4.2, x) or skip(4.2, x + .1) else 4.3
            H.viel(f"bau_lisene_{round(u * 100)}", lambda u=u: Netz().rbox((0, -.19, (DACH + u) / 2 - u), (.07, .34, DACH - u - .1), "alu_anthrazit", .008, 1), T @ at(x, 0, u))
    band(at(0, YS, 0), FELD, 0, lambda z, x: z == 4.2 and abs(x) < 7.1)
    band(at(0, YN, 0, math.pi), [-x for x in FELD[::-1]], 0)
    for T in (at(XA, -10, 0, HALF), at(-XA, -10, 0, -HALF)):
        band(T, [-5.4, -1.8, 1.8, 5.4], 0)
    for T, L, cut in ((at(0, YS, 0), XA, (-6.85, 6.85)), (at(0, YN, 0, math.pi), XA, (10.95, 12.45)), (at(XA, -10, 0, HALF), 8, None), (at(-XA, -10, 0, -HALF), 8, None)):
        for a, c in (((-L, cut[0]), (cut[1], L)) if cut else ((-L, L),)):                 # Sockel aus dunklem Granit
            b.add(Netz().rbox(((a + c) / 2, -.02, .20), (c - a, .06, .80), "platte_dunkel", .01, 1), T)
        b.add(Netz().rbox((0, -.03, 4.0), (2 * L + .08, .08, .16), "alu_anthrazit", .01, 1), T) if cut is None or T[1, 3] == YN else None
    for e in (-1, 1):
        b.rbox((e * (XA + 7.1) / 2, YS - .03, 4.0), (XA - 7.1, .08, .16), "alu_anthrazit", .01, 1)
    attika(H, -XA, YS, XA, YN, DACH, ma="fassade_stein")
    # Eingangsfront
    glasfront(H, at(0, YS + .16, 0), 13.6, 7.2, 10, (2.6, 3.4, 5.3), tuer=(0, 2.72, 2.6))
    automatiktuer(H, 0, at(0, YS + .20, 0), 2.66, 2.42)
    extrude(b, [(-7.2, 0), (-6.8, 0), (-6.8, 7.2), (6.8, 7.2), (6.8, 0), (7.2, 0), (7.2, 7.6), (-7.2, 7.6)], 0, .55, "platte_nacht", at(0, YS + .1, 0), .012)
    # Vordach
    b.rbox((0, YS - 1.75, 3.10), (9.6, 3.4, .26), "platte_nacht", .02, 1)
    lamellendecke(b, -4.65, YS - 3.35, 4.65, YS - .1, 2.97)
    b.rbox((0, YS - 3.46, 3.10), (9.3, .02, .05), "leuchtblau", .004, 1)
    for x in (-3.6, -1.2, 1.2, 3.6):
        b.revolve([(.0005, 0), (.06, 0), (.07, .012)], "leucht_linie", 20, "z", (x, YS - 1.7, 2.914))
        H.lampe(x, YS - 1.7, 2.9, 1.2, 5.0, art="aussen")
    for x in (-4.4, 4.4):
        zylinder(b, (x, YS - 3.05, 0), (x, YS - 3.05, 2.97), .075, "alu_anthrazit", 24)
        b.revolve([(.0005, 0), (.13, 0), (.13, .015), (.0005, .016)], "alu_anthrazit", 24, "z", (x, YS - 3.05, .001))
        H.wand(x - .08, YS - 3.13, 0, x + .08, YS - 2.97, 3)
    leuchtbuchstaben(H, "POLIZEI", at(0, YS - 3.1, 3.27), .82, "leuchtweiss_hell", .14, space=.06)
    for x in (-1.75, 1.75):
        b.rbox((x, YS - 3.03, 3.25), (.05, .05, .10), "alu_anthrazit", .004, 1)
    # Blaue Stele am Haus
    b.rbox((9.0 - 1.8 + .0, YS - .85, 6.4), (.34, 1.5, 13.0), "platte_nacht", .02, 1)
    H.wand(7.0, YS - 1.6, 0, 7.4, YS, 12.9)
    b.rbox((7.2, YS - 1.612, 6.4), (.10, .03, 12.6), "leuchtblau", .008, 1)
    for e in (-1, 1):
        for i, c in enumerate("POLIZEI"):
            text(b, c, FETT, .92, "leuchtweiss_hell", at(7.2 + e * .176, YS - .82, 11.3 - i * 1.12, e * HALF), .02)
    # Dach
    b = H.z("bau_dachtechnik")
    b.rbox((-6, -9.5, DACH + 1.45), (13, 6, 2.8), "alu_anthrazit", .02, 1)
    for k in range(17):
        b.rbox((-6, -9.5, DACH + .3 + k * .15), (13.1, 6.1, .05), "gestell_grau", .01, 1)
    H.wand(-12.5, -12.5, DACH, .5, -6.5, DACH + 2.9)
    for x in (6, 11, 17):
        klimageraet(H, at(x, -8.5, DACH + .08))
    antennenmast(H, 20.5, -7, DACH + .08)
    schuessel(H, at(3.0, -13.5, DACH + .08, .5))


def antennenmast(H, x, y, z, h=9.5):
    b = H.z("bau_antenne")
    a = .28
    F = [(x + a * math.cos(t), y + a * math.sin(t)) for t in (HALF, HALF + TAU / 3, HALF + 2 * TAU / 3)]
    for p in F:
        b.tube([(*p, z), (*p, z + h)], .03, "stahl_gebuerstet", 8)
    n = 14
    for k in range(n):
        for i in range(3):
            p, q = F[i], F[(i + 1) % 3]
            b.tube([(*p, z + k * h / n), (*q, z + (k + 1) * h / n)], .012, "stahl_gebuerstet", 5, False)
            b.tube([(*p, z + (k + 1) * h / n), (*q, z + (k + 1) * h / n)], .012, "stahl_gebuerstet", 5, False)
    for i, (dz, r) in enumerate(((2.6, .5), (1.2, .5), (.2, .42))):
        for e in (0, TAU / 3, 2 * TAU / 3):
            c, s = math.cos(e + i), math.sin(e + i)
            b.tube([(x + .2 * c, y + .2 * s, z + h - dz), (x + r * c, y + r * s, z + h - dz)], .015, "stahl_gebuerstet", 6)
            b.tube([(x + r * c, y + r * s, z + h - dz - .35), (x + r * c, y + r * s, z + h - dz + .8)], .022, "lack_weiss_matt", 10)
    b.tube([(x, y, z + h), (x, y, z + h + 2.2)], [.02, .008], "stahl_gebuerstet", 8)
    b.revolve([(.0005, 0), (.06, 0), (.07, .08), (.0005, .13)], "leucht_rot_klein", 16, "z", (x, y, z + h))


def schuessel(H, T):
    q = Netz().revolve([(.02, .20), (.3, .24), (.6, .36), (.8, .50), (.8, .515), (.6, .375), (.3, .255), (.0005, .21)], "lack_weiss_matt", 36, "y")
    M = at(0, 0, 1.5, 0, .5) @ at(0, -.2, 0, math.pi)
    b = H.z("bau_antenne")
    b.add(q, np.asarray(T) @ M)
    b.add(Netz().tube([(0, 0, 0), (0, 0, 1.45)], .05, "stahl_gebuerstet", 12).tube([(0, 0, 1.4), (0, .12, 1.5)], .04, "stahl_gebuerstet", 8).rbox((0, 0, .03), (.6, .6, .06), "gestell_grau", .01, 1), T)


# ---- Innen -------------------------------------------------------------------------------------------------------------------
def waende(H):
    s1 = lambda x: XI - x                                       # Laufmaß der vorderen Flurwand (von Ost nach West)
    s2 = lambda x: x + XI
    A, B = "wand_wache", "wand_wache_blau"
    t1 = {"besprechung": -19.0, "zentrale": -10.6, "buero": 9.4, "leitung": 20.0}
    t2 = {"treppe": -23.26, "gewahrsam": -14.4, "hof": -11.71, "beobachtung": -9.6, "vernehmung": -5.0, "kueche": 0.0, "umkleide": 5.0, "wc": 12.6, "ausruestung": 16.2, "spuren": 21.0}
    TUER = lambda c, w=1.0, h=2.12: loch(c, w, 0, h, offen=True)
    # vordere Flurwand: links und rechts der Halle raumhoch, in der Halle doppelt hoch
    mauer(H, "bau_innen", (XI, F1 + .16), (7.2, F1 + .16), 0, HR, .16, A, A, [TUER(s1(t1["buero"]), 1.7), TUER(s1(t1["leitung"]))])
    mauer(H, "bau_innen", (-7.2, F1 + .16), (-XI, F1 + .16), 0, HR, .16, A, A, [TUER(-7.2 - t1["zentrale"]), TUER(-7.2 - t1["besprechung"], 1.7)], innen=[(0, 7.12, B), (7.12, XI - 7.2, A)])
    mauer(H, "bau_innen", (7.2, F1 + .16), (-7.2, F1 + .16), 0, HL, .16, A, "wand_wache", [TUER(7.2 + 5.9, 1.1), TUER(7.2 - 5.9, 1.1)])
    # hintere Flurwand
    raeume = [(-XI, -21.6), (-21.6, -12.62), (-12.62, -10.8), (-10.8, -8.32), (-8.32, -3.52), (-3.52, 3.68), (3.68, 10.88), (10.88, 14.48), (14.48, 18.08), (18.08, XI)]
    farbe = [B, "wand_zelle", A, "wand_dunkelgrau", "wand_akustik", A, A, "fliesen_wc", "wand_zelle", A]
    mauer(H, "bau_innen", (-XI, F2), (XI, F2), 0, HR, .16, A, A, [TUER(s2(x), 1.1 if k in ("hof", "gewahrsam") else 1.0) for k, x in t2.items()], innen=[(s2(a), s2(c), m) for (a, c), m in zip(raeume, farbe)])
    # Querwände vorn
    for x, h, m1, m2 in ((-14.40, HR, A, B), (-7.28, HL, B, A), (7.12, HL, A, A), (18.0, HR, A, A)):
        loe = [TUER(3.2, 1.0)] if x == 18.0 else []
        mauer(H, "bau_innen", (x, F1), (x, YS + T_), 0, h, .16, m1, m2, loe, enden=(False, False))
    for x, m1, m2, k in ((-21.68, B, "wand_zelle", 0), (-12.70, "wand_zelle", A, 0), (-10.88, A, "wand_dunkelgrau", 0), (-8.40, "wand_dunkelgrau", "wand_akustik", 1), (-3.60, "wand_akustik", A, 0), (3.60, A, A, 0), (10.80, A, "fliesen_wc", 0), (14.40, "fliesen_wc", "wand_zelle", 0), (18.0, "wand_zelle", A, 0)):
        mauer(H, "bau_innen", (x, YN - T_), (x, F2 + .16), 0, HR, .16, m1, m2, [loch(2.9, 2.2, 1.0, 1.15)] if k else [], enden=(False, False))
    # Hüllwandstücke im WC und in den Zellen bekommen ihren Belag als Vorsatzschale
    b = H.z("bau_innen")
    for a, c, m, l in ((-21.52, -12.70, "wand_zelle", [-20.05, -17.1, -14.15]), (10.96, 14.40, "fliesen_wc", [12.6]), (-10.72, -8.40, "wand_dunkelgrau", []), (-8.24, -3.60, "wand_akustik", []), (14.56, 18.0, "wand_zelle", [])):
        y = YN - T_ - .012
        b.flat([(a, y, 0), (c, y, 0), (c, y, HR), (a, y, HR)], m, [[(x - .8, y, 2.15), (x + .8, y, 2.15), (x + .8, y, 2.90), (x - .8, y, 2.90)] for x in l], n=(0, -1, 0))
    return t1, t2


def raeume(H, t1, t2):
    V = lambda x: at(x, F1 + .16, 0, math.pi)                    # Tür in der vorderen Wand, geht in den Raum auf
    R = lambda x: at(x, F2, 0)
    eiche, stahl = "tuer_eiche", "tuer_blau"
    # Doppeltüren als zwei Flügel
    for k in ("besprechung", "buero"):
        T = V(t1[k])
        zwei(H, k, T, 1.7, {"besprechung": ["Besprechung", "Einsatzbesprechung 6:00 und 18:00"], "buero": ["Wach- und Streifendienst", "Büro 1.04"]}[k])
    drehtuer(H, "zentrale", V(t1["zentrale"]), 1.0, 2.12, .16, stahl, glas=True, schild=["Einsatzzentrale", "Zutritt nur mit Ausweis"], text="Einsatzzentrale", griff="stahl_gebuerstet")
    drehtuer(H, "leitung", V(t1["leitung"]), 1.0, 2.12, .16, eiche, schild=["Leitung der Wache", "Büro 1.05"], text="Büro der Leitung")
    drehtuer(H, "leitung2", at(18.0, F1 - 3.2, 0, -HALF) @ at(0, 0, 0), 1.0, 2.12, .16, eiche, text="Büro der Leitung")
    for i, x in enumerate((-5.9, 5.9)):
        drehtuer(H, f"halle{i}", at(x, F1 + .16, 0, math.pi) if i else at(x, F1, 0), 1.1, 2.12, .16, "alu_anthrazit", glas="voll", text="Flur")
    for k, sch, m, g in (("treppe", ["Treppenhaus", "Kripo, Verwaltung"], stahl, True), ("gewahrsam", ["Gewahrsam", "Waffen ablegen"], stahl, True), ("hof", ["Hof", "Streifenwagen"], stahl, True), ("beobachtung", ["Beobachtung"], eiche, False),
                         ("vernehmung", ["Vernehmung 1"], eiche, False), ("kueche", ["Aufenthalt"], eiche, True), ("umkleide", ["Umkleide"], eiche, False), ("wc", ["WC"], eiche, False), ("ausruestung", ["Ausrüstung", "Ausgabe gegen Unterschrift"], stahl, False), ("spuren", ["Spurensicherung", "Asservate"], stahl, True)):
        drehtuer(H, k, R(t2[k]), 1.1 if k in ("hof", "gewahrsam") else 1.0, 2.12, .16, m, glas=g, schild=sch, text=sch[0])
    drehtuer(H, "hof_aussen", at(-11.71, YN, 0, 0) @ at(0, -T_, 0), 1.1, 2.2, T_, "tuer_blau", glas=True, text="Hof")
    flur(H), halle(H), zentrale(H), besprechung(H), buero(H), leitung(H)
    treppenhaus(H, -XI, F2 + .16, -21.68, YN - T_, 4.2, ziel="Kripo")
    zimmerflaeche(H, -XI, F2 + .16, -21.68, YN - T_, 7.2, "boden_pol_flur", licht=[(-23.3, -5.2)], sockel=None)
    b = H.z("bau_innen")
    for p, q in (((-XI, F2 + .172), (-21.68, F2 + .172)), ((-21.68, YN - T_ - .002), (-XI, YN - T_ - .002))):
        mauer(H, "bau_innen", p, q, HR, 7.2, .01, "wand_wache_blau", "wand_wache_blau", koll=False)
        b.flat([(p[0], p[1], HR), (q[0], q[1], HR), (q[0], q[1], 7.2), (p[0], p[1], 7.2)], "wand_wache_blau", n=(0, 1 if p[1] < -5 else -1, 0))
    for x, n in ((-XI + .002, 1), (-21.682, -1)):
        b.flat([(x, F2 + .16, HR), (x, YN - T_, HR), (x, YN - T_, 7.2), (x, F2 + .16, 7.2)], "wand_wache_blau", n=(n, 0, 0))
    T = at(-22.5, F2 + .172, 4.2, math.pi)
    b.add(Netz().rbox((0, -.03, 1.06), (.98, .05, 2.1), "tuer_blau", .006, 1).rbox((.38, -.075, 1.02), (.12, .04, .02), "stahl_gebuerstet", .006), T)
    zarge(b, T @ at(0, -.05, 0), .98, 2.1, .02)
    tuerschild(H, T @ at(-.80, 0, 1.52), ["Kripo", "Nur mit Termin"])
    gewahrsam(H), vernehmung(H), aufenthalt(H), umkleide(H), ausruestung(H), spuren(H)
    wc_raum(H, "wache", 10.96, F2 + .16, 14.40, YN - T_ - .012, HR, None, kabinen=2, boden="boden_wc")
    handtuchspender(H, at(10.96, -4.9, 1.35, HALF))
    zimmerflaeche(H, -12.54, F2 + .16, -10.88, YN - T_, HR, "boden_pol_flur", licht=[(-11.71, -5.3)])
    spindreihe = at(-12.54, -4.6, 0, HALF)
    schluesselkasten(H, spindreihe @ at(0, 0, 1.5))
    fluchtschild(H, at(-11.71, YN - T_, 2.55, 0), 0)


def zwei(H, name, T, w, schild):
    """Zweiflügelige Tür."""
    T = np.asarray(T, float)
    zarge(H.z("zargen"), T, w, 2.12, .16)
    for e, n in ((-1, "a"), (1, "b")):
        dw = w / 2 - .008
        q = Netz()
        a = -e * dw / 2
        x = a - e * (dw / 2 - .20)
        extrude(q, rechteck(a - dw / 2, .008, a + dw / 2, 2.114), -.022, .022, "tuer_eiche", None, .004, holes=[rechteck(x - .08, 1.0, x + .08, 1.85)])
        extrude(q, rechteck(x - .10, .98, x + .10, 1.87), -.027, .027, "alu_anthrazit", None, .003, holes=[rechteck(x - .078, 1.002, x + .078, 1.848)])
        q.rbox((x, 0, 1.425), (.15, .008, .84), "glas_klar", .002, 1)
        k = -e * (dw - .06)
        for sd in (-1, 1):
            q.rbox((a, sd * .0235, .16), (dw - .05, .003, .26), "stahl_gebuerstet", .001, 1)
            q.tube([(k, sd * .028, .85), (k, sd * .07, .85), (k, sd * .07, 1.25), (k, sd * .028, 1.25)], .011, "stahl_gebuerstet", 10)
        H.teil(f"tuer_{name}_{n}", q, T @ at(e * w / 2, .08, 0), art="dreh", grad=88 * (1 if e < 0 else -1), text="Tür")
    tuerschild(H, T @ at(w / 2 + .30, -.004, 1.52), schild)


def flur(H):
    zimmerflaeche(H, -XI, F1 + .16, XI, F2, HR, "boden_pol_flur", licht=[(x, -9.44) for x in range(-23, 25, 4)], e=.9, r=6.0, sockel=None, fries=("fries_nacht", .20, .16))
    s = H.z("sockel")
    for y, l in ((F1 + .168, (-19.0, -10.6, -5.9, 5.9, 9.4, 20.0)), (F2 - .008, (-23.26, -14.4, -11.71, -9.6, -5.0, 0, 5.0, 12.6, 16.2, 21.0))):
        k = -XI
        for x in list(l) + [XI + .9]:
            a, c = k, x - (.95 if x in (-19.0, 9.4) else .62)
            c = min(c, XI)
            if c > a:
                s.rbox(((a + c) / 2, y, .045), (c - a, .016, .09), "sockelleiste", .003, 1)
            k = x + (.95 if x in (-19.0, 9.4) else .62)
    b = H.z("flur")
    feuerloescher_wand(H, at(-16.6, F2, .55))
    feuerloescher_wand(H, at(14.4, F2, .55))
    defi(b, 2.6, F2 - .08, 1.5, 0)
    wartebank(H, at(-7.35, F2 - .32, 0), 3)
    wartebank(H, at(8.4, F2 - .32, 0), 3)
    tafelbild(H, at(-2.4, F2, 1.62), 1.5, 1.0, "tafel_pinnwand", "eiche", ablage=False)
    tafelbild(H, at(18.9, F2, 1.62), .70, 1.0, "plakat_schutz", "alu_hell", ablage=False)
    for x, m in ((1.6, "foto_wache_1"), (3.0, "foto_wache_2"), (-2.2, "foto_wache_3"), (-3.6, "foto_wache_4")):
        tafelbild(H, at(x, F1 + .16, 1.60, math.pi), .80, .55, m, "gestell_schwarz", ablage=False)
    fluchtschild(H, at(-11.71, F2, 2.55))
    fluchtschild(H, at(-23.26, F2, 2.55))
    wasserspender(H, at(23.9, F2, 0))
    H.ding("potted_plant_04", 24.2, -10.1, 0, 40)


def emblem(b, T, s=1.0):
    """Stern der Stadtpolizei: zwölfstrahlig, in der Mitte Sonne über Bergen und Meer."""
    T = np.asarray(T, float)
    n = 12
    P = [((.60 if i % 2 == 0 else .455) * s * math.sin(TAU * i / 2 / n), (.60 if i % 2 == 0 else .455) * s * math.cos(TAU * i / 2 / n)) for i in range(2 * n)]
    q = Netz()
    extrude(q, P, 0, .05 * s, "stahl_gebuerstet", None, .018 * s, glatt=5)
    q.revolve([(.0005, -.050 * s), (.40 * s, -.050 * s), None, (.40 * s, -.050 * s), (.40 * s, -.066 * s), (.375 * s, -.070 * s), (.37 * s, -.058 * s)], "schriftgold", 64, "y")
    q.revolve([(.0005, -.056 * s), (.372 * s, -.056 * s)], "schild_nacht", 64, "y")
    M = at(0, -.062 * s, 0, s=s)
    q.add(Netz().flat([(x, 0, z) for x, z in kreis(0, .06, .085, 28)], "schriftgold", n=(0, -1, 0)), M)
    for i in range(9):
        a = math.pi * (i / 8 - .5)
        q.add(Netz().flat([(x, 0, z) for x, z in strich(.11 * math.sin(a), .06 + .11 * math.cos(a), .17 * math.sin(a), .06 + .17 * math.cos(a), .014)], "schriftgold", n=(0, -1, 0)), M)
    M2 = at(0, -.064 * s, 0, s=s)
    q.add(Netz().flat([(x, 0, z) for x, z in [(-.22, -.03), (.22, -.03), (.14, .055), (.09, .02), (.0, .09), (-.07, .015), (-.12, .05)]], "schrift_weiss", n=(0, -1, 0)), M2)
    for k in range(3):
        q.add(Netz().flat([(x, 0, z) for x, z in rrect(-.19 + k * .03, -.075 - k * .045, .19 - k * .03, -.053 - k * .045, .010, 3)], "leitlinie_blau", n=(0, -1, 0)), M2)
    text(q, "POLIZEI", FETT, .085 * s, "schriftgold", at(0, -.062 * s, -.265 * s), 0, space=.012 * s)
    b.add(q, T)


def halle(H):
    b = H.z("halle")
    zimmerflaeche(H, -7.12, YS + T_, 7.12, F1, HL, "boden_pol_halle", "akustikdecke", licht=[], sockel=None, fries=("fries_nacht", .30, .22))
    # Pendelleuchten: lange Lichtlinien
    for i, (x, y) in enumerate(((-4.6, -14.4), (0, -14.4), (4.6, -14.4))):
        b.rbox((x, y, 5.2), (.09, 5.2, .10), "alu_anthrazit", .008, 1)
        b.rbox((x, y, 5.146), (.07, 5.1, .012), "led_feld", .002, 1)
        for e in (-2.2, 2.2):
            b.tube([(x, y + e, 5.25), (x, y + e, HL)], .003, "stahl_gebuerstet", 5, False)
        H.lampe(x, y - 1.3, 5.1, 2.2, 9.0), H.lampe(x, y + 1.3, 5.1, 2.0, 9.0)
    # Rückwand: Holzlamellen, dunkles Feld mit Stern und Schriftzug
    T = at(0, F1, 0)
    b.add(Netz().rbox((0, -.025, 3.65), (9.4, .05, 7.3), "platte_nacht", .004, 1), T)
    for k in range(62):
        for e in (-1, 1):
            H.viel("bau_lamelle_halle", lambda: Netz().rbox((0, -.03, 0), (.045, .06, 7.3), "eiche", .004, 1), T @ at(e * (2.75 + k * .031 * 1.0) if k < 62 else 0, -.045, 3.65)) if k % 3 == 0 else None
    emblem(b, T @ at(0, -.055, 4.55), 1.9)
    stadtname(H, "POLIZEI {NAME}", "Barlow-Bold", .30, "schrift_weiss", T @ at(0, -.056, 2.72), .02, breite=4.9, space=.02)
    # Wachtresen
    M = at(0, -12.9, 0)
    q = Netz()
    L, d = 6.4, .82
    P = rrect(-L / 2, -d / 2, L / 2, d / 2, .16, 6)
    q.loft([[(x, y, z) for x, y in P] for z in (.10, 1.04)], "platte_nacht", False, False)
    q.loft([[(x * .985, y * .93, z) for x, y in P] for z in (0, .10)], "gestell_schwarz", False, False)
    q.loft([[(x * (1 + .05 / L), y * (1 + .05 / d), z) for x, y in P] for z in (1.04, 1.045, 1.09, 1.095)], "marmor_dunkel")
    for k in range(92):
        x = -L / 2 + .20 + k * (L - .4) / 91
        q.rbox((x, -d / 2 - .012, .60), (.034, .028, .80), "eiche", .004, 1)
    q.rbox((0, -d / 2 - .004, .145), (L - .3, .012, .014), "leuchtblau", .002, 1)
    b.add(q, M)
    H.wand(-L / 2, -12.9 - d / 2, 0, L / 2, -12.9 + d / 2, 1.09)
    b.add(Netz().rbox((1.7, .02, 1.45), (1.9, .012, .68), "glas_klar", .003, 1).rbox((.78, .02, 1.12), (.05, .06, .05), "stahl_gebuerstet", .006).rbox((2.62, .02, 1.12), (.05, .06, .05), "stahl_gebuerstet", .006), M)
    b.add(Netz().rbox((1.7, -.02, 1.67), (.62, .004, .10), "schild_nacht", .001, 1), M)
    text(b, "ANMELDUNG", HALB, .062, "schrift_weiss", M @ at(1.7, -.024, 1.648), 0, space=.006)
    D = at(0, -11.85, 0)                                         # Arbeitstisch hinter dem Tresen
    for x, m in ((-1.7, ("mon_akte",)), (1.7, ("mon_kamera", "mon_akte"))):
        T2 = M @ at(x, d / 2 + .32, 0, math.pi)
        schreibtisch(H, T2 @ at(0, .0, 0), 1.8, .62)
        for i, bi in enumerate(m):
            bildschirm(H, T2 @ at((i - (len(m) - 1) / 2) * .58, .10, .741, -(i - (len(m) - 1) / 2) * .2), bi)
        tastatur(H, T2 @ at(0, -.18, .741))
        telefon(H, T2 @ at(-.72, -.12, .741, .2))
        drehstuhl(H, M @ at(x + .1, d / 2 + .95, 0, .3 if x > 0 else -.2))
    H.ding("stationery_supplies", -.2, -12.75, 1.095, 20, scale=1.0, solid=False)
    becher(H, M @ at(-2.6, .15, 1.095, 1), "becher_weiss")
    papier(H, M @ at(-.9, -.1, 1.095, .15))
    # Warten
    wartebank(H, at(-6.45, -14.6, 0, HALF), 4)
    wartebank(H, at(6.45, -15.0, 0, -HALF), 4)
    H.ding("potted_plant_01", -6.3, -17.0, 0, 30, scale=1.1)
    H.ding("potted_plant_02", 6.3, -17.05, 0, 200, scale=1.1)
    H.ding("potted_plant_04", 6.45, -12.6, 0, 100)
    tafelbild(H, at(-7.12, -12.4, 1.65, HALF), .70, 1.0, "plakat_notruf", "alu_hell", ablage=False)
    tafelbild(H, at(7.12, -12.75, 1.65, -HALF), 1.5, 1.0, "tafel_pinnwand", "eiche", ablage=False)
    monitorwand(H, at(7.10, -15.0, 2.05, -HALF), ["mon_warte"], 1, 1.45, .82)
    fluchtschild(H, at(5.9, F1, 2.55))
    fluchtschild(H, at(-5.9, F1, 2.55))
    wanduhr(H, 5.9, F1 - .004, 3.2, 0, .22)
    b.add(Netz().rbox((0, 0, .008), (3.4, 2.2, .016), "fussmatte", .004, 1), at(0, -16.4, 0))


def zentrale(H):
    zimmerflaeche(H, -14.24, YS + T_, -7.28, F1, HR, "teppich_pol", licht=[(x, y) for x in (-12.6, -9.0) for y in (-16.0, -12.8)], e=.45, r=6.0, tueren=[("n", -11.15, -10.05)])
    b = H.z("zentrale")
    monitorwand(H, at(-14.16, -14.2, .95, HALF), ["mon_karte", "mon_kamera", "mon_kamera_2", "mon_einsatz", "mon_karte_2", "mon_kamera_3"], 3, 1.45, .82)
    b.rbox((-14.18, -14.2, 1.75), (.02, 5.6, 2.2), "platte_nacht", .004, 1)
    b.rbox((-14.15, -14.2, .84), (.03, 4.6, .02), "leuchtblau", .004, 1)
    for i, (x, y) in enumerate(((-11.4, -15.75), (-11.4, -13.2), (-8.9, -14.5))):
        konsole(H, at(x, y, 0, HALF), i)
    H.ding("potted_plant_02", -7.75, -17.1, 0, 60, scale=.9)
    regal(H, at(-8.6, F1 - .39, 0) @ at(0, 0, 0), 1.0, 2.05, seed=4)
    wanduhr(H, -12.6, F1 - .004, 2.6, 0, .17)
    tafelbild(H, at(-13.0, F1, 1.55), 1.2, .9, "tafel_dienst")
    papierkorb(H, -9.9, -16.9), papierkorb(H, -7.9, -12.9)


def konsole(H, T, i):
    """Leitstellentisch mit vier Schirmen, Funk und Headset; Platz bei -y."""
    T = np.asarray(T, float)
    def netz():
        q = Netz()
        P = [(-1.0, -.35), (-.55, -.42), (.55, -.42), (1.0, -.35), (1.05, .45), (-1.05, .45)]
        q.loft([[(x, y, z) for x, y in rounded(P, .06, 3)] for z in (.715, .745)], "platte_dunkel_matt")
        for e in (-1, 1):
            q.rbox((e * .92, .05, .36), (.05, .70, .70), "gestell_grau", .008, 1)
        q.rbox((0, .40, .40), (1.8, .03, .60), "gestell_grau", .006, 1)
        q.rbox((0, .43, .60), (1.9, .01, .02), "leuchtblau", .002, 1)
        q.tube([(-.95, .30, .92), (.95, .30, .92)], .018, "stahl_gebuerstet", 10)
        q.tube([(-.95, .30, 1.30), (.95, .30, 1.30)], .018, "stahl_gebuerstet", 10)
        for e in (-.95, .95):
            q.tube([(e, .30, .745), (e, .30, 1.42)], .022, "stahl_gebuerstet", 10)
        return q
    H.viel("konsole", netz, T)
    wand_T(H, T, -1.0, -.38, .6, 1.0, .45, .76), wand_T(H, T, -1, .3, 0, 1, .45, 1.4)
    for k, m in enumerate((("mon_einsatz", "mon_karte", "mon_akte"), ("mon_karte_2", "mon_einsatz", "mon_kamera"), ("mon_akte", "mon_karte", "mon_einsatz"))[i]):
        bildschirm(H, T @ at((k - 1) * .60, .22 - abs(k - 1) * .10, 1.10, -(k - 1) * .30), m, fuss=False)
    tastatur(H, T @ at(-.05, -.18, .745)), telefon(H, T @ at(-.72, -.10, .745, .3)), becher(H, T @ at(.78, -.15, .745, 1), ("becher_rot", "becher_blau", "becher_weiss")[i])
    H.viel("funktisch", lambda: Netz().rbox((0, 0, .03), (.20, .15, .06), "geraet_schwarz", .01, 2).rbox((.05, 0, .062), (.08, .06, .004), "schirm_sitz", .001, 1).tube([(-.06, .02, .06), (-.06, .04, .20), (-.06, -.02, .28), (-.06, -.08, .27)], .006, "geraet_schwarz", 8).revolve([(.0005, 0), (.012, 0), (.012, .04), (.0005, .045)], "geraet_schwarz", 12, "y", (-.06, -.12, .265)), T @ at(.52, -.10, .745, -.2))
    drehstuhl(H, T @ at(.05, -.82, 0, math.pi + (.2, -.3, .1)[i]), "stuhl_schwarz")


def besprechung(H):
    zimmerflaeche(H, -XI, YS + T_, -14.40, F1, HR, "teppich_pol_warm", licht=[(x, y) for x in (-22.4, -19.6, -16.8) for y in (-16.0, -12.8)], e=.8, r=6.0, tueren=[("n", -19.95, -18.05)])
    b = H.z("besprechung")
    T = at(-XI, -14.2, 0, HALF)                                 # Stirnwand Westen
    tafelbild(H, T @ at(-.15, 0, 1.75), 2.5, 1.45, "tafel_einsatz", "alu_hell")
    tafelbild(H, T @ at(2.25, 0, 1.70), 1.6, 1.25, "tafel_fall", "eiche", ablage=False)
    tafelbild(H, T @ at(-2.35, 0, 1.70), 1.3, 1.3, "karte_stadt", "alu_hell", ablage=False)
    b.add(Netz().rbox((0, 0, .55), (.62, .42, 1.08), "eiche", .01, 1).add(Netz().rbox((0, 0, 0), (.68, .50, .03), "platte_nacht", .006, 1), at(0, -.0, 1.13, 0, .18)), at(-23.2, -12.3, 0, HALF - .2))
    H.wand(-23.5, -12.7, 0, -22.9, -11.9, 1.1)
    papier(H, at(-23.2, -12.3, 1.15, HALF - .2, .18))
    for j in range(4):
        for i in range(6):
            if (i, j) not in ((3, 2), (5, 0)):
                schalenstuhl(H, at(-21.0 + j * 1.35, -16.7 + i * .72, 0, -HALF + .04 * math.sin(i * 5 + j * 3)), "sitz_blau")
    schalenstuhl(H, at(-15.0, -12.0, 0, -2.0), "sitz_blau")
    regal(H, at(-14.40, -16.4, 0, -HALF) @ at(0, -.38, 0), 1.0, 1.25, boeden=3, seed=6)
    H.ding("potted_plant_01", -14.95, -17.15, 0, 10)
    b.rbox((-19.4, -14.2, 3.13), (.34, .30, .13), "geraet_weiss", .02, 2)
    b.tube([(-19.4, -14.2, 3.2), (-19.4, -14.2, 3.3)], .02, "geraet_weiss", 10)
    b.revolve([(.0005, 0), (.035, 0), (.04, .02)], "geraet_schwarz", 20, "x", (-19.59, -14.2, 3.12))


def buero(H):
    zimmerflaeche(H, 7.28, YS + T_, 18.0, F1, HR, "teppich_pol", licht=[(x, y) for x in (8.9, 12.0, 15.1, 17.0) for y in (-16.0, -12.8)][:8], e=.8, r=6.0, tueren=[("n", 8.45, 10.35), ("o", -14.5, -13.3)])
    b = H.z("buero")
    k = 0
    for x in (9.6, 12.8, 15.9):                                  # drei Doppelplätze, Rücken an Rücken mit Trennwand
        for e in (-1, 1):
            T = at(x + e * .42, -14.9, 0, e * HALF)
            arbeitsplatz(H, T, (("mon_akte", "mon_karte"), ("mon_akte",), ("mon_login",), ("mon_einsatz", "mon_akte"), ("mon_kamera", "mon_akte"), ("mon_finger",))[k], seed=k + 3)
            k += 1
        b.rbox((x, -14.9, .98), (.035, 1.7, .52), "stellwand_blau", .008, 1)
        for y in (-15.72, -14.08):
            b.rbox((x, y, .62), (.03, .03, 1.22), "gestell_grau", .004, 1)
    for x in (11.6, 12.62, 13.64):
        regal(H, at(x, F1 - .38, 0), 1.0, 2.05, seed=int(x * 3), tueren=x == 12.62)
    drucker(H, at(15.2, F1, 0))
    tafelbild(H, at(16.65, F1, 1.55), 1.5, 1.05, "tafel_dienst")
    tafelbild(H, at(7.28, -12.6, 1.62, HALF), 1.2, .9, "tafel_fall", "eiche", ablage=False)
    H.ding("potted_plant_02", 7.8, -17.1, 0, 0, scale=.95), H.ding("potted_plant_04", 17.5, -17.1, 0, 90)
    papierkorb(H, 11.2, -16.6), papierkorb(H, 14.4, -13.3)
    wanduhr(H, 14.4, F1 - .004, 2.75, 0)


def leitung(H):
    zimmerflaeche(H, 18.16, YS + T_, XI, F1, HR, "parkett_fisch", licht=[(20.0, -14.2), (23.0, -14.2)], e=1.0, r=6.5, tueren=[("n", 19.4, 20.6), ("w", -14.5, -13.3)])
    b = H.z("leitung")
    T = at(22.7, -14.6, 0, -HALF)
    schreibtisch(H, T, 2.0, .9, platte="eiche_dunkel")
    bildschirm(H, T @ at(.45, .12, .741, -.25), "mon_akte", .6, .34), tastatur(H, T @ at(.25, -.20, .741, -.1)), telefon(H, T @ at(-.80, -.12, .741, .25)), papier(H, T @ at(-.25, -.12, .741, .1)), becher(H, T @ at(.85, -.10, .741), "becher_weiss")
    H.ding("desk_lamp_arm_01", 22.55, -13.9, .741, 200, solid=False)
    drehstuhl(H, T @ at(.05, -.80, 0, math.pi + .15))
    for y in (-15.1, -14.1):
        schalenstuhl(H, T @ at(y + 14.6, 1.0, 0, .15 * (1 if y < -14.6 else -1)), "stuhl_schwarz")
    b.rbox((21.0, -14.6, .006), (4.6, 3.4, .012), "teppich_blau", .004, 1), b.rbox((21.0, -14.6, .005), (4.9, 3.7, .010), "fries_nacht", .003, 1)
    for i, y in enumerate((-16.6, -15.58)):
        regal(H, at(18.16, y, 0, HALF) @ at(0, -.38, 0), 1.0, 2.05, seed=20 + i, mat="eiche_dunkel")
    H.ding("potted_plant_01", 24.2, -17.0, 0, 70, scale=1.1)
    # Fahne, Urkunden, Vitrine mit Pokal
    tafelbild(H, at(22.2, F1, 1.70), .55, .70, "urkunde", "eiche_dunkel", ablage=False), tafelbild(H, at(22.95, F1, 1.70), .55, .70, "urkunde", "eiche_dunkel", ablage=False)
    tafelbild(H, at(24.0, F1, 1.65), 1.0, .70, "foto_wache_1", "eiche_dunkel", ablage=False)
    q = Netz().rbox((0, -.22, .42), (1.6, .42, .80), "eiche_dunkel", .008, 1)
    for i in range(4):
        q.rbox((-.60 + i * .40, -.436, .42), (.39, .014, .74), "eiche_dunkel", .004, 1).rbox((-.60 + i * .40 + (.15 if i % 2 == 0 else -.15), -.45, .60), (.012, .015, .12), "messing", .004, 1)
    b.add(q, at(23.0, F1, 0))
    H.wand(22.2, F1 - .44, 0, 23.8, F1, .82)
    for x, s in ((22.6, 1.0), (22.95, .75)):
        b.revolve([(.0005, 0), (.06, 0), (.06, .03), (.045, .035), (.045, .06), (.014, .07), (.012, .13), (.05, .17), (.075, .24), (.085, .32), (.080, .32), (.07, .24), (.0005, .19)], "schriftgold", 28, "z", (x, F1 - .22, .82))
    fahne_innen(H, 24.45, -12.0)


def fahne_innen(H, x, y):
    b = H.z("leitung")
    b.revolve([(.0005, 0), (.16, 0), (.16, .025), (.04, .05), (.0005, .05)], "messing", 28, "z", (x, y, 0))
    b.tube([(x, y, .04), (x, y, 2.3)], .013, "messing", 12)
    b.revolve([(.0005, 0), (.03, .01), (.035, .04), (.0005, .10)], "messing", 16, "z", (x, y, 2.3))
    n, m = 25, 12
    G = np.array([[(x + (.02 + .34 * (1 - .55 * t) * (k / (n - 1)) * (.35 + .65 * t)) * math.cos(3.6) + .035 * math.sin(k * 1.1) * t * .8 * math.sin(3.6), y + (.02 + .34 * (k / (n - 1)) * (.35 + .65 * t)) * math.sin(3.6) + .035 * math.sin(k * 1.1) * t, 2.25 - 1.45 * t) for k in range(n)] for t in np.linspace(.0, 1, m)])
    for f in (0, 1):
        for a, c, ma in ((0, 13, "stoff_blau"), (12, 25, "stoff_weiss")):
            b.grid(G[:, a:c] + (np.array([.002, .002, 0]) if f else 0), ma, flip=bool(f))


def gewahrsam(H):
    x0, x1, y0, y1 = -21.52, -12.70, F2 + .16, YN - T_ - .012
    ym = y0 + 2.25
    zimmerflaeche(H, x0, y0, x1, ym, HR, "epoxid_grau", licht=[(-19.8, y0 + 1.1), (-16.9, y0 + 1.1), (-14.0, y0 + 1.1)], e=.9, r=5.0, sockel=None)
    b = H.z("gewahrsam")
    w = (x1 - x0) / 3
    mauer(H, "bau_innen", (x0, ym), (x1, ym), 0, HR, .16, "wand_zelle", "wand_zelle", [loch(w * (i + .5) + .25, .95, 0, 2.05, offen=True) for i in range(3)], enden=(False, False))
    for i in range(3):
        a, c = x0 + i * w + (.08 if i else 0), x0 + (i + 1) * w - (.08 if i < 2 else 0)
        if i:
            mauer(H, "bau_innen", (x0 + i * w - .08, y1), (x0 + i * w - .08, ym + .16), 0, HR, .16, "wand_zelle", "wand_zelle", enden=(False, False))
        zimmerflaeche(H, a, ym + .16, c, y1, HR, "epoxid_grau", "sichtbeton_hell", licht=[], sockel=None)
        b.rbox(((a + c) / 2, y1 - .9, HR - .03), (.9, .22, .05), "led_feld", .01, 1)
        H.lampe((a + c) / 2, y1 - .9, HR - .12, .8, 5.0)
        cx = x0 + w * (i + .5) + .25
        zelltuer(H, i, at(cx, ym, 0), offen=1.0 if i == 1 else 0.0)
        # Betonliege mit Matratze an der linken Wand, Edelstahl-Kombination rechts hinten
        b.rbox((a + .42, y1 - 1.05, .21), (.84, 2.08, .42), "sichtbeton_hell", .015, 1)
        b.rbox((a + .42, y1 - 1.05, .475), (.76, 1.98, .11), "matte_blau", .045, 3)
        b.rbox((a + .42, y1 - .25, .56), (.62, .36, .10), "matte_blau", .045, 3)
        if i != 0:
            b.add(decke_gefaltet(), at(a + .42, y1 - 1.75, .53, .1))
        H.wand(a, y1 - 2.1, 0, a + .84, y1, .53)
        sitz(H, at(a + .60, y1 - 1.3, 0, HALF), 0, 0, .54)
        b.add(zellenwc(), at(c, y1 - .55, 0, -HALF))
        H.wand(c - .55, y1 - .85, 0, c, y1 - .25, .9)
    # Aufnahme: Theke, Fingerabdruckgerät, Messlatte zum Fotografieren
    T = at(x0, y0 + 1.1, 0, HALF)
    b.add(Netz().rbox((0, -.02, 1.35), (1.1, .035, 1.5), "lack_weiss_matt", .003, 1), T)
    for k in range(13):
        z = .9 + k * .1
        b.add(Netz().rbox((0 if k % 5 == 1 else -.28, -.0385, z), (1.06 if k % 5 == 1 else .5, .002, .006), "schrift_dunkel", .0005, 1), T)
        if k % 5 == 1:
            text(b, str(round(z * 100)), FETT, .06, "schrift_dunkel", T @ at(.47, -.040, z + .015), 0, "r")
    D = at(-13.35, y0 + .62, 0, -HALF)
    schreibtisch(H, D, 1.1, .7), bildschirm(H, D @ at(.12, .15, .741), "mon_finger"), tastatur(H, D @ at(.05, -.18, .741))
    b.add(Netz().rbox((0, 0, .06), (.24, .26, .12), "geraet_schwarz", .015, 2).rbox((0, -.02, .121), (.16, .14, .004), "leuchtblau", .001, 1), D @ at(-.42, 0, .741))
    tafelbild(H, at(-19.6, y0, 1.6, math.pi), .7, 1.0, "plakat_rechte", "alu_hell", ablage=False)
    umkleidebank(H, at(-17.4, y0 + .22, 0, math.pi), 1.6)


def zelltuer(H, i, T, offen):
    q = Netz()
    zarge(H.z("zargen"), T, .95, 2.05, .16, "tuer_blau", .10)
    a = .47
    extrude(q, rechteck(a - .465, .01, a + .465, 2.045), -.035, .035, "tuer_blau", None, .005, holes=[rechteck(a - .13, 1.40, a + .13, 1.58)])
    for sd in (-1, 1):
        extrude(q, rechteck(a - .17, 1.36, a + .17, 1.62), -.036 if sd > 0 else .044, .044 if sd < 0 else .044 if sd < 0 else -.036, "stahl_gebuerstet", None, .003, holes=[rechteck(a - .128, 1.402, a + .128, 1.578)]) if sd < 0 else None
        q.rbox((a, sd * .040, .98), (.40, .012, .16), "stahl_gebuerstet", .004, 1)
        q.rbox((a, sd * .049, .98), (.34, .008, .11), "tuer_blau", .003, 1)
        for z in (.25, .62, 1.85):
            q.rbox((a, sd * .038, z), (.86, .010, .05), "tuer_blau", .003, 1)
    q.rbox((a, 0, 1.49), (.27, .015, .19), "glas_klar", .002, 1)
    q.rbox((.86, -.055, 1.05), (.10, .05, .22), "stahl_gebuerstet", .008, 1)
    q.tube([(.86, -.08, 1.0), (.86, -.125, 1.0), (.74, -.125, 1.0)], .012, "stahl_gebuerstet", 10)
    for z in (.3, 1.75):
        q.tube([(0, -.05, z - .08), (0, -.05, z + .08)], .016, "stahl_gebuerstet", 12)
    H.teil(f"zelle_{i}", q, T @ at(-.47, .045, 0), art="dreh", grad=-95, text=f"Zelle {i + 1}", offen=offen)
    b = H.z("schilder")
    text(b, str(i + 1), FETT, .34, "schrift_blau", T @ at(-.85, -.004, 1.5), 0)


def decke_gefaltet():
    q = Netz()
    for k in range(4):
        q.rbox((0, 0, .02 + k * .028), (.55 - .01 * (k % 2), .36, .034), "decke_grau", .016, 2)
    return q


def zellenwc():
    """Edelstahl-WC mit Waschbecken oben (Rückwand bei y = 0)."""
    q = Netz().rbox((0, -.14, .48), (.52, .28, .94), "stahl_gebuerstet", .015, 2)
    RR = lambda a, c, zz, yy: [(a * math.cos(TAU * k / 24), -yy + c * math.sin(TAU * k / 24), zz) for k in range(24)]
    q.loft([RR(.13, .17, .02, .38), RR(.16, .20, .30, .40), RR(.19, .23, .39, .40), RR(.19, .23, .41, .40), RR(.14, .17, .41, .41), RR(.11, .13, .30, .41), RR(.04, .05, .24, .40)], "stahl_gebuerstet", True, True)
    q.loft([[(x, y - .14, z) for x, y in rrect(-.18 + d, -.10 + d, .18 - d, .10 - d, .06, 4)] for d, z in ((0, .952), (.02, .945), (.05, .88))], "gestell_grau", False, True)
    q.tube([(0, -.02, .95), (0, -.02, 1.03), (0, -.09, 1.03)], .012, "stahl_gebuerstet", 10)
    q.revolve([(.0005, -.012), (.022, -.012), (.022, 0)], "gestell_grau", 16, "y", (.17, -.28, .75))
    return q


def vernehmung(H):
    x0, x1, y0, y1 = -8.24, -3.60, F2 + .16, YN - T_ - .012
    zimmerflaeche(H, x0, y0, x1, y1, HR, "boden_wache", licht=[], tueren=[("s", -5.6, -4.4)])
    zimmerflaeche(H, -10.72, y0, -8.40, y1, HR, "teppich_nacht", licht=[], tueren=[("s", -10.2, -9.0)])
    b = H.z("vernehmung")
    for y in (y0 + 1.6, y1 - 1.6):                              # Pendelröhre über dem Tisch
        pass
    b.rbox((-5.95, -5.2, 2.62), (1.5, .16, .07), "gestell_schwarz", .01, 1).rbox((-5.95, -5.2, 2.582), (1.44, .12, .008), "led_feld", .001, 1)
    for e in (-.6, .6):
        b.tube([(-5.95 + e, -5.2, 2.65), (-5.95 + e, -5.2, HR)], .003, "gestell_schwarz", 5, False)
    H.lampe(-5.95, -5.2, 2.5, 2.4, 6.0)
    H.lampe(-9.6, -5.2, 3.1, .22, 5.0)
    T = at(-5.95, -5.2, 0)                                      # Stahltisch, längs in Ost-West
    q = Netz().rbox((0, 0, .735), (1.5, .80, .03), "stahl_gebuerstet", .006, 1)
    for e in (-1, 1):
        for f in (-1, 1):
            q.rbox((e * .68, f * .33, .36), (.05, .05, .72), "gestell_grau", .005, 1)
    q.tube([(-.10, .16, .75), (-.10, .16, .80), (.10, .16, .80), (.10, .16, .75)], .010, "stahl_gebuerstet", 10)
    b.add(q, T)
    H.wand(-6.7, -5.6, .6, -5.2, -4.8, .76)
    schalenstuhl(H, at(-5.95, -4.35, 0, 0 + .1), "stuhl_schwarz")
    for x in (-6.35, -5.45):
        schalenstuhl(H, at(x, -6.05, 0, math.pi + .1 * (x + 5.9)), "stuhl_schwarz")
    papier(H, T @ at(-.45, -.18, .75, math.pi)), becher(H, T @ at(.3, .12, .75), "becher_weiss")
    H.viel("aktenmappe", lambda: Netz().rbox((0, 0, .006), (.24, .32, .012), "karton", .003, 1).rbox((.02, .01, .014), (.21, .297, .004), "papier", .001, 1), T @ at(.05, -.20, .75, math.pi - .2))
    b.add(Netz().rbox((0, 0, .02), (.13, .09, .04), "geraet_schwarz", .008, 2).revolve([(.0005, 0), (.004, 0), (.004, .002)], "leucht_rot_klein", 10, "z", (.04, .025, .04)), T @ at(.55, -.05, .75, .3))
    # Einwegspiegel: von hier verspiegelt, vom Nebenraum durchsichtig
    s = H.z("spiegelwand")
    ym = YN - T_ - 2.9
    P = [(-1.1, 1.0), (1.1, 1.0), (1.1, 2.15), (-1.1, 2.15)]
    M = at(-8.40, ym, 0, HALF)
    s.add(Netz().flat([(x, -.10, z) for x, z in P], "einwegspiegel", n=(0, -1, 0)), at(-8.36, ym, 0, HALF))
    s.add(Netz().flat([(x, -.085, z) for x, z in P], "glas_dunkel", n=(0, 1, 0)), at(-8.36, ym, 0, HALF))
    for x, r in ((-8.24, HALF), (-8.40, -HALF)):
        extrude(b, rechteck(-1.16, .94, 1.16, 2.21), -.005, .02, "gestell_schwarz", at(x, ym, 0, r), .004, holes=[rechteck(-1.09, 1.01, 1.09, 2.14)])
    b.add(Netz().rbox((0, -.05, 0), (.10, .10, .10), "geraet_schwarz", .02, 2).revolve([(.0005, -.13), (.022, -.13), (.026, -.10)], "geraet_schwarz", 16, "y"), at(x1 - .02, y1 - .3, 2.9, -HALF + .7, .4))
    wanduhr(H, x1 - .004, -4.2, 2.35, -HALF, .15)
    # Beobachtung
    D = at(-8.92, ym, 0, -HALF)
    schreibtisch(H, D, 1.8, .6), bildschirm(H, D @ at(.62, .10, .741, -.3), "mon_vernehmung", .45, .27)
    b.add(Netz().rbox((0, 0, .04), (.34, .26, .08), "geraet_schwarz", .01, 2).rbox((-.08, -.02, .082), (.12, .10, .004), "schirm_sitz", .001, 1).revolve([(.0005, 0), (.018, 0), (.016, .02), (.0005, .022)], "stahl_gebuerstet", 16, "z", (.09, .03, .08)), D @ at(-.55, .02, .741, .15))
    drehstuhl(H, D @ at(-.35, -.62, 0, math.pi)), drehstuhl(H, D @ at(.5, -.65, 0, math.pi - .4))
    regal(H, at(-10.72, -3.4, 0, HALF) @ at(0, -.38, 0), 1.0, 2.05, seed=9)
    becher(H, D @ at(.05, -.15, .741), "becher_rot")


def aufenthalt(H):
    x0, x1, y0, y1 = -3.44, 3.60, F2 + .16, YN - T_
    zimmerflaeche(H, x0, y0, x1, y1, HR, [("parkett_fisch", x0, y0, 2.1, y1), ("boden_kueche", 2.1, y0, x1, y1)], licht=[(-1.7, -6.8), (1.7, -6.8), (-1.7, -3.9), (1.7, -3.9)], e=.85, r=5.5, tueren=[("s", -.6, .6)])
    kaffeekueche(H, at(x1, -4.9, 0, -HALF), 3.0)
    kuehlschrank(H, at(x1, -6.75, 0, -HALF))
    for c in ((-1.4, -4.9),):
        besprechungstisch(H, at(*c, 0), 2.2, .95)
        for i in range(3):
            for e in (-1, 1):
                if (i, e) != (2, 1):
                    schalenstuhl(H, at(c[0] - .72 + i * .72, c[1] + e * .72, 0, 0 if e > 0 else math.pi), "sitz_senf")
        becher(H, at(-1.9, -4.75, .745), "becher_blau"), becher(H, at(-.9, -5.1, .745), "becher_rot")
        H.ding("food_apple_01", -1.35, -4.85, .745, 0, solid=False)
    tafelbild(H, at(x0, -5.0, 1.6, HALF), 1.5, 1.0, "tafel_pinnwand", "eiche", ablage=False)
    H.ding("potted_plant_01", -3.0, -2.85, 0, 120), H.ding("potted_plant_04", -3.05, -7.7, 0, 0)
    wanduhr(H, -2.2, y0 + .004, 2.5, math.pi, .17)
    monitorwand(H, at(1.9, y0 + .08, 1.45, math.pi), ["mon_nachrichten"], 1, 1.2, .68)


def umkleide(H):
    x0, x1, y0, y1 = 3.76, 10.80, F2 + .16, YN - T_
    zimmerflaeche(H, x0, y0, x1, y1, HR, "boden_umkleide_blau", licht=[(5.5, -5.2), (9.0, -5.2)], e=1.1, r=6.0, tueren=[("s", 4.4, 5.6)])
    b = H.z("umkleide")
    for i, x in enumerate((5.1, 7.15, 9.2)):
        spind(H, at(x, y1, 0), 4 if i != 1 else 4)
    spind(H, at(7.9, y0, 0, math.pi), 6)
    for x in (5.6, 8.6):
        umkleidebank(H, at(x, -5.2, 0), 2.0)
    q = at(x1, -5.0, 0, -HALF)
    b.add(Netz().rbox((0, -.012, 1.35), (.9, .02, 1.7), "spiegel", .003, 1), q)
    H.viel("stiefel", stiefel, at(5.2, -4.95, 0, .3)), H.viel("weste", weste, at(8.3, -5.2, .465, .2, -HALF))
    H.viel("dienstmuetze", muetze, at(9.15, -5.2, .465, .6))


def stiefel():
    q = Netz()
    for e in (-.065, .065):
        R = lambda z, a, c, y: [(e + a * math.cos(t), y + c * math.sin(t), z) for t in np.linspace(0, TAU, 19)[:-1]]
        q.loft([R(0, .048, .145, -.05), R(.028, .050, .148, -.05), R(.03, .046, .14, -.05), R(.07, .046, .13, -.045), R(.10, .046, .085, -.005), R(.13, .046, .062, .02), R(.19, .050, .060, .025), R(.25, .054, .062, .025), R(.255, .046, .054, .025), R(.18, .040, .050, .025)], "leder_schwarz", True, True)
        for k in range(5):
            q.tube([(e - .022, -.045 + k * .012, .105 + k * .03), (e + .022, -.045 + k * .012, .115 + k * .03)], .0025, "gestell_schwarz", 5)
    return q


def weste():
    """Schutzweste, liegt auf dem Rücken nach oben offen; Vorderseite nach -y im Stand."""
    q = Netz()
    P = [(-.25, 0), (.25, 0), (.27, .26), (.22, .34), (.20, .52), (.10, .54), (.07, .44), (-.07, .44), (-.10, .54), (-.20, .52), (-.22, .34), (-.27, .26)]
    extrude(q, rounded(P, .03, 3), .0, .045, "weste_schwarz", None, .015)
    for x, z, w, h in ((-.14, .06, .16, .14), (.10, .06, .22, .14), (-.16, .24, .10, .08), (.16, .24, .10, .08)):
        q.rbox((x, -.058, z + h / 2), (w, .035, h), "weste_schwarz", .010, 2)
    q.rbox((0, -.050, .345), (.26, .006, .065), "schild_nacht", .002, 1)
    text(q, "POLIZEI", FETT, .05, "schrift_weiss", at(0, -.054, .327), 0)
    return q


def muetze():
    q = Netz().revolve([(.085, 0), (.092, .0), (.092, .045), (.12, .075), (.125, .085), (.10, .10), (.0005, .108)], "stoff_nacht", 36, "z")
    q.revolve([(.0935, .008), (.0935, .036)], "leitlinie_blau", 36, "z")
    G = np.array([[(r * math.sin(a), -r * math.cos(a), .012 - (r - .09) * .55 * math.cos(a)) for a in np.linspace(-.95, .95, 15)] for r in (.090, .115, .145)])
    q.grid(G, "leder_schwarz"), q.grid(G - np.array([0, 0, .003]), "leder_schwarz", flip=True)
    q.revolve([(.0005, -.006), (.018, -.004), (.018, 0)], "schriftgold", 16, "y", (0, -.094, .05))
    return q


def ausruestung(H):
    x0, x1, y0, y1 = 14.56, 18.0, F2 + .16, YN - T_ - .012
    zimmerflaeche(H, x0, y0, x1, y1, HR, "epoxid_grau", licht=[(16.3, -6.9), (16.3, -4.0)], e=1.2, r=5.5, sockel=None)
    b = H.z("ausruestung")
    # Gitterwand mit Ausgabeluke
    y = -5.9
    for x in np.arange(x0 + .02, x1, .105):
        if not 15.2 < x < 16.45:
            b.tube([(x, y, 0), (x, y, 2.6)], .008, "stahl_gebuerstet", 6, False)
        else:
            b.tube([(x, y, 1.55), (x, y, 2.6)], .008, "stahl_gebuerstet", 6, False)
    for z in (.03, 1.55, 2.6):
        b.rbox(((x0 + x1) / 2, y, z), (x1 - x0, .05, .05), "gestell_grau", .004, 1) if z != .03 else b.rbox((17.2, y, z), (1.5, .05, .05), "gestell_grau", .004, 1)
    b.rbox((15.82, y - .05, 1.02), (1.36, .55, .05), "stahl_gebuerstet", .008, 1).rbox((15.82, y, .50), (1.36, .04, 1.0), "gestell_grau", .006, 1)
    for x in (15.14, 16.50):
        b.rbox((x, y, 1.3), (.05, .05, 2.6), "gestell_grau", .004, 1)
    H.wand(x0, y - .1, 0, 16.5, y + .05, 2.6), H.wand(16.5, y - .03, 0, x1, y + .03, 2.6)
    # Waffenschrank mit Langwaffen hinter Glas an der Rückwand
    T = at(16.28, y1, 0)
    q = Netz()
    extrude(q, rechteck(-1.4, .1, 1.4, 2.2), 0, .42, "gestell_schwarz", None, .008, holes=[rechteck(-1.34, .62, 1.34, 2.14)])
    q.rbox((0, -.015, 1.38), (2.68, .02, 1.52), "gestell_grau", .002, 1).rbox((0, -.20, .635), (2.68, .38, .03), "gestell_grau", .003, 1).rbox((0, -.10, 1.55), (2.68, .05, .05), "gummi", .006, 1)
    q.rbox((0, -.41, 1.38), (2.66, .008, 1.50), "glas_klar", .002, 1).rbox((0, -.42, 1.38), (.05, .03, 1.52), "gestell_schwarz", .004, 1)
    q.rbox((0, -.06, 2.10), (2.5, .05, .02), "led_feld", .004, 1)
    for i in range(3):
        q.rbox((-.90 + i * .90, -.425, .36), (.86, .02, .42), "gestell_grau", .005, 1).rbox((-.90 + i * .90, -.44, .48), (.16, .015, .02), "stahl_gebuerstet", .004, 1)
    b.add(q, T)
    for i in range(9):
        if i != 6:
            H.viel("gewehr", gewehr, T @ at(-1.16 + i * .29, -.17, .65, HALF + .0, 0, 0))
    H.wand(14.9, y1 - .42, 0, 17.7, y1, 2.2), H.lampe(16.3, y1 - .3, 2.05, .6, 2.5)
    # Regal rechts: Helme, Westen, Funkgeräte
    R = at(x1, -4.35, 0, -HALF)
    stahlregal(H, R @ at(0, -.42, 0), 1.6, 2.0, .42, 4)
    for i in range(4):
        H.viel("helm", helm, R @ at(-.57 + i * .38, -.21, 1.36 + .02, .1 * (i % 2)))
        H.viel("weste", weste, R @ at(-.55 + i * .37, -.20, .76, .0, 0)) if i < 3 else None
    for i in range(8):
        H.viel("funkgeraet", funkgeraet, R @ at(-.62 + i * .17, -.18, .138, .05 * (i % 3)))
    for i in range(3):
        H.viel("schild_einsatz", einsatzschild, at(x0 + .02, -7.7 + i * .62, .05, HALF, -.12))


def gewehr():
    """Langwaffe, stehend im Halter: Lauf nach oben, Schaft unten. Umriss in der yz-Ebene."""
    q = Netz()
    M = "gestell_schwarz"
    wange(q, rounded([(-.02, .0), (.105, .0), (.09, .17), (.035, .27), (-.01, .27)], .012, 3), -.018, .018, M, .006)
    wange(q, [(-.015, .27), (.05, .27), (.05, .52), (-.015, .52)], -.022, .022, "geraet_schwarz", .005)
    wange(q, rounded([(.05, .30), (.15, .27), (.16, .31), (.05, .36)], .008, 2), -.015, .015, M, .004)
    wange(q, rounded([(.05, .41), (.20, .39), (.21, .44), (.05, .47)], .006, 2), -.013, .013, "geraet_schwarz", .003)
    q.tube([(.0, .055, .375), (.0, .085, .375), (.0, .085, .41), (.0, .055, .41)], .003, M, 5)
    q.rbox((0, .018, .64), (.044, .055, .24), M, .010, 2)
    q.tube([(0, .012, .74), (0, .012, 1.0)], .009, "geraet_schwarz", 12)
    q.revolve([(.006, 0), (.013, 0), (.013, .055), (.006, .055)], "geraet_schwarz", 12, "z", (0, .012, .97))
    q.rbox((0, -.022, .55), (.020, .012, .40), "geraet_schwarz", .003, 1)
    q.tube([(0, -.05, .42), (0, -.05, .55)], .020, "geraet_schwarz", 14)
    q.rbox((0, -.030, .44), (.018, .02, .02), "geraet_schwarz", .003).rbox((0, -.030, .53), (.018, .02, .02), "geraet_schwarz", .003)
    return q


def helm():
    q = Netz()
    P = [(.0005, .27)] + [(.145 * math.sin(a), .13 + .14 * math.cos(a)) for a in np.linspace(.15, HALF, 9)] + [(.150, .06), (.148, .0), (.140, .0), (.138, .10)]
    q.revolve(P[::-1], "stoff_nacht", 32, "z")
    G = np.array([[(.158 * math.sin(a), -.158 * math.cos(a) - .012 * math.cos(a), z) for a in np.linspace(-1.35, 1.35, 21)] for z in (.03, .10, .17, .20)])
    q.grid(G, "visier"), q.rbox((0, -.171, .205), (.20, .016, .02), "gestell_schwarz", .006, 1)
    for e in (-1, 1):
        q.revolve([(.0005, -.012), (.022, -.012), (.022, .012), (.0005, .012)], "gestell_schwarz", 16, "x", (e * .153, -.02, .17))
    return q


def funkgeraet():
    q = Netz().rbox((0, 0, .075), (.058, .036, .15), "geraet_schwarz", .008, 2).rbox((0, -.0185, .105), (.040, .002, .03), "schirm_sitz", .0008, 1)
    for r in range(3):
        for k in range(3):
            q.rbox(((k - 1) * .014, -.0185, .078 - r * .012), (.010, .003, .008), "taste_grau", .001, 1)
    q.tube([(.018, .004, .15), (.018, .004, .27)], [.006, .004], "gummi", 8).revolve([(.0005, 0), (.008, 0), (.007, .012), (.0005, .013)], "gestell_schwarz", 12, "z", (-.012, .004, .15))
    q.rbox((0, 0, .012), (.075, .055, .024), "geraet_grau", .006, 1)
    return q


def einsatzschild():
    G = np.array([[(.27 * math.sin(a) / math.sin(.9), -.10 * (math.cos(a) - math.cos(.9)) / (1 - math.cos(.9)), z) for a in np.linspace(-.9, .9, 13)] for z in np.linspace(0, 1.0, 9)])
    q = Netz().grid(G, "visier")
    q.grid(G + np.array([0, .005, 0]), "visier", flip=True)
    kante = [tuple(p) for p in list(G[0]) + list(G[1:, -1]) + list(G[-1][::-1][1:]) + list(G[::-1][1:, 0])]
    q.tube(kante, .006, "gummi", 6, False)
    q.rbox((0, -.104, .62), (.36, .006, .10), "schild_nacht", .002, 1)
    text(q, "POLIZEI", FETT, .075, "schrift_weiss", at(0, -.1085, .592), 0)
    q.rbox((0, .0, .5), (.20, .04, .28), "gummi", .015, 2)
    return q


def spuren(H):
    x0, x1, y0, y1 = 18.16, XI, F2 + .16, YN - T_
    zimmerflaeche(H, x0, y0, x1, y1, HR, "epoxid_grau", licht=[(19.9, -6.8), (23.0, -6.8), (19.9, -3.9), (23.0, -3.9)], e=1.0, r=5.5, tueren=[("s", 20.4, 21.6)])
    b = H.z("spuren")
    for i, y in enumerate((-7.45, -6.15)):
        stahlregal(H, at(x1, y, 0, -HALF) @ at(0, -.5, 0), 1.25, 2.1, .5, 4, ware_kartons, seed=i + 2)
    stahlregal(H, at(x0, -3.3, 0, HALF) @ at(0, -.5, 0), 1.25, 2.1, .5, 4, ware_kartons, seed=7)
    T = at(21.6, y1 - .42, 0, math.pi) @ at(0, 0, 0)
    q = Netz().rbox((0, 0, .89), (4.2, .80, .04), "arbeitsplatte_weiss", .006, 1)
    for e in (-1.4, 0, 1.4):
        q.rbox((e, .02, .44), (1.38, .70, .84), "moebel_weiss", .004, 1)
        for k in range(2):
            q.rbox((e - .345 + k * .69, -.34, .44), (.68, .018, .82), "moebel_front", .003, 1).rbox((e - .345 + k * .69, -.355, .78), (.16, .012, .012), "stahl_gebuerstet", .004, 1)
    b.add(q, T)
    H.wand(19.5, y1 - .84, 0, 23.7, y1, .91)
    H.ding("vintage_microscope", 22.6, y1 - .42, .91, 160, solid=False)
    bildschirm(H, T @ at(.55, .16, .91), "mon_finger"), tastatur(H, T @ at(.55, -.18, .91))
    b.add(Netz().tube([(-.16, .2, 0), (-.16, .2, .42), (-.05, .0, .55)], .014, "geraet_schwarz", 10).revolve([(.05, 0), (.09, .0), (.09, .03), (.05, .03)], "led_feld", 28, "z", (0, -.06, .53)), T @ at(1.5, 0, .91))
    for i in range(6):
        H.viel("beutel", beutel, T @ at(-1.7 + (i % 3) * .24 + .9 * (i > 2) * 0, -.12 + (i // 3) * .24, .914, .15 * math.sin(i * 3)))
    for x in (20.6, 22.0):
        H.viel("laborhocker", laborhocker, at(x, y1 - 1.25, 0))
        H.wand(x - .2, y1 - 1.45, 0, x + .2, y1 - 1.05, .66)
    H.ding("cardboard_box_01", 23.9, -4.4, 0, 20)


def beutel():
    q = Netz().rbox((0, 0, .008), (.16, .22, .014), "folie_klar", .006, 1).rbox((0, .075, .0165), (.14, .05, .002), "papier", .0005, 1).rbox((0, .098, .017), (.16, .012, .002), "taste_rot", .0005, 1)
    q.rbox((0, -.03, .010), (.09, .05, .012), "geraet_schwarz", .004, 1)
    return q


def laborhocker():
    q = Netz()
    for i in range(5):
        a = TAU * i / 5
        q.tube([(.03 * math.cos(a), .03 * math.sin(a), .10), (.24 * math.cos(a), .24 * math.sin(a), .05)], [.02, .013], "stahl_gebuerstet", 8)
        q.revolve([(.0005, -.02), (.02, -.02), (.024, 0), (.0005, .0)], "gummi", 10, "z", (.24 * math.cos(a), .24 * math.sin(a), .024))
    q.tube([(0, 0, .08), (0, 0, .60)], .02, "stahl_gebuerstet", 14)
    q.tube([(.16 * math.cos(t), .16 * math.sin(t), .26) for t in np.linspace(0, TAU, 25)], .009, "stahl_gebuerstet", 6, False)
    q.revolve([(.0005, .60), (.15, .60), (.175, .615), (.175, .645), (.16, .66), (.0005, .665)], "leder_schwarz", 32, "z")
    return q


def schluesselkasten(H, T):
    q = Netz().rbox((0, -.05, 0), (.70, .10, .55), "gestell_grau", .008, 1).rbox((0, -.101, 0), (.62, .004, .47), "schild_nacht", .001, 1)
    for r in range(3):
        for k in range(8):
            x, z = -.26 + k * .074, .16 - r * .15
            q.rbox((x, -.108, z), (.016, .01, .012), "stahl_gebuerstet", .002, 1)
            if (r * 8 + k) % 5 != 2:
                q.rbox((x, -.110, z - .035), (.022, .006, .045), ("ordner_blau", "taste_rot", "ordner_gruen")[(r + k) % 3], .003, 1).rbox((x, -.108, z - .075), (.010, .003, .04), "stahl_gebuerstet", .001, 1)
    H.z("flur").add(q, T)


def lebendig(H):
    """Was die Wache bewohnt macht: Personen, Aushänge, Jacken, Akten, Automaten."""
    W = "stoff_blau", "stoff_weiss"
    # Halle: Stern im Boden, Besucher am Tresen, zwei warten
    b = H.z("halle")
    for z, r, m in ((.0030, 1.02, "messing"), (.0036, .97, "fries_nacht"), (.0048, .60, "messing"), (.0054, .57, "boden_pol_halle")):
        b.flat([(r * math.cos(t), -14.35 + r * math.sin(t), z) for t in np.arange(64) * TAU / 64], m, n=(0, 0, 1))
    b.flat([((.93 if i % 2 == 0 else .62) * math.sin(TAU * i / 24), -14.35 + (.93 if i % 2 == 0 else .62) * math.cos(TAU * i / 24), .0042) for i in range(24)][::-1], "messing", n=(0, 0, 1))
    person(H, "pol_c", "sitzen", -1.6, -11.58, 0), person(H, "pol_b", "zuhoeren", .3, -12.0, 0), person(H, "f_rock", "reden", .35, -13.75, 180), person(H, "m_hemd", "sitzen", -6.42, -14.3, 90, z=-.02), person(H, "f_jeans", "handy", 6.1, -13.3, 300)
    person(H, "pol_a", "reden", 4.4, -11.9, 250), person(H, "m_sakko", "umschauen", 3.3, -16.2, 200)
    garderobe(H, at(-7.12, -16.6, 1.72, HALF), 5, (0, 2, 3)), standfahne(H, -4.6, -11.15, .5, W), standfahne(H, 4.75, -11.15, .5, ("stoff_blau", "stoff_gold"))
    H.ding("side_table_01", 6.55, -13.55, 0, 90), zeitschriften(H, at(6.55, -13.55, .56), 3, 2), aktenkoffer(H, at(-6.0, -13.55, 0, .5)), aktenstapel(H, at(-2.2, -12.85, 1.095, .3), 5, 2), aktenstapel(H, at(2.35, -12.2, .741, .1), 6, 4)
    # Flur
    snackautomat(H, at(-8.95, F1 + .16, 0, math.pi), "schild_nacht", "SNACKS"), garderobe(H, at(16.15, F1 + .16, 1.72, math.pi), 6, (0, 1, 3, 5))
    aushang(H, at(12.7, F1 + .16, 1.6, math.pi), 1.5, 1.0, 31), aushang(H, at(-14.1, F1 + .16, 1.6, math.pi), 1.3, .9, 33), pokalregal(H, at(7.0, F1 + .16, 1.45, math.pi), 1.2, 4)
    H.ding("potted_plant_02", -17.4, -8.75, 0, 0, scale=.9), H.ding("cardboard_box_01", 19.0, -8.72, 0, 12), aktenstapel(H, at(19.05, -8.72, .33, .4), 4, 3)
    geher(H, "pol_b", [[-21.0, -9.6], [-6.5, -9.3], [8.0, -9.6], [22.0, -9.4]]), person(H, "pol_a", "zuhoeren", 15.0, -9.2, 280), person(H, "f_kostuem", "reden", 14.1, -9.35, 100)
    for x, m in ((-21.3, "foto_wache_5"), (-20.0, "foto_wache_7"), (-18.7, "foto_wache_9")):
        tafelbild(H, at(x, F2, 1.62), 1.0, .70, m, "eiche", ablage=False)
    tafelbild(H, at(-22.4, F1 + .16, 1.62, math.pi), .70, 1.0, "plakat_jugend", ablage=False), tafelbild(H, at(-16.6, F1 + .16, 1.62, math.pi), .70, 1.0, "plakat_schutz", ablage=False)
    wartebank(H, at(-20.0, F2 - .32, 0), 3), person(H, "m_shirt", "sitzen", -20.0, F2 - .32, 0, z=-.02, ton=2), rucksack(H, -19.0, F2 - .35, 0, .3, "stoff_oliv")
    # Einsatzzentrale
    person(H, "pol_c", "sitzen", -10.6, -15.75, 270), person(H, "pol_b", "sitzen", -10.6, -13.2, 270), person(H, "pol_a", "umschauen", -8.0, -13.0, 285)
    garderobe(H, at(-9.24, F1, 1.72), 3, (0, 2)), aushang(H, at(-7.28, -15.9, 1.7, -HALF), 1.1, .9, 35), flasche(H, at(-11.35, -15.15, .745))
    # Besprechung
    person(H, "pol_a", "reden", -23.3, -13.6, 75)
    for i, (x, y, a) in enumerate(((-21.0, -15.98, "pol_b"), (-21.0, -13.82, "pol_c"), (-19.65, -15.26, "m_sakko"), (-19.65, -13.1, "f_kostuem"), (-18.3, -16.7, "pol_a"))):
        person(H, a, "sitzen", x, y, 270)
    rucksack(H, -20.6, -14.6, 0, .8, "stoff_blau"), wimpel(H, (-24.7, -17.55, 3.05), (-14.6, -17.55, 3.05), ("ordner_blau", "stoff_weiss"))
    aushang(H, at(-14.40, -13.0, 1.65, -HALF), 1.4, 1.0, 37)
    # Büro: Akten, Notizen, Jacken über den Lehnen
    for k, (x, e) in enumerate((x, e) for x in (9.6, 12.8, 15.9) for e in (-1, 1)):
        T = at(x + e * .42, -14.9, 0, e * HALF)
        aktenstapel(H, T @ at(-.62, .22, .741, .2), 4 + k % 4, k), notizen(H, T @ at(.34, -.16, .7415, .3 * (-1) ** k))
        if k % 2 == 0:
            flasche(H, T @ at(.66, .25, .741)), aktenstapel(H, T @ at(.95, -.05, 0, .3), 10, k + 1)
        if k in (0, 3, 4):
            person(H, ("pol_b", "", "", "m_pulli", "pol_c")[k], "sitzen", x + e * 1.08, -14.9, -90 * e)
    person(H, "f_kostuem", "handy", 11.3, -12.2, 20), aushang(H, at(18.0, -16.3, 1.65, -HALF), 1.4, 1.0, 39), garderobe(H, at(7.28, -14.9, 1.72, HALF), 5, (1, 2, 4))
    H.ding("cardboard_box_01", 17.3, -11.5, 0, 80), H.ding("cardboard_box_01", 17.25, -11.55, .32, 60), verlaengerung(H, [(12.8, -15.8), (12.6, -16.6), (12.0, -17.3), (11.2, YS + T_ + .05)])
    # Leitung
    person(H, "f_kostuem", "sitzen", 23.68, -14.1, 270), person(H, "m_anzug", "sitzen", 21.9, -14.65, 90), aktenstapel(H, at(22.5, -15.3, .741, .3), 6, 2), aktenkoffer(H, at(21.35, -15.55, 0, 1.2)), notizen(H, at(22.4, -14.2, .7415, 1.4))
    H.ding("standing_picture_frame_01", 22.9, -13.75, .741, 250, solid=False), H.ding("anthurium_botany_01", 23.6, F1 - .22, .82, 0, solid=False)
    # Hinten: Vernehmung, Beobachtung, Gewahrsam, Aufenthalt, Umkleide, Ausgabe, Spuren
    person(H, "m_shirt", "sitzen", -5.95, -4.35, 0), person(H, "pol_a", "sitzen", -6.35, -6.05, 180), person(H, "f_kostuem", "sitzen", -5.45, -6.05, 180), person(H, "pol_c", "umschauen", -9.75, -6.2, 90)
    aktenstapel(H, at(-6.5, -5.3, .75, math.pi), 5, 3), person(H, "pol_b", "handy", -15.6, -7.4, 200)
    person(H, "pol_a", "sitzen", -1.4, -4.18, 0), person(H, "pol_c", "sitzen", -2.12, -5.62, 180), person(H, "pol_b", "reden", 2.45, -5.6, 280)
    aushang(H, at(-1.15, F2 + .16, 1.65, math.pi), .9, .8, 41), H.ding("strawberry_chocolate_cake", -1.75, -5.05, .745, 0, solid=False), H.ding("croissant", -.75, -4.75, .745, 40, solid=False), flasche(H, at(-1.1, -4.7, .745))
    b.rbox((2.1, -5.27, .003), (.04, 5.8, .006), "messing", .002, 1), wimpel(H, (-3.3, -2.42, 3.05), (3.4, -2.42, 3.05), ("ordner_blau", "stoff_gold", "stoff_weiss"))
    rucksack(H, 5.0, -5.2, .465, .4, "stoff_blau"), person(H, "pol_a", "sitzen", 6.2, -5.2, 0)
    person(H, "pol_c", "stehen", 15.8, -5.1, 0), person(H, "pol_b", "reden", 15.85, -6.8, 180)
    person(H, "kl_c", "sitzen", 20.6, -3.61, 180, z=.17), aktenstapel(H, at(20.0, -2.75, .91, .2), 5, 1), aushang(H, at(18.16, -6.0, 1.7, HALF), 1.2, .9, 43)


# ---- Außen -------------------------------------------------------------------------------------------------------------------
def aussen(H):
    b = H.z("bau_boden")
    F = lambda x0, y0, x1, y1, m, z=0.0: flaeche(H, x0, y0, x1, y1, z, m)
    F(-25.2, -25, 36, YS, "platz_platten"), F(-34.2, -25, -25.2, 23.2, "hof_asphalt"), F(-25.2, YN, 25.2, 23.2, "hof_asphalt")
    F(25.2, YS, 34, -4, "rasen_flaeche"), F(25.2, -4, 34.2, 23.2, "hof_asphalt")
    F(-36, 23.2, 36, 25, "platz_platten"), F(-36, -25, -34.2, 23.2, "platz_platten"), F(34, YS, 36, 23.2, "platz_platten")
    rand(H, 36, 25, [(-34.0, -25.4)])
    H.wand(-36, -25, -.5, 36, 25, 0)
    merke(H, "rasen", r=[25.4, YS + .1, 33.8, -4.2])
    # Vorplatz
    for a, c in ((-24, -15.2), (-13.6, -8.4), (10.4, 15.6), (17.2, 24)):
        beet_modern(H, a, -21.2, c, -19.6, art=("lorbeer", "buchskugel"), s=.8, seed=int(a + 40))
    for x in np.arange(-6.75, 7, 1.5):
        polleraussen(H, float(x), -24.4)
    for i, x in enumerate((13.0, 15.2, 17.4)):
        fahnenmast(H, x, -23.6, i)
    for x in (-19.6, -11.0):
        sitzbank(H, at(x, -22.6, 0, math.pi))
    fahrradbuegel(H, 20.4, -22.8, 5)
    for x in (-23.5, 11.3, 24.4):
        mastleuchte(H, x, -24.2, math.pi, 5.0)
    schild_besucher(H, -9.0, -24.3)
    fahrzeug(H, "polizei", -29.4, -17.4, 0, blaulicht=True)
    band = lambda x0, y0, x1, y1, m, z=.004: H.z("bau_mark").flat([(x, y, z) for x, y in rechteck(x0, y0, x1, y1)], m, n=(0, 0, 1))
    for x in np.arange(-22.0, 34.0, 7.2):                        # Pflasterbänder, dunkler Granitläufer zum Eingang
        band(x - .15, -24.6, x + .15, YS - .1, "platz_band")
    band(-25.0, -22.0, 34.0, -21.7, "platz_band", .0055), band(-3.4, -24.6, 3.4, YS - .05, "platz_band", .007)
    for e in (-1, 1):
        band(e * 3.4 - .06, -24.6, e * 3.4 + .06, YS - .05, "messing", .008)
    for i, (x, f, k) in enumerate(((20.4, "rad_blau", 1), (22.2, "rad_weiss", 0), (23.1, "rad_orange", 0))):
        fahrrad(H, x + .20, -22.8, math.pi * (i % 2), f, bool(k))
    for x in (-7.6, 7.6):
        for y in (-22.8, -19.2):
            blumenkuebel(H, x, y, .5)
    person(H, "pol_a", "reden", -27.6, -17.8, 100), person(H, "pol_b", "zuhoeren", -26.6, -17.9, 280), person(H, "f_alt", "sitzen", -19.9, -22.55, 0, z=-.02), person(H, "m_blau", "handy", 9.3, -20.6, 30)
    geher(H, "f_sport", [[-24.6, -23.4], [-4.0, -23.2], [16.0, -22.2], [33.0, -23.6]], 2), geher(H, "pol_c", [[2.0, -18.8], [1.4, -23.4], [-9.0, -23.0]])
    # Einfahrt mit Schiebetor
    streifen(H, -34.0, -23.4, -25.5, -23.1)
    text(H.z("bau_mark"), "NUR EINSATZFAHRZEUGE", FETT, .62, "farbe_weiss", at(-29.7, -22.2, .012, 0, -HALF), 0, space=.04)
    hoftor(H, -29.7, -12.0, 8.6)
    # Zaun um den Hof
    pfostenzaun(H, (-34, -12), (-34, 23)), pfostenzaun(H, (-34, 23), (34, 23)), pfostenzaun(H, (34, 23), (34, -4)), pfostenzaun(H, (34, -4), (25.3, -4))
    # Stellplätze und Carport an der Nordseite
    stellplaetze(H, -22.2, 17.2, 8, zeichen=None)
    carport(H, -22.2, 16.6, 5 * 2.6, 6.4)
    for i, x in enumerate((0, 1, 3, 4)):
        fahrzeug(H, "polizei", -22.2 + (x + .5) * 2.6, 20.0, 0 if i != 2 else 180, nr=11 + i * 3)
    stellplaetze(H, 4.0, 17.2, 9)
    for i, (k, c) in enumerate(((0, "zivil_grau"), (2, "zivil_schwarz"), (5, "zivil_blau"), (8, "zivil_weiss"))):
        fahrzeug(H, c, 4.0 + (k + .5) * 2.6, 20.0, 180 if i % 2 else 0)
    fahrzeug(H, "polizei_bus", -17.2, -.5, 90, nr=41)
    fahrzeug(H, "polizei", -6.4, -.7, 90, nr=17)
    for x, y, r in ((-23.4, 15.4, HALF), (0, 17.4, math.pi), (28.8, 22.4, 0), (33.2, 2.0, -HALF)):
        mastleuchte(H, x, y, r, 6.5)
    # Fahrwege im Hof: Pfeile und gesperrter Streifen vor der Hoftür
    m = H.z("bau_mark")
    for x, y, r in ((-29.6, 4.0, math.pi), (-29.6, 12.0, math.pi), (-6.0, 9.5, HALF), (12.0, 9.5, HALF)):
        m.add(Netz().flat([(a, c, .012) for a, c in ((-.10, .9), (.10, .9), (.10, -.3), (.38, -.3), (0, -1.2), (-.38, -.3), (-.10, -.3))], "farbe_weiss", n=(0, 0, 1)), at(x, y, 0, r))
    for k in range(5):
        x = -12.9 + k * .5
        m.flat([(x, YN + .15, .012), (x + .14, YN + .15, .012), (x + .64, YN + 1.7, .012), (x + .50, YN + 1.7, .012)], "farbe_gelb", n=(0, 0, 1))
    # Containerplatz und Technik
    for i, m in enumerate(("tonne_blau", "tonne_gruen", "tonne_schwarz")):
        H.viel("muellcontainer_" + m, lambda m=m: container(m), at(20.6 + i * 1.6, YN + .75, 0, math.pi))
        H.wand(20.6 + i * 1.6 - .7, YN + .2, 0, 20.6 + i * 1.6 + .7, YN + 1.3, 1.3)
    for x in (-24.2, -2.2, 14.0):
        lampe_aussenwand(H, at(x, YN, 3.0, math.pi))
    lampe_aussenwand(H, at(-11.71, YN, 2.65, math.pi))
    for x, y, r in ((-24.9, YN, math.pi), (24.6, YN, math.pi), (-XA, -16.5, -HALF), (XA, -16.5, HALF), (-10.2, YS, 0), (10.0, YS, 0)):
        kamera(H, at(x, y, 3.65, r))
    pflanze(H, "ahorn_strasse_a", 30.5, -13.0, 0, 1.0), pflanze(H, "linde_strasse_a", 32.6, -7.4, 0, .9)
    for i in range(5):
        pflanze(H, ("hartriegel", "hasel")[i % 2], 27.0 + i * 1.9, -5.0 - (i % 2) * .5, 0, .8)


def fahnenmast(H, x, y, i):
    b = H.z("bau_fahnen")
    b.revolve([(.0005, 0), (.16, 0), (.16, .03), (.07, .05), (.06, .06), (.030, 7.9), (.045, 7.93), (.045, 7.99), (.0005, 8.03)], "stahl_gebuerstet", 20, "z", (x, y, 0))
    H.wand(x - .08, y - .08, 0, x + .08, y + .08, 8)
    n, m = 25, 13
    G = np.array([[(x + .06 + k / (n - 1) * 1.9, y + .16 * math.sin(k * .62 + i * 2 + j * .12) * (k / (n - 1)) ** .8, 7.75 - j / (m - 1) * 1.25 - .10 * (k / (n - 1)) ** 2) for j in range(m)] for k in range(n)])
    farben = (["stoff_weiss"], ["stoff_blau", "stoff_weiss", "stoff_blau"], ["stoff_blau", "stoff_weiss", "stoff_rot"])[i] if i else ["stoff_blau", "stoff_gold", "stoff_blau"]
    k = (m - 1) // len(farben) if i != 2 else None
    for f in (0, 1):
        for a, c in enumerate(farben):
            if i == 2:                                           # senkrechte Bahnen
                g = G[a * 8:a * 8 + 9]
            else:
                g = G[:, a * k:a * k + k + 1]
            b.grid(g + (np.array([0, .003, 0]) if f else 0), c, flip=bool(f))


def sitzbank(H, T):
    def netz():
        q = Netz()
        for k in range(5):
            q.rbox((0, -.20 + k * .10, .45), (1.8, .085, .04), "bank_holz", .008, 2)
        for k in range(3):
            q.add(Netz().rbox((0, 0, k * .11), (1.8, .035, .09), "bank_holz", .008, 2), at(0, .27, .58, 0, -.18))
        for e in (-.7, .7):
            q.rbox((e, 0, .21), (.06, .46, .42), "alu_anthrazit", .008, 1)
            q.add(Netz().rbox((0, 0, .16), (.05, .03, .42), "alu_anthrazit", .006, 1), at(e, .30, .50, 0, -.18))
        return q
    H.viel("bau_sitzbank", netz, T)
    wand_T(H, T, -.9, -.25, 0, .9, .27, .47), wand_T(H, T, -.9, .24, .47, .9, .40, .9)
    for e in (-.5, .5):
        sitz(H, T, e, 0, .47)


def fahrradbuegel(H, x, y, n):
    for i in range(n):
        H.viel("fahrradbuegel", lambda: Netz().tube([(0, -.38, 0), (0, -.38, .70), (0, -.34, .80), (0, -.24, .84), (0, .24, .84), (0, .34, .80), (0, .38, .70), (0, .38, 0)], .024, "stahl_gebuerstet", 12), at(x + i * .9, y, 0))
        H.wand(x + i * .9 - .03, y - .40, 0, x + i * .9 + .03, y + .40, .85)


def schild_besucher(H, x, y):
    b = H.z("bau_schild")
    b.rbox((x, y, 1.05), (1.5, .14, 2.1), "platte_nacht", .012, 1)
    H.wand(x - .75, y - .07, 0, x + .75, y + .07, 2.1)
    T = at(x, y - .0715, 0)
    emblem(b, T @ at(-.45, .0, 1.72), .38)
    text(b, "POLIZEI", FETT, .20, "schrift_weiss", T @ at(-.16, 0, 1.655), 0, "l", .008)
    for i, (t, p) in enumerate((("Wache", "Tag und Nacht geöffnet"), ("Anzeigen, Fundsachen", "8 bis 20 Uhr"), ("Kripo", "nur mit Termin"), ("Notruf", "112"))):
        text(b, t, HALB, .075, "schrift_weiss", T @ at(-.62, 0, 1.28 - i * .27), 0, "l"), text(b, p, NORMAL, .055, "schrift_hellgrau", T @ at(-.62, 0, 1.19 - i * .27), 0, "l")
    b.rbox((x, y - .072, 1.46), (1.24, .004, .008), "leuchtblau", .001, 1)


def hoftor(H, x, y, w, txt="POLIZEI", mat="schild_nacht"):
    """Zweiflügeliges Hoftor, fährt von selbst nach innen auf."""
    b = H.z("bau_zauntor")
    L = w / 2 - .14
    for e in (-1, 1):
        b.rbox((x + e * (w / 2 - .02), y, 1.2), (.18, .18, 2.4), "zaun_anthrazit", .01, 1)
        H.wand(x + e * (w / 2 - .02) - .09, y - .09, 0, x + e * (w / 2 - .02) + .09, y + .09, 2.4)
        q = Netz()
        for z in (.14, 1.95):
            q.rbox((-e * L / 2, 0, z), (L, .06, .09), "zaun_anthrazit", .008, 1)
        for k in (.03, L - .03):
            q.rbox((-e * k, 0, 1.045), (.06, .06, 1.9), "zaun_anthrazit", .008, 1)
        n = round((L - .06) / .11)
        for k in range(1, n):
            q.rbox((-e * (.03 + k * (L - .06) / n), 0, 1.045), (.025, .025, 1.75), "zaun_anthrazit", .003, 1)
        q.rbox((-e * L / 2, -.035, 1.2), (1.9, .01, .5), mat, .004, 1)
        text(q, txt, FETT, .30 if len(txt) < 9 else .24, "schrift_weiss", at(-e * L / 2, -.042, 1.10), 0, space=.02)
        for z in (.3, 1.8):
            q.revolve([(.0005, -.08), (.03, -.08), (.03, .08), (.0005, .08)], "gestell_schwarz", 12, "z", (e * .02, 0, z))
        H.teil("hoftor_" + ("w" if e < 0 else "o"), q, at(x + e * (w / 2 - .13), y, 0), art="auto", grad=-e * 88, gruppe="tor_0", mitte=[x, y, 0], weit=9.0, zeit=2.6)


def carport(H, x0, y0, w, d):
    b = H.z("bau_carport")
    for i in range(0, 6, 1):
        x = x0 + i * w / 5
        if i in (0, 1, 2, 3, 4, 5):
            b.rbox((x, y0 + d - .25, 1.35), (.16, .16, 2.7), "alu_anthrazit", .01, 1), H.wand(x - .08, y0 + d - .33, 0, x + .08, y0 + d - .17, 2.7)
            balken(b, (x, y0 + d, 2.78), (x, y0, 3.02), .12, .22, "alu_anthrazit", form="I", t=.014)
    T = at(x0 + w / 2, y0 + d / 2, 3.03, 0, -math.atan2(.24, d))
    b.add(Netz().rbox((0, 0, .02), (w + .5, d + .3, .05), "trapezblech", .008, 1), T)
    n, m = 7, 3
    for i in range(n):
        for j in range(m):
            H.viel("bau_solar", lambda: Netz().rbox((0, 0, .02), (1.76, 1.72, .04), "alu_hell", .004, 1).rbox((0, 0, .041), (1.70, 1.66, .003), "solarzelle", .001, 1), T @ at(-w / 2 + (i + .5) * w / n, -d / 2 + (j + .5) * d / m, .08))
    for i in range(3):
        b.add(Netz().rbox((0, 0, -.03), (1.2, .10, .05), "led_feld", .01, 1), T @ at(-w / 3 + i * w / 3, 0, -.02))
        H.lampe(x0 + w / 2 - w / 3 + i * w / 3, y0 + d / 2, 2.85, 1.2, 6.0, art="aussen")


def container(m):
    q = Netz()
    q.loft([[(x, y, z) for x, y in rrect(-.62 * k, -.45 * k, .62 * k, .45 * k, .06, 3)] for k, z in ((.86, .20), (1, 1.05), (1.04, 1.06), (1.04, 1.12))], m)
    q.loft([[(x, y * (1 - .1 * i), z) for x, y in rrect(-.64, -.48, .64, .46, .06, 3)] for i, z in ((0, 1.12), (0, 1.16), (1, 1.24), (3, 1.27))], m)
    for e in (-.45, .45):
        for f in (-.28, .28):
            q.revolve([(.0005, -.025), (.09, -.022), (.10, 0), (.09, .022), (.0005, .025)], "gummi", 16, "x", (e, f, .10)).rbox((e, f, .18), (.07, .07, .06), "stahl_gebuerstet", .005, 1)
    q.tube([(-.5, -.50, 1.0), (-.5, -.56, 1.0), (.5, -.56, 1.0), (.5, -.50, 1.0)], .015, m, 8)
    q.rbox((0, -.455, .70), (.30, .01, .22), "papier", .003, 1)
    return q


def lampe_aussenwand(H, T):
    H.viel("wandleuchte_aussen", lambda: Netz().rbox((0, -.06, 0), (.34, .12, .10), "alu_anthrazit", .01, 2).rbox((0, -.06, -.052), (.28, .08, .006), "leuchte_aussen", .002, 1), T)
    p = np.asarray(T) @ np.array([0, -.35, -.15, 1])
    H.lampe(*p[:3], 1.8, 7.0, art="aussen")


def kamera(H, T):
    H.viel("kamera_aussen", lambda: Netz().rbox((0, -.02, 0), (.10, .04, .10), "lack_weiss_matt", .008, 1).tube([(0, -.04, 0), (0, -.16, .0)], .015, "lack_weiss_matt", 8).add(Netz().rbox((0, 0, 0), (.09, .26, .09), "lack_weiss_matt", .012, 2).revolve([(.0005, -.135), (.030, -.135), (.034, -.125)], "geraet_schwarz", 16, "y"), at(0, -.24, -.05, .5, .35)), T)


if __name__ == "__main__":
    H = Bau("polizei")
    huelle(H)
    raeume(H, *waende(H))
    aussen(H), lebendig(H)
    H.fertig(sys.argv[1], "polizei")
