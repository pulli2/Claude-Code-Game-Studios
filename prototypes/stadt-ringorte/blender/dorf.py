"""Häuser des Dorfs an der Ringstraße: Wohnhäuser, Kirche, Gasthof und Dorfladen mit Innenräumen, Brunnen.
python3 blender/dorf.py assets/orte/dorf.glb"""
from grund import *

KREUZ = (0, -.0)


def fachwerk(t, w, L, z0, z1, felder, holz="fachwerkholz", streben=True):
    """Balken vor einer Wand der Länge L zwischen z0 und z1; felder = Abschnitte ohne Fenster [(s0, s1)] bekommen Streben."""
    P, r, n = w
    D = Matrix((r, -n, V((0, 0, 1)))).transposed()
    for z in (z0 + .09, z1 - .09):
        t.klotz(P(L / 2, z, -.012), (L + .04, .05, .18), holz, D, .008)
    S = sorted({.09, L - .09, *[s for f in felder for s in f]})
    for s in S:
        t.klotz(P(s, (z0 + z1) / 2, -.012), (.16, .05, z1 - z0 - .36), holz, D, .008)
    for i, (a, b) in enumerate(felder):
        t.klotz(P((a + b) / 2, z0 + (z1 - z0) * .47, -.010), (b - a - .16, .046, .13), holz, D, .008)
        if streben and b - a > .7:
            p, q = (P(a + .1, z0 + .18, -.010), P(b - .1, z1 - .2, -.010)) if i % 2 else (P(b - .1, z0 + .18, -.010), P(a + .1, z1 - .2, -.010))
            x = (q - p).normalized()
            t.klotz((p + q) / 2, ((q - p).length, .042, .13), holz, Matrix((x, -n, x.cross(-n))).transposed(), .008)


def wohnhaus(name, b, tief, stock=2, putz="putz_creme", eg=None, laden="farbe_gruen", dach="dachziegel", hoch=None, balken=0, achsen=4, tuer=1, blumen="bluete_rot", keim=1, gaube=False, vordach=True, anbau=None, tuerfarbe="eiche_dunkel", rahmen="farbe_weiss"):
    """Dorfhaus. balken: Geschosse mit Fachwerk von oben; tuer: Fensterachse der Haustür."""
    random.seed(keim)
    t = Bau(name)
    daten(name)
    G, S = 2.75, .45  # Geschosshöhe, Sockel
    zt = S + G * stock + .25
    hoch = hoch or tief * .48
    t.wand((-b / 2 - .05, -.05), (b / 2 + .05, -.05), -1.2, S, .3, (), "feldstein", "feldstein", "feldstein")
    for a_, b_ in (((b / 2 + .05, -.05), (b / 2 + .05, tief + .05)), ((b / 2 + .05, tief + .05), (-b / 2 - .05, tief + .05)), ((-b / 2 - .05, tief + .05), (-b / 2 - .05, -.05))):
        t.wand(a_, b_, -1.2, S, .3, (), "feldstein", "feldstein", "feldstein")
    seiten = [((-b / 2, 0), (b / 2, 0), b, "v"), ((b / 2, 0), (b / 2, tief), tief, "r"), ((b / 2, tief), (-b / 2, tief), b, "h"), ((-b / 2, tief), (-b / 2, 0), tief, "l")]
    for a, e, L, art in seiten:
        n = achsen if art in "vh" else 2
        mitten = [L * (i + .5) / n for i in range(n)]
        for g in range(stock):
            z0, z1 = S + G * g, S + G * (g + 1) + (.25 if g == stock - 1 else 0)
            fw = g >= stock - balken
            offen, fenster = [], []
            for i, m in enumerate(mitten):
                if g == 0 and art == "v" and i == tuer:
                    offen.append((m - .55, m + .55, z0, z0 + 2.2))
                    continue
                if art in "lr" and (i + g) % 2 and keim % 2:
                    continue
                f = (m - .52, m + .52, z0 + .92, z0 + 2.22)
                offen.append(f)
                fenster.append(f)
            w = t.wand(a, e, z0, z1, .3, offen, (eg if g == 0 and eg else putz), "putz_innen", putz)
            for f in fenster:
                t.zimmer(w, *f, z0, rahmen, 2, 1 if keim % 3 else 2, None if fw else laden, True, blumen if art == "v" and g and (keim + int(f[0])) % 3 else None)
            if fw:
                raender = sorted([0.09, L - .09] + [s for f in offen for s in (f[0] - .09, f[1] + .09)])
                felder = [(p, q) for p, q in zip(raender[:-1], raender[1:]) if not any(p - .02 <= f[0] and f[1] <= q + .02 for f in offen)]
                fachwerk(t, w, L, z0, z1, felder)
            elif g:
                t.klotz(w[0](L / 2, z0, -.02), (L + .1, .09, .14), "beton_glatt", Matrix((w[1], -w[2], V((0, 0, 1)))).transposed(), .012)
            if g == 0 and art == "v":
                m = mitten[tuer]
                t.haustuer(w, m - .55, m + .55, z0, z0 + 2.2, tuerfarbe)
                x = -b / 2 + m
                t.stufen(x, 1.7, S, "quader")
                t.laterne((x + .95, 0, S + 2.0))
                t.klotz((x - .92, -.05, S + 1.35), (.30, .12, .36), "blech_gruen", None, .015)
                t.klotz((x - .92, -.115, S + 1.44), (.22, .01, .025), "kunststoff_schwarz", None, .002)
                if vordach:
                    for s in (-1, 1):
                        t.balken((x + s * .85, -.02, S + 2.1), (x + s * .85, -.8, S + 2.62), .08, .08, "fachwerkholz")
                        t.balken((x + s * .85, 0, S + 2.72), (x + s * .85, -.95, S + 2.62), .08, .10, "fachwerkholz")
                    q = [(x - 1.05, -1.05, S + 2.70), (x + 1.05, -1.05, S + 2.70), (x + 1.05, 0, S + 3.05), (x - 1.05, 0, S + 3.05)]
                    t.flaeche(q, dach)
                    t.flaeche([V(p) - V((0, 0, .07)) for p in q[::-1]], "fachwerkholz")
                    for p, r in ((0, 1), (1, 2), (3, 0)):
                        t.balken(V(q[p]) - V((0, 0, .035)), V(q[r]) - V((0, 0, .035)), .04, .09, "fachwerkholz")
    z = t.satteldach(b, tief, zt, hoch, .55, .45, dach, giebel=("scheunenholz" if balken or keim % 2 else putz))
    st = hoch / (tief / 2)
    for s in (-1, 1):  # Giebelfenster
        w = ((lambda a_, z_, d_, s=s: V((s * (b / 2 - d_ + .13), tief / 2 + s * a_, z_))), V((0, s, 0)), V((s, 0, 0)))
        t.zimmer(w, -.45, .45, zt + .55, zt + 1.55, zt - .2, rahmen, 2, 1, None, True)
        D = Matrix((w[1], -w[2], V((0, 0, 1)))).transposed()
        for q in (-.52, .52):
            t.klotz(w[0](q, zt + 1.05, .09), (.13, .06, 1.24), "fachwerkholz" if balken else "beton_glatt", D, .006)
        for q in (zt + .48, zt + 1.62):
            t.klotz(w[0](0, q, .09), (1.17, .06, .13), "fachwerkholz" if balken else "beton_glatt", D, .006)
    xs = b * .24 * (1 if keim % 2 else -1)
    t.schornstein(xs, tief * .62, z(tief * .62) - .6, zt + hoch + .75)
    if gaube:
        for x in (-b * .2, b * .2):
            y0 = tief * .16
            zg = z(y0)
            w = t.wand((x - .75, y0), (x + .75, y0), zg - .1, zg + 1.35, .2, [(.25, 1.25, zg + .28, zg + 1.2)], "scheunenholz", "putz_innen", "fachwerkholz")
            t.zimmer(w, .25, 1.25, zg + .28, zg + 1.2, zg - .6, rahmen, 2, 1, None)
            yh = y0 + 1.6 / st
            for s in (-1, 1):
                q = [(x + s * .75, y0, zg - .1), (x + s * .75, y0 + 1.45 / st, zg + 1.35), (x + s * .75, y0, zg + 1.35)]
                t.flaeche(q if s > 0 else q[::-1], "scheunenholz")
                e = [V((x + s * 1.0, y0 - .3, zg + 1.25)), V((x, y0 - .3, zg + 1.85)), V((x, y0 + 2.05 / st, zg + 1.85)), V((x + s * 1.0, y0 + 1.40 / st, zg + 1.25))]
                e = e if s < 0 else e[::-1]
                t.flaeche(e[::-1], dach)
                t.flaeche([p - V((0, 0, .08)) for p in e], "fachwerkholz")
                t.balken((x + s * 1.0, y0 - .3, zg + 1.21), (x, y0 - .3, zg + 1.81), .04, .14, "fachwerkholz")
            t.flaeche([(x - .8, y0 - .01, zg + 1.32), (x + .8, y0 - .01, zg + 1.32), (x, y0 - .01, zg + 1.80)], "scheunenholz")
    if anbau:  # offener Schuppen mit Brennholz an der Giebelseite
        s = 1 if anbau == "r" else -1
        x0 = s * b / 2
        q = [V((x0, 1.0, 2.75)), V((x0, tief - .6, 2.75)), V((x0 + s * 2.6, tief - .6, 2.15)), V((x0 + s * 2.6, 1.0, 2.15))]
        q = q if s < 0 else q[::-1]
        t.flaeche(q, dach)
        t.flaeche([p - V((0, 0, .1)) for p in q[::-1]], "scheunenholz")
        for y in (1.1, tief / 2, tief - .7):
            t.klotz((x0 + s * 2.45, y, 1.0), (.14, .14, 2.3), "fachwerkholz", None, .01)
            t.balken((x0, y, 2.62), (x0 + s * 2.6, y, 2.04), .10, .14, "fachwerkholz")
        for r in range(10):
            for k in range(int((tief - 2.6) / .165)):
                c = V((x0 + s * .55, 1.5 + k * .165 + (r % 2) * .08, .09 + r * .145))
                t.rohr(c - V((.22, 0, 0)), c + V((.22 + random.uniform(-.03, .03), 0, 0)), .078, .072, "holz_fein", 7)
    return t


def vorhang(t, a, b, z0, z1, breit=.32, mat="gardine", stange="messing"):
    """Zwei geraffte Vorhangschals an einer Stange zwischen a und b."""
    a, b = V((*a, 0)), V((*b, 0))
    d = (b - a).normalized()
    nn = V((-d.y, d.x, 0))
    t.zug([a - d * .12 + V((0, 0, z1)), b + d * .12 + V((0, 0, z1))], .012, stange, 8)
    for p, r in ((a - d * .08, d), (b + d * .08, -d)):
        n = 14
        oben = [p + r * (breit * k / n) + nn * (.022 * (-1) ** k) for k in range(n + 1)]
        unten = [p + r * (breit * .82 * k / n) + nn * (.030 * (-1) ** k) for k in range(n + 1)]
        for k in range(n):
            t.flaeche([unten[k] + V((0, 0, z0)), unten[k + 1] + V((0, 0, z0)), oben[k + 1] + V((0, 0, z1)), oben[k] + V((0, 0, z1))], mat)


def gasthof():
    """Gasthof „Zum Goldenen Hirsch“: Gaststube mit Tresen, Kachelofen und Stammtisch."""
    random.seed(77)
    n = "gasthof"
    t, i = Bau(n), Bau(n + "_innen")
    D, ding = daten(n, ["_innen"])
    F, W, L, H = .32, 9.0, 11.0, 3.0
    zt = F + H
    for a, b in (((-W - .06, -.06), (W + .06, -.06)), ((W + .06, -.06), (W + .06, L + .06)), ((W + .06, L + .06), (-W - .06, L + .06)), ((-W - .06, L + .06), (-W - .06, -.06))):
        t.wand(a, b, -1.2, F, .35, (), "feldstein", "feldstein", "feldstein")
    fe = [(1.0, 2.6, F + .8, F + 2.3), (3.6, 5.2, F + .8, F + 2.3), (6.2, 7.8, F + .8, F + 2.3), (9.6, 11.0, F, F + 2.35), (12.6, 14.2, F + .8, F + 2.3), (15.2, 16.8, F + .8, F + 2.3)]
    v = t.wand((-W, 0), (W, 0), F, zt + .25, .35, fe, "putz_ocker", "putz_innen", "putz_kalk")
    re = [(1.6, 3.2, F + .8, F + 2.3), (4.6, 6.2, F + .8, F + 2.3)]
    r = t.wand((W, 0), (W, L), F, zt + .25, .35, re, "putz_ocker", "putz_innen", "putz_kalk")
    hi = [(2.0, 3.0, F + 1.2, F + 2.2), (5.0, 6.0, F, F + 2.1)]
    h = t.wand((W, L), (-W, L), F, zt + .25, .35, hi, "putz_ocker", "putz_innen", "putz_kalk")
    li = [(4.8, 6.4, F + .8, F + 2.3), (7.8, 9.4, F + .8, F + 2.3)]
    l = t.wand((-W, L), (-W, 0), F, zt + .25, .35, li, "putz_ocker", "putz_innen", "putz_kalk")
    for w, ff in ((v, [f for f in fe if f[1] - f[0] > 1.5]), (r, re), (l, li)):
        for f in ff:
            t.fenster(w, *f, "eiche_dunkel", 3, 1)
            for s, sg in ((f[0] - .36, -1), (f[1] + .36, 1)):
                DD = Matrix((w[1], -w[2], V((0, 0, 1)))).transposed()
                t.klotz(w[0](s, (f[2] + f[3]) / 2, -.035), (.62, .035, 1.5), "farbe_gruen", DD, .008)
                for z in (f[2] + .2, f[3] - .2):
                    t.klotz(w[0](s, z, -.06), (.56, .02, .08), "farbe_gruen", DD, .004)
    for f in fe:
        if f[1] - f[0] > 1.5:
            t.blumenkasten(v[0]((f[0] + f[1]) / 2, f[2] - .02, -.20), Matrix.Identity(3), 1.45, "bluete_rot" if f[0] < 9 else "bluete_rosa")
    t.fenster(h, *hi[0], "eiche_dunkel", 2, 1)
    t.haustuer(h, 5.0, 6.0, F, F + 2.1, "eiche_dunkel", False)
    t.haustuer(v, 9.6, 11.0, F, F + 2.35, "eiche_dunkel", True, .12, 78, 1)
    t.stufen(1.3, 3.0, F, "quader")
    # Obergeschoss mit Fachwerk und Zimmern
    z0, z1 = zt + .25, zt + .25 + 2.85
    for a, e, LL, k in (((-W, 0), (W, 0), 2 * W, 7), ((W, 0), (W, L), L, 4), ((W, L), (-W, L), 2 * W, 7), ((-W, L), (-W, 0), L, 4)):
        f = [(LL * (q + .5) / k - .5, LL * (q + .5) / k + .5, z0 + .85, z0 + 2.15) for q in range(k)]
        w = t.wand(a, e, z0, z1, .3, f, "putz_kalk", "putz_innen", "putz_kalk")
        for j, g in enumerate(f):
            t.zimmer(w, *g, z0, "farbe_weiss", 2, 2, None, True, ("bluete_rot", "bluete_weiss", "bluete_rosa")[j % 3] if a == (-W, 0) else None)
        rd = sorted([.09, LL - .09] + [s for g in f for s in (g[0] - .09, g[1] + .09)])
        fachwerk(t, w, LL, z0, z1, [(p, q) for p, q in zip(rd[:-1], rd[1:]) if not any(p - .02 <= g[0] and g[1] <= q + .02 for g in f)])
    z = t.satteldach(2 * W, L, z1, 5.0, .7, .6, "dachziegel_alt", giebel="scheunenholz")
    for x in (-5.5, 0, 5.5):  # Gauben
        y0, zg, st = 1.6, z(1.6), 5.0 / (L / 2)
        w = t.wand((x - .8, y0), (x + .8, y0), zg - .1, zg + 1.4, .2, [(.3, 1.3, zg + .3, zg + 1.25)], "scheunenholz", "putz_innen", "fachwerkholz")
        t.zimmer(w, .3, 1.3, zg + .3, zg + 1.25, zg - .6, "farbe_weiss", 2, 1)
        for s in (-1, 1):
            q = [(x + s * .8, y0, zg - .1), (x + s * .8, y0 + 1.5 / st, zg + 1.4), (x + s * .8, y0, zg + 1.4)]
            t.flaeche(q if s > 0 else q[::-1], "scheunenholz")
            e = [V((x + s * 1.05, y0 - .3, zg + 1.3)), V((x, y0 - .3, zg + 1.95)), V((x, y0 + 2.1 / st, zg + 1.95)), V((x + s * 1.05, y0 + 1.42 / st, zg + 1.3))]
            e = e if s < 0 else e[::-1]
            t.flaeche(e[::-1], "dachziegel_alt")
            t.flaeche([p - V((0, 0, .08)) for p in e], "fachwerkholz")
            t.balken((x + s * 1.05, y0 - .3, zg + 1.26), (x, y0 - .3, zg + 1.91), .04, .14, "fachwerkholz")
        t.flaeche([(x - .85, y0 - .01, zg + 1.38), (x + .85, y0 - .01, zg + 1.38), (x, y0 - .01, zg + 1.9)], "scheunenholz")
    t.schornstein(-4.6, 7.4, z(7.4) - .6, z1 + 5.8, .75)
    # Schild am Ausleger, Schriftzug, Speisekarte, Laternen
    t.klotz((-3.2, -.05, zt - .02), (5.4, .06, .62), "eiche_dunkel", None, .02)
    t.bild((-3.2, -.085, zt - .02), 5.2, .52, "bild_gasthof")
    t.zug([(3.4, 0, z0 + .55), (3.4, -1.5, z0 + .55)], .022, "gusseisen", 8)
    t.zug(bezier([(3.4, 0, z0 - .1), (3.4, -.35, z0 + .05), (3.4, -.6, z0 + .45), (3.4, -.95, z0 + .52)], 6), .014, "gusseisen", 8)
    t.drehen([(0, -.028), (.46, -.028), (.50, -.018), (.50, .018), (.46, .028), (0, .028)], (3.4, -1.1, z0 - .02), "gold", 32, RY(90).to_3x3())
    for s in (-1, 1):
        t.bild((3.4 + s * .031, -1.1, z0 - .02), .80, .80, "bild_hirsch", 90 * s)
        t.zug([(3.4, -1.1 + s * .2, z0 + .42), (3.4, -1.1 + s * .2, z0 + .55)], .008, "gusseisen", 6)
    t.klotz((2.72, -.05, F + 1.55), (.62, .08, .86), "eiche_dunkel", None, .01)
    t.bild((2.72, -.095, F + 1.55), .52, .74, "bild_speisekarte")
    for x in (.35, 2.25, -8.4, 8.4):
        t.laterne((x, 0, F + 2.15), (0, -1, 0), 1.25)
    # --- Gaststube
    kasten_innen(i, -W + .35, W - .35, .35, L - .35, F, zt, "dielen_stube", "putz_innen", "holzdecke")
    for y in (2.2, 4.4, 6.6):
        i.balken((-W + .35, y, zt - .11), (W - .35, y, zt - .11), .20, .22, "eiche_stube")
    for x in (-3.0, 3.0):
        i.klotz((x, 4.4, F + H / 2 - .1), (.24, .24, H - .2), "eiche_stube", None, .02)
        for s in (-1, 1):
            i.balken((x, 4.4 + s * .1, zt - .75), (x, 4.4 + s * .75, zt - .2), .12, .12, "eiche_stube")
    for a, b, oe in (((-W + .35, .35), (W - .35, .35), [(f[0] - .35, f[1] - .35) for f in fe]), ((W - .35, .35), (W - .35, 8.0), [(f[0] - .35, f[1] - .35) for f in re]), ((-W + .35, 8.0), (-W + .35, .35), [(f[0] - 3.0, f[1] - 3.0) for f in li])):  # Täfelung bis Brüstung
        a, b = V((*a, 0)), V((*b, 0))
        d = (b - a).normalized()
        nn = V((-d.y, d.x, 0))
        s, LL = 0, (b - a).length
        tueren = [o for o in oe if o[1] - o[0] < 1.5]
        while s < LL - .05:
            e = min(s + .62, LL)
            m = a + d * ((s + e) / 2) + nn * .02
            if not any(o[0] < e and o[1] > s for o in tueren):
                R = Matrix((d, nn, V((0, 0, 1)))).transposed()
                i.klotz(m + V((0, 0, F + .38)), (e - s - .004, .035, .76), "eiche_natur", R, .004)
                i.klotz(m + nn * .012 + V((0, 0, F + .40)), (e - s - .16, .025, .52), "eiche_stube", R, .008)
                i.klotz(m + V((0, 0, F + .785)), (e - s, .06, .035), "eiche_stube", R, .008)
            s = e
    # Trennwand zu Küche und WC, Tresen
    tw = i.wand((W - .35, 8.0), (-W + .35, 8.0), F, zt, .14, [(1.4, 2.35, F, F + 2.1), (12.2, 13.1, F, F + 2.1)], "fliesen_hell", "putz_innen")
    for x0, x1 in ((-8.62, -4.5), (-3.5, .44)):  # Täfelung und Bilder an der Rückwand der Gaststube
        k = max(1, round((x1 - x0) / .16))
        for q in range(k):
            i.klotz((x0 + (q + .5) * (x1 - x0) / k, 7.845, F + .60), ((x1 - x0) / k - .006, .03, 1.16), "eiche_stube", None, .004)
        i.klotz(((x0 + x1) / 2, 7.82, F + 1.20), (x1 - x0, .09, .05), "eiche_stube", None, .008); i.klotz(((x0 + x1) / 2, 7.825, F + .06), (x1 - x0, .05, .12), "eiche_stube", None, .006)
    for q, (n_, x) in enumerate((("hanging_picture_frame_02", -7.9), ("hanging_picture_frame_01", -6.6), ("hanging_picture_frame_03", -5.4), ("hanging_picture_frame_02", -2.7))):
        ding(n_, x, 7.845, F + 1.85, 0, 1)
    i.klotz((-.25, 7.76, F + 1.62), (1.1, .20, .035), "eiche_stube", None, .006)  # Bord mit Steinkrügen
    for k in range(6):
        x = -.68 + k * .17
        i.drehen([(.045, 0), (.05, .01), (.047, .12), (.043, .15), (.036, .15), (.036, .02), (0, .02)], (x, 7.76, F + 1.638), ("putz_kalk", "farbe_gruen", "ziegelwand")[k % 3], 16)
        i.drehen([(.045, .152), (.02, .175), (.008, .19), (0, .192)], (x, 7.76, F + 1.638), "chrom", 16)
    for q in fe:
        if q[1] - q[0] > 1.5:
            vorhang(i, (-W + q[0], .43), (-W + q[1], .43), F + .84, F + 2.38)
    for q in re:
        vorhang(i, (W - .43, q[0]), (W - .43, q[1]), F + .84, F + 2.38)
    for q in li:
        vorhang(i, (-W + .43, L - q[1]), (-W + .43, L - q[0]), F + .84, F + 2.38)
    pendel(i, -4.2, 6.2, zt, .8, "blech_gruen", .2); D["lampen"].append([-4.2, 6.1, F + 1.75, 5.0, 1.1, .75])
    i.haustuer(tw, 12.2, 13.1, F, F + 2.1, "eiche_natur", False, .07)
    i.bild((-3.95, 7.93, F + 2.3), .5, .16, "bild_wc")
    i.klotz((3.6, 6.35, F + .52), (6.2, .6, 1.04), "eiche_natur", None, .012)
    for k in range(9):
        i.klotz((.85 + k * .69, 6.03, F + .52), (.58, .03, .80), "eiche_stube", None, .012)
    i.klotz((3.6, 6.30, F + 1.07), (6.5, .82, .06), "eiche_stube", None, .015)
    i.zug([(.6, 5.92, F + .2), (6.6, 5.92, F + .2)], .025, "messing", 12)
    i.klotz((.72, 7.2, F + .52), (.5, 1.6, 1.04), "eiche_natur", None, .01)
    i.klotz((.72, 7.2, F + 1.07), (.66, 1.6, .06), "eiche_stube", None, .012)
    fl = ["flasche_gruen", "flasche_braun", "flasche_klar", "flasche_bernstein"]
    for zz in (1.1, 1.5, 1.9):
        i.klotz((4.2, 7.82, F + zz), (4.4, .30, .035), "eiche_stube", None, .005)
        for k in range(42):
            if random.random() < .85:
                q = random.uniform(.22, .32)
                i.drehen([(.034, 0), (.037, .01), (.037, q * .58), (.03, q * .68), (.014, q * .76), (.013, q), (0, q)], (2.1 + k * .1, 7.82 + random.uniform(-.05, .05), F + zz + .018), random.choice(fl), 10)
    i.klotz((4.2, 7.75, F + .5), (4.4, .45, 1.0), "eiche_natur", None, .008)
    for s in (0, .16, .32):  # Zapfanlage
        i.zug([(3.0 + s, 6.35, F + 1.52), (3.0 + s, 6.22, F + 1.52), (3.0 + s, 6.20, F + 1.45)], .013, "messing", 8)
        i.klotz((3.0 + s, 6.33, F + 1.60), (.025, .025, .14), ("farbe_rot", "farbe_gruen", "farbe_weiss")[int(s * 7)], None, .008)
    i.drehen([(.06, 0), (.045, .02), (.045, .36), (.06, .40), (0, .44)], (3.16, 6.36, F + 1.1), "messing", 18)
    i.rohr((2.92, 6.35, F + 1.52), (3.4, 6.35, F + 1.52), .032, .032, "messing", 14)
    for x, y in ((2.4, 6.15), (4.4, 6.1), (5.2, 6.2)):
        glas(i, x, y, F + 1.10, "bier", .20, .036)
        i.drehen([(.034, .15), (.036, .175), (.02, .185), (0, .187)], (x, y, F + 1.10), "schaum", 14)
    ding("CashRegister_01", 6.2, 6.4, F + 1.10, 180, .5)
    for k, x in enumerate((1.2, 2.2, 3.6, 4.9, 6.0)):
        ding("bar_chair_round_01", x, 5.6, F, k * 70, 1)
    # Kachelofen mit Ofenbank
    ox, oy = -7.5, 7.0
    i.klotz((ox, oy, F + .45), (1.7, 1.5, .9), "polster_gruen", None, .03)
    for zz in range(6):
        for k in range(6):
            i.klotz((ox - .7 + k * .28, oy - .77, F + .18 + zz * .28), (.262, .05, .262), "farbe_gruen", None, .022)
        for k in range(5):
            i.klotz((ox + .87, oy - .6 + k * .28, F + .18 + zz * .28), (.05, .262, .262), "farbe_gruen", None, .022)
    i.klotz((ox, oy, F + 1.2), (1.7, 1.5, .9), "farbe_gruen", None, .02)
    i.klotz((ox, oy, F + 1.78), (1.86, 1.66, .10), "farbe_gruen", None, .03)
    i.klotz((ox, oy, F + 2.35), (1.0, .9, 1.1), "putz_kalk", None, .03)
    i.klotz((ox + .1, oy - .81, F + .55), (.42, .03, .36), "gusseisen", None, .01)
    i.klotz((ox + 1.15, oy, F + .42), (.42, 1.7, .05), "eiche_natur", None, .012)
    i.klotz((ox + 1.15, oy, F + .2), (.30, 1.5, .4), "putz_kalk", None, .01)
    # Tische: Eckbank vorn links, Tische rechts
    for x, y, ll in ((-6.9, 1.75, 2.4), (-6.9, 4.6, 2.4), (-2.0, 1.75, 1.8), (6.6, 1.75, 2.2), (4.0, 3.4, 1.8), (-.2, 4.4, 1.6), (7.2, 4.6, 1.8)):
        tischplatte(i, x, y, F, ll, .85, .76, "eiche_natur", "eiche_stube")
        i.klotz((x, y, F + .764), (ll * .3, .84, .005), "wolle_rot", None, .002)
        i.drehen([(.03, 0), (.045, .02), (.04, .11), (.03, .13), (.035, .15), (.028, .15)], (x, y, F + .768), "farbe_weiss", 14)
        for _ in range(16):
            i.blatt(V((x + random.gauss(0, .035), y + random.gauss(0, .035), F + .95 + random.uniform(-.02, .06))), .03, "laub")
        for _ in range(9):
            i.bluete(V((x + random.gauss(0, .045), y + random.gauss(0, .045), F + 1.0 + random.uniform(-.02, .05))), .025, random.choice(["bluete_weiss", "bluete_gelb", "bluete_rosa"]))
        n_ = max(2, round(ll / .75))
        for k in range(n_):
            sx = x - ll / 2 + (k + .5) * ll / n_
            for s in (-1, 1):
                if not (x < -5 and s < 0 and y < 3) and random.random() < .92:
                    stuhl(i, sx, y + s * (.68 if s > 0 else .68), F, 0 if s > 0 else 180, "eiche_natur", "eiche_stube")
                if random.random() < .55:
                    teller(i, sx, y + s * .24, F + .77)
                    i.klotz((sx + .02, y + s * .24, F + .80), (.09, .07, .03), random.choice(["brotkruste", "pommes"]), RZ(random.uniform(0, 90)).to_3x3(), .012)
                    glas(i, sx + .18, y + s * .12, F + .765, random.choice(["bier", "saft_orange"]), .18)
        pendel(i, x, y, zt - .2 if y in (4.4, 4.6) else zt, 1.05, "farbe_gruen", .21)
        D["lampen"].append([x, y, F + 1.75, 4.6, 1.0, .75])
    polsterbank(i, -6.9, .80, F, 2.6, 180, "polster_rot")
    D["lampen"] += [[3.6, 6.9, F + 2.5, 4.5, 1.2, .6], [-7.0, 6.0, F + 1.0, 3.5, .8, .9]]
    i.klotz((0, .9, F + .012), (1.9, 1.0, .02), "gummi", None, .004)
    for x, y, zz, g, m in ((-W + .37, 3.45, 1.75, 90, "hanging_picture_frame_01"), (-W + .37, .75, 1.7, 90, "hanging_picture_frame_02"), (W - .37, 3.9, 1.75, -90, "hanging_picture_frame_03"), (W - .37, 7.1, 1.7, -90, "hanging_picture_frame_01")):
        ding(m, x, y, F + zz, g, 1)
    ding("bull_head", -1.2, 7.69, F + 2.15, 0, .9)
    ding("dartboard", W - .38, 6.6, F + 1.75, -90, 1)
    ding("korean_fire_extinguisher_01", -2.6, 7.7, F, 0, .8)
    ding("mantel_clock_01", 6.0, 7.82, F + 1.92, 0, 1.0)
    ding("standing_chalkboard_01", 3.3, -1.5, -F + F, 200, .9)
    D["raeume"].append([-W + .35, .35, F, W - .35, 8.0, zt, .55])
    D["leute"] = [[["m_hemd"], "stehen", 4.6, 7.0, F, 0], [["f_alt"], "sitzen", -7.4, 1.02, F, 180], [["m_pulli"], "sitzen", 5.95, 2.45, F, 0], [["f_rock"], "sitzen", 6.7, 1.05, F, 180], [["m_anzug"], "reden", 2.8, 5.45, F, 180]]


def backwaren(i, x, y, z, b, art):
    """Eine Lage Gebäck im Korb."""
    q = random
    i.klotz((x, y, z + .02), (b, .40, .03), "eiche", None, .006)
    for dy in (-.19, .19):
        i.klotz((x, y + dy, z + .06), (b, .02, .09), "eiche", None, .004)
    if art == "brot":
        for k in range(int(b / .17)):
            i.huelle([ring(y + d, .07 * f, z + .035, z + .035 + .11 * f, 2.2, x - b / 2 + .10 + k * .17, 14) for d, f in ((-.15, .35), (-.12, .8), (-.04, 1), (.04, 1), (.12, .8), (.15, .35))], "brotkruste")
    elif art == "baguette":
        for k in range(int(b / .08)):
            i.huelle([ring(y + d, .033 * f, z + .035, z + .035 + .06 * f, 2.1, x - b / 2 + .05 + k * .08, 10) for d, f in ((-.27, .3), (-.24, .8), (0, 1), (.24, .8), (.27, .3))], "brotkruste")
    else:
        for k in range(int(b / .095)):
            for r in range(3):
                g = q.uniform(.036, .042)
                i.drehen([(g * .6, 0), (g, .012), (g * .95, .032), (g * .5, .05), (0, .053)], (x - b / 2 + .05 + k * .095, y - .12 + r * .11, z + .035), "brotkruste", 10)


def laden():
    """Dorfladen mit Backstube „Alma“: Bäckertheke, Regale, Gemüse vor der Tür."""
    random.seed(31)
    n = "laden"
    t, i = Bau(n), Bau(n + "_innen")
    D, ding = daten(n, ["_innen"])
    F, W, L, H = .18, 6.0, 9.0, 3.1
    zt = F + H
    for a, b in (((-W - .05, -.05), (W + .05, -.05)), ((W + .05, -.05), (W + .05, L + .05)), ((W + .05, L + .05), (-W - .05, L + .05)), ((-W - .05, L + .05), (-W - .05, -.05))):
        t.wand(a, b, -1.2, F, .3, (), "quader", "quader", "quader")
    fe = [(.6, 4.2, F + .55, F + 2.55), (5.2, 6.4, F, F + 2.45), (7.6, 11.4, F + .55, F + 2.55)]
    v = t.wand((-W, 0), (W, 0), F, zt + .2, .3, fe, "putz_rose", "putz_innen", "farbe_weiss")
    r = t.wand((W, 0), (W, L), F, zt + .2, .3, [(5.6, 6.8, F + 1.4, F + 2.4)], "putz_rose", "putz_innen", "putz_kalk")
    h = t.wand((W, L), (-W, L), F, zt + .2, .3, [(1.2, 2.2, F, F + 2.1)], "putz_rose", "putz_innen", "putz_kalk")
    l = t.wand((-W, L), (-W, 0), F, zt + .2, .3, [(5.4, 6.8, F + .9, F + 2.3)], "putz_rose", "putz_innen", "putz_kalk")
    t.fenster(v, *fe[0], "blech_gruen", 3, 0); t.fenster(v, *fe[2], "blech_gruen", 3, 0)
    t.fenster(r, 5.6, 6.8, F + 1.4, F + 2.4, "blech_gruen", 2, 0); t.fenster(l, 5.4, 6.8, F + .9, F + 2.3, "blech_gruen", 2, 1)
    t.haustuer(h, 1.2, 2.2, F, F + 2.1, "farbe_gruen", False)
    t.haustuer(v, 5.2, 6.4, F, F + 2.45, "farbe_gruen", True, .12, 84, 1)
    t.stufen(-.2, 1.9, F, "quader")
    t.klotz((0, -.06, zt - .2), (10.9, .08, .60), "blech_gruen", None, .02)
    t.bild((0, -.105, zt - .2), 6.0, .5, "bild_laden")
    for x0, x1 in ((-5.6, -1.6), (1.4, 5.6)):  # Markisen
        nx = int((x1 - x0) / .2)
        for k in range(nx):
            a, b = x0 + (x1 - x0) * k / nx, x0 + (x1 - x0) * (k + 1) / nx
            m = "plane_weiss" if k % 2 else "plane_gruen"
            p = [(a, -1.45, zt - .98), (b, -1.45, zt - .98), (b, -.06, zt - .52), (a, -.06, zt - .52)]
            t.flaeche(p, m); t.flaeche([V(q) - V((0, 0, .012)) for q in p[::-1]], m)
            q = [(a, -1.45, zt - 1.16), (b, -1.45, zt - 1.16), (b, -1.45, zt - .98), (a, -1.45, zt - .98)]
            t.flaeche(q, m); t.flaeche([V(c) + V((0, .012, 0)) for c in q[::-1]], m)
        for x in (x0 + .1, x1 - .1):
            t.balken((x, -.06, zt - 1.05), (x, -1.40, zt - .99), .03, .03, "farbe_weiss")
        t.balken((x0, -1.44, zt - .985), (x1, -1.44, zt - .985), .03, .03, "farbe_weiss")
    # Wohnung darüber
    z0, z1 = zt + .2, zt + .2 + 2.75
    for a, e, LL, k in (((-W, 0), (W, 0), 2 * W, 4), ((W, 0), (W, L), L, 3), ((W, L), (-W, L), 2 * W, 4), ((-W, L), (-W, 0), L, 3)):
        f = [(LL * (q + .5) / k - .52, LL * (q + .5) / k + .52, z0 + .85, z0 + 2.2) for q in range(k)]
        w = t.wand(a, e, z0, z1, .3, f, "putz_rose", "putz_innen", "putz_kalk")
        for j, g in enumerate(f):
            t.zimmer(w, *g, z0, "farbe_weiss", 2, 1, "blech_gruen", True, "bluete_weiss" if a == (-W, 0) else None)
        t.klotz(w[0](LL / 2, z0, -.02), (LL + .1, .09, .14), "beton_glatt", Matrix((w[1], -w[2], V((0, 0, 1)))).transposed(), .012)
    z = t.satteldach(2 * W, L, z1, 4.0, .55, .45, "dachziegel", giebel="putz_rose")
    t.schornstein(3.0, 6.0, z(6.0) - .6, z1 + 4.7)
    for x in (-1.05, .75):
        t.laterne((x, 0, F + 2.2), (0, -1, 0), 1.1)
    # Gemüsestand unter der Markise
    for x0 in (-5.4, 1.8):
        for k in range(5):
            x = x0 + .36 + k * .74
            for s, (yy, zz) in enumerate(((-1.05, .42), (-.60, .74))):
                R = RX(14)
                M = T(x, yy, zz) @ R
                t.klotz(M @ V((0, 0, 0)), (.68, .44, .02), "holz_alt", R.to_3x3(), .003)
                for c, g in (((-.33, 0, .07), (.02, .44, .16)), ((.33, 0, .07), (.02, .44, .16)), ((0, -.21, .07), (.68, .02, .16)), ((0, .21, .07), (.68, .02, .16))):
                    t.klotz(M @ V(c), g, "holz_alt", R.to_3x3(), .003)
                was = (k + s * 2 + (x0 > 0) * 3) % 6
                for gx in range(6):
                    for gy in range(4):
                        p = M @ V((-.27 + gx * .108 + random.uniform(-.01, .01), -.16 + gy * .107, .05 + random.uniform(0, .03)))
                        rr = random.uniform(.042, .052)
                        if was in (0, 1, 2, 4):
                            m = ("tomate", "saft_orange", "farbe_gruen", "x", "bluete_gelb")[was]
                            t.drehen([(rr * .5, -rr * .8), (rr, -.1 * rr), (rr * .92, rr * .4), (rr * .4, rr * .85), (0, rr * .7)], p, m, 9)
                        elif was == 3 and gx % 2 == 0 and gy % 2 == 0:
                            for _ in range(26):
                                t.blatt(p + V((random.gauss(.05, .035), random.gauss(.05, .035), random.uniform(.0, .10))), .055, "salatblatt")
                        elif was == 5 and gy in (0, 2):
                            t.drehen([(.004, -.09), (.018, -.02), (.02, .05), (.008, .06), (0, .06)], p + V((0, .05, 0)), "karotte", 8, RX(90).to_3x3())
        for x in (x0 + .05, x0 + 3.65):
            t.klotz((x, -.62, .30), (.05, .06, .60), "holz_alt", None, .004); t.klotz((x, -1.2, .16), (.05, .06, .32), "holz_alt", None, .004)
            t.balken((x, -1.25, .30), (x, -.40, .68), .04, .06, "holz_alt")
    ding("standing_chalkboard_01", 1.15, -1.6, 0, 160, .9)
    # --- Innen
    kasten_innen(i, -W + .3, W - .3, .3, 7.0, F, zt, "bodenfliesen", "", "putz_innen")
    i.wand((W - .3, 7.0), (-W + .3, 7.0), F, zt, .12, [(5.2, 6.1, F, F + 2.1)], "putz_innen", "putz_innen")
    i.wand((-W + .3, 6.99), (W - .3, 6.99), F + 1.0, F + 2.4, .01, (), "fliesen_hell", "fliesen_hell") if False else None
    # Bäckertheke hinten
    i.klotz((-2.2, 5.0, F + .28), (5.2, .8, .56), "eiche", None, .01)
    i.klotz((-2.2, 5.0, F + .60), (5.3, .86, .05), "chrom", None, .008)
    i.klotz((-2.2, 5.2, F + 1.28), (5.3, .5, .05), "eiche_dunkel", None, .01)
    i.klotz((-2.2, 4.60, F + .94), (5.2, .012, .64), "glas", None, 0)
    i.klotz((-2.2, 4.78, F + 1.27), (5.2, .36, .012), "glas", None, 0)
    for x in (-4.8, -3.07, -1.33, .4):
        i.klotz((x, 4.8, F + .94), (.02, .40, .66), "chrom", None, .003)
    for k in range(5):
        x = -4.35 + k * 1.05
        if k in (0, 3):
            backwaren(i, x, 4.92, F + .63, .9, "semmel")
        elif k == 1:
            for q in range(3):
                ding("carrot_cake" if q % 2 else "strawberry_chocolate_cake", x - .3 + q * .32, 4.9, F + .63, q * 40, .95)
        elif k == 2:
            for q in range(8):
                ding("croissant", x - .33 + (q % 4) * .2, 4.8 + (q // 4) * .2, F + .64, 20 + q * 47, 1.0)
        else:
            i.klotz((x, 4.9, F + .66), (.8, .4, .03), "porzellan", None, .01)
            for q in range(10):
                i.drehen([(.035, 0), (.045, .02), (.045, .04), (0, .05)], (x - .32 + (q % 5) * .16, 4.82 + (q // 5) * .16, F + .675), ("kakao", "bluete_rosa")[q % 2], 12)
    ding("CashRegister_01", 0.0, 5.18, F + 1.31, 180, .5)
    for zz in range(3):  # Brotregal an der Rückwand
        for k, art in enumerate(("brot", "baguette", "brot", "semmel")):
            backwaren(i, -4.55 + k * 1.2, 6.72, F + 1.05 + zz * .42, 1.1, art if zz != 1 else ("semmel", "brot", "brot", "baguette")[k])
    i.klotz((-2.75, 6.93, F + 1.5), (5.0, .03, 1.4), "eiche_dunkel", None, .006)
    i.bild((-2.75, 6.90, F + 2.55), 2.4, .45, "bild_backstube")
    # Regale mit Waren rechts und in der Mitte
    def regal(x, y, l_, dreh, stufen=5):
        M = T(x, y, F) @ RZ(dreh)
        R = M.to_3x3()
        i.klotz(M @ V((0, .20, .95)), (l_, .02, 1.9), "farbe_weiss", R, .003)
        for s in (-1, 1):
            i.klotz(M @ V((s * l_ / 2, 0, .95)), (.03, .42, 1.9), "farbe_weiss", R, .004)
        for f in range(stufen):
            z_ = .12 + f * .38
            i.klotz(M @ V((0, 0, z_)), (l_, .40, .025), "farbe_weiss", R, .003)
            i.klotz(M @ V((0, -.205, z_)), (l_, .012, .045), "farbe_rot", R, .002)
            x_ = -l_ / 2 + .06
            while x_ < l_ / 2 - .12:
                a = random.randrange(5)
                for _ in range(random.randint(3, 5)):
                    if x_ > l_ / 2 - .08:
                        break
                    if a == 0:
                        w_ = .085
                        i.drehen([(.036, 0), (.038, .005), (.038, .105), (.036, .11), (0, .11)], M @ V((x_ + .04, -.11, z_ + .013)), "bild_dosen", 14)
                    elif a == 1:
                        w_ = .13
                        c = ("bild_packung_a", "bild_packung_b", "bild_packung_c")[random.randrange(3)]
                        b_ = M @ V((x_ + .06, -.10, z_ + .013 + .10))
                        i.klotz(b_, (.115, .06, .20), "papier", R, .002)
                        i.bild(M @ V((x_ + .06, -.1315, z_ + .113)), .113, .198, c, dreh)
                    elif a == 2:
                        w_ = .085
                        hh = random.choice([.24, .28])
                        i.drehen([(.034, 0), (.037, .01), (.037, hh * .58), (.03, hh * .68), (.014, hh * .76), (.013, hh), (0, hh)], M @ V((x_ + .04, -.10, z_ + .013)), random.choice(["flasche_gruen", "flasche_braun", "saft_orange", "flasche_bernstein"]), 10)
                    elif a == 3:
                        w_ = .10
                        i.drehen([(.04, 0), (.042, .01), (.042, .09), (.036, .10)], M @ V((x_ + .045, -.11, z_ + .013)), random.choice(["tomate", "saft_orange", "gluehwein", "kaese"]), 14)
                        i.drehen([(.038, .10), (.038, .118), (0, .118)], M @ V((x_ + .045, -.11, z_ + .013)), "farbe_rot", 14)
                    else:
                        w_ = .17
                        i.klotz(M @ V((x_ + .08, -.08, z_ + .013 + .075)), (.155, .10, .15), random.choice(["papier", "farbe_blau", "farbe_gelb"]), R, .02)
                    x_ += w_
                x_ += .02
    regal(W - .52, 2.0, 2.8, -90); regal(W - .52, 4.95, 2.8, -90)
    regal(2.6, 2.55, 2.4, 90, 4); regal(3.02, 2.55, 2.4, -90, 4)
    regal(3.2, 6.76, 1.7, 0); regal(5.0, 6.76, 1.3, 0)
    # Kühlregal links
    i.klotz((-W + .62, 2.4, F + 1.0), (.62, 2.6, 2.0), "farbe_weiss", None, .02)
    i.klotz((-W + .96, 2.4, F + 1.02), (.06, 2.44, 1.7), "kunststoff_schwarz", None, .004)
    for f in range(4):
        i.klotz((-W + .99, 2.4, F + .30 + f * .42), (.03, 2.4, .02), "leucht_weiss", None, .002)
        for k in range(20):
            i.klotz((-W + 1.05, 1.28 + k * .118, F + .40 + f * .42), (.10, .09, .17), random.choice(["papier", "farbe_blau", "kaese", "farbe_weiss", "farbe_gruen", "farbe_rot"]), None, .012)
    i.klotz((-W + 1.16, 2.4, F + 1.02), (.01, 2.4, 1.64), "glas", None, 0)
    for k in range(3):
        i.klotz((-W + 1.17, 1.2 + k * 1.2, F + 1.02), (.03, .04, 1.7), "chrom", None, .004)
    tischplatte(i, -1.6, 1.8, F, 1.2, .8, .82, "eiche", "eiche_dunkel")
    ding("wicker_basket_01", -1.9, 1.75, F + .82, 0, 1.0); ding("wicker_basket_02", -1.3, 1.85, F + .82, 40, .9)
    for q in range(9):
        ding(("food_apple_01", "food_pears_asian_01", "lemon")[q % 3], -1.9 + random.uniform(-.1, .1), 1.75 + random.uniform(-.08, .08), F + .88 + .03 * (q // 3), q * 40, 1)
    for x, y in ((-3.2, 2.4), (0, 2.4), (3.4, 2.4), (-2.4, 5.4), (2.6, 5.4)):
        pendel(i, x, y, zt, .55, "blech_gruen", .18)
        D["lampen"].append([x, y, zt - .8, 5.0, 1.1, .45])
    D["raeume"].append([-W + .3, .3, F, W - .3, 7.0, zt, .6])
    D["leute"] = [[["f_sport", "kl_a"], "stehen", -1.6, 5.95, F, 0], [["f_kleid"], "umschauen", -2.4, 3.7, F, 180], [["m_shirt"], "stehen", 4.35, 3.3, F, 90]]


def kirche():
    """Dorfkirche aus Feldstein: Schiff 9 x 17 m, Turm mit Spitzhelm, Uhr und Schallöffnungen. Innenraum mit Bänken, Altar und farbigen Fenstern."""
    random.seed(5)
    n = "kirche"
    t, i = Bau(n), Bau(n + "_innen")
    D, ding = daten(n, ["_innen"])
    F, W, L0, L, H = .30, 4.6, 5.2, 22.0, 6.2
    zt = F + H
    TW, TH = 2.6, 15.0  # Turm: halbe Breite, Höhe
    def bogen(w, m, b, z0, z1, nach="bild_glasfenster", d=.42, rahmen="quader"):
        """Rundbogenfenster vor eine Öffnung [m-b/2, m+b/2] gesetzt: Bogenfüllung und Leibung."""
        P, r, n_ = w
        DD = Matrix((r, -n_, V((0, 0, 1)))).transposed()
        R, k = b / 2, 12
        zc = z1 - R
        bg = [(m + R * math.cos(math.pi * q / k), zc + R * math.sin(math.pi * q / k)) for q in range(k + 1)]
        for a in range(k):  # Zwickel außen und innen, Leibung, Gewände
            (s0, y0), (s1, y1) = bg[a], bg[a + 1]
            t.flaeche([P(s1, y1, 0), P(s0, y0, 0), P(s0, z1, 0), P(s1, z1, 0)], "feldstein") if abs(s1 - s0) > 1e-6 else None
            t.flaeche([P(s0, y0, .6), P(s1, y1, .6), P(s1, z1, .6), P(s0, z1, .6)], "putz_kalk") if abs(s1 - s0) > 1e-6 else None
            t.flaeche([P(s0, y0, 0), P(s1, y1, 0), P(s1, y1, .6), P(s0, y0, .6)], rahmen, None, True)
            c0, c1 = ((s0 - m) / R, (y0 - zc) / R), ((s1 - m) / R, (y1 - zc) / R)
            am = math.pi * (a + .5) / k
            t.klotz(P(m + (R + .13) * math.cos(am), zc + (R + .13) * math.sin(am), -.03), (.27, .10, math.pi * (R + .13) / k * 1.0), rahmen, DD @ Matrix.Rotation(-am, 3, 'Y'), .012)
        for s in (-1, 1):
            for q in range(max(1, int((zc - z0) / .42))):
                hh = (zc - z0) / max(1, int((zc - z0) / .42))
                t.klotz(P(m + s * (R + .13), z0 + (q + .5) * hh, -.03), (.26 + .10 * (q % 2), .10, hh - .012), rahmen, DD, .015)
        if nach:
            f = [(m - R, z0)] + [(m + R, z0)] + bg
            uv = [((s - m) / b + .5, (z - z0) / (z1 - z0)) for s, z in f]
            t.flaeche([P(s, z, d) for s, z in f], nach, uv)
            t.flaeche([P(s, z, d + .01) for s, z in f][::-1], nach, uv[::-1])
            for s in (m - R / 3, m + R / 3):
                t.klotz(P(s, (z0 + zc) / 2 + .1, d), (.03, .04, zc - z0 + .4), "gusseisen", DD, 0)
            for q in range(1, 5):
                t.klotz(P(m, z0 + q * (zc - z0) / 4, d), (b, .04, .025), "gusseisen", DD, 0)
            t.klotz(P(m, z0 - .07, -.05), (b + .5, .5, .14), rahmen, DD, .015)
    # Turm (Eingang nach vorn), Schiff dahinter
    tw = [((-TW, 0), (TW, 0)), ((TW, 0), (TW, 2 * TW)), ((TW, 2 * TW), (-TW, 2 * TW)), ((-TW, 2 * TW), (-TW, 0))]
    for k, (a, b) in enumerate(tw):
        oe = [(TW - .5, TW + .5, 11.0, 13.6)]
        if k == 0:
            oe += [(TW - .95, TW + .95, F, 3.6)]
        elif k == 2:
            oe += [(TW - 1.2, TW + 1.2, F, 4.0)]
        w = t.wand(a, b, -1.4, TH, .6, oe, "feldstein", "putz_kalk", "quader")
        bogen(w, TW, 1.0, 11.0, 13.6, None)
        P, r, n_ = w
        DD = Matrix((r, -n_, V((0, 0, 1)))).transposed()
        for q in range(9):  # Schallläden
            t.klotz(P(TW, 11.15 + q * .27, .25), (1.0, .20, .03), "fachwerkholz", DD @ Matrix.Rotation(math.radians(38), 3, 'X'), .004)
        for z in (5.4, 10.2):
            t.klotz(P(TW, z, -.05), (2 * TW + .24, .16, .2), "quader", DD, .02)
        t.klotz(P(TW, TH - .1, -.12), (2 * TW + .5, .3, .3), "quader", DD, .03)
        if k != 2:
            t.drehen([(0, .0), (.95, 0), (1.0, .02), (1.0, .06), (.93, .08), (0, .08)], P(TW, 8.6, .02), "schiefertafel", 40, (DD.to_4x4() @ RX(90)).to_3x3())
            for q in range(12):
                am = math.pi * q / 6
                t.klotz(P(TW + .80 * math.sin(am), 8.6 + .80 * math.cos(am), -.075), (.05, .02, .16), "gold", DD @ Matrix.Rotation(am, 3, 'Y'), .003)
            for am, ll, br in ((math.radians(305), .5, .06), (math.radians(60), .72, .045)):
                t.klotz(P(TW + math.sin(am) * ll * .42, 8.6 + math.cos(am) * ll * .42, -.10), (br, .015, ll), "gold", DD @ Matrix.Rotation(am, 3, 'Y'), .003)
        if k == 0:
            bogen(w, TW, 1.9, F, 3.6, None)
            for s in (-1, 1):  # Türflügel, einer offen
                A = Matrix.Translation(P(TW + s * .93, F, .30)) @ DD.to_4x4() @ RZ(-s * (0 if s > 0 else -82))
                for q in range(5):
                    hh = 3.25 if q > 0 else 2.6
                    hh = [2.45, 2.8, 3.0, 3.15, 3.22][q]
                    t.klotz(A @ V((-s * (.09 + q * .185), 0, hh / 2)), (.18, .07, hh), "eiche_dunkel", A.to_3x3(), .006)
                for z in (.5, 1.9):
                    t.klotz(A @ V((-s * .4, -.045, z)), (.75, .015, .06), "gusseisen", A.to_3x3(), .003)
    for sx, sy in ((-1, -1), (1, -1), (-1, 1), (1, 1)):  # Eckquader
        for q in range(26):
            a = q % 2
            t.klotz((sx * (TW - .20 + (.0 if a else .10)), TW + sy * (TW - .20 + (.10 if a else 0)), .1 + q * .57), (.62 if a else .42, .42 if a else .62, .53), "quader", None, .02)
    # Helm
    e = TW + .35
    spitze = V((0, TW, TH + 8.5))
    ec = [V((-e, TW - e, TH)), V((e, TW - e, TH)), V((e, TW + e, TH)), V((-e, TW + e, TH))]
    for k in range(4):
        a, b = ec[k], ec[(k + 1) % 4]
        LL = (spitze - (a + b) / 2).length
        t.flaeche([a, b, spitze], "schiefer", [(0, 0), ((b - a).length, 0), ((b - a).length / 2, LL)])
        t.balken(a, spitze, .10, .06, "kupfer")
    t.flaeche(ec[::-1], "fachwerkholz")
    t.drehen([(.10, 0), (.10, .25), (.22, .38), (.22, .55), (.05, .75), (.03, 1.1)], spitze - V((0, 0, .25)), "gold", 16)
    t.klotz(spitze + V((0, 0, 1.35)), (.06, .06, 1.2), "gold", None, .008); t.klotz(spitze + V((0, 0, 1.55)), (.62, .06, .06), "gold", None, .008)
    # Schiff
    fx = [3.0, 6.4, 9.8, 13.2]
    LS = L - L0
    for a, b, s in (((W, L0), (W, L), 1), ((-W, L), (-W, L0), -1)):
        mm = fx if s > 0 else [LS - f for f in fx]
        w = t.wand(a, b, -1.4, zt, .6, [(m - .6, m + .6, F + 1.7, F + 5.0) for m in mm], "feldstein", "putz_kalk", "quader")
        for m in mm:
            bogen(w, m, 1.2, F + 1.7, F + 5.0)
        for q in range(5):  # Strebepfeiler
            y = L0 + .5 + q * (LS - 1.0) / 4
            t.klotz((s * (W + .42), y, 1.7), (.84, .8, 5.4), "quader", None, .03)
            t.flaeche([(s * (W + .88), y - .43, 4.40), (s * (W + .88), y + .43, 4.40), (s * W, y + .43, 5.3), (s * W, y - .43, 5.3)][::s], "schiefer")
            for d in (-.4, .4):
                q3 = [(s * (W + .84), y + d, 4.4), (s * W, y + d, 5.2), (s * W, y + d, 4.4)]
                t.flaeche(q3, "quader"); t.flaeche(q3[::-1], "quader")
    t.wand((W, L), (-W, L), -1.4, zt, .6, (), "feldstein", "putz_kalk", "quader")
    t.wand((-W, L0), (-TW + .3, L0), -1.4, zt, .6, (), "feldstein", "putz_kalk", "quader"); t.wand((TW - .3, L0), (W, L0), -1.4, zt, .6, (), "feldstein", "putz_kalk", "quader")
    hoch = 6.0
    for s in (-1, 1):  # Dach, First entlang y
        u, o = V((s * (W + .5), 0, zt - .5 * hoch / W)), V((0, 0, zt + hoch))
        nn = V((s * hoch / W, 0, 1)).normalized()
        LL = (o - u).length
        for d, m, f in ((.16, "schiefer", 1), (0, "fachwerkholz", -1)):
            q = [u + nn * d + V((0, L0 - .1, 0)), u + nn * d + V((0, L + .4, 0)), o + nn * d + V((0, L + .4, 0)), o + nn * d + V((0, L0 - .1, 0))]
            uv = [(0, 0), (LS + .5, 0), (LS + .5, LL), (0, LL)]
            t.flaeche(q if s * f > 0 else q[::-1], m, uv if s * f > 0 else uv[::-1])
        for y in (L0 - .1, L + .4):
            t.balken(u + nn * .08 + V((0, y, 0)), o + nn * .08 + V((0, y, 0)), .05, .22, "fachwerkholz")
        t.zug([u + V((s * .07, L0, .02)), u + V((s * .07, L + .3, 0))], .07, "kupfer", 10)
    for y, s in ((L0, 1), (L, -1)):
        q = [(-W, y, zt), (W, y, zt), (0, y, zt + hoch)]
        t.flaeche(q if s > 0 else [q[1], q[0], q[2]], "feldstein")
        y2 = y + s * .6
        i.flaeche([(W, y2, zt), (-W, y2, zt), (0, y2, zt + hoch)] if s > 0 else [(-W, y2, zt), (W, y2, zt), (0, y2, zt + hoch)], "putz_kalk")
    t.balken((0, L0 - .1, zt + hoch + .22), (0, L + .4, zt + hoch + .22), .22, .08, "kupfer")
    t.stufen(0, 2.8, F, "quader")
    for s in (-1, 1):
        t.laterne((s * 1.65, 0, 2.9), (0, -1, 0), 1.3)
    # --- Innenraum
    i.flaeche([(-W + .6, L0 + .6, F), (W - .6, L0 + .6, F), (W - .6, L - .6, F), (-W + .6, L - .6, F)], "steinboden")
    i.flaeche([(-TW + .6, .6, F), (TW - .6, .6, F), (TW - .6, L0 + .6, F), (-TW + .6, L0 + .6, F)], "steinboden")
    i.flaeche([(-TW + .6, 4.6, 5.2), (TW - .6, 4.6, 5.2), (TW - .6, .6, 5.2), (-TW + .6, .6, 5.2)], "eiche_dunkel")
    for y in (7.4, 10.8, 14.2, 17.6):  # offener Dachstuhl
        i.balken((-W + .5, y, zt - .05), (W - .5, y, zt - .05), .22, .28, "eiche_dunkel")
        i.balken((0, y, zt), (0, y, zt + hoch - .2), .2, .2, "eiche_dunkel")
        for s in (-1, 1):
            i.balken((s * (W - .3), y, zt + .15), (0, y, zt + hoch - .25), .18, .22, "eiche_dunkel")
            i.balken((s * 2.6, y, zt + .05), (0, y, zt + 2.4), .16, .16, "eiche_dunkel")
    for q in range(8):  # Bänke
        y = L0 + 2.3 + q * 1.15
        for s in (-1, 1):
            x = s * 2.35
            i.klotz((x, y, F + .44), (2.7, .36, .05), "eiche", None, .01)
            i.klotz((x, y - .24, F + .72), (2.7, .04, .42), "eiche", RX(9).to_3x3(), .01)
            i.klotz((x, y - .30, F + .93), (2.7, .14, .03), "eiche", None, .008)
            for e_ in (-1.35, 1.35):
                i.platte([(-.34, 0), (.24, 0), (.22, .46), (-.16, .5), (-.24, .98), (-.40, .98)], .05, "eiche_dunkel", T(x + e_ - .025, y, F) @ RZ(90) @ RX(90) @ RZ(0), .008)
    i.klotz((0, 12.5, F + .008), (1.2, 14, .012), "polster_rot", None, .003)
    i.klotz((0, L - 2.6, F + .08), (2 * W - 1.2, 4.0, .16), "steinboden", None, .02)
    i.klotz((0, L - 2.2, F + .66), (2.2, .9, 1.0), "quader", None, .02); i.klotz((0, L - 2.2, F + 1.2), (2.5, 1.1, .09), "marmor", None, .02)
    i.klotz((0, L - 2.2, F + 1.25), (1.1, 1.14, .012), "tuch_weiss", None, .003)
    i.klotz((0, L - .75, F + 3.4), (.16, .12, 2.6), "eiche_dunkel", None, .015); i.klotz((0, L - .75, F + 3.9), (1.5, .12, .16), "eiche_dunkel", None, .015)
    for s in (-1, 1):
        ding("brass_candleholders", s * .8, L - 2.2, F + 1.25, 0, 1.0)
        i.drehen([(.14, 0), (.16, .02), (.04, .08), (.03, 1.0), (.09, 1.05), (.09, 1.08)], (s * 1.9, L - 2.6, F + .16), "messing", 16)
        i.drehen([(.035, 0), (.035, .42), (0, .43)], (s * 1.9, L - 2.6, F + 1.24), "wachs", 12)
        for y in (9.0, 13.0, 17.0):
            i.zug([(s * 2.35, y, zt), (s * 2.35, y, F + 3.1)], .008, "gusseisen", 6)
            i.drehen([(.10, 0), (.14, .1), (.14, .3), (.10, .4)], (s * 2.35, y, F + 2.7), "leucht_warm", 28)
            D["lampen"].append([s * 2.35, y, F + 2.8, 6.0, .8, .8])
    i.klotz((2.9, L - 3.6, F + .75), (.6, .5, 1.2), "eiche", None, .01); i.klotz((2.9, L - 3.7, F + 1.4), (.72, .55, .04), "eiche_dunkel", RX(18).to_3x3(), .008)
    i.drehen([(.36, 0), (.38, .06), (.16, .2), (.14, .7), (.42, .92), (.45, 1.02), (.38, 1.02), (.30, .9), (0, .88)], (-3.0, L0 + 1.6, F), "quader", 24)
    D["lampen"].append([0, L - 2.0, F + 4.0, 6.5, 1.2, .7])
    D["raeume"].append([-W + .6, L0 + .6, F, W - .6, L - .6, zt + hoch * .55, .38])
    D["leute"] = [[["f_alt", "sf_alt"], "sitzen", 1.6, L0 + 5.80, F, 180]]


def brunnen():
    """Dorfbrunnen: achteckiges Steinbecken mit Säule und vier Wasserspeiern."""
    t = Bau("brunnen")
    R = 2.1
    p = lambda r, k: (r * math.cos(math.pi * (k + .5) / 4), r * math.sin(math.pi * (k + .5) / 4))
    for a, b, h in ((2.9, 2.9, .14), (2.55, 2.55, .28)):
        t.platte([p(a, k) for k in range(8)], h, "quader", T(0, 0, 0), .02)
    for k in range(8):
        a, b = V((*p(R, k), 0)), V((*p(R, k + 1), 0))
        m, d = (a + b) / 2, (b - a).normalized()
        n = V((d.y, -d.x, 0))
        D = Matrix((d, -n, V((0, 0, 1)))).transposed()
        t.klotz(m + V((0, 0, .66)), ((b - a).length + .05, .24, .80), "quader", D, .02)
        t.klotz(m + V((0, 0, 1.09)), ((b - a).length + .17, .40, .12), "marmor", D, .03)
        t.klotz(m + n * .13 + V((0, 0, .66)), ((b - a).length * .62, .05, .46), "marmor", D, .02)
        t.klotz(a + V((0, 0, .66)), (.32, .32, .84), "marmor", RZ(22.5 + 45 * k).to_3x3(), .03)
    t.flaeche([(*p(R, k), .93) for k in range(8)], "wasser_ruhig")
    t.flaeche([(*p(R, k), .32) for k in range(8)], "fliesen_hell")
    t.drehen([(.55, .3), (.55, .5), (.36, .62), (.30, 1.5), (.36, 1.62), (.46, 1.70), (.46, 1.80), (.24, 1.92), (.17, 2.6), (.21, 2.7), (.30, 2.76), (.30, 2.84), (.12, 2.95), (.16, 3.05), (.19, 3.2), (.12, 3.36), (0, 3.42)], (0, 0, 0), "quader", 28)
    for k in range(4):
        d = V((math.cos(math.pi * k / 2), math.sin(math.pi * k / 2), 0))
        t.zug([d * .28 + V((0, 0, 1.40)), d * .50 + V((0, 0, 1.46)), d * .62 + V((0, 0, 1.42))], [.035, .028, .026], "kupfer", 10)
        t.zug([d * (.62 + .36 * q) + V((0, 0, 1.42 - .48 * q * q)) for q in [j / 10 for j in range(11)]], [.013 + .006 * j / 10 for j in range(11)], "glas", 8)
        for r in (.12, .24, .4):
            t.drehen([(r, .0), (r + .02, .012), (r + .05, 0)], d * .98 + V((0, 0, .932)), "glas", 24, None, False)
    q = random
    q.seed(2)
    for k in range(8):  # Blumen auf dem Rand
        if k % 2:
            continue
        a, b = V((*p(R, k), 1.15)), V((*p(R, k + 1), 1.15))
        t.blumenkasten((a + b) / 2, Matrix(((b - a).normalized(), V(((a + b).x, (a + b).y, 0)).normalized() * -1, V((0, 0, 1)))).transposed(), .9, ("bluete_rot", "bluete_weiss")[k // 2 % 2])


def kleinkram():
    """Gartenbank, Zäune, Mauer, Pfosten, Gräber, Beete für Dorf und Aussichtspunkt."""
    random.seed(12)
    t = Bau("zaun")  # Lattenzaun 2 m, Mitte im Ursprung
    for x in (-1.0,):
        t.klotz((x, .03, .5), (.09, .09, 1.15), "scheunenholz", None, .01)
    for z in (.28, .78):
        t.klotz((0, .02, z), (2.0, .035, .08), "scheunenholz", None, .005)
    for k in range(14):
        x, h = -.93 + k * .143, .92 + .012 * math.sin(k * 2.1)
        t.platte([(-.035, 0), (.035, 0), (.035, h - .05), (0, h), (-.035, h - .05)], .02, "farbe_weiss", T(x, 0, .08) @ RX(90), .003)
    t = Bau("weidezaun")  # 3 m
    t.rohr((-1.5, 0, -.3), (-1.5, 0, 1.25), .065, .06, "scheunenholz", 10)
    for z in (.45, .80, 1.12):
        t.zug([(-1.55, -.075, z + .01), (0, -.075, z - .012), (1.55, -.075, z + .008)], .048, "scheunenholz", 9)
    t = Bau("mauer")  # Trockenmauer 2 m
    for lage in range(5):
        x = -1.0
        while x < .98:
            b = min(random.uniform(.18, .42), 1.0 - x)
            h = .15
            t.klotz((x + b / 2, random.uniform(-.012, .012), .05 + lage * .155), (b - .008, .40 + random.uniform(-.03, .03), h), "trockenmauer", RZ(random.uniform(-2, 2)).to_3x3() @ RY(random.uniform(-1.5, 1.5)).to_3x3(), .03)
            x += b
    t.klotz((0, 0, .08), (1.98, .30, .56), "erdreich", None, .01)
    x = -1.0
    while x < .98:
        b = min(random.uniform(.35, .55), 1.0 - x)
        t.klotz((x + b / 2, 0, .82), (b - .01, .48, .09), "trockenmauer", RZ(random.uniform(-1.5, 1.5)).to_3x3(), .03)
        x += b
    t = Bau("bank")
    for x in (-.72, .72):
        t.zug([(x, .24, 0), (x, .20, .42), (x, .30, .86)], .022, "gusseisen", 8); t.zug([(x, -.24, 0), (x, -.22, .40), (x, .22, .42)], .022, "gusseisen", 8)
        t.zug(bezier([(x, .26, .62), (x, .0, .66), (x, -.22, .62), (x, -.24, .42)], 5), .018, "gusseisen", 8)
    for k in range(4):
        t.klotz((0, -.19 + k * .115, .44), (1.7, .10, .035), "holz_braun", None, .008)
    for k in range(3):
        t.klotz((0, .235 + k * .028, .56 + k * .12), (1.7, .03, .095), "holz_braun", RX(-13).to_3x3(), .008)
    t = Bau("beet")  # Hochbeet mit Salat 2 x 1 m
    for y in (-.5, .5):
        for z in (.09, .27):
            t.klotz((0, y, z), (2.0, .04, .17), "scheunenholz", None, .006)
    for x in (-1.0, 1.0):
        for z in (.09, .27):
            t.klotz((x, 0, z), (.04, 1.0, .17), "scheunenholz", None, .006)
    t.klotz((0, 0, .15), (1.94, .94, .30), "erdreich", None, .02)
    for k in range(5):
        for j in range(3):
            c = V((-.78 + k * .39, -.30 + j * .30, .33))
            m = "salatblatt" if (k + j) % 3 else "kohlblatt"
            for _ in range(30):
                a, e = random.uniform(0, 6.28), random.uniform(.1, 1.0)
                r = V((math.cos(a) * e, math.sin(a) * e, 1.15 - e)).normalized()
                p = c + r * .055
                s = r.cross(V((0, 0, 1))).normalized() * .05
                t.netz([[p - s * .5, p + s * .5], [p + r * .06 - s, p + r * .06 + s], [p + r * .11 + V((0, 0, -.01)) - s * .6, p + r * .11 + V((0, 0, -.01)) + s * .6]], m)
    for nr, (b, h) in enumerate(((.62, .95), (.50, .80), (.70, 1.15))):  # Grabsteine mit Einfassung und Blumen
        t = Bau("grab_%d" % nr)
        k = 10
        o = [(-b / 2, 0), (b / 2, 0)] + ([(b / 2 * math.cos(math.pi * q / k), h - b / 2 + b / 2 * math.sin(math.pi * q / k)) for q in range(k + 1)] if nr != 1 else [(b / 2, h - .1), (0, h), (-b / 2, h - .1)])
        t.platte(o, .14, ("granit", "marmor", "quader")[nr], T(0, .07, 0) @ RX(90), .012)
        t.klotz((0, 0, .05), (b + .2, .32, .14), "granit", None, .015)
        t.bild((0, -.0725, h * .55), b * .72, b * .45, "bild_grab_%d" % nr)
        for x in (-b / 2 - .06, b / 2 + .06):
            t.klotz((x, -.95, .05), (.08, 1.6, .16), "granit", None, .012)
        t.klotz((0, -1.75, .05), (b + .2, .08, .16), "granit", None, .012)
        t.klotz((0, -.95, .03), (b + .06, 1.56, .12), "blumenerde", None, .01)
        for _ in range(90):
            t.blatt(V((random.uniform(-b / 2, b / 2), random.uniform(-1.6, -.3), random.uniform(.10, .20))), .04, "laub")
        for _ in range(46):
            t.bluete(V((random.uniform(-b / 2, b / 2), random.uniform(-1.6, -.3), random.uniform(.17, .25))), .026, ("bluete_rot", "bluete_weiss", "bluete_rosa")[nr])
    t = Bau("brunnentrog")  # Holzscheit-Pflanztrog mit Blumen
    t.huelle([[V((x, y * 1.0, z)) for y, z in ((-.26, .05), (.26, .05), (.32, .5), (-.32, .5))] for x in (-.9, .9)], "scheunenholz")
    t.klotz((0, 0, .46), (1.7, .52, .06), "blumenerde", None, .01)
    for _ in range(220):
        t.blatt(V((random.uniform(-.85, .85), random.gauss(0, .16), random.uniform(.5, .74))), .05, "laub")
    for _ in range(120):
        t.bluete(V((random.uniform(-.85, .85), random.gauss(0, .17), random.uniform(.62, .80))), .032, random.choice(["bluete_rot", "bluete_gelb", "bluete_rosa", "bluete_weiss"]))
    t = Bau("maibaum")
    t.rohr((0, 0, -.5), (0, 0, 13.5), .16, .07, "farbe_weiss", 16)
    t.zug([(math.cos(a) * (.17 - .006 * a / 6.28 * .55), math.sin(a) * (.17 - .006 * a / 6.28 * .55), a / 6.28 * .55 + .2) for a in [q * .35 for q in range(int(23 * 6.28 / .35))]], .035, "farbe_blau", 6)
    for z, r in ((11.0, .85), (9.6, 1.1)):
        t.zug([(r * math.cos(q * math.pi / 16), r * math.sin(q * math.pi / 16), z) for q in range(32)], .09, "laub", 8, True, True)
        for q in range(420):
            a = random.uniform(0, 6.28)
            t.blatt(V((r * math.cos(a), r * math.sin(a), z)) + V((random.gauss(0, .08), random.gauss(0, .08), random.gauss(0, .08))), .075, "laub")
        for k in range(4):
            a = k * math.pi / 2
            t.zug([(r * math.cos(a), r * math.sin(a), z), (0, 0, z + .9)], .012, "farbe_rot", 6)
            t.zug([(r * math.cos(a + .4), r * math.sin(a + .4), z), (r * 1.05 * math.cos(a + .5), r * 1.05 * math.sin(a + .5), z - .9)], .022, ("farbe_rot", "farbe_weiss")[k % 2], 5, flach=.2)
    for k in range(4):
        z = 4.0 + k * 1.2
        t.klotz((0, 0, z), (1.9, .05, .06), "farbe_weiss", None, .008)
        for s in (-1, 1):
            t.klotz((s * .75, -.03, z + .28), (.5, .03, .5), "eiche_dunkel", None, .01)
            t.bild((s * .75, -.05, z + .28), .46, .46, "bild_zunft_%d" % ((k * 2 + (s > 0)) % 4))
            t.bild((s * .75, -.01, z + .28), .46, .46, "bild_zunft_%d" % ((k * 2 + (s > 0)) % 4), 180)
    t.drehen([(.9, 0), (.9, .3), (.7, .45), (0, .45)], (0, 0, -.05), "quader", 20)
    t.drehen([(0, 0), (.15, .1), (.12, .25), (0, .35)], (0, 0, 13.5), "gold", 14)


if __name__ == "__main__":
    leer()
    TEILE.clear()
    wohnhaus("haus_a", 10.5, 8.4, 2, "putz_creme", None, "farbe_gruen", "dachziegel", None, 0, 4, 1, "bluete_rot", 1, False, True, "r")
    wohnhaus("haus_b", 9.6, 8.0, 2, "putz_kalk", "feldstein", None, "dachziegel_alt", 4.6, 1, 4, 2, "bluete_weiss", 2, True)
    wohnhaus("haus_c", 12.0, 8.8, 2, "putz_ocker", None, "holz_braun", "dachziegel", 4.4, 0, 5, 2, "bluete_rosa", 3, True, True, None, "farbe_gruen")
    wohnhaus("haus_d", 8.6, 7.6, 1, "feldstein", None, "farbe_blau", "schiefer", 4.6, 0, 3, 1, "bluete_gelb", 4, True, True, "l", "farbe_blau")
    wohnhaus("haus_e", 11.0, 9.0, 2, "putz_rose", None, "farbe_weiss", "dachziegel_alt", 4.8, 0, 4, 1, "bluete_weiss", 5, True)
    wohnhaus("haus_f", 10.0, 8.6, 2, "putz_kalk", None, None, "dachziegel", 5.0, 2, 4, 1, "bluete_rot", 6, True, True, "r")
    wohnhaus("bauernhaus", 15.0, 10.0, 2, "putz_kalk", "feldstein", "farbe_gruen", "dachziegel_alt", 5.4, 1, 6, 2, "bluete_rot", 7, True)
    gasthof(); laden(); kirche(); brunnen(); kleinkram()
    schreiben(sys.argv[1])
