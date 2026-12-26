"""Güterzüge: Diesellok, Rangierlok, Kesselwagen, Containerwagen, Schüttgutwagen, Holzwagen, Schiebewandwagen."""
import numpy as np

from zuege import *  # noqa: F403


# ---- Diesellok ---------------------------------------------------------------------------------------------------------------
def diesel():
    """Sechsachsige dieselelektrische Güterzuglok mit zwei Endführerständen, 20,8 m."""
    F = Fahrzeug("diesel", "Diesellok CC 72 118", 20.8, art="diesel", vmax=120, masse=126, kraft=400, leistung=2400)
    s = Schnitt([(0, 3.90), (.80, 3.86, 2.5), (1.42, 3.30, .22), (1.42, 1.34, 0), (1.40, 1.22, .04), (0, 1.22)])
    end = dict(r=.16, dom=.05, cz=2.02, neig=[(1.2, .0), (2.0, .0), (2.12, .03), (3.2, .52), (3.9, .72)])
    K = Kasten(s, -9.6, 9.6, end, end)
    a, i, u, d = F.z("aussen"), F.z("innen"), F.z("unten"), F.z("dach")
    loch, reg, wins, tuer = [], [], [], []
    ym = K.k[1][1]
    vm = s.v_z(3.42)
    reg += [([[(-20, -vm), (20, -vm), (20, vm), (-20, vm)]], "lok_dach"), (K.band(1.1, 1.62), "lok_grau"), (K.band(1.62, 1.68), "fret_ocker")]
    front = [rounded([(x * .07, 2.22), (x * 1.20, 2.22), (x * 1.14, 3.12), (x * .07, 3.12)][::x], .07, 5) for x in (1, -1)]
    sl, sr = [], []
    for e in (1, -1):
        for sd in (1, -1):
            reg.append(([K.seite_poly([(e * 6.55, 1.68), (e * ym, 1.68), (e * ym, 3.45), (e * 7.25, 3.45)], sd)], "fret_ocker"))
            w = K.seite_poly([(e * 8.02, 2.24), (e * 8.78, 2.24), (e * 8.62, 3.02), (e * 8.02, 3.02)], sd, .06)
            loch.append(w)
            wins.append((K.S, w, True))
            t = K.seite(e * 7.42 - .34, 1.42, e * 7.42 + .34, 3.24, .05, sd)
            loch.append(t)
            tuer.append((e, sd, t))
        ls = [K.auf_stirn(e, f) for f in front]
        sl.append(ls)
        wins += [(K.stirn(e), l, e < 0) for l in ls]
        sr.append([([K.auf_stirn(e, dense([(-1.6, 3.42), (1.6, 3.42), (1.6, 3.95), (-1.6, 3.95)], .1))], "lok_dach"),
                   ([K.auf_stirn(e, dense([(-1.3, 2.14), (1.3, 2.14), (1.22, 3.20), (-1.22, 3.20)], .1))], "zug_maske"),
                   (K.stirn_flaeche(e, [(-1.6, 1.1), (1.6, 1.1), (1.6, 1.62), (-1.6, 1.62)]), "lok_grau")])
    K.haut(a, "fret_gruen", loch, reg, stirn_loch=sl, stirn_reg=sr, stirn_mat="fret_ocker")
    for S, w, f in wins:
        scheibe(a, S, w, f, glas="glas_front", dick=.06)
    zf = 1.42
    for e, sd, t in tuer:
        a.rim(K.S, t, 0, -.06, "zug_gummi", flip=True)
        y = e * 7.42
        tuerblatt(F, K, f"tuer_{'v' if e > 0 else 'h'}{'r' if sd > 0 else 'l'}", y, sd, .68, 1.42, 3.24, "fret_ocker", [(K.band(1.62, 1.68), "fret_ocker"), (K.band(1.1, 1.62), "lok_grau")], (.18, 2.28, 3.0), .05, grad=80 * e * sd, text="Führerstand öffnen", spalt=.010)
        F.A["tueren"].append([y, sd, 1.42, .68, [f"tuer_{'v' if e > 0 else 'h'}{'r' if sd > 0 else 'l'}"]])
        for k in (-.43, .43):
            griff(a, (sd * 1.42, y + k, 1.46), (sd * 1.42, y + k, 2.7), (sd, 0, 0), ab=.06)
        trittstufen(u, sd * 1.48, y, (1.12, .80, .46), sd, .46, .22)
        F.A.setdefault("einstieg", []).append([sd * 1.95, y, sd * .75, y, zf])
    for sd in (1, -1):                                                  # Türenreihe des Maschinenraums, Gitter
        for k in range(9):
            y = -5.6 + k * 1.24
            if k in (1, 2, 6, 7):
                gitter(a, K.S, y - .5, 2.05, y + .5, 3.18, sd, True, 21, K, "fret_gruen")
            else:
                l = K.seite(y - .54, 1.78, y + .54, 3.22, .04, sd)
                a.skin(K.S, [y - .6, y + .6], sorted([sd * s.v_z(3.26), sd * s.v_z(1.74)]), "zug_dunkel", outline=[l], holes=[grow(l, -.008)], offset=.002, flip=True, near=0)
                for z in (2.0, 3.0):
                    a.rbox((sd * 1.43, y - .50, z), (.03, .05, .10), "fret_gruen", .008)
                a.rbox((sd * 1.435, y + .40, 2.5), (.03, .05, .18), "zug_griff", .01)
        schrift(a, K, "FRET", "BebasNeue", .78, "schrift_weiss", .62, 2.14, sd, .06)
        schrift(a, K, "CC 72 118", "BebasNeue", .20, "schrift_weiss", 5.9 * sd, 1.34, sd, .02)
        griff(a, (sd * 1.42, -5.9, 3.30), (sd * 1.42, 5.6, 3.30), (sd, 0, 0), ab=.045, r=.012) if False else None
    for e, n in ((1, "a"), (-1, "b")):
        fuehrerraum(F, K, e, e * 6.95, zf, e * 8.25, loch, sl[0 if e > 0 else 1], n, 2.3, .95, 3.50)
        for x in (-1.06, 1.06):
            for dz, m in ((0, "weiss"), (.17, "rot")):
                p = auf(K, e, x, 1.78 + dz, .003)
                lampe_rund(a, p, .078 if m == "weiss" else .058, e, "zug_licht" if m == "weiss" else "zug_licht_rot")
                F.scheinwerfer(p, e, m)
        p = auf(K, e, 0, 3.40, .0)
        a.add(Netz().rbox((0, -.10, 0), (.50, .30, .18), "lok_dach", .04, 3), at(*p, 0 if e > 0 else math.pi))
        for x in (-.11, .11):
            lampe_rund(a, p + (x, e * .055, 0), .07, e)
        F.scheinwerfer(p + (0, e * .06, 0), e, "weiss")
        for x in (-.62, .62):
            wischer(a, K.stirn(e), auf(K, e, x * 1.5, 2.17), auf(K, e, x, 2.62), .6)
        T = at(*(auf(K, e, 0, 1.84, 0) + (0, e * .02, 0)), 0 if e < 0 else math.pi)
        a.add(Netz().rbox((0, .012, 0), (.86, .04, .24), "fret_gruen", .012, 3), T)
        text(a, "72118", "BebasNeue", .19, "schrift_weiss", T @ at(0, -.011, -.068), .0, "c", .03)
        griff(a, auf(K, e, -.95, 2.08), auf(K, e, .95, 2.08), (0, e, 0), .013, .06)
        # Pufferbohle, Schneepflug, Rangierertritt
        u.rbox((0, e * 9.55, 1.06), (2.74, .12, .46), "lok_grau", .02)
        for x in (-.875, .875):
            puffer(u, x, e * 9.62 + e * .16, 1.05, e)
            zylinder(u, (x, e * 9.58, 1.05), (x, e * 9.80, 1.05), .17, "lok_grau", 24)
        haken(u, e * 9.61, 1.03, e)
        for sg in (-1, 1):
            P = [(0, .80), (1.36, .80), (1.36, .28), (1.05, .14), (0, .20)]
            extrude(u, [(sg * x, z) for x, z in P][::sg], -.015, .015, "zug_warngelb" if False else "lok_grau", at(0, e * 9.66, 0, -sg * e * .22, -e * .12), .006)
            for k in range(4):
                extrude(u, [(sg * (.12 + k * .32), .30), (sg * (.24 + k * .32), .30), (sg * (.38 + k * .32), .52), (sg * (.26 + k * .32), .52)][::sg], -.019 if e > 0 else -.019, .019, "zug_warngelb", at(0, e * 9.66, 0, -sg * e * .22, -e * .12), .0)
    # Rahmen, Tank, Batteriekästen
    F.wand(-1.42, -9.5, 1.2, -1.34, 9.5, zf), F.wand(1.34, -9.5, 1.2, 1.42, 9.5, zf)
    F.wand(-1.42, -6.95, 1.2, 1.42, 6.95, 3.9)
    u.rbox((0, 0, 1.14), (2.6, 18.6, .20), "zug_unterflur", .02)
    u.revolve([(1e-4, -2.6), (.56, -2.6), (.60, -2.55), (.60, 2.55), (.56, 2.6), (1e-4, 2.6)], "zug_unterflur", 40, "y", (0, 0, .72))
    for sg in (-1, 1):
        u.rbox((sg * .85, 0, .72), (.95, 5.1, .62), "zug_unterflur", .16, 4)
        for y in (-1.7, 0, 1.7):
            u.rbox((sg * .86, y, .72), (.97, .07, .64), "zug_dg_hell", .16, 4)
        zylinder(u, (sg * 1.32, 2.0, .92), (sg * 1.40, 2.0, .92), .09, "zug_hahn_rot", 20, .01)
        zylinder(u, (sg * 1.325, -2.05, .78), (sg * 1.345, -2.05, .78), .07, "taste_weiss", 20, .004)
        behaelter(u, -2.0, 1.9, sg * 1.15, 1.10, .12) if False else None
    rad = radsatz(.53, 0).mesh("rad")
    g = Netz()
    g.add(drehgestell(2.1, .53, True, .56, False), at(0, 1.05, 0))
    g.add(drehgestell(2.1, .53, True, .56, False), at(0, -1.05, 0))
    g = g.mesh("dg")
    for y in (6.0, -6.0):
        F.gestell(y, g, (-2.1, 0, 2.1), .53, rad)
    # Dach: Lüfter, Auspuff, Kühler
    for y in (-4.6, -3.0, 3.6):
        d.revolve([(.62, 3.80), (.62, 3.96), (.58, 3.99), None, (.56, 3.99), (.56, 3.90)], "lok_dach", 40, "z", (0, y, 0))
        d.revolve([(1e-4, 3.90), (.56, 3.90)], "zug_dunkel", 40, "z", (0, y, 0))
        d.revolve([(.12, 3.90), (.12, 3.955), (1e-4, 3.96)], "zug_dg_hell", 20, "z", (0, y, 0))
        for k in range(9):
            d.add(Netz().rbox((.33, 0, 0), (.44, .13, .012), "zug_dg_hell", .004, 1), at(0, y, 3.925, TAU * k / 9, .45))
        for k in range(8):
            d.rbox((0, y - .49 + k * .14, 3.985), (2 * math.sqrt(max(.01, .56 ** 2 - (-.49 + k * .14) ** 2)), .014, .02), "zug_gitter", .003, 1)
    for x in (-.28, .28):
        d.rbox((x, .4, 3.98), (.26, 1.1, .22), "zug_blank", .05, 3)
        d.rbox((x, .4, 4.092), (.17, .98, .012), "zug_dunkel", .003)
        F.A.setdefault("rauch", []).append([x, .4, 4.12, "diesel"])
    for x in (-.62, .62):
        d.rbox((x, -1.0, 3.90), (.32, 10.0, .025), "zug_gitter", .005)
    for e in (1, -1):
        for x in (-.2, .1):
            d.revolve([(.02, 0), (.022, .22), (.05, .32), None, (.044, .32), (.018, .2)], "zug_dg_hell", 18, "y", (x, e * 7.6, 3.98))
            d.rbox((x, e * 7.65, 3.92), (.05, .05, .10), "lok_dach", .01)
    F.A["pfeife"] = [0, 7.9, 3.98]
    return F


# ---- Rangierlok ----------------------------------------------------------------------------------------------------------------
def rangierlok():
    """Zweiachsige Werklok mit Mittelführerhaus, 10,4 m."""
    F = Fahrzeug("rangier", "Rangierlok Y 7411", 10.4, art="diesel", vmax=60, masse=34, kraft=110, leistung=360)
    a, i, u, d = F.z("aussen"), F.z("innen"), F.z("unten"), F.z("dach")
    zr = 1.42
    a.rbox((0, 0, 1.22), (2.84, 9.0, .36), "werk_blau", .02)
    a.rbox((0, 0, 1.415), (2.86, 9.02, .025), "zug_riffel", .004)
    F.wand(-1.42, -4.5, 1.0, 1.42, 4.5, zr)
    # Vorbauten
    for e, l in ((1, 2.7), (-1, 2.1)):
        y0, y1 = e * 1.05, e * (1.05 + l)
        P = rounded([(-.84, zr), (.84, zr), (.84, 2.36), (.62, 2.58), (-.62, 2.58), (-.84, 2.36)], .08, 4)
        a.loft([[(x, y0, z) for x, z in P], [(x, y1 - e * .06, z) for x, z in P], [(x * .97, y1, zr + (z - zr) * .985) for x, z in P]], "werk_gelb", False, True)
        F.wand(-.84, y0, zr, .84, y1, 2.58)
        n = round(l / .62)
        for sg in (-1, 1):
            for k in range(n):
                yy = y0 + e * l * (k + .5) / n
                a.rbox((sg * .846, yy, 1.90), (.016, l / n - .05, .86), "werk_gelb", .006)
                a.rbox((sg * .862, yy + .2, 1.90), (.02, .03, .13), "zug_griff", .008)
                for q in range(7):
                    a.rbox((sg * .858, yy, 2.02 + q * .035), (.012, l / n - .22, .012), "zug_dunkel", .002, 1)
            griff(a, (sg * .84, y0 + e * .12, 2.42), (sg * .84, y1 - e * .15, 2.42), (sg, 0, 0), .013, .07)
        for k in range(9):                                              # Kühlergrill
            a.rbox((0, y1 + e * .012, 1.62 + k * .085), (1.05, .03, .04), "zug_gitter", .006)
        a.rbox((0, y1 + e * .002, 1.96), (1.12, .02, .78), "zug_dunkel", .01)
        for x in (-.66, .66):
            p = np.array([x, y1 + e * .01, 2.16])
            lampe_rund(a, p, .085, e)
            F.scheinwerfer(p, e, "weiss")
            p = np.array([x, y1 + e * .01, 1.92])
            lampe_rund(a, p, .05, e, "zug_licht_rot")
            F.scheinwerfer(p, e, "rot")
        # Pufferbohle mit Warnstreifen, Geländer, Tritte
        yb = e * 4.5
        a.rbox((0, yb + e * .03, 1.10), (2.84, .08, .60), "zug_warngelb", .01)
        for k in range(-5, 6):
            extrude(a, [(k * .28 - .07, .81), (k * .28 + .07, .81), (k * .28 + .07 + .16, 1.39), (k * .28 - .07 + .16, 1.39)], -.045 if e > 0 else -.045, .045, "zug_schwarz", at(0, yb + e * .03, 0), .0) if abs(k * .28 + .08) < 1.2 else None
        for x in (-.875, .875):
            puffer(u, x, yb + e * .08, 1.05, e)
        haken(u, yb + e * .07, 1.03, e)
        for sg in (-1, 1):
            a.tube([(sg * 1.36, yb, zr), (sg * 1.36, yb, 2.40), (sg * .55, yb, 2.40), (sg * .55, yb, zr)], .018, "zug_gelbgriff", 10)
            a.tube([(sg * 1.36, yb, 1.95), (sg * .55, yb, 1.95)], .014, "zug_gelbgriff", 8)
            a.tube([(sg * 1.38, yb - e * .75, 1.1), (sg * 1.38, yb - e * .75, 2.30), (sg * 1.38, yb - e * .12, 2.30)], .018, "zug_gelbgriff", 10)
            trittstufen(u, sg * 1.42, yb - e * .42, (1.05, .74, .42), sg, .52, .30)
    text(a, "Y 7411", "BebasNeue", .24, "schrift_weiss", at(1.424, -2.6, 1.13, HALF), .0, "c", .02)
    text(a, "Y 7411", "BebasNeue", .24, "schrift_weiss", at(-1.424, 2.6, 1.13, -HALF), .0, "c", .02)
    text(a, "GARE CENTRALE", "BebasNeue", .20, "schrift_weiss", at(1.424, 2.0, 1.14, HALF), .0, "c", .03)
    text(a, "GARE CENTRALE", "BebasNeue", .20, "schrift_weiss", at(-1.424, -2.0, 1.14, -HALF), .0, "c", .03)
    # Führerhaus
    zf = 1.62
    s = Schnitt([(0, 3.86), (.90, 3.80, 1.5), (1.30, 3.52, .16), (1.34, 1.44, 0), (0, 1.44)])
    K = Kasten(s, -1.06, 1.06, dict(r=.002), dict(r=.002))
    loch, wins = [], []
    vm = s.v_z(3.50)
    for sd in (1, -1):
        w = K.seite(.06, 2.42, .90, 3.30, .06, sd)
        t = K.seite(-.86, 1.60, -.14, 3.38, .06, sd)
        loch += [w, t]
        scheibe(a, K.S, w, True, dick=.05, glas="glas_klar")
        n = f"tuer_{'r' if sd > 0 else 'l'}"
        a.rim(K.S, t, 0, -.05, "zug_gummi", flip=True)
        tuerblatt(F, K, n, -.50, sd, .72, 1.60, 3.38, "werk_gelb", [], (.22, 2.42, 3.2), .06, grad=-80 * sd, text="Führerhaus öffnen", glas="glas_klar", spalt=.010)
        F.A["tueren"].append([-.50, sd, 1.60, .72, [n]])
        F.A.setdefault("einstieg", []).append([sd * 1.95, -.5, sd * .60, -.45, zf])
        griff(a, (sd * 1.33, .02 - .95, 1.6), (sd * 1.32, .02 - .95, 2.9), (sd, 0, 0), ab=.06)
        trittstufen(u, sd * 1.44, -.5, (1.18, .84, .48), sd, .50, .26)
        F.wand(sd * 1.26, -.14, zf, sd * 1.36, 1.06, 3.5)
        F.wand(sd * 1.26, -1.06, 3.4, sd * 1.36, 0, 3.6)
    a.skin(K.S, np.linspace(-1.06, 1.06, 4), s.grid(), "werk_gelb", holes=loch, regions=[([[(-5, -vm), (5, -vm), (5, vm), (-5, vm)]], "lok_dach")], flip=True, near=.012)
    innenhaut(i, K, "zug_innen", .05, zf - .1, -1.06, 1.06, loch)
    for e in (1, -1):
        rg = ring(K, e * 1.06)
        f = [rounded([(x * .06, 2.72), (x * 1.12, 2.72), (x * 1.10, 3.38), (x * .06, 3.42)][::x], .06) for x in (1, -1)]
        for sg, m in ((e, "werk_gelb"), (-e, "zug_innen")):
            yy = e * 1.06 + (0 if sg == e else -e * .05)
            a.flat([(p[0], yy, p[2]) for p in rg], m, holes=[[(x, yy, z) for x, z in h] for h in f], n=(0, sg, 0))
        for h in f:
            a.flat([(x, e * 1.045, z) for x, z in h], "glas_klar", n=(0, e, 0))
            a.tube([(x, e * 1.06, z) for x, z in h + h[:1]], .016, "zug_gummi", 6, cap=False)
        F.wand(-1.34, e * 1.0, zf, 1.34, e * 1.08, 3.8)
        wischer(a, None, (-.55, e * 1.07, 2.70), (-.5, e * 1.07, 3.05), .5)
    i.rbox((0, 0, zf - .03), (2.56, 2.08, .06), "zug_boden_kabine", .005)
    F.wand(-1.3, -1.0, zf - .2, 1.3, 1.0, zf)
    pult(F, .62, zf, 1.9, 1, .40, "a", .80)
    F.wand(-1.0, .60, zf, 1.0, 1.0, zf + 1.0)
    i.rbox((0, 0, 3.74), (.7, .12, .03), "zug_lichtband", .008)
    F.lampe(0, 0, 3.4, .6, 2.8)
    # Dach: Auspuff, Horn, Warnleuchte
    d.tube([(.62, 1.35, 2.5), (.62, 1.35, 3.95), (.62, 1.42, 4.05)], [.06, .06, .065], "zug_blank", 16)
    F.A["rauch"] = [[.62, 1.45, 4.08, "diesel"]]
    for x in (-.35, -.18):
        d.revolve([(.02, 0), (.022, .22), (.05, .32), None, (.044, .32), (.018, .2)], "zug_dg_hell", 18, "y", (x, .3, 3.95))
        d.rbox((x, .34, 3.89), (.05, .05, .10), "lok_dach", .01)
    d.revolve([(.07, 3.84), (.07, 3.88), None, (.055, 3.88), (.055, 3.98), (.03, 4.02), (1e-4, 4.025)], "zug_gelbgriff", 20, "z", (.3, 0, 0))
    F.A["pfeife"] = [-.3, .6, 3.95]
    # Fahrwerk: zwei Achsen mit Blattfedern
    rad = radsatz(.525, 0).mesh("rad")
    for y in (2.25, -2.25):
        g = Netz()
        for sg in (-1, 1):
            achslager(g, sg * .98, 0, .525, sg, "zug_dg")
            for k in range(7):
                g.rbox((sg * 1.0, 0, .88 - k * .022), (.09, 1.25 - k * .15, .018), "zug_feder", .004)
            for y2 in (-.28, .28):
                g.rbox((sg * .98, y2, .72), (.05, .09, .75), "zug_dg", .012)
            for y2 in (-.60, .60):
                zylinder(g, (sg * 1.0, y2, .86), (sg * 1.0, y2, 1.08), .025, "zug_dg_hell", 10)
            for k in (-1, 1):
                w = np.linspace(-.35, .35, 7)
                Q = [(k * .53 * math.cos(t), .525 + .53 * math.sin(t)) for t in w] + [(k * .59 * math.cos(t), .525 + .59 * math.sin(t)) for t in w[::-1]]
                wange(g, Q, sg * .715, sg * .795, "zug_bremse", .004)
                g.tube([(sg * .755, k * .60, .525), (sg * .755, k * .62, 1.05)], .02, "zug_dg", 8)
        F.gestell(y, g, (0,), .525, rad)
    for sg in (-1, 1):
        kasten_unten(u, -1.35, 1.35, .48, 1.02, sg * .55, sg * 1.36, "zug_unterflur", 3)
        behaelter(u, -.9, .9, sg * .35, .72, .17)
    return F


# ---- Güterwagen -------------------------------------------------------------------------------------------------------------------
def gestell_wagen(F, L, zb=1.20, seiten=True, mat="gueter_braun"):
    """Untergestell mit Langträgern, Puffern, Kupplung, Bremsanlage, zwei Y25-Drehgestellen."""
    u = F.z("unten")
    ye = L / 2 - .62
    for sg in (-1, 1):
        balken(u, (sg * 1.18 if seiten else sg * .45, -ye, zb - .15), (sg * 1.18 if seiten else sg * .45, ye, zb - .15), .11, .30, mat, form="U" if sg > 0 else "I", t=.016)
        balken(u, (sg * .32, -ye, zb - .19), (sg * .32, ye, zb - .19), .10, .36, mat, form="I", t=.018)
    n = max(3, round(L / 1.6))
    for y in np.linspace(-ye + .5, ye - .5, n):
        balken(u, (-1.2, y, zb - .14), (1.2, y, zb - .14), .09, .22, mat, form="I", t=.014)
    for e in (1, -1):
        u.rbox((0, e * (ye - .03), zb - .18), (2.68, .06, .46), mat, .01)
        for x in (-.875, .875):
            puffer(u, x, e * ye, 1.05, e)
        haken(u, e * ye, 1.03, e) if e > 0 else haken(u, e * ye, 1.03, e)
        for sg in (-1, 1):                                              # Rangierertritt, Griff, Seilhaken
            trittstufen(u, sg * 1.36, e * (ye - .35), (.72, .42), sg, .36, .26)
            u.tube([(sg * 1.30, e * (ye + .01), zb - .30), (sg * 1.30, e * (ye + .07), zb - .30), (sg * 1.30, e * (ye + .07), zb + .02), (sg * 1.30, e * (ye + .01), zb + .02)], .013, "zug_gelbgriff", 8)
            p = np.array([sg * 1.15, e * (ye + .012), zb - .08])
            u.rbox(p, (.14, .03, .10), "zug_licht_rot_aus", .008)
    behaelter(u, -1.2, .3, .72, .72, .19)
    zylinder(u, (-.72, .3, .72), (-.72, .85, .72), .17, "zug_unterflur", 24, .01)
    u.tube([(-.72, .85, .72), (-.3, 1.6, .70), (-.05, L / 2 - 4.2, .72)], .022, "zug_dg_hell", 8)
    u.tube([(.55, -ye + .1, .92), (.55, ye - .1, .92)], .018, "zug_dg_hell", 8)
    for sg in (-1, 1):                                                  # Lastwechselhebel, Anschriftentafel
        u.rbox((sg * 1.27, 1.6, .84), (.03, .62, .22), "schrift_weiss", .004)
        for k in range(3):
            u.rbox((sg * 1.288, 1.6, .91 - k * .06), (.004, .5 - k * .1, .022), "schrift_dunkel", .001, 1)
        u.tube([(sg * 1.27, -1.6, .85), (sg * 1.31, -1.6, .85), (sg * 1.31, -1.42, .95)], .016, "zug_hahn_rot", 8)
        zylinder(u, (sg * 1.24, -2.1, .82), (sg * 1.32, -2.1, .82), .025, "zug_dg_hell", 10)
        handrad(u, (sg * 1.33, -2.1, .82), .20, at(0, 0, 0, HALF), "zug_hahn_gelb")
    rad = radsatz(.46, 0).mesh("rad_g")
    g = y25().mesh("y25")
    yd = L / 2 - 2.65
    for e in (1, -1):
        F.gestell(e * yd, g, (-.9, .9), .46, rad)
    return ye


def handrad(b, p, r, T=None, mat="zug_hahn_rot"):
    from zuege_dampf import handrad as h
    h(b, p, r, T, mat)


def anschrift(b, x, y, z, txt, h=.16, mat="schrift_weiss", font="BebasNeue"):
    sg = 1 if x > 0 else -1
    text(b, txt, font, h, mat, at(x, y, z, HALF * sg), .0, "l", h * .06)


def kesselwagen():
    L = 15.0
    F = Fahrzeug("kessel", "Kesselwagen", L, art="wagen", vmax=100, masse=70, kraft=0, leistung=0)
    a = F.z("aussen")
    ye = gestell_wagen(F, L, 1.16, mat="zug_dg_rost")
    zc, r, l = 2.58, 1.30, 6.35
    prof = [(1e-4, -l)] + [(r * math.sin(t) if t < HALF else r, -l + .42 * (1 - math.cos(t))) for t in np.linspace(.12, HALF, 10)]
    prof += [(p[0], -p[1]) for p in prof[::-1]]
    a.revolve(prof, "gueter_weiss", 80, "y", (0, 0, zc))
    a.revolve([(r + .002, -.62), None, (r + .006, -.61), (r + .006, .61), None, (r + .002, .62)], "lok_rot", 80, "y", (0, 0, zc)) if False else None
    for y in (-5.2, -2.6, 0, 2.6, 5.2):                                  # Spannbänder / Schweißringe
        a.revolve([(r + .001, y - .04), None, (r + .010, y - .035), (r + .010, y + .035), None, (r + .001, y + .04)], "gueter_grau", 80, "y", (0, 0, zc))
    for e in (1, -1):                                                   # Kesselsättel
        for sg in (-1, 1):
            t = np.linspace(-HALF - .95, -HALF - .15, 9) if sg < 0 else np.linspace(-HALF + .15, -HALF + .95, 9)
            P = [((r + .01) * math.cos(q), zc + (r + .01) * math.sin(q)) for q in t]
            P = P + ([(sg * .22, 1.16), (sg * 1.25, 1.16)] if sg < 0 else [(sg * 1.25, 1.16), (sg * .22, 1.16)])
            for y in (-.18, .18):
                extrude(a, P, -.012, .012, "zug_dg_rost", at(0, e * 4.85 + y, 0), .003)
    d = F.z("dach")
    d.rbox((0, 0, zc + r + .10), (.62, 7.0, .03), "zug_gitter", .005)   # Laufsteg
    for sg in (-1, 1):
        d.tube([(sg * .62, -1.5, zc + r - .02), (sg * .62, -1.5, zc + r + .95), (sg * .62, 1.5, zc + r + .95), (sg * .62, 1.5, zc + r - .02)], .018, "zug_gelbgriff", 10)
        d.tube([(sg * .62, -1.5, zc + r + .52), (sg * .62, 1.5, zc + r + .52)], .014, "zug_gelbgriff", 8)
        for y in np.arange(-3.4, 3.5, .85):
            d.rbox((sg * .28, y, zc + r + .04), (.04, .04, .14), "zug_gitter", .004)
        for x in (sg * .20,):                                           # Leiter
            pass
    for sg in (-1, 1):
        y = sg * .34
        R = [(1.42, y, 1.0), (1.42, y, 2.6), (1.20, y, 3.35), (.70, y, zc + r + .06), (.62, y, zc + r + .12)]
        a.tube(R, .018, "zug_gelbgriff", 8)
    for k in range(9):
        z = 1.15 + k * .29
        x = 1.42 if z < 2.6 else 1.42 - .22 * min(1, (z - 2.6) / .75) - max(0, z - 3.35) * .9
        a.tube([(x, -.34, z), (x, .34, z)], .014, "zug_gelbgriff", 8)
    for y in (0,):                                                      # Dom
        d.revolve([(.36, zc + r - .06), (.36, zc + r + .22), None, (.42, zc + r + .22), (.42, zc + r + .27), (.30, zc + r + .33), (1e-4, zc + r + .35)], "gueter_weiss", 36, "z", (0, y, 0))
        for k in range(10):
            t = TAU * k / 10
            zylinder(d, (.39 * math.cos(t), .39 * math.sin(t), zc + r + .20), (.39 * math.cos(t), .39 * math.sin(t), zc + r + .31), .02, "zug_blank", 8)
    for y in (1.0, -1.0):
        d.revolve([(.07, zc + r - .03), (.07, zc + r + .16), (.10, zc + r + .17), (.10, zc + r + .21), (1e-4, zc + r + .23)], "zug_blank", 20, "z", (0, y, 0))
    zylinder(a, (0, .6, 1.32), (0, .6, .82), .10, "zug_dg_hell", 20)     # Bodenventil und seitliche Stutzen
    for sg in (-1, 1):
        zylinder(a, (0, .6, .84), (sg * 1.18, .6, .78), .07, "zug_dg_hell", 18)
        zylinder(a, (sg * 1.18, .6, .78), (sg * 1.27, .6, .775), .10, "zug_hahn_rot", 20, .01)
        for z, t, h in ((2.86, "PETROCHIM", .34),):
            ls = Netz()
            text(ls, t, "BebasNeue", h, "wagen_nacht", at(0, 0, 0), .0, "c", .03)
            V = np.concatenate(ls.V)                                    # auf den Kessel wickeln
            ang = V[:, 2] / r + .14
            P = np.stack([sg * (r + .004) * np.cos(ang), sg * (V[:, 0] - 3.0 * 0) + sg * -2.9 * 0 - sg * 3.0, zc + (r + .004) * np.sin(ang)], 1)
            N = np.stack([sg * np.cos(ang), 0 * ang, np.sin(ang)], 1)
            a.raw(P, N, np.concatenate(ls.T), np.concatenate(ls.F), "wagen_nacht")
        T = at(sg * (r + .012), sg * 3.4, zc, HALF * sg)
        a.add(Netz().rbox((0, 0, 0), (.42, .012, .32), "zug_hahn_gelb", .004), T)     # Gefahrguttafel
        text(a, "30", "BebasNeue", .13, "schrift_dunkel", T @ at(0, -.009, .015), .0, "c")
        text(a, "1202", "BebasNeue", .13, "schrift_dunkel", T @ at(0, -.009, -.14), .0, "c")
        a.add(Netz().rbox((0, 0, 0), (.40, .004, .008), "schrift_dunkel", .001, 1), T @ at(0, -.008, 0))
        T = at(sg * (r + .010), sg * 4.15, zc, HALF * sg) @ at(0, 0, 0, 0, 0, math.pi / 4)
        a.add(Netz().rbox((0, 0, 0), (.30, .012, .30), "taste_rot", .004), T)
        anschrift(a, sg * 1.25, -sg * 5.4, 1.03, "33 87 7834 116-4", .12)
    F.wand(-1.3, -6.35, .8, 1.3, 6.35, 3.9)
    return F


def well_kiste(b, y0, y1, z0, z1, w, mat, e=1):
    """Seecontainer mit Trapezblech, Eckbeschlägen, Türen am Ende e."""
    t = .036
    for sg in (-1, 1):
        n = round((y1 - y0 - .3) / .278)
        ys = np.linspace(y0 + .15, y1 - .15, n * 4 + 1)
        d = np.array([0 if (k % 4) in (0, 1) else -t for k in range(len(ys))])
        P = np.array([[(sg * (w / 2 - .02 + dd), y, z) for z in (z0 + .16, z1 - .10)] for y, dd in zip(ys, d)])
        for k in range(len(ys) - 1):
            b.flat([tuple(P[k][0]), tuple(P[k + 1][0]), tuple(P[k + 1][1]), tuple(P[k][1])], mat, n=(sg, 0, 0))
        for z, h in ((z0 + .08, .16), (z1 - .05, .10)):
            b.rbox((sg * (w / 2 - .03), (y0 + y1) / 2, z), (.06, y1 - y0, h), mat, .008)
        for y in (y0 + .08, y1 - .08):
            b.rbox((sg * (w / 2 - .075), y, (z0 + z1) / 2), (.15, .16, z1 - z0), mat, .012)
            for z in (z0 + .06, z1 - .06):
                b.rbox((sg * (w / 2 - .085), y, z), (.178, .178, .122), "gueter_grau", .014)
                b.rbox((sg * (w / 2 + .003), y, z), (.006, .08, .05), "zug_dunkel", .002)
    P = [(x, (0 if (k % 4) in (0, 1) else -.02)) for k, x in enumerate(np.linspace(y0 + .1, y1 - .1, round((y1 - y0) / .21) * 2 + 1))]
    for k in range(len(P) - 1):
        b.flat([(-w / 2 + .05, P[k][0], z1 + P[k][1] - .006), (w / 2 - .05, P[k][0], z1 + P[k][1] - .006), (w / 2 - .05, P[k + 1][0], z1 + P[k + 1][1] - .006), (-w / 2 + .05, P[k + 1][0], z1 + P[k + 1][1] - .006)], mat, n=(0, 0, 1))
    b.rbox((0, (y0 + y1) / 2, z0 + .06), (w - .1, y1 - y0 - .1, .10), mat, .01)
    for s2, y in ((1, y1), (-1, y0)):
        for z in (z0 + .08, z1 - .06):
            b.rbox((0, y - s2 * .05, z), (w - .2, .10, .14), mat, .01)
        if s2 == e:                                                     # Türen
            b.rbox((0, y - s2 * .055, (z0 + z1) / 2), (.16, .04, z1 - z0 - .30), "zug_schwarz", .006)
            for sg in (-1, 1):
                b.rbox((sg * w / 4, y - s2 * .05, (z0 + z1) / 2), (w / 2 - .11, .05, z1 - z0 - .30), mat, .012)
                for k in range(3):
                    b.rbox((sg * w / 4, y - s2 * .022, z0 + .55 + k * .72), (w / 2 - .22, .02, .42), mat, .012)
                for x in (.16, .72):
                    zylinder(b, (sg * x, y + s2 * .012, z0 + .10), (sg * x, y + s2 * .012, z1 - .08), .017, "zug_griff", 12)
                    b.rbox((sg * x, y + s2 * .02, z0 + 1.0), (.03, .04, .10), "gueter_grau", .006)
                    b.tube([(sg * x, y + s2 * .03, z0 + 1.0), (sg * (x + .32), y + s2 * .035, z0 + .97)], .012, "zug_griff", 8)
                    for z in (.3, .9, 1.7, 2.3):
                        b.rbox((sg * x, y + s2 * .008, z0 + z), (.07, .03, .05), "gueter_grau", .005)
        else:
            xs = np.linspace(-w / 2 + .15, w / 2 - .15, 37)
            for k in range(36):
                o0, o1 = (0 if (k % 4) in (0, 1) else -.03), (0 if ((k + 1) % 4) in (0, 1) else -.03)
                b.flat([(xs[k], y - s2 * (.02 - o0), z0 + .14), (xs[k + 1], y - s2 * (.02 - o1), z0 + .14), (xs[k + 1], y - s2 * (.02 - o1), z1 - .12), (xs[k], y - s2 * (.02 - o0), z1 - .12)], mat, n=(0, s2, 0))


def containerwagen(name, belegung):
    """belegung: [(y0, y1, Material, Schriftzug, Türseite)]"""
    L = 14.8
    F = Fahrzeug(name, "Containerwagen", L, art="wagen", vmax=120, masse=48, kraft=0, leistung=0)
    a, u = F.z("aussen"), F.z("unten")
    gestell_wagen(F, L, 1.16, mat="gueter_braun")
    r = np.random.default_rng(len(belegung))
    for y0, y1, m, t, e in belegung:
        well_kiste(a, y0, y1, 1.22, 3.81, 2.44, m, e)
        for sg in (-1, 1):
            for y in (y0 + .09, y1 - .09):
                u.rbox((sg * 1.10, y, 1.19), (.24, .24, .07), "zug_dg_hell", .01)
            if t:                                                       # Schrift je Blechwelle auf die Tafel gesetzt
                a.rbox((sg * 1.226, (y0 + y1) / 2, 2.75), (.010, min(4.2, len(t) * .46), .80), m, .003)
                text(a, t, "BebasNeue", .68, "schrift_weiss", at(sg * 1.2325, (y0 + y1) / 2, 2.50, HALF * sg), .0, "c", .05)
            text(a, "GCEU %06d 4" % r.integers(100000, 999999), "BebasNeue", .13, "schrift_weiss", at(sg * 1.223, y1 - .9 if sg > 0 else y0 + .9, 3.52, HALF * sg), .0, "c", .01) if False else None
    for sg in (-1, 1):
        anschrift(a, sg * 1.245, -sg * 6.2, .97, "31 87 4576 208-1", .12)
    F.wand(-1.22, belegung[0][0], .9, 1.22, belegung[-1][1], 3.8)
    F.wand(-1.25, -6.7, .9, 1.25, 6.7, 1.2)
    return F


def schuettgut():
    L = 13.6
    F = Fahrzeug("schuettgut", "Schüttgutwagen", L, art="wagen", vmax=100, masse=80, kraft=0, leistung=0)
    a = F.z("aussen")
    ye = gestell_wagen(F, L, 1.18, mat="gueter_braun")
    y1, zt, W = ye - .25, 2.95, 1.44
    m = "gueter_braun"
    for sg in (-1, 1):                                                  # Seitenwände mit Rungen, innen und außen
        a.rbox((sg * (W - .02), 0, (1.22 + zt) / 2), (.035, 2 * y1, zt - 1.22), m, .004)
        a.rbox((sg * W, 0, zt), (.12, 2 * y1 + .06, .11), m, .02)
        a.rbox((sg * W, 0, 1.26), (.10, 2 * y1, .13), m, .014)
        a.rbox((sg * W, 0, 2.05), (.06, 2 * y1, .10), m, .014)
        n = 9
        for k in range(n + 1):
            y = -y1 + .05 + (2 * y1 - .1) * k / n
            wange(a, [(y - .055, 1.20), (y + .055, 1.20), (y + .055, zt), (y - .055, zt)], sg * (W - .01), sg * (W + .075), m, .012)
        for y in (-3.6, 3.6):                                           # Klappenverschlüsse
            a.tube([(sg * (W + .09), y - 1.2, 1.38), (sg * (W + .09), y + 1.2, 1.38)], .018, "zug_dg_hell", 8)
            for q in (-1.0, 0, 1.0):
                a.rbox((sg * (W + .08), y + q, 1.42), (.05, .06, .16), "zug_hahn_gelb", .01)
        T = at(sg * (W + .002), 0, 2.36, HALF * sg)
        text(a, "CARRIÈRES DU NORD", "BebasNeue", .36, "schrift_weiss", T, .0, "c", .06) if False else None
        a.rbox((sg * (W + .066), sg * .0, 2.46), (.02, 2.3, .46), m, .006)
        text(a, "CARRIÈRES", "BebasNeue", .40, "schrift_weiss", at(sg * (W + .078), 0, 2.32, HALF * sg), .0, "c", .05)
        anschrift(a, sg * 1.245, -sg * 5.6, 1.0, "31 87 5932 077-6", .12)
    for e in (1, -1):
        a.rbox((0, e * y1, (1.22 + zt) / 2), (2 * W, .04, zt - 1.22), m, .004)
        a.rbox((0, e * y1, zt), (2 * W + .1, .12, .11), m, .02)
        for x in (-1.0, -.35, .35, 1.0):
            a.rbox((x, e * (y1 + .05), 2.05), (.10, .10, 1.7), m, .014)
        for sg in (-1, 1):
            a.tube([(sg * .62, e * (y1 + .14), 1.3), (sg * .62, e * (y1 + .14), 2.95)], .014, "zug_gelbgriff", 8)
        for k in range(6):
            a.tube([(.62, e * (y1 + .14), 1.42 + k * .29), (1.02, e * (y1 + .14), 1.42 + k * .29)], .013, "zug_gelbgriff", 8)
        a.tube([(1.02, e * (y1 + .14), 1.3), (1.02, e * (y1 + .14), 2.95)], .014, "zug_gelbgriff", 8)
    r = np.random.default_rng(4)                                        # Ladung: Schotter in drei Kegeln
    X, Y = np.meshgrid(np.linspace(-W + .04, W - .04, 26), np.linspace(-y1 + .03, y1 - .03, 110), indexing="ij")
    H = 2.42 + .55 * np.maximum.reduce([np.exp(-((X / .95) ** 2 + ((Y - c) / 1.35) ** 2)) for c in (-3.9, 0, 3.9)]) + r.normal(0, .022, X.shape)
    a.grid(np.stack([X, Y, H], 2), "schotter_ladung")
    if a.N[-1][1000][2] < 0:
        a.N[-1], a.F[-1] = -a.N[-1], a.F[-1][:, ::-1]
    for k in range(500):
        ix, iy = r.integers(1, 25), r.integers(1, 109)
        g = r.uniform(.03, .065)
        a.add(Netz().rbox((0, 0, 0), g * r.uniform(.7, 1.6, 3), "schotter_ladung", g * .3, 1), at(X[ix, iy] + r.uniform(-.04, .04), Y[ix, iy] + r.uniform(-.05, .05), H[ix, iy] + g * .2, *r.uniform(0, 6, 3)))
    F.wand(-1.5, -y1, .9, 1.5, y1, 2.95)
    return F


def holzwagen():
    L = 14.8
    F = Fahrzeug("holz", "Holzwagen", L, art="wagen", vmax=100, masse=75, kraft=0, leistung=0)
    a = F.z("aussen")
    ye = gestell_wagen(F, L, 1.18, mat="gueter_braun")
    a.rbox((0, 0, 1.20), (2.56, 2 * ye - .1, .05), "zug_riffel", .006)
    for sg in (-1, 1):
        for y in np.linspace(-ye + .5, ye - .5, 8):                      # Rungen
            a.tube([(sg * 1.33, y, .96), (sg * 1.36, y, 3.35)], [.065, .045], "gueter_grau", 14)
            a.rbox((sg * 1.30, y, 1.12), (.16, .20, .26), "gueter_braun", .015)
    for e in (1, -1):                                                   # Stirnwände
        a.rbox((0, e * (ye - .05), 2.10), (2.56, .05, 1.8), "gueter_braun", .006)
        for x in (-1.2, -.4, .4, 1.2):
            a.rbox((x, e * (ye - .0), 2.12), (.09, .09, 1.84), "gueter_braun", .014)
    r = np.random.default_rng(8)
    for y0, y1 in ((-6.25, -.25), (.25, 6.25)):                          # zwei Stapel Stämme
        for y in (y0 + 1.0, y1 - 1.0):
            a.rbox((0, y, 1.29), (2.5, .16, .14), "holz_schnitt", .012)
        z, reihe = 1.36, 0
        while z < 3.05:
            n = 6 if reihe % 2 == 0 else 5
            rad = 2.5 / 12
            for k in range(n):
                x = (k - (n - 1) / 2) * rad * 2
                R = rad * r.uniform(.90, 1.0)
                u0 = y0 + r.uniform(0, .18)
                u1 = y1 - r.uniform(0, .18)
                zc = z + rad
                an = np.linspace(0, TAU, 14, endpoint=False)
                rings = []
                for t in np.linspace(0, 1, 6):
                    f = R * (1 - .10 * t) * (1 + r.normal(0, .018, 14))
                    rings.append([(x + f[j] * math.cos(an[j]), u0 + (u1 - u0) * t, zc + f[j] * math.sin(an[j])) for j in range(14)])
                if (k + reihe) % 2:
                    rings = [[(p[0], u0 + u1 - p[1], p[2]) for p in q] for q in rings]
                a.loft(rings, "holz_rinde", True, True, "holz_schnitt")
            z += rad * 1.76
            reihe += 1
        for y in (y0 + 1.6, (y0 + y1) / 2, y1 - 1.6):                    # Spanngurte
            top = z + rad * .28
            a.tube([(-1.29, y, 1.25), (-1.30, y, top - .15), (-1.05, y, top + .02), (1.05, y, top + .02), (1.30, y, top - .15), (1.29, y, 1.25)], .018, "zug_hahn_gelb", 6)
            a.rbox((1.31, y, 1.85), (.05, .06, .22), "zug_griff", .01)
    for sg in (-1, 1):
        anschrift(a, sg * 1.245, -sg * 6.2, .98, "31 87 4723 551-9", .12)
    F.wand(-1.36, -ye, .9, 1.36, ye, 3.2)
    return F


def schiebewand():
    L = 15.5
    F = Fahrzeug("schiebewand", "Schiebewandwagen", L, art="wagen", vmax=120, masse=52, kraft=0, leistung=0)
    a, d = F.z("aussen"), F.z("dach")
    ye = gestell_wagen(F, L, 1.18, mat="lok_grau")
    s = Schnitt([(0, 4.12), (.95, 4.00, 1.6), (1.44, 3.55, .35), (1.44, 1.22, .04), (0, 1.22)])
    y1 = ye - .22
    K = Kasten(s, -y1, y1, dict(r=.002), dict(r=.002))
    a.skin(K.S, np.linspace(-y1, y1, 12), s.grid(), "gueter_silber", flip=True)
    for e in (1, -1):
        a.flat(ring(K, e * y1), "gueter_silber", n=(0, e, 0))
        for x in np.arange(-1.2, 1.21, .40):
            a.rbox((x, e * (y1 + .025), 2.45), (.08, .05, 2.3), "gueter_silber", .012)
        a.rbox((0, e * (y1 + .02), 1.30), (2.86, .06, .16), "lok_grau", .01)
    for sg in (-1, 1):
        for k in range(4):                                              # vier Schiebewände, versetzt überlappend
            y = -y1 + (2 * y1) * (k + .5) / 4
            off = .012 if k % 2 else .034
            w = 2 * y1 / 4 + .04
            v0, v1 = s.v_z(3.66), s.v_z(1.30)
            q = Netz().skin(K.S, np.linspace(y - w / 2, y + w / 2, 4), np.linspace(sg * v0, sg * v1, 26), "gueter_silber", offset=off, flip=True, near=0)
            a.add(q)
            for y2 in (y - w / 2, y + w / 2):
                P0, N0 = surface(K.S, np.full(26, y2), np.linspace(sg * v0, sg * v1, 26), True)
                a.tube(list(P0 + N0 * off), .016, "gueter_silber", 6)
            for z in np.arange(1.62, 3.4, .22):                         # Sicken
                a.rbox((sg * (1.44 + off), y, z), (.022, w - .30, .05), "gueter_silber", .010)
            for y2 in (y - w / 2 + .12, y + w / 2 - .12):
                a.rbox((sg * (1.462 + off), y2, 1.95), (.04, .05, .34), "zug_griff", .012)
                a.rbox((sg * (1.455 + off), y2, 1.36), (.05, .10, .12), "zug_schwarz", .012)
        a.rbox((sg * 1.47, 0, 1.24), (.07, 2 * y1, .05), "zug_dg_hell", .008)
        a.rbox((sg * 1.482, -sg * 3.5, 2.60), (.024, 2.8, .74), "fret_gruen", .006)
        text(a, "FRET", "BebasNeue", .62, "schrift_weiss", at(sg * 1.496, -sg * 3.5, 2.38, HALF * sg), .0, "c", .06)
        anschrift(a, sg * 1.248, -sg * 6.4, .98, "31 87 2742 315-0", .12)
    F.wand(-1.46, -y1, .9, 1.46, y1, 4.0)
    return F


MODELLE = {
    "diesel": diesel, "rangier": rangierlok, "kessel": kesselwagen, "schuettgut": schuettgut, "holz": holzwagen, "schiebewand": schiebewand,
    "container_a": lambda: containerwagen("container_a", [(-6.6, -.52, "container_blau", "OCÉANE", -1), (.52, 6.6, "container_orange", "MERIDIAN", 1)]),
    "container_b": lambda: containerwagen("container_b", [(-6.1, 6.1, "container_rot", "TRANSATLAS", 1)]),
}
