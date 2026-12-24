"""Reisezüge: Regionaltriebzug, Hochgeschwindigkeitszug „Éclair“, Schnellzugwagen zur Elektrolok, Salonwagen zum Dampfzug."""
import numpy as np

from zuege import *  # noqa: F403

ZF = 1.20                                                               # Fußboden aller Reisezugwagen


def seitenfenster(K, liste, loch, wins, reg=None, maske=None, rand=.10):
    """Fenster (y0, y1, z0, z1, r) auf beiden Seiten; maske: dunkles Feld ringsum."""
    for y0, y1, z0, z1, r, *seite in liste:
        for sd in seite or (1, -1):
            w = K.seite(y0, z0, y1, z1, r, sd)
            loch.append(w)
            wins.append((K.S, w, True))
    if maske:
        for y0, y1, z0, z1 in maske[1]:
            for sd in (1, -1):
                reg.append(([K.seite(y0, z0, y1, z1, rand, sd)], maske[0]))


def tueroeffnungen(K, tueren, z0, z1, loch, r=.06):
    """[(y, Breite, Seite)] -> Ausschnitte in der Haut."""
    for y, w, sd in tueren:
        loch.append(K.seite(y - w / 2, z0, y + w / 2, z1, r, sd))


def doppeltuer(F, K, a, tueren, z0, z1, mat, reg, **kw):
    """Schwenkschiebetüren mit zwei Flügeln."""
    for y, w, sd in tueren:
        k = len(F.A["tueren"])
        a.rim(K.S, K.seite(y - w / 2, z0, y + w / 2, z1, .06, sd), 0, -.07, "zug_gummi", flip=True)
        nn = []
        for s2 in (-1, 1):
            n = f"tuer_{k}_{'v' if s2 > 0 else 'h'}"
            tuerblatt(F, K, n, y + s2 * w / 4, sd, w / 2 + .012, z0, z1, mat, reg, (w * .15, z0 + .95, z1 - .22), .045, "schieb", .075, s2 * (w / 2 - .02), knopf=s2 > 0, innen="zug_schale_hell", **kw)
            nn.append(n)
        F.A["tueren"].append([round(y, 3), sd, z0, w, nn])


def drehtuer(F, K, a, tueren, z0, z1, mat, reg, **kw):
    for y, w, sd in tueren:
        k = len(F.A["tueren"])
        a.rim(K.S, K.seite(y - w / 2, z0, y + w / 2, z1, .06, sd), 0, -.07, "zug_gummi", flip=True)
        n = f"tuer_{k}_v"
        e = 1 if y > 0 else -1
        tuerblatt(F, K, n, y, sd, w, z0, z1, mat, reg, art="dreh", grad=82 * e * sd, **kw)
        F.A["tueren"].append([round(y, 3), sd, z0, w, [n]])
        for s2 in (-1, 1):
            yy = y + s2 * (w / 2 + .09)
            griff(a, (sd * K.s.x_z(z0 + .25), yy, z0 + .25), (sd * K.s.x_z(2.5), yy, 2.5), (sd, 0, 0), ab=.05)


def lichtbaender(F, b, y0, y1, z, xs=(-.42, .42), e=.55, w=.14):
    for x in xs:
        b.rbox((x, (y0 + y1) / 2, z), (w, y1 - y0, .02), "zug_lichtband", .008)
        for sg in (-1, 1):
            b.rbox((x + sg * (w / 2 + .012), (y0 + y1) / 2, z), (.022, y1 - y0, .03), "zug_dg_hell", .006)
    for y in np.arange(y0 + 1.5, y1 - .5, 3.4):
        F.lampe(0, y, z - .35, e, 4.6)


def reihe(F, name, netz, y, dreh, xs, zf, breite=.48, art="gast"):
    """Sitze einer Reihe an den Querlagen xs; Kollision je Block."""
    M = 0 if dreh == 0 else math.pi
    for x in xs:
        F.viel(name, netz, at(x, y, zf, M))
        F.sitz(x, y + (.02 if dreh == 0 else -.02), zf + .47, dreh, art)
    v = 1 if dreh == 0 else -1
    for sd in (-1, 1):
        g = [x for x in xs if x * sd > 0]
        if g:
            F.wand(min(g) - breite / 2, y - .22, zf, max(g) + breite / 2, y + .22, zf + .47)
            F.wand(min(g) - breite / 2, y - v * .24, zf, max(g) + breite / 2, y - v * .40, zf + 1.18)


def decke(b, K, y0, y1, z, mat="zug_decke", w=.98):
    """Abgehängte gewölbte Decke."""
    xs = np.linspace(-w, w, 9)
    P = [[(x, y, z + .10 * (1 - (x / w) ** 2)) for x in xs] for y in (y0, y1)]
    b.grid(P, mat, flip=False)
    N = b.N[-1]
    if N[4][2] > 0:
        b.N[-1], b.F[-1] = -N, b.F[-1][:, ::-1]


def wc_zelle(F, b, y0, y1, zf, sd, z1=3.35, mat="zug_schale_hell"):
    """WC-Kabine an der Seite sd mit Tür, Becken, Waschtisch, Spiegel. Gang bleibt gegenüber frei."""
    xi, xa = sd * .10, sd * 1.36
    t = .04
    ym = (y0 + y1) / 2
    for y in (y0 + t / 2, y1 - t / 2):
        b.rbox(((xi + xa) / 2, y, (zf + z1) / 2), (abs(xa - xi), t, z1 - zf), mat, .006)
        F.wand(xi, y - t / 2, zf, xa, y + t / 2, z1)
    w = .68
    for a, c in ((y0, ym - w / 2), (ym + w / 2, y1)):
        b.rbox((xi, (a + c) / 2, (zf + z1) / 2), (t, c - a, z1 - zf), mat, .006)
        F.wand(xi - .02, a, zf, xi + .02, c, z1)
    b.rbox((xi, ym, (zf + 2.0 + z1) / 2), (t, w, z1 - zf - 2.0), mat, .006)
    F.wand(xi - .02, y0, zf + 2.0, xi + .02, y1, z1)
    q = Netz().rbox((0, -w / 2, 1.0), (.034, w - .01, 1.99), "zug_schale", .008)
    for sx in (-1, 1):
        q.rbox((sx * .035, -w + .08, 1.02), (.03, .11, .025), "zug_chrom", .008)
    F.teil("wctuer", q, at(xi, ym + w / 2, zf), art="dreh", grad=85 * sd, text="WC öffnen")
    text(b, "WC", "BebasNeue", .11, "schrift_weiss", at(xi - sd * .022, y1 - .16, zf + 1.6, -sd * HALF), .0, "c")
    x = sd * 1.0                                                       # Becken an der hinteren Querwand, Blick -y
    b.add(Netz().loft([[(px * k * .19, py * k * .25, z) for px, py in ((math.cos(t), math.sin(t)) for t in np.linspace(0, TAU, 28, endpoint=False))] for z, k in ((0, .72), (.10, .66), (.30, .85), (.40, 1.0), (.42, .97), (.40, .78), (.26, .5))], "zug_chrom", cap1=True), at(x, y1 - .40, zf))
    b.rbox((x, y1 - .37, zf + .435), (.40, .50, .025), "zug_schwarz", .011, 3)
    b.rbox((x, y1 - .12, zf + .75), (.52, .14, .5), "zug_schale", .02)
    b.rbox((x, y0 + .16, zf + .82), (.52, .26, .10), "zug_innen", .03, 3)
    b.revolve([(.02, .02), (.11, .03), (.15, .10)], "zug_chrom", 24, "z", (x, y0 + .16, zf + .775))
    b.tube([(x, y0 + .06, zf + .87), (x, y0 + .06, zf + 1.02), (x, y0 + .15, zf + 1.03)], .013, "zug_chrom", 10)
    b.rbox((x, y0 + .045, zf + 1.45), (.44, .008, .62), "spiegel", .003)
    b.rbox((x, ym, z1 - .03), (.4, .16, .02), "zug_lichtband", .006)
    F.lampe(x, ym, z1 - .3, .35, 1.8)
    return xi


def infoschirm(F, b, name, y, zf, e, z=3.0):
    """Deckenmonitor, Betrachter blickt in Richtung -e."""
    b.rbox((0, y, z), (.62, .05, .20), "zug_schwarz", .014)
    b.rbox((0, y, z + .16), (.05, .03, .16), "zug_dg_hell", .005)
    F.schirm(name, .56, .15, at(0, y + e * .028, z, math.pi if e > 0 else 0))


# ---- Regionaltriebzug --------------------------------------------------------------------------------------------------------
def regio_schnitt():
    return Schnitt([(0, 3.80), (.95, 3.74, 1.6), (1.44, 3.34, .30), (1.44, 1.10, 0), (1.38, .74, .06), (0, .74)])


def regio(name, kopf):
    """Triebzugwagen, 19,9 m bzw. 18,2 m; kopf: mit Führerraum vorn."""
    L = 20.2 if kopf else 18.0
    F = Fahrzeug(name, "Regionalzug", L, art="elektro", vmax=140, masse=42, kraft=120, leistung=2000)
    s = regio_schnitt()
    yv, yh = L / 2 - (.22 if kopf else .40), -(L / 2 - .40)
    vorn = dict(r=.55, t=.62, dom=.16, cz=1.80, neig=[(.6, .22), (1.05, .0), (1.75, .02), (2.2, .16), (3.3, .80), (3.9, 1.30)]) if kopf else dict(r=.002)
    K = Kasten(s, yh, yv, vorn, dict(r=.002))
    a, i, u, d = F.z("aussen"), F.z("innen"), F.z("unten"), F.z("dach")
    loch, reg, wins = [], [], []
    ym = K.k[1][1]
    vm = s.v_z(3.40)
    reg += [([[(-20, -vm), (20, -vm), (20, vm), (-20, vm)]], "lok_dach"), (K.band(.74, 1.16), "regio_blau"), (K.band(1.16, 1.24), "regio_gelb"), (K.band(3.26, 3.40), "regio_blau")]
    ty = (4.05, -4.05)
    tueren = [(y, 1.36, sd) for y in ty for sd in (1, -1)]
    fe = [(-2.95, -.12, 1.98, 2.96, .11), (.12, 2.95, 1.98, 2.96, .11), (-7.75, -5.15, 1.98, 2.96, .11)]
    felder = [(-8.6 if not kopf else -8.9, -4.95, 1.90, 3.06), (-3.15, 3.15, 1.90, 3.06)]
    if kopf:
        fe += [(5.15, 6.55, 1.98, 2.96, .11)]
        felder += [(4.95, 6.75, 1.90, 3.06)]
    else:
        fe += [(5.15, 7.75, 1.98, 2.96, .11)]
        felder += [(4.95, 8.6, 1.90, 3.06)]
    seitenfenster(K, fe, loch, wins, reg, ("zug_maske", felder))
    for y, w, sd in tueren:                                             # Türfelder gelb
        reg.append(([K.seite(y - w / 2 - .16, 1.0, y + w / 2 + .16, 3.26, .02, sd)], "regio_gelb"))
    treg = [([K.seite(y - w / 2 - .16, .9, y + w / 2 + .16, 3.3, .02, sd)], "regio_gelb") for y, w, sd in tueren[:1]]
    tueroeffnungen(K, tueren, .98, 3.06, loch)
    yb = 7.05                                                           # Rückwand des Führerraums
    if kopf:
        for sd in (1, -1):
            reg.append(([K.seite_poly([(7.0, 1.90), (ym, 1.90), (ym, 3.26), (7.0, 3.26)], sd)], "zug_maske"))
            w = K.seite_poly([(7.62, 2.06), (8.52, 2.06), (8.16, 3.02), (7.62, 3.02)], sd, .08)
            loch.append(w)
            wins.append((K.S, w, True))
    tueren_c = []
    sl, sr = [], []
    if kopf:
        front = rounded([(-1.12, 2.06), (1.12, 2.06), (1.04, 3.10), (-1.04, 3.10)], .14, 6)
        ziel = rounded([(-.62, 3.20), (.62, 3.20), (.60, 3.40), (-.60, 3.40)], .05, 4)
        w, w2 = K.auf_stirn(1, front), K.auf_stirn(1, ziel)
        sl = [w, w2]
        wins += [(K.stirn(1), w, False), (K.stirn(1), w2, False)]
        sr = [([K.auf_stirn(1, dense([(-1.7, 1.90), (1.7, 1.90), (1.7, 3.46), (-1.7, 3.46)], .1))], "zug_maske"), ([K.auf_stirn(1, dense([(-1.7, 3.46), (1.7, 3.46), (1.7, 3.95), (-1.7, 3.95)], .1))], "lok_dach"),
              (K.stirn_flaeche(1, [(-1.7, .6), (1.7, .6), (1.7, 1.16), (-1.7, 1.16)]), "regio_blau"), (K.stirn_flaeche(1, [(-1.7, 1.16), (1.7, 1.16), (1.7, 1.24), (-1.7, 1.24)]), "regio_gelb"),
              (K.stirn_flaeche(1, [(-1.7, 1.24), (1.7, 1.24), (1.7, 1.56), (.95, 1.56), (.60, 1.80), (-.60, 1.80), (-.95, 1.56), (-1.7, 1.56)]), "regio_gelb"),
              ([K.auf_stirn(1, rounded([(x * .62, 1.38), (x * 1.26, 1.44), (x * 1.24, 1.62), (x * .70, 1.54)][::x], .05, 4), .04) for x in (1, -1)], "zug_maske")]
    K.haut(a, "regio_creme", loch, reg, enden=(kopf, False), stirn_loch=(sl, []), stirn_reg=(sr, []))
    for S, w, f in wins:
        scheibe(a, S, w, f, glas="glas_front" if S is not K.S else "glas_zug")
    doppeltuer(F, K, a, tueren, .98, 3.06, "regio_gelb", [])
    for y, w, sd in tueren:                                             # Trittkante außen, Türtaster
        u.rbox((sd * 1.47, y, .955), (.16, w, .03), "zug_riffel", .004)
    for sd in (1, -1):
        schrift(a, K, "REGIO", "BebasNeue", .44, "regio_blau", 0, 1.38, sd, .03)
        schrift(a, K, "2", "BebasNeue", .30, "schrift_weiss", ty[0] - .98, 2.40, sd)
        schrift(a, K, "Z 27504", "BebasNeue", .13, "schrift_weiss", -7.2, .92, sd, .008)
        for y in (-6.4, 0, 6.0):
            gitter(a, K.S, y - .7, 3.29, y + .7, 3.37, sd, True, 3, K, "lok_grau") if False else None
    # Innenraum
    zf, w0 = ZF, (6.98 if kopf else K.Y[1])
    innenhaut(i, K, "zug_innen", .07, zf - .02, yh, yb if kopf else yv, loch)
    boden(F, K, i, yh, yb if kopf else yv, zf, "zug_boden_regio", tueren)
    seitenwaende(F, K, yh, yv if not kopf else yv - .8, zf, tueren)
    decke(i, K, yh, yb if kopf else yv, 3.42)
    lichtbaender(F, i, yh + .3, (yb if kopf else yv) - .3, 3.45)
    endwand(F, K, a, i, -1, zf, "regio_creme")
    if not kopf:
        endwand(F, K, a, i, 1, zf, "regio_creme")
    sitz = lambda: sitz_regio("polster_gelb")
    xs = (-1.09, -.60, .60, 1.09)
    grp = [(-2.62, 0), (-1.02, 180), (-.28, 0), (1.02 + .0, 180) if False else (.66, 0), (1.02 + .58, 0), (2.62, 180)]
    grp = [(-2.55, 0), (-.95, 180), (-.42, 0), (.42, 180), (.95, 0), (2.55, 180)]
    grp += [(-7.55, 0), (-6.0, 180), (-5.45, 180)]
    if not kopf:
        grp += [(7.55, 180), (6.0, 0), (5.45, 0)]
    else:
        grp += [(5.35, 0), (6.25, 0)]
    for y, g in grp:
        reihe(F, "sitz", sitz, y, g, xs, zf)
    for y in (-1.75, 1.75, -6.78) + (() if kopf else (6.78,)):
        for sd in (-1, 1):
            tisch(i, sd * 1.18, y, .34, .56, zf + .72, "zug_schale_hell", sd)
            muelleimer(i, sd * 1.32, y, zf + .42, sd)
    for sd in (-1, 1):
        x = sd * (s.x_z(3.10) - .075)
        for y0, y1 in ((-2.95, 2.95), (-7.9, -5.05)) + (((5.05, 6.9),) if kopf else ((5.05, 7.9),)):
            ablage(i, x, y0, y1, 3.08, sd, .40)
        for y in ty:                                                    # Windfänge und Stangen
            for s2 in (-1, 1):
                yy = y + s2 * .84
                i.rbox((sd * 1.02, yy, zf + .42), (.66, .03, .84), "zug_schale_hell", .008)
                i.rbox((sd * 1.02, yy, zf + 1.28), (.64, .012, .86), "glas_klar", .003)
                haltestange(i, sd * .68, yy, zf, 3.46)
                F.wand(sd * .68, yy - .03, zf, sd * 1.4, yy + .03, zf + 1.7)
            i.rbox((sd * 1.32, y, 3.16), (.10, 1.3, .16), "zug_schale", .02)
            i.rbox((sd * 1.262, y, 3.16), (.01, .9, .10), "zug_warngelb", .002)
    for y in ty:
        haltestange(i, 0, y, zf, 3.50)
        for sg in (-1, 1):
            i.tube([(sg * .30, y - .7, 3.22), (sg * .30, y + .7, 3.22)], .016, "zug_gelbgriff", 10)
            for k in (-.6, 0, .6):
                zylinder(i, (sg * .30, y + k, 3.22), (sg * .30, y + k, 3.48), .010, "zug_dg_hell", 8)
    infoschirm(F, i, "info_a", 3.05, zf, -1, 3.18)
    infoschirm(F, i, "info_b", -3.05, zf, 1, 3.18)
    if kopf:
        querwand(i, K, yb, .06, "zug_innen", zf, None, .068, glas=[(-1.12, zf + 1.05, -.52, zf + 1.85, .06), (.52, zf + 1.05, 1.12, zf + 1.85, .06)])
        q = Netz().rbox((.38, 0, 1.0), (.76, .04, 1.98), "zug_schale", .01)
        for sg in (-1, 1):
            q.rbox((.68, sg * .035, 1.02), (.11, .03, .025), "zug_chrom", .008)
        F.teil("fstuer", q, at(-.38, yb - .02, zf), art="dreh", grad=-88, text="Führerraum öffnen")
        F.wand(-1.42, yb - .04, zf, -.40, yb + .04, 3.4), F.wand(.40, yb - .04, zf, 1.42, yb + .04, 3.4)
        fuehrerraum(F, K, 1, yb, zf, 7.98, loch, sl, "a", 2.3, .9, 3.52, geteilt=True)
        for x in (1, -1):                                               # Scheinwerfer
            for dx, m in ((.86, "weiss"), (1.08, "rot")):
                p = auf(K, 1, x * dx, 1.50, .004)
                lampe_rund(a, p, .062, 1, "zug_licht" if m == "weiss" else "zug_licht_rot")
                F.scheinwerfer(p, 1, m)
        S = K.stirn(1)
        wischer(a, S, auf(K, 1, -.35, 1.99), auf(K, 1, .12, 2.55), .8)
        F.schirm("ziel", 1.12, .17, at(*(auf(K, 1, 0, 3.30, 0) + (0, -.06, 0)), math.pi) @ at(0, 0, 0, 0, .55))
        P = [(-1.25, .66), (1.25, .66), (1.25, .34), (1.05, .18), (-1.05, .18), (-1.25, .34)]
        extrude(u, P, -.03, .03, "regio_blau", at(0, yv - .52, 0, 0, -.25), .01)
        mittelkupplung(u, yv - .22, .88, 1)
        u.rbox((0, yv - .9, .74), (2.5, .5, .30), "zug_unterflur", .05)
    for e in ((-1,) if kopf else (-1, 1)):
        zylinder(u, (0, e * (L / 2 - .9), .82), (0, e * L / 2, .82), .09, "zug_dg", 18)
        for sg in (-1, 1):
            u.tube([(sg * .5, e * (L / 2 - .45), .85), (sg * .5, e * (L / 2 - .2), .62), (sg * .5, e * L / 2, .58)], .025, "schlauch_zug", 8)
    # Unterflur
    u.rbox((0, 0, .86), (2.5, (yv - yh) - 1.6, .16), "zug_unterflur", .02)
    for sg in (-1, 1):
        kasten_unten(u, -3.6, -.3, .28, .82, sg * .30, sg * 1.36, "zug_unterflur", 3)
        kasten_unten(u, .3, 3.6, .28, .82, sg * .30, sg * 1.36, "zug_unterflur", 3)
    rad = radsatz(.43, 0).mesh("rad")
    g = drehgestell(2.3, .43, True, .52, True).mesh("dg")
    for y in (6.55, -6.55):
        F.gestell(y, g, (-1.15, 1.15), .43, rad)
    # Dach
    for y in (-5.6, 5.0 if kopf else 5.6):                              # Klimageräte
        d.rbox((0, y, 3.86), (1.7, 2.6, .30), "lok_dach", .09, 4)
        for k in (-1, 1):
            d.revolve([(.02, .012), (.30, .012), None, (.32, .03), (.32, -.02)], "zug_gitter", 32, "z", (0, y + k * .62, 4.0))
            for t in range(6):
                d.add(Netz().rbox((0, 0, 0), (.60, .012, .012), "zug_gitter", .002, 1), at(0, y + k * .62, 4.022, t * math.pi / 6))
    if not kopf:
        dach_geraete(F, d, [(2.2, -1)], 3.80, (-3.4, 1.2))
    d.tube([(-.62, yh + .3, 3.80), (-.62, (yb if kopf else yv) - .4, 3.80)], .022, "zug_dg_hell", 8)
    return F


# ---- Hochgeschwindigkeitszug ----------------------------------------------------------------------------------------------------
def eclair_schnitt():
    return Schnitt([(0, 3.82), (.80, 3.74, 1.5), (1.36, 3.22, .55), (1.46, 2.1, 3.0), (1.44, 1.05, .8), (1.22, .52, .22), (0, .46)])


def eclair_deko(K, reg, y0, y1, dach=True):
    """Lackierung: Perlweiß, petrolfarbenes Fensterband, Kupferlinie."""
    vm = K.s.v_z(3.42)
    if dach:
        reg.append(([[(-30, -vm), (30, -vm), (30, vm), (-30, vm)]], "eclair_petrol"))
    reg += [(K.band(1.86, 3.02, y0, y1), "eclair_petrol"), (K.band(1.76, 1.80, y0, y1), "eclair_kupfer"), (K.band(.40, .80), "lok_grau")]


def kanzel(b, zf):
    """Ausbau um den Fahrerplatz: blendfreie Pultabdeckung, Dachkonsole, Sonnenblenden, Seitenkonsolen, Griffe."""
    b.rbox((0, 7.85, zf + .955), (2.0, 1.5, .03), "zug_dunkel", .012)
    b.rbox((0, 6.55, 3.335), (1.56, .56, .13), "zug_schale", .035, 4)                      # Dachkonsole
    b.rbox((0, 6.55, 3.266), (1.40, .42, .012), "pult_dunkel", .004)
    for k in range(3):
        for n in range(14):
            x = -.60 + n * .092
            if abs(x) < .16:
                continue
            m = ("taste_weiss", "pult_dunkel", "taste_gelb", "taste_weiss", "taste_gruen", "taste_weiss", "taste_rot")[(n * 3 + k * 2) % 7]
            b.rbox((x, 6.41 + k * .13, 3.254), (.036, .036, .018), m, .005)
    for x in (-.075, .075):                                                                # Leselampen
        b.revolve([(.044, 0), (.044, .012), (.030, .014), (1e-4, .014)], "zug_chrom", 20, "z", (x, 6.55, 3.246))
        b.revolve([(.028, 0), (1e-4, .001)], "zug_lichtband", 20, "z", (x, 6.55, 3.244))
    for sg in (-1, 1):
        b.add(Netz().rbox((0, 0, -.13), (.74, .014, .24), "zug_dunkel", .006, 3), at(sg * .42, 7.02, 3.23, 0, .35))   # Sonnenblende
        b.tube([(sg * .06, 7.02, 3.235), (sg * .78, 7.02, 3.235)], .009, "zug_chrom", 8)
        b.rbox((sg * 1.17, 5.75, zf + .36), (.34, 1.5, .72), "pult_grau", .03, 3)           # Seitenkonsole
        b.rbox((sg * 1.17, 5.75, zf + .727), (.28, 1.38, .014), "pult_dunkel", .005)
        for n in range(6):
            b.rbox((sg * 1.17 - .06, 6.28 - n * .07, zf + .742), (.034, .034, .018), ("taste_gruen", "taste_weiss", "taste_gelb")[n % 3], .005)
            b.rbox((sg * 1.17 + .06, 6.28 - n * .07, zf + .742), (.034, .034, .018), ("taste_weiss", "pult_dunkel", "taste_rot")[n % 3], .005)
        b.tube([(sg * 1.27, 6.98, 2.42), (sg * 1.19, 6.93, 2.45), (sg * 1.15, 6.70, 2.72), (sg * 1.20, 6.60, 2.80)], .013, "zug_griff", 10)
    b.tube([(-1.17, 5.62, zf + .74), (-1.17, 5.62, zf + .95), (-1.05, 5.68, zf + 1.04)], .012, "zug_schwarz", 8)   # Funkhörer
    b.rbox((-1.17, 5.35, zf + .775), (.07, .22, .05), "zug_schwarz", .018, 3)
    b.revolve([(.036, 0), (.042, .09), (.038, .09), (.032, .008), (1e-4, .008)], "porzellan", 24, "z", (1.17, 5.35, zf + .735))   # Kaffeebecher


def eclair(name):
    """Kopf (mit Führerraum), Großraumwagen, Bistrowagen."""
    kopf, bar = name == "eclair_kopf", name == "eclair_bar"
    L = 22.4 if kopf else 18.7
    F = Fahrzeug(name, "Éclair", L, art="elektro", vmax=320, masse=52, kraft=140, leistung=4800)
    s = eclair_schnitt()
    yv, yh = L / 2 - (.05 if kopf else .40), -(L / 2 - .40)
    vorn = dict(r=1.05, t=1.75, dom=.30, cz=1.42, neig=[(.45, .42), (.80, .06), (1.15, .0), (1.6, .10), (2.05, .62), (2.6, 1.72), (3.2, 3.05), (3.6, 4.2), (3.9, 5.2)]) if kopf else dict(r=.002)
    K = Kasten(s, yh, yv, vorn, dict(r=.002))
    a, i, u, d = F.z("aussen"), F.z("innen"), F.z("unten"), F.z("dach")
    loch, reg, wins = [], [], []
    ym = K.k[1][1]
    eclair_deko(K, reg, yh, 6.0 if kopf else yv)
    td = -7.6 if kopf else -7.6
    tueren = [(td, .94, sd) for sd in (1, -1)]
    if kopf:
        fy = [(-6.75 + k * 1.95, -6.75 + k * 1.95 + 1.62) for k in range(5)]
        feld = [(-6.95, 3.2, 1.86, 3.02)]
        yb = 3.55
    elif bar:
        fy = [(-6.6, -4.9), (1.2, 2.82), (3.15, 4.77), (5.1, 6.72), (7.05, 8.3)]
        feld = []
    else:
        fy = [(-6.75 + k * 1.95, -6.75 + k * 1.95 + 1.62) for k in range(8)]
        feld = []
    seitenfenster(K, [(p, q, 2.02, 2.86, .13) for p, q in fy] + ([(p, p + 1.62, 2.02, 2.86, .13, -1) for p in (-4.75, -2.8, -.85)] if bar else []), loch, wins)
    if bar:
        for sd in (1, -1):
            schrift_y = -1.8
    tueroeffnungen(K, tueren, .98, 3.06, loch, .10)
    sl, sr = [], []
    if kopf:
        # Bug: Fensterband läuft in die Frontscheibe, Kupferlinie zieht nach unten zur Nase
        for sd in (1, -1):
            reg.append(([K.seite_poly([(6.0, 1.86), (ym, 1.62), (ym, 3.02), (6.0, 3.02)], sd)], "eclair_petrol"))
            reg.append(([K.seite_poly([(6.0, 1.76), (ym, 1.50), (ym, 1.545), (6.0, 1.80)], sd)], "eclair_kupfer"))
            w = K.seite_poly([(4.55, 2.05), (7.05, 2.05), (6.35, 2.88), (4.55, 2.88)], sd, .10)
            loch.append(w)
            wins.append((K.S, w, True))
        front = rounded([(-1.20, 2.20), (1.20, 2.20), (1.0, 3.19), (-1.0, 3.19)], .20, 6)
        w = K.auf_stirn(1, front, .06)
        sl = [w]
        wins.append((K.stirn(1), w, False))
        sr = [([K.auf_stirn(1, dense([(-1.7, 1.62), (-.2, 1.92), (.2, 1.92), (1.7, 1.62), (1.7, 3.95), (-1.7, 3.95)], .08))], "eclair_petrol"),
              ([K.auf_stirn(1, dense([(-1.7, 1.50), (-.2, 1.84), (.2, 1.84), (1.7, 1.50), (1.7, 1.545), (.2, 1.885), (-.2, 1.885), (-1.7, 1.545)], .08))], "eclair_kupfer"),
              (K.stirn_flaeche(1, [(-1.7, .4), (1.7, .4), (1.7, .80), (-1.7, .80)]), "lok_grau"),
              ([K.auf_stirn(1, rounded([(x * .66, 1.22), (x * 1.22, 1.34), (x * 1.26, 1.50), (x * .74, 1.40)][::x], .045, 4), .04) for x in (1, -1)], "zug_maske")]
    K.haut(a, "eclair_perl", loch, reg, enden=(kopf, False), stirn_loch=(sl, []), stirn_reg=(sr, []), step=1.0)
    for S, w, f in wins:
        scheibe(a, S, w, f, glas="glas_front" if S is not K.S else "glas_zug")
    doppeltuer(F, K, a, tueren, .98, 3.06, "eclair_kupfer", []) if False else None
    for y, w, sd in tueren:
        k = len(F.A["tueren"])
        a.rim(K.S, K.seite(y - w / 2, .98, y + w / 2, 3.06, .10, sd), 0, -.07, "zug_gummi", flip=True)
        tuerblatt(F, K, f"tuer_{k}_v", y, sd, w, .98, 3.06, "eclair_perl", [r for r in reg], (.24, 1.98, 2.86), .10, "schieb", .08, w + .04, knopf=True)
        F.A["tueren"].append([y, sd, .98, w, [f"tuer_{k}_v"]])
        u.rbox((sd * 1.47, y, .955), (.16, w, .03), "zug_riffel", .004)
        schrift(a, K, "BAR" if bar else ("1" if kopf else "2"), "BebasNeue", .26, "schrift_weiss", y + .78, 2.32, sd)
    for sd in (1, -1):
        schrift(a, K, "ÉCLAIR", "PlayfairDisplay-Italic" if False else "BebasNeue", .42, "schrift_kupfer", 0 if not kopf else -1.6, 1.20, sd, .10)
        if bar:
            schrift(a, K, "BISTRO", "BebasNeue", .40, "schrift_kupfer", -1.9, 2.26, sd, .12) if sd > 0 else None
        l = K.seite(-6.9, .86, (yv if not kopf else 5.2) - .4, .875, .003, sd)
        a.skin(K.S, np.linspace(-7, 9, 12), sorted([sd * s.v_z(.90), sd * s.v_z(.85)]), "zug_dunkel", outline=[l], offset=.002, flip=True, near=0)
    # Innenraum
    zf = ZF
    yi = yb if kopf else yv
    innenhaut(i, K, "zug_innen", .07, zf - .02, yh, yi, loch)
    boden(F, K, i, yh, yi, zf, "zug_boden", tueren, streifen=(.27, "zug_boden_gang"))
    seitenwaende(F, K, yh, yi, zf, tueren)
    decke(i, K, yh, yi, 3.36, w=.86)
    lichtbaender(F, i, -6.6, yi - .3, 3.40, (-.40, .40), .5, .10)
    F.lampe(0, -7.7, 3.0, .5, 3.4)
    i.rbox((0, -7.6, 3.42), (.6, .6, .02), "zug_lichtband", .01)
    endwand(F, K, a, i, -1, zf, "eclair_petrol")
    if not kopf:
        endwand(F, K, a, i, 1, zf, "eclair_petrol")
    querwand(i, K, -6.95, .05, "zug_nussbaum", zf, (-.42, zf + .003, .42, zf + 2.02, .04), glas=[(-1.12, zf + .9, -.56, zf + 1.9, .05), (.56, zf + .9, 1.12, zf + 1.9, .05)])
    for sg in (-1, 1):
        F.wand(sg * .42, -6.98, zf, sg * 1.4, -6.92, 3.4)
    infoschirm(F, i, "info_a", -6.86, zf, 1, 3.24 - .05)
    for sd in (1, -1):                                                  # Koffer im Einstieg
        i.rbox((sd * 1.12, -8.55, zf + .75), (.46, .62, .03), "zug_dg_hell", .008)
        koffer(i, sd * 1.12, -8.50, zf, dreh=.1, mat="koffer_a" if sd > 0 else "koffer_b")
        koffer(i, sd * 1.10, -8.56, zf + .77, (.40, .22, .50), "polster_leder", -.05)
        F.wand(sd * .88, -8.9, zf, sd * 1.4, -8.2, zf + 1.4)
    sitz = lambda: sitz_fern("polster_petrol")
    xs = (-1.10, -.60, .60, 1.10) if not kopf else (-1.04, .55, 1.08)
    if not bar:
        ye = 2.9 if kopf else 8.4
        ys = [(-6.35, 0), (-5.42, 0)]
        vier = [-3.6] if kopf else [-3.6, 4.2]
        y = -4.50
        ys.append((y, 0))
        ys = []
        y = -6.35
        while y < ye:
            hit = [v for v in vier if abs(y - (v - .95)) < .3]
            if hit:                                                     # Vierergruppe mit Tisch
                v = hit[0]
                ys += [(v - .82, 0), (v + .82, 180)]
                for sd in (-1, 1):
                    if kopf and sd < 0:
                        tisch(i, sd * 1.08, v, .50, .62, zf + .73, "zug_nussbaum", sd)
                    else:
                        tisch(i, sd * .90, v, .84, .62, zf + .73, "zug_nussbaum", sd)
                    x = sd * 1.18
                    i.revolve([(.05, 0), (.012, .015), (.012, .16)], "messing", 16, "z", (x, v, zf + .745))
                    i.revolve([(.035, .16), (.05, .22), (.035, .25), (1e-4, .255)], "zug_lichtband", 18, "z", (x, v, zf + .745))
                y = v + 1.36
                continue
            ys.append((y, 0))
            y += .92
        for y, g in ys:
            reihe(F, "sitz", sitz, y, g, xs, zf, .50)
        for sd in (-1, 1):
            ablage(i, sd * (s.x_z(3.05) - .075), -6.8, ye + .1, 3.02, sd, .40)
            koffer(i, sd * 1.05, -2.0, 3.065, (.24, .55, .20), "koffer_a", .1)
            koffer(i, sd * 1.05, 1.4, 3.065, (.24, .5, .18), "koffer_b", -.1)
        infoschirm(F, i, "info_b", yi - .22, zf, -1, 3.18)
    else:
        bistro(F, K, i, zf)
    if kopf:
        querwand(i, K, yb, .06, "zug_nussbaum", zf, None, .068, glas=[(-1.10, zf + 1.05, -.52, zf + 1.85, .06), (.52, zf + 1.05, 1.10, zf + 1.85, .06)])
        q = Netz().rbox((.38, 0, 1.0), (.76, .04, 1.98), "zug_schale", .01)
        for sg in (-1, 1):
            q.rbox((.68, sg * .035, 1.02), (.11, .03, .025), "zug_chrom", .008)
        F.teil("fstuer", q, at(-.38, yb - .02, zf), art="dreh", grad=-88, text="Führerraum öffnen")
        F.wand(-1.42, yb - .04, zf, -.40, yb + .04, 3.4), F.wand(.40, yb - .04, zf, 1.42, yb + .04, 3.4)
        fuehrerraum(F, K, 1, yb, zf - .0, 6.45, loch, sl, "a", 1.9, 1.3, 3.28, wand="zug_schale_hell", geteilt=True, h=.72, bug="zug_schale")
        kanzel(i, zf)
        F.lampe(0, 5.6, 2.85, .7, 3.0)
        F.wand(-1.42, yb, .9, -1.34, 6.5, 3.3), F.wand(1.34, yb, .9, 1.42, 6.5, 3.3)
        for x in (1, -1):
            for dx, z, m in ((.82, 1.335, "weiss"), (.96, 1.365, "weiss"), (1.10, 1.395, "rot")):
                p = auf(K, 1, x * dx, z, -.012)
                q = Netz()
                lampe_rund(q, (0, 0, 0), .052, 1, "zug_licht" if m == "weiss" else "zug_licht_rot")
                a.add(q, at(*p, -x * .55))
                F.scheinwerfer(p, 1, m)
        wischer(a, K.stirn(1), auf(K, 1, -.10, 2.20), auf(K, 1, .16, 2.62), .8)
        l = [K.auf_stirn(1, rounded([(-.36, .84), (.36, .84), (.36, 1.24), (-.36, 1.24)], .08), .05)]
        for p in K.stirn_flaeche(1, rounded([(-.36, .84), (.36, .84), (.36, 1.24), (-.36, 1.24)], .08), .05):   # Fuge der Kupplungsklappe
            pass
        ring_ = [auf(K, 1, x, z, .001) for x, z in dense(rounded([(-.36, .86), (.36, .86), (.36, 1.26), (-.36, 1.26)], .08), .05)]
        a.tube(ring_ + ring_[:1], .004, "zug_dunkel", 5, cap=False)
    # Unterflur: glatte Wanne, Drehgestelle mit Schürzen
    u.rbox((0, -.3 if not kopf else -1.4, .70), (2.4, 9.6, .44), "zug_unterflur", .05)
    if kopf:
        u.rbox((0, 9.0, .62), (1.6, 1.6, .30), "zug_unterflur", .08)
    rad = radsatz(.46, 0).mesh("rad")
    g = drehgestell(2.6, .46, True, .53, True, "zug_dg").mesh("dg")
    for y in ((6.2, -6.6) if kopf else (6.6, -6.6)):
        F.gestell(y, g, (-1.3, 1.3), .46, rad)
    for e in ((-1,) if kopf else (-1, 1)):
        zylinder(u, (0, e * (L / 2 - .9), .82), (0, e * L / 2, .82), .09, "zug_dg", 18)
    # Dach
    for y in ((-4.5,) if kopf else (-4.5, 4.5)):
        d.rbox((0, y, 3.80), (1.5, 3.0, .22), "eclair_petrol", .09, 4)
        for k in range(12):
            d.rbox((0, y - 1.2 + k * .22, 3.905), (1.1, .05, .02), "zug_gitter", .004)
    if bar:
        dach_geraete(F, d, [(-.8, 1)], 3.80, (.9, 2.4), "eclair_petrol")
    return F


def bistro(F, K, i, zf):
    """Bar mit Theke, Rückbuffet, Kaffeemaschine, Kuchenvitrine, Hockern und Stehtischen."""
    x0 = .48                                                           # Vorderkante der Theke
    ya, yb = -4.4, .55
    ym, l = (ya + yb) / 2, yb - ya
    i.rbox((x0 + .22, ym, zf + .52), (.40, l, 1.04), "zug_nussbaum", .02, 3)
    for k in range(9):
        i.rbox((x0 + .015, ya + l * (k + .5) / 9, zf + .55), (.02, l / 9 - .05, .80), "zug_nussbaum", .006)
    i.rbox((x0 + .22, ym, zf + 1.065), (.54, l + .06, .045), "marmor_theke", .014, 3)
    i.rbox((x0 + .0, ym, zf + .06), (.03, l, .10), "messing", .006)
    i.tube([(x0 - .10, ya + .1, zf + .20), (x0 - .10, yb - .1, zf + .20)], .018, "messing", 12)
    F.wand(x0 - .02, ya, zf, x0 + .46, yb, zf + 1.08)
    F.wand(x0, ya - .03, zf, 1.4, ya + .02, zf + 1.08)
    i.rbox((1.22, ym, zf + .45), (.30, l, .90), "zug_schale", .01)     # Rückbuffet
    i.rbox((1.22, ym, zf + .915), (.32, l, .03), "marmor_theke", .008)
    i.rbox((1.345, ym, zf + 1.46), (.02, l, 1.05), "zug_nussbaum", .004)
    i.rbox((1.333, ym, zf + 1.40), (.006, l - .5, .80), "spiegel", .002)
    for z in (1.32, 1.66):
        i.rbox((1.27, ym, zf + z), (.20, l - .2, .02), "glas_klar", .004)
        i.rbox((1.27, ym, zf + z + .02), (.03, l - .2, .012), "zug_lichtband", .003)
    r = np.random.default_rng(5)
    for z in (1.33, 1.67):                                              # Flaschen und Gläser
        y = ya + .25
        while y < yb - .2:
            h = r.uniform(.20, .27)
            m = ["glas_flasche_gruen", "glas_flasche_braun", "glas_klar"][r.integers(3)]
            i.revolve([(1e-4, 0), (.034, .002), (.036, .02), (.036, h * .6), (.014, h * .78), (.013, h), (1e-4, h)], m, 14, "z", (1.25, y, zf + z))
            i.revolve([(.0365, h * .15), None, (.0365, h * .48)], ("papier", "gebaeck_c", "schrift_kupfer")[r.integers(3)], 14, "z", (1.25, y, zf + z))
            i.revolve([(.0135, h * .86), (.0145, h * .88), (.0145, h + .004), None, (1e-4, h + .004)], ("zug_hahn_rot", "schrift_dunkel", "messing")[r.integers(3)], 12, "z", (1.25, y, zf + z))
            y += r.uniform(.085, .16)
    y = ya + 1.0                                                        # Kaffeemaschine
    i.rbox((1.17, y, zf + 1.14), (.40, .66, .40), "zug_chrom", .04, 3)
    i.rbox((.96, y, zf + 1.24), (.06, .62, .14), "zug_schwarz", .015)
    for k in (-.18, .18):
        zylinder(i, (.96, y + k, zf + 1.10), (.96, y + k, zf + 1.18), .035, "zug_chrom", 18)
        i.tube([(.95, y + k, zf + 1.11), (.82, y + k, zf + 1.10)], .014, "zug_schwarz", 8)
    for k in range(5):
        i.revolve([(1e-4, 0), (.022, .001), (.036, .05), (.034, .05), (.020, .005)], "taste_weiss", 16, "z", (1.12, y - .24 + k * .12, zf + 1.345))
    v = ya + 2.6                                                        # Kuchenvitrine auf der Theke
    i.rbox((x0 + .22, v, zf + 1.24), (.40, 1.0, .30), "glas_klar", .01)
    i.rbox((x0 + .22, v, zf + 1.40), (.42, 1.02, .02), "zug_chrom", .006)
    i.rbox((x0 + .22, v, zf + 1.10), (.38, .98, .015), "zug_chrom", .004)
    for k in range(4):
        i.revolve([(1e-4, 0), (.085, 0), (.09, .045), (.06, .06), (1e-4, .055)], ("gebaeck_a", "gebaeck_b", "gebaeck_a", "gebaeck_c")[k], 22, "z", (x0 + .22, v - .36 + k * .24, zf + 1.112))
    for k in range(3):                                                  # Barhocker
        yy = ya + .6 + k * 1.55
        i.revolve([(.19, 0), (.19, .015), (.05, .035), (.025, .06), (.025, .68)], "zug_chrom", 28, "z", (.16, yy, zf))
        i.revolve([(1e-4, .66), (.15, .67), (.185, .70), (.18, .745), (.12, .765), (1e-4, .768)], "polster_leder", 28, "z", (.16, yy, zf))
        F.sitz(.16, yy, zf + .76, -90, "hocker")
    for k in range(4):                                                  # Pendelleuchten über der Theke
        yy = ya + .6 + k * 1.2
        zylinder(i, (x0 + .2, yy, 3.02), (x0 + .2, yy, 3.40), .005, "zug_schwarz", 6)
        i.revolve([(.02, 0), (.06, -.05), (.085, -.12)], "eclair_kupfer", 24, "z", (x0 + .2, yy, 3.02))
        i.revolve([(1e-4, -.13), (.05, -.10), (1e-4, -.05)], "zug_lichtband", 16, "z", (x0 + .2, yy, 3.02))
    i.rbox((-1.18, ym, zf + 1.03), (.30, l, .04), "zug_nussbaum", .014, 3)   # Fensterbrett zum Stehen
    F.wand(-1.36, ya, zf + .9, -1.03, yb, zf + 1.05)
    for yy in np.linspace(ya + .4, yb - .4, 4):
        wange(i, [(yy - .015, zf + .75), (yy + .015, zf + .75), (yy + .015, zf + 1.02), (yy - .015, zf + 1.02)], -1.35, -1.08, "messing", .003)
    F.schirm("info_b", .9, .5, at(1.32, .9, zf + 1.55, -HALF))
    # Sitznischen mit Tischen
    for y0 in (2.0, 3.95, 5.9):
        for sd in (-1, 1):
            for g, dy in ((0, -.82), (180, .82)):
                reihe(F, "nische", lambda: sitz_fern("polster_leder", "polster_leder"), y0 + dy, g, (sd * 1.10, sd * .60), zf, .50)
            tisch(i, sd * .90, y0, .84, .62, zf + .73, "marmor_theke", sd)
            i.revolve([(.05, 0), (.012, .015), (.012, .16)], "messing", 16, "z", (sd * 1.18, y0, zf + .745))
            i.revolve([(.035, .16), (.05, .22), (.035, .25), (1e-4, .255)], "zug_lichtband", 18, "z", (sd * 1.18, y0, zf + .745))
            i.revolve([(1e-4, 0), (.055, .001), (.07, .012)], "taste_weiss", 20, "z", (sd * .72, y0 + .12, zf + .746))
            i.revolve([(1e-4, .006), (.022, .007), (.036, .06), (.034, .06), (.020, .011)], "taste_weiss", 16, "z", (sd * .72, y0 + .12, zf + .746))


# ---- Schnellzugwagen zur Elektrolok ----------------------------------------------------------------------------------------------
def wagen_schnitt():
    return Schnitt([(0, 3.98), (.90, 3.88, 1.3), (1.42, 3.40, .42), (1.42, 1.15, 0), (1.38, .92, .05), (0, .92)])


def wagen(name):
    """Schnellzugwagen (Großraum, rot/creme) und Wagen des Dampfzugs (salon: Abteile, speise: Speisewagen)."""
    neu = name == "wagen"
    L = 21.4
    F = Fahrzeug(name, {"wagen": "Schnellzugwagen", "salon": "Salonwagen", "speise": "Speisewagen"}[name], L, art="wagen", vmax=200 if neu else 120, masse=40, kraft=0, leistung=0)
    s = wagen_schnitt()
    ye = L / 2 - .42
    K = Kasten(s, -ye, ye, dict(r=.002), dict(r=.002))
    a, i, u, d = F.z("aussen"), F.z("innen"), F.z("unten"), F.z("dach")
    A, B = ("lok_rot", "lok_creme") if neu else ("wagen_wein", "wagen_elfenbein")
    loch, reg, wins = [], [], []
    vm = s.v_z(3.42)
    reg += [([[(-20, -vm), (20, -vm), (20, vm), (-20, vm)]], "lok_dach")]
    if neu:
        reg += [(K.band(1.62, 1.86), B), (K.band(1.52, 1.565), B), (K.band(.9, 1.18), "lok_grau")]
    else:
        reg += [(K.band(1.96, 3.20), B), (K.band(1.90, 1.915), "schrift_messing"), (K.band(3.245, 3.26), "schrift_messing"), (K.band(1.86, 1.866), "schrift_messing")]
    ty = ye - .62
    tueren = [(e * ty, .78, sd) for e in (1, -1) for sd in (1, -1)]
    p, n = 1.92, 8
    fw = .72 if neu else .60
    ys = [(k - (n - 1) / 2) * p for k in range(n)]
    seitenfenster(K, [(y - fw, y + fw, 2.02, 3.02, .09 if neu else .035) for y in ys], loch, wins)
    if neu:
        reg.append(([K.seite(ys[0] - fw - .16, 1.94, ys[-1] + fw + .16, 3.10, .10, sd) for sd in (1, -1)], "zug_maske"))
    z0 = 1.20
    tueroeffnungen(K, tueren, z0, 3.20, loch)
    K.haut(a, A, loch, reg, enden=(False, False), step=1.0)
    for S, w, f in wins:
        scheibe(a, S, w, f, rand="zug_gummi" if neu else "messing", breite=.022 if neu else .028, glas="glas_zug" if neu else "glas_klar")
    drehtuer(F, K, a, tueren, z0, 3.20, A, reg, fenster=(.21, 2.02, 2.98), griff_mat="zug_chrom" if neu else "messing", innen="zug_innen" if neu else "zug_mahagoni", fr=.07 if neu else .03)
    for y, w, sd in tueren:                                             # Trittbretter
        for x, z in ((1.50, .98), (1.52, .66)):
            u.rbox((sd * x, y, z), (.30, w, .035), "zug_riffel", .006)
            u.rbox((sd * (x + .15), y, z), (.012, w, .045), "zug_warngelb" if neu else "messing", .003)
        for s2 in (-1, 1):
            wange(u, [(y + s2 * w / 2 - .01, .62), (y + s2 * w / 2 + .01, .62), (y + s2 * w / 2 + .01, 1.0), (y + s2 * w / 2 - .01, 1.0)], sd * 1.36, sd * 1.66, "zug_schwarz", .002)
        F.wand(sd * 1.38, y - w / 2, .90, sd * 1.65, y + w / 2, .998)
    t1 = {"wagen": "GRANDE LIGNE", "salon": "ORIENT ÉTOILE", "speise": "WAGON RESTAURANT"}[name]
    for sd in (1, -1):
        if neu:
            schrift(a, K, t1, "BebasNeue", .20, "schrift_dunkel", 0, 1.67, sd, .04)
        else:
            schrift(a, K, t1, "BebasNeue", .20, "schrift_messing", 0, 3.29, sd, .09)
            schrift(a, K, "No 231" if name == "salon" else "No 232", "BebasNeue", .13, "schrift_messing", 0, 1.50, sd, .04)
            for y in np.arange(-9.2, 9.3, .46):                          # Nietreihen
                bolts(a, [(sd * (s.x_z(1.80) - .001), y, 1.80), (sd * (s.x_z(3.30) - .001), y, 3.32)], (sd, 0, 0), .010, A, .006)
    # Innenraum
    zf = ZF
    wm = "zug_innen_warm" if neu else "zug_mahagoni"
    innenhaut(i, K, wm if neu else "zug_innen_warm", .07, zf - .02, -ye, ye, loch)
    bm = "zug_boden" if neu else "zug_teppich_rot"
    boden(F, K, i, -ye, ye, zf, bm, (), innen=False)
    seitenwaende(F, K, -ye, ye, zf, tueren)
    decke(i, K, -ye + .03, ye - .03, 3.52, "zug_decke" if neu else "zug_innen_warm", .95)
    for e in (-1, 1):
        endwand(F, K, a, i, e, zf, A if neu else B, "zug_innen" if neu else "zug_mahagoni")
        querwand(i, K, e * 8.55, .05, "zug_nussbaum" if neu else "zug_mahagoni", zf, (-.40, zf + .003, .40, zf + 2.05, .04 if neu else .16), glas=[(-1.15, zf + .95, -.55, zf + 1.92, .05), (.55, zf + .95, 1.15, zf + 1.92, .05)])
        for sg in (-1, 1):
            F.wand(sg * .40, e * 8.55 - .03, zf, sg * 1.4, e * 8.55 + .03, 3.4)
        i.rbox((0, e * 9.4, 3.60), (.5, .5, .02), "zug_lichtband", .01)
        F.lampe(0, e * 9.4, 3.2, .5, 3.0)
        feuerloescher(i, 1.22, e * 8.72, zf + .35)
    if neu:
        lichtbaender(F, i, -8.3, 8.3, 3.56, (0,), .6, .22)
        sitz = lambda: sitz_fern("polster_rot", "polster_rot")
        k, y = 0, -8.0
        while y < 7.8:
            if abs(y) < .55:
                y = .52
            reihe(F, "sitz", sitz, y, 0 if y < 0 else 180, (-1.08, -.58, .58, 1.08), zf, .5)
            y += .96
            k += 1
        for sd in (-1, 1):
            tisch(i, sd * .90, -.02, .84, .50, zf + .73, "zug_nussbaum", sd)
            ablage(i, sd * (s.x_z(3.10) - .075), -8.4, 8.4, 3.10, sd, .44)
            for y, m in ((-5.2, "koffer_a"), (-1.9, "polster_leder"), (2.4, "koffer_b"), (6.0, "koffer_a")):
                koffer(i, sd * 1.08, y + sd * .4, 3.145, (.28, .56, .22), m, .08 * sd)
        infoschirm(F, i, "info_a", 8.42, zf, -1, 3.30)
        infoschirm(F, i, "info_b", -8.42, zf, 1, 3.30)
    else:
        for y in np.arange(-7.6, 7.7, 1.9):                              # Messingleuchten an der Decke
            i.revolve([(.10, 3.62), (.10, 3.60), (.03, 3.585), (.02, 3.50), None, (.05, 3.49), (.055, 3.47)], "messing", 24, "z", (0, y, 0))
            i.revolve([(.05, 3.47), (.10, 3.42), (.115, 3.36), (.09, 3.30), (1e-4, 3.28)], "zug_lichtband", 24, "z", (0, y, 0))
            F.lampe(0, y, 3.15, .55, 3.6)
        for sd in (-1, 1):                                              # Holztäfelung unter und zwischen den Fenstern
            x = s.x_z(1.6) - .085
            i.rbox((sd * x, 0, zf + .38), (.03, 17.0, .74), "zug_mahagoni", .006)
            i.rbox((sd * (x - .01), 0, zf + .775), (.05, 17.0, .035), "messing" if False else "zug_mahagoni", .012)
            for k in range(n + 1):
                yy = ys[0] - p / 2 + k * p
                i.rbox((sd * x, yy, zf + 1.30), (.035, p - fw * 2 - .10, 1.08), "zug_mahagoni", .006)
                i.rbox((sd * (x - .02), yy, zf + 1.30), (.012, p - fw * 2 - .24, .90), "zug_nussbaum", .006)
            for y in ys:                                                # Vorhänge, seitlich gerafft, Messingstange
                i.tube([(sd * (x - .03), y - fw - .07, 3.07), (sd * (x - .03), y + fw + .07, 3.07)], .009, "messing", 8)
                for s2 in (-1, 1):
                    P = []
                    for zz, sp, mm in ((3.06, .20, .0), (2.6, .17, .0), (2.28, .10, .02), (2.18, .08, .025), (2.02, .13, .0)):
                        P.append([(sd * (x - .045 + .018 * math.cos(t * 9)), y + s2 * (fw + .06 - mm - sp * t / 3.0), zz) for t in np.linspace(0, 3, 28)])
                    for fl in (False, True):
                        i.grid(P, "vorhang_rot", flip=fl)
                    i.rbox((sd * (x - .045), y + s2 * (fw - .0), 2.20), (.05, .09, .022), "messing", .008)
            i.rbox((sd * (s.x_z(3.10) - .095), 0, 3.10), (.05, 17.0, .06), "zug_mahagoni", .014)
        if name == "salon":
            bank = lambda: bank_alt(.98)
            for k in range(n):
                y = ys[k]
                for sd in (-1, 1):
                    for g, dy in ((0, -.50), (180, .50)):
                        F.viel("bank", bank, at(sd * .85, y + dy, zf, 0 if g == 0 else math.pi))
                        for dx in (-.23, .23):
                            F.sitz(sd * .85 + dx, y + dy, zf + .45, g)
                        v = 1 if g == 0 else -1
                        F.wand(sd * .36, y + dy - .24, zf, sd * 1.34, y + dy + .24, zf + .45)
                        F.wand(sd * .36, y + dy - v * .28, zf, sd * 1.34, y + dy - v * .44, zf + 1.3)
                    i.rbox((sd * 1.24, y, zf + .70), (.20, .34, .026), "zug_mahagoni", .010, 3)
                    x = sd * (s.x_z(3.12) - .07)
                    i.tube([(x - sd * .34, y - .85, 3.13), (x - sd * .34, y + .85, 3.13)], .012, "messing", 8)
                    for t in np.linspace(-.8, .8, 9):                    # Gepäcknetz aus Messingstäben
                        i.tube([(x, y + t, 3.10), (x - sd * .34, y + t, 3.13)], .006, "messing", 6)
                    if (k + (sd > 0)) % 3 == 0:
                        koffer(i, x - sd * .19, y, 3.115, (.28, .56, .18), "polster_leder", 0)
        else:
            stuhl = lambda: stuhl_alt()
            for k in range(n):
                y = ys[k]
                for sd, w2 in ((-1, .92), (1, .50)):
                    xt = sd * (1.30 - w2 / 2)
                    i.rbox((xt, y, zf + .735), (w2, .72, .03), "tischdecke", .012, 3)
                    for q0, q1, n_ in (((xt - w2 / 2, y - .36), (xt + w2 / 2, y - .36), (0, -1, 0)), ((xt + w2 / 2, y + .36), (xt - w2 / 2, y + .36), (0, 1, 0)), ((xt - sd * w2 / 2, y - .36), (xt - sd * w2 / 2, y + .36), (-sd, 0, 0))):
                        t = np.linspace(0, 1, 26)
                        nx = np.array(n_, float)
                        ro = [[np.array([q0[0] + (q1[0] - q0[0]) * tt, q0[1] + (q1[1] - q0[1]) * tt, zf + zz]) + nx * (.004 + kk * (.016 + .012 * math.sin(tt * 40))) for tt in t] for zz, kk in ((.745, 0), (.70, .6), (.56, 1.0))]
                        for fl in (False, True):
                            i.grid(ro, "tischdecke", flip=fl)
                    i.tube([(xt + sd * (w2 / 2 - .06), y, zf + .72), (xt + sd * (w2 / 2 - .06), y, zf)], .025, "messing", 12)
                    F.wand(xt - w2 / 2, y - .34, zf, xt + w2 / 2, y + .34, zf + .75)
                    pl = [xt - .23, xt + .23] if w2 > .6 else [xt]
                    for x in pl:
                        for g, dy in ((0, -.66), (180, .66)):
                            F.viel("stuhl", stuhl, at(x, y + dy, zf, 0 if g == 0 else math.pi))
                            F.sitz(x, y + dy, zf + .47, g)
                            v = 1 if g == 0 else -1
                            F.wand(x - .2, y + dy - .2, zf, x + .2, y + dy + .2, zf + .46)
                            ty_ = y + dy - v * -.46 if False else y - v * .20
                            i.revolve([(1e-4, 0), (.075, .001), (.10, .010), (.128, .016), (.128, .019), (.075, .006), (1e-4, .005)], "taste_weiss", 28, "z", (x, ty_, zf + .756))
                            for sx, l_ in ((-.16, .19), (.16, .20)):
                                i.rbox((x + sx, ty_, zf + .757), (.018, l_, .005), "zug_chrom", .002)
                            xg = x + v * .10
                            i.revolve([(1e-4, 0), (.032, .001), (.005, .008), (.004, .085), (.030, .11), (.036, .16), (.030, .19)], "glas_klar", 18, "z", (xg, y - v * .06, zf + .756))
                    xl = sd * 1.20                                       # Tischlampe
                    i.revolve([(.055, 0), (.05, .012), (.010, .03), (.010, .20)], "messing", 18, "z", (xl, y, zf + .75))
                    i.revolve([(.085, .18), (.055, .30)], "lampenschirm_rot", 24, "z", (xl, y, zf + .75))
                    i.revolve([(1e-4, .20), (.025, .22), (1e-4, .26)], "zug_lichtband", 12, "z", (xl, y, zf + .75))
    # Unterseite
    u.rbox((0, 0, .98), (2.3, 2 * ye - .6, .12), "zug_unterflur", .02)
    for sg in (-1, 1):
        balken(u, (sg * 1.18, -ye + .1, .88), (sg * 1.18, ye - .1, .88), .10, .20, "zug_unterflur", form="U")
        if neu:
            kasten_unten(u, -3.6, -.8, .38, .90, sg * .40, sg * 1.32, "zug_unterflur", 3)
            kasten_unten(u, .2, 2.4, .42, .90, sg * .40, sg * 1.32, "zug_unterflur", 2)
        else:                                                           # Sprengwerk
            u.tube([(sg * 1.12, -5.0, .86), (sg * 1.12, -1.7, .42), (sg * 1.12, 1.7, .42), (sg * 1.12, 5.0, .86)], .032, "zug_schwarz", 10)
            for y in (-1.7, 1.7):
                balken(u, (sg * 1.12, y, .42), (sg * 1.12, y, .90), .08, .08, "zug_schwarz")
            kasten_unten(u, -1.3, .9, .46, .90, sg * .55, sg * 1.02, "zug_schwarz", 2)
        behaelter(u, 2.8, 4.2, sg * .7, .68, .17)
    if neu:
        rad = radsatz(.46, 2).mesh("rad")
        g = drehgestell(2.5, .46, False, .55, False).mesh("dg")
    else:
        rad = radsatz(.46, 0).mesh("rad")
        g = drehgestell(2.5, .46, False, .55, False, "zug_schwarz").mesh("dg")
    for y in (7.0, -7.0):
        F.gestell(y, g, (-1.25, 1.25), .46, rad)
    for e in (1, -1):
        u.rbox((0, e * (ye - .04), 1.02), (2.5, .10, .26), "zug_schwarz", .02)
        for x in (-.875, .875):
            puffer(u, x, e * (ye - .19), 1.05, e)
        if e > 0:
            haken(u, e * (ye - .02), 1.03, e)
        for x in (-1.12, 1.12):                                          # Schlusslichter
            p_ = np.array([x, e * (ye + .005), 1.42])
            lampe_rund(a, p_, .055, e, "zug_licht_rot", "zug_schwarz")
            F.scheinwerfer(p_, e, "rot")
    # Dach
    for y in np.arange(-8, 8.1, 2.0 if neu else 1.6):
        if neu:
            d.revolve([(.16, 3.96), (.16, 4.01), (.12, 4.05), (1e-4, 4.055)], "lok_dach", 24, "z", (0, y, 0))
        else:
            for x in (-.45, .45):
                d.revolve([(.07, 3.88), (.06, 4.02), None, (.11, 4.02), (.10, 4.07), (1e-4, 4.10)], "lok_dach", 20, "z", (x, y, 0))
    return F


def stuhl_alt():
    """Speisewagenstuhl: Mahagoni, Samt, Messingnägel."""
    b = Netz()
    cloth(b, capsule(-.17, .43, .18, .45, .08, .08), .42, "polster_gruen", .03)
    b.rbox((0, 0, .385), (.43, .43, .05), "zug_mahagoni", .012)
    for sx in (-1, 1):
        b.tube([(sx * .185, .185, .38), (sx * .185, .20, .0)], [.022, .014], "zug_mahagoni", 10)
        b.tube([(sx * .185, -.26, .0), (sx * .185, -.19, .38), (sx * .185, -.21, .62), (sx * .18, -.27, .98)], [.014, .021, .020, .016], "zug_mahagoni", 10)
    cloth(b, capsule(-.225, .56, -.275, .92, .055, .05), .32, "polster_gruen", .025)
    b.tube([(-.19, -.27, .97), (-.10, -.285, 1.005), (.10, -.285, 1.005), (.19, -.27, .97)], .022, "zug_mahagoni", 12)
    return b


MODELLE = {
    "regio_kopf": lambda: regio("regio_kopf", True), "regio_mitte": lambda: regio("regio_mitte", False),
    "eclair_kopf": lambda: eclair("eclair_kopf"), "eclair_mitte": lambda: eclair("eclair_mitte"), "eclair_bar": lambda: eclair("eclair_bar"),
    "wagen": lambda: wagen("wagen"), "salon": lambda: wagen("salon"), "speise": lambda: wagen("speise"),
}
