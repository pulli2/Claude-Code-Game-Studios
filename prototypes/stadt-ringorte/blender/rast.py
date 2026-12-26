"""Rasthof Bergblick mit Restaurant (Innenraum), WC-Haus, Spielplatz, Rastplatz: python3 blender/rast.py assets/orte/rast.glb"""
from grund import *


def restaurant():
    """Restaurant 26 x 15 m: große Fensterfront, Theke mit Leuchttafeln, Sitznischen, Selbstbedienung, WC-Flur."""
    random.seed(11)
    n = "restaurant"
    t, i = Bau(n), Bau(n + "_innen")
    D, ding = daten(n, ["_innen"])
    F, W, L, H = .16, 13.0, 15.0, 3.7
    zt = F + H
    for a, b in (((-W, 0), (W, 0)), ((W, 0), (W, L)), ((W, L), (-W, L)), ((-W, L), (-W, 0))):
        t.wand(a, b, -1.0, F, .3, (), "beton_glatt", "beton_glatt", "beton_glatt")
    fe = [(1.0, 4.6, F + .45, F + 3.0), (5.0, 8.6, F + .45, F + 3.0), (11.6, 14.4, F, F + 2.7), (17.4, 21.0, F + .45, F + 3.0), (21.4, 25.0, F + .45, F + 3.0)]
    v = t.wand((-W, 0), (W, 0), F, zt + .5, .3, fe, "feldstein", "putz_innen", "blech_anthrazit")
    re = [(1.0, 4.4, F + .45, F + 3.0), (4.9, 8.3, F + .45, F + 3.0)]
    r = t.wand((W, 0), (W, L), F, zt + .5, .3, re, "putz_kalk", "putz_innen", "blech_anthrazit")
    h = t.wand((W, L), (-W, L), F, zt + .5, .3, [(3.0, 4.1, F, F + 2.1), (20, 21, F, F + 2.1)], "putz_kalk", "putz_innen", "blech_anthrazit")
    li = [(6.7, 10.1, F + .45, F + 3.0), (10.6, 14.0, F + .45, F + 3.0)]
    l = t.wand((-W, L), (-W, 0), F, zt + .5, .3, li, "putz_kalk", "putz_innen", "blech_anthrazit")
    for w, ff in ((v, [f for f in fe if f[2] > F]), (r, re), (l, li)):
        for f in ff:
            t.fenster(w, *f, "blech_anthrazit", 3, 0)
    for s0, s1, o in ((11.6, 13.0, 1), (13.0, 14.4, -1)):  # Glastüren
        from_haeuser = t
        P = v[0]
        for s in (s0 + .04, s1 - .04):
            t.klotz(P(s, F + 1.3, .12), (.08, .08, 2.6), "blech_anthrazit", None, .005)
        A = T(*P(s0 + .06 if o > 0 else s1 - .06, F, .12)) @ RZ(-80 if o > 0 else 0)
        s = 1 if o > 0 else -1
        for x in (.05, 1.23):
            t.klotz(A @ V((s * x, 0, 1.28)), (.08, .05, 2.5), "blech_anthrazit", A.to_3x3(), .005)
        for z in (.08, 1.05, 2.5):
            t.klotz(A @ V((s * .64, 0, z)), (1.2, .05, .10 if z != 1.05 else .05), "blech_anthrazit", A.to_3x3(), .005)
        t.klotz(A @ V((s * .64, 0, 1.28)), (1.16, .01, 2.4), "glas", A.to_3x3(), 0)
        for d in (-.07, .07):
            t.zug([A @ V((s * 1.1, d, .8)), A @ V((s * 1.1, d, 1.5))], .014, "chrom", 8)
    t.klotz((0, -.015, F + 2.72), (2.9, .1, .1), "blech_anthrazit", None, .005)
    t.haustuer(h, 3.0, 4.1, F, F + 2.1, "blech_anthrazit", False); t.haustuer(h, 20, 21, F, F + 2.1, "blech_anthrazit", False)
    # Dach: flaches Satteldach mit weitem Vordach auf Steinpfeilern
    z = t.satteldach(2 * W, L, zt + .5, 3.0, 1.0, 1.1, "schiefer", .2, "holz_braun", giebel="scheunenholz")
    st = 3.0 / (L / 2)
    for s in (-1, 1):
        t.klotz((s * 7.5, -3.6, 1.6), (.9, .9, 3.3), "feldstein", None, .03); t.klotz((s * 7.5, -3.6, 3.3), (1.1, 1.1, .14), "beton_glatt", None, .02)
        t.klotz((s * 2.6, -3.6, 1.6), (.9, .9, 3.3), "feldstein", None, .03); t.klotz((s * 2.6, -3.6, 3.3), (1.1, 1.1, .14), "beton_glatt", None, .02)
    t.klotz((0, -3.6, 3.55), (17.2, .34, .42), "eiche_dunkel", None, .02)
    q = [V((-8.9, -4.6, 3.75)), V((8.9, -4.6, 3.75)), V((8.9, -.1, 4.28)), V((-8.9, -.1, 4.28))]
    t.flaeche([p + V((0, 0, .16)) for p in q], "schiefer"); t.flaeche(q[::-1], "holz_braun")
    for a, b in ((0, 1), (1, 2), (3, 0)):
        t.balken(q[a] + V((0, 0, .08)), q[b] + V((0, 0, .08)), .05, .24, "blech_anthrazit")
    for k in range(13):
        t.balken((-8.4 + k * 1.4, -4.5, 3.70), (-8.4 + k * 1.4, -.05, 4.22), .10, .16, "eiche_dunkel")
    # Schriftzug als Leuchtkasten auf dem Vordach, Giebelgaube
    t.klotz((0, -3.4, 4.95), (9.2, .28, 1.32), "blech_anthrazit", None, .03); t.bild((0, -3.545, 4.95), 9.0, 1.2, "leuchtbild_rast_schrift"); t.bild((0, -3.255, 4.95), 9.0, 1.2, "leuchtbild_rast_schrift", 180)
    for x in (-4.0, -1.3, 1.3, 4.0):
        t.klotz((x, -3.4, 4.2), (.10, .10, .5), "blech_anthrazit", None, .01)
    for x in (-10.6, -6.0, 6.0, 10.6):
        t.laterne((x, 0, F + 3.3), (0, -1, 0), 1.3)
    t.schornstein(8.0, 11.5, z(11.5) - .4, zt + 4.6, .9, "feldstein")
    for x, y in ((-6, 10.5), (-3.4, 10.5), (2.5, 11.0)):  # Lüfter der Küche liegen hinten auf dem Dach
        zz = z(y); t.klotz((x, y, zz + .5), (1.3, 1.1, .8), "stahl_zink", None, .03); t.drehen([(.36, 0), (.36, .1), (.05, .16), (0, .16)], (x, y, zz + .9), "stahl_dunkel", 20)
    # --- Innen
    kasten_innen(i, -W + .3, W - .3, .3, L - .3, F, zt, "bodenfliesen", "", "holz_braun")
    for k in range(5):
        i.klotz((-10.4 + k * 5.2, 5.0, zt - .14), (.20, 9.2, .28), "eiche_dunkel", None, .01)
    # Küche hinter Rückwand mit Durchreiche
    kw = i.wand((W - .3, 10.0), (-W + .3, 10.0), F, zt, .14, [(6.4, 15.4, F + 1.1, F + 2.15), (3.0, 3.95, F, F + 2.1), (19.5, 20.5, F, F + 2.1), (22.2, 23.2, F, F + 2.1)], "fliesen_hell", "fliesen_hell", "chrom")
    for s0, b_ in ((19.5, "wc_d"), (22.2, "wc_h")):
        i.haustuer(kw, s0, s0 + 1.0, F, F + 2.1, "eiche", False, .07); i.bild(kw[0](s0 + 1.25, F + 1.6, -.012), .28, .36, "bild_" + b_)
    i.haustuer(kw, 3.0, 3.95, F, F + 2.1, "blech_grau", False, .07)
    # Theke
    i.klotz((1.8, 7.55, F + .52), (9.4, .75, 1.04), "eiche_dunkel", None, .01); i.klotz((1.8, 7.50, F + 1.07), (9.7, .95, .06), "marmor", None, .012)
    for k in range(12):
        i.klotz((-2.5 + k * .78, 7.155, F + .52), (.7, .03, .86), "polster_koralle" if k % 2 else "eiche", None, .012)
    i.zug([(-2.8, 7.02, F + .18), (6.4, 7.02, F + .18)], .025, "chrom", 10)
    for k in range(4):
        x = -1.9 + k * 2.45
        i.klotz((x, 8.0, F + 2.72), (2.3, .10, .92), "blech_anthrazit", None, .015); i.bild((x, 7.945, F + 2.72), 2.2, .84, "leuchtbild_menue_%d" % k)
        for s in (-1, 1):
            i.zug([(x + s * .9, 8.0, F + 3.15), (x + s * .9, 8.0, zt)], .012, "stahl_dunkel", 6)
    ding("CashRegister_01", -1.4, 7.6, F + 1.10, 180, .6); ding("CashRegister_01", 3.2, 7.6, F + 1.10, 180, .6)
    i.klotz((5.4, 7.5, F + 1.36), (1.5, .6, .02), "glas", None, 0); i.klotz((5.4, 7.2, F + 1.24), (1.5, .012, .28), "glas", None, 0)
    for k in range(4):
        ding(("croissant", "strawberry_chocolate_cake", "carrot_cake", "croissant")[k], 4.9 + k * .32, 7.52, F + 1.10, k * 60, .95)
    for k, (m, y) in enumerate((("saft_orange", 7.5), ("bier", 7.5), ("kakao", 7.55))):
        i.drehen([(.13, 0), (.14, .02), (.14, .42), (.12, .46)], (.4 + k * .36, y, F + 1.10), m, 20); i.drehen([(.145, .44), (.15, .5), (.05, .56), (0, .56)], (.4 + k * .36, y, F + 1.10), "chrom", 20)
        i.zug([(.4 + k * .36, y - .14, F + 1.18), (.4 + k * .36, y - .2, F + 1.18)], .014, "chrom", 8)
    # Küche: Grill, Fritteusen, Hauben, Regale
    i.klotz((2.0, 11.6, F + .45), (8.8, .8, .9), "chrom", None, .01); i.klotz((2.0, 13.6, F + .45), (9.0, .8, .9), "chrom", None, .01); i.klotz((2.0, 13.4, F + 2.35), (6.4, 1.2, .5), "chrom", None, .03)
    for k in range(4):
        i.klotz((-.6 + k * .5, 13.55, F + .93), (.42, .5, .06), "gusseisen", None, .01); i.klotz((2.4 + k * .4, 13.5, F + .95), (.34, .5, .05), "pommes", None, .02)
    for k in range(7):
        teller(i, -1.6 + k * .62, 11.5, F + .91); i.drehen([(.05, .015), (.055, .035), (.052, .06), (.03, .08), (0, .085)], (-1.6 + k * .62, 11.5, F + .91), "brotkruste", 14)
    ding("steel_frame_shelves_01", 7.4, 13.9, F, 180, 1.0); ding("brass_pan_01", 4.4, 13.5, F + .92, 30, 1); ding("brass_pot_01", 5.0, 13.5, F + .92, 0, 1)
    # Sitznischen an den Fenstern
    def nische(x, y, g):
        M = T(x, y, F) @ RZ(g)
        for s in (-1, 1):
            p = M @ V((0, s * .95, 0)); polsterbank(i, p.x, p.y, F, 1.5, g + (0 if s > 0 else 180), "polster_koralle" if (int(x * 3) + s) % 4 else "polster_gruen")
        i.klotz(M @ V((0, 0, .74)), (1.4, .75, .045), "tischplatte", M.to_3x3(), .015); i.klotz(M @ V((0, 0, .745)), (1.42, .77, .02), "chrom", M.to_3x3(), .006)
        i.drehen([(.26, 0), (.26, .02), (.04, .05), (.04, .72)], M @ V((0, 0, 0)), "chrom", 20)
        c = M @ V((.55, 0, .765))
        i.drehen([(.028, 0), (.03, .13), (.012, .16), (0, .17)], c, "tomate", 12); i.drehen([(.028, 0), (.03, .13), (.012, .16), (0, .17)], c + V((.0, .09, 0)), "bluete_gelb", 12)
        i.klotz(M @ V((.48, -.02, .81)), (.02, .12, .10), "papier", M.to_3x3(), .002)
        for s in (-1, 1):
            if random.random() < .62:
                e = M @ V((-.2 + random.uniform(-.1, .2), s * .2, .765)); teller(i, *e)
                i.drehen([(.05, .015), (.056, .035), (.054, .05)], e, "brotkruste", 14); i.drehen([(.058, .05), (.058, .06)], e, "salatblatt", 12); i.drehen([(.054, .06), (.045, .085), (0, .10)], e, "brotkruste", 14)
                for _ in range(14):
                    i.klotz(e + V((random.uniform(.06, .11), random.uniform(-.06, .06), random.uniform(.03, .06))), (.06, .009, .009), "pommes", RZ(random.uniform(0, 180)).to_3x3(), 0)
                glas(i, *(e + V((-.24, .02, 0))), random.choice(["kakao", "saft_orange"]), .16, .036)
    for x in (-11.2, -8.4, -5.6):
        nische(x, 1.75, 90)
    for x in (5.6, 8.4, 11.2):
        nische(x, 1.75, 90)
    for y in (4.9, 7.6):
        nische(-11.75, y, 0); nische(11.75, y, 0)
    for x, y in ((-7.0, 5.0), (-3.6, 4.4), (3.6, 4.4), (7.4, 5.2)):
        rundtisch(i, x, y, F, .5, .75, "tischplatte", "chrom")
        for k in range(4):
            a = k * 90 + 45; stuhl(i, x + .78 * math.sin(math.radians(-a)), y + .78 * math.cos(math.radians(a)), F, a, "polster_koralle", "chrom")
        glas(i, x + .1, y, F + .75, "kakao", .16); 
        i.drehen([(.03, 0), (.045, .02), (.04, .11), (.03, .13), (.035, .15), (.028, .15)], (x - .12, y + .05, F + .75), "farbe_weiss", 14)
        for _ in range(8):
            i.bluete(V((x - .12 + random.gauss(0, .035), y + .05 + random.gauss(0, .035), F + .97)), .024, "bluete_gelb")
    for x in (-10.8, -8.0, -5.2, 5.2, 8.0, 10.8):
        pendel(i, x, 1.9, zt, 1.25, "farbe_rot", .2); D["lampen"].append([x, 1.9, F + 2.0, 4.2, .9, .65])
    for x, y in ((-7, 5), (7.4, 5.2), (-3.6, 4.4), (3.6, 4.4)):
        pendel(i, x, y, zt, 1.25, "farbe_rot", .24); D["lampen"].append([x, y, F + 2.1, 4.8, .9, .65])
    D["lampen"] += [[1.8, 8.6, F + 3.1, 6, 1.5, .3], [2, 12.4, F + 3.1, 6, 1.5, .15]]
    i.klotz((-5.0, 8.9, F + 1.0), (.95, .8, 1.95), "farbe_rot", None, .03); i.bild((-5.0, 8.495, F + 1.02), .88, 1.85, "leuchtbild_automat_a")
    i.klotz((-6.1, 8.9, F + 1.0), (.95, .8, 1.95), "farbe_blau", None, .03); i.bild((-6.1, 8.495, F + 1.02), .88, 1.85, "leuchtbild_automat_b")
    i.bild((9.4, 9.988, F + 1.95), 2.0, 1.25, "bild_karte"); i.klotz((0, 1.0, F + .012), (2.6, 1.3, .02), "gummi", None, .004)
    i.bild((-12.68, 9.3, F + 2.0), 1.0, .6, "bild_info_1", 90)
    for m, x, y, g in (("pachira_aquatica_01", -12.0, 9.2, 0), ("pachira_aquatica_01", 12.0, 9.2, 60), ("potted_plant_04", 2.2, .8, 0)):
        ding(m, x, y, F, g, 1)
    D["raeume"] += [[-W + .3, .3, F, W - .3, 10.0, zt, .6], [-W + .3, 10.14, F, W - .3, L - .3, zt, .6]]
    D["leute"] = [[["f_jeans"], "stehen", -.6, 8.6, F, 0], [["m_hemd"], "umschauen", 2.6, 8.6, F, 0], [["m_blau"], "stehen", -1.2, 6.2, F, 180], [["f_sport"], "handy", .1, 5.7, F, 180], [["m_shirt"], "sitzen", -8.4 - .95 + .02, 1.7, F, 270 + 180], [["f_kleid"], "sitzen", -8.4 + .93, 1.7, F, 270], [["m_pulli"], "sitzen", 11.7, 4.9 - .93, F, 180], [["m_sakko"], "sitzen_handy", 5.6 + .93, 1.8, F, 270], [["m_anzug"], "umschauen", 9.3, 8.9, F, 180]]


def wc_haus():
    t = Bau("wc_haus")
    daten("wc_haus")
    F, W, L = .12, 4.2, 5.0
    oe = [(1.0, 2.0, F, F + 2.15), (6.4, 7.4, F, F + 2.15), (3.4, 5.0, F + 1.75, F + 2.3)]
    v = t.wand((-W, 0), (W, 0), -.6, 3.0, .25, oe, "feldstein", "fliesen_hell", "beton_glatt")
    for a, b, L_ in (((W, 0), (W, L), L), ((W, L), (-W, L), 2 * W), ((-W, L), (-W, 0), L)):
        t.wand(a, b, -.6, 3.0, .25, (), "scheunenholz", "fliesen_hell", "beton_glatt")
    t.haustuer(v, 1.0, 2.0, F, F + 2.15, "blech_anthrazit", False); t.haustuer(v, 6.4, 7.4, F, F + 2.15, "blech_anthrazit", False)
    t.klotz(v[0](4.2, F + 2.02, .1), (1.6, .03, .55), "milchglas", None, 0)
    for s, b in ((2.35, "wc_d"), (6.05, "wc_h")):
        t.klotz(v[0](s, F + 1.6, -.02), (.42, .03, .54), "aluminium", None, .004); t.bild(v[0](s, F + 1.6, -.038), .38, .50, "bild_" + b)
    t.satteldach(2 * W, L, 3.0, 1.5, .9, .7, "schiefer", .14, "holz_braun", giebel="scheunenholz")
    t.klotz((0, -.6, .02), (8.4, 1.3, .16), "beton_glatt", None, .02); t.laterne((0, 0, 2.55))
    for s in (-1, 1):
        t.klotz((s * .9, -.45, .45), (.8, .5, .9), "stahl_zink", None, .03); t.zug([(s * .9, -.45, .9), (s * .9, -.45, 1.12), (s * .9, -.6, 1.12)], .016, "chrom", 8)


def rastplatz():
    random.seed(3)
    t = Bau("picknick")  # Tischgarnitur aus Holz
    for k in range(5):
        t.klotz((0, -.32 + k * .16, .76), (2.0, .15, .045), "holz_braun", None, .008)
    for s in (-1, 1):
        for k in range(2):
            t.klotz((0, s * (.70 + k * .16), .45), (2.0, .15, .045), "holz_braun", None, .008)
        t.balken((s * .75, -.62, 0), (s * .75, .10, .74), .045, .09, "holz_braun", V((1, 0, 0))); t.balken((s * .75, .62, 0), (s * .75, -.10, .74), .045, .09, "holz_braun", V((1, 0, 0)))
        t.klotz((s * .75, 0, .40), (.045, 1.75, .09), "holz_braun", None, .006); t.klotz((s * .75, 0, .71), (.045, .8, .08), "holz_braun", None, .006)
    t = Bau("muell")  # Abfallbehälter mit Haube
    t.drehen([(.26, 0), (.28, .02), (.28, .82), (.26, .84)], (0, 0, .06), "blech_gruen", 24)
    for k in range(16):
        a = k * math.pi / 8; t.klotz((.285 * math.cos(a), .285 * math.sin(a), .47), (.02, .05, .74), "holz_braun", RZ(math.degrees(a)).to_3x3(), .004)
    for a in (0, 2.09, 4.19):
        t.zug([(.24 * math.cos(a), .24 * math.sin(a), .85), (.24 * math.cos(a), .24 * math.sin(a), 1.12)], .012, "blech_gruen", 6)
    t.drehen([(.32, 0), (.32, .03), (.10, .14), (0, .15)], (0, 0, 1.12), "blech_gruen", 24)
    t = Bau("pavillon")  # Schutzdach 5 x 4 m
    for x in (-2.2, 2.2):
        for y in (-1.6, 1.6):
            t.klotz((x, y, 1.2), (.18, .18, 2.5), "eiche_dunkel", None, .015); t.klotz((x, y, .15), (.5, .5, .35), "feldstein", None, .02)
            t.balken((x, y, 1.8), (x - math.copysign(.6, x), y, 2.4), .10, .10, "eiche_dunkel")
    for y in (-1.6, 1.6):
        t.klotz((0, y, 2.5), (5.0, .16, .2), "eiche_dunkel", None, .01)
    t.satteldach(4.8, 3.6, 2.55, 1.2, .6, .5, "schiefer", .12, "holz_braun", y0=-1.8, giebel="scheunenholz", rinne=False)
    t = Bau("pylon")  # Werbeturm an der Ringstraße
    for x in (-1.1, 1.1):
        t.klotz((x, 0, 2.2), (.28, .34, 4.6), "blech_anthrazit", None, .02)
    t.klotz((0, 0, 7.2), (3.3, .5, 5.8), "blech_anthrazit", None, .05)
    t.bild((0, -.258, 7.2), 3.1, 5.58, "leuchtbild_rast_pylon"); t.bild((0, .258, 7.2), 3.1, 5.58, "leuchtbild_rast_pylon", 180); t.klotz((0, 0, .1), (3.6, 1.2, .5), "feldstein", None, .03)
    t = Bau("mast")  # Lichtmast 9 m mit zwei Köpfen
    t.rohr((0, 0, 0), (0, 0, 9.0), .10, .06, "stahl_zink", 14); t.drehen([(.24, 0), (.24, .03), (.13, .06), (.12, .4)], (0, 0, 0), "stahl_zink", 16)
    for s in (-1, 1):
        t.zug([(0, 0, 8.9), (s * .6, 0, 9.05)], .035, "stahl_zink", 8); t.klotz((s * .95, 0, 9.06), (.8, .30, .10), "blech_anthrazit", None, .03); t.klotz((s * .95, 0, 9.0), (.7, .22, .015), "leucht_weiss", None, .003)
    t = Bau("parkstein"); t.klotz((0, 0, .07), (1.8, .16, .14), "beton_glatt", None, .03)
    t = Bau("bord"); t.klotz((0, 0, .02), (2.0, .14, .26), "beton_glatt", None, .02)  # Bordstein 2 m
    t = Bau("poller"); t.rohr((0, 0, 0), (0, 0, .95), .06, .06, "stahl_zink", 14); t.drehen([(.062, .7), (.062, .8)], (0, 0, 0), "farbe_rot", 14, None, False); t.drehen([(.06, 0), (.03, .03), (0, .035)], (0, 0, .95), "stahl_zink", 14)
    # Spielgeräte
    t = Bau("schaukel")
    for x in (-1.9, 1.9):
        for s in (-1, 1):
            t.zug([(x + math.copysign(.25, x), s * 1.1, 0), (x, 0, 2.5)], .055, "farbe_rot", 10)
    t.zug([(-2.0, 0, 2.5), (2.0, 0, 2.5)], .06, "farbe_gelb", 12)
    for x, a in ((-.9, 9), (.9, -14)):
        M = T(x, 0, 2.46) @ RX(a)
        for s in (-1, 1):
            t.zug([M @ V((s * .22, 0, 0)), M @ V((s * .22, 0, -1.98))], .010, "chrom", 6)
        t.klotz(M @ V((0, 0, -2.0)), (.52, .20, .04), "gummi", M.to_3x3(), .012)
    t = Bau("spielturm")
    for x in (-.8, .8):
        for y in (-.8, .8):
            t.klotz((x, y, 1.75), (.13, .13, 3.5), "holz_braun", None, .02)
    for z in (1.45,):
        for k in range(8):
            t.klotz((0, -.74 + k * .21, z), (1.7, .19, .05), "holz_braun", None, .006)
    for x in (-.85, .85):
        for k in range(8):
            if x < 0:
                t.klotz((x, -.66 + k * .19, 1.95), (.03, .12, .8), "farbe_gelb" if k % 2 else "farbe_blau", None, .01)
        t.klotz((x, 0, 2.35), (.06, 1.7, .08), "holz_braun", None, .01) if x < 0 else None
    for s in (-1, 1):
        q = [V((s * 1.15, -1.1, 3.3)), V((s * 1.15, 1.1, 3.3)), V((0, 1.1, 4.3)), V((0, -1.1, 4.3))]
        t.flaeche(q if s > 0 else q[::-1], "farbe_gruen"); t.flaeche([p - V((0, 0, .04)) for p in (q[::-1] if s > 0 else q)], "holz_braun")
    r = bezier([(.9, 0, 1.5), (1.4, 0, 1.45), (2.6, 0, .75), (3.5, 0, .32), (4.1, 0, .28)], 6)  # Rutsche
    for u in (1, -1):
        t.netz([[p + V((0, y * u, z)) for y, z in ((-.30, .20), (-.26, .02), (0, 0), (.26, .02), (.30, .20))] for p in r] if u > 0 else [[p + V((0, y, z - .012)) for y, z in ((.30, .20), (.26, .02), (0, 0), (-.26, .02), (-.30, .20))] for p in r], "chrom" if u > 0 else "farbe_rot")
    for s in (-1, 1):
        t.zug([p + V((0, s * .30, .21)) for p in r], .025, "farbe_rot", 8)
    t.zug([(3.3, -.2, 0), (3.3, -.2, .38)], .03, "stahl_zink", 8); t.zug([(3.3, .2, 0), (3.3, .2, .38)], .03, "stahl_zink", 8)
    for s in (-1, 1):  # Leiter hinten, Kletternetz
        t.zug([(s * .3, 1.5, 0), (s * .3, .85, 1.6)], .035, "farbe_rot", 8)
    for k in range(6):
        t.zug([(-.3, 1.42 - k * .10, .2 + k * .25), (.3, 1.42 - k * .10, .2 + k * .25)], .022, "farbe_gelb", 8)
    for k in range(6):
        t.zug([(-.7 + k * .28, -1.9, 0), (-.7 + k * .28, -.85, 1.45)], .012, "farbe_blau", 6); t.zug([(-.75, -1.9 + k * .20, .02 + k * .27), (.75, -1.9 + k * .20, .02 + k * .27)], .012, "farbe_blau", 6)
    t = Bau("wippe")
    t.klotz((0, 0, .3), (.3, .3, .6), "farbe_blau", None, .03); R = RY(9)
    t.klotz(R @ V((0, 0, .66)) , (3.4, .20, .07), "farbe_rot", R.to_3x3(), .02)
    for s in (-1, 1):
        t.klotz(R @ V((s * 1.45, 0, .73)), (.38, .28, .05), "farbe_gelb", R.to_3x3(), .02); t.zug([R @ V((s * 1.12, -.2, .92)), R @ V((s * 1.12, .2, .92))], .018, "chrom", 8); t.zug([R @ V((s * 1.12, 0, .68)), R @ V((s * 1.12, 0, .92))], .018, "chrom", 8)
    t = Bau("sandkasten")
    for k in range(4):
        M = RZ(90 * k); t.klotz(M @ V((0, 1.6, .14)), (3.4, .24, .28), "holz_braun", M.to_3x3(), .02)

    t = Bau("lose_strich"); t.klotz((0, 0, .006), (.12, 5.0, .012), "markierung_weiss", None, 0)
    t = Bau("lose_strich_lang"); t.klotz((0, 0, .006), (.12, 18.0, .012), "markierung_weiss", None, 0)
    t = Bau("lose_pfeil"); t.flaeche([(-.08, 1.2, .012), (.08, 1.2, .012), (.08, -.4, .012), (-.08, -.4, .012)], "markierung_weiss"); t.flaeche([(-.32, -.4, .012), (0, -1.4, .012), (.32, -.4, .012)][::-1], "markierung_weiss")


if __name__ == "__main__":
    leer()
    TEILE.clear()
    restaurant(); wc_haus(); rastplatz()
    schreiben(sys.argv[1])
