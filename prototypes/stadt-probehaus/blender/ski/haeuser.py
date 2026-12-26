"""Gipfelhütte und Skiverleih mit eingerichteten Innenräumen: python3 blender/ski/haeuser.py assets/ski/haeuser.glb
Achsen: x rechts, y nach hinten ins Haus, z hoch. Ursprung: Mitte der Vorderfront auf Schneehöhe. haeuser.json: Fotomodelle [name, x, y, z, Grad, Größe]
und Lampen [x, y, z, Reichweite, Stärke] je Haus."""
import json, random, sys
from kit import *
from geraet import ski, stock, board, schuh, helm

DATEN = {}
RZ = lambda g: Matrix.Rotation(math.radians(g), 4, 'Z')
RX = lambda g: Matrix.Rotation(math.radians(g), 4, 'X')
RY = lambda g: Matrix.Rotation(math.radians(g), 4, 'Y')
T = lambda *p: Matrix.Translation(p)
SCHUHFARBEN = ["schwarz", "weiss", "rot", "blau", "grau", "gruen"]


def streifen(k): # Ski Nr. k: eigener Streifen im Musterbild
    return lambda n, u, v: (u + k * .125, v) if n == "bild_ski" else (u, v)


def tisch(t, x, y, l, b, z0, h=.76, mat="eiche", dreh=0.0):
    M = T(x, y, z0) @ RZ(dreh)
    k = lambda c, s, m=mat, f=.008, D=None: t.klotz(M @ V(c), s, m, M.to_3x3() @ (D or Matrix.Identity(3)), f)
    for i in range(4):
        k((0, (i - 1.5) * b / 4, h - .025), (l, b / 4 - .004, .05))
    for sx in (-1, 1):
        for sy in (-1, 1):
            k((sx * (l / 2 - .16), sy * b * .26, h / 2 - .03), (.085, .085, h - .06), "holz_balken", .008, Matrix.Rotation(math.radians(7 * sy), 3, 'X'))
        k((sx * (l / 2 - .16), 0, h - .09), (.07, b * .8, .08), "holz_balken")
    k((0, 0, .28), (l - .35, .05, .09), "holz_balken")


def bank(t, x, y, l, z0, lehne=True, dreh=0.0, kissen=None):
    M = T(x, y, z0) @ RZ(dreh) # Lehne bei +y
    k = lambda c, s, m="eiche", f=.008, D=None: t.klotz(M @ V(c), s, m, M.to_3x3() @ (D or Matrix.Identity(3)), f)
    for i in range(2):
        k((0, -.09 + i * .18, .435), (l, .172, .04))
    for sx in (-1, 1):
        k((sx * (l / 2 - .14), 0, .21), (.06, .32, .42), "holz_balken")
        if lehne:
            k((sx * (l / 2 - .14), .20, .66), (.06, .05, .56), "holz_balken", .006, Matrix.Rotation(math.radians(-9), 3, 'X'))
    k((0, 0, .22), (l - .3, .045, .08), "holz_balken")
    if lehne:
        for z in (.68, .86):
            k((0, .195 + (z - .66) * .16, z), (l, .028, .13), "eiche", .006, Matrix.Rotation(math.radians(-9), 3, 'X'))
    if kissen:
        for i in range(int(l / .5)):
            k((-l / 2 + .28 + i * .5, 0, .475), (.42, .36, .05), kissen, .022)


def tuer(t, w, s0, s1, z0, z1, mat, glas=False, offen=0.0, griff=1):
    P, r, n = w
    D = Matrix((r, -n, V((0, 0, 1)))).transposed()
    b, h = s1 - s0 - .1, z1 - z0 - .06
    for s in (s0 + .025, s1 - .025):
        t.klotz(P(s, (z0 + z1) / 2, .14), (.05, .16, z1 - z0), "holz_balken", D, .005)
    t.klotz(P((s0 + s1) / 2, z1 - .03, .14), (s1 - s0, .16, .06), "holz_balken", D, .005)
    A = Matrix.Translation(P(s0 + .05, z0, .12)) @ D.to_4x4() @ RZ(offen)
    k = lambda c, g, m, f=.005: t.klotz(A @ V(c), g, m, A.to_3x3(), f)
    if glas:
        for x in (.05, b - .05):
            k((x, 0, h / 2), (.1, .05, h), mat)
        for z in (.12, h * .42, h - .06):
            k((b / 2, 0, z), (b, .05, .24 if z < .2 else .1), mat)
        k((b / 2, 0, h / 2), (b - .1, .01, h - .1), "glas", 0)
    else:
        for i in range(5):
            k((b * (i + .5) / 5, 0, h / 2), (b / 5 - .004, .05, h), mat)
        for z in (.35, h - .35):
            k((b / 2, -.035, z), (b - .1, .025, .13), "holz_balken")
    gx = b - .09 if griff > 0 else .09
    for d in (-.05, .05):
        t.zug([A @ V((gx, d * .6, 1.0)), A @ V((gx, d * 1.7, 1.0)), A @ V((gx - .11 * griff, d * 1.8, 1.0))], .011, "messing", 8)


def flasche(t, x, y, z, mat, h=.29):
    t.drehen([(.034, 0), (.037, .01), (.037, h * .58), (.03, h * .68), (.014, h * .76), (.013, h * .97), (.016, h * .97), (.016, h), (0, h)], (x, y, z), mat, 10)


def becher(t, x, y, z, inhalt="kakao", mat="porzellan"):
    t.drehen([(.033, 0), (.041, .02), (.042, .095), (.038, .095), (.037, .078)], (x, y, z), mat, 14, None, True)
    t.drehen([(0, .079), (.038, .079)], (x, y, z), inhalt, 14, None, False)
    a = random.random() * 6.28
    r, u = V((math.cos(a), math.sin(a), 0)), V((0, 0, 1))
    t.zug([V((x, y, z)) + r * .040 + u * .075, V((x, y, z)) + r * .068 + u * .068, V((x, y, z)) + r * .068 + u * .035, V((x, y, z)) + r * .041 + u * .025], .006, mat, 6)


def teppich(t, x, y, b, l, z, dreh=0):
    M = T(x, y, z) @ RZ(dreh)
    t.klotz(M @ V((0, 0, .006)), (b, l, .012), "wolle_natur", M.to_3x3(), .003)
    t.flaeche([M @ V((u * b / 2 * .995, v * l / 2 * .995, .0135)) for u, v in ((-1, -1), (1, -1), (1, 1), (-1, 1))], "bild_teppich", [(0, 0), (1, 0), (1, 1), (0, 1)])
    for v in (-1, 1): # Fransen
        for k in range(int(b / .03)):
            c = M @ V((-b / 2 + .015 + k * .03, v * l / 2, .006))
            t.balken(c, c + M.to_3x3() @ V((random.uniform(-.01, .01), v * .06, -.004)), .008, .004, "wolle_natur", fase=0)


def fell(t, x, y, z, dreh, g=1.0):
    n = 26
    p = [V((g * (.42 + .13 * math.cos(2 * a) + .05 * math.sin(5 * a)) * math.cos(a), g * (.62 + .10 * math.cos(3 * a)) * math.sin(a), .012 + .006 * math.sin(7 * a))) for a in [2 * math.pi * k / n for k in range(n)]]
    M = T(x, y, z) @ RZ(dreh)
    t.netz([[M @ (q * f + V((0, 0, .022 * (1 - f)))) for q in p] for f in (1, .92, .6, .02)], "fell", True)


def huette():
    random.seed(4)
    t, i = Modell("huette"), Modell("huette_innen")
    D = DATEN["huette"] = {"dinge": [], "lampen": [], "sitze": []}
    ding = lambda *a: D["dinge"].append(list(a))
    F, W, L, H = .45, 8.0, 11.0, 3.0 # Fußboden, halbe Breite, Tiefe, Wandhöhe
    zt = F + H
    first = zt + 3.35
    # Steinsockel und Boden
    for a, b in (((-W - .12, -.12), (W + .12, -.12)), ((W + .12, -.12), (W + .12, L + .12)), ((W + .12, L + .12), (-W - .12, L + .12)), ((-W - .12, L + .12), (-W - .12, -.12))):
        t.wand(a, b, -1.2, F - .02, .5, (), "steinwand", "steinwand", "steinwand")
    i.flaeche([(-W + .3, .3, F), (W - .3, .3, F), (W - .3, L - .3, F), (-W + .3, L - .3, F)], "dielen")
    # Blockwände
    fe = [(1.0, 2.9, F + .85, F + 2.35), (4.0, 5.9, F + .85, F + 2.35), (7.15, 8.85, F, F + 2.25), (10.1, 12.0, F + .85, F + 2.35), (13.1, 15.0, F + .85, F + 2.35)]
    vorn = t.wand((-W, 0), (W, 0), F - .05, zt, .3, fe, innen="taefer")
    re = [(1.4, 3.2, F + .85, F + 2.35), (4.6, 6.4, F + .85, F + 2.35)]
    rechts = t.wand((W, 0), (W, L), F - .05, zt, .3, re, innen="taefer")
    hi = [(1.0, 2.0, F + 1.2, F + 2.2), (4.2, 5.2, F, F + 2.1), (12.6, 13.4, F + 1.4, F + 2.1)]
    hinten = t.wand((W, L), (-W, L), F - .05, zt, .3, hi, innen="taefer")
    li = [(4.6, 6.4, F + .85, F + 2.35), (7.8, 9.6, F + .85, F + 2.35)]
    links = t.wand((-W, L), (-W, 0), F - .05, zt, .3, li, innen="taefer")
    for w, ff in ((vorn, [fe[0], fe[1], fe[3], fe[4]]), (rechts, re), (links, li)):
        for f in ff:
            t.fenster(w, *f, laden="farbe_gruen")
    t.fenster(hinten, *hi[0], teile=2); t.fenster(hinten, *hi[2], teile=1)
    tuer(t, vorn, 7.15, 8.0, F, F + 2.25, "eiche_dunkel", True, 82, 1)
    tuer(t, vorn, 8.0, 8.85, F, F + 2.25, "eiche_dunkel", True, 0, -1)
    tuer(t, hinten, 4.2, 5.2, F, F + 2.1, "holz_alt")
    # Eckverband der Stämme
    for x in (-W, W):
        for y in (0, L):
            for k in range(15):
                z = F + .1 + k * .2
                t.rohr((x - .32, y + math.copysign(.0, y), z) if k % 2 else (x, y - .32, z), (x + .32, y, z) if k % 2 else (x, y + .32, z), .098, .098, "holz_balken", 12)
    # Giebel mit senkrechter Schalung, Dach
    ue, vo = 1.25, 2.3
    st = (first - zt) / W
    for y, sg in ((0.0, -1), (L, 1)):
        q = [(-W, y, zt), (W, y, zt), (0, y, first)]
        t.flaeche(q if sg < 0 else [q[1], q[0], q[2]], "holz_alt")
        y2 = y - sg * .15
        i.flaeche([(W, y2, zt), (-W, y2, zt), (0, y2, first)] if sg < 0 else [(-W, y2, zt), (W, y2, zt), (0, y2, first)], "taefer")
        t.klotz((0, y + sg * .04, zt), (2 * W + .3, .1, .22), "holz_balken", None, .01)
    for x in (-1.15, 1.15): # Giebelfenster
        t.klotz((x, -.05, zt + 1.15), (1.3, .08, 1.15), "holz_balken", None, .01)
        t.klotz((x, -.10, zt + 1.15), (1.14, .02, .99), "glas_dunkel", None, 0)
        t.klotz((x, -.115, zt + 1.15), (.05, .03, 1.0), "holz_balken", None, .003)
    t.klotz((0, -.12, zt + 2.25), (3.4, .07, .80), "holz_balken", None, .02)
    t.bild((0, -.165, zt + 2.25), 3.1, .74, "bild_huette")
    t.klotz((0, -1.52, zt + .10), (6.4, .06, .30), "holz_balken", None, .01) # Balkonbrüstung
    for k in range(3): # Blumenkastenbretter mit Schnee, Balkonboden
        t.klotz((0, -.30 - k * .42, zt - .06), (6.3, .41, .05), "holz_alt", None, .004)
    for k in range(43):
        t.klotz((-3.1 + k * .1476, -1.52, zt + .56), (.085, .03, .78), "holz_alt", None, .01)
    t.klotz((0, -1.52, zt + .97), (6.4, .09, .06), "holz_balken", None, .01)
    for x in (-3.1, 3.1):
        t.klotz((x, -.76, zt + .97), (.07, 1.5, .06), "holz_balken", None, .01)
        for k in range(10):
            t.klotz((x, -.12 - k * .145, zt + .5), (.03, .085, .9), "holz_alt", None, .01)
        t.balken((x, -.02, zt - 1.0), (x, -1.4, zt - .12), .14, .14, "holz_balken")
    for s in (-1, 1): # Dachflächen: Schalung, Sparren, Schnee
        u, o = V((s * (W + ue), 0, zt - ue * st)), V((0, 0, first))
        n = V((s * st, 0, 1)).normalized()
        for d, m, f in ((0.0, "taefer", 1), (.16, "holz_alt", -1)):
            q = [u + n * d + V((0, -vo, 0)), u + n * d + V((0, L + 1.2, 0)), o + n * d + V((0, L + 1.2, 0)), o + n * d + V((0, -vo, 0))]
            t.flaeche(q if s * f < 0 else q[::-1], m, [(0, 0), (L + 3.5, 0), (L + 3.5, 10), (0, 10)] if s * f < 0 else [(0, 10), (L + 3.5, 10), (L + 3.5, 0), (0, 0)])
        for y in (-vo, L + 1.2):
            t.balken(u + V((0, y, .04)), o + V((0, y, .06)), .06, .34, "holz_balken")
        t.balken(u + V((0, -vo, .05)), u + V((0, L + 1.2, .05)), .05, .24, "holz_balken")
        for k in range(12):
            y = -vo + .25 + k * (L + 2.95) / 11
            t.balken(u + V((-s * .02, y, -.07)), o + V((0, y, -.07)), .11, .17, "holz_balken", V((0, 1, 0)))
        a = u + n * .16
        b = o + n * .16
        if s < 0:
            t.schneedach([a + V((0, -vo, 0)), b + V((0, -vo, 0))], (0, L + 3.5, 0), .46, 3 + s)
        else:
            t.schneedach([a + V((0, L + 1.2, 0)), b + V((0, L + 1.2, 0))], (0, -L - 3.5, 0), .46, 3 + s)
        t.zapfen(u + V((0, -vo, -.02)), u + V((0, L + 1.2, -.02)), 46, 8 + s, .62)
    t.zug([V((0, y, first + .30 + .05 * math.sin(y))) for y in [-vo + .1 + k * (L + 3.3) / 16 for k in range(17)]], .42, "schnee_dach", 14, flach=.8)
    # Sichtbare Balkenlage innen: Zangen und Firstpfette
    i.balken((0, .15, first - .28), (0, L - .15, first - .28), .2, .26, "holz_balken")
    for y in (2.8, 5.5, 8.2):
        i.balken((-W + .15, y, zt + .06), (W - .15, y, zt + .06), .2, .24, "holz_balken")
        i.balken((0, y, zt + .1), (0, y, first - .3), .2, .2, "holz_balken")
        for s in (-1, 1):
            i.balken((s * 2.6, y, zt + .15), (0, y, zt + 1.7), .16, .16, "holz_balken")
    # Kamin außen: Naturstein
    t.klotz((-5.4, 9.2, 4.6), (1.1, 1.0, 4.6), "steinwand", None, .02)
    t.klotz((-5.4, 9.2, 6.95), (1.3, 1.2, .14), "beton", None, .02)
    t.huelle([ring(y, .55 * f, 6.98, 7.02 + .22 * f, 2.4, -5.4, 16) for y, f in ((8.68, .5), (8.8, .95), (9.2, 1), (9.6, .95), (9.72, .5))], "schnee_dach")
    # Terrasse mit Geländer und Stufe
    TT, TX = -7.0, 9.0
    for k in range(48):
        t.klotz((-TX + .19 + k * .3755, TT / 2, F - .06), (.368, -TT, .05), "holz_deck", None, .004)
    t.klotz((0, TT + .03, F - .25), (2 * TX, .06, .36), "holz_balken", None, .01)
    for x in (-TX, TX):
        t.klotz((x, TT / 2, F - .25), (.06, -TT, .36), "holz_balken", None, .01)
    def gel(a, b):
        a, b = V((*a, F)), V((*b, F))
        n = max(1, round((b - a).length / 1.6))
        for k in range(n + 1):
            p = a.lerp(b, k / n)
            t.klotz(p + V((0, 0, .5)), (.10, .10, 1.06), "holz_balken", None, .01)
            t.drehen([(.07, 0), (.09, .03), (.06, .09), (0, .11)], p + V((0, 0, 1.06)), "schnee_dach", 10)
        for z in (.38, .70, 1.0):
            t.balken(a + V((0, 0, z)), b + V((0, 0, z)), .045, .12, "holz_deck", V((0, 0, 1)))
    gel((-TX, TT), (-1.4, TT)); gel((1.4, TT), (TX, TT)); gel((-TX, TT), (-TX, -.2)); gel((TX, TT), (TX, -.2))
    for k in range(2):
        t.klotz((0, TT - .2 - k * .34, F - .19 - k * .16), (2.7, .36, .06), "holz_deck", None, .005)
        t.klotz((0, TT - .2 - k * .34, F - .45 - k * .16), (2.6, .30, .46), "holz_balken", None, .005)
    # --- Innen: Tresen mit Rückwand, Küche hinter der Wand
    i.klotz((4.2, 7.55, F + .54), (5.6, .62, 1.08), "holz_alt", None, .01)
    i.klotz((4.2, 7.50, F + 1.11), (5.8, .80, .06), "eiche", None, .012)
    i.klotz((1.3, 8.6, F + .54), (.62, 1.7, 1.08), "holz_alt", None, .01)
    i.klotz((1.25, 8.6, F + 1.11), (.78, 1.75, .06), "eiche", None, .012)
    i.zug([(1.4, 7.16, F + .22), (6.95, 7.16, F + .22)], .025, "messing", 12)
    for x in (1.6, 3.0, 4.4, 5.8, 6.8):
        i.rohr((x, 7.25, F + .22), (x, 7.16, F + .22), .012, .012, "messing", 8)
    rw = i.wand((7.7, 9.45), (.9, 9.45), F, zt + .0, .12, [(4.7, 5.8, F, F + 2.05)], "taefer", "putz")
    i.flaeche([(-W + .3, 8.2, zt + .01), (W - .3, 8.2, zt + .01), (W - .3, L - .3, zt + .01), (-W + .3, L - .3, zt + .01)][::-1], "taefer")
    rw2 = i.wand((.9, 9.45), (.9, L - .3), F, zt, .12, (), "putz", "putz")
    for z in (.95, 1.35, 1.75): # Flaschenregal
        i.klotz((5.7, 9.27, F + z), (3.1, .30, .035), "eiche_dunkel", None, .005)
        fl = ["flasche_gruen", "flasche_braun", "flasche_klar", "flasche_bernstein"]
        for k in range(30):
            if random.random() < .86:
                flasche(i, 4.25 + k * .1, 9.24 + random.uniform(-.05, .05), F + z + .018, random.choice(fl), random.uniform(.24, .33))
    i.klotz((5.7, 9.2, F + .46), (3.1, .44, .92), "eiche_dunkel", None, .008)
    for k in range(4):
        i.klotz((4.55 + k * .77, 8.975, F + .46), (.70, .02, .80), "eiche", None, .006)
        i.drehen([(0, 0), (.015, .0), (.012, .02), (0, .022)], (4.8 + k * .77, 8.96, F + .5), "messing", 10, Matrix.Rotation(math.pi / 2, 3, 'X'))
    i.klotz((4.0, 9.30, F + 1.0), (.10, .10, 2.0), "holz_balken", None, .01)
    i.bild((2.5, 9.30, F + 1.72), 1.0, 1.33, "bild_speisen")
    # Kaffeemaschine, Zapfhahn, Becher
    i.klotz((2.35, 7.62, F + 1.36), (.62, .44, .42), "chrom", None, .03)
    i.klotz((2.35, 7.46, F + 1.60), (.66, .5, .05), "kunststoff_schwarz", None, .015)
    for s in (-.15, .15):
        i.drehen([(.035, 0), (.035, .05), (0, .05)], (2.35 + s, 7.86, F + 1.33), "kunststoff_schwarz", 12)
        i.zug([(2.35 + s, 7.86, F + 1.34), (2.35 + s, 8.02, F + 1.31)], .012, "kunststoff_schwarz", 8)
    i.drehen([(.05, 0), (.04, .02), (.04, .38), (.055, .42), (.0, .46)], (4.1, 7.55, F + 1.14), "messing", 16)
    for s in (-.12, 0, .12):
        i.zug([(4.1 + s, 7.55, F + 1.50), (4.1 + s, 7.70, F + 1.50), (4.1 + s, 7.72, F + 1.44)], .012, "messing", 8)
        i.klotz((4.1 + s, 7.56, F + 1.58), (.022, .022, .13), "farbe_rot", None, .008)
    i.rohr((3.95, 7.55, F + 1.50), (4.25, 7.55, F + 1.50), .03, .03, "messing", 12)
    for k in range(9):
        becher(i, 2.12 + (k % 5) * .1, 7.42 + (k // 5) * .1, F + 1.625)
    for x, y, m in ((3.1, 7.3, "kakao"), (3.25, 7.36, "gluehwein"), (5.3, 7.3, "gluehwein"), (5.9, 7.35, "kakao"), (6.5, 7.3, "kakao")):
        becher(i, x, y, F + 1.14, m)
    ding("CashRegister_01", 6.6, 7.65, F + 1.14, 180, .55); ding("strawberry_chocolate_cake", 5.0, 7.5, F + 1.16, 20, 1.2); ding("carrot_cake", 4.65, 7.55, F + 1.16, 0, 1.2); ding("wicker_basket_01", 3.55, 7.55, F + 1.14, 0, 1)
    for k in range(5):
        ding("croissant", 3.46 + k * .045, 7.5 + (k % 2) * .08, F + 1.17 + .02 * (k % 2), k * 50, .9)
    for x in (2.6, 3.5, 5.0, 5.9):
        ding("bar_chair_round_01", x, 6.75, F, x * 90, 1)
    # Ofenecke
    i.klotz((-5.6, 9.4, F + .03), (2.5, 2.3, .06), "schieferboden", None, .01)
    i.wand((-4.2, L - .32), (-W + .3, L - .32), F, zt, .08, (), "steinwand", "steinwand", "steinwand")
    i.zug(bezier([(-5.5, 9.30, F + .85), (-5.5, 9.31, F + 1.5), (-5.5, 9.4, F + 2.4), (-5.4, 9.4, F + 3.2), (-5.4, 9.3, zt + .9)], 8), .075, "gusseisen", 18)
    ding("barrel_stove", -5.5, 9.45, F + .06, 180, 1.15)
    for r in range(5): # Holzstapel
        for k in range(9 - (r % 2)):
            c = V((-7.35 + k * .155 + (r % 2) * .078, 10.1, F + .15 + r * .135))
            i.rohr(c - V((0, .2, 0)), c + V((0, .2 + random.uniform(-.04, .04), 0)), .07, .068, "holz_fein", 9)
    ding("wooden_axe", -5.95, 10.35, F + .28, 0, 1); ding("wooden_bucket_01", -4.75, 10.1, F + .06, 30, .9); ding("wooden_lantern_01", -4.4, 9.2, F, 0, .9)
    bank(i, -7.2, 7.4, 2.0, F, True, 90, "wolle_rot"); bank(i, -5.4, 7.1, 1.7, F, False, 180, "wolle_natur")
    fell(i, -5.7, 8.05, F + .005, 80, 1.25)
    # Tische und Bänke; Sitze für Gäste [x, y, Blickrichtung Grad]
    for x, y, l, tuch in ((-5.9, 2.0, 2.2, "wolle_rot"), (-5.9, 4.7, 2.2, "wolle_natur"), (-1.9, 5.0, 2.2, "wolle_rot"), (5.9, 2.0, 2.2, "wolle_natur"), (5.9, 4.7, 2.2, "wolle_rot"), (2.2, 3.7, 1.9, "wolle_natur")):
        tisch(i, x, y, l, .85, F)
        bank(i, x, y + .72, l, F, True, 0, tuch); bank(i, x, y - .72, l, F, True, 180, tuch)
        i.klotz((x, y, F + .764), (l * .62, .34, .006), tuch, None, .002)
        D["sitze"] += [[x - .5, y + .70, 180], [x + .5, y + .70, 180], [x - .5, y - .70, 0], [x + .5, y - .70, 0]]
        for k in range(4):
            sx, sy = (-.5 if k % 2 else .5), (-.26 if k < 2 else .26)
            if random.random() < .8:
                becher(i, x + sx + random.uniform(-.12, .12), y + sy, F + .765, random.choice(["kakao", "gluehwein"]))
            if random.random() < .6: # Teller mit Suppe
                i.drehen([(.05, 0), (.10, .012), (.125, .03), (.12, .032), (.09, .018)], (x + sx, y + sy * .75, F + .765), "porzellan", 20)
                i.drehen([(0, .021), (.093, .021)], (x + sx, y + sy * .75, F + .765), "gluehwein", 18, None, False)
        i.drehen([(.03, 0), (.045, .02), (.04, .11), (.03, .13), (.035, .15), (.028, .15)], (x, y, F + .768), "farbe_weiss", 14)
        for q in range(4):
            i.klotz((x + .02 * (q - 1.5), y + .01 * (q % 2), F + .92), (.006, .012, .10), "chrom", None, .002)
    ding("wooden_bowl_01", 2.2, 3.7, F + .768, 0, .8)
    # Teppiche und Schmuck
    teppich(i, 0, 2.3, 2.1, 3.2, F)
    teppich(i, -1.9, 3.1, 2.4, 1.7, F, 90)
    i.klotz((0, .75, F + .012), (1.6, .9, .02), "gummi", None, .004)
    for x, y, g in ((-1.9, 6.8, 40),):
        fell(i, x, y, F + .004, g, 1.1)
    ding("bull_head", 0, 5.36, zt + .55, 180, 1.15)
    ding("mantel_clock_01", -4.9, 10.45, F + 1.6, 180, 1.3); i.klotz((-5.0, 10.45, F + 1.57), (1.5, .24, .06), "holz_balken", None, .01)
    for x, y, z, g, n in ((-7.68, 2.6, 1.65, 90, "hanging_picture_frame_01"), (-7.68, 3.35, 1.6, 90, "hanging_picture_frame_02"), (7.68, 7.0, 1.7, -90, "hanging_picture_frame_01"), (7.68, 1.05, 1.7, -90, "hanging_picture_frame_03")):
        ding(n, x, y, F + z, g, 1)
    for k, (x, y, g) in enumerate(((-7.67, 1.5, 90), (7.67, 7.75, -90), (-2.05, .335, 180))): # Plakate
        i.bild((x, y, F + 1.65), .62, .88, "bild_plakat_%d" % k, g)
    alt = ski(1.9)
    for s, a in ((-1, 24), (1, -24)): # gekreuzte alte Ski über dem Tresen
        i.kopie(alt, T(3.0, 9.27 - .02 * s, F + 2.62) @ RY(90 + a) @ RX(90) @ T(0, 0, 0) @ Matrix.Rotation(0, 4, 'X'), None, streifen(3 + s))
    ding("dartboard", -7.66, .75, F + 1.73, 90, 1)
    # Garderobe mit Helmen und Jacken neben der Tür
    i.klotz((2.35, .38, F + 1.75), (1.9, .05, .16), "eiche_dunkel", None, .008)
    for k in range(7):
        x = 1.55 + k * .27
        i.zug([(x, .41, F + 1.74), (x, .50, F + 1.72), (x, .52, F + 1.77)], .008, "messing", 6)
        if k in (0, 2, 3, 5):
            i.huelle([ring(y, w, F + z0, F + 1.74, 2.4, x, 14) for y, w, z0 in ((.40, .10, 1.05), (.44, .17, .98), (.50, .18, .97), (.56, .10, 1.05))][::-1], ["farbe_rot", "x", "farbe_tuerkis", "farbe_gelb", "x", "farbe_blau"][k])
        elif k in (1, 6):
            i.kopie(helm(), T(x, .52, F + 1.62) @ RZ(180), {"farbe_schwarz": "farbe_" + ["", "weiss", "", "", "", "", "orange"][k]})
    # WC-Tür links hinten, Feuerlöscher, Funkgerät, Kalender
    wc = i.wand((-1.6, 8.4), (-4.1, 8.4), F, zt, .1, [(.7, 1.55, F, F + 2.05)], "taefer", "putz")
    i.wand((-1.6, L - .3), (-1.6, 8.4), F, zt, .1, (), "taefer", "putz"); i.wand((-4.1, 8.4), (-4.1, L - .3), F, zt, .1, (), "taefer", "putz")
    tuer(i, wc, .7, 1.55, F, F + 2.05, "eiche", False, 0, 1)
    ding("korean_fire_extinguisher_01", -1.35, 8.15, F, 0, .8)
    ding("standing_chalkboard_01", 1.9, -1.3, F, 25, .85)
    for x, y in ((-4.0, 3.3), (4.0, 3.3), (-4.6, 6.6), (4.2, 6.6), (0, 3.3)):
        ding("lantern_chandelier_01", x, y, F + 2.95 + (.4 if x == 0 else .0), x * 40, .9)
        i.rohr((x, y, F + 2.95), (x, y, first - abs(x) * st - .1), .008, .008, "gusseisen", 6)
        D["lampen"].append([x, y, F + 2.2, 6.5, 1.5])
    D["lampen"] += [[-5.5, 8.7, F + .6, 4.5, 1.6], [4.2, 8.5, F + 2.4, 5.0, 1.4]]
    # Außen: Skiständer, Holzstapel unter dem Vordach, Wandlaternen
    for x in (-3.6, 3.6):
        t.klotz((x, -.12, F + 2.0), (.10, .14, .22), "gusseisen", None, .01)
        t.klotz((x, -.24, F + 1.92), (.15, .15, .24), "leucht_warm", None, .01)
        t.drehen([(.13, 0), (.02, .10), (0, .12)], (x, -.24, F + 2.05), "gusseisen", 4)
    for r in range(8):
        for k in range(22 - (r % 2)):
            c = V((W + .35, 7.0 + k * .165 + (r % 2) * .08, .12 + r * .145))
            t.rohr(c - V((.02, 0, 0)), c + V((.42 + random.uniform(-.03, .03), 0, 0)), .077, .074, "holz_fein", 8)
    t.klotz((W + .55, 8.75, 1.42), (.6, 3.9, .05), "holz_alt", Matrix.Rotation(math.radians(8), 3, 'Y'), .005)
    t.huelle([ring(y, .30, 1.42, 1.60, 2.6, W + .56, 16) for y in (6.85, 7.0, 8.7, 10.5, 10.65)][::-1], "schnee_dach")
    D["masse"] = [W, L, F, H]


def verleih():
    random.seed(9)
    t, i = Modell("verleih"), Modell("verleih_innen")
    D = DATEN["verleih"] = {"dinge": [], "lampen": [], "sitze": []}
    ding = lambda *a: D["dinge"].append(list(a))
    F, W, L, H = .22, 8.0, 9.0, 3.3
    zt = F + H
    t.wand((-W, 0), (W, 0), -1, F, .4, (), "beton", "beton", "beton"); t.wand((W, 0), (W, L), -1, F, .4, (), "beton", "beton", "beton")
    t.wand((W, L), (-W, L), -1, F, .4, (), "beton", "beton", "beton"); t.wand((-W, L), (-W, 0), -1, F, .4, (), "beton", "beton", "beton")
    i.flaeche([(-W + .28, .28, F), (W - .28, .28, F), (W - .28, L - .28, F), (-W + .28, L - .28, F)], "holz_deck")
    for x, y, bb, ll in ((0, 3.2, 2.0, 5.6), (-3.0, 4.95, 7.6, 1.5), (5.4, 5.5, 3.2, 1.3)): # Gummiläufer für Skischuhe
        i.klotz((x, y, F + .006), (bb, ll, .012), "gummiboden", None, .003)
    fe = [(.7, 4.0, F + .45, F + 2.65), (4.5, 6.2, F + .45, F + 2.65), (6.9, 9.1, F, F + 2.4), (9.8, 11.5, F + .45, F + 2.65), (12.0, 15.3, F + .45, F + 2.65)]
    vorn = t.wand((-W, 0), (W, 0), F, zt, .28, fe, "holz_alt", "taefer")
    re = [(1.2, 3.4, F + .9, F + 2.4), (5.4, 7.6, F + 1.5, F + 2.4)]
    rechts = t.wand((W, 0), (W, L), F, zt, .28, re, "holz_alt", "putz")
    hinten = t.wand((W, L), (-W, L), F, zt, .28, [(11.5, 12.6, F, F + 2.1)], "holz_alt", "putz")
    links = t.wand((-W, L), (-W, 0), F, zt, .28, [(5.6, 7.8, F + .9, F + 2.4)], "holz_alt", "putz")
    for f, n in ((fe[0], 3), (fe[1], 2), (fe[3], 2), (fe[4], 3)):
        t.fenster(vorn, *f, "blech_anthrazit", n, 0)
    for w, ff in ((rechts, re), (links, [(5.6, 7.8, F + .9, F + 2.4)])):
        for f in ff:
            t.fenster(w, *f, "blech_anthrazit", 2, 0)
    tuer(t, vorn, 6.9, 8.0, F, F + 2.4, "blech_anthrazit", True, 85, 1); tuer(t, vorn, 8.0, 9.1, F, F + 2.4, "blech_anthrazit", True, 0, -1)
    tuer(t, hinten, 11.5, 12.6, F, F + 2.1, "blech_grau")
    # Natursteinpfeiler, Leuchtkasten, Pultdach nach hinten fallend
    for x in (-W - .08, W + .08):
        t.klotz((x, -.02, zt / 2), (.55, .55, zt + .0), "steinwand", None, .02)
    t.klotz((0, -.12, F + 2.98), (9.2, .22, .92), "blech_anthrazit", None, .02)
    t.bild((0, -.235, F + 2.98), 5.6, .84, "bild_verleih")
    for x in (-3.4, -1.7, 0, 1.7, 3.4):
        t.zug([(x, -.2, F + 3.44), (x, -.45, F + 3.52), (x, -.52, F + 3.46)], .012, "stahl_dunkel", 8)
        t.drehen([(.07, -.1), (.03, 0), (0, .01)], (x, -.54, F + 3.45), "blech_anthrazit", 14, Matrix.Rotation(math.radians(-30), 3, 'X'))
        t.drehen([(0, -.095), (.055, -.095)], (x, -.54, F + 3.45), "leucht_warm", 14, Matrix.Rotation(math.radians(-30), 3, 'X'), False)
    hv, hh, vu, hu = zt + 1.35, zt + .12, -2.2, L + .9 # Dachhöhe vorn, hinten, Überstände
    z = lambda y: hv + (hh - hv) * (y - 0) / L
    t.flaeche([(-W, 0, zt), (W, 0, zt), (W, 0, z(0)), (-W, 0, z(0))], "holz_alt"); t.flaeche([(W, L, zt), (-W, L, zt), (-W, L, z(L)), (W, L, z(L))], "holz_alt")
    for s in (-1, 1):
        q = [(s * W, 0, zt), (s * W, L, zt), (s * W, L, z(L)), (s * W, 0, z(0))]
        t.flaeche(q if s > 0 else q[::-1], "holz_alt")
    UX = W + .9
    q = [V((-UX, vu, z(vu))), V((UX, vu, z(vu))), V((UX, hu, z(hu))), V((-UX, hu, z(hu)))]
    t.flaeche(q[::-1], "holz_fein"); t.flaeche([p + V((0, 0, .22)) for p in q], "trapezblech")
    for a, b in ((0, 1), (1, 2), (2, 3), (3, 0)):
        t.balken(q[a] + V((0, 0, .11)), q[b] + V((0, 0, .11)), .05, .26, "blech_anthrazit", fase=.006)
    for k in range(13):
        x = -UX + .3 + k * (2 * UX - .6) / 12
        t.balken((x, vu + .05, z(vu) - .10), (x, .1, z(0) - .10), .10, .20, "holz_balken")
    for x in (-W + .3, -2.6, 2.6, W - .3):
        t.klotz((x, vu + .35, z(vu) / 2 - .1), (.18, .18, z(vu) - .1), "holz_balken", None, .01)
        t.klotz((x, vu + .35, .1), (.34, .34, .3), "beton", None, .01)
    t.schneedach([q[0] + V((0, 0, .24)), q[3] + V((0, 0, .24))], (2 * UX, 0, 0), .42, 5)
    t.zapfen(q[0] + V((0, 0, .02)), q[1] + V((0, 0, .02)), 50, 6, .45)
    # Vorplatz unter dem Dach: Holzrost
    for k in range(6):
        t.klotz((0, -.22 - k * .36, .10), (2 * W + .8, .345, .09), "holz_deck", None, .005)
    # --- Innen: Decke mit Balken und Leuchten
    i.flaeche([(-W + .28, .28, zt), (W - .28, .28, zt), (W - .28, L - .28, zt), (-W + .28, L - .28, zt)][::-1], "taefer")
    for y in (1.6, 3.6, 5.6, 7.6):
        i.klotz((0, y, zt - .09), (2 * W - .56, .14, .18), "holz_balken", None, .008)
    for x in (-5.4, -1.8, 1.8, 5.4):
        for y in (2.6, 6.2):
            i.klotz((x, y, zt - .42), (1.5, .16, .05), "blech_anthrazit", None, .01); i.klotz((x, y, zt - .45), (1.4, .12, .02), "leucht_weiss", None, .004)
            for s in (-.6, .6):
                i.rohr((x + s, y, zt - .4), (x + s, y, zt), .004, .004, "stahl_dunkel", 5)
            D["lampen"].append([x, y, zt - .8, 5.5, 1.1])
    # Skiregale an der linken und der Rückwand, zwei Ständer im Raum
    sk, sb, st = ski(1.68, False), board(), stock()
    def reihe(M, n, abstand=.115, boards=False):
        """n Paar Ski aufrecht, M: Ursprung am Boden links, Rückwand bei +y"""
        lang = n * abstand
        for z0 in (.12, 1.05):
            i.klotz(M @ V((lang / 2, .02, z0)), (lang + .1, .06, .07), "stahl_dunkel", M.to_3x3(), .006)
        i.klotz(M @ V((lang / 2, -.12, .05)), (lang + .1, .36, .06), "holz_fein", M.to_3x3(), .006)
        for k in range(n):
            if random.random() < .08:
                continue
            m = random.randrange(8)
            l = random.uniform(.88, 1.06)
            for s in (0, 1):
                N = M @ T(k * abstand + .05, -.12 + s * .055, .09 + .79 * l) @ RX(-5) @ RZ(180 if s else 0) @ RX(90) @ Matrix.Scale(l, 4)
                i.kopie(sk, N, None, streifen(m))
    reihe(T(-W + .42, 7.9, F) @ RZ(-90), 40) # links
    reihe(T(-5.6, L - .36, F), 34); reihe(T(.9, L - .36, F), 24)
    for x0 in (-5.4,):
        for sgn in (0, 180):
            M = T(x0 + (0 if not sgn else 1.9), 3.1 + (.18 if not sgn else -.18), F) @ RZ(sgn)
            reihe(M, 16)
        for s in (-.06, 1.96):
            i.klotz((x0 + s, 3.1, F + .85), (.06, .5, 1.7), "holz_balken", None, .01)
        i.klotz((x0 + .95, 3.1, F + 1.72), (2.1, .55, .04), "eiche", None, .008)
    for k in range(6): # Helme auf dem Ständer
        i.kopie(helm(), T(-5.2 + k * .33, 3.1, F + 1.82) @ RZ(180), {"farbe_schwarz": "farbe_" + random.choice(["weiss", "rot", "blau", "schwarz", "tuerkis", "orange"])})
    for k in range(9): # Snowboards an der rechten Rückwand
        i.kopie(sb, T(4.35 + k * .36, L - .42, F + .92) @ RZ(8) @ RX(82), None, (lambda m: lambda n, u, v: (u * .96 + m * .25, v) if n == "bild_ski" else (u, v))(k % 4))
    i.klotz((5.8, L - .33, F + .10), (3.5, .30, .08), "holz_fein", None, .008); i.klotz((5.8, L - .30, F + 1.30), (3.5, .05, .08), "stahl_dunkel", None, .006)
    # Schuhregal rechts: fünf Böden mit Schuhpaaren
    for k in range(6):
        i.klotz((W - .52, 4.45, F + .10 + k * .43), (.44, 2.9, .03), "eiche", None, .005)
    for y in (3.0, 4.45, 5.9):
        i.klotz((W - .52, y, F + 1.2), (.44, .035, 2.3), "eiche", None, .005)
    vor = [schuh("farbe_" + a, "farbe_" + b) for a, b in (("schwarz", "weiss"), ("weiss", "schwarz"), ("rot", "schwarz"), ("blau", "weiss"), ("schwarz", "gelb"), ("grau", "tuerkis"))]
    for r in range(5):
        for k in range(8):
            y = 3.16 + k * .175 + (.10 if k > 3 else 0) + (k // 4) * .73 - (k // 4) * .7 + (k > 3) * .02
            y = (3.17 + k * .34) if k < 4 else (4.62 + (k - 4) * .34)
            if random.random() < .9:
                v = random.choice(vor)
                for s in (-.062, .062):
                    i.kopie(v, T(W - .50, y + s + .02, F + .118 + r * .43) @ RZ(90))
    # Anprobebänke in der Mitte mit Teppich, Schuhe davor
    teppich(i, 3.1, 3.3, 2.8, 4.0, F, 90)
    for y, g in ((3.0, 180), (3.55, 0)):
        bank(i, 3.0, y, 2.4, F, False, g, "wolle_natur" if g else "wolle_rot")
        D["sitze"] += [[2.4, y, g + 180 - 180], [3.5, y, g]]
    for x, y, g in ((2.0, 2.35, 200), (2.17, 2.38, 175), (4.0, 4.25, 20), (4.2, 4.2, -10), (3.0, 2.4, 160)):
        i.kopie(random.choice(vor), T(x, y, F + .017) @ RZ(g))
    # Theke mit Kasse und Bildschirm, Werkstatt dahinter
    i.klotz((-1.7, 6.55, F + .50), (3.4, .62, 1.0), "holz_alt", None, .01); i.klotz((-1.7, 6.53, F + 1.03), (3.6, .76, .06), "eiche", None, .012)
    i.klotz((-1.7, 6.215, F + .52), (3.4, .02, .22), "blech_rot", None, .003)
    ding("CashRegister_01", -.6, 6.6, F + 1.06, 180, .5)
    i.klotz((-1.9, 6.62, F + 1.24), (.52, .03, .33), "kunststoff_schwarz", Matrix.Rotation(math.radians(8), 3, 'X'), .008); i.klotz((-1.9, 6.67, F + 1.10), (.10, .10, .12), "kunststoff_schwarz", None, .01)
    i.flaeche([(-1.66, 6.644 + .02, F + 1.10), (-2.14, 6.664, F + 1.10), (-2.14, 6.624, F + 1.39), (-1.66, 6.624, F + 1.39)], "bild_monitor", [(0, 0), (1, 0), (1, 1), (0, 1)])
    for k in range(7): # Brillen und Handschuhe in der Auslage
        i.kopie(helm("farbe_schwarz"), T(-3.25 + k * .0, 6.4, F + 1.2) @ RZ(180), {"farbe_schwarz": "farbe_weiss"}) if k == 0 else None
    for k, f in enumerate(("rot", "blau", "schwarz", "gelb", "tuerkis")):
        i.huelle([ring(y, w, F + 1.06, F + 1.06 + z, 2.4, -2.9 + k * .16, 12) for y, w, z in ((6.32, .03, .03), (6.36, .055, .05), (6.46, .06, .055), (6.52, .045, .06), (6.58, .05, .05))][::-1], "farbe_" + f)
    i.klotz((-6.3, 5.3, F + .44), (.0001, .0001, .0001), "eiche", None, 0)
    i.klotz((-4.6, 6.6, F + .86), (1.9, .7, .06), "eiche_dunkel", None, .01) # Werkbank
    for sx in (-5.4, -3.8):
        for sy in (6.35, 6.85):
            i.klotz((sx, sy, F + .42), (.09, .09, .84), "holz_balken", None, .008)
    i.klotz((-4.6, 6.6, F + .22), (1.7, .6, .03), "holz_fein", None, .005)
    ding("bench_vice_01", -5.2, 6.4, F + .98, 180, 1); ding("metal_toolbox", -4.7, 6.65, F + .92, 170, 1); ding("tool_cart", -5.0, 5.5, F, 180, .85); ding("small_lpg_tank", -3.7, 5.9, F, 0, .9)
    i.kopie(ski(1.7), T(-4.3, 6.42, F + .92) @ RZ(82) , None, streifen(5))
    ding("cardboard_box_01", -5.1, 6.6, F + .25, 10, .9); ding("cardboard_box_01", -4.4, 6.6, F + .25, -20, .9)
    # Stöcke in Körben, Schlitten, Plakate, Preistafel
    for x, y in ((.45, 7.9), (.45, 7.3)):
        i.klotz((x, y, F + .3), (.42, .42, .6), "holz_fein", None, .02)
        for k in range(12):
            i.kopie(st, T(x + random.uniform(-.14, .14), y + random.uniform(-.14, .14), F + .55) @ RX(random.uniform(-7, 7)) @ RY(random.uniform(-7, 7)) @ RX(180) @ T(0, 0, -1.1) @ T(0, 0, 0))
    i.bild((-.1, 6.0 + 2.72, F + 2.35), .001, .001, "bild_preise")
    i.bild((-3.6, L - .30, F + 2.65), 3.2, .62, "bild_banner"); i.bild((2.9, L - .30, F + 2.55), .75, 1.0, "bild_preise")
    for k, x in enumerate((-7.7, -7.7)):
        i.bild((x, 1.0 + k * .8, F + 1.9), .62, .88, "bild_plakat_%d" % k, 90)
    i.bild((7.7, 6.9, F + .95 + .2), .9, .6, "bild_pistenplan", -90); i.bild((7.7, 1.2 + -.4, F + 1.7), .62, .88, "bild_plakat_2", -90)
    ding("korean_fire_extinguisher_01", 1.6, .55, F, 180, .8); ding("throw_pillows_01", 4.6, .75, F + .5, 20, .6)
    # Schaufenster: Podest mit Ski und Rucksack
    for x0, b in ((-5.65, 3.1), (5.65, 3.1)):
        i.klotz((x0, .72, F + .2), (b, .8, .4), "eiche", None, .01)
        i.klotz((x0, .72, F + .405), (b - .1, .7, .02), "tuch_weiss", None, .008)
        for k in range(5):
            i.kopie(ski(1.62), T(x0 - b / 2 + .35 + k * .24, .86, F + 1.18) @ RX(-9) @ RX(90), None, streifen((k * 3 + 1) % 8))
        for k in range(3):
            i.kopie(vor[(k + 2) % 6], T(x0 + .25 + k * .38, .62, F + .418) @ RZ(150 + k * 20))
        i.kopie(helm(), T(x0 + 1.32, .70, F + .55) @ RZ(160), {"farbe_schwarz": "farbe_rot"})
    # Außen am Haus: Skiständer mit Ski, Banner
    D["masse"] = [W, L, F, H]


if __name__ == "__main__":
    leer()
    huette(); verleih()
    aus(sys.argv[1])
    json.dump(DATEN, open(sys.argv[1].replace(".glb", ".json"), "w"))
