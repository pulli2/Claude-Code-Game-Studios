"""Verano Supermarkt. Grundstück 72 x 50 m, Ursprung in der Mitte, Straße bei y = -25. Aufruf: python supermarkt.py <ausgabeordner>

Parkplatz vorn, Markt hinten: Windfang mit Pfandautomat, Obst und Gemüse, Bäckerei, Käse- und Wursttheke, Gänge, Kühlwand, Tiefkühltruhen,
vier Kassen, drei Selbstbedienungskassen; dahinter Lager mit Laderampe, Kühlraum, Pausenraum, Büro und WC.
"""
from lader import *  # noqa: F401,F403

XA, XE, Y0, YM, Y1 = -24.0, 12.0, -3.0, 16.0, 22.5               # Außenkanten, Rückwand des Verkaufsraums
W = .36
H0, HA, TOP = 4.6, 3.9, 6.0                                      # Decke, Höhe der Glasfront, Dach
VA, VE, VY = -20.6, -14.6, -6.2                                  # Windfang vor der Front
F, WI = "fassade_markt", "wand_markt"
GRUEN = "lack_verano"


# ---- Hülle ----------------------------------------------------------------------------------------------------------------------
def huelle(H):
    b = H.z("bau_fassade")
    q = lambda x: x - XA
    gl = [(-13.9, 10.4)]
    T = mauer(H, "bau_wand", (XA, Y0), (XE, Y0), 0, TOP, W, F, WI, [loch(q((VA + VE) / 2), VE - VA, 0, 3.3, 0, True, "alu_anthrazit"), loch(q((gl[0][0] + gl[0][1]) / 2), gl[0][1] - gl[0][0], .0, HA, 0, True, "alu_anthrazit")])
    glasfront(H, at((gl[0][0] + gl[0][1]) / 2, Y0 + .10, 0), gl[0][1] - gl[0][0], HA, 9, (.45, 2.7))
    tore = [loch(y - Y0, w, 0, h, 0, True, "alu_anthrazit") for y, w, h in ((18.2, 3.0, 3.1),)]
    mauer(H, "bau_wand", (XE, Y0), (XE, Y1), 0, TOP, W, F, WI, tore)
    fen = [(XE - x, 1.5, 1.2, 1.2, 1, None, None) for x in (-1.6, 2.2)]
    T = mauer(H, "bau_wand", (XE, Y1), (XA, Y1), 0, TOP, W, F, WI, [loch(f[0], f[1], f[2], f[3]) for f in fen] + [loch(XE + 21.6, 1.05, 0, 2.15, 0, True, "alu_anthrazit")])
    for f in fen:
        alufenster(H, T, *f[:4], .14, teilung=1, glas="glas_klar")
    drehtuer(H, "hinten", at(-21.6, Y1, 0, math.pi) @ at(0, .1, 0), 1.05, 2.15, .16, "alu_anthrazit", text="Lieferantentür")
    mauer(H, "bau_wand", (XA, Y1), (XA, Y0), 0, TOP, W, F, WI)
    # Holzlamellen an den Seiten und über der Front
    def lam(n, h):
        def netz():
            q = Netz()
            for k in range(n):
                q.rbox((k * .16, -.05, h / 2), (.07, .06, h), "lamelle_holz", .008, 1)
            return q
        return netz
    for x in np.arange(-13.9, 10.4 - .1, 1.6):
        H.viel("bau_lamelle_oben", lam(10, TOP - HA - .55), at(x + .08, Y0 - .02, HA + .30))
    for y in np.arange(1.0, 13.0, 1.6):
        H.viel("bau_lamelle_seite", lam(10, 3.6), at(XE + .02, y, 1.0, HALF)), H.viel("bau_lamelle_seite", lam(10, 3.6), at(XA - .02, y + 1.6, 1.0, -HALF))
    for p, e in (((XE, Y0), (XE, 16.6)), ((XE, 19.8), (XE, Y1)), ((XA, Y1), (XA, Y0)), ((XE, Y1), (XA + 3, Y1))):
        gesims(b, p, e, 0, [(0, 0), (.05, 0), (.05, .42), (0, .46)], "granit", .0)
    attika(H, XA, Y0, XE, Y1, TOP, .7)
    H.z("bau_dach").rbox(((XA + XE) / 2, (Y0 + Y1) / 2, TOP - .3), (XE - XA - .8, Y1 - Y0 - .8, .2), "attika_innen", .01, 1)
    # Vordach mit Holzuntersicht und Stützen
    vx0, vx1, vy = -14.4, 11.4, -6.4
    b.rbox(((vx0 + vx1) / 2, (vy + Y0) / 2, HA + .16), (vx1 - vx0, Y0 - vy, .26), "alu_anthrazit", .015, 2)
    lamellendecke(H.z("bau_untersicht"), vx0 + .1, vy + .1, vx1 - .1, Y0 - .02, HA + .03, .14, "lamelle_holz")
    for x in (-13.6, -7.4, -1.2, 5.0, 10.8):
        b.tube([(x, vy + .4, 0), (x, vy + .4, HA + .05)], .075, "alu_anthrazit", 16), b.revolve([(.0005, .02), (.15, .02), (.15, 0)][::-1], "alu_anthrazit", 20, "z", (x, vy + .4, 0)), H.wand(x - .08, vy + .32, 0, x + .08, vy + .48, HA)
    for x in np.arange(-11.6, 10.5, 4.2):
        H.viel("bau_einbauspot", lambda: Netz().revolve([(.0005, 0), (.07, 0), (.085, -.012), (.09, .01)], "leuchte_aussen", 20, "z"), at(x, -4.7, HA - .055)), H.lampe(x, -4.7, HA - .12, 1.6, 6.5, art="aussen")
    # Schriftzug
    schild_b = 12.4
    b.rbox((-2, Y0 - .14, TOP + .28), (schild_b, .16, 2.5), GRUEN, .03, 2)
    for x in (-5.6, 1.6):
        b.rbox((x, Y0 + .2, TOP + .2), (.10, .6, .10), "gestell_schwarz", .01, 1)
    leuchtbuchstaben(H, "verano", at(-1.0, Y0 - .225, TOP - .28), 2.0, "schrift_licht", .09, FETT, .02)
    _blatt_logo(H.z("bau_schrift"), at(-6.5, Y0 - .23, TOP + .25), .85)
    leuchtbuchstaben(H, "FRISCHEMARKT", at(XE + .10, 4.6, TOP - .95, HALF), .62, "schrift_licht", .08, FETT, .05), leuchtbuchstaben(H, "FRISCHEMARKT", at(XA - .10, 9.0, TOP - .95, -HALF), .62, "schrift_licht", .08, FETT, .05)
    d = at(0, 0, TOP + .08)
    for x, y in ((-18, 12), (-13, 12), (-4, 17), (3, 17)):
        klimageraet(H, d @ at(x, y, 0))
    for i in range(5):                                           # Solarmodule
        for j in range(3):
            H.viel("bau_solar", lambda: Netz().rbox((0, 0, 0), (1.7, 1.05, .035), "solarzelle", .004, 1).rbox((0, .46, -.19), (1.6, .03, .36), "alu_hell", .004, 1), d @ at(-9 + i * 2.1, 3.2 + j * 2.4, .36, 0, .32))
    for x, y, r in ((-14.2, Y0, 0), (11.2, Y0, 0), (XE, 15.6, HALF), (XA, 8, -HALF), (-10, Y1, math.pi)):
        kamera(H, at(x, y, 3.7 if y == Y0 else 4.6, r))


def _blatt_logo(b, T, s):
    """Zwei Blätter, das Zeichen des Markts."""
    def bl(a, sp):
        k = [(sp * t, .30 * math.sin(math.pi * t) ** .8 * sp * e) for e in (1, -1) for t in (np.linspace(0, 1, 14) if e > 0 else np.linspace(1, 0, 14)[1:-1])]
        return [((x * math.cos(a) - y * math.sin(a)) * s, (x * math.sin(a) + y * math.cos(a) - .45) * s) for x, y in k]
    extrude(b, bl(1.15, 1.0), 0, .05, "leucht_blatt", T, .008), extrude(b, bl(2.25, .78), 0, .05, "leucht_blatt2", T, .008)


# ---- Räume --------------------------------------------------------------------------------------------------------------------------
def raeume(H):
    x0, x1, y0 = XA + W, XE - W, Y0 + W
    b = H.z("bau_innen")
    zimmerflaeche(H, x0, y0, x1, YM, H0, "boden_markt", "decke_markt", e=1.6, sockel="gestell_schwarz")
    H.extra["raeume"][-1][6] = .62
    fl = lambda *a, m, z=.006: H.z("markt_boden").flat([(x, y, z) for x, y in rechteck(*a)], m, n=(0, 0, 1))
    fl(-23.6, .6, -12.4, 9.6, m="parkett_fisch"), fl(-23.6, 11.4, -8.4, YM, m="boden_theke"), fl(5.2, 5.0, x1, YM, m="boden_kalt")
    for a in ((-23.6, .5, -12.3, .6), (-23.6, 9.6, -12.3, 9.7), (-12.4, .5, -12.3, 9.7), (-23.6, 11.3, -8.3, 11.4), (-8.4, 11.3, -8.3, YM), (5.1, 4.9, x1, 5.0), (5.1, 4.9, 5.2, YM)):
        fl(*a, m="messing_matt", z=.0068)
    # Rückwand
    q = lambda x: x - x0
    T = innen(H, (x0, YM), (x1, YM), H0, WI, "wand_lager", [loch(q(-7.55), 1.5, 0, 2.25, 0, True, "stahl_gebuerstet")], innen=None)
    zwei(H, "lager", at(-7.55, YM, 0), 1.5, ["Lager"])
    innen(H, (-3.0, Y1 - W), (-3.0, YM + .2), H0, "wand_warm", "wand_lager", [loch(Y1 - W - 20.6, .98, 0, 2.12, 0, True)], t=.16)
    drehtuer(H, "pause", at(-3.0, 20.6, 0, -HALF), schild=["Personal"], text="Personal", mat="tuer_eiche", rahmen="alu_anthrazit")
    innen(H, (4.2, YM + .2), (4.2, Y1 - W), H0, "wand_warm", "wand_lager", t=.16)
    innen(H, (.9, YM + .2), (.9, Y1 - W), H0, "wand_warm", "wand_warm", [loch(20.6 - YM - .2, .98, 0, 2.12, 0, True)], t=.16)
    drehtuer(H, "buero", at(.9, 20.6, 0, -HALF) @ at(0, -.16, 0), schild=["Marktleitung"], text="Marktleitung")
    # Wandfarben und Schilder
    w = H.z("markt_wand")
    platte = lambda x, y, r, l, h, m, z=0: w.add(Netz().rbox((0, -.012, z + h / 2), (l, .02, h), m, .003, 1), at(x, y, 0, r))
    platte(-16.0, YM, 0, 15.2, H0 - .5, "wand_fliese_verano"), platte(x0, 5.0, HALF, 11.0, 2.9, "holz_wand", 0)
    platte(x0, 5.0, HALF, 11.0, .9, GRUEN, 2.92)
    platte(x1, 9.0, -HALF, 12.6, 1.1, "holz_wand", 3.1), platte(-.6, YM, 0, 12.0, 1.1, "holz_wand", 3.1)
    text(w, "FRISCH. JEDEN TAG.", FETT, .62, "papier", at(x1 - .024, 9.0, 3.42, -HALF), .03, space=.05), text(w, "AUS DER REGION", FETT, .62, "papier", at(-.6, YM - .024, 3.42), .03, space=.05)
    r_ = H.z("markt_decke")
    for y in (4.4, 12.6):                                        # Lüftungsrohre unter der dunklen Decke
        r_.tube([(-12.4, y, 4.18), (x1 - .1, y, 4.18)], .24, "wickelfalz", 24)
        for x in np.arange(-11.8, x1 - .4, 1.5):
            r_.revolve([(.245, -.02), (.262, -.02), (.262, .02), (.245, .02)], "wickelfalz", 24, "x", (x, y, 4.18))
        for x in np.arange(-10.4, x1 - 1, 3.05):
            r_.rbox((x + .75, y, 3.945), (.70, .20, .05), "gestell_grau", .008, 1).tube([(x, y, 4.40), (x, y, H0)], .008, "gestell_schwarz", 5)
    return fl


def lichtband(H, x0, y0, x1, y1, z=3.5, e=1.5, n=3):
    """Abgehängte Lichtlinie über einem Gang."""
    L, rz = math.dist((x0, y0), (x1, y1)), math.atan2(y1 - y0, x1 - x0)
    M = at((x0 + x1) / 2, (y0 + y1) / 2, z, rz)
    H.z("markt_licht").add(Netz().rbox((0, 0, .035), (L, .07, .07), "gestell_schwarz", .006, 1).rbox((0, 0, -.004), (L - .04, .05, .010), "led_feld", .003, 1), M)
    for k in np.linspace(-L / 2 + .3, L / 2 - .3, max(2, round(L / 3))):
        H.z("markt_licht").add(Netz().tube([(k, 0, .07), (k, 0, H0 - z)], .003, "gestell_schwarz", 5), M)
    for k in range(n):
        p = M @ np.array([(k + .5) / n * L - L / 2, 0, -.05, 1])
        H.lampe(*p[:3], e, 7.0)


def windfang(H):
    """Gläserner Vorbau mit Fußmatte, Pfandautomat und Körben."""
    m, w, d = (VA + VE) / 2, VE - VA, Y0 - VY
    glasfront(H, at(m, VY, 0), w, 3.2, 6, (2.5,), tuer=(0, 2.0, 2.5)), automatiktuer(H, 0, at(m, VY, 0), 2.0, 2.5)
    glasfront(H, at(VA, (VY + Y0) / 2, 0, -HALF), d, 3.2, 3, (2.5,)), glasfront(H, at(VE, (VY + Y0) / 2, 0, HALF), d, 3.2, 3, (2.5,))
    glasfront(H, at(m, Y0 + .1, 0), w, 3.25, 6, (2.5,), tuer=(0, 2.0, 2.5)), automatiktuer(H, 1, at(m, Y0 + .1, 0), 2.0, 2.5)
    b = H.z("bau_dach")
    b.rbox((m, (VY + Y0) / 2, 3.36), (w + .5, d + .3, .28), "alu_anthrazit", .02, 2), b.rbox((m, VY - .12, 3.36), (w + .5, .03, .20), "band_verano", .006, 1)
    zimmerflaeche(H, VA + .1, VY + .1, VE - .1, Y0, 3.2, "boden_markt", "decke_markt", e=1.0, sockel=None)
    H.extra["raeume"][-1][6] = .6
    H.z("markt_boden").rbox((m, -4.6, .006), (3.4, 2.4, .012), "fussmatte", .004, 1)
    for x in (m - 1.6, m + 1.6):
        ledfeld(H, x, -4.6, 3.2, 1.0, 5.0)
    # Pfandautomat
    T = at(VA + .12, -4.5, 0, HALF)
    q = Netz().rbox((0, .42, .98), (1.0, .84, 1.96), GRUEN, .02, 2).rbox((0, -.004, 1.18), (.62, .02, .62), "geraet_schwarz", .01, 1).revolve([(.11, 0), (.15, 0), (.16, -.03), (.13, -.035), (.11, 0)], "alu_hell", 32, "y", (0, -.01, 1.24)).revolve([(.0005, 0), (.112, 0)], "gestell_schwarz", 28, "y", (0, -.008, 1.24)).rbox((.0, -.008, .72), (.36, .02, .10), "geraet_schwarz", .006, 1)
    aufdruck(q, "pfand", -.40, 1.52, -.40 + .30, 1.92, -.002), q.rbox((.22, -.012, 1.72), (.34, .02, .24), "geraet_schwarz", .006, 1)
    H.z("windfang").add(q, T), wand_T(H, T, -.5, 0, 0, .5, .84, 1.96)
    aushang(H, at(VE - .11, -4.6, 1.6, -HALF), 1.2, .9, 33)
    for x, y in ((VE - .5, -5.6), (-12.9, 1.75), (-12.9, 2.3)):
        H.viel("einkaufskorb_stapel", korbstapel, at(x, y, 0))


def korb(q=None, z=0.0):
    q = q or Netz()
    for k in range(5):
        a = k / 4
        w, d = .40 + .06 * a, .27 + .04 * a
        q.tube([(-w / 2, -d / 2, z + .02 + a * .20), (w / 2, -d / 2, z + .02 + a * .20), (w / 2, d / 2, z + .02 + a * .20), (-w / 2, d / 2, z + .02 + a * .20), (-w / 2, -d / 2, z + .02 + a * .20)], .006 if k < 4 else .010, "korb_gruen", 5, False)
    q.rbox((0, 0, z + .02), (.39, .26, .008), "korb_gruen", .002, 1)
    for s in range(-4, 5):
        for e in (-1, 1):
            q.rbox((s * .046, e * .145, z + .12), (.016, .006, .20), "korb_gruen", .001, 1)
    return q


def korbstapel():
    q = Netz().rbox((0, 0, .06), (.50, .36, .05), "gestell_schwarz", .01, 1)
    for i in range(7):
        korb(q, .09 + i * .065)
    q.tube([(-.20, 0, .72), (-.18, 0, .86), (.18, 0, .86), (.20, 0, .72)], .008, "gestell_schwarz", 6)
    return q


def wagen():
    """Einkaufswagen, Front nach -y."""
    q = Netz()
    m = "chrom_matt"
    R = lambda z, w, a, e: [(-w / 2, a, z), (w / 2, a, z), (w / 2, e, z), (-w / 2, e, z), (-w / 2, a, z)]
    ring = lambda t: (.46 + .10 * t, -.40 - .06 * t, .30 + .06 * t, .46 + .50 * t)
    for t in (0, .25, .5, .75, 1):
        w, a, e, z = ring(t)
        q.tube(R(z, w, a, e), .0055 if t < 1 else .009, m, 5, False)
    for i in range(9):
        k = i / 8 - .5
        q.tube([(k * .46, .30, .46), (k * .46, -.40, .46), (k * .56, -.46, .96)], .0032, m, 4, False)
    for i in range(10):
        k = i / 9
        for e in (-1, 1):
            q.tube([(e * .23, -.40 + .70 * k, .46), (e * .28, -.46 + .82 * k, .96)], .0032, m, 4, False)
    for i in range(7):
        k = i / 6 - .5
        q.tube([(k * .46, .30, .46), (k * .56, .36, .96)], .0032, m, 4, False)
    for e in (-1, 1):
        q.tube([(e * .20, -.42, .10), (e * .21, .10, .20), (e * .235, .34, .42), (e * .28, .40, .98), (e * .27, .47, 1.03)], .012, m, 7), q.tube([(e * .21, .20, .26), (e * .24, .40, .10)], .012, m, 7), q.tube([(e * .21, -.30, .12), (e * .22, -.34, .46)], .010, m, 6)
        for y in (-.42, .41):
            q.revolve([(.0005, -.016), (.045, -.016), (.052, -.010), (.052, .010), (.045, .016), (.0005, .016)], "gummi_grau", 14, "x", (e * (.20 if y < 0 else .24), y, .053)), q.rbox((e * (.20 if y < 0 else .24), y, .10), (.040, .03, .03), "gestell_grau", .004, 1)
    q.tube([(-.29, .47, 1.03), (.29, .47, 1.03)], .016, GRUEN, 10), q.rbox((0, .455, 1.03), (.16, .03, .055), GRUEN, .006, 1)
    q.rbox((0, .33, .80), (.44, .012, .24), "korb_gruen", .004, 1)
    return q


def wagenreihe(H, x, y, rz, n, dy=.27):
    for i in range(n):
        H.viel("einkaufswagen", wagen, at(x, y, 0, rz) @ at(0, i * dy, 0))
    wand_T(H, at(x, y, 0, rz), -.3, -.46, 0, .3, .47 + (n - 1) * dy, 1.0)


# ---- Obst und Gemüse --------------------------------------------------------------------------------------------------------------------
PREIS = {"apfel": "1,99", "birne": "2,49", "zitrone": "0,49", "limette": "0,39", "kiwi": "0,35", "avocado": "1,29", "granatapfel": "1,79", "zwiebel": "1,19", "suesskartoffel": "2,29", "ingwer": "5,99", "litschi": "4,49", "banane": "1,39", "orange": "2,19", "tomate": "2,99",
         "kartoffel": "1,49", "gurke": "0,79", "moehre": "0,99", "lauch": "1,29", "salat": "1,09", "rotkohl": "0,89", "kohl": "0,99", "paprika_rot": "3,49", "paprika_gelb": "3,49", "paprika_gruen": "2,99", "beeren": "2,79"}


def preistafel(H, T, sorte):
    def netz():
        q = Netz().rbox((0, 0, .075), (.15, .006, .10), "kreidetafel", .002, 1).rbox((0, .004, .0), (.012, .004, .06), "gestell_schwarz", .001, 1).rbox((0, -.0005, .075), (.156, .005, .106), "lamelle_holz", .002, 1)
        text(q, PREIS[sorte], FETT, .058, "papier", at(.0, -.0036, .062), 0)
        text(q, {"beeren": "Beeren"}.get(sorte, sorte.split("_")[0].replace("oe", "ö").replace("ue", "ü").replace("suess", "süß").title()), FETT, .020, "zettel_gelb", at(0, -.0036, .035), 0)
        return q
    H.viel("preis_" + sorte, netz, T)


def stand(H, x, y, rz, sorten, n=4, reihen=3, seed=1):
    """Schräges Marktregal mit n Kisten je Reihe; Kunde steht bei -y."""
    T = at(x, y, 0, rz)
    w = n * .62
    tiefe = reihen * .43
    def netz():
        q = Netz()
        for e in np.linspace(-w / 2 + .03, w / 2 - .03, max(2, n // 2 + 1)):
            extrude(q, [(0, 0), (tiefe + .10, 0), (tiefe + .10, .62 + reihen * .15), (0, .62)], -.02, .02, "lamelle_holz", at(e, 0, 0, HALF), .006)
        for k in range(5):
            q.rbox((0, -.012, .09 + k * .115), (w + .02, .022, .095), "lamelle_holz", .005, 1)
        for i in range(reihen):
            q.rbox((0, .05 + (i + .5) * .43, .60 + i * .15), (w, .43, .025), "holz_wand", .004, 1), q.rbox((0, .05 + i * .43 + .008, .67 + i * .15), (w, .018, .13), "lamelle_holz", .004, 1)
        q.rbox((0, .055 + tiefe, .40 + reihen * .15 / 2), (w, .03, .78 + reihen * .15), "lamelle_holz", .004, 1)
        return q
    H.viel(f"marktstand_{n}_{reihen}", netz, T), wand_T(H, T, -w / 2, -.02, 0, w / 2, tiefe + .1, .75 + reihen * .15)
    for i in range(reihen):
        for k in range(n):
            s = sorten[(i * n + k) % len(sorten)]
            M = T @ at(-w / 2 + (k + .5) * .62, .05 + (i + .5) * .43 + .01, .625 + i * .15, 0, .16)
            if s == "beeren":
                H.viel("kiste_kiste_schwarz_60", lambda: kiste(.6, .4, .10, "kiste_schwarz"), M)
                for a in range(3):
                    for c in range(3):
                        t = ("erdbeere", "heidelbeere", "erdbeere", "traube")[(a + k + i) % 4]
                        for l in range(2 if c else 1):
                            H.viel("schale_" + t, lambda t=t: schale(t), M @ at((a - 1) * .182, (c - 1) * .122, .016 + l * .057))
            else:
                obstkiste(H, M, s, seed * 31 + i * 7 + k, mat=("kiste_gruen", "kiste_schwarz")[(seed + i) % 2])
            preistafel(H, T @ at(-w / 2 + (k + .5) * .62, .05 + i * .43 - .012, .72 + i * .15 - .05, 0, -.12), s)


def obst(H):
    # Wandstand im Westen, zwei Inseln, Kühlregal Salate
    stand(H, XA + W + 1.42, 2.6, HALF, ["salat", "gurke", "paprika_rot", "paprika_gelb", "rotkohl", "lauch", "moehre", "paprika_gruen", "kohl", "moehre", "salat", "gurke"], 4, 3, 1)
    stand(H, XA + W + 1.42, 5.25, HALF, ["tomate", "avocado", "zwiebel", "kartoffel", "tomate", "ingwer", "suesskartoffel", "kartoffel", "granatapfel", "zwiebel", "avocado", "tomate"], 4, 3, 2)
    stand(H, XA + W + 1.42, 7.9, HALF, ["orange", "zitrone", "limette", "banane", "kiwi", "orange", "litschi", "banane", "birne", "apfel", "zitrone", "orange"], 4, 3, 3)
    for j, y in enumerate((3.4, 6.9)):
        stand(H, -17.6, y, 0, [["apfel", "birne", "beeren", "beeren", "apfel", "kiwi"], ["orange", "banane", "granatapfel", "limette", "banane", "zitrone"]][j], 4, 2, 4 + j)
        stand(H, -17.6, y + 1.95, math.pi, [["beeren", "tomate", "avocado", "paprika_rot", "gurke", "paprika_gelb"], ["apfel", "kartoffel", "zwiebel", "moehre", "suesskartoffel", "salat"]][j], 4, 2, 6 + j)
    for y in (3.4, 6.9):
        tafel(H, at(-17.6, y + .96, 2.75), "sp_ernte" if y < 5 else "sp_beeren", .62, None, "lamelle_holz", .02), tafel(H, at(-17.6, y + .98, 2.75, math.pi), "sp_beeren" if y < 5 else "sp_saft", .62, None, "lamelle_holz", .02)
        for x in (-17.85, -17.35):
            H.z("markt_licht").tube([(x, y + .97, 3.2), (x, y + .97, H0)], .003, "gestell_schwarz", 5)
    b = H.z("markt_decke")
    lamellendecke(b, -20.6, 1.6, -14.2, 9.4, 4.1, .16, "lamelle_holz")
    b.rbox((-17.4, 5.5, 4.13), (6.4, 7.8, .05), "gestell_schwarz", .01, 1)
    for x in (-19.2, -17.5, -15.8):
        for y in (3.1, 5.6, 8.1):
            pendel(H, x, y, 3.05, 4.06, "lack_verano_hell", .20, 1.35, 5.5)
    for y in (2.6, 5.2, 7.9):
        pendel(H, -21.6, y, 2.95, H0, "lack_verano_hell", .20, 1.35, 5.0)
    # Waage mit Tisch
    T = at(-13.3, 7.6, 0, HALF)
    q = Netz().rbox((0, .25, .44), (.6, .5, .88), "holz_wand", .01, 1).rbox((0, .24, .93), (.34, .32, .07), "geraet_grau", .012, 2).rbox((0, .22, .972), (.30, .26, .012), "stahl_gebuerstet", .004, 1).tube([(0, .40, .94), (0, .40, 1.24)], .015, "geraet_grau", 8)
    q.add(aufdruck(Netz().rbox((0, 0, 0), (.30, .03, .22), "geraet_schwarz", .008, 1), "sb_schirm", -.135, -.095, .135, .095, -.0165, "schild_licht"), at(0, .385, 1.32, 0, -.15))
    H.z("obst").add(q, T), wand_T(H, T, -.3, 0, 0, .3, .5, 1.4)
    H.viel("tuetenrolle", lambda: Netz().tube([(0, 0, 0), (0, 0, 1.15)], .012, "stahl_gebuerstet", 8).revolve([(.0005, .02), (.15, .02), (.16, 0)][::-1], "stahl_gebuerstet", 20, "z").revolve([(.02, -.14), (.055, -.14), (.055, .14), (.02, .14)], "folie_klar", 18, "x", (.0, -.02, 1.08)), at(-14.55, 2.4, 0))


# ---- Theken --------------------------------------------------------------------------------------------------------------------------------
def kaeselaib(m="kaese_gelb", rinde="kaese_rinde", r=.15, h=.09, auf=1.1):
    q = Netz()
    a0 = auf
    q.revolve([(.0005, 0), (r - .008, 0), (r, .010), (r, h - .010), (r - .008, h), (.0005, h)], rinde, 28, "z", (0, 0, 0), a0, TAU)
    for a in (a0, TAU):
        n = (math.sin(a), -math.cos(a), 0) if a == a0 else (-math.sin(a), math.cos(a), 0)
        c, s = math.cos(a), math.sin(a)
        for nn in (n, tuple(-v for v in n)):
            q.flat([(0, 0, .002), (c * (r - .004), s * (r - .004), .002), (c * (r - .004), s * (r - .004), h - .002), (0, 0, h - .002)], m, n=nn)
    return q


def wurst(m, L=.30, r=.032):
    q = Netz().loft([[(u * L, r * s * math.cos(t), r + r * s * math.sin(t)) for t in np.linspace(0, TAU, 13)[:-1]] for u, s in ((-.5, .2), (-.48, .7), (-.44, .95), (0, 1), (.44, .95), (.5, .93))], m)
    q.add(Netz().revolve([(.0005, 0), (r * .92, 0)], "wurst_anschnitt", 14, "z"), at(L / 2 + .001, 0, r) @ at(0, 0, 0, 0, 0, HALF))
    return q


def schinken():
    q = Netz()
    q.loft([[(k * (.10 + .012 * math.sin(3 * t)) * math.cos(t), k * .075 * math.sin(t) * (1.1 if math.sin(t) > 0 else .9), z) for t in np.linspace(0, TAU, 21)[:-1]] for k, z in ((.6, 0), (.95, .012), (1, .05), (.95, .10), (.70, .125), (.2, .135))], "schinken")
    return q


def schale_salat(m, seed):
    q = Netz().rbox((0, 0, .006), (.24, .17, .012), "geraet_weiss", .004, 1)
    for a, c, w, d in ((-.12, 0, .008, .17), (.12, 0, .008, .17), (0, -.085, .24, .008), (0, .085, .24, .008)):
        q.rbox((a, c, .035), (w, d, .07), "geraet_weiss", .003, 1)
    r = random.Random(seed)
    for i in range(46):
        q.add(Netz().rbox((0, 0, 0), (r.uniform(.02, .045), r.uniform(.014, .026), .010), m[r.randrange(len(m))], .004, 1), at(r.uniform(-.095, .095), r.uniform(-.06, .06), .052 + r.uniform(0, .018), r.uniform(0, 6), r.uniform(-.5, .5), r.uniform(-.5, .5)))
    return q


def frischtheke(H, T, w, art, seed=1):
    """Gekühlte Bedientheke: gebogenes Glas, schräge Auslage, Arbeitsplatte hinten. Kunde bei -y."""
    T = np.asarray(T, float)
    b, g = H.z("theke"), H.z("theke_glas")
    q = Netz().rbox((0, .46, .08), (w, .80, .16), "gestell_schwarz", .006, 1).rbox((0, .06, .44), (w, .05, .60), GRUEN if art == "kaese" else "holz_wand", .008, 1)
    for k in range(round(w / .10)):
        q.rbox((-w / 2 + .05 + k * .10, .026, .44), (.045, .022, .56), "lamelle_holz", .006, 1)
    q.rbox((0, .48, .60), (w, .84, .08), "stahl_gebuerstet", .006, 1), q.rbox((0, .04, .77), (w, .05, .04), "stahl_gebuerstet", .008, 1), q.rbox((0, 1.02, .86), (w, .36, .04), "marmor_theke", .008, 1), q.rbox((0, 1.02, .45), (w, .32, .78), "geraet_weiss", .006, 1), q.rbox((0, .84, 1.08), (w, .03, .42), "stahl_gebuerstet", .004, 1)
    q.rbox((0, .66, 1.30), (w, .42, .025), "glas_klar", .004, 1), q.rbox((0, .50, 1.275), (w - .06, .03, .02), "leucht_linie", .004, 1)
    for e in (-1, 1):
        q.rbox((e * (w / 2 - .012), .45, .97), (.022, .80, .68), "glas_klar", .003, 1), q.rbox((e * (w / 2 - .012), .45, .62), (.03, .86, .10), "stahl_gebuerstet", .005, 1)
    b.add(q, T)
    P = [(.46, 1.295), (.24, 1.27), (.12, 1.17), (.065, 1.02), (.045, .79)]
    g.add(Netz().grid(np.array([[(e * (w / 2 - .02), y, z) for y, z in P] for e in (-1, 1)]), "glas_klar"), T)
    wand_T(H, T, -w / 2, .02, 0, w / 2, 1.2, 1.3)
    S_ = T @ at(0, .46, .665, 0, .14)                             # schräge Auslage
    b.add(Netz().rbox((0, 0, 0), (w - .05, .72, .02), "marmor_weiss_theke", .003, 1), S_)
    r = random.Random(seed)
    if art == "kaese":
        x = -w / 2 + .20
        while x < w / 2 - .16:
            for j, y in enumerate((-.20, .14)):
                k = r.randrange(5)
                m, ri, rr, h = (("kaese_gelb", "kaese_rinde", .14, .10), ("kaese_hell", "kaese_weiss", .11, .05), ("kaese_orange", "wachs_rot", .13, .08), ("kaese_hell", "kaese_rinde", .15, .07), ("kaese_blau", "kaese_weiss", .10, .09))[k]
                H.viel(f"kaese_{k}", lambda m=m, ri=ri, rr=rr, h=h: kaeselaib(m, ri, rr, h), S_ @ at(x, y, .012, r.uniform(-2.6, -1.2)))
                H.viel("thekenpreis", thekenpreis, S_ @ at(x + .02, y - .165, .012))
            x += .32
    else:
        x = -w / 2 + .18
        i = 0
        while x < w / 2 - .17:
            for j, y in enumerate((-.22, .02, .24)):
                k = (i + j * 2) % 6
                if k in (0, 3):
                    for a in range(3):
                        H.viel(f"wurst_{k}", lambda k=k: wurst("wurst_rot" if k == 0 else "wurst_braun", .25, .030), S_ @ at(x, y - .065 + a * .064, .012, r.uniform(-.05, .05)))
                elif k == 1:
                    H.viel("schinken", schinken, S_ @ at(x, y, .012, r.uniform(-.4, .4)))
                elif k == 5:
                    H.viel("fleisch_schale", lambda: fleischschale("fleisch"), S_ @ at(x, y, .012))
                else:
                    H.viel(f"salat_{k}", lambda k=k: schale_salat((("blatt_hell", "obst_tomate", "kaese_weiss"), ("obst_paprika_gelb", "blatt_salat", "obst_orange"))[k == 4], k), S_ @ at(x, y, .012))
                H.viel("thekenpreis", thekenpreis, S_ @ at(x + .04, y - .118, .012))
            x += .30
            i += 1
    # Waage, Messer, Papier
    H.z("theke").add(Netz().rbox((0, 0, .05), (.32, .28, .10), "geraet_weiss", .012, 2).rbox((0, 0, .104), (.28, .24, .01), "stahl_gebuerstet", .003, 1).tube([(0, .12, .10), (0, .12, .42)], .014, "geraet_grau", 8).rbox((0, .12, .46), (.28, .04, .12), "geraet_schwarz", .008, 1).rbox((0, .098, .46), (.20, .002, .07), "leucht_gruen_klein", .001, 1), T @ at(-w / 4, 1.02, .88)), H.z("theke").add(Netz().rbox((0, 0, .012), (.44, .28, .024), "holz_wand", .006, 1).rbox((.05, 0, .028), (.26, .03, .004), "stahl_gebuerstet", .001, 1).rbox((-.13, 0, .030), (.12, .026, .018), "gestell_schwarz", .004, 1), T @ at(w / 4, 1.02, .88))


def fleischschale(m):
    q = Netz().rbox((0, 0, .008), (.25, .17, .016), "geraet_weiss", .005, 1)
    for i in range(5):
        q.add(Netz().rbox((0, 0, 0), (.10, .13, .018), m, .009, 2).rbox((.045, 0, .001), (.014, .12, .019), "fett", .006, 1), at(-.08 + i * .038, 0, .026 + i * .002, .08 * (i % 3 - 1), 0, -.35))
    return q


def thekenpreis():
    q = Netz().rbox((0, 0, .032), (.075, .003, .05), "kreidetafel", .001, 1).rbox((0, -.0018, .040), (.044, .001, .016), "papier", .0003, 1).rbox((-.005, -.0018, .020), (.050, .001, .005), "zettel_gelb", .0003, 1)
    return q


def theken(H):
    # Bäckerei: Vitrine mit Brot, dahinter Wandregal
    for i, x in enumerate((-21.6, -19.1)):
        vitrine(H, at(x, 13.35, 0), 2.44)
    b = H.z("theke")
    zz = (1.05, 1.45, 1.85)
    for x in (-21.7, -19.5):
        q = Netz().rbox((0, .24, .45), (2.1, .46, .90), "holz_wand", .008, 1).rbox((0, .24, .92), (2.14, .50, .04), "marmor_theke", .008, 1).rbox((0, .46, 1.6), (2.1, .03, 1.3), "holz_wand", .004, 1)
        for z in zz:
            q.add(Netz().rbox((0, 0, 0), (2.06, .36, .022), "lamelle_holz", .004, 1).rbox((0, -.17, .02), (2.06, .014, .05), "lamelle_holz", .003, 1), at(0, .27, z, 0, .22))
        for e in (-1, 0, 1):
            q.rbox((e * 1.04, .30, 1.55), (.03, .34, 1.2), "gestell_schwarz", .004, 1)
        T = at(x, YM - .52, 0)
        b.add(q, T), wand_T(H, T, -1.05, 0, 0, 1.05, .5, 2.2)
        r = random.Random(int(x * 10))
        for i, z in enumerate(zz):
            k = -.92
            while k < .90:
                if abs(k) < .10:
                    k = .12
                a = r.choice(("laib", "kasten", "stange", "broetchen")) if i else r.choice(("broetchen", "stange", "laib"))
                M = T @ at(k + .08, .26, z + .012, 0, .22)
                if a == "stange":
                    for c in range(3):
                        H.viel("brot_stange", lambda: brotlaib(.34, .036), M @ at(-.05 + c * .075, 0, 0, HALF + r.uniform(-.05, .05)))
                    k += .25
                elif a == "broetchen":
                    for c in range(3):
                        for d in range(3):
                            H.viel("broetchen", lambda: brotlaib(.095, .036, 1), M @ at(-.04 + c * .09, -.10 + d * .10, 0, r.uniform(0, 3)))
                    k += .28
                else:
                    for c in range(2):
                        H.viel("brot_" + a, lambda a=a: brotlaib(.27, .078, 3) if a == "laib" else brotkasten(), M @ at(-.02 + c * .17, 0, 0, HALF + r.uniform(-.08, .08)))
                    k += .36
    for x in (-21.7, -19.5):
        tafel(H, at(x, YM - .025, 3.55), "sm_back" if x < -20 else "sp_brot", 2.2 if x < -20 else .55, None, "gestell_schwarz", .03, .015, x < -20)
    H.z("theke").add(espressomaschine(), at(-17.62, YM - .32, .94)), b.rbox((-17.75, YM - .30, .46), (1.2, .56, .92), "holz_wand", .008, 1), b.rbox((-17.75, YM - .30, .93), (1.24, .60, .04), "marmor_theke", .008, 1), H.wand(-18.35, YM - .6, 0, -17.15, YM, 1.3)
    for i in range(6):
        becher(H, at(-18.2 + (i % 3) * .10, YM - .22 - (i // 3) * .1, .95), "becher_weiss")
    frischtheke(H, at(-14.75, 12.75, 0), 3.0, "kaese", 5), frischtheke(H, at(-11.2, 12.75, 0), 3.9, "wurst", 9)
    # Rückwand der Theken: Arbeitszeile, Haken mit Schinken, Tafel
    q = Netz().rbox((0, .27, .45), (6.6, .52, .90), "stahl_gebuerstet", .006, 1).rbox((0, .26, .92), (6.64, .56, .04), "stahl_gebuerstet", .006, 1).tube([(-3.1, .30, 2.15), (3.1, .30, 2.15)], .014, "stahl_gebuerstet", 8)
    for k in range(5):
        q.rbox((-2.64 + k * 1.32, -.002, .46), (1.26, .02, .78), "stahl_gebuerstet", .004, 1), q.rbox((-2.64 + k * 1.32, -.02, .78), (.5, .02, .02), "gestell_schwarz", .004, 1)
    for x in (-3.0, 0, 3.0):
        q.rbox((x, .42, 2.15), (.03, .26, .03), "stahl_gebuerstet", .003, 1)
    T = at(-12.3, YM - .58, 0)
    b.add(q, T), wand_T(H, T, -3.3, 0, 0, 3.3, .56, 1.0)
    for k in range(11):
        x = -2.8 + k * .30
        H.viel("haken_" + ("wurst", "schinken")[k % 3 == 1], (lambda: Netz().tube([(0, 0, .03), (.02, 0, .01), (0, 0, -.03)], .004, "stahl_gebuerstet", 6).add(wurst("wurst_braun", .34, .034), at(-.034, 0, -.22, 0) @ at(0, 0, 0, 0, 0, HALF) @ at(0, 0, 0))) if k % 3 != 1 else (lambda: Netz().tube([(0, 0, .03), (.02, 0, .01), (0, 0, -.03)], .004, "stahl_gebuerstet", 6).loft([[(s * .10 * math.cos(t), s * .065 * math.sin(t), z) for t in np.linspace(0, TAU, 17)[:-1]] for s, z in ((.15, -.02), (.28, -.10), (.7, -.24), (1, -.38), (.8, -.48), (.2, -.52))], "schinken")), T @ at(x, .30, 2.13))
    H.z("theke").add(Netz().rbox((0, 0, .10), (.42, .36, .20), "stahl_gebuerstet", .02, 2).revolve([(.0005, -.004), (.13, -.004), (.13, .004), (.0005, .004)], "stahl_gebuerstet", 32, "x", (-.08, -.05, .30)).rbox((.08, 0, .26), (.18, .28, .02), "stahl_gebuerstet", .004, 1), at(-10.2, YM - .34, .94))
    tafel(H, at(-13.6, YM - .025, 3.55), "sm_kaese", 2.6, None, "gestell_schwarz", .03, .015, True), tafel(H, at(-10.4, YM - .025, 3.45), "sp_ernte", .60)
    for x in (-21.8, -20.4, -19.0, -15.6, -14.2, -12.8, -11.4, -10.0):
        pendel(H, x, 13.6, 2.55, H0, "messing_matt" if x < -18 else "platte_nacht", .15, 1.75, 5.0)
    for x in (-21.0, -17.8, -14.6, -11.4, -9.0):
        H.lampe(x, 11.7, 3.4, 2.0, 6.5)
    for x in (-21.6, -19.2, -15.0, -12.2, -9.6):
        H.lampe(x, 14.9, 3.9, 1.7, 6.0)
    # Fragezeichen der Warteschlange: Nummernspender
    b.add(Netz().tube([(0, 0, 0), (0, 0, 1.15)], .016, "stahl_gebuerstet", 8).revolve([(.0005, .015), (.15, .015), (.16, 0)][::-1], "stahl_gebuerstet", 20, "z").revolve([(.0005, -.05), (.085, -.05), (.10, 0), (.085, .05), (.0005, .05)], "folie_rot", 24, "y", (0, 0, 1.20)), at(-12.9, 12.0, 0))


def brotlaib(L, r, kerben=4):
    q = Netz().loft([[(x * L, r * s * math.cos(t), max(.002, r * .82 + r * .82 * s * math.sin(t))) for t in np.linspace(0, TAU, 13)[:-1]] for x, s in ((-.5, .25), (-.47, .62), (-.38, .92), (0, 1.05), (.38, .92), (.47, .62), (.5, .25))], "brot_kruste")
    for k in range(kerben):
        q.add(Netz().rbox((0, 0, 0), (L * .16, r * .30, r * .10), "brot_krume", r * .04, 1), at((k - (kerben - 1) / 2) * L * .78 / max(1, kerben), 0, r * 1.62, .7))
    return q


def brotkasten():
    q = Netz().rbox((0, 0, .055), (.26, .115, .11), "brot_kruste", .028, 3)
    return q.rbox((0, 0, .110), (.20, .03, .012), "brot_krume", .005, 1)


# ---- Gänge ------------------------------------------------------------------------------------------------------------------------------------
GAENGE = [
    (["muesli_beere", "muesli_schoko", "muesli_honig", "kekse", "tee", "tee_beere", "b_kaffee", "b_kaffee2"], ["g_erdbeer", "g_orange", "b_toast", "kuchen", "tee", "kekse", "muesli_schoko"], "sm_frueh"),
    (["fusilli", "b_penne", "reis", "g_pesto", "f_oel", "f_ketchup", "b_mehl", "b_zucker"], ["d_tomate", "d_erbsen", "d_mais", "d_birne", "g_pesto", "reis", "f_oel"], "sm_vorrat"),
    (["b_chips_p", "b_chips_s", "b_chips_z", "b_gummi", "kekse"], ["schoko_vm", "schoko_nuss", "schoko_beere", "b_gummi", "kekse", "kuchen"], "sm_suess"),
    (["f_wasser", "f_wasser2", "f_cola", "f_orange"], ["f_apfel", "d_cola", "d_orange", "d_zitrone", "d_energy", "k_multi", "k_orange"], "sm_getr"),
    (["klo", "kueche", "tuecher", "waschpulver"], ["f_spuel", "f_weich", "f_shampoo", "f_dusch", "waschpulver", "tuecher"], "sm_haus")]


def gaenge(H):
    ya, n = 6.2, 6
    ye = ya + n * 1.2
    for i, (L, R, sch) in enumerate(GAENGE):
        x = -10.4 + i * 3.05
        for s, so in ((-1, L), (1, R)):
            r = random.Random(i * 10 + s)
            for k in range(n):
                y = ya + (k + .5) * 1.2
                T = at(x + s * .46, y, 0, s * HALF)
                teilw = [so[(k + j) % len(so)] for j in range(5)]
                boden_ = [[teilw[(j + z) % 5] for j in range(3)] for z in range(5)]
                regal_reihen(H, T, boden_, i * 100 + k * 7 + (s > 0) * 50)
        for y, rz, hell in ((ya - .02, 0, 1), (ye + .02, math.pi, 0)):       # Kopfregale
            T = at(x, y, 0, rz) @ at(0, -.36, 0)
            regal_voll(H, T, [[(L if hell else R)[(i + z) % len(L if hell else R)]] for z in range(4)], i + 3, .92, 1.62, .36, (.16, .52, .86, 1.18), luecken=.04)
            tafel(H, T @ at(0, .30, 1.86), "sm_angebot", .92, .28, "gestell_schwarz", .02)
        for y in (ya + 1.2, ye - 1.2):
            t = at(x, y, 2.95)
            for r_ in (0, math.pi):
                tafel(H, t @ at(0, -.001 if r_ == 0 else .001, 0, r_), sch, 1.30, None, "gestell_schwarz", .012, .012)
            for e in (-.5, .5):
                H.z("markt_licht").tube([(x + e, y, 3.12), (x + e, y, H0)], .003, "gestell_schwarz", 5)
    for i in range(6):
        lichtband(H, -11.95 + i * 3.05, ya - .6, -11.95 + i * 3.05, ye + .8, 3.45, 1.55, 3)


def regal_reihen(H, T, so, seed):
    """Wie regal_voll, unten zwei Reihen Ware, oben eine."""
    zs = (.16, .56, .93, 1.27, 1.60)
    w, h, d = 1.2, 2.0, .46
    H.viel(f"regalmodul_{seed % 3}", lambda: regalmodul(w, h, d, zs, seed % 3), T), wand_T(H, T, -w / 2, 0, 0, w / 2, d, h)
    for i, z in enumerate(zs):
        t = d if i == 0 else d - .06 - .03 * (i > 2)
        fuelle(H, T @ at(0, d - t, z), w - .02, t - .05, (zs[i + 1] - z - .04) if i < 4 else .40, so[i], seed * 5 + i, 2 if i < 3 else 1, .09)


def kuehlung(H):
    x1 = XE - W
    mo = [["k_milch", "k_milch_l", "k_milch"], ["j_erdbeer", "j_blau", "j_banane"], ["t_butter", "p_kaese", "t_butter"], ["j_blau", "j_erdbeer", "p_kaese"], ["p_lachs", "p_kaese", "t_butter"]]
    ge = [["f_cola", "f_wasser", "f_orange"], ["d_cola", "d_orange", "d_zitrone"], ["d_energy", "d_kaffee", "d_cola"], ["k_orange", "k_multi", "k_orange"], ["d_bier", "d_zitrone", "d_bier"]]
    for k in range(9):                                           # Rückwand
        x = -5.4 + k * 1.25
        kuehl_voll(H, at(x, YM - .74, 0), [mo[(z + k) % 5] for z in range(5)], 20 + k)
    for k in range(8):                                           # Ostwand
        kuehl_voll(H, at(x1 - .74, 14.2 - k * 1.25, 0, -HALF), [ge[(z + k // 2) % 5] for z in range(5)], 40 + k)
    H.z("markt_wand").rbox((-.4, YM - .38, 2.55), (11.3, .74, .78), "gestell_schwarz", .01, 1).rbox((x1 - .38, 9.8, 2.55), (.74, 10.1, .78), "gestell_schwarz", .01, 1)
    tafel(H, at(-.4, YM - .75, 2.56), "sm_kuehl", 2.4, None, "gestell_schwarz", .02, .01, True), tafel(H, at(x1 - .75, 9.8, 2.56, -HALF), "sm_getr", 2.4, None, "gestell_schwarz", .02, .01, True)
    tk = ["pizza", "pizza_kaese", "b_erbsen", "eis", "fisch", "b_beeren", "torte"]
    for k in range(3):                                           # Tiefkühlinseln
        truhe_voll(H, at(7.6, 6.5 + k * 2.04, 0, HALF), tk[k:] + tk[:k], 3 + k)
    tafel(H, at(7.6, 5.4, 2.72), "sm_tk", 1.6, None, "gestell_schwarz", .015), tafel(H, at(7.6, 5.42, 2.72, math.pi), "sm_tk", 1.6, None, "gestell_schwarz", .015)
    for e in (-.6, .6):
        H.z("markt_licht").tube([(7.6 + e, 5.41, 2.92), (7.6 + e, 5.41, H0)], .003, "gestell_schwarz", 5)
    lichtband(H, 7.6, 5.4, 7.6, 13.4, 3.45, 1.4, 3), lichtband(H, 9.9, 5.0, 9.9, 14.4, 3.45, 1.4, 3), lichtband(H, -5.5, 14.4, 6.0, 14.4, 3.45, 1.4, 4)


# ---- Kassen -----------------------------------------------------------------------------------------------------------------------------------
def kasse_netz():
    """Kassentisch, Kundin geht links (-x) entlang nach -y; Band läuft nach -y."""
    q = Netz()
    q.rbox((0, 1.05, .40), (.62, 2.10, .78), GRUEN, .012, 2), q.rbox((0, 1.05, .82), (.66, 2.14, .06), "stahl_gebuerstet", .008, 1), q.rbox((0, 1.05, .853), (.50, 2.0, .010), "gummi_band", .004, 1)
    q.rbox((0, -.42, .40), (.62, .80, .78), "holz_wand", .012, 1), q.rbox((0, -.42, .82), (.66, .84, .06), "stahl_gebuerstet", .008, 1), q.rbox((0, -.16, .854), (.34, .26, .010), "schirm_dunkel", .003, 1), q.rbox((0, -.16, .860), (.16, .12, .002), "glas_dunkel", .001, 1)
    q.rbox((-.05, -1.30, .36), (.56, .94, .72), "holz_wand", .012, 1), q.rbox((-.05, -1.30, .74), (.60, .96, .03), "stahl_gebuerstet", .008, 1)
    for a in ((-.34, -1.30, .02, .96), (.24, -1.30, .02, .96), (-.05, -1.77, .60, .02)):
        q.rbox((a[0], a[1], .82), (a[2], a[3], .14), "stahl_gebuerstet", .004, 1)
    q.rbox((-.335, .3, .30), (.012, 3.6, .06), "gummi", .004, 1)
    # Schirm der Kasse zur Kassiererin (+x), Kundenanzeige, Kartenleser
    q.tube([(.10, -.52, .85), (.10, -.52, 1.16)], .018, "geraet_schwarz", 10)
    q.add(aufdruck(Netz().rbox((0, 0, 0), (.36, .035, .28), "geraet_schwarz", .010, 1), "kasse_schirm", -.165, -.124, .165, .124, -.0185, "schild_licht"), at(.10, -.52, 1.28, HALF, -.2))
    q.tube([(-.20, -.60, .85), (-.20, -.60, 1.10)], .012, "geraet_schwarz", 8), q.add(Netz().rbox((0, 0, 0), (.09, .035, .17), "geraet_schwarz", .010, 2).rbox((0, -.0185, .04), (.07, .002, .05), "leucht_blau", .001, 1), at(-.20, -.61, 1.16, -HALF, -.5))
    q.rbox((.10, -.62, .885), (.34, .20, .06), "geraet_schwarz", .010, 1)
    # Nummer
    q.tube([(.24, -.80, .85), (.24, -.80, 2.45)], .022, "gestell_schwarz", 10)
    # Warentrenner
    for y in (.75, 1.55):
        q.rbox((0, y, .885), (.40, .05, .05), "band_verano", .012, 1)
    return q


def aufsteller_kasse(H, T):
    """Süßes und Kaugummi vor dem Band."""
    zs = (.18, .42, .64, .84, 1.02)
    H.viel("kassenregal", lambda: regalmodul(.62, 1.22, .32, zs, 2), T), wand_T(H, T, -.31, 0, 0, .31, .32, 1.2)
    r = random.Random(4)
    for i, z in enumerate(zs):
        x = -.29
        while x < .22:
            s = r.choice(("r_nuss", "r_schoko", "r_kokos", "kaugummi"))
            fn, a, d, h, _ = PACK[s]
            if x + a > .30:
                break
            for j in range(4):
                for l in range(2 if j else 3):
                    H.viel("ware_" + s, fn, T @ at(x + a / 2, .05 + (.03 if i else 0) + j * .042, z + .008 + l * .019, r.uniform(-.03, .03)))
            x += a + .006


def kassen(H):
    y = 1.7
    for i in range(4):
        x = -10.6 + i * 2.35
        T = at(x, y, 0)
        H.viel("kassentisch", kasse_netz, T), wand_T(H, T, -.33, -1.78, 0, .33, 2.14, .9)
        u = i / 4
        for r_ in (0, math.pi):
            q = Netz().rbox((0, -.03, 0), (.40, .06, .40), GRUEN, .012, 2)
            blatt(q, [(-.17, -.0615, -.17), (.17, -.0615, -.17), (.17, -.0615, .17), (-.17, -.0615, .17)], (0, -1, 0), teil_uv("sm_kassen", u + .002, 0, u + .248, 1), "schild_licht")
            H.z("schilder").add(q, at(x + .24, y - .80, 2.62, r_))
        drehstuhl(H, at(x + .66, y - .45, 0, HALF), "stuhl_schwarz", False)
        aufsteller_kasse(H, at(x, y + 2.52, 0, math.pi))
        rr = random.Random(i + 3)                                # Einkauf auf dem Band und in der Mulde
        if i < 3:
            for k in range(9):
                s = rr.choice(("k_milch", "b_chips_p", "d_tomate", "fusilli", "f_orange", "muesli_beere", "b_kaffee", "eis", "schoko_nuss", "j_erdbeer", "b_toast"))
                H.viel("ware_" + s, PACK[s][0], T @ at(rr.uniform(-.14, .14), .25 + k * .20 + rr.uniform(-.03, .03), .859, rr.uniform(-.7, .7)))
            for s, a, c in (("apfel", -.12, -1.1), ("apfel", -.05, -1.05), ("banane", .02, -1.42), ("zitrone", -.16, -1.3)):
                H.viel("obst_" + s, OBST[s][0], T @ at(a, c, .757, a * 20))
        pendel(H, x + .1, y + .2, 2.75, H0, "lack_verano_hell", .17, 1.3, 5.0)
    # Selbstbedienung
    for i in range(3):
        T = at(.75 + i * 1.75, .55, 0, math.pi)
        def sb():
            q = Netz().rbox((0, .30, .44), (.52, .52, .86), GRUEN, .015, 2).rbox((0, .28, .90), (.54, .54, .05), "stahl_gebuerstet", .008, 1).rbox((0, .24, .928), (.26, .24, .008), "schirm_dunkel", .003, 1).rbox((0, .52, 1.25), (.40, .10, .70), "geraet_weiss", .015, 2).rbox((-.62, .28, .42), (.60, .50, .80), "geraet_grau", .012, 1).rbox((-.62, .28, .83), (.62, .52, .03), "stahl_gebuerstet", .006, 1)
            q.add(aufdruck(Netz().rbox((0, 0, 0), (.40, .04, .32), "geraet_schwarz", .010, 1), "sb_schirm", -.18, -.135, .18, .135, -.021, "schild_licht"), at(0, .45, 1.42, 0, -.12))
            q.rbox((.14, .455, 1.10), (.10, .05, .17), "geraet_schwarz", .008, 1).rbox((-.10, .462, 1.08), (.12, .02, .03), "geraet_schwarz", .004, 1).tube([(.18, .52, 1.6), (.18, .52, 1.95)], .012, "geraet_grau", 8).revolve([(.0005, 1.95), (.035, 1.95), (.035, 2.05), (.0005, 2.06)], "leuchtgruen", 14, "z", (.18, .52, 0))
            return q
        H.viel("sbkasse", sb, T), wand_T(H, T, -.93, .02, 0, .28, .58, 1.6)
    H.viel("tuete_steht", lambda: tuete_papier(), at(.75 + .62, .27, .845)), H.viel("tuete_steht", lambda: tuete_papier(), at(4.25 + .62, .27, .845, .2))
    # Geländer zum Ausgang, Kundendienst
    for a, c in (((-13.4, .9), (-13.4, 2.6)), ((-1.4, 1.5), (5.4, 1.5))):
        L, M = math.dist(a, c), at(*a, 0, math.atan2(c[1] - a[1], c[0] - a[0]))
        n = max(1, round(L / 1.4))
        g = Netz().tube([(0, 0, .98), (L, 0, .98)], .022, "stahl_gebuerstet", 10)
        for k in range(n + 1):
            g.tube([(k * L / n, 0, 0), (k * L / n, 0, .98)], .020, "stahl_gebuerstet", 10)
        for k in range(n):
            g.rbox(((k + .5) * L / n, 0, .52), (L / n - .10, .012, .66), "glas_klar", .003, 1)
        H.z("kassen").add(g, M), wand_T(H, M, 0, -.03, 0, L, .03, 1.0)
    T = at(9.3, 1.9, 0)
    q = Netz().rbox((0, .30, .52), (3.6, .56, 1.0), GRUEN, .012, 2).rbox((0, .28, 1.05), (3.7, .66, .05), "marmor_theke", .010, 1)
    for k in range(34):
        q.rbox((-1.72 + k * .104, .012, .52), (.045, .022, .94), "lamelle_holz", .006, 1)
    H.z("kassen").add(q, T), wand_T(H, T, -1.8, 0, 0, 1.8, .6, 1.08)
    bildschirm(H, T @ at(-.7, .34, 1.075, math.pi), "mon_akte"), telefon(H, T @ at(.2, .34, 1.075, math.pi)), text(H.z("kassen"), "SERVICE", FETT, .26, "schrift_weiss", T @ at(0, -.004, .42), .012)
    H.z("kassen").rbox((9.3, 4.42, 1.35), (3.7, .10, 2.7), "holz_wand", .01, 1), H.wand(7.4, 4.35, 0, 11.2, 4.5, 2.7)
    for k in range(3):
        regal_voll(H, at(8.1 + k * 1.2, 3.92, 0), [["d_kaffee", "f_oel"], ["f_apfel", "f_oel"], ["torte", "kuchen"], ["tee", "tee_beere"], ["b_gummi"]], 60 + k)
    lichtband(H, 7.4, 1.3, 11.0, 1.3, 3.3, 1.3, 2), lichtband(H, 0, .4, 5.4, .4, 3.3, 1.2, 3), lichtband(H, -13.0, -1.3, 5.0, -1.3, 3.5, 1.3, 6)
    for i, x in enumerate((-12.6, 6.4)):
        aufsteller(H, x, 3.4 if i else 4.9, ("sp_saft", "sp_brot")[i])


def tuete_papier():
    q = Netz()
    w, d, h = .30, .17, .36
    for s in (-1, 1):
        q.flat([(-w / 2, s * d / 2, 0), (w / 2, s * d / 2, 0), (w / 2, s * d / 2, h), (-w / 2, s * d / 2, h)], "tuete_papier", n=(0, s, 0)), q.flat([(s * w / 2, -d / 2, 0), (s * w / 2, d / 2, 0), (s * w / 2, d / 2, h), (s * w / 2, -d / 2, h)], "tuete_papier", n=(s, 0, 0))
        q.tube([(-.07, s * d / 2, h - .02), (-.06, s * d / 2, h + .09), (.06, s * d / 2, h + .09), (.07, s * d / 2, h - .02)], .004, "tuete_papier", 5)
        aufdruck(q, "verano_logo", -.08, .10, .08, .26, -d / 2 - .001, "schild") if s < 0 else None
    q.add(brotlaib(.44, .035, 5), at(.05, .02, .22, 0) @ at(0, 0, 0, 0, 0, -1.3))
    q.add(rund(.04, "obst_orange", 12, 8, .97), at(-.06, 0, h - .06)), q.add(kopf("blatt_salat", .08), at(-.03, .02, h - .10))
    return q


def aktionen(H):
    """Paletten mit Angeboten im Hauptgang und am Eingang."""
    for x, y, rz, s in ((-13.1, 10.3, 0, "f_wasser"), (5.2, 4.4, 0, "d_bier"), (-11.5, 4.9, HALF, "klo")):
        T = at(x, y, 0, rz)
        H.viel("euro_palette", palette, T), wand_T(H, T, -.4, -.6, 0, .4, .6, 1.2)
        fn, a, d, h, _ = PACK[s]
        w, t = .76, 1.12
        ax, ay = int(w / a), int(t / d)
        lagen = min(6, int(1.0 / (h + .012)))
        for l in range(lagen):
            H.viel("tray_pappe", lambda: Netz().rbox((0, 0, .006), (.78, 1.16, .010), "karton", .002, 1), T @ at(0, 0, .144 + l * (h + .012)))
            for a_ in range(ax):
                for c_ in range(ay):
                    if 0 < a_ < ax - 1 and 0 < c_ < ay - 1 and l < lagen - 1 or l == lagen - 1 and (a_ * 3 + c_ * 5) % 4 == 0:
                        continue
                    H.viel("ware_" + s, fn, T @ at(-(ax - 1) * a / 2 + a_ * a, -(ay - 1) * d / 2 + c_ * d, .156 + l * (h + .012), 0 if c_ < ay / 2 else math.pi))
    H.ding("WetFloorSign_01", -11.9, 13.9, 0, 40)


def palette():
    q = Netz()
    for k in range(5):
        q.rbox((-.35 + k * .175, 0, .133), (.10, 1.2, .022), "kiste", .003, 1)
    for y in (-.52, 0, .52):
        q.rbox((0, y, .111), (.8, .10, .022), "kiste", .003, 1)
        for x in (-.35, 0, .35):
            q.rbox((x, y, .06), (.10, .12, .078), "kiste", .004, 1)
    for x in (-.35, 0, .35):
        q.rbox((x, 0, .011), (.10, 1.2, .022), "kiste", .003, 1)
    return q


# ---- Hinter den Kulissen --------------------------------------------------------------------------------------------------------------------------
def hinten(H):
    x0, x1, y0, y1 = XA + W, XE - W, YM + .2, Y1 - W
    zimmerflaeche(H, x0, y0, -3.0, y1, H0, "hallenboden", "decke_markt", e=1.3, sockel=None)
    zimmerflaeche(H, 4.36, y0, x1, y1, H0, "hallenboden", "decke_markt", e=1.3, sockel=None)
    for a, c in ((-21, 19), (-15.5, 19), (-10, 19), (-5.2, 19)):
        lichtband(H, a - 1.3, c, a + 1.3, c, 3.8, 1.5, 1)
    lichtband(H, 6.0, 19, 10.5, 19, 3.8, 1.5, 2)
    for i, x in enumerate((-18.4, -16.4, -14.4, -12.4, -10.4)):
        stahlregal(H, at(x, y1, 0) @ at(0, -.62, 0), 1.9, 2.6, .6, 4, ware_kartons, 20 + i)
    for i, x in enumerate((-16.0, -14.0, -12.0)):
        stahlregal(H, at(x, y0 + .62, 0, math.pi), 1.9, 2.6, .6, 4, ware_kartons, 30 + i)
    r = random.Random(2)
    for i, (x, y, rz) in enumerate(((-6.0, 21.2, 0), (-4.4, 21.2, 0), (-20.4, 17.4, HALF), (-10.0, 17.2, HALF), (10.6, 21.0, 0), (6.4, 17.3, HALF), (6.2, 21.0, 0))):
        T = at(x, y, 0, rz)
        H.viel("euro_palette", palette, T), wand_T(H, T, -.4, -.6, 0, .4, .6, 1.3)
        n = 3 + i % 2
        for l in range(n):
            for a in (-.19, .19):
                for c in (-.38, 0, .38):
                    if l == n - 1 and r.random() < .3:
                        continue
                    H.viel(f"karton_{(i + l) % 3}", lambda k=(i + l) % 3: Netz().rbox((0, 0, .14), (.37, .37, .275), "karton", .004, 1).rbox((0, 0, .279), (.06, .37, .002), "klebeband", .0005, 1).rbox((0, -.1855, .15), (.13, .001, .09), ("papier", "zettel_gelb", "papier")[k], .0003, 1), T @ at(a, c, .144 + l * .28, r.uniform(-.03, .03)))
    H.ding("hand_truck", 8.9, 17.2, 0, 160)
    for x0_, y_, rz in ((-18.4, y1 - .62, 0), (-14.0, y0 + .62, math.pi)):   # Überkartons oben und unten in den Lagerregalen
        for i in range(5 if rz == 0 else 3):
            for z in (.13, 1.95):
                for k in range(4):
                    H.viel("lagerkarton", lambda: Netz().rbox((0, 0, .15), (.42, .46, .30), "karton", .004, 1).rbox((0, 0, .301), (.05, .46, .002), "klebeband", .0005, 1).rbox((.05, -.2305, .15), (.16, .001, .10), "papier", .0003, 1), at(x0_ + (i * 2 if rz == 0 else (i - 1) * 2), y_, z, rz) @ at(-.69 + k * .46, .30, .32 if z < 1 else .62, r.uniform(-.05, .05)))
    for i in range(4):
        H.viel("rollbehaelter", rollbehaelter, at(-22.8, 19.6 + i * .85, 0, HALF) if i < 2 else at(-23.0 + (i - 2) * .9, 16.9, 0))
    # Rolltor halb offen
    q = Netz()
    for k in range(16):
        q.rbox((0, 0, 1.45 + k * .105), (3.0, .035, .098), "alu_hell", .010, 1)
    q.rbox((0, 0, 1.38), (3.0, .05, .07), "gummi", .01, 1)
    H.z("bau_tor").add(q, at(XE - .18, 18.2, 0, HALF)), H.wand(XE - .22, 16.7, 1.38, XE - .12, 19.7, 3.1)
    # Pausenraum und Büro
    zimmerflaeche(H, -2.84, y0, .9, y1, 3.0, "boden_kueche", licht=[(-1.9, 17.8), (-.2, 17.8), (-1.0, 20.4)], e=1.0, r=6)
    kaffeekueche(H, at(-1.6, y0 + .001, 0, math.pi), 2.2), kuehlschrank(H, at(.45, y0 + .001, 0, math.pi)), besprechungstisch(H, at(-.6, 19.4, 0), 1.5, .8, "platte_hell"), spind(H, at(-2.84, 18.4, 0, HALF), 4, 6, "spind_tuerkis")
    for x, y, rz in ((-1.05, 18.8, math.pi), (-.15, 18.8, math.pi), (-1.05, 20.0, 0), (-.15, 20.0, 0)):
        schalenstuhl(H, at(x, y, 0, rz), ("sitz_senf", "sitz_salbei")[int(x * 10) % 2])
    aushang(H, at(.9, 18.3, 1.6, -HALF), 1.2, .9, 44), wanduhr(H, -1.0, y0 + .004, 2.4, math.pi)
    zimmerflaeche(H, 1.06, y0, 4.2, y1, 3.0, "boden_eiche", licht=[(2.6, 17.6), (2.6, 20.2)], e=1.0, r=6)
    arbeitsplatz(H, at(2.9, 17.4, 0, math.pi), ("mon_akte", "mon_karte"), 3), regal(H, at(4.2, 19.4, 0, -HALF), 1.4, 2.05, .38, 5, "ordner", 7), garderobe(H, at(1.06, 18.4, 1.7, HALF), 4, (0, 2))
    aktenstapel(H, at(2.2, 17.3, .741, .3), 5, 9)


def rollbehaelter():
    q = Netz()
    for e in (-1, 1):
        q.tube([(e * .36, -.38, .18), (e * .36, -.38, 1.68), (e * .36, .38, 1.68), (e * .36, .38, .18)], .012, "chrom_matt", 7)
        for k in range(8):
            q.tube([(e * .36, -.38, .30 + k * .18), (e * .36, .38, .30 + k * .18)], .004, "chrom_matt", 5, False)
        for k in range(5):
            q.tube([(e * .36, -.25 + k * .125, .18), (e * .36, -.25 + k * .125, 1.68)], .004, "chrom_matt", 5, False)
        for y in (-.32, .32):
            q.revolve([(.0005, -.015), (.055, -.015), (.055, .015), (.0005, .015)], "gummi_grau", 14, "x", (e * .30, y, .056))
    q.rbox((0, 0, .16), (.72, .80, .03), "chrom_matt", .004, 1)
    r = random.Random(1)
    z = .18
    for l in range(4):
        for a in (-.17, .17):
            for c in (-.19, .19):
                q.rbox((a, c, z + .14), (.32, .36, .27), ("karton", "kiste_blau", "karton", "kiste_gruen")[(l + int(a > 0)) % 4], .005, 1)
        z += .28
    return q


# ---- Leben ----------------------------------------------------------------------------------------------------------------------------------------
def lebendig(H):
    y = 1.7
    for i, art in enumerate(("f_jeans", "m_hemd", "f_rock")):
        person(H, art, "sitzen", -10.6 + i * 2.35 + .66, y - .45, 90 + 180, ton=i)
    # Kunden an den Kassen und im Markt
    for a in ((-11.35, 1.0, "m_shirt", "stehen", 90, 0), (-11.35, 3.0, "f_kleid", "handy", 180, 1), (-9.0, 1.1, "f_alt", "reden", 90, 0), (-8.95, 3.1, "m_sakko", "umschauen", 170, 2), (-6.65, .9, "f_sport", "stehen", 90, 0), (-6.65, 2.5, "m_pulli", "stehen", 180, 1), (-6.6, 3.9, "m_anzug", "handy", 180, 1),
              (.75, 1.05, "f_kostuem", "stehen", 0, 1), (4.25, 1.05, "m_blau", "umschauen", 0, 2),
              (-19.6, 3.1, "f_alt", "umschauen", 100, 1), (-19.7, 6.2, "m_pulli", "stehen", 90, 2), (-17.2, 2.9, "f_jeans", "umschauen", 0, 2), (-15.6, 5.3, "f_rock", "handy", 270, 0), (-16.8, 9.4, "m_hemd", "stehen", 180, 1),
              (-20.6, 12.5, "f_kleid", "reden", 0, 2), (-13.9, 12.1, "m_sakko", "reden", 0, 0), (-11.0, 12.1, "f_kostuem", "umschauen", 0, 3), (-7.4, 9.3, "m_shirt", "stehen", 100, 1), (-8.4, 7.4, "f_sport", "umschauen", 280, 0), (-2.8, 10.4, "f_jeans", "stehen", 90, 0), (-1.2, 7.2, "m_anzug", "handy", 260, 0),
              (3.3, 9.4, "f_alt", "umschauen", 90, 2), (6.4, 8.9, "m_pulli", "umschauen", 270, 0), (9.6, 11.2, "m_blau", "stehen", 270, 0), (-2.0, 14.4, "f_kleid", "stehen", 0, 0), (2.8, 14.5, "m_hemd", "umschauen", 10, 2)):
        person(H, a[2], a[3], a[0], a[1], a[4], ton=a[5])
    for a in ((-20.9, 14.75, "f_rock", 180, 1), (-14.6, 14.55, "m_blau", 180, 1), (-11.6, 14.55, "f_jeans", 180, 2), (9.0, 3.2, "f_kostuem", 180, 2)):
        person(H, a[2], "zuhoeren", a[0], a[1], a[3], ton=a[4])
    for x, y_, rz in ((-11.35, 4.0, .1), (-19.0, 4.6, 1.2), (-8.4, 8.5, .1), (3.4, 10.6, .15), (-3.1, 14.0, 1.4), (9.5, 12.4, .2)):
        H.viel("einkaufswagen", wagen, at(x, y_, 0, rz))
        r = random.Random(int(x * 10))
        for k in range(5):
            s = r.choice(("muesli_beere", "k_milch", "b_chips_s", "klo", "b_toast", "f_orange", "waschpulver", "pizza"))
            H.viel("ware_" + s, PACK[s][0], at(x, y_, 0, rz) @ at(-.12 + (k % 2) * .22, -.30 + (k // 2) * .20, .468, r.uniform(-.4, .4)))
    geher(H, "f_jeans", [[-17.6, -5.6], [-17.6, -1.4], [-13.2, 1.8], [-13.2, 9.0]], 3), geher(H, "m_shirt", [[-1.4, 5.0], [-8.0, 5.2], [-12.0, 5.4], [-12.0, 10.6]], 0)
    person(H, "m_blau", "umschauen", -12.6, 19.2, 200, ton=2), person(H, "m_pulli", "sitzen", -1.05, 18.8, 180, ton=2), person(H, "f_sport", "sitzen", -.15, 20.0, 0), becher(H, at(-.8, 19.3, .746))
    # Parkplatz
    person(H, "f_kleid", "umschauen", -6.6, -8.9, 40, ton=1), person(H, "m_anzug", "handy", -12.6, -7.4, 330, ton=2), person(H, "m_shirt", "reden", 6.0, -7.2, 100, ton=1), person(H, "f_rock", "zuhoeren", 6.9, -7.3, 280, ton=2), person(H, "f_alt", "sitzen", 8.4, -4.0, 0)
    geher(H, "m_sakko", [[-3.0, -14.6], [-8.5, -13.6], [-13.0, -7.3], [-17.0, -7.0]], 1), geher(H, "f_sport", [[-34, -24.2], [34, -24.2]], 2)
    H.viel("einkaufswagen", wagen, at(-6.2, -8.2, 0, .7))


# ---- Außen -------------------------------------------------------------------------------------------------------------------------------------------
def aussen(H):
    A, P_, R = "hof_asphalt", "platz_platten", "rasen_flaeche"
    boden(H, [(-36, -25, 36, 25, P_), (-34, -22.4, 34, -8.6, A), (15.0, -8.6, 34, 23, A), (-34, -7.0, -26.0, 23, R), (22.4, -25, 29.4, -22.4, A), (-12.6, -25, -5.6, -22.4, A), (XA, Y0, XE, Y1, None), (-26.0, 23.2, 15, 25, R)])
    rand(H, 36, 25, [(-12.6, -5.6), (22.4, 29.4)]), H.wand(-36, -25, -.5, 36, 25, 0)
    # Stellplätze: zwei Reihen, Fahrgasse dazwischen
    b = H.z("bau_mark")
    n1 = [(-33.4, 7), (-4.0, 9)]
    for x0, n in n1:
        stellplaetze(H, x0, -22.3, n, 2.6, 4.8, 0)
    stellplaetze(H, 13.0, -8.7, 10, 2.6, 4.4, math.pi), stellplaetze(H, -20.8, -8.7, 4, 2.6, 4.4, math.pi)
    fa = ("zivil_silber", "zivil_blau", "zivil_weiss", "zivil_grau", "zivil_schwarz", "transporter_weiss")
    for i, (x0, y, k, g) in enumerate([(-33.4, -19.9, k, 180) for k in (0, 1, 3, 4, 6)] + [(-4.0, -19.9, k, 180 if k % 2 else 0) for k in (0, 2, 3, 5, 6, 8)]):
        fahrzeug(H, fa[i % 5], x0 + (k + .5) * 2.6, y, g)
    ladeplatz(H, -31.2, -13.1, 2.6, 4.4), ladeplatz(H, -28.6, -13.1, 2.6, 4.4), lader(H, at(-28.6, -7.9, 0), (), 1), anfahrschutz(H, -28.6, -8.5, 0, 1.3)
    for i, k in enumerate((1, 2, 4, 5, 7, 8, 13.5, 15)):
        fahrzeug(H, fa[(i * 2 + 1) % 5], 13.0 - (k + .5) * 2.6, -10.9, 0 if k % 3 else 180)
    # Zebrastreifen, Pfeile, Eltern- und Ladeplätze
    for k in range(8):                                           # Fußweg vom Parkplatz zum Eingang
        streifen(H, -20.3, -13.2 + k * .84, -14.6, -12.75 + k * .84)
    pf = [(-.10, .9), (.10, .9), (.10, -.3), (.38, -.3), (0, -1.2), (-.38, -.3), (-.10, -.3)]
    for x, y, a in ((-10.8, -20, math.pi), (-7.4, -20, 0), (24.2, -20, math.pi), (27.6, -20, 0), (-24, -15.4, HALF), (4, -15.4, HALF), (18, -15.4, -HALF), (25, 3, 0), (25, 14, 0)):
        b.add(Netz().flat([(u, v_, .012) for u, v_ in pf], "farbe_weiss", n=(0, 0, 1)), at(x, y, 0, a))
    # Grüninseln mit Bäumen
    for x0, x1, y0, y1 in ((-15.0, -13.0, -22.4, -17.6), (-5.2, -4.2, -22.4, -17.6), (19.6, 22.0, -22.4, -17.6), (29.8, 34, -22.4, -17.6), (13.2, 14.8, -13.2, -3.5)):
        flaeche(H, x0, y0, x1, y1, .125, "rasen_flaeche")
        for p, q in (((x0, y0), (x1, y0)), ((x1, y0), (x1, y1)), ((x1, y1), (x0, y1)), ((x0, y1), (x0, y0))):
            bordstein(H, p, q)
        H.wand(x0, y0, 0, x1, y1, .12)
    for i, (x, y, z) in enumerate(((-14, -20, .12), (20.8, -20, .12), (32, -20, .12), (14.0, -11.4, .12), (14.0, -5.6, .12), (-31, -3, 0), (-29.4, 5, 0), (-31.4, 12, 0), (-28.6, 19, 0))):
        pflanze(H, ("ahorn_strasse_b", "linde_strasse_a", "ahorn_strasse_a")[i % 3], x, y, z, .8 + .05 * (i % 3))
    for i, (x, y) in enumerate(((-32.6, 1), (-27.6, 0), (-32.4, 8.4), (-27.4, 10), (-32.4, 16.2), (-27.2, 15), (-33, 21))):
        pflanze(H, ("hasel", "hartriegel", "lorbeer")[i % 3], x, y, 0, .85)
    for p, q in (((-34, -7), (-26, -7)), ((-26, -7), (-26, 23)), ((-34, -7), (-34, 23)), ((-34, 23), (-26, 23))):
        bordstein(H, p, q)
    # Wagen am Eingang
    wagenreihe(H, -12.2, -4.2, HALF, 14), wagenreihe(H, -12.2, -4.95, HALF, 11)
    # Blumenverkauf, Aufsteller
    for i, x in enumerate((-4.4, -3.3, -2.2)):
        q = Netz()
        for l in range(3):
            q.rbox((0, .18 + l * .26, .22 + l * .22), (1.0, .28, .03), "lamelle_holz", .005, 1)
        for e in (-.46, .46):
            extrude(q, [(0, 0), (.80, 0), (.80, .66), (.52, .66), (.52, .44), (.26, .44), (.26, .22), (0, .22)], -.015, .015, "lamelle_holz", at(e, .04, 0, HALF), .004)
        H.z("blumen").add(q, at(x, -4.1, 0))
        for l in range(3):
            for k in range(4):
                a = ("flower_gazania", "flower_empodium", "flower_ursinia", "periwinkle_plant")[(k + l + i) % 4]
                H.viel("blumentopf", lambda: Netz().revolve([(.0005, 0), (.055, 0), (.075, .11), (.080, .115), (.070, .115), (.066, .09), (.0005, .09)], "terrakotta_glasiert", 18, "z"), at(x - .36 + k * .24, -4.1 + .20 + l * .26, .235 + l * .22)), H.ding(a, x - .36 + k * .24, -4.1 + .20 + l * .26, .32 + l * .22, k * 80, solid=False, scale=.55)
        H.wand(x - .5, -4.1, 0, x + .5, -3.2, .7)
    aufsteller(H, -9.2, -6.9, "sp_beeren", .1), aufsteller(H, .6, -6.9, "sp_ernte", -.15), tafel(H, at(-14.25, Y0, 1.75), "oeffnung", .32, None, "alu_anthrazit", .02)
    for x in (2.4, 4.8):
        kuebel_gross(H, x, -3.9, .9)
    sitzbank(H, at(8.4, -3.9, 0))
    fahrradbuegel(H, 5.6, -5.2, 3)
    fahrrad(H, 5.75, -5.2, 0, "rad_rot", True), fahrrad(H, 7.0, -5.2, math.pi, "rad_blau")
    for i, x in enumerate((-13.0, -9.8, -6.6, -3.4, -.2, 3.0, 6.2, 9.4)):
        polleraussen(H, x, -8.1)
    # Anlieferung im Osten
    fahrzeug(H, "transporter_weiss", 17.4, 18.2, 270), H.viel("euro_palette", palette, at(13.4, 20.6, 0)), H.viel("euro_palette", palette, at(13.4, 20.6, .144)), H.viel("euro_palette", palette, at(13.4, 20.6, .288, .04))
    for y in (16.3, 20.1):
        H.viel("rammschutz", lambda: Netz().revolve([(.0005, 1.0), (.06, .98), (.07, .94), (.07, 0)][::-1], "warngelb", 18, "z"), at(12.55, y, 0)), H.wand(12.45, y - .08, 0, 12.65, y + .08, 1.0)
    for i, f in enumerate(("tonne_blau", "tonne_schwarz", "tonne_gruen", "tonne_schwarz")):
        H.viel("muellcontainer_" + f, lambda f=f: container(f), at(12.0 - i * 1.6 - 2, Y1 + .85, 0, math.pi)), H.wand(9.3 - i * 1.6, Y1 + .3, 0, 10.7 - i * 1.6, Y1 + 1.4, 1.3)
    stellplaetze(H, 34, -2.0, 9, 2.6, 5.0, HALF)
    for k, c in ((0, "zivil_grau"), (2, "zivil_weiss"), (3, "zivil_schwarz"), (6, "zivil_blau")):
        fahrzeug(H, c, 31.5, -2.0 + (k + .5) * 2.6, 90)
    for a, e in (((-34, 23.6), (34, 23.6)), ((34.4, -6), (34.4, 23.6)), ((-34.4, 23.6), (-34.4, -7))):
        pfostenzaun(H, a, e)
    for x, y, a in ((-24, -17.4, 0), (-14.0, -17.2, 0), (6, -17.2, 0), (20.8, -17.2, 0), (15.4, 6, HALF), (15.4, 21, HALF), (-26.6, 8, HALF)):
        mastleuchte(H, x, y, a, 6.5, 2 if y < -10 else 1)
    for y in (8, 13):
        lampe_aussenwand(H, at(XE, y, 3.4, HALF))
    # Werbemast
    q = Netz().rbox((0, 0, 3.6), (.34, .34, 7.2), "alu_anthrazit", .02, 2)
    for r_ in (0, math.pi):
        p = Netz().rbox((0, -.20, 6.2), (2.3, .16, 2.3), GRUEN, .06, 3)
        aufdruck(p, "verano_logo", -1.02, 5.18, 1.02, 7.22, -.283, "schild_licht")
        p.rbox((0, -.20, 4.55), (2.3, .12, .62), "alu_hell", .03, 2)
        q.add(p, at(0, 0, 0, r_))
    H.z("bau_mast").add(q, at(-4.7, -23.7, 0)), H.wand(-4.9, -23.9, 0, -4.5, -23.5, 7)
    for r_ in (0, math.pi):
        text(H.z("bau_mast"), "7 bis 22 Uhr", FETT, .34, "schrift_dunkel", at(-4.7, -23.7, 0, r_) @ at(0, -.266, 4.43), .01)


if __name__ == "__main__":
    H = Bau("supermarkt")
    huelle(H), raeume(H), windfang(H), obst(H), theken(H), gaenge(H), kuehlung(H), kassen(H), aktionen(H), hinten(H), lebendig(H), aussen(H)
    H.fertig(sys.argv[1], "supermarkt")
