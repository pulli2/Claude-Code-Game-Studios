"""Feuerwache Sunrock City. Grundstück 72 x 50 m, Ursprung in der Mitte, Straße bei y = -25. Aufruf: python feuerwehr.py <ausgabeordner>

Fahrzeughalle mit fünf Toren, Werkstatt, Einsatzkleidung und Rutschstange; Kopfbau mit Wachraum, Foyer, Schulungsraum, Umkleide, WC,
Treppenhaus und Küche; begehbarer Schlauchturm, Hof mit Übungshaus.
"""
from polizei import antennenmast, container, fahnenmast, fahrradbuegel, hoftor, kamera, klimageraet, konsole, lampe_aussenwand, sitzbank, zwei
from blauraeume import *  # noqa: F401,F403
from leben import *  # noqa: F401,F403
from loeschfahrzeuge import axt, helm_f, kanister, kiste, leiter, pressluft, pylone, schlauchrolle, spreizer, strahlrohr

W = .36
HA, HB, YS, YN = -26.0, 2.0, -9.0, 11.0                         # Halle: West, Ost, Süd, Nord
HD, HI = 7.2, 6.5                                               # Dachkante, lichte Höhe der Halle
KB, DACH = 24.0, 11.2                                           # Kopfbau: Ostseite, Dachkante
XI, YI0, YI1, HR = KB - W, YS + W, YN - W, 3.3
F1, F2 = -.20, 1.90                                             # Flurwände, je 16 cm
OG = [4.2, 7.7]
FELD = [4.0 + 3.6 * i for i in range(6)]
TORE = [-22.9 + 5.4 * i for i in range(5)]
TW, TH = 4.3, 4.7


def huelle(H):
    Z = Zimmer()
    b = H.z("bau_fassade")
    # Halle
    s = lambda x: x - HA
    mauer(H, "bau_wand", (HA, YS), (HB, YS), -.3, HD, W, "klinker_wache", "wand_halle", [loch(s(x), TW, 0, TH, offen=True, laibung="alu_anthrazit") for x in TORE])
    n = lambda x: HB - x
    hoch = [(n(x), 4.4, 4.3, 1.5, 3, None) for x in TORE[:4]]
    fassade(H, Z, (HB, YN), (HA, YN), -.3, HD, W, "klinker_wache", "wand_halle", hoch, [loch(n(-.2), 1.1, 0, 2.2, offen=True), loch(n(-24.4), 1.1, 0, 2.2, offen=True)])
    fassade(H, Z, (HA, YN), (HA, YS), -.3, HD, W, "klinker_wache", "wand_halle", [(YN - y, 4.4, 4.3, 1.5, 3, None) for y in (7.0, 1.0, -5.0)])
    # Wand zwischen Halle und Kopfbau
    q = lambda y: YN - y
    mauer(H, "bau_innen", (HB, YN), (HB, YS), -.3, HD, W, "wand_halle", "wand_warm", [loch(q(.85), 1.3, 0, 2.2, offen=True), loch(q(6.2), 1.1, 0, 2.2, offen=True), loch(q(-4.6), 3.0, 1.0, 1.3), loch(q(3.6), 1.1, 4.2, 2.2)],
          innen=[(0, q(2.0), "wand_warm"), (q(2.0), q(-.3), "wand_warm"), (q(-.3), q(YS), "wand_dunkelgrau")], enden=(False, False))
    mauer(H, "bau_wand", (HB, YN), (HB, YS), HD, DACH, W, "fassade_hell", "fassade_hell", [], koll=False)
    H.wand(HB, YS, HD, HB + W, YN, DACH)
    # Kopfbau
    k = lambda x: x - HB
    oben = lambda felder, sp: [(sp(x), 2.9, z + .85, 2.1, 2, z) for z in OG for x in felder]
    eg = [(k(x), 2.9, .85, 2.35, 2, None) for x in FELD if x != 11.2]
    fassade(H, Z, (HB, YS), (KB, YS), -.3, DACH, W, "fassade_hell", "wand_warm", eg + oben(FELD, k), [loch(k(11.2), 3.5, 0, 3.4, offen=True)], innen=[(0, k(8.98), "wand_dunkelgrau"), (k(8.98), k(KB), "wand_warm")])
    m = lambda x: KB - x
    eg = [(m(x), 2.9, .95, 2.2, 2, None) for x in (18.4, 22.0)] + [(m(x), 2.2, 2.2, .75, 1, None) for x in (4.0, 7.6, 11.2)] + [(m(14.93), 1.6, 2.9, 1.5, 1, None)]
    fassade(H, Z, (KB, YN), (HB, YN), -.3, DACH, W, "fassade_hell", "wand_warm", eg + oben([x for x in FELD if x != 14.8], m) + [(m(14.93), 1.6, 8.55, 2.1, 1, 7.7)], [])
    ost = [2.8, 6.4, 10.0, 13.6, 17.2]
    fassade(H, Z, (KB, YS), (KB, YN), -.3, DACH, W, "fassade_hell", "wand_warm", [(2.8, 2.9, .85, 2.35, 2, None), (6.4, 2.9, .85, 2.35, 2, None), (9.85, 1.5, .3, 2.6, 1, None), (14.6, 2.9, .95, 2.2, 2, None)] + oben(ost, lambda y: y))
    Z.fertig(H)
    # Sockel, Gesims und Fensterbänder
    def band(T, felder, rand0, rand1):
        for z in OG:
            for i in range(len(felder) + 1):
                a = felder[i - 1] + 1.45 if i else rand0
                c = felder[i] - 1.45 if i < len(felder) else rand1
                if c - a > .05:
                    b.add(Netz().rbox(((a + c) / 2, -.012, z + 1.9), (c - a, .024, 2.1), "platte_rot", .004, 1), T)
    band(at(HB, YS, 0), [x - HB for x in FELD], .55, 21.45)
    band(at(KB, YS, 0, HALF), ost, .55, 19.45)
    band(at(KB, YN, 0, math.pi), [KB - x for x in (22.0, 18.4, 11.2, 7.6, 4.0)][:2], .55, 6.9), band(at(KB, YN, 0, math.pi) , [KB - x for x in (11.2, 7.6, 4.0)], 10.6, 21.45)
    for T, L, cut in ((at(HB, YS, 0), 22, [(7.45, 10.95)]), (at(KB, YS, 0, HALF), 20, []), (at(KB, YN, 0, math.pi), 22, [])):
        a = 0
        for u, v in cut + [(L, L)]:
            b.add(Netz().rbox(((a + u) / 2, -.02, .20), (u - a, .06, .80), "platte_dunkel", .01, 1), T)
            a = v
        b.add(Netz().rbox((L / 2, -.03, 4.0), (L + .06, .08, .16), "alu_anthrazit", .01, 1), T)
    attika(H, HA, YS, HB, YN, HD, ma="klinker_wache"), attika(H, HB, YS, KB, YN, DACH, ma="fassade_hell")
    # Torrahmen, Nummern, Leuchtschrift
    for i, x in enumerate(TORE):
        T = at(x, YS, 0)
        extrude(b, [(-TW / 2 - .16, 0), (-TW / 2, 0), (-TW / 2, TH), (TW / 2, TH), (TW / 2, 0), (TW / 2 + .16, 0), (TW / 2 + .16, TH + .16), (-TW / 2 - .16, TH + .16)], -.02, .07, "alu_anthrazit", T, .01)
        b.add(Netz().rbox((0, -.05, TH + .52), (.62, .08, .56), "schild_rot", .012, 1), T)
        text(b, str(i + 1), FETT, .44, "schrift_weiss", T @ at(0, -.092, TH + .37), .004)
        tor(H, i, T, auf=i in (2, 3))
        for e in (-1, 1):
            zylinder(b, (x + e * (TW / 2 + .34), YS - .42, 0), (x + e * (TW / 2 + .34), YS - .42, .95), .075, "handlauf_gelb", 20, .01)
            b.revolve([(.0765, .35), (.0765, .55)], "gestell_schwarz", 20, "z", (x + e * (TW / 2 + .34), YS - .42, 0))
            H.wand(x + e * (TW / 2 + .34) - .08, YS - .5, 0, x + e * (TW / 2 + .34) + .08, YS - .34, .95)
        H.lampe(x, YS - .9, 5.2, 2.2, 9.0, art="aussen")
        b.add(Netz().rbox((0, -.22, TH + .95), (1.5, .30, .07), "alu_anthrazit", .01, 1).rbox((0, -.24, TH + .91), (1.4, .18, .012), "leuchte_aussen", .002, 1), T)
    leuchtbuchstaben(H, "FEUERWACHE", at(-12.0, YS - .03, HD + .06), .84, "leuchtrot_hell", .12, space=.10)
    # Eingang
    glasfront(H, at(11.2, YS + .16, 0), 3.5, 3.4, 4, (2.5,), tuer=(0, 1.76, 2.5))
    automatiktuer(H, 0, at(11.2, YS + .20, 0), 1.72, 2.32)
    b.rbox((11.2, YS - 1.1, 3.62), (4.6, 2.3, .22), "platte_rot", .02, 1)
    lamellendecke(b, 9.0, YS - 2.15, 13.4, YS - .05, 3.51)
    for x in (10.2, 12.2):
        b.revolve([(.0005, 0), (.06, 0), (.07, .012)], "leucht_linie", 20, "z", (x, YS - 1.1, 3.455))
    H.lampe(11.2, YS - 1.1, 3.45, 1.6, 5.0, art="aussen")
    leuchtbuchstaben(H, "FEUERWEHR", at(18.6, YS - .06, 3.52), .42, "leuchtweiss_hell", .07, space=.05)
    # Dachtechnik
    for x in (-21, -14, -7):
        klimageraet(H, at(x, 6.5, HD + .08))
    for i in range(6):
        for j in range(3):
            H.viel("bau_solar", lambda: Netz().rbox((0, 0, .02), (1.76, 1.72, .04), "alu_hell", .004, 1).rbox((0, 0, .041), (1.70, 1.66, .003), "solarzelle", .001, 1), at(-22 + i * 3.4, -5.5 + j * 2.6, HD + .45, 0, .26))
            H.viel("bau_solarbock", lambda: Netz().rbox((-.6, -.7, .10), (.04, .04, .22), "gestell_grau", .004, 1).rbox((.6, -.7, .10), (.04, .04, .22), "gestell_grau", .004, 1).rbox((-.6, .7, .28), (.04, .04, .58), "gestell_grau", .004, 1).rbox((.6, .7, .28), (.04, .04, .58), "gestell_grau", .004, 1), at(-22 + i * 3.4, -5.5 + j * 2.6, HD + .08))
    klimageraet(H, at(8, 3, DACH + .08)), klimageraet(H, at(17, 4, DACH + .08))
    antennenmast(H, 21.0, 7.5, DACH + .08, 7.5)
    d = H.z("bau_dachtechnik")                                   # Sirene
    d.tube([(5.0, -5.5, DACH), (5.0, -5.5, DACH + 2.4)], .06, "stahl_gebuerstet", 12)
    for k in range(4):
        d.add(Netz().revolve([(.05, 0), (.09, .12), (.20, .30), (.30, .36), (.29, .365), (.0005, .10)], "lack_weiss_matt", 24, "x"), at(5.0, -5.5, DACH + 1.9 + .42 * (k // 2), HALF * k + (.78 if k > 1 else 0)))


def tor(H, i, T, auf):
    """Sektionaltor aus fünf verglasten Feldern; offen liegt es unter der Hallendecke."""
    n, h = 5, TH / 5
    def feld():
        q = Netz()
        w = TW - .06
        g = 4
        holes = [rechteck(-w / 2 + .10 + k * (w - .12) / g, .14, -w / 2 + .10 + (k + 1) * (w - .12) / g - .08, h - .14) for k in range(g)]
        extrude(q, rechteck(-w / 2, .004, w / 2, h - .004), -.02, .025, "tor_rot", None, .006, holes=holes)
        for a in holes:
            q.flat([(x, .0, z) for x, z in a], "glas_klar", n=(0, -1, 0))
        return q
    def unten():
        q = Netz()
        w = TW - .06
        extrude(q, rechteck(-w / 2, .03, w / 2, h - .004), -.02, .025, "tor_rot", None, .006)
        for k in range(3):
            q.rbox((0, -.028, .22 + k * .22), (w - .1, .012, .05), "tor_rot", .004, 1)
        return q.rbox((0, 0, .02), (w, .05, .04), "gummi", .008, 1)
    T = np.asarray(T) @ at(0, .26, 0)
    b = H.z("halle_tore")
    for e in (-1, 1):                                            # Laufschienen
        b.add(Netz().rbox((e * (TW / 2 + .03), .10, TH / 2 + .1), (.05, .10, TH + .2), "stahl_gebuerstet", .004, 1).tube([(e * (TW / 2 + .03), .10, TH + .15), (e * (TW / 2 + .03), .22, TH + .42), (e * (TW / 2 + .03), .5, TH + .52), (e * (TW / 2 + .03), 5.0, TH + .56)], .025, "stahl_gebuerstet", 8), T)
        for y in (2.2, 4.8):
            b.add(Netz().rbox((e * (TW / 2 + .03), y, (TH + .55 + HI) / 2), (.03, .03, HI - TH - .55), "stahl_gebuerstet", .003, 1), T)
    b.add(Netz().tube([(-TW / 2 - .1, .16, TH + .75), (TW / 2 + .1, .16, TH + .75)], .06, "stahl_gebuerstet", 14), T)
    for k in range(n):
        M = T @ at(0, .08, k * h) if not auf else T @ at(0, 4.95 - k * h, TH + .50 - .0 * k, 0, 0) @ at(0, 0, 0, 0, HALF)
        H.viel("halle_torfeld" if k else "halle_torfeld_u", feld if k else unten, M)
    if not auf:
        wand_T(H, T, -TW / 2, 0, 0, TW / 2, .15, TH)


# ---- Halle ----------------------------------------------------------------------------------------------------------------------
def fahrzeughalle(H):
    x0, x1, y0, y1 = HA + W, HB, YI0, YI1
    zimmerflaeche(H, x0, y0, x1, y1, HI, "hallenboden", "trapezblech", licht=[], sockel=None)
    H.extra["raeume"][-1][-1:] = [.42, [-7.0, 6.0, 2.4]]     # Spiegelungen von einem freien Punkt aus aufnehmen, nicht aus einem Fahrzeug heraus
    H.z("bau_innen").flat([(x, y, .0) for x, y in rechteck(HA, YS, HB, YS + W)], "hallenboden", n=(0, 0, 1))
    b = H.z("halle")
    grenzen = [HA + W + .12] + [(a + c) / 2 for a, c in zip(TORE, TORE[1:])] + [HB - .12]
    for x in grenzen:                                            # Stahlrahmen
        balken(b, (x, y0, HI - .30), (x, y1, HI - .30), .22, .55, "tor_rot", form="I", t=.02)
        for y in (y0 + .12, y1 - .12):
            balken(b, (x, y, 0), (x, y, HI - .55), .20, .22, "tor_rot", up=(0, 1, 0), form="I", t=.016)
            H.wand(x - .1, y - .12, 0, x + .1, y + .12, HI)
        if x not in (grenzen[0], grenzen[-1]):
            b.flat([(x - .06, y0 + .6, .004), (x + .06, y0 + .6, .004), (x + .06, 3.6, .004), (x - .06, 3.6, .004)], "leitlinie_gelb", n=(0, 0, 1))
    for y in (-4.5, 1.0, 6.5):
        balken(b, (x0, y, HI - .08), (x1, y, HI - .08), .10, .14, "tor_rot", form="I", t=.012)
    for i, x in enumerate(TORE):
        for y in (-5.8, -1.0, 3.6, 8.0):                         # Lichtbänder
            H.viel("halle_leuchte", lambda: Netz().rbox((0, 0, .05), (.18, 2.4, .08), "lack_weiss_matt", .02, 2).rbox((0, 0, .004), (.14, 2.3, .015), "led_feld", .005, 1), at(x + (1.9 if y < 3.6 else 0), y, HI - .75))
            b.tube([(x + (1.9 if y < 3.6 else 0), y - .9, HI - .68), (x + (1.9 if y < 3.6 else 0), y - .9, HI)], .004, "stahl_gebuerstet", 5, False), b.tube([(x + (1.9 if y < 3.6 else 0), y + .9, HI - .68), (x + (1.9 if y < 3.6 else 0), y + .9, HI)], .004, "stahl_gebuerstet", 5, False)
        for y in (-4.6, 5.6):
            H.lampe(x + (1.9 if y < 0 else 0), y, HI - .85, 2.3 if (i % 2 == 0) == (y < 0) else 1.75, 11.0)
        b.rbox((x, -2.0, -.002), (.24, 10.5, .012), "stahl_gebuerstet", .003, 1)   # Bodenrinne
        for k in range(105):
            b.flat([(x - .09, -7.22 + k * .1, .0052), (x + .09, -7.22 + k * .1, .0052), (x + .09, -7.18 + k * .1, .0052), (x - .09, -7.18 + k * .1, .0052)], "gestell_schwarz", n=(0, 0, 1))
        absaugung(b, x - 1.55, i in (0, 1, 2))
        text(b, str(i + 1), FETT, 1.1, "leitlinie_gelb", at(x + 1.75, 2.3, .005, 0, -HALF), 0)
    fahrzeug(H, "dlk", TORE[0], -2.6, 0), fahrzeug(H, "hlf", TORE[1], -3.1, 0), fahrzeug(H, "hlf_offen", TORE[2], -3.1, 0)
    fahrzeug(H, "kommando", TORE[4], -4.8, 0), fahrzeug(H, "hlf", TORE[3], -18.2, 0, blaulicht=True)
    # Einsatzkleidung an der Rückwand
    for k, x in enumerate((-22.3, -18.9, -15.5)):
        kleiderwand(H, at(x, y1, 0), 6, k)
    drehtuer(H, "halle_hof", at(-24.4, YN, 0, 0) @ at(0, -W, 0), 1.1, 2.2, W, "tor_rot", glas=True, text="Hof")
    drehtuer(H, "turm", at(-.2, y1, 0), 1.1, 2.2, W, "tor_rot", schild=["Schlauchturm"], text="Schlauchturm", zu=1.0)
    drehtuer(H, "halle_flur", at(HB, .85, 0, -HALF), 1.3, 2.2, W, "tor_rot", glas=True, schild=["Wache", "Schuhe abtreten"], text="Wache")
    drehtuer(H, "halle_umkleide", at(HB, 6.2, 0, -HALF), 1.1, 2.2, W, "tor_rot", schild=["Umkleide"], text="Umkleide")
    werkstatt(H, y1)
    rutschstange(H)
    # Atemluftflaschen und Kompressor an der Westwand
    T = at(x0, 5.6, 0, HALF)
    stahlregal(H, T @ at(0, -.5, 0), 2.4, 1.9, .5, 3)
    for i in range(7):
        for z in (.14, 1.01):
            H.viel("pressluft", lambda: _n(pressluft), T @ at(-1.0 + i * .33, -.24, z, math.pi * 0))
    q = Netz().rbox((0, -.45, .75), (1.1, .8, 1.4), "tor_rot", .03, 2).rbox((0, -.86, .95), (.9, .02, .6), "gestell_schwarz", .01, 1)
    for i in range(3):
        q.revolve([(.0005, -.02), (.07, -.02), None, (.07, -.02), (.08, 0)], "papier", 20, "y", (-.28 + i * .28, -.875, 1.12))
        q.tube([(-.28 + i * .28, -.88, .85), (-.28 + i * .28, -1.0, .6), (-.28 + i * .28, -.92, .3)], .012, "gummi", 8)
    b.add(q, at(x0, 3.2, 0, HALF)), H.wand(x0, 2.6, 0, x0 + .9, 3.8, 1.45)
    tuerschild(H, at(x0, 3.2, 1.75, HALF), ["Atemluft", "Füllen nur mit Unterweisung"])
    feuerloescher_wand(H, at(HB, -1.0, .55, -HALF) @ at(0, 0, 0)), feuerloescher_wand(H, at(x0, 8.8, .55, HALF))
    fluchtschild(H, at(-24.4, y1, 2.6)), fluchtschild(H, at(HB, .85, 2.6, -HALF))
    wanduhr(H, -8.6, y1 - .004, 3.4, 0, .30)
    tafelbild(H, at(HB, -7.0, 1.65, -HALF), .95, 1.3, "tafel_fw_fahrzeuge", ablage=False)
    monitorwand(H, at(HB - .06, 2.0, 2.75, -HALF), ["mon_fw_einsatz"], 1, 1.3, .73)
    for x, y in ((-9.4, 2.6), (-14.8, 2.9)):
        H.ding("metal_tool_chest", x, y, 0, 200)
    # Gehweg quer durch die Halle, damit niemand hinter ein Fahrzeug gerät
    b.flat([(x0 + 1.2, 4.35, .003), (x1, 4.35, .003), (x1, 5.65, .003), (x0 + 1.2, 5.65, .003)], "deck_gruen", n=(0, 0, 1))
    for y in (4.31, 5.61):
        b.flat([(x0 + 1.2, y, .0045), (x1, y, .0045), (x1, y + .08, .0045), (x0 + 1.2, y + .08, .0045)], "leitlinie_gelb", n=(0, 0, 1))
    person(H, "fw_a", "umschauen", -9.3, 3.7, 20), person(H, "fw_b", "zuhoeren", -8.4, 3.2, 300), person(H, "fw_c", "stehen", -9.6, 9.55, 180), person(H, "fw_a", "handy", -19.5, 7.6, 40)
    geher(H, "fw_b", [[-23.0, 5.0], [-12.0, 5.0], [-3.2, 5.0]])
    for x, y, m in ((-11.6, 3.5, "schlauch_rot"), (-11.1, 3.9, "schlauch_weiss"), (-6.4, 3.4, "schlauch_rot")):
        H.viel(m + "_liegend", lambda m=m: _n(lambda q, T: schlauchrolle(q, T, .20, m)), at(x, y, .05, x, HALF))
    aushang(H, at(HB, -2.55, 1.7, -HALF), 1.0, .8, 17), rucksack(H, -1.2, 9.9, 0, .4, "stoff_rot")
    H.ding("cardboard_box_01", -17.9, 3.4, 0, 25), H.ding("wooden_broom", -23.2, 10.5, 0, 0, solid=False)
    for i in range(3):
        H.viel("pylone", lambda: _n(pylone), at(-4.4 + i * .02, 1.2, i * .05, i * .1))


def _n(f, *a):
    q = Netz()
    f(q, np.eye(4), *a)
    return q


def absaugung(b, x, am):
    """Abgasabsaugung: Schiene unter der Decke, gelber Schlauch bis zum Auspuff."""
    b.rbox((x, 0, HI - .95), (.16, 14, .18), "alu_hell", .01, 1)
    for y in (-6, 0, 6):
        b.rbox((x, y, HI - .45), (.04, .04, .85), "stahl_gebuerstet", .004, 1)
    P = [(x, 3.0, HI - 1.0), (x, 3.05, HI - 1.5), (x + .02, 2.6, 3.0), (x + .05, 1.9, 1.7), (x + .10, 1.5, .75), (x + .22, 1.40, .52)] if am else [(x, 5.6, HI - 1.0), (x, 5.62, HI - 1.6), (x, 5.6, 3.4), (x, 5.6, 2.5)]
    Q = []
    for i in range(len(P) - 1):                                  # weich verschleifen
        p0, p1, p2, p3 = (np.array(P[max(0, min(len(P) - 1, i + d))], float) for d in (-1, 0, 1, 2))
        for t in np.linspace(0, 1, 10, endpoint=False):
            Q.append(tuple(.5 * (2 * p1 + (p2 - p0) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (3 * p1 - p0 - 3 * p2 + p3) * t ** 3)))
    Q.append(P[-1])
    b.tube(Q, [.075 if i % 2 else .068 for i in range(len(Q))], "handlauf_gelb", 14)
    b.tube([Q[-1], tuple(np.array(Q[-1]) + (np.array(Q[-1]) - np.array(Q[-2])) * .9)], .085, "gummi", 16)


def jacke():
    """Einsatzjacke am Haken: Vorderseite nach -y, Haken bei z = 0."""
    q = Netz()
    R = []
    for z, w, d in ((-.03, .07, .05), (-.05, .15, .07), (-.10, .215, .085), (-.20, .235, .095), (-.45, .235, .10), (-.70, .245, .105), (-.86, .25, .11)):
        R.append([(w * math.copysign(abs(math.cos(t)) ** .75, math.cos(t)), -.09 + d * math.sin(t) + .008 * math.sin(5 * t + z * 9), z + .008 * math.cos(3 * t)) for t in np.arange(26) * TAU / 26])
    q.loft(R, "stoff_nacht", False, True)
    for z, h in ((-.38, .05), (-.76, .05)):
        for m, a, c in (("reflex_gelb", 0, 1), ("reflex_silber", .28, .72)):
            G = []
            for u in (a, c):
                zz = z + h * u
                w, d = np.interp(-zz, [.20, .45, .70, .86], [.235, .235, .245, .25]), np.interp(-zz, [.20, .45, .70, .86], [.095, .10, .105, .11])
                k = .004 if m == "reflex_gelb" else .006
                G.append([((w + k) * math.copysign(abs(math.cos(t)) ** .75, math.cos(t)), -.09 + (d + k) * math.sin(t) + .008 * math.sin(5 * t + zz * 9), zz) for t in np.arange(26) * TAU / 26])
            q.loft(G, m, False, False)
    for e in (-1, 1):                                            # Ärmel
        P = [(e * .20, -.09, -.12), (e * .275, -.095, -.26), (e * .295, -.11, -.46), (e * .285, -.13, -.68)]
        q.tube(P, [.070, .068, .060, .052], "stoff_nacht", 14)
        q.tube([(e * .294, -.121, -.55), (e * .291, -.125, -.60)], .0635, "reflex_gelb", 14, False)
        q.rbox((e * .12, -.205, -.62), (.15, .022, .15), "stoff_nacht", .008, 1)
    q.tube([(0, -.02, .03), (0, -.05, .04), (0, -.07, .0), (0, -.075, -.05)], .006, "stahl_gebuerstet", 6)
    q.rbox((0, -.197, -.45), (.022, .012, .72), "gestell_schwarz", .004, 1)
    q.rbox((-.10, -.196, -.25), (.10, .006, .035), "reflex_silber", .001, 1)
    return q


def hosenstiefel():
    """Stiefel mit übergestülpter Einsatzhose, bereit zum Hineinsteigen."""
    q = Netz()
    for e in (-.10, .10):
        R = lambda z, a, c, y: [(e + a * math.cos(t), y + c * math.sin(t), z) for t in np.arange(18) * TAU / 18]
        q.loft([R(0, .052, .15, -.05), R(.03, .054, .152, -.05), R(.035, .050, .145, -.05), R(.08, .050, .13, -.045), R(.12, .050, .085, -.005), R(.16, .052, .070, .02), R(.24, .058, .070, .025)], "gummi", True, False)
        q.loft([R(z, a * (1 + .05 * (i % 2)), a * 1.12 * (1 + .05 * (i % 2)), .02) for i, (z, a) in enumerate(((.17, .075), (.20, .098), (.235, .088), (.265, .104), (.30, .092), (.33, .098), (.345, .085), (.33, .07), (.26, .058)))], "stoff_nacht", False, False)
        q.loft([R(.195, .1005, .112, .02), R(.21, .1005, .112, .02)], "reflex_gelb", False, False)
    return q


def kleiderwand(H, T, n, seed):
    """Offene Spinde mit Jacke, Helm und Stiefeln; T Mitte an der Wand."""
    T = np.asarray(T, float)
    w = .55
    b = H.z("halle")
    q = Netz()
    for i in range(n + 1):
        q.rbox((-n * w / 2 + i * w, -.24, 1.05), (.022, .46, 2.10), "tor_rot", .004, 1)
    q.rbox((0, -.012, 1.05), (n * w, .02, 2.10), "gestell_grau", .003, 1).rbox((0, -.24, 1.78), (n * w, .46, .022), "tor_rot", .004, 1).rbox((0, -.24, 2.10), (n * w + .02, .48, .022), "tor_rot", .004, 1).rbox((0, -.24, .10), (n * w, .46, .022), "gestell_grau", .004, 1)
    namen = ["BRANDT", "ORTIZ", "NAKAMURA", "KELLER", "DIALLO", "HANSEN", "ROSSI", "WEBER", "SILVA", "LINDT", "COHEN", "MEYER", "PARK", "NOVAK", "ALVES", "KRAUS", "OKORO", "BAUER"]
    for i in range(n):
        x = -n * w / 2 + (i + .5) * w
        k = seed * n + i
        q.rbox((x, -.483, 2.02), (.36, .006, .085), "papier", .001, 1)
        text(q, namen[k % 18], FETT, .05, "schrift_dunkel", at(x, -.487, 2.002), 0)
        if k % 7 != 4:
            H.viel("einsatzjacke", jacke, T @ at(x, -.02, 1.66, .06 * math.sin(k * 3)))
            H.viel("hosenstiefel", hosenstiefel, T @ at(x, -.26, .112, .08 * math.sin(k * 5)))
            H.viel("helm_fw" if k % 6 else "helm_fw_rot", lambda k=k: _n(helm_f, "helm_leucht" if k % 6 else "helm_rot"), T @ at(x, -.24, 1.792, .15 * math.sin(k)))
    b.add(q, T)
    wand_T(H, T, -n * w / 2, -.48, 0, n * w / 2, 0, 2.1)


def werkstatt(H, y1):
    b = H.z("halle")
    T = at(-9.2, y1, 0)
    q = Netz().rbox((0, -.38, .90), (4.2, .74, .06), "bank_holz", .008, 2)
    for e in (-2.0, -.7, .7, 2.0):
        q.rbox((e, -.38, .44), (.07, .66, .86), "gestell_grau", .006, 1)
    q.rbox((0, -.38, .22), (4.1, .62, .03), "gestell_grau", .004, 1)
    for k in range(3):
        q.rbox((-1.35, -.745, .74 - k * .17), (1.2, .02, .155), "tor_rot", .004, 1).rbox((-1.35, -.765, .78 - k * .17), (.30, .02, .02), "stahl_gebuerstet", .006, 1)
    q.rbox((-1.35, -.38, .57), (1.24, .68, .54), "gestell_grau", .006, 1)
    q.rbox((0, -.015, 1.62), (4.2, .02, 1.2), "gestell_grau", .003, 1)   # Lochwand
    for i in range(40):
        for j in range(11):
            q.flat([(x, -.0256, z) for x, z in rechteck(-2.05 + i * .105 - .004, 1.08 + j * .105 - .004, -2.05 + i * .105 + .004, 1.08 + j * .105 + .004)], "gestell_schwarz", n=(0, -1, 0))
    for i in range(9):                                           # Maulschlüssel nach Größe
        l = .30 - i * .02
        x = -1.9 + i * .10
        q.rbox((x, -.034, 1.95 - l / 2), (.018 - i * .0008, .008, l), "stahl_gebuerstet", .003, 1)
        for z in (1.95, 1.95 - l):
            q.revolve([(.010, -.005), (.021 - i * .001, -.005), (.021 - i * .001, .005), (.010, .005)], "stahl_gebuerstet", 14, "y", (x, -.034, z))
    axt(q, at(-.6, -.05, 1.15)), axt(q, at(-.25, -.05, 1.15))
    for i in range(4):
        q.rbox((.25 + i * .14, -.05, 1.62), (.03, .03, .16), ("folie_rot", "handlauf_gelb", "ordner_blau", "folie_rot")[i], .010, 2).tube([(.25 + i * .14, -.05, 1.54), (.25 + i * .14, -.05, 1.34)], .005, "stahl_gebuerstet", 8)
    q.rbox((1.45, -.13, 1.50), (1.1, .22, .02), "gestell_grau", .003, 1)
    for i in range(5):
        q.revolve([(.0005, 0), (.035, 0), (.035, .13), (.028, .15), (.012, .16), (.012, .19), (.0005, .19)], ("folie_rot", "handlauf_gelb", "ordner_gruen", "ordner_blau", "gestell_grau")[i], 18, "z", (1.02 + i * .20, -.13, 1.51))
    b.add(q, T)
    wand_T(H, T, -2.1, -.76, 0, 2.1, 0, .93)
    H.ding("bench_vice_01", -10.7, y1 - .52, .93, 0, solid=False)
    H.ding("metal_toolbox", -8.6, y1 - .40, .93, 12, solid=False)
    H.ding("vintage_hand_drill", -9.4, y1 - .42, .93, 60, solid=False)
    H.ding("drill_press_01", -6.4, y1 - .45, 0, 0)
    H.viel("strahlrohr", lambda: _n(strahlrohr), T @ at(.9, -.40, 1.04, .7)), H.viel("strahlrohr", lambda: _n(strahlrohr), T @ at(1.3, -.36, 1.04, .4))
    H.viel("kanister_rot", lambda: _n(kanister, "folie_rot"), T @ at(.35, -.36, .235)), H.viel("kanister_gelb", lambda: _n(kanister, "handlauf_gelb"), T @ at(.62, -.36, .235, .2))
    H.viel("kiste_rot", lambda: _n(kiste, "kiste_rot"), T @ at(1.35, -.38, .235)), H.viel("kiste_grau", lambda: _n(kiste, "kiste_grau"), T @ at(1.35, -.38, .55, .06))
    H.lampe(-9.2, y1 - 1.0, 2.9, 1.2, 4.5)
    b.rbox((-9.2, y1 - .55, 2.95), (3.0, .16, .06), "lack_weiss_matt", .02, 2).rbox((-9.2, y1 - .55, 2.915), (2.9, .10, .012), "led_feld", .003, 1)
    for x in (-10.4, -8.0):
        b.tube([(x, y1 - .55, 2.98), (x, y1, 3.25)], .010, "stahl_gebuerstet", 6)
    # Schlauchregal
    R = at(-3.6, y1, 0)
    s = Netz()
    for e in (-1.5, -.5, .5, 1.5):
        s.rbox((e, -.25, 1.0), (.05, .46, 2.0), "gestell_grau", .005, 1)
    for z in (.18, .70, 1.22, 1.74):
        for y in (-.42, -.08):
            s.rbox((0, y, z), (3.05, .04, .04), "gestell_grau", .004, 1)
    b.add(s, R), wand_T(H, R, -1.53, -.48, 0, 1.53, 0, 2.0)
    for j, z in enumerate((.18, .70, 1.22, 1.74)):
        for i in range(26):
            x = -1.44 + i * .1152
            if min(abs(x - e) for e in (-1.5, -.5, .5, 1.5)) > .05 and (i * 7 + j * 5) % 11 != 0:
                H.viel("schlauch_" + ("w" if (i // 9 + j) % 3 else "r"), lambda i=i, j=j: _n(lambda q, T: schlauchrolle(q, T, .20, "schlauch_weiss" if (i // 9 + j) % 3 else "schlauch_rot")), R @ at(x, -.25, z + .215))
    tuerschild(H, R @ at(0, -.002, 2.35), ["Schläuche B und C", "geprüft im Dezember"])


def rutschstange(H):
    b = H.z("halle")
    x, y = 1.05, 3.6
    b.tube([(x, y, 0), (x, y, HI)], .042, "messing", 24)
    b.revolve([(.0005, .001), (.75, .001), (.75, .12), (.70, .16), (.0005, .16)], "stuhl_schwarz", 40, "z", (x, y, 0))
    H.wand(x - .05, y - .05, 0, x + .05, y + .05, HI), H.wand(x - .55, y - .55, 0, x + .55, y + .55, .16)
    z = 4.2                                                      # Podest am ersten Obergeschoss
    b.flat([(HB - 1.7, y - 1.0, z), (HB, y - 1.0, z), (HB, y + 1.0, z), (HB - 1.7, y + 1.0, z)], "riffelblech", [[(x + .48 * math.cos(t), y + .48 * math.sin(t), z) for t in np.arange(28) * TAU / 28]], n=(0, 0, 1))
    b.flat([(HB - 1.7, y - 1.0, z - .12), (HB, y - 1.0, z - .12), (HB, y + 1.0, z - .12), (HB - 1.7, y + 1.0, z - .12)], "gestell_grau", [[(x + .48 * math.cos(t), y + .48 * math.sin(t), z - .12) for t in np.arange(28) * TAU / 28]], n=(0, 0, -1))
    b.revolve([(.48, z - .12), (.48, z)], "handlauf_gelb", 28, "z", (x, y, 0)), b.revolve([(.485, z), (.485, z - .12)], "handlauf_gelb", 28, "z", (x, y, 0))
    b.rbox((HB - 1.7, y, z - .06), (.03, 2.0, .16), "tor_rot", .004, 1)
    for e in (-1, 1):
        b.rbox((HB - .85, y + e, z - .06), (1.72, .03, .16), "tor_rot", .004, 1)
        balken(b, (HB, y + e * .9, z - 1.2), (HB - 1.5, y + e * .9, z - .14), .06, .08, "tor_rot")
    ecken = [(HB, y - 1), (HB - 1.7, y - 1), (HB - 1.7, y + 1), (HB, y + 1)]
    for zz in (.5, 1.05):
        b.tube([(*p, z + zz) for p in ecken], .018, "handlauf_gelb", 10)
    for p, q in zip(ecken, ecken[1:]):
        for k in range(3):
            b.tube([(p[0] + (q[0] - p[0]) * k / 2, p[1] + (q[1] - p[1]) * k / 2, z), (p[0] + (q[0] - p[0]) * k / 2, p[1] + (q[1] - p[1]) * k / 2, z + 1.05)], .015, "handlauf_gelb", 8)
    T = at(HB, y, z, -HALF)
    b.add(Netz().rbox((0, .20, 1.09), (1.08, .05, 2.18), "tor_rot", .006, 1).rbox((.42, .16, 1.05), (.04, .05, .18), "stahl_gebuerstet", .008, 1), T)
    tuerschild(H, at(HB, 2.75, 1.55, -HALF), ["Rutschstange", "Einer nach dem anderen"])


def schlauchturm(H):
    x0, x1, y0, y1, z1 = -2.4, 2.0, YN, YN + 4.4, 24.0
    Z = lambda p, q, l=(): mauer(H, "bau_wand", p, q, -.3, z1, .30, "klinker_wache", "sichtbeton_hell", l)
    schlitze = lambda: [loch(1.0 + k * 1.2, .55, 19.2, 3.4) for k in range(3)]
    Z((x1, y1), (x0, y1), schlitze()), Z((x0, y1), (x0, y0), schlitze()), Z((x1, y0), (x1, y1), schlitze())
    mauer(H, "bau_wand", (x0, y0), (x1, y0), HD + .5, z1, .30, "klinker_wache", "sichtbeton_hell", [loch(3.4, .55, 19.2, 3.4), loch(1.0, .55, 19.2, 3.4)])
    b = H.z("bau_fassade")
    for T, xs in ((at(x1, y1, 0, math.pi), (1.0, 2.2, 3.4)), (at(x0, y1, 0, -HALF), (1.0, 2.2, 3.4)), (at(x1, y0, 0, HALF), (1.0, 2.2, 3.4)), (at(x0, y0, 0), (1.0, 3.4))):
        for x in xs:
            for k in range(17):
                H.viel("bau_lamelle", lambda: Netz().rbox((0, 0, 0), (.55, .16, .018), "alu_anthrazit", .003, 1), T @ at(x, .12, 19.32 + k * .2, 0, -.6))
    attika(H, x0, y0, x1, y1, z1, h=.6, ma="klinker_wache")
    b.rbox(((x0 + x1) / 2, (y0 + y1) / 2, z1 - .5), (4.52, 4.52, .20), "platte_rot", .01, 1)
    b.rbox((-.2, YN - .09, 16.3), (1.15, .18, 11.0), "platte_rot", .012, 1)
    for i, c in enumerate("FEUERWEHR"):
        text(b, c, FETT, .84, "leuchtweiss_hell", at(-.2, YN - .184, 20.72 - i * 1.17), .02)
    # innen: trocknende Schläuche
    xa, xb, ya, yb = x0 + .3, x1 - .3, y0 + .0, y1 - .3
    zimmerflaeche(H, xa, ya, xb, yb, 23.5, "hallenboden", "sichtbeton_hell", licht=[], sockel=None)
    H.z("bau_innen").flat([(xa, ya + .30, HD + .5), (xb, ya + .30, HD + .5), (xb, ya, HD + .5), (xa, ya, HD + .5)], "sichtbeton_hell", n=(0, 0, -1))
    q = H.z("bau_turm_innen")
    q.flat([(xa, ya + .003, 0), (-.75, ya + .003, 0), (-.75, ya + .003, 2.2), (.35, ya + .003, 2.2), (.35, ya + .003, 0), (xb, ya + .003, 0), (xb, ya + .003, HD + .5), (xa, ya + .003, HD + .5)], "sichtbeton_hell", n=(0, 1, 0))
    for y in (ya + 1.6, ya + 2.4, ya + 3.2):
        balken(q, (xa, y, 18.2), (xb, y, 18.2), .10, .16, "tor_rot", form="I", t=.012)
        for i in range(9):
            x = xa + .45 + i * .36
            if (i * 5 + int(y * 3)) % 7 == 0:
                continue
            l = 14.8 + .6 * math.sin(i * 4 + y)
            m = "schlauch_rot" if (i + int(y)) % 4 == 0 else "schlauch_weiss"
            for e in (-.035, .035):
                q.rbox((x, y + e, 18.2 - l / 2), (.085, .010, l), m, .004, 1)
            q.tube([(x, y - .035, 18.2), (x, y, 18.29), (x, y + .035, 18.2)], .010, m, 6)
            for e in (-.035, .035):
                q.revolve([(.030, -.05), (.040, -.05), (.040, .03), (.026, .05)], "alu_hell", 14, "z", (x, y + e, 18.2 - l))
    leiter(q, at(xa + .10, ya + .9, .1, HALF, HALF) @ at(0, 0, 0), 18.5, .42, "stahl_gebuerstet")
    H.wand(xa, ya + .65, 0, xa + .14, ya + 1.15, 18)
    H.lampe(-.2, ya + 1.0, 3.6, 2.0, 7.0), H.lampe(-.2, ya + 2.2, 17.8, 2.4, 18.0)
    q.rbox((-.2, ya + .06, 3.0), (.5, .10, .12), "led_feld", .02, 2)


# ---- Kopfbau ----------------------------------------------------------------------------------------------------------------------
def kopfbau(H):
    A = "wand_warm"
    x0 = HB + W
    v, h = {"wachraum": 5.6, "foyer": 11.2, "schulung": 15.4}, {"umkleide": 6.0, "wc": 11.2, "treppe": 14.93, "kueche": 18.4}
    TUER = lambda c, w=1.0: loch(c, w, 0, 2.12, offen=True)
    mauer(H, "bau_innen", (XI, F1), (x0, F1), 0, HR, .16, A, A, [TUER(XI - v["wachraum"]), loch(XI - 11.2, 2.4, 0, 2.6, offen=True), TUER(XI - v["schulung"], 1.7)], innen=[(0, XI - 13.28, A), (XI - 13.28, XI - 8.98, "wand_rot"), (XI - 8.98, XI - x0, "wand_dunkelgrau")])
    mauer(H, "bau_innen", (x0, F2), (XI, F2), 0, HR, .16, A, A, [TUER(x - x0, 1.1 if k == "treppe" else 1.0) for k, x in h.items()], innen=[(0, 9.68 - x0, A), (9.68 - x0, 13.28 - x0, "fliesen_wc"), (13.28 - x0, 16.58 - x0, "wand_rot"), (16.58 - x0, XI - x0, A)])
    for x, m1, m2 in ((8.90, "wand_dunkelgrau", A), (13.20, A, A)):
        mauer(H, "bau_innen", (x, F1 - .16), (x, YI0), 0, HR, .16, m1, m2, [], enden=(False, False))
    for x, m1, m2 in ((9.60, A, "fliesen_wc"), (13.20, "fliesen_wc", "wand_rot"), (16.50, "wand_rot", A)):
        mauer(H, "bau_innen", (x, YI1), (x, F2 + .16), 0, HR, .16, m1, m2, [], enden=(False, False))
    V, R = lambda x: at(x, F1, 0, math.pi), lambda x: at(x, F2, 0)
    drehtuer(H, "wachraum", V(v["wachraum"]), 1.0, 2.12, .16, "tor_rot", glas=True, schild=["Wachraum", "Funk und Alarm"], text="Wachraum")
    zwei(H, "schulung", V(v["schulung"]), 1.7, ["Schulung", "Ausbildung dienstags 19:00"])
    for k, sch, m, g in (("umkleide", ["Umkleide"], "tuer_eiche", False), ("wc", ["WC"], "tuer_eiche", False), ("treppe", ["Treppenhaus", "Ruheräume, Büros"], "tor_rot", True), ("kueche", ["Küche", "Aufenthalt"], "tuer_eiche", True)):
        drehtuer(H, k, R(h[k]), 1.1 if k == "treppe" else 1.0, 2.12, .16, m, glas=g, schild=sch, text=sch[0])
    # Flur
    zimmerflaeche(H, x0, F1, XI, F2, HR, "boden_flur_schach", licht=[(x, .85) for x in (4.2, 8.2, 12.2, 16.2, 20.2, 22.8)], e=.95, r=6.0, sockel=None, fries=("fries_rot", .16, .14))
    b = H.z("flur")
    for x, m in ((8.0, "foto_wache_5"), (18.4, "foto_wache_6"), (20.0, "foto_wache_7"), (21.6, "foto_wache_8")):
        tafelbild(H, at(x, F1, 1.60, math.pi), .95, .64, m, "gestell_schwarz", ablage=False)
    tafelbild(H, at(8.6, F2, 1.62), 1.5, 1.0, "tafel_fw_dienst"), tafelbild(H, at(20.8, F2, 1.62), .70, 1.0, "plakat_rauchmelder", ablage=False)
    feuerloescher_wand(H, at(12.7, F2, .55)), defi(b, 9.95, F2 - .08, 1.5, 0)
    garderobe(H, at(3.35, F2, 1.72), 6, (0, 2, 3, 5)), aushang(H, at(17.3, F1, 1.6, math.pi), 1.3, .9, 3)
    snackautomat(H, at(23.0, F2, 0)), person(H, "fw_b", "handy", 22.3, .55, 150), geher(H, "fw_c", [[3.2, .75], [12.0, .95], [20.6, .75]])
    fluchtschild(H, at(XI, .85, 2.75, -HALF))
    # Treppenhaus
    treppenhaus(H, 13.36, F2 + .16, 16.50, YI1, 4.2, "wand_rot", "Ruheräume")
    zimmerflaeche(H, 13.36, F2 + .16, 16.50, YI1, 7.2, "boden_flur_schach", licht=[(14.93, 4.4), (14.93, 9.3)], sockel=None)
    i = H.z("bau_innen")
    for y, n in ((F2 + .172, 1), (YI1 - .002, -1)):
        i.flat([(13.36, y, HR - .06), (16.5, y, HR - .06), (16.5, y, 7.2), (13.36, y, 7.2)], "wand_rot", n=(0, n, 0)) if n > 0 else i.flat([(13.36, y, 4.4), (16.5, y, 4.4), (16.5, y, 7.2), (13.36, y, 7.2)], "wand_rot", n=(0, n, 0))
    for x, n in ((13.362, 1), (16.498, -1)):
        i.flat([(x, F2 + .16, HR - .06), (x, YI1, HR - .06), (x, YI1, 7.2), (x, F2 + .16, 7.2)], "wand_rot", n=(n, 0, 0))
    T = at(14.93, F2 + .172, 4.2, math.pi)
    H.z("flur").add(Netz().rbox((0, -.03, 1.06), (.98, .05, 2.1), "tor_rot", .006, 1).rbox((.38, -.075, 1.02), (.12, .04, .02), "stahl_gebuerstet", .006), T)
    zarge(H.z("flur"), T @ at(0, -.05, 0), .98, 2.1, .02)
    tuerschild(H, T @ at(-.80, 0, 1.52), ["Ruheräume", "Bitte leise"])
    wachraum(H, x0), foyer(H), schulung(H), umkleide(H, x0), kueche(H)
    wc_raum(H, "fw", 9.76, F2 + .16, 13.20, YI1 - .012, HR, None, kabinen=2, boden="boden_wc")
    H.z("bau_innen").flat([(9.76, YI1 - .012, 0), (13.2, YI1 - .012, 0), (13.2, YI1 - .012, HR), (9.76, YI1 - .012, HR)], "fliesen_wc", [[(x, YI1 - .012, z) for x, z in rechteck(10.1, 2.2, 12.3, 2.95)]], n=(0, -1, 0))
    handtuchspender(H, at(9.76, 5.6, 1.35, HALF))


def wachraum(H, x0):
    zimmerflaeche(H, x0, YI0, 8.90, F1 - .16, HR, "teppich_wach", licht=[(x, y) for x in (4.0, 7.2) for y in (-6.6, -2.6)], e=.6, r=6.0, tueren=[("n", 5.0, 6.2)])
    b = H.z("wachraum")
    monitorwand(H, at(8.86, -4.6, .95, -HALF), ["mon_fw_einsatz", "mon_karte", "mon_kamera_2", "mon_karte_2"], 2, 1.45, .82)
    b.rbox((8.88, -4.6, 1.78), (.02, 4.6, 2.2), "platte_nacht", .004, 1)
    for i, y in enumerate((-6.5, -3.4)):
        konsole(H, at(6.0, y, 0, -HALF), i)
    q = Netz()                                                   # Fenster zur Halle
    extrude(q, rechteck(-1.5, 1.0, 1.5, 2.3), -.30, -.06, "alu_anthrazit", None, .006, holes=[rechteck(-1.44, 1.06, -.03, 2.24), rechteck(.03, 1.06, 1.44, 2.24)])
    q.rbox((0, .18, 1.65), (2.9, .010, 1.2), "glas_klar", .002, 1)
    b.add(q, at(HB, -4.6, 0, -HALF))
    p = Netz().rbox((0, -.03, 0), (.42, .06, .60), "tor_rot", .012, 2)    # Alarmknöpfe
    for i in range(3):
        p.revolve([(.0005, -.105), (.035, -.10), (.045, -.085), (.045, -.06)], ("folie_rot", "handlauf_gelb", "ordner_gruen")[i], 20, "y", (0, 0, .18 - i * .18))
        p.rbox((0, -.062, .10 - i * .18), (.22, .004, .03), "papier", .001, 1)
    b.add(p, at(x0, -7.4, 1.45, HALF))
    tuerschild(H, at(x0, -7.4, 1.92, HALF), ["Alarm", "Tore, Gong, Licht"])
    tafelbild(H, at(7.6, F1 - .16, 1.6), 1.2, .9, "tafel_fw_dienst"), regal(H, at(3.1, F1 - .55, 0), 1.0, 1.25, boeden=3, seed=9)
    H.ding("potted_plant_02", 8.35, -8.1, 0, 40, scale=.9), papierkorb(H, 7.0, -4.9)
    aushang(H, at(5.9 - 1.6, F1 - .16, 1.95), .9, .7, 8), garderobe(H, at(x0, -1.6, 1.70, HALF), 4, (0, 2)), wanduhr(H, 5.6 + 1.0, F1 - .164, 2.6, 0)
    person(H, "fw_b", "sitzen", 5.42, -6.5, 90), person(H, "fw_c", "reden", 4.6, -3.0, 60), rucksack(H, 4.95, -7.2, 0, .5, "stoff_rot")


def spritze(H, T):
    """Historische Handdruckspritze: Wagen mit Speichenrädern, Kessel, Zylindern und Druckbaum. Zugrichtung -y."""
    q = Netz()
    for y, r in ((-.72, .36), (.62, .46)):
        for e in (-1, 1):
            c = np.array([e * .56, y, r])
            q.revolve([(r, -.028), (r, .028), None, (r, .028), (r - .02, .03), (r - .06, .024), (r - .06, -.024), (r - .02, -.03), (r, -.028)][::-1], "gestell_schwarz", 40, "x", tuple(c))
            q.revolve([(.0005, -.08), (.05, -.08), (.07, -.05), (.07, .05), (.05, .08), (.0005, .08)], "messing", 20, "x", tuple(c))
            for k in range(12):
                a = TAU * k / 12
                q.tube([tuple(c + np.array([0, .05 * math.cos(a), .05 * math.sin(a)])), tuple(c + np.array([0, (r - .05) * math.cos(a), (r - .05) * math.sin(a)]))], [.018, .013], "tor_rot", 8, False)
        q.tube([(-.56, y, r), (.56, y, r)], .024, "gestell_schwarz", 12)
        q.rbox((0, y, (r + .60) / 2), (.70, .10, .60 - r), "tor_rot", .01, 1)
    q.rbox((0, 0, .68), (.80, 1.95, .14), "tor_rot", .015, 2)
    q.loft([[(x, y, z) for x, y in rrect(-.40, -.60, .40, .66, .05, 3)] for z in (.75, 1.10)], "messing", False, False).loft([[(x * s, y * s, z) for x, y in rrect(-.40, -.60, .40, .66, .05, 3)] for z, s in ((1.10, 1.0), (1.105, 1.02), (1.13, 1.02), (1.135, .97), (1.10, .95))], "messing", False, False)
    q.flat([(x, y, .98) for x, y in rechteck(-.38, -.58, .38, .64)], "gestell_schwarz", n=(0, 0, 1))
    for y in (-.22, .28):
        q.revolve([(.0005, .98), (.095, .98), (.095, 1.24), (.11, 1.25), (.11, 1.28), (.0005, 1.29)], "messing", 28, "z", (0, y, 0))
    q.revolve([(.0005, .98), (.12, .98), (.13, 1.30), (.12, 1.42), (.07, 1.50), (.02, 1.53), (.0005, 1.56)], "kupfer", 32, "z", (0, .03, 0))
    q.tube([(0, -.22, 1.28), (0, -.22, 1.52)], .014, "stahl_gebuerstet", 10), q.tube([(0, .28, 1.28), (0, .28, 1.60)], .014, "stahl_gebuerstet", 10)
    q.tube([(0, -1.15, 1.42), (0, 1.15, 1.70)], .032, "gestell_schwarz", 12)
    for y, z in ((-1.13, 1.42), (1.13, 1.70)):
        q.tube([(-.62, y, z), (.62, y, z)], .024, "bank_holz", 12)
    q.tube([(0, -.95, .66), (0, -1.75, .16)], .028, "tor_rot", 10), q.tube([(-.28, -1.72, .18), (.28, -1.72, .18)], .020, "bank_holz", 10)
    schlauchrolle(q, at(.30, .82, .98, HALF), .20)
    text(q, "SUNROCK 1887", FETT, .11, "schriftgold", at(-.402, .03, .87, -HALF), .002, space=.012), text(q, "SUNROCK 1887", FETT, .11, "schriftgold", at(.402, .03, .87, HALF), .002, space=.012)
    H.z("foyer").add(q, T)
    wand_T(H, T, -.62, -1.2, 0, .62, 1.2, 1.4)


def foyer(H):
    zimmerflaeche(H, 9.06, YI0, 13.20, F1 - .16, HR, "boden_foyer_rot", licht=[(x, y) for x in (10.2, 12.1) for y in (-7.2, -4.6, -2.0)], e=.9, r=6.0, sockel="sockelleiste", tueren=[("s", 9.4, 13.0), ("n", 9.9, 12.5)], fries=("fries_rot", .22, .16))
    b = H.z("foyer")
    b.rbox((10.05, -3.9, .05), (1.9, 3.7, .10), "platte_dunkel", .012, 1), H.wand(9.1, -5.75, 0, 11.0, -2.05, .10)
    spritze(H, at(10.05, -3.75, .10))
    for x, y in ((11.12, -5.8), (11.12, -3.9), (11.12, -2.0), (9.2, -5.85)):
        b.revolve([(.0005, 0), (.15, 0), (.15, .015), (.03, .03), (.022, .05), (.022, .92), (.035, .94), (.0005, .97)], "messing", 20, "z", (x, y, 0))
    P = [(9.2, -5.85), (11.12, -5.8), (11.12, -3.9), (11.12, -2.0)]
    for p, q in zip(P, P[1:]):
        b.tube([(p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t, .88 - .22 * (1 - (2 * t - 1) ** 2)) for t in np.linspace(0, 1, 13)], .016, "stoff_rot", 8)
    wartebank(H, at(12.88, -5.4, 0, -HALF), 3, "sitz_rot")
    tafelbild(H, at(13.20, -2.4, 1.65, -HALF), .70, 1.0, "plakat_rauchmelder", ablage=False), tafelbild(H, at(13.20, -7.4, 1.65, -HALF), .70, 1.0, "plakat_jugend", ablage=False)
    tafelbild(H, at(9.06, -7.2, 1.65, HALF), .8, .55, "foto_wache_9", "gestell_schwarz", ablage=False)
    stadtname(H, "FEUERWEHR {NAME}", "Barlow-Bold", .20, "schriftgold", at(9.062, -3.8, 2.35, HALF), .012, breite=3.4, space=.01)
    b.rbox((11.2, YI0 + 1.1, .008), (2.4, 1.6, .016), "fussmatte", .004, 1)
    H.ding("potted_plant_01", 12.7, -8.0, 0, 0, scale=1.05)
    pokalregal(H, at(13.20, -3.55, 1.45, -HALF), 1.3, 2), standfahne(H, 12.75, -.75, 2.4)
    H.ding("side_table_01", 12.85, -6.75, 0, 90), zeitschriften(H, at(12.85, -6.75, .56, .4), 3, 1)
    person(H, "f_jeans", "umschauen", 11.75, -4.4, 280), person(H, "m_hemd", "sitzen", 12.86, -5.4, 270, z=-.02), person(H, "fw_a", "zuhoeren", 11.9, -2.3, 200)
    T = at(11.2, F1, 0, math.pi)                                 # Glastür zum Flur
    zarge(H.z("zargen"), T, 2.4, 2.6, .16)
    for e, n in ((-1, "a"), (1, "b")):
        q = Netz()
        dw = 1.19
        a = -e * dw / 2
        extrude(q, rechteck(a - dw / 2, .008, a + dw / 2, 2.594), -.022, .022, "alu_anthrazit", None, .004, holes=[rechteck(a - dw / 2 + .08, .12, a + dw / 2 - .08, 2.50)])
        q.rbox((a, 0, 1.31), (dw - .15, .008, 2.39), "glas_klar", .002, 1)
        for sd in (-1, 1):
            q.tube([(-e * (dw - .05), sd * .02, .85), (-e * (dw - .05), sd * .065, .85), (-e * (dw - .05), sd * .065, 1.35), (-e * (dw - .05), sd * .02, 1.35)], .012, "stahl_gebuerstet", 10)
        H.teil(f"tuer_foyer_{n}", q, T @ at(e * 1.2, .08, 0), art="dreh", grad=88 * (1 if e < 0 else -1), text="Tür", offen=1.0)


def schulung(H):
    zimmerflaeche(H, 13.36, YI0, XI, F1 - .16, HR, "teppich_schulung", licht=[(x, y) for x in (15.2, 18.4, 21.6) for y in (-7.0, -4.4, -1.8)], e=.85, r=6.0, tueren=[("n", 14.45, 16.35)])
    b = H.z("schulung")
    T = at(XI, -5.2, 0, -HALF)
    q = Netz().rbox((0, -.06, 2.82), (2.9, .11, .11), "lack_weiss_matt", .02, 2)
    q.rbox((0, -.07, 1.85), (2.7, .006, 1.80), "papier", .001, 1).rbox((0, -.07, .94), (2.74, .02, .03), "gestell_schwarz", .004, 1)
    quad(q, -1.30, 1.02, 1.30, 2.70, -.0745, "mon_fw_schulung")
    b.add(q, T)
    b.rbox((19.0, -5.2, 3.12), (.34, .30, .13), "geraet_weiss", .02, 2), b.tube([(19.0, -5.2, 3.2), (19.0, -5.2, 3.3)], .02, "geraet_weiss", 10)
    for i, x in enumerate((15.6, 17.6, 19.6)):
        for y in (-6.8, -3.6):
            besprechungstisch(H, at(x, y, 0, HALF), 2.2, .75, "platte_hell")
            for k in (-.7, 0, .7):
                if (i, k, y) not in ((1, 0, -3.6), (2, .7, -6.8)):
                    schalenstuhl(H, at(x - .72, y + k, 0, -HALF + .08 * math.sin(i * 5 + k * 4 + y)) @ at(0, 0, 0, math.pi * 0), "sitz_rot")
            if i != 1:
                papier(H, at(x, y + .5, .745, HALF + .1)), H.viel("stift", lambda: Netz().tube([(0, -.07, .004), (0, .07, .004)], .004, "ordner_blau", 6), at(x + .12, y + .3, .746, .4))
    H.viel("strahlrohr", lambda: _n(strahlrohr), at(17.6, -6.9, .865, 1.2)), H.viel("helm_fw", lambda: _n(helm_f, "helm_leucht"), at(17.55, -3.4, .745, 1.9))
    H.viel("spreizer", lambda: _n(spreizer), at(17.6, -6.2, .745, 1.4))
    b.add(Netz().rbox((0, 0, .55), (.62, .42, 1.08), "eiche", .01, 1).add(Netz().rbox((0, 0, 0), (.68, .50, .03), "platte_nacht", .006, 1), at(0, 0, 1.13, 0, .18)), at(22.6, -2.2, 0, HALF + .4)), H.wand(22.3, -2.6, 0, 22.9, -1.8, 1.1)
    tafelbild(H, at(19.6, F1 - .16, 1.65), 2.2, 1.15, "tafel_fw_taktik"), tafelbild(H, at(13.36, -4.4, 1.65, HALF), 1.4, 1.0, "tafel_fw_fahrzeuge", ablage=False)
    regal(H, at(13.36, -7.6, 0, HALF) @ at(0, -.38, 0), 1.0, 2.05, seed=31), H.ding("potted_plant_02", 23.1, -8.1, 0, 20)
    H.ding("potted_plant_04", 13.9, -1.0, 0, 20)
    wanduhr(H, 22.4, F1 - .164, 2.6, 0)
    aushang(H, at(17.35, F1 - .16, 1.65), 1.3, 1.0, 12), wimpel(H, (13.45, -8.4, 3.05), (13.45, -.5, 3.05)), pokalregal(H, at(13.36, -2.35, 1.55, HALF), 1.3, 9)
    person(H, "fw_c", "reden", 21.6, -3.2, 285), person(H, "fw_a", "sitzen", 14.88, -6.8, 90), person(H, "fw_b", "sitzen", 14.88, -3.6, 90), person(H, "m_shirt", "sitzen", 16.88, -7.5, 90), person(H, "f_sport", "sitzen", 16.88, -2.9, 90)
    rucksack(H, 14.75, -5.35, 0, 1.2, "stoff_blau"), rucksack(H, 17.05, -5.1, 0, -.6), verlaengerung(H, [(19.0, F1 - .20), (18.7, -1.0), (18.5, -2.4), (18.2, -4.4), (17.7, -5.6)])
    for x, y in ((15.6, -6.1), (15.6, -4.4), (17.6, -3.1), (19.6, -3.0)):
        flasche(H, at(x + .2, y, .745)), notizen(H, at(x - .12, y - .1, .7455, .6))
    aktenstapel(H, at(22.65, -7.3, 0, .3), 9, 4), aktenstapel(H, at(19.6, -4.35, .745, .2), 5, 1)


def umkleide(H, x0):
    y0 = F2 + .16
    zimmerflaeche(H, x0, y0, 9.60, YI1, HR, "boden_umkleide", licht=[(x, y) for x in (4.2, 7.8) for y in (4.2, 8.4)], e=1.0, r=6.0, tueren=[("s", 5.4, 6.6), ("w", 5.6, 6.8)])
    for x in (4.0, 6.4, 8.35):
        spind(H, at(x, YI1, 0), 6 if x < 8 else 5, mat="spind_rot") if x != 6.4 else None
    spind(H, at(6.05, YI1, 0), 4, mat="spind_rot")
    spind(H, at(9.60, 6.0, 0, -HALF), 8, mat="spind_rot")
    for y in (5.3, 7.6):
        umkleidebank(H, at(6.4, y, 0), 2.4)
    b = H.z("umkleide")
    b.rbox((3.75, y0 + .012, 1.35), (1.6, .02, 1.5), "spiegel", .003, 1)
    H.viel("einsatzjacke", jacke, at(x0, 3.4, 1.75, HALF)), H.viel("hosenstiefel", hosenstiefel, at(5.4, 6.0, 0, .3)), H.viel("helm_fw", lambda: _n(helm_f, "helm_leucht"), at(6.9, 5.3, .46, .8))
    H.ding("dirty_football", 8.9, 9.6, 0, 0)
    rucksack(H, 6.9, 7.6, .46, .3, "stoff_rot"), rucksack(H, 5.6, 7.55, .46, -.5, "stoff_blau"), flasche(H, at(7.25, 7.6, .46)), garderobe(H, at(8.2, y0, 1.72, math.pi), 5, (0, 2, 4)), person(H, "fw_a", "sitzen", 5.9, 5.3, 180)
    H.ding("rubber_boots", 7.3, 6.1, 0, 60, solid=False), aushang(H, at(x0, 7.35 - .1, 1.6, HALF), .6, .8, 21)
    waschtisch(H, "umkleide", at(x0, 8.9, 0, HALF), 2.4), papierkorb(H, 2.8, 7.3)


def kueche(H):
    x0, y0 = 16.66, F2 + .16
    zimmerflaeche(H, x0, y0, XI, YI1, HR, [("boden_kueche", x0, y0, 18.76, YI1), ("parkett_fisch", 18.76, y0, XI, YI1)], licht=[(18.2, 3.6), (18.2, 7.2), (21.8, 3.6), (21.8, 9.4)], e=.85, r=6.0, tueren=[("s", 17.8, 19.0)])
    b = H.z("kueche")
    kaffeekueche(H, at(x0, 7.4, 0, HALF), 4.2), kuehlschrank(H, at(x0, 4.95, 0, HALF)), kuehlschrank(H, at(x0, 4.32, 0, HALF))
    besprechungstisch(H, at(20.4, 7.2, 0, HALF), 4.6, 1.05, "eiche")
    for i in range(6):
        for e in (-1, 1):
            if (i, e) not in ((4, 1), (1, -1)):
                schalenstuhl(H, at(20.4 + e * .82, 5.2 + i * .78, 0, -e * HALF + .06 * math.sin(i * 4 + e)), ("sitz_rot", "sitz_senf", "sitz_blau")[(i + (e > 0)) % 3])
    schalenstuhl(H, at(21.7, 8.5, 0, -1.1), "sitz_senf")
    for i, (x, y) in enumerate(((20.2, 5.5), (20.65, 6.3), (20.15, 7.9), (20.6, 8.7))):
        becher(H, at(x, y, .745, i), ("becher_rot", "becher_blau", "becher_weiss")[i % 3])
    H.ding("wooden_bowl_01", 20.4, 7.1, .745, 0, solid=False), H.ding("food_apple_01", 20.36, 7.08, .80, 0, solid=False), H.ding("food_pears_asian_01", 20.46, 7.14, .80, 40, solid=False)
    H.ding("sofa_02", 22.95, 4.1, 0, 270)
    H.ding("modern_coffee_table_01", 21.7, 3.9, 0, 90), monitorwand(H, at(20.0, y0 + .08, 1.35, math.pi), ["mon_nachrichten"], 1, 1.3, .73)
    tafelbild(H, at(XI, 9.7, 1.6, -HALF), .9, .62, "foto_wache_7", "gestell_schwarz", ablage=False)
    b.rbox((18.76, (y0 + YI1) / 2, .003), (.04, YI1 - y0, .006), "messing", .002, 1)
    teppich(H, 20.5, 2.75, 23.3, 5.35, "teppich_karo", "stoff_rot")
    person(H, "fw_b", "sitzen", 22.9, 3.75, 270), person(H, "fw_a", "sitzen", 21.22, 6.76, 270), person(H, "fw_c", "sitzen", 19.58, 7.54, 90), person(H, "m_blau", "reden", 18.35, 6.2, 60)
    aushang(H, at(XI, 7.9 - .1, 1.65, -HALF), 1.2, .9, 6), wimpel(H, (16.8, YI1 - .06, 3.0), (23.5, YI1 - .06, 3.0))
    zeitschriften(H, at(21.7, 3.9, .42, .3), 4, 2), H.ding("croissant", 20.55, 6.55, .745, 30, solid=False), H.ding("carrot_cake", 20.25, 6.9, .745, 0, solid=False), H.ding("bananas", 20.5, 8.2, .745, 60, solid=False)
    H.ding("throw_pillows_01", 23.0, 4.9, .45, 270, solid=False), H.ding("boombox", 16.95, 9.1, .92, 90, solid=False), H.ding("potted_plant_04", 17.6, 10.2, 0, 0)
    flasche(H, at(20.3, 6.2, .745)), flasche(H, at(20.62, 7.75, .745), "flasche_braun")
    H.ding("potted_plant_01", 23.1, 10.1, 0, 0), H.ding("dartboard", 21.9, y0 + .02, 1.55, 180, solid=False)
    wanduhr(H, 22.9, y0 + .004, 2.5, math.pi)


# ---- Außen ------------------------------------------------------------------------------------------------------------------------
def uebungshaus(H, x, y, rz):
    """Übungshaus aus zwei gestapelten Seecontainern mit Fensteröffnungen, Treppe und Rußspuren."""
    M = at(x, y, 0, rz)
    b = H.z("bau_uebung")
    L, w, h = 6.06, 2.44, 2.59
    def blech(a, c, z0, n, mat, oeff=()):
        """Wellblechwand von a nach c, Öffnungen (s0, s1, z0, z1)."""
        a, c = np.array(a, float), np.array(c, float)
        l = np.linalg.norm(c - a)
        d = (c - a) / l
        nn = np.array([d[1], -d[0]])
        schnitte = sorted({0, l} | {s for o in oeff for s in o[:2]})
        for s0, s1 in zip(schnitte, schnitte[1:]):
            m = (s0 + s1) / 2
            st = [(.12, h - .10)]
            for o in oeff:
                if o[0] < m < o[1]:
                    st = [(p, q) for p, q in ((.12, o[2]), (o[3], h - .10)) if q - p > .02]
            k = max(1, round((s1 - s0) / .28))
            P = []
            for i in range(k):
                g = (s1 - s0) / k
                P += [(s0 + i * g, 0), (s0 + (i + .35) * g, 0), (s0 + (i + .5) * g, .034), (s0 + (i + .85) * g, .034)]
            P.append((s1, 0))
            for p, q in st:
                G = [[(*(a + d * s - nn * t), z0 + z) for z in (p, q)] for s, t in P]
                v = Netz().grid(G, mat)
                fl = float((np.concatenate(v.N) @ np.array([nn[0], nn[1], 0])).sum()) < 0
                b.add(Netz().grid(G, mat, flip=fl), M), b.add(Netz().grid(G, "gestell_schwarz", flip=not fl), M)
    for k, mat in ((0, "container_rot"), (1, "container_sand")):
        z = k * h
        T = [(-L / 2, -w / 2), (L / 2, -w / 2), (L / 2, w / 2), (-L / 2, w / 2)]
        blech(T[0], T[1], z, 1, mat, [(.6, 1.5, .12, 2.1), (3.4, 4.6, 1.0, 1.95)] if k == 0 else [(1.0, 2.0, .95, 1.95), (3.6, 4.8, .95, 1.95)])
        blech(T[1], T[2], z, 1, mat, [] if k == 0 else [(.75, 1.65, .12, 2.1)]), blech(T[2], T[3], z, 1, mat, [(2.4, 3.6, 1.0, 1.95)]), blech(T[3], T[0], z, 1, mat)
        for px, py in T:
            b.add(Netz().rbox((px, py, z + h / 2), (.14, .14, h), mat, .008, 1), M)
        for zz in (.06, h - .06):
            for p, q in zip(T, T[1:] + T[:1]):
                balken(b, tuple((M @ np.array([*p, z + zz, 1]))[:3]), tuple((M @ np.array([*q, z + zz, 1]))[:3]), .10, .12, mat)
        b.add(Netz().rbox((0, 0, z + .13), (L - .1, w - .1, .03), "bank_holz", .003, 1).rbox((0, 0, z + h - .05), (L - .1, w - .1, .03), "gestell_schwarz", .003, 1), M)
        wand_T(H, M, -L / 2, -w / 2, z + (2.1 if k == 0 else 0), L / 2, w / 2, z + h) if k else None
    for a in ((-L / 2, -w / 2, -L / 2 + .6, -w / 2 + .1, h), (-L / 2 + 1.5, -w / 2, L / 2, -w / 2 + .1, h), (L / 2 - .1, -w / 2, L / 2, w / 2, h), (-L / 2, w / 2 - .1, L / 2, w / 2, h), (-L / 2, -w / 2, -L / 2 + .1, w / 2, h)):
        wand_T(H, M, a[0], a[1], 0, a[2], a[3], a[4])
    # Außentreppe mit Podest an der Stirnseite
    n, s, t = 14, h / 14 + .01, .24
    b.add(Netz().rbox((L / 2 + .65, .0, h + .10), (1.25, w, .06), "riffelblech", .005, 1), M)
    for i in range(n - 1):
        b.add(Netz().rbox((L / 2 + .55, w / 2 + .15 + (n - 1 - i) * t - .12, (i + 1) * s - .02), (.95, t + .02, .035), "riffelblech", .004, 1), M)
    p0, p1 = (M @ np.array([L / 2 + .55, w / 2 + .1 + n * t, 0, 1]))[:3], (M @ np.array([L / 2 + .55, w / 2, h + .12, 1]))[:3]
    merke(H, "rampen", p=tuple(p0), q=tuple(p1), b=1.0)
    for e in (.06, 1.04):
        g = lambda v: tuple((M @ np.array([L / 2 + e, *v, 1]))[:3])
        balken(b, g((w / 2 + .1 + (n - 1) * t, .02)), g((w / 2, h - .02)), .05, .18, "gestell_grau")
        b.tube([g((w / 2 + .1 + (n - 1) * t, 1.0)), g((w / 2, h + 1.12))], .018, "handlauf_gelb", 8)
        for k in range(5):
            f = k / 4
            b.tube([g((w / 2 + .1 + (n - 1) * t * (1 - f), h * f)), g((w / 2 + .1 + (n - 1) * t * (1 - f), 1.0 + (h + .12) * f))], .014, "handlauf_gelb", 8)
    ecken = [(L / 2 + .02, -w / 2 + .03), (L / 2 + 1.25, -w / 2 + .03), (L / 2 + 1.25, w / 2)]
    for zz in (.6, 1.1):
        b.add(Netz().tube([(*p, h + .12 + zz) for p in ecken], .018, "handlauf_gelb", 8), M)
    for p in ecken + [(L / 2 + 1.25, 0)]:
        b.add(Netz().tube([(*p, h + .1), (*p, h + 1.22)], .016, "handlauf_gelb", 8), M)
    for px, py in ((L / 2 + 1.2, -w / 2 + .08), (L / 2 + 1.2, w / 2 - .08)):
        b.add(Netz().rbox((px, py, h / 2), (.08, .08, h), "gestell_grau", .005, 1), M)
        p = (M @ np.array([px, py, 0, 1]))[:3]
        H.wand(p[0] - .05, p[1] - .05, 0, p[0] + .05, p[1] + .05, h)
    wand_T(H, M, L / 2, -w / 2, h, L / 2 + 1.25, w / 2, h + .13)
    T = M @ at(1.0, -w / 2 - .02, 2 * h - .62)
    b.add(Netz().rbox((.55, -w / 2 - .02, h - .28), (2.0, .02, .32), "schild_rot", .004, 1), M)
    text(b, "ÜBUNGSHAUS", FETT, .20, "schrift_weiss", M @ at(.55, -w / 2 - .032, h - .35), 0, space=.02)


def glocke_denkmal(H, x, y):
    b = H.z("bau_schild")
    b.rbox((x, y, .15), (2.4, 1.3, .50), "platte_dunkel", .02, 2)
    for e in (-.8, .8):
        b.rbox((x + e, y, 1.55), (.22, .30, 2.4), "klinker_wache", .01, 1)
    b.rbox((x, y, 2.82), (2.1, .42, .20), "platte_dunkel", .015, 1)
    b.revolve([(.0005, 2.42), (.05, 2.42), (.10, 2.36), (.15, 2.22), (.19, 2.0), (.27, 1.84), (.30, 1.80), (.285, 1.79), (.24, 1.83), (.0005, 2.30)][::-1], "messing", 36, "z", (x, y, 0))
    b.tube([(x, y, 2.40), (x, y, 2.74)], .03, "gestell_schwarz", 10), b.tube([(x, y, 2.2), (x, y, 1.78)], .014, "gestell_schwarz", 8), b.revolve([(.0005, -.04), (.04, 0), (.0005, .04)], "gestell_schwarz", 14, "z", (x, y, 1.78))
    text(b, "FÜR ALLE, DIE NICHT ZURÜCKKAMEN", HALB, .105, "schriftgold", at(x, y - .652, .24), .002, space=.006)
    H.wand(x - 1.2, y - .65, 0, x + 1.2, y + .65, .4), H.wand(x - .95, y - .2, .4, x + .95, y + .2, 2.9)


def aussen(H):
    F = lambda x0, y0, x1, y1, m, z=0.0: flaeche(H, x0, y0, x1, y1, z, m)
    F(HA - .4, -25, HB + .4, YS, "hof_asphalt"), F(HB + .4, -25, 36, YS, "platz_platten"), F(-34.2, -25, HA - .4, 23.2, "hof_asphalt")
    F(HA - .4, YS, HA, YN, "hof_asphalt"), F(HA - .4, YN, -2.4, 23.2, "hof_asphalt"), F(-2.4, YN + 4.4, 2.0, 23.2, "hof_asphalt"), F(2.0, YN, 34.2, 23.2, "hof_asphalt")
    F(KB, YS, 34.2, 3.0, "rasen_flaeche"), F(KB, 3.0, 34.2, YN, "hof_asphalt")
    F(-36, 23.2, 36, 25, "platz_platten"), F(-36, -25, -34.2, 23.2, "platz_platten"), F(34.2, YS, 36, 23.2, "platz_platten")
    rand(H, 36, 25, [(-34.0, HB + .2)])
    H.wand(-36, -25, -.5, 36, 25, 0), merke(H, "rasen", r=[KB + .2, YS + .1, 34.0, 2.8])
    # Ausfahrt: rote Felder vor den Toren, Haltelinie
    for x in TORE:
        for e in (-1, 1):
            streifen(H, x + e * 2.15 - .06, -22.0, x + e * 2.15 + .06, YS - .7, mat="farbe_gelb")
    for k in range(22):                                          # Sperrfläche entlang der Straße
        x = HA + .3 + k * 1.25
        H.z("bau_mark").flat([(x, -24.6, .012), (x + .3, -24.6, .012), (x + 1.1, -23.2, .012), (x + .8, -23.2, .012)], "farbe_rot", n=(0, 0, 1))
    streifen(H, HA + .1, -23.1, HB - .1, -22.95, mat="farbe_weiss")
    text(H.z("bau_mark"), "AUSFAHRT FREI HALTEN", FETT, .95, "farbe_weiss", at(-12.0, -21.8, .013, 0, -HALF), 0, space=.08)
    hoftor(H, -30.2, -9.5, 7.6, "FEUERWEHR", "schild_rot")
    pfostenzaun(H, (-34, -9.5), (-34, 23)), pfostenzaun(H, (-34, 23), (34, 23)), pfostenzaun(H, (34, 23), (34, 3)), pfostenzaun(H, (34, 3), (KB, 3))
    # Vorplatz rechts
    for a, c in ((3.6, 8.2), (14.4, 22.6)):
        beet_modern(H, a, -13.2, c, -11.6, art=("lorbeer", "buchskugel"), s=.8, seed=int(a + 11))
    for i, x in enumerate((26.0, 28.2, 30.4)):
        fahnenmast(H, x, -22.6, i)
    glocke_denkmal(H, 19.0, -19.6)
    for x in (15.2, 22.8):
        sitzbank(H, at(x, -19.4, 0, math.pi))
    person(H, "f_kleid", "sitzen", 14.9, -19.35, 0, z=-.02), person(H, "m_sakko", "reden", 17.0, -17.0, 60), person(H, "fw_c", "zuhoeren", 18.0, -16.5, 240), person(H, "fw_b", "stehen", -8.6, -13.6, 330), person(H, "f_alt", "umschauen", 7.6, -21.4, 60)
    band = lambda x0, y0, x1, y1, m: H.z("bau_mark").flat([(x, y, .004) for x, y in rechteck(x0, y0, x1, y1)], m, n=(0, 0, 1))
    for x in np.arange(5.0, 34.5, 6.0):                          # Pflasterbänder im Fassadenraster, roter Teppich aus Klinker zum Eingang
        band(x - .15, -24.6, x + .15, YS - .6, "platz_band")
    for y in (-22.0, -16.0):
        for x in np.arange(5.0, 33.0, 6.0):
            band(x + .15, y - .15, min(x + 5.85, 34.2), y + .15, "platz_band")
    H.z("bau_mark").flat([(x, y, .007) for x, y in rechteck(9.7, -24.6, 12.7, YS - .05)], "platz_rot", n=(0, 0, 1))
    for i, (x, f, k) in enumerate(((25.2, "rad_gruen", 1), (26.1, "rad_orange", 0), (27.9, "rad_weiss", 0), (28.8, "rad_blau", 1))):
        fahrrad(H, x + .20, -12.6, math.pi * (i % 2), f, bool(k))
    for x in (9.1, 13.3):
        blumenkuebel(H, x, -11.6)
    geher(H, "m_pulli", [[10.6, -23.4], [11.0, -15.4], [22.0, -15.0], [32.4, -20.6]], 1), geher(H, "f_rock", [[34.0, -23.2], [12.0, -22.6], [3.4, -22.8]], 2)
    fahrradbuegel(H, 25.2, -12.6, 5), H.ding("fire_hydrant", 4.6, -23.8, 0, 0)
    for x, y in ((6.5, -23.9), (24.0, -23.9), (33.6, -16.0)):
        mastleuchte(H, x, y, math.pi if y < -20 else HALF, 5.0)
    pflanze(H, "ahorn_strasse_b", 6.6, -18.2, 0, .85), pflanze(H, "ahorn_strasse_a", 31.6, -15.4, 0, .9), pflanze(H, "linde_strasse_a", 29.5, -4.4, 0, 1.0)
    for i in range(6):
        pflanze(H, ("hartriegel", "hasel")[i % 2], KB + 1.4 + i * 1.6, 1.6 - (i % 2) * .5, 0, .8)
    # Hof
    uebungshaus(H, -14.5, 18.4, 0)
    stellplaetze(H, 8.0, 17.2, 9)
    for k, c in ((0, "zivil_rot"), (1, "zivil_silber"), (3, "zivil_blau"), (6, "zivil_grau"), (7, "zivil_weiss")):
        fahrzeug(H, c, 8.0 + (k + .5) * 2.6, 20.0, 180 if k % 2 else 0)
    fahrzeug(H, "kommando", 5.0, 13.2, 90)
    for i, m in enumerate(("tonne_blau", "tonne_gruen", "tonne_schwarz")):
        H.viel("muellcontainer_" + m, lambda m=m: container(m), at(18.6 + i * 1.6, YN + .75, 0, math.pi)), H.wand(17.9 + i * 1.6, YN + .2, 0, 19.3 + i * 1.6, YN + 1.3, 1.3)
    b = H.z("bau_uebung")                                        # Übungsstrecke: Pylonen, Reifen, Hydrantenstandrohr
    for i in range(5):
        H.viel("pylone", lambda: _n(pylone), at(-25 + i * 2.0, 14.2 + (i % 2) * .8, 0, i))
    for i in range(6):
        b.revolve([(.30, 0), (.34, .02), (.36, .10), (.34, .18), (.30, .20), (.22, .19), (.20, .10), (.22, .01), (.30, 0)][::-1], "gummi", 28, "z", (-22.4 + (i % 3) * .74, 20.4 + (i // 3) * .74, 0))
    b.revolve([(.0005, 0), (.20, 0), (.20, .01), (.05, .03), (.04, .05), (.04, .85), (.06, .88), (.06, 1.02), (.0005, 1.05)], "folie_rot", 20, "z", (-6.2, 16.0, 0))
    for e in (-1, 1):
        b.revolve([(.0005, .22), (.045, .22), (.05, .17), (.035, .15), (.035, 0)], "alu_hell", 16, "x", (-6.2, 16.0, .95)) if e > 0 else b.add(Netz().revolve([(.0005, .22), (.045, .22), (.05, .17), (.035, .15), (.035, 0)], "alu_hell", 16, "x"), at(-6.2, 16.0, .95, math.pi))
    P = [(-6.0, 16.0, .95), (-5.7, 16.0, .70), (-5.6, 16.3, .10), (-6.2, 17.6, .045), (-7.8, 17.2, .045), (-9.0, 16.2, .045), (-10.4, 16.0, .045), (-11.6, 15.4, .045)]
    Q = []
    for i in range(len(P) - 1):
        p0, p1, p2, p3 = (np.array(P[max(0, min(len(P) - 1, i + d))], float) for d in (-1, 0, 1, 2))
        Q += [tuple(.5 * (2 * p1 + (p2 - p0) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (3 * p1 - p0 - 3 * p2 + p3) * t ** 3)) for t in np.linspace(0, 1, 8, endpoint=False)]
    b.tube(Q + [P[-1]], .038, "schlauch_rot", 10)
    H.viel("strahlrohr", lambda: _n(strahlrohr), at(-11.8, 15.3, .17, 1.2))
    for x, y, r in ((-33.0, 8.0, HALF), (0, 17.8, math.pi), (33.2, 14.0, -HALF)):
        mastleuchte(H, x, y, r, 6.5)
    for x in (-24.4, -15.0, 20.0):
        lampe_aussenwand(H, at(x, YN, 3.0, math.pi))
    for x, y, r in ((23.5, YN, math.pi), (KB, -8.5, HALF), (3.0, YS, 0), (HA, 10.0, -HALF)):
        kamera(H, at(x, y, 3.65, r))
    schild(H, 8.6, -24.2)


def schild(H, x, y):
    b = H.z("bau_schild")
    b.rbox((x, y, 1.05), (1.5, .14, 2.1), "schild_rot", .012, 1)
    H.wand(x - .75, y - .07, 0, x + .75, y + .07, 2.1)
    T = at(x, y - .0715, 0)
    text(b, "FEUERWEHR", FETT, .20, "schrift_weiss", T @ at(-.62, 0, 1.72), 0, "l", .008)
    b.rbox((x, y - .072, 1.60), (1.24, .004, .012), "schrift_weiss", .001, 1)
    for i, (t, p) in enumerate((("Wache 1", "Tag und Nacht besetzt"), ("Jugendfeuerwehr", "donnerstags 17 Uhr"), ("Museum im Foyer", "täglich 9 bis 18 Uhr"), ("Notruf", "112"))):
        text(b, t, HALB, .080, "schrift_weiss", T @ at(-.62, 0, 1.38 - i * .30), 0, "l"), text(b, p, NORMAL, .058, "schrift_weiss", T @ at(-.62, 0, 1.28 - i * .30), 0, "l")


if __name__ == "__main__":
    H = Bau("feuerwehr")
    huelle(H), fahrzeughalle(H), schlauchturm(H), kopfbau(H), aussen(H)
    H.fertig(sys.argv[1], "feuerwehr")
