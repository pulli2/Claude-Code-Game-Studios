"""Transportpanzer 8x8 „Luchs-T“: eigener Entwurf, 26 t, acht Schützen, Heckrampe, fernbediente Waffenstation."""
import sys
from mil_aufbau import *


def bau():
    k = Modell("radpanzer")
    r = .585
    A = [2.62, 1.26, -.62, -1.98]
    k.info['laufwerk'] = {'r': r, 'spur': 2.42, 'achsen': [{'y': A[0], 'lenkt': 1.0}, {'y': A[1], 'lenkt': .7}, {'y': A[2]}, {'y': A[3]}]}
    k.gruppe('rumpf')
    yr, ym = -3.72, .30
    zo = 2.34                                       # Dach
    # Bugteil massiv, Hinterwagen als Schale mit V-Boden
    k.profil([(ym, .62), (3.05, .62), (3.72, .98), (3.86, 1.30), (3.62, 1.52), (2.20, 2.16), (1.80, zo), (ym, zo)], -.96, .96, 'lack', .016)
    k.huelle([(sx * x, y, z) for sx in (-1, 1) for x, y, z in ((.96, yr, .62), (.35, yr, .46), (.96, 3.0, .62), (.35, 2.9, .46), (.96, yr, .66), (.96, 3.05, .66))], 'lack', .014)
    k.box(-.96, yr, .62, .96, ym, .72, 'lack', .006)
    # Seitenwände mit Radkästen: oben nach innen geneigt
    def seite(s):
        unten = [(yr, 1.02), (A[3] - .74, 1.02)]
        for y in (A[3], A[2]):
            unten += bogen(y, r, .735, 150, 30, 9)
        unten += [((A[2] + A[1]) / 2 - .16, .92), ((A[2] + A[1]) / 2 + .18, .92)]
        for y in (A[1], A[0]):
            unten += bogen(y, r, .735, 150, 30, 9)
        unten += [(3.62, 1.10), (3.86, 1.30), (3.62, 1.52), (3.40, 1.62), (yr, 1.62)]
        k.profil(unten, s * .955, s * 1.44, 'lack', .010)
        k.huelle([(s * x, y, z) for x, y, z in ((1.44, yr, 1.62), (1.44, 3.40, 1.62), (1.02, yr, 1.62), (1.02, 3.40, 1.62), (1.24, yr, zo), (1.24, 1.80, zo), (1.02, yr, zo), (1.02, 1.80, zo), (1.36, 2.20, 1.90), (1.02, 2.20, 2.16), (1.25, 2.20, 2.16))], 'lack', .012)
        for y in A: # Radkastenauskleidung
            k.profil(bogen(y, r, .735, 170, 10, 12) + bogen(y, r, .75, 10, 170, 12), s * .90, s * 1.43, 'dunkel', 0)
    for s in (-1, 1):
        seite(s)
    k.box(-1.24, yr, zo - .05, 1.24, ym + .3, zo, 'lack', .012)
    k.box(-1.40, yr - .05, 1.02, -.76, yr + .04, 1.62, 'lack', .012); k.box(.76, yr - .05, 1.02, 1.40, yr + .04, 1.62, 'lack', .012)
    for s in (-1, 1):
        k.huelle([(s * x, y, z) for y in (yr - .05, yr + .04) for x, z in ((1.42, 1.62), (.76, 1.62), (.76, zo), (1.235, zo))], 'lack', .012)
    k.box(-.80, yr - .05, 2.18, .80, yr + .04, zo, 'lack', .010); k.box(-.96, yr - .05, .60, .96, yr + .02, .74, 'lack', .01)
    mannschaftsraum(k, 1.015, yr + .05, ym - .01, .72, zo - .05, 4)
    # Bugpanzerung und Details
    k.spiegel = True
    for i in range(6): # Seitenpanzer oben
        y1 = 3.0 - i * 1.10 if i else 2.75
        y0 = 3.0 - (i + 1) * 1.10 + .03
        if y0 < yr: break
        X = lambda z: 1.44 - (z - 1.62) * .2778
        zt = 2.24 if y1 < 2.0 else 1.95
        k.huelle([(X(z) + d, y, z) for y in (y0, y1) for z in (1.68, zt) for d in (.0, .055)], 'lack', .010)
        for y in (y0 + .13, y1 - .13):
            for z in (1.78, zt - .10):
                k.bolzen((X(z) + .055, y, z), (1, 0, .27), .018, .011)
    k.box(1.44, A[3] - .70, 1.30, 1.50, 3.2, 1.36, 'lack', .01)
    k.scheinwerfer((1.18, 3.58, 1.66), .080)
    k.scheinwerfer((.96, 3.62, 1.64), .050, farbe='licht_orange', gitter=False)
    k.griff((.86, 3.58, 1.50), (1.32, 3.58, 1.50), (0, .10, .30), .012)
    schaekel(k, .62, 3.74, 1.06)
    k.ruecklicht(1.18, yr - .05, 1.50, .2, .10)
    schaekel(k, .86, yr - .03, .86, -1)
    k.oese((1.0, 1.4, zo), r=.05); k.oese((1.0, -3.4, zo), r=.05)
    k.spiegel = False
    for s in (-1, 1):
        spiegel_arm(k, (s * 1.22, 2.10, 2.12), s, .17, .30)
        nebelwerfer(k, (s * 1.22, 1.45, zo - .02), s, 1, 4)
    k.huelle([(sx * .80, y, z) for sx in (-1, 1) for y, z in ((3.80, 1.42), (3.60, 1.56), (2.32, 2.14), (2.28, 2.10), (3.84, 1.36), (3.58, 1.50))], 'lack', .014)
    for x in (-.7, 0, .7):
        for y in (3.4, 2.9, 2.5):
            k.bolzen((x, y, 1.56 + (3.60 - y) * .453 + .008), (0, .45, 1), .018, .012)
    k.box(-.52, 3.86, 1.16, .52, 3.93, 1.40, 'lack', .012)
    k.schrift("MIL 582", at(0, 3.932, 1.28) @ rot(90, 0, 0) @ rot(0, 180, 0), .10)
    # Fahrer links, Motor rechts vorn
    fx, fy = -.58, 1.62
    k.dreh_([(.34, -.01), (.34, .03), (.31, .045), (.285, .045), (.285, -.01)], 'lack', n=40, m=at(fx, fy, zo), zu=False)
    k.dreh_([(.287, .04), (.285, .0), (0, .0)], 'dunkel', n=32, m=at(fx, fy, zo + .002), zu=False)
    for d in (-36, 0, 36):
        a = math.radians(90 - d)
        k.winkelspiegel((fx + .41 * math.cos(a), fy + .41 * math.sin(a), zo - (.10 if d == 0 else .03)), -d, .19, h=.12)
    luke(k, 'luke_fahrer', (fx, fy, zo + .05), .305, (fx, fy - .38, zo + .05))
    k.gitter(.10, 1.05, .98, 1.72, zo + .004, schritt=.05)
    k.gitter(.10, .50, .98, 1.0, zo + .004, schritt=.05)
    k.box(1.36, .75, 1.72, 1.56, 1.65, 2.02, 'lack', .016)
    for i in range(8):
        k.box(1.555, .80 + i * .105, 1.76, 1.572, .865 + i * .105, 1.98, 'russ', .003, klein=True)
    # Dachluken hinten
    for x in (-.55, .55):
        for y in (-2.7, -1.75):
            k.box(x - .36, y - .40, zo - .005, x + .36, y + .40, zo + .045, 'lack', .012)
            k.griff((x - .08, y, zo + .045), (x + .08, y, zo + .045), (0, 0, .05)); k.scharnier((x + (.36 if x > 0 else -.36), y, zo + .045), 'y', .16)
    k.plane((-1.0, -.95, zo + .10), (-.25, -.95, zo + .10), .10); k.plane((.35, -.98, zo + .085), (1.05, -.98, zo + .085), .085, 'stoff_b')
    # Seitliche Halter: Kanister, Schanzzeug, Spaten, Bergeseil
    for y in (-3.05, -2.65 - .0):
        pass
    k.box(1.40, -3.55, 1.05, 1.62, -2.90, 1.08, 'lack', .005); k.kanister(at(1.52, -3.36, 1.08) @ rot(0, 0, 90)); k.kanister(at(1.52, -3.02 + .0, 1.08) @ rot(0, 0, 90)) if False else None
    k.rohr([(1.44, -3.57, 1.34), (1.62, -3.57, 1.34), (1.62, -3.15, 1.34), (1.44, -3.15, 1.34)], .009, 'gurt')
    k.box(-1.62, -3.55, 1.05, -1.40, -2.95, 1.60, 'lack', .014)
    for z in (1.2, 1.45):
        k.box(-1.632, -3.30, z - .02, -1.62, -3.18, z + .02, 'stahl', .003, klein=True)
    abschleppseil(k, .92, -3.3, -1.3, zo + .02, 1) if False else None
    k.antenne((-1.05, -3.45, zo), 2.2); k.antenne((1.05, -3.45, zo), 1.8)
    for s in (-1, 1):
        k.schrift("582", at(s * 1.507, .33, 1.13) @ rot(0, 0, 90 * s) @ rot(90, 0, 0) @ at(0, 0, -.064), .16)
    # Unterboden: Achsen, Federbeine
    for y in A:
        k.zyl((-1.05, y, r), .07, 2.10, 'dunkel', 'x', n=16)
        for s in (-1, 1):
            k.zyl((s * .99, y + .16, r - .05), .06, .62, 'stahl', 'z', n=16)
            k.huelle([(s * a, y + b, z) for a, b, z in ((.80, -.22, .55), (.80, .22, .55), (.80, -.22, .66), (.80, .22, .66), (1.06, -.06, .52), (1.06, .06, .52), (1.06, -.06, .64), (1.06, .06, .64))], 'dunkel', .01)
    # Rampe
    k.gruppe('rampe', (0, yr - .05, .74))
    k.box(-.76, yr - .12, .72, .76, yr - .05, 2.18, 'lack', .016)
    k.box(-.68, yr - .052, .80, .68, yr - .03, 2.10, 'boden', .004)
    k.box(-.30, yr - .145, .95, .30, yr - .11, 2.0, 'lack', .012); k.box(.18, yr - .165, 1.42, .26, yr - .14, 1.52, 'stahl', .006)
    k.box(-.10, yr - .155, 1.72, .10, yr - .14, 1.84, 'optik', .004, klein=True)
    for i in range(5):
        k.box(-.60, yr - .03, .88 + i * .25, .60, yr - .012, .91 + i * .25, 'stahl', .004, klein=True)
    for s in (-1, 1):
        k.scharnier((s * .5, yr - .10, .725), 'x', .22, .028)
        k.kanister(at(s * .53, yr - .225, 1.0)); k.box(s * .34, yr - .32, .97, s * .72, yr - .12, 1.0, 'lack', .004); k.rohr([(s * .34, yr - .12, 1.26), (s * .34, yr - .32, 1.26), (s * .72, yr - .32, 1.26), (s * .72, yr - .12, 1.26)], .008, 'gurt')
    k.gruppe('rumpf')
    waffenstation(k, (.10, -.12, zo), 'rumpf')
    k.gruppe('rad', vorlage=True); k.reifen(r, .37, .30, 'lack_b')
    k.info.update({'titel': 'Transportpanzer', 'art': 'rad', 'laenge': 7.7, 'breite': 3.0, 'hoehe': 3.0, 'masse': 26000, 'vmax': 28.0, 'vrueck': 8.0, 'anzug': 2.6, 'schwerpunkt': .95, 'einschlag': 30, 'leistung': 17,
                   'kiste': [[-1.42, -3.75, .75, 1.42, 3.6, 2.3]], 'muendung': [.10, 1.18, zo + .40], 'rohr_grenzen': [-12, 50], 'kaliber': 12.7, 'ladezeit': .11, 'rueckstoss': 0, 'turmtempo': 1.6,
                   'plaetze': [{'name': 'Fahrer', 'art': 'fahrer', 'pos': [fx, fy - .02, 2.78], 'ausstieg': [-2.3, 1.6, 0], 'luke': 'luke_fahrer'},
                               {'name': 'Bordschütze', 'art': 'schuetze', 'pos': [.42, .12, zo + .42], 'ausstieg': [2.3, 0, 0], 'knoten': 'rohr'}] +
                              [{'name': f'Schütze {i + 1}', 'art': 'mitfahrer', 'pos': [s * .70, yr + .20 + (j + .5) * .915, 1.55], 'dreh': s * 1.5708, 'ausstieg': [0, -6.0, 0]} for i, (j, s) in enumerate([(j, s) for j in range(4) for s in (-1, 1)])],
                   'lampen': [[1.18, 3.64, 1.66], [-1.18, 3.64, 1.66]], 'auspuff': [[1.6, 1.2, 1.87]], 'luken': {'luke_fahrer': [1, 0, 0], 'rampe': [1.05, 0, 0]}})
    return k


if __name__ == '__main__':
    schreiben(bau(), sys.argv[1], 'radpanzer')
