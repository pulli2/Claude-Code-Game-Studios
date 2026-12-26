"""Fahrzeughalle 30 x 42 m: Stahlrahmen, Trapezblech auf Betonsteinsockel, Schiebetore, Lichtbänder, Brückenkran, Arbeitsgrube."""
from bau_kit import *

B, T, HT, HF = 15.0, 42.0, 8.0, 10.6   # halbe Breite, Tiefe, Traufe, First. Front bei y = 0, Halle nach +y


def bau():
    k = Bau("halle")
    k.trennen = True
    k.gruppe('halle')
    zd = lambda x: HT + (HF - HT) * (1 - abs(x) / B)
    # Boden mit Fuge zum Vorfeld, gelbe Gassen
    grube = (-10.2, -9.0, 14, 24)
    X, Y = sorted({-B, B, grube[0], grube[1]}), sorted({0, T, grube[2], grube[3]})
    for x0, x1 in zip(X, X[1:]):
        for y0, y1 in zip(Y, Y[1:]):
            if not (x0 == grube[0] and y0 == grube[2]):
                k.flaeche([(x0, y0, .02), (x1, y0, .02), (x1, y1, .02), (x0, y1, .02)], 'b_hallenboden')
    # Arbeitsgrube: Wände, Boden, Treppe, Rand
    gx0, gx1, gy0, gy1 = grube
    k.flaeche([(gx0, gy0, -1.6), (gx1, gy0, -1.6), (gx1, gy1, -1.6), (gx0, gy1, -1.6)], 'b_hallenboden')
    for q in ([(gx0, gy0), (gx0, gy1)], [(gx1, gy1), (gx1, gy0)], [(gx1, gy0), (gx0, gy0)], [(gx0, gy1), (gx1, gy1)]):
        (xa, ya), (xb, yb) = q
        k.flaeche([(xa, ya, -1.6), (xb, yb, -1.6), (xb, yb, .02), (xa, ya, .02)][::-1] if False else [(xb, yb, -1.6), (xa, ya, -1.6), (xa, ya, .02), (xb, yb, .02)], 'b_beton_glatt')
    for x in (gx0, gx1):
        k.box(x - .10, gy0 - .1, .015, x + .10, gy1 + .1, .045, 'b_gelb', .005)
        for i in range(4):
            k.box(x + (.02 if x == gx0 else -.10), gy0 + 1.5 + i * 2.2, -.55, x + (.10 if x == gx0 else -.02), gy0 + 2.7 + i * 2.2, -.42, 'innenlicht', .01, klein=True)
    for i in range(8):
        k.box(gx0, gy1 - .28 * (i + 1), -1.6, gx1, gy1 - .28 * i, -.18 - i * .19, 'b_riffel', .006)
    for x in (-5.2, 5.2):
        for s in (-1, 1):
            k.flaeche([(x + s * 2.4 - .06, 1, .024), (x + s * 2.4 + .06, 1, .024), (x + s * 2.4 + .06, 38, .024), (x + s * 2.4 - .06, 38, .024)], 'b_strich', klein=True)
    # Sockelmauer und Blech, Fensterband auf den Längsseiten
    offen = [(B - 13.2, B + 13.2, 0, 6.6)]
    band = [(3 + i * 6 + .45, 3 + i * 6 + 5.55, 4.6, 5.9) for i in range(6)]
    for s in (-1, 1):
        a, b = ((B, 0), (B, T)) if s > 0 else ((-B, T), (-B, 0))
        k.wand(a, b, -.3, 1.3, .24, (), 'b_stein', 'b_stein')
        o = band if s > 0 else [(T - q[1], T - q[0], q[2], q[3]) for q in band]
        m = k.wand(a, b, 1.3, HT, .10, o, 'b_blech', 'b_blech_innen')
        k.box(-.02, -.04, 1.27, T + .02, .26, 1.33, 'b_stahl', .005, m=m)
        for q in o:
            for z0, z1 in ((q[2], q[2] + .05), (q[3] - .05, q[3])):
                k.box(q[0], -.03, z0, q[1], .08, z1, 'b_stahl_gruen', .005, m=m)
            for i in range(6):
                x = q[0] + (q[1] - q[0]) * i / 5
                k.box(x - .03, -.03, q[2], x + .03, .08, q[3], 'b_stahl_gruen', .005, m=m, klein=True)
            bm = bmesh.new()
            bm.faces.new([bm.verts.new(m @ V(x, .03, z)) for x, z in ((q[0], q[2]), (q[1], q[2]), (q[1], q[3]), (q[0], q[3]))])
            k.add(bm, 'glas_matt', klein=True, glatt=False)
    # Rückwand mit Türen, Giebel
    m = k.wand((B, T), (-B, T), -.3, 1.3, .24, [(6, 7.1, .02, 1.3)], 'b_stein', 'b_stein')
    m = k.wand((B, T), (-B, T), 1.3, HT, .10, [(6, 7.1, 1.3, 2.2)], 'b_blech', 'b_blech_innen')
    k.tuer(m, 6, 7.1, .02, 2.2, .05, glas=False)
    k.wand((-B, 0), (B, 0), 0, HT, .10, offen, 'b_blech', 'b_blech_innen')
    for y, n in ((0, 1), (T, -1), (.10, -1), (T - .10, 1)):
        q = [(-B, y, HT), (B, y, HT), (0, y, HF)]
        bm = bmesh.new()
        bm.faces.new([bm.verts.new(p) for p in (q if n > 0 else q[::-1])])
        k.add(bm, 'b_blech' if y in (0, T) else 'b_blech_innen', glatt=False)
    # Rahmen
    for i in range(8):
        y = .35 + i * (T - .7) / 7
        for s in (-1, 1):
            k.traeger((s * (B - .35), y, 0), (s * (B - .35), y, HT + .02), .34, .22, hoch=(1, 0, 0))
            k.box(s * (B - .35) - .28, y - .2, .02, s * (B - .35) + .28, y + .2, .05, 'b_stahl_gruen', .004)
            for dx in (-.2, .2):
                for dy in (-.14, .14):
                    k.bolzen((s * (B - .35) + dx, y + dy, .05), r=.022, h=.03, mat='b_blank')
            k.traeger((s * (B - .3), y, HT - .16), (0, y, HF - .22), .36, .2)
            k.huelle([(s * (B - .55), y + a, z) for a in (-.008, .008) for z in (HT - 1.3, HT - .3)] + [(s * (B - 2.2), y + a, HT - .02) for a in (-.008, .008)], 'b_stahl_gruen', 0)
        k.box(-.25, y - .012, HF - .62, .25, y + .012, HF - .20, 'b_stahl_gruen', .003)
    for s in (-1, 1): # Pfetten, Verbände
        for j in range(8):
            x = s * (B - .4 - j * 1.98)
            k.box(x - .035, 0.1, zd(x) - .17, x + .035, T - .1, zd(x) - .02, 'b_stahl', .003, seg=1)
        for y0 in (.35, .35 + 6 * (T - .7) / 7):
            y1 = y0 + (T - .7) / 7
            for za, zb in ((.3, HT - .5), (HT - .5, .3)):
                k.rohr([(s * (B - .33), y0, za), (s * (B - .33), y1, zb)], .014, 'b_stahl', n=6, rund=0)
        for z in (2.6, 3.9, 6.6):
            k.box(s * (B - .13) - .03, .1, z, s * (B - .13) + .03, T - .1, z + .12, 'b_stahl', .003, seg=1)
    # Dach mit Lichtbändern, First, Entlüftern
    dach = []
    for s in (-1, 1):
        for i in range(8):
            y0, y1 = -.45 + i * (T + .9) / 8, -.45 + (i + 1) * (T + .9) / 8
            hell = i % 2 == 1
            for x0, x1, mat in ((0, 4.2, 'b_dach'), (4.2, 10.2, 'glas_matt' if hell else 'b_dach'), (10.2, B + .55, 'b_dach')):
                P = lambda x, y, d: (s * x, y, zd(x) + d)
                q = [P(x0, y0, .03), P(x1, y0, .03), P(x1, y1, .03), P(x0, y1, .03)]
                k.flaeche(q if s > 0 else q[::-1], mat)
                if mat == 'b_dach':
                    q = [P(x0, y0, -.02), P(x1, y0, -.02), P(x1, y1, -.02), P(x0, y1, -.02)]
                    k.flaeche(q[::-1] if s > 0 else q, 'b_blech_innen')
        for y in (-.45, T + .45):
            m = [(s * (B + .55), y, zd(B + .55)), (0, y, HF)]
            k.huelle([(p[0], p[1] + a, p[2] + c) for p in m for a in (-.03, .03) for c in (-.16, .06)], 'b_stahl_gruen', .006)
        k.rinne((s * (B + .60), -.45, zd(B + .55) - .02), (s * (B + .60), T + .45, zd(B + .55) - .02), .09)
        for y in (.8, T / 2, T - .8):
            k.fallrohr(s * B, y, zd(B) - .12, (s, 0))
    k.huelle([(sx * .35, y, HF - .03) for sx in (-1, 1) for y in (-.45, T + .45)] + [(0, y, HF + .10) for y in (-.45, T + .45)], 'b_stahl', .01)
    for i in range(5):
        k.dreh_([(.28, -.2), (.28, .35), (.46, .42), (.50, .55), (.34, .72), (0, .80)], 'b_stahl', n=20, m=at(0, 5 + i * 8, HF + .05), zu=False)
    # Torlaufschiene, Rahmen, Führung
    k.box(-B - 6, -.42, 6.72, B + 6, -.12, 6.94, 'b_stahl_dunkel', .01)
    for i in range(-3, 4):
        k.box(i * 6.6 - .06, -.36, 6.90, i * 6.6 + .06, .02, 7.02, 'b_stahl_dunkel', .008)
    for s in (-1, 1):
        k.box(s * 13.2 - .12 * (s > 0), -.05, 0, s * 13.2 + .12 * (s < 0) , .12, 6.6, 'b_stahl_dunkel', .008) if False else k.box(min(s * 13.1, s * 13.3), -.06, 0, max(s * 13.1, s * 13.3), .16, 6.65, 'b_stahl_gruen', .01)
        k.rohr([(s * 21.0, -.27, 0), (s * 21.0, -.27, 6.75)], .06, 'b_stahl_dunkel', n=12, rund=0)
        # Rammpfosten
        k.zyl((s * 12.6, -.75, -.1), .11, 1.25, 'b_gelb', 'z', n=20, fase=.02)
        for z in (.35, .75):
            k.dreh_([(.1115, 0), (.1115, .16)], 'b_schwarz', n=20, m=at(s * 12.6, -.75, z), zu=False, klein=True)
        k.bogen_lampe(s * 14.2, 0, 7.3, (0, -1))
    k.box(-13.2, -.32, -.02, 13.2, -.20, .012, 'b_blank', .003)
    k.box(-13.2, -.12, 6.6, 13.2, .14, 6.72, 'b_stahl_gruen', .01)
    # Kranbahn
    for s in (-1, 1):
        k.traeger((s * (B - 1.05), .4, 6.65), (s * (B - 1.05), T - .4, 6.65), .36, .22, 'b_gelb')
        k.box(s * (B - 1.05) - .03, .4, 6.83, s * (B - 1.05) + .03, T - .4, 6.88, 'b_blank', .004)
        for i in range(8):
            y = .35 + i * (T - .7) / 7
            k.huelle([(s * (B - .5), y + a, z) for a in (-.09, .09) for z in (6.05, 6.47)] + [(s * (B - 1.3), y + a, z) for a in (-.09, .09) for z in (6.40, 6.47)], 'b_stahl_gruen', .004)
    yk = 26
    for d in (-.6, .6):
        k.box(-B + .9, yk + d - .17, 6.93, B - .9, yk + d + .17, 7.55, 'b_gelb', .012)
    for s in (-1, 1):
        k.box(s * (B - 1.05) - .14, yk - 1.3, 6.86, s * (B - 1.05) + .14, yk + 1.3, 7.12, 'b_gelb', .012)
    k.box(-4.6, yk - .85, 7.55, -3.0, yk + .85, 7.75, 'b_stahl_dunkel', .015); k.zyl((-4.4, yk - .5, 8.0), .24, 1.1, 'b_rot', 'x', n=24); k.box(-3.2, yk - .3, 7.75, -2.7, yk + .5, 8.1, 'b_stahl_dunkel', .02)
    for d in (-.06, .06):
        k.rohr([(-3.9 + d, yk, 7.6), (-3.9 + d, yk, 4.3)], .009, 'b_blank', n=6, rund=0)
    k.box(-4.08, yk - .10, 3.95, -3.72, yk + .10, 4.32, 'b_gelb', .03)
    k.rohr([(-3.9, yk, 3.98), (-3.9, yk, 3.82), (-3.78, yk, 3.70), (-3.86, yk, 3.56), (-4.0, yk, 3.60), (-4.02, yk, 3.68)], .03, 'b_stahl_dunkel', n=10, rund=3)
    k.schrift("12,5 t", at(3, yk - .775, 7.24) @ rot(90, 0, 0), .30, 'b_schwarz')
    # Hallenleuchten
    for x in (-7.5, 0, 7.5):
        for i in range(5):
            y = 5 + i * 8
            k.rohr([(x, y, zd(x) - .1), (x, y, 7.9)], .008, 'b_stahl_dunkel', n=5, rund=0)
            k.dreh_([(.06, .30), (.10, .26), (.12, .12), (.30, .0), (.295, -.005), (.10, .10)], 'b_stahl', n=24, m=at(x, y, 7.6), zu=False, klein=True)
            k.dreh_([(.27, .015), (0, .015)], 'innenlicht', n=20, m=at(x, y, 7.6), zu=False, klein=True)
    # Kabelwanne, Rohre, Feuerlöscher, Wandhydrant
    for s in (-1, 1):
        k.box(s * (B - .62) - .10, .4, 5.05, s * (B - .62) + .10, T - .4, 5.10, 'b_stahl', .003)
        k.rohr([(s * (B - .55), 1, 4.75), (s * (B - .55), T - 1, 4.75)], .035, 'b_rot', n=10, rund=0)
    # Gitterboxen-Galerie hinten: Podest mit Treppe
    k.box(5.0, T - 6.2, 3.0, B - .6, T - .3, 3.14, 'b_riffel', .01)
    for x in (5.2, 9.8, B - .9):
        k.traeger((x, T - 6.0, 0), (x, T - 6.0, 3.0), .16, .16, hoch=(1, 0, 0)); k.traeger((x, T - 6.1, 2.88), (x, T - .3, 2.88), .2, .12)
    k.gelaender([(6.4, T - 6.1, 3.14), (B - .7, T - 6.1, 3.14)]); k.gelaender([(5.05, T - 4.9, 3.14), (5.05, T - .4, 3.14)])
    k.treppe(5.1, T - 11.2, .02, 3.14, 1.1, mat='b_riffel', untersicht=False)
    # Meisterbüro unter der Galerie
    m = k.innenwand((5.9, T - 5.4), (B - .6, T - 5.4), .02, 2.86, [(.7, 1.7, .02, 2.1), (2.6, 7.4, 1.0, 2.3)], .12, 'b_wand_gruen', 'b_wand')
    k.tuer(m, .7, 1.7, .02, 2.1, .0, 'b_stahl_weiss', 35); k.fenster(m, 2.6, 7.4, 1.0, 2.3, .03, 'b_stahl_weiss', 3, False)
    k.innenwand((5.9, T - .3), (5.9, T - 5.4), .02, 2.86, (), .12, 'b_wand_gruen', 'b_wand')
    # --- Tore: zwei Flügel je 6,65 m, einzeln verschiebbar
    for name, s in (('tor_l', -1), ('tor_r', 1)):
        k.gruppe(name, (s * 6.6, -.27, 0))
        x0, x1 = (-13.25, -.02) if s < 0 else (.02, 13.25)
        k.box(x0, -.29, .03, x1, -.25, 6.62, 'b_blech', .002)
        for z in (.03, 2.1, 4.3, 6.44):
            k.box(x0, -.34, z, x1, -.20, z + .18, 'b_stahl_gruen', .008)
        for i in range(5):
            x = x0 + (x1 - x0 - .18) * i / 4
            k.box(x, -.34, .03, x + .18, -.20, 6.62, 'b_stahl_gruen', .008)
        for i in range(3):
            x = x0 + 1.5 + i * 5
            k.zyl((x, -.31, 6.74), .10, .08, 'b_stahl_dunkel', 'y', n=20)
        xg = -.5 if s < 0 else .35
        k.griff((xg, -.34, 1.0), (xg, -.34, 1.5), (0, -.09, 0), .016, 'b_stahl_dunkel')
        for a in range(12): # Warnstreifen an der Schließkante
            xk = -.22 if s < 0 else .02
            k.box(xk, -.3415, .1 + a * .5, xk + .20, -.341, .35 + a * .5, 'b_gelb', 0, klein=True)
    k.info.update(kiste=[-B, 0, 0, B, T, HF])
    return k


if __name__ == '__main__':
    ausgeben(bau(), 'halle')
