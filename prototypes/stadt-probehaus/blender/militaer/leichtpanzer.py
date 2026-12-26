"""Kleiner Panzer „Wiesel“-Klasse, eigener Entwurf „Dachs“: 5 t, zwei Mann, 20-mm-Kanone, luftverladbar."""
import sys
from mil_aufbau import *


def bau():
    k = Modell("leichtpanzer")
    w = {'kette_b': .26, 'kette_x': .80, 'teilung': .098, 'kette_d': .034, 'rolle_r': .235, 'rolle_z': .288, 'rollen_y': [1.02 - .56 * i for i in range(4)],
         'trieb_r': .185, 'trieb': [1.62, .52], 'leit_r': .21, 'leit': [-1.36, .40], 'stuetz': [[.55, .66], [-.45, .66]], 'zaehne': 9}
    k.gruppe('rumpf')
    k.profil([(-1.72, .62), (-1.55, .34), (1.55, .34), (1.92, .62), (1.95, .74), (1.05, 1.12), (.72, 1.30), (-1.72, 1.30)], -.65, .65, 'lack', .012)
    k.profil([(-1.72, .82), (1.72, .80), (1.86, .775), (1.05, 1.12), (.72, 1.30), (-1.72, 1.30)], -.955, .955, 'lack', .010)
    k.spiegel = True
    k.profil([(1.60, .80), (1.86, .785), (2.0, .66), (2.02, .42), (2.008, .42), (1.985, .655), (1.85, .77), (1.60, .788)], .67, .945, 'gummi', .002)
    k.box(.935, -1.70, .60, .952, 1.50, .82, 'lack', .005)
    k.box(.938, -1.68, .50, .949, 1.45, .61, 'gummi', .003)
    k.bolzenreihe((.952, -1.6, .64), (.952, 1.4, .64), 12, (1, 0, 0), r=.009)
    for i in range(3): # Staukästen und Platten an der Seite
        y0 = -1.66 + i * .74
        k.huelle([(x, y, z) for x, a in ((.956, 0), (1.02, .015)) for y in (y0 + a, y0 + .71 - a) for z in (.86 + a, 1.26 - a)], 'lack', .010)
        for y in (y0 + .09, y0 + .62):
            for z in (.94, 1.18):
                k.bolzen((1.02, y, z), (1, 0, 0), .014, .009)
    k.scheinwerfer((.80, 1.68, .98), .058)
    k.griff((.70, 1.68, .87), (.92, 1.68, .87), (0, .03, .20), .009)
    schaekel(k, .42, 1.90, .60)
    k.ruecklicht(.80, -1.72, 1.16, .13, .07)
    k.rohr([(.90, .95, 1.17), (1.02, .98, 1.26), (1.05, .98, 1.38)], .008, 'lack')
    k.box(.98, .96, 1.36, 1.12, .985, 1.48, 'dunkel', .010); k.box(.99, .956, 1.37, 1.11, .961, 1.47, 'spiegel', 0, klein=True)
    k.oese((.78, .55, 1.30), r=.035, d=.010); k.oese((.78, -1.55, 1.30), r=.035, d=.010)
    k.spiegel = False
    # Bug: Wellenbrecher, Zusatzpanzer, Nummer
    for x0, x1 in ((-.60, -.01), (.01, .60)):
        k.huelle([(x, y, .74 + (1.95 - y) * .422 + d) for x in (x0, x1) for y in (1.84, 1.12) for d in (-.01, .035)], 'lack', .008)
        for x in (x0 + .06, x1 - .06):
            for y in (1.75, 1.2):
                k.bolzen((x, y, .74 + (1.95 - y) * .422 + .035), (0, .4, 1), .013, .009)
    # Motor vorn links: Gitter, Auspuff
    k.gitter(-.86, .10, -.12, .66, 1.302, schritt=.04, hoch=.028)
    k.zyl((-1.02, -.10, 1.10), .055, .62, 'russ', 'y', n=20); k.dreh_([(.06, 0), (.066, .02), (.066, .50), (.06, .52)], 'lack', n=20, m=at(-1.02, -.05, 1.10) @ rot(-90, 0, 0), zu=False)
    k.rohr([(-1.02, -.10, 1.10), (-1.02, -.22, 1.10), (-1.03, -.32, 1.16)], .03, 'russ', n=12)
    fx, fy = .42, .42
    k.dreh_([(.30, -.01), (.30, .025), (.275, .04), (.25, .04), (.25, -.01)], 'lack', n=36, m=at(fx, fy, 1.30), zu=False)
    k.dreh_([(.252, .035), (.25, .0), (0, .0)], 'dunkel', n=28, m=at(fx, fy, 1.302), zu=False)
    for d in (-36, 0, 36):
        a = math.radians(90 - d)
        k.winkelspiegel((fx + .35 * math.cos(a), fy + .35 * math.sin(a), 1.285), -d, .15, h=.075)
    luke(k, 'luke_fahrer', (fx, fy, 1.345), .27, (fx + .33, fy, 1.345), dick=.035)
    # Heck: Tür, Kanister, Gepäck
    k.box(-.40, -1.76, .58, .40, -1.71, 1.24, 'lack', .012)
    k.scharnier((-.41, -1.75, .75), 'z', .12); k.scharnier((-.41, -1.75, 1.08), 'z', .12)
    k.box(.28, -1.785, .86, .36, -1.755, .96, 'stahl', .006)
    k.zyl((0, -1.77, .92), .075, .02, 'lack', '-y', n=20)
    k.kanister(at(-.60, -1.83, .74)); k.kanister(at(.60, -1.83, .74))
    for x in (-.60, .60):
        k.box(x - .20, -1.93, .72, x + .20, -1.72, .745, 'lack', .004)
        k.rohr([(x - .20, -1.72, .95), (x - .20, -1.925, .95), (x + .20, -1.925, .95), (x + .20, -1.72, .95)], .008, 'gurt')
    k.plane((-.75, -1.50, 1.375), (.75, -1.50, 1.375), .075)
    werkzeug(k, -.86, -1.25, 1.30, 1)
    k.antenne((.82, -1.30, 1.30), 1.9)
    k.schrift("MIL 031", at(0, -1.763, 1.14) @ rot(90, 0, 0), .06)
    k.schrift("031", at(-.30, 1.48, .74 + (1.95 - 1.48) * .422 + .036) @ rot(-22.9, 0, 0) @ rot(0, 0, 180), .13)
    T = (-.12, -.55, 1.30)
    x, y, z = T
    k.gruppe('turm', T)
    k.dreh_([(.56, 0), (.56, .04), (.52, .055), (0, .055)], 'lack', n=48, m=at(*T), fase=.003)
    k.huelle([(x + sx * a, y + b, z + c) for sx in (-1, 1) for a, b, c in ((.24, .62, .10), (.48, .30, .07), (.52, -.42, .07), (.36, -.60, .09), (.22, .52, .34), (.38, .22, .42), (.42, -.36, .42), (.30, -.52, .38))], 'lack', .012)
    for s in (-1, 1):
        nebelwerfer(k, (x + s * .56, y + .10, z + .16), s, 1, 3)
    k.dreh_([(.28, 0), (.28, .035), (.25, .045), (.225, .04), (.225, 0)], 'lack', n=36, m=at(x + .10, y - .12, z + .41), zu=False)
    k.dreh_([(.227, .035), (.225, -.0), (0, -.0)], 'dunkel', n=28, m=at(x + .10, y - .12, z + .415), zu=False)
    luke(k, 'luke_kommandant', (x + .10, y - .12, z + .455), .245, (x + .10, y - .42, z + .455), 'turm', dick=.035)
    k.winkelspiegel((x + .10, y + .20, z + .40), 0, .16, h=.08); k.winkelspiegel((x - .24, y - .05, z + .40), 60, .14, h=.07); k.winkelspiegel((x + .40, y - .02, z + .385), -60, .14, h=.07)
    k.huelle([(x - .34 + a, y + b, z + c) for a in (0, .20) for b, c in ((.10, .38), (.38, .32), (.38, .48), (.14, .54))], 'lack', .010)
    k.box(x - .315, y + .376, z + .345, x - .165, y + .390, z + .465, 'optik', .003)
    R = (x + .02, y + .46, z + .23)
    k.gruppe('rohr', R, 'turm')
    k.huelle([(R[0] + sx * a, y + b, z + c) for sx in (-1, 1) for a, b, c in ((.13, .46, .10), (.13, .46, .36), (.13, .72, .14), (.13, .70, .32), (.08, .88, .17), (.08, .87, .29))], 'lack', .010)
    k.gruppe('lauf', R, 'rohr')
    k.dreh_([(.044, 0), (.044, .18), (.032, .20), (.028, .70), (.022, .72), (.019, 1.45), (.032, 1.46), (.032, 1.62), (.012, 1.62), (.010, 1.4), (0, 1.4)], 'stahl', n=22, m=at(R[0], y + .85, R[2]) @ rot(-90, 0, 0), zu=False, ton=.3)
    k.gruppe('rumpf')
    schwingarme(k, {**w, 'rollen_y': []}, .64)
    for yy in w['rollen_y']:
        for s in (-1, 1):
            k.huelle([(s * (.65 + d), yy + a, zz) for d in (0, .04) for a, zz in ((-.05, .24), (-.05, .34), (.26, .36), (.26, .46), (.02, .23))], 'lack', .012)
    raupe(k, w)
    k.info.update({'titel': 'Kleiner Panzer', 'art': 'kette', 'laenge': 3.9, 'breite': 2.05, 'hoehe': 1.9, 'masse': 5000, 'vmax': 20.0, 'vrueck': 9.0, 'anzug': 3.6, 'schwerpunkt': .55, 'federweg': .07,
                   'kiste': [[-.95, -1.85, .36, .95, 1.75, 1.28]], 'turmkiste': [-.65, -1.1, 1.3, .4, .05, 1.72], 'muendung': [R[0], y + 2.50, R[2]], 'rohr_grenzen': [-10, 45],
                   'kaliber': 20, 'ladezeit': .14, 'rueckstoss': .05, 'turmtempo': 1.2,
                   'plaetze': [{'name': 'Fahrer', 'art': 'fahrer', 'pos': [fx, fy - .02, 1.68], 'ausstieg': [1.7, .4, 0], 'luke': 'luke_fahrer'},
                               {'name': 'Kommandant', 'art': 'mitfahrer', 'pos': [x + .10, y - .12, z + .82], 'ausstieg': [1.7, -.6, 0], 'luke': 'luke_kommandant', 'knoten': 'turm'},
                               {'name': 'Richtschütze', 'art': 'schuetze', 'pos': [x - .24, y + .42, z + .41], 'ausstieg': [1.7, -.6, 0], 'knoten': 'rohr'}],
                   'lampen': [[.80, 1.72, .98], [-.80, 1.72, .98]], 'auspuff': [[-1.03, -.36, 1.18]], 'luken': {'luke_fahrer': [0, -1, 0], 'luke_kommandant': [1, 0, 0]}})
    return k


if __name__ == '__main__':
    schreiben(bau(), sys.argv[1], 'leichtpanzer')
