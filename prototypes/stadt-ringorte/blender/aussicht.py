"""Aussichtspunkt und Parkplatz im Skidorf: Holzturm, Kiosk, Fernrohre, Tafeln, Geländer: python3 blender/aussicht.py assets/orte/aussicht.glb"""
from grund import *


def turm():
    """Aussichtsturm aus Holz, 9,6 m bis zur Plattform; begehbare Treppe in vier Läufen um die Mitte."""
    t = Bau("turm")
    H, N, r0, r1 = 9.6, 4, 2.9, 2.1
    e = lambda k, z: V(((r0 + (r1 - r0) * z / H) * (1 if k in (1, 2) else -1), (r0 + (r1 - r0) * z / H) * (1 if k > 1 else -1), z))
    for k in range(4):
        t.balken(e(k, -.3), e(k, H + .1), .30, .30, "eiche_dunkel", V((0, 1, 0)), .02); t.klotz(e(k, .1), (.9, .9, .7), "beton_glatt", None, .03)
        for g in range(4):
            a, b, c, d = e(k, g * 2.4), e((k + 1) % 4, g * 2.4 + 2.4), e((k + 1) % 4, g * 2.4), e(k, g * 2.4 + 2.4)
            t.balken(d, b, .14, .22, "eiche_dunkel")
            if not (k == 0 and g == 0):
                t.balken(a, b, .09, .15, "eiche_dunkel"); t.balken(c, d, .09, .15, "eiche_dunkel")
    # Treppe: je Lauf 2,4 m hoch, wechselnde Richtung entlang x, zwei Bahnen nebeneinander
    n, tr = 13, .235
    for g in range(4):
        s, y = (1, -.62) if g % 2 == 0 else (-1, .62)
        z0 = g * 2.4
        for q in range(n):
            z, x = z0 + (q + 1) * 2.4 / n, s * (-1.41 + (q + .5) * tr)
            t.klotz((x, y, z - .03), (tr + .05, 1.1, .05), "holz_braun", None, .006)
        for d in (-.58, .58):
            t.balken((s * -1.5, y + d, z0 + .02), (s * 1.64, y + d, z0 + 2.4 - .02), .06, .28, "eiche_dunkel")
        a, b = V((s * -1.41, y - .56 if y < 0 else y + .56, z0 + 1.0)), V((s * 1.55, y - .56 if y < 0 else y + .56, z0 + 3.4))
        t.balken(a, b, .06, .08, "holz_braun"); t.balken(a - V((0, 0, .45)), b - V((0, 0, .45)), .04, .06, "holz_braun")
        for q in range(4):
            p = a.lerp(b, q / 3); t.klotz(p - V((0, 0, .5)), (.07, .07, 1.0), "holz_braun", None, .006)
        z1 = z0 + 2.4
        if g < 3:  # Podest an der Stirnseite
            x0, x1 = (1.62, 2.55 - g * .13) if s > 0 else (-2.55 + g * .13, -1.62)
            t.klotz(((x0 + x1) / 2, 0, z1 - .04), (x1 - x0, 2.4, .08), "holz_braun", None, .008); t.balken(((x0 + x1) / 2, -1.9, z1 - .14), ((x0 + x1) / 2, 1.9, z1 - .14), .14, .16, "eiche_dunkel")
            xa = x1 if s > 0 else x0
            for z in (.5, 1.0):
                t.balken((xa, -1.2, z1 + z), (xa, 1.2, z1 + z), .05, .07, "holz_braun")
            for yy in (-1.2, 0, 1.2):
                t.klotz((xa, yy, z1 + .5), (.07, .07, 1.0), "holz_braun", None, .006)
    # Plattform 6 x 6 m mit Öffnung für den letzten Lauf (kommt bei x = -1,6 auf y = 0,62 an)
    P = 3.1
    def dielen(x0, x1, y0, y1):
        k = x0
        while k < x1 - .01:
            b = min(.20, x1 - k); t.klotz((k + b / 2, (y0 + y1) / 2, H - .03), (b - .006, y1 - y0, .06), "holz_braun", None, .005); k += .20
    dielen(-P, -1.62, -P, P); dielen(1.62, P, -P, P); dielen(-1.62, 1.62, -P, -.02); dielen(-1.62, 1.62, 1.24, P)
    for v in (-2.6, -1.3, 1.3, 2.6):
        t.balken((-P, v, H - .17), (P, v, H - .17), .12, .20, "eiche_dunkel")
    for u in (-2.2, 2.2):
        t.balken((u, -P, H - .36), (u, P, H - .36), .18, .20, "eiche_dunkel")
    def brust(a, b):
        a, b = V((*a, H)), V((*b, H)); m = max(1, round((b - a).length / 1.5))
        for k in range(m + 1):
            t.klotz(a.lerp(b, k / m) + V((0, 0, .55)), (.11, .11, 1.12), "eiche_dunkel", None, .01)
        for z in (.18, .42, .66, .90):
            t.balken(a + V((0, 0, z)), b + V((0, 0, z)), .035, .10, "holz_braun")
        t.balken(a + V((0, 0, 1.12)), b + V((0, 0, 1.12)), .20, .05, "holz_braun")
    c = [(-P + .06, -P + .06), (P - .06, -P + .06), (P - .06, P - .06), (-P + .06, P - .06)]
    for k in range(4):
        brust(c[k], c[(k + 1) % 4])
    brust((-1.5, 0), (1.62, 0)); brust((1.62, 0), (1.62, 1.26)); brust((-1.5, 1.26), (1.62, 1.26))
    for x in (-2.7, 2.7):  # Dach
        for y in (-2.7, 2.7):
            t.klotz((x, y, H + 1.3), (.18, .18, 2.6), "eiche_dunkel", None, .015); t.balken((x, y, H + 1.9), (x * .72, y, H + 2.55), .10, .10, "eiche_dunkel")
    E, zd = 3.9, H + 2.55
    ec = [V((-E, -E, zd)), V((E, -E, zd)), V((E, E, zd)), V((-E, E, zd))]; s_ = V((0, 0, zd + 2.7))
    for k in range(4):
        a, b = ec[k], ec[(k + 1) % 4]; t.flaeche([a + V((0, 0, .12)), b + V((0, 0, .12)), s_ + V((0, 0, .12))], "schiefer", [(0, 0), (2 * E, 0), (E, 4.7)]); t.flaeche([b, a, s_], "holz_braun")
        t.balken(a + V((0, 0, .06)), b + V((0, 0, .06)), .05, .20, "eiche_dunkel"); t.balken(a + V((0, 0, .16)), s_ + V((0, 0, .16)), .14, .06, "kupfer")
    t.zug([s_, s_ + V((0, 0, 1.6))], .025, "gusseisen", 8); t.klotz(s_ + V((.2, 0, 1.45)), (.7, .02, .16), "gold", None, .004); t.drehen([(.07, 0), (.10, .08), (0, .2)], s_ + V((0, 0, .1)), "kupfer", 14)
    for y in (-1.5, 1.5):  # Schlitztafeln auf der Brüstung
        M = T(-P + .30, y, H + 1.20) @ RZ(90) ; t.klotz(M @ V((0, 0, 0)), (1.0, .45, .03), "aluminium", (RZ(90) @ RX(25)).to_3x3(), .006)


def fernrohr():
    t = Bau("fernrohr")
    t.drehen([(.17, 0), (.17, .03), (.09, .08), (.06, .16), (.055, 1.10), (.08, 1.16), (.08, 1.22)], (0, 0, 0), "blech_gruen", 24)
    t.klotz((0, .1, .04), (.5, .5, .10), "beton_glatt", None, .02); t.zug([(-.16, 0, 1.36), (-.16, 0, 1.22), (.16, 0, 1.22), (.16, 0, 1.36)], .02, "blech_gruen", 8)
    M = T(0, 0, 1.42) @ RX(-4)
    for s in (-1, 1):
        t.drehen([(.045, -.26), (.05, -.24), (.055, .05), (.082, .20), (.088, .36), (.080, .36), (.075, .33)], M @ V((s * .085, 0, 0)), "blech_gruen", 20, (M @ RX(90)).to_3x3(), False)
        t.drehen([(0, .32), (.076, .32)], M @ V((s * .085, 0, 0)), "glas_dunkel", 20, (M @ RX(90)).to_3x3(), False); t.drehen([(.045, -.26), (.05, -.30), (.03, -.31), (0, -.30)][::-1], M @ V((s * .085, 0, 0)), "gummi", 16, (M @ RX(90)).to_3x3(), False)
    t.klotz(M @ V((0, .02, .0)), (.18, .34, .14), "blech_gruen", M.to_3x3(), .03); t.klotz(M @ V((0, .08, -.10)), (.14, .12, .10), "chrom", M.to_3x3(), .01)


def kiosk():
    t = Bau("kiosk")
    D, ding = daten("kiosk")
    W, L, H, F = 2.6, 3.4, 2.7, .14
    v = t.wand((-W, 0), (W, 0), 0, H, .12, [(.5, 3.6, F + .95, 2.35), (4.0, 4.9, F, 2.25)], "scheunenholz", "holz_fein", "eiche_dunkel")
    t.wand((W, 0), (W, L), 0, H, .12, [(1.1, 2.3, 1.2, 2.2)], "scheunenholz", "holz_fein", "eiche_dunkel"); t.wand((W, L), (-W, L), 0, H, .12, (), "scheunenholz", "holz_fein", "eiche_dunkel"); t.wand((-W, L), (-W, 0), 0, H, .12, [(1.1, 2.3, 1.2, 2.2)], "scheunenholz", "holz_fein", "eiche_dunkel")
    t.klotz((0, L / 2, F / 2), (2 * W + .3, L + .3, F), "feldstein", None, .02); t.klotz((0, L / 2, F + .01), (2 * W - .24, L - .24, .02), "dielenboden", None, 0)
    t.haustuer(v, 4.0, 4.9, F, 2.25, "farbe_gruen", False, .06)
    t.klotz((-.55, -.08, F + .97), (3.3, .62, .05), "eiche", None, .012)
    M = T(-.55, -.02, 2.40) @ RX(-22); t.klotz(M @ V((0, -.68, 0)), (3.2, 1.36, .05), "farbe_gruen", M.to_3x3(), .01)
    for x in (-1.9, .8):
        t.zug([(x, -.01, 1.75), (x, -.95, 2.02)], .014, "gusseisen", 6)
    t.satteldach(2 * W, L, H, 1.5, .8, .5, "schiefer", .12, "holz_braun", giebel="scheunenholz"); t.klotz((0, -.55, H + .05), (4.0, .06, .62), "eiche_dunkel", None, .015); t.bild((0, -.585, H + .05), 3.7, .58, "bild_kiosk")
    t.klotz((1.0 + .16, -.05, 1.45), (.5, .04, .75), "eiche_dunkel", None, .01); t.bild((1.16, -.075, 1.45), .46, .69, "bild_eiskarte")
    t.klotz((0, L - .35, 1.0), (4.6, .42, .05), "eiche", None, .008); t.klotz((0, L - .35, 1.45), (4.6, .32, .04), "eiche", None, .008); t.klotz((-.4, 1.2, F + .5), (2.4, .7, 1.0), "farbe_weiss", None, .03); t.klotz((-.4, 1.2, F + 1.02), (2.2, .55, .03), "glas_dunkel", None, .004)
    random.seed(2)
    for k in range(40):
        x = -2.2 + k * .112; h = random.uniform(.22, .28)
        for z in (1.03, 1.47):
            if random.random() < .85:
                t.drehen([(.034, 0), (.037, .01), (.037, h * .58), (.014, h * .76), (.013, h), (0, h)], (x, L - .35, z), random.choice(["saft_orange", "flasche_gruen", "flasche_braun", "bier", "flasche_klar"]), 9)
    ding("CashRegister_01", .55, .15, F + 1.0, 180, .5); ding("wicker_basket_01", -1.7, .05, F + 1.0, 0, .9)
    for k in range(4):
        ding("croissant", -1.78 + k * .06, .02 + (k % 2) * .07, F + 1.04, k * 50, .9)
    pendel(t, 0, 1.6, H, .4, "blech_gruen", .18); D["lampen"].append([0, 1.4, 2.1, 4.5, 1.2, .6]); D["leute"] = [[["f_rock", "f_sport"], "umschauen", -.6, .75 + 1.0, F, 0]]; D["raeume"].append([-W + .12, .12, F, W - .12, L - .12, H + .6, .5])


def rest():
    random.seed(6)
    t = Bau("gelaender")  # 2 m, Steinpfeiler und Holz
    t.klotz((-1.0, 0, .5), (.42, .42, 1.15), "feldstein", None, .03); t.klotz((-1.0, 0, 1.10), (.52, .52, .08), "beton_glatt", None, .02)
    for z in (.35, .65, .98):
        t.klotz((0, 0, z), (1.98, .09 if z < .9 else .14, .11), "eiche_dunkel", None, .015)
    for k in range(3):
        t = Bau("infotafel_%d" % k)
        for x in (-.6, .6):
            t.klotz((x, .05, .42), (.09, .09, .95), "eiche_dunkel", None, .01)
        M = T(0, 0, .98) @ RX(-55); t.klotz(M @ V((0, .02, 0)), (1.6, .05, .85), "eiche_dunkel", M.to_3x3(), .01); t.bild((0, -.012 - .0, .985), 1.48, .74, "bild_info_%d" % k, 0, 55)
    t = Bau("windrose")  # Orientierungstisch
    t.drehen([(.55, 0), (.5, .10), (.32, .25), (.30, .80), (.75, .90), (.80, .94), (.80, 1.0), (0, 1.0)], (0, 0, 0), "quader", 36); t.drehen([(.72, 1.0), (.72, 1.015), (0, 1.015)], (0, 0, 0), "kupfer", 36)
    for k in range(8):
        a = k * math.pi / 4; l = .62 if k % 2 == 0 else .4; d, s = V((math.cos(a), math.sin(a), 0)), V((-math.sin(a), math.cos(a), 0)); z = V((0, 0, 1.022)); t.flaeche([z + s * .06, z - s * .06, z + d * l], "gold")
    t = Bau("feuerkorb"); t.drehen([(.42, 0), (.45, .02), (.52, .34)], (0, 0, .12), "gusseisen", 12, None, False)
    t = Bau("steinbank"); t.klotz((0, 0, .42), (2.0, .50, .14), "quader", None, .03)
    for x in (-.7, .7):
        t.klotz((x, 0, .17), (.35, .42, .40), "quader", None, .03)
    # Skidorf
    t = Bau("parkautomat"); t.klotz((0, 0, .85), (.46, .34, 1.5), "blech_blau", None, .03); t.bild((0, -.173, .95), .42, .67, "bild_parkschein"); t.klotz((0, 0, .06), (.7, .6, .14), "beton_glatt", None, .02); t.klotz((0, -.03, 1.66), (.60, .52, .10), "blech_anthrazit", None, .02); t.klotz((0, 0, 1.74), (.58, .5, .08), "schnee_dach", None, .03)
    t = Bau("willkommen")
    for x in (-1.9, 1.9):
        t.klotz((x, .1, 1.6), (.28, .28, 3.3), "eiche_dunkel", None, .03)
    t.klotz((0, .02, 2.1), (3.7, .10, 1.9), "eiche_dunkel", None, .02); t.bild((0, -.036, 2.1), 3.5, 1.75, "bild_skidorf")
    q = [V((-2.4, -.6, 3.15)), V((2.4, -.6, 3.15)), V((2.4, .1, 3.6)), V((-2.4, .1, 3.6))]
    t.flaeche(q, "holz_alt"); t.flaeche([p - V((0, 0, .06)) for p in q[::-1]], "holz_alt"); q2 = [V((2.4, .8, 3.15)), V((-2.4, .8, 3.15)), V((-2.4, .1, 3.6)), V((2.4, .1, 3.6))]; t.flaeche(q2, "holz_alt"); t.flaeche([p - V((0, 0, .06)) for p in q2[::-1]], "holz_alt")
    t.schneedach([(-2.4, -.62, 3.16), (-2.4, .1, 3.62)], (4.8, 0, 0), .22, 4); t.schneedach([(2.4, .82, 3.16), (2.4, .1, 3.62)], (-4.8, 0, 0), .22, 5)
    t = Bau("wartehaus")  # Bushaltestelle mit Bank
    for a, b in (((1.8, 0), (1.8, 1.6)), ((1.8, 1.6), (-1.8, 1.6)), ((-1.8, 1.6), (-1.8, 0))):
        t.wand(a, b, 0, 2.3, .10, [(.4, 1.2, 1.0, 1.9)] if abs(a[1] - b[1]) > 1 else [], "scheunenholz", "holz_fein", "holz_braun")
    t.klotz((0, .8, .04), (3.8, 1.9, .10), "holz_braun", None, .01); t.klotz((0, 1.25, .5), (3.2, .42, .05), "holz_braun", None, .01)
    for x in (-1.4, 1.4):
        t.klotz((x, 1.25, .25), (.08, .38, .48), "holz_braun", None, .01)
    q = [V((-2.2, -.5, 2.55)), V((2.2, -.5, 2.55)), V((2.2, 1.95, 2.28)), V((-2.2, 1.95, 2.28))]; t.flaeche([p + V((0, 0, .1)) for p in q], "holz_alt"); t.flaeche(q[::-1], "holz_alt"); t.klotz((0, -.5, 2.6), (4.4, .05, .16), "holz_braun", None, .01); t.schneedach([q[3] + V((0, 0, .11)), q[0] + V((0, 0, .11))], (4.4, 0, 0), .26, 3)
    t = Bau("haltestelle"); t.rohr((0, 0, 0), (0, 0, 2.7), .035, .035, "stahl_zink", 12); t.drehen([(0, -.012), (.24, -.012), (.24, .012), (0, .012)], (0, -.05, 2.5), "farbe_gruen", 28, RX(90).to_3x3()); t.bild((0, -.064, 2.5), .33, .33, "bild_haltestelle"); t.klotz((0, -.045, 1.55), (.34, .02, .5), "aluminium", None, .004); t.klotz((0, -.058, 1.55), (.30, .004, .46), "papier", None, 0)
    t = Bau("schneewall")  # geräumter Schnee, 3 m
    t.huelle([[V((x, y * f + .06 * math.sin(x * 3 + y * 4), max(-.1, z * f * (1 + .22 * math.sin(x * 2.3 + y * 3))))) for y, z in [(-.95, -.1), (-.7, .28), (-.38, .55), (0, .68), (.42, .52), (.72, .24), (.95, -.1)][::-1]] for x, f in [(-1.55, .35), (-1.45, .8), (-1.0, 1.0), (-.5, .95), (0, 1.05), (.5, 1.0), (1.0, .95), (1.45, .8), (1.55, .35)]], "schnee_haufen")


if __name__ == "__main__":
    leer()
    TEILE.clear()
    turm(); fernrohr(); kiosk(); rest()
    schreiben(sys.argv[1])
