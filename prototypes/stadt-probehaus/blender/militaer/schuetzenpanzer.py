"""Schützenpanzer „Milan“: eigener Entwurf, 31 t, 30-mm-Kanone im unbemannten Turm, sechs Schützen, Heckrampe."""
import sys
from mil_aufbau import *


def bau():
    k = Modell("schuetzenpanzer")
    w = {'kette_b': .50, 'kette_x': 1.40, 'teilung': .152, 'kette_d': .045, 'rolle_r': .315, 'rolle_z': .379, 'rollen_y': [2.05 - .84 * i for i in range(6)],
         'trieb_r': .29, 'trieb': [2.98, .80], 'leit_r': .27, 'leit': [-2.92, .72], 'stuetz': [[1.55, .93], [0, .93], [-1.60, .93]], 'zaehne': 11}
    k.gruppe('rumpf')
    yr, ym = -3.40, -.62          # Mannschaftsraum
    # Vorderwagen massiv
    k.profil([(ym, .50), (2.75, .50), (3.30, .86), (3.42, 1.10), (3.30, 1.20), (1.55, 1.86), (1.25, 2.00), (ym, 2.00)], -1.13, 1.13, 'lack', .016)
    k.profil([(ym, 1.16), (3.22, 1.16), (3.32, 1.19), (1.55, 1.86), (1.25, 2.00), (ym, 2.00)], -1.60, 1.60, 'lack', .014)
    # Hinterwagen als Schale
    k.box(-1.13, yr, .50, 1.13, ym, .60, 'lack', .01)
    k.box(-1.60, yr, 1.955, 1.60, ym, 2.00, 'lack', .012)
    for s in (-1, 1):
        k.box(s * 1.07, yr, .50, s * 1.13, ym, 1.20, 'lack', .008)
        k.box(s * 1.07, yr, 1.16, s * 1.60, ym, 1.96, 'lack', .012)
        k.box(s * .78, yr - .03, .60, s * 1.60, yr + .05, 1.98, 'lack', .012)
    k.box(-.80, yr - .03, 1.86, .80, yr + .05, 2.0, 'lack', .010)
    mannschaftsraum(k, 1.065, yr + .02, ym - .01, .60, 1.95, 3)
    # Bugpanzerung
    for x0, x1 in ((-1.55, -.52), (-.50, .50), (.52, 1.55)):
        for i in range(2):
            y0, y1 = 3.20 - i * .82, 3.20 - (i + 1) * .82 + .03
            z = lambda y: 1.20 + (3.30 - y) * .377
            k.huelle([(x, y, z(y) + d) for x in (x0, x1) for y in (y0, y1) for d in (-.02, .055)], 'lack', .012)
            for x in (x0 + .08, x1 - .08):
                for y in (y0 - .10, y1 + .10):
                    k.bolzen((x, y, z(y) + .055), (0, .35, 1), .018, .012)
    k.spiegel = True
    # Seitenmodule über der Kette
    for i in range(6):
        y1 = 2.95 - i * 1.055
        y0 = y1 - 1.035
        zt = min(1.92, 1.20 + (3.30 - y1) * .36)
        zt0 = min(1.92, 1.20 + (3.30 - y0) * .36)
        k.huelle([(x, y, z) for x, a in ((1.602, 0), (1.70, .02)) for y, z in ((y0 + a, 1.16), (y1 - a, 1.16), (y0 + a, zt0 - a), (y1 - a, zt - a))], 'lack', .012)
        if zt > 1.45:
            for y in (y0 + .14, y1 - .14):
                for z in (1.28, zt - .14):
                    k.bolzen((1.70, y, z), (1, 0, 0), .022, .013)
        # Kettenschürze
        k.box(1.67, y0, .78, 1.695, y1, 1.18, 'lack', .006)
        k.box(1.672, y0 + .01, .64, 1.688, y1 - .01, .80, 'gummi', .004)
        k.bolzenreihe((1.695, y0 + .08, .84), (1.695, y1 - .08, .84), 4, (1, 0, 0), r=.011)
    k.profil([(2.95, 1.17), (3.28, 1.18), (3.45, 1.02), (3.47, .74), (3.455, .74), (3.43, 1.01), (3.27, 1.165), (2.95, 1.155)], 1.14, 1.68, 'gummi', .003)
    k.scheinwerfer((1.36, 3.22, 1.40), .075)
    k.griff((1.24, 3.24, 1.26), (1.52, 3.24, 1.26), (0, .06, .26), .012)
    k.scheinwerfer((1.10, 3.25, 1.37), .045, farbe='licht_orange', gitter=False)
    schaekel(k, .70, 3.36, .95)
    k.ruecklicht(1.44, yr - .03, 1.80)
    k.box(1.16, yr - .30, .98, 1.58, yr - .03, 1.55, 'lack', .014)          # Heckstaukasten
    for z in (1.12, 1.42):
        k.box(1.585, yr - .22, z - .02, 1.595, yr - .10, z + .02, 'stahl', .003, klein=True)
    k.rohr([(1.55, 1.85, 1.86), (1.72, 1.90, 1.98), (1.76, 1.90, 2.14)], .010, 'lack')
    k.box(1.67, 1.875, 2.10, 1.85, 1.91, 2.26, 'dunkel', .012); k.box(1.685, 1.871, 2.115, 1.835, 1.876, 2.245, 'spiegel', 0, klein=True)
    k.oese((1.35, 1.0, 2.0), r=.05); k.oese((1.35, -3.1, 2.0), r=.05)
    k.spiegel = False
    # Motordeck rechts vorn, Fahrer links
    k.gitter(.22, 1.30 - .62, 1.45, 1.20, 2.004, schritt=.05)
    k.gitter(.22, .02, 1.45, .60, 2.004, schritt=.05)
    k.box(1.60, .10, 1.66, 1.76, 1.10, 1.90, 'lack', .014)
    for i in range(7):
        k.box(1.755, .16 + i * .13, 1.69, 1.775, .24 + i * .13, 1.87, 'russ', .004, klein=True)
    fx, fy = -.80, 1.02
    k.dreh_([(.35, -.01), (.35, .03), (.32, .045), (.29, .045), (.29, -.01)], 'lack', n=40, m=at(fx, fy, 2.0), zu=False)
    k.dreh_([(.292, .04), (.29, .0), (0, .0)], 'dunkel', n=32, m=at(fx, fy, 2.002), zu=False)
    for d in (-34, 0, 34):
        a = math.radians(90 - d)
        k.winkelspiegel((fx + .42 * math.cos(a), fy + .42 * math.sin(a), 1.985), -d, .18)
    luke(k, 'luke_fahrer', (fx, fy, 2.05), .31, (fx, fy - .38, 2.05))
    # Dachluken hinten mit Winkelspiegeln
    for x in (-.55, .55):
        k.box(x - .42, -3.05, 1.995, x + .42, -1.75, 2.045, 'lack', .014)
        for y in (-2.8, -2.0):
            k.scharnier((x + (.42 if x > 0 else -.42), y, 2.045), 'y', .16)
        k.griff((x - .08, -2.4, 2.045), (x + .08, -2.4, 2.045), (0, 0, .05))
        k.winkelspiegel((x * 1.75, -2.1, 2.0), -90 if x > 0 else 90, .18); k.winkelspiegel((x * 1.75, -2.75, 2.0), -90 if x > 0 else 90, .18)
    werkzeug(k, 1.22, -1.55, 2.0, 1)
    abschleppseil(k, -1.36, -3.0, -.9, 2.02, 1)
    k.plane((-1.05, -1.42, 2.09), (-.15, -1.42, 2.09), .085)
    k.kanister(at(.35, -1.42, 2.0)); k.kanister(at(.78, -1.42, 2.0))
    k.antenne((-1.45, -3.2, 2.0), 2.2); k.antenne((1.45, -3.2, 2.0), 1.7)
    k.schrift("MIL 268", at(1.22, yr - .034, 1.72) @ rot(90, 0, 0), .07)
    k.schrift("268", at(1.703, -1.65, 1.62) @ rot(0, 0, 90) @ rot(90, 0, 0), .20)
    k.schrift("268", at(-1.703, -1.65, 1.62) @ rot(0, 0, -90) @ rot(90, 0, 0), .20)
    # Heckrampe
    k.gruppe('rampe', (0, yr - .03, .60))
    k.box(-.78, yr - .10, .58, .78, yr - .03, 1.86, 'lack', .016)
    k.box(-.70, yr - .032, .66, .70, yr - .012, 1.80, 'boden', .004)
    k.box(-.55, yr - .125, .75, .55, yr - .09, 1.30, 'lack', .012)
    for i in range(5):
        k.box(-.62, yr - .012, .74 + i * .22, .62, yr + .006, .77 + i * .22, 'stahl', .004, klein=True)
    k.griff((-.3, yr - .10, 1.55), (.3, yr - .10, 1.55), (0, -.06, 0), .012)
    for s in (-1, 1):
        k.scharnier((s * .5, yr - .08, .585), 'x', .22, .028)
        k.box(s * .66 - .05, yr - .13, 1.40, s * .66 + .05, yr - .09, 1.52, 'stahl', .008)
    # --- Turm (unbemannt)
    T = (.12, .02 - .42, 2.0)
    k.gruppe('turm', T)
    k.dreh_([(.72, 0), (.72, .05), (.66, .07), (0, .07)], 'lack', n=56, m=at(*T), fase=.004)
    x, y, z = T
    k.huelle([(x + sx * a, y + b, z + c) for sx in (-1, 1) for a, b, c in ((.34, 1.02, .16), (.70, .52, .10), (.74, -.70, .10), (.62, -.92, .14), (.30, .92, .40), (.56, .42, .56), (.60, -.68, .58), (.54, -.86, .52), (.34, 1.04, .26))], 'lack', .016)
    for s in (-1, 1):
        k.huelle([(x + s * a, y + b, z + c) for b in (-.60, .36) for a, c in ((.72, .14), (.82, .22), (.80, .42), (.60, .56))], 'lack', .012)
        for b in (-.5, -.1, .26):
            k.bolzen((x + s * .815, y + b, z + .32), (s, 0, .1), .016, .01)
        nebelwerfer(k, (x + s * .84, y - .62, z + .26), s, 2, 3)
    # Lenkflugkörper-Kasten links
    k.box(x - 1.08, y - .55, z + .22, x - .84, y + .65, z + .54, 'lack', .016)
    for c in (.30, .46):
        k.dreh_([(.062, 0), (.066, .01), (.058, .014), (0, .012)], 'dunkel', n=20, m=at(x - .96, y + .65, z + c) @ rot(-90, 0, 0))
    # Optik des Kommandanten, Zieloptik
    k.dreh_([(.15, 0), (.15, .07), (.12, .08), (.12, .14), (0, .14)], 'lack', n=30, m=at(x + .24, y - .30, z + .57), fase=.004)
    k.huelle([(x + .24 + sx * a, y - .30 + b, z + .70 + c) for sx in (-1, 1) for a, b, c in ((.13, .13, 0), (.13, -.12, 0), (.12, .14, .22), (.11, -.10, .22))], 'lack', .014)
    k.box(x + .15, y - .165, z + .74, x + .27, y - .150, z + .89, 'optik', .004); k.box(x + .285, y - .165, z + .77, x + .345, y - .150, z + .85, 'optik', .004)
    k.huelle([(x + .34 + a, y + b, z + c) for a in (0, .24) for b, c in ((.36, .46), (.70, .40), (.70, .56), (.40, .64))], 'lack', .012)
    k.box(x + .37, y + .695, z + .425, x + .55, y + .712, z + .54, 'optik', .004)
    k.antenne((x - .45, y - .75, z + .54), 1.5)
    k.box(x - .45, y - .5, z + .56, x - .05, y + .1, z + .60, 'lack', .01)
    k.griff((x - .35, y - .2, z + .60), (x - .15, y - .2, z + .60), (0, 0, .05))
    R = (x, y + .78, z + .32)
    k.gruppe('rohr', R, 'turm')
    k.huelle([(x + sx * a, y + b, z + c) for sx in (-1, 1) for a, b, c in ((.17, .80, .14), (.17, .80, .50), (.17, 1.12, .20), (.17, 1.08, .46), (.12, 1.34, .24), (.12, 1.32, .42))], 'lack', .014)
    k.zyl((x + .13, y + 1.05, z + .38), .022, .34, 'stahl', 'y', n=12)
    k.gruppe('lauf', R, 'rohr')
    k.dreh_([(.062, 0), (.062, .30), (.050, .33), (.046, .75), (.038, .78), (.032, 2.10), (.046, 2.12), (.048, 2.36), (.040, 2.40), (.018, 2.40), (.016, 2.0), (0, 2.0)], 'lack', n=28, m=at(x, y + 1.30, z + .32) @ rot(-90, 0, 0), zu=False)
    for i in range(5):
        k.dreh_([(.048, 0), (.055, .006), (.055, .018), (.048, .024)], 'stahl', n=20, m=at(x, y + 3.44 + i * .045, z + .32) @ rot(-90, 0, 0), zu=False, klein=True)
    k.gruppe('rumpf')
    schwingarme(k, w, 1.12)
    raupe(k, w)
    k.info.update({'titel': 'Schützenpanzer', 'art': 'kette', 'laenge': 7.0, 'breite': 3.4, 'hoehe': 2.9, 'masse': 31000, 'vmax': 19.5, 'vrueck': 9.0, 'anzug': 3.0,
                   'kiste': [[-1.6, -3.5, .5, 1.6, 3.2, 1.98]], 'turmkiste': [-.9, -1.3, 2.0, .95, .5, 2.6], 'muendung': [x, y + 3.72, z + .32], 'rohr_grenzen': [-10, 45],
                   'kaliber': 30, 'ladezeit': .3, 'rueckstoss': .08, 'turmtempo': 1.0,
                   'plaetze': [{'name': 'Fahrer', 'art': 'fahrer', 'pos': [fx, fy - .03, 2.42], 'ausstieg': [-2.4, 1.0, 0], 'luke': 'luke_fahrer'},
                               {'name': 'Richtschütze', 'art': 'schuetze', 'pos': [x + .46, y + .76, z + .49], 'ausstieg': [2.4, .4, 0], 'knoten': 'rohr'}] +
                              [{'name': f'Schütze {i + 1}', 'art': 'mitfahrer', 'pos': [s * .74, -3.38 + .15 + (j + .5) * .8167, 1.42], 'dreh': s * 1.5708, 'ausstieg': [0, -5.6, 0]} for i, (s, j) in enumerate([(s, j) for j in range(3) for s in (-1, 1)])],
                   'lampen': [[1.36, 3.28, 1.40], [-1.36, 3.28, 1.40]], 'auspuff': [[1.80, .6, 1.78]], 'luken': {'luke_fahrer': [1, 0, 0], 'rampe': [.93, 0, 0]}})
    return k


if __name__ == '__main__':
    schreiben(bau(), sys.argv[1], 'schuetzenpanzer')
