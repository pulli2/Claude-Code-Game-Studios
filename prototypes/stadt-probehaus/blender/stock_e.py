"""Gemüseladen, Obergeschosse: Großfamilie mit drei Kindern und ein Rentnerpaar, das Schiffsmodelle baut."""
import kita as ki
import stock_a as A
import stock_b as B_
from stockmoebel import *  # noqa: F401,F403
from stockwerke import T, Y1

LACK = ("lack_wein", "lack_blau", "lack_schwarz", "lack_petrol")


# ---- Schiffsmodelle -------------------------------------------------------------------------------------------
def schiff(l=.62, rumpf="lack_schwarz", band="lack_creme", segel="papier_creme", masten=3, gesetzt=True):
    """Dreimaster auf Ständer: Planken, Deck, Masten, Rahen, Segel und Takelage. Ursprung unten in der Mitte, Bug bei +x."""
    b, q = MeshBuilder(), l / .62
    z0, N = .055, 22

    def spant(i):
        s = i / N                                             # 0 Heck … 1 Bug
        x = -.23 + .46 * s
        br = .046 * (1 - max(0.0, (s - .55) / .45) ** 2.3) * (.82 + .18 * min(1.0, s * 4))
        kiel = .016 * max(0.0, (s - .75) / .25) ** 2 + .010 * max(0.0, (.12 - s) / .12)
        oben = .066 + .030 * (abs(s - .45) / .55) ** 2.2
        return x + .022 * max(0.0, (s - .8) / .2) ** 1.5, max(.0015, br), z0 + kiel, z0 + oben

    def haut(u, v):
        x, br, k, o_ = spant(u * N)
        a = (v - .5) * 2
        h_ = abs(a)
        return x * q, br * (1 if a > 0 else -1) * min(1.0, h_ * 1.55) ** .55 * (1 - .10 * max(0, h_ - .7) / .3) * q, (k + (o_ - k) * h_ ** 1.5) * q
    for v0, v1, m in ((0, .16, rumpf), (.16, .23, band), (.23, .77, "eiche_dunkel"), (.77, .84, band), (.84, 1, rumpf)):
        mo.cloth(b, lambda u, v, v0=v0, v1=v1: haut(u, v0 + (v1 - v0) * v), 44, 6 if v1 - v0 < .3 else 16, m)
    deck = lambda u, v: (lambda p: (p[0] * q, (v - .5) * 1.72 * p[1] * q, (p[3] - .013) * q))(spant(u * N))
    mo.cloth(b, deck, 30, 4, "eiche")
    x, br, k, o_ = spant(0)
    b.prism([(-br * q, (k + .016) * q), (br * q, (k + .016) * q), (br * .92 * q, o_ * q), (-br * .92 * q, o_ * q)], [], x * q - .002, x * q, side(), "eiche_dunkel")
    for i in range(4):                                        # Heckfenster
        y = (-.024 + i * .016) * q
        b.box(x * q - .004, y - .005 * q, (o_ - .030) * q, x * q - .001, y + .005 * q, (o_ - .014) * q, "messing")
    for s in (-1, 1):                                         # Reling und Stückpforten
        b.tube([(lambda p: (p[0] * q, s * p[1] * .93 * q, (p[3] + .004) * q))(spant(j * N / 20)) for j in range(20)], .0016 * q, "eiche", 5)
        for j in range(7):
            p = spant(3 + j * 2.1)
            b.box((p[0] - .005) * q, min(s * p[1] * .96, s * p[1] * 1.0) * q, (p[3] - .031) * q, (p[0] + .005) * q, max(s * p[1] * .96, s * p[1] * 1.0) * q + .001, (p[3] - .022) * q, "lack_schwarz")
    bug = spant(N)
    b.tube([((bug[0] - .05) * q, 0, (bug[3] - .004) * q), ((bug[0] + .085) * q, 0, (bug[3] + .040) * q)], .0024 * q, "eiche", 7)
    M = [(-.135, .225, .75), (.0, .285, 1.0), (.130, .255, .9)] if masten == 3 else [(-.06, .23, .8), (.09, .26, .9)]
    spitzen = []
    for mx, mh, mk in M:
        zf = (z0 + .050)
        b.tube([(mx * q, 0, zf * q), (mx * q, 0, (zf + mh * .5) * q)], .0032 * q, "eiche", 8)
        b.tube([(mx * q, 0, (zf + mh * .48) * q), (mx * q, 0, (zf + mh) * q)], .0020 * q, "eiche", 7)
        b.lathe([(.001, (zf + mh * .47) * q), (.0085 * q, (zf + mh * .48) * q), (.0085 * q, (zf + mh * .49) * q), (.001, (zf + mh * .50) * q)], mx * q, 0, "eiche_dunkel", 12)
        spitzen.append((mx * q, 0, (zf + mh) * q))
        rahen = [(.17, .098), (.50, .078), (.76, .052)]
        for j, (f, br_) in enumerate(rahen):
            z, w = zf + mh * f + .030, br_ * mk
            b.tube([((mx + .004) * q, -w * q, z * q), ((mx + .004) * q, w * q, z * q)], .0016 * q, "eiche", 6)
            zu = z + mh * ((rahen[j + 1][0] if j < 2 else 1.0) - f) - .008      # Oberkante des Segels dieser Rah
            wu = (rahen[j + 1][1] if j < 2 else br_ * .62) * mk
            if gesetzt:
                def tuch(u, v, z=z, zu=zu, w=w, wu=wu, mx=mx):
                    bauch = math.sin(math.pi * u) * math.sin(math.pi * (.12 + .80 * v))
                    ww = w * .94 + (wu * .94 - w * .94) * v
                    return (mx + .006 + .022 * bauch) * q, (u - .5) * 2 * ww * q, (z + .004 + (zu - z - .004) * v + .006 * math.sin(math.pi * u) * (1 - v)) * q
                mo.cloth(b, tuch, 12, 8, segel)
        for s in (-1, 1):                                     # Wanten mit Webleinen
            top, F = ((mx) * q, s * .003 * q, (zf + mh * .47) * q), []
            for j in range(4):
                p = spant((mx - .022 + j * .009 + .23) / .46 * N)
                fuss = (p[0] * q, s * p[1] * .98 * q, p[3] * q)
                F.append(fuss)
                b.tube([fuss, top], .0005 * q, "lack_schwarz", 4)
            for g in range(1, 8):
                k = g / 9
                a, c = (tuple(f_[i] + (top[i] - f_[i]) * k for i in range(3)) for f_ in (F[0], F[-1]))
                b.tube([a, c], .0003 * q, "lack_schwarz", 3)
    vorn = ((bug[0] + .083) * q, 0, (bug[3] + .039) * q)
    for a, c in zip([vorn] + spitzen[::-1], spitzen[::-1]):   # Stage
        b.tube([a, c], .0005 * q, "lack_schwarz", 4)
    if gesetzt:                                               # Klüver
        for d in (0, .034):
            s = spitzen[-1]
            P1, P2, P3 = ((vorn[0] - d * q), 0, vorn[2] - .006 * q), (s[0] + .012 * q + d * .2, 0, s[2] - (.05 + d) * q), (s[0] + .040 * q, 0, vorn[2] + .004 * q)
            mo.cloth(b, lambda u, v: tuple((P1[i] * (1 - u) + P3[i] * u) * (1 - v) + P2[i] * v + (.010 * q * math.sin(math.pi * u) * (1 - v) if i == 1 else 0) for i in range(3)), 8, 8, segel)
    s = spitzen[len(spitzen) // 2]
    mo.cloth(b, lambda u, v: (s[0] - .034 * q * u, .003 * math.sin(u * 7), s[2] - (.002 + .016 * v) * q), 8, 3, "lack_rot")
    b.box(-.15 * q, -.040 * q, 0, .15 * q, .040 * q, .012, "eiche_dunkel")                   # Ständer
    for x in (-.095, .095):
        p = spant((x + .23) / .46 * N)
        b.prism([(-.030 * q, .012), (.030 * q, .012), (.040 * q, (p[2] + .026) * q), (.030 * q, (p[2] + .028) * q), (0, (p[2] + .003) * q), (-.030 * q, (p[2] + .028) * q), (-.040 * q, (p[2] + .026) * q)],
                [], (x - .004) * q, (x + .004) * q, side(), "eiche_dunkel")
    b.box(-.032, -.040 * q - .0012, .003, .032, -.040 * q, .010, "messing")
    return b


def modell(o, x, y, z, rot=0.0, l=.62, i=0, gesetzt=True, masse=1.2):
    """Schiffsmodell zum Hochheben."""
    lose(o, piece(f"schiff_{l}_{i}_{gesetzt}", lambda: schiff(l, LACK[i % 4], ("lack_creme", "lack_ocker", "lack_weiss")[i % 3], ("papier_creme", "stoff_weiss", "k_creme")[i % 3], 3 if l > .4 else 2, gesetzt), 0), x, y, z + .001, rot, masse)


def helling(o, x, y, z):
    """Rumpf im Bau: Kiel mit nackten Spanten und den ersten Planken auf einer Bauhelling."""
    def f():
        b = MeshBuilder()
        b.box(-.30, -.06, 0, .30, .06, .016, "kiefer")
        for i in range(13):
            s = i / 12
            px, br = -.25 + .5 * s, .055 * (1 - max(0.0, (s - .55) / .45) ** 2.2) * (.8 + .2 * min(1, s * 4))
            hoch = .075 + .03 * (abs(s - .45) / .55) ** 2
            aus, inn = [], []
            for j in range(13):
                a = math.pi * (j / 12) + math.pi
                for lst, k in ((aus, 1.0), (inn, .82)):
                    lst.append((max(.004, br) * k * math.cos(a) * 1.0, .026 + hoch + hoch * k * .92 * math.sin(a) * abs(math.sin(a)) ** .2))
            b.prism(aus + inn[::-1], [], px - .002, px + .002, side(), "eiche")
        b.box(-.27, -.003, .016, .27, .003, .036, "eiche")
        for sgn in (-1, 1):
            for r_ in range(3):
                pts = []
                for i in range(13):
                    s = i / 12
                    br = .057 * (1 - max(0.0, (s - .55) / .45) ** 2.2) * (.8 + .2 * min(1, s * 4))
                    hoch = .075 + .03 * (abs(s - .45) / .55) ** 2
                    pts.append((-.25 + .5 * s, sgn * (max(.004, br) - .001), .026 + hoch - .010 * r_ - .004))
                b.tube(pts, .0038, "kiefer", 4)
        for px in (-.2, .2):
            b.box(px - .006, -.055, .016, px + .006, -.045, .06, "messing")
            b.box(px - .006, .045, .016, px + .006, .055, .06, "messing")
        return b
    o.fix(piece("helling", f, 0), x, y, z, solid=False)


def buddelschiff(o, x, y, z, i=0):
    """Schiff in der Flasche auf Holzfuß."""
    def f():
        b = MeshBuilder()
        q = MeshBuilder()
        q.lathe([(.001, -.105), (.036, -.104), (.043, -.096), (.044, .045), (.030, .078), (.014, .094), (.013, .135), (.016, .138), (.016, .146), (.011, .147)], 0, 0, "glas", 28)
        q.lathe([(.0105, .128), (.0125, .158), (.001, .159)], 0, 0, "kork", 14)
        b.add(q, Matrix.Translation((0, 0, .066)) @ Matrix.Rotation(HALF, 4, "Y"))
        b.add(schiff(.20, LACK[i % 4], "lack_creme", "stoff_weiss", 2), Matrix.Translation((-.02, 0, .0225)) @ Matrix.Diagonal((.72, .72, .60, 1)))
        for px in (-.06, .03):
            b.prism([(-.035, 0), (.035, 0), (.035, .032), (.022, .030), (0, .021), (-.022, .030), (-.035, .032)], [], px - .006, px + .006, side(), "eiche_dunkel")
        b.box(-.075, -.024, 0, .045, .024, .007, "eiche_dunkel")
        return b
    lose(o, piece(f"buddelschiff_{i}", f, 0), x, y, z + .001, 0, .6)


def schiffsregal(o, w=1.5, hh=1.95):
    """Vitrinenregal mit Modellen; Ursprung Mitte."""
    z = la.levels(hh, 4)
    o.fix(piece(f"schiffsregal_{w}_{hh}", lambda: la.wall_shelf(w, hh, .30, "eiche_dunkel", 4), .002), -w / 2)
    modell(o, -.34, -.155, z[3], 0, .52, 0)
    modell(o, .34, -.155, z[3], .03, .46, 1)
    modell(o, -.30, -.155, z[2], .02, .50, 2)
    buddelschiff(o, .18, -.15, z[2], 1)
    buddelschiff(o, .52, -.15, z[2], 2)
    modell(o, .30, -.155, z[1], 0, .56, 3)
    o.p("vintage_binocular", -.40, -.16, z[1], 20, mass=.8)
    for i in range(3):
        o.fix(piece(f"leg_reihe_{i}", lambda: A.reihe(.42, .26, "alt", 40 + i), 0), -.70 + i * .48, -.02, z[0], solid=False)


# ---- Großfamilie ----------------------------------------------------------------------------------------------
def etagenbett(o, l=2.0, w=.92):
    """Etagenbett mit Decken und Kissen, darunter Schubkästen; Ursprung Mitte."""
    o.fix(piece("etagenbett", mo.bunk_bed, .003), -(l + .08) / 2, 0, 0)


def gemuese2(E):
    """2. OG: Großfamilie. Wohnküche mit langem Tisch zur Straße, Kinderzimmer in der Kammer, Eltern zum Hof."""
    E.H.n = 1000 * E.k
    U, K0, K1, B = E.U, E.K0, E.K1, E.hof
    E.huelle(kammer=E.tuer(4.45, "+", "+", mat="lack_salbei"))
    E.wand("y", 5.20, 0, U, E.tuer(3.05, "+", "-", "durchgang", w=1.3, hh=2.2))
    E.wand("y", 7.30, 0, U, E.tuer(B - .75, "+", "+", mat="lack_salbei"), E.tuer(U - 1.0, "+", "-", mat="lack_salbei"))
    E.wand("u", B - .02, 7.44, Y1)
    # Wohnküche
    R = E.raum("wohnkueche", 0, T, U, 5.20, "wand_familie", "parkett_eiche", stuck=.07, stoff="stoff_ziegel", vorhang="gardine")
    R.lampe("modern_ceiling_lamp_01", 2.45, 2.75, 1.2, 6.5, .60)
    R.lampe("modern_ceiling_lamp_01", 4.35, 1.75, .8, 5.0, .60)
    kueche(R.an("B", 2.20).neu(-1.2), "lack_ocker", "eiche", "fliesen_gruen", "emaille_mint", "r")
    o = R.frei(2.42, 2.75, "F")
    tisch(o, 2.2, .90, .75, "eiche", "lack_weiss")
    A.tischtuch(o, 2.2, .90, .752, "stoff_weiss", .16, "stoff_ziegel")
    for i, (x, y, r_) in enumerate(((-.72, -.60, 0), (0, -.62, 4), (.72, -.60, -5), (-.66, .60, 180), (.30, .61, 176))):
        o.p(("painted_wooden_chair_02", "painted_wooden_chair_01")[i % 2], x, y, 0, r_ + 180, mass=4.0, scale=(.84, .95)[i % 2])
    o.fix(piece("hochstuhl", B_.hochstuhl, .002), 1.36, 0, 0, -HALF)
    o.p("wooden_bowl_01", 0, 0, .757, 0, mass=.6)
    for i, (x, y) in enumerate(((-.05, .03), (.05, .02), (0, -.05))):
        o.p("food_apple_01", x, y, .795, i * 80, solid=False, scale=.85)
    A.tasse(o, -.72, -.22, .757, "lack_gelb", .5)
    A.tasse(o, .60, -.24, .757, "emaille_mint", 2)
    A.tasse(o, -.55, .24, .757, "lack_blau", 4)
    o.p("jug_01", .42, .10, .757, 30, mass=.8)
    A.brotlaib(o, -.30, .02, .757, .5, .28, 3)
    B_.polstersofa(R.an("F", 1.88), 1.95, "leinen_taube", ("stoff_senf", "stoff_ziegel", "stoff_salbei"))
    R.bild("F", 1.88, 1.60, "gemaelde_8", 1.00, 0.73)
    A.stehlampe(R, U - .38, .80, "papier_creme")
    o = R.an("N", 1.05)
    o.p("painted_wooden_cabinet", 0, -.32, 0, 0, scale=.95)
    R.an("N", 4.30).p("wicker_basket_01", 0, -.30, 0, 10, scale=.9, solid=False)
    o = R.an("N", 4.30)
    o.fix(piece("teddy_stoff_ziegel", ki.teddy, 0), -.05, -.30, .16, .3, solid=False)
    R.an("B", 4.25).p("wall_clock", 0, 0, 1.75, mode="wall")
    R.bild("N", 4.32, 1.62, "kind_1", .50, .36)
    # Diele
    R = E.raum("diele", 0, 5.34, U, 7.30, "wand_flur", "parkett_eiche", stuck=.06, paneel=1.05, paneelfarbe="lack_salbei")
    R.lampe(u=1.2)
    R.lampe(u=3.9)
    garderobe(R.an("N", 3.0), 1.5, 4, 2)
    for i, m in enumerate(("leder", "lack_rot", "lack_gelb")):
        schuhe(R.an("N", 3.0), m, -.45 + i * .42, -.2)
    o = R.an("B", 6.32)
    o.p("painted_wooden_bench", 0, -.25, 0, 0, scale=.82)
    o.p("bild:kind_4", -.42, 0, 1.60, w=.46, h=.33, holz=1)
    o.p("bild:kind_6", .40, 0, 1.60, w=.46, h=.33, holz=1)
    A.skateboard(R.an("S", .75), 0, -.25, 0, .1)
    R.bild("S", 1.55, 1.62, "foto_1", .62, .44)
    # Kinderzimmer
    R = E.raum("kinderzimmer", K0, T, K1, 5.86, "wand_sonne", "parkett_eiche", stuck=.06, stoff="stoff_blau")
    R.lampe(u=(K0 + K1) / 2, y=2.0)
    R.lampe(u=(K0 + K1) / 2, y=4.4, energie=.9)
    etagenbett(R.an("F", 2.10))
    o = R.an("B", 1.62)
    A.schreibtisch(o, 1.25, .58, "kiefer")
    o.p("desk_lamp_arm_01", -.45, -.32, .76, 30, an="licht", lz=.42, ly=-.1, solid=False, energie=.4)
    buchstapel(o, 3, .42, -.22, .761, 4)
    o.p("SchoolChair_01", 0, -.92, 0, 180, mass=4.0, scale=.88)
    R.bild("B", 1.62, 1.62, "kind_3", .56, .40)
    o = R.an("B", 3.12)
    ki.set_buecher(o.H, o.neu(-.42), 0, 3, 3, 2)
    R.frei(6.55, 3.55, "S").fix(piece("rundteppich_r75", lambda: ki.rundteppich(.72), 0), solid=False)
    o = R.frei(6.50, 3.60, 30, .014)
    lose(o, piece("ringpyramide", ki.ringpyramide, 0), .30, .12, 0, 0, .3)
    lose(o, piece("holzauto_rot", lambda: ki.holzauto("lack_rot"), 0), -.22, -.10, 0, .6, .3)
    lose(o, piece("holzauto_blau", lambda: ki.holzauto("lack_blau"), 0), .05, .32, 0, 2.2, .3)
    o = R.an("F", 4.05)
    o.fix(piece("puppenhaus_kita", ki.puppenhaus, .001), 0, 0, 0)
    o = R.an("N", 6.62)
    ki.set_regal(o.H, o, -.60, 3, 3, (), 3)
    o.fix(piece("teddy_stoff_taube", lambda: ki.teddy("stoff_taube"), 0), .20, -.20, .876, .2, solid=False)
    o.p("carved_wooden_elephant", -.25, -.2, .876, 20, mass=.4, scale=1.4)
    R.bild("F", 5.15, 1.60, "kind_5", .56, .40)
    # Eltern
    R = E.raum("schlafen", 0, 7.44, B - .02, Y1, "tapete_ranken", "parkett_eiche", stuck=.07, stoff="stoff_salbei", gardine=True)
    R.lampe("modern_ceiling_lamp_01", None, None, 1.0, 5.5, .55)
    bett(R.an("B", 10.15), 1.4, "kiefer", "stoff_salbei", tisch="side_table_01", lampe=False)
    for y, s in ((9.07, 1), (11.23, 2)):
        A.tischlampe(R.an("B", y), 0, -.26, .552, "ceramic_vase_01", .42, .168, "papier_creme", .12)
    schrank(R.an("S", 1.0), "lack_weiss")
    R.teppich(1.75, 8.7, 2.45, 11.1, "wolle_creme")
    R.bild("B", 10.10, 1.65, "foto_0", .80, .56)
    R.an("F", 10.9).p("wicker_basket_01", 0, -.24, 0, 90, scale=.72)
    # Bad
    R = E.raum("bad", B + .12, 7.44, U, Y1, "wand_bad_gelb", "boden_bad", kachel=("fliesen", 1.45), stuck=.05, vorhang="rollo", stoff="stoff_blau", heizung=False)
    R.lampe(energie=1.0, reichweite=4.5)
    wanne(R.an("N", (B + .12 + U) / 2 - .06))
    waschbecken(R.an("F", 9.75))
    wc(R.an("F", 8.85))
    waschmaschine(R.an("B", 9.85))
    o = R.an("B", 9.85)
    o.p("wicker_basket_01", 0, -.29, .862, 0, scale=.50, solid=False)
    handtuch(R.an("B", 8.85), "stoff_senf")
    handtuch(R.an("B", 8.15), "stoff_salbei", .45)
    R.frei(4.15, 10.35, "S").fix(piece("badematte_wolle_senf", lambda: ki.badematte("wolle_senf"), 0), 0, 0, 0, 0, solid=False)


def gemuese3(E):
    """3. OG: Rentnerpaar unter niedriger Decke. Er baut Schiffe, sie zieht Pflanzen; stille Farben, viel Holz."""
    E.H.n = 1000 * E.k
    U, K0, K1, B = E.U, E.K0, E.K1, E.hof
    E.huelle(kammer=E.tuer(4.45, "+", "+", "glas"))
    E.wand("y", 5.20, 0, U, E.tuer(4.20, "+", "-", "glas"))
    E.wand("y", 7.30, 0, U, E.tuer(B - .75, "+", "+"), E.tuer(U - 1.0, "+", "-"))
    E.wand("u", B - .02, 7.44, Y1)
    # Stube
    R = E.raum("stube", 0, T, U, 5.20, "tapete_streifen_salbei", "parkett", stuck=.05, stoff="leinen_natur", gardine=True, paneel=.85, paneelfarbe="eiche_dunkel")
    R.lampe(u=1.7, y=2.6)
    R.lampe(u=4.1, y=2.9, energie=.9)
    schiffsregal(R.an("B", 3.65), 1.5, 1.95)
    o = R.an("B", 1.60)                                       # Werft
    A.schreibtisch(o, 1.55, .68, "eiche_dunkel")
    helling(o, -.05, -.32, .761)
    o.p("desk_lamp_arm_01", -.50, -.35, .76, 40, an="licht", lz=.42, ly=-.1, solid=False, energie=.6, hell=True)
    A.feinwerkzeug(o, .52, -.42, .761, 3)
    A.knaeuel(o, .55, -.14, .761, 2, .028)
    o.p("round_spectacles", .32, -.52, .761, 20, mass=.1)
    A.papierkorb(o, .98, -.25, 0)
    o.p("painted_wooden_chair_01", 0, -1.02, 0, 180, mass=4.0)
    o.p("bild:karte", 0, 0, 1.55, w=1.15, h=.72, holz=1)
    o = R.an("F", 2.35)
    o.p("sofa_02", 0, -.48, 0, 0)
    o.p("throw_pillows_01", -.42, -.40, .46, 10, first=True, solid=False, scale=.85)
    R.bild("F", 2.35, 1.60, "gemaelde_13", 0.62, 0.78)
    R.teppich(2.55, 1.35, 4.25, 3.65, "teppich_rot")
    o = R.frei(3.55, 2.45, "F", .012)
    o.p("chinese_tea_table", 0, 0, 0, 0, scale=.76)
    A.deckchen(o, 0, 0, .382)
    A.tasse(o, -.15, .18, .383, "porzellan", 1)
    A.tasse(o, .14, -.20, .383, "porzellan", 3)
    R.frei(2.35, 1.95, 62, .012).p("Rockingchair_01", 0, 0, 0, 0)
    A.strickkorb(R.frei(2.75, 1.30, "F"), 0, 0, 0)
    A.stehlampe(R, U - .36, 1.02, "papier_senf")
    o = R.an("N", 1.75)
    o.p("WoodenTable_03", 0, -.31)
    A.roehrenradio(o, -.22, -.30, .83)
    o.p("potted_plant_04", .42, -.28, .83, 0, solid=False)
    o.p("standing_picture_frame_02", .16, -.26, .83, 0, mass=.4)
    R.an("S", 2.58).p("potted_plant_01", 0, -.34, 0, 230, scale=.72)
    R.an("N", 3.05).p("wall_clock", 0, 0, 1.70, mode="wall")
    # Diele
    R = E.raum("diele", 0, 5.34, U, 7.30, "tapete_streifen_creme", "parkett", stuck=.05, paneel=.85, paneelfarbe="eiche_dunkel")
    R.lampe(u=1.2)
    R.lampe(u=3.9)
    garderobe(R.an("S", 2.70), 1.1, 3, 5)
    schuhe(R.an("S", 2.70), "leder", -.2, -.2)
    schuhe(R.an("S", 2.70), "lack_schwarz", .25, -.2)
    buecherwand(R.an("B", 6.32), 1.7, 2.1, "eiche_dunkel", 6, 17)
    R.bild("N", 3.15, 1.60, "foto_2", .60, .44)
    R.teppich(1.0, 6.0, 4.3, 6.7, "teppich_rot")
    # Küche
    R = E.raum("kueche", K0, T, K1, 5.86, "wand_kueche", "boden_schach", stuck=.05, vorhang="gardine", stoff="markise_rot")
    R.lampe(u=K0 + 1.2, y=1.9)
    R.lampe(u=K0 + 1.35, y=4.4)
    kueche(R.an("F", 3.05).neu(-1.2), "lack_creme", "eiche", "fliesen", "porzellan", "l")
    o = R.an("B", 1.80, .42)
    tisch(o.neu(0, 0, 0, HALF), .74, 1.0, .75, "eiche", "lack_creme")
    A.tischtuch(o.neu(0, 0, 0), 1.0, .74, .752, "stoff_weiss", .14, "stoff_salbei")
    for x, d in ((-.74, 90), (.74, -90)):
        o.p("painted_wooden_chair_01", x, 0, 0, d, mass=4.0)
    o.p("tea_set_01", .05, .05, .757, 0, solid=False, scale=.8)
    o.p("croissant", -.28, -.16, .757, 20, mass=.1)
    o = R.an("N", 6.55)
    o.p("painted_wooden_cabinet_02", 0, -.38, 0, 0, scale=.92)
    A.stickbild(R.an("B", 1.80), -.25, 1.55, 0)
    A.stickbild(R.an("B", 1.80), .20, 1.62, 1, .11)
    # Schlafzimmer
    R = E.raum("schlafen", 0, 7.44, B - .02, Y1, "tapete_ranken_rosa", "parkett", stuck=.05, stoff="leinen_natur", gardine=True)
    R.lampe()
    bett(R.an("B", 10.15), 1.4, "eiche_dunkel", "wolle_creme", tisch="side_table_01", lampe=False, seed=8)
    for y in (9.07, 11.23):
        A.tischlampe(R.an("B", y), 0, -.26, .552, "ceramic_vase_01", .42, .168, "papier_senf", .12)
    schrank(R.an("S", 1.0), "eiche_dunkel")
    R.teppich(1.75, 8.7, 2.45, 11.1, "teppich_rot")
    R.bild("B", 10.10, 1.62, "gemaelde_16", 0.84, 0.60)
    R.an("F", 10.95).p("chinese_stool", 0, -.26, 0, 0, mass=4.0, scale=.75)
    # Bad
    R = E.raum("bad", B + .12, 7.44, U, Y1, "wand_bad", "boden_terra", kachel=("fliesen_gruen", 1.45), stuck=.04, vorhang="rollo", stoff="stoff_leinen", heizung=False)
    R.lampe(energie=1.0, reichweite=4.5)
    wanne(R.an("N", (B + .12 + U) / 2 - .06))
    waschbecken(R.an("F", 9.75))
    wc(R.an("F", 8.85))
    handtuch(R.an("B", 9.0), "stoff_ziegel")
    o = R.an("B", 9.95)
    o.p("side_table_01", 0, -.26, 0, 0)
    modell(o, 0, -.25, .552, 0, .24, 1, True, .3)


PLAN = {("gemuese", 2): gemuese2, ("gemuese", 3): gemuese3}
