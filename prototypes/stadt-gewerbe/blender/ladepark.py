"""STROMTAL Ladepark. Grundstück 72 x 50 m, Ursprung in der Mitte, Straße bei y = -25. Aufruf: python ladepark.py <ausgabeordner>

Zehn Schnelllader unter einem Flügeldach aus Holz und Solarmodulen, vier Normalladepunkte, Radstation, verglaste Lounge mit Kaffee und
Sofas, Batteriespeicher und Trafo, kleiner Park mit Bänken.
"""
from lader import *  # noqa: F401,F403

DX0, DX1 = -27.0, 12.0                                           # Dach entlang der Straße
TY, ZM, ZR = 7.4, 3.75, 5.15                                     # halbe Tiefe, Höhe in der Mitte und am Rand
LX0, LX1, LY0, LY1, LH = 20.0, 31.6, -4.6, 3.4, 3.3              # Lounge
ACHSEN = [-22.5, -16.5, -10.5, -4.5, 1.5, 7.5]                   # Stützen
LADER = [-21.0, -15.0, -9.0, -3.0, 3.0]
W = .3


def dachhoehe(y):
    return ZM + (ZR - ZM) * (abs(y) / TY) ** 1.25


# ---- Flügeldach -----------------------------------------------------------------------------------------------------------------------
def fluegeldach(H):
    b = H.z("bau_fluegeldach")
    ys = np.linspace(0, TY, 9)
    for e in (-1, 1):
        def flaeche_(dz):
            return [[(x, e * y, dachhoehe(y) + dz) for y in ys] for x in (DX0, DX1)]
        b.grid(flaeche_(.34), "gestell_schwarz", flip=e < 0), b.grid(flaeche_(.22), "gestell_schwarz", flip=e > 0)
        n = round((DX1 - DX0) / .30)
        for k in range(n):                                       # Holzleisten der Untersicht
            H.viel(f"bau_dachleiste_{e}", lambda e=e: leiste(ys, e), at(DX0 + (k + .5) * (DX1 - DX0) / n, 0, 0))
        b.rbox(((DX0 + DX1) / 2, e * (TY + .02), ZR + .26), (DX1 - DX0 + .10, .12, .34), "strom_weiss", .02, 2), b.rbox(((DX0 + DX1) / 2, e * (TY + .088), ZR + .16), (DX1 - DX0 + .06, .012, .035), "leucht_strom", .004, 1)
        for x in (DX0, DX1):
            for y0, y1 in zip(ys, ys[1:]):
                m = (y0 + y1) / 2
                b.add(Netz().rbox((0, 0, 0), (.12, y1 - y0 + .02, .34), "strom_weiss", .01, 1), at(x, e * m, dachhoehe(m) + .27, 0, e * math.atan2(dachhoehe(y1) - dachhoehe(y0), y1 - y0)))
        # Solarmodule
        for i in range(int((DX1 - DX0 - .4) / 1.80)):
            for y0, y1 in ((.35, 1.95), (2.0, 3.6), (3.65, 5.25), (5.3, 6.9)):
                m = (y0 + y1) / 2
                H.viel("bau_solar_gross", lambda: Netz().rbox((0, 0, .02), (1.76, 1.58, .04), "alu_hell", .004, 1).rbox((0, 0, .041), (1.70, 1.52, .003), "solarzelle", .001, 1), at(DX0 + 1.1 + i * 1.80, e * m, dachhoehe(m) + .40, 0, e * math.atan2(dachhoehe(y1) - dachhoehe(y0), y1 - y0)))
    b.rbox(((DX0 + DX1) / 2, 0, ZM + .10), (DX1 - DX0, .34, .26), "alu_anthrazit", .02, 1)
    H.wand(DX0, -TY, ZR - .2, DX1, TY, ZR + .4)
    for x in ACHSEN:
        H.viel("bau_astsaeule", astsaeule, at(x, 0, 0)), H.wand(x - .2, -.25, 0, x + .2, .25, ZM)
    for y in (-4.6, -1.9, 1.9, 4.6):                             # Lichtlinien
        b.rbox(((DX0 + DX1) / 2, y, dachhoehe(y) + .115), (DX1 - DX0 - 1.0, .07, .05), "alu_hell", .008, 1).rbox(((DX0 + DX1) / 2, y, dachhoehe(y) + .085), (DX1 - DX0 - 1.1, .05, .012), "led_feld", .003, 1)
    for x in (*LADER, 9.0):
        for y in (-3.4, 3.4):
            H.lampe(x, y, dachhoehe(y) - .05, 2.0, 7.5, art="aussen")
    q = H.z("bau_schrift")
    for r_, y in ((0, -TY - .10), (math.pi, TY + .10)):
        text(q, "STROMTAL", FETT, .30, "strom_dunkel", at(-7.5, y, ZR + .165, r_), .012, space=.08)
    for x, r_ in ((DX0 - .07, -HALF), (DX1 + .07, HALF)):
        blitz(q, at(x, 0, ZM + 1.6, r_), 1.5), b.rbox((x, 0, ZM + 1.05), (.06, .10, 1.6), "alu_anthrazit", .01, 1)


def leiste(ys, e):
    q = Netz()
    for y0, y1 in zip(ys, ys[1:]):
        m = (y0 + y1) / 2
        q.add(Netz().rbox((0, 0, 0), (.20, (y1 - y0) * 1.01, .05), "leimholz", .006, 1), at(0, e * m, dachhoehe(m) + .18, 0, e * math.atan2(dachhoehe(y1) - dachhoehe(y0), y1 - y0)))
    return q


def astsaeule():
    """Stütze, die sich in vier Äste aus Leimholz teilt."""
    q = Netz().rbox((0, 0, .18), (.62, .62, .40), "sichtbeton_hell", .03, 2).rbox((0, 0, .40), (.42, .42, .04), "stahl_gebuerstet", .008, 1)
    for ex in (-1, 1):
        for ey in (-1, 1):
            P = [(ex * .08, ey * .08, .40), (ex * .09, ey * .10, 1.7), (ex * .30, ey * .55, 2.75), (ex * 1.15, ey * 2.3, 3.75), (ex * 1.9, ey * 4.1, dachhoehe(4.1) + .20)]
            q.tube(kurve(P), .085, "leimholz", 10)
    for z in (.95, 1.65):
        q.rbox((0, 0, z), (.37, .41, .06), "stahl_gebuerstet", .01, 1)
    return q


def kurve(P, n=8):
    """Glatte Linie durch die Punkte P."""
    P = [np.array(p, float) for p in P]
    P = [2 * P[0] - P[1], *P, 2 * P[-1] - P[-2]]
    return [tuple(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3)) for a, b, c, d in zip(P, P[1:], P[2:], P[3:]) for t in np.linspace(0, 1, n, endpoint=False)] + [tuple(P[-2])]


def blitz(b, T, s):
    P = [(.10, .62), (-.26, -.08), (-.03, -.08), (-.12, -.62), (.26, .14), (.03, .14)]
    extrude(b, [(x * s, z * s) for x, z in P], -.04, .04, "leucht_strom", T, .012)


# ---- Ladeplätze -----------------------------------------------------------------------------------------------------------------------------
def ladeplaetze(H):
    autos = {(0, -1, 0): "zivil_weiss", (1, 1, 0): "zivil_blau", (2, -1, 0): "zivil_schwarz", (3, 1, 0): "zivil_silber", (0, 1, 1): "zivil_grau", (2, 1, 1): "zivil_weiss", (3, -1, 1): "transporter_weiss", (4, -1, 1): "zivil_blau"}
    for i, x in enumerate(LADER):
        for r_, k in ((0, 0), (math.pi, 1)):
            T = at(x, 0, 0, r_) @ at(0, -.40, 0)
            da = [e for e in (-1, 1) if (i, e, k) in autos]
            laedt = [e for e in da if autos[(i, e, k)] != "transporter_weiss"]
            lader(H, T, laedt, i, {e: (e * .60, -2.35, .78) for e in laedt})
            for e in (-1, 1):
                p = T @ np.array([e * 1.5 - 1.5, -6.6, 0, 1])
                ladeplatz(H, p[0], p[1], 3.0, 5.4, r_)
                anfahrschutz(H, *(T @ np.array([e * 1.5, -.62, 0, 1]))[:2], 0, 1.5)
                if (i, e, k) in autos:
                    c = T @ np.array([e * 1.5, -3.45 if autos[(i, e, k)] != "transporter_weiss" else -4.1, 0, 1])
                    fahrzeug(H, autos[(i, e, k)], c[0], c[1], 180 + math.degrees(r_))
        tafel(H, at(x, -.10, 2.75), "lade_platz", .5, None, "strom_dunkel", .03), tafel(H, at(x, .10, 2.75, math.pi), "lade_platz", .5, None, "strom_dunkel", .03)
        H.z("ladekabel").tube([(x - .2, 0, 2.2), (x - .2, 0, 2.5)], .015, "alu_anthrazit", 6).tube([(x + .2, 0, 2.2), (x + .2, 0, 2.5)], .015, "alu_anthrazit", 6)
    # Normallader an der Westseite
    for i, y in enumerate((9.8, 15.6)):
        T = at(-33.0, y, 0, HALF)
        H.viel("normallader", normallader, T), H.wand(-33.2, y - .2, 0, -32.8, y + .2, 1.6)
        for k in (0, 1):
            ladeplatz(H, -32.2, y + 2.8 - k * 2.8, 2.8, 5.0, -HALF)
    fahrzeug(H, "zivil_silber", -29.6, 8.4, 90), fahrzeug(H, "zivil_schwarz", -29.6, 17.0, 270)
    # Radstation
    fahrradbuegel(H, -12.2, 12.6, 6)
    for i, (x, f, k) in enumerate(((-12.0, "rad_gruen", 1), (-11.1, "rad_weiss", 0), (-9.4, "rad_rot", 1), (-8.6, "rad_blau", 0))):
        fahrrad(H, x, 12.6, math.pi * (i % 2), f, bool(k))
    q = Netz()
    for x in (-13.0, -7.0):
        for y in (11.4, 14.2):
            q.rbox((x, y, 1.25), (.10, .10, 2.5), "alu_anthrazit", .01, 1), H.wand(x - .05, y - .05, 0, x + .05, y + .05, 2.5)
    q.add(Netz().rbox((0, 0, 0), (6.6, 3.6, .10), "strom_weiss", .02, 1).rbox((0, 0, -.07), (6.4, 3.4, .04), "lamelle_holz", .006, 1), at(-10.0, 12.8, 2.58, 0, .05))
    q.rbox((-10.0, 14.18, 1.25), (5.8, .03, 1.7), "glas_klar", .004, 1)
    H.z("bau_radstation").add(q), H.lampe(-10, 12.8, 2.45, 1.2, 5.0, art="aussen")
    for x in (-12.6, -10.0, -7.4):
        H.z("bau_radstation").rbox((x, 14.05, 1.15), (.30, .14, .50), "strom_dunkel", .02, 2).rbox((x, 13.975, 1.25), (.18, .01, .10), "leucht_strom", .003, 1)


def normallader():
    q = Netz().rbox((0, 0, .05), (.42, .36, .10), "sichtbeton_hell", .01, 1).rbox((0, 0, .80), (.26, .18, 1.45), "strom_weiss", .04, 3).rbox((0, -.088, 1.02), (.20, .02, .90), "geraet_schwarz", .008, 1).rbox((0, 0, 1.56), (.28, .20, .06), "strom_dunkel", .02, 2).rbox((0, -.10, 1.40), (.18, .008, .02), "leucht_strom", .003, 1)
    aufdruck(q, "lade_frei", -.075, 1.12, .075, 1.331, -.1005, "schild_licht")
    for e in (-1, 1):
        q.rbox((e * .135, 0, .95), (.05, .09, .12), "geraet_schwarz", .012, 2)
        kabelbogen(q, [(e * .14, -.03, .90), (e * .26, -.08, .60), (e * .25, -.10, .30), (e * .18, -.12, .45), (e * .16, -.08, .78)], .012, "gummi", 10)
    return q


# ---- Lounge ------------------------------------------------------------------------------------------------------------------------------------
def lounge(H):
    b = H.z("bau_fassade")
    mx, my, w, d = (LX0 + LX1) / 2, (LY0 + LY1) / 2, LX1 - LX0, LY1 - LY0
    glasfront(H, at(mx, LY0, 0), w, LH, 8, (2.5,), tuer=(-w / 8 * 2, w / 8 * 2, 2.5)), automatiktuer(H, 0, at(mx - w / 4, LY0, 0), w / 4 - .06, 2.5)
    glasfront(H, at(LX0, my, 0, -HALF), d, LH, 5, (2.5,)), glasfront(H, at(LX1, my, 0, HALF), d, LH, 5, (2.5,))
    mauer(H, "bau_wand", (LX1, LY1), (LX0, LY1), 0, LH + .1, W, "strom_paneel", "wand_lounge")
    b.rbox((mx, my - .5, LH + .28), (w + 1.6, d + 2.4, .36), "strom_weiss", .03, 2), b.rbox((mx, LY0 - 1.71, LH + .16), (w + 1.5, .012, .035), "leucht_strom", .004, 1), H.wand(LX0 - .8, LY0 - 1.7, LH + .1, LX1 + .8, LY1 + .7, LH + .5)
    lamellendecke(H.z("bau_untersicht"), LX0 - .7, LY0 - 1.6, LX1 + .7, LY1 - .05, LH + .10, .14, "lamelle_holz")
    H.z("bau_dach").rbox((mx, my - .5, LH + .49), (w + 1.2, d + 2.0, .06), "gruendach", .01, 1)
    leuchtbuchstaben(H, "LOUNGE", at(mx + 2.6, LY0 - 1.60, LH + .50), .55, "schrift_licht", .08, FETT, .06), blitz(H.z("bau_schrift"), at(mx - .1, LY0 - 1.62, LH + .82), .62)
    zimmerflaeche(H, LX0 + .05, LY0 + .05, LX1 - .05, LY1 - W, LH + .06, "parkett_fisch", None, e=1.3, sockel=None)
    H.extra.setdefault("raeume", []).append([LX0 + .05, LY0 + .05, .02, LX1 - .05, LY1 - W, LH + .04, .5])
    H.z("markt_boden").rbox((mx - w / 4, LY0 + .9, .006), (2.4, 1.3, .012), "fussmatte", .004, 1)
    teppich(H, 26.0, -2.6, 30.8, 1.6, "teppich_petrol")
    for x, y, r_, m in ((27.0, -1.9, math.pi, 0), (29.6, -1.9, math.pi, 1), (30.3, .2, -HALF, 0), (27.0, 1.0, 0, 1), (29.4, 1.1, 0, 0)):
        H.viel(f"sessel_lounge_{m}", lambda m=m: sessel(("polster_orange", "polster_petrol")[m]), at(x, y, 0, r_)), H.wand(x - .4, y - .4, 0, x + .4, y + .4, .8)
    H.ding("modern_coffee_table_01", 28.4, -.4, 0, 0), H.ding("anthurium_botany_01", 28.4, -.4, .42, 30, solid=False), zeitschriften(H, at(28.0, -.4, .42, .3), 3, 4)
    for x, y in ((21.6, -2.6), (21.6, -.4)):
        H.viel("bistrotisch", bistrotisch, at(x, y, 0)), H.wand(x - .35, y - .35, 0, x + .35, y + .35, .76), becher(H, at(x + .1, y, .755), "becher_weiss")
        for a in (0, 1):
            schalenstuhl(H, at(x, y, 0, a * math.pi + .2) @ at(0, .70, 0), ("sitz_tuerkis", "sitz_senf")[a])
    # Theke mit Kaffee, Automat, Bildschirm, Preistafel, Pflanzen
    y1 = LY1 - W
    q = Netz().rbox((0, -.28, .45), (3.4, .54, .90), "strom_dunkel", .010, 1).rbox((0, -.28, .92), (3.46, .60, .04), "eiche", .008, 1).rbox((0, -.555, .10), (3.3, .01, .03), "leucht_strom", .003, 1).rbox((0, -.13, 1.72), (3.4, .24, .04), "eiche", .006, 1)
    for k in range(5):
        q.rbox((-1.36 + k * .68, -.556, .50), (.64, .018, .74), "moebel_front", .003, 1)
    T = at(22.2, y1, 0)
    H.z("lounge").add(q, T), wand_T(H, T, -1.75, -.6, 0, 1.75, 0, .95), H.z("lounge").add(espressomaschine(), T @ at(-.6, -.30, .94))
    for k in range(6):
        becher(H, T @ at(.3 + k * .13, -.30, .94), ("becher_weiss", "becher_rot", "becher_blau")[k % 3])
    for k, m in enumerate(("scan_food_apple_01", "scan_lemon", "scan_food_apple_01", "scan_food_kiwi_01")):
        n = m[5:]
        H.viel("obst_" + n, lambda n=n: scan(n, 240), T @ at(1.28 + .08 * (k % 2), -.34 + .08 * (k // 2), .955, k))
    H.z("lounge").revolve([(.0005, 0), (.07, 0), (.16, .07), (.155, .07), (.07, .012), (.0005, .012)], "becher_weiss", 28, "z", (22.2 + 1.32, y1 - .30, .94))
    snackautomat(H, at(24.9, y1, 0), "strom_dunkel", "PAUSE"), tafel(H, at(26.6, y1, 1.75), "lade_preis", .95, None, "alu_anthrazit", .04, .02, True), monitorwand(H, at(29.2, y1, 1.75), ["mon_karte", "mon_karte"], 2, 1.0, .56)
    for x, y in ((31.0, 2.5), (20.6, 1.6), (31.0, -4.0), (25.4, -3.9)):
        kuebel_gross(H, x, y, .8)
    for x in (21.6, 24.4, 27.2, 30.0):
        pendel(H, x, -.5, 2.35, LH + .08, "strom_dunkel", .20, 1.3, 5.0)
        H.lampe(x, 1.8, LH - .05, 1.0, 5.0)
    kamera(H, at(LX0 + .2, LY1, 2.9, math.pi))


# ---- Technik und Park ---------------------------------------------------------------------------------------------------------------------------
def technik(H):
    b = H.z("bau_technik")
    for k, x in enumerate((8.0, 14.6)):                          # Batteriespeicher
        q = Netz().rbox((0, 0, .10), (6.3, 2.6, .20), "sichtbeton_hell", .02, 1).rbox((0, 0, 1.55), (6.06, 2.44, 2.6), "strom_weiss", .03, 2).rbox((0, 0, 2.90), (6.16, 2.54, .10), "strom_dunkel", .02, 1)
        for i in range(6):
            q.rbox((-2.52 + i * 1.01, -1.23, 1.5), (.96, .03, 2.3), "strom_weiss", .006, 1), q.rbox((-2.14 + i * 1.01, -1.255, 1.5), (.03, .02, .26), "gestell_schwarz", .004, 1)
            for j in range(7):
                q.rbox((-2.52 + i * 1.01, -1.25, .60 + j * .055), (.70, .012, .022), "gestell_grau", .003, 1)
        q.rbox((0, -1.262, 2.55), (5.9, .008, .05), "leucht_strom", .002, 1), aufdruck(q, "volta_logo", 1.92, 1.6, 2.62, 2.3, -1.252, "schild")
        text(q, "BATTERIESPEICHER 2 MWh", FETT, .17, "strom_dunkel", at(-1.0, -1.25, 2.24), .004)
        b.add(q, at(x, 20.2, 0)), H.wand(x - 3.1, 18.9, 0, x + 3.1, 21.5, 3)
        klimageraet(H, at(x, 20.2, 2.93), 1.8, 1.1, .8, "bau_technik")
    q = Netz().rbox((0, 0, .1), (3.0, 2.5, .2), "sichtbeton_hell", .02, 1).rbox((0, 0, 1.3), (2.8, 2.3, 2.2), "sichtbeton_hell", .03, 2).rbox((0, 0, 2.48), (3.0, 2.5, .16), "alu_anthrazit", .02, 1)
    for e in (-.62, .62):
        q.rbox((e, -1.16, 1.25), (1.16, .03, 1.95), "lack_petrol", .006, 1).rbox((e, -1.18, 1.95), (.8, .012, .3), "gestell_grau", .004, 1)
    q.rbox((-.62, -1.185, 1.35), (.24, .006, .22), "warngelb", .001, 1), text(q, "TRAFO 20 kV", FETT, .11, "schrift_weiss", at(.62, -1.178, 1.4), .003)
    b.add(q, at(1.6, 20.2, 0)), H.wand(.2, 19, 0, 3.0, 21.4, 2.5)
    for a, e in (((-.6, 17.6), (18.6, 17.6)), ((18.6, 17.6), (18.6, 22.6)), ((-.6, 22.6), (-.6, 17.6))):
        pfostenzaun(H, a, e)


def park(H):
    A, P_, R, K_ = "hof_asphalt", "platz_platten", "rasen_flaeche", "weg_kies"
    boden(H, [(-36, -25, 36, 25, P_), (-34, -13.6, 17.4, -7.0, A), (-34, 7.0, 17.4, 10.6, A), (-34, -7.0, -28.0, 21.0, A), (12.8, -13.6, 17.4, 10.6, A), (-30.5, -25, -22.5, -13.6, A), (9.0, -25, 17.0, -13.6, A), (-28.0, -7.0, 12.8, 7.0, "tankplatte"),
              (-21.4, -23.4, 8.0, -14.6, R), (-27, 15.6, -1.4, 24, R), (19.6, 8.0, 34.6, 24, R), (18.2, -23.4, 34.6, -9.6, R), (-9, -23.4, -6.6, -14.6, K_), (25.4, 8.0, 27.4, 24, K_), (-1.4, 17, 19, 23, "weg_kies"), (LX0, LY0, LX1, LY1, None)])
    rand(H, 36, 25, [(-30.5, -22.5), (9.0, 17.0)]), H.wand(-36, -25, -.5, 36, 25, 0)
    for x0, y0, x1, y1 in ((-21.4, -23.4, -9, -14.6), (-6.6, -23.4, 8.0, -14.6), (-27, 15.6, -1.4, 24), (18.2, -23.4, 34.6, -9.6), (19.6, 8.0, 25.4, 24), (27.4, 8.0, 34.6, 24)):
        for p, q in (((x0, y0), (x1, y0)), ((x1, y0), (x1, y1)), ((x1, y1), (x0, y1)), ((x0, y1), (x0, y0))):
            bordstein(H, p, q)
    m = H.z("bau_mark")
    pf = [(-.10, .9), (.10, .9), (.10, -.3), (.38, -.3), (0, -1.2), (-.38, -.3), (-.10, -.3)]
    for x, y, a in ((-28.4, -20, math.pi), (-24.6, -20, 0), (11.0, -20, math.pi), (15.0, -20, 0), (-20, -10.3, HALF), (-6, -10.3, HALF), (6, -10.3, HALF), (-20, 8.8, -HALF), (0, 8.8, -HALF), (-31, 0, 0), (15.1, 0, math.pi)):
        m.add(Netz().flat([(u * 1.2, v_ * 1.2, .013) for u, v_ in pf], "farbe_weiss", n=(0, 0, 1)), at(x, y, 0, a))
    baeume = ((-18.6, -18.6), (-12.4, -19.4), (-3.2, -18.8), (4.4, -19.2), (22.0, -20.4), (28.4, -14.2), (33.0, -19.6), (-24.0, 19.6), (-16.4, 20.6), (-6.4, 19.4), (22.4, 12.4), (22.6, 20.6), (31.6, 13.0), (31.0, 21.0))
    for i, (x, y) in enumerate(baeume):
        pflanze(H, ("linde_strasse_a", "ahorn_strasse_a", "ahorn_strasse_b")[i % 3], x, y, 0, .78 + .06 * (i % 4))
    for i, (x, y) in enumerate(((-20.4, -15.6), (-15.4, -16), (-10, -22.4), (-5.4, -22.3), (1, -16), (7, -22.3), (-26, 23), (-20, 17), (-11.6, 23), (-3, 22.8), (19.8, -11), (24.6, -22), (33.4, -11.2), (20.8, 9.2), (33.4, 9.4), (28.8, 17.0), (24.2, 16.6), (33.4, 23))):
        pflanze(H, ("hartriegel", "hasel", "lorbeer")[i % 3], x, y, 0, .8), pflanze(H, "buchskugel", x + 1.0, y + .3, 0, .8) if i % 2 else None
    for x, y, a in ((-5.6, -17.4, -HALF), (-9.9, -20.0, HALF), (24.4, 13.4, HALF), (28.4, 11.0, -HALF), (28.4, 19.8, -HALF), (22.2, -8.6, 0), (28.8, -8.6, 0)):
        sitzbank(H, at(x, y, 0, a))
    for x in (19.0, 24.6, 32.4):
        blumenkuebel(H, x, -7.6, .6)
    # Picknicktische im Park, Mülleimer
    for x, y, a in ((30.8, 16.6, 20), (22.6, 16.4, 100)):
        H.ding("wooden_picnic_table", x, y, 0, a)
    for i, f in enumerate(("tonne_blau", "tonne_gruen", "tonne_schwarz")):
        H.viel("muellcontainer_" + f, lambda f=f: container(f), at(29.0 + i * 1.5 - 2, LY1 + 1.0, 0, math.pi)), H.wand(26.3 + i * 1.5, LY1 + .5, 0, 27.7 + i * 1.5, LY1 + 1.6, 1.3)
    # Stele an der Straße
    q = Netz().rbox((0, 0, .14), (1.9, .8, .28), "sichtbeton_hell", .02, 1).rbox((0, 0, 3.0), (1.5, .30, 5.6), "strom_dunkel", .06, 4)
    for r_ in (0, math.pi):
        p = Netz()
        aufdruck(p, "volta_logo", -.62, 4.35, .62, 5.59, -.156, "schild_licht"), aufdruck(p, "lade_preis", -.66, 2.35, .66, 4.178, -.156, "schild_licht")
        p.rbox((0, -.152, 1.9), (1.2, .012, .05), "leucht_strom", .004, 1), text(p, "24 h offen", FETT, .20, "schrift_weiss", at(0, -.152, 1.45), .008)
        q.add(p, at(0, 0, 0, r_))
    H.z("bau_mast").add(q, at(-20.6, -23.9, 0, HALF)), H.wand(-20.8, -24.7, 0, -20.4, -23.1, 5.8)
    for x, y, a, n in ((-31.8, -14.6, 0, 1), (18.4, -14.6, 0, 1), (-27.4, 11.4, math.pi, 1), (13.6, 12.0, math.pi, 1), (26.4, 7.2, math.pi, 1)):
        mastleuchte(H, x, y, a, 5.5, n)
    for x in (-8.6, -7.0):
        bogenlampe(H, x, -24.3 if x < -8 else -14.0, 0, 3.6, 1, 0)
    for a, e in (((-34.8, 24.4), (34.8, 24.4)), ((34.8, 6), (34.8, 24.4)), ((-34.8, 24.4), (-34.8, 6))):
        pfostenzaun(H, a, e)


def lebendig(H):
    for a in ((-19.6, -2.0, "f_kostuem", "handy", 20, 1), (-9.05, -1.9, "m_shirt", "stehen", 0, 0), (-1.7, 2.6, "m_sakko", "umschauen", 200, 1), (-6.4, -7.9, "f_jeans", "reden", 80, 2), (-5.3, -7.8, "m_pulli", "zuhoeren", 260, 0), (7.4, -9.0, "f_sport", "handy", 190, 1), (-26.4, 8.0, "m_hemd", "umschauen", 100, 2),
              (22.2, 2.2, "f_rock", "stehen", 0, 1), (25.0, 1.9, "m_blau", "umschauen", 0, 0), (-9.0, 11.6, "f_kleid", "umschauen", 10, 1)):
        person(H, a[2], a[3], a[0], a[1], a[4], ton=a[5])
    for a in ((21.6, .30, "f_alt", 0, 2), (21.6, -3.30, "m_anzug", 180, 2), (27.0, 1.0, "f_jeans", 0, 0), (30.3, .2, "m_pulli", 270, 1), (22.2, -8.6, "m_shirt", 0, 1), (24.4, 13.4, "f_kostuem", 90, 3)):
        person(H, a[2], "sitzen", a[0], a[1], a[3], ton=a[4])
    geher(H, "m_sakko", [[18.6, -6.6], [16.0, -5.0], [10.4, -3.6]], 2), geher(H, "f_sport", [[-34, -24.2], [34, -24.2]], 0), geher(H, "f_rock", [[26.4, 23], [26.4, 8.6]], 2)


if __name__ == "__main__":
    H = Bau("ladepark")
    fluegeldach(H), ladeplaetze(H), lounge(H), technik(H), park(H), lebendig(H)
    H.fertig(sys.argv[1], "ladepark")
