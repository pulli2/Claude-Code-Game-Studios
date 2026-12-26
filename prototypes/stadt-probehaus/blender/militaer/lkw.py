"""Militär-Lkw 6x6 „Atlas“: eigener Entwurf, Frontlenker mit Doppelkabine-Vorbau, Pritsche mit Plane, zwölf Plätze."""
import sys
from mil_aufbau import *


def bau():
    k = Modell("lkw")
    r = .61
    A = [2.62, -1.55, -3.00]
    k.info['laufwerk'] = {'r': r, 'spur': 2.04, 'achsen': [{'y': A[0], 'lenkt': 1.0}, {'y': A[1]}, {'y': A[2]}]}
    k.gruppe('rumpf')
    # Leiterrahmen, Achsen, Antrieb
    for s in (-1, 1):
        k.box(s * .40, -4.25, .86, s * .48, 3.75, 1.10, 'lack_b', .01)
        k.box(s * .32, -4.25, 1.075, s * .48, 3.75, 1.10, 'lack_b', .004); k.box(s * .32, -4.25, .86, s * .48, 3.75, .885, 'lack_b', .004)
        for y in A:
            for i in range(6): # Blattfedern
                L = .62 - i * .08
                k.box(s * .52, y - L, .73 + i * .022 - .05, s * .60, y + L, .748 + i * .022 - .05, 'stahl', .003, klein=True)
            k.zyl((s * .66, y - .02, .62), .035, .50, 'dunkel', 'z', n=14)
    for y in (-4.1, -2.28, -.6, .7, 1.7, 3.5):
        k.box(-.40, y - .05, .89, .40, y + .05, 1.07, 'lack_b', .008)
    for y in A:
        k.zyl((-.86, y, r), .075, 1.72, 'lack_b', 'x', n=18)
        k.dreh_([(0, -.20), (.13, -.18), (.20, -.06), (.20, .06), (.13, .18), (0, .20)], 'lack_b', n=24, m=at(.0, y, r) @ rot(90, 0, 0), fase=.005)
    k.zyl((0, -2.8, r + .02), .04, 1.1, 'stahl', 'y', n=12); k.zyl((0, -1.35, .72), .04, 1.6, 'stahl', 'y', n=12)
    k.box(-.30, .30, .62, .30, 1.15, .98, 'dunkel', .04); k.box(-.36, 1.6, .60, .36, 3.0, 1.15, 'dunkel', .05)
    # Kabine
    zb, zf, zd = 1.02, 1.74, 2.92      # Unterkante, Fensterbrüstung, Dach
    yh, yv = 2.02 - .18, 4.02          # hinten, vorn
    b, bo = 1.22, 1.10                 # halbe Breite unten und am Dach
    yo = 3.62                          # Dachkante vorn (geneigte Scheibe)
    # Front unten mit Grill
    k.huelle([(sx * b, y, z) for sx in (-1, 1) for y, z in ((yv - .05, zb - .18), (yv, zb + .05), (yv, zf), (yv - .05, zb - .18), (yv - .09, zb - .1), (yv - .09, zf))], 'lack', .025, seg=3)
    k.box(-.62, yv - .002, 1.14, .62, yv + .03, 1.62, 'lack', .012)
    k.box(-.56, yv + .010, 1.19, .56, yv + .034, 1.57, 'dunkel', .004)
    for i in range(7):
        k.box(-.55, -.022, -.004, .55, .022, .004, 'lack', .002, m=at(0, yv + .036, 1.215 + i * .055) @ rot(-30, 0, 0), klein=True)
    k.box(-.10, yv + .04, 1.60, .10, yv + .055, 1.68, 'stahl', .006)
    # Windschutzscheibe zweiteilig, Dach, Rückwand
    for x0, x1 in ((-b, 0), (0, b)):
        f = bo / b
        fenster(k, [(x1, yv, zf), (x0, yv, zf), (x0 * f, yo, zd - .06), (x1 * f, yo, zd - .06)], rand=(.05, .075 if x1 else .03, .07, .03 if x1 else .075), dick=.05)
    k.huelle([(sx * x, y, z) for sx in (-1, 1) for x, y, z in ((bo, yo + .02, zd - .07), (bo, yh, zd - .05), (bo - .10, yo - .08, zd), (bo - .10, yh + .06, zd + .02))], 'lack', .02, seg=3)
    k.box(-bo + .05, yh + .05, zd - .085, bo - .05, yo - .06, zd - .068, 'innen', .004)
    platte4(k, [(-b, yh, zb), (b, yh, zb), (b, yh, zf), (-b, yh, zf)], .05, 'lack', 'innen_dunkel')
    fenster(k, [(-b, yh, zf), (b, yh, zf), (bo, yh, zd - .05), (-bo, yh, zd - .05)], rand=(.22, .55, .28, .55), dick=.05)
    k.box(-.80, yh + .02, zb - .02, .80, yv - .06, zb + .05, 'boden', .006)
    for sx in (-1, 1): # über dem Rad bleibt das Radhaus frei
        k.box(min(sx * .80, sx * (b - .02)), 3.36, zb - .02, max(sx * .80, sx * (b - .02)), yv - .06, zb + .05, 'boden', .006)
    k.box(-.42, 2.35, zb, .42, yv - .30, 1.42, 'innen_dunkel', .05, seg=3)                 # Motortunnel
    for s in (-1, 1):
        def q(y0, y1, z0, z1, g=0.0):
            """Feld der Seitenwand; oberhalb der Brüstung nach innen geneigt."""
            X = lambda z: b if z <= zf else b + (bo - b) * (z - zf) / (zd - zf)
            p = [(s * (X(z0) + g), y0, z0), (s * (X(z0) + g), y1, z0), (s * (X(z1) + g), y1, z1), (s * (X(z1) + g), y0, z1)]
            return p if s > 0 else [p[1], p[0], p[3], p[2]]
        # Seitenwand hinter der Tür, Tür, vorderer Pfosten
        rad = bogen(A[0], r, .755, 180, 0, 28)
        def blech(y0, y1, z0, g, mat='lack', dick=.05):
            """Seitenblech bis zur Brüstung, unten dem Radlauf folgend."""
            unten = [(y0, max(z0, r + math.sqrt(max(0, .755 ** 2 - (y0 - A[0]) ** 2))))] + [(y, z) for y, z in rad if y0 < y < y1 and z > z0] + [(y1, max(z0, r + math.sqrt(max(0, .755 ** 2 - (y1 - A[0]) ** 2))))]
            if y0 < A[0] - math.sqrt(.755 ** 2 - (z0 - r) ** 2) < y1:
                unten.insert(1, (A[0] - math.sqrt(.755 ** 2 - (z0 - r) ** 2), z0))
            if y0 < A[0] + math.sqrt(.755 ** 2 - (z0 - r) ** 2) < y1:
                unten.insert(-1, (A[0] + math.sqrt(.755 ** 2 - (z0 - r) ** 2), z0))
            k.profil(unten + [(y1, zf - .002), (y0, zf - .002)], min(s * (b + g - dick), s * (b + g)), max(s * (b + g - dick), s * (b + g)), mat, .005)
        blech(yh, yh + .42, zb, 0)
        k.profil(rad + [(A[0] + .755, r + .02), (A[0] - .755, r + .02)], min(s * .79, s * .81), max(s * .79, s * .81), 'dunkel', .002)
        platte4(k, q(yh, yh + .42, zf, zd - .05), .05, 'lack', 'innen_dunkel')
        platte4(k, q(3.66, yv - .03, zb + .16, zf), .05, 'lack', 'innen_dunkel')
        v = [(s * b, 3.66, zf), (s * b, yv - .02, zf), (s * (b - .10), yo + .03, zd - .07), (s * (b - .115), yo - .06, zd - .07)]
        k.huelle(v + [(x - s * .05, y, z) for x, y, z in v], 'lack', .006)
        # Tür mit Fuge, Griff, Scharnieren
        blech(yh + .435, 3.645, zb - .06, .012, dick=.055)
        k.box(min(s * (b - .046), s * (b - .070)), yh + .50, 1.42, max(s * (b - .046), s * (b - .070)), 3.58, zf - .03, 'innen_dunkel', .006)
        hoch = [(s * (b + .012), yh + .435, zf), (s * (b + .012), 3.645, zf), (s * (bo + .018), 3.50, zd - .10), (s * (bo + .018), yh + .435, zd - .10)]
        fenster(k, hoch if s > 0 else [hoch[1], hoch[0], hoch[3], hoch[2]], rand=.055, dick=.05)
        k.box(s * (b + .005), 2.36, 1.60, s * (b + .035), 2.52, 1.635, 'dunkel', .008)
        for z in (1.12, 1.55):
            k.scharnier((s * (b + .018), 3.655, z), 'z', .11, .014)
        k.griff((s * (b + .008), yh + .30, 1.25), (s * (b + .008), yh + .30, 1.95), (s * .06, 0, 0), .013)
        # Auftritte, Kotflügel
        for z in (.52, .80):
            k.box(s * .98, 1.55, z, s * 1.22, 1.92, z + .03, 'boden', .005)
        k.box(s * .97, 1.52, .50, s * 1.0, 1.55, 1.05, 'lack', .005); k.box(s * .97, 1.92, .50, s * 1.0, 1.95, 1.05, 'lack', .005)
        bo_ = bogen(A[0], r, .74, 12, 168, 14)
        k.profil(bo_ + [(y + (.025 if y < A[0] else -.025) * 0, z + .0) for y, z in bogen(A[0], r, .765, 168, 12, 14)], s * .80, s * 1.245, 'dunkel', .003)
        spiegel_arm(k, (s * (b + .01), 3.70, 2.38), s, .19, .40)
        # Sitze, Lenkung
        sitz(k, at(s * .72, 2.62, zb + .05))
    sitz(k, at(0, 2.42, zb + .20), lehne=.50)
    armaturen(k, at(-.70, yv - .34, zf - .24), .80, 2)
    k.box(-.28, yv - .36, zf - .25, 1.12, yv - .06, zf + .02, 'innen_dunkel', .03, seg=3); k.box(-1.12, yv - .28, zf - .25, -.28, yv - .06, zf + .03, 'innen_dunkel', .03, seg=3)
    lenkrad(k, at(-.72, 3.32, zf + .02) @ rot(28, 0, 0), .22)
    funk(k, at(.62, yv - .55, zf - .20))
    for x in (-.86, -.72, -.55):
        k.box(x - .04, 3.62, zb + .08, x + .04, 3.66, zb + .22, 'dunkel', .006, m=None)
    k.rohr([(-.30, 2.95, 1.40), (-.28, 2.98, 1.72)], .012, 'stahl'); k.dreh_([(0, -.03), (.03, 0), (0, .03)], 'dunkel', n=12, m=at(-.28, 2.98, 1.74), klein=True)
    # Dach: Luke mit Drehring, Blinkleuchten
    k.dreh_([(.40, 0), (.40, .05), (.35, .06), (.35, 0)], 'lack', n=40, m=at(.45, 2.6, zd + .01), zu=False)
    k.dreh_([(.35, .035), (.2, .06), (0, .065)], 'lack', n=36, m=at(.45, 2.6, zd + .01), zu=False)
    k.griff((.35, 2.6, zd + .07), (.55, 2.6, zd + .07), (0, 0, .05))
    for x in (-.9, -.45, 0, .45, .9):
        k.box(x - .05, yo - .06, zd - .02, x + .05, yo + .015, zd + .035, 'licht_orange', .012, klein=True)
    k.antenne((-.95, yh + .15, zd), 1.6)
    # Stoßstange, Leuchten, Zughaken
    k.huelle([(sx * x, y, z) for sx in (-1, 1) for x, y, z in ((1.24, yv + .02, .56), (1.24, yv + .02, .86), (1.24, yv - .30, .58), (1.24, yv - .30, .84), (.95, yv + .18, .56), (.95, yv + .18, .86))], 'lack', .016)
    for s in (-1, 1):
        k.box(s * .76, yv + .12, .60, s * 1.02, yv + .155, .82, 'dunkel', .01, m=None)
        k.dreh_([(.085, 0), (.078, .012), (0, .02)], 'licht_weiss', n=24, m=at(s * .82, yv + .172, .71) @ rot(-90, 0, 0), zu=False, klein=True)
        k.dreh_([(.098, -.01), (.10, .01), (.085, .018), (.082, 0)], 'dunkel', n=24, m=at(s * .82, yv + .172, .71) @ rot(-90, 0, 0), zu=False, klein=True)
        k.box(s * .97, yv + .10, .66, s * 1.07, yv + .125, .77, 'licht_orange', .008, m=None, klein=True)
        k.griff((s * .68, yv + .17, .60), (s * .68, yv + .17, .84), (0, .06, 0), .010); k.griff((s * .98, yv + .15, .60), (s * .98, yv + .15, .84), (0, .06, 0), .010)
        schaekel(k, s * .48, yv + .16, .70)
    k.schrift("MIL 7305", at(0, yv + .182, .71) @ rot(90, 0, 0) @ rot(0, 180, 0), .085)
    # Zwischen Kabine und Pritsche: Ersatzrad steht dahinter, Luftfilter, Auspuff
    k.box(-.98, 1.30, 1.12, -.52, 1.70, 2.10, 'lack', .03, seg=3)
    k.zyl((.92, 1.55, 1.05), .075, 1.65, 'russ', 'z', n=18); k.dreh_([(.095, 0), (.095, 1.0), (.088, 1.02), (.088, -.02)], 'lack', n=24, m=at(.92, 1.55, 1.30), zu=False)
    for i in range(8):
        k.box(.905, 1.645, 1.36 + i * .11, .935, 1.655, 1.42 + i * .11, 'dunkel', 0, klein=True)
    # Tank, Batteriekasten, Druckluft
    k.box(.56, -.62, .56, 1.12, .62, 1.06, 'lack_b', .07, seg=4)
    for y in (-.35, .35):
        k.box(.55, y - .03, .55, 1.13, y + .03, 1.07, 'stahl', .02)
    k.zyl((1.0, .45, 1.06), .055, .04, 'dunkel', 'z', n=18)
    k.box(-1.12, -.62, .60, -.56, .20, 1.06, 'lack_b', .02); k.box(-1.13, -.60, .63, -1.115, .18, 1.03, 'lack_b', .006)
    for y in (.36, .60):
        k.zyl((-1.06, y, .84), .10, .52, 'lack_b', 'x', n=22, fase=.03)
    for y in (-.45, .02):
        k.box(-1.145, y - .03, .80, -1.125, y + .03, .88, 'stahl', .004, klein=True)
    # Pritsche
    y0, y1, zp = -4.40, 1.18, 1.42
    k.box(-1.22, y0, zp - .10, 1.22, y1, zp - .02, 'lack', .012)
    k.box(-1.18, y0 + .02, zp - .02, 1.18, y1 - .02, zp + .012, 'bretter_boden_m', .003)
    for y in (-4.1, -3.4, -2.3, -1.0, -.1, .8):
        k.box(-1.15, y - .04, 1.10, 1.15, y + .04, zp - .10, 'lack_b', .008)
    for s in (-1, 1):
        n = 3
        for i in range(n):
            a, e = y0 + .02 + i * (y1 - y0) / n, y0 - .02 + (i + 1) * (y1 - y0) / n
            k.box(s * 1.19, a, zp - .02, s * 1.235, e, zp + .62, 'lack', .010)
            for z in (.10, .32, .54):
                k.box(s * 1.232, a + .06, zp + z - .02, s * 1.248, e - .06, zp + z + .02, 'lack', .006)
            for y in (a + .10, e - .10):
                k.scharnier((s * 1.245, y, zp - .015), 'y', .14, .016)
        for i in range(n + 1):
            y = min(max(y0 + i * (y1 - y0) / n, y0 + .03), y1 - .03)
            k.box(s * 1.18, y - .03, zp - .1, s * 1.25, y + .03, zp + .72, 'lack', .008)
        # Sitzbank längs
        for i in range(4):
            k.box(s * (.62 + i * .115), y0 + .25, zp + .45, s * (.72 + i * .115), y1 - .2, zp + .48, 'bank', .006)
        for i in range(3):
            k.box(s * 1.13, y0 + .25, zp + .62 + i * .13, s * 1.155, y1 - .2, zp + .72 + i * .13, 'bank', .006)
        for y in (-4.0, -2.9, -1.8, -.7, .4, .85):
            k.rohr([(s * .66, y, zp + .45), (s * .70, y, zp + .02)], .016, 'stahl'); k.box(s * .62, y - .02, zp + .42, s * 1.18, y + .02, zp + .45, 'stahl', .004)
        # Schutzbleche hinten, Schmutzfänger
        for y in A[1:]:
            bg = bogen(y, r, .70, 25, 155, 12)
            k.profil(bg + bogen(y, r, .715, 155, 25, 12), s * .80, s * 1.22, 'dunkel', .003)
        k.box(s * .82, A[2] - .72, .38, s * 1.20, A[2] - .705, .90, 'gummi', .003)
    k.box(-1.19, y1 - .045, zp - .02, 1.19, y1, zp + .75, 'lack', .010)
    k.box(-1.17, y0 - .005, zp - .02, 1.17, y0 + .04, zp + .60, 'lack', .010)                   # Heckklappe
    for z in (.12, .44):
        k.box(-1.10, y0 - .022, zp + z - .02, 1.10, y0 - .004, zp + z + .02, 'lack', .006)
    for x in (-.8, .8):
        k.scharnier((x, y0 - .015, zp - .01), 'x', .16, .018); k.rohr([(x * 1.38, y0 + .02, zp + .58), (x * 1.30, y0 - .03, zp + .30)], .007, 'stahl')
    for x in (-.22, .22): # Aufstieg
        k.rohr([(x, y0 - .02, zp + .55), (x, y0 - .05, zp - .2), (x, y0 - .05, .62)], .014, 'lack')
    for i in range(3):
        k.box(-.22, y0 - .07, .64 + i * .28, .22, y0 - .03, .665 + i * .28, 'boden', .004)
    # Plane: gespanntes Tuch über Spriegeln mit Durchhang, hinten offen
    B, H1, H2 = 1.215, zp + 1.42, zp + 1.86
    quer = [(-B, zp + .56), (-B - .006, zp + .95), (-B, H1), (-B + .10, H1 + .20), (-B + .34, H1 + .34), (-.55, H2 - .06), (0, H2), (.55, H2 - .06), (B - .34, H1 + .34), (B - .10, H1 + .20), (B, H1), (B + .006, zp + .95), (B, zp + .56)]
    fein = []
    for a, c in zip(quer, quer[1:]):
        for i in range(3):
            fein.append((a[0] + (c[0] - a[0]) * i / 3, a[1] + (c[1] - a[1]) * i / 3))
    fein.append(quer[-1])
    sp = [y0 + .04, -3.35, -2.25, -1.15, -.05, y1 - .02]
    ys = []
    for a, c in zip(sp, sp[1:]):
        ys += [a + (c - a) * i / 8 for i in range(8)]
    ys.append(sp[-1])
    bm = bmesh.new()
    haut = []
    for y in ys:
        nah = min(abs(y - s) for s in sp)
        tief = .030 * min(1, nah / .30)
        reihe = []
        for j, (x, z) in enumerate(fein):
            t = j / (len(fein) - 1)
            d = V(x, 0, z - (zp + 1.0)); d.normalize()
            u = min(1.0, min(t, 1 - t) * 14)
            w = tief * u + .006 * math.sin(y * 23 + t * 31) * u + .004 * math.sin(y * 61 + t * 90)
            reihe.append(bm.verts.new((x - d.x * w, y, z - d.z * w)))
        haut.append(reihe)
    for a, c in zip(haut, haut[1:]):
        for j in range(len(fein) - 1):
            bm.faces.new((a[j], c[j], c[j + 1], a[j + 1]))
    for a in (haut[-1],): # Stirnwand
        m_ = bm.verts.new((0, y1 - .02, zp + 1.0))
        for j in range(len(fein) - 1):
            bm.faces.new((a[j], m_, a[j + 1]))
        bm.faces.new((a[-1], m_, a[0]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    if sum(f.normal.dot(f.calc_center_median() - V(0, -1.6, zp + 1)) for f in bm.faces) < 0:
        bmesh.ops.reverse_faces(bm, faces=bm.faces)
    bmesh.ops.solidify(bm, geom=bm.faces[:], thickness=.008)
    k.add(bm, 'segel')
    for y in sp:
        pts = [(x * .985, y, z - .02 if abs(x) < B - .2 else z) for x, z in quer]
        k.rohr(pts, .017, 'stahl', n=8, rund=2)
    for s in (-1, 1): # Spannseil und Ösen
        L = []
        for i in range(27):
            y = y0 + .10 + i * (y1 - y0 - .2) / 26
            L.append((s * (B + .022), y, zp + (.66 if i % 2 else .52)))
        k.rohr(L, .005, 'gurt', n=6, rund=0)
        k.rohr([(s * (B + .010), y0 + .05, zp + .60), (s * (B + .010), y1 - .05, zp + .60)], .012, 'segel', n=6)
    k.rohr([(x, y0 + .02, z) for x, z in quer], .020, 'segel', n=8, rund=2)
    k.plane((-.95, y0 + .02, H2 - .17), (.95, y0 + .02, H2 - .17), .07, 'segel')
    # Heck: Leuchten, Unterfahrschutz, Anhängerkupplung, Kennzeichen
    for s in (-1, 1):
        k.ruecklicht(s * .98, y0 + .02, 1.18, .24, .11)
        schaekel(k, s * .44, y0 + .16, .98, -1)
    k.box(-1.05, y0 + .05, .66, 1.05, y0 + .15, .78, 'lack', .012)
    for s in (-1, 1):
        k.box(s * .55, y0 + .08, .70, s * .62, y0 + .14, 1.12, 'lack', .006)
    k.box(-.16, y0 + .02, .84, .16, y0 + .20, 1.08, 'lack', .012); k.rohr([(0, y0 + .02, .98), (0, y0 - .10, .98), (0, y0 - .16, .92), (0, y0 - .13, .85), (0, y0 - .06, .86)], .024, 'stahl', n=10)
    k.schrift("MIL 7305", at(.62, y0 - .010, zp + .28) @ rot(90, 0, 0), .10)
    for s in (-1, 1):
        k.schrift("7305", at(s * (b + .0135), 3.18, 1.575) @ rot(0, 0, 90 * s) @ rot(90, 0, 0) @ at(0, 0, .002), .11)
    # Rad
    k.gruppe('rad', vorlage=True); k.reifen(r, .38, .31, 'lack_b')
    k.info.update({'titel': 'Militär-Lkw', 'art': 'rad', 'laenge': 8.6, 'breite': 2.5, 'hoehe': 3.3, 'masse': 14500, 'vmax': 24.0, 'vrueck': 6.0, 'anzug': 2.0, 'schwerpunkt': 1.0, 'einschlag': 34, 'leistung': 16,
                   'kiste': [[-1.22, 1.8, .7, 1.22, 4.1, 2.9], [-1.22, -4.4, .9, 1.22, 1.75, 2.0]],
                   'plaetze': [{'name': 'Fahrer', 'art': 'fahrer', 'pos': [-.72, 2.66, 2.30], 'ausstieg': [-2.1, 2.8, 0]}, {'name': 'Beifahrer', 'art': 'mitfahrer', 'pos': [.72, 2.66, 2.30], 'ausstieg': [2.1, 2.8, 0]}] +
                              [{'name': f'Pritsche {i + 1}', 'art': 'mitfahrer', 'pos': [s * .84, y, zp + 1.22], 'dreh': s * 1.5708, 'ausstieg': [0, -5.4, 0]} for i, (y, s) in enumerate([(y, s) for y in (-3.7, -2.8, -1.9, -1.0, -.1) for s in (-1, 1)])],
                   'lampen': [[.82, yv + .2, .71], [-.82, yv + .2, .71]], 'auspuff': [[.92, 1.55, 2.75]]})
    return k


if __name__ == '__main__':
    schreiben(bau(), sys.argv[1], 'lkw')
