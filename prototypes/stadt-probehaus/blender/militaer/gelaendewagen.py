"""Gepanzerter Geländewagen 4x4 „Fuchsbau“: eigener Entwurf, vier Türen, offener Drehring mit MG, Ladefläche."""
import sys
from mil_aufbau import *


def bau():
    k = Modell("gelaendewagen")
    r = .47
    A = [1.68, -1.62]
    k.info['laufwerk'] = {'r': r, 'spur': 1.86, 'achsen': [{'y': A[0], 'lenkt': 1.0}, {'y': A[1]}]}
    k.gruppe('rumpf')
    b, bo = 1.06, .93
    zb, zf, zd = .62, 1.30, 1.98
    yv, yh = 1.02, -1.02                 # Kabine
    # Rahmen, Achsen
    for s in (-1, 1):
        k.box(s * .42, -2.45, .52, s * .52, 2.45, .66, 'dunkel', .01)
        for y in A:
            k.huelle([(s * a, y + c, z) for a, c, z in ((.50, -.20, .46), (.50, .20, .46), (.50, -.20, .54), (.50, .20, .54), (.84, -.05, .42), (.84, .05, .42), (.84, -.05, .50), (.84, .05, .50))], 'dunkel', .008)
            k.dreh_([(.055, 0), (.055, .16), (.062, .17), (.062, .42), (0, .42)], 'dunkel', n=18, m=at(s * .72, y + .02, .46)); 
            for i in range(6):
                k.dreh_([(.075, -.008), (.090, 0), (.075, .008), (.060, 0), (.075, -.008)], 'stahl', n=20, m=at(s * .72, y + .02, .53 + i * .05), zu=False, klein=True)
    for y in A:
        k.zyl((-.78, y, r), .045, 1.56, 'dunkel', 'x', n=14); k.dreh_([(0, -.14), (.10, -.12), (.14, 0), (.10, .12), (0, .14)], 'dunkel', n=20, m=at(0, y, r) @ rot(90, 0, 0))
    k.box(-.40, .2, .50, .40, 2.1, .72, 'dunkel', .03)
    # Vorderwagen: Haube, Kotflügel, Grill
    k.huelle([(sx * x, y, z) for sx in (-1, 1) for x, y, z in ((.68, 2.42, .74), (.68, yv, .74), (.66, 2.44, 1.10), (.62, 2.36, 1.17), (.68, yv, 1.33), (.68, yv, 1.2))], 'lack', .025, seg=3)
    k.box(-.50, 2.425, .78, .50, 2.46, 1.09, 'lack', .012)
    for i in range(9):
        x = -.44 + i * .11
        k.box(x - .034, 2.44, .82, x + .034, 2.466, 1.05, 'dunkel', .012, klein=True)
    for x0, x1 in ((-.42, -.06), (.06, .42)):
        k.gitter(x0, 1.30, x1, 1.75, 1.268, schritt=.04, hoch=.02) if False else None
    k.box(-.30, 1.30, 1.255, .30, 2.10, 1.29, 'lack', .012, m=at(0, 1.7, 1.27) @ rot(-6.8, 0, 0) @ at(0, -1.7, -1.27))
    for x in (-.45, .45):
        k.griff((x - .06, 2.0, 1.20), (x + .06, 2.0, 1.20), (0, 0, .045), .008)
    for s in (-1, 1):
        # Kotflügel mit Radausschnitt
        for y, vorn in ((A[0], True), (A[1], False)):
            a0, a1 = y - .78, y + .78
            oben = 1.17 if vorn else 1.22
            p = [(a0, .74)] + bogen(y, r, .595, 166, 14, 14) + [(a1 if not vorn else 2.40, .74), (a1 - .02 if not vorn else 2.42, oben - .06), (a1 - .08 if not vorn else 2.34, oben), (a0 + .02, oben + (.06 if vorn else 0))]
            k.profil(p, s * .66, s * b, 'lack', .014)
            k.profil(bogen(y, r, .60, 176, 4, 16) + bogen(y, r, .565, 4, 176, 16), s * (b - .06), s * (b + .055), 'dunkel', .008)
            k.profil(bogen(y, r, .592, 172, 8, 14) + bogen(y, r, .60, 8, 172, 14), s * .62, s * (b - .02), 'dunkel', 0)
        k.scheinwerfer((s * .80, 2.43, .98), .080, mat='dunkel', gitter=True)
        k.box(s * .92, 2.40, .93, s * 1.03, 2.445, 1.03, 'licht_orange', .01, klein=True)
        k.box(s * .67, 2.40, .80, s * 1.04, 2.425, 1.12, 'lack', .008)
    # Stoßstange mit Seilwinde
    k.huelle([(sx * x, y, z) for sx in (-1, 1) for x, y, z in ((1.04, 2.46, .50), (1.04, 2.46, .72), (1.04, 2.36, .50), (1.04, 2.36, .72), (.70, 2.66, .50), (.70, 2.66, .72))], 'dunkel', .014)
    k.box(-.30, 2.64, .53, .30, 2.70, .69, 'dunkel', .01)
    for z in (.575, .645):
        k.zyl((-.20, 2.70, z), .022, .40, 'stahl', 'x', n=12)
    k.rohr([(0, 2.70, .61), (.03, 2.73, .56), (.10, 2.735, .52)], .010, 'stahl'); schaekel(k, .52, 2.64, .62); schaekel(k, -.52, 2.64, .62)
    k.rohr([(-.72, 2.62, .70), (-.72, 2.66, 1.12), (.72, 2.66, 1.12), (.72, 2.62, .70)], .025, 'dunkel', n=12); k.rohr([(-.72, 2.655, .92), (.72, 2.655, .92)], .018, 'dunkel')
    k.schrift("MIL 119", at(0, 2.704, .74) @ rot(90, 0, 0) @ rot(0, 180, 0) @ at(0, .0, 0), .06)
    # Kabine
    k.box(-b + .02, yh, zb, b - .02, yv, zb + .06, 'lack', .008); k.box(-b + .05, yh + .03, zb + .06, b - .05, yv - .02, zb + .075, 'boden', .003)
    k.box(-.20, yh + .05, zb + .06, .20, yv - .05, zb + .36, 'innen_dunkel', .03, seg=3)
    k.huelle([(sx * x, y, z) for sx in (-1, 1) for x, y, z in ((b, yv + .02, zb), (b, yv + .02, zf), (.66, yv + .02, zb), (b, yv - .05, zb), (b, yv - .05, zf))], 'lack', .010)
    f = bo / b
    for x0, x1 in ((-b, 0), (0, b)):
        fenster(k, [(x1, yv + .02, zf), (x0, yv + .02, zf), (x0 * f, yv - .30, zd - .03), (x1 * f, yv - .30, zd - .03)], rand=(.05, .07 if x1 else .035, .06, .035 if x1 else .07), dick=.055)
        k.rohr([((x0 + x1) / 2, yv + .05, zf + .03), ((x0 + x1) / 2 + .10, yv - .06, zf + .32)], .007, 'dunkel'); k.box((x0 + x1) / 2 - .02, yv - .05, zf + .10, (x0 + x1) / 2 + .02, yv - .03, zf + .13, 'dunkel', .004, klein=True) if False else None
    k.huelle([(sx * x, y, z) for sx in (-1, 1) for x, y, z in ((bo, yv - .28, zd - .05), (bo, yh, zd - .05), (bo - .07, yv - .36, zd), (bo - .07, yh + .04, zd + .01))], 'lack', .016, seg=3)
    platte4(k, [(-b, yh, zb), (b, yh, zb), (b, yh, zf), (-b, yh, zf)], .05, 'lack', 'innen_dunkel')
    fenster(k, [(-b, yh, zf), (b, yh, zf), (bo, yh, zd - .04), (-bo, yh, zd - .04)], rand=(.10, .30, .14, .30), dick=.05)
    for s in (-1, 1):
        for y0, y1 in ((.015, yv - .02), (yh + .015, -.015)):
            a = [(s * b, y0, zb - .02), (s * b, y1, zb - .02), (s * b, y1, zf - .002), (s * b, y0, zf - .002)]
            platte4(k, a if s > 0 else [a[1], a[0], a[3], a[2]], .07, 'lack', 'innen_dunkel')
            oy = y1 - (.30 if y0 > 0 else 0)
            a = [(s * b, y0, zf), (s * b, y1, zf), (s * bo, oy, zd - .05), (s * bo, y0, zd - .05)]
            fenster(k, a if s > 0 else [a[1], a[0], a[3], a[2]], rand=.065, dick=.06)
            k.huelle([(s * (b + d), y, z) for d in (0, .022) for y in (y0 + .10, y1 - .10) for z in (zb + .10, zf - .22)], 'lack', .008)
            k.box(s * (b), y0 + .06, zf - .13, s * (b + .035), y0 + .22, zf - .10, 'dunkel', .008)
            for z in (zb + .10, zf - .10):
                k.scharnier((s * (b + .01), y1 + .002, z), 'z', .10, .014)
        k.box(s * (bo - .0), -.02, zf, s * (b + .002), .02, zd - .04, 'lack', .004, m=None) if False else None
        spiegel_arm(k, (s * (b + .0), yv - .10, zf + .22), s, .15, .24)
        k.box(s * .98, yh, .44, s * 1.16, yv, .475, 'boden', .006)                          # Trittbrett
        for y in (yh + .2, 0, yv - .2):
            k.rohr([(s * .5, y, .56), (s * 1.02, y, .455)], .014, 'dunkel')
        for y in (.36, -.58):
            sitz(k, at(s * .55, y, zb + .02), lehne=.58)
    lenkrad(k, at(-.55, .72, zf - .02) @ rot(62, 0, 0), .19)
    armaturen(k, at(-.52, .86, zf - .22), .74, 2); k.box(-1.0, .88, zf - .30, 1.0, yv - .05, zf + .015, 'innen_dunkel', .025, seg=3)
    funk(k, at(.45, .66, zf - .24)); k.rohr([(-.05, .45, zb + .36), (-.03, .48, zb + .60)], .011, 'stahl'); k.dreh_([(0, -.025), (.025, 0), (0, .025)], 'dunkel', n=12, m=at(-.03, .48, zb + .61), klein=True)
    # Ladefläche
    z0 = .78
    k.box(-b + .02, -2.52, z0 - .06, b - .02, yh, z0, 'lack', .010); k.box(-.63, -2.48, z0, .63, yh - .02, z0 + .012, 'boden', .003)
    k.box(-b, -2.55, z0 - .1, b, -2.49, 1.22, 'lack', .012)
    for x in (-.55, 0, .55):
        k.box(x - .22, -2.57, z0 + .02, x + .22, -2.548, 1.14, 'lack', .010)
    for s in (-1, 1):
        k.ruecklicht(s * .92, -2.55, .94, .15, .09); schaekel(k, s * .50, -2.50, .60, -1)
    k.box(-1.0, -2.66, .48, 1.0, -2.52, .62, 'dunkel', .014); k.box(-.08, -2.76, .50, .08, -2.64, .60, 'stahl', .012)
    k.box(-.58, -1.55, z0 + .01, .10, -1.08, z0 + .42, 'lack_b', .012); k.box(-.59, -1.56, z0 + .40, .11, -1.07, z0 + .445, 'lack_b', .008)
    k.kanister(at(.36, -1.24, z0 + .01)); k.kanister(at(.36, -1.44, z0 + .01))
    k.plane((-.55, -2.05, z0 + .13), (.55, -2.05, z0 + .13), .13); k.plane((-.50, -2.30, z0 + .11), (.40, -2.30, z0 + .11), .10, 'stoff_b')
    # Ersatzrad liegt auf dem Gepäckbügel
    for y in (-1.12, -2.40):
        k.rohr([(-.98, y, 1.18), (-.96, y, 1.66), (-.80, y, 1.74), (.80, y, 1.74), (.96, y, 1.66), (.98, y, 1.18)], .024, 'dunkel', n=10)
    for x in (-.62, -.2, .2, .62):
        k.rohr([(x, -1.12, 1.755), (x, -2.40, 1.755)], .016, 'dunkel')
    alt, k.g = k.g, 'rumpf'
    add = k.add
    def dazu(bm, mat, *a, m=None, **o): # Rad als Gepäck umlegen
        add(bm, mat, *a, m=(at(0, -1.76, 1.94) @ rot(0, -90, 0)) @ (m if m is not None else Matrix()), **o)
    k.add = dazu; k.reifen(r, .30, .25, 'lack_b'); k.add = add
    # Drehring mit MG und Schilden
    x, y, z = 0, -.42, zd + .01
    k.gruppe('turm', (x, y, z), 'rumpf')
    k.dreh_([(.46, 0), (.46, .05), (.40, .065), (.36, .06), (.36, -.03)], 'lack', n=48, m=at(x, y, z), zu=False)
    k.dreh_([(.362, .05), (.36, .0), (0, .0)], 'dunkel', n=36, m=at(x, y, z + .004), zu=False)
    for s in (-1, 1):
        k.huelle([(x + s * a, y + c, z + h) for a, c, h in ((.09, .50, .06), (.42, .42, .06), (.09, .515, .06), (.42, .435, .06), (.09, .46, .58), (.40, .38, .52), (.09, .475, .58), (.40, .395, .52))], 'lack', .004)
        k.huelle([(x + s * a, y + c, z + h) for a, c, h in ((.44, .40, .06), (.50, -.05, .06), (.455, .41, .06), (.515, -.05, .06), (.42, .36, .52), (.47, -.02, .40), (.435, .37, .52), (.485, -.02, .40))], 'lack', .004)
    k.huelle([(x + a, y + .40 + c, z + h) for a in (-.035, .035) for c, h in ((-.06, .05), (.05, .05), (-.03, .30), (.03, .30))], 'lack', .006)
    k.gruppe('rohr', (x, y + .40, z + .36), 'turm')
    rohrwaffe_mg(k, at(x, y + .40, z + .36), laenge=1.10)
    k.gruppe('rumpf')
    k.antenne((-.90, -1.12, 1.24), 2.0); k.antenne((.84, .88, 1.32), 1.2)
    for s in (-1, 1):
        k.schrift("119", at(s * (b + .024), -.50, .95) @ rot(0, 0, 90 * s) @ rot(90, 0, 0), .14)
    k.gruppe('rad', vorlage=True); k.reifen(r, .31, .25, 'lack_b', 20)
    k.info.update({'titel': 'Geländewagen', 'art': 'rad', 'laenge': 5.3, 'breite': 2.25, 'hoehe': 2.6, 'masse': 6500, 'vmax': 33.0, 'vrueck': 8.0, 'anzug': 3.6, 'schwerpunkt': .75, 'federweg': .08, 'einschlag': 34, 'leistung': 24,
                   'kiste': [[-1.06, -2.55, .55, 1.06, 2.5, 1.25], [-1.0, -1.0, 1.25, 1.0, .9, 1.98]], 'muendung': [0, 1.12, z + .36], 'rohr_grenzen': [-12, 45], 'kaliber': 12.7, 'ladezeit': .11, 'rueckstoss': 0, 'turmtempo': 1.8,
                   'plaetze': [{'name': 'Fahrer', 'art': 'fahrer', 'pos': [-.55, .36, 1.70], 'ausstieg': [-1.9, .5, 0]}, {'name': 'Beifahrer', 'art': 'mitfahrer', 'pos': [.55, .36, 1.70], 'ausstieg': [1.9, .5, 0]},
                               {'name': 'Rückbank links', 'art': 'mitfahrer', 'pos': [-.55, -.58, 1.68], 'ausstieg': [-1.9, -.5, 0]}, {'name': 'Rückbank rechts', 'art': 'mitfahrer', 'pos': [.55, -.58, 1.68], 'ausstieg': [1.9, -.5, 0]},
                               {'name': 'Bordschütze', 'art': 'schuetze', 'pos': [0, y - .12, z + .62], 'ausstieg': [1.9, -.5, 0], 'knoten': 'turm'}],
                   'lampen': [[.80, 2.5, .98], [-.80, 2.5, .98]], 'auspuff': [[.7, -2.6, .5]]})
    return k


if __name__ == '__main__':
    schreiben(bau(), sys.argv[1], 'gelaendewagen')
