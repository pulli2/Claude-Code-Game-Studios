"""Anlagen des Stützpunkts als einzelne Modelle. Aufruf: python3 anlagen.py <ziel> <name>
Jede Funktion baut ein Modell; Front nach -y (in Godot +z), Boden bei z = 0."""
from bau_kit import *


def wache():
    """Wachhaus am Tor: 7 x 4,6 m, Fensterband, Tresen, Dachüberstand über der Fahrspur."""
    k = Bau('wache')
    k.gruppe('haus')
    z, h, x0, x1, y1 = .18, 2.95, -3.5, 3.5, 4.6
    k.oelsockel = [(z, z + .9)]
    k.box(x0 - .25, -.25, -.3, x1 + .25, y1 + .25, z - .02, 'b_beton_glatt', .02)
    k.flaeche([(x0, 0, z), (x1, 0, z), (x1, y1, z), (x0, y1, z)], 'b_linol')
    f = lambda a, b: (a, b, z + .95, z + 2.25)
    m = k.wand((x0, 0), (x1, 0), z - .02, h + .1, .24, [f(.35, 2.1), f(2.3, 4.7), f(4.9, 6.65)], 'b_putz_oliv', 'b_wand')
    for q in ((.35, 2.1), (2.3, 4.7), (4.9, 6.65)):
        k.fenster(m, *q, z + .95, z + 2.25, .1, 'b_stahl_dunkel', 2 if q[1] - q[0] > 2 else 1)
    m = k.wand((x1, 0), (x1, y1), z - .02, h + .1, .24, [f(.35, 2.3), (2.9, 3.9, z, z + 2.15)], 'b_putz_oliv', 'b_wand')
    k.fenster(m, .35, 2.3, z + .95, z + 2.25, .1, 'b_stahl_dunkel', 2); k.tuer(m, 2.9, 3.9, z, z + 2.15, .1, 'b_stahl_gruen', 80)
    m = k.wand((x1, y1), (x0, y1), z - .02, h + .1, .24, [(1.0, 2.2, z + 1.5, z + 2.25)], 'b_putz_oliv', 'b_wand')
    k.fenster(m, 1.0, 2.2, z + 1.5, z + 2.25, .1, 'b_stahl_dunkel', 2, gitter=True)
    m = k.wand((x0, y1), (x0, 0), z - .02, h + .1, .24, [f(2.3, 4.25)], 'b_putz_oliv', 'b_wand')
    k.fenster(m, 2.3, 4.25, z + .95, z + 2.25, .1, 'b_stahl_dunkel', 2)
    k.flaeche([(x0, y1, h), (x1, y1, h), (x1, 0, h), (x0, 0, h)], 'b_decke')
    k.box(x0 - .7, -1.5, h + .06, x1 + .7, y1 + .5, h + .30, 'b_beton_glatt', .02); k.box(x0 - .75, -1.55, h + .26, x1 + .75, y1 + .55, h + .34, 'b_stahl', .01)
    k.flaeche([(x0 - .6, -1.4, h + .345), (x1 + .6, -1.4, h + .345), (x1 + .6, y1 + .4, h + .345), (x0 - .6, y1 + .4, h + .345)], 'b_bitumen')
    for x in (-2.2, 0, 2.2):
        k.box(x - .62, 2.0, h - .10, x + .62, 2.2, h, 'innenlicht', .01, klein=True)
        k.box(x - .3, -1.0, h + .02, x + .3, -.8, h + .07, 'innenlicht', .01, klein=True)
    # Innen: Tresen, Funk, Monitore, Schlüsselkasten
    k.box(x0 + .26, .28, z + .74, x1 - .3, .95, z + .79, 'b_holz', .01); k.box(x0 + .26, .86, z, x1 - .3, .90, z + .74, 'b_stahl_gruen', .006)
    for x in (-2.4, -1.6, .2):
        k.box(x - .30, .40, z + .96, x + .30, .44, z + 1.32, 'b_schwarz', .01); k.box(x - .28, .438, z + .98, x + .28, .444, z + 1.30, 'display_bild', .002); k.box(x - .05, .36, z + .79, x + .05, .42, z + .98, 'b_schwarz', .006); k.box(x - .12, .32, z + .79, x + .12, .50, z + .805, 'b_schwarz', .004)
    k.box(1.2, .35, z + .79, 1.75, .75, z + 1.02, 'b_stahl_gruen', .015); k.dreh_([(.03, 0), (.03, .02), (0, .024)], 'b_schwarz', n=14, m=at(1.35, .752, z + .9) @ rot(-90, 0, 0), klein=True); k.box(1.45, .75, z + .86, 1.70, .756, z + .98, 'display_bild', .002)
    k.box(-2.2, y1 - .36, z + 1.35, -1.2, y1 - .25, z + 2.05, 'b_stahl_gruen', .01) if False else k.box(.3, y1 - .34, z + 1.2, 1.5, y1 - .25, z + 2.1, 'b_stahl_gruen', .01)
    k.box(-3.1, y1 - .8, z, -1.9, y1 - .3, z + 1.95, 'b_stahl_gruen', .012); k.box(-2.51, y1 - .806, z + .05, -2.49, y1 - .8, z + 1.9, 'b_schwarz', 0)
    k.schrift("WACHE", at(0, -1.505, h + .15) @ rot(90, 0, 0), .15, 'b_stahl_weiss')
    k.box(-3.3, -.06, 1.35, -3.24 + .35, -.01, 1.9, 'b_stahl_weiss', .006) if False else None
    k.rohr([(3.6, 4.4, h + .3), (3.6, 4.4, h + 4.2)], .025, 'b_stahl', n=10, rund=0); k.antenne((-3.2, 4.2, h + .34), 2.4)
    # Klimagerät außen an der Rückwand
    k.box(-3.1, y1 + .06, 1.9, -2.2, y1 + .36, 2.5, 'b_stahl_weiss', .02); k.dreh_([(.23, 0), (.23, .012), (0, .012)], 'b_stahl_dunkel', n=28, m=at(-2.78, y1 + .355, 2.2) @ rot(-90, 0, 0), zu=False, klein=True)
    for x in (-3.0, -2.3):
        k.box(x - .02, y1, 1.84, x + .02, y1 + .36, 1.90, 'b_stahl_dunkel', .004)
    return k


def turm():
    """Wachturm: Stahlfachwerk, Kanzel mit Rundumfenstern auf 7,5 m, Leiter mit Rückenschutz, Suchscheinwerfer."""
    k = Bau('turm')
    k.gruppe('turm')
    H, b, bo = 7.5, 1.9, 1.35
    X = lambda z: b + (bo - b) * z / H
    for sx in (-1, 1):
        for sy in (-1, 1):
            k.box(sx * b - .45, sy * b - .45, -.4, sx * b + .45, sy * b + .45, .22, 'b_beton_glatt', .02)
            k.traeger((sx * b, sy * b, .2), (sx * bo, sy * bo, H), .18, .18, 'b_stahl_gruen', hoch=(1, 0, 0))
            k.box(sx * b - .2, sy * b - .2, .22, sx * b + .2, sy * b + .2, .25, 'b_stahl_gruen', .004)
            for d in (-.14, .14):
                k.bolzen((sx * b + d, sy * b + d, .25), r=.02, h=.03, mat='b_blank')
    Z = [.6, 2.9, 5.2, H - .15]
    for z in Z:
        a = X(z)
        for p, q in (((-a, -a), (a, -a)), ((a, -a), (a, a)), ((a, a), (-a, a)), ((-a, a), (-a, -a))):
            k.box(-.0, -.04, -.04, (Vector(q) - Vector(p)).length, .04, .04, 'b_stahl_gruen', .004, m=at(*p, z) @ rot(0, 0, math.degrees(math.atan2(q[1] - p[1], q[0] - p[0]))))
    for z0, z1 in zip(Z, Z[1:]):
        for ((ax, ay), (cx, cy)) in (((-1, -1), (1, -1)), ((1, -1), (1, 1)), ((1, 1), (-1, 1)), ((-1, 1), (-1, -1))):
            for u, v in ((z0, z1), (z1, z0)):
                k.rohr([(ax * X(u), ay * X(u), u), (cx * X(v), cy * X(v), v)], .022, 'b_stahl_gruen', n=7, rund=0)
    # Bühne
    p = 2.15
    k.box(-p, -p, H, p, p, H + .07, 'b_riffel', .006)
    for y in (-1.3, 0, 1.3):
        k.traeger((-p, y, H - .09), (p, y, H - .09), .16, .1)
    k.gelaender([(-p + .04, -p + .04, H + .07), (p - .04, -p + .04, H + .07), (p - .04, p - .04, H + .07), (-p + .9, p - .04, H + .07)], mat='b_stahl_gruen'); k.gelaender([(-p + .04, p - .04, H + .07), (-p + .04, -p + .04, H + .07)], mat='b_stahl_gruen')
    # Kanzel 2,6 x 2,6 m
    c, z = 1.3, H + .07
    ec = [(-c, -c), (c, -c), (c, c), (-c, c)]
    for i in range(4):
        a, d = ec[i], ec[(i + 1) % 4]
        o = [(.12, 2 * c - .12, z + 1.05, z + 2.05)]
        if i == 2:
            o = [(.12, 1.45, z + 1.05, z + 2.05), (1.65, 2.45, z, z + 2.05)]
        m = k.wand(a, d, z, z + 2.3, .06, o, 'b_blech', 'b_holz')
        for q in o:
            if q[2] > z + .5:
                k.fenster(m, *q, .0, 'b_stahl_gruen', 3 if q[1] - q[0] > 2 else 2, False)
        if i == 2:
            k.tuer(m, 1.65, 2.45, z, z + 2.05, .0, 'b_stahl_gruen', 25)
    k.flaeche([(-c, c, z + 2.28), (c, c, z + 2.28), (c, -c, z + 2.28), (-c, -c, z + 2.28)], 'b_holz')
    zt = z + 2.3
    e = 2.05
    k.huelle([(sx * e, sy * e, zt) for sx in (-1, 1) for sy in (-1, 1)] + [(sx * e, sy * e, zt + .07) for sx in (-1, 1) for sy in (-1, 1)] + [(0, 0, zt + .75)], 'b_dach', .01)
    k.antenne((0, 0, zt + .7), 1.6)
    k.box(-.9, -1.15, z + .72, .9, -.75, z + .76, 'b_holz', .006)
    k.box(-.35, -1.05, z + .76, 0, -.85, z + .96, 'b_stahl_gruen', .01)
    # Leiter
    for x in (-1.95, -1.50):
        k.rohr([(x, p + .16, .0), (x, p + .16, H + 1.15)], .022, 'b_stahl', n=8, rund=0)
    for i in range(27):
        k.rohr([(-1.95, p + .16, .3 + i * .28), (-1.50, p + .16, .3 + i * .28)], .012, 'b_stahl', n=6, rund=0)
    for i in range(6):
        zz = 2.5 + i * 1.0
        k.rohr([(-1.95, p + .16, zz), (-2.05, p + .5, zz), (-1.72, p + .85, zz), (-1.40, p + .5, zz), (-1.50, p + .16, zz)], .012, 'b_stahl', n=6, rund=4)
    for x, y in ((-2.0, p + .5), (-1.72, p + .77), (-1.44, p + .5)):
        k.rohr([(x, y, 2.5), (x, y, 7.5)], .009, 'b_stahl', n=6, rund=0)
    # Suchscheinwerfer
    k.gruppe('scheinwerfer', (1.6, -1.75, z + 1.45))
    k.rohr([(1.6, -1.75, z), (1.6, -1.75, z + 1.2)], .03, 'b_stahl_dunkel', n=10, rund=0)
    k.rohr([(1.33, -1.75, z + 1.5), (1.33, -1.75, z + 1.2), (1.87, -1.75, z + 1.2), (1.87, -1.75, z + 1.5)], .018, 'b_stahl_dunkel', n=8)
    k.dreh_([(0, -.22), (.12, -.2), (.24, -.02), (.25, .16), (.235, .16), (.22, 0)], 'b_stahl_gruen', n=32, m=at(1.6, -1.75, z + 1.5) @ rot(100, 0, 0), zu=False)
    k.dreh_([(.236, .12), (0, .13)], 'licht_weiss', n=32, m=at(1.6, -1.75, z + 1.5) @ rot(100, 0, 0), zu=False)
    return k


def schranke():
    """Schlagbaum; Gruppe 'baum' dreht um die Querachse."""
    k = Bau('schranke')
    k.gruppe('fuss')
    k.box(-.35, -.35, -.2, .35, .35, .08, 'b_beton_glatt', .015); k.box(-.19, -.17, .08, .19, .17, 1.05, 'b_gelb', .02); k.box(-.20, -.18, 1.02, .20, .18, 1.10, 'b_stahl_dunkel', .015)
    k.box(-.12, -.175, .5, .12, -.168, .8, 'b_stahl_dunkel', .004)
    k.box(5.9, -.06, -.2, 6.02, .06, .86, 'b_stahl_dunkel', .01); k.box(5.88, -.10, .84, 6.04, .10, .87, 'b_stahl_dunkel', .004)
    k.dreh_([(.05, 0), (.06, .02), (.055, .1), (.03, .13), (0, .135)], 'licht_orange', n=18, m=at(0, 0, 1.10))
    k.gruppe('baum', (0, -.22, .93))
    k.box(-.9, -.30, .80, -.35, -.16, 1.06, 'b_stahl_dunkel', .02)
    for i in range(14):
        k.box(-.35 + i * .46, -.27, .88, -.35 + (i + 1) * .46, -.19, .98, 'b_rot' if i % 2 else 'b_stahl_weiss', .004)
    for i in range(20): # Hängegitter
        x = .4 + i * .28
        k.rohr([(x, -.23, .88), (x, -.23, .28)], .007, 'b_stahl', n=5, rund=0)
    k.rohr([(.4, -.23, .28), (5.72, -.23, .28)], .009, 'b_stahl', n=6, rund=0)
    k.dreh_([(.09, 0), (.09, .008), (0, .008)], 'b_rot', n=20, m=at(3.1, -.28, .93) @ rot(90, 0, 0), zu=False)
    return k


def schiebetor():
    """Rolltor 9 m, Gitter mit Übersteigschutz, Laufschiene."""
    k = Bau('schiebetor')
    k.gruppe('tor')
    k.box(-4.6, -.05, .10, 4.6, .05, .28, 'b_stahl_gruen', .008); k.box(-4.6, -.04, 2.35, 4.6, .04, 2.45, 'b_stahl_gruen', .006)
    for i in range(7):
        x = -4.55 + i * 9.1 / 6
        k.box(x - .04, -.04, .1, x + .04, .04, 2.95, 'b_stahl_gruen', .006)
    for i in range(66):
        x = -4.45 + i * 8.9 / 65
        k.box(x - .012, -.012, .28, x + .012, .012, 2.62, 'b_stahl_gruen', .002, seg=1, klein=True)
    for x in (-3.5, 0, 3.5):
        k.dreh_([(.08, -.03), (.08, .03)], 'b_stahl_dunkel', n=18, m=at(x, 0, .08) @ rot(90, 0, 0), klein=True)
    for a in (2.72, 2.84, 2.95):
        k.rohr([(-4.6, 0, a), (4.6, 0, a)], .004, 'b_stahl', n=4, rund=0)
    k.box(-.75, -.075, 1.1, .75, -.05, 1.85, 'b_stahl_weiss', .006)
    k.schrift("MILITÄRISCHER", at(0, -.077, 1.70) @ rot(90, 0, 0), .10, 'b_rot'); k.schrift("SICHERHEITSBEREICH", at(0, -.077, 1.54) @ rot(90, 0, 0), .085, 'b_rot')
    k.schrift("Unbefugtes Betreten verboten", at(0, -.077, 1.36) @ rot(90, 0, 0), .052, 'b_schwarz'); k.schrift("Vorsicht, Schusswaffengebrauch!", at(0, -.077, 1.24) @ rot(90, 0, 0), .052, 'b_schwarz')
    k.gruppe('schiene')
    k.box(-4.8, -.05, -.1, 14.2, .05, .02, 'b_blank', .003); k.box(-4.9, -.16, -.12, 14.3, .16, .008, 'b_beton_glatt', .01)
    for x in (-4.75, 4.75):
        k.box(x - .13, -.33, -.2, x + .13, -.07, 3.1, 'b_beton_glatt', .015); k.box(x - .13, .07, -.2, x + .13, .33, 3.1, 'b_beton_glatt', .015)
    return k


def carport():
    """Offene Fahrzeughalle für acht Lastwagen, 40 x 11 m."""
    k = Bau('carport')
    k.gruppe('halle')
    B, T = 20, 11
    k.wand((B, T), (-B, T), -.3, 1.4, .24, (), 'b_stein', 'b_stein'); k.wand((B, T), (-B, T), 1.4, 5.0, .06, (), 'b_blech', 'b_blech_innen')
    for s in (-1, 1):
        a, b = ((B, 0), (B, T)) if s > 0 else ((-B, T), (-B, 0))
        k.wand(a, b, -.3, 1.4, .24, (), 'b_stein', 'b_stein'); k.wand(a, b, 1.4, 5.1, .06, (), 'b_blech', 'b_blech_innen')
    zd = lambda y: 5.6 - y * .055
    for i in range(9):
        x = -B + .3 + i * (2 * B - .6) / 8
        k.box(x - .3, -.1, -.2, x + .3, .5, .35, 'b_beton_glatt', .02)
        k.traeger((x, .2, .3), (x, .2, zd(.2) - .3), .22, .2, hoch=(0, 1, 0)); k.traeger((x, T - .4, 0), (x, T - .4, zd(T) - .3), .22, .2, hoch=(0, 1, 0))
        k.traeger((x, -1.0, zd(-1) - .16), (x, T - .1, zd(T) - .16), .30, .16)
        k.huelle([(x + a, .35, 4.4) for a in (-.01, .01)] + [(x + a, .35, 5.15) for a in (-.01, .01)] + [(x + a, 1.3, 5.12) for a in (-.01, .01)], 'b_stahl_gruen', 0)
        if i < 8:
            k.box(x + 2.2, 1.2, zd(1) - .55, x + 2.7, 2.4, zd(1) - .45, 'innenlicht', .01, klein=True)
            k.schrift(str(i + 1), at(x + 2.45, -.985, zd(-1) - .05) @ rot(90, 0, 0), .32, 'b_stahl_weiss')
            k.box(x + 1.2, T - .9, 0, x + 3.7, T - .7, .14, 'b_gelb', .02)
    k.box(-B, -1.0, zd(-1) - .28, B, -.94, zd(-1) + .12, 'b_stahl_gruen', .008)
    for j in range(8):
        y = -.8 + j * (T + .6) / 7
        k.box(-B, y - .04, zd(y) - .02, B, y + .04, zd(y) + .08, 'b_stahl', .003, seg=1)
    q = [(-B - .3, -1.1, zd(-1.1) + .12), (B + .3, -1.1, zd(-1.1) + .12), (B + .3, T + .3, zd(T + .3) + .12), (-B - .3, T + .3, zd(T + .3) + .12)]
    k.flaeche(q, 'b_dach'); k.flaeche([(x, y, z - .04) for x, y, z in q][::-1], 'b_blech_innen')
    k.rinne((-B - .3, T + .38, zd(T) + .08), (B + .3, T + .38, zd(T) + .08), .08)
    for x in (-B + 1, 0, B - 1):
        k.fallrohr(x, T, zd(T) - .0, (0, 1))
    return k


def bunker():
    """Munitionsbunker: Betonfront mit Flügelwänden, Stahltor, erdüberdeckte Tonne."""
    k = Bau('bunker')
    k.gruppe('bunker')
    B, H, T = 4.2, 4.0, 16
    m = k.wand((-B - .6, 0), (B + .6, 0), -.4, H + .7, .5, [(B + .6 - 1.7, B + .6 + 1.7, .02, 3.0)], 'b_beton', 'b_beton')
    for s in (-1, 1): # Flügelwände, schräg fallend
        P = [(s * (B + .6), 0, -.4), (s * (B + .6), 0, H + .7), (s * (B + 6.6), -1.4, .5), (s * (B + 6.6), -1.4, -.4)]
        k.huelle([(x, y + d, z) for x, y, z in P for d in (0, .4)], 'b_beton', .02)
    k.box(-B - .7, -.12, H + .66, B + .7, .55, H + .82, 'b_beton_glatt', .02)
    # Innen: Tonnengewölbe
    n = 14
    bo = [(math.cos(math.pi * i / n) * 3.6, 1.0 + math.sin(math.pi * i / n) * 2.7) for i in range(n + 1)]
    bo = [(3.6, 0.02)] + bo + [(-3.6, .02)]
    for (xa, za), (xb, zb) in zip(bo, bo[1:]):
        k.flaeche([(xa, .5, za), (xa, T, za), (xb, T, zb), (xb, .5, zb)][::-1] if False else [(xb, .5, zb), (xb, T, zb), (xa, T, za), (xa, .5, za)][::-1], 'b_beton_glatt', glatt=False)
    bm = bmesh.new(); bm.faces.new([bm.verts.new((x, T, z)) for x, z in bo]); k.add(bm, 'b_beton_glatt', glatt=False)
    k.flaeche([(-3.6, 0, .02), (3.6, 0, .02), (3.6, T, .02), (-3.6, T, .02)], 'b_hallenboden')
    for i in range(4):
        k.box(-.6, 3 + i * 3.6, 3.55, .6, 3.2 + i * 3.6, 3.68, 'innenlicht', .01, klein=True)
    # Erdhügel
    NX, NY = 26, 18
    rx = random.Random(4)
    bm = bmesh.new()
    V_ = []
    for j in range(NY + 1):
        y = .5 + (T + 8 - .5) * j / NY
        hy = 1 if y < T - 1 else max(0, 1 - ((y - T + 1) / 9) ** 1.4)
        zeile = []
        for i in range(NX + 1):
            x = -12 + 24 * i / NX
            u = max(0, abs(x) - 3.2) / 8.3
            z = (H + .55) * hy * max(0, 1 - u ** 1.25) + .10 * math.sin(x * 1.3 + y * .7) * hy * (abs(x) < 10)
            if j == 0: # an der Flügelwand unter der Mauerkrone bleiben
                z = min(z, H + .5 if abs(x) < B + .6 else max(0, H + .5 - (abs(x) - B - .6) * .68))
            zeile.append(bm.verts.new((x, y - (max(0, abs(x) - B - .6) * .23 if j == 0 else 0), max(-.05, z) - (.12 if z <= .02 else 0))))
        V_.append(zeile)
    for j in range(NY):
        for i in range(NX):
            bm.faces.new((V_[j][i], V_[j][i + 1], V_[j + 1][i + 1], V_[j + 1][i]))
    k.add(bm, 'b_wiese')
    for y in (5, 11):
        k.dreh_([(.16, -.8), (.16, .7), (.26, .72), (.26, .80), (.05, .95), (0, .95)], 'b_stahl_gruen', n=18, m=at(0, y, H + .5), zu=False)
    # Tor
    for s, w in ((-1, 0), (1, 0)):
        k.gruppe('tor_l' if s < 0 else 'tor_r', (s * 1.68, .30, 0))
        x0, x1 = (-1.68, -.01) if s < 0 else (.01, 1.68)
        k.box(x0, .24, .04, x1, .36, 2.98, 'b_stahl_gruen', .012)
        for z in (.35, 1.45, 2.55):
            k.box(x0 + .05, .20, z, x1 - .05, .24, z + .12, 'b_stahl_gruen', .008)
        k.box(-s * -.12 - .04, .18, 1.0, -s * -.12 + .04, .24, 1.9, 'b_stahl_dunkel', .01)
        k.box(min(s * .55, s * 1.15), .232, 1.72, max(s * .55, s * 1.15), .239, 2.32, 'b_gelb', .003)
        k.schrift("1.1" if s > 0 else "MUN", at(s * .85, .231, 2.02) @ rot(90, 0, 0), .20, 'b_schwarz')
    return k


def tanklager():
    """Drei liegende Tanks 50 m³ in einer Auffangwanne, Rohrleitungen, Laufsteg, Zapfstelle mit Dach."""
    k = Bau('tanklager')
    k.gruppe('tank')
    for a, b in (((-11, 0), (11, 0)), ((11, 0), (11, 13)), ((11, 13), (-11, 13)), ((-11, 13), (-11, 0))):
        k.wand(a, b, -.3, 1.15, .22, (), 'b_beton', 'b_beton')
    k.flaeche([(-11, 0, .02), (11, 0, .02), (11, 13, .02), (-11, 13, .02)], 'b_beton_glatt')
    for i in range(3):
        y = 2.4 + i * 4.1
        k.dreh_([(0, -7.9), (.7, -7.8), (1.25, -7.5), (1.42, -7.1), (1.45, -7.0), (1.45, 7.0), (1.42, 7.1), (1.25, 7.5), (.7, 7.8), (0, 7.9)], 'b_stahl_gruen', n=56, m=at(0, y, 2.35) @ rot(0, 90, 0), zu=False)
        for x in (-5, -1.7, 1.7, 5):
            k.dreh_([(1.456, -.05), (1.47, -.03), (1.47, .03), (1.456, .05)], 'b_stahl_gruen', n=56, m=at(x, y, 2.35) @ rot(0, 90, 0), zu=False)
        for x in (-5, 5):
            k.huelle([(x + a, y + s * 1.15, z) for a in (-.25, .25) for s in (-1, 1) for z in (0, 1.35)], 'b_beton_glatt', .02)
        k.dreh_([(.35, 1.40), (.35, 1.62), (.42, 1.62), (.42, 1.67), (0, 1.70)], 'b_stahl_gruen', n=28, m=at(-2.4, y, 2.35), zu=False)
        k.rohr([(3.0, y, 3.75), (3.0, y, 4.9), (3.0, y + .22, 5.0), (3.0, y + .30, 4.86)], .035, 'b_stahl', n=10)
        k.rohr([(7.6, y, 1.4), (8.6, y, 1.4), (8.6, y, .55), (9.4, y, .55)], .06, 'b_stahl', n=12); k.dreh_([(.16, 0), (.16, .02), (.03, .025), (.03, .14)], 'b_rot', n=20, m=at(8.6, y, 1.46), zu=False)
        k.schrift(("DIESEL 1", "DIESEL 2", "KEROSIN")[i], at(-5.2, y - 1.452, 2.42) @ rot(90, 0, 0), .42, 'b_stahl_weiss')
        k.box(-7.35, y - .3, 2.1, -7.34, y + .3, 2.7, 'b_gelb', .003) if False else None
    k.rohr([(9.4, 1.6, .55), (9.4, 11.5, .55)], .075, 'b_stahl', n=12, rund=0); k.rohr([(9.4, 1.8, .55), (9.4, -.6, .55), (6.5, -.6, .55), (6.5, -4.5, .55), (6.5, -4.5, .2)], .06, 'b_stahl', n=12)
    # Laufsteg
    k.box(-2.0, .8, 3.95, -1.0, 12.4, 4.02, 'b_riffel', .006) if False else k.box(-.9, .6, 3.92, .1, 12.4, 3.98, 'b_riffel', .006)
    for y in (.8, 4.45, 8.55, 12.2):
        for x in (-.8, 0):
            k.rohr([(x, y, 0), (x, y, 3.92)], .045, 'b_stahl', n=10, rund=0)
    for x in (-.88, .08):
        k.gelaender([(x, .65, 3.98), (x, 12.35, 3.98)])
    k.gelaender([(-.88, 12.35, 3.98), (.08, 12.35, 3.98)])
    k.treppe(-.9, -4.65, .02, 3.98, 1.0, tritt=.23, richtung=1, mat='b_riffel', untersicht=False)
    # Zapfstelle
    k.gruppe('zapf')
    y = -10
    k.box(-6, y - 1.0, -.2, 6, y + 1.0, .16, 'b_beton_glatt', .03)
    for x in (-5, 5):
        k.box(x - .18, y - .18, .1, x + .18, y + .18, 5.0, 'b_stahl_weiss', .015); k.box(x - .24, y - .24, .16, x + .24, y + .24, .9, 'b_gelb', .02)
    k.box(-8, y - 4.2, 5.0, 8, y + 4.2, 5.5, 'b_stahl_weiss', .03); k.box(-8.03, y - 4.23, 5.12, 8.03, y + 4.23, 5.34, 'b_stahl_gruen', .01)
    k.schrift("TANKSTELLE", at(0, y - 4.235, 5.23) @ rot(90, 0, 0), .15, 'b_stahl_weiss')
    for x in (-5, 0, 5):
        for d in (-2.4, 2.4):
            k.box(x - .5, y + d - .3, 4.95, x + .5, y + d + .3, 5.01, 'innenlicht', .01, klein=True)
    for x in (-2.2, 2.2): # Zapfsäulen
        k.box(x - .45, y - .28, .16, x + .45, y + .28, 1.75, 'b_stahl_gruen', .03, seg=3); k.box(x - .47, y - .30, 1.72, x + .47, y + .30, 1.86, 'b_stahl_weiss', .02)
        for s in (-1, 1):
            k.box(x - .34, y + s * .28 - .006, 1.12, x + .34, y + s * .28 + .006, 1.60, 'b_schwarz', .004); k.box(x - .28, y + s * .286 - .004, 1.36, x + .28, y + s * .286 + .004, 1.54, 'display_bild', .002)
            k.box(x - .52, y + s * .18 - .05, .75, x - .45, y + s * .18 + .05, 1.15, 'b_schwarz', .01)
            k.rohr([(x - .49, y + s * .18, 1.1), (x - .72, y + s * .22, 1.35), (x - .80, y + s * .26, .55), (x - .60, y + s * .30, .32), (x - .46, y + s * .22, .5)], .018, 'b_schwarz', n=8, rund=5)
    k.dreh_([(.23, 0), (.24, .3), (.24, .85), (.25, .88), (0, .9)], 'b_rot', n=24, m=at(-3.8, y, .16), zu=False)
    return k


def funkmast():
    """Gittermast 32 m mit Richtfunk, Abspannung und Gerätecontainer."""
    k = Bau('funkmast')
    k.gruppe('mast')
    H, a = 32, .55
    k.box(-1.3, -1.3, -.4, 1.3, 1.3, .3, 'b_beton_glatt', .03)
    ec = [(a * math.cos(math.radians(w)), a * math.sin(math.radians(w))) for w in (90, 210, 330)]
    n = 32
    for i in range(3):
        p, q = ec[i], ec[(i + 1) % 3]
        for j in range(0, 4):
            k.rohr([(*p, .3 + j * 8), (*p, .3 + (j + 1) * 8 - (0 if j < 3 else .3))], .045, 'b_rot' if j % 2 else 'b_stahl_weiss', n=8, rund=0)
        for j in range(n):
            u, v = .4 + j * (H - .6) / n, .4 + (j + 1) * (H - .6) / n
            mat = 'b_rot' if int((u - .3) / 8) % 2 else 'b_stahl_weiss'
            k.rohr([(*(p if j % 2 else q), u), (*(q if j % 2 else p), v)], .016, mat, n=5, rund=0); k.rohr([(*p, v), (*q, v)], .014, mat, n=5, rund=0)
    for z in (15, 30):
        for i in range(3):
            w = math.radians((90, 210, 330)[i])
            k.rohr([(*ec[i], z), (13 * math.cos(w), 13 * math.sin(w), .3)], .009, 'b_blank', n=5, rund=0)
    for i in range(3):
        w = math.radians((90, 210, 330)[i])
        k.box(13 * math.cos(w) - .4, 13 * math.sin(w) - .4, -.4, 13 * math.cos(w) + .4, 13 * math.sin(w) + .4, .32, 'b_beton_glatt', .03)
    for z, w, r in ((21, -60, .9), (24, 60, .6), (26.5, 175, .75), (18, 150, .5)):
        m = at(0, 0, z) @ rot(0, 0, w) @ at(0, -.95, 0) @ rot(90, 0, 0)
        k.dreh_([(0, -.05), (r * .5, .0), (r, .22), (r + .03, .22), (r + .03, .5), (r, .52), (0, .58)], 'b_stahl_weiss', n=36, m=m, zu=False)
        k.rohr([at(0, 0, z) @ rot(0, 0, w) @ V(0, -.95, 0), V(0, 0, z)], .035, 'b_stahl', n=8, rund=0)
    for i in range(3):
        k.rohr([(ec[i][0] * 1.6, ec[i][1] * 1.6, 28), (ec[i][0] * 1.6, ec[i][1] * 1.6, 31.2)], .035, 'b_stahl_weiss', n=8, rund=0); k.rohr([(*ec[i], 29), (ec[i][0] * 1.6, ec[i][1] * 1.6, 29)], .02, 'b_stahl', n=6, rund=0)
    k.dreh_([(.10, 0), (.11, .03), (.10, .22), (.05, .28), (0, .29)], 'licht_rot_an', n=18, m=at(0, 0, H + .1)); k.rohr([(0, 0, H - .3), (0, 0, H + .1)], .03, 'b_stahl', n=8, rund=0)
    # Container
    k.box(2.4, -1.2, .25, 8.4, 1.24, 2.84, 'b_well', .02)
    for x in (2.4, 8.4):
        for y in (-1.2, 1.24):
            k.box(x - .08, y - .08, .2, x + .08, y + .08, 2.88, 'b_stahl_gruen', .01)
    for z in (.2, 2.78):
        for y in (-1.2, 1.24):
            k.box(2.4, y - .07, z, 8.4, y + .07, z + .12, 'b_stahl_gruen', .008)
    for x in (2.9, 7.9):
        k.box(x - .3, -1.1, -.2, x + .3, 1.1, .2, 'b_beton_glatt', .02)
    k.box(5.6, -1.27, .4, 6.5, -1.2, 2.4, 'b_stahl_gruen', .012); k.box(3.2, -1.62, 1.6, 4.2, -1.24, 2.3, 'b_stahl_weiss', .02)
    k.rohr([(2.4, 0, 2.3), (.4, 0, 2.3), (.2, 0, 2.8), (.2, 0, 28)], .05, 'b_stahl_dunkel', n=8, rund=3)
    return k


def wasserturm():
    k = Bau('wasserturm')
    k.gruppe('turm')
    H = 13
    for i in range(6):
        w = math.radians(60 * i + 30)
        p, q = V(3.0 * math.cos(w), 3.0 * math.sin(w), 0), V(2.5 * math.cos(w), 2.5 * math.sin(w), H)
        k.box(p.x - .5, p.y - .5, -.4, p.x + .5, p.y + .5, .3, 'b_beton_glatt', .03)
        k.rohr([p + V(0, 0, .3), q], .13, 'b_stahl_gruen', n=16, rund=0)
        w2 = math.radians(60 * i + 90)
        for z in (.6, 4.7, 8.8, 12.6):
            f = 3.0 - .5 * z / H
            k.rohr([(f * math.cos(w), f * math.sin(w), z), (f * math.cos(w2), f * math.sin(w2), z)], .05, 'b_stahl_gruen', n=8, rund=0)
        for z0, z1 in ((.6, 4.7), (4.7, 8.8), (8.8, 12.6)):
            for u, v in ((z0, z1), (z1, z0)):
                f, g = 3.0 - .5 * u / H, 3.0 - .5 * v / H
                k.rohr([(f * math.cos(w), f * math.sin(w), u), (g * math.cos(w2), g * math.sin(w2), v)], .018, 'b_stahl', n=6, rund=0)
    k.dreh_([(0, H - .9), (1.4, H - .6), (2.6, H), (2.9, H + .4), (2.95, H + .5), (2.95, H + 4.6), (3.1, H + 4.65), (3.1, H + 4.75), (0, H + 6.0)], 'b_stahl_gruen', n=64, m=at(0, 0, 0), zu=False)
    for z in (H + .5, H + 1.9, H + 3.2, H + 4.6):
        k.dreh_([(2.952, -.05), (2.98, -.03), (2.98, .03), (2.952, .05)], 'b_stahl_gruen', n=64, m=at(0, 0, z), zu=False)
    k.dreh_([(2.6, 0), (3.9, 0), (3.9, .06), (2.6, .06)], 'b_riffel', n=48, m=at(0, 0, H - .1), zu=False)
    ring = [(3.85 * math.cos(math.radians(15 * i)), 3.85 * math.sin(math.radians(15 * i)), H - .04) for i in range(25)]
    k.gelaender(ring, abstand=1.1)
    k.rohr([(0, 0, 0), (0, 0, H - .8)], .22, 'b_stahl', n=18, rund=0)
    for x in (-.22, .22):
        k.rohr([(x, -3.98, 0), (x, -3.98, H + 1.0)], .022, 'b_stahl', n=8, rund=0)
    for i in range(46):
        k.rohr([(-.22, -3.98, .3 + i * .29), (.22, -3.98, .3 + i * .29)], .012, 'b_stahl', n=5, rund=0)
    for i, (t, w) in enumerate((("SUNROCK", -90), ("SUNROCK", 90))): # Schrift auf dem Behälter, Buchstabe für Buchstabe gebogen
        for j, c in enumerate(t):
            v = w + (j - 3) * 17
            k.schrift(c, rot(0, 0, v + 90) @ at(0, -2.956, H + 2.5) @ rot(90, 0, 0), .95, 'b_stahl_weiss')
    return k


def lichtmast():
    """Flutlichtmast 16 m und Straßenleuchte 7 m als zwei Vorlagen."""
    k = Bau('leuchten')
    k.gruppe('mast', vorlage=True)
    k.box(-.5, -.5, -.3, .5, .5, .25, 'b_beton_glatt', .03)
    k.dreh_([(.19, .25), (.19, .28), (.14, .29), (.07, 16)], 'b_stahl', n=16, zu=False); k.box(-.09, -.17, .6, .09, -.12, 1.1, 'b_stahl_dunkel', .006)
    k.box(-1.1, -.05, 15.6, 1.1, .05, 15.7, 'b_stahl', .008); k.box(-1.1, -.05, 14.9, 1.1, .05, 15.0, 'b_stahl', .008)
    for x in (-.8, 0, .8):
        for z in (15.0, 15.7):
            m = at(x, -.12, z + .22) @ rot(-52, 0, 0)
            k.box(-.26, -.12, -.20, .26, .06, .20, 'b_stahl_dunkel', .02, m=m); k.box(-.23, -.128, -.17, .23, -.12, .17, 'licht_flut', .004, m=m)
    k.gruppe('laterne', vorlage=True)
    k.box(-.3, -.3, -.3, .3, .3, .05, 'b_beton_glatt', .02)
    k.dreh_([(.11, .05), (.11, 1.1), (.075, 1.15), (.05, 7.0)], 'b_stahl_gruen', n=16, zu=False)
    k.rohr([(0, 0, 6.9), (0, 0, 7.3), (0, -.7, 7.55), (0, -1.5, 7.55)], .038, 'b_stahl_gruen', n=10, rund=6)
    k.huelle([(sx * a, y, z) for sx in (-1, 1) for a, y, z in ((.07, -1.35, 7.50), (.16, -1.55, 7.47), (.16, -2.05, 7.47), (.07, -2.2, 7.50), (.07, -1.4, 7.62), (.10, -2.0, 7.60))], 'b_stahl_gruen', .015)
    k.box(-.12, -2.02, 7.455, .12, -1.58, 7.475, 'licht_flut', .004)
    return k


def zaun():
    """Zaunfeld 3 m: Betonsockel, Pfosten, Übersteigschutz, NATO-Draht. Das Geflecht legt Godot als Fläche mit Alphatextur."""
    k = Bau('zaun')
    k.gruppe('feld', vorlage=True)
    k.box(-1.5, -.10, -.35, 1.5, .10, .16, 'b_beton_glatt', .012, seg=1)
    k.rohr([(-1.5, 0, .1), (-1.5, 0, 2.55), (-1.5, -.42, 3.02)], .034, 'b_stahl', n=8, rund=2)
    k.dreh_([(.036, 0), (.02, .02), (0, .022)], 'b_stahl', n=8, m=at(-1.5, -.42, 3.02), klein=True)
    for z in (.24, 1.38, 2.5):
        k.rohr([(-1.5, .03, z), (1.5, .03, z)], .005, 'b_stahl', n=4, rund=0)
    for d, z in ((-.14, 2.70), (-.28, 2.86), (-.42, 3.02)):
        k.rohr([(-1.5, d, z), (1.5, d, z)], .0045, 'b_blank', n=4, rund=0)
        for i in range(15):
            x = -1.4 + i * .2
            k.rohr([(x - .012, d - .02, z - .015), (x + .012, d + .02, z + .015)], .003, 'b_blank', n=3, rund=0); k.rohr([(x - .012, d + .02, z - .015), (x + .012, d - .02, z + .015)], .003, 'b_blank', n=3, rund=0)
    n = 6 * 14 # Rolle
    k.rohr([(-1.5 + 3.0 * i / n, -.21 + .24 * math.cos(TAU * i / 14), 3.06 + .24 * math.sin(TAU * i / 14)) for i in range(n + 1)], .006, 'b_blank', n=3, rund=0)
    for i in range(0, n, 3):
        p = V(-1.5 + 3.0 * i / n, -.21 + .24 * math.cos(TAU * i / 14), 3.06 + .24 * math.sin(TAU * i / 14))
        k.box(-.016, -.001, -.012, .016, .001, .012, 'b_blank', 0, m=Matrix.Translation(p) @ rot(i * 40, i * 25, i * 70), klein=True)
    k.gruppe('strebe', vorlage=True)
    k.rohr([(0, 0, 2.3), (0, 1.5, .0)], .028, 'b_stahl', n=8, rund=0); k.box(-.2, 1.3, -.3, .2, 1.7, .05, 'b_beton_glatt', .015)
    return k


def flagge():
    k = Bau('fahnenmast')
    k.gruppe('mast')
    k.dreh_([(.55, -.2), (.55, .12), (.40, .14), (.40, .30), (.16, .32), (.10, .34), (.075, 3), (.04, 12)], 'b_stahl_weiss', n=24, zu=False)
    k.dreh_([(0, -.09), (.06, -.07), (.09, 0), (.06, .07), (0, .09)], 'messing', n=20, m=at(0, 0, 12.08))
    k.rohr([(.07, 0, 1.3), (.055, 0, 11.9)], .005, 'b_stahl_weiss', n=4, rund=0); k.box(.06, -.02, 1.2, .12, .02, 1.36, 'b_blank', .005)
    return k


def zelt():
    """Mannschaftszelt 5 x 8 m mit offenen Eingängen, Abspannung, Feldbetten innen kommen aus den Möbeln."""
    k = Bau('zelt')
    k.gruppe('zelt')
    B, T, hw, hf = 2.6, 8, 1.75, 3.0
    def plane(P, mat='b_plane', nx=14, ny=16, tief=.05):
        """Tuch zwischen vier Ecken, hängt zwischen den Stützen durch."""
        a, b, c, d = map(Vector, P)
        nn = (b - a).cross(d - a).normalized()
        bm = bmesh.new()
        v = []
        for j in range(ny + 1):
            t = j / ny
            z = []
            for i in range(nx + 1):
                s = i / nx
                p = a.lerp(b, s).lerp(d.lerp(c, s), t)
                h = math.sin(math.pi * s) * abs(math.sin(math.pi * t * 4)) ** .8
                z.append(bm.verts.new(p - nn * tief * h + nn * .006 * math.sin(s * 31 + t * 17)))
            v.append(z)
        for j in range(ny):
            for i in range(nx):
                bm.faces.new((v[j][i], v[j][i + 1], v[j + 1][i + 1], v[j + 1][i]))
        k.add(bm, mat)
    for s in (-1, 1):
        q = [(s * (B + .25), 0, hw - .12), (0, 0, hf), (0, T, hf), (s * (B + .25), T, hw - .12)]
        plane(q if s < 0 else [q[1], q[0], q[3], q[2]], tief=.03)
        q = [(s * (B + .12), 0, -.02), (s * B, 0, hw), (s * B, T, hw), (s * (B + .12), T, -.02)]
        plane(q if s < 0 else [q[1], q[0], q[3], q[2]], tief=.06)
        for y in (0, T / 4, T / 2, T * .75, T):
            k.rohr([(s * B, y, hw), (s * (B + 1.7), y, 0)], .006, 'b_gurt', n=4, rund=0); k.box(s * (B + 1.7) - .02, y - .02, -.1, s * (B + 1.7) + .02, y + .02, .12, 'b_holz', .003)
            k.rohr([(s * (B - .06), y, 0), (s * (B - .06), y, hw - .06)], .022, 'b_holz', n=8, rund=0)
        for y, r in ((0, 1), (T, -1)):
            q = [(s * (B + .1), y, -.02), (s * .95, y, -.02), (s * .55, y, hf - .52), (s * B, y, hw)]
            plane(q if s * r < 0 else [q[1], q[0], q[3], q[2]], tief=.04, ny=6)
            k.rohr([(s * .95, y - r * .06, .1), (s * .75, y - r * .08, 1.2), (s * .55, y - r * .06, 2.4)], .10, 'b_plane', n=10, rund=3)
    for y in (0, T):
        q = [(-.62, y, hf - .62), (.62, y, hf - .62), (0, y, hf)]
        bm = bmesh.new(); bm.faces.new([bm.verts.new(p) for p in q]); k.add(bm, 'b_plane')
    for y in (.05, T / 2, T - .05):
        k.rohr([(0, y, 0), (0, y, hf)], .035, 'b_holz', n=10, rund=0)
    k.rohr([(0, 0, hf - .03), (0, T, hf - .03)], .03, 'b_holz', n=8, rund=0)
    k.box(-B + .1, .15, .0, B - .1, T - .15, .06, 'b_holz', .01)
    for y in (2.4, 5.6):
        k.dreh_([(.01, .25), (.10, .12), (.09, .12)], 'b_stahl_dunkel', n=16, m=at(0, y, 2.55), zu=False, klein=True); k.dreh_([(0, -.05), (.05, 0), (.03, .12)], 'innenlicht', n=12, m=at(0, y, 2.6), klein=True)
    return k


def bahn():
    """Hindernisbahn: neun Hindernisse als Vorlagen, dazu Schießstand-Teile."""
    k = Bau('hindernisse')
    def pfahl(x, y, h, r=.09, z=-.3):
        k.dreh_([(r, z), (r * .95, h - .02), (r * .85, h)], 'b_rundholz', n=14, m=at(x, y, 0))
    def balken(a, b, r=.09):
        a, b = Vector(a), Vector(b)
        k.dreh_([(r * .9, -.02), (r, 0), (r, (b - a).length), (r * .9, (b - a).length + .02)], 'b_rundholz', n=14, m=Matrix.Translation(a) @ (b - a).to_track_quat('Z', 'Y').to_matrix().to_4x4())
    v = lambda n: k.gruppe(n, vorlage=True)
    v('wand')   # Eskaladierwand 2 m
    for x in (-2, 0, 2):
        pfahl(x, .12, 2.0); k.rohr([(x, .15, 1.7), (x, 1.4, 0)], .06, 'b_rundholz', n=10, rund=0)
    for i in range(10):
        k.box(-2.1, -.03, .02 + i * .195, 2.1, .03, .205 + i * .195, 'b_holz', .008)
    v('kriech')  # Kriechhindernis mit Stacheldraht
    for y in range(5):
        for x in (-2, 2):
            pfahl(x, y * 2, .62, .05)
        for j in range(6):
            k.rohr([(-2, y * 2, .55), (2, y * 2, .55)], .004, 'b_blank', n=4, rund=0) if j == 0 else None
    for i in range(9):
        x = -2 + i * .5
        k.rohr([(x, 0, .55), (x, 8, .55)], .004, 'b_blank', n=4, rund=0)
        for j in range(26):
            y = .15 + j * .3
            k.rohr([(x - .025, y - .012, .535), (x + .025, y + .012, .565)], .003, 'b_blank', n=3, rund=0)
    v('leiter')  # Kletternetz-Gerüst 4 m
    for x in (-2, 2):
        for y in (-1.6, 1.6):
            k.rohr([(x, y, -.2), (x, 0, 4.1)], .10, 'b_rundholz', n=12, rund=0)
    balken((-2.4, 0, 4.05), (2.4, 0, 4.05), .11)
    for s in (-1, 1):
        for i in range(9):
            k.rohr([(-1.8 + i * .45, s * 1.5, .1), (-1.8 + i * .45, s * .05, 4.0)], .013, 'b_seil', n=6, rund=0)
        for j in range(10):
            t = j / 10
            k.rohr([(-1.85, s * (1.5 - 1.45 * t), .1 + 3.9 * t), (1.85, s * (1.5 - 1.45 * t), .1 + 3.9 * t)], .013, 'b_seil', n=6, rund=0)
    v('balance')
    for y in (0, 3, 6):
        pfahl(0, y, .85, .10)
    balken((0, -.3, .95), (0, 6.3, .95), .11)
    v('huerden')
    for i in range(4):
        for x in (-1.6, 1.6):
            pfahl(x, i * 2.2, (.6, 1.0, .6, 1.2)[i], .08)
        balken((-1.8, i * 2.2, (.62, 1.02, .62, 1.22)[i]), (1.8, i * 2.2, (.62, 1.02, .62, 1.22)[i]), .08)
    v('hangel')
    for x in (-.6, .6):
        for y in (0, 3, 6):
            pfahl(x, y, 2.6, .08)
        balken((x, -.2, 2.65), (x, 6.2, 2.65), .07)
    for i in range(16):
        k.rohr([(-.6, .1 + i * .39, 2.66), (.6, .1 + i * .39, 2.66)], .02, 'b_blank', n=8, rund=0)
    v('reifen')
    for i in range(6):
        for s in (-1, 1):
            m = at(s * .36, i * .72 + (.36 if s > 0 else 0), .11)
            k.dreh_([(.22, -.10), (.30, -.115), (.345, -.08), (.355, 0), (.345, .08), (.30, .115), (.22, .10), (.20, .06), (.27, 0), (.20, -.06), (.22, -.10)], 'b_gummi', n=28, m=m, zu=False)
    v('scheibe')  # Klappscheibe
    k.box(-.35, -.12, -.05, .35, .12, .14, 'b_stahl_dunkel', .01)
    k.box(-.02, -.02, .1, .02, .02, .35, 'b_holz', .003)
    k.platte([(-.24, 0), (.24, 0), (.24, .52), (.13, .60), (.12, .80), (.05, .90), (-.05, .90), (-.12, .80), (-.13, .60), (-.24, .52)], -.012, .012, 'b_stahl_gruen', .003, m=at(0, 0, .32) @ rot(90, 0, 0))
    k.dreh_([(.13, 0), (.13, .002), (0, .002)], 'b_stahl_weiss', n=24, m=at(0, -.013, .68) @ rot(90, 0, 0), zu=False)
    v('stand')  # Schützenstand mit Dach
    k.box(-7, -.2, -.15, 7, 3.2, .06, 'b_beton_glatt', .02)
    for x in (-6.8, -3.4, 0, 3.4, 6.8):
        k.box(x - .08, .1, .06, x + .08, .26, 2.9, 'b_holz', .008); k.box(x - .08, 2.8, .06, x + .08, 2.96, 2.6, 'b_holz', .008)
        k.box(x - .04, -.1, 2.68, x + .04, 3.3, 2.84, 'b_holz', .006, m=at(0, 0, .12) @ rot(-5, 0, 0))
        if x < 6:
            k.box(x + .3, .3, .85, x + 3.1, .9, .90, 'b_holz', .008); k.box(x + .4, .5, .06, x + .5, .8, .85, 'b_holz', .006); k.box(x + 2.9, .5, .06, x + 3.0, .8, .85, 'b_holz', .006)
            k.schrift(str(int((x + 6.8) / 3.4) + 1), at(x + 1.7, -.105, 2.74) @ rot(90, 0, 0), .2, 'b_stahl_weiss')
    k.flaeche([(-7.3, -.5, 3.12), (7.3, -.5, 3.12), (7.3, 3.6, 2.76), (-7.3, 3.6, 2.76)], 'b_well'); k.flaeche([(-7.3, 3.6, 2.74), (7.3, 3.6, 2.74), (7.3, -.5, 3.10), (-7.3, -.5, 3.10)], 'b_well')
    k.box(-7.2, -.08, 2.62, 7.2, -.04, 2.92, 'b_holz', .006)
    return k


def sperren():
    """Sandsäcke, Schüttkörbe, Betonsperren, Panzersperren, Tarnnetzgerüst."""
    k = Bau('sperren')
    r = k.rng
    def sack(x, y, z, w, mat='b_sand', l=.53):
        bm = bmesh.new()
        bmesh.ops.create_uvsphere(bm, u_segments=14, v_segments=8, radius=1)
        for v in bm.verts:
            c = v.co
            for i in range(3):
                c[i] = math.copysign(abs(c[i]) ** (.62, .62, .8)[i], c[i])
            v.co = V(c.x * l / 2, c.y * .19, c.z * .085) + V(r.uniform(-1, 1), r.uniform(-1, 1), r.uniform(-1, 1)) * .006
        k.add(bm, mat, m=at(x, y, z) @ rot(r.uniform(-3, 3), r.uniform(-3, 3), w), ton=r.uniform(.2, .8))
    k.gruppe('sandsack', vorlage=True)  # gerade Mauer 3 m, 1,05 m hoch
    for j in range(7):
        n = 6
        for i in range(n):
            x = -1.5 + (i + (.5 if j % 2 else 0.0) + .25) * .5
            if x < 1.5:
                sack(x, 0 + r.uniform(-.02, .02), .075 + j * .145, r.uniform(-4, 4))
        if j < 3:
            for i in range(5):
                sack(-1.25 + i * .55, .30 + r.uniform(-.02, .02), .075 + j * .145, r.uniform(-5, 5))
    k.gruppe('sandbogen', vorlage=True)  # halbrunde Stellung
    for j in range(8):
        n = 13
        for i in range(n):
            w = math.radians(200 + (i + (.5 if j % 2 else 0)) * 140 / n)
            if j < 6 or not 5 <= i <= 7:
                sack(1.7 * math.cos(w), 1.7 * math.sin(w), .075 + j * .145, math.degrees(w) + 90)
    k.gruppe('hesco', vorlage=True)  # Schüttkorb 1,1 m
    k.box(-.54, -.54, 0, .54, .54, 1.28, 'b_plane_s', .03, seg=3)
    bm = bmesh.new()
    g = [[bm.verts.new((-.52 + 1.04 * i / 8, -.52 + 1.04 * j / 8, 1.27 + (.10 * math.sin(math.pi * i / 8) * math.sin(math.pi * j / 8) + r.uniform(0, .03) if 0 < i < 8 and 0 < j < 8 else 0))) for i in range(9)] for j in range(9)]
    for j in range(8):
        for i in range(8):
            bm.faces.new((g[j][i], g[j][i + 1], g[j + 1][i + 1], g[j + 1][i]))
    k.add(bm, 'b_erde')
    for i in range(12):
        t = -.55 + 1.1 * i / 11
        for s in (-1, 1):
            k.rohr([(t, s * .555, 0), (t, s * .555, 1.36)], .0035, 'b_blank', n=3, rund=0); k.rohr([(s * .555, t, 0), (s * .555, t, 1.36)], .0035, 'b_blank', n=3, rund=0)
    for i in range(14):
        z = .02 + i * .1
        k.rohr([(-.555, -.555, z), (.555, -.555, z), (.555, .555, z), (-.555, .555, z), (-.555, -.555, z)], .0035, 'b_blank', n=3, rund=0)
    k.gruppe('jersey', vorlage=True)  # Betonleitwand 2 m
    k.profil([(-.30, 0), (.30, 0), (.30, .08), (.16, .32), (.09, .84), (-.09, .84), (-.16, .32), (-.30, .08)], -1, 1, 'b_beton_glatt', .015)
    for x in (-.6, .6):
        k.oese((x, 0, .84), r=.05, d=.012, mat='b_rost')
    for i in range(4):
        k.box(-1 + i * .5, -.1, .56, -.75 + i * .5, .1, .70, 'b_gelb', 0, klein=True) if False else None
    k.gruppe('igel', vorlage=True)  # Tschechenigel
    for w in ((35, 45, 0), (-35, 45, 90), (35, -45, 45)):
        m = at(0, 0, .72) @ rot(*w)
        k.traeger(m @ V(-1.0, 0, 0), m @ V(1.0, 0, 0), .16, .15, 'b_rost', hoch=tuple((m.to_3x3() @ V(0, 0, 1))))
    k.box(-.16, -.16, .58, .16, .16, .86, 'b_rost', .01)
    k.gruppe('poller', vorlage=True)
    k.dreh_([(.13, -.3), (.13, .95), (.10, 1.0), (0, 1.02)], 'b_gelb', n=20, zu=False)
    for z in (.35, .7):
        k.dreh_([(.1315, z), (.1315, z + .15)], 'b_schwarz', n=20, zu=False, klein=True)
    k.gruppe('windsack', vorlage=True)
    k.dreh_([(.3, -.2), (.3, .1), (.06, .12), (.04, 6)], 'b_stahl_weiss', n=14, zu=False)
    for i in range(5):
        a, b = .34 - i * .045, .34 - (i + 1) * .045
        k.dreh_([(a, i * .5), (b, (i + 1) * .5)], 'b_rot' if i % 2 == 0 else 'b_stahl_weiss', n=20, m=at(.1, 0, 5.8) @ rot(0, 98 + i * 0, 15), zu=False)
    k.dreh_([(.35, 0), (.35, .02)], 'b_stahl', n=20, m=at(.08, 0, 5.8) @ rot(0, 98, 15), zu=False)
    return k


NAMEN = dict(wache=wache, turm=turm, schranke=schranke, schiebetor=schiebetor, carport=carport, bunker=bunker, tanklager=tanklager, funkmast=funkmast, wasserturm=wasserturm, leuchten=lichtmast, zaun=zaun, fahnenmast=flagge, zelt=zelt, hindernisse=bahn, sperren=sperren)

if __name__ == '__main__':
    n = sys.argv[2]
    ausgeben(NAMEN[n](), n, 1024 if n in ('schranke', 'schiebetor', 'leuchten', 'zaun', 'fahnenmast', 'wache') else 2048)
