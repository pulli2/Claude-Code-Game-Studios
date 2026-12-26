"""KORALL Tankstelle mit Shop, Waschstraße und zwei Schnellladern. Grundstück 72 x 50 m, Ursprung in der Mitte, Straße bei y = -25.

Aufruf: python tankstelle.py <ausgabeordner>. Das Haus steht für sich: In der Stadt wie an der Raststätte (Abfahrt D) wird es über
StadtWachen.ORTE aufgestellt. Einfahrt links (x -26), Ausfahrt rechts (x 26).
"""
from lader import *  # noqa: F401,F403

DX0, DX1, DY0, DY1, DH = -17.0, 9.0, -17.0, -3.2, 5.1             # Tankdach
SX0, SX1, SY0, SY1, SH = -16.0, 6.0, 3.6, 13.6, 3.35             # Shop
WX0, WX1, WY0, WY1 = 13.0, 18.4, 1.0, 19.0                       # Waschstraße
K, P = "lack_korall", "lack_petrol"
W = .3


# ---- Tankdach -------------------------------------------------------------------------------------------------------------------------
def dach(H):
    b = H.z("bau_tankdach")
    mx, my, w, d = (DX0 + DX1) / 2, (DY0 + DY1) / 2, DX1 - DX0, DY1 - DY0
    b.rbox((mx, my, DH + .50), (w - .3, d - .3, .86), "attika_innen", .02, 1)
    for a, c, l, r in ((mx, DY0, w, 0), (DX1, my, d, HALF), (mx, DY1, w, math.pi), (DX0, my, d, -HALF)):   # Blende: Koralle, weiße Fuge, Petrol
        T = at(a, c, 0, r)
        b.add(Netz().rbox((0, .07, DH + .62), (l + .02, .16, .78), K, .03, 2).rbox((0, .05, DH + .205), (l + .04, .16, .05), "leucht_korall", .01, 1).rbox((0, .08, DH + .09), (l, .16, .18), P, .015, 1).rbox((0, .08, DH + 1.03), (l + .04, .22, .05), P, .01, 1), T)
    b.rbox((mx, my, DH + .055), (w - .28, d - .28, .03), "blech_weiss", .004, 1)
    for i in range(int(w / 1.0)):                                # Fugen der Untersicht
        b.rbox((DX0 + .5 + i, my, DH + .037), (.02, d - .3, .008), "gestell_grau", .001, 1)
    n, m = 5, 3
    for i in range(n):
        for j in range(m):
            x, y = DX0 + (i + .5) * w / n, DY0 + (j + .5) * d / m
            H.viel("bau_dachleuchte", lambda: Netz().rbox((0, 0, .02), (1.25, .55, .05), "alu_hell", .012, 1).rbox((0, 0, -.008), (1.12, .44, .012), "led_feld", .004, 1), at(x, y, DH + .02)), H.lampe(x, y, DH - .12, 2.2, 8.5, art="aussen")
    leuchtbuchstaben(H, "KORALL", at(-9.6, DY0 - .03, DH + .36), .62, "schrift_licht", .08, FETT, .06), leuchtbuchstaben(H, "KORALL", at(DX1 + .03, my, DH + .36, HALF), .62, "schrift_licht", .08, FETT, .06), leuchtbuchstaben(H, "KORALL", at(DX0 - .03, my, DH + .36, -HALF), .62, "schrift_licht", .08, FETT, .06)
    koralle(H.z("bau_schrift"), at(3.0, DY0 - .035, DH + .60), .56)
    H.z("bau_tankdach").flat([(DX0 + .2, DY0 + .2, DH + .95), (DX1 - .2, DY0 + .2, DH + .95), (DX1 - .2, DY1 - .2, DH + .95), (DX0 + .2, DY1 - .2, DH + .95)], "dach_kies", n=(0, 0, 1)), H.wand(DX0, DY0, DH, DX1, DY1, DH + 1)
    # vier Tankinseln
    nr = 0
    for y in (-13.4, -7.0):
        for x in (-10.6, 2.0):
            insel(H, x, y, nr)
            nr += 2


def koralle(b, T, s):
    """Zeichen der Marke: Fächer aus sechs Armen."""
    for k in range(6):
        a = math.radians(20 + k * 28)
        c, e = math.cos(a) * s, math.sin(a) * s
        l = .95 if k in (0, 5) else 1.08
        q = Netz().rbox((s * .30 * l, 0, 0), (s * .66 * l, .05, s * .09), "schrift_licht", .015, 2)
        b.add(q, T @ at(0, -.02, -s * .35, 0, 0, -a))
        b.add(Netz().revolve([(.0005, -.03), (s * .10, -.03), (s * .115, -.015), (s * .115, .02), (.0005, .02)], "schrift_licht", 20, "y"), T @ at(c * .66 * l, -.02, -s * .35 + e * .66 * l))


def zapfsaeule():
    """Mehrstoffsäule, beidseitig: 1,25 x 0,62 x 2,15 m, je vier Zapfpistolen."""
    q = Netz()
    q.rbox((0, 0, .06), (1.22, .56, .12), "gestell_schwarz", .01, 1), q.rbox((0, 0, .55), (1.24, .60, .86), "blech_weiss", .025, 2), q.rbox((0, 0, 1.38), (1.24, .40, .84), P, .02, 2), q.rbox((0, 0, 1.92), (1.28, .62, .30), K, .035, 3), q.rbox((0, 0, 2.09), (1.20, .54, .05), P, .012, 1)
    for x in (-.60, .60):
        q.rbox((x, 0, 1.36), (.06, .60, .86), "alu_hell", .012, 1)
    for s in (0, math.pi):
        m = Netz()
        aufdruck(m.rbox((0, -.19, 1.52), (.50, .10, .40), "geraet_schwarz", .012, 1), "zapf_schirm", -.225, 1.345, .225, 1.695, -.2415, "schild_licht")
        m.rbox((0, -.235, 1.225), (.30, .05, .11), "geraet_grau", .008, 1).rbox((-.06, -.262, 1.225), (.10, .004, .07), "schirm_dunkel", .002, 1)
        for a in range(3):
            for c in range(3):
                m.rbox((.03 + a * .032, -.262, 1.20 + c * .026), (.022, .008, .018), "taste_weiss", .003, 1)
        for k in range(4):                                       # Zapfpistolen in ihren Köchern
            x = (-.49, -.36, .36, .49)[k]
            m.rbox((x, -.255, .82), (.115, .08, .34), "geraet_schwarz", .012, 2)
            f = ("sorte_1", "sorte_0", "sorte_2", "sorte_3")[k]
            aufdruck(m, f, x - .055, 1.02, x + .055, 1.13, -.302, "schild")
            m.rbox((x, -.27, 1.075), (.12, .06, .12), "geraet_schwarz", .006, 1)
            m.add(zapfpistole(("leucht_gruen_matt", "leucht_gruen_matt", "farbe_blau", "geraet_schwarz")[k]), at(x, -.315, .80))
            h = .05 + .03 * k                                    # Schlauch: aus dem Kopf, durchhängend, zurück zur Pistole
            kabelbogen(m, [(x * 1.0, -.29, 1.80), (x * 1.06, -.40, 1.50), (x * 1.10, -.46, .80), (x * 1.04, -.44, .26 + h), (x, -.42, .42), (x, -.40, .655)], .013, "gummi", 12)
        aufdruck(m, "korall_logo", -.12, .30, .12, .54, -.3015, "schild"), m.rbox((0, -.31, .24), (.90, .012, .03), K, .003, 1)
        q.add(m, at(0, 0, 0, s))
    return q


def zapfpistole(griff):
    """Hängt mit dem Rohr nach oben in der Säule (Ebene yz)."""
    q = Netz()
    q.tube([(0, .02, .16), (0, .0, .07), (0, -.045, 0)], [.011, .013, .017], "alu_hell", 10), q.rbox((0, -.05, -.02), (.040, .055, .085), griff, .012, 2)
    q.tube([(0, -.055, -.05), (0, -.085, -.10), (0, -.088, -.145)], [.017, .016, .015], griff, 10)
    return q.tube([(0, -.035, -.055), (0, -.045, -.10), (0, -.075, -.135)], .005, "alu_hell", 6)


def insel(H, x, y, nr):
    b = H.z("inseln")
    L, w = 6.4, 1.25
    q = Netz()
    q.loft([[(a, c, z) for a, c in rrect(-L / 2 - e, -w / 2 - e, L / 2 + e, w / 2 + e, w / 2 - .02, 8)] for z, e in ((-.05, 0), (.13, 0), (.16, -.03))], "kantstein_hell")
    for e in (-1, 1):
        q.tube([(e * (L / 2 - .15), -.38, .1), (e * (L / 2 - .15), -.38, .80), (e * (L / 2 - .15), -.30, .90), (e * (L / 2 - .15), .30, .90), (e * (L / 2 - .15), .38, .80), (e * (L / 2 - .15), .38, .1)], .045, "edelstahl_matt", 14)
        q.tube([(e * (L / 2 - .15), -.20, .90), (e * (L / 2 - .15), .20, .90)], .047, K, 14)
    H.viel("tankinsel", lambda: q, at(x, y, 0)), H.wand(x - L / 2, y - w / 2, 0, x + L / 2, y + w / 2, .16), H.wand(x - L / 2, y - .42, 0, x - L / 2 + .3, y + .42, .95), H.wand(x + L / 2 - .3, y - .42, 0, x + L / 2, y + .42, .95)
    H.viel("zapfsaeule", zapfsaeule, at(x - .9, y, .16)), H.wand(x - 1.55, y - .33, 0, x - .25, y + .33, 2.3)
    # Stütze mit Nummernschildern
    b.rbox((x + 1.2, y, DH / 2 + .05), (.42, .42, DH), "blech_weiss", .03, 2), b.rbox((x + 1.2, y, 1.0), (.46, .46, 1.7), P, .02, 2), H.wand(x + .98, y - .22, 0, x + 1.42, y + .22, DH)
    for s in (0, 1):
        k = nr + s
        key, u = ("saeule_nr", k / 4) if k < 4 else ("saeule_nr2", (k - 4) / 4)
        p = Netz().rbox((0, 0, 0), (.62, .05, .62), P, .012, 2)
        blatt(p, [(-.28, -.0265, -.28), (.28, -.0265, -.28), (.28, -.0265, .28), (-.28, -.0265, .28)], (0, -1, 0), teil_uv(key, u + .003, 0, u + .247, 1), "schild_licht")
        b.add(p, at(x + 1.2, y + (-.245 if s == 0 else .245), 3.0, 0 if s == 0 else math.pi))
        aufdruck(b_ := Netz().rbox((0, .012, 0), (.42, .02, .20), "alu_hell", .004, 1), "rauchverbot", -.20, -.09, -.02, .09, .0008, "schild"), aufdruck(b_, "motor_aus", .02, -.09, .20, .09, .0008, "schild"), b.add(b_, at(x + 1.2, y + (-.245 if s == 0 else .245), 1.62, 0 if s == 0 else math.pi))
    # Abfalleimer, Wassereimer mit Abzieher, Handschuhe, Feuerlöscher
    H.viel("insel_eimer", inseleimer, at(x + 2.1, y, .16)), H.wand(x + 1.85, y - .2, 0, x + 2.35, y + .2, 1.2)
    H.viel("ware_f_scheibe", PACK["f_scheibe"][0], at(x + .55, y - .15, .16)), H.viel("ware_f_scheibe", PACK["f_scheibe"][0], at(x + .55, y + .15, .16, math.pi)), H.viel("ware_f_motoroel", PACK["f_motoroel"][0], at(x + .32, y - .18, .16, .1))


def inseleimer():
    q = Netz().rbox((0, 0, .50), (.42, .36, .98), P, .03, 3).rbox((0, 0, 1.02), (.46, .40, .06), K, .02, 2)
    for s in (-1, 1):
        q.rbox((0, s * .185, .84), (.28, .012, .14), "gestell_schwarz", .02, 2)
    q.revolve([(.0005, .72), (.085, .72), (.10, .98), (.105, .98), (.105, 1.0), (.092, 1.0), (.085, .76), (.0005, .76)], "kiste_blau", 20, "z", (.36, 0, -.0))
    q.rbox((.26, 0, .86), (.10, .10, .04), "gestell_schwarz", .006, 1)
    q.add(Netz().tube([(0, 0, 0), (0, 0, .52)], .010, "alu_hell", 8).rbox((0, 0, .54), (.20, .025, .045), "gummi", .006, 1).rbox((0, .022, .54), (.18, .03, .04), "schwamm", .010, 2), at(.36, 0, .78, .4, 0, .14))
    return q


# ---- Shop --------------------------------------------------------------------------------------------------------------------------------
def shop(H):
    b = H.z("bau_fassade")
    L = SX1 - SX0
    glas = (-15.4, 2.6)
    T = mauer(H, "bau_wand", (SX0, SY0), (SX1, SY0), 0, SH + .5, W, "fassade_korall", "wand_shop", [loch((glas[0] + glas[1]) / 2 - SX0, glas[1] - glas[0], 0, 3.1, 0, True, "alu_anthrazit")])
    gx = (glas[0] + glas[1]) / 2
    glasfront(H, at(gx, SY0 + .08, 0), glas[1] - glas[0], 3.1, 10, (.5, 2.5), tuer=(-1.8, 1.8 * 2, 2.5)), automatiktuer(H, 0, at(gx - 1.8, SY0 + .08, 0), 3.5, 2.5)
    mauer(H, "bau_wand", (SX1, SY0), (SX1, SY1), 0, SH + .5, W, "fassade_korall", "wand_shop", [loch(8.2, 1.0, 0, 2.12, 0, True, "alu_anthrazit")]), mauer(H, "bau_wand", (SX1, SY1), (SX0, SY1), 0, SH + .5, W, "fassade_korall", "wand_shop")
    mauer(H, "bau_wand", (SX0, SY1), (SX0, SY0), 0, SH + .5, W, "fassade_korall", "wand_shop", [loch(SY1 - 6.6, 4.2, .9, 2.0, 0, laibung="alu_anthrazit")])
    glasfront(H, at(SX0 + .08, 6.6, .9, -HALF), 4.2, 2.0, 3, (), koll=False), H.wand(SX0, 4.5, .9, SX0 + .1, 8.7, 2.9)
    drehtuer(H, "shop_hof", at(SX1, SY0 + 8.2, 0, HALF) @ at(0, .08, 0), 1.0, 2.12, .14, P, text="Hoftür")
    # Dach mit weitem Überstand und Holzuntersicht
    b.rbox(((SX0 + SX1) / 2, (SY0 + SY1) / 2 - .9, SH + .74), (L + 1.6, SY1 - SY0 + 3.0, .44), "blech_weiss", .03, 2), b.rbox(((SX0 + SX1) / 2, SY0 - 2.42, SH + .74), (L + 1.64, .06, .30), K, .012, 1), b.rbox(((SX0 + SX1) / 2, SY0 - 2.42, SH + .555), (L + 1.66, .07, .04), "leucht_korall", .008, 1)
    lamellendecke(H.z("bau_untersicht"), SX0 - .7, SY0 - 2.3, SX1 + .7, SY0 - .02, SH + .52, .14, "lamelle_holz"), H.wand(SX0 - .8, SY0 - 2.4, SH + .5, SX1 + .8, SY1 + .6, SH + 1)
    H.z("bau_dach").rbox(((SX0 + SX1) / 2, (SY0 + SY1) / 2, SH + 1.0), (L - 2, SY1 - SY0 - 1, .08), "dach_kies", .01, 1), klimageraet(H, at(-10, 9, SH + 1.0)), klimageraet(H, at(-2, 10, SH + 1.0))
    for x in np.arange(SX0 + 1.4, SX1, 3.2):
        H.viel("bau_einbauspot", lambda: Netz().revolve([(.0005, 0), (.07, 0), (.085, -.012), (.09, .01)], "leuchte_aussen", 20, "z"), at(x, SY0 - 1.2, SH + .44)), H.lampe(x, SY0 - 1.2, SH + .36, 1.3, 5.0, art="aussen")
    tafel(H, at(-12.2, SY0 - 2.46, SH + .74), "shop_wort", 3.4, None, P, .05, .03, True, "bau_schrift")
    for x, y, r in ((SX0 + .3, SY0, 0), (SX1 - .3, SY0, 0), (SX1, 10, HALF)):
        kamera(H, at(x, y, 3.05, r))
    shop_innen(H)


def shop_innen(H):
    x0, x1, y0, y1 = SX0 + W, SX1 - W, SY0 + W, SY1 - W
    zimmerflaeche(H, x0, y0, x1, y1, SH, "boden_korall", "akustikdecke", licht=[], e=1.4, sockel="sockelleiste")
    H.extra["raeume"][-1][6] = .60
    fl = H.z("markt_boden")
    fl.flat([(x, y, .006) for x, y in rechteck(x0, y0, -10.6, 9.6)], "parkett_fisch", n=(0, 0, 1)), fl.rbox((-8.2, y0 + 1.05, .006), (3.4, 1.7, .012), "fussmatte", .004, 1)
    # Lager und WC im Osten abgetrennt
    T = innen(H, (2.4, y1), (2.4, y0), SH, "wand_lager", "wand_shop", [loch(y1 - 11.6, .98, 0, 2.12, 0, True)], t=.14)
    drehtuer(H, "shop_lager", at(2.4, 11.6, 0, -HALF), schild=["Personal"], text="Personal", mat=P)
    innen(H, (2.54, 8.0), (x1, 8.0), SH, "wand_lager", "wand_lager", t=.14)
    for y in (9.2, 11.8):
        ledfeld(H, 4.0, y, SH, 1.0, 5.0)
    ledfeld(H, 4.0, 5.8, SH, 1.0, 5.0)
    stahlregal(H, at(4.6, y1 - .52, 0), 2.0, 2.2, .5, 4, ware_kartons, 3), stahlregal(H, at(4.4, 8.14 + .52, 0, math.pi), 1.6, 2.2, .5, 4, ware_kartons, 5), stahlregal(H, at(5.68 - .52, 5.6, 0, -HALF), 2.4, 2.2, .5, 4, ware_kartons, 8)
    # Leuchten
    for x in (-13.6, -10.2, -6.8, -3.4, -.2):
        lichtband2(H, x, 5.4, 11.6, SH)
    # Kühlwand hinten
    ge = [["f_cola", "f_wasser", "f_orange"], ["d_cola", "d_orange", "d_zitrone"], ["d_energy", "d_kaffee", "d_energy"], ["k_orange", "k_multi", "f_apfel"], ["d_bier", "d_zitrone", "d_bier"]]
    for k in range(6):
        kuehl_voll(H, at(-5.2 + k * 1.25, y1 - .74, 0), [ge[(z + k // 2) % 5] for z in range(5)], 12 + k)
    H.z("markt_wand").rbox((-2.07, y1 - .38, 2.62), (7.6, .74, .92), P, .01, 1), text(H.z("schilder"), "EISKALT", FETT, .42, "schrift_licht", at(-2.07, y1 - .765, 2.46), .02, space=.06)
    # Gondeln mit Knabberei, Auto, Süßem
    so = ((["b_chips_p", "b_chips_s", "b_chips_z", "b_gummi"], ["schoko_vm", "schoko_nuss", "kekse", "b_gummi", "schoko_beere"]), (["f_motoroel", "f_scheibe", "f_motoroel"], ["b_toast", "d_mais", "fusilli", "b_kaffee", "k_milch_l", "g_erdbeer", "klo"]))
    for i, x in enumerate((-5.0, -1.4)):
        for s in (-1, 1):
            for k in range(3):
                regal_voll(H, at(x + s * .40, 7.0 + k * 1.0, 0, s * HALF), [[so[i][s > 0][(k + z + j) % len(so[i][s > 0])] for j in range(2)] for z in range(4)], i * 30 + k + (s > 0) * 9, 1.0, 1.45, .40, (.16, .52, .84, 1.12), luecken=.06)
    # Kassentheke links vom Eingang (Westen), Wand mit Kaffeetafel
    T = at(-14.1, 11.35, 0)
    q = Netz().rbox((1.4, -.0, .50), (4.6, .72, .98), P, .015, 2).rbox((1.4, -.02, 1.02), (4.72, .84, .05), "marmor_theke", .010, 1).rbox((1.4, -.375, .52), (4.5, .02, .08), "leucht_korall", .004, 1)
    for k in range(42):
        q.rbox((-.84 + k * .108, -.372, .52), (.05, .022, .92), "lamelle_holz", .006, 1)
    H.z("kassen").add(q, T), wand_T(H, T, -.9, -.4, 0, 3.75, .38, 1.06)
    for x in (.5, 2.5):
        q = Netz().tube([(0, .1, 0), (0, .1, .30)], .018, "geraet_schwarz", 10)
        q.add(aufdruck(Netz().rbox((0, 0, 0), (.36, .035, .28), "geraet_schwarz", .010, 1), "kasse_schirm", -.165, -.124, .165, .124, -.0185, "schild_licht"), at(0, .1, .42, math.pi, -.2)).rbox((.34, -.12, .03), (.10, .17, .05), "geraet_schwarz", .012, 2).rbox((.34, -.12, .057), (.07, .06, .003), "leucht_blau", .001, 1)
        H.z("kassen").add(q, T @ at(x, 0, 1.045))
    aufsteller_riegel(H, T @ at(1.5, -.18, 1.045)), aufsteller_riegel(H, T @ at(3.2, -.18, 1.045))
    tafel(H, at(-13.2, y1, 2.45), "kaffee_tafel", 2.3, None, "gestell_schwarz", .03, .02, True), tafel(H, at(-10.6, y1, 2.35), "p_kaffee", .85, None, "messing_matt")
    q = Netz().rbox((0, -.26, .45), (4.8, .50, .90), "holz_wand", .008, 1).rbox((0, -.26, .92), (4.84, .56, .04), "marmor_theke", .008, 1).rbox((0, -.14, 1.62), (4.6, .26, .03), "lamelle_holz", .005, 1)
    for k in range(6):
        q.rbox((-2.0 + k * .8, -.515, .46), (.76, .018, .80), "moebel_front", .003, 1)
    B_ = at(-12.9, y1, 0)
    H.z("kassen").add(q, B_), wand_T(H, B_, -2.4, -.56, 0, 2.4, 0, 1.0)
    H.z("theke").add(espressomaschine(), B_ @ at(-1.2, -.30, .94)), H.z("theke").add(espressomaschine(), B_ @ at(.0, -.30, .94))
    for k in range(18):
        H.viel("pappbecher", lambda: Netz().revolve([(.0005, 0), (.028, 0), (.040, .11), (.043, .112), (.041, .116), (.0005, .118)], "lack_korall", 18, "z").revolve([(.0335, .035), (.0385, .075)], "papier", 18, "z"), B_ @ at((-2.1, -.6)[k // 9] + (k % 9) * .11, -.14, 1.635))
    vitrine(H, at(-8.75, 11.35, 0), 1.6)
    # Wandregal zwischen Theke und Kühlwand
    for k in range(3):
        regal_voll(H, at(-9.3 + k * 1.2, y1 - .46, 0), [["b_kaffee", "b_kaffee2"], ["tee", "tee_beere", "kekse"], ["b_chips_p", "b_chips_z"], ["b_gummi", "schoko_vm", "schoko_nuss"], ["kuchen", "muesli_schoko"]], 90 + k)
    text(H.z("schilder"), "KAFFEE & SNACKS", FETT, .34, "lack_korall", at(-8.1, y1 - .004, 2.45), .03, space=.04)
    # Bistro mit Stehtischen im Westen am Fenster
    for x, y in ((-14.2, 5.2), (-14.2, 7.4), (-12.4, 6.3)):
        H.viel("bistrotisch", bistrotisch, at(x, y, 0)), H.wand(x - .35, y - .35, 0, x + .35, y + .35, .76)
        for a in (0, 1):
            schalenstuhl(H, at(x, y, 0, a * math.pi + .3) @ at(0, .68, 0), ("sitz_koralle", "sitz_petrol")[(a + int(y)) % 2])
        becher(H, at(x + .12, y - .1, .76), "becher_weiss"), H.ding("croissant", x - .12, y + .08, .76, 40 * x, solid=False)
    for x, y in ((-14.2, 5.2), (-14.2, 7.4), (-12.4, 6.3)):
        pendel(H, x, y, 2.15, SH, "lack_korall", .19, 1.2, 4.0)
    # Zeitschriften und Blumen am Fenster, Eistruhe, Grillkohle
    for i, x in enumerate((-4.3, -3.0, -1.7)):
        zeitungsregal(H, at(x, y0 + .06, 0, math.pi), i)
        tafel(H, at(x, y0 + .045, .92), ("p_kaffee", "sp_saft", "p_waesche")[i], 1.02, 1.40, P, .02, .03)
    truhe_voll(H, at(.5, y0 + .85, 0, math.pi), ["eis", "eis", "pizza", "b_beeren"], 4, 1.6, .85, .86)
    snackautomat(H, at(2.38, 6.2, 0, -HALF), P, "KORALL"), wanduhr(H, 2.39, 8.6, 2.5, -HALF)


def lichtband2(H, x, y0, y1, decke):
    L = y1 - y0
    H.z("markt_licht").rbox((x, (y0 + y1) / 2, decke - .02), (.16, L, .04), "alu_hell", .006, 1).rbox((x, (y0 + y1) / 2, decke - .043), (.12, L - .04, .010), "led_feld", .003, 1)
    for k in range(3):
        H.lampe(x, y0 + (k + .5) * L / 3, decke - .10, 1.35, 5.5)


def aufsteller_riegel(H, T):
    q = Netz().rbox((0, .06, .012), (.44, .24, .02), "gestell_schwarz", .004, 1)
    for k in range(3):
        q.rbox((0, -.03 + k * .08, .04 + k * .045), (.44, .08, .012), "gestell_schwarz", .003, 1)
    H.viel("riegelstand", lambda: q, T)
    for k in range(3):
        for i in range(3):
            H.viel("ware_" + ("r_nuss", "r_schoko", "r_kokos")[i], PACK[("r_nuss", "r_schoko", "r_kokos")[i]][0], T @ at(-.145 + i * .145, -.03 + k * .08, .047 + k * .045, 0, -.25)), H.viel("ware_" + ("r_nuss", "r_schoko", "r_kokos")[i], PACK[("r_nuss", "r_schoko", "r_kokos")[i]][0], T @ at(-.145 + i * .145, -.02 + k * .08, .066 + k * .045, 0, -.25))


def zeitungsregal(H, T, seed):
    q = Netz()
    for k in range(5):
        q.add(Netz().rbox((0, .02, .15), (1.16, .012, .34), "gestell_schwarz", .003, 1).rbox((0, -.03, -.01), (1.16, .09, .012), "gestell_schwarz", .003, 1).rbox((0, -.075, .03), (1.16, .008, .07), "glas_klar", .002, 1), at(0, .10 + k * .055, .26 + k * .27, 0, -.22))
    for x in (-.58, .58):
        q.rbox((x, .26, .80), (.03, .42, 1.60), "gestell_schwarz", .005, 1)
    H.viel("zeitungsregal", lambda: q, T), wand_T(H, T, -.6, 0, 0, .6, .48, 1.6)
    r = random.Random(seed)
    for k in range(5):
        for i in range(5):
            f = r.choice(("titel_a", "titel_b", "titel_c", "titel_d", "titel_e"))
            H.viel("heft_" + f, lambda f=f: heft(f), T @ at(0, .10 + k * .055, .26 + k * .27, 0, -.22) @ at(-.46 + i * .23, -.004, 0))


def heft(f):
    """Zeitschrift, Titel aus Bildern der Warentafel und Schriftbalken."""
    k = {"titel_a": "sp_ernte", "titel_b": "sp_beeren", "titel_c": "p_waesche", "titel_d": "p_anlage", "titel_e": "sp_saft"}[f]
    q = Netz().rbox((0, 0, .14), (.21, .010, .28), "papier", .001, 1)
    aufdruck(q, k, -.104, .001, .104, .279, -.0056, "schild")
    return q


# ---- Waschstraße --------------------------------------------------------------------------------------------------------------------------
def waschstrasse(H):
    b = H.z("bau_fassade")
    h, cx = 4.2, (WX0 + WX1) / 2
    L = WY1 - WY0
    mauer(H, "bau_wand", (WX1, WY0), (WX1, WY1), 0, h, W, "fassade_korall", "fliesen_waesche"), mauer(H, "bau_wand", (WX0, WY1), (WX0, WY0), 0, h, W, "fassade_korall", "fliesen_waesche", [loch(L * f, 3.4, .9, 2.2, 0, laibung="alu_anthrazit") for f in (.2, .5, .8)])
    for f in (.2, .5, .8):
        glasfront(H, at(WX0 + .08, WY1 - L * f, .9, -HALF), 3.4, 2.2, 2, (), koll=False)
    H.wand(WX0, WY0, .9, WX0 + .1, WY1, 3.1)
    b.rbox((cx, (WY0 + WY1) / 2, h + .16), (WX1 - WX0 + .5, L + .5, .34), "blech_weiss", .02, 2), H.wand(WX0, WY0, h, WX1, WY1, h + .3)
    for y, s in ((WY0, -1), (WY1, 1)):                           # Portale
        for e in (-1, 1):
            b.rbox((cx + e * (WX1 - WX0) / 2 - e * .32, y + s * .12, 2.1), (.78, .36, 4.3), "lack_wasser", .05, 3)
        b.rbox((cx, y + s * .14, 3.85), (WX1 - WX0 + .1, .40, .95), "lack_wasser", .05, 3), b.rbox((cx, y + s * .345, 3.42), (WX1 - WX0 - .4, .03, .04), "leucht_wasser", .008, 1)
    leuchtbuchstaben(H, "WASCHPARK", at(cx, WY0 - .20, 3.62), .50, "schrift_licht", .07, FETT, .04)
    zimmerflaeche(H, WX0 + W, WY0, WX1 - W, WY1, h - .02, "hallenboden", "blech_weiss", e=1.2, sockel=None)
    H.extra["raeume"][-1][6] = .55
    f = H.z("waesche")
    f.rbox((cx, (WY0 + WY1) / 2, .012), (.5, L - .6, .02), "stahl_gebuerstet", .004, 1)
    for k in range(60):
        f.rbox((cx, WY0 + .5 + k * (L - 1) / 59, .026), (.44, .04, .012), "gestell_schwarz", .002, 1)
    for e in (-1, 1):                                            # Führungsschienen
        f.tube([(cx + e * 1.12, WY0 - 1.2, .10), (cx + e * 1.05, WY0 + .6, .13), (cx + e * 1.05, WY1 - .4, .13)], .045, "warngelb", 12)
        for k in range(9):
            f.rbox((cx + e * 1.05, WY0 + .8 + k * 2.0, .05), (.10, .12, .12), "stahl_gebuerstet", .006, 1)
        H.wand(cx + e * 1.05 - .05, WY0 - 1, 0, cx + e * 1.05 + .05, WY1 - .4, .18)
    r = random.Random(3)
    for y, fa in ((5.0, "borste_blau"), (12.6, "borste_korall")):
        for e in (-1, 1):
            buerste(H, at(cx + e * 1.72, y, .35), 2.3, .62, fa)
            f.rbox((cx + e * 1.72, y, 2.9), (.36, .36, .34), "geraet_grau", .03, 2), f.rbox((cx + e * 1.72, y, 3.6), (.16, .16, 1.1), "stahl_gebuerstet", .01, 1)
        buerste(H, at(cx - 1.75, y + 2.0, 2.75, 0, 0, HALF), 3.5, .55, fa)
        for e in (-1, 1):
            f.rbox((cx + e * 1.98, y + 2.0, 2.1), (.20, .26, 4.1), "stahl_gebuerstet", .015, 1), f.rbox((cx + e * 1.98, y + 2.0, 2.75), (.26, .34, .34), "geraet_grau", .02, 2)
    for y in (2.6, 9.6, 16.6):                                   # Sprühbögen und Trockner
        m = "edelstahl_matt"
        f.tube([(cx - 2.2, y, 0), (cx - 2.2, y, 3.3), (cx - 2.0, y, 3.5), (cx + 2.0, y, 3.5), (cx + 2.2, y, 3.3), (cx + 2.2, y, 0)], .05, m, 12)
        for k in range(8):
            f.revolve([(.0005, 0), (.018, 0), (.028, .05)], "taste_rot" if y < 5 else "leucht_blau", 10, "z", (cx - 1.6 + k * .457, y, 3.42))
        H.z("waesche_licht").tube([(cx - 2.12, y - .07, .2), (cx - 2.12, y - .07, 3.25), (cx + 2.12, y - .07, 3.25), (cx + 2.12, y - .07, .2)], .012, "leucht_wasser" if y > 5 else "leucht_korall", 6)
    for x in (cx - 1.2, cx, cx + 1.2):
        f.rbox((x, 17.8, 3.55), (.9, .7, .8), "lack_wasser", .06, 3), f.rbox((x, 17.55, 3.08), (.7, .14, .22), "gestell_schwarz", .02, 2)
    for y in (3.6, 8.0, 11.0, 15.2):
        H.z("markt_licht").rbox((cx - 2.15, y, 3.75), (.12, 2.2, .10), "led_feld", .02, 1).rbox((cx + 2.15, y, 3.75), (.12, 2.2, .10), "led_feld", .02, 1), H.lampe(cx, y, 3.7, 1.8, 6.0)
    schaum(H, cx, 9.4)
    fahrzeug(H, "zivil_blau", cx, 9.6, 0)
    # Bezahlsäule und Preistafel vor der Einfahrt
    T = at(WX0 - .9, WY0 - 3.2, 0)
    q = Netz().rbox((0, 0, .10), (.7, .5, .2), "sichtbeton_hell", .012, 1).rbox((0, 0, .85), (.46, .32, 1.4), "lack_wasser", .03, 3).rbox((0, -.165, 1.15), (.34, .02, .46), "geraet_schwarz", .012, 1)
    aufdruck(q, "sb_schirm", -.145, 1.14, .145, 1.355, -.1765, "schild_licht"), q.rbox((.06, -.18, 1.02), (.14, .02, .12), "geraet_grau", .006, 1)
    H.z("waesche").add(q, T @ at(0, 0, 0, HALF)), H.wand(WX0 - 1.25, WY0 - 3.5, 0, WX0 - .55, WY0 - 2.9, 1.6)
    q = Netz().tube([(-.55, 0, 0), (-.55, 0, 2.5)], .04, "alu_anthrazit", 10).tube([(.55, 0, 0), (.55, 0, 2.5)], .04, "alu_anthrazit", 10)
    H.z("waesche").add(q, at(WX1 + 1.4, WY0 - 1.8, 0)), tafel(H, at(WX1 + 1.4, WY0 - 1.8 + .02, 1.62), "waesche_tafel", 1.02, None, "alu_anthrazit", .06, .03, True, "bau_schrift"), H.wand(WX1 + .8, WY0 - 1.9, 0, WX1 + 2.0, WY0 - 1.7, 2.5)


def buerste(H, T, h, r, m):
    """Waschbürste: Kern und Kränze aus weichen Lamellen."""
    def netz():
        q = Netz().tube([(0, 0, 0), (0, 0, h)], .07, "stahl_gebuerstet", 12)
        rr = random.Random(5)
        n = round(h / .115)
        for k in range(n):
            z = (k + .5) * h / n
            m_ = 22
            P = []
            for i in range(m_):
                a = TAU * i / m_ + k * .5
                R = r * rr.uniform(.90, 1.04)
                P.append((a, R, rr.uniform(-.035, .035)))
            ring = lambda f, dz: [(R * f * math.cos(a) if f else .07 * math.cos(a), R * f * math.sin(a) if f else .07 * math.sin(a), z + d * f + dz) for a, R, d in P]
            q.grid([[*ring(0, .012)], [*ring(.55, .030)], [*ring(1, -.02)]], m, cv=True), q.grid([[*ring(0, -.012)], [*ring(.55, .0)], [*ring(1, -.035)]], m, cv=True, flip=True)
        return q
    H.viel(f"buerste_{m}_{round(h * 10)}", netz, T)


def schaum(H, x, y):
    r = random.Random(8)
    q = Netz()
    for i in range(110):
        s = r.uniform(.04, .13)
        q.revolve([(max(.0004, s * math.sin(t)), s * .45 * -math.cos(t)) for t in np.linspace(HALF * .6, math.pi, 5)], "schaum", 9, "z", (x + r.uniform(-1.5, 1.5), y + r.uniform(-3.4, 3.4), .02))
    H.z("waesche").add(q)


# ---- Hof ----------------------------------------------------------------------------------------------------------------------------------------
def hof(H):
    A, P_, R = "hof_asphalt", "platz_platten", "rasen_flaeche"
    boden(H, [(-36, -25, 36, 25, P_), (-34, -22.2, 34, 1.4, A), (6.8, 1.4, 34, 21.5, A), (-34, 1.4, -17.6, 21.5, A), (DX0 - 1, DY0 - .6, DX1 + 1, DY1 + .6, "tankplatte"), (-30.5, -25, -21.5, -22.2, A), (21.5, -25, 30.5, -22.2, A), (SX0, SY0, SX1, SY1, None), (WX0, WY0, WX1, WY1, None), (-34, 21.5, 34, 25, R), (-17.6, 14.4, 6.8, 21.5, R)])
    rand(H, 36, 25, [(-30.5, -21.5), (21.5, 30.5)]), H.wand(-36, -25, -.5, 36, 25, 0)
    m = H.z("bau_mark")
    pf = [(-.10, .9), (.10, .9), (.10, -.3), (.38, -.3), (0, -1.2), (-.38, -.3), (-.10, -.3)]
    for x, y, a in ((-26, -19.8, math.pi), (26, -19.8, 0), (-20.4, -13.4, HALF), (-20.4, -7.0, HALF), (12.6, -13.4, HALF), (12.6, -7.0, HALF), (15.7, -5.4, math.pi)):
        m.add(Netz().flat([(u * 1.3, v_ * 1.3, .013) for u, v_ in pf], "farbe_weiss", n=(0, 0, 1)), at(x, y, 0, a))
    for a in ((DX0 - 1, DY0 - .6, DX1 + 1, DY0 - .4), (DX0 - 1, DY1 + .4, DX1 + 1, DY1 + .6)):
        m.flat([(x, y, .008) for x, y in rechteck(*a)], "rinne", n=(0, 0, 1))
    # Autos an den Säulen und auf dem Hof
    for a in ((-11.4, -15.45, 270, "zivil_silber"), (1.4, -11.3, 90, "zivil_blau"), (1.2, -4.95, 270, "transporter_weiss"), (-11.6, -9.05, 270, "zivil_schwarz"), (28.6, -8.0, 0, "zivil_grau")):
        fahrzeug(H, a[3], a[0], a[1], a[2])
    # Kundenplätze am Shop, Luft und Wasser, Staubsauger, Lader
    for i, (y, l) in enumerate(((6.0, ()), (13.0, (-1,)))):
        for k in (0, 1):
            ladeplatz(H, -31.0, y + 3.2 - k * 3.2, 3.2, 5.2, -HALF)
        lader(H, at(-32.2, y + 1.6, 0, HALF), l, i, {-1: (-.70, -2.5, .78)})
        anfahrschutz(H, -31.3, y + 1.6, HALF, 1.5)
    fahrzeug(H, "zivil_weiss", -28.3, 13.0, 90)
    # Parkstreifen im Westen, Fahnen und Beete an der Straße
    stellplaetze(H, -34, -.6, 5, 2.7, 5.0, -HALF)
    for k, c, g in ((0, "zivil_silber", 90), (1, "transporter_weiss", 90), (3, "zivil_blau", 270), (4, "zivil_grau", 90)):
        fahrzeug(H, c, -31.4, -.6 - (k + .5) * 2.7, g)
    for i, x in enumerate((-14.6, -13.4)):
        fahne(H, x, -23.6, i)
    beet_modern(H, 21.8, 1.6, 23.2, 19.6, .40, ("lorbeer", "buchskugel", "hasel"), .7, 1.3, 9)
    luftstation(H, at(31.6, -3.2, 0, -HALF))
    for y in (4.0, 9.6, 15.2):
        staubsauger(H, at(33.0, y, 0, -HALF))
        for e in (-1.6, 1.6):
            m.flat([(x, y_, .013) for x, y_ in rechteck(26.6, y + e - .06, 32.2, y + e + .06)], "farbe_weiss", n=(0, 0, 1))
    fahrzeug(H, "zivil_schwarz", 29.2, 4.0, 90)
    # Preismast
    q = Netz().rbox((0, 0, .15), (2.9, .9, .3), "sichtbeton_hell", .02, 1)
    for x in (-1.12, 1.12):
        q.rbox((x, 0, 3.7), (.16, .34, 7.0), "alu_anthrazit", .02, 2)
    for r_ in (0, math.pi):
        t = Netz().rbox((0, -.09, 6.35), (2.44, .16, 2.44), K, .05, 3).rbox((0, -.09, 3.25), (2.44, .14, 3.62), P, .03, 2)
        aufdruck(t, "korall_logo", -1.12, 5.23, 1.12, 7.47, -.172, "schild_licht"), aufdruck(t, "preismast", -1.10, 1.53, 1.10, 4.97, -.162, "schild_licht")
        q.add(t, at(0, 0, 0, r_))
    H.z("bau_mast").add(q, at(-18.4, -23.2, 0)), H.wand(-19.9, -23.7, 0, -16.9, -22.7, 7.6)
    # Gasflaschen, Holz und Kohle vor dem Shop, Aufsteller, Blumen
    gaskaefig(H, at(4.4, SY0 - .02, 0)), H.viel("holzstapel", holzstapel, at(3.0 - .1, SY0 - .45, 0))
    aufsteller(H, -11.6, .7, "p_kaffee", .12), aufsteller(H, 11.4, .2, "p_waesche", -.2)
    for x in (-15.2, -4.9):
        kuebel_gross(H, x, SY0 - .7, .8)
    for i, x in enumerate((-16.6, -12.2, -4.0, .6)):
        polleraussen(H, x, 1.7)
    metall = [("tonne_blau", -13.2), ("tonne_schwarz", -11.6), ("tonne_gruen", -10.0)]
    for f, x in metall:
        H.viel("muellcontainer_" + f, lambda f=f: container(f), at(x, SY1 + .95, 0, math.pi)), H.wand(x - .7, SY1 + .4, 0, x + .7, SY1 + 1.5, 1.3)
    # Tankdeckel im Boden, Entlüftung
    for x in (12.0, 14.2, 16.4):
        H.viel("tankdeckel", lambda: Netz().revolve([(.0005, .012), (.36, .012), (.40, .006), (.42, 0)][::-1], "gusseisen", 28, "z").revolve([(.0005, .016), (.12, .016), (.13, .012)][::-1], "warn_blau", 20, "z"), at(x, -20.0, 0))
    q = Netz()
    for k in range(4):
        q.tube([(k * .22, 0, 0), (k * .22, 0, 4.6), (k * .22, -.08, 4.75), (k * .22, -.20, 4.72)], .035, "alu_hell", 10)
    q.rbox((.33, 0, 1.2), (.9, .05, .05), "alu_hell", .006, 1).rbox((.33, 0, 3.4), (.9, .05, .05), "alu_hell", .006, 1)
    H.z("bau_mast").add(q, at(8.6, 15.0, 0)), H.wand(8.5, 14.9, 0, 9.4, 15.1, 4.6)
    # Grün
    for p, q_ in (((-17.6, 14.4), (6.8, 14.4)), ((-17.6, 14.4), (-17.6, 21.5)), ((-34, 21.5), (-17.6, 21.5)), ((6.8, 14.4), (6.8, 21.5)), ((6.8, 21.5), (34, 21.5))):
        bordstein(H, p, q_)
    for i, (x, y) in enumerate(((-31, 23.3), (-22, 23.4), (-14.5, 19), (-6, 18.6), (2.6, 19), (12, 23.4), (24, 23.3), (32.5, 23.2))):
        pflanze(H, ("ahorn_strasse_b", "linde_strasse_a", "ahorn_strasse_a")[i % 3], x, y, 0, .8 + .06 * (i % 3))
    for i, (x, y) in enumerate(((-26.5, 23.2), (-17.4, 23), (-10.4, 17), (-2, 17), (5, 17), (7.6, 23.2), (18, 23.2), (28.4, 23.2), (-11, 21), (-3, 21.4))):
        pflanze(H, ("hasel", "hartriegel", "lorbeer")[i % 3], x, y, 0, .85)
    beet_modern(H, -11.6, -24.2, 18.0, -22.6, .40, ("buchskugel", "lorbeer", "buchskugel"), .7, 1.3, 7)
    for a, e in (((-34.6, 24.4), (34.6, 24.4)), ((34.6, -5), (34.6, 24.4)), ((-34.6, 24.4), (-34.6, 1))):
        pfostenzaun(H, a, e)
    for x, y, a in ((-33.4, -14, HALF), (33.4, -14, -HALF), (-19.5, 21.8, 0), (21.6, 21.0, 0), (33.6, 12.4, -HALF)):
        mastleuchte(H, x, y, a, 6.5)


def fahne(H, x, y, i):
    """Hohe Werbefahne in Koralle oder Petrol."""
    b = H.z("bau_mast")
    b.tube([(x, y, 0), (x, y, 6.6)], .04, "alu_hell", 12), b.tube([(x, y, 6.5), (x + .95, y, 6.5)], .018, "alu_hell", 8), H.wand(x - .05, y - .05, 0, x + .05, y + .05, 6)
    G = np.array([[(x + .06 + u * .85, y + .10 * math.sin(u * 3 + v * 5 + i) * u, 6.45 - v * 3.4) for u in np.linspace(0, 1, 8)] for v in np.linspace(0, 1, 16)])
    m = ("stoff_koralle", "stoff_petrol")[i % 2]
    b.grid(G, m), b.grid(G + np.array([0, .003, 0]), m, flip=True)


def luftstation(H, T):
    q = Netz().rbox((0, 0, .08), (1.5, .8, .16), "sichtbeton_hell", .015, 1).rbox((-.25, 0, .86), (.62, .42, 1.42), P, .04, 3).rbox((-.25, 0, 1.60), (.66, .46, .08), K, .02, 2)
    aufdruck(q, "luft", -.25 - .22, .86, -.25 + .22, 1.476, -.2115, "schild_licht")
    q.revolve([(.10, -.06), (.17, -.06), (.17, .06), (.10, .06), (.10, -.06)], "geraet_grau", 24, "y", (.42, 0, 1.1)).rbox((.42, 0, .55), (.08, .08, 1.0), "stahl_gebuerstet", .01, 1)
    for k in range(4):
        q.tube([(.42 + .145 * math.cos(t), -.045 + k * .03, 1.1 + .145 * math.sin(t)) for t in np.linspace(0, TAU, 21)], .014, "schlauch_gelb", 7, False)
    kabelbogen(q, [(.42 + .145, 0, 1.1), (.62, -.10, .70), (.60, -.18, .30), (.44, -.24, .24), (.32, -.23, .60), (.22, -.23, .84)], .012, "schlauch_gelb", 10)
    H.z("hof").add(q, T), wand_T(H, T, -.7, -.4, 0, .7, .4, 1.6)


def staubsauger(H, T):
    def netz():
        q = Netz().rbox((0, 0, .08), (1.1, .9, .16), "sichtbeton_hell", .015, 1).revolve([(.0005, .16), (.26, .16), (.27, .18), (.27, 1.15), (.24, 1.22), (.12, 1.30), (.0005, 1.31)], K, 28, "z").revolve([(.272, .62), (.276, .64), (.276, .92), (.272, .94)], "blech_weiss", 28, "z")
        q.tube([(0, 0, 1.28), (0, 0, 2.35), (0, -.12, 2.5), (0, -.55, 2.52)], .045, "stahl_gebuerstet", 12)
        kabelbogen(q, [(0, -.55, 2.52), (.05, -.80, 2.2), (.28, -.86, 1.1), (.34, -.62, .45), (.40, -.36, .62), (.36, -.24, .95)], .034, "schlauch_grau", 14)
        q.rbox((.36, -.22, 1.02), (.06, .22, .035), "geraet_schwarz", .012, 2).rbox((0, -.262, 1.02), (.22, .06, .26), "geraet_schwarz", .012, 2).rbox((0, -.296, 1.06), (.12, .006, .07), "leucht_blau", .002, 1).rbox((-.42, .1, .9), (.05, .05, 1.5), "stahl_gebuerstet", .008, 1)
        return q
    H.viel("staubsauger", netz, T), wand_T(H, T, -.5, -.4, 0, .5, .4, 1.4)


def gasflasche(farbe):
    return Netz().revolve([(.0005, 0), (.13, 0), (.15, .02), (.15, .40), (.13, .49), (.06, .53), (.03, .54), (.03, .58), (.0005, .58)], farbe, 20, "z").revolve([(.095, .50), (.10, .50), (.10, .64), (.095, .64), (.095, .50)], farbe, 16, "z", (0, 0, 0), .5, TAU - .5)


def gaskaefig(H, T):
    q = Netz()
    w, d, h = 1.9, .66, 1.75
    for x in (-w / 2, 0, w / 2):
        for y in (-d, -.03):
            q.rbox((x, y, h / 2), (.04, .04, h), "gestell_grau", .004, 1)
    for z in (.10, .92, h):
        q.rbox((0, -d / 2, z), (w, d, .025), "gestell_grau", .004, 1)
    for k in range(38):
        q.tube([(-w / 2 + k * w / 37, -d - .005, .1), (-w / 2 + k * w / 37, -d - .005, h)], .003, "gestell_grau", 4, False)
    q.rbox((0, -d - .02, 1.40), (.7, .012, .26), "warngelb", .002, 1), text(q, "FLÜSSIGGAS", FETT, .10, "schrift_dunkel", at(0, -d - .0265, 1.365), .002)
    H.z("hof").add(q, T), wand_T(H, T, -w / 2, -d, 0, w / 2, 0, h)
    for z in (.115, .935):
        for i in range(5):
            for j in range(2):
                if (i * 3 + j + int(z * 10)) % 7:
                    H.viel("gasflasche_" + ("lack_korall", "kiste_blau")[(i + int(z)) % 2], lambda f=("lack_korall", "kiste_blau")[(i + int(z)) % 2]: gasflasche(f), T @ at(-.76 + i * .38, -.18 - j * .31, z, i * 1.3))


def holzstapel():
    q = Netz().rbox((0, .1, .5), (1.0, .06, 1.0), "lamelle_holz", .01, 1).rbox((-.5, -.10, .5), (.05, .42, 1.0), "lamelle_holz", .01, 1).rbox((.5, -.10, .5), (.05, .42, 1.0), "lamelle_holz", .01, 1).rbox((0, -.10, .05), (1.0, .42, .06), "lamelle_holz", .01, 1)
    r = random.Random(1)
    for j in range(9):
        for i in range(9):
            s = r.uniform(.042, .054)
            x, z = -.43 + i * .106 + (j % 2) * .03, .13 + j * .095
            if x > .44:
                continue
            q.add(Netz().revolve([(.0005, -.16), (s, -.16)], "holz_schnitt", 9, "y").revolve([(s, -.16), (s, .16)], "holz_rinde", 9, "y"), at(x, -.12 + r.uniform(-.015, .015), z, 0, 0, r.uniform(0, 6)))
    return q


# ---- Leben ----------------------------------------------------------------------------------------------------------------------------------------
def lebendig(H):
    person(H, "f_rock", "zuhoeren", -13.4, 12.25, 180, ton=2), person(H, "m_hemd", "umschauen", -11.5, 12.25, 180, ton=1)
    for a in ((-13.4, 10.5, "m_sakko", "reden", 0, 1), (-13.2, 9.3, "f_sport", "handy", 0, 0), (-11.4, 10.45, "m_shirt", "stehen", 0, 1), (-7.0, 7.6, "f_jeans", "umschauen", 90, 1), (-3.2, 8.6, "m_pulli", "umschauen", 270, 0), (-.4, 11.4, "m_blau", "stehen", 0, 1), (-3.0, 5.2, "f_alt", "umschauen", 180, 0)):
        person(H, a[2], a[3], a[0], a[1], a[4], ton=a[5])
    # an den Säulen und auf dem Hof
    for a in ((-11.5, -14.3, "m_anzug", "umschauen", 200, 2), (.9, -12.55, "f_kleid", "handy", 160, 1), (-12.6, -7.95, "m_pulli", "stehen", 10, 2), (1.4, -6.05, "m_blau", "umschauen", 200, 0), (30.6, 6.0, "f_sport", "umschauen", 250, 1), (-29.9, 10.7, "f_kostuem", "handy", 120, 0), (30.4, -4.6, "m_shirt", "stehen", 60, 1), (-6.0, .6, "m_sakko", "reden", 80, 0), (-5.0, .7, "f_jeans", "zuhoeren", 260, 2)):
        person(H, a[2], a[3], a[0], a[1], a[4], ton=a[5])
    geher(H, "m_shirt", [[-8.6, 2.4], [-8.6, -1.6], [-7.6, -5.1]], 0), geher(H, "f_rock", [[-34, -24.6], [34, -24.6]], 3)


if __name__ == "__main__":
    H = Bau("tankstelle")
    dach(H), shop(H), waschstrasse(H), hof(H), lebendig(H)
    H.fertig(sys.argv[1], "tankstelle")
