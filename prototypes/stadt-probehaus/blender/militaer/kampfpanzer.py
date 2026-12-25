"""Kampfpanzer „Falkner“: eigener Entwurf, 62 t, 120-mm-Glattrohr, vier Mann. python3 kampfpanzer.py <zielordner>"""
import sys, json, math
from mil_kit import *


def rohrwaffe_mg(k, m, mat='stahl', laenge=.95, kasten=True):
    """Schweres MG, Mündung nach +y, Drehpunkt im Ursprung von m."""
    k.box(-.045, -.38, -.06, .045, .18, .07, mat, .008, m=m, ton=.35)
    k.box(-.05, -.30, .07, .05, .02, .085, mat, .004, m=m, klein=True)
    k.zyl(m @ V(0, .18, 0), .030, .16, mat, 'y', n=14)
    for i in range(6):
        k.dreh_([(.030, 0), (.036, .006), (.036, .014), (.030, .02)], mat, n=14, m=m @ at(0, .20 + i * .024, 0) @ rot(-90, 0, 0), zu=False, klein=True)
    k.zyl(m @ V(0, .34, 0), .017, laenge - .34, mat, 'y', n=12)
    k.dreh_([(.017, 0), (.026, .01), (.026, .09), (.012, .095), (.010, .04)], mat, n=12, m=m @ at(0, laenge - .02, 0) @ rot(-90, 0, 0), zu=False, klein=True)
    k.griff(m @ V(-.03, -.38, .03), m @ V(.03, -.38, .03), m.to_3x3() @ V(0, -.10, 0), .010, mat)
    k.box(-.012, .12, .07, .012, .15, .12, mat, .003, m=m, klein=True)
    if kasten:
        k.box(-.21, -.20, -.16, -.05, .10, .04, 'lack', .008, m=m)
        k.box(-.15, -.06, .04, -.045, .04, .055, 'messing', .002, m=m, klein=True)


def nebelwerfer(k, p, s, reihen=2, spalten=4):
    """Nebelmittelwerfer: Block aus Wurfbechern, s = Seite."""
    for r in range(reihen):
        for i in range(spalten):
            m = at(*p) @ rot(0, 0, -s * (18 + i * 16)) @ at(0, 0, r * .10) @ rot(38, 0, 0)
            m = at(s * i * .012, -i * .105, 0) @ m
            k.dreh_([(.030, 0), (.044, .012), (.044, .20), (.034, .20), (.034, .12), (0, .12)], 'lack', n=16, m=m @ rot(-90, 0, 0), zu=False)
            k.dreh_([(.040, 0), (.034, .018), (0, .022)], 'gummi', n=14, m=m @ rot(-90, 0, 0) @ at(0, 0, .195), klein=True)
    k.box(-.03, -spalten * .105 - .02, -.05, .03, .06, reihen * .10 + .02, 'lack', .01, m=at(p[0] - s * .04, p[1], p[2]))


def werkzeug(k, x, y, z, s=1):
    """Schaufel und Axt in Haltern auf dem Rumpf, längs."""
    k.zyl((x, y, z + .03), .017, .95, 'holz', 'y', n=10, klein=True)
    k.huelle([(x - .11, y + .93, z + .02), (x + .11, y + .93, z + .02), (x - .11, y + 1.12, z + .02), (x + .11, y + 1.12, z + .02), (x, y + 1.22, z + .02), (x, y + .93, z + .045), (x, y + 1.18, z + .035)], 'stahl', .003, klein=True)
    k.zyl((x + s * .15, y + .1, z + .03), .016, .82, 'holz', 'y', n=10, klein=True)
    k.huelle([(x + s * .15 - .09, y + .84, z + .005), (x + s * .15 - .09, y + .96, z + .005), (x + s * .15 + .07, y + .87, z + .005), (x + s * .15 + .07, y + .93, z + .005),
              (x + s * .15 - .09, y + .84, z + .012), (x + s * .15 - .09, y + .96, z + .012), (x + s * .15 + .07, y + .87, z + .05), (x + s * .15 + .07, y + .93, z + .05)], 'stahl', .003, klein=True)
    for d in (.12, .55, .80):
        k.box(x - .04, y + d, z, x + s * .19 if s > 0 else x + .04, y + d + .03, z + .056, 'lack', .004, klein=True)


def abschleppseil(k, x, y0, y1, z, s):
    r = .014
    k.rohr([(x, y0, z), (x + s * .02, y0 + .4, z), (x - s * .015, (y0 + y1) / 2, z), (x + s * .01, y1 - .3, z), (x, y1, z)], r, 'stahl', n=8, ton=.4)
    for y, d in ((y0, -1), (y1, 1)):
        k.rohr([(x + .045 * math.cos(a), y + d * (.075 + .06 * math.sin(a)), z + .004) for a in [TAU * i / 12 for i in range(13)]], .016, 'stahl', rund=0, ton=.4)
        k.box(x - .02, y + (-.03 if d > 0 else -.05), z - .022, x + .02, y + (.05 if d > 0 else .03), z + .022, 'stahl', .005, klein=True)
    for t in (.18, .5, .82):
        y = y0 + (y1 - y0) * t
        k.box(x - .035, y - .015, z - .02, x + .035, y + .015, z + .02, 'lack', .004, klein=True)


def schaekel(k, x, y, z, n=1):
    """Abschleppöse mit Schäkel an Bug oder Heck."""
    k.huelle([(x + dx, y + n * dy, z + dz) for dx in (-.03, .03) for dy, dz in ((0, -.10), (0, .10), (.12, -.045), (.12, .045))], 'lack', .012)
    k.rohr([(x - .045, y + n * .085, z), (x - .05, y + n * .10, z - .06), (x - .035, y + n * .11, z - .15), (x + .035, y + n * .11, z - .15), (x + .05, y + n * .10, z - .06), (x + .045, y + n * .085, z)], .017, 'stahl', n=10)
    k.zyl((x - .07, y + n * .085, z), .019, .14, 'stahl', 'x', n=10, klein=True)


def luke(k, name, mitte, r, hinge, eltern=None, dick=.05, ring=8, innen='innen'):
    """Runde Luke als eigener Knoten; hinge: Drehpunkt."""
    x, y, z = mitte
    alt = k.g
    k.gruppe(name, hinge, eltern)
    k.dreh_([(0, -.012), (r * .92, -.012), (r * .94, 0), (r, 0), (r, dick * .6), (r * .95, dick), (r * .5, dick * 1.25), (0, dick * 1.3)], 'lack', n=40, m=at(x, y, z), fase=.004)
    k.dreh_([(0, -.03), (r * .82, -.03), (r * .86, -.012)], innen, n=32, m=at(x, y, z), zu=False)
    k.griff((x - .10, y, z + dick * 1.25), (x + .10, y, z + dick * 1.25), (0, 0, .05), .010)
    k.griff((x - .10, y, z - .03), (x + .10, y, z - .03), (0, 0, -.06), .010, innen)
    hx, hy, hz = hinge
    d = (V(x, y, 0) - V(hx, hy, 0)).normalized()
    q = at(hx, hy, z) @ Matrix(((d.x, -d.y, 0, 0), (d.y, d.x, 0, 0), (0, 0, 1, 0), (0, 0, 0, 1)))
    for s in (-.09, .09):
        k.huelle([q @ V(a, s + b, c) for b in (-.025, .025) for a, c in ((-.03, .0), (-.03, .05), (.16, dick), (.16, dick * 1.4))], 'lack', .006)
    k.zyl(q @ V(0, -.13, .025), .02, .26, 'stahl', 'z', n=12, klein=True) if False else k.rohr([q @ V(0, -.13, .025), q @ V(0, .13, .025)], .019, 'stahl', rund=0)
    k.gruppe(alt)


def raupe(k, w):
    """Vorlagen für Laufwerk: Rolle, Triebrad, Leitrad, Stützrolle, Kettenglied. w: Maße."""
    k.gruppe('rolle', vorlage=True); k.laufrolle(w['rolle_r'], w['kette_b'] * .80, 0)
    k.gruppe('triebrad', vorlage=True); k.triebrad(w['trieb_r'], w['kette_b'], w.get('zaehne', 11))
    k.gruppe('leitrad', vorlage=True); k.leitrad(w['leit_r'], w['kette_b'] * .78)
    if w['stuetz']:
        k.gruppe('stuetzrolle', vorlage=True)
        r = .09
        for s in (-1, 1):
            a, e = s * w['kette_b'] * .14, s * w['kette_b'] * .36
            k.dreh_([(0, a), (r, a), (r, e), (r * .7, e + s * .01), (0, e + s * .01)], 'gummi', n=24, m=rot(0, 90, 0), zu=False)
    k.gruppe('glied', vorlage=True); k.kettenglied(w['kette_b'], w['teilung'], w.get('kette_d', .05))
    k.info['laufwerk'] = w


def schwingarme(k, w, x0):
    """Schwingarme und Endanschläge an der Wanne."""
    for y in w['rollen_y']:
        for s in (-1, 1):
            k.huelle([(s * (x0 + d), y + a, z) for d in (.0, .07) for a, z in ((-.08, w['rolle_z'] - .08), (-.08, w['rolle_z'] + .08), (.42, w['rolle_z'] + .06), (.42, w['rolle_z'] + .22), (.02, w['rolle_z'] - .09))], 'lack', .02)
            k.zyl((s * x0, y + .36, w['rolle_z'] + .14), .10, .10, 'lack', 'x' if s > 0 else '-x', n=20)


def bau(ziel):
    k = Modell("kampfpanzer")
    w = {'kette_b': .635, 'kette_x': 1.50, 'teilung': .172, 'kette_d': .05, 'rolle_r': .35, 'rolle_z': .42, 'rollen_y': [2.47 - .80 * i for i in range(7)],
         'trieb_r': .325, 'trieb': [-3.24, .80], 'leit_r': .30, 'leit': [3.30, .80], 'stuetz': [[1.95, .955], [.45, .955], [-1.05, .955], [-2.25, .955]]}
    k.gruppe('rumpf')
    # Wanne und Panzerkasten
    k.profil([(-3.78, .72), (-3.45, .48), (2.95, .48), (3.72, .82), (3.98, 1.14), (3.80, 1.235), (2.35, 1.53), (1.80, 1.60), (-3.78, 1.60)], -1.15, 1.15, 'lack', .02)
    k.profil([(-3.80, 1.19), (3.28, 1.19), (3.72, 1.215), (2.35, 1.53), (1.80, 1.605), (-1.22, 1.605), (-1.34, 1.735), (-3.80, 1.735)], -1.845, 1.845, 'lack', .014)
    # Zusatzpanzerung Bug mit Schraubköpfen
    m = at(0, 0, .0)
    for x0, x1 in ((-1.10, -.02), (.02, 1.10)):
        k.huelle([(x, y, z) for x in (x0, x1) for y, z in ((3.90, 1.18), (3.93, 1.225), (2.52, 1.515), (2.45, 1.50), (2.52, 1.48))], 'lack', .010)
        for i in range(4):
            y = 3.72 - i * .36
            for x in (x0 + .07, x1 - .07):
                k.bolzen((x, y, 1.268 + i * .0745), (0, .2, 1), .020, .012)
        k.huelle([(x, y, z) for x in (x0, x1) for y, z in ((3.985, 1.10), (3.76, .83), (3.80, .80), (4.03, 1.08))], 'lack', .010)
    # Kotflügel vorn
    k.spiegel = True
    k.profil([(3.27, 1.195), (3.74, 1.225), (3.98, 1.13), (4.06, .98), (4.035, .975), (3.955, 1.115), (3.73, 1.20), (3.27, 1.17)], 1.17, 1.845, 'lack', .004)
    k.profil([(4.06, .985), (4.035, .985), (4.045, .70), (4.06, .70)], 1.19, 1.83, 'gummi', .003)
    k.profil([(-3.80, 1.20), (-3.80, 1.17), (-3.93, 1.05), (-3.96, .72), (-3.945, .72), (-3.915, 1.06), (-3.80, 1.195)], 1.19, 1.83, 'gummi', .003)
    # Schürzen: vorn schwere Module, hinten leichte Platten mit Gummisaum
    for i in range(4):
        y1 = 3.22 - i * .93
        y0 = y1 - .915
        zb = .70 if i else .74
        k.huelle([(x, y, z) for x, y, z in ((1.862, y0, zb), (1.862, y1, zb + (.16 if i == 0 else 0)), (1.862, y0, 1.50), (1.862, y1, 1.50 if i else 1.33), (1.965, y0 + .012, zb + .05), (1.965, y1 - .012, zb + (.22 if i == 0 else .05)), (1.965, y0 + .012, 1.44), (1.965, y1 - .012, 1.44 if i else 1.30))], 'lack', .012)
        for y in (y0 + .14, y1 - .14):
            for z in (.92, 1.36 if i else 1.24):
                k.bolzen((1.965, y, z), (1, 0, 0), .024, .014)
                k.dreh_([(.038, 0), (.034, .006), (.022, .006)], 'lack', n=16, m=at(1.965, y, z) @ rot(0, 90, 0), zu=False, klein=True)
        k.griff((1.962, y0 + .36, 1.40), (1.962, y0 + .55, 1.40), (.045, 0, 0), .009)
    for i in range(4):
        y1 = -.50 - i * .80
        y0 = y1 - .785
        k.box(1.858, y0, .92, 1.882, y1, 1.50, 'lack', .006)
        k.platte([(.70, y0 + .02), (.70 + .03, y0 + .22), (.70, y0 + .42), (.70 + .03, y0 + .62), (.70, y1 - .01), (.95, y1 - .005), (.95, y0 + .005)], 0, .014, 'gummi', .004, m=Matrix(((0, 0, 1, 1.862), (0, 1, 0, 0), (1, 0, 0, 0), (0, 0, 0, 1))) )
        k.bolzenreihe((1.882, y0 + .06, .955), (1.882, y1 - .06, .955), 5, (1, 0, 0), r=.011)
        for z in (1.05, 1.42):
            k.scharnier((1.89, y1, z), 'z', .10, .014)
        k.box(1.882, y0 + .30, 1.10, 1.892, y0 + .34, 1.48, 'lack', .003, klein=True)
        k.box(1.882, y0 + .50, 1.10, 1.892, y0 + .54, 1.48, 'lack', .003, klein=True)
    k.box(1.80, -3.72, 1.50, 1.885, 3.0 - .3, 1.525, 'lack', .005)
    # Bug: Scheinwerfer, Schäkel, Spiegel
    k.box(1.22, 3.30, 1.27, 1.56, 3.36, 1.33, 'lack', .008)
    k.scheinwerfer((1.30, 3.40, 1.42), .078)
    k.scheinwerfer((1.49, 3.40, 1.41), .062, farbe='licht_orange', gitter=False)
    k.griff((1.19, 3.46, 1.26), (1.62, 3.46, 1.26), (0, .03, .27), .012)
    k.rohr([(1.62, 2.72, 1.44), (1.70, 2.74, 1.70), (1.72, 2.74, 1.82)], .010, 'lack')
    k.box(1.63, 2.72, 1.78, 1.82, 2.755, 1.95, 'dunkel', .012)
    k.box(1.645, 2.717, 1.795, 1.805, 2.721, 1.935, 'spiegel', 0, klein=True)
    schaekel(k, .72, 3.86, .96)
    schaekel(k, .78, -3.80, .98, -1)
    abschleppseil(k, 1.70, -.9, 1.55, 1.632, 1)
    # Staukästen auf dem Kettenblech
    k.box(1.30, -2.30, 1.735, 1.82, -1.45, 1.90, 'lack', .012)
    k.box(1.29, -2.31, 1.885, 1.83, -1.44, 1.91, 'lack', .006)
    for y in (-2.1, -1.65):
        k.box(1.822, y - .02, 1.80, 1.835, y + .02, 1.90, 'stahl', .003, klein=True)
    for x, y in ((.55, 1.2), (1.05, -3.55)):
        k.oese((x, y, 1.61 if y > 0 else 1.74), r=.05)
    # Heck
    k.ruecklicht(1.55, -3.80, 1.60)
    k.box(1.18, -3.86, 1.24, 1.75, -3.80, 1.50, 'lack', .01)
    k.spiegel = False
    werkzeug(k, -.95, .55, 1.605)
    # Heckplatte: Auspuffgitter, Kisten, Kupplung
    for x0, x1 in ((-1.05, -.30), (.30, 1.05)):
        k.box(x0 - .03, -3.87, 1.20, x1 + .03, -3.78, 1.70, 'lack', .012)
        k.box(x0, -3.875, 1.23, x1, -3.84, 1.67, 'dunkel', 0)
        for i in range(9):
            z = 1.255 + i * .049
            k.box(x0, -.030, -.003, x1, .030, .003, 'russ', .001, m=at(0, -3.872, z) @ rot(-32, 0, 0), klein=True)
        for x in (x0 + .25, x0 + .5):
            k.box(x - .008, -3.90, 1.22, x + .008, -3.87, 1.68, 'lack', .002, klein=True)
    k.box(-.20, -3.95, .72, .20, -3.72, .98, 'lack', .02)
    k.dreh_([(.06, 0), (.06, .10), (.10, .12), (.10, .16), (.03, .17), (0, .17)], 'stahl', n=18, m=at(0, -3.93, .86) @ rot(90, 0, 0))
    k.box(-.22, -3.90, 1.28, .22, -3.80, 1.62, 'lack', .014)
    k.scharnier((0, -3.905, 1.60), 'x', .3)
    k.schrift("MIL 417", at(0, -3.903, 1.45) @ rot(90, 0, 0), .11, 'schrift')
    # Triebwerksdeck: zwei Lüfter, Gitter, Wartungsdeckel
    k.box(-1.16, -3.74, 1.735, 1.16, -1.40, 1.760, 'lack', .008)
    for x in (-.60, .60):
        k.dreh_([(.47, 0), (.47, .045), (.43, .055), (.40, .045), (.40, -.02), (0, -.02)], 'lack', n=48, m=at(x, -2.95, 1.76), zu=False)
        k.dreh_([(.40, .004), (0, .004)], 'dunkel', n=32, m=at(x, -2.95, 1.76), zu=False)
        for i in range(9):
            r = .06 + i * .040
            k.dreh_([(r - .006, .016), (r + .006, .016), (r + .010, .040), (r - .002, .040), (r - .006, .016)], 'lack', n=36, m=at(x, -2.95, 1.76), zu=False, klein=True)
        for i in range(6):
            k.box(.03, -.012, .034, .42, .012, .050, 'lack', .003, m=at(x, -2.95, 1.76) @ rot(0, 0, i * 60), klein=True)
        k.dreh_([(.07, .02), (.07, .055), (0, .06)], 'lack', n=20, m=at(x, -2.95, 1.76))
        for i in range(12):
            a = TAU * i / 12
            k.bolzen((x + .435 * math.cos(a), -2.95 + .435 * math.sin(a), 1.81), r=.010)
    k.gitter(-1.10, -2.36, -.10, -1.90, 1.76, laengs=False)
    k.gitter(.10, -2.36, 1.10, -1.90, 1.76, laengs=False)
    k.box(-.62, -1.82, 1.76, .62, -1.46, 1.782, 'lack', .006)
    for x in (-.55, -.18, .18, .55):
        k.bolzen((x, -1.78, 1.782)); k.bolzen((x, -1.50, 1.782))
    k.griff((-.3, -1.64, 1.78), (-.12, -1.64, 1.78), (0, 0, .05)); k.griff((.12, -1.64, 1.78), (.3, -1.64, 1.78), (0, 0, .05))
    k.dreh_([(.10, 0), (.10, .03), (.085, .045), (0, .05)], 'lack', n=24, m=at(-.88, -1.62, 1.76), fase=.004)
    k.dreh_([(.10, 0), (.10, .03), (.085, .045), (0, .05)], 'lack', n=24, m=at(.88, -1.62, 1.76), fase=.004)
    # Drehkranz
    k.dreh_([(1.12, 0), (1.12, .05), (1.06, .075), (.98, .075)], 'lack', n=64, m=at(0, .20, 1.60), zu=False)
    # Fahrerluke rechts vorn mit Winkelspiegeln, darunter Fahrerraum
    fx, fy = .62, 2.02
    k.dreh_([(.36, -.05), (.36, .025), (.33, .04), (.30, .04), (.30, -.02)], 'lack', n=40, m=at(fx, fy, 1.585), zu=False)
    k.dreh_([(.302, .035), (.300, -.05), (0, -.05)], 'dunkel', n=32, m=at(fx, fy, 1.585), zu=False)
    for d in (-32, 0, 32):
        a = math.radians(90 - d)
        k.winkelspiegel((fx + .43 * math.cos(a), fy + .43 * math.sin(a), 1.555), -d, .19)
    luke(k, 'luke_fahrer', (fx, fy, 1.628), .325, (fx - .40, fy, 1.64))
    # Fahrzeugnummer am Bug
    k.schrift("417", at(-.72, 3.05, 1.427) @ rot(-11.7, 0, 0) @ rot(0, 0, 180), .17)

    # --- Turm ---------------------------------------------------------------------------------------
    T = (0, .20, 1.66)
    k.gruppe('turm', T)
    zb, zd = 1.69, 2.40
    k.huelle([(sx * x, y, z) for sx in (-1, 1) for x, y, z in ((.62, 1.62, zb), (1.18, 1.15, zb), (1.30, -1.35, zb), (.62, 1.45, zd - .06), (1.12, .95, zd - .03), (1.22, -1.35, zd), (1.10, -1.45, zb + .02))], 'lack', .014)
    k.huelle([(sx * x, y, z) for sx in (-1, 1) for x, y, z in ((1.28, -1.25, 1.93), (1.20, -2.55, 2.0), (1.21, -1.25, zd), (1.16, -2.60, zd - .02), (1.2, -1.2, 1.80))], 'lack', .014)
    k.spiegel = True
    # Keilpanzerung vorn: Pfeilform mit Fuge
    k.huelle([(.36, 2.42, 2.03), (.36, 1.55, 1.71), (.36, 1.40, 2.36), (1.40, 1.62, 2.03), (1.42, .80, 1.71), (1.36, .66, 2.36), (.36, 1.2, 1.74), (.36, 1.0, 2.34), (1.40, .55, 2.03)], 'lack', .016)
    k.box(-.45, -.004, -.004, .45, .004, .004, 'dunkel', 0, m=at(.88, 1.35, 2.297) @ rot(0, 0, -36.5), klein=True)
    # Seitenmodule
    for i in range(2):
        y1 = .55 - i * .93
        y0 = y1 - .90
        k.huelle([(x, y, z) for y in (y0, y1) for x, z in ((1.24, 1.74), (1.40, 1.80), (1.43, 2.02), (1.37, 2.30), (1.22, 2.35))], 'lack', .012)
        for y in (y0 + .12, y1 - .12):
            k.bolzen((1.402, y, 2.17), (1, 0, .2), .020, .012)
            k.bolzen((1.418, y, 1.90), (1, 0, -.1), .020, .012)
    # Staukorb am Heck mit Gepäck
    for z in (2.02, 2.18, 2.34):
        k.rohr([(1.24, -1.45, z), (1.42, -1.50, z), (1.42, -2.95, z), (0, -2.95, z)], .012, 'lack', n=8)
    for x, y in ((1.42, -1.6), (1.42, -2.05), (1.42, -2.5), (1.36, -2.95), (.92, -2.95), (.46, -2.95), (0, -2.95)):
        k.rohr([(x, y, 2.01), (x, y, 2.35)], .010, 'lack', n=6)
    for y in (-1.6, -1.9, -2.2, -2.5, -2.8):
        k.rohr([(1.18, y, 2.015), (1.42, y, 2.015)], .008, 'lack', n=6)
    for x in (.15, .45, .75, 1.05):
        k.rohr([(x, -2.58, 2.015), (x, -2.95, 2.015)], .008, 'lack', n=6)
    nebelwerfer(k, (1.36, -1.42, 2.06), 1)
    k.oese((1.05, .62, 2.38), r=.06, drehung=60)
    k.oese((1.05, -2.2, 2.40), r=.06, drehung=90)
    k.spiegel = False
    k.plane((-1.15, -2.77, 2.13), (-.10, -2.77, 2.13), .105)
    k.plane((.05, -2.76, 2.11), (.75, -2.76, 2.11), .09, 'stoff_b')
    k.kanister(at(.98, -2.76, 2.02))
    k.box(1.215, -2.45, 2.02, 1.40, -1.95, 2.22, 'lack_b', .008); k.box(1.21, -2.455, 2.205, 1.405, -1.945, 2.235, 'lack_b', .005)
    k.plane((-1.30, -2.75, 2.12), (-1.30, -1.62, 2.12), .085, 'stoff_b')
    k.kanister(at(1.31, -1.72, 2.02) @ rot(0, 0, 90))
    # Dach: Platten, Luken, Optiken
    k.box(-1.0, -1.15, 2.385, 1.0, .55, 2.415, 'lack', .008)
    for x in (-.95, -.32, .32, .95):
        k.bolzen((x, -1.1, 2.415)); k.bolzen((x, .5, 2.415))
    cx, cy = .52, -.38
    k.dreh_([(.44, 0), (.44, .05), (.40, .10), (.33, .12), (.30, .12), (.30, .02)], 'lack', n=48, m=at(cx, cy, 2.41), zu=False)
    k.dreh_([(.302, .11), (.300, -.01), (0, -.01)], 'dunkel', n=32, m=at(cx, cy, 2.41), zu=False)
    for i in range(8):
        a = i * 45 + 22.5
        q = math.radians(90 - a)
        k.winkelspiegel((cx + .405 * math.cos(q), cy + .405 * math.sin(q), 2.445), -a, .17, h=.095)
    luke(k, 'luke_kommandant', (cx, cy, 2.545), .315, (cx, cy - .40, 2.545), 'turm')
    lx, ly = -.48, -.40
    k.dreh_([(.37, 0), (.37, .045), (.33, .055), (.30, .05), (.30, 0)], 'lack', n=40, m=at(lx, ly, 2.41), zu=False)
    k.dreh_([(.302, .045), (.30, -.005), (0, -.005)], 'dunkel', n=32, m=at(lx, ly, 2.41), zu=False)
    k.winkelspiegel((lx, ly + .47, 2.41), 0, .19)
    luke(k, 'luke_lader', (lx, ly, 2.462), .32, (lx, ly - .38, 2.46), 'turm')
    # Rundblickoptik des Kommandanten
    px, py = .02, .22
    k.dreh_([(.20, 0), (.20, .06), (.15, .08), (.15, .20), (.17, .21), (.17, .24), (.13, .25), (0, .25)], 'lack', n=36, m=at(px, py, 2.41), fase=.004)
    k.huelle([(px + sx * x, py + y, 2.66 + z) for sx in (-1, 1) for x, y, z in ((.14, .15, 0), (.14, -.13, 0), (.14, .17, .22), (.12, -.13, .20), (.11, .13, .27), (.10, -.10, .26))], 'lack', .012)
    k.box(px - .10, py + .150, 2.70, px + .03, py + .178, 2.87, 'optik', .004)
    k.box(px + .05, py + .150, 2.74, px + .11, py + .178, 2.83, 'optik', .004)
    # Zieloptik des Richtschützen mit Klappen
    k.huelle([(.70 + a, b, c) for a in (0, .42) for b, c in ((.62, 2.36), (1.02, 2.33), (1.02, 2.53), (.96, 2.57), (.66, 2.56))], 'lack', .012)
    k.box(.735, 1.012, 2.385, .885, 1.026, 2.515, 'optik', .004); k.box(.935, 1.012, 2.385, 1.085, 1.026, 2.515, 'optik', .004)
    k.box(.715, 1.03, 2.54, .905, 1.15, 2.552, 'lack', .003, m=at(0, 0, 0)); k.box(.915, 1.03, 2.54, 1.105, 1.15, 2.552, 'lack', .003)
    # MG auf Drehring beim Ladeschützen
    k.dreh_([(.47, .06), (.47, .085), (.43, .085), (.43, .06), (.47, .06)], 'lack', n=48, m=at(lx, ly, 2.41), zu=False)
    mg = at(lx + .05, ly + .50, 2.74)
    k.huelle([(lx + .05 + a, ly + .46 + b, c) for a in (-.04, .04) for b, c in ((-.06, 2.47), (.06, 2.47), (-.03, 2.68), (.03, 2.68))], 'lack', .006)
    rohrwaffe_mg(k, mg @ rot(3, 0, 0))
    for d in (-1, 1):
        k.huelle([(lx + .05 + d * a, ly + .62 + b, c) for b in (0, .012) for a, c in ((.07, 2.58), (.36, 2.60), (.40, 2.92), (.07, 2.98))], 'lack', .003, m=None)
    # Querwindfühler, Antennen, Wärmetauscher
    k.rohr([(-.05, -1.95, 2.39), (-.05, -1.95, 2.85)], .014, 'lack'); k.dreh_([(.03, 0), (.045, .05), (.02, .10), (0, .11)], 'dunkel', n=16, m=at(-.05, -1.95, 2.84))
    k.antenne((-.98, -2.35, 2.39), 2.3); k.antenne((.98, -2.42, 2.39), 1.9)
    k.gitter(-.75, -2.42, .75, -2.08, 2.392, schritt=.05, hoch=.03)
    k.box(-.62, -1.86, 2.39, -.22, -1.36, 2.62, 'lack', .014); k.gitter(-.60, -1.84, -.24, -1.38, 2.622, schritt=.05, hoch=.02)
    k.box(.25, -1.80, 2.39, .75, -1.40, 2.44, 'lack', .010); k.griff((.4, -1.6, 2.44), (.6, -1.6, 2.44), (0, 0, .05))
    k.schrift("417", at(1.420, -.55 - .30, 1.99) @ rot(0, 0, 90) @ rot(90, 0, 0) @ rot(-3, 0, 0), .20)
    k.schrift("417", at(-1.420, -.85, 1.99) @ rot(0, 0, -90) @ rot(90, 0, 0) @ rot(-3, 0, 0), .20)
    k.schrift("417", at(0, -2.965, 2.18) @ rot(90, 0, 0) @ at(0, 0, .012), .0001)

    # --- Rohr ---------------------------------------------------------------------------------------
    R = (0, 1.28, 2.03)
    k.gruppe('rohr', R, 'turm')
    k.huelle([(sx * x, y, z) for sx in (-1, 1) for x, y, z in ((.33, 1.20, 1.76), (.33, 1.20, 2.30), (.33, 1.70, 1.80), (.33, 1.62, 2.28), (.24, 2.02, 1.86), (.24, 1.98, 2.20))], 'lack', .02)
    k.zyl((.225, 1.90, 2.10), .035, .16, 'stahl', 'y', n=14)
    k.gruppe('lauf', R, 'rohr')
    b = [(.155, 0), (.155, .16), (.125, .20), (.112, .24), (.112, 1.50), (.118, 1.51), (.118, 1.55), (.108, 1.56), (.106, 2.10), (.135, 2.16), (.150, 2.26), (.150, 2.72), (.135, 2.82), (.100, 2.88), (.100, 3.70), (.106, 3.71), (.106, 3.75), (.096, 3.76), (.092, 4.92), (.098, 4.93), (.098, 5.06), (.072, 5.06), (.060, 5.05), (.060, 4.3), (0, 4.3)]
    k.dreh_(b, 'lack', n=40, m=at(0, 1.98, 2.03) @ rot(-90, 0, 0), zu=False)
    for y in (2.8, 3.3, 5.0, 5.9, 6.4):
        k.dreh_([(.100, -.012), (.1155, -.012), (.1155, .012), (.100, .012)], 'stahl', n=32, m=at(0, y, 2.03) @ rot(-90, 0, 0), zu=False, klein=True)
    k.box(-.03, 6.94, 2.115, .03, 7.03, 2.165, 'lack', .006)
    for i in range(4): # Abschussringe
        k.dreh_([(.1005 - .0012 * i, 0), (.1005 - .0012 * i, .035)], 'schrift', n=32, m=at(0, 5.10 + i * .075, 2.03) @ rot(-90, 0, 0), zu=False, klein=True)

    k.gruppe('rumpf')
    schwingarme(k, w, 1.13)
    raupe(k, w)
    k.info.update({'titel': 'Kampfpanzer', 'art': 'kette', 'laenge': 7.9, 'breite': 3.95, 'hoehe': 2.9, 'masse': 62000, 'vmax': 19.0, 'vrueck': 8.5,
                   'kiste': [[-1.85, -3.8, .5, 1.85, 3.9, 1.72]], 'turmkiste': [-1.4, -2.9, 1.75, 1.4, 2.0, 2.45], 'muendung': [0, 7.05, 2.03],
                   'rohr_grenzen': [-9, 20], 'kaliber': 120,
                   'plaetze': [{'name': 'Fahrer', 'art': 'fahrer', 'pos': [fx, fy - .05, 1.99], 'ausstieg': [2.6, 1.6, 0], 'luke': 'luke_fahrer'},
                               {'name': 'Kommandant', 'art': 'mitfahrer', 'pos': [cx, cy, 2.98], 'ausstieg': [2.6, -.4, 0], 'luke': 'luke_kommandant', 'knoten': 'turm'},
                               {'name': 'Richtschütze', 'art': 'schuetze', 'pos': [.81, 1.06, 2.45], 'ausstieg': [2.6, .6, 0], 'knoten': 'rohr'},
                               {'name': 'Ladeschütze', 'art': 'mitfahrer', 'pos': [lx, ly - .02, 2.93], 'ausstieg': [-2.6, -.4, 0], 'luke': 'luke_lader', 'knoten': 'turm'}],
                   'lampen': [[1.30, 3.45, 1.42], [-1.30, 3.45, 1.42]], 'auspuff': [[-.67, -3.95, 1.5], [.67, -3.95, 1.5]], 'luken': {'luke_fahrer': [0, 0, 1], 'luke_kommandant': [1, 0, 0], 'luke_lader': [1, 0, 0]}})
    return k


if __name__ == '__main__':
    import os, time
    z = sys.argv[1]
    os.makedirs(z, exist_ok=True)
    t = time.time()
    k = bau(z)
    schnell = 'schnell' in sys.argv
    k.fertig(f"{z}/kampfpanzer", ao=0 if schnell else 2048, proben=32)
    json.dump(k.info, open(f"{z}/kampfpanzer.json", 'w'), ensure_ascii=False)
    print("fertig in", round(time.time() - t), "s", k.mats)
